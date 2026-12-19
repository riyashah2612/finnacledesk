# Requirement Verification Questions - Module 3a

## Question 1: Sorting for claims on the same submission date
When an employee has multiple claims submitted on the same date, how should they be ordered?

A. By claim_id alphabetically (EXP-0027 before EXP-0031) [RECOMMENDED - stable and predictable]
B. By expense_date (most recent expense first)
C. By amount (highest first)
D. The order doesn't matter as long as same-date submissions stay together
E. Other (please describe)

**Why I recommend A:** The test expects `["EXP-0031", "EXP-0027"]` for E012, both submitted 2026-11-21 and 2026-12-02. EXP-0031 was submitted later (2026-12-02), so sorting by submitted_on descending, then claim_id ascending as a tiebreaker gives a predictable order.

[Answer]: B

---

## Question 2: Error message when no asker_id in meta
What should the error message say when there's no asker_id?

A. "Missing asker_id in request metadata" [RECOMMENDED - specific and clear]
B. "Unauthorized: no asker identified"
C. "Cannot identify who is asking"
D. "Authentication required"
E. Other (please describe)

**Why I recommend A:** The test checks for the word "asker" in lowercase in the error message. Option A is technical but clear about what's missing.

[Answer]: A

---

## Question 3: Return format for dates
The rules say dates should be YYYY-MM-DD. Should the tool:

A. Return dates as strings in YYYY-MM-DD format [RECOMMENDED - matches the CSV and tests]
B. Return dates as ISO 8601 strings with time (YYYY-MM-DDTHH:MM:SSZ)
C. Return dates as timestamps (seconds since epoch)
D. Return dates as objects with year/month/day fields
E. Other (please describe)

**Why I recommend A:** The test expects `claim["expense_date"] == "2026-12-07"` as a string. The CSV has dates in YYYY-MM-DD format already.

[Answer]: A

---

## Question 4: Fields to include in each claim
The CSV has these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should the tool return:

A. All fields from the CSV [RECOMMENDED - complete information]
B. All fields except decided_by (internal administrative detail)
C. Only the fields the test checks (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on)
D. All fields plus calculated fields like days_since_submission
E. Other (please describe)

**Why I recommend A:** The test checks for eight specific fields including decided_by. Returning all fields gives the AI model complete information to answer questions.

[Answer]: A

---

## Question 5: Handling of empty or malformed CSV rows
If the CSV has a row with missing or invalid data, should the tool:

A. Skip that row and continue with valid rows [RECOMMENDED - defensive]
B. Raise an error and refuse to return any claims
C. Return the row with None for missing fields
D. Log a warning and skip the row
E. Other (please describe)

**Why I recommend A:** The data is synthetic and clean for this module, but skipping invalid rows makes the tool robust. Log to stderr if needed.

[Answer]: A

---

## Question 6: CSV file location
The CSV is at `data/expense_claims.csv`. Should the path be:

A. Relative to the project root (data/expense_claims.csv) [RECOMMENDED - matches the existing pattern]
B. Absolute path determined at runtime
C. Configurable via environment variable
D. Relative to the server.py file
E. Other (please describe)

**Why I recommend A:** The handbook_search tool likely uses relative paths. The MCP server runs with cwd set to the project folder (see mcp_runtime.py line 51: `cwd=str(PROJECT_FOLDER)`).

[Answer]: A

---

## Assumptions

I'm assuming these are correct. Please confirm or correct:

1. **CSV format is fixed:** The expense_claims.csv structure won't change during the module. The fields and their order are stable.

2. **Employee IDs are case-sensitive:** "E017" and "e017" are different. The CSV and tests use uppercase E-prefixed IDs.

3. **Unknown employee gets empty list:** If asker_id is "E999" (not in employees.csv), return `[]`, not an error. The test `test_an_unknown_employee_gets_no_claims` confirms this.

4. **Amount is in rupees as integer:** The CSV shows amounts like 650, 900, 1840. These are whole rupees, not paise, and the tool's description should state "amounts in rupees."

5. **No pagination needed:** Return all claims for the employee, no limit. The test data has at most 2 claims per employee.

Please provide your answers above and confirm or correct these assumptions.
