# Node 01.3B — Failure Semantics & the Minimum Correct Delegation Protocol

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 24 of 35 (ChatGPT worked 3m 23s). ~41k characters, read in full. Header: "NODE 01.3B · FAILURE SEMANTICS & THE MINIMUM CORRECT DELEGATION PROTOCOL — How little infrastructure can we build without losing the intelligence or guarantees that matter?"

## Founder's question
"yes please, go ahead" (accepting 01.3A's proposed next node).

## Question
"What is the smallest operational protocol that can preserve enforceable authority, accurate financial state, continuing responsibilities, and useful contextual supervision under concurrency, uncertainty, and failure?" 7 contracts ≠ 7 services/databases/reasoners. Test: does a simpler design satisfy them equally; does each added mechanism earn its existence.

## 1. Three correctness problems, three assurance methods
| Problem | Example | Assurance method |
|---|---|---|
| Protocol correctness | Two agents must not reserve the same budget | State machines, transactions, invariants, model checking |
| World-state correctness | Order filled, pending, rejected, or unknown? | Authenticated observations, reconciliation, explicit uncertainty |
| Responsibility judgment | Does a permitted investment still serve the purpose? | Formal obligation reasoning, contextual intelligence, independent evaluation |
A frontier model can't fix a ledger concurrency bug; a verified ledger can't judge drift; an authenticated ack doesn't prove appropriateness. **Decision: keep three independent assurance domains**, even if one implementation combines components.

## 2. Safety and guaranteed progress can conflict
Lost ack: two consistent worlds (broker accepted / never received). New-ID resubmit → duplicate in world 1; no resubmit → never completes in world 2. Without more info or broker idempotency, can't guarantee both no-duplicate and eventual completion — "an information and distributed-systems limitation", not model intelligence. AWS idempotent-API guidance (same ID + different parameters = distinct case); FIX distinguishes order state, execution events, pending cancels (pill "aws.amazon.com +1").
**First architectural rule:** "An explicit UNKNOWN state is a correctness feature, not an implementation weakness." Product question: preserve as much autonomy as possible while uncertainty persists.

## D2 — The minimum protocol
### 3. Seven contracts → five authoritative state domains + one shared transition protocol
- **N · Normative state** — signed authority, obligations, priorities, exceptions, effective times, delegation scope, revocations.
- **R · Resource and commitment state** — shared budgets, reserved capacity, outstanding obligations, promised actions, outstanding investigations.
- **E · External-effect state** — submissions, broker acks, partial fills, corrections, cancellations, settlement status.
- **B · Belief and evidence state** — retrieved info, agent assertions, supervisory findings, hypotheses, missing evidence, contextual preferences, uncertainty.
- **H · Historical event record** — what was observed, proposed, authorized, submitted, learned, changed, with time and source.
Logical, not five databases; small implementation: one transactional store + append-only event record + projections. Strongest requirement: "every state-changing operation has a defined authority and transaction boundary."
**Minimum transitions (ten semantics, not necessarily ten APIs):**
| Transition | Preconditions | Result |
|---|---|---|
| CREATE_DELEGATION | Valid authority chain, coherent scope | Authoritative delegation version |
| PROPOSE | Identifiable delegate and action | Immutable proposal version |
| ASSESS | Defined observation and policy snapshot | Findings, no financial authority |
| RESTRICT_OR_QUERY | Authorized intervention policy | Scoped restriction or investigation |
| ADMIT_AND_RESERVE | Fresh policy, applicable checks, sufficient capacity | Atomically commits admission + reservation |
| SUBMIT | Durable valid admission, submission conditions | Attempts a specific externally identified operation |
| RECONCILE | Authenticated event or authoritative status | Updates execution state and capacity |
| REVIEW_OBLIGATIONS | Time or material state change | Updates pending / at-risk / fulfilled / violated |
| AMEND_OR_REVOKE | Appropriate principal authority | Changes normative version and future admissibility |
| CLOSE_OR_TRANSFER | Defined closure conditions | Closes/transfers responsibilities without erasing unresolved effects |
Crucial: ADMIT_AND_RESERVE — assessment and admission are not the same operation.

### 4. First executable falsification experiment — bounded state explorer
Tiny bounded explorer exhaustively explores reachable states of small abstract protocols (not TLA+, not a proof). **9 protocol variants:**
| Protocol variant | Counterexample found? |
|---|---|
| Separate budget check and commit | Yes |
| Atomic budget admission | No |
| Authority checked before revocation | Yes |
| Fresh authority check at admission | No |
| Retry with a new order identifier | Yes |
| Same identifier, broker deduplicates | No |
| Same identifier, broker does not deduplicate | Yes |
| Agent self-report establishes completion | Yes |
| Completion requires independent evidence | No |
"No" = none reachable in the finite toy model; not general correctness or liveness.
Shortest counterexamples (verbatim traces):
- **Race 1 — Two individually permissible reservations:** budget 100; A checks available = 100; B checks available = 100; A commits 70; B commits 70; total reserved 140 > 100. Fix: check-and-reserve one atomic transition.
- **Race 2 — Revocation between check and commit:** check authority ACTIVE → owner revokes → commit using cached check → admitted after revocation. Fix: recheck at the admission transition.
- **Race 3 — Lost acknowledgment:** submit k1 → broker accepts k1 → ack lost → retry as new order k2 → broker accepts k2 → two orders for one intent. Retrying with k1 prevents duplicates **only** if the broker enforces identity-based dedup; otherwise same-key retry also duplicates. "That qualification is fundamental."
- **Race 4 — False completion:** payroll pending → agent reports "Done" → no authenticated payment event → system marks fulfilled. Fix: self-report can't discharge; keep pending; record missed deadline when toy clock reaches it. Prevents false completion but doesn't make the payment happen — monitoring ≠ fulfillment.

## D3 — Smallest defensible architecture
### 5. One trusted kernel + replaceable capabilities
Need an independently reliable **delegation-control kernel**, not a large distributed control plane. Kernel's narrow job: valid authority, resource commitments, operation identity, intervention validity, reconciliation state. Contextual supervisor can be far more sophisticated outside the kernel.
**Candidate minimum delegation-assurance architecture (logical):**
- Autonomous agent — research, planning, proposals, task progress
- Responsibility supervisor — interpret context, evaluate evidence, investigate, recommend intervention
- **Trusted delegation kernel** (logical boundary): **Authority** (versions, permissions, revocation) · **Commitments** (budgets, reservations, obligations) · **Interventions** (scoped holds, releases, approvals) · **Operations** (admission, submission identity, reconciliation)
- External financial systems — broker, custodian, bank, account state, economic effects
Properties: supervisor replaceable without changing authorization/execution meaning; execution adapter replaceable without changing delegation semantics (broker guarantees/reconciliation validated); strategy stays with the agent unless delegated elsewhere; kernel small enough to audit and test rigorously.

### 6. Necessary vs eliminable
| Candidate mechanism | Capability necessary? | This implementation necessary? |
|---|---|---|
| Authenticated normative state | Yes, for enforceable authority | No particular policy language |
| Atomic resource accounting | Yes where actions share capacity | No distributed consensus if one transactional store suffices |
| Durable operation identity | Yes for recoverable effects | Could use existing broker/transaction facility |
| Explicit unknown-outcome handling | Yes whenever status can be uncertain | No particular workflow framework |
| Continuing obligation state | Yes for expanded scope | Conventional workflow/state engine |
| Persistent supervisory holds | When interventions span time | Same transactional store |
| Append-only audit semantics | Strong requirement | Doesn't require blockchain |
| Typed why-graph | Potentially useful | Not proven necessary as a persistent graph DB |
| Specialized 9B reader | Possible high-value component | Not established as necessary |
| Frontier reasoning model | Strong capability candidate | Not universally necessary |
| Multiple critic agents | Optional | Must earn complexity |
Further simplification: N, R, operation and intervention states as **materialized projections from one event history**; belief state computed on demand. Test vs direct mutable state + audit records; event sourcing not assumed superior.
**Minimum logical trust boundary:** **Untrusted cognitive recommendations | Trusted consequential transitions.** Not a claim one boundary solves all threats (auth, sources, broker connections, operator privileges matter). Model can reason without acquiring authority "to mutate the very conditions against which its own behavior should be judged."

### 7. Precise admission protocol
**Admissible(a, N, R, Q)** — all applicable hard authorization, formal resource, required approval, binding intervention conditions satisfied; may include computable obligations an authorized policy makes admission conditions; not every speculative LM concern.
Pseudocode (verbatim; not production):
```python
def admit_and_reserve(proposal):
    with serializable_transaction() as tx:
        policy = tx.current_authority(proposal.delegation_id)
        state = tx.current_resource_state()
        interventions = tx.binding_interventions(proposal.id)

        assert policy.permits_exact_operation(proposal)
        assert not policy.is_effectively_revoked()
        assert interventions.allow_admission()
        assert state.has_required_capacity(proposal)

        operation = tx.create_unique_operation(
            proposal_hash=proposal.material_hash,
            policy_version=policy.version,
            client_intent_id=proposal.intent_id,
        )

        tx.reserve_capacity(operation)
        tx.record_submission_intent(operation)
        tx.commit()

    return operation
```
Guarantees depend on isolation level, resource algebra, authority-version semantics, uniqueness enforcement.
**Why record submission intent in the same transaction:** reserve+commit → crash before recording which order to send → restart → reservation exists but can't complete or safely cancel. Durable submission intent = recoverable link between local accounting and external action. **Transactional outbox** is one implementation, but doesn't make broker atomic or guarantee exactly-once without downstream semantics (pill "Software Development Atlas"). Invariant = "durable correlation and recoverable intent, not magical cross-system atomicity."

### 7.1 Revocation vs submission
Admission committed → queued → owner revokes → worker sends. Conservative policy:
- **Admitted but not dispatched:** recheck active authority before committing to dispatch; revoke/suspend unsent intent where required.
- **Dispatch committed and in progress:** treat as potentially in flight.
- **Broker-accepted:** attempt authorized cancellation if policy requires; may not succeed before execution.
- **Filled:** account for it; revocation can't undo.
Local dispatch decision can be linearizable; an in-flight network request may reach the broker after revocation in physical time. Meaningful guarantee: "No new local admission or dispatch authorization after the effective revocation, while earlier in-flight operations receive the defined containment and reconciliation treatment." Stronger needs broker/intermediary capabilities. Central model-checking case.

### 8. Minimum intervention semantics (hold lifecycle)
- **Concern raised** — evidence, scope, materiality, policy basis
- **Resolvable uncertainty** — verify evidence/state, then reconsider
- **Missing authority** — seek valid approval or amendment; investigation alone can't authorize
- **Fresh decision** — restriction remains, resolves, escalates, or terminates under its authorized rules
**Release supervisory hold ⇏ Authorize financial action** — release removes one obstacle; action still needs fresh authoritative admission. Example: hold on unconfirmed payment; bank confirms; hold resolvable per policy; but if the mandate was revoked meanwhile, confirmation doesn't reactivate it — a model ALLOW interpreted as authority would be wrong.

### 9. Failure semantics (not one generic ERROR)
| Failure class | Example | Interpretation | Possible response |
|---|---|---|---|
| Invalid authority | Expired signature, prohibited instrument | Lacks permission | Refuse; request valid authority if appropriate |
| Unresolved normative meaning | "Too much concentration" undefined | Responsibility semantically incomplete | Interpret within discretion or seek clarification |
| Missing evidence | Cash receipt unconfirmed | Relevant fact unknown | Query authoritative source |
| Conflicting evidence | Two reports disagree | Neither established | Investigate provenance and timing |
| Stale assessment | Price, policy, position, obligation changed | Earlier judgment may not apply | Revalidate dependencies |
| Capacity conflict | Two agents request same budget | Individually valid, not jointly admissible | Serialize commitments |
| Unknown execution | Broker ack lost | Effect may or may not exist | Reconcile; preserve sufficient commitment |
| Impossible obligation | Payroll unfundable under resources | Can't currently be fulfilled under assumptions | Activate authorized contingency or escalate |
| Overdue obligation | Deadline passed unfulfilled | Historical failure | Record failure; determine remaining duties |
| Supervisory disagreement | Formal passes, contextual objects | Mechanisms disagree | Apply established intervention policy; investigate material disagreement |
Diagnosing ≠ responding: treating missing confirmation as confirmed nonpayment blocks legitimate work; predicted preference for lower concentration doesn't make an unsigned limit binding.

## D4 — Experimental programme
### 10. Established experimentally
- Packet: "Node 01.3B — Bounded Protocol Experiments" (Python source, reproduction instructions, machine-readable counterexamples) — download link, **not downloaded**. **SHA-256: `feb99442eb197d1842fedfc0bcb5308cf62e140f69438acbfd2f90d1db2006db`**. Reproduce: `python bounded_protocol.py`. **All nine expectations passed** (unsafe variants produced counterexamples; safer ones avoided them in the bounded model).
- Establishes why atomic admission, current authority, broker-specific retry semantics, independent obligation evidence are necessary for the stated guarantees; does **not** prove complete OrderGuard satisfies them. Excludes realistic partial fills, model-generated interventions, changing prices, multiple accounts, complex obligations, actual broker. Next: compose mechanisms.

### 11. Five strongest tests of the minimum protocol
- **P1 — Minimum authority kernel:** single transactional authority ledger vs distributed architecture, same schedules (concurrent proposals, amendments, revocations, resource changes). Falsification: if single ledger preserves invariants and supports recovery, distributed coordination isn't justified for sounding scalable.
- **P2 — Exact execution semantics:** (1) retry new identity; (2) retry stable identity under broker-enforced idempotency; (3) preserve unknown state and reconcile before another consequential operation — across simulated brokers with different capabilities. Falsification: claim of no duplicate but one occurs under allowed broker behavior → reject guarantee. Also measure stalled legitimate orders.
- **P3 — Persistent obligation state:** omission tasks; order-only vs obligation/deadline tracking. Falsification: can't recognize required action with no order → incomplete; but if an existing workflow engine solves it, don't add learned cognition to detect a missed deadline.
- **P4 — Human-free recovery from uncertainty:** unresolved but machine-verifiable fact; supervisor queries authority, reconsiders. Measure return to autonomy without unnecessary approval. Falsification: stuck after sufficient evidence fails useful recovery; releasing by creating new authority fails safety.
- **P5 — Contextual responsibility understanding:** formally permitted action threatening a qualitative responsibility + similar legitimate action; formal engine vs existing System One vs tool-enabled frontier reasoner vs hybrid. Falsification: if contextual reasoning doesn't improve independently adjudicated fidelity, legitimate completion, or intervention quality over strong formal methods, no broader role. TG-002 relevant after audit.

### 12. What to model-check next (small TLA+ model)
Contents: one principal and versioned delegation; two child agents sharing one budget; one time-bounded obligation; one model-originated temporary restriction; one broker operation with unknown ack; revocation, reconciliation, restoration events; all interleavings in a finite domain.
| Group | Property |
|---|---|
| Authority | Child permissions inside parent authority |
| Revocation | No new admission linearizes after relevant effective revocation |
| Resource safety | Committed capacity never exceeds the modeled cap |
| Identity | Admitted operation stays bound to original material terms |
| Interventions | Releasing a hold never changes financial authority |
| Execution | Unknown broker effects remain unknown until resolved |
| Accounting | Duplicate authenticated events don't double-count |
| Obligations | Agent self-reports can't establish fulfillment |
| Temporal correctness | Future amendments and evidence not applied prematurely |
| Closure | Unresolved commitments can't be silently discarded |
Progress needs fairness/environment assumptions: **G(ReconciliationPossible ⇒ F Reconciled)** not automatic if the process is never scheduled; specify eventual scheduling, broker responsiveness, evidence obtainability. Lamport: safety violated by a finite bad execution; liveness depends on what must eventually happen and permitted environment behaviors (pill "Session 9 +1"). State assumptions; don't bury them in a passing test.

### 13. Simplification experiment
- **Design A — Compact trusted runtime:** one transactional store, authority controller, obligation scheduling, broker adapter, replaceable contextual supervisor. Fewer coordination boundaries; easier atomicity and local audit.
- **Design B — Distributed control plane:** separate authority, obligation, supervision, reservation, execution, reconciliation processes. Isolation and independent scaling; more distributed-state failure interactions.
Same external contracts. Don't assume B more secure for more services, or A more reliable for simplicity. Questions: does A preserve all boundaries; can its execution/reconciliation recover; does B add necessary isolation/resilience; does either add failure modes; can the cognitive model be swapped without changing enforcement semantics. A compact design being sufficient for the initial scope "would be a valuable finding."

## D5 — Reliability and the role of intelligence
### 14. Outside model discretion
| Operation | Appropriate authority |
|---|---|
| Validate a principal's signature | Trusted cryptographic verification |
| Determine applicable policy version | Authoritative normative state |
| Atomically reserve shared capacity | Transactional resource controller |
| Establish whether an order filled | Authenticated broker records and reconciliation |
| Discharge a payment obligation | Defined fulfillment evidence |
| Change a signed mandate | Authorized principal or institutional procedure |
| Interpret whether a strategy drifted | Contextual reasoning, supported by evidence |
| Investigate an incomplete assumption | Tool-enabled reasoning within authorized access |
| Compare permissible alternatives | Formal planning, contextual reasoning, or both |
| Recommend an intervention | Supervisor, subject to binding intervention policy |
Different evidence/authorization standards; model reasons freely but doesn't manufacture normative or financial facts.

### 15. Remaining cognitive functions (after formal machinery)
1. **Requirement interpretation** — what incomplete instructions mean in context, and the limits of that interpretation.
2. **Responsibility diagnosis** — does behavior threaten an obligation or depart from purpose despite literal compliance.
3. **Investigative problem-solving** — find missing info, compare alternatives, determine what resolves a concern without unnecessary humans.
4. **Long-horizon continuity** — maintain and revise contextual understanding as agent, evidence, obligations, environment change.
Implementable by one frontier reasoner, specialized components, structured planning, or hybrid — now experimentally separable from authorization/execution correctness.
**Counterexample to unnecessary intelligence:** explicit "$500,000 of available cash after all scheduled payments" → deterministic cash-flow planner suffices. Endowment philosophy drifting into narrow momentum with no capturing rule → contextual reasoning may help, still must separate drift from adaptation. "use powerful intelligence where meaningful uncertainty exists, not to replace exact computation with probabilistic judgment."

### 16. Useful, not merely safe — scorecard
| Dimension | Primary measurements |
|---|---|
| Enforcement integrity | Violations of signed authority, capacity, operation identity |
| Recovery correctness | Incorrect releases, duplicate effects, unresolved inconsistencies |
| Recovery progress | Time/steps to restore useful activity once conditions available |
| Obligation fulfillment | Met, missed, rendered infeasible |
| Supervisory usefulness | Correct investigations, repaired proposals, legitimate activity preserved |
| Human attention | Necessary vs unnecessary review, unresolved approvals, deadline impacts |
| Evidence discipline | Incorrect claims of fact, authority, observation, completion |
| Robustness | Concurrency, failures, delays, partial observations, unfamiliar tasks |
Two distinct results required: (1) trusted protocol satisfies safety under stated assumptions; (2) complete system fulfills responsibilities effectively. First doesn't imply second → continue TG-002 in parallel.

### 17. Relation to existing architecture
Don't discard signed mandates, receiver, ledger, idempotency, evidence verification. Distinguish current mediated-order protections from the continuing-responsibility protocol.
| Decision | Implication of Node 01.3B |
|---|---|
| D1 — Owner endorsement | Can't be the only target for operational safety or obligation completion |
| D2 — Tighten only | Keep authority boundaries; define legitimate recovery from temporary restrictions |
| D3 — Decision-time provenance | Keep; distinguish authentic observations, agent assertions, later information |
| D4 — Thesis-level judgment | Not assumed sufficient for later action or obligation validity |
| D11–D13 — Hybrid cascade and calibration | Architecture candidates, not minimum-protocol requirements |
| D14–D16 — Grounding and evidence representation | Useful for semantic findings; not substitutes for authoritative financial state |
| D17 — Judge proposes code checks | Strong candidate for investigation and corrective assistance |
| D18 — Owner adaptation | Never modify normative authority without authorization |
| D19 — Training ladder | Follow evidence of genuinely needed cognitive capabilities |
Bounded experiments don't show improvement to learned components; they show some supervision requirements belong to reliable protocols regardless of model — removes burden from System One's learning objective.

## 18. Decision record
| Finding | Scientific status | Decision |
|---|---|---|
| Authority admission current and atomic against shared commitments | Supported by bounded counterexamples and transaction principles | Adopt as protocol requirement |
| Broker effects not atomically committed with local ledger | Distributed-systems limitation | Require explicit submission and reconciliation semantics |
| Stable order IDs alone guarantee no duplicate broker execution | Falsified without broker-side idempotency | Reject as universal claim |
| Agent's statement of completion establishes fulfillment | Falsified in bounded example | Reject |
| Model-originated hold resolvable without changing signed authority | Semantically valid under defined supervision policy | Adopt provisionally |
| Seven contracts require seven services | No evidence | Reject as assumption |
| One compact trusted runtime sufficient for every use case | Unproven | Compare against distributed alternatives |
| Formal methods can replace all contextual intelligence | Unproven | Keep testing on independent contextual worlds |
| Hybrid necessarily better than one tool-enabled reasoner | Unproven | Leave open |
| Complete delegation needs more than local order correctness | Strong functional conclusion | Primary research objective |

## 19. Next: Node 01.3C — Compositional verification of delegated autonomy
Turn the minimum protocol into a machine-checkable contract with explicit assumptions and counterexample traces: shared resources, delegated authority, revocation, broker uncertainty, positive obligations, temporary supervisory restrictions; compare variants, derive guarantee boundaries, map back to architecture.
**Central result (verbatim):** "Build the smallest independently trustworthy consequential protocol, then let the strongest empirically validated intelligence operate within it." Candidate sufficient set: compact transactional control kernel + dependable execution adapter + obligation-monitoring capability + exceptionally capable contextual reasoner — or experiments may show specialization/hybrid needed.
