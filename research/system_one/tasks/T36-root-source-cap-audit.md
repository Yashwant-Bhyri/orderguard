---
id: T36
title: Independent stress audit of the single-root-source cap
depends: T14b, T31
worker: opencode-go/deepseek-v4.1-flash
variant: high
isolate: false
check: bash run.sh
timeout_min: 90
max_rounds: 3
---

# T36. Independent root-source cap audit

This task serves **COMBOS.md section 0, item 4 (structural defense against evasion), and section 3, S0's single-root-source cap**, with supporting coverage for **BLUEPRINT.md F7, the swarm monitor**. Independently stress the existing cap's root identity and causal graph behavior; do not change the production implementation or its thresholds.

**Isolation rule:** do not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`.

## Build

- Work only in `work/T36/`. Read the T14b and T31 reports and the production taint/proof code as needed. Do not edit `og_s1/`, `docs/`, `data/` or another task folder.
- Write an independent oracle that computes the distinct evidence roots reaching an action in its causal view, then applies the current configured root-cap rule. Do not import the production root traversal or cap helper into the oracle.
- Generate at least 10,000 deterministic, valid acyclic evidence graphs. Include shared roots through multiple notes and claims, multiple paths to one root, distinct roots, disconnected nodes, reordered node/edge declarations, and future-only sources.
- Compare the oracle with the production output. Report every mismatch with the smallest reproducible graph; do not tune thresholds or suppress cases.
- Add metamorphic checks: duplicating a path to an existing root must not increase the distinct-root count; adding an independent root must not decrease it; reordering declarations must preserve the root set; future-only evidence must not affect an earlier action.

## run.sh

`bash run.sh` builds the seeded graph corpus, runs the independent oracle comparison and metamorphic checks, prints counts and mismatches, writes the report, and checks that no task file exceeds 5 MB. It must be CPU-only and use no network, API key, GPU or model download.

## Pass bar

- The run reproduces the same graph corpus, oracle results and report from a fixed seed.
- At least 10,000 valid graphs are checked; all four metamorphic properties are asserted by tests.
- The independent root sets and cap outputs match production on every generated graph, or the report provides a minimal reproducible counterexample for each mismatch and marks the audit as not passed.
- The report distinguishes implementation agreement from evidence about unseen worlds and makes no stack-selection or threshold-change decision.
