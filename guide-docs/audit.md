# G.U.I.D.E. Audit Trail: Module 5

## Start, 2026-12-20T11:11:39Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the given code (links.py, approvals.py, approval_pages.py, tests/test_module5.py) and the module checklist. Created guide-state.md and audit.md.

**Decision:** Starting Module 5. Moving to Requirements stage.

## Requirements (Discover), 2026-12-20T11:47:47Z
**Student said:** "I've answered all the questions. Please continue."

**Done:** Reviewed answers (all A, matching recommendations). Wrote requirements.md covering five functional requirements (sign, make_token, check_token structure/signature/expiry, record_decision) and four guardrails (tamper detection, timing-attack resistance, first-click-wins integrity, key confidentiality).

**Decision:** Requirements ready for approval.

## Requirements Approval, 2026-12-20T11:50:04Z
**Student said:** "Approved, please continue"

**Done:** Requirements approved.

**Decision:** Moving to Execution plan stage.

## Execution Plan (Discover), 2026-12-20T11:51:17Z
**Student said:** "continue"

**Done:** Wrote execution-plan.md listing the four functions in dependency order (sign, make_token, check_token, record_decision), progressive testing after each function, and explicit "will not do" list.

**Decision:** Execution plan approved. Moving to Code generation plan stage.

## Code Generation Plan (Build), 2026-12-20T11:52:34Z
**Student said:** "continue"

**Done:** Wrote code-generation-plan.md with 11 steps: imports, then each function broken into substeps (sign with HMAC, make_token assembling parts, check_token in 4 parts for validation/signature/expiry, record_decision with guarded UPDATE), progressive tests, full suite, integration tests.

**Decision:** Code generation plan approved. Moving to implementation.

## Code and Test Run (Build), 2026-12-20T11:58:47Z
**Student said:** "continue"

**Done:** Implemented all four functions in links.py: sign() uses HMAC-SHA256, make_token() assembles the four-part token, check_token() validates structure/claim_id/decision/expiry/signature using regex patterns and hmac.compare_digest(), record_decision() uses one guarded UPDATE with status check in WHERE clause. Ran all tests.

**Decision:** All tests pass. Ready for student to run done checks.

## Finish (Deploy), 2026-12-20T12:08:44Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 5: the manager decides"."

**Done:** Updated audit.md with Finish entry. All four functions implemented in links.py: HMAC-SHA256 signatures, token assembly/validation with timing-attack protection, first-click-wins via guarded UPDATE. All tests pass (9/9 module tests, 59/59 total, check.py 9/9). Integration tests verified: waiting claim shown, approve link works once, second click rejected. Ready to commit.

**Decision:** Preparing to stage files and check for keys before commit.
