# Requirement Verification Questions - Module 4

## Questions

### 1. Date comparison for the 30-day rule (FIN-003)
When checking if an expense is at most 30 days old, should the expense_date itself count as day zero or day one?

For example, if today is 2026-12-09 and the expense is 2026-11-09, is that 30 days (passes) or 31 days (fails)?

**Options:**
- A) Day zero: the expense date itself counts as day zero, so the difference is 30 days and it passes
- B) Day one: the expense date counts as day one, so the difference is 31 days and it fails
- C) **Inclusive count: 30 days means expenses from the last 30 days including today pass, so 2026-11-09 passes (recommended - matches the test expectation and business practice)**
- D) Other (please describe)

**Recommendation:** Option C. The test `test_thirty_days_old_passes()` expects 2026-11-09 to pass when today is 2026-12-09, which is exactly 30 days apart. This means we check `(today - expense_date).days <= 30`.

[Answer]: C

### 2. Vendor matching for duplicates (FIN-008)
Should the vendor normalization remove all punctuation, or only normalize spaces and case?

For example, should "Cafe-Aroma" match "Cafe Aroma"?

**Options:**
- A) Normalize spaces and case only: "Cafe-Aroma" and "Cafe Aroma" are different vendors
- B) **Also remove/normalize punctuation: treat "Cafe-Aroma" and "Cafe Aroma" as the same (recommended - more conservative duplicate detection)**
- C) Also handle common abbreviations: "Cafe" matches "Café", "Co." matches "Company"
- D) Other (please describe)

**Recommendation:** Option A. The docstring says "ignoring capitals and extra spaces" only. The test uses "CAFE AROMA" vs "Cafe  Aroma" (different spacing and case), not punctuation differences. Keep it simple and match the specification exactly.

[Answer]: B

### 3. Order of rule checks
The docstring says "The three rules, in this order" and lists FIN-001, FIN-003, FIN-008. Should we:

**Options:**
- A) **Check all three rules every time and report all results (recommended - gives complete information for the audit trail)**
- B) Stop at the first failure and return immediately
- C) Stop after FIN-003 or FIN-008 failure (since those are refusals) but check all rules for manager_review cases
- D) Other (please describe)

**Recommendation:** Option A. The test `test_each_check_says_what_was_compared()` expects all three checks in the result, and `test_a_duplicate_wins_over_the_deadline()` shows we report FIN-008 when both fail. We always run all three checks and use the order to decide which decided_by to report.

[Answer]: A

### 4. Handling edge cases in claim data
If the claim has unusual data (empty vendor, negative amount, future expense_date), should decide_claim():

**Options:**
- A) Raise an exception - invalid data is a programming error
- B) **Return manager_review - treat unexpected data as requiring human review (recommended - defensive and safe)**
- C) Refuse with a specific error code
- D) Other (please describe)

**Recommendation:** Option B. The function is pure and shouldn't raise exceptions for data issues. Anything not clearly fine goes to manager_review. However, the tests use clean data, so this is defensive coding only.

[Answer]: B

### 5. Missing grade in the meal limit rules
If the employee's grade is not in the rules dictionary (for example, grade "4" or empty string ""), should we:

**Options:**
- A) **Send to manager_review with FIN-001 marked as not passed (recommended - matches test expectation and "anything not clearly fine" rule)**
- B) Refuse the claim
- C) Skip the meal limit check and only apply the other two rules
- D) Other (please describe)

**Recommendation:** Option A. The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` confirms this. The check fails (passed=False) and the decision is manager_review.

[Answer]: A

### 6. The "checked" field format
Each check needs a "checked" field describing what was compared. Should this be:

**Options:**
- A) **A human-readable sentence or phrase explaining the comparison (recommended - matches the test and provides useful audit information)**
- B) Just the values compared, like "2500 <= 2500"
- C) A structured format like "amount: 2500, limit: 2500"
- D) Other (please describe)

**Recommendation:** Option A. The test `test_each_check_says_what_was_compared()` just checks that `check["checked"]` is truthy (not empty) and is a string. Human-readable text is most useful for the audit trail that employees and managers will read.

[Answer]: A

---

## Assumptions

1. **Date format in claims**: The `expense_date` field arrives as a string in YYYY-MM-DD format (ISO 8601), which I'll parse to `datetime.date` for comparison. This matches the test data.

2. **Amount data type**: The `amount` field arrives as a number (int or float), not a string. This matches the docstring and test data.

3. **Rules dictionary structure**: The rules dict has exactly the shape shown in the tests: `{"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}`. Grades are strings, limits are floats, max_age_days is an int.

4. **Earlier claims format**: Each claim in `earlier_claims` has at least "vendor" and "expense_date" fields. Other fields may be present but aren't needed for duplicate detection.

5. **Pure function contract**: `decide_claim()` has no side effects and returns the same result for the same inputs. It doesn't modify its arguments.

6. **Vendor normalization is case-folding and space-collapsing only**: Following the docstring exactly - convert to lower case, strip leading/trailing spaces, and collapse runs of spaces to one space. No other transformations.

7. **The result structure**: The return dictionary always has "decision", "decided_by", and "checks" keys. "checks" is a list of dicts, each with "rule_id", "name", "checked", and "passed".

8. **Priority of refusals**: When multiple rules fail, FIN-008 (duplicate) takes priority over FIN-003 (deadline) for the decided_by field, as shown in the test `test_a_duplicate_wins_over_the_deadline()`.
