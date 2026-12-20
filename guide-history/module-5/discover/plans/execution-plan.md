# Module 5: Execution Plan

## Files to Change

### `links.py`
The only file that changes. Fill in the four empty functions in this order:

1. **`sign(payload, key)`** — First, because `make_token()` and `check_token()` both need it.
   - Import `hmac` and `hashlib` at the top
   - Encode the payload as UTF-8
   - Create HMAC-SHA256 with the key
   - Return the digest as lowercase hex

2. **`make_token(claim_id, decision, expires_at, key)`** — Second, because tests for `check_token()` need valid tokens.
   - Join the three data fields with dots
   - Call `sign()` on that payload
   - Return payload + "." + signature

3. **`check_token(token, key, now)`** — Third, the most complex function with all the validation.
   - Split token by dots; must have exactly 4 parts
   - Validate claim_id matches `EXP-\d+`
   - Validate decision is "approve" or "reject"
   - Validate expiry is 1-12 digits
   - Validate signature is 64 lowercase hex characters
   - If any validation fails, return `("invalid", "", "")`
   - Reconstruct payload from first three parts
   - Call `sign()` to get expected signature
   - Compare with `hmac.compare_digest()` (not `==`)
   - If mismatch, return `("invalid", "", "")`
   - Check expiry: if `now >= int(expiry)`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** — Last, straightforward once the others work.
   - Execute UPDATE with WHERE clause checking both claim_id and status
   - Check `cursor.rowcount`
   - Return `True` if 1, `False` if 0

## Tests to Run

Run tests after each function is complete to catch errors early:

1. After `sign()`: `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex`
2. After `make_token()`: `uv run pytest tests/test_module5.py::test_a_good_link_works`
3. After `check_token()`: `uv run pytest tests/test_module5.py -k "link" -k "token"`
4. After `record_decision()`: `uv run pytest tests/test_module5.py`
5. Final: `uv run pytest` (all tests including earlier modules)
6. Integration: `uv run approvals.py list` and `uv run approvals.py decide "<link>"`
7. Checks: `uv run check.py`

## What We Will NOT Do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or print statements in `links.py`
- Create the secret key or manage its storage (that's `approvals.py`'s job)
- Add database migrations or change the schema
- Write user stories (this module's prompt doesn't ask for them)
- Add web routes or HTML (the pages already exist)
- Handle HTTP-level concerns like rate limiting (out of scope)
