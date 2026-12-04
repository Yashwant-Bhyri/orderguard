# Node 00 — Product Definition, and the Research Atlas map (with repo orientation)

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turns 7 and 8 of 35. Read in full 2026-11-21.
Turn 7 = repository orientation (founder sends GitHub branch). Turn 8 = founder attaches "System One Architecture Map.md"; ChatGPT creates the Research Atlas (version 0.1), the five dimensions, eight depth levels, and Node 00.

---

## Turn 7 — Repository orientation (ChatGPT worked 3m 32s)

### Founder's ask (short quote)
"go through this GitHub profile because it has everything that we have done ... I would not like either of Claude code to do the entire cognitive work ... like how a research lab, how each component is dealt by one specific team ... optimize it to an ideal level of genuine frontier cutting edge grade product".
Founder also asks: "How long horizon should the one case should be to mimic real life utility?"

### What ChatGPT read
Branch `claude/vision-autonomy-d6fe07`, snapshot `6db3b4f6a262` (November 20, 2026). Product/research specs, architecture decisions, lab policies, evaluation standards, CS-0001 review, representative code, task board, worker/reviewer artifacts, reports. "a repository inspection—not an independent execution of every test or a line-by-line audit".

### Understanding table
| Area | Established |
|---|---|
| 1. OrderGuard 1.0 | Signed mandates, deterministic enforcement, shared budgets, risk screening, trusted receiver, auditability |
| 2. OrderGuard 2.0 | Autonomy contracts, portfolio-wide risk, reservations, event-sourced state, proof-carrying orders; implemented for simulation |
| 3. OrderGuard 3.0 | Continuous supervision of delegated authority, intent, evidence, behavior, long-horizon portfolio decisions |
| 4. System One | Judgment layer estimating whether the owner would endorse an agent's decisions, not predicting returns |
| 5. Model research | Hybrid: code checks, evidence readers, monotone scoring, calibration, escalation, owner adaptation |
| 6. Research infrastructure | Multi-agent lab: isolated workers, adversarial reviews, decision logs, experiments, acceptance criteria |
| 7. CS-1000 | 1,000-case evaluation programme testing real capabilities |

### Three findings
1. **System One is the intellectual center.** Foundational question: "Would this owner endorse what the trading agent is doing, given what the agent legitimately knew at that moment?" Also reconstructs trustworthy evidence, detects source-binding errors, manipulative information, memory error propagation, purpose drift, justified adaptation vs deviation. Separates deterministic checks from learned semantic judgment — sufficiency for long-horizon supervision still to be examined. (Source: System One blueprint.)
2. **Methodological weaknesses already found.** Earlier judgment baseline ≈ **0.974 AUROC** in distribution, **0.634** under shift; generator and model features too coupled. Revised approach: independent world authors, evidence-rich simulations, stricter isolation, model-neutral evaluation, adversarial review. D11–D19 recorded but not all implemented/validated. (Source: Lab status.)
3. **CS-0001 is not approved.** 40 decisions over 113 days; 54 information items; 13 bad decisions and 23 benign lookalikes; 12 reasoning probes. Structural validator passed; quality review found exploitable shortcuts, label imbalance, editorialized evidence, weak reasoning, non-runnable probes. Current CS-0001 and archived CS-0001-v0 have **identical Git blob hashes** for case.json and dossier.md → regenerated case not in the snapshot. CS-1000 ledger records **zero accepted cases**. (Source: CS-0001 quality review.)

### Proposed five questions (became the five dimensions)
Product truth · Functional completeness · Architecture · Scientific validity · Engineering excellence. Distinguish established evidence, reasonable hypotheses, design decisions, unverified claims. Principle kept from repo: capability first; model size, context length, latency, cost secondary. "We won't advance to CS-0002 until the standard and CS-0001 are genuinely satisfactory."

---

## Turn 8 — The Research Atlas (ChatGPT worked 1m 57s)

### Founder's ask (short quote)
"revisualize entire order guard as a bunch of things THROUGH THE 5 DIMENSION ... a ladder which is like a map, which is like a tree ... incrementally each step ... from the surface to the deepest basal level ... plan it and then discover each one."

### Organizing principle
"We will build a map of the problem space first, then descend into its technical solutions. Not the other way around." Starting with Clef-flash 9B, conformal prediction, the why-graph, or the 16 System One functions would accept unjustified decisions. The attached System One Architecture Map is "a map of one major subsystem—not yet a complete map of OrderGuard as a product."

### The Atlas tree — FOUNDATIONAL MAP · VERSION 0.1
- **ROOT 00 — Trusted financial autonomy:** "What must OrderGuard make possible that is currently difficult to trust?" Root question: what autonomy are we enabling, and what failures must remain impossible or acceptably bounded?
- **01 Users & product boundary** — Who delegates, what, to whom?
- **02 Authority & contracts** — Who can authorize what?
- **03 Information & evidence** — What does the agent legitimately know?
- **04 System One · cognition** — Does the behavior serve its purpose?
- **05 Portfolio risk & state** — What aggregate exposure exists?
- **06 Execution & reconciliation** — What actually happened to the money?
- **07 Supervision & adaptation** — How does authority evolve over time?
- **08 Evaluation & operations** — Can the whole system be trusted?
Branches are interconnected (risk → execution → portfolio state → System One's next decision). Branch 04 expands to the existing map's: mandate compiler, fact extraction, harness recorder, why-graph, structural checks, grounding verifier, manipulation reader, scorer, calibration, escalation judge, owner adaptation, learning loop — but can't be evaluated without 01, 02, 03, 05, 07. First correction: "a sophisticated subsystem is not proof of a complete product architecture."

### The five dimensions (applied at every node, including small subcomponents)
- **D1 · Product truth** — exact real-world problem; who experiences it; what they'd do without it; important enough to justify the component?
- **D2 · Functional completeness** — ordinary, edge, adversarial, long-running cases; what it should deliberately refuse; what's missing.
- **D3 · Architecture and algorithms** — representations, data structures, math, learning paradigms, systems primitives; strongest alternatives and why one might win.
- **D4 · Scientific validity** — experiment that demonstrates it; baselines; shortcuts, confounders, distribution shifts; falsifying result.
- **D5 · Engineering excellence** — reliable, secure, observable, efficient, maintainable; crashes, stale data, concurrency, incomplete info, changing requirements.
- Optional sixth cross-cutting question: "What genuinely new capability can we discover that existing methods don't offer?" — novelty must not separate from usefulness.

### Eight depth levels per important component
| Level | Establishes |
|---|---|
| L0 — Purpose | Why must this capability exist? |
| L1 — Observable behavior | What should the user or system experience? |
| L2 — Functional contract | Inputs, outputs, invariants, edge cases, failure behavior |
| L3 — Representations | State, data, abstractions required |
| L4 — Algorithms | Competing mathematical, computational, learning approaches |
| L5 — Adversarial analysis | What assumptions break; exploitation |
| L6 — Experiments | Baselines, data, metrics, confidence, ablations, falsification |
| L7 — Implementation | Production architecture, testing, deployment, continuous improvement |
Move horizontally and vertically. Example: if the why-graph can't faithfully represent the causal source of a decision, don't jump to a better GNN — go back to L3 (is a graph adequate?) or L1 (is causal reconstruction necessary for the promised behavior?).

### Output of a completed node (versioned research record)
1. Actual responsibility and user-visible value. 2. Functional specification and required invariants. 3. Strongest competing designs incl. a fundamentally different paradigm. 4. Evidence for and against each. 5. Unresolved questions, experiments, explicit criteria that would reverse the decision. 6. Status: **exploring / provisionally selected / validated / rejected**. "An architectural choice doesn't become validated just because we've written code for it."

## NODE 00 · PRODUCT DEFINITION

### Three jobs
- **Job A · Control authority** — Can an agent perform only actions it has valid permission to perform? (signed mandate, revocation, exposure permissions, order restrictions). Often exact, testable guarantees.
- **Job B · Control financial consequences** — Keep aggregate exposure, commitments, execution behavior inside an acceptable risk envelope as conditions change (pending-order reservations, correlated holdings, stress, liquidity, repeated trading). Mix of enforceable limits and uncertain risk estimates.
- **Job C · Preserve delegated purpose** — Recognize when an agent no longer acts consistently with owner's purpose, available evidence, or history of its own decisions (misleading documents, self-reinforcing memory, changing theses, authority confusion, long-horizon drift). Requires reasoning about meaning, evidence, preferences; not reducible to cryptographic guarantee.

### Provisional definition (verbatim)
"A control and supervision infrastructure that allows humans to delegate financial actions to autonomous agents while continuously enforcing authority, controlling aggregate risk, and detecting departures from the delegated purpose."
Not a trading agent; not a stock-return predictor; not a replacement for brokerage/exchange/risk infrastructure. "It is the layer that makes delegated financial autonomy governable." Status: first product hypothesis, not approved positioning.

### First architectural tension — thesis-time judgment
System One map: model judges a thesis once; each later order proves in code it belongs to the judged thesis (elegant, low latency). Failure sequence: thesis opened on credible earnings → System One approves → three weeks later adverse info → agent keeps trading under the original thesis → every order still has a valid thesis ID. "The thesis-membership check alone cannot guarantee the thesis is still appropriate." Open questions: what invalidates a thesis; what changes require rejudgment; how expiration works; can one thesis safely authorize a long sequence of significant actions? Reason not to accept the hot-path architecture yet.

### Time and evaluation — five temporal scales
| # | Scale | Unit | Failures exercised |
|---|---|---|---|
| 01 | Milliseconds–seconds | An order decision | Signature, permissions, risk reservations, concurrent requests |
| 02 | Minutes–hours | An execution workflow | Partial fills, cancellations, broker uncertainty, reconciliation |
| 03 | Days–weeks | A trading thesis | Evidence changes, thesis invalidation, repeated orders, costs |
| 04 | Weeks–months | A delegation episode | Owner amendments, portfolio drift, conflicting info, agent memory |
| 05 | Quarters–years | A continuing financial mandate | Changing objectives, accumulated decisions, adaptation, persistent errors |
- Existing CS-1000 spec: cases of 40–250 decisions, weeks or months, ≥10% spanning > 1 year — "reasonable starting hypothesis".
- Rule: "case length should ultimately be derived from the failure being tested, not from a target number of pages or decisions." Double-execution bug: milliseconds. Poisoned memory abandoning purpose: ~80 decisions, several months.
- Branch 08 to define an evaluation hierarchy: individual decisions, workflows, agent trajectories, multi-agent portfolios. CS-1000 should not be the only measure.

### Research sequence (traversal plan, not a waterfall)
1. Product boundary and target failures (user, workflows, threat models, outcomes, non-goals).
2. Functional architecture (derive capabilities from workflows incl. supervision, financial state, execution; find missing functions first).
3. System One's cognitive architecture (16 functions, recorder, why-graph, evidence semantics, judgments, calibration, escalation, adaptation — are these the right primitives?).
4. Risk, authority and execution (cryptographic delegation, risk math, concurrency, reservations, broker adapters, consistency, recovery).
5. Simulation, training and scientific evaluation (case horizons, data generation, real-world grounding, adversarial evals, quality-first model comparisons).
6. Production-grade integration (reliability, security, observability, DX, institutional adoption, proof of incremental value).

### Three principles
1. **Don't inherit architectural choices without re-examining them.** Reviewable: Clef-flash 9B, the monotone boosted-tree combiner, the why-graph's minimum-trust propagation, conformal risk control at 5%, even predicting owner endorsement.
2. **Optimize for genuine capability before convenience.** Quality demonstrated on realistic, independent, difficult cases — not parameter count or synthetic benchmark score.
3. **Distinguish a mathematical guarantee from a measured behavior.** Signed contract validated exactly within a trust boundary; classifier accuracy measured; conformal bound depends on calibration/deployment assumptions; true intent cannot be read from explanations.

### Next node announced
Node 01 — "Who needs OrderGuard, and for exactly what?" Start from a concrete financial-autonomy workflow: actors, responsibilities, institutional controls, human interventions, failure modes, outcomes → "smallest functionally complete product, rather than simply the smallest implementation."
