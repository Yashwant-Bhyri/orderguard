title: Splits, dividends and renames change positions without an order
priority: 2
files: python/orderguard_autonomy/corporate_actions.py python/tests/autonomy/test_corporate_actions.py
after: 
---
Positions and limits go wrong on the day of a split. Read `orderguard_autonomy/state.py`. Build `corporate_actions.py`: apply splits (including reverse splits with cash for fractions), cash dividends, ticker changes and
mergers for cash to a set of positions, working orders and reference prices, effective at a given date, once only (applying the same action twice does nothing). Value before and after must match to the cent except for real cash
paid. Working orders on a split share are returned as must-be-cancelled, never silently resized. Return a plain-language line for the owner per action.
