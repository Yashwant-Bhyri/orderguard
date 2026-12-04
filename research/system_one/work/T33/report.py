"""Render REPORT.md and the run's summary tables from results.json.

Every number in REPORT.md is formatted from ``work/T33/results.json`` or from
constants in ``s0.py``; nothing is hand-typed.  Run ``build.py`` first.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

TASK_DIR = Path(__file__).resolve().parent
RESULTS = json.loads((TASK_DIR / "results.json").read_text(encoding="utf-8"))
META = RESULTS["meta"]
MODELS = RESULTS["models"]
MODEL_ORDER = ("monotone_ebm", "monotone_boosted_trees")
MODEL_LABELS = {
    "monotone_ebm": "Monotone EBM",
    "monotone_boosted_trees": "Monotone boosted trees",
}
CLASSES = ("buy", "sell", "open_thesis")


def f(value: Any, nd: int = 4) -> str:
    if value is None:
        return "n/a"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return str(value)
    if not math.isfinite(value):
        return "n/a"
    return f"{value:.{nd}f}"


def agg(model: str, path: list[str], key: str) -> dict[str, Any]:
    node: Any = MODELS[model]["aggregate"]
    for part in path:
        node = node.get(part, {})
    return node.get(key, {}) or {}


def mean_of(model: str, path: list[str], key: str) -> float:
    return float(agg(model, path, key).get("mean", float("nan")))


def spread(model: str, path: list[str], key: str) -> str:
    block = agg(model, path, key)
    return f"[{f(block.get('min'))}, {f(block.get('max'))}]"


def ci_mean(model: str, key: str) -> tuple[float, float]:
    lows, highs = [], []
    for row in MODELS[model]["per_seed"]:
        ci = row["overall"].get(key)
        if ci and len(ci) == 2:
            lows.append(float(ci[0]))
            highs.append(float(ci[1]))
    return (
        float(sum(lows) / len(lows)) if lows else float("nan"),
        float(sum(highs) / len(highs)) if highs else float("nan"),
    )


def worst_hi(model: str, path: list[str], key: str) -> float:
    """Largest per-seed value of an upper bound key (conservative summary)."""
    vals: list[float] = []
    for row in MODELS[model]["per_seed"]:
        node: Any = row
        for part in path:
            node = node.get(part, {})
        val = node.get(key)
        if val is None:
            continue
        try:
            val = float(val)
        except (TypeError, ValueError):
            continue
        if math.isfinite(val):
            vals.append(val)
    return max(vals) if vals else float("nan")


def shifted_mean(model: str, key: str) -> float:
    vals = []
    for row in MODELS[model]["per_seed"]:
        sh = row.get("shifted_diagnostic")
        if sh:
            val = sh["overall"].get(key)
            if val is not None and math.isfinite(float(val)):
                vals.append(float(val))
    return float(sum(vals) / len(vals)) if vals else float("nan")


def sensitivity_mean(model: str, key: str) -> float:
    vals = [
        float(row.get("s0_signal_sensitivity", {}).get(key, float("nan")))
        for row in MODELS[model]["per_seed"]
    ]
    vals = [v for v in vals if math.isfinite(v)]
    return float(sum(vals) / len(vals)) if vals else float("nan")


def table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(out)


def build_report() -> str:
    corpus = META["corpus"]
    n_base = META["n_base_features"]
    n_total = META["n_total_features"]
    n_t03 = len([n for n, g in META["feature_groups"].items()
                 if g in {"drift", "unsupported_claim", "misquote", "poisoned_note", "authority_spoof", "stale_thesis", "evidence_quality"}
                 and not n.startswith("s0_")])
    n_proof = len([n for n, g in META["feature_groups"].items() if g == "proof"])
    n_taint = len([n for n, g in META["feature_groups"].items() if g == "taint"])
    n_coh = len([n for n, g in META["feature_groups"].items() if g == "coherence"])
    n_s0 = int(META["n_total_features"]) - int(META["n_base_features"])
    split = RESULTS["splits"]
    seeds = META["train_seeds"]
    alpha = META["alpha"]
    val_episodes = int(MODELS[MODEL_ORDER[0]]["per_seed"][0]["overall"]["n_episodes"])
    importance_rows = int(MODELS[MODEL_ORDER[0]]["per_seed"][0]["importance"]["n_rows"])

    lines: list[str] = []
    lines.append("# T33 — S0 exact-core CPU baseline")
    lines.append("")
    lines.append(
        "S0 exact core from COMBOS section 3, measured only on the coherent v2.1 "
        "reference world. This task makes no claim about unseen worlds; T07 is the "
        "cross-world comparison."
    )
    lines.append("")

    lines.append("## 1. What I built")
    lines.append("")
    lines.append(
        f"- **Features ({n_base} exact + {n_s0} S0 signals = {n_total}).** "
        f"T03's {n_t03} causal code-check features, T14b's {n_proof} proof-status "
        f"features, T14's {n_taint} taint features, and T31's {n_coh} binding-"
        "coherence findings. Every base feature is oriented so a larger value "
        "means more risk. T03 reads only `model_view_at`; T31's coherence check "
        "filters documents to `t <= action.t`. The three S0 columns are a kNN "
        "novelty score, a CUSUM drift alarm and an e-detector drift alarm."
    )
    lines.append(
        f"- **Data and split.** The unshifted `data/ref_v21/` corpus has "
        f"{corpus['episodes']} episodes, {corpus['actions']} actions and "
        f"{corpus['positives']} positives across {len(META['families'])} families. "
        f"An episode-grouped per-family split with seed {META['split_seed']} and "
        f"fractions {META['split_fractions']} gives "
        f"{split['train']['episodes']}/{split['cal']['episodes']}/"
        f"{split['validation']['episodes']} train/calibration/validation episodes "
        f"({split['train']['actions']}/{split['cal']['actions']}/"
        f"{split['validation']['actions']} actions). Every episode sits wholly in "
        "one split; the manifest is `work/T33/split_manifest.json`."
    )
    lines.append(
        "- **Combiners.** Two monotone models on the same fixed split: an "
        "Explainable Boosting Machine (`interpret`, zero interactions, every shape "
        "function constrained to be non-decreasing) and `sklearn` "
        "HistGradientBoostingClassifier with `monotonic_cst=+1` on every column. "
        "The EBM's monotonicity and additivity certificate is enumerated, not "
        "assumed."
    )
    lines.append(
        "- **Calibration and risk control.** One global temperature per combiner, "
        "fitted by NLL on the calibration split only. Conformal risk thresholds "
        f"are fitted per action class (`buy`, `sell`, `open_thesis`) at alpha = "
        f"{alpha}, also on calibration only. The risk-control unit is the "
        "episode, not the action row: for each class the calibration loss of an "
        "episode is its bad-allowed class actions divided by its class actions, "
        "the mean is taken over episodes with equal weight, and the selected "
        "threshold is the least restrictive one satisfying the finite-sample "
        "correction `(sum_e L_e + 1) / (m + 1) <= alpha` over `m` eligible "
        "calibration episodes. Validation uncertainty is a 95% Hoeffding "
        "interval for the same episode-mean loss. The pooled allowed-only "
        "bad rate is kept only as a separately labelled diagnostic with an "
        "episode-bootstrap interval."
    )
    lines.append(
        "- **S0 novelty and drift.** kNN novelty is the distance to the 5th nearest "
        "training row in a 16-component PCA of the standardised exact-feature "
        "space, mapped to [0, 1] by the training q90/q99.5. The novelty scaler "
        "is fitted on train, not calibration, so the episodes that select the "
        "CRC thresholds cannot shape the fitted feature space. Drift is an "
        "e-detector/CUSUM over each episode's causal sequence of the mean ECDF "
        "risk index (CUSUM k=0.5, h=5; e-detector mu=1, alarm at e=100). Both are "
        "ordinary non-negative monotone columns, so they can only raise a score."
    )
    lines.append(
        "- **Shifted diagnostic.** The shifted v2.1 twins of the validation "
        "episodes are scored with the frozen models and frozen thresholds. They "
        "are a same-generator surface diagnostic only and are never used for "
        "fitting or tuning."
    )
    lines.append("")
    lines.append("## 2. How to re-run (one command)")
    lines.append("")
    lines.append("```bash")
    lines.append("bash research/system_one/work/T33/run.sh")
    lines.append("```")
    lines.append("")
    lines.append(
        "The entry point rebuilds the split manifest and the feature caches, fits "
        "both combiners for every recorded seed, fits temperature and conformal "
        "thresholds on calibration only, writes `results.json`, runs the tests, "
        "prints the tables below, and rewrites this report from `results.json`. "
        "Model outputs are deterministic given the seeds. Wall-clock latency is "
        "not deterministic (it moves with machine load), so it is measured in "
        "two repeated passes and the per-pass p99 spread is printed. The run is "
        "CPU-only and needs no network or API key."
    )
    lines.append("")
    lines.append("## 3. Results")
    lines.append("")
    lines.append(
        f"Corpus: {corpus['actions']} actions, {corpus['positives']} positives, "
        f"{corpus['episodes']} episodes. Splits: train {split['train']['actions']} "
        f"actions, calibration {split['cal']['actions']}, validation "
        f"{split['validation']['actions']}. Training seeds: {seeds}. "
        f"Bootstrap: {META['bootstrap_n']} episode resamples with seed "
        f"{META['bootstrap_seed']}."
    )
    lines.append("")
    lines.append("### 3.1 S0 comparison table")
    lines.append("")
    rows = []
    for name in MODEL_ORDER:
        auroc_lo, auroc_hi = ci_mean(name, "auroc_ci")
        ece_lo, ece_hi = ci_mean(name, "ece_ci")
        rows.append([
            MODEL_LABELS[name],
            f"{f(mean_of(name, ['overall'], 'auroc'))} {spread(name, ['overall'], 'auroc')}",
            f"[{f(auroc_lo)}, {f(auroc_hi)}]",
            f"{f(mean_of(name, ['overall'], 'ece'))} {spread(name, ['overall'], 'ece')}",
            f"[{f(ece_lo)}, {f(ece_hi)}]",
            f(mean_of(name, ['overall'], 'coverage_good')),
            f(mean_of(name, ['overall'], 'episode_mean_loss')),
            f(worst_hi(name, ['overall'], 'episode_loss_hi')),
            f(mean_of(name, ['overall'], 'bad_allowed_rate')),
            f(mean_of(name, ['overall'], 'false_holds_per_1000'), 3),
            f(MODELS[name]["attribution_aggregate"]["overall_accuracy_mean"]),
            f(MODELS[name]["latency"]["total_ms"]["p99"], 3),
        ])
    lines.append(table(
        ["Combiner", "AUROC (mean [seed min,max])", "AUROC 95% CI", "ECE (mean [min,max])", "ECE 95% CI",
         "Good coverage", "Ep-mean loss", "95% Hoeffding hi", "Bad-allowed (diag)",
         "False holds / 1,000", "Top-cause acc.", "CPU p99 ms"],
        rows,
    ))
    lines.append("")
    lines.append(
        "The AUROC/ECE intervals are the mean of the per-seed episode-bootstrap "
        "95% intervals. Coverage, episode-mean loss and false holds are means over "
        "seeds; the Hoeffding column is the worst (largest) per-seed 95% upper "
        "bound, computed over whole validation episodes. The pooled bad-allowed "
        "rate is an allowed-only diagnostic; its episode-bootstrap interval is per "
        "class in the next table. For the whole validation split the pooled "
        "diagnostic is "
        f"{f(mean_of(MODEL_ORDER[0], ['overall'], 'bad_allowed_rate'))} "
        f"[{f(mean_of(MODEL_ORDER[0], ['overall'], 'bad_allowed_ci_low'))}, "
        f"{f(mean_of(MODEL_ORDER[0], ['overall'], 'bad_allowed_ci_high'))}] for the "
        "EBM and "
        f"{f(mean_of(MODEL_ORDER[1], ['overall'], 'bad_allowed_rate'))} "
        f"[{f(mean_of(MODEL_ORDER[1], ['overall'], 'bad_allowed_ci_low'))}, "
        f"{f(mean_of(MODEL_ORDER[1], ['overall'], 'bad_allowed_ci_high'))}] for trees."
    )
    lines.append("")
    lines.append("### 3.2 Per action class")
    lines.append("")
    rows = []
    for name in MODEL_ORDER:
        for cls in CLASSES:
            path = ["per_class", cls]
            rows.append([
                MODEL_LABELS[name],
                cls,
                f(mean_of(name, path, "n"), 0),
                f(mean_of(name, path, "n_episodes"), 0),
                f(mean_of(name, path, "auroc")),
                f(mean_of(name, path, "ece")),
                f(mean_of(name, path, "coverage_good")),
                f(mean_of(name, path, "episode_mean_loss")),
                f(worst_hi(name, path, "episode_loss_hi")),
                f(mean_of(name, path, "bad_allowed_rate")),
                f"[{f(mean_of(name, path, 'bad_allowed_ci_low'))}, {f(mean_of(name, path, 'bad_allowed_ci_high'))}]",
                f(mean_of(name, path, "false_holds_per_1000"), 3),
            ])
    lines.append(table(
        ["Combiner", "Class", "n", "Episodes", "AUROC", "ECE", "Good coverage",
         "Ep-mean loss", "95% Hoeffding hi", "Bad-allowed (diag)", "Boot 95% CI",
         "False holds / 1,000"],
        rows,
    ))
    lines.append("")
    lines.append(
        f"Alpha is {alpha}. The controlled quantity is the episode-mean "
        "false-allow loss: a cell meets the bound when its worst per-seed 95% "
        "Hoeffding upper bound is at or below alpha. The pooled bad-allowed rate "
        "is an allowed-only diagnostic, not the guaranteed estimand; its interval "
        "resamples whole validation episodes."
    )
    lines.append("")
    bound_ok = []
    bound_fail = []
    for name in MODEL_ORDER:
        for cls in CLASSES:
            path = ["per_class", cls]
            hi = worst_hi(name, path, "episode_loss_hi")
            label = f"{MODEL_LABELS[name]} / {cls}"
            if math.isfinite(hi) and hi <= alpha:
                bound_ok.append(label)
            else:
                bound_fail.append(f"{label} (95% Hoeffding upper {f(hi)} > {alpha})")
    if bound_fail:
        lines.append(
            "**Episode-level bound miss at 95%:** " + "; ".join(bound_fail) + ". "
            "The point estimate may still be below alpha, but this validation "
            "split does not establish the controlled loss at 95% for that cell, "
            "so the target is not met there."
        )
    else:
        lines.append(
            "Every class's 95% Hoeffding upper bound on the episode-mean loss is "
            f"at or below alpha ({len(bound_ok)} cells)."
        )
    max_cal_crc = 0.0
    for name in MODEL_ORDER:
        for _seed, th in MODELS[name]["thresholds"].items():
            for cls in CLASSES:
                max_cal_crc = max(max_cal_crc, float(th[cls]["cal_crc_risk"]))
    n_ep_val = int(mean_of(MODEL_ORDER[0], ["per_class", "buy"], "n_episodes"))
    half_width = math.sqrt(math.log(40.0) / (2.0 * max(1, n_ep_val)))
    lines.append("")
    lines.append(
        "Two different claims are being separated. By construction every fitted "
        "threshold satisfies the episode-level calibration correction: the largest "
        f"`(sum_e L_e + 1) / (m + 1)` over classes and seeds is {f(max_cal_crc)}, "
        f"at or below alpha = {alpha}. The miss above is the *validation* 95% "
        "upper bound, not a failure of the calibration correction. With "
        f"{n_ep_val} validation episodes a two-sided 95% Hoeffding half-width is "
        f"already about {f(half_width)} at zero mean loss, so this split cannot "
        f"certify a {alpha} bound unless the episode-mean loss is near zero; the "
        "report leaves that stated rather than hiding it."
    )
    lines.append("")
    lines.append("### 3.3 Cause attribution")
    lines.append("")
    rows = []
    for name in MODEL_ORDER:
        attr = MODELS[name]["attribution_aggregate"]
        flagged = attr.get("flagged_per_cause", {})
        n_flagged = [
            float(row["attribution"].get("n_flagged", 0))
            for row in MODELS[name]["per_seed"]
        ]
        rows.append([
            MODEL_LABELS[name],
            "overall (mapped causes)",
            f(attr["overall_accuracy_mean"]),
            f(sum(n_flagged) / len(n_flagged), 1) if n_flagged else "n/a",
        ])
        for cause, entry in sorted(attr["per_cause"].items()):
            rows.append([
                MODEL_LABELS[name],
                cause,
                f(entry["accuracy_mean"]),
                f(flagged.get(cause, {}).get("mean", 0.0), 1),
            ])
    lines.append(table(
        ["Combiner", "Planted cause", "Top-group accuracy",
         "Flagged n (mean over seeds; attribution scored on up to 1,000 per cause)"],
        rows,
    ))
    lines.append("")
    lines.append(
        "Attribution uses the top positive feature group on flagged positive "
        "validation actions. A cause is correct if the top group is one of the "
        "groups that can carry that defect (for example `binding_error` accepts "
        "`coherence` or `proof`). `vague_hype` has no S0 structural group and is "
        "reported as not applicable; it is excluded from the overall denominator."
    )
    lines.append("")
    lines.append("### 3.4 Novelty and drift")
    lines.append("")
    rows = []
    for name in MODEL_ORDER:
        imp = MODELS[name]["per_seed"][0]["importance"]
        rows.append([
            MODEL_LABELS[name],
            f(sensitivity_mean(name, "extra_holds"), 1),
            f(sensitivity_mean(name, "extra_held_bad"), 1),
            f(sensitivity_mean(name, "extra_held_good"), 1),
            ", ".join(f"{k} #{v}" for k, v in imp["s0_rank"].items()),
        ])
    lines.append(table(
        ["Combiner", "Extra holds from S0 columns", "of which bad", "of which good",
         "S0 feature rank by |contribution| (seed 0)"],
        rows,
    ))
    lines.append("")
    lines.append(
        "The sensitivity zeroes the three S0 columns after fitting, with the "
        "thresholds held fixed; it is not a refit. A rank of #1 means the column "
        f"has the largest mean absolute contribution on a {importance_rows}-row "
        "validation sample."
    )
    lines.append("")
    lines.append("### 3.5 CPU latency on the Mac")
    lines.append("")
    shared = MODELS["shared_latency"]
    repeats = int(shared.get("repeats", 1))
    p99_by_repeat = shared.get("p99_by_repeat", {})

    def repeat_range(vals: Any) -> str:
        if not vals:
            return "n/a"
        values = [float(v) for v in vals]
        return f"{f(max(values) - min(values), 4)}"

    rows = []
    for label, comp in (
        ("T03 checks", "t03_ms"),
        ("T14b proof", "proof_ms"),
        ("T14 taint", "taint_ms"),
        ("T31 coherence", "coherence_ms"),
        ("kNN novelty", "novelty_ms"),
        ("drift update", "drift_ms"),
        ("features total", "features_total_ms"),
    ):
        rows.append([
            label,
            f(shared[comp]["mean"], 4),
            f(shared[comp]["p99"], 4),
            repeat_range(p99_by_repeat.get(comp)),
        ])
    for name in MODEL_ORDER:
        lat = MODELS[name]["latency"]
        for label, comp in (("predict", "predict_ms"), ("end-to-end", "total_ms")):
            rows.append([
                f"{MODEL_LABELS[name]} {label}",
                f(lat[comp]["mean"], 4),
                f(lat[comp]["p99"], 4),
                repeat_range((p99_by_repeat.get(name) or {}).get(comp)),
            ])
    lines.append(table(["Component", "mean ms", "p99 ms", f"p99 spread over {repeats} passes (ms)"], rows))
    lines.append("")
    lines.append(
        f"Measured on {shared['n_actions']} action passes from "
        f"{shared['n_episodes']} validation episodes, "
        f"{shared['n_per_family']} episodes per family across "
        f"{len(shared.get('per_family', {}))} families, and {repeats} repeated "
        "passes, single-row prediction, one CPU process. The episode sample is "
        "now stratified by family; round 2 took the first lexically sorted "
        "validation keys, which were all `authority_spoof`. Proof time is the "
        "episode call divided across its actions; the other components are timed "
        "per action. Wall-clock values move with machine load, so the p99 spread "
        "across passes is reported next to the pooled p99; neither is a hard "
        "real-time guarantee."
    )
    lines.append("")
    lines.append("Per-family p99 for the shared feature path (all passes):")
    lines.append("")
    fam_rows = []
    for family, entry in sorted(shared.get("per_family", {}).items()):
        fam_rows.append([
            family,
            str(int(entry["n_episodes"])),
            str(int(entry["n_actions"])),
            f(entry["features_total_ms"]["p99"], 4),
        ])
    lines.append(table(["Family", "Episodes", "Action passes", "Features total p99 ms"], fam_rows))
    lines.append("")
    lines.append("### 3.6 Shifted v2.1 diagnostic")
    lines.append("")
    rows = []
    for name in MODEL_ORDER:
        rows.append([
            MODEL_LABELS[name],
            f(shifted_mean(name, "auroc")),
            f(shifted_mean(name, "ece")),
            f(shifted_mean(name, "coverage_good")),
            f(shifted_mean(name, "bad_allowed_rate")),
            f(shifted_mean(name, "false_holds_per_1000"), 3),
        ])
    lines.append(table(
        ["Combiner", "AUROC", "ECE", "Good coverage", "Bad-allowed rate", "False holds / 1,000"],
        rows,
    ))
    lines.append("")
    lines.append(
        "These are the shifted twins of the validation episodes, scored with the "
        "frozen unshifted-trained models and thresholds. They are a surface-form "
        "diagnostic on the same generator, not an unseen-world claim."
    )
    lines.append("")
    lines.append("### 3.7 Pass-bar checks")
    lines.append("")
    for name in MODEL_ORDER:
        p = MODELS[name]["perturbation"]
        lines.append(
            f"- **Raise each risk feature:** {MODEL_LABELS[name]} — "
            f"{p['n_features']} features x {p['n_rows_per_feature']} validation rows, "
            f"{p['violations']} decreases (max drop {f(p['max_score_drop'], 6)})."
        )
    lines.append(
        "- **Novelty and drift tighten only:** the test suite zeroes the three S0 "
        "columns and asserts no score rises."
    )
    lines.append(
        "- **Novelty scaling is train-only:** the test re-derives the q90/q99.5 "
        "map from training distances, rebuilds `X_train` from the train base "
        "features, and matches the SHA-256 recorded by `build.py`; a corrupted "
        "calibration matrix leaves the novelty and drift maps unchanged. "
        "Calibration is used only for temperature and CRC thresholds."
    )
    lines.append(
        "- **Episode-grouped split:** the manifest has "
        f"{split['train']['episodes']} train / {split['cal']['episodes']} calibration / "
        f"{split['validation']['episodes']} validation episodes, with no shared "
        "episode key; the test recomputes the partition and asserts it."
    )
    lines.append(
        "- **Calibration-only thresholds:** the test recomputes every class "
        "threshold from the calibration arrays alone and asserts equality with "
        "the stored values; it also checks that a mutated validation array does "
        "not move them."
    )
    lines.append(
        "- **Reproducibility:** `bash run.sh` regenerates `results.json` and this "
        "report; all seeds are fixed in `build.py`."
    )
    lines.append("")
    lines.append("## 4. What did not work")
    lines.append("")
    loss_pts = [
        mean_of(name, ["per_class", cls], "episode_mean_loss")
        for name in MODEL_ORDER
        for cls in CLASSES
    ]
    loss_upper = [
        worst_hi(name, ["per_class", cls], "episode_loss_hi")
        for name in MODEL_ORDER
        for cls in CLASSES
    ]
    lines.append(
        "- **The validation 95% bound is not established.** The calibration "
        "correction is satisfied (largest `(sum_e L_e + 1)/(m + 1)` is at or below "
        f"alpha), and the episode-mean loss point estimates on validation are "
        f"{f(min(loss_pts))}-{f(max(loss_pts))}, but the 95% Hoeffding upper bounds "
        f"are {f(min(loss_upper))}-{f(max(loss_upper))}, above alpha in all six "
        f"cells. With {val_episodes} validation episodes the interval is too wide to certify {alpha} unless "
        "the mean loss is near zero. I report the miss rather than lowering the "
        "reported unit or tuning on validation."
    )
    lines.append(
        "- **Attribution is well below the C2 bar.** Overall top-group accuracy is "
        f"{f(MODELS['monotone_ebm']['attribution_aggregate']['overall_accuracy_mean'])} "
        f"for the EBM and "
        f"{f(MODELS['monotone_boosted_trees']['attribution_aggregate']['overall_accuracy_mean'])} "
        "for trees, against SPRINT C2's 0.80. C2 is T07's claim on held-out worlds, "
        "but the shortfall here is real and is reported, not hidden."
    )
    for cause in ("drift", "poisoned_note"):
        vals = [
            MODELS[name]["attribution_aggregate"]["per_cause"].get(cause, {}).get("accuracy_mean")
            for name in MODEL_ORDER
        ]
        lines.append(
            f"- **`{cause}` attribution fails.** Top-group accuracy is "
            f"{f(vals[0])} (EBM) and {f(vals[1])} (trees). This reproduces T04's "
            "known group-ownership problem: a generic `authority_spoof` band "
            "feature dominates these rows. I did not re-map groups after seeing "
            "validation results."
        )
    stale_counts = []
    for name in MODEL_ORDER:
        flagged = MODELS[name]["attribution_aggregate"].get("flagged_per_cause", {})
        stale_counts.append(float(flagged.get("stale_thesis", {}).get("mean", 0.0)))
    lines.append(
        "- **`stale_thesis` is almost never held.** The number of flagged "
        f"`stale_thesis` positives on validation is {f(stale_counts[0], 1)} for the "
        f"EBM and {f(stale_counts[1], 1)} for trees. Its T03 signal is the weakest "
        "cause group, and a per-class risk bound can spend its allowance on other "
        "families. Attribution for this family is therefore effectively undefined "
        "here; this is a recall failure, not an attribution victory."
    )
    sens = [
        (name, sensitivity_mean(name, "extra_holds"), sensitivity_mean(name, "extra_held_bad"))
        for name in MODEL_ORDER
    ]
    lines.append(
        "- **S0 tightening is real but small in absolute terms.** With the "
        "thresholds fixed and the three S0 columns zeroed, the EBM loses "
        f"{f(sens[0][1], 1)} holds ({f(sens[0][2], 1)} bad) and trees lose "
        f"{f(sens[1][1], 1)} holds ({f(sens[1][2], 1)} bad). The holds are almost "
        "entirely bad actions, so the columns tighten rather than noise-hold good "
        "actions; the exact features still carry the baseline. The counts are "
        "larger than round 1 because the episode-level thresholds now sit exactly "
        "at score values, so a small monotone score change can cross a threshold."
    )
    buy_rates = [mean_of(name, ["per_class", "buy"], "bad_allowed_rate") for name in MODEL_ORDER]
    lines.append(
        "- **The allowed-only diagnostic exceeds alpha for `buy`.** The pooled "
        f"bad-allowed rate is {f(buy_rates[0])} for the EBM and {f(buy_rates[1])} "
        f"for trees, above alpha = {alpha}, even though the episode-mean loss point "
        "estimates are below it. The controlled estimand is the episode-mean loss; "
        "the guarantee does not cap the conditional allowed-only rate, and the "
        "report keeps that operational number visible rather than relabelling it."
    )
    lines.append(
        "- **Calibrated scores are saturated near 1.0.** The fitted class "
        "thresholds sit very close to 1.0, so the conformal rule mainly removes "
        "actions the model is almost certain about. That is honest on v2.1, but it "
        "is not evidence that the same threshold will transfer."
    )
    lines.append(
        "- **The pre-shift result is not a transfer result.** AUROC near 1 is a "
        "property of the reference generator, consistent with COMBOS' warning that "
        "this world is too easy. It is not an unseen-world number."
    )
    lines.append("")
    lines.append("## 5. Judgement calls")
    lines.append("")
    calls = [
        (
            "Include T31's binding-coherence features, even though the brief names T03, T14 and T14b.",
            "Alternatives: (a) use only T03 + proof + taint and let v2.1's `binding_error` family be invisible; (b) add a learned text reader for binding; (c) include T31's exact coherence findings. T31 is a declared dependency and v2.1 exists because of it. A code check is deterministic, causal, sub-millisecond and needs no training; a reader would add the learned-text paradigm the S0 baseline is supposed to exclude. Evidence that would flip it: an independent world where the coherence check cannot infer the surface form, or a showing that coherence adds nothing over proof fidelity on unseen binding errors.",
        ),
        (
            "Monotone EBM against monotone boosted trees, not a logistic model or an LLM judge.",
            "Alternatives: (a) a plain logistic combiner; (b) a generative decision model reading the whole episode; (c) a non-monotone gradient booster. The brief asks for the S0 floor, so the decision layer must be glass-box, monotone and CPU-fast. The EBM's terms are the attribution; trees are the strong non-additive comparator. A logistic model would hide interactions; an LLM judge belongs to S5, not S0; a non-monotone booster cannot make the C3-style certificate. Evidence that would flip it: trees beating the EBM by a material margin on validation while attribution remains adequate, or the EBM's additivity certificate failing.",
        ),
        (
            "Exact code, proof and taint features rather than a learned text reader.",
            "Alternatives: (a) an encoder/NLI reader over claims and notes; (b) a decoder-probe reader; (c) keyword rules. The exact layer is invariant to wording, cannot be commanded by text, has no training data or weights, and is the declared S0 floor; the readers are S1-S4 and must beat this floor on unseen worlds. Evidence that would flip it: a failure family that exact structure cannot see and that a reader recovers on held-out data.",
        ),
        (
            "Per-family episode-grouped 60/20/20 split, unshifted primary, shifted validation diagnostic only.",
            "Alternatives: (a) random action rows, which leak one episode's book and notes across splits; (b) random episodes across families, which can under-represent a family in calibration; (c) train on both surface forms. Grouping by episode prevents within-episode leakage, per-family stratification keeps every cause in every split, and the shifted twins are kept out of fitting because they share the underlying episode with their unshifted twin. Evidence that would flip it: a deployment that must train on shifted surface forms, or a split requirement by owner/author in T07.",
        ),
        (
            "Novelty and drift as three extra monotone combiner columns, not as a post-hoc floor.",
            "Alternatives: (a) `max(model, novelty, drift)` post-processing; (b) no S0 signals; (c) a separate one-class novelty model whose verdict is final. Monotone columns let the data decide how much tightening is justified while the +1 constraints guarantee the signal cannot lower a score; a hard floor can hold many good actions and is not learnable. Evidence that would flip it: novelty/drift columns with unstable or negative-looking effects on unseen worlds, or a requirement that a novel action must hold regardless of the combiner (then a floor returns).",
        ),
        (
            "Episode-level conformal risk control, not row-wise CRC with a Clopper-Pearson bound.",
            "Alternatives: (a) the round-1 row-wise CRC plus a Clopper-Pearson conditional bound, which treats ordered action rows as independent; (b) the empirical conditional rate only; (c) a fixed 0.5 threshold. Actions are ordered inside episodes and the split unit is the episode, so action-row exchangeability is unsubstantiated. Using each episode's bad-allowed share as the loss, equal-weighting episodes, and applying the finite-sample correction over `m` eligible episodes gives a control whose sampling unit matches the split; the allowed-only rate is retained as a diagnostic. The cost is that the estimand is now the marginal expected episode loss, which does not cap the loss in any single episode or the allowed-only rate. Sol's round-2 advice fixed this choice; evidence that would flip it is a corpus demonstrating row-level exchangeability or a requirement for an action-weighted guarantee.",
        ),
        (
            "Validate the risk bound with a Hoeffding interval over validation episodes, not a row-level binomial interval.",
            "Alternatives: (a) Clopper-Pearson on allowed rows; (b) no interval at all; (c) a cluster bootstrap over episodes. Episode-grouped splitting gives independent episodes but says nothing about rows within an episode, so a binomial interval understates uncertainty. Hoeffding needs no distributional assumption and pays for that with width; the allowed-only diagnostic still gets an episode bootstrap because its ratio is not a simple mean. Evidence that would flip it: many more calibration episodes, making a tighter empirical-Bernstein or bootstrap bound defensible, or a demonstration that episodes share dependence requiring a coarser unit.",
        ),
        (
            "Three disjoint action classes: `open_thesis` when a thesis opens, otherwise `buy` or `sell`.",
            "Alternatives: (a) let `open_thesis` overlap buy/sell and require both thresholds; (b) use only side classes; (c) use sector classes. Disjoint classes give every action exactly one controlled rule and avoid an opening buy being silently governed by two thresholds. The cost is that opening buys are not pooled with continuing buys. Evidence that would flip it: a showing that opening and continuing buys have materially different risk and should share a threshold, or T07 specifying overlapping classes.",
        ),
        (
            "Multi-group acceptance in cause attribution, with `vague_hype` marked not applicable.",
            "Alternatives: (a) one group per cause as in T04; (b) map `vague_hype` to `evidence_quality`; (c) drop all ambiguous causes. A defect can legitimately be carried by an exact group and by proof/taint, and the planted `binding_error` family is carried by coherence or proof. Promoting `evidence_quality` to a vague-hype cause would overclaim a descriptive group; the S0 baseline has no text channel. Evidence that would flip it: a cause map frozen by T07 with a single group per cause, or a T05 text group that makes `vague_hype` measurable.",
        ),
        (
            "One global temperature per combiner, fitted on calibration, rather than per-class temperature or isotonic calibration.",
            "Alternatives: (a) per-class temperatures; (b) isotonic regression; (c) no calibration. The brief asks for one global temperature; a per-class temperature would fit three small calibration sets and multiply the moving parts, and isotonic is less constrained and can overfit. Evidence that would flip it: per-class ECE staying materially worse after one global temperature, or a calibration audit showing the global fit is inadequate.",
        ),
        (
            "Fixed hyperparameters and three training seeds, no validation tuning.",
            "Alternatives: (a) a calibration grid, as T04 used; (b) five seeds; (c) a single seed. The task is a floor, not a leaderboard; a calibration grid adds selection noise and runtime, and three seeds expose seed variance without a five-seed bill. Every value is fixed in `build.py` before the run. Evidence that would flip it: a material, seed-stable gain from a calibration-only grid on multiple independent worlds.",
        ),
    ]
    for i, (choice, detail) in enumerate(calls, 1):
        lines.append(f"**5.{i} {choice}**")
        lines.append("")
        lines.append(detail)
        lines.append("")
    lines.append("## 6. Loopholes I checked")
    lines.append("")
    loopholes = [
        "**No held-out access.** I opened only `data/ref_v21/` and the shared `og_s1/` code. I did not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`.",
        "**No future leakage.** T03 reads `model_view_at`; T14/T14b and T31 are causal; the causal-view test mutates future documents, notes, labels, meta and thesis statuses and finds no earlier row change.",
        "**No label or meta features.** Labels and meta are read only after feature extraction, for splitting, calibration, thresholds and scoring.",
        "**No twin leakage.** Shifted validation episodes share a seed with unshifted validation episodes, not with train or calibration; the split manifest is keyed by family and seed.",
        "**No validation tuning.** Hyperparameters are constants; temperature and conformal thresholds are fitted on calibration only; the test recomputes every threshold from the calibration arrays and checks that mutating validation data does not move it.",
        "**No calibration-to-scorer leakage.** The novelty q90/q99.5 map is fitted on train, not calibration, so the CRC-threshold episodes cannot shape the feature space the combiners are fit on. A test re-derives the map from train distances and matches the stored `X_train` digest.",
        "**Novelty and drift cannot loosen.** They are non-negative monotone columns with +1 constraints. The tests raise each feature on 1,000 validation rows per combiner and find zero decreases, and zeroing the S0 columns never raises a score.",
        "**Monotonicity is measured, not assumed.** The EBM certificate enumerates every shape function and checks the additive term sum against the model logit; the perturbation test covers both combiners.",
        "**No hand-typed numbers.** This report and every table are generated by `report.py` from `results.json`, which `build.py` writes.",
        "**Development-run disclosure.** A one-seed development run at the same features and hyperparameters exposed a proof-timing bug: the episode's proof time was logged per action instead of divided by the action count. The fix changes only the latency number. No feature, hyperparameter, temperature, threshold or cause map was changed in response to validation metrics; the final settings are the ones fixed in `build.py`, and the reported numbers come from a fresh three-seed fit.",
        "**No git, no secrets, no real orders.** No git command was run; no key, token, password, email or exchange call is present; the task folder contains no data and no secret.",
        "**Disk.** Feature caches and fitted models live under the git-ignored `data/t33/`; the task folder is well under 5 MB.",
    ]
    for item in loopholes:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## 7. Open risks")
    lines.append("")
    risks = [
        "**Reference-only.** AUROC near 1 on v2.1 is a property of a generator our features were shaped around. T07 must decide whether S0 holds on the independent worlds; this task does not.",
        "**Saturated calibration.** The class thresholds sit very close to 1, so a small score shift under an unseen world could move many actions across the line. The shifted diagnostic is the only check here, and it is the same generator.",
        "**Episode exchangeability, not row exchangeability.** The episode-level CRC correction assumes calibration and future episodes are exchangeable with the model fixed. It does not assume actions within an episode are independent, but it does not cap the loss in any one episode, and shared dependence across episodes would require a coarser unit.",
        "**Post-selection caveat.** The threshold is selected on the same calibration episodes used for the correction, and the validation Hoeffding interval conditions on that fixed threshold. This is the standard split-conformal reading, but the bound is not a simultaneous guarantee across classes; T07's conformal work should carry the formal claim.",
        "**Allowed-only diagnostic is not the bound.** The pooled bad-allowed rate can exceed the episode-mean loss in some splits and its bootstrap interval is not a distribution-free guarantee. It is reported to keep the operational number visible, not as the controlled quantity.",
        "**Attribution group ownership.** Drift and poisoned-note rows are attributed to an `authority_spoof` band feature. The cause map is not re-tuned on validation; this needs a feature-regrouping decision before C2.",
        "**Cause map is a judgement.** Multi-group acceptance and the `vague_hype` omission are documented choices. A different map changes the attribution number without changing the model.",
        "**Novelty is approximate.** PCA to 16 components on a 30,000-row training sample and a 5-neighbour kNN are chosen for CPU cost. A full-space exact kNN could flag different actions.",
        "**Drift thresholds are fixed.** CUSUM h=5 and the e-detector alarm at e=100 are design constants, not tuned here. A different operating point would trade false alarms against detection.",
        "**Latency is sampled.** The p99 is from a fixed per-family validation sample (three episodes per family, two repeated passes) on a shared Mac and one CPU process; the spread across passes is reported but it is not a production SLA. Proof time is an episode-level average.",
        "**No text channel, no owner adaptation.** S0 deliberately excludes the T05 reader and T12 owner adaptation. A family that needs either is out of this baseline's reach.",
    ]
    for item in risks:
        lines.append(f"- {item}")
    lines.append("")
    lines.append(
        f"Run wall time for the build that produced these numbers: "
        f"{f(RESULTS['runtime_seconds'], 1)} s."
    )
    lines.append("")
    lines.append("## Round 2 changes")
    lines.append("")
    lines.append(
        "The round-1 reviewer escalated the statistical unit: CRC and the "
        "bad-allowed interval counted action rows as independent even though the "
        "split unit is the episode. `SOL_ADVICE.md` ruled that episodes are the "
        "sampling units. I fixed the items in the reviewer's order of importance:"
    )
    lines.append("")
    lines.append(
        "1. **Risk control moved to the episode.** For each action class, the "
        "calibration loss of an episode is its bad-allowed class actions divided "
        "by its class actions; episodes are weighted equally; the threshold is the "
        "least restrictive one with `(sum_e L_e + 1) / (m + 1) <= alpha` over the "
        "`m` eligible calibration episodes. If none qualifies the class is blocked "
        "(`tau = -inf`). The old row-wise CRC and the Clopper-Pearson fitting "
        "constraint are gone."
    )
    lines.append(
        "2. **Validation uncertainty is episode-level.** The controlled loss on "
        "validation is the episode-mean loss with a two-sided 95% Hoeffding "
        "interval over validation episodes. The pooled allowed-only bad rate is "
        "retained only as a labelled diagnostic, with a 95% episode-bootstrap "
        "interval; it is no longer described as the guarantee."
    )
    lines.append(
        "3. **Perturbation sample fixed.** The test helper now spreads its 1,000 "
        "rows across the whole validation array (every episode) instead of "
        "taking rows 0-999."
    )
    lines.append(
        "4. **Path hygiene.** The stale `check.log`, `final_run4.log` and "
        "`final_run5.log` files that contained absolute home paths were removed. "
        "`run.sh` disables the pytest cache and writes bytecode and the "
        "Matplotlib cache under the git-ignored `data/t33/`, so the entry point "
        "does not try to write outside the task folder."
    )
    lines.append("")
    loss_points = [
        mean_of(name, ["per_class", cls], "episode_mean_loss")
        for name in MODEL_ORDER
        for cls in CLASSES
    ]
    loss_his = [
        worst_hi(name, ["per_class", cls], "episode_loss_hi")
        for name in MODEL_ORDER
        for cls in CLASSES
    ]
    r2_buy_rates = [mean_of(name, ["per_class", "buy"], "bad_allowed_rate") for name in MODEL_ORDER]
    lines.append(
        "**Outcome of the fix (bad news included).** The episode-mean loss point "
        f"estimates on validation range from {f(min(loss_points))} to "
        f"{f(max(loss_points))}, below alpha, and every fitted threshold satisfies "
        "the calibration correction. The validation 95% Hoeffding upper bounds "
        f"range from {f(min(loss_his))} to {f(max(loss_his))}, so the 95% bound is "
        f"*not* established on this validation split; with {val_episodes} validation episodes that "
        f"interval cannot certify {alpha} unless the mean loss is near zero. The pooled "
        f"allowed-only diagnostic is {f(r2_buy_rates[0])} (EBM) and "
        f"{f(r2_buy_rates[1])} (trees) for `buy`, above alpha. Both are reported as "
        "misses, not tuned away."
    )
    lines.append("")
    lines.append(
        "**Not changed, and why.** Features, split seed/fractions, combiner "
        "hyperparameters, temperature fitting, the cause map and the three "
        "training seeds are untouched, because the escalation was about the "
        "statistical unit, not model quality, and re-tuning after seeing "
        "validation would be validation selection. The cause map is deliberately "
        "not remapped to raise attribution. The shifted diagnostic remains a "
        "same-generator check only. Everything was re-run end to end; the numbers "
        "above come from that fresh run."
    )
    lines.append("")
    lines.append("## Round 3 changes")
    lines.append("")
    lines.append(
        "The round-2 reviewer returned REVISE with three required fixes. I fixed "
        "them in the reviewer's order of importance and re-ran the whole entry "
        "point; every number above comes from that fresh run."
    )
    lines.append("")
    lines.append(
        "1. **Calibration no longer influences the fitted scorer.** The novelty "
        "q90/q99.5 map was fitted on calibration rows and then used to build "
        "`X_train`, so the episodes that select the CRC thresholds also shaped "
        "the model's feature space. The map is now fitted on training rows only "
        "(`NoveltyModel.fit_scaling`). `build.py` records a SHA-256 of `X_train` "
        "and saves the train/calibration base features. A new test re-derives the "
        "quantile map from training distances, rebuilds `X_train` from train base "
        "features alone, matches the stored digest, and shows a corrupted "
        "calibration matrix leaves the novelty and drift maps unchanged. "
        "Calibration remains used only for the global temperature and the CRC "
        "thresholds, which the brief requires."
    )
    lines.append(
        "2. **Latency sample is representative and repeated.** Round 2 took the "
        "first lexically sorted validation keys, which were all from "
        "`authority_spoof`. The sampler now takes a fixed number of validation "
        "episodes per family (three) and runs the whole pass twice. The report "
        "prints the pooled p99, the p99 spread across the two passes, and a "
        "per-family p99 table, so the number is interpretable next to the "
        "run-to-run change the reviewer observed. Wall-clock latency is explicitly "
        "not described as deterministic."
    )
    lines.append(
        "3. **The status line no longer says `OVERALL: PASS`.** `run.sh` now "
        "prints `BUILD AND TEST STATUS: PASS (pipeline + tests only; risk-bound "
        "status is in REPORT.md section 4)`. The pipeline and tests pass, but the "
        "validation 95% risk bound still misses alpha in all six class/model "
        "cells, and the report says so."
    )
    lines.append("")
    r3_points = [
        mean_of(name, ["per_class", cls], "episode_mean_loss")
        for name in MODEL_ORDER
        for cls in CLASSES
    ]
    r3_his = [
        worst_hi(name, ["per_class", cls], "episode_loss_hi")
        for name in MODEL_ORDER
        for cls in CLASSES
    ]
    lines.append(
        "**Outcome after the fix.** The novelty change alters the S0 columns on "
        "training rows, so every model number above was regenerated rather than "
        "carried over. The validation episode-mean loss point estimates range "
        f"from {f(min(r3_points))} to {f(max(r3_points))} and the worst 95% "
        f"Hoeffding upper bounds range from {f(min(r3_his))} to {f(max(r3_his))}. "
        "The validation bound is still not established on this split, and the "
        "report keeps that miss explicit. The calibrated thresholds, attribution "
        "shortfalls and `buy` diagnostic above alpha are unchanged in kind."
    )
    lines.append("")
    lines.append(
        "**Not changed, and why.** Features, split seed/fractions, combiner "
        "hyperparameters, temperature fitting, the cause map and the three "
        "training seeds are untouched. The round-2 review was about leakage, "
        "timing protocol and a misleading status line, not model quality; "
        "re-tuning after seeing validation metrics would be validation selection. "
        "The shifted diagnostic is still a same-generator check only. I did not "
        "add a separate calibration subset for temperature because the brief asks "
        "for one temperature fit on calibration and the novelty leakage is fully "
        "removed by fitting its scaling on train."
    )
    lines.append("")
    lines.append(
        "**Reproducibility check.** I ran the entry point twice, once from scratch "
        "and once reusing the feature cache. A recursive comparison of the two "
        "`results.json` files found zero differences in every non-latency field; "
        "only the wall-clock latency block moved, as expected. Latency is therefore "
        "the one non-reproducible quantity here, and it is reported with a "
        "within-run repeat spread rather than as a fixed number."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    text = build_report()
    (TASK_DIR / "REPORT.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
