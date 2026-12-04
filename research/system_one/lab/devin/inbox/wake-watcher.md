# A small model wakes the agent when a document triggers a duty

NOT PASSED: needs the lead

Model swe-2-1-medium, reviewed by swe-2-flash-medium, 90 min. Files: python/orderguard_guard/wake.py, python/tests/guard/test_wake.py

## Open problems
- {'file': 'python/orderguard_guard/wake.py', 'what': 'In Watcher._wake (line ~299), when the model\'s match entry has no usable \'fact\' field, the code falls back to `doc["title"] or duty.get("when")`, and that fallback string becomes the repeat-suppression key via _fact_key. Two unrelated documents that share a title therefore collide: the second wake is silently dropped as a \'repeat\' even though it reports a different fact.', 'input': 'duties=[{"id":"guide","when":"guidance changes","do":"tell"}]; model returns matches with no \'fact\' key; read() gets doc(\'a\',\'Earnings Release\',\'cut guidance 50%\',...) then doc(\'b\',\'Earnings Release\',\'raised guidance 80%\',...) two days later for the same duty/holding.', 'happens': "Verified: only 'a' wakes; 'b' returns no Wake at all (not unread, just gone) because _seen key (guide, holding, 'earnings release') matches. Worse, untitled documents fall back to the duty's 'when' text, so EVERY document for that duty+holding collapses to one repeat key and everything within the sliding 5-day window after the first wake is silently suppressed. This loses exactly the wakes the product exists to deliver."}
- {'file': 'python/orderguard_guard/wake.py', 'what': "authority() does not recognise the most common wire-service labels: 'AP', 'AFP', 'WSJ', 'DJ' all score 0 (unknown, below press) even though 'associated press', 'ap news' and 'dow jones' are in the press list. A fact first woken from an 'AP' document can then be woken again from a 'press' document of the same fact within 5 days, because rank 1 > rank 0 bypasses repeat suppression.", 'input': "Same duty/holding/fact; read doc A with source='AP' at 2026-03-01, then doc B with source='press' at 2026-03-02.", 'happens': "Verified: both documents produce Wakes (['a'] then ['b']) — a duplicate wake the repeat window was supposed to suppress. Conversely 'press' then 'AP' is suppressed, so the misclassification is asymmetric. This is a real way the repeat limit is loosened for the most common real-world source labels."}

## Devin's summary
n I’ll fix the underlying state anchoring, ledger identity, and prompt-trust boundary rather than special-casing the examples.

The four regressions now fail on the old code and pass with the fix. I’m checking the rest of the guard/MCP/autonomy surface next; after that I’ll do one final review for restart-state compatibility and edge cases around authority escalation.

Implemented. All four reported problems were real.

### Changed

- `open_duties()` now includes the normalized fact in the ledger item identity, so two distinct facts from the same document/duty/holding open two obligations while exact repeats still dedupe. [wake.py:384-399](file:///private/tmp/claude-501/devin/ws/wake-watcher/python/orderguard_guard/wake.py)
- Repeat suppression now keeps a persistent, monotonic `anchor` for each seen fact instead of moving backwards when documents arrive out of date order. Legacy state without an anchor is migrated; malformed anchors are rejected. [wake.py:293-328](file:///private/tmp/claude-501/devin/ws/wake-watcher/python/orderguard_guard/wake.py)
- When the prior document was undated, a dated repeat is compared against the prior wake time rather than wall-clock “now”. [wake.py:317-328](file:///private/tmp/claude-501/devin/ws/wake-watcher/python/orderguard_guard/wake.py)
- Model-relayed facts no longer re-enter later prompts. Trusted prompt context now contains only the owner’s duties and trusted holdings; repeat facts remain local code-side state. [wake.py:258-275](file:///private/tmp/claude-501/devin/ws/wake-watcher/python/orderguard_guard/wake.py)
- Added regressions for all four defects, including restart persistence and malformed/migrated anchor state. [test_wake.py:340-419](file:///private/tmp/claude-501/devin/ws/wake-watcher/python/tests/guard/test_wake.py)

### Verification

- `python/tests/guard/test_wake.py`: **29 passed**
- Core suites: **556 passed, 7 skipped**
  - `python/tests/guard`
  - `python/tests/mcp`
  - `python/tests/autonomy`
  - `python/tests/test_autonomy_pathways.py`

The shell’s ambient SOCKS proxy makes one unrelated first-run test fail inside `httpx` before its assertion because `socksio` is not installed. I therefore ran the core suites with `NO_PROXY='*' no_proxy='*'`; no network was used. That environmental issue is outside the two files I was allowed to change. Nothing in the assigned work is unfinished.

[stderr] 
 ✓ Logged in as [email]
 ✓ Organization: Yashwant-Bhyri
 ✓ You're all set. Run [1mdevin[0m to get started.

