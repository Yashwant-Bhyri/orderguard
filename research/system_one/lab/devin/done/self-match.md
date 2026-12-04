title: One owner's agents cannot trade against each other
priority: 2
files: python/orderguard_autonomy/selfmatch.py python/tests/autonomy/test_selfmatch.py
after: 
---
Two agents of one owner trading with each other is a wash trade. Build `selfmatch.py`: `check(order, working_orders) -> list[str]` returns reasons when a new order could execute against another working order
of the same owner (opposite side, crossing prices, market orders cross everything, same instrument across ticker spellings). Also `patterns(events, window)`: repeated place-and-cancel by one agent on one side while another agent of the
owner trades the other side (layering), and round trips between two agents with no change in total position. These are holds for a human with evidence, never automatic refusals, and honest market-making-free behaviour
(one agent rebalancing down while another buys a different name) must not be flagged. Include at least 10 honest cases in the tests.
