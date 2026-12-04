Research how to build a living memory for an AI agent that trades on someone's behalf for six months or more.

THE PROBLEM
Every day the agent receives hundreds of items: filings, news, prices, broker records, owner messages. Facts change, get corrected, or turn out false. It must always know what is true now, what it knew on any past day, why it believed it, and what it told its owner. It must never turn a doubt into a fact.

WHAT WE HAVE BUILT
- An append-only log that keeps every item word for word.
- Database tables on top, designed by an AI. Code accepts a value only if its exact quote is in the source.
- The AI can add tables or columns. A change is kept only if old questions are still answered correctly.
- A graph of what each claim rests on. When a source changes, everything built on it is rechecked.
In our earlier test, keeping exact words beat an AI-written summary, 52 to 49 out of 54. Plain search scored 50.

WHAT I WANT
Memory that is not a passive store, but a recurrent, active part of the system: it revisits its own graph, reorganises itself, notices contradictions and gaps, and gets better with use, without corrupting itself.

ANSWER THESE
1. Which memory systems from 2025 and 2026 really work over long periods? Cover self-evolving and agentic memory, background or "sleep" consolidation, temporal knowledge graphs, memory managers trained with reinforcement learning, memory that changes its own schema, event-sourced memory, recurrent or latent memory, and belief revision with language models.
2. For each: the mechanism, the exact benchmark and score, who measured it (the authors or someone independent), the code and its licence, and how it fails.
3. When do plain search, long context or simple files beat these systems? Show the evidence.
4. What should run on every new item, what when the system is idle, and what when a question can't be answered? What should trigger reorganisation?
5. Should plain code, a general model or a small trained model decide on reorganisation? What training data and reward have worked?
6. How do systems stop their own mistakes, planted information and repeated summaries from building up?
7. Which benchmarks are sound for months of changing, conflicting facts, including saying "I don't know"? Which are flawed? How would you design a better one?
8. Which ideas from outside AI apply: truth maintenance, build systems, database view maintenance, how human memory consolidates, accounting, intelligence analysis?

SOURCES
Prefer primary papers, code and independent tests from the last 12 months. Include X posts and GitHub issues where people report what broke. Mark each claim as confirmed, claimed by the authors, or opinion. Link everything.

FINISH WITH
- The three strongest designs for our case, each with its biggest weakness.
- One idea nobody has built yet that we should try, and the cheapest experiment that could prove it wrong.
