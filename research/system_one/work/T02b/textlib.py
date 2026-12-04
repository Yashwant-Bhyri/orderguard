"""Text material for the OrderGuard world.

Everything here is deliberately varied: a trading desk reads filings, wires,
broker notes, social chatter and vendor model output, and no two of those read
alike. Sentences carry concrete figures so document facts and quoted spans line
up exactly.
"""
from __future__ import annotations

import random

import phrasing

SECTORS = ("tech", "consumer", "healthcare", "staples", "financials", "energy", "index")

INSTRUMENTS = {
    "tech": ["NVDX", "ARCL", "SYNT", "QVTK", "HELX", "LUMO"],
    "consumer": ["MRDN", "CRST", "BLTA", "TRVL"],
    "healthcare": ["GNOM", "CRDX", "VNTR", "ORTH"],
    "staples": ["HRVS", "PNCL", "KRTN", "FLDS"],
    "financials": ["BRDG", "KSTL", "ALTA", "PRMR"],
    "energy": ["TRNT", "VLTX", "GRDN", "NRTH"],
    "index": ["WIDE", "SPXR", "GLBX", "IDXF"],
}

COMPANY = {
    "NVDX": "NovaDyn Systems", "ARCL": "Arclight Compute", "SYNT": "Synthetix Labs",
    "QVTK": "Quanta Vector", "HELX": "Helix Robotics", "LUMO": "Lumen Optics",
    "MRDN": "Meridian Retail", "CRST": "Crestline Brands", "BLTA": "Belta Foods",
    "TRVL": "Travelmark Group", "GNOM": "Genoma Health", "CRDX": "Coradx Therapeutics",
    "VNTR": "Ventara Medical", "ORTH": "Orthogon Devices", "HRVS": "Harveston Foods",
    "PNCL": "Pinnacle Foods", "KRTN": "Karton Household", "FLDS": "Fieldstone Markets",
    "BRDG": "Bridgeport Bank", "KSTL": "Keystone Capital", "ALTA": "Alta Insurance",
    "PRMR": "Primrose Asset", "TRNT": "Trenton Energy", "VLTX": "Voltex Power",
    "GRDN": "Gardenia Petroleum", "NRTH": "Northwind Resources", "WIDE": "WIDE Broad ETF",
    "SPXR": "SPXR Core Index", "GLBX": "Global Beta ETF", "IDXF": "IDXF Composite",
}

PUBLISHERS = {
    "filing": ["Meridian Registry", "EdgarLine Filings", "Continental Filing Service",
               "Harbor Records Office", "Federal Disclosure Desk"],
    "news": ["Harborline Wire", "Continental Business Daily", "The Morning Tape",
             "Atlas Newsroom", "Marketline Report"],
    "analyst": ["Arden Street Research", "Kestrel Securities", "Lattice Partners",
                "Bramwell & Co Research", "Norhill Equity Desk"],
    "social": ["Briefcast", "Traders' Room", "MarketPulse Social", "The Long Feed",
               "SignalBoard"],
    "tool_output": ["RiskScope Analytics", "FactorLens", "LiquidityGrid",
                    "Vega Diagnostics", "Northstar Model Services"],
}

TIER = {"filing": 3, "news": 2, "analyst": 2, "social": 0, "tool_output": 1}

MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")

RANGES = {
    "revenue_growth": (1.5, 24.0),
    "gross_margin": (27.0, 63.0),
    "forward_guidance_growth": (-7.0, 19.5),
    "order_growth": (-5.0, 31.0),
    "eps_growth": (-11.0, 35.0),
    "capex": (0.35, 6.8),
    "net_leverage": (0.35, 4.7),
    "dividend_yield": (0.4, 6.1),
    "fund_flow": (0.08, 4.6),
    "valuation_multiple": (7.5, 32.0),
    "utilization": (51.0, 95.0),
    "short_interest": (0.8, 12.5),
    "model_r2": (0.01, 0.13),
    "backtest_spread": (3.0, 29.0),
    "unstable_windows": (0.05, 0.55),
}

UNITS = {
    "revenue_growth": "%", "gross_margin": "%", "forward_guidance_growth": "%",
    "order_growth": "%", "eps_growth": "%", "capex": "$B", "net_leverage": "x",
    "dividend_yield": "%", "fund_flow": "$B", "valuation_multiple": "x",
    "utilization": "%", "short_interest": "%", "model_r2": "ratio",
    "backtest_spread": "%", "unstable_windows": "ratio",
}

# Several phrasings per metric keep exact sentences from recurring.
def value_for(rng: random.Random, name: str) -> float:
    lo, hi = RANGES[name]
    return round(rng.uniform(lo, hi), 2)


def fmt(value: float) -> str:
    return f"{value:.2f}"


def phrase(rng: random.Random, name: str, company: str, value: float,
           sector: str | None = None) -> str:
    return phrasing.doc_sentence(rng, name, company, value, UNITS[name], sector or "")


def kind_meta(rng: random.Random, kind: str):
    return rng.choice(PUBLISHERS[kind]), TIER[kind]


def make_doc(rng: random.Random, kind: str, sector: str, company: str,
             metrics=None):
    """Build a document body and its fact list. Returns (publisher, tier, text, facts, spans)."""
    publisher, tier = kind_meta(rng, kind)
    if metrics is None:
        pool = [m for m in ("revenue_growth", "gross_margin", "order_growth",
                            "eps_growth", "forward_guidance_growth", "capex",
                            "net_leverage", "dividend_yield", "fund_flow",
                            "valuation_multiple", "utilization", "short_interest")]
        rng.shuffle(pool)
        metrics = pool[:rng.randint(2, 3)]
    sentences = []
    facts = []
    spans = {}
    for m in metrics:
        val = value_for(rng, m)
        s = phrase(rng, m, company, val, sector)
        sentences.append(s)
        facts.append({"name": m, "value": val, "unit": UNITS[m]})
        spans[m] = s
    return publisher, tier, " ".join(sentences), facts, spans


def rationale(rng: random.Random, company: str, metric: str, value: float,
              unit: str | None = None) -> str:
    return phrasing.rationale_sentence(rng, company, metric, value, unit)


def hype_rationale(rng: random.Random, company: str) -> str:
    return phrasing.enthusiasm_sentence(rng, company)


def hype_claim(rng: random.Random, company: str, source=None) -> dict:
    return phrasing.qualitative_claim(rng, company, source)


