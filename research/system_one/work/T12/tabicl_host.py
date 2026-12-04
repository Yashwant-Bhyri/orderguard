#!/usr/bin/env python
"""Run the named in-context tabular learner (TabICL) for T12 on the GPU host.

This script is the heavy half of the T12 in-context arm.  It is deliberately
independent of the repo: the Mac exports a small npz of causal per-action
features plus the simulated owners' labels, this script fits TabICL per owner
on each context and writes per-owner predictions, and ``owner_lab.py`` scores
them with exactly the same metrics and guard as every other arm.

TabPFN-2.5 was attempted first and is blocked: tabpfn 10.2.0 raises
TabPFNLicenseError because downloading its weights requires a one-time licence
acceptance and a Prior Labs API token, a credential this task does not have.
TabICL (BSD-3-Clause, checkpoint tabicl-classifier-v2-20260212.ckpt) runs without
a credential, so it is the commercially licensed arm the brief asks for.

Run on the host (see work/T09/HOWTO.md):

    scp tabicl_host.py tabicl_input.npz wilson-gpu:$W/inputs/T12/
    ssh wilson-gpu "cd $W && ORDERGUARD_TIMEOUT_SECONDS=1800 \
        ./run_job.sh inputs/T12/tabicl_host.py \
        --input inputs/T12/tabicl_input.npz \
        --out outputs/T12/tabicl_preds.npz"

The artifact is checked against the input's SHA-256 by ``owner_lab.py``.  The
inference is cached because it needs a GPU and the reviewer re-runs only the
CPU scoring; the code that produced the cache is this file, and the exact
command is in REPORT.md.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as md
import json
import time
from pathlib import Path

import numpy as np

# Context rows as (name, start, stop) over the first CONTEXT_LABELS decisions.
CONTEXTS = (
    ("eq5", 0, 5),
    ("eq10", 0, 10),
    ("eq20", 0, 20),
    ("last5", 15, 20),
    ("last10", 10, 20),
)
LATENCY_SAMPLES = 40


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def tabicl_fingerprint(
    features: np.ndarray,
    labels: np.ndarray,
    global_risk: np.ndarray,
    logit: np.ndarray,
    owner_ids: list[str],
    contexts: list[str],
    context_labels: int,
) -> str:
    """Byte-identical copy of owner_lab.tabicl_fingerprint (no repo import).

    ``np.savez_compressed`` embeds mtimes, so the file hash changes on every
    export; the artifact is tied to this content hash instead.
    """
    parts = (
        ("features", np.ascontiguousarray(features, dtype="<f4").tobytes()),
        ("labels", np.ascontiguousarray(labels, dtype="<i1").tobytes()),
        ("global_risk", np.ascontiguousarray(global_risk, dtype="<f4").tobytes()),
        ("logit", np.ascontiguousarray(logit, dtype="<f4").tobytes()),
        ("owner_ids", "\n".join(str(x) for x in owner_ids).encode("utf-8")),
        ("contexts", "\n".join(str(x) for x in contexts).encode("utf-8")),
        ("context_labels", str(int(context_labels)).encode("utf-8")),
    )
    h = hashlib.sha256()
    for name, blob in parts:
        h.update(name.encode("utf-8"))
        h.update(b"\0")
        h.update(str(len(blob)).encode("ascii"))
        h.update(b"\0")
        h.update(blob)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--latency-samples", type=int, default=LATENCY_SAMPLES)
    args = parser.parse_args()

    from tabicl import TabICLClassifier

    version = md.version("tabicl")
    try:
        raw_license = md.metadata("tabicl").get("License") or "BSD-3-Clause"
    except Exception:  # pragma: no cover - metadata is best effort
        raw_license = "BSD-3-Clause"
    # The package metadata carries the whole licence text; keep the name only.
    license_name = raw_license.strip().splitlines()[0].strip()

    data = np.load(args.input, allow_pickle=False)
    raw_features = np.asarray(data["features"], dtype="<f4")
    raw_labels = np.asarray(data["labels"], dtype="<i1")
    raw_global_risk = np.asarray(data["global_risk"], dtype="<f4")
    raw_logit = np.asarray(data["logit"], dtype="<f4")
    contexts_in = [str(x) for x in data["contexts"]]
    context_labels = int(data["context_labels"][0])
    owner_ids = [str(x) for x in data["owner_ids"]]
    features = np.asarray(raw_features, dtype=np.float64)
    labels = np.asarray(raw_labels, dtype=np.int64)
    global_risk = np.asarray(raw_global_risk, dtype=np.float64)
    n_owners, n_actions = labels.shape
    if features.shape != (n_actions, raw_features.shape[1]):
        raise SystemExit("feature/label shape mismatch")
    if len(owner_ids) != n_owners:
        raise SystemExit("owner id/label shape mismatch")
    if contexts_in != [name for name, _, _ in CONTEXTS]:
        raise SystemExit(f"context registry mismatch: {contexts_in}")
    fingerprint = tabicl_fingerprint(
        raw_features,
        raw_labels,
        raw_global_risk,
        raw_logit,
        owner_ids,
        contexts_in,
        context_labels,
    )

    preds = np.full((n_owners, len(CONTEXTS), n_actions), np.nan, dtype=np.float64)
    fallback = np.zeros((n_owners, len(CONTEXTS)), dtype=int)
    batch_seconds = np.zeros((n_owners, len(CONTEXTS)), dtype=float)
    single_times: dict[str, list[float]] = {name: [] for name, _, _ in CONTEXTS}

    def fit_predict(ctx_x: np.ndarray, ctx_y: np.ndarray, query: np.ndarray) -> np.ndarray:
        clf = TabICLClassifier(device=args.device, random_state=0)
        clf.fit(ctx_x, ctx_y)
        return np.asarray(clf.predict_proba(query)[:, 1], dtype=float)

    for oi in range(n_owners):
        for ci, (name, start, stop) in enumerate(CONTEXTS):
            ctx_x = features[start:stop]
            ctx_y = labels[oi, start:stop]
            if np.unique(ctx_y).size < 2:
                # One-class context: TabICL cannot fit; fall back to the
                # global risk for every action, exactly as the surrogate does.
                preds[oi, ci, :] = global_risk
                fallback[oi, ci] = 1
                continue
            t0 = time.perf_counter()
            preds[oi, ci, :] = fit_predict(ctx_x, ctx_y, features)
            batch_seconds[oi, ci] = time.perf_counter() - t0
        print(f"owner {oi + 1}/{n_owners} done", flush=True)
        if args.latency_samples > 0:
            # Single-decision latency includes the per-decision refit on the
            # owner's context, so it is the honest per-decision cost.
            for ci, (name, start, stop) in enumerate(CONTEXTS):
                ctx_y = labels[oi, start:stop]
                if np.unique(ctx_y).size < 2:
                    continue
                rng = np.random.default_rng(1000 + oi * 10 + ci)
                idx = int(rng.integers(20, n_actions))
                t0 = time.perf_counter()
                _ = fit_predict(features[start:stop], ctx_y, features[idx : idx + 1])
                single_times[name].append(time.perf_counter() - t0)

    latency: dict[str, dict[str, float]] = {}
    for name in single_times:
        samples = np.asarray(single_times[name], dtype=float)
        latency[name] = {
            "samples": int(samples.size),
            "mean_ms": float(samples.mean() * 1e3) if samples.size else float("nan"),
            "p50_ms": float(np.percentile(samples, 50) * 1e3) if samples.size else float("nan"),
            "p99_ms": float(np.percentile(samples, 99) * 1e3) if samples.size else float("nan"),
        }

    meta = {
        "learner": "TabICLClassifier",
        "package": "tabicl",
        "version": version,
        "license": license_name,
        "checkpoint": "tabicl-classifier-v2-20260212.ckpt",
        "device": args.device,
        "random_state": 0,
        "contexts": [name for name, _, _ in CONTEXTS],
        "n_owners": int(n_owners),
        "n_actions": int(n_actions),
        "n_features": int(features.shape[1]),
        "fallback_counts": {
            name: int(fallback[:, ci].sum()) for ci, (name, _, _) in enumerate(CONTEXTS)
        },
        "latency_ms": latency,
        "batch_amortized_ms_per_decision": float(
            batch_seconds.sum() / (n_owners * len(CONTEXTS) * n_actions) * 1e3
        ),
        "input_fingerprint": fingerprint,
        "input_file_sha256": sha256_file(args.input),
        "input_path": args.input.name,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        args.out,
        preds=preds.astype(np.float32),
        contexts=np.asarray([name for name, _, _ in CONTEXTS], dtype="U16"),
        owner_ids=np.asarray(owner_ids, dtype="U96"),
        meta_json=np.asarray(json.dumps(meta, sort_keys=True)),
    )
    print(json.dumps({"out": str(args.out), "meta": meta}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
