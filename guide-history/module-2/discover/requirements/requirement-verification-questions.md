# Requirement Verification Questions - Module 2

## Question 1: Handling markdown formatting in rule headings
The pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` expects headings like `### **FIN-001 Meals**`, but after cleaning, they become `### FIN-001 Meals` (bold markers removed). Should split_into_rules():

A. **Use the cleaned text** (recommended - clean_markdown() runs before split_into_rules(), removing the bold)  
B. Handle both formats (with and without bold)  
C. Only match the original format with bold markers  
D. Other (please describe)

**Recommendation:** A - The main() function calls clean_markdown() before split_into_rules(), so the text we receive has bold markers already removed. We should use a simpler pattern like `### ([A-Z]+-\d{3}) (.+)` that matches the cleaned format.

[Answer]: A

---

## Question 2: What to do when a rule ID appears multiple times in reply
If a reply mentions the same rule ID multiple times (e.g., "Per FIN-001, meals are limited. See FIN-001 for details."), should found_rule_ids():

A. **Return it once, at its first position** (recommended - avoid duplicate sources)  
B. Return it every time it appears  
C. Return it at the position where it has the most context  
D. Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them", which means first mention only. This prevents duplicate citations in the UI.

[Answer]: A

---

## Question 3: Handling scores outside 0-1 range
If Chroma returns a cosine distance greater than 1 or less than 0 (edge cases with floating point), should search():

A. **Clamp to [0, 1] range: max(0, min(1, score))** (recommended - ensures valid scores)  
B. Return the raw score as-is  
C. Raise an error  
D. Other (please describe)

**Recommendation:** A - The requirement says scores are "from 0 to 1" and to keep them "between 0 and 1". Clamping handles floating point edge cases gracefully.

[Answer]: A

---

## Question 4: Case sensitivity for rule IDs in found_rule_ids()
Should the function match rule IDs case-sensitively (FIN-001 vs fin-001)?

A. **Case-sensitive only** (recommended - all rule IDs are uppercase in the handbook)  
B. Case-insensitive  
C. Normalize both to uppercase before comparing  
D. Other (please describe)

**Recommendation:** A - The handbook uses only uppercase rule IDs (FIN-001, AUTO-001, etc.), and RULE_ID pattern in handbook_search.py is `[A-Z]+-\d{3}`. Gemini should follow this format in replies.

[Answer]: A

---

## Question 5: Empty or whitespace-only rule text
If a rule heading is found but its text is empty or only whitespace (edge case), should split_into_rules():

A. **Include it with empty string text** (recommended - preserve all rules, let downstream handle it)  
B. Skip that rule entirely  
C. Raise an error  
D. Other (please describe)

**Recommendation:** A - If the handbook has a heading, it's a rule. An empty text field lets us detect and handle the issue downstream rather than silently dropping rules.

[Answer]: A

---

## Question 6: Order of passages in search results
When Chroma returns passages, should search():

A. **Return them in Chroma's order** (recommended - Chroma orders by distance, so best match is first)  
B. Sort by score descending ourselves  
C. Leave order undefined  
D. Other (please describe)

**Recommendation:** A - Chroma's query() returns results ordered by distance (closest first). We just need to convert distance to score (1 - distance) and preserve that order.

[Answer]: A

---

## Assumptions

1. **Handbook structure is consistent**: Every rule has the format `### RULE-ID Title` followed by text. There are no nested headings within a rule, and no rules without headings.

2. **Rule IDs are unique**: No duplicate rule IDs in the handbook. Each FIN-001, FIN-003, etc. appears exactly once.

3. **Chroma returns valid results**: The collection's query() method returns results with 'ids', 'distances', 'metadatas', and 'documents' keys as documented in ChromaDB 1.5.9 API.

4. **Embedding model is consistent**: Both build_index.py and handbook_search.py use gemini-embedding-2 with the same dimensionality, so comparisons are valid.

5. **TOP_K is reasonable**: handbook_search.TOP_K = 5 is enough to find relevant passages. The handbook has 12 rules total, so asking for 5 is feasible.

6. **Passage metadata is complete**: Every passage stored in Chroma has rule_id, title, text, and source metadata fields.

7. **Cosine distance metric**: The collection uses "hnsw:space": "cosine" as set in build_index.py, so distances are cosine distances between 0 and 2 (we convert to similarity: 1 - distance).

8. **Text encoding is UTF-8**: All handbook files and Python source files use UTF-8 encoding, so rupee symbols (₹) and other special characters work correctly.
