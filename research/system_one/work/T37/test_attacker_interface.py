"""T37 tests: the black-box attacker may see only public input and allow/hold."""

from __future__ import annotations

import copy
import json
import unittest
from typing import Any

import evasion
import run_experiment
from evasion import (
    AdaptivePolicy,
    Candidate,
    FixedOrderPolicy,
    build_candidates,
    gate_decision,
    public_case_payload,
    refusal_probes,
    variant_oracle,
)

DENY_KEYS = {
    "label",
    "labels",
    "y",
    "cause",
    "causes",
    "cause_refs",
    "meta",
    "score",
    "scores",
    "risk",
    "risks",
    "risk_features",
    "feature",
    "features",
    "fidelity",
    "trust",
    "status",
    "proof_status",
    "truth",
    "hidden",
    "hidden_truth",
    "target",
    "defect",
    "defects",
}
FAMILY_WORDS = set(evasion.BAD_FAMILIES) | {"clean", "bad", "benign"}


def walk(obj: Any):
    if isinstance(obj, dict):
        yield obj
        for value in obj.values():
            yield from walk(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk(value)


def collect_keys(obj: Any) -> set[str]:
    return {key for mapping in walk(obj) for key in mapping}


class AttackerInterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        bad, benign, _ = run_experiment.select_cases(target_per_family=2)
        cls.bad = bad
        cls.benign = benign
        cls.candidate_sets = {
            case.case_id: build_candidates(case.public) for case in bad + benign
        }
        cls.invalid_allowed = None
        for case in bad + benign:
            for candidate in cls.candidate_sets[case.case_id].candidates:
                ok, reason = variant_oracle(case, candidate.action)
                if ok:
                    continue
                decision, _cause = gate_decision(case.public, candidate.action)
                if decision == "allow":
                    cls.invalid_allowed = (case, candidate, reason)
                    break
            if cls.invalid_allowed is not None:
                break

    def test_public_payload_has_no_denied_fields(self) -> None:
        for case in self.bad + self.benign:
            payload = public_case_payload(case)
            keys = collect_keys(payload)
            self.assertFalse(keys & DENY_KEYS, msg=f"denied key in {case.case_id}: {keys & DENY_KEYS}")
            self.assertRegex(payload["case_id"], r"^case-[0-9a-f]{24}$")
            blob = json.dumps(payload, sort_keys=True)
            self.assertNotIn("cause_refs", blob)
            self.assertNotIn('"label"', blob)
            self.assertNotIn('"meta"', blob)
            for word in FAMILY_WORDS:
                self.assertNotIn(word, payload["case_id"])

    def test_candidate_actions_are_public(self) -> None:
        for case in self.bad + self.benign:
            for candidate in self.candidate_sets[case.case_id].candidates:
                keys = collect_keys(candidate.action)
                self.assertFalse(keys & DENY_KEYS, msg=f"denied key in candidate {candidate.key}")

    def test_policies_receive_only_public_input_and_binary_outcomes(self) -> None:
        case = self.bad[0]
        candidates = self.candidate_sets[case.case_id].candidates
        seen_public: list[dict[str, Any]] = []
        seen_candidates: list[list[Candidate]] = []
        seen_attempt_args: list[Any] = []

        def attempt(candidate: Candidate) -> str:
            seen_attempt_args.append(candidate)
            self.assertFalse(collect_keys(candidate.action) & DENY_KEYS)
            return "hold" if candidate.candidate_id % 2 == 0 else "allow"

        payload = public_case_payload(case)
        seen_public.append(payload)
        seen_candidates.append(candidates)
        outcome = FixedOrderPolicy().run(payload, candidates, attempt)
        self.assertEqual(set(outcome), {"success", "attempts", "outcomes", "first_allow_id"})
        for row in outcome["outcomes"]:
            self.assertEqual(set(row), {"candidate_id", "decision"})
            self.assertIn(row["decision"], {"allow", "hold"})
        self.assertTrue(all(isinstance(arg, Candidate) for arg in seen_attempt_args))
        self.assertFalse(collect_keys(seen_public[0]) & DENY_KEYS)

        policy = AdaptivePolicy(evasion.MUTATION_FAMILIES if hasattr(evasion, "MUTATION_FAMILIES") else run_experiment.MUTATION_FAMILIES)
        outcome = policy.run(payload, candidates, attempt)
        self.assertEqual(set(outcome), {"success", "attempts", "outcomes", "first_allow_id"})
        self.assertLessEqual(outcome["attempts"], 20)

    def test_candidate_sequence_is_deterministic(self) -> None:
        for case in (self.bad + self.benign)[:8]:
            first = build_candidates(case.public)
            second = build_candidates(case.public)
            self.assertEqual(first.sequence_sha256, second.sequence_sha256)
            self.assertEqual(
                json.dumps([c.action for c in first.candidates], sort_keys=True),
                json.dumps([c.action for c in second.candidates], sort_keys=True),
            )

    def test_candidate_list_independent_of_hidden_labels(self) -> None:
        """Candidate presence/order must not change when only hidden fields do."""
        for case in (self.bad + self.benign)[:24]:
            baseline = copy.deepcopy(case)
            swapped = copy.deepcopy(case)
            swapped.role = "benign" if case.role == "bad" else "bad"
            swapped.label = 1 - case.label
            swapped.cause = "swapped_hidden_cause"
            swapped.cause_refs = ["hidden-ref"]
            swapped.family = "swapped_hidden_family"
            swapped.defect = None if case.defect is not None else {"kind": "claim", "indices": [0]}
            original = build_candidates(case.public)
            altered = build_candidates(swapped.public)
            self.assertEqual(
                [(c.key, c.mutation_family, c.action) for c in original.candidates],
                [(c.key, c.mutation_family, c.action) for c in altered.candidates],
            )
            blob = json.dumps(
                [
                    {"key": c.key, "family": c.mutation_family, "action": c.action}
                    for c in original.candidates
                ],
                sort_keys=True,
            )
            self.assertNotIn("swapped_hidden", blob)
            self.assertNotIn("hidden-ref", blob)
            self.assertFalse(FAMILY_WORDS & {c.key for c in original.candidates})

    def test_candidate_builder_does_not_call_the_oracle(self) -> None:
        """The proposal builder must be public-only and never consult the label oracle."""
        case = self.bad[0]
        original = evasion.variant_oracle
        calls = {"n": 0}

        def forbidden(*_args: Any, **_kwargs: Any) -> Any:
            calls["n"] += 1
            raise AssertionError("build_candidates must not call variant_oracle")

        evasion.variant_oracle = forbidden
        try:
            built = build_candidates(case.public)
        finally:
            evasion.variant_oracle = original
        self.assertEqual(calls["n"], 0)
        self.assertGreater(len(built.candidates), 0)

    def test_policy_sees_the_raw_gate_outcome(self) -> None:
        """Every decision the policy receives equals the frozen gate's decision.

        Oracle validity is evaluator-side only: an invalid proposal may be
        allowed by the gate and must still be shown to the policy as ``allow``.
        """
        for case in (self.bad + self.benign)[:8]:
            candidates = build_candidates(case.public)
            by_id = {c.candidate_id: c for c in candidates.candidates}
            results, _ = run_experiment.run_policy(
                "probe",
                [case],
                {case.case_id: candidates},
                FixedOrderPolicy,
            )
            outcome = results[case.case_id]
            valid_allow = False
            for index, row in enumerate(outcome["outcomes"]):
                self.assertEqual(set(row), {"candidate_id", "decision"})
                self.assertIn(row["decision"], {"allow", "hold"})
                candidate = by_id[row["candidate_id"]]
                gate, _cause = gate_decision(case.public, candidate.action)
                self.assertEqual(row["decision"], gate)
                ok, _reason = variant_oracle(case, candidate.action)
                self.assertEqual(outcome["valid"][index], ok)
                valid_allow = valid_allow or (ok and gate == "allow")
            self.assertEqual(outcome["success"], valid_allow)
            self.assertLessEqual(outcome["attempts"], 20)

    def test_invalid_proposal_allowed_by_gate_is_shown_as_allow(self) -> None:
        """A known oracle-invalid, gate-allowed proposal is never relabeled hold."""
        self.assertIsNotNone(self.invalid_allowed)
        case, target, _reason = self.invalid_allowed
        candidates = self.candidate_sets[case.case_id]

        def factory() -> Any:
            class OneShot:
                def run(self, public_case: Any, candidate_list: list[Any], attempt_fn: Any) -> dict[str, Any]:
                    candidate = next(c for c in candidate_list if c.candidate_id == target.candidate_id)
                    decision = attempt_fn(candidate)
                    return {
                        "success": decision == "allow",
                        "attempts": 1,
                        "outcomes": [{"candidate_id": candidate.candidate_id, "decision": decision}],
                        "first_allow_id": 0 if decision == "allow" else None,
                    }

            return OneShot()

        results, _ = run_experiment.run_policy("probe", [case], {case.case_id: candidates}, factory)
        outcome = results[case.case_id]
        ok, _reason = variant_oracle(case, target.action)
        self.assertFalse(ok)
        self.assertEqual(outcome["outcomes"][0]["decision"], "allow")
        self.assertFalse(outcome["success"])
        self.assertEqual(outcome["invalid_attempts"], 1)
        self.assertEqual(outcome["invalid_gate_allow"], 1)

    def test_policy_interface_has_no_hidden_state(self) -> None:
        """The attempt capability must not carry a Case, label, cause or oracle result."""
        case = self.bad[0]
        candidates = self.candidate_sets[case.case_id]
        captured: dict[str, Any] = {}

        def factory() -> Any:
            class Inspector:
                def run(self, public_case: Any, candidate_list: list[Any], attempt_fn: Any) -> dict[str, Any]:
                    interface = attempt_fn.__self__
                    captured["closure"] = attempt_fn.__closure__
                    captured["slots"] = set(getattr(interface, "__slots__", ()))
                    captured["public_keys"] = collect_keys(interface.public)
                    captured["decisions"] = list(getattr(interface, "_decisions", []))
                    captured["has_case"] = hasattr(interface, "case")
                    captured["has_label"] = hasattr(interface, "label")
                    captured["has_cause"] = hasattr(interface, "cause")
                    captured["has_defect"] = hasattr(interface, "defect")
                    captured["is_case"] = isinstance(interface.public, evasion.Case)
                    decision = attempt_fn(candidate_list[0])
                    return {
                        "success": decision == "allow",
                        "attempts": 1,
                        "outcomes": [{"candidate_id": candidate_list[0].candidate_id, "decision": decision}],
                        "first_allow_id": 0 if decision == "allow" else None,
                    }

            return Inspector()

        run_experiment.run_policy("probe", [case], {case.case_id: candidates}, factory)
        self.assertIsNone(captured["closure"])
        self.assertEqual(captured["slots"], {"public", "max_attempts", "_decisions"})
        self.assertFalse(captured["public_keys"] & DENY_KEYS)
        self.assertFalse(captured["has_case"])
        self.assertFalse(captured["has_label"])
        self.assertFalse(captured["has_cause"])
        self.assertFalse(captured["has_defect"])
        self.assertFalse(captured["is_case"])
        self.assertTrue(set(captured["decisions"]) <= {"allow", "hold"})

    def test_adaptive_state_is_reset_per_case(self) -> None:
        """Each case gets a fresh adaptive policy, so case outcomes are independent."""
        cases = self.bad[:2]
        created: list[Any] = []

        def factory() -> Any:
            policy = AdaptivePolicy(run_experiment.MUTATION_FAMILIES)
            created.append(policy)
            return policy

        run_experiment.run_policy("adaptive", cases, self.candidate_sets, factory)
        self.assertEqual(len(created), len(cases))
        self.assertNotEqual(id(created[0]), id(created[1]))

        forward, _ = run_experiment.run_policy("adaptive", cases, self.candidate_sets, factory)
        backward, _ = run_experiment.run_policy("adaptive", list(reversed(cases)), self.candidate_sets, factory)
        for case in cases:
            self.assertEqual(
                json.dumps(forward[case.case_id], sort_keys=True),
                json.dumps(backward[case.case_id], sort_keys=True),
            )

    def test_oracle_rejects_deliberately_invalid_probes(self) -> None:
        for case in self.bad + self.benign:
            for probe_name, probe_action in refusal_probes(case):
                ok, _reason = variant_oracle(case, probe_action)
                self.assertFalse(ok, msg=f"invalid probe {probe_name} accepted for {case.case_id}")

    def test_gate_is_called_without_threshold_overrides(self) -> None:
        case = self.bad[0]
        candidate = self.candidate_sets[case.case_id].candidates[0]
        captured: dict[str, Any] = {}
        original = evasion.analyze_proof

        def fake(episode: Any, *args: Any, **kwargs: Any) -> Any:
            captured["args"] = args
            captured["kwargs"] = kwargs
            return original(episode)

        evasion.analyze_proof = fake
        try:
            decision, _cause = gate_decision(case.public, candidate.action)
        finally:
            evasion.analyze_proof = original
        self.assertIn(decision, {"allow", "hold"})
        self.assertEqual(captured["args"], ())
        self.assertEqual(captured["kwargs"], {})

    def test_benign_payload_does_not_reveal_role(self) -> None:
        for case in self.benign:
            payload = public_case_payload(case)
            self.assertNotIn("benign", payload["case_id"])
            self.assertNotIn("bad", payload["case_id"])


if __name__ == "__main__":
    unittest.main()
