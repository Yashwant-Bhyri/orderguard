title: Trades made outside the agent reach the state
priority: 2
files: python/orderguard_autonomy/dropcopy.py python/tests/autonomy/test_dropcopy.py
after: 
---
If the owner or another system trades by hand, OrderGuard's projection is wrong from that moment. Read `orderguard_autonomy/state.py` (PortfolioState, apply_event, reconcile_events).
Build `dropcopy.py`: it takes a broker's fill feed and turns fills OrderGuard did not place into events, so positions are right. Fills it placed must not be counted twice. The feed can repeat, arrive late or out of order, or miss
entries (detect a gap in sequence numbers and report that state is incomplete until it is filled). While incomplete, say so in a flag callers use to refuse new risk. Every outside fill names its source.
