# Execution Plan: Module 2 - RAG over the Handbook

## Files to Change

### 1. `build_index.py` (modify - one function only)
Fill the body of `split_into_rules(text)` function. Everything else in this file stays as given.

**What changes:**
- Replace `raise NotImplementedError("Module 2: fill in split_into_rules()")` with implementation
- Use a regex pattern to find all rule headings in the cleaned markdown format: `### RULE-ID Title`
- Extract rule_id and title from each heading
- For each rule, extract text from end of its heading to start of next heading (or end of handbook for last rule)
- Build and return list of dicts with rule_id, title, text, and full_content fields

**What stays the same:**
- All imports
- HANDBOOK_URL, HANDBOOK_PATH, CHROMA_DATA_DIR, COLLECTION_NAME constants
- RULE_ID_PATTERN constant (used in docstring, not in our implementation since text is cleaned)
- All other functions: download_handbook(), clean_markdown(), embed_passages(), build_index(), main()
- Function signature and docstring

### 2. `handbook_search.py` (modify - two functions only)
Fill the body of `search(question)` and `found_rule_ids(reply, passages)` functions. Everything else stays as given.

**What changes in search():**
- Replace `raise NotImplementedError("Module 2: fill in search()")` with implementation
- Call embed_question() to get question vector
- Call open_collection() to get Chroma collection
- Query collection for TOP_K nearest neighbors
- Convert distances to scores (1 - distance, clamped to [0, 1])
- Build and return list of passage dicts with all required fields

**What changes in found_rule_ids():**
- Replace `raise NotImplementedError("Module 2: fill in found_rule_ids()")` with implementation
- Use RULE_ID regex to find all rule IDs mentioned in reply
- Build set of rule IDs from passages
- Filter reply's IDs to only those in the set
- Return filtered IDs in order of first mention, no duplicates

**What stays the same:**
- All imports
- Constants: PROJECT_FOLDER, CHROMA_DATA_DIR, COLLECTION_NAME, TOP_K, RULE_ID
- Helper functions: _fix_windows_stream_limit(), open_collection(), embed_question()
- Function signatures and docstrings

## Tests to Run

### Automated tests (from test_module2.py)
1. `test_the_handbook_splits_into_its_12_rules` - verifies 12 rules with valid IDs
2. `test_each_rule_has_its_id_title_and_text` - verifies FIN-001 structure and text boundaries
3. `test_the_closest_rule_comes_first` - verifies search ordering with fake index
4. `test_passages_are_best_first_with_all_their_fields` - verifies score range and fields
5. `test_only_rule_ids_the_search_found_are_kept` - verifies filtering with FIN-099
6. `test_a_made_up_rule_is_never_shown_as_a_source` - verifies end-to-end filtering through handler
7. `test_live_the_meal_question_finds_fin_001` - skipped unless RUN_LIVE=1 (uses real index)

### Integration tests
1. `uv run build_index.py` - builds index and prints "Rules indexed: 12"
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What does rule FIN-099 say?" --as E012` - should NOT cite FIN-099
4. `uv run check.py` - runs all setup checks

## What We Will NOT Do

1. **Not changing given code:** download_handbook(), clean_markdown(), embed_passages(), build_index() in build_index.py stay unchanged. open_collection(), embed_question(), _fix_windows_stream_limit() in handbook_search.py stay unchanged. handler.py, main.py, ui/, tests/test_module2.py all stay unchanged.

2. **Not changing constants:** RULE_ID_PATTERN in build_index.py (mentioned in docstring), TOP_K and RULE_ID in handbook_search.py remain as given.

3. **Not re-implementing Chroma or embeddings:** We use the given open_collection() and embed_question() functions that wrap ChromaDB and Gemini embedding API.

4. **Not adding caching:** Each search queries Chroma fresh. No caching layer for embeddings or search results.

5. **Not handling multi-language:** The handbook is English with some Hindi currency symbols (₹). No translation or multi-language support.

6. **Not optimizing TOP_K:** We use the given TOP_K = 5. No dynamic adjustment based on query or score thresholds.

7. **Not adding re-ranking:** Chroma's cosine similarity ordering is used directly. No additional re-ranking with a cross-encoder or other model.

8. **Not handling conversation history:** Module 2 searches based on the current question only. History integration comes in Module 3.

## Order of Work

1. Implement `split_into_rules()` in build_index.py
2. Run `uv run build_index.py` to verify it finds 12 rules and builds the index
3. Implement `search()` in handbook_search.py
4. Implement `found_rule_ids()` in handbook_search.py
5. Run `uv run pytest tests/test_module2.py` to verify all tests pass
6. Run `uv run ask.py "What is my meal limit?" --as E012` to test with real API and index
7. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` to verify FIN-099 filtering
8. Run `uv run check.py` to verify all integration checks pass
9. Review code to confirm no API key leaks and given code unchanged
