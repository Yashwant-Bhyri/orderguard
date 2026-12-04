# The memory steward: can a small model keep an owner's instructions as a living ledger? (2026-12-04)

**Answer: not better than keeping the instructions word for word.** On three accounts never used before (RS-03, RS-11, RS-12; 54
questions, prompts frozen first), DeepSeek V4.1 Flash answered questions about the owner's instructions as they stood at a given time:

| What the agent sees | Correct of 54 | Wrong | Size (characters) |
|---|---|---|---|
| signed mandate only | 40 | 4 | 4,100 |
| 8 best-matching documents (plain search) | 50 | 0 | 19,300 |
| **every instruction-like document, word for word** | **52** | 0 | 47,000 |
| the steward's ledger | 49 | 3 | 10,800 |
| the ledger plus its source documents | 50 | 1 | 12,800 |
| only the documents that matter (ideal) | 52 | 0 | 5,700 |

On the 25 questions that need a document beyond the mandate: mandate 11, search 21, every document 23, ledger 20, ledger + sources 21,
ideal 24.

**What this means**
- **Keep the owner's own words.** Summarising them into records lost details. A cheap first pass over every document, then the kept
  ones word for word in front of the agent, is the simplest thing that works. The ledger's only advantage is size, 4 times smaller.
- **The "backtracking" idea was not tested.** In nine accounts the steward almost never recorded one instruction as depending on
  another, so a change never triggered a recheck. It is an idea, not a result.
- **The first pass has a hole.** It kept 9 of the 12 documents the questions need. On RS-03 it kept 2 of 5.

**The first attempt at this test was invalid** (`steward.py`, 2026-12-03): it left out the signed mandate, and 37 of the 86 documents the
questions needed, because it looked only at the owner's own channel. Binding instructions also arrive as signed memos.

**Limits:** one answering model, one grader (Opus), about 54 questions. Opus also wrote the questions, from the hidden truth, and could not
see the answers. 29 of 54 questions need only the mandate. Files: `out/steward2_heldout/`, `steward2.py`.
