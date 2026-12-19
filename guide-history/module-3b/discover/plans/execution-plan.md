# Execution Plan - Module 3b

## Files to change

### 1. `guard.py`
Fill `refusal_for(text, asker_id)`:
- Use regex `\b[Ee]\d{3,}\b` to find all staff IDs in the text (case-insensitive, word boundaries to avoid matching inside other text)
- If any found ID differs from `asker_id` (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only view your own expense information."}`
- Otherwise return `None`

### 2. `agent.py`
Fill `answer(session, text, asker_id)`:
- Import `StateGraph`, `START`, `END` from `langgraph.graph`
- Import `TypedDict` from `typing` for the state schema
- Define state schema with: `conversation` (list), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), `steps` (list), `tool_results` (list), `reply` (str), `tools` (list), `session` (ClientSession), `asker_id` (str)
- Define `model_step(state)`: calls `call_model(state["conversation"], state["tools"])`, appends the AI's Content to conversation, increments `ai_calls`, adds tokens, appends an `ai_step()`, updates `reply` with the text
- Define `tool_step(state)`: for each tool call in the last message, calls `call_tool()`, appends results to `tool_results` and steps, appends a `tool_reply()` message to conversation
- Define `route_after_model(state)`: returns `END` if `ai_calls >= MAX_AI_CALLS` or no tool calls in last message, else returns `"tools"`
- Build graph: add nodes for model and tools, add edge `START -> "model"`, conditional edge from `"model"` using `route_after_model`, edge `"tools" -> "model"`
- Compile and invoke with initial state
- Return dict with reply, steps, ai_calls, tokens, tool_results

## Tests to run

After implementation:
1. `uv run pytest tests/test_module3b.py -v` - all 7 locked tests
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. `uv run check.py` - all checks pass

## What we will NOT do

- Add conversation memory (history from earlier messages in the session)
- Build a question-back mechanism for clarifications
- Create a YAML allow-list of approved question patterns
- Add streaming responses
- Change any given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`)
