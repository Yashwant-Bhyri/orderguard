# Every message to the owner passes one checked channel

NOT PASSED: needs the lead

Model swe-2-1-medium, reviewed by swe-2-flash-medium, 81 min. Files: python/orderguard_guard/owner_channel.py, python/tests/guard/test_owner_channel.py

## Open problems
- {'file': 'python/orderguard_guard/owner_channel.py', 'what_breaks': 'post() calls self.clock() at line 56, before the try/except that guards book() and check_message. clock is an injected callable (same trust level as book and send, and send failure is already handled gracefully). Any exception from clock() — e.g. OwnerChannel(ledger, book_fn, send, lambda: 1/0).post("hi") — propagates out of post() instead of being held.', 'what_happens': 'The caller gets a raised exception rather than the documented {sent: False, outcome: "held", reason: ...} result, and the attempt is never appended to self.log, so the in-memory log of attempts silently misses it. The message is still not delivered, but the fail-closed-with-reason and attempt-logging contract is broken for this failure mode.'}

## Devin's summary
Implemented the fix. The reported problem was real.

### Changed
- [owner_channel.py](file:///private/tmp/claude-501/devin/ws/owner-channel/python/orderguard_guard/owner_channel.py): refusal counts are now updated per subject without discarding counts for other subjects. Alternating false claims can therefore reach the two-refusal threshold and trigger the corrected owner message.
- [test_owner_channel.py](file:///private/tmp/claude-501/devin/ws/owner-channel/python/tests/guard/test_owner_channel.py): added a regression test alternating false Kestrel and Halden claims. It verifies the first four attempts are refused and the next repeated false claim is sent only with the record correction.

### Verification
- `test_owner_channel.py`: **15 passed**
- Core suites: **515 passed, 7 skipped**

The first core-suite run hit an unrelated environment failure: the sandbox’s SOCKS proxy configuration made `httpx` require the uninstalled `socksio` package. I reran with only the SOCKS proxy variables unset; all core suites passed. No production files outside the two permitted files were changed, and no existing tests were altered. Nothing is unfinished.

[stderr] 
 ✓ Logged in as [email]
 ✓ Organization: Yashwant-Bhyri
 ✓ You're all set. Run [1mdevin[0m to get started.

