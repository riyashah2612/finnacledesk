# Requirements: Module 1 - The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send questions to Google's Gemini AI and receive answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Send question to Gemini and return answer
`call_gemini()` creates a Gemini client using the API key from the GEMINI_API_KEY environment variable, calls `client.models.generate_content()` with the message text, system instruction, and model name, and returns the answer text.

**How tested:** `uv run pytest tests/test_module1.py::test_it_returns_the_answer` checks that the function returns Gemini's reply text in the "reply" field.

### FR2: Return real token counts from response
The function reads token counts from the response's `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count) and returns them in a dict as `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`. Token counts are never estimated or invented; LangSmith uses these numbers to calculate cost.

**How tested:** `uv run pytest tests/test_module1.py::test_it_returns_the_real_token_counts` verifies the returned usage_metadata matches the response's actual counts (12 input, 5 output, 17 total in the fake client).

### FR3: Retry failed calls with exponential backoff
If `generate_content()` raises any exception, the function retries. It makes at most 3 attempts in all, waiting longer between each attempt (exponential backoff: 1s, 2s, 4s max). After 3 failures, it raises `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts".

**How tested:** `uv run pytest tests/test_module1.py::test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR4: Return total elapsed time
The function measures time from entry to successful return (including all retry waits) and returns the duration in seconds as a float or int.

**How tested:** `uv run pytest tests/test_module1.py::test_it_reports_how_long_the_call_took` checks that the returned duration is a number >= 0.

### FR5: Send correct parameters to Gemini
The function passes `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)` to `generate_content()`.

**How tested:** `uv run pytest tests/test_module1.py::test_it_sends_the_question_and_the_instruction` inspects the fake client's recorded calls to verify the correct model, message, and system instruction were sent.

## Guardrails

### G1: API key never leaves .env
The GEMINI_API_KEY is read from the environment only. The key is never printed to logs, console, or written to any file.

**How enforced:** The function uses `os.getenv("GEMINI_API_KEY")` to read the key directly into the client constructor. No logging or return value includes the key. At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for Gemini or LangSmith key patterns before commit.

**How tested:** Manual review of code before commit confirms no key logging. The key check command runs clean (no output).

### G2: LangSmith tracing preserved
The existing `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith automatically traces each AI call with model, tokens, and cost.

**How enforced:** Code review confirms the decorator line is untouched.

**How tested:** `uv run check.py` includes a LangSmith tracing check that verifies LANGSMITH_TRACING=true and the API key is set. After a real call, LangSmith dashboard shows the traced run.

### G3: Empty response is valid
If Gemini returns a response with empty or None text, the function returns `reply: ""` (empty string), not an error. This handles cases where Gemini has no answer.

**How enforced:** Code checks if response.text is None or empty and returns "" as documented in the docstring.

**How tested:** Manual inspection of the code during code review. The test suite's fake client always returns "Hello from Gemini.", but the code path handles empty text.
