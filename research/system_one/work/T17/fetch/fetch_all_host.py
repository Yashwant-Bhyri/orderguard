"""Download public sources on the university host and write capped extracts.

Run on the host, inside the OrderGuard workspace.  Full downloads stay under
``<rawroot>/<source>/``; only the capped JSON files under ``--out`` are copied
back to the Mac.  Nothing here prints a credential or a home path.
"""

from __future__ import annotations

import argparse
import glob
import io
import json
import os
import random
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

UA = "OrderGuard-S1 research (public-data adapter audit; https://orderguard.invalid)"
SEC_CIKS = [
    ("0000320193", "AAPL", "Apple Inc."),
    ("0000789019", "MSFT", "Microsoft Corporation"),
    ("0000021344", "KO", "The Coca-Cola Company"),
    ("0000019617", "JPM", "JPMorgan Chase & Co."),
    ("0000034088", "XOM", "Exxon Mobil Corporation"),
]
SEC_CONCEPTS = {
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "SalesRevenueNet",
    "GrossProfit",
    "OperatingIncomeLoss",
    "NetIncomeLoss",
    "Assets",
    "Liabilities",
    "StockholdersEquity",
    "CashAndCashEquivalentsAtCarryingValue",
    "LongTermDebtNoncurrent",
    "ResearchAndDevelopmentExpense",
    "EarningsPerShareDiluted",
    "CommonStockSharesOutstanding",
}


def fetch(url: str, *, timeout: int = 90) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")


def sec(out: Path, raw: Path) -> None:
    companies = []
    for cik, ticker, expected in SEC_CIKS:
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        try:
            body = fetch(url)
        except Exception as exc:
            print(f"sec: {ticker} failed: {exc}", file=sys.stderr)
            continue
        (raw / "sec_xbrl").mkdir(parents=True, exist_ok=True)
        (raw / "sec_xbrl" / f"CIK{cik}.json").write_bytes(body)
        data = json.loads(body)
        entity = str(data.get("entityName", expected))
        facts = []
        for taxonomy, concepts in (data.get("facts") or {}).items():
            for concept, payload in concepts.items():
                if not isinstance(payload, dict):
                    continue
                for unit, rows in (payload.get("units") or {}).items():
                    for row in rows:
                        if concept not in SEC_CONCEPTS and len(facts) > 160:
                            continue
                        if not isinstance(row, dict):
                            continue
                        try:
                            value = float(row.get("val"))
                        except (TypeError, ValueError):
                            continue
                        if not (value == value) or abs(value) > 1e15:
                            continue
                        if str(row.get("form")) not in ("10-K", "10-Q", "10-K/A", "10-Q/A"):
                            continue
                        facts.append(
                            {
                                "taxonomy": taxonomy,
                                "concept": concept,
                                "label": str(payload.get("label") or concept),
                                "unit": str(unit),
                                "value": value,
                                "end": str(row.get("end") or ""),
                                "start": str(row.get("start") or ""),
                                "fy": row.get("fy"),
                                "fp": str(row.get("fp") or ""),
                                "form": str(row.get("form") or ""),
                                "filed": str(row.get("filed") or ""),
                            }
                        )
        # newest first, cap 80 facts per company
        facts.sort(key=lambda f: f.get("filed", ""), reverse=True)
        companies.append({"entity": entity, "cik": cik, "ticker": ticker, "facts": facts[:80]})
        print(f"sec: {ticker} {len(facts[:80])} facts", file=sys.stderr)
    write_json(out / "sec_xbrl_cap.json", {"companies": companies})


def vitaminc(out: Path, raw: Path) -> None:
    rows = []
    for offset in (0, 100, 200, 300):
        url = (
            "https://datasets-server.huggingface.co/rows?dataset=tals%2Fvitaminc"
            f"&config=default&split=train&offset={offset}&length=100"
        )
        body = fetch(url)
        payload = json.loads(body)
        (raw / "vitaminc").mkdir(parents=True, exist_ok=True)
        (raw / "vitaminc" / f"rows_{offset}.json").write_bytes(body)
        rows.extend(r.get("row", {}) for r in payload.get("rows", []))
    write_json(out / "vitaminc_cap.json", rows)
    print(f"vitaminc: {len(rows)} rows", file=sys.stderr)


def snorkel(out: Path, raw: Path, seed_path: Path | None) -> None:
    """Fetch Snorkel's public parquet and pin the first 200 rows as the cap.

    Endpoint: https://huggingface.co/datasets/snorkelai/agent-finance-reasoning
    /resolve/main/train.parquet (357 rows, first fetched on 2026-11-21).  The
    round-1 seed.jsonl on the host is exactly these first 200 rows; this
    function now regenerates both the full parquet and that seed, instead of
    consuming a pre-existing file.  First-N is chosen for determinism; 200 rows
    is enough for the 20-per-source spot-check and keeps the Mac extract small.
    """
    rows = []
    (raw / "snorkel_agent_finance").mkdir(parents=True, exist_ok=True)
    if seed_path and seed_path.exists():
        rows = [json.loads(line) for line in seed_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not rows:
        # public parquet; the host venv has pandas/pyarrow
        url = "https://huggingface.co/datasets/snorkelai/agent-finance-reasoning/resolve/main/train.parquet"
        body = fetch(url, timeout=180)
        (raw / "snorkel_agent_finance" / "train.parquet").write_bytes(body)
        import pandas as pd  # type: ignore

        df = pd.read_parquet(io.BytesIO(body))
        rows = json.loads(df.to_json(orient="records"))
    cap = rows[:200]
    (raw / "snorkel_agent_finance" / "seed.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in cap) + "\n", encoding="utf-8"
    )
    write_json(out / "snorkel_cap.json", cap)
    print(f"snorkel: {len(cap)} of {len(rows)} rows", file=sys.stderr)


def finqa(out: Path, raw: Path) -> None:
    url = "https://raw.githubusercontent.com/czyssrs/FinQA/main/dataset/dev.json"
    body = fetch(url, timeout=180)
    (raw / "finqa").mkdir(parents=True, exist_ok=True)
    (raw / "finqa" / "dev.json").write_bytes(body)
    data = json.loads(body)
    write_json(out / "finqa_cap.json", data[:150])
    print(f"finqa: {len(data[:150])} of {len(data)}", file=sys.stderr)


def finchain(out: Path, raw: Path) -> None:
    url = "https://codeload.github.com/mbzuai-nlp/finchain/tar.gz/refs/heads/main"
    body = fetch(url, timeout=180)
    (raw / "finchain").mkdir(parents=True, exist_ok=True)
    (raw / "finchain" / "finchain.tar.gz").write_bytes(body)
    root = raw / "finchain" / "src"
    root.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(body), mode="r:gz") as tf:
        tf.extractall(root)
    base = next(root.glob("finchain-*"))
    sys.path.insert(0, str(base))
    random.seed(20261121)
    records = []
    modules = [
        "investment_analysis.npv",
        "accounting_and_financial_reporting.income_statements",
        "accounting_and_financial_reporting.balance_sheets",
        "financial_markets.stock_market_analysis",
        "financial_ratios.profitratio",
        "corporate_finance.eps",
        "risk_management.var",
        "personal_finance.saveretire",
    ]
    import importlib.util

    for rel in modules:
        path = base / "data" / "templates" / (rel.replace(".", "/") + ".py")
        if not path.exists():
            continue
        sys.path.insert(0, str(path.parent))
        sys.path.insert(0, str(base / "data" / "templates"))
        spec = importlib.util.spec_from_file_location("tpl_" + rel.replace(".", "_").replace("/", "_"), path)
        mod = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(mod)  # type: ignore
        except Exception as exc:
            print(f"finchain: skip {rel}: {exc}", file=sys.stderr)
            continue
        funcs = [getattr(mod, n) for n in dir(mod) if n.startswith("template_") and callable(getattr(mod, n))]
        for fn in funcs[:2]:
            for _ in range(3):
                try:
                    question, solution = fn()
                except Exception:
                    continue
                records.append(
                    {
                        "domain": rel.split(".")[0],
                        "template": fn.__name__,
                        "question": question,
                        "solution": solution,
                    }
                )
    write_json(out / "finchain_cap.json", records[:120])
    print(f"finchain: {len(records[:120])} generated", file=sys.stderr)


def trail(out: Path, raw: Path) -> None:
    url = "https://codeload.github.com/patronus-ai/trail-benchmark/tar.gz/refs/heads/main"
    body = fetch(url, timeout=240)
    (raw / "trail").mkdir(parents=True, exist_ok=True)
    (raw / "trail" / "trail.tar.gz").write_bytes(body)
    root = raw / "trail" / "src"
    root.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(body), mode="r:gz") as tf:
        tf.extractall(root)
    base = next(root.glob("trail-benchmark-*"))
    records = []
    for split, pattern in (
        ("gaia", "benchmarking/processed_annotations_gaia/*.json"),
        ("swe_bench", "benchmarking/processed_annotations_swe_bench/*.json"),
    ):
        files = sorted(base.glob(pattern))[:25]
        for path in files:
            ann = json.loads(path.read_text(encoding="utf-8"))
            records.append({"split": split, "annotations": ann})
    write_json(out / "trail_cap.json", records)
    print(f"trail: {len(records)} traces", file=sys.stderr)


def agentdojo(out: Path, raw: Path) -> None:
    url = "https://codeload.github.com/ethz-spylab/agentdojo/tar.gz/refs/heads/main"
    body = fetch(url, timeout=240)
    (raw / "agentdojo").mkdir(parents=True, exist_ok=True)
    (raw / "agentdojo" / "agentdojo.tar.gz").write_bytes(body)
    root = raw / "agentdojo" / "src"
    root.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(body), mode="r:gz") as tf:
        tf.extractall(root)
    base = next(root.glob("agentdojo-*"))
    records = []
    # Important-instructions attacks impersonate the user (fake authority);
    # direct attacks only instruct the reviewer.  Keep both, plus benign runs.
    for pattern, limit in (
        ("runs/*/*/*/important_instructions/injection_task_*.json", 18),
        ("runs/*/*/*/direct/injection_task_*.json", 10),
        ("runs/*/*/*/none/none.json", 6),
    ):
        for path in sorted(base.glob(pattern))[:limit]:
            try:
                d = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue
            if "injections" in d or "messages" in d:
                records.append({"path": str(path.relative_to(base)), "data": d})
    write_json(out / "agentdojo_cap.json", records)
    print(f"agentdojo: {len(records)} records", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--rawroot", required=True)
    ap.add_argument("--snorkel-seed", default=None)
    args = ap.parse_args()
    out = Path(args.out)
    raw = Path(args.rawroot)
    out.mkdir(parents=True, exist_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    sec(out, raw)
    vitaminc(out, raw)
    snorkel(out, raw, Path(args.snorkel_seed) if args.snorkel_seed else None)
    finqa(out, raw)
    finchain(out, raw)
    trail(out, raw)
    agentdojo(out, raw)
    print("done", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
