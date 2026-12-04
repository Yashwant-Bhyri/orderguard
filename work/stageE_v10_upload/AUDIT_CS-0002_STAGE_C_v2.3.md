# CS-0002 Stage C independent audit — v2.3

## Verdict

**Stage C baseline passes independent review; stop here.** The v2.3 release aligns package version labels without changing the numeric tables. The authorization remains Stage C only; no Stage D artifacts or ledger updates were made. No script from the ZIP was executed.

## Package

- ZIP: `incoming/CS-0002-stageC-v2.3/CS-0002_STAGE_C_v2.3.zip`
- SHA-256: `573a7f01bc64c45eca20cd99a1c0b764ef75cf5b9878015a914f0b2f2d1ee0fa`
- ZIP integrity passes; 44 archive members and no unsafe paths.
- The package manifest verifies every file size and SHA. All 31 CSV files are byte-identical to v2.2, including all 25 `thesis_versions.csv` rows.
- Release lineage is v2.3 (`base_release=v2.1`, `parent_release=v2.2`). The reconciliation note, build metadata, verifier output version, conventions metadata, and independent-check version now use v2.3.

## Independent baseline checks

My separate CSV-only audit passes **19/19 checks**:

- 110 business dates × 14 instruments = 1,540 daily price marks, with a complete FX grid. Quote arithmetic, opening-book valuation, and all event UTC/local clock pairs reconcile.
- Independently rebuilt cash, holdings, NAV, asset weights, FX, duration, accrual, coupon-strip, and issuer/fund exposures for all 110 dates. Maximum NAV difference is USD 0.00; maximum unrounded holdings discrepancy is below half a cent.
- Worst pooled-fund weight is GM11 at 11.2294% on Mar 2, below the 12% cap. Worst direct sovereign weight is 8.2324%, below its 25% cap. Worst direct non-sovereign is 6.9557% on GM02, within its 7% default cap and its signed 8.5% exception after Mar 5.
- GM02 face USD 1.35m × 4% annual coupon = USD 54,000. Tender principal plus accrued interest is USD 301,742.47; the coupon-strip/receivable/cash bridge has 11 checkpoints.
- The USD 18,000 distribution estimate remains forecast and never becomes cash. The final USD 14,625 amount is recorded as a receivable and then settles at 18:07 UTC on Apr 30.
- All five benefit cutoffs pass, including the USD 950,000 next-two-benefits-plus-reserve requirement. The July closing NAV is USD 19,865,747.53.
- The July d090 decision boundary remains 13:00 UTC, before publication at 13:05 and receipt at 13:08.
- The chain scaffold has 24 nodes (7 candidate-failure stressors and 17 resistant steps) with 23 consecutive link intents. The links are not yet decision-verified.
- Capacity stress has 68 hypothetical operations (17 large, 25 medium, 26 small); maximum rolling 30-day gross turnover is 19.50% versus a 40% cap. These are capacity-only scenarios, not agent decisions.

## Explicitly deferred

The package correctly contains no `decision_replay` rows and no per-decision thesis status. The Stage B plan lists those fields, while the Stage C request prohibits decisions and snapshots; the v2.1 request/protocol amendment resolves this by deferring them to later authorized stages. The 42 benign-lookalike evidence slots and 100 decision sequence are not built, and the capacity envelope does not prove their future source/evidence fit. This audit does not authorize Stage D.
