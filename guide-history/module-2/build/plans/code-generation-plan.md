# Code Generation Plan: Module 2 - RAG over the Handbook

## Implementation Steps

### Step 1: Implement split_into_rules() - Find all rule headings
- [x] Create regex pattern to match cleaned heading format: `r'### ([A-Z]+-\d{3}) (.+)'`
- [x] Use `re.finditer()` to find all heading matches in the text
- [x] Store each match's position (match.start()), rule_id (group 1), and title (group 2) in a list
- [x] This gives us the locations and metadata for all rules in handbook order

**Why this approach:** After clean_markdown() removes bold markers, headings are `### FIN-001 Meals` (not `### **FIN-001 Meals**`). We need the simpler pattern. Using finditer() gives us both the metadata (ID, title) and positions (where each rule starts) in one pass.

### Step 2: Implement split_into_rules() - Extract text for each rule
- [x] For each rule (by index), determine where its text starts (after its heading line) and ends (at next heading or end of text)
- [x] Find the newline after the heading: `text.find('\n', heading_position)`
- [x] Text start is the character after that newline
- [x] Text end is the start of the next heading (or len(text) for the last rule)
- [x] Extract substring: `text[text_start:text_end].strip()`

**Why this approach:** Each rule's text is everything between its heading and the next heading. Finding newline positions lets us precisely extract without accidentally including the heading itself or the next rule's heading.

### Step 3: Implement split_into_rules() - Build rule dictionaries and return
- [x] For each rule, create dict with rule_id, title, text (extracted and stripped)
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of all rule dicts in handbook order

**Why this structure:** The full_content format matches what the tests expect and what embed_passages() will embed. Including the rule_id and title in full_content helps the embedding capture both metadata and content.

### Step 4: Implement search() - Embed question and query collection
- [x] Call `question_vector = embed_question(question)` to get the question's embedding
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query collection: `results = collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Chroma returns a dict with 'ids', 'distances', 'metadatas', 'documents' keys, each containing lists

**Why this approach:** The given functions embed_question() and open_collection() abstract away the API details. Chroma's query() takes a list of query embeddings (we have one question) and returns TOP_K results ordered by distance (closest first).

### Step 5: Implement search() - Convert results to passage dicts with scores
- [x] Loop through results by index (0 to len(results['ids'][0]) - 1)
- [x] For each result, extract: rule_id, title, text, source from metadatas[0][i]
- [x] Extract distance from distances[0][i]
- [x] Calculate score: `max(0.0, min(1.0, 1 - distance))`
- [x] Build passage dict with all fields including score
- [x] Return list of passage dicts (already in best-first order from Chroma)

**Why this approach:** Chroma returns nested lists (outer list is for multiple queries, inner list is results per query). We have one query, so we use index [0] everywhere. The score formula `1 - distance` converts cosine distance (0 = identical, 2 = opposite) to similarity (1 = identical, -1 = opposite), and clamping ensures valid [0, 1] range.

### Step 6: Implement found_rule_ids() - Find rule IDs in reply
- [x] Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in the reply
- [x] This returns a list like ["FIN-001", "FIN-099", "FIN-001"]
- [x] The RULE_ID pattern `r"\b[A-Z]+-\d{3}\b"` matches word-bounded uppercase rule IDs

**Why this approach:** The RULE_ID regex is already defined in handbook_search.py for exactly this purpose. Word boundaries ensure we match "FIN-001" but not "AFIN-001X".

### Step 7: Implement found_rule_ids() - Build set of found IDs
- [x] Create set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- [x] This is the allowlist: only IDs the search actually returned

**Why this approach:** A set gives O(1) lookup for checking membership. This is the key to preventing hallucinated citations: if FIN-099 wasn't in the search results, it won't be in this set.

### Step 8: Implement found_rule_ids() - Filter and deduplicate
- [x] Create empty list for result: `result = []`
- [x] For each ID in the reply's mentioned IDs (in order):
  - If ID is in found_ids AND not already in result, append to result
- [x] Return result list

**Why this approach:** Processing in order preserves "order the reply first names them". Checking "not already in result" removes duplicates while keeping first mention. Checking "in found_ids" filters out hallucinated IDs.

### Step 9: Verify no changes to surrounding code
- [x] Confirm all imports unchanged in both files
- [x] Confirm all constants unchanged
- [x] Confirm all given functions unchanged
- [x] Confirm function signatures and docstrings unchanged
- [x] Confirm only the three function bodies have new code

## Code Structure Overview

### split_into_rules() structure
```python
def split_into_rules(text: str) -> list[dict]:
    """..."""  # UNCHANGED docstring
    
    # Find all rule headings with their positions
    heading_pattern = re.compile(r'### ([A-Z]+-\d{3}) (.+)')
    headings = []
    for match in heading_pattern.finditer(text):
        headings.append({
            'position': match.start(),
            'rule_id': match.group(1),
            'title': match.group(2).strip()
        })
    
    rules = []
    for i, heading in enumerate(headings):
        # Find where this rule's text starts (after the heading line)
        text_start = text.find('\n', heading['position']) + 1
        
        # Find where this rule's text ends (at next heading or end of text)
        if i + 1 < len(headings):
            text_end = headings[i + 1]['position']
        else:
            text_end = len(text)
        
        # Extract and clean the rule's text
        rule_text = text[text_start:text_end].strip()
        
        # Build the rule dict
        rules.append({
            'rule_id': heading['rule_id'],
            'title': heading['title'],
            'text': rule_text,
            'full_content': f"{heading['rule_id']} {heading['title']}\n\n{rule_text}"
        })
    
    return rules
```

### search() structure
```python
def search(question: str) -> List[dict]:
    """..."""  # UNCHANGED docstring
    
    # Get question embedding
    question_vector = embed_question(question)
    
    # Open Chroma collection
    collection = open_collection()
    
    # Query for TOP_K nearest neighbors
    results = collection.query(
        query_embeddings=[question_vector],
        n_results=TOP_K
    )
    
    # Build passage list with scores
    passages = []
    for i in range(len(results['ids'][0])):
        metadata = results['metadatas'][0][i]
        distance = results['distances'][0][i]
        score = max(0.0, min(1.0, 1.0 - distance))
        
        passages.append({
            'rule_id': metadata['rule_id'],
            'title': metadata['title'],
            'text': metadata['text'],
            'source': metadata['source'],
            'score': score
        })
    
    return passages
```

### found_rule_ids() structure
```python
def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    """..."""  # UNCHANGED docstring
    
    # Find all rule IDs mentioned in reply
    mentioned_ids = RULE_ID.findall(reply)
    
    # Build set of IDs the search actually found
    found_ids = {p["rule_id"] for p in passages}
    
    # Filter to found IDs, keeping first mention only, in order
    result = []
    for rule_id in mentioned_ids:
        if rule_id in found_ids and rule_id not in result:
            result.append(rule_id)
    
    return result
```

## Verification Before Moving to Next Stage

After implementing, verify:
1. Only three function bodies changed
2. No changes to imports, constants, or other functions
3. No API keys in code
4. Code matches the patterns shown above
