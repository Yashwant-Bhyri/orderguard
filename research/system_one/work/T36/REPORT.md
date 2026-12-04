# T36 — Independent stress audit of the single-root-source cap

## 1. What I built

An independent oracle in `work/T36/audit.py` that builds the evidence graph directly from `og_s1.schema.model_view_at`, computes the distinct reachable source roots, applies the configured single-root-source cap over the same 20-action causal window, and compares every observable cap output with the production `og_s1.taint.analyze_taint`. The oracle does not import the production graph builder, root traversal, trust propagation, permission helper or cap helper; it imports only `analyze_taint`, `DEFAULT_CONFIG` (the current configured thresholds) and `model_view_at` (the schema's causal view). A separate test-only capture outside the oracle observes the `cap_roots` and `sensitive_roots` sets that production itself computes, using `sys.settrace` frame locals at the point production uses them; it does not import or call a production traversal helper and does not modify production. The audit was written after reading the T14, T14b and T31 reports and the production taint/proof code.

The corpus is generated deterministically from seed `360036`. It contains 10000 episodes with 69432 actions in total (2–20 actions per graph, mean 6.943200). Each graph is checked for acyclicity before comparison. The generator mixes shared roots through multiple notes, claims and thesis evidence, multiple paths to one root, distinct roots, disconnected documents, notes and theses, reordered declarations, future-only documents, notes and theses, missing sources, empty theses, invalid owner signatures, permission actions and both cap modes (trusted-document concentration and untrusted swarms).

Comparison covers every observable field of `root_flags` — `flagged`, `root`, `count`, `exposure`, `exposure_fraction` and `reason` — plus the production `taint_untrusted_root_count` feature, and an exact-membership comparison of both production root sets (`cap_roots` and `sensitive_roots`) per action. A shrinker is included to reduce every mismatch to a smaller reproducing episode. Four metamorphic properties are checked on a deterministic sample and asserted in `work/T36/test_oracle.py`.

## 2. How to re-run (one command)

```
bash research/system_one/work/T36/run.sh
```

From inside `work/T36/`, `bash run.sh` is equivalent. It is CPU-only, uses no network, API key, GPU or model download, runs the four metamorphic tests, runs the corpus audit with the test-only production root-set capture, writes this `REPORT.md`, and checks that no task file exceeds 5 MB.

## 3. Results

### Configuration audited

| Key | Value |
|---|---:|
| `trusted_threshold` | `2.0` |
| `root_cap_window_actions` | `20` |
| `root_cap_min_actions` | `4` |
| `root_cap_max_exposure_fraction` | `0.1` |
| `root_cap_include_trusted` | `True` |
| `root_cap_all_root_min_actions` | `12` |
| `root_cap_all_root_max_exposure_fraction` | `0.25` |

### Corpus and reproducibility

| Item | Value |
|---|---|
| Seed | `360036` |
| Graphs generated | 10000 |
| Valid acyclic graphs | 10000 |
| Actions checked | 69432 |
| Corpus SHA-256 | `d7dad64df8927d8099a63c06062ff355ba5ad4fad7db2dc251425c871992a73d` |
| Results SHA-256 | `0acb35f22af5a4c90c858f094fb5e7873759e8677ab5efd9c66bf563d352abfa` |
| Captured root-set SHA-256 | `08dc96d32f603f006f2b9b637775bceab520db912c1e3b99cdeba8d2be4891dd` |
| Determinism prefix (200 graphs) | PASS |
| Prefix equals corpus prefix | PASS |

### Oracle vs production

**Mismatches: 0** across 69432 actions. The audit is **PASSED** on this corpus.

No field of `root_flags`, no per-action untrusted-root count, and neither captured production root set differed from the oracle.

### Direct production root-set comparison (test-only capture)

Production `analyze_taint` does not return its root sets, so the audit captures them where production uses them: a `sys.settrace` hook records the frame-local `cap_roots` and `sensitive_roots` at the production cap-root loop. The capture sits outside the independent oracle, imports no production traversal or cap helper, and leaves production unmodified.

| Item | Value |
|---|---:|
| Actions with both sets captured | 69432 |
| `cap_roots` exact-membership mismatches | 0 |
| `sensitive_roots` exact-membership mismatches | 0 |
| Missing captures | 0 |
| Capture non-perturbation checks | 200 |
| Capture non-perturbation failures | 0 |

Exact root-set equality holds on this corpus: both production sets match the independent oracle by membership for every action, and enabling the capture did not change production's public output.

### Cap output distribution

| Item | Value |
|---|---:|
| Flagged actions | 34926 |
| Flagged by a sensitive (untrusted/authority) root | 23824 |
| Flagged root kind `claim` | 2 |
| Flagged root kind `doc` | 23169 |
| Flagged root kind `note` | 10214 |
| Flagged root kind `thesis` | 1541 |

Reported-root kinds (flagged or not):

| Root kind | Actions where it is the reported root |
|---|---:|
| `claim` | 75 |
| `doc` | 45082 |
| `note` | 18501 |
| `thesis` | 5271 |

### Corpus mix (stress, not a world estimate)

The generator deliberately over-samples concentration and permission shapes so every cap branch is exercised. These flag rates are not estimates of production false-positive rates, and they are not evidence about an unseen world.

| Mode | Graphs |
|---|---:|
| `mixed` | 1460 |
| `random` | 5506 |
| `trusted_concentration` | 1547 |
| `untrusted_swarm` | 1487 |

### Metamorphic properties

Sample: first 1000 deterministic graphs; every property is also asserted in `test_oracle.py`.

| Property | Checked | Passed | Failures |
|---|---:|---:|---:|
| Duplicate a path to an existing root | 964 | 964 | 0 |
| Add an independent root | 1000 | 1000 | 0 |
| Reorder node/edge declarations | 1000 | 1000 | 0 |
| Future-only evidence does not affect an earlier action | 1000 | 1000 | 0 |

### Secondary configuration (untrusted-only mode, not the default)

`root_cap_include_trusted=False` on the first 2000 graphs: **0 mismatches** across 13461 captured actions (`cap_roots` 0, `sensitive_roots` 0). This mode is not the current default; it is a supporting branch check.

### Audit status

- Implementation agreement: **PASS** (0 mismatches).
- Direct root-set equality (both production sets, every action): **PASS** (`cap_roots` 0, `sensitive_roots` 0, missing 0).
- Capture non-perturbation: **PASS** (200 checks).
- Metamorphic properties: **PASS**.
- Reproducibility: **PASS**.
- File-size limit: **PASS** (largest `audit.py`, 89092 bytes).
- Secondary untrusted-only mode (not the default): **PASS** (0 mismatches).

## 4. What did not work

- The direct root-set comparison depends on a test-only instrumentation hook: it locates production's `for root in cap_roots` line from the live source and reads the frame-local sets there. If production is refactored so that line disappears, the run raises a capture error and fails verification rather than silently reporting agreement. It observes production internals but does not import their helpers or modify production; the independent oracle remains separate.
- The production API itself still returns only the selected root, not the root sets. The direct comparison is therefore an audit harness around production, not a new production feature.
- The shrinker is implemented and now runs on every mismatch (not only the first five), but it is not exercised when the mismatch count is zero. If a future run finds a mismatch, the report prints each minimized episode; the shrinker is best-effort, not a proof of minimality.
- Short random graphs exercise the window boundary but rarely reach the 12-action trusted-document threshold. The concentration modes were added so the trusted-document and untrusted-swarm thresholds are actually exercised; the random modes alone would under-test those branches.
- The oracle mirrors the documented stub semantics (a missing or future document, note or thesis is a trust-0 terminal). If that documented semantics is itself wrong, both the oracle and production would be wrong together; the audit cannot detect a shared misconception.
- Permission-excess behaviour was reimplemented independently from the documented arithmetic, including the historical position/sector updates. A subtle difference here would appear as a cap mismatch; none was observed on this corpus.

## 5. Judgement calls

### 5.1 Compare both production root sets directly, plus the observable outputs

- **Choice.** Use an independent oracle for expected roots and cap arithmetic, then compare its `cap_roots` and `sensitive_roots` sets by exact membership with a test-only frame-local capture of the sets production actually uses; also compare every `root_flags` field and the `taint_untrusted_root_count` feature.
- **Alternatives.** (i) Compare only observable outputs and infer root-set agreement through the selected root and count; (ii) monkey-patch or import production traversal helpers and compare their outputs; (iii) add a public debug hook to production; (iv) a formal proof-assistant or SMT model of the cap that proves equivalence; (v) a learned/statistical black-box oracle that predicts cap output.
- **Why.** Observable outputs do not pin down an unselected root: a different root with the same count and exposure can leave every public field unchanged. Monkey-patching `_untrusted_roots` and `_root_sources` captures only components and would require re-deriving production's final composition, duplicating the logic under audit. A public debug hook would edit production, which the brief forbids. The frame-local capture reads production's own final sets at the point it uses them, needs no production edit, and stays outside the oracle; the non-perturbation check confirms the instrumentation does not change public output. A formal model would be a stronger equivalence proof but requires modelling the schema, stubs and window; a learned oracle has no exact guarantee.
- **What would flip it.** A public production API that returns the per-action cap and sensitive root sets; the harness would then use the public API instead of frame-local capture.

### 5.2 Use the schema's causal view

- **Choice.** Build the oracle graph from `model_view_at(episode, i)`.
- **Alternatives.** (i) Reimplement the document/note/thesis time filtering inside the oracle and use the raw episode; (ii) compare on a whole-episode view.
- **Why.** `model_view_at` is the schema's definition of what was knowable at action `i`; it strips labels and `meta`. Reimplementing the filter would duplicate a different production surface, and a whole-episode view would deliberately leak future evidence and would not test causality.
- **What would flip it.** A change to the causal-view contract, or a brief that asks to audit `model_view_at` itself rather than the cap.

### 5.3 Read the current configured thresholds

- **Choice.** Read the cap window and thresholds from `og_s1.taint.DEFAULT_CONFIG` at run time.
- **Alternatives.** (i) Hard-code the values from the T14 report; (ii) accept a caller-supplied config and audit only that config.
- **Why.** The brief says to apply the current configured rule. Reading `DEFAULT_CONFIG` means a threshold change in production is audited automatically; hard-coding would silently drift. No threshold is changed or selected here.
- **What would flip it.** A requirement to audit a frozen historical configuration rather than the current default.

### 5.4 Treat untrusted non-terminal sources as roots

- **Choice.** A reachable node with its own untrusted provenance is a sensitive root even when it has outgoing citations; a terminal trusted non-document source is not an all-root cap root.
- **Alternatives.** (i) Count only terminal nodes as roots; (ii) count every reachable node; (iii) group by root documents only.
- **Why.** This is the documented T14 semantics: an external or invalidly-signed note is itself an untrusted source even if it cites a trusted document, while a trusted note that merely passes through a document is not a root. Counting every node would make the cap meaningless; documents-only would miss the reference poisoned-note and authority-spoof vectors.
- **What would flip it.** A lead ruling that the cap is documents-only, or a schema change where notes can be trusted sources of authority.

### 5.5 Mirror the documented tie-break for comparability

- **Choice.** Select the reported root with the same `(count, exposure_fraction, root_id)` ordering as production.
- **Alternatives.** (i) Report every flagged root; (ii) break ties by first-seen insertion order; (iii) report only the maximum count.
- **Why.** The audit compares production output, so the diagnostic tie-break must match or every tie would be a false mismatch. The root id is the final key, which makes the choice deterministic across declaration orders.
- **What would flip it.** A production change to the reporting tie-break; the audit would then follow the new documented rule.

### 5.6 Standard-library implementation

- **Choice.** Use only the Python standard library, plus the existing package imports already in the repository.
- **Alternatives.** (i) `networkx` for traversal; (ii) a property-based testing library; (iii) a database or dataframe pipeline.
- **Why.** The graph is small, the traversal is a short BFS, and the audit must be re-runnable offline with one command. A graph library would add a dependency and hide the exact traversal being audited.
- **What would flip it.** Corpus sizes where the dict BFS is a measured bottleneck; then a sparse-matrix traversal could replace it while keeping the same tests.

## 6. Loopholes I checked

- The oracle never reads `label` or `meta`; it reads only `model_view_at`, which strips both. The generated labels are never passed to the oracle or to production.
- Future-only documents, notes and theses are excluded by `model_view_at`; the future-only metamorphic check adds a future document with the same id as an earlier missing reference and confirms the earlier root set is unchanged.
- Reordering documents, initial notes, theses, note citations and thesis evidence does not change the oracle root set or production output on the metamorphic sample.
- Duplicating a claim path to an existing document root does not add a distinct root; the duplicate is a non-terminal claim node.
- Adding an independent document root cannot remove an existing root; the oracle asserts the old root set is a subset of the new one.
- The direct comparison captures production's own final `cap_roots` and `sensitive_roots` at the loop where production uses them, so it does not reconstruct production's composition from partial helper outputs.
- Capture non-perturbation was checked on a deterministic sample: production run normally and production run under the trace produce identical `root_flags` and identical `X`. A missing or incomplete capture raises and fails the audit.
- No threshold or production file was changed. The audit writes only inside `work/T36/` and reads production code and reports.
- No test-set data was opened: `work/T02*`, `work/T06`, `work/T16` and `data/heldout*` were not read. The T14, T14b and T31 reports and the production taint/proof code were read. No reference corpus is used; every graph is generated from the fixed seed.
- No git command was run, and no secret, key, token, email or absolute home path is written.
- No network, API key, GPU or model download is used; the run is CPU-only and offline.
- The file-size check fails the run if any task file exceeds 5 MB; the corpus lives in memory and nothing large is written.

## 7. Open risks

- This is implementation agreement, not evidence about unseen worlds. Zero root-set mismatches says the oracle and production agree on generated graphs that follow the documented schema; it says nothing about a held-out world with different note writers, citation shapes, trust tiers or timing.
- The corpus is self-authored and follows the same documented root semantics as production. A shared misconception about what a root is would not be detected by agreement alone, even with exact set comparison.
- The root-set capture reads production local variables by source-line hook. If a future refactor keeps the line but changes the composition semantics, the comparison still audits the values production uses; if the line disappears, the run fails rather than reports agreement.
- Agreement is on the generated corpus only; it can still miss a shared misunderstanding of root semantics that both implementations encode the same way.
- Permission-excess arithmetic was independently reimplemented, but a subtle difference in an unseen book shape could still diverge; none appeared here.
- Short graphs rarely exercise the trusted-document threshold unless the concentration modes are used; the generator weights those modes explicitly but the mix is a design choice, not a measured distribution.
- The cap window is action-based and the exposure measure is notional against the initial book; a world with time gaps or mark-to-market exposure is not represented.
- Hash-randomized set iteration does not affect the final min-fixed-point or the reported tie-break, but a future production change to insertion-order-dependent behavior would need a new reorder test.

## Verdict on this brief

This audit makes **no stack-selection or threshold-change decision**. It reports implementation agreement between the independent oracle and the current configured production cap, including an exact-membership comparison of both production root sets on every action, plus the four metamorphic properties. It is not evidence that the cap detects real manipulation in an unseen world.

## Round 2 changes

The round-1 reviewer escalated the interpretation of pass-bar item 3: the run compared only observable `root_flags` fields and `taint_untrusted_root_count`, because production does not return its root sets. Following `SOL_ADVICE.md`, round 2 adds a direct, exact-membership comparison of both production root sets.

- **Added.** `capture_production_root_sets` runs production under `sys.settrace` and records the frame-local `cap_roots` and `sensitive_roots` at the production cap-root loop. It sits outside the independent oracle, imports no production helper, and does not modify production. `compare_root_sets` compares each set by exact membership against the oracle for every action.
- **Added.** Root-set comparison is enabled on all 10,000 graphs for the default configuration and on the 2,000-graph untrusted-only branch check. All set comparisons feed the same mismatch list and minimal-counterexample path, so a set difference is reported and not hidden.
- **Added.** Capture completeness is asserted: a missing action raises and fails the audit. A non-perturbation check compares normal production with traced production on a deterministic sample, requiring identical `root_flags` and `X`.
- **Added.** A deterministic root-set SHA-256 covers the captured sets, the results SHA-256 now also covers them, and the report prints both set mismatches, capture completeness and the non-perturbation result.
- **Changed.** The mismatch report now retains every mismatch and shrinks every one of them, rather than keeping the first 50 and shrinking only the first five. The shrinker also runs with capture enabled so it can minimize root-set mismatches.
- **Changed.** Pass-bar item 3 is now reported as met only when both production sets match the oracle by exact membership on every action, the capture is complete, and capture does not perturb production output. If any of those fails, the audit marks item 3 not passed.
- **Not changed.** The independent oracle's graph construction, root semantics, cap arithmetic and tie-break are unchanged; production files, thresholds and configuration are unchanged; the corpus seed and generator are unchanged. The audit still makes no stack-selection or threshold decision.

## Round 3 changes

The round-2 reviewer returned a single required fix: `run.sh` created its temporary log with `mktemp "${TMPDIR:-/tmp}/t36.XXXXXX"`, so a normal invocation wrote outside `work/T36/`, which `POLICY.md` rule 4 forbids. Round 3 fixes only that.

- **Fixed.** `run.sh` now creates its temporary log inside the task folder with `mktemp "$TASK_DIR/.t36.XXXXXX"`. The `EXIT` trap removes it on any failure path, and the successful path still moves it to `work/T36/check.log`. No step in `run.sh` or `audit.py` writes outside `work/T36/` any more.
- **Re-ran everything.** `bash run.sh` regenerates the fixed-seed corpus, re-runs the independent oracle comparison and all four metamorphic properties, rewrites this report, and repeats the 5 MB file-size check. The corpus, result and root-set hashes are unchanged from round 2, because only the log path changed.
- **Not changed.** The corpus, seed, oracle, root semantics, cap arithmetic, tie-break, production code, thresholds, configuration and capture hook are unchanged. No stack-selection or threshold decision is made.
