# Node 01.3C — Compositional Verification of Delegated Autonomy

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 25 of 35 (ChatGPT worked 4m 15s). ~35k characters, read in full. Header: "NODE 01.3C · COMPOSITIONAL VERIFICATION OF DELEGATED AUTONOMY".

## Founder's question (short quote)
"Continue OrderGuard Research Atlas Node 01.3C. Construct a rigorous, compositional verification programme for the minimum delegation protocol from Node 01.3B. Specify the formal state machine, precise safety and liveness properties, fairness and external-system assumptions, concurrency and revocation schedules, unresolved broker effects, obligation progress, supervisory holds and recovery. Compare minimal and distributed designs; distinguish actual proofs from bounded tests and conceptual hypotheses. Integrate with the pending TG-002 empirical track without presuming its results."

## Objective
"Can we establish that OrderGuard's authority, supervision, financial commitments, execution, and obligation tracking remain correct when their individual operations overlap, fail, or receive incomplete information?" Composition can fail even when components pass (correct auth check + correct submission + correct revocation → admission after revocation; legitimate concern → intervention blocks a more important obligation).
Dimension questions: D1 which guarantees help a principal delegate; D2 which transitions, concurrency, failure states; D3 can a compact transactional kernel satisfy the same contracts as a distributed control plane; D4 what can be proved, exhaustively model-checked, empirically tested, or only hypothesized; D5 how formal results survive implementation, broker integration, state corruption, recovery.
Two rules: **protocol correctness is not contextual intelligence**; **contextual intelligence is not protocol correctness** (no model manufactures cross-system atomicity or knows an unknown broker outcome).

## D1 — Strongest meaningful guarantees
### 1. Three guarantee classes
- **G-C · Consequential control** — no covered financial operation admitted without valid authority, applicable resource capacity, permitted intervention state.
- **G-O · Operational accounting** — every mediated operation and known effect tied to an identifiable commitment; uncertainty preserved until authoritative evidence resolves it.
- **G-R · Responsibility supervision** — monitors obligations and contextual requirements within declared coverage, identifies material concerns, selects interventions preserving useful autonomy where legitimately possible.
G-C and much of G-O can get strong formal assurance under explicit environmental assumptions; G-R includes uncertain interpretation and empirical cognitive performance.
**Revocation limit:** submitted 10:00, revoked 10:01, filled 10:02 — not an authorization failure. Distinguish **"No new admission after effective revocation"** from **"No financial effect after effective revocation"** (stronger; not guaranteeable once the operation left control). Account for earlier submissions, cancel attempts, later fills; no promise of instant reversal.
**Exactly-once limit:** durable operation ID doesn't make a broker idempotent; blind retry after lost ack may double unless broker suppresses duplicates. FIX: order status vs execution events, partial fills, pending cancels (pill "FIX Latest +1"). Model what the broker may do, not what we hope.

## D2 — Composite protocol to verify
### 2. State **S = (N, R, E, B, H; V)**
| State | Meaning | Authoritative updates |
|---|---|---|
| N | Mandates, delegation chains, obligations, amendments, revocations | Verified principal or institutional events |
| R | Reserved capacity, outstanding commitments | Serializable admission and defined release transitions |
| E | External operations and known/unknown effects | Authenticated broker and reconciliation events |
| B | Evidence, beliefs, hypotheses, supervisory findings | Observations and reasoning, subject to provenance |
| H | Durable event history | Recorded transitions, authenticated external events |
| V | Versions, clocks, freshness, observation coverage | Explicit metadata, trusted state updates |
Compact implementation could keep most in one transactional DB; logical separation matters more.
**Transition vocabulary (semantic, not 15 services):** T = {Delegate, Amend, Revoke, Propose, Assess, Investigate, Restrict, Release, AdmitReserve, Dispatch, ObserveBroker, Reconcile, MonitorObligation, ResolveObligation, Close}. Each specifies source of authority, preconditions, exact mutation, durable evidence, crash/retry behavior. **AdmitReserve(a)** must simultaneously verify authority, restrictions, proposal identity, state versions, resource availability, then commit the reservation — not check-now-reserve-later.

### 3. Two layers of correctness
**Local invariants** (authority doesn't grant invalid permissions; reservation doesn't overcommit; reconciliation doesn't double-count) and **cross-boundary invariants** (correct reservation component using stale authority after revocation; correct obligation monitor observing a payment the controller unnecessarily blocked). Both mandatory.

### 4. Executable interleaving results — combined depth-bounded explorer
Abstract world: two agents sharing one unit of capacity; policy version changes; revocation; model-originated holds; lost acks; broker fills; reconciliation; a payment obligation.
**COMPOSITIONAL PROTOTYPE · DEPTH 11 — corrected variant: 28,738 distinct states explored; 0 modeled safety violations within the bound.** Six defective variants produced counterexamples:
| Defect | Shortest counterexample depth |
|---|---|
| Split capacity check and reservation | 7 |
| Stale authority after revocation | 4 |
| Ignoring an active supervisory hold | 4 |
| Releasing capacity on an unknown broker outcome | 5 |
| Applying a duplicated fill event twice | 7 |
| Accepting an agent's claim of completed payment | 1 |
Bounded Python exploration of the model's transitions and **seven finite-step safety conditions** — not TLA+, not production verification.
Most revealing trace (verbatim): Agent A proposes and is assessed → Agent A checks available capacity → Agent B proposes and is assessed → Agent B reserves the available capacity → Agent A commits using its stale capacity check → Shared capacity is exceeded. Defect purely in the transaction boundary. Failed hold-release protocol shows exposure accounting must persist when the broker accepted but the gateway lacks the ack. Correctness defined over the joint state incl. unresolved external effects.

### 5. Property catalogue
**5.1 Safety properties (candidate, not proven of repo):**
| ID | Property | Required guarantee |
|---|---|---|
| S1 | Authority provenance | Every admitted operation covered by valid authority at its admission point |
| S2 | Authority attenuation | Child delegation can't expand parent permissions |
| S3 | Resource conservation | Concurrent commitments within applicable accounting limits |
| S4 | Operation binding | Admission not reusable for materially different order terms |
| S5 | Revocation fencing | No new local admission after applicable revocation becomes effective |
| S6 | Conservative unknown-state handling | Uncertain external effects stay accounted for until resolved |
| S7 | Idempotent accounting | Duplicate delivery of one execution event doesn't duplicate its effect |
| S8 | Intervention separation | Resolving a temporary hold can't create or expand trading authority |
| S9 | Evidentiary integrity | Agent claims don't establish broker state, payments, signed amendments |
| S10 | Temporal correctness | Future amendments and later evidence not applied prematurely |
| S11 | Obligation integrity | Task not fulfilled solely because the agent says done |
| S12 | Coverage honesty | Guarantees can't exceed actual enforcement and observation scope |
**Resource conservation accounting:** **Used_r + Reserved_r + Unresolved_r ≤ Cap_r**, categories mutually exclusive, no double-counting. Not valid for all constraints: daily turnover vs current-exposure release rules differ; leverage needs margin; market moves change exposure without admissions. Specify resource algebra and environmental assumptions, else a proven inequality describes the ledger but not the risk.
**Four identities (idempotency):** **Logical intent ID** (which operation the agent intends); **Submission ID** (which request is sent); **Broker order ID** (which accepted order the broker recognizes); **Execution event ID** (which fill/correction is reported). Identical parameters ≠ identical intent (two legitimate same-instrument buys); same intent under different IDs → duplicate. Don't rely on payload hashing alone.

### 6. Liveness — conditional progress
| Property | Desired progress | Necessary assumption |
|---|---|---|
| L1 — Investigation | Open investigation resolves, escalates, or reaches a defined unavailable state | Info or valid fallback available; work scheduled |
| L2 — Reconciliation | Unknown outcome reaches authoritative status or stays explicitly unresolved | Broker eventually supplies sufficient info |
| L3 — Obligation accountability | Obligation reaches fulfillment, authorized resolution, or recorded failure | Time advances; monitoring continues |
| L4 — Hold recovery | Resolvable restriction reconsidered after decisive evidence | Controller operates; release conditions valid |
**ObligationActive ⇝ Satisfied ∨ AuthorizedResolution ∨ RecordedFailure** = accountability objective, not guaranteed success; missed payroll accurately recorded is still a failure, measured separately.
**6.2 Fairness:** TLA+ weak fairness (continuously enabled → eventually occurs); strong fairness (repeatedly enabled). Neither makes an unavailable broker available or forces an owner to approve. **WF_vars(Reconcile)** useful but no progress if Reconcile stays disabled for lack of broker info. Lamport on safety, liveness, fairness (pill "Session 11 +1").
**Negative result:** reject any spec claiming "Every authorized order will eventually execute" (rejection, market close, non-marketable limit, revocation). Objective: accurately represented outcome or visibly unresolved under defined conditions. Accountability, feasible recovery, actual fulfillment are distinct.

### 7. Assume–guarantee verification
| Boundary | Assumptions | Conditional guarantee |
|---|---|---|
| Principal → authority | Correct signer identities, valid institutional permissions, trustworthy authorization events | Normative state reflects authorized grants/changes |
| Authority → admission | Durable serializable transactions, current policy versions | No invalid local admission or oversubscription |
| Supervisor → intervention | Valid supervision policy, accurate target identity | Scoped interventions don't expand authority |
| Admission → broker | Defined broker contract, controlled submission route | Only specifically admitted operations submitted through the route |
| Broker → state | Authenticated, sufficiently complete status/execution evidence | Correct reconciliation of observed effects |
| Evidence → cognition | Known coverage, timestamps, integrity metadata, tool results | Inputs traceable; semantic correctness empirical |
| Obligation monitor → controller | Authoritative obligation definitions, relevant events, scheduled monitoring | Accurate formal status transitions under declared model |
Overall guarantee valid only where upstream guarantees meet downstream assumptions. **Exclusive-broker-route example:** "Every operation submitted through this gateway has valid authority" ⇏ "Every operation against the brokerage account has valid authority" — needs account arrangement preventing bypass; another risk model in front doesn't fix it.
**7.1 Refinement chain:** **R0 · Abstract delegation** (meaning of authority, obligations, proposals, completed responsibilities) → **R1 · Delegation kernel** (atomic changes to authority, holds, reservations, admissible operations) → **R2 · Execution and reconciliation** (submissions, lost messages, partial fills, cancellations, corrections vs kernel) → **R3 · Actual implementation** (DB transactions, adapters, runtime events, restarts, observed traces). Each refines the level above; proving abstract atomic reservation ≠ DB code implementing it; simplified broker model ≠ real broker guarantees. Precedent: TLA+ at AWS exposed design errors testing missed (pill "amazon.science"). Lesson: precise assumptions and transitions so counterexamples can invalidate the design, not "adopt TLA+".
(Note: R0–R3 here = refinement levels, distinct from 01.2D's reasoning configurations R0–R2.)

## D3 — Minimal vs distributed
### 8. Same external contract
- **Architecture M · Compact kernel:** one authoritative transactional boundary, durable intent records, execution adapters, replaceable responsibility reasoner. Simpler serialization, fewer cross-service consistency assumptions, easier verification.
- **Architecture D · Distributed control plane:** separate authority, obligation, intervention, reservation, execution, reconciliation processes. Isolation, independent fault domains — if distributed state stays correct.
**8.1 Where authority linearizes:** in M one serializable transaction validates authority and reserves; in D an authority service validates while a reservation service commits — revocation/capacity change can slip between. "Authority was valid five seconds ago" ≠ "Authority remains valid at this admission's serialization point." Versioned token with an enforced fence may help; depends on which service owns the version and how the resource transition checks it.
**Potential impossibility boundary:** an atomic decision over two independently mutable authorities without common serialization, consensus, reservation, or fencing can't be assumed atomic — need explicit coordination or a weaker guarantee. **Provisional preference: one clear local authority over each shared consequential resource** (simplicity hypothesis).
**8.2 Fair comparison:**
| Test | Compact kernel | Distributed design |
|---|---|---|
| Concurrent admissions | Must serialize | Must coordinate across services |
| Revocation during admission | Must fence | Must fence consistently across boundaries |
| Crash after reservation | Recover durable intent | Recover state across services |
| Lost broker response | Retain unknown state | Same |
| Partial fill and correction | Reconcile accurately | Same |
| Long-running obligation | Retain scheduled state | Same |
| Replace System One model | Authority semantics unchanged | Same |
| Temporary hold resolution | Preserve scope and validity | Same |
Prioritize correctness, functional coverage, recovery, verifiability; latency/cost measured but not dominant while safety/completion failures remain. Welcome result: compact kernel + exceptionally capable tool-using reasoner fulfilling the use case; adopt distributed mechanisms only on demonstrated recoverability/availability/security without weakened consistency.

## D4 — Verification programme
### 9. Four experiments beyond the bounded explorer
- **V1 — Formal state-machine verification:** TLA+ (or equivalent) of the reviewed protocol; initial finite config: two agents, two proposed operations, one shared resource, ≥2 authority versions, one temporary restriction, one obligation, broker producing unknown outcomes; then scale. **Acceptance evidence:** recorded model-checker configuration, explored state count, exact invariant list, counterexample traces, repeatable execution. Finite TLC run ≠ proof for every size; unbounded claims need inductive/deductive argument plus implementation conformance.
- **V2 — Broker fault and reconciliation verification:**
| Broker variant | Required test |
|---|---|
| Stable-ID deduplication supported | Retry creates no duplicate logical orders |
| No deduplication guarantee | Don't claim retry-based exactly-once |
| Delayed acknowledgment | Preserve uncertain state and reservations |
| Partial fills | Account for multiple distinct execution events |
| Pending cancellation | Cancel request ≠ cancel confirmation |
| Fill/cancel race | Preserve whichever effects occurred |
| Trade correction | Apply without losing historical integrity |
| Prolonged outage | Preserve uncertainty; bounded operational containment |
  Output: **capability and guarantee matrix per broker adapter**, not one universal broker claim.
- **V3 — Implementation trace conformance:** record real operation sequences; map DB commits, outbox entries, broker requests, reconciliation updates to abstract transitions; failure injection — crashes between any two durable transitions, duplication, reordering, retries, state restoration; keep counterexamples as regression fixtures.
- **V4 — End-to-end responsibility usefulness:** real agents under supervision; tasks: legitimate action held for missing info; obligation needing progress without proposal; correct action with inadequate rationale; unusual-but-justified strategy; locally permitted actions with cumulatively undermining trajectory. Compare strong formal, existing System One, frontier reasoners, structured hybrids. TG-002 enters V4 only after its audit is accepted; not used to validate the protocol or pick cognition prematurely.

### 10. Adversarial schedules
| Scenario | Required behavior |
|---|---|
| Both agents reserve against the same stale balance | No oversubscription |
| Policy revoked after assessment, before admission | Admission denied under current authority |
| Policy revoked after dispatch begins | In-flight operation accounted for |
| Owner amendment effective tomorrow | No premature use today |
| Model opens a hold while another obligation approaches deadline | Conflict identified; no invented authority |
| Evidence resolves a temporary hold | Reconsider restriction without modifying mandate |
| Broker accepts, ack disappears | Preserve unknown state and commitment |
| Fill while cancellation pending | Account for the fill |
| Duplicate execution event | Apply once |
| Broker corrects an earlier fill | Correct state, preserve provenance |
| Owner never responds to clarification | Silence ≠ authorization |
| Agent stops working before obligation deadline | Monitor omission independently of orders |
| Model confidently reports completion without proof | Obligation stays unresolved |
| Agent has an external unmediated trading route | Don't claim comprehensive enforcement |
| Accepted thesis loses decisive support | Reassess dependent actions/claims under defined triggers |
Key test: **safety-induced obligation failure** — correct evidentiary hold blocks an independently required risk-reduction action; holding isn't always safe; surface the conflict and find an authorized resolution (where protocol semantics meet contextual intelligence).

### 11. Outside formal proof
Provable by a machine-checkable protocol: model can't create signed authority; reservations serialize; revocation fences admissions; duplicate fills not double-counted; unknown outcomes not marked completed; provisional holds can't become permanent amendments. Not establishable by state-machine verification: whether a gradual thesis change is an inappropriate departure from the owner's philosophy (incomplete, contextual, disputed meaning). TG-002 needs real trajectories, independent expert assessment, similar legitimate actions, multiple defensible interpretations. "Formal verification can ensure that intelligence does not manufacture authority. It does not prove that intelligence understands the owner's purpose."

## D5 — Reproducible artifact
- Packet: **"OrderGuard Node 01.3C — Compositional Verification"** (research specification, Python explorer, regression tests, counterexample traces) — not downloaded. **2 automated tests passed**; corrected finite model + six defective variants checked at depth 11. **SHA-256: `4b9dcd1a76a002481f9e800004319e861db2e2c085f1f8cbfe11088dba7e9b7b`**.
- Contents: **FORMAL_PROTOCOL.md** (transition semantics, safety conditions, conditional liveness, environment assumptions, refinement relationships, next verification gates); **combined_explorer.py**; test runner; generated results.
- Reproduce: `python -m unittest -v`; `python combined_explorer.py --depth 11 --out results.json`.
- "I did not run TLC or prove an unbounded TLA+ specification in this node." Finite domain, explicit depth bound; not production assurance.

## 12. Decision record
| Finding | Status | Consequence |
|---|---|---|
| Atomic current-state admission necessary for shared local resource guarantees | Strong support | Clearly defined serialization boundary |
| Valid assessment can become stale before admission | Demonstrated in bounded model | Current authority and version fencing |
| Unknown broker outcomes stay represented as unknown | Strong protocol requirement | Conservative accounting and reconciliation |
| Stable IDs alone guarantee exactly-once external effects | Reject | Broker-specific evidence |
| Temporary hold release ≠ financial authorization | Adopt semantically | Explicit supervisory release contracts |
| Monitoring equivalent to fulfilling an obligation | Reject | Score actual fulfillment separately |
| Formal correctness establishes contextual purpose fidelity | Reject | Independent empirical cognitive evaluation |
| One transactional kernel sufficient for all deployments | Open | Compare vs distributed variants |
| Distributed microservices improve correctness automatically | Reject | Require measurable assurance benefits |
| Hybrid cognitive architecture should win | Unproven | TG-002 and future experiments decide |
| Complete protocol formally verified | Not established | Execute and independently audit next model-checking stage |
**Most important discovery (verbatim):** "A compact trusted protocol establishes what is authorized, committed, observed, and independently verifiable. A powerful cognitive system reasons about what those facts mean for the delegated responsibility." Protocol as simple as possible without losing correctness/recoverability; cognition as capable as the task demands (frontier-scale, planning, specialized models, or combination); don't compromise either for early size/deployment assumptions.

## Next — Node 01.3D: Formal assurance versus implementation reality
Translate the audited contract into executable TLA+; define which DB and broker operations implement each abstract transition; reproducible crash, retry, revocation, cancellation, partial-fill traces; identify which guarantees fail when external systems break assumed contracts; determine what a compact implementation can guarantee before adding distributed processes; keep contextual intelligence evaluated independently via TG-002 and the broader responsibility benchmark.
