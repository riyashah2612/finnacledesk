# Execution Plan - Module 3a

## Files to change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes.

**What to add:**
- An empty Pydantic input model (no fields) to enforce zero inputs
- The `@mcp.tool()` decorated function `get_my_expense_claims` with:
  - A `ctx: Context` parameter to access request metadata
  - Logic to read `asker_id` from `ctx.request_context.meta`
  - Error handling if no asker_id is present
  - CSV reading from `data/expense_claims.csv`
  - Filtering by the asker's employee_id
  - Sorting by submitted_on descending, then expense_date descending
  - JSON serialization of the result
- Logging to stderr using the existing logger

**What stays the same:**
- The existing `search_handbook` tool and its input model
- The module imports and FastMCP initialization
- The `asker_id_from()` helper function

## Tests to run

### 1. Module 3a tests
`uv run pytest tests/test_module3a.py` - all 7 tests must pass:
- `test_the_tool_exists` - the tool is registered
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims are ordered correctly
- `test_each_claim_has_the_described_fields` - all 8 fields present
- `test_the_tool_takes_no_inputs` - input schema has no properties
- `test_a_call_with_no_asker_is_refused` - error when no asker_id
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

### 2. Manual tool checks
- `uv run tools_check.py --as E017` - should list only EXP-0033
- `uv run tools_check.py --as E012` - should list EXP-0031 then EXP-0027
- `uv run tools_check.py --as E999` - should return empty list

### 3. System validation
`uv run check.py` - all checks must pass (no regression in existing functionality)

## What we will NOT do

- **No changes to `mcp_runtime.py`** - it already handles meta correctly
- **No changes to `tests/test_module3a.py`** - the test file is locked
- **No changes to the CSV files** - data is given
- **No changes to `pyproject.toml`** - dependencies are already correct
- **No handler integration yet** - that's module 3b (the agent that calls this tool)
- **No validation of employee_id against employees.csv** - unknown employees simply get an empty list
- **No claim filtering UI or parameters** - the tool returns all claims for the asker

## Order of work

1. Write the empty Pydantic input model
2. Write the tool function with the docstring (description for the AI model)
3. Implement asker_id extraction and validation
4. Implement CSV reading and parsing
5. Implement filtering by employee_id
6. Implement sorting (submitted_on desc, then expense_date desc)
7. Return JSON with all 8 fields per claim
8. Run tests and verify

## Estimated scope

One unit of work: a single tool function (approximately 40-60 lines including docstring and error handling) added to one file.
