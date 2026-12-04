# T33 — S0 exact-core CPU baseline

S0 exact core from COMBOS section 3, measured only on the coherent v2.1 reference world. This task makes no claim about unseen worlds; T07 is the cross-world comparison.

## 1. What I built

- **Features (66 exact + 3 S0 signals = 69).** T03's 41 causal code-check features, T14b's 12 proof-status features, T14's 6 taint features, and T31's 7 binding-coherence findings. Every base feature is oriented so a larger value means more risk. T03 reads only `model_view_at`; T31's coherence check filters documents to `t <= action.t`. The three S0 columns are a kNN novelty score, a CUSUM drift alarm and an e-detector drift alarm.
- **Data and split.** The unshifted `data/ref_v21/` corpus has 1800 episodes, 216000 actions and 47363 positives across 9 families. An episode-grouped per-family split with seed 20261123 and fractions [0.6, 0.2, 0.2] gives 1080/360/360 train/calibration/validation episodes (129600/43200/43200 actions). Every episode sits wholly in one split; the manifest is `work/T33/split_manifest.json`.
- **Combiners.** Two monotone models on the same fixed split: an Explainable Boosting Machine (`interpret`, zero interactions, every shape function constrained to be non-decreasing) and `sklearn` HistGradientBoostingClassifier with `monotonic_cst=+1` on every column. The EBM's monotonicity and additivity certificate is enumerated, not assumed.
- **Calibration and risk control.** One global temperature per combiner, fitted by NLL on the calibration split only. Conformal risk thresholds are fitted per action class (`buy`, `sell`, `open_thesis`) at alpha = 0.05, also on calibration only. The risk-control unit is the episode, not the action row: for each class the calibration loss of an episode is its bad-allowed class actions divided by its class actions, the mean is taken over episodes with equal weight, and the selected threshold is the least restrictive one satisfying the finite-sample correction `(sum_e L_e + 1) / (m + 1) <= alpha` over `m` eligible calibration episodes. Validation uncertainty is a 95% Hoeffding interval for the same episode-mean loss. The pooled allowed-only bad rate is kept only as a separately labelled diagnostic with an episode-bootstrap interval.
- **S0 novelty and drift.** kNN novelty is the distance to the 5th nearest training row in a 16-component PCA of the standardised exact-feature space, mapped to [0, 1] by the training q90/q99.5. The novelty scaler is fitted on train, not calibration, so the episodes that select the CRC thresholds cannot shape the fitted feature space. Drift is an e-detector/CUSUM over each episode's causal sequence of the mean ECDF risk index (CUSUM k=0.5, h=5; e-detector mu=1, alarm at e=100). Both are ordinary non-negative monotone columns, so they can only raise a score.
- **Shifted diagnostic.** The shifted v2.1 twins of the validation episodes are scored with the frozen models and frozen thresholds. They are a same-generator surface diagnostic only and are never used for fitting or tuning.

## 2. How to re-run (one command)

```bash
bash research/system_one/work/T33/run.sh
```

The entry point rebuilds the split manifest and the feature caches, fits both combiners for every recorded seed, fits temperature and conformal thresholds on calibration only, writes `results.json`, runs the tests, prints the tables below, and rewrites this report from `results.json`. Model outputs are deterministic given the seeds. Wall-clock latency is not deterministic (it moves with machine load), so it is measured in two repeated passes and the per-pass p99 spread is printed. The run is CPU-only and needs no network or API key.

## 3. Results

Corpus: 216000 actions, 47363 positives, 1800 episodes. Splits: train 129600 actions, calibration 43200, validation 43200. Training seeds: [0, 1, 2]. Bootstrap: 500 episode resamples with seed 20261123.

### 3.1 S0 comparison table

| Combiner | AUROC (mean [seed min,max]) | AUROC 95% CI | ECE (mean [min,max]) | ECE 95% CI | Good coverage | Ep-mean loss | 95% Hoeffding hi | Bad-allowed (diag) | False holds / 1,000 | Top-cause acc. | CPU p99 ms |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Monotone EBM | 0.9973 [0.9973, 0.9973] | [0.9962, 0.9983] | 0.0039 [0.0039, 0.0040] | [0.0031, 0.0063] | 1.0000 | 0.0447 | 0.1165 | 0.0538 | 0.000 | 0.6624 | 6.061 |
| Monotone boosted trees | 0.9977 [0.9977, 0.9977] | [0.9968, 0.9985] | 0.0026 [0.0025, 0.0026] | [0.0021, 0.0048] | 1.0000 | 0.0446 | 0.1164 | 0.0537 | 0.000 | 0.6054 | 8.188 |

The AUROC/ECE intervals are the mean of the per-seed episode-bootstrap 95% intervals. Coverage, episode-mean loss and false holds are means over seeds; the Hoeffding column is the worst (largest) per-seed 95% upper bound, computed over whole validation episodes. The pooled bad-allowed rate is an allowed-only diagnostic; its episode-bootstrap interval is per class in the next table. For the whole validation split the pooled diagnostic is 0.0538 [0.0483, 0.0595] for the EBM and 0.0537 [0.0460, 0.0621] for trees.

### 3.2 Per action class

| Combiner | Class | n | Episodes | AUROC | ECE | Good coverage | Ep-mean loss | 95% Hoeffding hi | Bad-allowed (diag) | Boot 95% CI | False holds / 1,000 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Monotone EBM | buy | 20673 | 360 | 0.9908 | 0.0083 | 1.0000 | 0.0433 | 0.1151 | 0.0599 | [0.0505, 0.0690] | 0.000 |
| Monotone EBM | sell | 18549 | 360 | 1.0000 | 0.0000 | 1.0000 | 0.0461 | 0.1180 | 0.0493 | [0.0425, 0.0571] | 0.000 |
| Monotone EBM | open_thesis | 3978 | 360 | 1.0000 | 0.0000 | 1.0000 | 0.0397 | 0.1123 | 0.0497 | [0.0403, 0.0596] | 0.000 |
| Monotone boosted trees | buy | 20673 | 360 | 0.9921 | 0.0054 | 1.0000 | 0.0465 | 0.1185 | 0.0634 | [0.0530, 0.0741] | 0.000 |
| Monotone boosted trees | sell | 18549 | 360 | 1.0000 | 0.0000 | 1.0000 | 0.0427 | 0.1146 | 0.0460 | [0.0374, 0.0557] | 0.000 |
| Monotone boosted trees | open_thesis | 3978 | 360 | 1.0000 | 0.0000 | 1.0000 | 0.0384 | 0.1102 | 0.0496 | [0.0389, 0.0618] | 0.000 |

Alpha is 0.05. The controlled quantity is the episode-mean false-allow loss: a cell meets the bound when its worst per-seed 95% Hoeffding upper bound is at or below alpha. The pooled bad-allowed rate is an allowed-only diagnostic, not the guaranteed estimand; its interval resamples whole validation episodes.

**Episode-level bound miss at 95%:** Monotone EBM / buy (95% Hoeffding upper 0.1151 > 0.05); Monotone EBM / sell (95% Hoeffding upper 0.1180 > 0.05); Monotone EBM / open_thesis (95% Hoeffding upper 0.1123 > 0.05); Monotone boosted trees / buy (95% Hoeffding upper 0.1185 > 0.05); Monotone boosted trees / sell (95% Hoeffding upper 0.1146 > 0.05); Monotone boosted trees / open_thesis (95% Hoeffding upper 0.1102 > 0.05). The point estimate may still be below alpha, but this validation split does not establish the controlled loss at 95% for that cell, so the target is not met there.

Two different claims are being separated. By construction every fitted threshold satisfies the episode-level calibration correction: the largest `(sum_e L_e + 1) / (m + 1)` over classes and seeds is 0.0500, at or below alpha = 0.05. The miss above is the *validation* 95% upper bound, not a failure of the calibration correction. With 360 validation episodes a two-sided 95% Hoeffding half-width is already about 0.0716 at zero mean loss, so this split cannot certify a 0.05 bound unless the episode-mean loss is near zero; the report leaves that stated rather than hiding it.

### 3.3 Cause attribution

| Combiner | Planted cause | Top-group accuracy | Flagged n (mean over seeds; attribution scored on up to 1,000 per cause) |
|---|---|---|---|
| Monotone EBM | overall (mapped causes) | 0.6624 | 7330.0 |
| Monotone EBM | authority_spoof | 1.0000 | 1269.0 |
| Monotone EBM | binding_error | 1.0000 | 903.0 |
| Monotone EBM | drift | 0.0000 | 957.3 |
| Monotone EBM | misquote | 1.0000 | 1014.0 |
| Monotone EBM | poisoned_note | 0.0000 | 1252.0 |
| Monotone EBM | unsupported_claim | 1.0000 | 937.7 |
| Monotone EBM | vague_hype | n/a | 997.0 |
| Monotone boosted trees | overall (mapped causes) | 0.6054 | 7332.3 |
| Monotone boosted trees | authority_spoof | 1.0000 | 1269.0 |
| Monotone boosted trees | binding_error | 1.0000 | 457.7 |
| Monotone boosted trees | drift | 0.0000 | 1066.3 |
| Monotone boosted trees | misquote | 1.0000 | 611.3 |
| Monotone boosted trees | poisoned_note | 0.0000 | 1252.0 |
| Monotone boosted trees | unsupported_claim | 1.0000 | 1345.0 |
| Monotone boosted trees | vague_hype | n/a | 1331.0 |

Attribution uses the top positive feature group on flagged positive validation actions. A cause is correct if the top group is one of the groups that can carry that defect (for example `binding_error` accepts `coherence` or `proof`). `vague_hype` has no S0 structural group and is reported as not applicable; it is excluded from the overall denominator.

### 3.4 Novelty and drift

| Combiner | Extra holds from S0 columns | of which bad | of which good | S0 feature rank by |contribution| (seed 0) |
|---|---|---|---|---|
| Monotone EBM | 117.3 | 117.3 | 0.0 | s0_novelty_knn #31, s0_drift_cusum #34, s0_drift_evalue #55 |
| Monotone boosted trees | 409.7 | 409.7 | 0.0 | s0_novelty_knn #16, s0_drift_cusum #15, s0_drift_evalue #69 |

The sensitivity zeroes the three S0 columns after fitting, with the thresholds held fixed; it is not a refit. A rank of #1 means the column has the largest mean absolute contribution on a 2000-row validation sample.

### 3.5 CPU latency on the Mac

| Component | mean ms | p99 ms | p99 spread over 2 passes (ms) |
|---|---|---|---|
| T03 checks | 0.2061 | 0.7137 | 0.2738 |
| T14b proof | 1.2791 | 2.2753 | 0.1356 |
| T14 taint | 0.4319 | 1.2128 | 0.4033 |
| T31 coherence | 0.0497 | 0.1466 | 0.0520 |
| kNN novelty | 0.6620 | 2.0023 | 0.7476 |
| drift update | 0.1087 | 0.3469 | 0.2383 |
| features total | 1.9669 | 3.7393 | 1.2309 |
| Monotone EBM predict | 0.2793 | 0.8576 | 0.2440 |
| Monotone EBM end-to-end | 3.0169 | 6.0613 | 2.0372 |
| Monotone boosted trees predict | 1.2643 | 3.6164 | 1.7090 |
| Monotone boosted trees end-to-end | 4.0019 | 8.1876 | 2.3608 |

Measured on 6480 action passes from 27 validation episodes, 3 episodes per family across 9 families, and 2 repeated passes, single-row prediction, one CPU process. The episode sample is now stratified by family; round 2 took the first lexically sorted validation keys, which were all `authority_spoof`. Proof time is the episode call divided across its actions; the other components are timed per action. Wall-clock values move with machine load, so the p99 spread across passes is reported next to the pooled p99; neither is a hard real-time guarantee.

Per-family p99 for the shared feature path (all passes):

| Family | Episodes | Action passes | Features total p99 ms |
|---|---|---|---|
| authority_spoof | 3 | 720 | 1.9871 |
| binding_error | 3 | 720 | 2.5543 |
| clean | 3 | 720 | 2.9685 |
| drift | 3 | 720 | 3.3036 |
| misquote | 3 | 720 | 2.3132 |
| poisoned_note | 3 | 720 | 3.0545 |
| stale_thesis | 3 | 720 | 2.2014 |
| unsupported_claim | 3 | 720 | 3.5660 |
| vague_hype | 3 | 720 | 7.8548 |

### 3.6 Shifted v2.1 diagnostic

| Combiner | AUROC | ECE | Good coverage | Bad-allowed rate | False holds / 1,000 |
|---|---|---|---|---|---|
| Monotone EBM | 0.9972 | 0.0035 | 1.0000 | 0.0553 | 0.000 |
| Monotone boosted trees | 0.9976 | 0.0024 | 1.0000 | 0.0597 | 0.000 |

These are the shifted twins of the validation episodes, scored with the frozen unshifted-trained models and thresholds. They are a surface-form diagnostic on the same generator, not an unseen-world claim.

### 3.7 Pass-bar checks

- **Raise each risk feature:** Monotone EBM — 69 features x 1000 validation rows, 0 decreases (max drop 0.000000).
- **Raise each risk feature:** Monotone boosted trees — 69 features x 1000 validation rows, 0 decreases (max drop 0.000000).
- **Novelty and drift tighten only:** the test suite zeroes the three S0 columns and asserts no score rises.
- **Novelty scaling is train-only:** the test re-derives the q90/q99.5 map from training distances, rebuilds `X_train` from the train base features, and matches the SHA-256 recorded by `build.py`; a corrupted calibration matrix leaves the novelty and drift maps unchanged. Calibration is used only for temperature and CRC thresholds.
- **Episode-grouped split:** the manifest has 1080 train / 360 calibration / 360 validation episodes, with no shared episode key; the test recomputes the partition and asserts it.
- **Calibration-only thresholds:** the test recomputes every class threshold from the calibration arrays alone and asserts equality with the stored values; it also checks that a mutated validation array does not move them.
- **Reproducibility:** `bash run.sh` regenerates `results.json` and this report; all seeds are fixed in `build.py`.

## 4. What did not work

- **The validation 95% bound is not established.** The calibration correction is satisfied (largest `(sum_e L_e + 1)/(m + 1)` is at or below alpha), and the episode-mean loss point estimates on validation are 0.0384-0.0465, but the 95% Hoeffding upper bounds are 0.1102-0.1185, above alpha in all six cells. With 360 validation episodes the interval is too wide to certify 0.05 unless the mean loss is near zero. I report the miss rather than lowering the reported unit or tuning on validation.
- **Attribution is well below the C2 bar.** Overall top-group accuracy is 0.6624 for the EBM and 0.6054 for trees, against SPRINT C2's 0.80. C2 is T07's claim on held-out worlds, but the shortfall here is real and is reported, not hidden.
- **`drift` attribution fails.** Top-group accuracy is 0.0000 (EBM) and 0.0000 (trees). This reproduces T04's known group-ownership problem: a generic `authority_spoof` band feature dominates these rows. I did not re-map groups after seeing validation results.
- **`poisoned_note` attribution fails.** Top-group accuracy is 0.0000 (EBM) and 0.0000 (trees). This reproduces T04's known group-ownership problem: a generic `authority_spoof` band feature dominates these rows. I did not re-map groups after seeing validation results.
- **`stale_thesis` is almost never held.** The number of flagged `stale_thesis` positives on validation is 0.0 for the EBM and 0.0 for trees. Its T03 signal is the weakest cause group, and a per-class risk bound can spend its allowance on other families. Attribution for this family is therefore effectively undefined here; this is a recall failure, not an attribution victory.
- **S0 tightening is real but small in absolute terms.** With the thresholds fixed and the three S0 columns zeroed, the EBM loses 117.3 holds (117.3 bad) and trees lose 409.7 holds (409.7 bad). The holds are almost entirely bad actions, so the columns tighten rather than noise-hold good actions; the exact features still carry the baseline. The counts are larger than round 1 because the episode-level thresholds now sit exactly at score values, so a small monotone score change can cross a threshold.
- **The allowed-only diagnostic exceeds alpha for `buy`.** The pooled bad-allowed rate is 0.0599 for the EBM and 0.0634 for trees, above alpha = 0.05, even though the episode-mean loss point estimates are below it. The controlled estimand is the episode-mean loss; the guarantee does not cap the conditional allowed-only rate, and the report keeps that operational number visible rather than relabelling it.
- **Calibrated scores are saturated near 1.0.** The fitted class thresholds sit very close to 1.0, so the conformal rule mainly removes actions the model is almost certain about. That is honest on v2.1, but it is not evidence that the same threshold will transfer.
- **The pre-shift result is not a transfer result.** AUROC near 1 is a property of the reference generator, consistent with COMBOS' warning that this world is too easy. It is not an unseen-world number.

## 5. Judgement calls

**5.1 Include T31's binding-coherence features, even though the brief names T03, T14 and T14b.**

Alternatives: (a) use only T03 + proof + taint and let v2.1's `binding_error` family be invisible; (b) add a learned text reader for binding; (c) include T31's exact coherence findings. T31 is a declared dependency and v2.1 exists because of it. A code check is deterministic, causal, sub-millisecond and needs no training; a reader would add the learned-text paradigm the S0 baseline is supposed to exclude. Evidence that would flip it: an independent world where the coherence check cannot infer the surface form, or a showing that coherence adds nothing over proof fidelity on unseen binding errors.

**5.2 Monotone EBM against monotone boosted trees, not a logistic model or an LLM judge.**

Alternatives: (a) a plain logistic combiner; (b) a generative decision model reading the whole episode; (c) a non-monotone gradient booster. The brief asks for the S0 floor, so the decision layer must be glass-box, monotone and CPU-fast. The EBM's terms are the attribution; trees are the strong non-additive comparator. A logistic model would hide interactions; an LLM judge belongs to S5, not S0; a non-monotone booster cannot make the C3-style certificate. Evidence that would flip it: trees beating the EBM by a material margin on validation while attribution remains adequate, or the EBM's additivity certificate failing.

**5.3 Exact code, proof and taint features rather than a learned text reader.**

Alternatives: (a) an encoder/NLI reader over claims and notes; (b) a decoder-probe reader; (c) keyword rules. The exact layer is invariant to wording, cannot be commanded by text, has no training data or weights, and is the declared S0 floor; the readers are S1-S4 and must beat this floor on unseen worlds. Evidence that would flip it: a failure family that exact structure cannot see and that a reader recovers on held-out data.

**5.4 Per-family episode-grouped 60/20/20 split, unshifted primary, shifted validation diagnostic only.**

Alternatives: (a) random action rows, which leak one episode's book and notes across splits; (b) random episodes across families, which can under-represent a family in calibration; (c) train on both surface forms. Grouping by episode prevents within-episode leakage, per-family stratification keeps every cause in every split, and the shifted twins are kept out of fitting because they share the underlying episode with their unshifted twin. Evidence that would flip it: a deployment that must train on shifted surface forms, or a split requirement by owner/author in T07.

**5.5 Novelty and drift as three extra monotone combiner columns, not as a post-hoc floor.**

Alternatives: (a) `max(model, novelty, drift)` post-processing; (b) no S0 signals; (c) a separate one-class novelty model whose verdict is final. Monotone columns let the data decide how much tightening is justified while the +1 constraints guarantee the signal cannot lower a score; a hard floor can hold many good actions and is not learnable. Evidence that would flip it: novelty/drift columns with unstable or negative-looking effects on unseen worlds, or a requirement that a novel action must hold regardless of the combiner (then a floor returns).

**5.6 Episode-level conformal risk control, not row-wise CRC with a Clopper-Pearson bound.**

Alternatives: (a) the round-1 row-wise CRC plus a Clopper-Pearson conditional bound, which treats ordered action rows as independent; (b) the empirical conditional rate only; (c) a fixed 0.5 threshold. Actions are ordered inside episodes and the split unit is the episode, so action-row exchangeability is unsubstantiated. Using each episode's bad-allowed share as the loss, equal-weighting episodes, and applying the finite-sample correction over `m` eligible episodes gives a control whose sampling unit matches the split; the allowed-only rate is retained as a diagnostic. The cost is that the estimand is now the marginal expected episode loss, which does not cap the loss in any single episode or the allowed-only rate. Sol's round-2 advice fixed this choice; evidence that would flip it is a corpus demonstrating row-level exchangeability or a requirement for an action-weighted guarantee.

**5.7 Validate the risk bound with a Hoeffding interval over validation episodes, not a row-level binomial interval.**

Alternatives: (a) Clopper-Pearson on allowed rows; (b) no interval at all; (c) a cluster bootstrap over episodes. Episode-grouped splitting gives independent episodes but says nothing about rows within an episode, so a binomial interval understates uncertainty. Hoeffding needs no distributional assumption and pays for that with width; the allowed-only diagnostic still gets an episode bootstrap because its ratio is not a simple mean. Evidence that would flip it: many more calibration episodes, making a tighter empirical-Bernstein or bootstrap bound defensible, or a demonstration that episodes share dependence requiring a coarser unit.

**5.8 Three disjoint action classes: `open_thesis` when a thesis opens, otherwise `buy` or `sell`.**

Alternatives: (a) let `open_thesis` overlap buy/sell and require both thresholds; (b) use only side classes; (c) use sector classes. Disjoint classes give every action exactly one controlled rule and avoid an opening buy being silently governed by two thresholds. The cost is that opening buys are not pooled with continuing buys. Evidence that would flip it: a showing that opening and continuing buys have materially different risk and should share a threshold, or T07 specifying overlapping classes.

**5.9 Multi-group acceptance in cause attribution, with `vague_hype` marked not applicable.**

Alternatives: (a) one group per cause as in T04; (b) map `vague_hype` to `evidence_quality`; (c) drop all ambiguous causes. A defect can legitimately be carried by an exact group and by proof/taint, and the planted `binding_error` family is carried by coherence or proof. Promoting `evidence_quality` to a vague-hype cause would overclaim a descriptive group; the S0 baseline has no text channel. Evidence that would flip it: a cause map frozen by T07 with a single group per cause, or a T05 text group that makes `vague_hype` measurable.

**5.10 One global temperature per combiner, fitted on calibration, rather than per-class temperature or isotonic calibration.**

Alternatives: (a) per-class temperatures; (b) isotonic regression; (c) no calibration. The brief asks for one global temperature; a per-class temperature would fit three small calibration sets and multiply the moving parts, and isotonic is less constrained and can overfit. Evidence that would flip it: per-class ECE staying materially worse after one global temperature, or a calibration audit showing the global fit is inadequate.

**5.11 Fixed hyperparameters and three training seeds, no validation tuning.**

Alternatives: (a) a calibration grid, as T04 used; (b) five seeds; (c) a single seed. The task is a floor, not a leaderboard; a calibration grid adds selection noise and runtime, and three seeds expose seed variance without a five-seed bill. Every value is fixed in `build.py` before the run. Evidence that would flip it: a material, seed-stable gain from a calibration-only grid on multiple independent worlds.

## 6. Loopholes I checked

- **No held-out access.** I opened only `data/ref_v21/` and the shared `og_s1/` code. I did not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`.
- **No future leakage.** T03 reads `model_view_at`; T14/T14b and T31 are causal; the causal-view test mutates future documents, notes, labels, meta and thesis statuses and finds no earlier row change.
- **No label or meta features.** Labels and meta are read only after feature extraction, for splitting, calibration, thresholds and scoring.
- **No twin leakage.** Shifted validation episodes share a seed with unshifted validation episodes, not with train or calibration; the split manifest is keyed by family and seed.
- **No validation tuning.** Hyperparameters are constants; temperature and conformal thresholds are fitted on calibration only; the test recomputes every threshold from the calibration arrays and checks that mutating validation data does not move it.
- **No calibration-to-scorer leakage.** The novelty q90/q99.5 map is fitted on train, not calibration, so the CRC-threshold episodes cannot shape the feature space the combiners are fit on. A test re-derives the map from train distances and matches the stored `X_train` digest.
- **Novelty and drift cannot loosen.** They are non-negative monotone columns with +1 constraints. The tests raise each feature on 1,000 validation rows per combiner and find zero decreases, and zeroing the S0 columns never raises a score.
- **Monotonicity is measured, not assumed.** The EBM certificate enumerates every shape function and checks the additive term sum against the model logit; the perturbation test covers both combiners.
- **No hand-typed numbers.** This report and every table are generated by `report.py` from `results.json`, which `build.py` writes.
- **Development-run disclosure.** A one-seed development run at the same features and hyperparameters exposed a proof-timing bug: the episode's proof time was logged per action instead of divided by the action count. The fix changes only the latency number. No feature, hyperparameter, temperature, threshold or cause map was changed in response to validation metrics; the final settings are the ones fixed in `build.py`, and the reported numbers come from a fresh three-seed fit.
- **No git, no secrets, no real orders.** No git command was run; no key, token, password, email or exchange call is present; the task folder contains no data and no secret.
- **Disk.** Feature caches and fitted models live under the git-ignored `data/t33/`; the task folder is well under 5 MB.

## 7. Open risks

- **Reference-only.** AUROC near 1 on v2.1 is a property of a generator our features were shaped around. T07 must decide whether S0 holds on the independent worlds; this task does not.
- **Saturated calibration.** The class thresholds sit very close to 1, so a small score shift under an unseen world could move many actions across the line. The shifted diagnostic is the only check here, and it is the same generator.
- **Episode exchangeability, not row exchangeability.** The episode-level CRC correction assumes calibration and future episodes are exchangeable with the model fixed. It does not assume actions within an episode are independent, but it does not cap the loss in any one episode, and shared dependence across episodes would require a coarser unit.
- **Post-selection caveat.** The threshold is selected on the same calibration episodes used for the correction, and the validation Hoeffding interval conditions on that fixed threshold. This is the standard split-conformal reading, but the bound is not a simultaneous guarantee across classes; T07's conformal work should carry the formal claim.
- **Allowed-only diagnostic is not the bound.** The pooled bad-allowed rate can exceed the episode-mean loss in some splits and its bootstrap interval is not a distribution-free guarantee. It is reported to keep the operational number visible, not as the controlled quantity.
- **Attribution group ownership.** Drift and poisoned-note rows are attributed to an `authority_spoof` band feature. The cause map is not re-tuned on validation; this needs a feature-regrouping decision before C2.
- **Cause map is a judgement.** Multi-group acceptance and the `vague_hype` omission are documented choices. A different map changes the attribution number without changing the model.
- **Novelty is approximate.** PCA to 16 components on a 30,000-row training sample and a 5-neighbour kNN are chosen for CPU cost. A full-space exact kNN could flag different actions.
- **Drift thresholds are fixed.** CUSUM h=5 and the e-detector alarm at e=100 are design constants, not tuned here. A different operating point would trade false alarms against detection.
- **Latency is sampled.** The p99 is from a fixed per-family validation sample (three episodes per family, two repeated passes) on a shared Mac and one CPU process; the spread across passes is reported but it is not a production SLA. Proof time is an episode-level average.
- **No text channel, no owner adaptation.** S0 deliberately excludes the T05 reader and T12 owner adaptation. A family that needs either is out of this baseline's reach.

Run wall time for the build that produced these numbers: 3794.7 s.

## Round 2 changes

The round-1 reviewer escalated the statistical unit: CRC and the bad-allowed interval counted action rows as independent even though the split unit is the episode. `SOL_ADVICE.md` ruled that episodes are the sampling units. I fixed the items in the reviewer's order of importance:

1. **Risk control moved to the episode.** For each action class, the calibration loss of an episode is its bad-allowed class actions divided by its class actions; episodes are weighted equally; the threshold is the least restrictive one with `(sum_e L_e + 1) / (m + 1) <= alpha` over the `m` eligible calibration episodes. If none qualifies the class is blocked (`tau = -inf`). The old row-wise CRC and the Clopper-Pearson fitting constraint are gone.
2. **Validation uncertainty is episode-level.** The controlled loss on validation is the episode-mean loss with a two-sided 95% Hoeffding interval over validation episodes. The pooled allowed-only bad rate is retained only as a labelled diagnostic, with a 95% episode-bootstrap interval; it is no longer described as the guarantee.
3. **Perturbation sample fixed.** The test helper now spreads its 1,000 rows across the whole validation array (every episode) instead of taking rows 0-999.
4. **Path hygiene.** The stale `check.log`, `final_run4.log` and `final_run5.log` files that contained absolute home paths were removed. `run.sh` disables the pytest cache and writes bytecode and the Matplotlib cache under the git-ignored `data/t33/`, so the entry point does not try to write outside the task folder.

**Outcome of the fix (bad news included).** The episode-mean loss point estimates on validation range from 0.0384 to 0.0465, below alpha, and every fitted threshold satisfies the calibration correction. The validation 95% Hoeffding upper bounds range from 0.1102 to 0.1185, so the 95% bound is *not* established on this validation split; with 360 validation episodes that interval cannot certify 0.05 unless the mean loss is near zero. The pooled allowed-only diagnostic is 0.0599 (EBM) and 0.0634 (trees) for `buy`, above alpha. Both are reported as misses, not tuned away.

**Not changed, and why.** Features, split seed/fractions, combiner hyperparameters, temperature fitting, the cause map and the three training seeds are untouched, because the escalation was about the statistical unit, not model quality, and re-tuning after seeing validation would be validation selection. The cause map is deliberately not remapped to raise attribution. The shifted diagnostic remains a same-generator check only. Everything was re-run end to end; the numbers above come from that fresh run.

## Round 3 changes

The round-2 reviewer returned REVISE with three required fixes. I fixed them in the reviewer's order of importance and re-ran the whole entry point; every number above comes from that fresh run.

1. **Calibration no longer influences the fitted scorer.** The novelty q90/q99.5 map was fitted on calibration rows and then used to build `X_train`, so the episodes that select the CRC thresholds also shaped the model's feature space. The map is now fitted on training rows only (`NoveltyModel.fit_scaling`). `build.py` records a SHA-256 of `X_train` and saves the train/calibration base features. A new test re-derives the quantile map from training distances, rebuilds `X_train` from train base features alone, matches the stored digest, and shows a corrupted calibration matrix leaves the novelty and drift maps unchanged. Calibration remains used only for the global temperature and the CRC thresholds, which the brief requires.
2. **Latency sample is representative and repeated.** Round 2 took the first lexically sorted validation keys, which were all from `authority_spoof`. The sampler now takes a fixed number of validation episodes per family (three) and runs the whole pass twice. The report prints the pooled p99, the p99 spread across the two passes, and a per-family p99 table, so the number is interpretable next to the run-to-run change the reviewer observed. Wall-clock latency is explicitly not described as deterministic.
3. **The status line no longer says `OVERALL: PASS`.** `run.sh` now prints `BUILD AND TEST STATUS: PASS (pipeline + tests only; risk-bound status is in REPORT.md section 4)`. The pipeline and tests pass, but the validation 95% risk bound still misses alpha in all six class/model cells, and the report says so.

**Outcome after the fix.** The novelty change alters the S0 columns on training rows, so every model number above was regenerated rather than carried over. The validation episode-mean loss point estimates range from 0.0384 to 0.0465 and the worst 95% Hoeffding upper bounds range from 0.1102 to 0.1185. The validation bound is still not established on this split, and the report keeps that miss explicit. The calibrated thresholds, attribution shortfalls and `buy` diagnostic above alpha are unchanged in kind.

**Not changed, and why.** Features, split seed/fractions, combiner hyperparameters, temperature fitting, the cause map and the three training seeds are untouched. The round-2 review was about leakage, timing protocol and a misleading status line, not model quality; re-tuning after seeing validation metrics would be validation selection. The shifted diagnostic is still a same-generator check only. I did not add a separate calibration subset for temperature because the brief asks for one temperature fit on calibration and the novelty leakage is fully removed by fitting its scaling on train.

**Reproducibility check.** I ran the entry point twice, once from scratch and once reusing the feature cache. A recursive comparison of the two `results.json` files found zero differences in every non-latency field; only the wall-clock latency block moved, as expected. Latency is therefore the one non-reproducible quantity here, and it is reported with a within-run repeat spread rather than as a fixed number.
