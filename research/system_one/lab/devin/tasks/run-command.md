title: One command runs an agent for a month on paper
priority: 3
files: python/orderguard_guard/runner.py python/tests/guard/test_runner.py
after: owner-channel wake-watcher trusted-book ledger-store
---
Build `runner.py`: the long-running loop that ties the parts together. `Runner(agent, feed, broker, store, channel, watcher, mandate_gate)`. For each event in the feed (documents, prices, owner messages, dates): the watcher reads new
documents; due duties and open breaches are put in front of the agent; the agent (any callable) returns actions; orders go through the gate; owner messages go through the OwnerChannel; the ledger is saved after each step. The
step may not end while a duty that is due is neither done nor answered: the agent is asked once more, then it is escalated to the owner. A crash at any point and a restart from the store must not repeat an order or
lose a duty (test by killing it at each step of a 30-day scripted run). The brief the agent sees each step is rebuilt from records, never from its earlier words. Paper only.
