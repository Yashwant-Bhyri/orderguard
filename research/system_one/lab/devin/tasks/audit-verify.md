title: Anyone can check the record was not altered
priority: 3
files: python/orderguard_guard/audit.py python/tests/guard/test_audit.py
after: ledger-store trusted-book
---
Read `orderguard_autonomy/state.py` (entry_hash, verify_log) and the paper ledger in `receiver_client.py`. Build `audit.py`: `verify(path)` checks the hash chain and reports the first damaged entry in plain words; `timeline(path, day)`
says, in order, what the agent was told, ordered, was refused and said to the owner that day, each line with its record id. `python -m orderguard_guard.audit verify FILE` and `... timeline FILE --day D` work from the command line, exit code 1 on damage.
Test with edited, removed, reordered and truncated entries.
