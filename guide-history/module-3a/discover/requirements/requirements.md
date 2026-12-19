# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, newest first. This is the desk's first tool for private data. The tool enforces the critical security rule: an employee must never see another employee's claims.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims where `employee_id` matches the asker, and no others. The asker's ID comes from `ctx.request_context.meta.asker_id`, set by the desk's MCP runtime, never from the AI model's arguments.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes. E017 sees only EXP-0033.

### FR2: Sort claims newest first
Claims are sorted by `submitted_on` descending (most recent submission first), with `expense_date` descending (most recent expense first) as the tiebreaker for claims submitted on the same date.

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes. E012's claims come as `["EXP-0031", "EXP-0027"]`.

### FR3: Return complete claim data
Each claim includes all eight CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (in rupees), `status`, `decided_by`, and `submitted_on`. Dates are strings in YYYY-MM-DD format.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes. The claim has all eight fields, and `expense_date` is "2026-12-07".

### FR4: Accept no inputs
The tool has no input parameters. The input schema has no properties. This prevents the AI model from naming an employee.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes. The tool's `inputSchema.properties` is empty.

### FR5: Handle unknown employees gracefully
If the asker_id is not in the CSV (for example "E999"), return an empty list `[]`, not an error.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes.

## Guardrails

### GR1: Asker ID must come from the system
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If `asker_id` is `None`, the tool raises an error with the word "asker" in the message.

**How enforced:** The tool's Pydantic input model has no fields. The only way to identify the asker is through `ctx.request_context.meta`, which the desk sets and the model never sees.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes. A call with no meta fails with an error mentioning "asker".

### GR2: Never log to standard output
The MCP server communicates with the desk over stdout. Any print to stdout breaks the connection. All logging goes to stderr only.

**How enforced:** Use `logger.info()` and `logger.error()` (configured to stderr in the existing server), never `print()`.

**Test:** Visual inspection during development. If the server prints to stdout, `uv run tools_check.py` will fail with a connection error.

### GR3: Preserve library versions
The tool uses `mcp` 1.30.0 as pinned in `pyproject.toml`. No dependency changes.

**How enforced:** No changes to `pyproject.toml`.

**Test:** `git diff pyproject.toml` shows no changes.

## Tool Description for the AI Model

The tool's docstring (which the AI model reads) will state:

> Get the expense claims of the employee who is asking.
>
> Takes no input. The desk identifies who is asking.
>
> Returns: a JSON list of expense claims, newest submission first. Each claim has:
> - claim_id (string, for example "EXP-0033")
> - employee_id (string, for example "E017")
> - expense_date (string, YYYY-MM-DD format)
> - vendor (string)
> - category (string, for example "meal" or "local_conveyance")
> - amount (number, in rupees)
> - status (string, for example "pending" or "approved")
> - decided_by (string or empty, the approver ID)
> - submitted_on (string, YYYY-MM-DD format)

## Out of Scope

- Filtering claims by status, date range, or category (the tool returns all)
- Pagination (the test data has at most 2 claims per employee)
- Caching claims across calls
- Validating that the asker_id exists in employees.csv (unknown employees get an empty list)

---

**Word count:** Approximately 580 words (the goal was 300 for a small piece, but this module has detailed security requirements that need explicit statement).
