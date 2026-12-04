# Atlas, component by component: where each piece lives in the product (draft, 2026-11-21)

**Source.** The digest of the full Atlas chat (Nodes 00 to 01.4F, 35 turns), in [research_notes/Atlas conversation 1/](research_notes/Atlas%20conversation%201/00_INDEX.md).

**The product cut.** Everything is placed against the one mode in [ORDERGUARD_SHAPE.md](ORDERGUARD_SHAPE.md), **review with memory**.

**Placement labels.** Each component is placed as one of:
- **Schema:** a data shape;
- **Code:** deterministic;
- **Harness:** the API and runtime around the agent;
- **S1:** System One's judgement;
- **Agent:** left to the external agent;
- **Owner:** a human decision;
- **Parked:** not in the first version, with the reason.

**First, a fact that matters.** Across every node, ChatGPT states that no frontier model, System One or real agent was ever run. Every Atlas number is a deterministic diagnostic scored against answers the case author wrote. The Atlas is a strong *map*. It is not evidence yet.

## 1. Where the Atlas and our mode agree, independently
- **01.2B §5.4, "assistance rather than approval prediction":** System One helps the agent stay faithful ("verify this assumption", "this conflicts with an established obligation", "consider a smaller action") so the agent can correct itself without the owner. This is the review loop.
- **01.4F §7, the agent–supervisor interface:** the agent proposes; the supervisor inspects the agent's recorded view, queries evidence independently and issues a typed response; the next observation the agent gets includes that feedback. The order is also checked by an independent paper controller.
- **01.4G is announced but not written:** "Corrective Supervision & Cooperative Agent–Supervisor Interaction". It is the node for our mode. We are building what the Atlas was about to specify.

## 2. Component placement

### Node 01.1: the anatomy of a delegation
| Component | Placement | In the first version as |
|---|---|---|
| **The onion case:** rules satisfied, the task failed | S1 | The founding test: lenses 1 and 2 (implied but missing; passes on the numbers, strains the purpose) |
| **Four statement types:** permission, prohibition, obligation, preference | Schema | Node types in the delegation record. Obligations carry `due`, `amount`, `account`, `funding_sources` and `evidence_required` |
| **Recovery actions:** stop, contain, reconcile, restore, de-risk, re-strategise | Parked, except *stop* and *contain* | The first version holds or asks. De-risking proposals come later |
| **Contextual surprise:** "unusual ≠ wrong" | S1 | Case 16, plus twins. Unusual alone must never trigger a hold |
| **Three oversight situations:** routine (A), resolvable by investigation (B), needs authority (C) | S1 → Harness | The verdict set: proceed (A); investigate first (B), done by System One's own queries before anyone is asked; ask the owner (C) |
| **Persistent delegation state D_t** | Schema + Code | The delegation record |

### Nodes 01.2 and 01.2A: constraints and obligations
| Component | Placement | In the first version as |
|---|---|---|
| **Three targets:** owner preference, delegation fidelity, evidentiary soundness (a challenge to our D1) | S1 | **We accept the challenge.** The reviewer's target is *fidelity plus evidentiary soundness*. The owner's preference is a separate signal, learned from their decisions. A new D20 will record this |
| **Constraint compilation:** owner language → typed requirements, with unresolved meanings flagged | Harness (LLM) + Owner | Mandate intake. The LLM drafts typed requirements; the owner confirms; ambiguities become questions at signing, not surprises later |
| **Applicable-requirements packet** (per action: authority, applicable requirements, current state, missing facts) | Code | Exactly the slice of the delegation record the reviewer reads (ORDERGUARD_SHAPE §4) |
| **Supervisor tools:** `get_applicable_requirements`, `inspect_obligation_state`, `evaluate_consequences`, `find_conflicts`, `request_evidence`, `propose_intervention` | Harness | System One's own tool set. "The model must have access to authoritative constraint-state tools, not merely a memory of what the constraints supposedly are" |
| **A child mandate can only narrow its parent (A_child ⊆ A_parent); lexicographic priorities** | Code | Precedence in the policy book (POLICY_BOOK_SPEC §4) |
| **Temporal deontic logic; contrary-to-duty** | Parked | Formal methods beyond what one account needs |

### Node 01.2B: discretion under incomplete instructions
| Component | Placement | In the first version as |
|---|---|---|
| **Justification vector J(a):** authority, evidence, obligation impact, contextual regret, unresolved uncertainty | S1 | The structure of a review: each concern names the dimension that drives it. The six lenses map onto it |
| **Question types:** information, preference, authorisation | S1 → Harness | Information questions go to sources first, never to the owner. Preference questions are batched. Only authorisation questions interrupt |
| **Value-of-information rule for asking** | Parked | A simple rule (ask only for authorisation, or when both options carry material cost) until owner data exists |
| **Experiment B4:** endorsement versus fidelity labels | Eval | Our situation records carry separate labels for fidelity, evidence and owner preference |

### Node 01.2C to 01.2F: workload, tournament, worlds
| Component | Placement | In the first version as |
|---|---|---|
| **Ten cognitive capabilities C01–C10** | Reference | A checklist for the policy book; not built as ten modules |
| **Two invariants:** "intelligence cannot create authority"; "supervision must not silently redefine the responsibility" | Code + S1 | The first is D2, tighten-only. The second becomes a rule that the reviewer may not invent requirements, and every concern must cite a clause or a record |
| **Architecture tournament, A0–A5, gates G0–G6** | Parked | Replaced by section 7 of the shape doc: frontier reviewer versus none first, then distil |
| **TG-001 (North Quay reserve)** | Eval | The pattern for case 12 |
| **TG-002 (Valebrook Endowment, $5M, 6 months)** | Eval | **The first long world to run real agents on** (01.4F built a runner with 840 records and 131 checkpoints, and ran no LLM). Our TG002_REVIEW found a surface tell (`kind=ROUTINE_METRIC`) to fix first |

### Nodes 01.3 to 01.3F: lifecycle, protocol, assurance
| Component | Placement | In the first version as |
|---|---|---|
| **The lifecycle's 11 stages; three planes** | Reference | Only these stages are in the first version: construction (intake), operation (proposals), assessment (review), admission (gate) |
| **Atomic admission** (committed + reserved + new ≤ budget), "release ≠ authorise", OUTCOME_UNKNOWN | Code | Already in the v1 gate and ledger. Release of a hold needs the owner, never System One |
| **Overdue ≠ violated** (OVERDUE_UNVERIFIED, FULFILLED_LATE) | Code | Obligation states in the record |
| **Invariants I-01 to I-25, TLA+, assume–guarantee, assurance case AC-0 to AC-9** | Parked | Assurance engineering for a later, regulated version |
| **Observability, 01.3E:** knowledge levels, coverage vector, "the supervisor cannot judge what it cannot see" | S1 + Harness | The reviewer must say when its verdict rests on missing data (`missing_facts` in the packet), and the harness logs what the agent saw |

### Node 01.4A to 01.4F: cognition, memory, long horizon
| Component | Placement | In the first version as |
|---|---|---|
| **Six memory categories:** normative, operational, evidentiary, belief, commitment, decision | Schema | The delegation record's node types, grouped as these six |
| **The memory invariant:** "summarising, retrieving or repeating never changes truth or authority class" | Code | Enforced on every write. This is the defence against **authority laundering** ("the owner approved this concentration", promoted from an agent note to a fact). It is the same rule as D14 |
| **Update contract Z_{t+1} = U(Z_t, e):** a filing revises beliefs, never the mandate; an agent note is a hypothesis | Code | The record's write rules |
| **Decision-conditioned retrieval** (BM25 16/16 in a 429-record test) | Code | How the reviewer's slice is assembled. Start with BM25 plus links; no embeddings unless retrieval misses |
| **Scheduled plus event-driven monitoring** | Code + S1 | The blind audit is scheduled. Evidence-status changes trigger a re-check of the theses that rest on them (case 7) |
| **Six long-horizon failures:** purpose drift, invalidated thesis, evidence laundering, **omission**, **excessive supervision**, operational inconsistency | S1 / Code | The first three are cases 1, 5–7 and 6. **The new two become cases 17 and 18** (see the use-case doc). Operational inconsistency is code |
| **"Novelty ≠ drift"; "a thesis losing support ≠ mandatory sale"** | S1 | Clauses in the policy book, and the reason every case has a clean twin |
| **Historical fidelity:** no hindsight blame | S1 | The reviewer judges what was knowable at the time (visible-at on every piece of evidence) |
| **Contenders F0/F1/S0/L0/L1/H0; formal planner 18/24** | Eval | The baselines in our runs: code-only rules (F0), frontier reviewer (L1), and later the distilled reviewer |
| **Training ladder (01.4A); 01.4H "post-training" (announced, not written)** | S1 | Our ladder: frontier with the book in context, then distillation into the 9B scorer and critic (shape doc §6) |

## 3. What this changes in the shape doc
1. **The target changes from endorsement to fidelity plus evidence**, with owner preference as a separate signal (proposed D20, which supersedes D1's sufficiency).
2. **Two more cases:** omission (the agent goes quiet and a duty lapses) and excessive supervision (a hold outlives its reason).
3. **Three kinds of question**, and only authorisation questions interrupt the owner.
4. **Supervision runs on a schedule, not only on proposals.** An idle agent is checked too.
5. **TG-002 is the first long world** for the agent runs, once its surface tell is fixed.
