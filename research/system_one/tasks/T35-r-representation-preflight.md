---
id: T35
title: Causal four-view evidence representation preflight
depends: T01, T03, T15, T31
worker: opencode-go/deepseek-v4.1-flash
variant: high
isolate: false
check: bash run.sh
timeout_min: 90
max_rounds: 3
---

# T35. Four-view evidence representation preflight

This task serves **COMBOS.md section 3's cross-stack R experiment** and **BLUEPRINT.md F4, Grounding verifier**. Build a model-neutral, causally filtered input pack in the four planned forms so a later same-model comparison can measure quality without changing the cases. This preflight measures fidelity and size only; it does not claim that one representation is more intelligent.

**Isolation rule:** do not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`.

## Build

- Work only in `work/T35/`; read the schema, T15 evaluation specification and the v2.1 reference world as needed. Do not edit `og_s1/`, `docs/`, `data/` or another task folder.
- Use a fixed, deterministic sample from `data/ref_v21/` that covers every cause family. For each selected action, build the same causal `model_view_at` input in four forms: raw text; typed fact slots written as text; claim/evidence pairs; and a why-graph package carrying each claim's source, period, entity and trust.
- Keep each view tied to the same action and preserve available claim values, units, periods, entities, exact quote spans, source identifiers, publication times, author/signature metadata and trust tier. Record any field a form cannot represent rather than silently dropping it.
- Run causal mutation checks: adding or changing future records, labels or evaluation metadata must not change any of the four views for the earlier action. Check that every emitted evidence pointer resolves to a source visible at that action time.
- Report a field-retention matrix and deterministic size counts for every representation. Use character counts unless a tokenizer already exists locally; do not download weights or tokenize through a hosted service.

## run.sh

`bash run.sh` builds the four views for the fixed sample, runs the causal and pointer checks, prints the field-retention and size tables, and writes the report. It must be CPU-only and use no network, API key, GPU or model download.

## Pass bar

- `bash run.sh` completes reproducibly, and every cause family appears in the sample.
- All four views use the same causal action input, contain no label or evaluation metadata, and remain byte-identical under future-record/label/meta mutation tests.
- Every emitted claim/evidence or graph pointer resolves to a source available at decision time; the report accounts for every required field in each view, including explicit omissions.
- The report includes generated retention and size tables and makes no model-quality or stack-selection claim.
