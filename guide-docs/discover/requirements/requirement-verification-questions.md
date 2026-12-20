# Module 5: Requirements Verification Questions

## Question 1: Token expiry boundary condition
When checking if a token has expired, should a token whose expiry time exactly equals `now` (the current time) be considered expired or still valid?

**Options:**
A. Expired (now >= expiry means expired)  
B. Still valid (only now > expiry means expired)  
C. Either is acceptable as long as it's consistent  
D. Other (please describe)

**Recommended:** A — treat the boundary as expired (now >= expiry), which matches typical expiry semantics where "valid until 3pm" means invalid at 3pm or later.

**[Answer]:**A

---

## Question 2: Claim ID pattern strictness
The tests show claim IDs like "EXP-0035". Should `check_token()` validate that the claim_id part matches the pattern `EXP-\d+`, or should it accept any claim_id that doesn't contain dots (since dots are the delimiter)?

**Options:**
A. Strict validation — the claim_id must match `EXP-\d+`  
B. Lenient — accept any claim_id as long as the token has four dot-separated parts  
C. Check against the database to see if the claim exists  
D. Other (please describe)

**Recommended:** A — the docstring says "claim IDs look like EXP-0035" and the test `test_a_badly_formed_token_is_refused` expects strict validation. This prevents someone from creating a token for a fake claim ID.

**[Answer]:**A

---

## Question 3: Decision value validation
Should `check_token()` validate that the decision part is exactly "approve" or "reject", or should it accept any non-empty string?

**Options:**
A. Strict — only "approve" and "reject" are valid  
B. Lenient — accept any string as the decision  
C. Other (please describe)

**Recommended:** A — the docstring explicitly states "the decision is approve or reject" as part of the validation, and this prevents accepting tokens with typos or malicious values.

**[Answer]:**A

---

## Question 4: Signature case sensitivity
The signature is described as "64 lower-case hexadecimal characters". Should `check_token()` reject signatures with uppercase hex characters, or should it accept both cases?

**Options:**
A. Reject uppercase — only lowercase a-f are valid  
B. Accept both — treat "A" and "a" as equivalent  
C. Convert to lowercase before checking  
D. Other (please describe)

**Recommended:** A — the spec says "lower-case" and treating this strictly means an uppercase signature (which might come from a different implementation or attack tool) is immediately rejected. The test `test_the_signature_is_hmac_sha256_in_hex` checks for lowercase output.

**[Answer]:**A

---

## Question 5: Expiry timestamp bounds
The expiry is described as "digits" with up to 12 digits. Should we reject timestamps that are:
- Negative or zero?
- More than 12 digits (e.g., milliseconds instead of seconds)?
- Unreasonably far in the future (e.g., year 3000)?

**Options:**
A. Reject negative/zero, accept up to 12 digits, no upper bound check  
B. Reject negative/zero, reject more than 12 digits, no upper bound check  
C. Accept any integer format as long as it's digits only  
D. Other (please describe)

**Recommended:** B — the regex in approvals.py uses `\d{1,12}`, which enforces 1-12 digits. Zero is technically one digit, but an expiry of 0 (Jan 1, 1970) would be expired immediately, so allowing it doesn't create a security issue.

**[Answer]:**B

---

## Question 6: Database transaction behavior
The `record_decision()` function should not commit. If the UPDATE finds no matching row (returns 0), should it:
- Do nothing and return False (no rollback needed since nothing changed)  
- Raise an exception  
- Other behavior?

**Options:**
A. Return False and let the caller handle the transaction (commit or rollback)  
B. Raise an exception if no row matched  
C. Other (please describe)

**Recommended:** A — the docstring says "return True if this click was first", implying False for second clicks. The test `test_a_second_click_changes_nothing` confirms that a second click returns False and changes nothing. The function doesn't need to rollback since no data changed.

**[Answer]:**A

---

## Assumptions

1. **HMAC encoding:** The payload for HMAC is UTF-8 encoded before signing (standard practice for text).

2. **Token parsing:** Tokens are split by dots. If a token has more or fewer than 4 parts after splitting by `.`, it's invalid.

3. **Empty parts:** A token with any empty part (like `..approve.1234.abc...`) is invalid.

4. **Whitespace:** The `check_token()` function does not need to strip whitespace from the token; that's the caller's responsibility (and `approvals.py` already does this in `check_token(token: str)`).

5. **Database errors:** `record_decision()` should let database exceptions propagate to the caller rather than catching and hiding them.

6. **Return types:** All functions follow their docstring signatures exactly: `sign()` returns a hex string, `make_token()` returns the full token string, `check_token()` returns a 3-tuple, `record_decision()` returns a boolean.
