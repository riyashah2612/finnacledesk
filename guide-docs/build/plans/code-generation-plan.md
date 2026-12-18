# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### Step 1: Add internal retry function with tenacity decorator
- [x] Create inner function `_call_with_retry()` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This function will contain the actual Gemini API call logic
- [x] Any exception from `generate_content()` will trigger automatic retry

**Why an inner function:** Tenacity's @retry decorator needs to wrap the actual API call, but we need to measure total duration outside the retry wrapper. An inner function lets us separate retry logic from duration measurement.

### Step 2: Set up duration tracking
- [x] At the start of `call_gemini()`, capture start time: `start_time = time.time()`
- [x] After successful return from `_call_with_retry()`, calculate duration: `duration = time.time() - start_time`
- [x] This measures total elapsed time including all retry waits (per FR4)

### Step 3: Implement the API call in _call_with_retry()
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why this structure:** Matches the exact API signature specified in the module prompt and test_it_sends_the_question_and_the_instruction test.

### Step 4: Extract reply text from response
- [x] After `_call_with_retry()` returns, get text: `reply_text = response.text if response.text else ""`
- [x] Handle None or empty text by returning empty string (per FR1 and G3)

### Step 5: Extract token counts from response
- [x] Read from response.usage_metadata: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Build usage dict: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`
- [x] These are the real counts Gemini charges for; never estimated (per FR2)

### Step 6: Build and return result dict
- [x] Create return dict with three keys: `reply`, `usage_metadata`, `duration`
- [x] Return: `{"reply": reply_text, "usage_metadata": usage_dict, "duration": duration}`
- [x] The @traceable decorator automatically reads this dict for LangSmith tracing

### Step 7: Add retry exhaustion error handling
- [x] Wrap the call to `_call_with_retry()` in try/except
- [x] Catch any exception that escapes after 3 retries (tenacity will raise the last exception)
- [x] Log the failure at ERROR level
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` (per FR3)

### Step 8: Add logging for retries
- [x] In the except handler before retry (or use tenacity's before_sleep callback), log at INFO level
- [x] Message: "Gemini API call failed, retrying... (attempt N/3)"
- [x] This helps students see the retry mechanism working (per Q6 answer)

**Note on logging retries:** Tenacity doesn't have a simple built-in callback for logging before each retry that includes attempt number. We'll add a try/except inside `_call_with_retry()` that logs and re-raises, so tenacity still controls the retry.

### Step 9: Verify no changes to surrounding code
- [x] Confirm imports section is unchanged
- [x] Confirm MODEL_NAME constant is unchanged
- [x] Confirm GeminiAPIError class is unchanged
- [x] Confirm @traceable decorator line is unchanged
- [x] Confirm function signature and docstring are unchanged

## Code Structure Overview

```python
@traceable(...)  # UNCHANGED - given decorator
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # UNCHANGED - given docstring
    
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _call_with_retry():
        try:
            client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
            config = types.GenerateContentConfig(system_instruction=system_instruction)
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=message_text,
                config=config
            )
            return response
        except Exception as e:
            logger.info(f"Gemini API call failed, retrying...")
            raise  # Let tenacity handle the retry
    
    try:
        response = _call_with_retry()
    except Exception as e:
        logger.error(f"Gemini API failed after 3 attempts: {e}")
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
    
    duration = time.time() - start_time
    reply_text = response.text if response.text else ""
    
    usage_metadata = {
        "input_tokens": response.usage_metadata.prompt_token_count,
        "output_tokens": response.usage_metadata.candidates_token_count,
        "total_tokens": response.usage_metadata.total_token_count
    }
    
    return {
        "reply": reply_text,
        "usage_metadata": usage_metadata,
        "duration": duration
    }
```

## Verification Before Moving to Next Stage

After implementing, verify:
1. All imports are already present (genai, types, os, time, tenacity decorators)
2. No new imports needed
3. Function signature unchanged
4. @traceable decorator line unchanged
5. No API key printed or logged
6. No changes to any other file
