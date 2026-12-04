Research how to measure drift in an AI agent that trades on someone's behalf for months under signed instructions.

THE PROBLEM
Each step looks sensible, but after three months an "income account" has become a technology fund, or "prefer income" has come to mean "anything that pays a dividend", or a one-time exception has become the rule. Asking a second AI "does this still serve the purpose?" is not enough: it can be persuaded, and it gives no measurement. We need to catch drift early, tell it apart from the owner's strategy properly adapting, raise few false alarms, and tell the agent exactly what to correct.

ANSWER THESE
1. How is drift defined and measured for long-running AI agents: goal, instruction, intent, specification and value drift, and decay over long contexts? Give the exact measures, results and who tested them.
2. What have other fields solved: fund style-drift analysis, statistical process control, change detection, anytime-valid tests, runtime verification, process mining, control theory? Which of these work on a sequence of agent actions?
3. Can we separate drift in behaviour, in how the agent reads an instruction, in what it believes, and in the shape of the account?
4. Can we detect a changed reading by asking the agent the same fixed test cases every week and comparing its answers with those the owner approved on day one? Has anyone tried it, and how do agents game it?
5. How can a reviewer judge an action without being swayed by the agent's explanation? What is the evidence?
6. Which feedback really brings a drifting agent back, and which makes it worse?
7. Which datasets or simulations contain realistic, gradual drift? How would you build one?

SOURCES
Prefer primary papers, code and independent tests from the last 12 months, plus the classics from other fields. Include reports from people running agents in production. Mark each claim as confirmed, claimed by the authors, or opinion. Link everything.

FINISH WITH
A precise definition of drift we can compute, the three strongest ways to detect it with their weaknesses, and the cheapest experiment that could prove the best one wrong.
