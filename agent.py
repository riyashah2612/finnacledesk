"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    tools: list[dict]
    session: ClientSession
    asker_id: str
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the AI's response to conversation
    state["conversation"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update reply text
    state["reply"] = result["text"]
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Call the tools the model requested."""
    # Get the last message (the AI's request with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            calls_and_results.append((call, result))
            # Only add non-exception results to tool_results for citations
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            result = e
            calls_and_results.append((call, result))
        
        seconds = round(time.time() - start, 2)
        state["steps"].append(make_tool_step(call.name, result, seconds))
    
    # Append the tool results as the next message
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step."""
    # Stop if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Load tools once at the start
    tools = await list_tools(session)
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
    }
    
    # Build the graph
    builder = StateGraph(AgentState)
    builder.add_node("model", model_step)
    builder.add_node("tools", tools_node)
    builder.add_edge(START, "model")
    builder.add_conditional_edges("model", route_after_model)
    builder.add_edge("tools", "model")
    
    # Compile and run
    graph = builder.compile()
    final_state = await graph.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
