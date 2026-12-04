---
id: T34
title: Real SEC XBRL binding-error pairs for entity, period and concept
depends: T15, T17, T31
worker: opencode-go/deepseek-v4.1-flash
variant: high
isolate: false
check: bash run.sh
timeout_min: 90
max_rounds: 3
---

# T34. SEC XBRL binding-error pairs

This task serves **COMBOS.md section 4's SEC XBRL hard negatives** and **BLUEPRINT.md section 7.2's entity, period and accounting-concept binding operators**. Use the training-class SEC XBRL cases from T17 to make real-value counterfactual pairs that can later supplement T19's synthetic pairs.

**Isolation rule:** do not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`.

## Build

- Read only T17's `sec_xbrl` training-class data and T15's Case format. Do not read evaluation-only sources or T17 held-out material.
- Build supported/unsupported pairs for three binding changes: wrong entity, wrong reporting period, and wrong accounting concept. Each pair changes one binding dimension while preserving the numeric value where the source permits it; derive labels from the SEC XBRL entity, period and concept fields, not a model.
- Include valid hard negatives for correct period/entity/concept bindings, accurate rounding and unit conversion.
- Keep exact filing quote anchors when available. Omit and count any candidate whose quote or structured context cannot be verified; do not invent filing text or backfill with synthetic cases.
- Split by issuer CIK so the same issuer cannot appear on both sides of the pair-dataset audit split. Record accession, CIK, concept, period and provenance for every pair.

## run.sh

`bash run.sh` rebuilds the pair set from cached T17 SEC cases, validates the one-factor changes and quote anchors, prints counts by binding type and split, audits licence/source reachability, and runs the tests. It must not download data or call a model.

## Pass bar

- At least 50 verified pairs for each of the three binding types, plus at least 50 valid hard negatives; report any source-driven shortfall without substituting synthetic rows.
- Every pair's label is reproducible from the structured SEC fields, and tests re-derive at least 100 pairs or all pairs if fewer than 100 exist.
- Every retained quote is an exact substring of its cited filing; the audit reports rejected candidates separately.
- No issuer CIK crosses the audit split, and no evaluation-only or held-out source is reachable from the builder.
- `bash run.sh` reproduces the counts, validation checks and report table without network access.
