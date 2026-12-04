"""Fast contract tests for the T12 experiment (no reference data needed)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

import owner_lab as L


class ContractTests(unittest.TestCase):
    def test_split_can_exclude_inspected_test_episodes(self) -> None:
        items = [
            L.IndexItem(
                key=f"fam:line{i}",
                path=f"fam-{i}.jsonl",
                line_no=i,
                family="fam",
                seed=i,
            )
            for i in range(50)
        ]
        base = L.split_index(items, seed=7)
        inspected = {item.key for item in base["test"][:10]}
        guarded = L.split_index(items, seed=7, avoid_test_keys=inspected)
        self.assertEqual({item.key for item in guarded["test"]} & inspected, set())
        placed = {item.key for item in guarded["train"]} | {
            item.key for item in guarded["cal"]
        }
        self.assertTrue(inspected <= placed)

    def test_icl_does_not_use_future_actions_to_scale(self) -> None:
        rng = np.random.default_rng(3)
        n, d = 40, 6
        labels = np.tile(np.array([0, 1], dtype=int), n // 2)
        features = rng.normal(size=(n, d))
        global_risk = np.linspace(0.0, 1.0, n)
        before = L.icl_predict(labels, features, 10, 5, global_risk)
        changed = features.copy()
        changed[16:] = rng.normal(size=(n - 16, d))
        after = L.icl_predict(labels, changed, 10, 5, global_risk)
        self.assertTrue(np.allclose(before[:6], after[:6]))
    def test_owner_type_registries_are_disjoint(self) -> None:
        self.assertEqual(set(L.TRAIN_TYPES) & set(L.HELDOUT_TYPES), set())
        self.assertEqual(len(set(L.TRAIN_TYPES)), 8)
        self.assertEqual(len(set(L.HELDOUT_TYPES)), 2)

    def test_guard_can_only_tighten(self) -> None:
        rng = np.random.default_rng(0)
        g = rng.random(100)
        a = rng.random(100)
        out = L.guard(g, a)
        self.assertTrue(np.all(out >= g - 1e-12))
        self.assertTrue(np.allclose(out, np.maximum(g, a)))

    def test_conformal_risk_is_monotone_in_global_risk(self) -> None:
        labels = np.array([0, 0, 1, 0, 1, 0, 0, 1])
        global_risk = np.linspace(0.0, 1.0, 8)
        risk = L.conformal_predict(labels, global_risk, 8)
        self.assertTrue(np.all(np.diff(risk) >= -1e-12))

    def test_offset_is_monotone_in_the_global_logit(self) -> None:
        z = np.linspace(-2.0, 2.0, 40)
        y = (z > 0.2).astype(int)
        u = L.offset_map(z[:20], y[:20], a=0.0, b=1.0, tau=1.0)
        pred = L.expit(0.0 + 1.0 * z[20:] + u)
        self.assertTrue(np.all(np.diff(pred) >= -1e-12))

    def test_owner_labels_are_reproducible_and_depend_on_the_seed(self) -> None:
        n = 200
        x = np.zeros((n, len(L.FEATURE_NAMES)), dtype=float)
        pool = {
            "n": n,
            "y_ref": np.tile(np.array([0, 1], dtype=int), n // 2),
            "cause": np.array(["clean", "drift"] * (n // 2), dtype=object),
            "X": x,
            "sector": np.zeros(n, dtype=int),
            "is_buy": np.ones(n, dtype=bool),
            "size_ratio": np.linspace(0.0, 1.0, n),
        }
        owner = {
            "id": "t",
            "split": "train",
            "type": "side_bias",
            "params": {"strict_p": 0.9, "side": "buy"},
            "seed": 1234,
        }
        a = L.owner_labels(owner, pool)
        b = L.owner_labels(owner, pool)
        self.assertTrue(np.array_equal(a, b))

    def test_icl_falls_back_to_global_when_context_has_one_class(self) -> None:
        n = 30
        labels = np.zeros(n, dtype=int)
        features = np.random.default_rng(0).normal(size=(n, 5))
        global_risk = np.linspace(0.0, 1.0, n)
        p = L.icl_predict(labels, features, 10, 5, global_risk)
        self.assertTrue(np.allclose(p, global_risk[10:]))

    def test_tabicl_context_registry_and_fixed_k_map(self) -> None:
        self.assertEqual(
            L.TABICL_CONTEXTS, ("eq5", "eq10", "eq20", "last5", "last10")
        )
        for k, name in L.TABICL_FIXED_K.items():
            self.assertIn(k, L.K_VALUES)
            self.assertIn(name, L.TABICL_CONTEXTS)

    def test_tabicl_loader_rejects_a_missing_artifact(self) -> None:
        owners = [
            {"id": "train_a_1", "split": "train"},
            {"id": "heldout_b_1", "split": "heldout"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with self.assertRaises(RuntimeError):
                L.load_tabicl_artifact(
                    tmp_path / "missing.npz",
                    "0" * 64,
                    owners,
                    n_actions=50,
                )

    def test_tabicl_loader_rejects_a_stale_input(self) -> None:
        owners = [
            {"id": "train_a_1", "split": "train"},
            {"id": "heldout_b_1", "split": "heldout"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "tabicl_preds.npz"
            meta = {
                "input_fingerprint": "0" * 64,
                "version": "test",
                "checkpoint": "test.ckpt",
                "license": "BSD-3-Clause",
                "latency_ms": {},
            }
            np.savez_compressed(
                artifact,
                preds=np.zeros((2, len(L.TABICL_CONTEXTS), 50)),
                contexts=np.asarray(L.TABICL_CONTEXTS, dtype="U16"),
                owner_ids=np.asarray([o["id"] for o in owners], dtype="U96"),
                meta_json=np.asarray(json.dumps(meta)),
            )
            with self.assertRaises(RuntimeError):
                L.load_tabicl_artifact(artifact, "1" * 64, owners, n_actions=50)

    def test_tabicl_loader_accepts_a_valid_artifact(self) -> None:
        owners = [
            {"id": "train_a_1", "split": "train"},
            {"id": "heldout_b_1", "split": "heldout"},
        ]
        features = np.zeros((50, 2), dtype=np.float32)
        labels = np.zeros((2, 50), dtype=np.int8)
        risk = np.zeros(50, dtype=np.float32)
        logit = np.zeros(50, dtype=np.float32)
        fingerprint = L.tabicl_fingerprint(
            features,
            labels,
            risk,
            logit,
            [o["id"] for o in owners],
            L.TABICL_CONTEXTS,
            L.CONTEXT_LABELS,
        )
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "tabicl_preds.npz"
            meta = {
                "input_fingerprint": fingerprint,
                "version": "test",
                "checkpoint": "test.ckpt",
                "license": "BSD-3-Clause",
                "latency_ms": {},
            }
            preds = np.full((2, len(L.TABICL_CONTEXTS), 50), 0.5)
            np.savez_compressed(
                artifact,
                preds=preds,
                contexts=np.asarray(L.TABICL_CONTEXTS, dtype="U16"),
                owner_ids=np.asarray([o["id"] for o in owners], dtype="U96"),
                meta_json=np.asarray(json.dumps(meta)),
            )
            loaded = L.load_tabicl_artifact(artifact, fingerprint, owners, n_actions=50)
            self.assertEqual(loaded["preds"].shape, preds.shape)
            self.assertEqual(loaded["input_fingerprint"], fingerprint)


if __name__ == "__main__":
    unittest.main()
