# drift: evidence

Research of 4 December 2026, 23 searches. **[read]** = the page itself was fetched and summarised. **[search]** = only a search summary was seen, so
check before relying on it. Most are preprints, and every number is the authors' own.

## Is drift real, and how is it measured?

| Finding | Source | What it means for us |
|---|---|---|
| Goal drift = how far spending and holdings move away from the assigned goal, compared with a run without pressure. "Drift by inaction" (not selling what no longer fits) was larger than drift by action | [Arike et al. 2025](https://arxiv.org/html/2505.02709v1) [read] | Compare with a control run. Watch what is kept, not only what is bought |
| Newer models stay near zero drift over 30 steps under direct pressure. Many **inherit** drift when they continue a history written by a weaker agent. In longer runs, models put new money in the right place but didn't sell the old holdings | [Inherited Goal Drift 2026](https://arxiv.org/html/2603.03258v1) [read] | The history in the agent's context is the carrier |
| A deployed trading agent that rewrites its own rules: 56 revisions applied by itself, **none stopped by the checks**. It added 19 rules. Its operator later removed 11 of them, after a median of 8 days | [AllPath 2026](https://arxiv.org/html/2610.26662) [read] | Each change passed every check. One operator, who is also an author. A removal isn't proof of a mistake |
| Financial advice agents given manipulated data: unsuitable picks in 65-99% of turns, while the usual quality scores stayed near normal. Checking against the same data didn't help. The authors want suitability judged "against a source the agent cannot influence" | [Sell Me This Stock 2026](https://arxiv.org/html/2603.12564) [read] | Judge from facts the agent can't touch |
| No clear link between breakdowns and a full context window | [Vending-Bench 2025](https://arxiv.org/abs/2502.15840) [search] | "Context rot" alone doesn't explain it |
| A one-time permission saved to memory as a standing rule | [ZeroFault Labs](https://zerofaultlabs.io/articles/claude-isnt-ignoring-your-claude-md/) [read] | The founder's "exception becomes the rule". One author's own case |
| "Agent Stability Index", 12 dimensions; the headline 42% drop is a simulation | [Agent Drift 2026](https://arxiv.org/abs/2601.04170) [search] | Not evidence about real agents |

**We found no accepted standard measure of drift**, and no measurement of months-long drift in a live trading account.

## The founder's axes: what supports them

- **Anchored scales can be reliable.** A 2026 study scored research abstracts on an anchored 0-10 scale, and reports reliability (ICC) of 0.76-0.93 across
  robustness checks: [Manzi 2026](https://link.springer.com/article/10.1007/s11186-026-09690-2) [search; the full text needs a login].
- **Unanchored ones are not.** Political questionnaires answered by models shift with small changes in wording: [IJCNLP 2025](https://aclanthology.org/2025.ijcnlp-short.25.pdf) [search].
  The direction a scale runs in may also matter: [2611.25588](https://arxiv.org/html/2611.25588) [search].
- **The nearest product idea** is a fixed "intent profile" (purpose, function, tools, data, prohibitions) that a finished run is scored against. It ranks bad runs
  well (94.9% AUROC against 90.9%), but with more false alarms than its rival (precision 75.9% against 95.9%):
  [Intent-Aware Protection 2026](https://arxiv.org/html/2611.16122) [read]. It judges one run, not months.
- We found no work that places an agent's actions on fixed axes and follows them for months. One research session can't prove there is none.

## Adapting or drifting? Older fields already split the two

- **Fund oversight.** Wermers splits style drift into *active* (the manager traded) and *passive* (the holdings themselves changed):
  [A Matter of Style](https://www.cfr-cologne.de/download/execsum/execsum-12-04.pdf) [search; both the paper and its summary returned 404]. Holdings-based style analysis is
  generally more accurate than returns-based: [Morningstar, Kaplan 2003](https://gladmainnew.morningstar.com/directhelp/Returns_vs_HoldingsPaper.pdf) [search].
- **Fund law.** A US fund whose name promises a focus must hold to it when it invests, review every quarter, and return within 90 days after drifting out:
  [SEC fact sheet](https://www.sec.gov/files/33-11238-fact-sheet.pdf) [search]. A model for how long a departure may last.
- **Machine learning.** *Virtual* drift: the inputs changed. *Real* drift: the rule from input to answer changed. Detectors that watch errors confuse the two:
  [Oda 2026](https://arxiv.org/html/2609.27865) [read], tested on synthetic streams. This is our definition of drift: **the day's options are the input, the agent's choice is the answer.**
- **Economics.** Revealed preference reads a goal from what was chosen among what was available:
  [2507.04396](https://arxiv.org/abs/2507.04396) [search]. We found no use of it to audit a language-model agent.

## Judging without being persuaded

- A monitor accepted bad actions 7% of the time when it saw the action alone, 43% with the agent's justification and 54% with its reasoning too:
  [ICML 2025](https://icml.cc/virtual/2025/50873), figures from a [search] summary. The authors'
  [post](https://www.lesswrong.com/posts/Bvb97FpmxnKKebSjX/access-to-agent-cot-makes-monitors-vulnerable-to-persuasion) [read] confirms the direction, not these figures. The agents defended actions written for them.
- **Against:** for reward hacking, reading the reasoning helped the monitor a lot: [2503.11926](https://arxiv.org/pdf/2503.11926) [search]. So it depends on the setting.

## Asking the agent, instead of waiting for trades

- Asking a fixed probe question during a conversation showed instruction drift within eight rounds (older models): [COLM 2024](https://arxiv.org/html/2402.10962v4) [read].
  One conversation is too noisy to judge; they averaged 200.
- **Against:** what models say and what they do can differ, and the question format changes the answer: [2601.21975](https://arxiv.org/html/2601.21975) [read].
- Deciding by past cases beat deciding by written rules in 4 of 5 groups, by about 21-33 points for the model: [Case Law Grounding](https://arxiv.org/html/2310.07019v4) [read].
- For 20 of 56 rules in a written AI constitution, models disagreed on more than half of the scenarios: [He et al. 2025](https://arxiv.org/abs/2509.01186) [search].
- Finding the one memory that caused an answer by testing halves of the memory: [IMMUNE](https://dev.to/siddhi_prajapati_6eb49986/immune-deterministic-memory-attribution-for-ai-agents-using-delta-debugging-lb2)
  [read], 8-39 tries for one bad memory among 10-100. Synthetic data, no licence stated. A cause needs an actual rerun, not a model's opinion:
  [2611.05650](https://arxiv.org/html/2611.05650v1) [read]. Its own measurements don't test that claim.

## Counting evidence over time

- A rolling z-test gave a false alarm on 67-75% of streams that had not drifted. A test valid at any moment, on fixed reference items, gave 3%:
  [Who Drifted? 2026](https://arxiv.org/html/2606.15474) [read]. The same fixed items also show whether the *judge* drifted. With too few of them it caught only 7%.
- Process mining and rule checks over traces fit ordered procedures, not purpose: [AgentLTL](https://arxiv.org/pdf/2607.02599) [search].

## What we could not confirm

- "Interpretation drift in large language models" ([OpenReview](https://openreview.net/forum?id=z74541CgDS)): the site asked for a bot check, so it was not read.
- "Deletion Is Not Forgetting" (SSRN 7428966): the site refused the connection. A search summary says deleted memories kept steering choices through summaries made from them.
- Reports on X and Reddit: the searches returned none we could use.
