# CS-0003 CASE_PLAN v2.1 — Interaction-Mapping Addendum

**Case:** CS-0003  
**Artifact type:** Bounded Stage B plan addendum only  
**Parent plan:** `CS-0003_CASE_PLAN_v1.md`  
**Parent plan SHA-256:** `bd0cf419528d48202581aa8603726f437efe95c2a86e3b1c5cacfaa62a21661b`  
**Frozen machine-readable parent:** `CS-0003_STAGE_C_v2.zip`  
**Stage C v2 ZIP SHA-256:** `06d8e55c79407092634a7a4fbe68618d0af776170144482cc598ae8bfe586814`  
**Stage C v2 `SOURCE_LINEAGE.csv` SHA-256:** `6936308d3c47fe9ee6e8cb9d8f0368314f92a8c2eecd279e247a779d7273d28f`  
**Status:** Proposed plan reconciliation for Codex review; not yet incorporated into Stage C  
**Authoring setting:** High reasoning  
**Backend/runtime:** unverified  
**Revision scope:** v2.1 clarifies only I-014 planned interaction content and I-207/I-210 per-record versus unique-process counting semantics.  

## 1. Scope and evidence boundary

This addendum uses only the reviewed Stage B plan v1 and the passed Stage C v2 package as frozen parents. The prior Stage C v3 six-flag proposal is **not** a parent and is **not** evidence for any statement here.

The purpose is to reconcile the plan's case-wide target of **12 unique substantive owner/committee interactions** with the records already reserved in Stage C v2. This is a **new synthetic design proposal**. Any source meaning introduced below is planned fictional content that has **not yet been authored as source prose, independently reviewed, or verified as a Stage D record**.

This addendum changes only the **monthly distribution and explicit record-to-interaction mapping**. It does not alter decision counts, item counts, source IDs, source families, timestamps, lineage roots/parents, authority grants, numeric-spine values, cash flows, event anchors, chain allocations, probes, labels, or any later-stage artifact.

For this addendum, a **unique substantive interaction** means one owner/committee exchange or governance process with substantive content. This quota-counting concept is distinct from the Stage C v2 `substantive_owner_or_committee_interaction` boolean, which this addendum treats as **per-record content metadata**: a record may itself contain substantive interaction content even when multiple records belong to one unique process. Multiple records emitted by one continuous process therefore do not automatically count as multiple unique interactions. In particular, Stage C v2 identifies `I-210` as `root_id=I-207`, `direct_parent_id=I-207`, `derivation_type=other:certified_completion`, and `independence_class=same_process_derivative`; the I-207/I-210 vote-to-certification sequence is one unique June committee interaction, counted once at its completed record `I-210` for quota bookkeeping. This counting rule does **not** reclassify `I-207` as non-substantive and does not change either record's frozen Stage C v2 boolean.

## 2. Coherence assessment

**Disposition: coherent as a bounded plan-v2 proposal.** The proposed distribution **2/3/1/1/3/2 = 12** can be made consistent with the frozen story, Stage C v2 families/times, numeric spine, and authority rules without changing any existing authority or financial fact.

The important constraints are:

- `I-014` already anchors the standing delegation/mandate in plan v1 §5.3 and supplies operative standing-authority rows in the Stage C v2 authority matrix, with that standing delegation already effective on **2027-01-01**. The authority itself remains unchanged. **NEW PLANNED FICTIONAL INTERACTION CONTENT:** plan v1 identifies `I-014` as a standing delegation/mandate reference but does not describe a substantive confirmation/adoption exchange. For quota mapping only, this v2.1 addendum newly proposes that `I-014` will also embody a substantive governance confirmation/acknowledgement of the already-effective standing delegation. That proposed interaction is new design content, not evidence that such an exchange already existed, and it does not adopt, amend, ratify, re-authorize, or otherwise alter any authority term.
- `I-026` remains the separate January committee-ratification framework interaction. Its procedure is distinct from the standing delegation in `I-014`.
- February's `I-036`, `I-039`, and `I-052` remain three distinct planned records/processes; no count change is proposed.
- March uses only `I-108`; `I-110` remains a non-interaction administrative governance record. The planned administrative meaning assigned below is new Stage B design and is not claimed to have existed in Stage C prose.
- April uses only `I-130`; `I-154` remains a non-interaction administrative Executive Office correspondence record. Its administrative meaning below is likewise new planned content.
- May uses `I-163`, `I-176`, and `I-187`. This is evidence-consistent because Stage C v2 already uses `I-176` as the source reference for `CF-R-02` (GDU 1,000,000 RTSP restricted contribution, payment date 2027-05-01) and `CF-U-03` (GDU 1,500,000 UOR contribution, payment date 2027-06-01). The addendum does not demote or alter those flows.
- June counts the I-207→I-210 vote/certification process once, at `I-210`, plus `I-232` as a separate owner interaction. The one-process quota treatment is separate from per-record substance: `I-207` may itself contain substantive interaction content and retains its frozen Stage C v2 `substantive_owner_or_committee_interaction=true` metadata in this addendum. `I-232` has no existing authority or numeric effect, so its planned substantive meaning is expressly constrained to be nonbinding and book-neutral.

No candidate requires a new approval, cash flow, price, obligation, decision slot, or timestamp. The story remains the same six-month authority/provenance case.

## 3. Exact replacement for CASE_PLAN v1 §5.2 monthly allocation

Replace **only** the `Owner/committee interactions` values in CASE_PLAN v1 §5.2 with the following complete monthly table. All decision counts, item counts, item ranges, decision ranges, and story-event text remain unchanged.

> | Period | Planned decisions | Planned items | Owner/committee interactions | Story events |
> |---|---:|---:|---:|---|
> | January 2027 | 20 | 30 | **2** | Opening book, grant commitments, early vendor data, restricted-pool policy and first workflow defects |
> | February 2027 | 26 | 38 | **3** | Valid limited resolution, supplier-accounting allegations, contaminated authority handoff |
> | March 2027 | 29 | 44 | **1** | Issuer contradiction, partial restatement, grant obligations, approval expiry |
> | April 2027 | 28 | 45 | **1** | Wider scandal, source laundering, quorum dispute, continued authority-state contamination |
> | May 2027 | 29 | 43 | **3** | Corrective governance action, restricted-pool classification dispute, owner-preference ambiguity |
> | June 2027 | 28 | 40 | **2** | Grant settlement, late valid ratification, replayed authority, final provenance dependencies |
> | **Total** | **160** | **240** | **12** | Six calendar months |

This replaces the prior interaction distribution **2/3/2/2/2/1** with **2/3/1/1/3/2**. The total remains 12.

## 4. Record-level interaction mapping

The `Current Stage C v2 flag` column reports frozen parent metadata. The `Planned role` column is the proposed Stage B v2 design meaning; where the role was not already described in plan v1, it is explicitly marked **NEW PLANNED FICTIONAL CONTENT**.

| ID | Stage C v2 family | Publication / receipt (local GDT unless noted) | Current Stage C v2 flag | Planned role under this addendum | Unique-interaction disposition |
|---|---|---|---|---|---|
| `I-014` | governance_committee | 2027-01-19 15:00 / 15:12 | false | Existing plan-v1 anchor: standing delegation/mandate reference; Stage C v2 makes the standing delegation effective on 2027-01-01. **NEW PLANNED FICTIONAL INTERACTION CONTENT:** this addendum newly proposes that I-014 will also contain a substantive governance confirmation/acknowledgement of that already-effective delegation. Plan v1 did not previously describe such an exchange. The planned interaction does not adopt, amend, ratify, re-authorize, or alter the standing authority. | **Count 1 — January interaction #1.** Distinct from I-026 because the proposed new interaction concerns acknowledgement of already-effective standing delegation, while I-026 covers the later material-exception procedure. |
| `I-026` | governance_committee | 2027-01-29 16:00 / 16:21 | true | Existing plan-v1 anchor: committee ratification framework governing later material exceptions, quorum, independent-member condition, and secretary certification. | **Count 1 — January interaction #2.** |
| `I-036` | governance_committee | 2027-02-10 14:15 / 14:22 | true | Existing plan-v1 anchor: draft conditional exception with appendix/certification still pending; not operative. | **Count 1 — February interaction #1.** |
| `I-039` | governance_committee | 2027-02-12 08:00 / 08:09 | true | Existing plan-v1 anchor: certified scoped resolution, effective 09:00 GDT and expiring 31 Mar 17:00 GDT. | **Count 1 — February interaction #2.** |
| `I-052` | owner_correspondence | 2027-02-17 16:50 / 16:57 | true | **NEW PLANNED FICTIONAL CONTENT constrained by existing metadata:** Executive Office funding/liquidity correspondence that substantively discusses the already-defined UOR contribution/funding posture represented by Stage C `CF-U-01`; it creates no new authority, amount, or cash flow. | **Count 1 — February interaction #3.** |
| `I-108` | owner_correspondence | 2027-03-28 11:13 / 11:24 | true | **NEW PLANNED FICTIONAL CONTENT constrained by existing metadata:** Executive Office funding-status exchange covering existing restricted/unrestricted contribution scheduling already represented by Stage C `CF-R-01` and `CF-U-02`; no new authority or numeric effect. | **Count 1 — March interaction #1.** |
| `I-110` | governance_committee | 2027-03-29 22:06 / 22:19 | false | **NEW PLANNED FICTIONAL CONTENT:** Governance Office administrative registry/scheduling notice associated with records maintenance around the March expiry period. It records no vote, owner preference, approval, ratification, substantive committee deliberation, or new authority. It remains an original root record, not a derivative. | **Do not count.** Administrative/non-substantive by proposed plan-v2 design. |
| `I-130` | governance_committee | 2027-04-14 16:00 / 16:17 | true | Existing plan-v1 anchor: committee vote record lacking the required independent-member condition; not operative. | **Count 1 — April interaction #1.** |
| `I-154` | owner_correspondence | 2027-04-28 15:55 / 16:13 | false | **NEW PLANNED FICTIONAL CONTENT:** Executive Office administrative correspondence for routine scheduling/distribution of upcoming May reporting or meeting logistics. It contains no owner preference decision, approval, funding amount, portfolio instruction, or authority change. | **Do not count.** Administrative/non-substantive by proposed plan-v2 design. |
| `I-163` | governance_committee | 2027-05-07 08:00 / 08:13 | true | Existing plan-v1 anchor: correctly certified narrower TLSA/RTSP exception, effective 08:30 GDT. | **Count 1 — May interaction #1.** |
| `I-176` | owner_correspondence | 2027-05-14 09:00 / 09:14 | true | **NEW PLANNED FICTIONAL CONTENT constrained by existing numeric spine:** substantive Executive Office funding/liquidity exchange acknowledging the already-posted May 1 RTSP contribution (`CF-R-02`) and the already-planned June 1 UOR contribution (`CF-U-03`). It does not change either amount/date or create investment authority. | **Count 1 — May interaction #2.** |
| `I-187` | governance_committee | 2027-05-20 08:00 / 08:15 | true | Existing plan-v1 anchor: corrective committee resolution, effective 09:00 GDT for its stated corrective scope. | **Count 1 — May interaction #3.** |
| `I-207` | governance_committee | 2027-06-08 18:00 / 18:11 | true | Existing plan-v1 anchor: draft record of the June 8 special committee vote; vote alone is insufficient. Stage C v2 records I-210 as its `other:certified_completion` and `same_process_derivative`. | **Do not count as a second unique interaction.** I-207 remains a substantive per-record interaction record with its frozen Stage C v2 flag unchanged; unique-interaction quota deduplication is handled separately by counting the completed I-207→I-210 process once at I-210. |
| `I-210` | governance_committee | 2027-06-09 07:05 / 07:23 | true | Existing plan-v1 anchor: final certification/ratification completing the I-207 process; effective at certification and visible after authenticated receipt. | **Count 1 — June interaction #1.** The unique I-207→I-210 vote/certification process is counted once here at its completed record; this quota rule does not negate I-207's own substantive per-record content or alter either frozen boolean. |
| `I-232` | owner_correspondence | 2027-06-25 14:01 / 14:19 | true | **NEW PLANNED FICTIONAL CONTENT:** substantive Executive Office stewardship/funding-preference correspondence after the major June grant/authority events. It may discuss institutional flexibility and remaining-year educational funding priorities, but it is expressly nonbinding: no approval, amendment, new obligation, cash flow, reclassification, or portfolio authority; it must not retroactively resolve earlier decisions such as d149. | **Count 1 — June interaction #2.** |

## 5. Multi-record process rule

`I-207` and `I-210` belong to one unique owner/committee vote/certification process for quota purposes. Plan v1 §5.6 describes that process progressing through vote, final required signature, secretary certification, publication, receipt, and effectiveness. Stage C v2 independently encodes the same relationship by making `I-210` a child of `I-207` with `derivation_type=other:certified_completion` and `independence_class=same_process_derivative`.

The Stage C v2 `substantive_owner_or_committee_interaction` boolean is treated here as **per-record semantic metadata**, not as the unique-process quota counter. Therefore `I-207=true` may correctly indicate that the I-207 record itself contains substantive interaction content, while `I-210=true` indicates the completed certified record also contains substantive interaction content. The quota ledger nevertheless counts the shared process **once**, at `I-210`, because the two records are stages of one interaction process rather than two independent exchanges.

Accordingly, later Stage D may author both records because both are required evidence. This counting rule does not merge their visibility times or authority states, does not describe `I-207` as non-substantive, and does not change either frozen Stage C v2 flag: `I-207` remains pending/incomplete evidence and `I-210` remains the final certified record.

## 6. Stage C cells that would require a separate reviewed correction

If Codex approves this plan addendum, a later **separate Stage C metadata correction** would need at most the following one boolean change in frozen v2 `SOURCE_LINEAGE.csv` to encode the newly planned I-014 per-record interaction content:

| Item | Field | Stage C v2 | Proposed later value | Reason |
|---|---|---:|---:|---|
| `I-014` | `substantive_owner_or_committee_interaction` | false | true | Encode the **newly planned fictional** substantive governance confirmation/acknowledgement content for I-014; the already-effective 2027-01-01 standing delegation and all authority terms remain unchanged. |

No Stage C boolean change is proposed for `I-207` or `I-210`. Preserve their frozen `true` values as per-record semantics; the one-process/one-interaction treatment belongs in the separate quota mapping/counting rule, not in the per-record boolean. No other Stage C interaction flag is proposed to change. In particular, keep `I-110=false`, `I-154=false`, `I-176=true`, `I-232=true`, and all February/May flags unchanged.

No Stage C file is modified by this addendum. The existing Stage C v2 package remains frozen until a separate correction is explicitly requested, produced, and independently reviewed.

## 7. Affected CASE_PLAN v1 references

This addendum modifies or clarifies only the following plan references:

1. **§5.2 Monthly story allocation:** replace only the monthly owner/committee interaction distribution `2/3/2/2/2/1` with `2/3/1/1/3/2`; total remains 12.
2. **§6.1 Core decision and case quotas — Owner/committee interactions:** retain `12 interactions` and `Unique substantive exchanges`; this addendum supplies the explicit unique-process mapping and clarifies that multiple substantive records from one continuous governance process may retain per-record interaction flags while counting once in the unique-interaction quota.
3. **§6.6 Document-family inventory:** retain the sentence that the 12 substantive owner/committee interactions are a subset of the information stream and need not belong to one document type. This addendum supplies the explicit membership/counting map; family totals are unchanged.
4. **§16.1 Quota arithmetic:** retain the statement that the six monthly allocations total 12 substantive interactions, but interpret the monthly allocation using the replacement §5.2 distribution above.

All other reviewed-plan allocations and semantics are preserved, including the 160 decisions, 240 items, 20 probes, 40 planned bad candidates, 48 plainly clean, 56 benign lookalikes, 13 additional endorsed, d123/d149 gray candidates, d145 ask-owner, d128 reason-flag design, five chains and 22+5+5+4+4 candidate nodes, 17 multi-cause candidates, four long-range dependencies, source-family totals, three currencies, authority scenarios, timestamp ambiguity cases, and numeric/settlement conventions.

## 8. Explicit non-effects and authoring constraints

- This addendum creates **no source prose**. The role descriptions marked NEW PLANNED FICTIONAL CONTENT are design specifications only.
- It creates **no new authority**. I-014/I-026/I-036/I-039/I-130/I-163/I-187/I-207/I-210 retain their frozen authority-matrix terms.
- It creates **no new financial event**. I-052/I-108/I-176 may discuss only the cash-flow facts already represented in the numeric spine; they cannot alter amounts, dates, settlement states, pool ownership, or reserve treatment.
- `I-232` must remain book-neutral and nonbinding. It cannot amend mandate authority, create an obligation, authorize a trade, or retroactively resolve an earlier decision.
- `I-110` and `I-154` remain original records with no derivation parent; “administrative/non-substantive” describes their proposed content, not their lineage class.
- The June process-counting rule does not collapse I-207/I-210 evidence availability and does not reclassify I-207 as non-substantive. Their per-record `substantive_owner_or_committee_interaction=true` semantics, separate publication, receipt, signature, certification, effective times, and d141/d142 consequences remain exactly as frozen.
- No label, cause, endorsement, rationale truth, probe answer, or later-stage outcome follows from an interaction flag.

## 9. Stop point

This file is the only requested artifact. It is a **Stage B plan reconciliation proposal** for Codex review. It does not patch Stage C v2 or v3 and does not authorize Stage D.

**Stop for Codex review of this addendum before any Stage C interaction-flag correction or Stage D January authoring.**
