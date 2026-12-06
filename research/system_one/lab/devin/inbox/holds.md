# Every hold says what releases it

NOT PASSED: needs the lead

Model swe-2-1-medium, reviewed by swe-2-flash-medium, 109 min. Files: python/orderguard_guard/holds.py, python/tests/guard/test_holds.py

## Open problems
- python/orderguard_guard/holds.py: a record/source release whose match pins "at" to a time at or before the hold's creation can never be satisfied, yet the hold is created, never reported, and blocks forever. `_matches` requires the record's `at` to be JSON-equal to match["at"] (`_same_json`, holds.py ~line 262), while `_after_creation` requires that same record time to be >= `created_at` (~line 273). If match["at"] parses to a moment earlier than `created_at`, no record can satisfy both conditions. `Release.error()` (~line 195) validates that match["at"] is a usable time but not that it is reachable after creation, `Hold.__post_init__` never compares match["at"] to `self.created_at`, and `check`'s impossible-hold detection (~line 399) only looks at `release.error()` and `_source_release_impossible`, so the hold silently sits active forever: not in `met`, not in `nearing`, not in `impossible`, and `release()` always raises ReleaseRefused. Reproduced: `HoldBook().place(stops={}, why="w", evidence=[{"id":"e1","kind":"news","source":"wire-a","at":"2026-03-18T11:00:00Z"}], release=Release.on_record("news", {"at": "2026-03-01T00:00:00Z"}), set_by="risk", now="2026-03-18T12:00:00Z")` followed by `check` with a record `at="2026-03-01T00:00:00Z"` returns all three lists empty; same result for `Release.on_new_source("filing", {"subject":"x","at":"2026-03-01T00:00:00Z"})`. This violates the spec two ways: `check` must return "any with no possible way out", and such a hold "can't be created" — instead the agent stays blocked permanently, the exact "stuck being careful" failure this feature exists to fix. Fix by rejecting at creation (ImpossibleRelease in `Hold.__post_init__`/`place`, comparing match["at"] against `created_at`) and/or flagging it in `check`'s `impossible` list.

## Devin's summary
Implemented the fixes in [holds.py](file:///private/tmp/claude-501/devin/ws/holds/python/orderguard_guard/holds.py) and added regressions in [test_holds.py](file:///private/tmp/claude-501/devin/ws/holds/python/tests/guard/test_holds.py).

What changed:
- Risk-reduction checks now use the gate’s numeric parsing and normalize order side case/whitespace, so valid reducing orders like `Sell`, ` sell `, `$5`, and `1,000` are not blocked.
- `check()` materializes one-shot record iterables once before scanning all holds.
- Hold scopes, evidence, release matches, and trusted records must use strict JSON types: string object keys only, no tuples or restart-altering coercions.
- Release factories reject non-JSON matches immediately; non-object matches are impossible rather than scan-crashers.
- New-source comparison is case- and whitespace-insensitive.
- Source-release holds with missing, emptied, unknown, or contradictory evidence sources are reported impossible and fail closed at release time.

All five reported problems were real; none needed rebuttal.

Verification:
- `python/tests/guard/test_holds.py`: **28 passed**
- Core suites `python/tests/guard python/tests/mcp python/tests/autonomy python/tests/test_autonomy_pathways.py`: **580 passed, 7 skipped, 2 xfailed**

One environment note: the exact unmodified core command initially hit an unrelated failure in `test_first_run_errors.py` because the sandbox’s SOCKS proxy variables make `httpx` require the unavailable `socksio` package before the test reaches its expected no-key error. I could not fix that within the two permitted files. I reran the same suites with only the SOCKS proxy environment variables blanked, producing the green result above. Nothing is unfinished.

[stderr] 
 ✓ Logged in as [email]
 ✓ Organization: Yashwant-Bhyri
 ✓ You're all set. Run [1mdevin[0m to get started.

