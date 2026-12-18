# Requirements: Module 2 - RAG over the Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG) for FinnacleDesk: split the handbook into searchable rules, find the most relevant passages for a question using semantic search, and filter citations to show only rules the search actually found—so a made-up rule ID like FIN-099 never appears as a source.

## Functional Requirements

### FR1: Split handbook into individual rule passages
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of rule dictionaries, one per rule, in handbook order. Each rule has:
- `rule_id`: the rule identifier (e.g., "FIN-001", "AUTO-001")
- `title`: the rule title (e.g., "Meals")
- `text`: the rule's content from the end of its heading to the start of the next heading, with leading/trailing whitespace trimmed
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

The function matches headings in the cleaned format `### RULE-ID Title` (after clean_markdown() removes bold markers). A rule's text stops at the next heading, so no rule swallows the next one. If a rule has empty or whitespace-only text, it's included with an empty string.

**How tested:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` checks that the handbook produces exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has title "Meals", contains "2,500" in its text, doesn't include FIN-003's text (proving text stops at next heading), and has full_content starting with "FIN-001 Meals".

### FR2: Search for most relevant passages by semantic similarity
`search(question)` in `handbook_search.py` takes a question string and returns the TOP_K (5) most relevant handbook passages, ordered best-first by semantic similarity. Each passage is a dict with:
- `rule_id`, `title`, `text`, `source`: from the passage's metadata in Chroma
- `score`: relevance score from 0 to 1, calculated as `1 - cosine_distance` and clamped to [0, 1]

The function uses the given `embed_question(question)` to convert the question to a vector, and `open_collection()` to get the Chroma collection. It queries the collection for the TOP_K nearest neighbors and builds the result list in Chroma's order (which is already best-first by distance).

**How tested:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` uses a fake index where FIN-003's vector is closest to the fake question vector, and verifies FIN-003 comes first with a score above 0.99. `test_passages_are_best_first_with_all_their_fields` checks scores are sorted descending, all between 0 and 1, and each passage has all required fields.

### FR3: Filter cited rule IDs to only those the search found
`found_rule_ids(reply, passages)` in `handbook_search.py` takes Gemini's reply text and the search's passage list, and returns a list of rule IDs that:
1. Appear in the reply (matched by the RULE_ID pattern `[A-Z]+-\d{3}`)
2. Are in the passages list (the search actually found them)
3. Are in the order the reply first mentions them (duplicates removed)

This ensures only verified sources are shown in citations. A rule ID Gemini invents (like FIN-099) that wasn't in the search results never appears in the returned list.

**How tested:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` verifies that when passages contain FIN-001 and FIN-003, and the reply mentions FIN-099, FIN-001, and FIN-001 again, only ["FIN-001"] is returned (once, since it's first at that position). `test_a_made_up_rule_is_never_shown_as_a_source` uses handler.py to verify FIN-099 doesn't appear in citations when it's not in the search results.

## Guardrails

### G1: Rules never swallow each other
When splitting, each rule's text must stop at the next rule's heading. This prevents one rule from including another rule's content in its text field.

**How enforced:** `split_into_rules()` finds all headings first, then extracts text between consecutive heading positions. For the last rule, text runs from its heading to the end of the handbook.

**How tested:** `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text field doesn't contain "FIN-003", proving the text stopped before the next rule's heading.

### G2: Made-up rule IDs never shown as sources
Only rule IDs that the search actually found can appear in citations. If Gemini hallucinates a rule ID like FIN-099, it's filtered out before citations are shown to the user.

**How enforced:** `found_rule_ids()` builds a set of rule IDs from the passages parameter, then filters the reply's mentioned IDs to only those in the set.

**How tested:** `test_a_made_up_rule_is_never_shown_as_a_source` verifies that when handler.py receives a reply mentioning both FIN-001 (found) and FIN-099 (not found), only FIN-001 appears in the citations list. Success criterion #4 tests this with a live query.

### G3: Scores stay in valid range
Search scores must be between 0 (unrelated) and 1 (identical). This provides meaningful confidence levels to users and prevents invalid scores from breaking the UI or logic.

**How enforced:** `search()` calculates score as `max(0, min(1, 1 - distance))` to clamp to [0, 1] even if floating-point edge cases produce values slightly outside this range.

**How tested:** `test_passages_are_best_first_with_all_their_fields` checks `all(0.0 <= s <= 1.0 for s in scores)` to verify every score is in the valid range.

### G4: API keys stay in .env
Gemini API keys are read from environment variables only and never printed or logged.

**How enforced:** Code uses `os.getenv("GEMINI_API_KEY")` and has no print/log statements of the key. At Finish, `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for key patterns.

**How tested:** Manual review before commit ensures no keys in code. The key check command runs clean (no output).

### G5: Given code stays unchanged
Helper functions, download logic, embedding, and locked test files remain as given. Only the three specified functions are modified.

**How enforced:** Execution plan explicitly lists files that change (build_index.py split_into_rules, handbook_search.py search and found_rule_ids) and files that don't (all others).

**How tested:** Code review and git diff confirm only the three function bodies changed, not surrounding code or other files.
