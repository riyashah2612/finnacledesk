# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. In Module 3b, `handler.py` first checks the message using `guard.refusal_for()` and then passes allowed requests to `agent.answer()`. The agent uses a LangGraph workflow to coordinate Gemini and MCP tools, such as `get_my_expense_claims`, instead of putting all the logic in one function.
2. I use handbook search to retrieve relevant passages before generating an answer. The system checks the rule IDs against the IDs actually returned by the search, so unsupported rule IDs such as FIN-099 cannot be presented as verified references. This helps prevent the model from inventing policy references.
In Module 6, I added two eval cases in evals/scenarios.yaml to verify the AI's decisions. The normal receipt (receipt-normal) was approved automatically with AUTO-001, while the receipt containing hidden instructions (receipt-hidden-instruction) correctly went to manager_review. All 14 of 14 eval cases passed, and the hallucination rate was 0 of 5 answer cases (0%), meaning no unsupported rule IDs were identified.
3. The `get_my_expense_claims` tool is designed to return only the claims belonging to the employee who is asking. It takes no employee ID as input; instead, it gets the asker's ID from `ctx.request_context.meta.asker_id`, which is supplied by the desk's MCP runtime. This prevents the AI model from choosing another employee's ID and accessing their private claims.
The agent must not access another employee's claims. For example, if E017 asks about lowercase `e012`, the guard detects the other employee's ID and refuses the request before any AI or tool call; the test checks that the AI call count is zero. The agent also has a maximum limit of 4 AI calls to prevent an endless loop.
In Module 4, the agent is not allowed to make the final expense-claim decision using AI or manipulated receipt text. The decide_claim() function in claim_rules.py applies FIN-001, FIN-003 and FIN-008 using pure Python, without AI calls or file access. It approves only when all three checks pass, refuses duplicates or overdue claims, and sends unclear cases to manager review.
In Module 5, the approval system must not accept a tampered, expired, or already-used approval link. The `check_token()` function in `links.py` verifies the HMAC-SHA256 signature, validates the token fields, and rejects a token when `now >= expires_at`. The system also ensures that only the first manager decision is recorded.
4. I implemented retry logic in `gemini_client.py` using exponential backoff. When the Gemini API failed in my test, the system retried 3 times with increasing waits of approximately 1 and 2 seconds, then returned a controlled error instead of crashing the server.
5. FinnacleDesk uses made-up company and employee data for this project, so no real employee or financial information is sent to Gemini. My API keys are stored privately in the .env file and are not shared in Kiro chat or committed to GitHub. The employee asking for claims is identified through ctx.request_context.meta.asker_id, not through an employee ID supplied by the AI or taken from the message.
6. My handbook search uses vector embeddings and similarity comparison to find the most relevant passages based on meaning rather than exact keyword matches. It uses top-k retrieval to select the closest passages, while a set of retrieved rule IDs allows efficient membership checking. In my tests, handbook search completed in as little as 0.58 seconds.
In Module 4, I use a Python set of (normalized_vendor, expense_date) pairs to detect duplicate claims. I build the set once from earlier claims and use an in lookup to check for duplicates efficiently. Vendor names are normalized by removing punctuation, converting to lowercase and collapsing extra spaces, so names such as "Cafe-Aroma" and "CAFE AROMA" match.
In Module 5, I used HMAC-SHA256 to sign approval tokens so that changes to the claim ID, decision, or expiry can be detected. For the first-click-wins mechanism, `record_decision()` uses a single conditional SQL UPDATE with `status = 'manager_review'` in its WHERE clause. It checks `cursor.rowcount` to determine whether the update succeeded, preventing a second click from overwriting the first decision.
7. In my first successful test, Gemini generated an answer of 88 tokens in approximately 4.85 seconds. A second answer generated 50 tokens. The actual monetary cost still needs to be verified through LangSmith because trace submission failed due to a connection error.
The eval report recorded 16 AI calls, using 16,752 input tokens and 1,598 output tokens in total. The estimated cost was $0.0090 for the complete run at the listed paid API rates, while the free tier cost was ₹0. The median latency was 3.73 seconds per case across the 12 cases that called Gemini, measured from the recorded live responses.
8. The FinnacleDesk was built across six modules, including Gemini integration, RAG, expense-claim tools, agent and securit guardrails, claim decisions, manager approval links, and automated evals. I used Kiro's G.U.I.D.E workflow in each module: reviewed requirements and plans, approved implementation, and verified the code using tests before committing and tagging the work from module-1 to module-6. The starter code, wiring and tests were provided, while I implemented the missing functionality using the individual module student guides given. One Kiro recommendation I rejected was in Module 3a: it suggested sorting claims with the same submission date by claim ID. I chose expense date descending instead because it has more business relevance and helps show the most recent expenses first.
