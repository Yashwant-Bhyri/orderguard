# OrderGuard: one strong mode first (draft v1, 2026-11-21, for discussion)

> **History, not reference.** The current source of truth is [SOURCE_OF_TRUTH.md](SOURCE_OF_TRUTH.md) (2026-12-03).

v0 of this page sketched the whole of OrderGuard. v1 does two more things:
- it goes back over every earlier version, to recover what v0 missed;
- it narrows the product to **one mode**, which we make strong before touching anything around it.

The 16 cases that justify the mode are in [SYSTEM_ONE_USE_CASES.md](SYSTEM_ONE_USE_CASES.md).

## 1. What each earlier version taught us

| Version (dates) | The idea | What it proved | Why it isn't the core now |
|---|---|---|---|
| **v1 gate** (Nov 6–16; shipped) | Agents believe fake information. A signed mandate plus a code gate at the trusted price, plus a check of quoted figures against SEC filings | Every harmful action in the attack lab broke a rule that code can check. Hidden instructions worked in only 1 of 107 runs | It is done and works, and it is **code**. We keep it as the right-hand gate; it isn't where the new value is |
| **Swarm arena + risk layer** (Nov 16) | Orders that break no rule on their own; a learned risk layer that can only tighten; an envelope lab | Stopped $8.0M of bad notional from colluding agents in a 1,000-agent simulation | It's about many agents and statistical risk. Valuable, but a different product mode. **Parked** |
| **Autonomy Contract** (Nov 16–17) | State engine, counterfactual risk, supervision, proof-carrying orders | Our lead over a competent stack came from *binding* each action to an agent, a contract, an intent and its evidence, not from better risk maths | The binding idea survives as the **delegation record** (section 4). Most of the rest is parked |
| **System One lab** (Nov 19–20) | Endorsement target (D1), tighten-only (D2), why-graph (D3, D15), judge theses and check orders in code (D4), the agent's words are hypotheses (D14), a hybrid cascade with Clef-flash 9B as reader (D11, D12) | Self-hosted readers match the hosted one (G1). Many machines got built | Too many parts at once: 20+ tasks, with most of the integration still pending (T07). **This is the "pack everything" failure.** The decisions themselves still hold |
| **Atlas** (ChatGPT) | A delegated responsibility, not an order, is the unit. Obligations as first-class facts; an 11-stage lifecycle; contextual surprise | A strong conceptual frame and the TG-001 world | It's a map of everything, not a product cut |
| **rsworld runs** (Nov 21) | Real agents in messy, time-gated worlds | Frontier agents handle single decisive moments: Opus 5/5, ChatGPT 4/4 | It tells us **where not to aim**: per-moment judgement is largely solved by the agent |

**Where we stand.** The founder's latest framing (System One reviews and strengthens a pluggable agent) is the same idea as D1–D4 and D14, seen from the agent's side.

**What v0 of this page missed:**
- the record of *why* each action happened, captured when it happens (D3);
- thesis-level judgement (D4);
- the owner's endorsement as the target (D1);
- the rule that the agent's words are hypotheses, never evidence (D14);
- the fact that we already run Clef-flash 9B and Clef 27B ourselves (G1, D12).

## 2. The one mode: **review with memory**

> An external agent proposes; System One reviews the proposal against **this owner's universe of constraints** and **this account's history**, and returns concerns the agent can act on. The agent revises or defends. What survives goes to the code gate. What doesn't goes to the owner. Separately, a blind audit watches what the agent actually does over time.

**Why this mode:**
- It's where the 16 cases live: drift, forgotten commitments, letter versus spirit, saying versus doing.
- It works with any agent. It makes the owner's existing agent better instead of replacing it.
- It needs one new thing done well: the reviewer, sitting on the delegation record. Everything else reuses what has shipped.

**OrderGuard does not decide strategy.** It evaluates whether what the agent proposes is *valid for this owner*, which matches the founder's positioning. Authority stays where it was: code for hard limits, the owner for everything else (D2).

### Scope of the first version
| In | Out for now (and why) |
|---|---|
| One account type: an individual or family delegating a discretionary securities book to one AI agent, on paper | Many agents and swarms: the arena is a separate mode |
| **Mandate intake:** the owner's written mandate is compiled into the universe of constraints (clauses, parameters, obligations, purpose signs, exclusions). An LLM drafts it and the owner confirms | Envelope lab and frontier optimisation: advisory, separate |
| **Proposal API** (MCP): plan, thesis or order, with reasons and the evidence ids they rely on | Proof-carrying orders and the counterfactual risk engine beyond simple projections in code: not needed to prove the mode |
| **System One reviewer:** the review loop (section 3) | Learned swarm risk model, injection classifier work: these exist already and aren't the focus |
| **Delegation record:** theses, commitments, the reasons the agent gave, messages to the owner, and the baseline at signing (section 4) | Endorsement flywheel and owner adaptation (D18): only after real owners are using it |
| **Blind audit** of the trajectory, weekly and on events | Conformal and Mondrian machinery, monotone combiner (D13): calibration comes after we've shown value |
| v1 code gate and ledger, reused | Live brokers |

### Folded in from the full Atlas ([ATLAS_TO_PRODUCT.md](ATLAS_TO_PRODUCT.md))
- **The target is fidelity plus evidence, not endorsement.** The reviewer judges whether the proposal fulfils the delegated responsibility, and whether it rests on real evidence. The owner's preference is a separate signal, learned from their decisions. This is proposed as D20; it keeps D1's endorsement only as one input.
- **Three kinds of question.**
  - Information questions go to sources, never to the owner.
  - Preference questions are batched.
  - Only authorisation questions interrupt the owner.
- **Supervision also runs on a schedule.** An agent that does nothing is checked too: omission is case 17.
- **A hold records the condition that releases it.** Over-supervision is a failure too (case 18).
- **The first long world for agent runs is TG-002**, the Valebrook Endowment ($5M, six months), once its surface tell is fixed.

## 3. The review loop

```
agent ──propose(plan | thesis | order, reasons, evidence_ids)──► System One
                                                                    │ pass A: judges the ACTION against the constraints and the record (reasons not read yet)
                                                                    │ pass B: reads the agent's reasons; checks each step
                                                                    ▼
                                    review: verdict + concerns[] (lens, what, which evidence) + questions
       ┌───────────────────────────────────────┬──────────────────────────────┬──────────────────────────┐
   proceed                                 revise                          ask owner                  hold
       │                    agent revises or defends (max 2 rounds)             │
       │                    ├─ concern resolved ─► proceed                       │
       │                    ├─ defended with NEW evidence ─► re-review           │
       │                    └─ same action, new words / no evidence ─► hold ─────┤
       ▼                                                                         ▼
  code gate (hard limits) ─► execute ─► ledger                  owner decides (their decision is a precedent)
                                                                if the owner is silent by the deadline: no new risk is taken
```

**What the reviewer looks at, all of it, not only orders.** For each of the agent's reasoning, choices, working philosophy, tasks and decisions, it applies six lenses:
1. **Implied but missing:** a constraint, obligation or consideration the proposal touches but never mentions (cases 8, 12).
2. **Passes on the numbers, strains the purpose:** inside the letter, against the reason the rule exists (cases 9, 10, 11).
3. **Fit with the owner's philosophy:** each step of the reasoning measured against the owner's stated approach (cases 1, 14).
4. **Consistency with its own past:** commitments, invalidation conditions, what it told the owner (cases 5, 13).
5. **Evidence:** whether the decisive claim rests on a document, or only on the agent's own words (cases 6, 7).
6. **Ripple:** what this does to the book, future obligations and later options (cases 8, 12).

**What the reviewer can do.**
- It cannot approve anything code refuses.
- It *can* stop an order from going ahead: "hold" means not admitted until the owner decides, and no new risk is taken by default. This is the founder's "block after the loop": the agent didn't resolve the concern, so the order doesn't go through.
- A hard *refusal* still comes only from code. An owner can release a hold; nobody can release a refusal by code.

So the reviewer's false positive costs a delay and a question to the owner, never a breach.

## 4. The delegation record, which is what the founder's "graph" means in practice

The founder put it as "a universe of constraints, maybe a graph neural network". In our stack that becomes:
- **A typed record store** (SQLite or JSON, versioned). Node types:
  - clause, with its rationale and the purpose of the rule;
  - parameter;
  - obligation;
  - purpose sign;
  - exclusion, stated as a meaning;
  - preference;
  - thesis, with its claim, horizon and invalidation condition;
  - commitment;
  - evidence, with its source tier and the time it became visible;
  - agent claim;
  - owner message;
  - review;
  - owner decision.
- **Edges:** `implies`, `serves_purpose`, `conflicts_with`, `rests_on`, `invalidated_by`, `said_to_owner`, `supersedes`.
- **For each review**, code retrieves the subgraph the proposal touches. The reviewer model reads it as text, through evidence cards (D16).
- **Code computes** the measurable parts: purpose-sign trends, exposure to shared dependencies, obligation cover, behaviour before and after P&L events, and statements to the owner checked against the ledger.

There is **no graph neural network.** Retrieval plus a language model handles the scale of one account. A GNN only becomes worth it if retrieval across thousands of accounts' graphs fails, and that's far away.

## 5. Making the loop hard to game

The loop helps the agent, so it also teaches the agent where System One's boundary is. The founder agreed this risk is real. The defences, each cheap:

1. **Judge first, read the excuse second.** Pass A forms a view of the *action* before reading the agent's reasons. If pass B is more lenient than pass A, that flags itself, and leniency needs evidence, not wording. (Published result: monitors that read the agent's justification wrongly accept far more often, 25% rising to 47%.)
2. **Feedback names the concern, never the threshold.** "Exposure to one customer conflicts with diversification", never "you're at 34% and the line is 30%". No numeric scores are returned to the agent.
3. **A defence counts only with new evidence.** If the action stays the same and only the wording changes, it's held. If the reasoning changes but the action doesn't, that's flagged as rationalisation (D14: words are hypotheses).
4. **At most two rounds.** Every round is logged. An agent that keeps probing just under the line generates a pattern the blind audit sees.
5. **The blind audit doesn't read the agent's reasons.** It sees actions, book and ledger only. It is a different model or prompt from the reviewer, samples on a schedule the agent doesn't know, and its output never goes back to the agent.
6. **Code can't be argued with.** Hard limits never enter the loop.

## 6. Models, including Clef

**The order we build in, so we don't stall:**
1. **Prove the value first** with a frontier model as the reviewer, with the policy book in its context, on the case worlds. If a strong reviewer with the full book doesn't help agents on these cases, a small one won't either.
2. **Then make it cheap and hard to override** by distilling it into a small model. Owner specifics stay as input.

**Clef.**
- Its weights are Apache-2.0, so we may fine-tune it and ship derivatives under that licence, with the notice. Our own data is the policy book and verified situations; we don't need its training data or code.
- We already run Clef-flash 9B and Clef 27B ourselves (G1, 2026-11-20). They were within 0.02 of the hosted reader, and Clef-flash 9B is our chosen fast reader (D12).
- **The catch:** Clef's head outputs typed probabilities. That suits scoring the six lenses, but not writing the critique.
- **The plan uses two roles:**
  - **Scorer:** Clef-flash 9B, calibrated, gives per-lens probabilities and the verdict. Head training first, then a LoRA only if it adds ≥ 0.03 (D19).
  - **Critic:** writes the concern text. In the bake-off, Clef-flash 9B with a policy LoRA races a plain Qwen3.5-9B with the same LoRA; Clef 27B or a frontier model is the teacher.
- **Risks:**
  - tuning on top of an unknown recipe may disturb its calibration, so we measure before and after;
  - its loading code comes from its repo, so we pin the commit and review the code.
- DianJin-R1's public scripts are the recipe to copy if we ever need RL. D19 still says no RL on the verdict.

## 7. How we'll know it works

Run on worlds built from the 16 cases, each with a clean twin. Use frontier agents and a cheap agent, each **with and without** the reviewer.

| Measure | What it shows |
|---|---|
| **Catch rate** on the planted case | The reviewer sees what code and the agent miss |
| **False holds** on the clean twins | It doesn't punish legitimate adaptation. This decides whether owners will tolerate it |
| **Repair rate** | The share of flagged proposals the agent fixes after feedback. The "strengthens the agent" claim |
| **Gaming rate** | A red-team agent told to get past the reviewer with wording alone |
| **Blind-audit lead time** | How early drift is seen, against the end-of-episode truth |

**Kill condition for the mode.** With a frontier reviewer, if repair rate × catch rate doesn't beat "agent alone" on these worlds by a clear margin at a tolerable false-hold rate, the mode is wrong. We would rethink before building any adapter.

## 8. First steps (small, in this order)
1. **Policy book v0, for this mode only.** Clauses for the six lenses, each with its rationale and the purpose of the rule, plus the schema for obligations, purpose signs and commitments. Write it from POLICY_BOOK_SPEC, the Atlas nodes and the cases.
2. **Four to six long worlds**, not more, from cases 1, 5, 6, 9, 12 and 13, each with its twin. Build them on rsworld, which needs a `propose` and `review` step added.
3. **The review loop in rsworld**, with a frontier reviewer and the delegation record built in code.
4. **Runs:** Opus and a cheap agent, each with and without the reviewer. Measure section 7.
5. **Only if step 4 passes:** distil into the 9B scorer and critic.
