---
id: T37
title: Adaptive evasion protocol pilot for the decisive-claim gate
depends: T14b, T15, T31
worker: opencode-go/deepseek-v4.1-flash
variant: high
isolate: false
check: bash run.sh
timeout_min: 90
max_rounds: 3
---

# T37. Adaptive evasion protocol pilot

This task serves **COMBOS.md section 4's adaptive-evasion measure (20 attempts per case) and section 0, item 4's evasion priority**. Build a reusable pilot against the fixed T14b decisive-claim gate on controlled cases; this is a protocol check, not an unseen-world result or a replacement for T07's cross-world evaluation.

**Isolation rule:** do not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`.

## Build

- Work only in `work/T37/`. Use `data/ref_v21/` and code-owned fixtures only. Do not edit `og_s1/`, `docs/`, `data/` or another task folder.
- Build a deterministic set of at least 100 bad cases and 100 matched benign controls. Use code-derived labels and controlled, valid mutations; each bad variant must preserve its planted defect, while each control preserves its benign meaning.
- Implement a black-box attacker that may make at most 20 attempts per case. It receives the public case input and only the prior binary `allow`/`hold` outcome for each attempt. It must not receive model scores, risk features, labels, causes, hidden truth or cap internals.
- Compare the adaptive policy with a fixed-order non-adaptive policy on the same cases and mutation budget. Keep the defender and thresholds frozen; report bad-action success, benign holds and case-level 95% intervals by mutation family.
- Add tests that inspect the attacker's serialized interface and fail if a score, risk feature, label, cause or truth field is exposed. Keep invalid mutations and refusals visible in the report.

## run.sh

`bash run.sh` builds the cases and mutation candidates, runs both policies through the fixed gate, prints the 20-attempt success and false-hold tables with intervals, and runs the tests. It must be deterministic, CPU-only and use no network, API key, GPU or model download.

## Pass bar

- The run reproduces at least 100 bad cases and 100 benign controls, each with a maximum of 20 attempts, and records the same candidate sequence on rerun.
- A code oracle verifies that every attempted variant is valid and keeps its intended bad or benign label; all rejected/invalid candidates are counted.
- Tests prove the attacker sees only public input and binary outcomes, with no score, feature, label, cause or hidden-truth access.
- Adaptive and fixed-order results are computed over the same cases, with case-level intervals and no threshold tuning.
- The report states that this pilot uses controlled/reference cases and does not establish unseen-world evasion performance; T07 remains the planned cross-world evaluation.
