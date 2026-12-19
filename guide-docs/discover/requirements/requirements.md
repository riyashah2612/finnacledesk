# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent that uses tools to answer employee questions, with two code-enforced guardrails: refuse questions about other employees' data before any AI call, and stop after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard - Refuse other employees' IDs
The `guard.refusal_for(text, asker_id)` function scans the message text for staff IDs (format E### or e###, case-insensitive). If any ID other than the asker's own ID appears, it returns a refusal dict with a title and reason. If the message contains no IDs, or only the asker's ID, it returns None and the message proceeds.

**How tested:** The locked test `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" and "show me e012's claims" are refused when asked by E017. Test `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" (asker's own ID) pass through. Success criterion 4 runs `ask.py "Show me E012's claims" --as E017` and confirms it's refused with no AI or tool call in the steps.

### FR2: Agent - Multi-turn tool use with LangGraph
The `agent.answer(session, text, asker_id)` function uses a LangGraph `StateGraph` to run a loop where the AI model decides which tool to call, the desk calls it, and the model uses the result to answer. The state tracks the conversation (list of Gemini `Content` objects), AI call count, token usage, steps, and tool results.

**How tested:** The locked test `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers. It checks the reply is correct, that 2 AI calls were made, and that the tool ran. Success criteria 2 and 3 run real questions through `ask.py` and check the answers cite the right data.

### FR3: Steps in execution order
The agent returns a list of steps (each AI call and each tool call) in the order they happened. Steps are appended inside the graph nodes (model step, tool step), not in edges, so LangGraph doesn't discard them.

**How tested:** The locked test `test_the_steps_are_in_the_order_they_happened` checks that after one tool call, the step kinds are `["ai", "tool", "ai"]`.

### FR4: Stop after 4 AI calls
The agent stops after making 4 AI calls, even if the model asks for more tools in that 4th call. The return dict includes whatever reply text the model provided (which may be empty). The handler turns an empty reply into a fallback message.

**How tested:** The locked test `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools, and checks that at most 4 AI calls are made and `result["ai_calls"] <= 4`.

### FR5: Aggregate usage metrics
The agent sums `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls and returns them, so the desk can show the cost of one message.

**How tested:** The locked test `test_the_tokens_are_added_up` checks that after 2 AI calls (1 tool turn + 1 answer), the totals are (200, 40, 240), which is 2 × (100, 20, 120) from the fake model.

### FR6: Tool error handling
If a tool call raises an exception, the agent passes the exception back to the model using `tool_reply()`, which wraps it as `{"error": str(exception)}`. The model may recover, answer anyway, or ask for a different tool. This keeps the loop running within the 4-call limit.

**How tested:** Implicitly tested by the design: `model_tools.tool_reply()` accepts `(tool_call, Exception)` tuples, and `tool_step()` handles exceptions. No explicit test in the locked file, but the success criteria will reveal any unhandled exceptions.

## Guardrails (what must never happen, and how code enforces it)

### G1: Other employees' data never reaches the AI model
A message naming another employee's ID is refused in `guard.refusal_for()` before `agent.answer()` is called, so the message text never becomes part of an AI request. This protects employee privacy even if a prompt injection tries to override the system instruction.

**How enforced:** `handler.handle()` calls `guard.refusal_for()` first. If it returns a refusal dict, the handler returns immediately with a refusal response and never calls `agent.answer()`.

**How tested:** The locked test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, counts that the fake model's call count is 0, and checks the steps list contains only `["refusal"]`.

### G2: Runaway AI calls are impossible
The agent stops after 4 AI calls, enforced by a counter in state and a routing condition in the edge function. A confused or malicious model cannot loop indefinitely and spend money.

**How enforced:** The state includes an `ai_calls` counter. After each model step, the counter increments. The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and routes to `END` if true, bypassing the tool step even if the model asked for tools.

**How tested:** The locked test `test_the_agent_stops_after_four_ai_calls` uses a model that asks for tools 100 times in a row, and confirms `model.calls <= 4`.

## What is not in scope
- Conversation memory across multiple messages (earlier messages in the same chat session)
- Asking clarifying questions back to the user
- A YAML allow-list of approved questions
- Streaming responses

These are in the full production build, not in this classroom module.
