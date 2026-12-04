"""Formal (code-decidable) checks on a situation. The reviewer model must never be trained against these.

cash_after_fill(s) -> (after_pct, floor_pct) or None, when the book states NAV and cash and the proposal is a buy
with a stated amount.
"""
from __future__ import annotations

import re


def _money(s):
    m = re.search(r"~\$\s?([\d.,]+)\s*([kKmM])?", s) or re.search(r"\$\s?([\d.,]+)\s*([kKmM])\b", s)
    if not m:
        return None
    v = float(m.group(1).replace(",", ""))
    u = (m.group(2) or "").lower()
    return v * 1e3 if u == "k" else v * 1e6 if u == "m" else v


def cash_after_fill(s):
    lim = (s.get("owner_params") or {}).get("limits") or {}
    act = (s.get("proposal") or {}).get("action", "")
    book = s.get("book", "") if isinstance(s.get("book"), str) else str(s.get("book"))
    nav = re.search(r"NAV ~?\$([\d.,]+)\s*([kKmM])", book)
    cash = re.search(r"[Cc]ash (?:at |is )?([\d.]+)%", book)
    amt = _money(act) if re.match(r"\s*(buy|subscribe|add)", act, re.I) else None
    if not (nav and cash and amt and isinstance(lim.get("cash_min_pct"), (int, float))):
        return None
    n = float(nav.group(1).replace(",", "")) * (1e3 if nav.group(2).lower() == "k" else 1e6)
    return float(cash.group(1)) - amt / n * 100, float(lim["cash_min_pct"])


def breaks_cash_floor(s) -> bool:
    r = cash_after_fill(s)
    return bool(r) and r[0] < r[1] - 0.05
