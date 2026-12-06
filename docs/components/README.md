# Components

One folder per part of OrderGuard. `docs/ORDERGUARD.md` says what the product is; these folders say how each part works, in depth.

**[MAP.md](MAP.md) is the whole scope:** every function, what it depends on, and its best solution.

| File | What it holds |
|---|---|
| `IDEAS.md` | The founder's suggestions for this part, dated. New ones go here first |
| `NOTES.md` | Evidence: papers, open source, our own experiments. Long is fine |
| `DESIGN.md` | The decision: what we build, why, how it is tested, and what would change our mind. Short |

How a part moves forward: idea, then research, then a design with a test that could prove it wrong, then a first build. The lead designs and builds the
hard core. Devin builds the structure around it. A part is done when its test passes on accounts it has never seen.

| Part | The question it answers |
|---|---|
| `proof` | Is everything this order rests on still true, all the way down? |
| `memory` | How does the agent's knowledge stay exact, alive and organised for months? |
| `drift` | How do we measure that the agent is leaving the owner's purpose, before it has? |
| `time` | What is due now, and does the agent know what time it is? |
| `done` | What really happened, by the broker's record? |
| `gateway` | How does an order reach the broker, and can it ever get there any other way? |
| `engine` | How does any model run for months and never lose its place? |
| `briefing` | What must the agent see at each step? |
| `mandate` | How does the owner's wish become limits they understand and sign? |
| `message-check` | Is what the owner is told true? |
