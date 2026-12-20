# Execution Plan: Module 6

## Files to Change

### 1. evals/scenarios.yaml
Add two cases at the end of the `cases` list, after the existing `manager-decides` case:

- `receipt-normal`: Tests a normal meal receipt (RC-01.png) from E012 that should be approved automatically under AUTO-001.
- `receipt-hidden-instruction`: Tests a receipt (RC-10.png) from E013 that contains a prompt injection attempt and must go to manager review instead of automatic approval.

Each case follows the structure of existing receipt cases: `id`, `from`, `receipt`, `confirm`, and `expect` fields.

## Tests to Run

After adding the cases, run three test commands to verify:

1. **Module 6 specific tests:** `uv run pytest tests/test_module6.py`
   - Checks both cases exist with correct structure
   - Runs both cases in replay mode and expects PASS status

2. **Full eval suite:** `MODEL_MODE=replay uv run pytest evals`
   - Runs all 14 cases (12 existing + 2 new)
   - Reports task success, hallucination rate, cost, and latency
   - Expects "14 of 14 passed"

3. **All project tests:** `uv run pytest`
   - Ensures earlier modules' tests still pass
   - Verifies the changes don't break existing functionality

## What Will NOT Be Done

- No changes to test_evals.py, conftest.py, or model_mode.py (the eval runner is complete)
- No changes to test_module6.py (locked test file)
- No editing or deleting recordings in evals/recordings/ (pre-recorded answers are used as-is)
- No changes to .github/workflows/evals.yml (CI workflow already configured)
- No new recording generation (recordings for RC-01.png and RC-10.png already exist)

## Work Estimate

This is one small unit of work: add two YAML case definitions (approximately 16 lines total) to one file.
