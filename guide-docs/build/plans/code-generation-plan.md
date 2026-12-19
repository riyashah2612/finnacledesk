# Code Generation Plan - Module 3b

# Code Generation Plan - Module 3b

## Step 1: Implement the guard function in `guard.py`
- [x] Import `re` module for regex matching
- [x] Write `refusal_for(text, asker_id)` function:
  - [x] Use regex pattern `\b[Ee]\d{3,}\b` to find all staff IDs in text
  - [x] Extract all matches into a set
  - [x] Check if any match differs from `asker_id` (case-insensitive)
  - [x] Return `{"title": "Access denied", "reason": "You can only view your own expense information."}` if another ID found
  - [x] Return `None` otherwise

## Step 2: Import dependencies in `agent.py`
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for state schema
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `ClientSession` from `mcp` for type hints
- [x] Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the state schema
- [x] Create `AgentState` TypedDict with fields:
  - [x] `conversation`: list[types.Content] - the messages exchanged with Gemini
  - [x] `tools`: list[dict] - MCP tools loaded once at start
  - [x] `session`: ClientSession - the MCP session for tool calls
  - [x] `asker_id`: str - who is asking
  - [x] `ai_calls`: int - count of AI calls made
  - [x] `input_tokens`: int - sum of input tokens
  - [x] `output_tokens`: int - sum of output tokens
  - [x] `total_tokens`: int - sum of total tokens
  - [x] `steps`: list[dict] - "What I did" steps in order
  - [x] `tool_results`: list[dict] - tool results for citations
  - [x] `reply`: str - final answer text

## Step 4: Implement the model step
- [x] Define `model_step(state: AgentState) -> AgentState`:
  - [x] Call `await call_model(state["conversation"], state["tools"])`
  - [x] Append the returned `content` to `state["conversation"]`
  - [x] Increment `state["ai_calls"]` by 1
  - [x] Add usage_metadata tokens to state's token counters
  - [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - [x] Update `state["reply"]` with the returned text
  - [x] Return updated state

## Step 5: Implement the tool step
- [x] Define `tool_step(state: AgentState) -> AgentState`:
  - [x] Get the last message from `state["conversation"]` (the AI's request)
  - [x] Extract `tool_calls` from that message's parts
  - [x] For each tool call:
    - [x] Record start time
    - [x] Try to call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
    - [x] Catch exceptions and store as result
    - [x] Calculate elapsed time
    - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
    - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]` (only if not an exception)
  - [x] Create tool reply message with `tool_reply(calls_and_results)`
  - [x] Append that message to `state["conversation"]`
  - [x] Return updated state

## Step 6: Implement the routing function
- [x] Define `route_after_model(state: AgentState) -> str`:
  - [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
  - [x] Get last message from conversation
  - [x] Check if it has any function_call parts
  - [x] If tool calls exist, return `"tools"`
  - [x] Otherwise return `END`

## Step 7: Build and compile the graph
- [x] In `answer()` function:
  - [x] Load tools: `tools = await list_tools(session)`
  - [x] Create initial state dict with:
    - [x] `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] `tools`: the loaded tools list
    - [x] `session`: the session parameter
    - [x] `asker_id`: the asker_id parameter
    - [x] All counters at 0, empty lists for steps and tool_results, empty reply string
  - [x] Create `StateGraph(AgentState)`
  - [x] Add node `"model"` with `model_step`
  - [x] Add node `"tools"` with `tool_step`
  - [x] Add edge from `START` to `"model"`
  - [x] Add conditional edge from `"model"` using `route_after_model`
  - [x] Add edge from `"tools"` to `"model"`
  - [x] Compile: `graph = builder.compile()`
  - [x] Invoke: `final_state = await graph.ainvoke(initial_state)`

## Step 8: Return the result
- [x] Extract from final_state and return dict with:
  - [x] `reply`: final_state["reply"]
  - [x] `steps`: final_state["steps"]
  - [x] `ai_calls`: final_state["ai_calls"]
  - [x] `input_tokens`: final_state["input_tokens"]
  - [x] `output_tokens`: final_state["output_tokens"]
  - [x] `total_tokens`: final_state["total_tokens"]
  - [x] `tool_results`: final_state["tool_results"]
