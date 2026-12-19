# Requirements Verification Questions - Module 3b

## Question 1: Staff ID format and case sensitivity
When checking if a message names another employee's ID, should the guard:

A. Only match the exact format E### (capital E, three digits)  
B. Match both E### and e### (case-insensitive)  
C. Also match formats with more than three digits (E0123)  
D. Other (please describe)

**Recommended:** B - The tests show both "E012" and "e012" should be caught, so case-insensitive matching makes sense for real use.

[Answer]: B

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012 and E014's claims"), should the guard:

A. Refuse if any ID other than the asker's appears  
B. Refuse only if all IDs are other employees (allow if asker's ID is included)  
C. Allow it and let the agent handle the complexity  
D. Other (please describe)

**Recommended:** A - The guardrail is about protecting other employees' data, so any mention of another ID should be refused.

[Answer]: A

---

## Question 3: Agent stop condition priority
When the agent reaches 4 AI calls, should it:

A. Stop immediately and return whatever reply text exists (may be empty)  
B. Stop only after the 4th AI call completes, even if it requests more tools  
C. Allow one more tool call after the 4th AI call, then stop  
D. Other (please describe)

**Recommended:** B - The limit is on AI calls (which cost money), so after 4 calls we stop, regardless of whether the model asked for tools in that last call.

[Answer]: D - Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## Question 4: Tool error handling in the agent
If a tool call fails (raises an exception), should the agent:

A. Stop and return an error to the user  
B. Pass the error back to the model and let it try to recover or answer anyway  
C. Skip that tool and continue as if it succeeded with empty data  
D. Other (please describe)

**Recommended:** B - `model_tools.py` has `tool_step()` that handles exceptions, and `tool_reply()` accepts exception results, so the design expects errors to go back to the model.

[Answer]: B

---

## Question 5: Initial conversation setup
The agent starts with the user's message. Should we:

A. Include the full tool list in every AI call  
B. Load tools once at the start and reuse that list  
C. Load tools fresh for each AI call within one message  
D. Other (please describe)

**Recommended:** B - Tools don't change during one message, so load them once with `list_tools(session)` and pass that same list to each `call_model()`.

[Answer]: B

---

## Question 6: State schema design
The LangGraph state should track:

A. Only the conversation (list of Content objects) and let the graph manage everything else  
B. Conversation plus counters (ai_calls, tokens) and accumulators (steps, tool_results)  
C. Minimal state, with most tracking done in local variables in the answer() function  
D. Other (please describe)

**Recommended:** B - The return dict needs ai_calls, tokens (summed), steps (in order), and tool_results. These need to accumulate across multiple graph iterations, so they belong in state.

[Answer]: B

---

## Assumptions

1. **Staff ID pattern**: IDs are always E followed by digits. The guard uses a regex like `\b[Ee]\d{3,}\b` to find them.

2. **Refusal format**: The guard returns `{"title": str, "reason": str}` or `None`, matching what `handler.py` expects in `_refusal()`.

3. **LangGraph basics**: The graph has `START`, a model node, a tool node, and `END`. An edge function decides routing based on state.

4. **Tool results structure**: Each tool result is stored as `{"name": str, "data": any}` for the citations logic in `handler.py`.

5. **Step ordering**: Steps are appended in state inside each node, so they naturally stay in execution order.

6. **No streaming**: The agent returns one complete response, not streamed chunks.
