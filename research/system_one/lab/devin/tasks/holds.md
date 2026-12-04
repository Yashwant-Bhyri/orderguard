title: Every hold says what releases it
priority: 3
files: python/orderguard_guard/holds.py python/tests/guard/test_holds.py
after: 
---
Agents stay careful long after the reason has gone. Build `holds.py`: a `Hold` has what it stops, why, the evidence it rests on, what releases it (a date, a record, a new source, or the owner's decision) and who set it.
`check(records, now)` returns the holds whose release condition is met, the ones nearing their date, and any with no possible way out (an error: such a hold can't be created). Releasing needs the record that met the condition;
an agent's own words never release a hold. A hold never blocks an order that only reduces risk. State survives a restart.
