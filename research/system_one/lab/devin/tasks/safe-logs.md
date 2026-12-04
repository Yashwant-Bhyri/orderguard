title: Logs that never carry keys or private data
priority: 3
files: python/orderguard_guard/logsafe.py python/tests/guard/test_logsafe.py
after: 
---
Build `logsafe.py`: structured JSON logging for the services, with every record passed through a redactor: API keys, bearer tokens, private keys, emails, account numbers and home folder paths, also when nested in dictionaries, exceptions or
percent-style arguments. Order ids, tickers and amounts stay readable. Each record carries time, level, component, event name and a correlation id that follows one order from request to fill. Test with realistic leaks, and prove ordinary
trading logs come through unchanged.
