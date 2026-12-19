"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name for duplicate detection.
    
    Converts to lowercase, replaces punctuation with spaces, collapses multiple
    spaces to one, and strips leading/trailing spaces. This makes "Cafe-Aroma",
    "CAFE AROMA", and "Cafe  Aroma" all match as the same vendor.
    """
    # Replace punctuation with spaces
    no_punct = re.sub(r'[^\w\s]', ' ', vendor)
    # Collapse multiple spaces to one
    collapsed = re.sub(r'\s+', ' ', no_punct)
    # Lowercase and strip
    return collapsed.lower().strip()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Build the duplicate detection set
    duplicate_set = set()
    for earlier in earlier_claims:
        try:
            normalized_vendor = _normalize_vendor(earlier.get("vendor", ""))
            earlier_date = date.fromisoformat(earlier["expense_date"])
            duplicate_set.add((normalized_vendor, earlier_date))
        except (KeyError, ValueError, TypeError):
            # Skip claims with missing or invalid dates
            pass
    
    checks = []
    
    # Step 3: Implement FIN-001 meal limit check
    grade = claim.get("grade", "")
    amount = claim.get("amount", 0)
    meal_limits = rules.get("meal_limit", {})
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        checked_msg = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    else:
        limit = None
        fin001_passed = False
        checked_msg = f"Grade {grade!r} has no known meal limit"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })
    
    # Step 4: Implement FIN-003 deadline check
    try:
        expense_date = date.fromisoformat(claim["expense_date"])
        age_days = (today - expense_date).days
        max_age_days = rules.get("max_age_days", 30)
        fin003_passed = age_days <= max_age_days
        checked_msg = f"Expense date {expense_date} is {age_days} days old (limit: {max_age_days} days)"
    except (KeyError, ValueError, TypeError):
        # Invalid or missing date
        expense_date = None
        fin003_passed = False
        checked_msg = "Invalid or missing expense date"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within deadline (30 days)",
        "checked": checked_msg,
        "passed": fin003_passed
    })
    
    # Step 5: Implement FIN-008 duplicate check
    if expense_date:
        normalized_vendor = _normalize_vendor(claim.get("vendor", ""))
        is_duplicate = (normalized_vendor, expense_date) in duplicate_set
        fin008_passed = not is_duplicate
        checked_msg = f"Vendor '{claim.get('vendor', '')}' on {expense_date}: {'duplicate found' if is_duplicate else 'no duplicate'}"
    else:
        # Can't check for duplicates without a valid date
        fin008_passed = False
        checked_msg = "Cannot check for duplicates without valid expense date"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": checked_msg,
        "passed": fin008_passed
    })
    
    # Step 6: Determine the decision and decided_by
    # Check refusal conditions first (in priority order)
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # Something unclear (e.g., over limit, no limit known)
        decision = "manager_review"
        decided_by = ""
    
    # Step 7: Return the result dictionary
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
