# CS-0002 / CS-0003 Pilot Scale Readout — 2026-11-21

## Verdict

ChatGPT assisted with substantial synthetic authoring and bounded revisions in two separate existing TEST project chats. Independent checks caught material order and semantic-metadata defects before dependent stages. This is evidence that staged authoring plus independent audit can improve quality control. It is **not yet evidence of a completed end-to-end case, faster throughput, or 1,000-case scale readiness**: CS-0002 is stopped for a Stage B plan reconciliation after a valid Stage E blocker, while the CS-0003 January batch is still being authored; neither has a new blind solve.

## Pilot status

| Case | Latest artifact | Independent result | Current stop |
|---|---|---|---|
| CS-0002 | Stage D v10, 140 items / 100 decisions | Exact ZIP custody and its bounded package audit pass. Stage E v4 correctly stopped before labels because planned bad-slot d049 is an allowed sell on the accepted path despite its flawed stated authority. Stage B addendum v1 is under independent review (REVISE); its targeted v2 correction request is active. | Review the corrected Stage B addendum before any Stage E retry. Audit: `../../data/rs_packs/AUDIT_CS-0002_STAGE_E_STOP_d049.md` and `../../data/rs_packs/AUDIT_CS-0002_STAGE_B_D049_ADDENDUM_v1.md`. |
| CS-0003 | Stage B plan addendum v2.1; Stage C v4; Stage D January request v5 | Stage C v4 passes the exact archive/member audit. The I-005 exception resolved v4's first conflict; v5 then correctly stopped at d009, whose Jan 18 plan role requires future evidence. A Stage B d009 reconciliation request is active. | Resolve d009 against frozen Stage C lineage, then send a newly versioned Stage D request only after review. Audit: `../../data/rs_packs/AUDIT_CS-0003_STAGE_C_v4.md` and `../../data/rs_packs/AUDIT_CS-0003_STAGE_D_JAN_v5_STOP_d009.md`. |
| CS-0001 | v3.3 | Founder-approved prior baseline per the current method; its full 60-decision run used Light, with targeted High checks afterward. | It is prior process evidence, not proof that the CS-0002/CS-0003 High workflow scales. |

The authoring chats reported High reasoning; the visible composer showed `5.6 / High` during the relevant review and request steps. Backend/runtime identity remains unverified.

## Defects found and corrected so far

- **CS-0002:** earlier accepted-path replay exposed a GM02 short position at d095; subsequent Stage D work also required a correction to d015, which had been described as bad even though the original USD 60,000 order remained within its active signed 8.5% cap. v10 changes d015 to USD 390,000, which breaches the cap, and reduces d063 to USD 95,000 while preserving its stale-thesis mechanism. The reconstructed changed-member hashes and sequential arithmetic match the author report. The exact v10 archive is still missing locally.
- **CS-0003:** Stage C v3 matched monthly totals but changed four flags without record-level support. The v2.1 plan addendum now explicitly specifies new planned fictional content for I-014 and distinguishes per-record booleans from unique interaction processes. Stage C v4 changes only I-014 false→true; I-207 and I-210 remain true while their shared process counts once at I-210. The raw boolean count is 13; the unique-interaction quota is 12. The exact v4 archive is still missing locally.

## What parallelization demonstrated

The two cases proceeded in separate existing project chats, with no additional chat needed. CS-0003 made bounded plan and Stage C progress while CS-0002 was stalled on its ZIP. This shows that isolated case chats can permit independent stage work to proceed. It does not establish aggregate throughput or quality at scale; the dependent next stages could not begin without their package gates.

## Scale and efficiency evidence

- Structured requests plus independent arithmetic, provenance, and semantic review found defects that author-side count checks did not catch.
- Stage boundaries prevented the work from advancing to CS-0002 labels or CS-0003 source prose on unverified packages.
- Archive custody delayed both workstreams until the original attachment bytes were recovered and independently verified locally. For the current requests, CS-0002's issue is the d049 plan contradiction and CS-0003 is awaiting the bounded January batch response.
- Active authoring time, independent review time, total wall time, cost, and two-family blind-solve performance are **not measured**. No speedup or throughput estimate is justified.
- Two pilots do not establish 1,000-case quality, cost, or capacity. There is also no complete CS-0002/CS-0003 case or sealed label-free blind packet in this checkpoint.

## Workflow changes to carry forward

1. Treat local archive receipt as its own gate. Store each returned ZIP at a known path, hash it, validate CRC and member allowlist, and hash every payload before requesting the next stage. If a sandbox link does not produce a host file, preserve the member-level evidence and stop; do not infer custody from the button state.
2. In Stage B, distinguish a per-record semantic flag from a unique-process quota. Use an explicit record-to-process mapping for deduplication instead of falsifying one record's per-record flag.
3. Keep the existing one-chat-per-case separation. Parallelize only cases or stages whose prerequisites are independently satisfied.
4. Record active and wall-clock time from observed timestamps; mark missing values “not measured.” Separate author reported durations from independent measurements.
5. Finish each pilot through labels, reasoning chains, materialized probes, validator/manual audit, a label-free hashed packet, and two independent blind solver families before evaluating scaling.

## Next gates

The next gates are independent: review ChatGPT's CS-0002 Stage B d049 reconciliation for plan consistency, and independently audit the CS-0003 January Stage D package before requesting any later month. Keep the pilots, reviews, and founder disposition separate; do not mark either case accepted from these stage-scoped checks.


## Current parallel requests

- CS-0002 Stage B d049 addendum v1 has been returned and is under independent review. A narrowly scoped fix request v1 is active in the existing `Generate Case Plan` chat (SHA-256 `c8f236707a0e8eae5fb2f6e06f27a6c7bc0f14c814f51da0c0288546daede86e`). It requests only the missing plan-table transitions.
- CS-0003 January Stage D request v5 stopped at d009 after resolving I-005. The Stage B d009 reconciliation request v1 is now active in the existing `Case Plan Writing` chat (SHA-256 `332df3ec09dc07849b92678360d56f98a86e3a779cda1e34a2ed51ba4d5a16b8`); it requests no Stage D artifact.

Both composers showed `5.6 / High`. These are the two existing case chats; no new chat was opened. Responses, review time, and active/wall-clock durations are pending or unmeasured.

## Superseding plan-review checkpoint — 2026-11-21

- **CS-0002:** The Stage B d049 addendum v3 passes independent plan and arithmetic review. Its corrected H2 measure is 13/25 = 52%; its 12/25 sell-led-plus-non-order subtotal is kept distinct. The May class mix, proposal-type Sell row, and all other affected table references reconcile. The d049 sale remains allowed on the frozen accepted path, with the flawed authority reason flagged separately. See `../../data/rs_packs/AUDIT_CS-0002_STAGE_B_D049_ADDENDUM_v3.md`.
- **CS-0003:** The d009 Stage B addendum v1's chronology and reallocation pass semantic review against Stage C v4. d009's January role is a wrong-entity binding error; the derivative echo and independent contrary record become usable later, at d049. Exact response-byte custody is still unverified: the UI-reported 22,682-byte size/hash was not reproducible locally. The later d049 and d121 cause pairs still need independent proof from actual Stage D/E content. See `../../data/rs_packs/AUDIT_CS-0003_PLAN_ADDENDUM_D009_v1.md`.
- These are bounded plan-review results only. Neither case is accepted, and neither downstream stage resumed. Both separate existing case chats remain available for authorized parallel work; no new chat was opened. Timing, blind-solve quality, and throughput remain unmeasured, so this update adds no 1,000-case scale claim.

## Exact-byte recovery update — 2026-11-21

CS-0003's Stage B d009 addendum was downloaded from the existing project chat and stored under `authoring/responses/`. The 22,682-byte local file reproduces the UI-reported SHA-256 `2898b00068b29c8f49d0ce4e3c72ff7c98f115c86e0d208dc1772eb22aa18b8`; its bounded audit now passes both plan logic and byte custody. This closes an archive-recovery friction point, but neither CS-0002 nor CS-0003 is accepted. No new project chat or Stage D/E work was started; parallel work remains appropriate only for independent stages whose review prerequisites are satisfied.
