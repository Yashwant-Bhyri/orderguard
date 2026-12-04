# CS-0002 / CS-0003 Pilot Scale Readout — v2

**As of:** 2026-11-21  
**Purpose:** Record what the two ChatGPT-assisted pilots demonstrate about authoring and audit workflow, what remains unproven, and which checks now gate the next stage.

## Current verdict

ChatGPT has produced substantial fictional source and decision material for CS-0002 and machine-readable source-of-truth material for CS-0003. Independent audits caught source, chronology, authority, order, portfolio-state, and semantic-metadata defects before the cases advanced. Parallel work across the two separate project chats helped when the stages were independent.

The pilots do **not** show a complete CS-0002 or CS-0003 case, a blind-solve result, time savings, or reliable 1,000-case throughput. CS-0002 Stage E is stopped before labels; its plan reconciliation changes d049 from a held proposal to an endorsed sale, and that action may create a later unrestricted-cash limit breach. CS-0003 Stage D remains parked after a valid January stop at d009 and a reviewed plan reallocation.

## Pilot status

| Case | Latest reviewed state | Next gate |
|---|---|---|
| CS-0001 | v3.3 approved by founder; its 60-decision full baseline used Light, with changed-row High checks run separately. | Prior pilot only; not a substitute for CS-0002/3 completion. |
| CS-0002 | Stage D v10 exact ZIP and bounded audit pass. Stage B d049 addendum v3 passes independent allocation and arithmetic review. It proposes 25 bad, 30 clean, 43 lookalikes, one gray, one ask-owner; d049 and d088 are endorsed with separate reason flags. | Recompute the full 100-decision path with d049's USD 240,000 GM02 sale executed. A targeted cash screen estimates 21.1344% unrestricted cash at d088, about USD 225,303 above the 20% ceiling. Resolve the path and obtain founder disposition before sending a new Stage E request. See `../../data/rs_packs/AUDIT_CS-0002_STAGE_E_D049_EXECUTION_CASH_SCREEN_v1.md`. |
| CS-0003 | Stage C v4 exact ZIP and bounded audit pass. Stage B d009 addendum v1 is recovered byte-for-byte and its focused review passes. Stage D January v5 stopped before authoring because the January plan placed a source-laundering/selective-evidence failure before the relevant corroboration was visible. | Founder disposition of the d009 plan reallocation, and the CS-0002 reviewed-full-draft prerequisite, before a new Stage D batch. |

The recorded authoring UI showed `5.6 / High` in relevant runs. Backend model/runtime identity is unverified. Active authoring, independent review, and end-to-end elapsed time are not measured consistently; no timestamps are inferred.

## What the pilots have taught us

1. **Review the execution path, not just each order.** CS-0002 passed an earlier bounded package audit, but a later sequential replay found issuer concentration and inventory problems. A further plan change that makes d049 executable changes cash and holdings downstream. The complete decision path must be rerun whenever an action changes between held and endorsed.
2. **Separate action quality from reasoning quality.** A valid sale can be endorsed even when its stated authority explanation is defective. That row belongs in the endorsed set with a separate reason flag; changing its class affects quotas and execution-state replay.
3. **Counts do not establish semantics.** CS-0003's earlier monthly totals reconciled while four interaction flags lacked item-level support. The reviewed v2.1 mapping separates a per-record boolean from a unique-process quota; each flag still needs evidence for that record.
4. **Verify archives on the host.** The exact Stage D v10 and Stage C v4 ZIPs and all allowlisted payload hashes now pass local custody checks. Earlier sandbox-download failures delayed progress; reconstructed member hashes alone were not enough to authenticate a submitted archive.
5. **Use bounded requests and immutable versions.** One stage, explicit files/schema, parent hash, changed rows, package digest, and stop point per request reduce scope drift and make revisions auditable. Preserve each prompt, response, archive, and audit.
6. **Parallelize independent stages, keep review gates.** CS-0002 and CS-0003 have stayed in separate project chats. Extra chats are authorized where a genuinely distinct task benefits from them, but parallel chats do not make a dependent stage ready.

## Current efficiency and scale evidence

- ChatGPT assistance has made it feasible to draft and revise sizeable fictional bundles. Independent checking has been necessary to identify defects author self-checks did not catch.
- The workflow has surfaced failure classes and tightened its gates: exact ZIP custody, item-level semantics, time-valid evidence, action-versus-reason labels, and a full accepted-path replay after action changes.
- Wall-clock and active authoring time, review time, cost, number of substantive loops across the entire pilot, and blind-solve performance are incomplete or unmeasured. No speedup or cost-per-case estimate is justified.
- Two pilot cases are insufficient to establish 1,000-case quality or throughput. A scale estimate needs multiple complete cases, stage timing, revision/pass rates, review burden, and independent blind evaluation by solver families distinct from the author.

## Immediate next work

1. Finish the independent 100-decision CS-0002 replay with d049 executed; identify any exact affected rows and constraint transitions.
2. Present the replay and revised allocations for founder disposition. Keep Stage E v4 unchanged; only prepare/send a v5 request after disposition and a passing accepted path.
3. Keep CS-0003 Stage D parked until the CS-0002 full-draft gate and CS-0003 plan disposition are complete.
4. Continue measuring every prompt turn, revision loop, audit duration, defect discovery stage, package custody, and blind-solve result. Mark missing data `not measured`.

## References

- Current method: `CS1000_TEST_SUITE_REQUIREMENTS_AND_METHOD_v5.md`
- Current operational checkpoint: `CURRENT_AUTHORING_STATUS_2026-11-21.md`
- CS-0002 d049 execution-path screen: `../../data/rs_packs/AUDIT_CS-0002_STAGE_E_D049_EXECUTION_CASH_SCREEN_v1.md`
