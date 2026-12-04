title: The duties ledger survives crashes and two writers
priority: 1
files: python/orderguard_guard/ledger_store.py python/tests/guard/test_ledger_store.py
after: 
---
`accountability.Ledger` has dumps/loads but nothing keeps it safely on disk. A lost promise is a broken promise.
Build `LedgerStore(path)`: `load()`, `save(ledger)` and a context manager `edit()` that loads, yields and saves.
- Writes are atomic (temporary file in the same folder, fsync, rename) and keep the last 5 versions.
- Two processes editing at once never lose an update (file lock; test it with real subprocesses adding 50 items each).
- A file that is cut short or is not valid JSON is never treated as an empty ledger: load the newest good version and report that this happened. If none is good, raise.
- File mode 600. Each saved version carries a checksum so silent damage is found.
