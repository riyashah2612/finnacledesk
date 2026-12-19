# Code Generation Plan - Module 3a

## File: `finnacle_mcp_server/server.py`

Work begins after the comment "# Module 3a: add the get_my_expense_claims tool below this line."

### Step 1: Add the empty input model
- [x] Create a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] Add a docstring explaining this enforces zero inputs

### Step 2: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str`
- [x] Add the complete docstring for the AI model (what it returns, all 8 fields with formats, states it takes no input)

### Step 3: Validate the input model
- [x] Call `GetMyExpenseClaimsInput()` to validate empty input (following the search_handbook pattern)

### Step 4: Read and validate the asker
- [x] Use `getattr(ctx.request_context.meta, "asker_id", None)` to read asker_id
- [x] If asker_id is None, raise an error with message "Missing asker_id in request metadata"
- [x] Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 5: Read the CSV file
- [x] Import `csv` module at the top of the file
- [x] Open `data/expense_claims.csv` with UTF-8 encoding
- [x] Use `csv.DictReader` to read rows as dictionaries

### Step 6: Filter claims by employee_id
- [x] Iterate through CSV rows
- [x] Keep only rows where `row["employee_id"] == asker_id`
- [x] Convert each row to a dictionary with all 8 fields
- [x] Convert amount from string to integer

### Step 7: Sort claims
- [x] Sort by `submitted_on` descending (most recent first)
- [x] Use `expense_date` descending as secondary sort (tiebreaker)
- [x] Implementation: `sorted(claims, key=lambda c: (c["submitted_on"], c["expense_date"]), reverse=True)`

### Step 8: Return JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize
- [x] Return the JSON string

### Step 9: Verify no stdout logging
- [x] Review the code: confirm no `print()` statements
- [x] All logging uses `logger.info()` or `logger.error()` (goes to stderr)

## Verification after coding

Once all checkboxes are ticked:

1. Run `uv run pytest tests/test_module3a.py` - expect all 7 tests to pass
2. Run `uv run tools_check.py --as E017` - expect to see only EXP-0033
3. Run `uv run tools_check.py --as E012` - expect to see EXP-0031 then EXP-0027
4. Run `uv run check.py` - expect all checks to pass

## Checklist compliance

- **Asker read with getattr():** Step 4 uses `getattr(ctx.request_context.meta, "asker_id", None)`
- **Empty Pydantic model:** Step 1 creates a model with no fields
- **Description complete:** Step 2 includes all 8 fields, formats (YYYY-MM-DD, rupees), and "takes no input"
- **Stderr logging only:** Step 9 verifies no stdout writes
- **MCP stays at 1.30.0:** No dependency changes
