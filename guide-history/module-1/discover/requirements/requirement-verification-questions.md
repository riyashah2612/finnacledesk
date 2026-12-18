# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on empty or malformed response
If Gemini returns a response object but with empty text or missing usage_metadata fields, should we:

A. **Treat it as a valid response and return what we have** (recommended - Gemini sent a response, the desk can handle empty text)  
B. Treat it as a failure and retry  
C. Raise GeminiAPIError immediately without retry  
D. Other (please describe)

**Recommendation:** A - If Gemini responds but the text is empty, that's a valid answer (like "I don't know"). The handler can display it. Missing usage_metadata would be a code error we'd catch during testing.

[Answer]: A

---

## Question 2: What exceptions should trigger a retry?
Which errors should we retry (up to 3 attempts)?

A. **Any exception from generate_content()** (recommended - simple, covers network issues and 503s)  
B. Only specific HTTP status codes (429, 503, 504)  
C. Only exceptions with "overload" or "rate limit" in the message  
D. Other (please describe)

**Recommendation:** A - Any failure from generate_content() means we didn't get an answer. Retrying any exception is simpler and handles network issues too.

[Answer]: A

---

## Question 3: Return value when response has no text
If the response object exists but response.text is empty or None, what should "reply" be in the returned dict?

A. **Empty string ""** (recommended - matches docstring, handler expects a string)  
B. None  
C. A default message like "No response"  
D. Other (please describe)

**Recommendation:** A - The docstring says `reply: the answer's text ("" if there is none)`, and handler.py expects a string.

[Answer]: A

---

## Question 4: Duration measurement
Should the duration include:

A. **Only the successful call time** (last attempt)  
B. **Total time including all retry waits** (recommended - true cost to the user)  
C. Sum of all attempt times, excluding waits  
D. Other (please describe)

**Recommendation:** B - The user waits through all retries, so total elapsed time is the real answer time. We'll measure from function entry to successful return.

[Answer]: B

---

## Question 5: GeminiAPIError message after retries exhausted
When all 3 attempts fail, what should the GeminiAPIError message say?

A. **"Gemini API unavailable after 3 attempts"** (recommended - short, clear, no technical detail)  
B. Include the last exception message  
C. List all exception messages  
D. Other (please describe)

**Recommendation:** A - The module prompt says "a short message". Technical details would leak into logs; handler.py turns any GeminiAPIError into a friendly reply, so we don't need to be user-facing here.

[Answer]: A

---

## Question 6: Logging during retries
Should call_gemini() log retry attempts?

A. **Yes, log each retry at INFO level** (recommended - helps students see retries working, check.py needs to succeed)  
B. Yes, but at DEBUG level  
C. No logging inside call_gemini()  
D. Other (please describe)

**Recommendation:** A - Since this is a learning module, showing retry attempts at INFO level helps the student see the retry mechanism working. The module already has logging set up.

[Answer]: A

---

## Assumptions

1. **API key is valid**: We assume `GEMINI_API_KEY` in `.env` is a working Gemini API key; call_gemini() doesn't validate the key format.

2. **Model name is correct**: `MODEL_NAME = "gemini-3.5-flash-lite"` is given and correct; we won't verify it exists.

3. **LangSmith integration is handled by decorator**: The `@traceable` decorator automatically reads our returned dict and extracts usage_metadata; we just need to return the right structure.

4. **Thread safety not required**: Module 1 handles one message at a time; we don't need locks or thread-safe retry logic.

5. **No streaming**: We use generate_content() without streaming; the response is complete when the call returns.

6. **Response structure is stable**: We assume response.text and response.usage_metadata fields exist and have the documented structure (prompt_token_count, candidates_token_count, total_token_count).
