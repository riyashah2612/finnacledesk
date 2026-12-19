# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or flag for manager review expense claims using three financial rules. The decision logic runs in pure Python with no AI calls, database access, or file I/O, making it impossible to fool with manipulated receipt text.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by employee grade
Check the claim amount against the meal limit for the employee's grade from the rules dictionary. A claim at or under the limit passes this check; a claim over the limit fails. If the grade has no limit in the rules (for example grade "4" or empty string), the check fails.

**Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`

### FR2: Apply FIN-003 deadline (30 days)
Check the expense date against today's date. An expense at most 30 days old passes (30 days passes, 31 days fails). Compare dates as `datetime.date` objects, never as strings. The age in days is calculated as `(today - expense_date).days`.

**Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`

### FR3: Apply FIN-008 duplicate detection
Check if any earlier claim has the same vendor and expense date. Build a set of (normalized_vendor, date) pairs once from `earlier_claims` for fast lookup. Normalize vendors by removing punctuation, converting to lowercase, and collapsing runs of spaces to one space, so "Cafe-Aroma", "CAFE AROMA", and "Cafe  Aroma" all match.

**Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`

### FR4: Return the correct decision
- Return `"refused"` with `decided_by` "FIN-008" if duplicate, else "FIN-003" if past deadline (refusals take priority in that order)
- Return `"approved"` with `decided_by` "AUTO-001" only if all three checks pass
- Return `"manager_review"` with `decided_by` "" for anything not clearly fine (over limit, no known limit, or any edge case)

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_a_duplicate_wins_over_the_deadline()`

### FR5: Return complete check trail
Return all three checks every time, each with `rule_id`, `name`, `checked` (human-readable description of what was compared), and `passed` (boolean). This creates a complete audit trail regardless of the decision.

**Test:** `test_each_check_says_what_was_compared()`

## Guardrails

### G1: Pure function - no external dependencies
`decide_claim()` must not call AI models, read files, query databases, or check the system clock. All inputs arrive as arguments. This makes the function deterministic (same inputs always produce the same output), easy to test, and impossible to fool with prompt injection or manipulated data.

**Enforcement:** The function signature accepts only four arguments. No imports of database, file I/O, HTTP, or AI client libraries. The tests run with no API key, no database, and no files.

**Test:** All tests in `test_module4.py` pass with no environment setup beyond the Python interpreter.

### G2: Conservative approval - anything unclear goes to manager
A claim is approved only when all three rules pass with certainty. Missing grade, edge cases like negative amounts or future dates, or any other unexpected condition sends the claim to `manager_review`, never to `approved`. This ensures humans review anything the code cannot clearly approve.

**Enforcement:** The decision logic has three branches: refuse if a refusal rule fails, approve only if all three checks pass, manager_review otherwise. No fourth outcome exists.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager()`

### G3: Efficient duplicate detection
Build the duplicate lookup set once at the start, not inside a loop. Each duplicate check is then O(1) regardless of how many earlier claims exist, so the function scales to employees with hundreds of claims.

**Enforcement:** Use a Python set or dict comprehension before the duplicate check. The check itself is a single `in` operation.

**Test:** No specific performance test, but code review confirms one set is built, then used for lookup.

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module4.py` - all 12 locked tests must pass, covering approval, refusal, manager review, edge cases, and audit trail completeness.

2. **Regression tests:** Run `uv run pytest` - all earlier modules' tests (Module 1-3) must still pass.

3. **End-to-end test:** Run `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - the claim (₹1,800 meal for grade 3 employee, 1 day old, no duplicate) must be approved automatically with AUTO-001.

4. **Code quality:** Run `uv run check.py` - all lines must pass the project's quality checks.
