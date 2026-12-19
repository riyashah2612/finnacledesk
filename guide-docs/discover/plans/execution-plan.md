# Execution Plan: Module 4 - Claim Decision in Code

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three rule checks (FIN-001, FIN-003, FIN-008) and decision logic. This is the only file that changes in this module.

**Changes:**
- Import `datetime.date` type for date parsing (already imported)
- Add helper function `_normalize_vendor()` to normalize vendor names (lowercase, punctuation removal, space collapsing)
- Build duplicate detection set from `earlier_claims` at function start
- Implement FIN-001: meal limit check with grade lookup
- Implement FIN-003: deadline check with date arithmetic
- Implement FIN-008: duplicate check using the pre-built set
- Collect all three checks into the checks list
- Determine decision and decided_by based on check results
- Return the result dictionary

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` cover all requirements:
- Approval when all three rules pass
- Meal limit edge cases (at limit, over limit, different grades, missing grade)
- Deadline edge cases (30 days passes, 31 days fails)
- Duplicate detection (same vendor and date, case and spacing variations)
- Priority of refusals (duplicate wins over deadline)
- Complete check trail with "checked" descriptions

I may add supplementary tests in a new file if I find additional edge cases worth testing, but the locked tests are sufficient for the requirements.

## Tests to Run

1. `uv run pytest tests/test_module4.py` - verify all 12 locked tests pass
2. `uv run pytest` - verify no regression in earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - end-to-end approval test
4. `uv run check.py` - code quality checks

## What I Will Not Do

- Change any given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`)
- Modify the locked test file `tests/test_module4.py`
- Add validation or error handling for malformed inputs beyond the edge cases in requirements (the calling code handles validation)
- Add logging or instrumentation (the function is pure)
- Add configuration or make the rules flexible (the rules come from the arguments)
- Optimize beyond the O(1) duplicate lookup requirement (premature optimization)

## Scope

One unit of work: implement `decide_claim()` with approximately 60-80 lines of code including the helper function, three rule checks, decision logic, and return statement.
