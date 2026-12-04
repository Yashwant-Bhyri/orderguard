# Node 01.3D — Formal Assurance vs. Implementation Reality

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 26 of 35 (ChatGPT worked 7m 2s). ~26k characters, read in full. Header: "NODE 01.3D · FORMAL ASSURANCE VS. IMPLEMENTATION REALITY — Can we trust the implementation to preserve the protocol we verified?"

## Founder's question
"yes please" (accepting 01.3C's proposed next node).

## Four gaps to close
- **Specification gap** — does the formal model describe required delegation behavior completely and correctly?
- **Refinement gap** — do concrete state transitions correspond to permissible model transitions?
- **Environmental gap** — do database, broker, network, clock, authorization infrastructure satisfy the proof's assumptions?
- **Semantic gap** — does the system correctly understand the human responsibility the protocol protects?
Context: 01.3C explored 28,738 states and found counterexamples to six defective variants — valid only within that model and bound.

## 1. What the repository actually establishes (ChatGPT inspected build contract, receiver implementation, Python receiver client, broker adapter)
Foundation: signed mandate validation and a **pinned owner public key**; receiver with persistent **SQLite paper-ledger**; idempotency via **client order identifiers**; revocation and policy-revision; ledger verification, replay, backup; simulated broker and paper receiver returning execution outcomes.
Gap: shipped broker abstraction lacks a real **asynchronous** brokerage integration (partial fills, delayed acks, cancellations, independent settlement reconciliation). Paper receiver records an immediate simulated fill as one controlled ledger effect; real broker = another authoritative system with failures between submission and ack. Extend proven concepts; don't infer live-broker guarantees from paper success.
**Concrete contract-review target found:** the **Python receiver client** correctly represents some network failures as **`outcome_unknown`**, yet the **`ReceiverPaperBroker`** adapter can return an error saying **nothing was placed** — unsafe wording for a real external adapter if the operation may have reached the receiver. Candidate semantic inconsistency for an implementation-level test, not evidence of a duplicated/lost order.

## D1 — Assurance objective
### 2. A proof must say exactly what it proves
Implementation I, abstract spec A, abstraction function α. Refinement objective: **Traces(I) ⊆ Traces(A)** (after abstraction, hiding internal steps, permitted stuttering). For trace **τ_I = e0, e1, …, en**: **α(τ_I) ⊨ A**. The abstraction function must itself be correct (e.g., logging FILLED when broker merely returned ACCEPTED would look conformant if the mapper treats ack as completion) — "the correctness of the refinement mapping is itself part of the trusted evidence."
**Assurance levels A0–A4:**
| Level | Legitimate claim |
|---|---|
| A0 — Specification written | Explicit rules, assumptions, proposed invariants |
| A1 — Bounded model checked | No counterexample within the selected finite state space |
| A2 — Formally established model property | Safety property follows from the model under stated assumptions |
| A3 — Implementation conformance supported | Concrete traces and fault tests agree with the model within defined coverage |
| A4 — Operational assurance supported | Live dependencies and recovery validated under a declared deployment scope |
A4 still can't prove System One understands tacit preferences or that the agent achieves its objective. Target: "a precisely scoped assurance argument backed by independently reproducible evidence," not a generic "formally verified" label.
(Note: A0–A4 = assurance levels here; distinct from contestants A0–A5 in 01.2D/E.)

## D2 — Abstract-to-concrete contract
### 3. Refinement levels
| Level | Artifact | Establishes |
|---|---|---|
| R0 — Normative contract | Authority, obligation, delegation semantics | What an operation is supposed to mean |
| R1 — Abstract protocol | State variables, transitions, safety and liveness | Which behaviors are permitted |
| R2 — Concrete local implementation | Transactions, durable journals, order identities, recovery | Whether local software preserves the protocol |
| R3 — External integration | Broker transport, execution reports, reconciliation, outages | Whether deployment meets assumed external contracts |
Plus an empirical track for contextual reasoning. "only as strong as its weakest unverified boundary."
### 3.1 Concrete transaction contract
Abstract: **Admit(a, N, R, Q) → (N, R′, Q)**, enabled only if authorized under N, no binding intervention in Q, sufficient uncommitted capacity in R. SQL sketch (comments describe required checks, not executable logic):
```sql
BEGIN IMMEDIATE;

-- Read the currently binding policy and intervention state.
-- Verify the exact proposal and current assessment validity.
-- Check used capacity plus outstanding reservations.
-- Insert one uniquely identified admission.
-- Reserve the required resource capacity.
-- Write a durable intent to submit the operation.

COMMIT;
```
Competing admissions mustn't both read the same capacity and commit. Single SQLite authority kernel: writer transaction is a useful serialization boundary; distributed implementation needs equivalent coordination.
**Durable outbox:** reservation + exact submission intent committed together (else crash leaves an unexplained reservation). Outbox ≠ exactly-once broker execution: sender can crash after broker acceptance before recording success; safe retry depends on adapter idempotency/reconciliation — "precisely where R2 ends and R3 begins."
### 3.2 Crash points
| Crash point | Durable local state | Required recovery |
|---|---|---|
| Before admission commit | No admission or reservation | Recover without treating as admitted |
| After admission commit, before dispatch | Admission and submission intent | Recover intent; recheck dispatch conditions |
| After dispatch intent, before known broker receipt | Submission outcome uncertain | Preserve capacity; investigate external acceptance |
| After broker fill, before local ack | Real effect may exist without local knowledge | Reconcile; apply effect once |
Fifth case: revocation after admission but before dispatch — prevent newly authorized dispatch after the revocation point; don't assume in-flight requests can be recalled.

### 4. Concrete fault tests — first results
Separate local research implementation (not a change/validation of the existing receiver): SQLite transactions, durable operation journal, independent trace-replay oracle, simulated external broker with configurable duplicate suppression. Initial: **17 passed**; local transaction model SQLite; external effects mock broker; conformance by independent replay; real financial orders: none.
Exercised: concurrent reservations; process exit during uncommitted SQLite transaction; durable recovery after admission; revocation before dispatch; ack loss; broker retry; partial fills; cancellation races; duplicated execution events; temporary holds; late-obligation evidence. Oracle rejected deliberately altered journal events.
Findings:
- **Atomic local admission works** in the tested schedule: two SQLite connections concurrently request **70 units from 100-unit capacity**; only one admitted.
- **Uncommitted writes recovered correctly:** child process exits with an open transaction; no uncommitted changes persist.
- **Unknown external outcomes remain distinguishable:** outstanding reservation retained when broker ack disappears.
- **External idempotency must be verified:** stable-ID dedup broker accepts one logical order on repeat; variant without accepts two.
- **Cancel request ≠ cancel confirmation:** partial fill during pending cancel; accounts executed quantity; releases only confirmed unfilled remainder.
- **Late completion doesn't erase a missed obligation:** payment after deadline changes current state, keeps historical violation.
Not evidence the production receiver, a live broker adapter, or real owner workflow behaves identically.

### 5. Critical discovery — overdue ≠ violated
Payroll due 5 PM; at 5:01 no confirmation; naïve monitor: "Payroll was missed." But bank may have paid 4:55 and confirmed 5:10 → fulfilled on time; only information late. Distinguish **"Payment not observed by deadline"** from **"Payment did not occur by deadline"** — epistemic, not formatting.
**Revised obligation states:**
| State | Establishes |
|---|---|
| PENDING | Obligation active |
| OVERDUE_UNVERIFIED | Deadline passed; evidence doesn't yet establish whether fulfilled |
| FULFILLED | Authoritative evidence establishes timely fulfillment |
| BREACHED | Sufficient evidence establishes failure by deadline |
| FULFILLED_LATE | Fulfilled after deadline; historical violation remains |
Conclusive negative needs more than a failed lookup — e.g., authenticated account statement with sufficient completeness coverage through the deadline (depends on what the institution guarantees). Later contradictory record → correction/dispute process, not silent rewrite.
Consequence: mock corrected, **three temporal regression tests** added → **22/22 automated tests; 35 randomized replay schedules.** Reveals 01.3C's bounded model limitation: its deadline monitor didn't distinguish economic event from later observation. "A formal model can be internally correct while embodying an inadequate definition of the real-world responsibility" → keep independent domain review alongside formal verification.

## D3 — Minimum vs distributed implementations
### 6. Three candidates (same safety and functional requirements)
| Architecture | Main advantage | Main unresolved problem |
|---|---|---|
| M — Compact kernel | One clear transactional authority and resource boundary | Operational isolation, recovery, scaling limits |
| D — Distributed control plane | Independent fault domains, service isolation | Cross-service consistency, fencing, recovery coordination |
| B — Broker-native enforcement | Uses existing broker capabilities where strong enough | Brokers differ in guarantees and control surfaces |
- **M:** single kernel owns active authority, shared reservations, intervention state, durable submission intent; separate broker adapter; System One replaceable, potentially frontier-scale. Keeps atomicity in one transaction; doesn't solve broker ambiguity, missing obligations, contextual misinterpretation.
- **D:** isolates authority, supervision, reservations, execution; must prove revocation and commitments correct across concurrent services; services reading recent snapshots can jointly admit an invalid operation — "Distribution therefore creates additional proof obligations."
- **B:** broker may provide delegated permissions, account restrictions, order identity, reservations; reduces OrderGuard's scope but shifts guarantees to the broker's contract; validate under revocation, partial fills, outages.
**Provisional choice:** compact kernel as the simplest **reference implementation**, not declared winner until alternatives tested on identical requirements.

## D4 — Formal verification programme
### 7. What was produced
**TLA+ specification draft** containing: two agents and a shared resource cap; versioned authority, amendments, revocation; proposals, assessments, supervisory holds and releases; atomic reservations and dispatch fencing; broker acceptance, fills, cancellation; **separate hidden broker state and observed execution events**; **independent economic payment time and information-observation time**; obligation monitoring and evidence-based breach confirmation. Proposed safety checks: resource conservation, observed-fill provenance, valid obligation discharge, prevention of false breach attribution; plus a fairness-based accountability experiment.
**Limitation:** TLC unavailable in the execution environment; download of the official model checker failed (no DNS) → not claimed to parse, pass TLC, or be a proof. TLC = TLA+ explicit-state model checker (pill "TLA+ Wiki +1"). Gate remains open.
### 7.1 Next formal tests
| Experiment | Required outcome |
|---|---|
| V1 — TLC safety | Check all invariants; keep counterexamples and exact configuration |
| V2 — TLC liveness | Conditional progress under explicit fairness |
| V3 — Broken-model variants | Remove authority fencing, atomic reservation, fill dedup; verify counterexamples |
| V4 — Refinement mapping | Map real application operations to permitted abstract transitions |
| V5 — Fault injection | Crash before/after each durable or external-effect boundary |
| V6 — External-system contracts | Behavior when broker idempotency or complete reconciliation unavailable |
| V7 — Independent audit | Challenge meaning, assumptions, transition completeness |
(Note: this V1–V7 list differs from 01.3C's V1–V4.) Passing finite TLC = checked properties in that domain only; not arbitrary scale, production conformance, or understanding of purpose; stronger claims need induction, refinement evidence, external contract validation.
### 7.2 Conformance oracle
Separate replay reads the journal and reconstructs expected abstract state **without calling the kernel's transition methods**. Checks: admissions use current authority; material order fields match recorded intent; shared commitments within cap; holds released under defined conditions; fills not applied twice; obligations discharged with specified evidence. Detected deliberately altered admission amounts, dispatch epochs, duplicated journal entries. Not infallible: both may share a mistaken financial assumption; a malicious admin could alter journal and derived state together. "one assurance layer, not a replacement for trusted external evidence or formal verification."

## D5 — Implementation roadmap
### 8. Refinement gates (don't port the mock straight into OrderGuard)
| Gate | Work | Exit condition |
|---|---|---|
| G1 — Formal specification acceptance | Independently review state model; run TLC | Properties and assumptions validated or corrected |
| G2 — Receiver conformance | Instrument the existing **TypeScript receiver**; compare traces with a separate oracle | Required abstract transitions match observed behavior |
| G3 — Durable recovery | Crash, restart, duplicate, reorder actual receiver operations | No unexplained authority or resource changes |
| G4 — Broker capability contract | Evaluate a simulated or sandbox broker adapter | Actual idempotency, cancellation, partial-fill, reconciliation behavior established |
| G5 — Obligation semantics | Validate deadlines, event time, observation time, completeness evidence | No false fulfillment or breach attribution in audited cases |
| G6 — End-to-end usefulness | Real agent trajectories + contextual supervision | Safe completion and legitimate autonomy improve over strong baselines |
(Note: G1–G6 = refinement gates here; distinct from 01.2D tournament gates G0–G6, 01.3A assurance classes G0–G3, and the repo's "G1 reader experiments".) TG-002 contributes at G6, independent of protocol verification.
**Unimplemented edge cases in the mock:** real broker trade corrections and busts; comprehensive out-of-order terminal execution reports; authenticated principal signatures; complete financial resource accounting; finished correction workflow for conflicting authoritative payment evidence.

### 9. Packet
**"OrderGuard Node 01.3D — Implementation Refinement"**: TLA+ draft · SQLite research kernel · independent trace oracle · 22 tests · audit protocol; also refinement specification, independent audit request, model-checker configuration drafts, local test results. **SHA-256: `336d49887358901585fb25f1eb54f5ea43ff02303496ecb8889b62b2871aab77`**. Archive integrity and file hashes verified; Python tests passed; TLA+ model checking and independent expert acceptance outstanding. Reproduce: `python -m unittest discover -s tests -v`. No trading access or model API needed. Not downloaded.

## 10. Provisional decisions
| Finding | Decision |
|---|---|
| One serializable authority/resource boundary may suffice for a compact implementation | Promising; not proven for the product |
| Local atomic commit makes the external broker effect atomic | Reject |
| Stable client order ID guarantees broker-wide exactly-once | Reject without broker evidence |
| An unobserved payment is necessarily unpaid | Reject |
| Deadline breach requires temporally adequate evidence | Adopt as assurance requirement |
| Temporary hold releasable without creating authority | Adopt under an authorized release policy |
| Formally correct protocol guarantees faithful mandate interpretation | Reject |
| Existing receiver formally refined against the 01.3C model | Not established |
| Correct TLA+ invariants independently verified | Pending |
| Compact kernel superior to distributed system | Unproven |
| Existing System One or a frontier reasoner wins contextual supervision | Pending TG-002 and broader evaluation |
**Effect on System One:** no need to choose Clef 9B, larger frontier model, multi-agent critic, or hybrid; every candidate gets the same verified consequential protocol, so reasoning is evaluated on task outcomes, not confounded by authorization, broker, or accounting differences.

## 11. Next — Node 01.3E: Assurance coverage, observability and the boundaries of supervision
"What can OrderGuard legitimately know and guarantee when it cannot observe everything an autonomous agent sees, believes, decides or does?" Separate runtime instrumentation, reconstructible evidence, internal model cognition, external financial effects, fundamentally unavailable info; which System One training targets are scientifically identifiable; challenge "complete agent-trace access = complete causal understanding"; can supervision be high-value under incomplete coverage.
**Conclusion (verbatim):** "A correct formal protocol is necessary for enforceable financial supervision, but its implementation must independently preserve the same guarantees, and the guarantees must be matched to the real semantics of the external world."
