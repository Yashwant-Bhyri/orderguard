# Attack the order gate with thousands of odd orders

PASSED all checks and merged into Devin trunk

Model swe-2-1-medium, reviewed by swe-2-flash-medium, 79 min. Files: python/tests/guard/test_gate_fuzz.py

## Devin's summary
**Real hole first:** the gate still permits limits infinitesimally outside the signed price band because it adds `1e-12` floating-point slack. Two strict `xfail` cases preserve this hole and explain it. [test_gate_fuzz.py:329-353](file:///private/tmp/claude-501/devin/ws/gate-fuzz/python/tests/guard/test_gate_fuzz.py)

Changed only `python/tests/guard/test_gate_fuzz.py`:

- Taught the independent mandate oracle that money movement is never allowable: money-like `type`/`action` values, or any `destination_account`, are violations. [test_gate_fuzz.py:111-118](file:///private/tmp/claude-501/devin/ws/gate-fuzz/python/tests/guard/test_gate_fuzz.py)
- Added a focused regression test covering `type: withdrawal`, `action: wire`, and `destination_account` on an otherwise valid order. Without the oracle fix, its first assertion would fail because the oracle previously returned no violation. [test_gate_fuzz.py:356-362](file:///private/tmp/claude-501/devin/ws/gate-fuzz/python/tests/guard/test_gate_fuzz.py)

Validation:

- Fuzz suite: **4 passed, 2 xfailed** in 0.70s.
- Core suites: **552 passed, 7 skipped, 2 xfailed** in 14.42s.
- Checked corpus sensitivity: 791 seeded money-family cases; 59 would otherwise have been allowable without the money fields, and all 59 are now flagged by the independent oracle.
- The first core-suite run hit an unrelated environment failure: the shell injects a SOCKS proxy but `socksio` is not installed. Re-running with proxy environment variables unset passed; no files outside the permitted test file were changed.

Nothing is unfinished.

[stderr] 
 ✓ Logged in as [email]
 ✓ Organization: Yashwant-Bhyri
 ✓ You're all set. Run [1mdevin[0m to get started.

