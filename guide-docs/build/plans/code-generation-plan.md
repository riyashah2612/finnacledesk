# Code Generation Plan: Module 4 - Claim Decision in Code

## File: `claim_rules.py`

### Step 1: Add vendor normalization helper function
- [x] Write `_normalize_vendor(vendor: str) -> str` above `decide_claim()`
- [x] Convert to lowercase with `.lower()`
- [x] Remove/replace punctuation: use `re.sub(r'[^\w\s]', ' ', ...)` to replace punctuation with spaces
- [x] Collapse multiple spaces to one: use `re.sub(r'\s+', ' ', ...)`
- [x] Strip leading/trailing spaces with `.strip()`
- [x] Add a docstring explaining the normalization rules
- [x] Import `re` at the top of the file

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set for duplicates
- [x] Loop through `earlier_claims` list
- [x] For each claim, normalize its vendor with the helper
- [x] Parse its `expense_date` string to `datetime.date` using `date.fromisoformat()`
- [x] Add `(normalized_vendor, date_obj)` tuple to the set
- [x] Handle the case where `expense_date` might be missing or invalid (defensive: skip that claim)

### Step 3: Implement FIN-001 meal limit check
- [x] Extract `grade` and `amount` from the claim
- [x] Look up `grade` in `rules["meal_limit"]` dictionary
- [x] If grade not found, set `limit` to `None` and `passed` to `False`
- [x] If grade found, compare `amount <= limit`, set `passed` accordingly
- [x] Format the "checked" string with grade, amount, and limit (or "no limit known" if missing)
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "...", "passed": ...}`
- [x] Add to checks list

### Step 4: Implement FIN-003 deadline check
- [x] Parse claim's `expense_date` string to `date` object using `date.fromisoformat()`
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Extract `max_age_days` from `rules["max_age_days"]`
- [x] Check if `age_days <= max_age_days`, set `passed` accordingly
- [x] Format the "checked" string with expense date, today's date, and age in days
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Within deadline (30 days)", "checked": "...", "passed": ...}`
- [x] Add to checks list

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor using the helper function
- [x] Parse the claim's `expense_date` to a `date` object
- [x] Check if `(normalized_vendor, expense_date)` is in the duplicate set
- [x] Set `passed` to `False` if duplicate found, `True` otherwise
- [x] Format the "checked" string with vendor and expense date
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "...", "passed": ...}`
- [x] Add to checks list

### Step 6: Determine the decision and decided_by
- [x] Create variables for the results of each check: `fin001_passed`, `fin003_passed`, `fin008_passed`
- [x] Check refusal conditions first (in order of priority):
  - [x] If FIN-008 failed (duplicate), set `decision = "refused"`, `decided_by = "FIN-008"`
  - [x] Else if FIN-003 failed (deadline), set `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Check approval condition:
  - [x] If all three checks passed, set `decision = "approved"`, `decided_by = "AUTO-001"`
- [x] Otherwise (something unclear):
  - [x] Set `decision = "manager_review"`, `decided_by = ""`

### Step 7: Return the result dictionary
- [x] Build the result: `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] Return it

### Step 8: Handle edge cases defensively
- [x] Wrap date parsing in try-except to catch invalid date formats
- [x] If a date can't be parsed in earlier_claims, skip that claim (don't crash)
- [x] If the claim's expense_date can't be parsed, treat it as failing both FIN-003 and FIN-008
- [x] If amount or vendor is missing/invalid, let the checks fail naturally (manager_review)

### Step 9: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")`

## Verification After Coding

- [x] Run `uv run pytest tests/test_module4.py` - expect all 12 tests to pass
- [x] Run `uv run pytest` - expect all tests including earlier modules to pass
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - expect "Approved automatically (AUTO-001)"
- [x] Run `uv run check.py` - expect all PASS
