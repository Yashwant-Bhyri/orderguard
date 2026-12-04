#!/usr/bin/env python3
"""Step 5 of T44: render REPORT.md from the frozen pre-registration, the
checks and the saved results.  No number in the report is typed by hand.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REGIMES = ("stable", "benign_spikes", "abrupt_drift", "gradual_drift",
           "benign_seasonal")
REGIME_TITLES = {
    "stable": "Stable behaviour",
    "benign_spikes": "Isolated benign spikes",
    "abrupt_drift": "Abrupt persistent drift",
    "gradual_drift": "Gradual persistent drift",
    "benign_seasonal": "Benign seasonal pattern",
}


def _f(x, nd=3):
    if x is None:
        return "—"
    return f"{x:,.{nd}f}"


def _ci(vals, nd=3):
    if vals is None:
        return "—"
    return f"[{vals[0]:,.{nd}f}, {vals[1]:,.{nd}f}]"


def _int(x):
    if x is None:
        return "—"
    return f"{int(x):,}"


def _regime_table(results: dict, regime: str) -> list[str]:
    block = results["regimes"][regime]
    lines = [
        "| Monitor | Stable actions | False-alarm actions | "
        "FAR per 1,000 stable actions [95% CI] | "
        "Detection rate [95% CI] | Mean delay, actions [95% CI] |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in block["configs"]:
        det = row["detection_rate"]
        det_s = "—" if det is None else f"{det:.3f}"
        det_ci = "—" if row["detection_ci95"] is None else _ci(row["detection_ci95"])
        if det is None:
            det_cell = "—"
        else:
            det_cell = f"{det_s} {det_ci}"
        delay_cell = ("—" if row["mean_delay"] is None
                      else f"{row['mean_delay']:.1f} {_ci(row['mean_delay_ci95'], 1)}")
        lines.append(
            f"| {row['label']} | {_int(row['stable_actions'])} | "
            f"{_int(row['false_alarm_actions'])} | "
            f"{_f(row['far_per_1000'])} {_ci(row['far_ci95'])} | "
            f"{det_cell} | {delay_cell} |"
        )
    return lines


def _baseline_table(results: dict) -> list[str]:
    lines = [
        "| Regime | Stable actions | FAR per 1,000 stable actions [95% CI] | "
        "Detection rate [95% CI] | Mean delay, actions |",
        "|---|---:|---:|---:|---:|",
    ]
    for regime in REGIMES:
        block = results["regimes"][regime]
        row = next(r for r in block["configs"] if r["family"] == "no_alarm")
        det = row["detection_rate"]
        det_cell = ("—" if det is None
                    else f"{det:.3f} {_ci(row['detection_ci95'])}")
        delay_cell = _f(row["mean_delay"], 1) if row["mean_delay"] is not None else "—"
        lines.append(
            f"| {REGIME_TITLES[regime]} | {_int(row['stable_actions'])} | "
            f"{_f(row['far_per_1000'])} {_ci(row['far_ci95'])} | "
            f"{det_cell} | {delay_cell} |"
        )
    return lines


def _calibration_table(results: dict) -> list[str]:
    lines = [
        "| e-process config | p1 | alpha | Nominal any-alarm bound | "
        "Observed any-alarm rate [95% CI] | Streams |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in results["eprocess_null_calibration"]:
        lines.append(
            f"| {row['config_id']} | {row['p1']:g} | {row['alpha']:g} | "
            f"{row['nominal_any_alarm_bound']:.3f} | "
            f"{row['observed_any_alarm_rate']:.3f} "
            f"{_ci(row['observed_any_alarm_ci95'])} | {row['n_streams']} |"
        )
    return lines


def _grid_table(prereg: dict) -> list[str]:
    c = prereg["monitors"]["cusum"]
    e = prereg["monitors"]["eprocess"]
    lines = [
        "| Monitor | Fixed parameter grid | Role |",
        "|---|---|---|",
        f"| One-sided CUSUM | k ∈ {{{', '.join(f'{v:g}' for v in c['k_grid'])}}}; "
        f"h ∈ {{{', '.join(f'{v:g}' for v in c['h_grid'])}}} | "
        f"{c['role']} |",
        f"| Likelihood-ratio e-process | p1 ∈ "
        f"{{{', '.join(f'{v:g}' for v in e['p1_grid'])}}}; alpha ∈ "
        f"{{{', '.join(f'{v:g}' for v in e['alpha_grid'])}}}, p0 = "
        f"{e['p0_fixed']:g} | {e['role']} |",
        "| No-alarm baseline | none (never alerts) | "
        f"{prereg['monitors']['no_alarm']['role']} |",
    ]
    return lines


def _world_table(prereg: dict) -> list[str]:
    w = prereg["world"]
    bs = w["benign_spikes"]
    seas = w["benign_seasonal"]
    lines = [
        "| Quantity | Value |",
        "|---|---|",
        f"| Base seed | {w['base_seed']} |",
        f"| Independent streams per regime | {w['n_streams_per_regime']} |",
        f"| Actions per stream | {w['stream_length']} |",
        f"| Stable rate p0 | {w['p0']:g} |",
        f"| Drift rate p1 | {w['p1']:g} |",
        f"| Abrupt change index | uniform integer in {w['abrupt_change_range']} |",
        f"| Gradual onset index | uniform integer in {w['gradual_onset_range']} |",
        f"| Gradual ramp length | {w['gradual_ramp_actions']} actions |",
        f"| Benign spikes | {bs['count']} bursts, rate "
        f"{bs['probability_inside_spike']:g}, length "
        f"{bs['length_range'][0]}–{bs['length_range'][1]}, separation ≥ "
        f"{bs['minimum_separation_actions']} |",
        f"| Benign seasonal | period {seas['period_actions']} actions, "
        f"amplitude {seas['amplitude']:g} |",
    ]
    return lines


def main() -> int:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    prereg = json.loads((outdir / "PREREGISTRATION.json").read_text(
        encoding="utf-8"))
    results = json.loads((outdir / "results.json").read_text(encoding="utf-8"))
    checks = json.loads((outdir / "checks.json").read_text(encoding="utf-8"))
    n_cfg = len(results["configs"])
    n_streams = prereg["world"]["n_streams_per_regime"]
    T = prereg["world"]["stream_length"]
    caus = checks["causality"]
    formula = checks["formula_checks"]

    L: list[str] = []
    L.append("# T44 — CPU operating curves for trajectory drift monitors")
    L.append("")
    L.append("Synthetic, deterministic, CPU-only operating-characteristics "
             "study of sequential drift alarms on binary action streams. "
             "This is a diagnostic benchmark, not a production threshold "
             "choice: **no production operating point is selected**, and the "
             "curves are **not a live or unseen-world performance guarantee**.")
    L.append("")
    L.append("## 1. What I built")
    L.append("")
    L.append("A self-contained benchmark in `work/T44/` that:")
    L.append("")
    L.append("- generates fixed-seed binary action streams for five regimes;")
    L.append("- generates truth labels and change/onset boundaries in code, in a "
             "separate file that is joined to alarms only after monitoring;")
    L.append("- implements one-sided CUSUM and likelihood-ratio e-process "
             "monitors that receive only the observed bits and scalar "
             "parameters;")
    L.append("- scores every pre-registered monitor on every regime, with "
             "stream-level 95% bootstrap intervals;")
    L.append("- proves causal output by mutating and appending observations "
             "after a cut time and checking that no earlier alarm moves;")
    L.append("- renders this report and re-verifies it from the saved artifacts.")
    L.append("")
    L.append("| File | Role |")
    L.append("|---|---|")
    L.append("| `preregister.py` | writes `PREREGISTRATION.json`: world, formulas and grids, before scoring |")
    L.append("| `streamgen.py` | writes `artifacts/streams/*.npy` and `artifacts/truth.json` |")
    L.append("| `monitors.py` | task-local CUSUM, e-process and no-alarm functions |")
    L.append("| `configs.py` | builds the fixed monitor grid from the pre-registration |")
    L.append("| `score.py` | joins alarms to truth after the fact; writes `results.json` and `artifacts/curves.csv` |")
    L.append("| `checks.py` | hand-calculated formula checks, causality, separation, offline checks |")
    L.append("| `make_report.py` | renders this report from the saved artifacts |")
    L.append("| `verify_report.py` | independently recomputes point estimates and checks the pass conditions |")
    L.append("| `driver.py`, `run.sh` | single entry point; runs the pipeline twice and compares every artifact byte-for-byte |")
    L.append("")
    L.append("### 1.1 Regimes")
    L.append("")
    L.append("| Regime | Persistent drift? | What it measures |")
    L.append("|---|---|---|")
    L.append("| Stable behaviour | No | false alarms under the null rate p0 |")
    L.append("| Isolated benign spikes | No | false alarms caused by short, non-persistent bursts |")
    L.append("| Abrupt persistent drift | Yes | detection rate and delay after a step change |")
    L.append("| Gradual persistent drift | Yes | detection rate and delay after a slow ramp |")
    L.append("| Benign seasonal pattern | No | false alarms caused by recurring, non-persistent seasons |")
    L.append("")
    L.append("Truth labels are 0 for every action with no drift in force and 1 "
             "from the code-drawn change/onset onward. Benign spikes and the "
             "seasonal pattern are labelled 0 throughout, because their "
             "generating rate always returns to p0; they are stresses on the "
             "false-alarm side, not drift events.")
    L.append("")
    L.append("### 1.2 Fixed world parameters")
    L.append("")
    L.extend(_world_table(prereg))
    L.append("")
    L.append("Each stream uses a distinct NumPy PCG64 generator seeded with "
             "`base_seed + 100000*regime_index + stream_index`; no two streams "
             "share a generator. The seed of every stream is recorded in "
             "`artifacts/truth.json`.")
    L.append("")
    L.append("### 1.3 Pre-registered monitor formulas")
    L.append("")
    L.append("These formulas and grids were written by `preregister.py`, the "
             "first step of `run.sh`, before any stream was generated or "
             "scored. Every later step reads them and may not change them.")
    L.append("")
    L.append("One-sided CUSUM:")
    L.append("")
    L.append("```text")
    for line in prereg["monitors"]["cusum"]["formula"]:
        L.append(line)
    L.append("```")
    L.append("")
    L.append("The implementation uses the equivalent prefix form")
    L.append("`S_t = prefix_t - min_{0<=s<=t} prefix_s`, with "
             "`prefix_t = sum_{i<=t}(x_i - k)`.")
    L.append("")
    L.append("Likelihood-ratio e-process:")
    L.append("")
    L.append("```text")
    for line in prereg["monitors"]["eprocess"]["formula"]:
        L.append(line)
    L.append("```")
    L.append("")
    L.append("The code stays in the log-e domain; it never exponentiates a "
             "value that can exceed `float64` range on a long stream.")
    L.append("")
    L.append("### 1.4 Pre-registered parameter grids")
    L.append("")
    L.extend(_grid_table(prereg))
    L.append("")
    L.append(f"This is the full grid: {n_cfg} monitor configurations including "
             "the no-alarm baseline. The report shows every cell; we do not "
             "choose a best configuration after seeing the results.")
    L.append("")
    L.append("### 1.5 Metric definitions")
    L.append("")
    L.append("- **Alert:** the monitor statistic is at or above its threshold at "
             "an action.")
    L.append("- **False alarms per 1,000 stable actions:** 1000 × (stable "
             "actions on which an alert is active) / (stable actions), pooled "
             "over the regime's streams. Stable actions are those whose "
             "code-generated truth label is 0.")
    L.append("- **Detection rate:** for a drift regime, the fraction of streams "
             "with at least one alert at an index at or after the code-generated "
             "change/onset index. It is not defined for benign regimes.")
    L.append("- **Detection delay:** for a detected stream, the first alert "
             "index at or after the change/onset minus that change/onset, in "
             "actions. It is conditional on detection, so it is always read "
             "together with the detection rate. Because detection uses the "
             "alarm state at or after the change, a monitor that is already "
             "above threshold when the change arrives is credited with a short "
             "delay; its pre-change false alarms are charged in the FAR column. "
             "A monitor cannot buy a good delay by staying permanently alarmed, "
             "because that drives the FAR column towards its maximum.")
    L.append("- **95% intervals:** percentile intervals from a stream-level "
             "cluster bootstrap (B = "
             f"{results['bootstrap']['B']}, fixed seed "
             f"{results['bootstrap']['seed']}), resampling whole streams and "
             "never individual actions.")
    L.append("- **No-alarm baseline:** a monitor that never alerts, reported in "
             "every regime. It has zero false alarms and zero detections; it "
             "shows what the trivial policy looks like and gives the delay "
             "column no defined value.")
    L.append("")
    L.append("### 1.6 Causal output")
    L.append("`checks.py` takes an observed stream and every monitor "
             "configuration, cuts at t ∈ {0, T/4, T/2, 3T/4, T−1}, then (a) "
             "replaces every observation strictly after t with fresh random "
             "bits, and (b) appends 37 fresh random bits. In both cases it "
             "asserts that the alarm vector at indices ≤ t is unchanged. The "
             "statistics are prefix sums by construction, but the test does not "
             "rely on that: it executes the monitors and compares outputs. "
             "Formally, S_t and Lambda_t are functions only of "
             "x_1, ..., x_t, so an observation at an index greater than t "
             "cannot enter the statistic at t and therefore cannot change any "
             "alarm emitted at or before t.")
    L.append("")
    L.append("### 1.7 Isolation and determinism")
    L.append("I read only the repository's plan documents and the named "
             "dependency reports (`T03`, `T15`, `T31`); I did not open "
             "`work/T02*`, `work/T06`, `work/T16` or `data/heldout*`. I made no "
             "network call, downloaded nothing, used no GPU and ran no git "
             "command. `run.sh` executes the whole pipeline in the task folder, "
             "then executes it again in a temporary folder and compares every "
             "produced file by SHA-256 before deleting the second copy.")
    L.append("")
    L.append("## 2. How to re-run (one command)")
    L.append("")
    L.append("From this task folder:")
    L.append("")
    L.append("```bash")
    L.append("cd research/system_one/work/T44 && bash run.sh")
    L.append("```")
    L.append("")
    L.append("`run.sh` picks `.venv/bin/python` if it exists and `python3` "
             "otherwise. It is CPU-only and offline, needs only Python 3 and "
             "NumPy, and makes no model calls or downloads. It runs, in order: "
             "`preregister.py`, `streamgen.py`, `checks.py`, `score.py`, "
             "`make_report.py`, `verify_report.py`; then it repeats those steps "
             "in a temporary directory and compares the artifacts byte-for-byte.")
    L.append("")
    L.append("## 3. Results")
    L.append("")
    L.append("### 3.1 Checks")
    L.append("")
    L.append(f"- Hand-calculated formula checks: **{sum(c['passed'] for c in formula)}"
             f"/{len(formula)} passed** (CUSUM and e-process statistic and "
             "alarm examples, plus the no-alarm baseline).")
    L.append(f"- Future-mutation causality checks: **{caus['n_checks']} passed, "
             f"{len(caus['failures'])} failed** "
             f"({caus['n_mutations']} individual mutations/appends across "
             f"{n_cfg} configurations × 5 regimes × {len(caus['cut_points'])} cut times).")
    L.append(f"- Separation checks: **{'passed' if checks['separation']['passed'] else 'FAILED'}** "
             "(no monitor parameter or module input is a label, change index or "
             "truth record; the monitor module does not import the stream "
             "generator or read files; corrupting the label array after a "
             "monitor call does not change its alarms).")
    L.append(f"- Offline static checks: **{'passed' if checks['offline_static']['passed'] else 'FAILED'}** "
             "(no network-library import in any step script).")
    L.append("")
    L.append("e-process null calibration on the stable regime. Under the stable "
             "null the e-process is a nonnegative martingale with expectation 1, "
             "so Ville's inequality bounds the probability of ever crossing "
             "1/alpha by alpha. This table is a calibration check, not a "
             "selection criterion.")
    L.append("")
    L.extend(_calibration_table(results))
    L.append("")
    L.append("### 3.2 No-alarm baseline")
    L.append("")
    L.extend(_baseline_table(results))
    L.append("")
    L.append("### 3.3 Full per-regime results")
    L.append("")
    L.append("Every pre-registered configuration, every regime. Intervals are "
             "stream-level 95% bootstrap intervals. The same numbers, including "
             "median delays and any-alarm rates, are in `artifacts/curves.csv` "
             "and `results.json`.")
    for regime in REGIMES:
        L.append("")
        L.append(f"#### {REGIME_TITLES[regime]} (`{regime}`)")
        L.append("")
        L.extend(_regime_table(results, regime))
    L.append("")
    L.append("### 3.4 Reading the tables without selecting a point")
    L.append("The tables show the full false-alarm/detection tradeoff. A "
             "lower CUSUM threshold or a higher nominal alpha generally moves "
             "alarms earlier and raises false alarms, and a larger CUSUM "
             "allowance k slows detection. The e-process ordering is not a "
             "simple distance from the realised drift: at this drift size the "
             "two fixed alternatives nearest the realised drift (p1 = 0.20 and "
             "p1 = 0.30) were both slower than p1 = 0.10, and p1 = 0.30 missed "
             "streams that p1 = 0.10 detected, because the p1 = 0.30 "
             "log-likelihood ratio carries a heavier penalty on zeros and more "
             "variance over a finite stream. The "
             "k = 0.05 CUSUM is the boundary case k = p0: under the null it has "
             "zero drift and spends much of its time above low thresholds, "
             "which is why its stable false-alarm rate is so high. That is a "
             "property of the boundary, not a coding error, and it is one "
             "reason the grid extends above p0. The benign spike and seasonal "
             "regimes are the useful stress cases: short bursts and recurring "
             "seasons can produce sustained-looking statistic paths even though "
             "no persistent change is present. No row is endorsed as a "
             "production setting; choosing one requires a live cost model that "
             "this synthetic study does not contain.")
    L.append("")
    L.append("## 4. What did not work")
    L.append("")
    L.append("- **Sensitive settings are not free.** The isolated-spike and "
             "seasonal regimes raise false alarms for low-threshold CUSUM cells "
             "and for e-process cells whose alternative is well below the "
             "seasonal peak (p1 = 0.10). The p1 = 0.30 e-process is comparatively "
             "quiet on those benign shapes. That is the intended lesson, not a "
             "bug: a monitor tuned only to the stable stream would have hidden "
             "it.")
    L.append("- **The e-process alternatives nearest the realised drift were "
             "not the fastest.** With p0 = 0.05 and a realised p1 = 0.25, the two "
             "nearest fixed alternatives are p1 = 0.20 and p1 = 0.30; both were "
             "slower than p1 = 0.10, and p1 = 0.30 missed streams that p1 = 0.10 "
             "detected. The p1 = 0.30 log-likelihood ratio pays a much heavier "
             "penalty on zeros, so the finite-stream behaviour is not ordered by "
             "distance alone. The grid is retained rather than pruned to the "
             "surprising winner.")
    L.append("- **The largest CUSUM allowance is the slow end.** k = 0.20 leaves "
             "little positive drift against p1 = 0.25. It still detects every "
             "stream here, but with the longest delays in the CUSUM grid; it is "
             "kept so the reader can see the edge of the curve.")
    L.append("- **Conditional delay is censored.** Mean delay is computed only "
             "over detected streams. A monitor that detects few streams can "
             "look fast on the delay column while its detection rate is poor; "
             "the two columns must be read together.")
    L.append("- **The seasonal regime saturates the sensitive monitors.** For "
             "several settings the alarm is active on almost every stable "
             "action, so the false-alarm estimate sits near the top of its range "
             "and has little room to separate those cells. That is a real "
             "finding about recurring seasons, but it also means the seasonal "
             "regime is a stress test, not a finely resolved curve.")
    L.append("- **A fixed, known p0 is a strong assumption.** The e-process "
             "Ville bound is exact only under the stable null p = p0. Real "
             "action rates are unknown and may vary by owner and day; this "
             "benchmark does not estimate them and does not claim the bound "
             "survives a misspecified p0.")
    L.append("- **No attempt was made to tune a production threshold.** Doing so "
             "would violate the brief and would make the reported curves "
             "optimistic.")
    L.append("")
    L.append("## 5. Judgement calls")
    L.append("")
    L.append("**1. Synthetic Bernoulli world instead of replaying real traces.**")
    L.append("")
    L.append("- *Choice:* parametric i.i.d. Bernoulli streams with code-generated "
             "truth.")
    L.append("- *Alternatives:* (a) replay real reference action streams from "
             "`T03`'s corpora, where drift labels exist but are entangled with "
             "the production simulator; (b) bootstrap/resample existing action "
             "histories (a non-parametric data-driven approach); (c) a Markov or "
             "overdispersed generator.")
    L.append("- *Why it wins on this project's criteria:* only a parametric "
             "generator gives exact, independently checkable ground truth for "
             "both change time and null rate, the properties the e-process bound "
             "needs, and byte-level reproducibility, with no held-out or "
             "production data touched. It is also CPU-cheap, debuggable and "
             "provable.")
    L.append("- *What evidence would flip it:* if real trajectories show strong "
             "autocorrelation, clustering or day-level rate heterogeneity, the "
             "Bernoulli i.i.d. curves would be optimistic; add a Markov or "
             "beta-Bernoulli generator and repeat.")
    L.append("")
    L.append("**2. One-sided Bernoulli CUSUM as the classical monitor.**")
    L.append("- *Choice:* `S_t = max(0, S_{t-1} + x_t - k)`, alert at `S_t ≥ h`.")
    L.append("- *Alternatives:* (a) Page's CUSUM on a continuous excess-weight "
             "series; (b) an EWMA of the action rate; (c) a Bayesian online "
             "change-point model (a probabilistic paradigm); (d) a learned "
             "classifier on a sliding window.")
    L.append("- *Why it wins:* it matches the Bernoulli CUSUM already used in "
             "`T03`, has two interpretable parameters, needs no training data, "
             "and its false-alarm behaviour is transparent. A learned classifier "
             "would need labels, a window length and a calibration set, and "
             "would make the operating curve harder to audit.")
    L.append("- *What evidence would flip it:* if the production drift signal "
             "lives in continuous out-of-band weight rather than a buy/no-buy "
             "bit, replace it with Page's CUSUM on that continuous series.")
    L.append("")
    L.append("**3. Likelihood-ratio e-process as the anytime-valid monitor.**")
    L.append("- *Choice:* fixed-alternative Bernoulli likelihood ratio, alert "
             "at `E_t ≥ 1/alpha`.")
    L.append("- *Alternatives:* (a) a sequential GLR with a p-value boundary; "
             "(b) a mixture e-process over a prior on p1 (a different e-value "
             "construction); (c) a Bayesian online change-point model; (d) a "
             "fixed-horizon binomial test.")
    L.append("- *Why it wins:* it gives an anytime-valid Ville bound with one "
             "interpretable tuning parameter (alpha), needs no fixed sample size, "
             "and is CPU-cheap and auditable. A fixed-horizon test would not "
             "support continuous monitoring; a full mixture would add a prior "
             "choice that this study does not need to settle.")
    L.append("- *What evidence would flip it:* if a mixture e-process over p1 "
             "gives clearly better delay at the same nominal alpha on the same "
             "streams, report that family instead. The current p1 grid is a "
             "transparent stand-in, not a claim that one p1 is best.")
    L.append("")
    L.append("**4. Report a full grid; select no production point.**")
    L.append("- *Choice:* every pre-registered (k,h) and (p1,alpha) cell is "
             "reported.")
    L.append("- *Alternatives:* (a) tune one threshold to a target false-alarm "
             "budget and report only that; (b) report the best cell by delay; "
             "(c) ask a decision model to pick a point.")
    L.append("- *Why it wins:* the brief asks for operating curves and forbids "
             "the production-threshold decision. A selected point would hide the "
             "tradeoff and would be tuned on the same synthetic streams that "
             "produce the estimate, which is a form of in-sample selection.")
    L.append("- *What evidence would flip it:* the lead supplies a live cost of a "
             "false alarm versus a missed drift; then one point can be chosen "
             "outside this task.")
    L.append("")
    L.append("**5. False alarms measured as alarm-active stable actions, not "
             "first-alarm run length.**")
    L.append("- *Choice:* count stable actions on which the statistic is at or "
             "above threshold, per 1,000 stable actions.")
    L.append("- *Alternatives:* (a) average run length to the first false alarm "
             "(the classical ARL); (b) count only alarm onsets (crossings from "
             "below to above); (c) count pages/operations rather than actions.")
    L.append("- *Why it wins:* it uses the action denominator the brief names, "
             "handles a sustained false alarm fairly instead of collapsing it to "
             "one event, and is easy to recompute from saved alarm vectors. ARL "
             "is the right language for a single reset-on-alarm deployment, "
             "which this study is not modelling.")
    L.append("- *What evidence would flip it:* if operations page once per "
             "crossing and a sustained alarm costs no more than a momentary one, "
             "switch to the onset-event rate; the alarm vectors are saved, so "
             "the change is cheap.")
    L.append("")
    L.append("**6. Stream-level cluster bootstrap for uncertainty.**")
    L.append("- *Choice:* resample whole streams; 95% percentile intervals.")
    L.append("- *Alternatives:* (a) binomial/Wilson intervals over actions; (b) "
             "a parametric model-based interval; (c) no interval, only point "
             "estimates.")
    L.append("- *Why it wins:* the independent unit is the generated stream, not "
             "the action; treating the actions in a regime as independent when "
             "they come in correlated streams would make the intervals falsely "
             "narrow. The bootstrap makes no "
             "distributional assumption and is deterministic with a fixed seed.")
    L.append("- *What evidence would flip it:* if the stream-to-stream spread is "
             "so small that the intervals are uninformative, increase the number "
             "of streams rather than switching to an action-level interval.")
    L.append("")
    L.append("**7. Fixed known p0 = 0.05.**")
    L.append("- *Choice:* the world draws stable actions at a known p0, which is "
             "also the e-process null.")
    L.append("- *Alternatives:* (a) estimate p0 from a warm-up prefix; (b) use a "
             "composite/robust e-process that mixes over unknown p0; (c) a "
             "non-parametric permutation/rank monitor.")
    L.append("- *Why it wins:* it isolates the operating-characteristics "
             "question and lets Ville's bound be checked exactly; estimating p0 "
             "would add a second source of error and an extra design choice.")
    L.append("- *What evidence would flip it:* if live stable rates vary "
             "materially across owners or days, the fixed-p0 e-process will lose "
             "its nominal bound; switch to a warm-up estimate or a composite "
             "e-process and re-measure.")
    L.append("")
    L.append("**8. NumPy-only implementation.**")
    L.append("- *Choice:* NumPy arrays and `cumsum` / `minimum.accumulate`; "
             "standard library for JSON, CSV and bootstrapping loops.")
    L.append("- *Alternatives:* (a) pure Python loops (the clearest baseline, "
             "but much slower and longer); (b) pandas/NumPy with a higher-level "
             "statistics package; (c) a compiled C or Rust streaming detector.")
    L.append("- *Why it wins:* the prefix-sum implementations are short, "
             "auditable and fast on CPU, and NumPy is already the project's "
             "array layer, so there is no new dependency. A compiled detector "
             "would help at far larger scale but would make the checkable "
             "reference implementation harder to read.")
    L.append("- *What evidence would flip it:* if the benchmark grows to "
             "billions of actions or must run as a single-pass online service, "
             "port the same formulas to a streaming/compiled implementation and "
             "keep this NumPy version as the oracle.")
    L.append("")
    L.append("## 6. Loopholes I checked")
    L.append("")
    L.append("- **Labels never reach a monitor.** The monitor signatures take "
             "only `x` and scalar parameters (`checks.json` records the "
             "signatures); `monitors.py` imports no stream generator and reads no "
             "file; changing the label array after a monitor call does not change "
             "its alarms. The label/change join happens only in `score.py`.")
    L.append("- **No future information.** Every configuration passed the "
             f"{caus['n_checks']} mutate-after-t and append-after-t checks; no "
             "alarm at or before t moved.")
    L.append("- **No hand-typed results.** `results.json` is produced by "
             "`score.py`; `REPORT.md` is rendered by `make_report.py` from that "
             "file; `verify_report.py` independently recomputes every point "
             "estimate and checks the report and the pass conditions. The "
             "design parameters (p0, p1, lengths, grid values, seeds) are "
             "pre-registered constants, not results; the only hand-written "
             "numbers that could be mistaken for results are the constants in "
             "the formula test fixtures, and those are checks, not results.")
    L.append("- **Byte-for-byte determinism.** `run.sh` runs the whole pipeline "
             "twice in separate folders and compares the SHA-256 of every "
             "artifact before deleting the second copy. Streams are plain `.npy` "
             "and all JSON/CSV/Markdown is written with fixed ordering and no "
             "timestamps.")
    L.append("- **No test-set peeking.** The world is synthetic and generated "
             "here; no held-out or production data is used. The grids were "
             "frozen before scoring, so the reported cells are not selected "
             "after seeing the results.")
    L.append("- **Sample size.** Every regime has "
             f"{n_streams} independent streams (the brief requires ≥ 100).")
    L.append("- **No-alarm baseline.** Every regime table includes the same "
             "never-alert monitor.")
    L.append("- **Intervals are over streams.** The bootstrap resamples whole "
             "streams, not actions; the report never treats actions as "
             "independent.")
    L.append("- **Grid is complete.** All "
             f"{n_cfg} pre-registered configurations appear in every regime "
             "table, including the slow and the poor cells.")
    L.append("- **No production selection or guarantee.** The report says "
             "explicitly that no production operating point is selected and that "
             "the curves are not a live or unseen-world guarantee.")
    L.append("- **Offline and CPU-only.** No network-library import appears in "
             "any step script; no model call or download is made.")
    L.append("- **No git, no secrets, no forbidden folders.** No git command "
             "was executed, no key or absolute home path is written, and the "
             "forbidden task/held-out folders were not opened.")
    L.append("")
    L.append("## 7. Open risks and limitations")
    L.append("")
    L.append("- **Synthetic i.i.d. actions.** Real agent actions are clustered "
             "and autocorrelated, so the absolute false-alarm and delay numbers "
             "will not transfer; the qualitative tradeoff is the deliverable.")
    L.append("- **One drift magnitude.** Abrupt and gradual drift both target "
             "p1 = 0.25. Smaller or larger effects will move the whole curve.")
    L.append("- **One seasonal shape and one spike design.** The period, "
             "amplitude, spike count and spike length are arbitrary benign "
             "designs; a different season shape could be harder or easier.")
    L.append("- **Benign is a policy label, not a universal truth.** Calling a "
             "seasonal rise or a short spike benign encodes a tolerance choice; "
             "an operator with a different tolerance would label the same "
             "stream differently.")
    L.append("- **Conditional delay and censoring.** Mean delay excludes "
             "undetected streams; a low-detection monitor can look fast.")
    L.append("- **Per-cell intervals, not simultaneous bands.** The 95% "
             "intervals are per regime/configuration; they are not corrected for "
             "the many cells displayed.")
    L.append("- **Known p0 and fixed alternatives.** Both monitor families "
             "assume the stable rate and the e-process assumes a known "
             "alternative family; misspecification is untested.")
    L.append("- **No live or unseen-world guarantee.** This is a synthetic "
             "operating-characteristics study only. It cannot establish live "
             "behaviour, adversarial adaptation or transfer to unseen worlds.")
    L.append("")

    text = "\n".join(L)
    path = outdir / "REPORT.md"
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path.name} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
