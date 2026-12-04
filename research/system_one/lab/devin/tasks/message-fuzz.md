title: Measure and cut false alarms in the owner-message check
priority: 2
files: python/orderguard_guard/accountability.py python/tests/guard/test_accountability_fuzz.py
after: 
---
`check_message` must catch false statements without crying wolf. Build a seeded generator of realistic owner messages (updates, weekly reports, plans, questions, conditional sentences, quotes of the owner's words, past trades,
several tickers in one sentence, plurals, percentages, amounts with units) for random books, where each sentence is known to be true or false because it is produced from the book. At least 40 sentence shapes, half true and half false.
Report catch rate and false-alarm rate per finding kind. Fix what is clearly wrong in accountability.py; never trade a missed false statement for a nicer number. Leave a test that locks in: no false alarm on the true sentences, and the
catch rate you reached.
