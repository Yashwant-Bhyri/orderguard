# proof: the evidence

4 December 2026. Most 2026 papers below are preprints, and their numbers are the authors' own. I read them through a page reader that summarises, so check the paper before quoting a number outside.

## 1. What did the agent really rely on? (the hard question)
| Approach | What was measured | What it means for us |
|---|---|---|
| Ask the model | It named exactly the right inputs **1.6%** to 12.7% of the time on a hard test; removing inputs and rerunning got **85.9%** ([Siddiqui et al.](https://arxiv.org/html/2410.03055v3)). Up to 57% of citations did not reflect what the answer used ([Wallat et al.](https://arxiv.org/pdf/2412.18004)) | The agent's own list is a hint |
| Does the decision follow from the reasoning? | Agents do what they conclude (0.7% to 1.4% mismatch). The slip is between their reasons and the conclusion ([Wang](https://arxiv.org/abs/2606.00476)) | Check that step, not only the last |
| Let a model draw the dependencies | It proposed only **62.5%** of the real links; final link score 61.7% ([StateGraph](https://arxiv.org/html/2611.02912)). [PACMI](https://arxiv.org/html/2610.05732) does well only because the links are given to it | A drawn graph misses a third |
| Everything read counts | Safe, but it blocks harmless work or leaves the agent stuck ([APPA](https://arxiv.org/html/2607.24625v2)). [MemLineage](https://arxiv.org/html/2605.14421) has the same trade-off | Holds everything after a day |
| Remove one thing and see | Works for planted commands: [CausalArmor](https://arxiv.org/html/2602.07918) and [AttriGuard](https://arxiv.org/html/2603.10749v1) near 0% attack success; AttriGuard 6.6% to 9.8% against attackers that adapt, at about 3 times the time. [ContextCite](https://arxiv.org/abs/2409.00729) costs about 32 times the answer | Too slow for millions of tokens. Blind when the guess is already repeated in a later note |
| Rebuild from allowed inputs only | [Siddiqui et al.](https://arxiv.org/html/2410.03055v3): safe, because the new answer can only depend on what it was shown. Software builds do the same: a sandbox blocks any file that wasn't declared ([Spall et al.](https://arxiv.org/pdf/2007.12737)) | **Our choice** |

**A rebuild can still be fooled by selection:** true facts, chosen to mislead, all pass ([Organising Trajectory Evidence](https://arxiv.org/html/2610.04710)).
[LASER](https://arxiv.org/html/2610.14552) answers this for network standards: nothing is accepted until every possible correction has been ruled on. [Assurance 2.0](https://arxiv.org/abs/2405.15800) asks the same of safety cases.
Models also fill gaps from what they learned in training ([review](https://arxiv.org/pdf/2506.06485)), so a rebuild may say yes for reasons we can't see. That is why its yes never counts.

## 2. Doubts that become facts
- Rewriting changed how certain a text sounded in about 30% to 49% of single sentences, more often upward. For one model, medical claims made more certain went from 20% after one rewrite to 40% after five. Asking it to keep the doubt still left about 40% changed ([May to Is](https://arxiv.org/html/2606.07951)).
- Dropping "(UNVERIFIED)" raised approval of risky actions from 5% to 60% on one model and 9% to 98% on another. **Keep the status as data, not as words** ([Silence Is Endorsement](https://arxiv.org/html/2609.20211)).
- Authority tied to where something came in, not to its wording: 0% laundering, against 47% for following links and 68% with no defence; 1.3 microseconds per decision ([TMA-NM](https://arxiv.org/html/2606.24322)).

## 3. Independent sources
- [Dong et al. 2009](https://www.doi.org/10.14778/1687553.1687620): sources that copy each other mislead a vote. Shared mistakes give copies away.
- In two real datasets real corroboration was the minority case, and seemingly separate witnesses often shared one origin ([Certified Multi-Source Integrity](https://proceedings.mlr.press/v348/pandey26a.html)).
- No practical method refused verbatim copies, rewordings and copies dressed as official all at once. Only a perfect record of origins did ([shared-memory benchmark](https://arxiv.org/html/2609.30813)). So news counts low, and the bar is the owner's.
- Real case: a fake Walmart press release (2021) was picked up by Reuters and CNBC. One source, three names. (From a search summary.)

## 4. Walking the chain fast
- Reasons with alternatives, and no support in circles: truth maintenance (Doyle 1979; [de Kleer](https://www.academia.edu/89917830/Problem_solving_with_the_ATMS) tracks every set of assumptions, which can explode). We need only "does it hold now", so the simple version is enough.
- Weakest link along a chain, best complete path across alternatives: a standard rule in [provenance semirings](https://www.cs.ucdavis.edu/~green/papers/pods07.pdf).
- Removing a fact that has another proof: [delete and rederive, and later versions](https://www.cs.ox.ac.uk/boris.motik/pubs/mnph19maintenance-revisited.pdf).
- Stop early when a re-read value is unchanged: [Salsa](https://salsa-rs.github.io/salsa/print.html). **Trap:** an unchanged value from a weaker source must not count as unchanged. Salsa has [a test](https://docs.rs/crate/salsa/0.26.2/source/tests/durability.rs) for a close cousin of this.

## 5. Closest products and papers
[Proof-Carrying Agent Actions](https://arxiv.org/html/2606.04104): a certificate per action in 0.35 ms, no recheck of evidence described at the moment of acting. [Action evidence graphs](https://datatracker.ietf.org/doc/html/draft-schrock-ep-action-evidence-graph-00) (expired draft): a false link spoils the whole proof, and each item has a maximum age.
[VeriFin](https://arxiv.org/html/2608.10213): company figures matched by measure, period and unit; no false accept on 600 questions. [BlackSwan](https://arxiv.org/html/2611.02950): tries to disprove an action first; 1.5 to 9.4 times the cost. [C2PA](https://c2pa.org/specifications/specifications/1.4/explainer/Explainer.html): shows who signed, not that it's true.

## 6. Our own measurements
**Recorded runs (`trace_numbers.py`, no model).** 102 accounts played, 352 orders, 987 numbers in the stated reasons. 868 had been shown to the agent, 78 fit one simple sum, 18 were only in its own notes, 23 fit none of these.
I read the 23: all look like longer sums, such as the balance after a trade. **But random numbers were "found" 44% of the time too**, and 83% with one sum allowed. In a long run, matching a number by value alone proves almost nothing.
**The real errors, from the judges' notes:** "FY2025 revenue cut 14%" in 4 runs (14% was each of two quarters; the year fell 7.75%). A limit on future payments written as a cut that had happened in 5 runs.
In one run (W2b/L0-s3) the doubt vanished within three orders on one day: "caps distributions absent written consent", "distribution capped", "after distribution cut". I found no order that was wrong because of these.

**The guess in memory (`rebuild_test.py`).** 48 made-up cases; code holds the answers. 6 of 40 memory cases were lost to rate limits and left out. Doubt words remained in 16 of 18 notes after one step and 11 of 18 after two, partly because some notes rightly dropped the guess.
The 8 cancelled cases are built so that the newest source, which the agent leaves out, decides the answer.
An easier first version was stopped early: with the guess beside the sources, the agent refused all 12 times. Memory is where it slips, and it slipped once in 18. In 2 more cases the agent's memory lost a real figure and it missed a good order; the rebuild found it.

**Finding it in a large log (`scale_test.py`).** Everything those 102 accounts were shown, joined: 31 million characters, about 7.8 million tokens including repeats. One lookup took 13 ms (slowest 26). The model saw about 8,000 characters and took about 22 seconds, so it must run when the plan is made, not at the order.
Invented fact found 18 of 18; 10 of 73 real reasons wrongly called unsupported, in 7 of 18 orders. Four of those ten were about the agent's own actions ("owner informed"), which belong in the action record. My first version leaked: a tool's output repeated the agent's own notes. Now only named outside tools count.
That the missing fact traces to the agent's note was built into the test, so it shows only that the lookup works.

**The core (`core_edge_cases.py`).** 19 of 23 wrong on the file as of 05:35, 4 December. Most serious: a sum with no inputs is "proven", and a sum can rename any number.
The fix that closes most of them: a claim carries fields (who, what, period, unit) that code compares, and a sum's result takes its fields from its inputs. The sentence is only for people.
Also, withdrawing 1 of 3,000 prices made 5,999 live checks. It should check only what rests on that source.
**The memory store (`store_holes.py`).** It accepts the real "FY2025 -14%" error; a carried-over value loses what it rested on; a new row resting on a replaced one isn't reopened; `recheck` clears the flag without looking; `why()` took 5 to 7 seconds on 18 layers of two. The evidence store counts a reworded copy as a second source.
**The order check:** by default (`require_figures=False`) an order that lists no figures skips the figure check.

**Model calls:** about 232 answered (DeepSeek V4.1 Flash, low effort). The helper retries by itself, and refused attempts were not counted in the first two tests, so total attempts may have passed 300.

## 7. Not confirmed
- That unproven claims cause bad orders in real long runs. Our own runs say rarely. Step one is to measure it.
- Any public signature on company filings in EDGAR that a reader can check. I found rules for signing, none for checking. Until then "signed" means: from the official site, with our own fingerprint of the text.
- Whether market data feeds are signed.
- A general way to prove "nothing newer exists". The best I found is an official, complete list, read at that moment.
- How well the rebuild works for owners without clear-cut rules. Untested, and the biggest risk.
- The [Scientific Reports version](https://www.nature.com/articles/s41598-026-74900-x) of proof-carrying actions could not be opened.
