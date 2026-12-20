# Module 5: Requirements — Signed Links and First-Click-Wins

## Goal

Fill in four functions in `links.py` that make, verify, and act on cryptographically signed approval links for the manager. A link that has been tampered with or reused is rejected. When two approve/reject decisions for the same claim arrive at the same moment, only the first one is recorded.

## Functional Requirements

### FR1: Generate cryptographic signatures
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload using the secret key, returned as 64 lowercase hexadecimal characters.

**Test:** Compare output against known test vectors. Verify different payloads and different keys produce different signatures. Check all characters are in `0123456789abcdef`.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the form `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**Test:** Verify token structure has four dot-separated parts. Split the token and confirm the first three parts match the inputs, and the signature part is 64 hex characters.

### FR3: Validate token structure and signature
`check_token(token, key, now)` returns `("ok", claim_id, decision)` when the token has valid structure and a matching signature. Returns `("invalid", "", "")` when:
- The token doesn't have exactly four dot-separated parts
- The claim_id doesn't match pattern `EXP-\d+`
- The decision is not "approve" or "reject"
- The expiry is not 1-12 digits
- The signature is not exactly 64 lowercase hex characters
- The signature doesn't match what `sign()` would produce

Signatures are compared with `hmac.compare_digest()` to prevent timing attacks that could reveal partial signature matches.

**Test:** Valid tokens return "ok" with correct claim_id and decision. Tokens with any character changed, wrong key, bad structure, or uppercase hex are "invalid". Use test vectors where the expected signature is known.

### FR4: Detect expired tokens
`check_token()` returns `("expired", claim_id, decision)` when the token is well-formed and correctly signed, but `now >= expires_at` (the boundary is treated as expired).

**Test:** Tokens with `now == expires_at` and `now > expires_at` both return "expired". Tokens with `now < expires_at` return "ok".

### FR5: Record the first decision only
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `'manager'` only if the claim's current status is `'manager_review'`. Returns `True` if a row was updated (this was the first click), `False` if no row matched (a decision was already recorded). The function does not commit; the caller manages the transaction.

The implementation uses one UPDATE statement with a WHERE clause that includes both `claim_id = ?` and `status = 'manager_review'`. The row count from `cursor.rowcount` tells whether the update succeeded. This prevents race conditions: two simultaneous clicks both execute the UPDATE, but only one finds a matching row.

**Test:** First call with a waiting claim returns True and updates the status. Second call with the same claim_id returns False and leaves the status unchanged. A claim already in another status (like "refused") is never changed, returning False.

## Guardrails

### G1: Tamper detection
The HMAC-SHA256 signature makes it computationally infeasible to forge or alter a valid token without knowing the secret key. Changing even one character in the claim_id, decision, or expiry produces a signature mismatch, and `check_token()` rejects it as "invalid".

**Enforced by:** Every token is validated before use. The signature covers all three data fields (claim_id, decision, expiry), so none can be changed without breaking the signature.

### G2: Timing-attack resistance
Comparing signatures with `==` can leak information about how many characters matched through timing differences. Using `hmac.compare_digest()` performs a constant-time comparison that prevents an attacker from learning anything about the correct signature by measuring how long the comparison takes.

**Enforced by:** `check_token()` uses `hmac.compare_digest()` to compare the expected signature with the token's signature. The module rules require this explicitly, and code review will catch any use of `==`.

### G3: First-click-wins integrity
Two simultaneous decisions for the same claim must not both be recorded, and the second must not overwrite the first. Using a guarded UPDATE with `status = 'manager_review'` in the WHERE clause ensures that once the first decision changes the status, the second decision's UPDATE finds no matching row and changes nothing.

**Enforced by:** `record_decision()` runs one UPDATE statement whose WHERE clause is `claim_id = ? AND status = 'manager_review'`. After the first decision changes the status, the second decision's WHERE clause matches zero rows. The function checks `cursor.rowcount` and returns False, telling the caller nothing was changed. No separate read-and-write, which could race.

### G4: Key confidentiality
The secret key in `data/approval.key` must never appear in logs, error messages, or committed files. Only `approvals.py` reads the key, and it passes the key as bytes to the functions in `links.py`. The functions treat it as opaque data for HMAC and never print or return it.

**Enforced by:** `links.py` functions accept the key as a parameter and pass it directly to `hmac.new()`. They never log, print, or store it. `data/approval.key` is already in `.gitignore`. The Finish checklist includes a grep for accidentally staged keys.

## Out of Scope

- Generating or storing the secret key (handled by `approvals.py`)
- Creating or reading the `approval_requests` table (handled by `approvals.py`)
- Web pages and HTTP handling (handled by `approval_pages.py`)
- Double-checking expiry against stored values (handled by `approvals.check_token()`, which wraps `links.check_token()`)
- Validating that the claim exists in the database (`check_token()` checks token form only; `approvals.py` checks the database)
