---
id: T46
title: Deterministic owner explanations from structural evidence
depends: T03, T15, T31
worker: opencode-go/deepseek-v4.1-flash
variant: high
isolate: false
check: bash run.sh
timeout_min: 90
max_rounds: 3
---

# T46. Deterministic owner explanations

This task serves **BLUEPRINT.md F13 (Owner explanation)** and **COMBOS.md section 4's top-cause and evidence-pointer reporting**. Build a task-local, deterministic renderer from validated T03 signals and T31 reference cases; treat it as a prototype and measurement, with no production edits or allow/hold decisions.

**Isolation rule:** do not open work/T02*, work/T06, work/T16 or data/heldout*.

## Build

- Read the named plan documents and passed T03, T15 and T31 artifacts. Work only in `work/T46/`.
- Render each eligible hold/ask outcome from its structured cause, source pointer and exact evidence span. Do not call a language model or infer missing facts.
- If a cause, pointer or quote is missing or ambiguous, emit a fixed, noncommittal explanation that identifies the missing field; do not invent a source or claim.
- Escape quoted evidence as data so instruction-like source text cannot alter the renderer's behavior.
- Keep a machine-readable mapping from every rendered phrase to its input fields and source span.

## run.sh

Create `bash run.sh` as the single deterministic, CPU-only, offline entry point. It builds the task-local examples, renders explanations, verifies provenance and escaping, and prints the coverage and failure counts. It must not call a model, download data or edit production files.

## Pass bar

- Every rendered cause and pointer is supported by the corresponding structured T03/T31 record; every quoted span is an exact substring of its cited source.
- Tests cover all eligible T31 examples (or all examples if fewer than 100) and find zero invented causes, pointers or quotes.
- Missing or ambiguous fields always produce the fixed noncommittal form, and instruction-like quotes remain inert escaped data.
- Repeated `bash run.sh` executions reproduce the outputs byte-for-byte and print the example count, fallback count and validation failures.
