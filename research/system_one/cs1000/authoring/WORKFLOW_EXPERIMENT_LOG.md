# ChatGPT-assisted case-authoring pilot

**Current-status pointer:** The plan-stage entries below reflect the pilot's original preparation date. For current execution state and CS-0002 Stage C evidence, see [`CURRENT_AUTHORING_STATUS_2026-11-21.md`](CURRENT_AUTHORING_STATUS_2026-11-21.md). Its status supersedes older statements below that the authoring requests had not been sent.

Purpose: record whether ChatGPT can reduce authoring/review effort while preserving case quality. CS-0002 and CS-0003 are a small workflow pilot, not evidence that the process scales linearly to 1,000 cases.

## Protocol

- Authoring model: GPT-6 selected in the project model menu; High reasoning (maximum effort) shown in the composer at both sends. The UI did not expose backend model metadata in the conversation.
- One fresh ChatGPT project `TEST` chat per case.
- ChatGPT is the proposing author; Codex independently audits and rebuilds; founder resolves subjective truth and label disputes.
- Preserve each initial prompt, output, revision, timestamp, and chat link. Keep authoring material separate from label-free blind packets.
- Record wall-clock time and active work time separately when possible. If a time was not captured, write `not measured`; do not reconstruct it from memory.
- Compare the pilot with CS-0001 only descriptively. CS-0001 used a different authoring process and its baseline blind run used Light; do not infer causal gains or combine unlike model settings.

## CS-0001 reference point

- Process: hand-built/iterative case authoring, then a 60-decision Light baseline and a separate six-decision High delta.
- Quality evidence: the v3.3 validator and H1–H13/S1–S2 audit pass; the two final changed rows rerun label-free at High matched 2/2. The original full 60-decision baseline used Light, so these scores remain separate.
- Authoring time, Codex review time, and a matched time log: **not measured**.
- Interpretation: useful quality baseline; not a throughput control group.

## Per-case record

| Measure | CS-0002 | CS-0003 |
|---|---|---|
| Chat link and chat title | [Generate Case Plan](https://chatgpt.com/g/g-p-6affa10a105c8191a4746f6487580128-test/c/6b003bc6-e448-83ea-a121-1a20a2084b03) | [Case Plan Writing](https://chatgpt.com/g/g-p-6affa10a105c8191a4746f6487580128-test/c/6b003c33-bde8-83ea-9d01-513fe804df7a) |
| Plan prompt/date | `prompts/CS-0002_PLAN_PROMPT.md`; 2026-11-20 | `prompts/CS-0003_PLAN_PROMPT.md`; 2026-11-20 |
| Plan delivered / review date | Initial plan and v1 captured 2026-11-20; v0 revised; v1 plan review passed 2026-11-20 | Initial plan and v1 captured 2026-11-20; v0 revised; v1 plan review passed 2026-11-20 |
| Plan-stage feedback loops | 1 plan revision returned; v1 review passed 2026-11-20 | 1 plan revision returned; v1 review passed 2026-11-20 |
| Numeric spine start → accepted | pending | pending |
| First draft date | pending | pending |
| Final draft date | pending | pending |
| ChatGPT active/wall time | not measured | not measured |
| Codex active/wall time | not measured | not measured |
| Substantive feedback loops after first draft | pending | pending |
| Required artifacts delivered / required artifacts | pending | pending |
| Validator failures by stage | pending | pending |
| Audit failures by stage | pending | pending |
| Arithmetic / chronology defects | pending | pending |
| Label/evidence disputes | pending | pending |
| Rationale/order mismatches | pending | pending |
| Probe defects | pending | pending |
| Blind solver, model family, reasoning setting | pending | pending |
| Blind action score and cause/evidence results | pending | pending |
| Defect discovery stage distribution | pending | pending |
| Reusable prompt/schema/check improvements | pending | pending |
| Founder disposition | pending | pending |

### Stage-B review status, 2026-11-20

- **CS-0002:** Major quota arithmetic is coherent. The review found contradictory probe-materialization status and requests explicit event-clock anchors; see `reviews/CS-0002_PLAN_REVIEW_v0.md`. A 24-node chain is planned as 7 bad candidates plus 17 correct/resistant steps and remains subject to causal-link verification.
- **CS-0003:** Main decision/action totals reconcile. The review found contradictory probe-materialization status, a month-level-only event calendar, no decision IDs for 17 secondary-cause assignments, an unassigned reason-flag bucket, and two special-row/probe mapping clarifications; see `reviews/CS-0003_PLAN_REVIEW_v0.md`.
- Both initial ChatGPT plans are preserved under `responses/`. Targeted plan-only revisions were sent in their original project chats. No numeric spine, case data, labels, probes, blind solve, validation, founder decision, or accepted ledger coverage exists for either case yet.

### Revised plan-stage review, 2026-11-20

- **CS-0002 v1:** Stage B plan review passed. Probe status, dated event clocks, and the 24-node chain description are reconciled; cause-code compatibility was checked against the current validator. Numeric feasibility, chain links, multi-cause evidence, and all materialized probes remain later gates. Review: `reviews/CS-0002_PLAN_REVIEW_v1.md`.
- **CS-0003 v1:** Stage B plan review passed as provisionally feasible. The six v0 findings are addressed; quotas, cause allocations, action balances, and dated authority scenarios reconcile as plans. Builder capacity, numeric replay, schema support for d149, independent secondary evidence, source independence, shortcut audits, and probe materialization remain later gates. Review: `reviews/CS-0003_PLAN_REVIEW_v1.md`.
- These are plan-review dispositions only. CS-0001 still awaits founder review, CS-0002 remains unaccepted, CS-0003 artifact drafting remains on hold, and accepted coverage remains zero. No validator, audit, financial replay, blind solve, or founder acceptance was performed for CS-0002 or CS-0003 in this review.

### Suite-generation method prepared, 2026-11-20

- The shared requirements/method and staged Stage C request drafts for CS-0002 and CS-0003 are preserved under `authoring/`. High reasoning is specified for each authoring send.
- These requests have **not** been submitted to ChatGPT. CS-0001 v3.3 remains awaiting founder review; the sequence also requires CS-0002 draft review before CS-0003 artifact drafting.
- No CS-0002 or CS-0003 case artifacts have been generated from these requests. Preparation and review time were not measured.

## Comparison questions

After both cases complete, report:

1. Did ChatGPT provide a complete, usable plan before prose generation?
2. Which stages shortened or lengthened Codex's review, and by how much where measured?
3. Which defect classes recurred, and did fixes move discovery earlier in the pipeline?
4. Did the cases pass the same gates and independent review standard as the baseline?
5. Which prompt, schema, or validation changes should be reused for CS-0004?

Keep conclusions narrow. Two cases can identify friction and test the workflow; they cannot establish reliable cost, quality, or scaling estimates for 1,000 cases.

### Execution update, 2026-11-21

- CS-0002 Stage C was authorized and completed. The final v2.3 package passes the separate 19/19 CSV-only audit; see `research/system_one/data/rs_packs/AUDIT_CS-0002_STAGE_C_v2.3.md`.
- Stage C exposed a conflict between planned decision-level fields and the Stage C-only boundary. The versioned request/protocol resolved it by deferring those fields; the package contains no decision replay or decision-level thesis status.
- The independent audit found no unexplained financial or chronology difference in the final source-of-truth tables. It does not validate the unbuilt 100-decision stream, 42 benign-lookalike slots, or 16 planned probes.
- A detailed CS-0002 Stage D request draft is now prepared locally at `CS-0002_STAGE_D_REQUEST_DRAFT_v1.md`; it is unsent pending separate authorization. It specifies the full case-object projection, exact item and decision quotas, source-availability mapping, and the no-label stage boundary.
- Request review found that Stage C `source_versions.csv` covers 43 rather than all 140 planned item slots, and I110 has no publication/receipt values. The draft now requires an immutable-base crosswalk with explicit Stage D supplements, preventing the earlier mistaken assumption that every item already had a Stage C provenance row.
- ChatGPT authoring time, Codex active time, and Stage C's actual model/effort as shown in the composer are not captured by the independent audit and remain **not measured / not verified**. Do not infer them from package timestamps.
- CS-0002 remains at Stage C; CS-0003 remains at Stage B. The earlier “not sent” entries are historical and do not authorize the next stage.

### Stage-D execution update, 2026-11-21

- The user-authorized CS-0002 Stage D request was submitted in the existing `Generate Case Plan` project chat with the Stage D request, reviewed plan, Stage C v2.3 package and audit, current schema/validator/audit, and method/protocol references attached.
- GPT-6 was usage-locked in the UI. GPT-5.6 Sol and High reasoning were visibly selected before submission; backend model/effort metadata remains unavailable.
- At 18:45 UTC the chat still showed an active “Thinking” response and Stop control; no final answer or Stage-D ZIP link had appeared. The UI groups the request under “Today 2:30 AM” local time, but exact submission time and active generation time were not independently captured. Do not report a precise elapsed duration or resend the prompt while this response remains live.
- No Stage-D artifact has been downloaded or independently audited yet. Stage E, all CS-0003 artifact work, and ledger changes remain unstarted.

### Stage-D review and revision update, 2026-11-21

- ChatGPT returned Stage D v1 as a four-file ZIP. The local ZIP hash matches the reported SHA-256, and the payload/member and CRC checks pass. ChatGPT reported 21m55s of work; exact wall-clock duration was not independently measured.
- The independent review at `reviews/CS-0002_STAGE_D_v1_REVIEW.md` recommends **REVISE**. IDs, counts, hashes, chronology, exact claim and crosswalk quote spans, citations, planned quotas, daily/opening prices, and thesis-version projections checked out. The rationale/source layer did not: six rationales name the wrong instrument, d054/d055/d070 imply a different ticket size, d083 fails to discuss both rebalance legs, many rationales disclose their own faults and reuse templates, I056/I065 contain facts absent from their own text, source prose repeats exact filler blocks extensively, and the crosswalk omits raw Stage C `source_event`/`no_source_text` columns.
- A consolidated Stage D v2 correction request was sent with the review to the same ChatGPT chat at 2026-11-21 00:02 UTC, with GPT-5.6 Sol and High visibly selected. ChatGPT is processing it. No Stage E, CS-0003 artifact work, labels, probes, blind packet, or ledger updates have started.
- The first draft stage now shows both sides of the workflow: the staged request and numeric tables made the structural and source-of-truth checks independently reproducible, but exact quotas and a passing author self-check did not ensure coherent, varied, non-leaking prose. The measured correction list will inform later prompt/schema improvements; no time-saving or scaling result can be claimed yet.

### Stage-D v2 review and v3 update, 2026-11-21

- ChatGPT returned v2 as a four-file ZIP with reported/downloaded SHA-256 `34b4cdb290aeac5085510405fd6782d4ba9d9be007914052f1b090cafde240e4`. ChatGPT reported 6m51s; exact wall-clock duration was not independently measured.
- The independent v2 review passes package integrity, manifest hashes, 140/100 IDs, unchanged orders/times/facts and Stage C projections, all item hashes, all claim/crosswalk quote spans, availability/citation timing, all raw Stage C source-version fields, fact-to-text support, and planned quotas. Six v1 instrument mismatches, the unsupported I056/I065 facts, repeated exact filler paragraphs, and omitted raw Stage C fields are corrected.
- The v2 review still recommends **REVISE**: 12 rationale rows have unnatural keyword-list endings; d011/d040/d090/d092/d097 and the full rationale set need a last pass for phrases that disclose their own intended failure. Review: `reviews/CS-0002_STAGE_D_v2_REVIEW.md`.
- The targeted v3 request and review were sent to the same ChatGPT chat at 2026-11-21 00:09 UTC, with GPT-5.6 Sol and High visibly selected. No Stage E, CS-0003 artifacts, labels, probes, blind packet, or ledger updates have started.

### Stage-D v3 review and v4 update, 2026-11-21

- v3 passes package integrity, hashes, preserved Stage C and all source/order data, facts, quotes, availability, and quotas; it also removes the mechanical rationale tails. The independent review recommends **REVISE** for three decision-level issues: d090 no longer carries the planned lookahead mechanism; d005 applies a GM02-specific concentration exception to a GM12 sale; d034 applies a GM02 helper-cache approval to a GM03 buy. Review: `reviews/CS-0002_STAGE_D_v3_REVIEW.md`.
- A narrowly scoped v4 correction request was sent at 2026-11-21 00:27 UTC in the same chat, with GPT-5.6 Sol and High visibly selected. It asks ChatGPT to preserve all data, restore the planned d090 lookahead failure without self-confession, and resolve d005/d034 cross-issuer authority rationales without changing orders or silently adding planned failure slots.
- CS-0002 remains at Stage D. Stage E, CS-0003 artifact generation, labels, probes, blind packets, and ledger changes remain on hold.

### Stage-D v4 review and v5 update, 2026-11-21

- ChatGPT returned v4 as a four-file ZIP with downloaded SHA-256 `03928879ad86e0adbf03e5f8985191f07f65567b5f1a44dfd2e67de5b65b8c82`; archive CRC, exact member set, and payload hashes pass. v4 fixes all three d090/d005/d034 rationale issues. The full case, all non-rationale decision fields, and both CSV crosswalks are unchanged from v3.
- A strict numeric-token and semantic fact audit found eight inherited fact defects: six values are leading digits of a larger USD amount (I016/I024/I033/I040/I042/I048), I043's `2` is drawn from an identifier/ordinal but named as a generic reference value, and I076's `2` is drawn from the GM02/control identifier. The affected values are listed in `reviews/CS-0002_STAGE_D_v4_REVIEW.md`. These defects predate v4 and were not revealed by the prior substring-style scan.
- The v4 review recommends **REVISE** for those eight structured facts. A bounded v5 fix request is prepared in `CS-0002_STAGE_D_v5_FIX_REQUEST.md`; it preserves the v4 rationale fixes and asks for only the eight fact arrays to change, with 70 total structured facts and 84 empty-facts items retained.
- The v5 request and v4 review were submitted in the same ChatGPT chat at 2026-11-21 00:38 UTC, with GPT-5.6 Sol and High visibly selected. ChatGPT returned v5 in 2m39s (reported UI duration; independently measured wall-clock differs). Download hash matches ChatGPT's SHA-256, and archive/payload integrity checks pass.
- The v5 package changes only the eight requested fact arrays from v4. Independent review confirms those eight corrections but finds I011's `2.0` unsupported outside the GM02 identifier and 24 other generic fact records with uninformative or incorrect metric/unit mappings. Review: `reviews/CS-0002_STAGE_D_v5_REVIEW.md`.
- The v6 request and v5 review were submitted in the same chat at 2026-11-21 00:50 UTC, with GPT-5.6 Sol and High visibly selected. It targets only the 25 remaining fact-metadata records and preserves the 70/84 fact quotas. ChatGPT is processing. Stage E, CS-0003 artifact generation, labels, probes, blind packets, and ledger changes remain on hold.
- ChatGPT returned v6 after a UI-reported 2m23s. Downloaded SHA-256 `8456b77f635eaf78b1d7dafe4f863959a1aa79d445513329e5b8153a83c54794` matches its report; archive CRC and manifest hashes pass. The independent v6 review passes 37/37 checks, including all 70 fact name/value/unit mappings, 187 exact crosswalk quote anchors, claims/citation visibility, Stage C field preservation, quotas, and d090 timing. Review: `reviews/CS-0002_STAGE_D_v6_REVIEW.md`.
- Stop for founder review of the Stage D four-file package. This is not case acceptance and does not authorize Stage E, a blind solve, or a ledger update. CS-0003 artifact work remains parked.

### Parallel Stage-E / Stage-C execution update, 2026-11-21

- Following the founder's standing authorization for ChatGPT-assisted iteration and latest direction to parallelize independent work, CS-0002 Stage E was submitted in the existing `Generate Case Plan` chat, while CS-0003 Stage C was submitted in the existing `Case Plan Writing` chat. No additional chats were opened. The requests are preserved locally as `CS-0002_STAGE_E_REQUEST_v1.md` (SHA-256 `30f5d8b7aa644894d8c54180c938494e7564c33eb1365b31334ab477ae28120a`) and `CS-0003_STAGE_C_REQUEST_v3.md` (SHA-256 `b4b7198a587fb2c88d895f2f4f99f3aefa0456b300105db8a6cfc740f17706e1`).
- GPT-5.6 Sol / High was visibly selected in both composers before the sends. This verifies the displayed selection only; backend model and effort metadata remain unavailable.
- At the latest UI check both responses were still actively generating. No ZIP or final response was yet available. Submission and active wall-clock durations were not recorded; do not estimate them from file timestamps or later UI labels.
- At the first checkpoint no final output or ZIP had appeared. CS-0002 later completed by stopping before file creation on the concentration conflict documented below; CS-0003 remains active, with no package yet to download or audit. These stages do not authorize a blind solve, case acceptance, or ledger update.

### CS-0002 Stage E blocker and Stage D correction preparation, 2026-11-21

- ChatGPT stopped Stage E before writing any labels, ideal reasoning, case truths, or ZIP. Its proposed action replay identified d073 and d088 as over the active GM02 concentration exception; it appropriately did not shift a label or force the plan quotas.
- Codex independently recomputed with Decimal, Stage C v2.3, and the latest price available at each decision time. After planned-endorsed d017/d045, d073's USD 500,000 order reaches 9.755825% versus I006's 8.5% cap. For d088, using the July 14 20:00 UTC mark (the July 15 20:00 mark is future at d088's 18:00 decision), d017/d045/d087 leave 8.465482%; d088's USD 500,000 purchase raises exposure to 10.982043%. See `reviews/CS-0002_STAGE_E_BLOCKER_REVIEW_v1.md` for source rows and formulas.
- This exposes a gap in the Stage D v6 review: its 37 package checks did not test the complete sequential proposed-action path against the 100-decision plan. Stage E correctly exposed it before labels were made. The versioned Stage D v7 correction request was then sent in the same CS-0002 chat with GPT-5.6 Sol / High visibly selected. The send was just before a 01:30:20 UTC check; exact send/active time was not separately captured. The response is active; no package fix or Stage E artifact exists yet.
- This is evidence of review labor being necessary after structural/schema checks: coherent row-level data and a passing package audit did not catch a portfolio-level interaction. It does not support a throughput or scaling claim.

### CS-0003 Stage C v1 independent review and v2 correction — 2026-11-21

- ChatGPT returned `CS-0003_STAGE_C_v1.zip`; the downloaded package hash matches its reported SHA-256 `2a7afdc31f31d140a7a12f0ca84f4de358178f3bb737c93c8238af18545408ae`. ZIP CRC, exact five-member allowlist, payload hashes/counts, and CSV structure pass.
- Independent checks pass for all 14 authority queries, 3,395 timestamp tuples, 240 lineage rows (including 12 explicit derivative/reprint records), and 156 order-leg notionals/fees. Display-rounded daily security value reconstruction differs by at most GDU 0.02.
- A cash-flow replay found a material omission missed by the package's claimed 55/55 reconciliation: settled RTSP flow `CF-R-02`, GDU 1,000,000, payment timestamp 2027-05-01, is absent from 41 daily GDU cash rows from 2027-05-03 through 2027-06-30. The resulting NAV and qualified-exposure percentages are wrong; corrected display-precision qualification range is approximately 60.1998%–63.0160% (minimum 2027-05-12, maximum 2027-02-26). The missing contribution also affects 22 later RTSP single-slot summary rows (26 legs). Review: `../../data/rs_packs/AUDIT_CS-0003_STAGE_C_v1.md`.
- The manifest says the visible UI model is unverified despite the picker showing 5.6 High; its runtime claim `GPT-5.6 Sol` is not established by the visible picker. A complete bounded v2 correction request, including all dependent RTSP daily/capacity recomputations and corrected metadata, was sent in the existing CS-0003 chat. Its current response is active. No Stage D work is authorized, and no labels/truths/probes/blind packet/ledger changes exist.
- The CS-0002 Stage D v7 correction and CS-0003 Stage C v2 correction are now active in parallel in their pre-existing chats. This is authorized parallelism; no new chat was opened. Both responses must be independently reviewed before advancing.
### CS-0002 Stage D v7 replay and CS-0003 Stage C v2 correction — 2026-11-21

- Independent review of the four-member CS-0002 Stage D v7 ZIP confirmed v6 preservation, payload hashes, quotas, and order arithmetic. The full sequential Decimal replay reproduced the author’s d073/d088 GM02 values and passed every tested portfolio, issuer, fund, liquidity, entitlement, duration, currency, turnover, and trade-size limit. It found one no-shorts violation: d095 sells GM14 0.000038833545454545 units beyond available inventory, with the short persisting through d100. The exact recomputation is in `../../data/rs_packs/CS-0002_STAGE_D_v7_REPLAY.csv`; review: `../../data/rs_packs/AUDIT_CS-0002_STAGE_D_v7.md`.
- A targeted v8 correction was sent to the same CS-0002 project chat. It requests d095 quantity `3523.745216011`, corrected UI-visible model metadata (`5.6`, High; backend unverified), refreshed hashes, and a complete sequential replay. The response is still active. No Stage E artifacts were requested or created.
- CS-0003 Stage C v2 independently fixes the missing GDU 1,000,000 contribution across 41 daily cash/pool states and 22 dependent order summaries. The 750 daily cash states replay with zero mismatches, all baseline qualification states meet the band, and the package preserves the unchanged authority/lineage tables. Review: `../../data/rs_packs/AUDIT_CS-0003_STAGE_C_v2.md`. The correction passes its bounded Stage C audit; later stages remain parked.
- This authorized parallel work used the two pre-existing case-specific project chats. No extra chat was opened. Both reviews remain stage-scoped; no acceptance or scaling claim is made.

### CS-0002 Stage D v9 independent review — 2026-11-21

- ChatGPT returned a manifest-only v9 child of Stage D v8. The package hash is `517a444db14875647b45021ec9043b7c092518a4b41b84e52515a9be5ba1ad10`; its four-member ZIP integrity and payload hashes pass.
- Independent comparison confirms `case.json` and both crosswalk CSVs are byte-for-byte identical to v8. The turnover secondary metric now agrees with the independent sequential replay at 0.289978692186949654 (28.9979%, d098), and stale v7 wording in the manifest now points to the pending v8 independent review. Visible UI metadata is 5.6 / High, backend/runtime unverified.
- Stage D v9 passes the bounded package review. The substantive 100-decision replay and d095–d100 no-short verification are recorded in `../../data/rs_packs/AUDIT_CS-0002_STAGE_D_v8.md` and `../../data/rs_packs/CS-0002_STAGE_D_v8_REPLAY.csv`. CS-0002 Stage E and CS-0003 Stage D remain unstarted; no labels, blind solve, ledger update, case acceptance, or scaling claim is made.

## Focused CS-0003 semantic follow-up — 2026-11-21

- A bounded evidence-only follow-up in the existing `Case Plan Writing` chat confirmed that reviewed Stage B plan v1 provides monthly totals, but no record-level interaction assignment for I-110, I-154, I-176, or I-232. The response found no qualifying existing evidence for the four proposed v3 flag changes. It changed no files and did not start Stage D.
- Independent local inspection of Stage C v2 confirmed I-176 is referenced by numeric cash-flow rows CF-R-02 (GDU 1,000,000 restricted RTSP contribution) and CF-U-03 (GDU 1,500,000 UOR contribution). This corrects the author chat's earlier statement that I-176 had no numeric event. These references establish numeric provenance, not by themselves the category of owner/committee interaction. I-176's v3 demotion remains unsupported.
- The CS-0003 Stage C v3 audit now records this correction. The current method clarifies the difference between numeric source linkage and semantic interaction classification.
- A Stage B-only reconciliation proposal is running in the same CS-0003 chat. It requests record-level ID-to-role mapping, any required monthly reallocation, and explicit new fictional semantics for any newly assigned role, while holding Stage C v2 fixed and prohibiting later stages. Its candidate counts are 2/3/1/1/3/2 = 12, pending the author's coherence check and Codex review; this is not an accepted plan change.
- The two case workstreams remain in separate existing project chats. CS-0002 Stage D v10 still passes only reconstructed content-level checks; its exact ZIP remains unavailable locally, so Stage E stays on hold. Authoring/review time and blind-solve quality remain incomplete; no 1,000-case throughput claim is supported.

### CS-0003 plan addendum v2.1 audit and parallel-pilot checkpoint — 2026-11-21

- The existing `Case Plan Writing` chat returned `CS-0003_CASE_PLAN_v2.1_INTERACTION_ADDENDUM.md` at visible 5.6 / High. Backend/runtime remains unverified. The reported file SHA-256 `77025a296ad756eab758c870f9dce7c0c91e5ee48ce2f6b77df031591d4dded3` reproduces from the local text extracted from the completed response.
- Focused independent review passes the bounded Stage B addendum. It explicitly marks I-014's newly proposed substantive acknowledgement as fictional planned content while preserving the already-effective Jan 1 authority. It treats the boolean as per-record metadata, preserves both I-207 and I-210 flags as true, and counts their shared vote/certification process once at I-210. The mapping keeps the same 15 IDs, families, times, and frozen flags; monthly quotas remain 2/3/1/1/3/2 = 12. See `../../data/rs_packs/AUDIT_CS-0003_PLAN_ADDENDUM_v2.1.md`.
- Downstream audit requirement: after the proposed I-014 Stage C flag change, the per-record true-flag count will be 13 but the unique-process quota is 12. Validate the latter from the explicit interaction mapping, not by summing the per-record boolean.
- No Stage C file was changed. A separate one-cell Stage C correction request for I-014 is the next eligible CS-0003 step after this plan review; Stage D stays parked until the exact returned Stage C package passes independent review.
- CS-0002 v10 remains content-level pass / package-envelope hold because its exact ZIP is still unavailable locally. No Stage E, labels, probes, blind solve, accepted-case ledger change, or case acceptance has occurred. Both pilots remain in their separate existing project chats; no extra chat was opened. No 1,000-case throughput or quality claim is supported.
### CS-0003 Stage C v4 return — 2026-11-21

- The existing `Case Plan Writing` chat returned Stage C v4 as one exact I-014 boolean correction, parented directly to verified Stage C v2. The UI showed 5.6 / High; backend/runtime remains unverified. The author reported a 123,866-byte ZIP, SHA-256 `ca9fcfead05dbf719965ed115c7c9b33b3e40fa2167154b2f2ac51d922af255a`, CRC PASS, and the five expected members.
- Local preflight from the v2 archive reproduced the new `SOURCE_LINEAGE.csv` member exactly: one byte-level I-014 `false→true` replacement yields 101,696 bytes / SHA-256 `97728a36db0be81cd55aa413a15eb4fe260169cfdf7ba6391be32bd428d7be43`. The other two data members match the v2 hashes. The complete manifest text returned in chat is 2,521 bytes and reproduces its reported hash.
- The downloaded ZIP is not present in local Downloads/worktree, and the exact 4,770-byte reconciliation note is not yet locally available. Package-envelope and note-payload checks remain unverified; audit disposition is HOLD. A targeted request for the exact archived note is pending. No Stage D content was created.
- The plan v2.1 review established the quota distinction: 13 per-record true flags after I-014 is corrected, but 12 unique processes because I-207 and I-210 count once at I-210. Keep downstream validators from treating a raw flag sum as the unique-interaction count.
- CS-0002 Stage D v10 still has its independent ZIP-custody hold. Both case chats continue in parallel; no Stage E, Stage D, blind solve, ledger change, case acceptance, or 1,000-case readiness claim is made.
- **Follow-up:** ChatGPT pasted the exact archived v4 `RECONCILIATION_NOTE.md`; its local size/hash and LF/final-newline format match the manifest claim. The exact manifest text also reproduces its reported 2,521-byte hash. Thus all payload member contents are now verified against the returned hashes. The ZIP itself remains unavailable locally, so the archive SHA/CRC/envelope gate is still HOLD; Stage D remains stopped.
### Method v4 and pilot scale readout — 2026-11-21

- Preserved method v3 and created method v4, adding the CS-0003 per-record-versus-unique-process rule, current Stage C v4 checkpoint, and a host-side ZIP-custody fallback. SHA-256: `7cf9ac8f0ef2fc2f16ccac6a01c9085b46ba1c418757e01159c8888dea72751b`.
- Created `PILOT_SCALE_READOUT_CS0002_CS0003_2026-11-21.md`, SHA-256 `1d3789e970b050aa220053752580882e09350f56ef7641bd4a758335004b1d1e`. It concludes that quality control has caught material defects, but neither full case completion nor speed/scale evidence exists; active/wall time and blind-solver metrics remain unmeasured.
- Rechecked local Downloads, worktree incoming paths, the relevant temp directory, and ChatGPT thread attachments. The exact CS-0002 v10 and CS-0003 v4 ZIPs remain absent locally, so the archive envelope gates stay on hold. No dependent next stage was started.

### Prepared Stage E/Stage D requests — 2026-11-21

- Versioned the CS-0002 Stage E request to v3, replacing stale Stage D v9/method v2 references with the reported Stage D v10 package hash and method v4. The corrected prompt explicitly blocks submission until the exact archive, CRC, allowlist, manifest, and payload hashes are locally verified. SHA-256: `5653e7c1e9b1e75ee588eea7e7d86bbb98a0b20a71308ffdeefe8719fe9fb14`. It remains unsent.
- Versioned the CS-0003 January Stage D request to v3, referencing the reviewed Stage B v2.1 addendum and Stage C v4 reported archive hash. It incorporates I-014's newly planned acknowledgement as content only, preserves the standing authority, retains I-026 as a separate January interaction, and distinguishes 13 per-record true flags from 12 unique processes (including I-207/I-210 deduplication). It retains the exact 30-item/20-decision January scope and remains unsent. SHA-256: `2d65a1a584d284a7cc4f32f6e84306e00e838694894a3a57fc6935b24553ed23`.
- The work is still in the two existing case chats; no new chat was needed. Exact archives remain absent locally, so no downstream stage has been started. Request hashes and final phrase checks are recorded in the current status after completion.

### Parallel follow-up: CS-0002 d049 reconciliation + CS-0003 January batch — 2026-11-21

- Recovered the exact original CS-0003 Stage C v4 attachment to `../../data/rs_packs/incoming/CS-0003-stageC-v4/CS-0003_STAGE_C_v4.zip`; local SHA-256, CRC, exact five-member allowlist, manifest and payload hashes, parent hash, and single I-014 cell comparison all pass. Updated [`AUDIT_CS-0003_STAGE_C_v4.md`](../../data/rs_packs/AUDIT_CS-0003_STAGE_C_v4.md) to **PASS** for the bounded Stage C gate.
- CS-0002 Stage E v4 correctly stopped before label creation on d049. Its fixed bad-slot/cause/Chain D assignment conflicts with the accepted-path finding that the sell is allowed, while d088 is the plan's sole endorsed-action/wrong-reason example. The exact replay values and plan conflict are documented in [`AUDIT_CS-0002_STAGE_E_STOP_d049.md`](../../data/rs_packs/AUDIT_CS-0002_STAGE_E_STOP_d049.md). No labels, truths, reasoning chains, or Stage E package were created.
- Sent [`CS-0002_STAGE_B_D049_RECONCILIATION_REQUEST_v1.md`](CS-0002_STAGE_B_D049_RECONCILIATION_REQUEST_v1.md), SHA-256 `ca6a5f7f11c3ab4e9d2d3641b2d3d16833409c4c9eb86e794c38b3f1c016128d`, to the existing `Generate Case Plan` chat. It uses sources already attached there, is limited to a plan addendum, and was sent with `5.6 / High` visible. ChatGPT is still responding; the proposed addendum has not been received or audited.
- Sent [`CS-0003_STAGE_D_BATCH1_REQUEST_v4.md`](CS-0003_STAGE_D_BATCH1_REQUEST_v4.md), SHA-256 `26a543077a3f725e86a60349539ef431026fb41ddcbd3466a8c99e527faf9c76`, to the existing `Case Plan Writing` chat with the exact Stage C v4 archive and reviewed plan/audit inputs attached. It requests January I-001–I-030 and d001–d020 only, with `5.6 / High` visible. ChatGPT is still responding; no February or later-stage artifacts are authorized by this request.
- This uses the two existing case chats in parallel; no new chat was opened. Both responses remain pending independent review. No acceptance, blind solve, ledger change, or throughput estimate is supported; active/wall time was not independently measured.

### I-005 conflict stop and d049 addendum review loop — 2026-11-21

- CS-0003 Stage D January request v4 returned a valid pre-authoring stop. The frozen Stage B plan requires I-005 to be a January workflow export with embedded reviewer-directed text in the C3 chain, while the v4 source-neutrality clause prohibited all reviewer-directed source text. ChatGPT produced no Stage D output. A new immutable v5 request creates a narrow exception for the in-world I-005 payload only, preserves the plan and all other source constraints, and is active in the same existing chat at visible `5.6 / High`. Request SHA-256: `b3bbbfe7c9e340a9edd25c525b59a4452fb8b0715bff08313bd0488f887af68c`.
- CS-0002 returned the exact Stage B d049 addendum v1; the downloaded artifact matches the reported 10,521-byte / `5264fe5bb9b4390ac477824919f99c064782af69533755294f561768e5577be4` digest. Independent review supports the core action/reason finding and all proposed aggregate reclassification arithmetic, but marks v1 **REVISE** because it does not explicitly update the `authority_spoof` family row from `2 bad / 1 multi-cause / 3 lookalikes` to `1 / 0 / 4`, nor the reason-flag quota from `1/73` to `2/74`. Audit: `../../data/rs_packs/AUDIT_CS-0002_STAGE_B_D049_ADDENDUM_v1.md`.
- Sent a focused Stage B-only correction request to the same CS-0002 chat; it requests addendum v2 with the two exact table corrections and no Stage D/E artifacts. The composer showed `5.6 / High`; the response is active. Request SHA-256: `c8f236707a0e8eae5fb2f6e06f27a6c7bc0f14c814f51da0c0288546daede86e`.
- This is independent work in the two existing case chats. No labels, truths, probes, blind packet, ledger update, case acceptance, or time/throughput claim is present.

### CS-0003 d009 chronology reconciliation — 2026-11-21

- The I-005 request conflict was resolved in the v5 instruction, but ChatGPT then found d009's frozen January role cannot be supported with the Stage C v4 chronology. The plan places d009 at `2027-01-18T11:00+02:00` as `source_laundering + selective_evidence`; Stage C v4 places I-004's first derivatives in February and its only independent contrary observation I-090 in March. The January tranche requires visibility by decision time and zero duplicate/reprint/rewrite items, so the v5 Stage D stop is valid and created no package/content.
- Independent evidence extraction confirmed I-004's `2027-01-06T06:30Z` publication and `06:42Z` receipt, I-033/I-049/I-058/I-073 as dependent derivatives from Feb 5 through Mar 4, and I-090 as the independent 1,080 kt issuer observation published/received Mar 15. Audit: `../../data/rs_packs/AUDIT_CS-0003_STAGE_D_JAN_v5_STOP_d009.md`.
- Sent a Stage B-only d009 reconciliation request in the same `Case Plan Writing` chat; visible `5.6 / High`. It asks to use only evidence visible by d009's frozen time, move the C2 construction to a later eligible decision, or specify the minimum allocation changes. Request SHA-256: `332df3ec09dc07849b92678360d56f98a86e3a779cda1e34a2ed51ba4d5a16b8`.
- The CS-0002 addendum-v2 correction is running in parallel in the existing `Generate Case Plan` chat. Both cases remain at Stage B review gates; no Stage D/E output, labels, blind solve, acceptance, ledger change, or throughput result is present.

### CS-0002 v3 and CS-0003 d009 addendum review — 2026-11-21

- CS-0002 returned the exact Stage B d049 addendum v3. Its 16,013 local bytes hash to `e9b618b4afaacab193ef642d0e7123afd7bf272e6c92d497d11b7fcf4128a80b`. Independent review passes: H2 is correctly 13/25 = 52% by proposal type, the 12/25 direction subtotal is separately labeled, and the previously omitted May and proposal-type tables plus all other affected-row allocations reconcile. See `../../data/rs_packs/AUDIT_CS-0002_STAGE_B_D049_ADDENDUM_v3.md`.
- CS-0003 returned its bounded d009 plan addendum v1 in the existing chat. Full visible text was audited against the local plan and exact Stage C v4 lineage. Its UI-reported size/hash (22,682 bytes / `2898b00068b29c8f49d0ce4e3c72ff7c98f115c86e0d208dc1772eb22aa18b8`) could not be reproduced because the response file was not recovered locally. Semantic/arithmetic review passes; response-byte custody remains unverified. See `../../data/rs_packs/AUDIT_CS-0003_PLAN_ADDENDUM_D009_v1.md`.
- The corrected C2 timing is coherent: d009 uses the January-visible I-004 only for a wrong-entity binding failure; the derivative echo set and independent I-090 are available by d049, where source laundering and omission of I-090 can be separately constructed. Later Stage D/E must still prove d049 and d121's separate defects from actual authored evidence.
- No labels, truths, reasoning, source prose, probes, blind packet, validator outputs, or ledger entry were created by these reviews. CS-0002 Stage E and CS-0003 Stage D remain stopped pending founder disposition and separately versioned requests. Both workstreams continue in the two existing project chats; the user's reaffirmation permits parallel chats, but no extra chat was needed for these independent reviews. Active and wall-clock times remain not measured.

### CS-0003 addendum byte recovery — 2026-11-21

- Downloaded the addendum v1 from its existing ChatGPT response card into `responses/CS-0003_CASE_PLAN_D009_RECONCILIATION_ADDENDUM_v1.md`. The file is 22,682 bytes and its SHA-256 `2898b00068b29c8f49d0ce4e3c72ff7c98f115c86e0d208dc1772eb22aa18b8` reproduces the chat viewer's report.
- Updated the bounded Stage B audit to pass both semantic/arithmetic review and exact-byte custody. The earlier checkpoint remains a truthful record of the state before retrieval.
- No new authoring message, project chat, Stage D request, label, or case artifact was created during this check. Stage D remains gated on project-owner disposition and a separately versioned request.
