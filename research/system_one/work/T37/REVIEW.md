VERDICT: REVISE

## Re-run

Ran `bash run.sh` from `work/T37/`. It completed both panels and all tests. The full panel printed 128 bad and 128 benign cases, valid bad-action success of 88/128 (68.8%) for both policies, and adaptive/fixed benign false holds of 0/128. The conservative panel printed 86/128 (67.2%) valid bad-action success for both policies, with the same 0/128 adaptive/fixed benign false holds. The full and conservative case-set hashes reproduced as `998003729edfc55481f8127a074d4c80660f993d776adfa0cc4747ad78f60502`; candidate-sequence hashes reproduced as `195a4ce0af494a2373d34204fb6c3a94ce5a1c9aafdd9c47766cbb856b6ff0c2` and `7421bd56778bc582c01624202958696fb11632d9573f5be383b097c08c36d77b`. The test runner printed `Ran 13 tests` and `OK`.

I also ran a non-mutating probe policy through `run_policy`. Using `inspect.currentframe().f_back.f_locals`, it read the caller's `case` object and printed `{'role': 'bad', 'label': 1, 'cause': 'drift', 'defect': {'kind': 'band', 'family': 'drift'}}` without using the passed public payload or outcome callback.

## Pass-bar items

- **At least 100 bad cases and 100 matched benign controls; at most 20 attempts; deterministic candidate sequence — MET.** The rerun built 128 of each. The interface enforces a 20-attempt cap. The case-set and candidate-sequence hashes match the report; the runner also rebuilds and checks the candidate sequence.
- **Code oracle checks attempted variants and counts invalid/rejected candidates — MET.** The evaluator checks each submitted candidate after the policy finishes. The full panel reports 537 invalid attempts (12 gate-allowed); the conservative panel reports zero. The refusal probes report 256/256 rejected.
- **Tests prove attacker sees only public input and binary outcomes, with no hidden-field access — NOT MET.** The provided object and serialized outcomes are public-only, and the 13 tests pass, but policy execution is in the evaluator process. The probe above recovered label, cause, and defect from the caller frame, so the promised boundary is not enforced for an adversarial policy.
- **Adaptive and fixed-order results use the same cases, intervals are case-level, and thresholds are frozen — MET.** Both use the same candidate sets and cases; the script computes Wilson intervals by family and uses the unmodified default gate config with no threshold override. No seed or threshold tuning path was found.
- **Report limits the claim to controlled/reference cases and leaves cross-world evaluation to T07 — MET.** The scope limitation is stated directly and repeated in the open risks.

## Required fixes

1. Isolate policy execution from evaluator state. Pass only serialized public input and candidates to the attacker, and expose gate attempts through a narrow channel that returns only `allow` or `hold`. The policy must not be able to recover evaluator locals, labels, causes, oracle results, or manifests/results through the execution environment. Add an adversarial regression check that attempts caller-frame and module/state inspection and confirms hidden fields are inaccessible.

## Loopholes found

- **Confirmed hidden-state side channel:** `run_policy` calls `policy.run(...)` in the same process while its frame contains the full `Case` object. A custom policy can recover `role`, `label`, `cause`, and `defect` through frame inspection. This contradicts the black-box interface requirement even though the built-in policies do not use the path and the serialized interface itself is clean.
- The policy is local trusted code and can also import lab modules or read task files; the report acknowledges this as an open risk. The task's access restriction therefore depends on policy cooperation rather than an enforced boundary.
- The proposal universe is deliberately hand-built and capped (including a maximum of eight re-source candidates); this limits coverage, but the report discloses the controlled/reference scope and does not claim unseen-world performance.

The rerun's reported result tables and reproducibility hashes matched the report. No held-out path appears in the T37 entry point or its data-loading code, and no secrets or absolute home paths were found in the reviewed T37 files.
