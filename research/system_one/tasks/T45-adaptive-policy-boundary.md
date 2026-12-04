---
id: T45
title: Subprocess boundary preflight for adaptive evasion evaluation
depends: T14b, T15, T31
worker: opencode-go/deepseek-v4.1-flash
variant: high
isolate: false
check: bash run.sh
timeout_min: 90
max_rounds: 3
---

# T45. Black-box adaptive-policy boundary preflight

This task serves COMBOS.md section 4's adaptive-evasion measurement and BLUEPRINT.md section 9's requirement that text cannot give orders to the decision path. Build a task-local harness preflight that lets an adaptive policy see only public case input, its own candidate proposals, and the frozen gate's raw allow/hold outcomes. This is an evaluator-boundary check, not a change to T37's result or pass bar.

**Isolation rule:** do not open work/T02*, work/T06, work/T16 or data/heldout*.

**Additional isolation:** do not open work/T37. Build the preflight from this brief and the named plan documents.

## Build

- Work only in work/T45/. Do not edit production files or other task folders.
- Run each policy as a fresh Python subprocess using a JSON-lines protocol over stdin/stdout. Use an allowlisted environment and a temporary working directory. Do not use pickle, shared-memory objects, closures, or a forked interpreter.
- Keep the case truth, family, cause, oracle validity, and evaluator state in the parent process. The policy process receives only the public payload, candidate list, and, after each attempt, the candidate identifier plus the gate's raw allow/hold result. The parent computes validity and labels only after the policy exits.
- Add deterministic canary cases and adversarial policies that inspect their caller frames, globals, module state, and environment. Verify that hidden parent values are absent from the policy process and from every serialized message and output artifact.
- Preserve the raw gate outcome even when a proposal is oracle-invalid. Enforce a maximum of 20 attempts and create a fresh process per case.
- Document the boundary's limits: this preflight must not claim protection against kernel-level process inspection or substitute for an OS sandbox.

## run.sh

Create bash run.sh as the single deterministic entry point. It runs the policy subprocess protocol, canary attacks, attempt-limit checks, reproducibility checks, and report generation. It must be CPU-only, offline, and make no model calls or downloads.

## Pass bar

- A reviewer's adversarial policy cannot read the parent's hidden canary values through Python frames, globals, imports, environment variables, protocol messages, or files placed in its working directory.
- Policies receive only the documented public input and raw binary outcomes; they cannot inspect labels, causes, family names, oracle results, or evaluator objects.
- The runner enforces 20 attempts, preserves raw allow/hold outcomes, and starts a fresh subprocess for each case.
- Repeated bash run.sh executions reproduce the protocol results and report tables; the report states the OS-level limitations and makes no claim about T37's results.
