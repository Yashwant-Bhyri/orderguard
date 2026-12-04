title: Live data with its source and time, never an old price
priority: 2
files: python/orderguard_guard/livedata.py python/tests/guard/test_livedata.py
after: 
---
Agents trade on this morning's price in the afternoon. Build `livedata.py`: `LiveData(fetch, max_age_s, clock)` where `fetch(kind, symbol)` is injected and returns a value with the time it was true.
`get(kind, symbol)` returns a `Reading(value, source, as_of, fetched_at)`; a reading older than its limit is fetched again before it is returned, and if that fails the caller gets a clear `Unavailable`, never the old value.
`must_be_fresh(order)` is what the order path calls: it returns the readings the order relies on, or the reason it must wait. An order that only reduces risk may go ahead with the last known price, and says so.
Handle: clocks that disagree, times in the future, a source that keeps repeating the same time, two sources that disagree by more than a set amount, and many threads asking at once (one fetch, not a hundred).
