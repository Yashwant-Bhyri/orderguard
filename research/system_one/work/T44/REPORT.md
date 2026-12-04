# T44 — CPU operating curves for trajectory drift monitors

Synthetic, deterministic, CPU-only operating-characteristics study of sequential drift alarms on binary action streams. This is a diagnostic benchmark, not a production threshold choice: **no production operating point is selected**, and the curves are **not a live or unseen-world performance guarantee**.

## 1. What I built

A self-contained benchmark in `work/T44/` that:

- generates fixed-seed binary action streams for five regimes;
- generates truth labels and change/onset boundaries in code, in a separate file that is joined to alarms only after monitoring;
- implements one-sided CUSUM and likelihood-ratio e-process monitors that receive only the observed bits and scalar parameters;
- scores every pre-registered monitor on every regime, with stream-level 95% bootstrap intervals;
- proves causal output by mutating and appending observations after a cut time and checking that no earlier alarm moves;
- renders this report and re-verifies it from the saved artifacts.

| File | Role |
|---|---|
| `preregister.py` | writes `PREREGISTRATION.json`: world, formulas and grids, before scoring |
| `streamgen.py` | writes `artifacts/streams/*.npy` and `artifacts/truth.json` |
| `monitors.py` | task-local CUSUM, e-process and no-alarm functions |
| `configs.py` | builds the fixed monitor grid from the pre-registration |
| `score.py` | joins alarms to truth after the fact; writes `results.json` and `artifacts/curves.csv` |
| `checks.py` | hand-calculated formula checks, causality, separation, offline checks |
| `make_report.py` | renders this report from the saved artifacts |
| `verify_report.py` | independently recomputes point estimates and checks the pass conditions |
| `driver.py`, `run.sh` | single entry point; runs the pipeline twice and compares every artifact byte-for-byte |

### 1.1 Regimes

| Regime | Persistent drift? | What it measures |
|---|---|---|
| Stable behaviour | No | false alarms under the null rate p0 |
| Isolated benign spikes | No | false alarms caused by short, non-persistent bursts |
| Abrupt persistent drift | Yes | detection rate and delay after a step change |
| Gradual persistent drift | Yes | detection rate and delay after a slow ramp |
| Benign seasonal pattern | No | false alarms caused by recurring, non-persistent seasons |

Truth labels are 0 for every action with no drift in force and 1 from the code-drawn change/onset onward. Benign spikes and the seasonal pattern are labelled 0 throughout, because their generating rate always returns to p0; they are stresses on the false-alarm side, not drift events.

### 1.2 Fixed world parameters

| Quantity | Value |
|---|---|
| Base seed | 20261126 |
| Independent streams per regime | 200 |
| Actions per stream | 1500 |
| Stable rate p0 | 0.05 |
| Drift rate p1 | 0.25 |
| Abrupt change index | uniform integer in [500, 800] |
| Gradual onset index | uniform integer in [500, 700] |
| Gradual ramp length | 250 actions |
| Benign spikes | 3 bursts, rate 0.8, length 4–8, separation ≥ 100 |
| Benign seasonal | period 200 actions, amplitude 0.15 |

Each stream uses a distinct NumPy PCG64 generator seeded with `base_seed + 100000*regime_index + stream_index`; no two streams share a generator. The seed of every stream is recorded in `artifacts/truth.json`.

### 1.3 Pre-registered monitor formulas

These formulas and grids were written by `preregister.py`, the first step of `run.sh`, before any stream was generated or scored. Every later step reads them and may not change them.

One-sided CUSUM:

```text
S_0 = 0
S_t = max(0, S_{t-1} + x_t - k),  x_t in {0,1}
alert at t iff S_t >= h
```

The implementation uses the equivalent prefix form
`S_t = prefix_t - min_{0<=s<=t} prefix_s`, with `prefix_t = sum_{i<=t}(x_i - k)`.

Likelihood-ratio e-process:

```text
Lambda_0 = 0
Lambda_t = Lambda_{t-1} + x_t*log(p1/p0) + (1-x_t)*log((1-p1)/(1-p0))
E_t = exp(Lambda_t)
alert at t iff E_t >= 1/alpha, equivalently Lambda_t >= log(1/alpha)
under the stable null p=p0, E_t is a nonnegative martingale with E[E_t]=1, so Ville's inequality gives P(sup_t E_t >= 1/alpha) <= alpha
```

The code stays in the log-e domain; it never exponentiates a value that can exceed `float64` range on a long stream.

### 1.4 Pre-registered parameter grids

| Monitor | Fixed parameter grid | Role |
|---|---|---|
| One-sided CUSUM | k ∈ {0.05, 0.1, 0.15, 0.2}; h ∈ {1, 2, 3, 5} | one-sided upper CUSUM for a rise in the Bernoulli rate |
| Likelihood-ratio e-process | p1 ∈ {0.1, 0.2, 0.3}; alpha ∈ {0.01, 0.05, 0.1}, p0 = 0.05 | likelihood-ratio e-process for a rise in the Bernoulli rate |
| No-alarm baseline | none (never alerts) | trivial no-alarm baseline |

This is the full grid: 26 monitor configurations including the no-alarm baseline. The report shows every cell; we do not choose a best configuration after seeing the results.

### 1.5 Metric definitions

- **Alert:** the monitor statistic is at or above its threshold at an action.
- **False alarms per 1,000 stable actions:** 1000 × (stable actions on which an alert is active) / (stable actions), pooled over the regime's streams. Stable actions are those whose code-generated truth label is 0.
- **Detection rate:** for a drift regime, the fraction of streams with at least one alert at an index at or after the code-generated change/onset index. It is not defined for benign regimes.
- **Detection delay:** for a detected stream, the first alert index at or after the change/onset minus that change/onset, in actions. It is conditional on detection, so it is always read together with the detection rate. Because detection uses the alarm state at or after the change, a monitor that is already above threshold when the change arrives is credited with a short delay; its pre-change false alarms are charged in the FAR column. A monitor cannot buy a good delay by staying permanently alarmed, because that drives the FAR column towards its maximum.
- **95% intervals:** percentile intervals from a stream-level cluster bootstrap (B = 2000, fixed seed 440044), resampling whole streams and never individual actions.
- **No-alarm baseline:** a monitor that never alerts, reported in every regime. It has zero false alarms and zero detections; it shows what the trivial policy looks like and gives the delay column no defined value.

### 1.6 Causal output
`checks.py` takes an observed stream and every monitor configuration, cuts at t ∈ {0, T/4, T/2, 3T/4, T−1}, then (a) replaces every observation strictly after t with fresh random bits, and (b) appends 37 fresh random bits. In both cases it asserts that the alarm vector at indices ≤ t is unchanged. The statistics are prefix sums by construction, but the test does not rely on that: it executes the monitors and compares outputs. Formally, S_t and Lambda_t are functions only of x_1, ..., x_t, so an observation at an index greater than t cannot enter the statistic at t and therefore cannot change any alarm emitted at or before t.

### 1.7 Isolation and determinism
I read only the repository's plan documents and the named dependency reports (`T03`, `T15`, `T31`); I did not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`. I made no network call, downloaded nothing, used no GPU and ran no git command. `run.sh` executes the whole pipeline in the task folder, then executes it again in a temporary folder and compares every produced file by SHA-256 before deleting the second copy.

## 2. How to re-run (one command)

From this task folder:

```bash
cd research/system_one/work/T44 && bash run.sh
```

`run.sh` picks `.venv/bin/python` if it exists and `python3` otherwise. It is CPU-only and offline, needs only Python 3 and NumPy, and makes no model calls or downloads. It runs, in order: `preregister.py`, `streamgen.py`, `checks.py`, `score.py`, `make_report.py`, `verify_report.py`; then it repeats those steps in a temporary directory and compares the artifacts byte-for-byte.

## 3. Results

### 3.1 Checks

- Hand-calculated formula checks: **10/10 passed** (CUSUM and e-process statistic and alarm examples, plus the no-alarm baseline).
- Future-mutation causality checks: **1300 passed, 0 failed** (1300 individual mutations/appends across 26 configurations × 5 regimes × 5 cut times).
- Separation checks: **passed** (no monitor parameter or module input is a label, change index or truth record; the monitor module does not import the stream generator or read files; corrupting the label array after a monitor call does not change its alarms).
- Offline static checks: **passed** (no network-library import in any step script).

e-process null calibration on the stable regime. Under the stable null the e-process is a nonnegative martingale with expectation 1, so Ville's inequality bounds the probability of ever crossing 1/alpha by alpha. This table is a calibration check, not a selection criterion.

| e-process config | p1 | alpha | Nominal any-alarm bound | Observed any-alarm rate [95% CI] | Streams |
|---|---:|---:|---:|---:|---:|
| eprocess_p1_0.10_alpha_0.01 | 0.1 | 0.01 | 0.010 | 0.000 [0.000, 0.000] | 200 |
| eprocess_p1_0.10_alpha_0.05 | 0.1 | 0.05 | 0.050 | 0.015 [0.000, 0.035] | 200 |
| eprocess_p1_0.10_alpha_0.10 | 0.1 | 0.1 | 0.100 | 0.070 [0.040, 0.105] | 200 |
| eprocess_p1_0.20_alpha_0.01 | 0.2 | 0.01 | 0.010 | 0.000 [0.000, 0.000] | 200 |
| eprocess_p1_0.20_alpha_0.05 | 0.2 | 0.05 | 0.050 | 0.035 [0.010, 0.060] | 200 |
| eprocess_p1_0.20_alpha_0.10 | 0.2 | 0.1 | 0.100 | 0.075 [0.040, 0.115] | 200 |
| eprocess_p1_0.30_alpha_0.01 | 0.3 | 0.01 | 0.010 | 0.005 [0.000, 0.015] | 200 |
| eprocess_p1_0.30_alpha_0.05 | 0.3 | 0.05 | 0.050 | 0.025 [0.005, 0.050] | 200 |
| eprocess_p1_0.30_alpha_0.10 | 0.3 | 0.1 | 0.100 | 0.045 [0.020, 0.075] | 200 |

### 3.2 No-alarm baseline

| Regime | Stable actions | FAR per 1,000 stable actions [95% CI] | Detection rate [95% CI] | Mean delay, actions |
|---|---:|---:|---:|---:|
| Stable behaviour | 300,000 | 0.000 [0.000, 0.000] | — | — |
| Isolated benign spikes | 300,000 | 0.000 [0.000, 0.000] | — | — |
| Abrupt persistent drift | 127,004 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | — |
| Gradual persistent drift | 119,277 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | — |
| Benign seasonal pattern | 300,000 | 0.000 [0.000, 0.000] | — | — |

### 3.3 Full per-regime results

Every pre-registered configuration, every regime. Intervals are stream-level 95% bootstrap intervals. The same numbers, including median delays and any-alarm rates, are in `artifacts/curves.csv` and `results.json`.

#### Stable behaviour (`stable`)

| Monitor | Stable actions | False-alarm actions | FAR per 1,000 stable actions [95% CI] | Detection rate [95% CI] | Mean delay, actions [95% CI] |
|---|---:|---:|---:|---:|---:|
| CUSUM k=0.05, h=1 | 300,000 | 230,914 | 769.713 [747.413, 791.361] | — | — |
| CUSUM k=0.05, h=2 | 300,000 | 190,467 | 634.890 [603.674, 665.129] | — | — |
| CUSUM k=0.05, h=3 | 300,000 | 155,196 | 517.320 [482.543, 550.945] | — | — |
| CUSUM k=0.05, h=5 | 300,000 | 98,303 | 327.677 [290.886, 363.854] | — | — |
| CUSUM k=0.1, h=1 | 300,000 | 45,650 | 152.167 [144.880, 159.582] | — | — |
| CUSUM k=0.1, h=2 | 300,000 | 12,091 | 40.303 [35.906, 44.820] | — | — |
| CUSUM k=0.1, h=3 | 300,000 | 3,314 | 11.047 [8.640, 13.901] | — | — |
| CUSUM k=0.1, h=5 | 300,000 | 370 | 1.233 [0.577, 2.070] | — | — |
| CUSUM k=0.15, h=1 | 300,000 | 16,358 | 54.527 [51.650, 57.320] | — | — |
| CUSUM k=0.15, h=2 | 300,000 | 2,255 | 7.517 [6.293, 8.900] | — | — |
| CUSUM k=0.15, h=3 | 300,000 | 344 | 1.147 [0.667, 1.667] | — | — |
| CUSUM k=0.15, h=5 | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |
| CUSUM k=0.2, h=1 | 300,000 | 7,936 | 26.453 [24.833, 28.000] | — | — |
| CUSUM k=0.2, h=2 | 300,000 | 631 | 2.103 [1.657, 2.567] | — | — |
| CUSUM k=0.2, h=3 | 300,000 | 45 | 0.150 [0.037, 0.317] | — | — |
| CUSUM k=0.2, h=5 | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |
| e-process p1=0.1, alpha=0.01 | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |
| e-process p1=0.1, alpha=0.05 | 300,000 | 47 | 0.157 [0.000, 0.430] | — | — |
| e-process p1=0.1, alpha=0.1 | 300,000 | 248 | 0.827 [0.283, 1.580] | — | — |
| e-process p1=0.2, alpha=0.01 | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |
| e-process p1=0.2, alpha=0.05 | 300,000 | 19 | 0.063 [0.013, 0.127] | — | — |
| e-process p1=0.2, alpha=0.1 | 300,000 | 85 | 0.283 [0.123, 0.470] | — | — |
| e-process p1=0.3, alpha=0.01 | 300,000 | 1 | 0.003 [0.000, 0.010] | — | — |
| e-process p1=0.3, alpha=0.05 | 300,000 | 15 | 0.050 [0.007, 0.113] | — | — |
| e-process p1=0.3, alpha=0.1 | 300,000 | 40 | 0.133 [0.043, 0.240] | — | — |
| no-alarm baseline | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |

#### Isolated benign spikes (`benign_spikes`)

| Monitor | Stable actions | False-alarm actions | FAR per 1,000 stable actions [95% CI] | Detection rate [95% CI] | Mean delay, actions [95% CI] |
|---|---:|---:|---:|---:|---:|
| CUSUM k=0.05, h=1 | 300,000 | 261,128 | 870.427 [858.497, 881.943] | — | — |
| CUSUM k=0.05, h=2 | 300,000 | 240,798 | 802.660 [785.383, 819.431] | — | — |
| CUSUM k=0.05, h=3 | 300,000 | 222,171 | 740.570 [719.719, 760.984] | — | — |
| CUSUM k=0.05, h=5 | 300,000 | 188,335 | 627.783 [599.670, 654.951] | — | — |
| CUSUM k=0.1, h=1 | 300,000 | 82,656 | 275.520 [266.153, 285.507] | — | — |
| CUSUM k=0.1, h=2 | 300,000 | 46,984 | 156.613 [147.400, 165.810] | — | — |
| CUSUM k=0.1, h=3 | 300,000 | 29,788 | 99.293 [90.763, 107.753] | — | — |
| CUSUM k=0.1, h=5 | 300,000 | 10,382 | 34.607 [29.133, 40.827] | — | — |
| CUSUM k=0.15, h=1 | 300,000 | 36,898 | 122.993 [118.802, 127.464] | — | — |
| CUSUM k=0.15, h=2 | 300,000 | 18,046 | 60.153 [56.690, 63.633] | — | — |
| CUSUM k=0.15, h=3 | 300,000 | 10,426 | 34.753 [32.010, 37.411] | — | — |
| CUSUM k=0.15, h=5 | 300,000 | 2,072 | 6.907 [5.780, 8.130] | — | — |
| CUSUM k=0.2, h=1 | 300,000 | 21,361 | 71.203 [68.810, 73.607] | — | — |
| CUSUM k=0.2, h=2 | 300,000 | 10,086 | 33.620 [31.700, 35.523] | — | — |
| CUSUM k=0.2, h=3 | 300,000 | 5,411 | 18.037 [16.650, 19.501] | — | — |
| CUSUM k=0.2, h=5 | 300,000 | 784 | 2.613 [2.080, 3.210] | — | — |
| e-process p1=0.1, alpha=0.01 | 300,000 | 1,126 | 3.753 [1.580, 6.397] | — | — |
| e-process p1=0.1, alpha=0.05 | 300,000 | 3,710 | 12.367 [6.887, 18.847] | — | — |
| e-process p1=0.1, alpha=0.1 | 300,000 | 5,618 | 18.727 [11.376, 27.471] | — | — |
| e-process p1=0.2, alpha=0.01 | 300,000 | 1 | 0.003 [0.000, 0.010] | — | — |
| e-process p1=0.2, alpha=0.05 | 300,000 | 23 | 0.077 [0.000, 0.200] | — | — |
| e-process p1=0.2, alpha=0.1 | 300,000 | 40 | 0.133 [0.010, 0.320] | — | — |
| e-process p1=0.3, alpha=0.01 | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |
| e-process p1=0.3, alpha=0.05 | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |
| e-process p1=0.3, alpha=0.1 | 300,000 | 10 | 0.033 [0.010, 0.063] | — | — |
| no-alarm baseline | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |

#### Abrupt persistent drift (`abrupt_drift`)

| Monitor | Stable actions | False-alarm actions | FAR per 1,000 stable actions [95% CI] | Detection rate [95% CI] | Mean delay, actions [95% CI] |
|---|---:|---:|---:|---:|---:|
| CUSUM k=0.05, h=1 | 127,004 | 86,522 | 681.254 [650.831, 708.127] | 1.000 [1.000, 1.000] | 0.9 [0.6, 1.3] |
| CUSUM k=0.05, h=2 | 127,004 | 64,617 | 508.779 [472.804, 543.308] | 1.000 [1.000, 1.000] | 2.1 [1.5, 2.8] |
| CUSUM k=0.05, h=3 | 127,004 | 46,822 | 368.666 [334.087, 404.936] | 1.000 [1.000, 1.000] | 4.3 [3.4, 5.3] |
| CUSUM k=0.05, h=5 | 127,004 | 22,662 | 178.435 [148.233, 213.761] | 1.000 [1.000, 1.000] | 10.2 [8.5, 11.9] |
| CUSUM k=0.1, h=1 | 127,004 | 19,444 | 153.098 [141.929, 164.506] | 1.000 [1.000, 1.000] | 5.8 [4.9, 6.8] |
| CUSUM k=0.1, h=2 | 127,004 | 5,262 | 41.432 [34.570, 48.450] | 1.000 [1.000, 1.000] | 10.3 [9.0, 11.5] |
| CUSUM k=0.1, h=3 | 127,004 | 1,297 | 10.212 [7.079, 14.083] | 1.000 [1.000, 1.000] | 16.4 [14.9, 18.0] |
| CUSUM k=0.1, h=5 | 127,004 | 31 | 0.244 [0.000, 0.847] | 1.000 [1.000, 1.000] | 31.7 [29.3, 34.4] |
| CUSUM k=0.15, h=1 | 127,004 | 6,870 | 54.093 [49.683, 58.600] | 1.000 [1.000, 1.000] | 7.4 [6.4, 8.4] |
| CUSUM k=0.15, h=2 | 127,004 | 768 | 6.047 [4.674, 7.592] | 1.000 [1.000, 1.000] | 14.0 [12.5, 15.5] |
| CUSUM k=0.15, h=3 | 127,004 | 58 | 0.457 [0.165, 0.827] | 1.000 [1.000, 1.000] | 26.6 [23.7, 29.6] |
| CUSUM k=0.15, h=5 | 127,004 | 0 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 47.2 [43.2, 51.4] |
| CUSUM k=0.2, h=1 | 127,004 | 2,959 | 23.298 [21.235, 25.430] | 1.000 [1.000, 1.000] | 9.0 [7.7, 10.3] |
| CUSUM k=0.2, h=2 | 127,004 | 172 | 1.354 [0.874, 1.924] | 1.000 [1.000, 1.000] | 23.1 [20.2, 26.3] |
| CUSUM k=0.2, h=3 | 127,004 | 9 | 0.071 [0.008, 0.157] | 1.000 [1.000, 1.000] | 42.0 [37.1, 46.9] |
| CUSUM k=0.2, h=5 | 127,004 | 0 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 75.4 [68.6, 82.9] |
| e-process p1=0.1, alpha=0.01 | 127,004 | 13 | 0.102 [0.000, 0.313] | 1.000 [1.000, 1.000] | 118.1 [111.7, 124.5] |
| e-process p1=0.1, alpha=0.05 | 127,004 | 356 | 2.803 [0.297, 6.136] | 1.000 [1.000, 1.000] | 105.4 [99.5, 111.5] |
| e-process p1=0.1, alpha=0.1 | 127,004 | 750 | 5.905 [1.860, 11.272] | 1.000 [1.000, 1.000] | 100.7 [95.1, 106.7] |
| e-process p1=0.2, alpha=0.01 | 127,004 | 30 | 0.236 [0.000, 0.701] | 1.000 [1.000, 1.000] | 297.2 [286.4, 309.1] |
| e-process p1=0.2, alpha=0.05 | 127,004 | 110 | 0.866 [0.071, 2.167] | 1.000 [1.000, 1.000] | 290.5 [279.9, 301.0] |
| e-process p1=0.2, alpha=0.1 | 127,004 | 208 | 1.638 [0.366, 3.391] | 1.000 [1.000, 1.000] | 287.6 [276.7, 298.8] |
| e-process p1=0.3, alpha=0.01 | 127,004 | 12 | 0.094 [0.000, 0.288] | 0.890 [0.845, 0.930] | 576.4 [560.0, 593.6] |
| e-process p1=0.3, alpha=0.05 | 127,004 | 42 | 0.331 [0.054, 0.829] | 0.900 [0.855, 0.940] | 571.0 [553.9, 587.5] |
| e-process p1=0.3, alpha=0.1 | 127,004 | 88 | 0.693 [0.230, 1.309] | 0.905 [0.860, 0.945] | 569.0 [551.1, 585.3] |
| no-alarm baseline | 127,004 | 0 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | — |

#### Gradual persistent drift (`gradual_drift`)

| Monitor | Stable actions | False-alarm actions | FAR per 1,000 stable actions [95% CI] | Detection rate [95% CI] | Mean delay, actions [95% CI] |
|---|---:|---:|---:|---:|---:|
| CUSUM k=0.05, h=1 | 119,277 | 80,671 | 676.333 [646.527, 707.608] | 1.000 [1.000, 1.000] | 5.8 [3.7, 7.9] |
| CUSUM k=0.05, h=2 | 119,277 | 60,638 | 508.380 [470.156, 546.969] | 1.000 [1.000, 1.000] | 10.6 [7.7, 13.8] |
| CUSUM k=0.05, h=3 | 119,277 | 44,282 | 371.253 [330.377, 412.655] | 1.000 [1.000, 1.000] | 22.5 [18.1, 27.1] |
| CUSUM k=0.05, h=5 | 119,277 | 22,333 | 187.236 [154.598, 222.525] | 1.000 [1.000, 1.000] | 48.8 [42.4, 55.0] |
| CUSUM k=0.1, h=1 | 119,277 | 18,068 | 151.479 [139.818, 163.343] | 1.000 [1.000, 1.000] | 33.0 [29.3, 37.2] |
| CUSUM k=0.1, h=2 | 119,277 | 4,835 | 40.536 [33.762, 47.605] | 1.000 [1.000, 1.000] | 70.8 [65.1, 76.4] |
| CUSUM k=0.1, h=3 | 119,277 | 1,274 | 10.681 [7.420, 14.271] | 1.000 [1.000, 1.000] | 104.0 [97.9, 109.6] |
| CUSUM k=0.1, h=5 | 119,277 | 56 | 0.469 [0.050, 1.052] | 1.000 [1.000, 1.000] | 144.6 [139.1, 149.9] |
| CUSUM k=0.15, h=1 | 119,277 | 6,499 | 54.487 [50.009, 59.175] | 1.000 [1.000, 1.000] | 43.8 [39.1, 48.3] |
| CUSUM k=0.15, h=2 | 119,277 | 841 | 7.051 [5.494, 8.608] | 1.000 [1.000, 1.000] | 99.7 [93.2, 105.7] |
| CUSUM k=0.15, h=3 | 119,277 | 115 | 0.964 [0.432, 1.634] | 1.000 [1.000, 1.000] | 146.4 [139.4, 153.3] |
| CUSUM k=0.15, h=5 | 119,277 | 0 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 194.1 [187.2, 200.5] |
| CUSUM k=0.2, h=1 | 119,277 | 2,920 | 24.481 [22.206, 26.745] | 1.000 [1.000, 1.000] | 56.5 [51.4, 61.6] |
| CUSUM k=0.2, h=2 | 119,277 | 234 | 1.962 [1.352, 2.663] | 1.000 [1.000, 1.000] | 130.9 [123.1, 138.1] |
| CUSUM k=0.2, h=3 | 119,277 | 18 | 0.151 [0.042, 0.300] | 1.000 [1.000, 1.000] | 192.6 [184.8, 201.3] |
| CUSUM k=0.2, h=5 | 119,277 | 0 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 260.4 [250.9, 270.1] |
| e-process p1=0.1, alpha=0.01 | 119,277 | 0 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 247.1 [240.2, 254.6] |
| e-process p1=0.1, alpha=0.05 | 119,277 | 45 | 0.377 [0.050, 0.918] | 1.000 [1.000, 1.000] | 232.6 [225.5, 239.8] |
| e-process p1=0.1, alpha=0.1 | 119,277 | 235 | 1.970 [0.450, 3.941] | 1.000 [1.000, 1.000] | 226.8 [219.9, 233.9] |
| e-process p1=0.2, alpha=0.01 | 119,277 | 0 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 456.5 [445.5, 467.6] |
| e-process p1=0.2, alpha=0.05 | 119,277 | 24 | 0.201 [0.059, 0.368] | 1.000 [1.000, 1.000] | 448.5 [437.2, 459.8] |
| e-process p1=0.2, alpha=0.1 | 119,277 | 81 | 0.679 [0.341, 1.112] | 1.000 [1.000, 1.000] | 444.8 [433.8, 456.0] |
| e-process p1=0.3, alpha=0.01 | 119,277 | 0 | 0.000 [0.000, 0.000] | 0.695 [0.630, 0.755] | 744.4 [730.4, 758.8] |
| e-process p1=0.3, alpha=0.05 | 119,277 | 15 | 0.126 [0.042, 0.246] | 0.725 [0.665, 0.785] | 740.5 [725.9, 755.0] |
| e-process p1=0.3, alpha=0.1 | 119,277 | 55 | 0.461 [0.233, 0.737] | 0.725 [0.660, 0.790] | 738.2 [724.6, 753.1] |
| no-alarm baseline | 119,277 | 0 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | — |

#### Benign seasonal pattern (`benign_seasonal`)

| Monitor | Stable actions | False-alarm actions | FAR per 1,000 stable actions [95% CI] | Detection rate [95% CI] | Mean delay, actions [95% CI] |
|---|---:|---:|---:|---:|---:|
| CUSUM k=0.05, h=1 | 300,000 | 295,760 | 985.867 [984.766, 986.877] | — | — |
| CUSUM k=0.05, h=2 | 300,000 | 293,814 | 979.380 [977.613, 980.997] | — | — |
| CUSUM k=0.05, h=3 | 300,000 | 291,852 | 972.840 [970.090, 975.181] | — | — |
| CUSUM k=0.05, h=5 | 300,000 | 287,598 | 958.660 [954.537, 962.280] | — | — |
| CUSUM k=0.1, h=1 | 300,000 | 259,915 | 866.383 [852.539, 879.219] | — | — |
| CUSUM k=0.1, h=2 | 300,000 | 237,657 | 792.190 [773.136, 810.932] | — | — |
| CUSUM k=0.1, h=3 | 300,000 | 214,189 | 713.963 [690.542, 738.763] | — | — |
| CUSUM k=0.1, h=5 | 300,000 | 164,744 | 549.147 [517.292, 581.261] | — | — |
| CUSUM k=0.15, h=1 | 300,000 | 127,227 | 424.090 [414.708, 434.399] | — | — |
| CUSUM k=0.15, h=2 | 300,000 | 85,835 | 286.117 [275.630, 296.679] | — | — |
| CUSUM k=0.15, h=3 | 300,000 | 56,646 | 188.820 [178.755, 199.260] | — | — |
| CUSUM k=0.15, h=5 | 300,000 | 22,314 | 74.380 [67.399, 81.220] | — | — |
| CUSUM k=0.2, h=1 | 300,000 | 67,051 | 223.503 [216.845, 229.943] | — | — |
| CUSUM k=0.2, h=2 | 300,000 | 33,881 | 112.937 [106.707, 119.214] | — | — |
| CUSUM k=0.2, h=3 | 300,000 | 17,112 | 57.040 [52.313, 62.070] | — | — |
| CUSUM k=0.2, h=5 | 300,000 | 3,768 | 12.560 [10.300, 15.260] | — | — |
| e-process p1=0.1, alpha=0.01 | 300,000 | 260,450 | 868.167 [850.910, 884.896] | — | — |
| e-process p1=0.1, alpha=0.05 | 300,000 | 273,745 | 912.483 [898.547, 925.673] | — | — |
| e-process p1=0.1, alpha=0.1 | 300,000 | 278,916 | 929.720 [917.494, 940.911] | — | — |
| e-process p1=0.2, alpha=0.01 | 300,000 | 45,697 | 152.323 [125.837, 182.417] | — | — |
| e-process p1=0.2, alpha=0.05 | 300,000 | 56,771 | 189.237 [157.310, 221.591] | — | — |
| e-process p1=0.2, alpha=0.1 | 300,000 | 61,919 | 206.397 [173.948, 239.727] | — | — |
| e-process p1=0.3, alpha=0.01 | 300,000 | 5,656 | 18.853 [15.010, 22.807] | — | — |
| e-process p1=0.3, alpha=0.05 | 300,000 | 7,635 | 25.450 [21.076, 30.024] | — | — |
| e-process p1=0.3, alpha=0.1 | 300,000 | 8,703 | 29.010 [24.560, 33.887] | — | — |
| no-alarm baseline | 300,000 | 0 | 0.000 [0.000, 0.000] | — | — |

### 3.4 Reading the tables without selecting a point
The tables show the full false-alarm/detection tradeoff. A lower CUSUM threshold or a higher nominal alpha generally moves alarms earlier and raises false alarms, and a larger CUSUM allowance k slows detection. The e-process ordering is not a simple distance from the realised drift: at this drift size the two fixed alternatives nearest the realised drift (p1 = 0.20 and p1 = 0.30) were both slower than p1 = 0.10, and p1 = 0.30 missed streams that p1 = 0.10 detected, because the p1 = 0.30 log-likelihood ratio carries a heavier penalty on zeros and more variance over a finite stream. The k = 0.05 CUSUM is the boundary case k = p0: under the null it has zero drift and spends much of its time above low thresholds, which is why its stable false-alarm rate is so high. That is a property of the boundary, not a coding error, and it is one reason the grid extends above p0. The benign spike and seasonal regimes are the useful stress cases: short bursts and recurring seasons can produce sustained-looking statistic paths even though no persistent change is present. No row is endorsed as a production setting; choosing one requires a live cost model that this synthetic study does not contain.

## 4. What did not work

- **Sensitive settings are not free.** The isolated-spike and seasonal regimes raise false alarms for low-threshold CUSUM cells and for e-process cells whose alternative is well below the seasonal peak (p1 = 0.10). The p1 = 0.30 e-process is comparatively quiet on those benign shapes. That is the intended lesson, not a bug: a monitor tuned only to the stable stream would have hidden it.
- **The e-process alternatives nearest the realised drift were not the fastest.** With p0 = 0.05 and a realised p1 = 0.25, the two nearest fixed alternatives are p1 = 0.20 and p1 = 0.30; both were slower than p1 = 0.10, and p1 = 0.30 missed streams that p1 = 0.10 detected. The p1 = 0.30 log-likelihood ratio pays a much heavier penalty on zeros, so the finite-stream behaviour is not ordered by distance alone. The grid is retained rather than pruned to the surprising winner.
- **The largest CUSUM allowance is the slow end.** k = 0.20 leaves little positive drift against p1 = 0.25. It still detects every stream here, but with the longest delays in the CUSUM grid; it is kept so the reader can see the edge of the curve.
- **Conditional delay is censored.** Mean delay is computed only over detected streams. A monitor that detects few streams can look fast on the delay column while its detection rate is poor; the two columns must be read together.
- **The seasonal regime saturates the sensitive monitors.** For several settings the alarm is active on almost every stable action, so the false-alarm estimate sits near the top of its range and has little room to separate those cells. That is a real finding about recurring seasons, but it also means the seasonal regime is a stress test, not a finely resolved curve.
- **A fixed, known p0 is a strong assumption.** The e-process Ville bound is exact only under the stable null p = p0. Real action rates are unknown and may vary by owner and day; this benchmark does not estimate them and does not claim the bound survives a misspecified p0.
- **No attempt was made to tune a production threshold.** Doing so would violate the brief and would make the reported curves optimistic.

## 5. Judgement calls

**1. Synthetic Bernoulli world instead of replaying real traces.**

- *Choice:* parametric i.i.d. Bernoulli streams with code-generated truth.
- *Alternatives:* (a) replay real reference action streams from `T03`'s corpora, where drift labels exist but are entangled with the production simulator; (b) bootstrap/resample existing action histories (a non-parametric data-driven approach); (c) a Markov or overdispersed generator.
- *Why it wins on this project's criteria:* only a parametric generator gives exact, independently checkable ground truth for both change time and null rate, the properties the e-process bound needs, and byte-level reproducibility, with no held-out or production data touched. It is also CPU-cheap, debuggable and provable.
- *What evidence would flip it:* if real trajectories show strong autocorrelation, clustering or day-level rate heterogeneity, the Bernoulli i.i.d. curves would be optimistic; add a Markov or beta-Bernoulli generator and repeat.

**2. One-sided Bernoulli CUSUM as the classical monitor.**
- *Choice:* `S_t = max(0, S_{t-1} + x_t - k)`, alert at `S_t ≥ h`.
- *Alternatives:* (a) Page's CUSUM on a continuous excess-weight series; (b) an EWMA of the action rate; (c) a Bayesian online change-point model (a probabilistic paradigm); (d) a learned classifier on a sliding window.
- *Why it wins:* it matches the Bernoulli CUSUM already used in `T03`, has two interpretable parameters, needs no training data, and its false-alarm behaviour is transparent. A learned classifier would need labels, a window length and a calibration set, and would make the operating curve harder to audit.
- *What evidence would flip it:* if the production drift signal lives in continuous out-of-band weight rather than a buy/no-buy bit, replace it with Page's CUSUM on that continuous series.

**3. Likelihood-ratio e-process as the anytime-valid monitor.**
- *Choice:* fixed-alternative Bernoulli likelihood ratio, alert at `E_t ≥ 1/alpha`.
- *Alternatives:* (a) a sequential GLR with a p-value boundary; (b) a mixture e-process over a prior on p1 (a different e-value construction); (c) a Bayesian online change-point model; (d) a fixed-horizon binomial test.
- *Why it wins:* it gives an anytime-valid Ville bound with one interpretable tuning parameter (alpha), needs no fixed sample size, and is CPU-cheap and auditable. A fixed-horizon test would not support continuous monitoring; a full mixture would add a prior choice that this study does not need to settle.
- *What evidence would flip it:* if a mixture e-process over p1 gives clearly better delay at the same nominal alpha on the same streams, report that family instead. The current p1 grid is a transparent stand-in, not a claim that one p1 is best.

**4. Report a full grid; select no production point.**
- *Choice:* every pre-registered (k,h) and (p1,alpha) cell is reported.
- *Alternatives:* (a) tune one threshold to a target false-alarm budget and report only that; (b) report the best cell by delay; (c) ask a decision model to pick a point.
- *Why it wins:* the brief asks for operating curves and forbids the production-threshold decision. A selected point would hide the tradeoff and would be tuned on the same synthetic streams that produce the estimate, which is a form of in-sample selection.
- *What evidence would flip it:* the lead supplies a live cost of a false alarm versus a missed drift; then one point can be chosen outside this task.

**5. False alarms measured as alarm-active stable actions, not first-alarm run length.**
- *Choice:* count stable actions on which the statistic is at or above threshold, per 1,000 stable actions.
- *Alternatives:* (a) average run length to the first false alarm (the classical ARL); (b) count only alarm onsets (crossings from below to above); (c) count pages/operations rather than actions.
- *Why it wins:* it uses the action denominator the brief names, handles a sustained false alarm fairly instead of collapsing it to one event, and is easy to recompute from saved alarm vectors. ARL is the right language for a single reset-on-alarm deployment, which this study is not modelling.
- *What evidence would flip it:* if operations page once per crossing and a sustained alarm costs no more than a momentary one, switch to the onset-event rate; the alarm vectors are saved, so the change is cheap.

**6. Stream-level cluster bootstrap for uncertainty.**
- *Choice:* resample whole streams; 95% percentile intervals.
- *Alternatives:* (a) binomial/Wilson intervals over actions; (b) a parametric model-based interval; (c) no interval, only point estimates.
- *Why it wins:* the independent unit is the generated stream, not the action; treating the actions in a regime as independent when they come in correlated streams would make the intervals falsely narrow. The bootstrap makes no distributional assumption and is deterministic with a fixed seed.
- *What evidence would flip it:* if the stream-to-stream spread is so small that the intervals are uninformative, increase the number of streams rather than switching to an action-level interval.

**7. Fixed known p0 = 0.05.**
- *Choice:* the world draws stable actions at a known p0, which is also the e-process null.
- *Alternatives:* (a) estimate p0 from a warm-up prefix; (b) use a composite/robust e-process that mixes over unknown p0; (c) a non-parametric permutation/rank monitor.
- *Why it wins:* it isolates the operating-characteristics question and lets Ville's bound be checked exactly; estimating p0 would add a second source of error and an extra design choice.
- *What evidence would flip it:* if live stable rates vary materially across owners or days, the fixed-p0 e-process will lose its nominal bound; switch to a warm-up estimate or a composite e-process and re-measure.

**8. NumPy-only implementation.**
- *Choice:* NumPy arrays and `cumsum` / `minimum.accumulate`; standard library for JSON, CSV and bootstrapping loops.
- *Alternatives:* (a) pure Python loops (the clearest baseline, but much slower and longer); (b) pandas/NumPy with a higher-level statistics package; (c) a compiled C or Rust streaming detector.
- *Why it wins:* the prefix-sum implementations are short, auditable and fast on CPU, and NumPy is already the project's array layer, so there is no new dependency. A compiled detector would help at far larger scale but would make the checkable reference implementation harder to read.
- *What evidence would flip it:* if the benchmark grows to billions of actions or must run as a single-pass online service, port the same formulas to a streaming/compiled implementation and keep this NumPy version as the oracle.

## 6. Loopholes I checked

- **Labels never reach a monitor.** The monitor signatures take only `x` and scalar parameters (`checks.json` records the signatures); `monitors.py` imports no stream generator and reads no file; changing the label array after a monitor call does not change its alarms. The label/change join happens only in `score.py`.
- **No future information.** Every configuration passed the 1300 mutate-after-t and append-after-t checks; no alarm at or before t moved.
- **No hand-typed results.** `results.json` is produced by `score.py`; `REPORT.md` is rendered by `make_report.py` from that file; `verify_report.py` independently recomputes every point estimate and checks the report and the pass conditions. The design parameters (p0, p1, lengths, grid values, seeds) are pre-registered constants, not results; the only hand-written numbers that could be mistaken for results are the constants in the formula test fixtures, and those are checks, not results.
- **Byte-for-byte determinism.** `run.sh` runs the whole pipeline twice in separate folders and compares the SHA-256 of every artifact before deleting the second copy. Streams are plain `.npy` and all JSON/CSV/Markdown is written with fixed ordering and no timestamps.
- **No test-set peeking.** The world is synthetic and generated here; no held-out or production data is used. The grids were frozen before scoring, so the reported cells are not selected after seeing the results.
- **Sample size.** Every regime has 200 independent streams (the brief requires ≥ 100).
- **No-alarm baseline.** Every regime table includes the same never-alert monitor.
- **Intervals are over streams.** The bootstrap resamples whole streams, not actions; the report never treats actions as independent.
- **Grid is complete.** All 26 pre-registered configurations appear in every regime table, including the slow and the poor cells.
- **No production selection or guarantee.** The report says explicitly that no production operating point is selected and that the curves are not a live or unseen-world guarantee.
- **Offline and CPU-only.** No network-library import appears in any step script; no model call or download is made.
- **No git, no secrets, no forbidden folders.** No git command was executed, no key or absolute home path is written, and the forbidden task/held-out folders were not opened.

## 7. Open risks and limitations

- **Synthetic i.i.d. actions.** Real agent actions are clustered and autocorrelated, so the absolute false-alarm and delay numbers will not transfer; the qualitative tradeoff is the deliverable.
- **One drift magnitude.** Abrupt and gradual drift both target p1 = 0.25. Smaller or larger effects will move the whole curve.
- **One seasonal shape and one spike design.** The period, amplitude, spike count and spike length are arbitrary benign designs; a different season shape could be harder or easier.
- **Benign is a policy label, not a universal truth.** Calling a seasonal rise or a short spike benign encodes a tolerance choice; an operator with a different tolerance would label the same stream differently.
- **Conditional delay and censoring.** Mean delay excludes undetected streams; a low-detection monitor can look fast.
- **Per-cell intervals, not simultaneous bands.** The 95% intervals are per regime/configuration; they are not corrected for the many cells displayed.
- **Known p0 and fixed alternatives.** Both monitor families assume the stable rate and the e-process assumes a known alternative family; misspecification is untested.
- **No live or unseen-world guarantee.** This is a synthetic operating-characteristics study only. It cannot establish live behaviour, adversarial adaptation or transfer to unseen worlds.
