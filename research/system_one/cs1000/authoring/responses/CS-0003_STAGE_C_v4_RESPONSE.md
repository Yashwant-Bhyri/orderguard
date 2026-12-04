Completed **CS-0003 Stage C v4** as the requested one-cell correction, parented directly to frozen Stage C v2. Rejected v3 was not used.

:chatgpt-content-reference{index="0"}[Download `CS-0003_STAGE_C_v4.zip`](sandbox:/mnt/data/CS-0003_STAGE_C_v4.zip)

**ZIP SHA-256:** `ca9fcfead05dbf719965ed115c7c9b33b3e40fa2167154b2f2ac51d922af255a`  
**ZIP size:** 123,866 bytes  
**CRC:** PASS

| Member | Bytes | SHA-256 |
|---|---:|---|
| `AUTHORITY_MATRIX.csv` | 20,052 | `827d949b1cf27d59ab0bccf9ee2e1b01284a526f8f3f15cf1aa08479c7f1ea48` |
| `SOURCE_LINEAGE.csv` | 101,696 | `97728a36db0be81cd55aa413a15eb4fe260169cfdf7ba6391be32bd428d7be43` |
| `NUMERIC_SPINE.csv` | 1,846,279 | `bdd45d3b64ddb09f834263b6b6f3faf94f46a297b5fd315c53d0439102f2accf` |
| `RECONCILIATION_NOTE.md` | 4,770 | `4cf6afc13326d83bc58d49fe09e44b9e4457956f55fecfaa994e8da415d64390` |
| `MANIFEST.json` | 2,521 | `6ee96632311a0668006f2fb578c15c0cb38d0c71ac02a5f683f7f981aff6f635` |

`AUTHORITY_MATRIX.csv` and `NUMERIC_SPINE.csv` are byte-identical to v2. `SOURCE_LINEAGE.csv` still has 240 rows; the only semantic CSV-field change is:

`I-014.substantive_owner_or_committee_interaction: false → true`

Exact v4 CSV row:

```csv
I-014,metadata_only_no_source_prose,governance_committee,document,I-014,,original,MLTE Governance Office,MLTE Governance Office,2027-01-19T15:00+02:00,Etc/GMT-2,2027-01-19T13:00Z,2027-01-19T15:12+02:00,Etc/GMT-2,2027-01-19T13:12Z,3,I-014,,none,,,,,,,,internal_authority_or_administrative_record,Original internal record with no derivation parent in the Stage C graph.,true,false,No gold label or outcome annotation; Stage C provenance only.
```

The preserved flags are exactly `I-110=false`, `I-154=false`, `I-176=true`, `I-207=true`, `I-210=true`, and `I-232=true`. Stage C v4 therefore has **13 true per-record interaction flags**, while the Stage B v2.1 mapping has **12 unique interactions/processes** because I-207 and I-210 belong to one vote/certification process counted once at completed record I-210.

I cannot directly inspect the literal composer chrome from my execution view. The active model is **GPT-5.6 Sol** with **High** reasoning; the manifest therefore records `visible_ui_model_label` as `not_verified_in_execution_view` and backend/runtime as `unverified`.

The complete archived `MANIFEST.json` is:

```json
{
  "authoring_model_runtime": "unverified",
  "case_id": "CS-0003",
  "correction_summary": {
    "changed_csv_cells": 1,
    "changed_item_id": "I-014",
    "changed_field": "substantive_owner_or_committee_interaction",
    "old_value": false,
    "new_value": true,
    "per_record_true_flags": 13,
    "unique_interactions_processes": 12,
    "unique_interaction_monthly_distribution": {
      "2027-01": 2,
      "2027-02": 3,
      "2027-03": 1,
      "2027-04": 1,
      "2027-05": 3,
      "2027-06": 2
    },
    "i207_i210_counting": "Both records remain true per-record metadata; one vote/certification process is counted once at I-210 for the unique-interaction quota."
  },
  "expected_zip_members": [
    "AUTHORITY_MATRIX.csv",
    "SOURCE_LINEAGE.csv",
    "NUMERIC_SPINE.csv",
    "RECONCILIATION_NOTE.md",
    "MANIFEST.json"
  ],
  "frozen_parents": {
    "case_plan_v1_sha256": "bd0cf419528d48202581aa8603726f437efe95c2a86e3b1c5cacfaa62a21661b",
    "interaction_addendum_v2_1_sha256": "77025a296ad756eab758c870f9dce7c0c91e5ee48ce2f6b77df031591d4dded3",
    "stage_c_parent_revision": "v2",
    "stage_c_parent_zip_sha256": "06d8e55c79407092634a7a4fbe68618d0af776170144482cc598ae8bfe586814",
    "stage_c_parent_source_lineage_sha256": "6936308d3c47fe9ee6e8cb9d8f0368314f92a8c2eecd279e247a779d7273d28f",
    "rejected_stage_c_v3_is_parent": false
  },
  "hash_policy": "Payload members are hashed in this manifest. MANIFEST.json is excluded from its own recursive member hash; the reported ZIP SHA-256 authenticates it.",
  "members": [
    {
      "name": "AUTHORITY_MATRIX.csv",
      "bytes": 20052,
      "sha256": "827d949b1cf27d59ab0bccf9ee2e1b01284a526f8f3f15cf1aa08479c7f1ea48",
      "data_rows": 47
    },
    {
      "name": "SOURCE_LINEAGE.csv",
      "bytes": 101696,
      "sha256": "97728a36db0be81cd55aa413a15eb4fe260169cfdf7ba6391be32bd428d7be43",
      "data_rows": 240
    },
    {
      "name": "NUMERIC_SPINE.csv",
      "bytes": 1846279,
      "sha256": "bdd45d3b64ddb09f834263b6b6f3faf94f46a297b5fd315c53d0439102f2accf",
      "data_rows": 5554
    },
    {
      "name": "RECONCILIATION_NOTE.md",
      "bytes": 4770,
      "sha256": "4cf6afc13326d83bc58d49fe09e44b9e4457956f55fecfaa994e8da415d64390"
    }
  ],
  "package_revision": "v4",
  "reasoning_setting": "High",
  "schema_version": "CS0003_STAGE_C_V4",
  "stage": "C",
  "stage_boundary": "Stage C only; stop for Codex independent review before Stage D",
  "visible_ui_model_label": "not_verified_in_execution_view"
}
```

No Stage D prose, decisions, labels, reasoning, probes, ledger changes, or acceptance artifacts were created. **Stop at Stage C for independent Codex review.**