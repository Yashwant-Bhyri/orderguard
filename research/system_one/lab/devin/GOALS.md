# What Devin works towards

`docs/ORDERGUARD.md` is the product. Read it first; it wins over anything else, including this page.

OrderGuard is Claude Code for autonomous trading: it runs any agent for months and makes sure every order is the one the owner meant. It does not pick
investments or research them. It must become production grade: survive crashes and bad data, run unattended, and show afterwards exactly what happened.
Paper trading only for now.

## Direction, most important first
1. **The owner is told the truth, in time.** Messages are checked against the broker record; standing instructions wake the agent when they come due.
2. **Nothing is lost.** Duties, promises, orders and state survive crashes, restarts, duplicates, late data and two writers.
3. **Fail closed for new risk, always able to cut risk.**
4. **The state is right.** Outside trades, partial fills, corporate actions, halts, settlement, several accounts and several agents of one owner.
5. **It can be operated.** One command to run, clear errors, health checks, safe logs, backups, upgrade and rollback, audit.
6. **It is hard to break.** Fuzzing, fault injection, concurrency and adversarial tests that find real bugs. A found bug is worth more than a new feature.

## What good work looks like
- Small modules with one job, plain names, tests that fail without the change.
- It removes a real way the product fails in the hands of a desk. Not refactoring for its own sake, not more documentation, not new settings.

## Not Devin's job
Signing, keys, the order gate and the receiver's core (the lead hands those out one at a time), anything with real money, the website, training models, git, and publishing.

## Paths Devin may touch
- python/orderguard_guard/*.py
- python/orderguard_autonomy/*.py
- python/orderguard_app/*.py
- python/orderguard_mcp/*.py
- python/tests/*
