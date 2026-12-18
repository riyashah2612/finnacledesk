# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of `call_gemini(message_text, system_instruction)` function. Everything else in this file (imports, MODEL_NAME, GeminiAPIError class, @traceable decorator) stays as given.

**What changes:**
- Replace `raise NotImplementedError("Module 1: fill in call_gemini()")` with the implementation
- Add an internal retry wrapper function decorated with `@retry` from tenacity
- Add duration tracking using `time.time()` at function entry and before return
- Create Gemini client with API key from environment
- Call `client.models.generate_content()` with correct parameters
- Extract token counts from response.usage_metadata
- Handle empty response text (return empty string)
- Log retry attempts at INFO level
- Raise GeminiAPIError after 3 failed attempts

**What stays the same:**
- All imports at the top
- MODEL_NAME constant
- GeminiAPIError class definition
- @traceable decorator line above call_gemini()
- Function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict`
- Docstring

## Tests to Run

### Automated tests (from test_module1.py)
1. `test_it_returns_the_answer` - verifies reply text is returned
2. `test_it_returns_the_real_token_counts` - verifies usage_metadata has correct counts
3. `test_it_sends_the_question_and_the_instruction` - verifies correct parameters sent to Gemini
4. `test_it_reports_how_long_the_call_took` - verifies duration is a number >= 0
5. `test_a_failure_is_retried` - verifies retry on failure
6. `test_it_gives_up_after_three_attempts` - verifies exactly 3 attempts before giving up
7. `test_live_gemini_answers` - skipped unless RUN_LIVE=1 (uses real API)

### Integration tests
1. `uv run ask.py "What is FinnacleDesk?" --as E012` - tests through CLI
2. `uv run check.py` - runs all setup checks including Gemini API and LangSmith
3. Test POST /api/chat endpoint through TestClient (check.py does this)

## What We Will NOT Do

1. **Not changing given files:** `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/` directory, and `tests/test_module1.py` remain unchanged per module requirements.

2. **Not adding conversation history:** Module 1 handles single messages only. History handling comes in a later module.

3. **Not adding image support:** `call_gemini()` accepts text only. handler.py already rejects images; we don't change that.

4. **Not validating API key format:** We trust the key in .env is valid. No format checking or key validation logic.

5. **Not adding custom logging configuration:** We use the existing logger from the module-level `logger = logging.getLogger(__name__)`.

6. **Not changing retry parameters:** Exponential backoff uses the specified values: multiplier=1, min=1, max=4, stop after 3 attempts. These are fixed per requirements.

7. **Not handling streaming responses:** We use standard (non-streaming) generate_content() call.

8. **Not writing extra test files:** The locked tests in test_module1.py are sufficient. We could add extra tests in a new file, but it's not needed.

## Order of Work

1. Write the implementation in `gemini_client.py`
2. Run `uv run pytest tests/test_module1.py` to verify all tests pass
3. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real API
4. Run `uv run check.py` to verify all integration checks pass
5. Review code to confirm no API key leaks and @traceable line is unchanged
