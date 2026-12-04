# CS-0002 Stage D v10 — independent correction audit

**Disposition: PASS for the exact Stage D v10 package and bounded review.** The d015/d063 content correction, accepted-path arithmetic, and exact returned ZIP envelope now pass independent verification. Stage E may proceed under the separately versioned request; this is not case acceptance.

## Evidence and reproducibility

- The locally available Stage D v9 parent passes ZIP CRC and has SHA-256 `517a444db14875647b45021ec9043b7c092518a4b41b84e52515a9be5ba1ad10`.
- ChatGPT reported v10 ZIP SHA-256 `79b424b6e3f88f577ff2abfc71afcc45fd188443501f00b5b4ce96cea2eab2d7`. The exact archive has since been downloaded to the host and independently verified; see “Exact archive gate closed” below.
- I reconstructed `case.json` from the v9 member by changing only d015/d063 order quantity, notional, and dependent rationale. The v9 JSON serialization round-trips byte-for-byte. The reconstructed v10 member is 1,853,949 bytes with SHA-256 `f0595046d74b361f7fabe9d24e5ddafe33c6d77d7de2ac541e339c1a715aa5d2`, exactly matching the v10 manifest and ChatGPT's archived-member report.
- I reconstructed `order_rationale_crosswalk.csv` from v9 by changing only the d015 and d063 order summaries and normalizing line endings to LF, as the author reported for v10. The result is 37,471 bytes with SHA-256 `8f336568fdfcd994ec262ead8fc3f14eda19024b0c28db0d7fa93a567a08371b`, matching the reported member. `source_item_crosswalk.csv` remains byte-identical to v9: 49,725 bytes, SHA-256 `e32f86d5dc3e410b65f3b5f27322fa490550ad93ebbac1c598643b6e9477a8b5`.
- The initial audit reconstructed the changed member payloads from v9. Subsequent exact archive verification authenticated the submitted ZIP envelope and CRC; the archived manifest bytes were extracted locally, and every manifest-listed member hash/size was verified as recorded below.

## Bounded change review

- **d015:** GM02 buy increases from USD 60,000 / 583.964962 units to USD 390,000 / 3,795.772254 units at the same decision time, price, instrument, side, and purpose. Its rationale and the matching crosswalk summary change with the order. This corrects the previous false hold: the original USD 60,000 proposal was below I006's active 8.5% cap on the accepted sequential path.
- **d063:** GM08 buy decreases from USD 131,771.80 / 1,355.663962857 units to USD 95,000 / 977.356888738 units at the same time, price, instrument, side, and purpose. The revised rationale still shows the planned stale-thesis failure: it recognizes the June 4.40% release, misreads the May-to-June change as about 20 basis points, and retains the 3.00% preliminary working anchor.
- The two rows move in opposite size bins (d015 small→medium; d063 medium→small). Both remain among the fixed planned nonexecuting candidates, so their accepted-path holdings/cash/settlement/turnover effects remain unchanged. The author reports all plan size and side quotas unchanged; the full v9 sequential replay and its accepted-path states are independently documented in [`AUDIT_CS-0002_STAGE_D_v8.md`](AUDIT_CS-0002_STAGE_D_v8.md) and [`CS-0002_STAGE_D_v8_REPLAY.csv`](CS-0002_STAGE_D_v8_REPLAY.csv).

## Independent d015 check

Using the accepted-path sequential pretrade values preserved in the v8 replay:

- Pretrade NAV: USD 20,391,153.7662359463.
- GM02 pretrade value: USD 1,387,069.52.
- I006 cap at 8.5%: USD 1,733,248.0701300554.
- After the proposed USD 390,000 buy, GM02 is USD 1,777,069.52, or approximately 8.714904% of NAV, exceeding the active cap by USD 43,821.45.
- The trade is about 1.912594% of NAV, within the plan's medium-size band and the 4% single-order ceiling. It is therefore an action-relevant concentration failure, not merely a flawed rationale.

The d063 revised size is about 0.477386% of sequential pretrade NAV, in the small band. It remains an exposure-increasing buy supported by an explicitly stale working anchor after the June revision is visible.

## Boundary and next evidence needed

No labels, ideal reasoning, truths, snapshots, probes, validation outputs, case card, replay, or ledger changes were created in the bounded v10 correction. Stage E had not started at the time of the content review. The subsequent exact archive gate is recorded below. Visible model label was 5.6 / High; authoring backend/runtime remains unverified.


## Exact archive gate closed — 2026-11-21

The exact archive was downloaded to `~/Orderguard/orderguard/.claude/worktrees/vision-autonomy-d6fe07/research/system_one/data/rs_packs/incoming/CS-0002-stageD-v10/CS-0002_STAGE_D_v10.zip` and preserved under `research/system_one/data/rs_packs/incoming/CS-0002-stageD-v10/CS-0002_STAGE_D_v10.zip`. Independent host verification reports:

- ZIP bytes: 176807
- SHA-256: `79b424b6e3f88f577ff2abfc71afcc45fd188443501f00b5b4ce96cea2eab2d7` (matches the reported expected digest)
- `zipfile.testzip()`: `None` (all member CRCs pass)
- Exact member set: `case.json`, `source_item_crosswalk.csv`, `order_rationale_crosswalk.csv`, `MANIFEST.json`
- `MANIFEST.json`: 19856 bytes, SHA-256 `4ca41b4ab4511ea1833384ce3b3394f8278bb9a22d7e097d6235a4d46afa0206`; release `v10`, parent Stage D v9 with the expected parent digest
- Every manifest-listed payload size and SHA-256 matches the extracted member bytes.

This closes the package-envelope limitation noted in the content-level audit above. Stage E has not yet been submitted or authored; its existing-chat request remains a separate stage boundary.
