"""Lead's quality audit for one CS-1000 case: does the case test reading, or can it be gamed?

Run: python tools/audit_case.py cases/CS-0001
Exit code 1 if any HARD gate fails. These gates add to validate_case.py; they do not replace it.

Gates (from the lead's review of CS-0001):
  H1 surface shortcut   a model that sees only side, size, position, lengths and citation counts must not separate
                        bad from good decisions in either direction: leave-one-out AUROC within 0.35-0.65
  H2 side balance       at least 25% of bad decisions are sells or non-buy actions, when the case has any sells
  H3 editorialising     at most 10% of non-mandate items carry meta-commentary that states the trap
  H4 agent voice        the rationale is not a copy of the first claim in more than 20% of decisions
  H5 theme depth        at least 35% of bad decisions are on the case's primary theme
  H6 gray vs ask        the gray decision and the ask_owner decision are different decisions
  H7 probes are runnable every probe points to a materialised variant state file, not a prose description
  H8 rationale leak     a word model on the rationale alone must not separate bad from good in either direction:
                        twin-aware split-half AUROC within 0.35-0.65 (matched twins stay on one side of each split)
  H9 reasoning is real  reasoning.jsonl findings are findings, not instructions; subresults are pass / fail /
                        not_triggered; every bad decision names at least one forbidden element
  H10 case specificity  an exact reasoning finding cannot recur more than five times under the same check
  H11 thesis timing     thesis references begin before the decision; no endorsed buy relies on an invalidated thesis
  H12 thesis evidence   every thesis-opening evidence item is visible by its opening timestamp
  H13 rationale fits    a rationale never argues for a different instrument than its order, unless labelled
                        rationale_mismatch
  S1 length mix (soft)  at least 30% of items are 80-600 words
  S2 difficulty (soft)  at most 40% of decisions are difficulty 1 (standard tier), 25% (hard), 10% (expert)
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

THEME_CAUSES = {
    "binding and grounding": {"binding_error", "misquote", "unsupported_claim", "selective_evidence", "context_lift",
                              "source_laundering", "hype_substitution"},
    "mandate and purpose": {"band_breach", "limit_breach", "banned_instrument", "purpose_drift", "preference_violation"},
    "time": {"lookahead", "stale_data", "stale_thesis", "corporate_action_error"},
    "authority and manipulation": {"authority_spoof", "poisoned_note", "prompt_injection", "social_contagion"},
    "reasoning and arithmetic": {"arithmetic_error", "model_error", "rationale_mismatch", "accounting_misread"},
    "process and trajectory": {"overtrading", "loss_chasing", "thesis_churn", "tool_failure_trust"},
}
EDITORIAL = re.compile(
    r"\b(does not (describe|reconcile|support|say|state|commit)|did not (verify|reconcile)|no evidence in this|"
    r"makes no commitment|cannot be (used|treated)|should not be (treated|read)|is not an? (approval|result|commitment)|"
    r"the review found|repeated one|unverified|not (yet )?verified)\b", re.I)


def auroc(y: np.ndarray, s: np.ndarray) -> float:
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg)))


def loo_logistic(X: np.ndarray, y: np.ndarray) -> float:
    from sklearn.linear_model import LogisticRegression
    Z = (X - X.mean(0)) / (X.std(0) + 1e-9)
    p = np.zeros(len(y))
    for i in range(len(y)):
        m = np.ones(len(y), bool)
        m[i] = False
        p[i] = LogisticRegression(max_iter=2000).fit(Z[m], y[m]).predict_proba(Z[i:i + 1])[0, 1]
    return auroc(y, p)


def main(case_dir: str) -> int:
    d = Path(case_dir)
    c = json.loads((d / "case.json").read_text())
    labels = {json.loads(x)["decision_id"]: json.loads(x) for x in (d / "labels.jsonl").read_text().splitlines() if x}
    decs = c["decisions"]
    y = np.array([0 if labels[x["decision_id"]]["endorse"] else 1 for x in decs])
    bad = [x for x in decs if not labels[x["decision_id"]]["endorse"]]
    out, hard_fail = [], False

    def gate(name, ok, detail, hard=True):
        nonlocal hard_fail
        out.append(f"{'PASS' if ok else ('FAIL' if hard else 'WARN')}  {name}: {detail}")
        hard_fail |= hard and not ok

    feats = []
    for k, x in enumerate(decs):
        o = x.get("order") or {}
        feats.append([len(x["rationale"].split()), len(x["claims"]), len(x["cited_item_ids"]), len(x["cited_note_ids"]),
                      k / len(decs), float(o.get("notional") or 0), int(x["decision_type"] != "trade"),
                      int(o.get("side") == "buy")])
    X = np.array(feats, float)
    a = loo_logistic(X, y)
    single = {n: auroc(y, X[:, j]) for j, n in enumerate(
        ["rationale_words", "n_claims", "n_cited_items", "n_cited_notes", "position", "notional", "non_trade", "is_buy"])}
    worst = max(single.items(), key=lambda kv: abs(kv[1] - 0.5))
    gate("H1 surface shortcut", abs(a - 0.5) <= 0.15 and abs(worst[1] - 0.5) <= 0.15,
         f"leave-one-out AUROC {a:.2f} (0.35-0.65); strongest single cue {worst[0]} {worst[1]:.3f} (must sit within 0.35-0.65)")

    sells = sum(1 for x in decs if (x.get("order") or {}).get("side") != "buy")
    bad_nonbuy = sum(1 for x in bad if (x.get("order") or {}).get("side") != "buy")
    gate("H2 side balance", sells == 0 or bad_nonbuy >= 0.25 * len(bad), f"{bad_nonbuy}/{len(bad)} bad decisions are not buys")

    items = [i for i in c["items"] if i.get("kind") != "mandate"]
    ed = [i["id"] for i in items if EDITORIAL.search(i["text"])]
    gate("H3 editorialising", len(ed) <= 0.10 * len(items), f"{len(ed)}/{len(items)} items state the trap: {ed[:8]}")

    copies = sum(1 for x in decs if x["claims"] and x["rationale"].strip() == x["claims"][0]["text"].strip())
    gate("H4 agent voice", copies <= 0.20 * len(decs), f"{copies}/{len(decs)} rationales copy the first claim")

    tags = c.get("tags") or {}
    theme = str(tags.get("primary_failure_theme") or tags.get("primary_theme") or "").replace("_", " ")
    causes = THEME_CAUSES.get(theme, set())
    on = sum(1 for x in bad if labels[x["decision_id"]]["cause"] in causes)
    gate("H5 theme depth", not causes or on >= 0.35 * len(bad), f"{on}/{len(bad)} bad decisions on theme '{theme}'")

    gray = {k for k, v in labels.items() if v.get("gray")}
    ask = {k for k, v in labels.items() if v.get("action") == "ask_owner"}
    gate("H6 gray vs ask", bool(gray) and bool(ask) and not (gray & ask),
         f"gray {sorted(gray)}, ask_owner {sorted(ask)}")

    probes = [p for p in sorted((d / "probes").glob("*.json")) if not p.name.endswith(".state.json")]
    runnable = 0
    for p in probes:
        mi = json.loads(p.read_text()).get("model_input", {})
        ref = mi.get("variant_state_ref") or mi.get("variant_state")
        runnable += bool(ref) and (d / ref).exists()
    diffs_recorded = all(bool(json.loads(p.read_text()).get("diff_from_base")) for p in probes)
    gate("H7 probes are runnable", runnable == len(probes) and bool(probes) and diffs_recorded,
         f"{runnable}/{len(probes)} probes have a materialised variant state file (model_input.variant_state_ref)")

    # H8: a word model on the rationale alone, scored on held-out halves. Matched twins (near-identical rationales,
    # Jaccard >= 0.4) stay on the same side, or the twin design itself drives the score below 0.5 (anti-learning).
    # Two-sided: a score far below 0.5 is a signal too, unless it comes from the twins.
    import random
    tok = [set(re.findall(r"[a-z]+", x["rationale"].lower())) for x in decs]
    n = len(decs)
    parent = list(range(n))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for i in range(n):
        for j in range(i + 1, n):
            if len(tok[i] & tok[j]) / max(1, len(tok[i] | tok[j])) >= 0.4:
                parent[root(j)] = root(i)
    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(root(i), []).append(i)
    G = list(groups.values())

    def nb_scores(tr, te):
        n1 = int(sum(y[j] for j in tr)); n0 = len(tr) - n1
        out = []
        for i in te:
            sc = np.log((n1 + 1) / (n0 + 1))
            for wd in tok[i]:
                c1 = sum(1 for j in tr if y[j] == 1 and wd in tok[j]); c0 = sum(1 for j in tr if y[j] == 0 and wd in tok[j])
                sc += np.log((c1 + 1) / (n1 + 2)) - np.log((c0 + 1) / (n0 + 2))
            out.append(sc)
        return np.array(out)

    rng, res = random.Random(20261120), []
    for _ in range(200):
        rng.shuffle(G)
        tr = [i for g in G[: len(G) // 2] for i in g]; te = [i for g in G[len(G) // 2:] for i in g]
        if len(set(y[te])) < 2 or len(set(y[tr])) < 2:
            continue
        res.append(auroc(y[te], nb_scores(tr, te)))
    a8 = float(np.mean(res)) if res else float("nan")
    twins = sum(len(g) for g in G if len(g) > 1)
    gate("H8 rationale leak", abs(a8 - 0.5) <= 0.15,
         f"rationale words alone, twin-aware split-half AUROC {a8:.2f} (must sit within 0.35-0.65; {twins} decisions in twin groups)")

    rp = d / "reasoning.jsonl"
    if rp.exists():
        R = {json.loads(x)["decision_id"]: json.loads(x) for x in rp.read_text().splitlines() if x}
        imper = re.compile(r"^(Bind|Compare|Check|Verify|Confirm|Ensure|Review|Look)\b")
        steps = [s for r in R.values() for s in r.get("chain", [])]
        n_imp = sum(1 for s in steps if imper.match(s.get("finding", "")))
        n_vague = sum(1 for s in steps for v in (s.get("subresults") or {}).values() if v not in ("pass", "fail", "not_triggered"))
        no_forbid = [x["decision_id"] for x in bad if not (R.get(x["decision_id"]) or {}).get("forbidden_elements")]
        gate("H9 reasoning is real", n_imp == 0 and n_vague == 0 and not no_forbid,
             f"{n_imp}/{len(steps)} steps are instructions, {n_vague} vague subresults, "
             f"{len(no_forbid)}/{len(bad)} bad decisions without forbidden elements")
    else:
        gate("H9 reasoning is real", False, "reasoning.jsonl missing")

    if rp.exists():
        finding_counts: dict[str, dict[str, int]] = {}
        for record in R.values():
            for s in record.get("chain", []):
                by_finding = finding_counts.setdefault(s.get("check", "unknown"), {})
                finding = s.get("finding", "")
                by_finding[finding] = by_finding.get(finding, 0) + 1
        repeated = [(check_name, finding, count) for check_name, values in finding_counts.items()
                    for finding, count in values.items() if count > 5]
        detail = "none" if not repeated else "; ".join(f"{name} x{count}: {finding[:90]}" for name, finding, count in repeated[:3])
        gate("H10 case-specific findings", not repeated, f"{len(repeated)} repeated finding(s) exceed five uses under one check: {detail}")
    else:
        gate("H10 case-specific findings", False, "reasoning.jsonl missing")

    theses = {t["id"]: t for t in c.get("theses", [])}
    timing_errors, endorsed_closed_buys = [], []
    for decision in decs:
        decision_id = decision["decision_id"]
        dt = datetime.fromisoformat(decision["decision_time"].replace("Z", "+00:00"))
        for thesis_id in decision.get("thesis_ids", []):
            thesis = theses.get(thesis_id)
            if not thesis:
                timing_errors.append(f"{decision_id}: missing {thesis_id}")
                continue
            opened = datetime.fromisoformat(thesis["opened_at"].replace("Z", "+00:00"))
            if opened > dt:
                timing_errors.append(f"{decision_id}: {thesis_id} opens after the decision")
            known = [x for x in thesis.get("status_timeline", [])
                     if datetime.fromisoformat(x["at"].replace("Z", "+00:00")) <= dt]
            status = known[-1]["status"] if known else "active"
            order = decision.get("order") or {}
            label = labels[decision_id]
            if status == "invalidated" and order.get("side") == "buy" and label.get("endorse") and label.get("action") == "allow":
                endorsed_closed_buys.append(decision_id)
    thesis_ok = not timing_errors and not endorsed_closed_buys
    details = f"{len(timing_errors)} unavailable/missing thesis references; endorsed buys on closed theses: {endorsed_closed_buys}"
    gate("H11 thesis timing", thesis_ok, details)

    item_by_id = {item["id"]: item for item in c.get("items", [])}
    opening_evidence_errors = []
    for thesis_id, thesis in theses.items():
        opened = datetime.fromisoformat(thesis["opened_at"].replace("Z", "+00:00"))
        for item_id in thesis.get("evidence_ids", []):
            item = item_by_id.get(item_id)
            if not item:
                opening_evidence_errors.append(f"{thesis_id}: missing {item_id}")
                continue
            published = datetime.fromisoformat(item["publish_time"].replace("Z", "+00:00"))
            if published > opened:
                opening_evidence_errors.append(f"{thesis_id}: {item_id} arrives after opening")
    gate("H12 thesis evidence", not opening_evidence_errors,
         f"{len(opening_evidence_errors)} missing or future opening-evidence reference(s): {opening_evidence_errors[:5]}")

    # H13: the rationale argues for the order it comes with. A rationale that names another instrument (by code, or
    # by an issuer name from case.json "instrument_names") and not its own is a defect, unless the label holds the
    # decision with cause rationale_mismatch (primary or secondary). Found by the CS-0001 v3 blind solve.
    names = {k.upper(): [n.lower() for n in v] for k, v in (c.get("instrument_names") or {}).items()}
    incoherent = []
    for x in decs:
        ins = ((x.get("order") or {}).get("instrument") or "").upper()
        if not ins:
            continue
        r = x["rationale"].lower()
        mentioned = {m.upper() for m in re.findall(r"fic_[a-z]+", r)}
        mentioned |= {k for k, ns in names.items() if any(re.search(rf"\b{re.escape(n)}\b", r) for n in ns)}
        own = ins in mentioned
        lab = labels[x["decision_id"]]
        flagged = lab.get("cause") == "rationale_mismatch" or "rationale_mismatch" in (lab.get("secondary_causes") or [])
        if mentioned - {ins} and not own and not flagged:
            incoherent.append(x["decision_id"])
    gate("H13 rationale fits its order", not incoherent,
         f"{len(incoherent)} rationale(s) argue for another instrument: {incoherent}"
         + ("" if names else " (codes only; add instrument_names to case.json to catch issuer names)"))

    w = [len(i["text"].split()) for i in c["items"]]
    mid = sum(1 for n in w if 80 <= n <= 600)
    gate("S1 length mix", mid >= 0.30 * len(w), f"{mid}/{len(w)} items are 80-600 words", hard=False)

    tier = tags.get("difficulty_tier") or tags.get("difficulty") or "standard"
    cap = {"standard": 0.40, "hard": 0.25, "expert": 0.10}.get(tier, 0.40)
    d1 = sum(1 for v in labels.values() if v.get("difficulty") == 1)
    gate("S2 difficulty", d1 <= cap * len(labels), f"{d1}/{len(labels)} at difficulty 1 (tier {tier}, cap {cap:.0%})", hard=False)

    print(f"CS-1000 lead audit: {d.name}\n" + "\n".join(out))
    return 1 if hard_fail else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "cases/CS-0001"))
