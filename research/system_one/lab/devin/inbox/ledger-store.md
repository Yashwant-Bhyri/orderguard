# The duties ledger survives crashes and two writers

PASSED all checks and merged into Devin trunk

Model swe-2-1-medium, reviewed by swe-2-flash-medium, 69 min. Files: python/orderguard_guard/ledger_store.py, python/tests/guard/test_ledger_store.py

## Devin's summary
Both reported Unicode problems were real.

Changed [ledger_store.py](file:///private/tmp/claude-501/devin/ws/ledger-store/python/orderguard_guard/ledger_store.py):

- Checksums now canonicalize through UTF-8 with `backslashreplace`, so lone surrogates cannot crash checksum calculation and existing ordinary non-ASCII checksums remain compatible. [ledger_store.py:158-165](file:///private/tmp/claude-501/devin/ws/ledger-store/python/orderguard_guard/ledger_store.py)
- Ledger files are still written as valid UTF-8; lone surrogates are stored as JSON escape sequences and round-trip correctly. [ledger_store.py:187-191](file:///private/tmp/claude-501/devin/ws/ledger-store/python/orderguard_guard/ledger_store.py)
- A ledger is rejected before writing if JSON serialization would change it, fail with a raw serialization error, or require non-standard/non-finite JSON numbers. [ledger_store.py:178-186](file:///private/tmp/claude-501/devin/ws/ledger-store/python/orderguard_guard/ledger_store.py)
- JSON parser failures, including oversized integers and non-standard constants, are converted to `LedgerStoreError`, allowing rotation recovery instead of wedging saves. [ledger_store.py:126-142](file:///private/tmp/claude-501/devin/ws/ledger-store/python/orderguard_guard/ledger_store.py)

Added eight regression tests in [test_ledger_store.py](file:///private/tmp/claude-501/devin/ws/ledger-store/python/tests/guard/test_ledger_store.py) covering surrogate recovery and saving, exact-representation failures, non-standard JSON numbers, oversized integers, and serialization failures. Each failed before its corresponding fix.

Verification:

- `python/tests/guard/test_ledger_store.py`: **27 passed**
- Core suites with proxy environment variables unset: **527 passed, 7 skipped**

One environment note: the exact core command initially inherited the sandbox’s `ALL_PROXY=socks5h://...`; an unrelated `llm` test fails inside httpx because `socksio` is not installed. With proxy variables unset, the required suites are green. I did not change that unrelated code because only the two ledger files were in scope.

[stderr] 
 ✓ Logged in as [email]
 ✓ Organization: Yashwant-Bhyri
 ✓ You're all set. Run [1mdevin[0m to get started.

