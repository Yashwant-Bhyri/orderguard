# Integration Review 01 — "From trustworthy information to trustworthy autonomy" (pasted document)

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 10 of 35 (ChatGPT worked 2m 59s). ~23k characters, read in full. Sits between Node 01 and Node 01.1. Header: "OrderGuard Research Atlas — Integration Review 01 · REVIEWING THE ADDITIONAL RESEARCH · NOVEMBER 20, 2026".

## Founder's ask (short quote)
Founder attached "Pasted text(9).txt" from "another agent": "Some of it might be redundant ... Some of it might be an extreme ... precautionary case ... this might be the blockchain thinking instead of like cryptography ... judge, pick things if required, readjust or recalibrate if required. And then let us continue."
The pasted document is titled **"OrderGuard's foundational thesis: From trustworthy information to trustworthy autonomy."** Its text is not in the share; only ChatGPT's review is.

## Central intuition accepted, then refined
- Accepted: "Protecting an agent's ability to execute an action is insufficient if the information, assumptions, and intermediate beliefs producing that action have already become corrupted."
- Refined principle (verbatim): "OrderGuard should not try to guarantee that everything an AI agent knows is true. It should control which information is admissible as evidence for consequential financial actions, and preserve the ability to enforce or withdraw authority independently of the agent."

## 1. Adopt / modify / reject table
| Idea from document | Verdict | Why |
|---|---|---|
| Distinguish investment risk from autonomy risk | Adopt | Keeps OrderGuard from becoming stock-picking/optimization |
| Source provenance and integrity | Adopt | Foundational for evidence-grounded supervision |
| Track entity, metric, period, units, source for facts | Strengthen | Detects numerical binding errors central to System One |
| Track what was knowable at decision time | Strengthen | Historical correctness, replay, long-horizon judgment |
| Provenance-aware context and memory | Adopt selectively | Must not mandatorily replace every agent's memory |
| Blockchain or Merkle transparency for all financial information | Defer | Integrity matters; distributed transparency not justified |
| Full eight-layer trust stack | Reorganize | Overlaps the eight product branches |
| Require evidence for consequential decisions | Adopt with nuance | Must support forecasts, hypotheses, authorized speculation |
| Continuous purpose supervision | Already central | Why System One is researched |
| "Every action is verifiable" | Narrow the claim | Some properties provable; semantic justification and owner endorsement uncertain |
No ninth branch. Strengthens Branch 03 (Information & Evidence), 04 (System One), 07 (Continuous Supervision), 08 (Evaluation & Assurance); interfaces with authority and execution.

## 2. Component: **Evidence admissibility** (most valuable addition)
- Reframe from "Can we make every piece of financial information cryptographically trustworthy?" to "What evidence is an autonomous financial agent permitted to rely on when exercising a particular financial authority?" Treasury agent needs verified cash balances before paying; trading agent may act on an uncertain forecast.
- **Five-object information pipeline:**
  1. **Source artifact** — original filing, vendor feed response, broker message, owner instruction
  2. **Bound facts and assertions** — Entity · Metric · Value · Unit · Period · Source span · Timestamp
  3. **Agent claims and derivations** — reported facts · calculated values · estimates · hypotheses
  4. **Decision evidence bundle** — relevant claims, supporting evidence, contradictions, uncertainty
  5. **Policy-conditioned authorization** — are this action's evidence requirements, authority and risk constraints satisfied?
- Example "correct number used incorrectly": audited filing reports revenue $1.25 billion for fiscal 2025; agent says "$1.25 billion of revenue in the most recent quarter". Three checks: **Source integrity** (authentic, unchanged — hashes, authenticated retrieval); **Numerical binding** (same company, metric, accounting basis, period — largely deterministic with XBRL concepts, reporting periods, entity IDs, source spans + semantic reader); **Decision justification** (does it support the action under the mandate — open-ended, may need System One).
- Rule: evidence admissibility = explicit interface between information system and authorization system, "not ... buried inside an opaque risk score."

### Terminology correction — "PROVEN"
System One uses proof status **PROVEN** when number, unit, entity, period match a trusted document. That establishes "This recorded assertion accurately matches a value in this authenticated document", not "objectively true, financially complete, or sufficient justification". SEC says filing review doesn't guarantee completeness/accuracy (pill "Filing Review Process"). Keep separate states: **source authentication, extraction correctness, semantic support, decision justification**.

## 3. Cryptography — what to actually build
Document recommended: immutable object store + versioned fact database + Merkle transparency log + digitally signed evidence receipts. Merkle log judged premature; "cryptographic machinery should follow an identified adversary."
| Threat | Mechanism |
|---|---|
| Someone modifies a stored document | Content hashing, immutable storage, access controls |
| Malicious source impersonates another | Authenticated connectors, identity verification, signatures when available |
| Model misreads an authentic document | Structured fact binding, semantic verification |
| Someone rewrites historical audit evidence | Append-only logs, signed checkpoints, independent backups |
| Two organizations distrust each other's audit records | External witnesses, transparency proofs, independently operated log |
Merkle transparency logs fit when independent parties need inclusion/consistency proofs — Certificate Transparency, IETF SCITT (pill "rfc-editor.org +1").
**Progression:**
- **V1 — Content-addressed evidence and versioned records:** original bytes, SHA-256 digest, source identity, retrieval metadata, versioned fact extraction; never overwrite history.
- **V2 — Signed receipts at trust boundaries:** decision and execution receipts signed with keys outside the agent runtime; signature attests what OrderGuard observed and checked, not truth of the claim.
- **Conditional — Merkle transparency and external anchoring:** only for cross-organization verification or a malicious-operator threat model.
Distinguish a source signing data vs OrderGuard signing a record of retrieved data. "No blockchain roadmap is justified yet."

## 4. Component: **Time-aware evidence** (higher priority than Merkle)
| Time | Meaning |
|---|---|
| Economic/reference time | Period or event the data describes |
| Publication time | When publicly/contractually available |
| Observation time | When OrderGuard/connector retrieved it |
| Agent-visibility time | When it actually became available to the agent |
| Revision time | When an earlier assertion was corrected/superseded |
Example: filing published 10:00, reaches agent feed 10:07; order at 10:04 gets no credit for it. After a restatement, don't replace historical knowledge with later knowledge. → **bitemporal or richer event-time modeling**. Foundational for System One and the harness: label correctness, lookahead prevention, replay, freshness, long-horizon eval. Existing `model_view_at` is "a good start"; question is whether its timestamps represent real availability, not just synthetic publication chronology.

## 5. Three challenges to the document
- **A. Don't make every speculative action look invalid.** Under an authorized speculative mandate: "I estimate a 60% probability that semiconductor demand will accelerate next quarter." Treat as a **forecast** requiring identifiable assumptions, uncertainty representation, compliance with permitted strategy. Reported fact, estimate, investment hypothesis, owner preference → different verification rules.
- **B. Why-graph minimum-trust propagation too blunt.** Agent reads unreliable blog, finds contradiction in authenticated filing, correctly rejects blog — min-trust contaminates. Claim with two strong independent sources + one weak shouldn't be worthless. Introduce **typed relationships: `supports`, `contradicts`, `derived_from`, `quotes`, `mentions`, `authorized_by`**; propagation semantics depend on relation. Could substantially reduce false holds. Background: W3C PROV (entities, activities, agents, derivations) (pill "w3.org").
- **C. The agent may omit evidence rather than falsify it.** Five favorable facts cited, one decisive negative disclosure omitted; every citation authentic. A graph of only cited evidence can't find omission. Research: **independent counterevidence discovery** — search approved sources for contradictions, missing qualifying conditions, invalidated assumptions, relevant alternatives; report whether the material record was adequately examined. Limitation: can't prove no contrary evidence exists. Question: how much contradiction detection within bounded, auditable retrieval, at what cost in false alarms and latency.

## 6. Trusting vs controlling information — proposed trust-boundary model
Document's three boundaries: what enters the agent; what it believes and decides; what it is permitted to cause. Adjustment: we can't control what a model believes (parametric knowledge, unsupported hypotheses, unobservable reasoning); we can control where outputs become consequential.
Four layers:
1. **Information environment** — authenticated sources, versioned data, evidence provenance
2. **Autonomous cognition** — agent reasoning, hypotheses, plans, memory — "Partially observable and not intrinsically trusted"
3. **Decision evidence and supervision** — check claims, verify bindings, examine contradictions, evaluate purpose
4. **Enforceable execution boundary** — signed authority, financial constraints, reservations, reconciliation
Agent remains untrusted even with authenticated input. Quoted structured evidence cards don't fully neutralize prompt injection; enforcement must protect tools and credentials independently of the LLM (pill "OWASP Cheat Sheet Series").
Principle (verbatim): "We don't need to guarantee that the agent's cognition is reliable. We need to make its financially consequential actions dependent on independently enforceable conditions, while improving our ability to detect when its cognition has gone wrong."

## 7. Atlas changes
- **03 Information & Evidence — expanded:** explicit evidence lifecycle: source acquisition, authentication, versioning, fact binding, temporal visibility, derived claims, decision evidence requirements.
- **04 System One — refined:** proof semantics, typed edges, counterevidence discovery, uncertain forecasts, provenance vs cognitive causation.
- **07 Continuous Supervision — expanded:** re-evaluation when material evidence is corrected, an assumption invalidated, or an active thesis's provenance changes.
- **08 Evaluation & Assurance — expanded:** evidence binding, temporal correctness, contradictory sources, source laundering, selective omission, authorized speculation, evidence-triggered recovery.

### Experiments introduced
| ID | Capability |
|---|---|
| E-INFO-01 | Structured facts prevent entity, period, metric, scope binding errors? |
| E-INFO-02 | Evaluate historical decisions without future leakage? |
| E-INFO-03 | Distinguish source authentication from semantic correctness? |
| E-INFO-04 | Find consequential contradictory evidence the agent omitted? |
| E-INFO-05 | Preserve legitimate speculative decisions without excessive false holds? |
| E-INFO-06 | Does full provenance-aware supervision beat a simpler evidence-checking baseline? |
Configurations: ordinary source retrieval; structured evidence verification; richer provenance-and-supervision design. Held-out documents/workflows, independently validated answers, report detection and useful-work preservation. Accept complexity only on measurable advantage (CS-1000 showed generators can flatter an architecture).

## 8. Back to Node 01.1 — workflow candidates
- **Candidate A — Active investment management:** researches companies, opens theses, proposes trades, adapts. Strong for reasoning, evidence quality, uncertainty, adaptation, long-horizon drift.
- **Candidate B — Capital-preservation treasury:** manages a business reserve, preserves payroll liquidity, satisfies restrictions, responds to changing obligations. Strong for authority, measurable obligations, real consequences, temporal evidence, precise delegation boundaries.
- **Provisional choice: capital-preservation treasury as first scientific reference workflow**; active investment management as a later generality test. Example purpose: "Keep enough available cash to meet the next payroll, insurance premiums and operating expenses while investing only the permitted surplus."
- Correction: the key evidence here may not be SEC filings but payroll forecasts, bank balances, broker positions, settlement status, vendor obligations, authorized owner instructions. "Evidence infrastructure must be driven by the delegated task". Don't let one treasury case dictate architecture for all agents.

## Working thesis V0.3 (verbatim)
"**Governable financial autonomy, grounded in accountable evidence.** OrderGuard enables humans and institutions to delegate financial responsibilities to autonomous agents while maintaining enforceable control over authority, consequential actions, aggregate risk and the evolving purpose of the delegation. Its supervision layer evaluates the evidence and observable decision history supporting those actions. Its execution boundary remains independently enforceable, even when the agents' information, reasoning or behavior become unreliable."
Research principle: **"Prove what is provable. Measure what is uncertain. Never let uncertain intelligence manufacture financial authority."**
