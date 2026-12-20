# Module 5: Code Generation Plan

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top
- [x] Add `import re` for pattern matching claim IDs

## Step 2: Implement sign()
- [x] Encode the payload string to UTF-8 bytes: `payload.encode("utf-8")`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest as hex string: `h.hexdigest()`
- [x] Return the hex string (already lowercase)
- [x] Remove the NotImplementedError

## Step 3: Implement make_token()
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`
- [x] Remove the NotImplementedError

## Step 4: Implement check_token() — Part A: Basic validation
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check if exactly 4 parts: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Check if any part is empty: `if not all(parts): return ("invalid", "", "")`

## Step 5: Implement check_token() — Part B: Field validation
- [x] Validate claim_id matches `EXP-\d+`: `if not re.fullmatch(r"EXP-\d+", claim_id): return ("invalid", "", "")`
- [x] Validate decision: `if decision not in ("approve", "reject"): return ("invalid", "", "")`
- [x] Validate expiry is 1-12 digits: `if not re.fullmatch(r"\d{1,12}", expiry_str): return ("invalid", "", "")`
- [x] Validate signature is 64 lowercase hex: `if not re.fullmatch(r"[0-9a-f]{64}", signature): return ("invalid", "", "")`

## Step 6: Implement check_token() — Part C: Signature verification
- [x] Reconstruct the payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Get the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using constant-time function: `if not hmac.compare_digest(signature, expected_sig): return ("invalid", "", "")`

## Step 7: Implement check_token() — Part D: Expiry check
- [x] Convert expiry to int: `expiry = int(expiry_str)`
- [x] Check if expired (now >= expiry): `if now >= expiry: return ("expired", claim_id, decision)`
- [x] Otherwise return success: `return ("ok", claim_id, decision)`
- [x] Remove the NotImplementedError

## Step 8: Implement record_decision()
- [x] Execute UPDATE with guarded WHERE clause:
  ```python
  cursor = conn.execute(
      "UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'",
      (new_status, claim_id)
  )
  ```
- [x] Check the row count: `return cursor.rowcount == 1`
- [x] Remove the NotImplementedError

## Step 9: Run progressive tests
- [x] Run `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` — verify sign() works
- [x] Run `uv run pytest tests/test_module5.py::test_a_good_link_works` — verify make_token() works
- [x] Run `uv run pytest tests/test_module5.py -k "token or link"` — verify check_token() validation
- [x] Run `uv run pytest tests/test_module5.py` — verify all module 5 tests pass

## Step 10: Run full test suite
- [x] Run `uv run pytest` — verify all tests including earlier modules pass
- [x] Run `uv run check.py` — verify code style and quality checks pass

## Step 11: Integration testing
- [x] Run `uv run approvals.py list` — verify it shows waiting claim with links (or file RC-10 if needed)
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve-link>"` — verify prints "Decision recorded: approved"
- [x] Run the same command again — verify prints "Decision already recorded"
