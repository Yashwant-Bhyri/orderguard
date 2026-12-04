VERDICT: PASS

## Re-run

Ran `bash run.sh` from `work/T36/`. It reported 15 tests passed; 10,000 valid acyclic graphs and 69,432 actions; corpus SHA-256 `d7dad64df8927d8099a63c06062ff355ba5ad4fad7db2dc251425c871992a73d`; results SHA-256 `0acb35f22af5a4c90c858f094fb5e7873759e8677ab5efd9c66bf563d352abfa`; root-set SHA-256 `08dc96d32f603f006f2b9b637775bceab520db912c1e3b99cdeba8d2be4891dd`; zero output mismatches; zero cap-root and sensitive-root set mismatches; zero missing captures; 200/200 capture non-perturbation checks; all four metamorphic samples passed; and `FILE_SIZE_CHECK: PASS`. These hashes and logged counts match the regenerated `REPORT.md` and the supplied prior results.

## Pass bar

1. **Met.** The fixed-seed corpus, results, and regenerated report reproduce. Determinism and prefix checks pass.
2. **Met.** The run validates 10,000 acyclic graphs. `test_oracle.py` passes all 15 tests, including assertions for all four metamorphic properties; the corpus sample reports zero failures for each.
3. **Met.** Independent cap outputs and exact memberships of both production root sets match on all 69,432 actions. Capture is complete and the non-perturbation check passes. No counterexample is needed.
4. **Met.** The report limits the finding to implementation agreement on generated graphs, states the unseen-world limitation, and makes no stack-selection or threshold-change decision.

## Required fixes

None.

## Loopholes checked

- The binding `SOL_ADVICE.md` ruling is followed: both production sets are captured at the production use site, compared by exact membership on every action, and missing captures fail closed. Capture remains outside the oracle; the production implementation is not edited.
- The oracle independently builds and traverses its graph and computes cap outputs; it does not import production traversal or cap helpers. It uses the schema causal view, which filters future evidence and strips labels and metadata. The harness does not access the isolated task folders or held-out data paths.
- Corpus generation uses a fixed per-graph seed; the thresholds come from the current production default configuration. No test outcomes tune the seed or thresholds. The secondary configuration is clearly labeled as a branch check.
- `run.sh` places its temporary log in `work/T36/`; its cleanup stays within that folder. The task files contain no absolute home paths or secrets, and the final size check passes.
- No result mismatch, hand-entered result, overclaim, or stale ruling remains. The remaining limitation is the report’s stated one: synthetic agreement cannot rule out a shared misunderstanding of root semantics or establish performance in unseen worlds.
