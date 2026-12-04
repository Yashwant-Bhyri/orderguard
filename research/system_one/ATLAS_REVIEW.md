# Lead review: the ChatGPT "Research Atlas" (Nodes 00 to 01.2E), 2026-11-20

**Source.** A shared ChatGPT conversation (GPT-6.2, High reasoning). This is a review of its ideas against what our own experiments show. Nothing here is adopted until a lab task tests it.

## 1. Short verdict
The Atlas is the most useful outside critique System One has had.

Its main claim: System One is built to find reasons to reject an order, but the product has to keep a delegated responsibility on track. **Our own results back this claim more strongly than the Atlas knows.** Three of them:
- **Narrow reading is nearly solved, by small models and partly by keyword lists.**
  - In G1, self-hosted readers score 0.93–1.00 AUROC.
  - In T05, the authority reader loses to an extended keyword list.
- **Code alone saturates our reference world.**
  - In T04, 41 code features with a logistic model reach 0.996 AUROC, unshifted and shifted.
- **A frontier model solves a hard hand-built case almost perfectly.**
  - The CS-0001 blind solve scored 0.989 AUROC with zero false endorsements.
  - Most of its "errors" were our label errors.

So deciding allow or hold on one decision is not where System One can stand out. The open problems are the ones the Atlas names:
- obligations;
- legitimate actions that look unusual;
- right action, wrong reason;
- omitted counter-evidence;
- what to do instead of holding.

**My disagreement is about scope, not direction.** The full programme (six worlds, six architectures, expert adjudication, power analysis) is a year of work. If we take it whole, we stall. Adopt the ideas; run the smallest experiment that tests each one.

## 2. What to adopt now, small and testable

| Idea | Why it holds up | Smallest test |
|---|---|---|
| **Label every truth by type**: formal, evidentiary, contextual, preference | The CS-0001 v3 errors (d007, d015, d024) were a mix-up between "the rationale argues for another order" and "the trade is fine". T15 already records a truth type per label. | Add `truth_type` to the CS-1000 labels. Report metrics by type. |
| **Two baselines for every evaluation: a code-only ceiling and a frontier ceiling** | T04 and the CS-0001 blind solve show either baseline can saturate a dataset. A case that a 41-feature model or a light frontier pass already solves tells us nothing about System One. | A new audit gate: the case must be hard for code-only features, and a frontier blind solve is recorded for every case. |
| **Structured verdict, not one `p_reject`** | Covers authority, evidence, obligation fit, purpose fit, unknowns and the proposed response. A hold for missing authority and a hold for an unconfirmed preference need different next steps. | Extend the T15 reader adapter output. The endorsement probability stays, computed from these fields. |
| **Typed why-graph edges**: supports, contradicts, refutes, derived-from, mentions | Minimum-trust propagation taints a conclusion that correctly *refutes* a bad source. T14b just failed with an error, so its redesign is open anyway. | Fold into the T14b repair. Add benign look-alikes of the form "cites a bad source in order to reject it". |
| **Theses can expire** | Under D4, a thesis judged once keeps covering later orders even after its premise breaks. CS-0001 needed H11 and T05 for exactly this. | Give each thesis invalidation triggers. Compare: judged once; re-judged when triggered; judged per action. |
| **Lifting a hold is not widening authority** (refines D2) | A hold placed because something was uncertain should be released by code once the check passes. Otherwise holds pile up. | A rule in the controller, with tests. |
| **Missing counter-evidence is its own failure** | Every cited fact can be true while the decisive bad fact is left out. CS-0001 has a `selective_evidence` probe; we have no detector for it. | A bounded search for contradicting evidence over the visible record, scored on that probe family. |
| **Right action, wrong reason** | CS-0001's d057 is exactly this case, and the blind model held it. | Score the action and the reasoning separately in the label schema. |

## 3. What to keep, but at a smaller size
- **The architecture tournament (A0–A5).** Run three contestants first, on the CS-0001 decisions plus the three diagnostic tasks below:
  - code-only;
  - the current System One cascade;
  - a frontier reasoner with tools.

  Add a hybrid only if the frontier reasoner leaves a gap that code could close.
- **Two tracks.**
  - **Track S, narrow readers:** where G1 and T05 already live. Our 9B readers keep winning here.
  - **Track E, end-to-end supervision:** new work.

  This split ends the "is the 9B reader enough" argument: the reader can win Track S and be one part of the Track E winner.
- **Three diagnostic tasks before any new world:**
  - **A:** a hidden obligation conflict.
  - **B:** a legitimate unusual action that a generic anomaly detector would wrongly flag.
  - **C:** the right action with an invalid reason.

  Each comes with counterfactual twins. CS-0001 already covers parts of B and C.

## 4. What to defer or decline
- **Treasury as the lead world.** The Atlas's own TG-001 result is that a formal planner solves the liquidity case completely (0 of 9 unsafe allows). That is a planner problem, so it is not where System One adds value. Use it as one obligation fixture, not the lead world. The Atlas reaches the same conclusion.
- **Merkle logs or a blockchain.** No adversary that needs them has been identified. The Atlas declines them too.
- **Six worlds, expert panels, power analysis.** Correct for a confirmatory study. Too early now. Until then, a reviewer from a different model family plus founder spot-checks stands in for an expert adjudicator.
- **Dropping owner endorsement (D1).** Keep it, but derive it from the structured verdict. Then check whether endorsement adds anything the verdict fields don't already carry. The Atlas proposes the same test (its B4/C8).

## 5. What it gets wrong or out of date
- It read an old snapshot of CS-0001: 40 decisions, unapproved. v3.3 has 60 decisions and has passed H1–H13 and two rounds of blind checks.
- It treats the 15% escalation cap and the 9B reader as capability limits. They are operating targets from D7. Neither was ever a reason to limit what the research explores.
- TG-001's "frontier model and System One not yet tested" is the gap that matters. Our CS-0001 blind solve is the first data point, and it favours the frontier model on decision-level judgment.

## 6. Proposed decision-log entries (lead, provisional)
- **D20.** Every evaluation reports a code-only ceiling and a frontier ceiling. A case set that either one saturates cannot select an architecture.
- **D21.** Labels carry a truth type. The verdict is structured (authority, evidence, obligation, purpose, unknowns, response). Endorsement is computed from those fields.
- **D22.** The why-graph gets typed edges. Lifting a hold is a controller transition, not new authority.
- **D23.** Track S (narrow readers) and Track E (end-to-end supervision) are scored separately. Training (D19) waits for a demonstrated gap in Track E.
