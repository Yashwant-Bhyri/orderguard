Exact archived member read directly from `/mnt/data/CS-0003_STAGE_C_v4.zip`.

**Byte size:** `4770`  
**SHA-256:** `4cf6afc13326d83bc58d49fe09e44b9e4457956f55fecfaa994e8da415d64390`  
**Final newline:** present (`\n`)  
**Line endings:** LF only

```markdown
# CS-0003 Stage C reconciliation note — v4

## Scope and parentage

This package is a **bounded Stage C metadata correction only**. It is parented directly to the locally verified `CS-0003_STAGE_C_v2.zip` (SHA-256 `06d8e55c79407092634a7a4fbe68618d0af776170144482cc598ae8bfe586814`) and uses the reviewed Stage B plan v1 (SHA-256 `bd0cf419528d48202581aa8603726f437efe95c2a86e3b1c5cacfaa62a21661b`) plus `CS-0003_CASE_PLAN_v2.1_INTERACTION_ADDENDUM.md` (SHA-256 `77025a296ad756eab758c870f9dce7c0c91e5ee48ce2f6b77df031591d4dded3`) as Stage B design inputs. The rejected Stage C v3 package is preserved but is not a parent or source for this release.

The package contains exactly `AUTHORITY_MATRIX.csv`, `SOURCE_LINEAGE.csv`, `NUMERIC_SPINE.csv`, this note, and `MANIFEST.json`. No Stage D or later artifact is included.

## Exact correction

Relative to frozen Stage C v2, exactly one CSV field changes:

- `SOURCE_LINEAGE.csv`, item `I-014`, field `substantive_owner_or_committee_interaction`: `false` → `true`.

This cell encodes only the **newly planned fictional substantive acknowledgement** specified by the reviewed v2.1 interaction-mapping addendum. It does not author source prose. It does not adopt, amend, ratify, re-authorize, or otherwise change the already-effective 2027-01-01 standing delegation or any authority term.

Every other `SOURCE_LINEAGE.csv` field remains byte-for-byte equivalent at the field level to v2. In particular, `I-110=false`, `I-154=false`, `I-176=true`, `I-207=true`, `I-210=true`, and `I-232=true` are preserved. All item IDs, source families, root/parent links, derivation types, publication/receipt timestamps, trust metadata, and lineage relationships remain unchanged.

`AUTHORITY_MATRIX.csv` is byte-identical to v2. `NUMERIC_SPINE.csv` is byte-identical to v2. Therefore the passed v2 `CF-R-02` weekend-posting correction and all v2 numerical values, amounts, dates, authority rows, cash flows, order-capacity calculations, and timestamp data are unchanged.

## Per-record metadata versus unique-interaction quota

`substantive_owner_or_committee_interaction` is treated as **per-record metadata**. After the I-014 change, Stage C v4 contains **13 records with the boolean set to true**.

The reviewed Stage B v2.1 interaction mapping separately defines **12 unique substantive owner/committee interactions/processes** with monthly distribution **January 2, February 3, March 1, April 1, May 3, June 2**. The 12 unique-process representatives are:

`I-014, I-026, I-036, I-039, I-052, I-108, I-130, I-163, I-176, I-187, I-210, I-232`.

`I-207` and `I-210` both remain `true` as substantive per-record records in the same June vote/certification process. The unique-interaction quota counts that process once, at the completed record `I-210`. The raw count of 13 true boolean cells must therefore **not** be reported as 13 unique interactions.

## Inherited v2 financial reconciliation

No numerical row changed in v4. The v2 package's independently reviewed financial correction is inherited unchanged: 47 authority rows, 240 lineage rows, 5,554 numeric-spine rows; the corrected May 3 RTSP cash/NAV treatment for `CF-R-02`; and the v2 numerical reconciliation results. This v4 build does not claim a new independent Codex replay of those financial calculations.

## Focused v4 package checks

The author-side focused check for this release verified:

1. frozen parent ZIP hash equals the specified v2 SHA-256;
2. frozen plan v1 and addendum v2.1 hashes equal the specified SHA-256 values;
3. the ZIP allowlist is exactly five members;
4. `AUTHORITY_MATRIX.csv` and `NUMERIC_SPINE.csv` are byte-identical to v2;
5. the only semantic CSV-field difference from v2 is `I-014.substantive_owner_or_committee_interaction false→true`;
6. `I-110=false`, `I-154=false`, `I-176=true`, `I-207=true`, `I-210=true`, and `I-232=true` are preserved;
7. the raw per-record true-flag count is 13 while the deduplicated unique-process mapping remains 12;
8. `SOURCE_LINEAGE.csv` remains 240 data rows, `AUTHORITY_MATRIX.csv` 47 data rows, and `NUMERIC_SPINE.csv` 5,554 data rows;
9. all member hashes/sizes match `MANIFEST.json`; and
10. ZIP CRC validation passes.

These are author-side integrity checks, not an independent Codex pass.

## Model/effort record

The execution view does not expose the literal composer chrome, so `visible_ui_model_label` is recorded as `not_verified_in_execution_view`. The active reasoning setting is **High**. Backend/runtime remains **unverified** for package provenance purposes.

## Stage stop

Stop at **Stage C** for independent Codex review. No source prose, decisions, labels, reasoning, questions, snapshots, probes, blind packet, case card, ledger update, or Stage D artifact has been created.
```

No artifact was modified or regenerated, and Stage D was not started.