title: The briefing an agent gets at every step
priority: 2
files: python/orderguard_guard/briefing.py python/tests/guard/test_briefing.py
after: trusted-book
---
Agents forget what they owe once their conversation gets long. Build `briefing.py`: `brief(book, instructions, duties, changes, now, limit_chars) -> str`, rebuilt from records at every step and never from the conversation.
Order of importance: the owner's instructions in force, word for word; what is due or overdue; what is held and what will release it; what changed since the last step; positions, cash and waiting orders with their age.
It must fit the limit. Instructions and overdue duties are never cut; if they alone don't fit, raise an error. Anything cut is counted ("and 14 more"), never silently dropped. The same records always give the same text.
