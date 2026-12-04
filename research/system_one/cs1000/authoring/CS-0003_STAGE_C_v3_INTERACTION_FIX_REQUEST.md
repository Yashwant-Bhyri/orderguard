# CS-0003 Stage C v3 — monthly interaction allocation correction

Continue in the existing `Case Plan Writing` chat in project `TEST`. Use the passed Stage C v2 source-of-truth ZIP (SHA-256 `06d8e55c79407092634a7a4fbe68618d0af776170144482cc598ae8bfe586814`), its audit, and the reviewed Stage B plan v1 already attached. Preserve every prior prompt, response, and archive unchanged. This is a bounded Stage C metadata correction only; no Stage D source prose or decisions may be drafted in this turn.

Before proceeding, report the currently visible composer model label and reasoning setting. Keep backend/runtime `unverified` unless visible.

## Exact plan conflict

Reviewed plan v1 §5.2 allocates 12 substantive owner/committee interactions by month: January 2, February 3, March 2, April 2, May 2, and June 1. Stage C v2 flags currently total 12 but distribute them as Jan 1 (I-026), Feb 3 (I-036, I-039, I-052), Mar 1 (I-108), Apr 1 (I-130), May 3 (I-163, I-176, I-187), Jun 3 (I-207, I-210, I-232). The current Stage D January batch must not start until the plan-month allocation and Stage C source-lineage metadata agree.

## Proposed minimal flag-only reconciliation

Use this proposed set only if the planned records can honestly represent distinct substantive interactions under the plan's definition. Set these six `substantive_owner_or_committee_interaction` values in `SOURCE_LINEAGE.csv`:

- `true`: I-014, I-110, I-154.
- `false`: I-176, I-207, I-232.

Keep all other lineage flags unchanged. This yields Jan: I-014/I-026 (2); Feb: I-036/I-039/I-052 (3); Mar: I-108/I-110 (2); Apr: I-130/I-154 (2); May: I-163/I-187 (2); Jun: I-210 (1). I-207 and I-210 are two records in the same June committee vote/certification process and count as one unique interaction, with I-210 retaining the flag. The exact plan's other named governance anchors remain unchanged.

Do not infer substance from source family alone. In particular, confirm the January I-014 standing delegation/mandate record and I-026 ratification framework are two distinct committee interactions, I-110 and I-154 can be authored as the planned March/April interactions without inventing a conflicting event, and the three removed items do not each constitute an independent substantive exchange. If any part of this mapping is not supported by the reviewed plan and Stage C metadata, stop and report the exact unresolved IDs; do not manufacture flags or start Stage D.

## If supportable, package v3

Create a Stage C v3 ZIP with exactly the existing five members. Only `SOURCE_LINEAGE.csv`'s six named boolean cells, `RECONCILIATION_NOTE.md`'s version/scope note, and `MANIFEST.json` hashes/sizes may change; `AUTHORITY_MATRIX.csv` and `NUMERIC_SPINE.csv` must remain byte-identical to Stage C v2. The ZIP must preserve 47 authority rows, 240 lineage rows, 5,554 numeric rows, all IDs/times/lineage relationships/authority terms/numeric values, and the passed v2 correction. Validate the six changed cells, all monthly counts, total 12, exact member set, hashes, and ZIP CRC. Report the new ZIP SHA-256 and exact changed rows. Do not call this an independent Codex pass; stop at Stage C for Codex audit before any Stage D request.
