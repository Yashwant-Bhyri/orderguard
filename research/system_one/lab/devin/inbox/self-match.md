# One owner's agents cannot trade against each other

PASSED all checks and merged into Devin trunk

Model swe-2-1-medium, reviewed by nobody (no reviewer answered): the lead must review this, 102 min. Files: python/orderguard_autonomy/selfmatch.py, python/tests/autonomy/test_selfmatch.py

## Devin's summary


## Lead's decision, 4 Dec 2026: not taken
About 450 lines, mostly guessing field names no caller produces. The useful part is one rule: hold an order that would trade against another waiting order of the same account. Rebuild it small.
