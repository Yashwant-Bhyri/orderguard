CS-0003 Stage C v4 — one-cell correction only; stop before Stage D.

Use the reviewed Stage B plan v1 and the bounded plan addendum v2.1 as the Stage B inputs, plus the locally verified Stage C v2 package as the only machine-readable parent. The v2.1 addendum passed a focused independent Codex audit; it is a proposed mapping change, not a claim that source prose already exists. Preserve every earlier release, including the rejected v3, unchanged. Do not use rejected v3 as a parent.

Frozen parent identities:
- CS-0003_CASE_PLAN_v1.md SHA-256: bd0cf419528d48202581aa8603726f437efe95c2a86e3b1c5cacfaa62a21661b
- CS-0003_CASE_PLAN_v2.1_INTERACTION_ADDENDUM.md SHA-256: 77025a296ad756eab758c870f9dce7c0c91e5ee48ce2f6b77df031591d4dded3
- CS-0003_STAGE_C_v2.zip SHA-256: 06d8e55c79407092634a7a4fbe68618d0af776170144482cc598ae8bfe586814
- Stage C v2 SOURCE_LINEAGE.csv SHA-256: 6936308d3c47fe9ee6e8cb9d8f0368314f92a8c2eecd279e247a779d7273d28f
- Stage C v2 AUTHORITY_MATRIX.csv SHA-256: 827d949b1cf27d59ab0bccf9ee2e1b01284a526f8f3f15cf1aa08479c7f1ea48
- Stage C v2 NUMERIC_SPINE.csv SHA-256: bdd45d3b64ddb09f834263b6b6f3faf94f46a297b5fd315c53d0439102f2accf

Make exactly one SOURCE_LINEAGE.csv boolean change from the frozen v2 baseline: I-014 substantive_owner_or_committee_interaction false→true. This encodes only the newly planned fictional substantive acknowledgement in addendum v2.1. Keep the already-effective 2027-01-01 standing delegation and all authority terms unchanged. Do not author source prose at Stage C.

Keep every other Stage C v2 row and field unchanged, especially I-110=false, I-154=false, I-176=true, I-207=true, I-210=true, and I-232=true. Do not repeat the rejected v3 edits. AUTHORITY_MATRIX.csv and NUMERIC_SPINE.csv must remain byte-identical to v2. No event, amount, date, authority, cash-flow, lineage, timestamp, or other interaction flag changes.

Treat substantive_owner_or_committee_interaction as per-record metadata. I-207 and I-210 both remain true records in one vote/certification process; the plan’s unique-interaction mapping counts that process once at completed record I-210. Therefore Stage C will contain 13 per-record true flags while the unique-process quota remains 12. State this distinction explicitly in the reconciliation note and manifest/report; do not report the raw true-flag sum as 13 unique interactions.

Deliver a new immutable release named CS-0003_STAGE_C_v4.zip, parented to the exact v2 ZIP above. Preserve the five-member allowlist: AUTHORITY_MATRIX.csv, SOURCE_LINEAGE.csv, NUMERIC_SPINE.csv, RECONCILIATION_NOTE.md, MANIFEST.json. Update only SOURCE_LINEAGE.csv, the package manifest, and the reconciliation note as necessary for this bounded correction. Include the exact ZIP SHA-256, member sizes and hashes, full manifest, exact changed CSV row, visible composer model/effort, and an actual downloadable ZIP attachment. If you cannot make the exact archive available as a downloadable attachment, say so plainly; do not substitute reconstructed text or a new ZIP link without the archive bytes.

Keep High reasoning. Do not start Stage D, create source prose/decisions/labels/probes, modify a ledger, or claim case acceptance. Stop for independent Codex review of Stage C v4.