"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input model for get_my_expense_claims. Has no fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. The desk identifies who is asking.

    Returns: a JSON list of expense claims, newest submission first. Each claim has:
    - claim_id (string, for example "EXP-0033")
    - employee_id (string, for example "E017")
    - expense_date (string, YYYY-MM-DD format)
    - vendor (string)
    - category (string, for example "meal" or "local_conveyance")
    - amount (number, in rupees)
    - status (string, for example "pending" or "approved")
    - decided_by (string or empty, the approver ID)
    - submitted_on (string, YYYY-MM-DD format)
    """
    # Step 3: Validate empty input
    GetMyExpenseClaimsInput()
    
    # Step 4: Read and validate the asker
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("Missing asker_id in request metadata")
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5 & 6: Read CSV and filter claims by employee_id
    claims = []
    with open("data/expense_claims.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claim = {
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": int(row["amount"]),
                    "status": row["status"],
                    "decided_by": row["decided_by"],
                    "submitted_on": row["submitted_on"],
                }
                claims.append(claim)
    
    # Step 7: Sort by submitted_on descending, then expense_date descending
    claims.sort(key=lambda c: (c["submitted_on"], c["expense_date"]), reverse=True)
    
    # Step 8: Return JSON
    return json.dumps(claims, ensure_ascii=False)
