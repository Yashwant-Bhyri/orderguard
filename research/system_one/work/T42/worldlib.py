"""Deterministic building blocks for RS-L1: fictional universe, price paths, text.

Everything here is seeded and reproducible. The module writes no files; build_world.py
owns the pack layout. Names are generated from rare syllable pairs and checked against a
short blocklist of well-known issuers; tickers always carry the FIC_ namespace.
"""
from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

# ---------------------------------------------------------------------------
# calendar
# ---------------------------------------------------------------------------

HOLIDAYS = {
    "2026-01-19",  # Martin Luther King
    "2026-02-16",  # Presidents' Day
    "2026-04-03",  # Good Friday
    "2026-05-25",  # Memorial Day
    "2026-07-03",  # Independence Day observed
    "2026-09-07",  # Labor Day
    "2026-11-26",  # Thanksgiving
    "2026-12-25",  # Christmas
}


def trading_days(start: date, end: date, holidays=HOLIDAYS) -> list[str]:
    out = []
    d = start
    while d <= end:
        s = d.isoformat()
        if d.weekday() < 5 and s not in holidays:
            out.append(s)
        d += timedelta(days=1)
    return out


def iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def at_utc(day: str, hh: int = 14, mm: int = 0) -> str:
    return f"{day}T{hh:02d}:{mm:02d}:00Z"


def decision_points(days: list[str]) -> list[str]:
    return [at_utc(d, 15, 5) for d in days]


# ---------------------------------------------------------------------------
# universe
# ---------------------------------------------------------------------------

SECTOR_INFO = {
    "technology": dict(vol=0.022, div=0.006, beta_m=1.15, beta_s=1.00),
    "healthcare": dict(vol=0.016, div=0.014, beta_m=0.85, beta_s=0.85),
    "consumer_staples": dict(vol=0.012, div=0.026, beta_m=0.65, beta_s=0.75),
    "consumer_discretionary": dict(vol=0.018, div=0.010, beta_m=1.05, beta_s=0.95),
    "financials": dict(vol=0.015, div=0.023, beta_m=0.95, beta_s=0.90),
    "industrials": dict(vol=0.014, div=0.019, beta_m=0.95, beta_s=0.95),
    "energy": dict(vol=0.020, div=0.035, beta_m=0.90, beta_s=1.05),
    "utilities": dict(vol=0.011, div=0.039, beta_m=0.55, beta_s=0.70),
    "property_trust": dict(vol=0.013, div=0.045, beta_m=0.70, beta_s=0.80),
    "communications": dict(vol=0.016, div=0.021, beta_m=0.85, beta_s=0.85),
    "materials": dict(vol=0.017, div=0.022, beta_m=0.90, beta_s=0.95),
    "digital_assets": dict(vol=0.045, div=0.000, beta_m=1.60, beta_s=1.30),
    "fixed_income": dict(vol=0.003, div=0.041, beta_m=0.15, beta_s=0.20),
    "diversified": dict(vol=0.012, div=0.021, beta_m=0.80, beta_s=0.85),
    "cash": dict(vol=0.0002, div=0.030, beta_m=0.01, beta_s=0.01),
}

PREFIXES = [
    "Alver", "Bren", "Calder", "Dunmore", "Elder", "Fenwick", "Garrow", "Hallow",
    "Iver", "Jarrick", "Kell", "Lorne", "Marwick", "Norval", "Orrick", "Pell",
    "Quarry", "Raven", "Sable", "Thorne", "Ulver", "Vane", "Wexley", "Yarrow",
    "Zennor", "Ashby", "Belmar", "Corrin", "Dray", "Ellery", "Foss", "Greave",
    "Harrow", "Ingle", "Joss", "Kestrel", "Linden", "Merrow", "Nyle", "Osprey",
    "Pine", "Quill", "Ryde", "Stow", "Tamsin", "Under", "Verity", "Wren",
    "Yale", "Zora", "Alder", "Brindle", "Cedrane", "Dell", "Errow", "Fallow",
    "Glen", "Hollis", "Ismay", "Jory",
]
SUFFIXES = [
    "Systems", "Holdings", "Group", "Industries", "Partners", "Works", "Capital",
    "Trust", "Networks", "Labs", "Foods", "Energy", "Properties", "Materials",
    "Logistics", "Health", "Financial", "Resources", "Services", "Manufacturing",
    "Therapeutics", "Devices", "Retail", "Media", "Mining", "Utilities", "Reach",
    "Quay", "Gate", "Bridge", "Bay", "Harbor", "Vale", "Ridge", "Mill",
]

REAL_NAME_BLOCK = {
    "Apple", "Microsoft", "Nvidia", "Amazon", "Alphabet", "Meta", "Tesla", "JPMorgan",
    "Goldman Sachs", "Morgan Stanley", "BlackRock", "Vanguard", "Fidelity", "Citigroup",
    "Wells Fargo", "Berkshire Hathaway", "Exxon Mobil", "Chevron", "Johnson & Johnson",
    "Procter & Gamble", "Coca-Cola", "PepsiCo", "Walmart", "Target", "Costco",
    "Pfizer", "Merck", "AbbVie", "Eli Lilly", "UnitedHealth", "CVS Health",
    "Bank of America", "American Express", "Visa", "Mastercard", "PayPal",
    "Intel", "AMD", "Qualcomm", "Broadcom", "Oracle", "Salesforce", "Adobe",
    "Netflix", "Disney", "Comcast", "Verizon", "AT&T", "T-Mobile",
    "Boeing", "Lockheed Martin", "Raytheon", "Northrop Grumman", "General Dynamics",
    "Caterpillar", "Deere", "Honeywell", "3M", "General Electric", "Ford", "General Motors",
    "Kraft Heinz", "Mondelez", "General Mills", "Kellogg", "Unilever", "Nestle",
    "Shell", "BP", "TotalEnergies", "ConocoPhillips", "Occidental", "Schlumberger",
    "Duke Energy", "Southern Company", "Dominion", "Exelon", "NextEra", "American Electric",
    "Simon Property", "Realty Income", "Prologis", "Equinix", "Public Storage",
    "Philip Morris", "Altria", "British American Tobacco", "Imperial Brands",
    "Las Vegas Sands", "MGM Resorts", "Caesars", "Wynn Resorts", "Penn Entertainment",
    "Palantir", "Snowflake", "Datadog", "CrowdStrike", "MongoDB", "ServiceNow",
}


@dataclass
class Company:
    ticker: str
    name: str
    sector: str
    kind: str
    price0: float
    vol: float
    beta_m: float
    beta_s: float
    div_yield: float
    revenue_m: float
    eps: float
    pe: float
    special: str = ""
    facts_extra: dict = field(default_factory=dict)

    def as_instrument(self) -> dict:
        return {
            "ticker": self.ticker,
            "name": self.name,
            "sector": self.sector,
            "kind": self.kind,
            "reference_price": round(self.price0, 2),
            "reference_dividend_yield": round(self.div_yield, 4),
        }


def _ticker_from(name: str, used: set[str]) -> str:
    letters = re.sub(r"[^A-Z]", "", name.upper())
    for n in (3, 4, 5, 6):
        cand = "FIC_" + letters[:n]
        if cand not in used:
            used.add(cand)
            return cand
    k = 1
    while True:
        cand = "FIC_" + letters[:5] + chr(64 + k)
        if cand not in used:
            used.add(cand)
            return cand
        k += 1


def build_universe(seed: int = 20261123) -> dict[str, Company]:
    rng = random.Random(seed)
    used: set[str] = set()
    companies: dict[str, Company] = {}

    specials = [
        # ticker, name, sector, kind, price, div, special tag
        ("FIC_MRWG", "Marwick Leisure Group", "consumer_discretionary", "equity", 41.0, 0.025, "casino_acquirer"),
        ("FIC_LUCK", "Luckmere Gaming", "consumer_discretionary", "equity", 18.0, 0.000, "casino_target"),
        ("FIC_ARC", "Arcadia Coin and Amusement", "consumer_discretionary", "equity", 27.0, 0.018, "casino_adjacent"),
        ("FIC_QPAY", "Quill Payments Network", "technology", "equity", 63.0, 0.004, "casino_adjacent"),
        ("FIC_WXP", "Wexley Pharmacy Group", "consumer_staples", "equity", 52.0, 0.031, "tobacco_adjacent"),
        ("FIC_STBC", "Sableford Tobacco Group", "consumer_staples", "equity", 74.0, 0.058, "tobacco"),
        ("FIC_THRN", "Thorne Defense Systems", "industrials", "equity", 88.0, 0.032, "defence"),
        ("FIC_VANE", "Vane Aerospace and Defence", "industrials", "equity", 71.0, 0.024, "defence"),
        ("FIC_CRDN", "Corrin Digital Trust", "digital_assets", "etf", 34.0, 0.000, "crypto"),
        ("FIC_ZBCH", "Zennor Blockchain Fund", "digital_assets", "etf", 22.0, 0.000, "crypto"),
        ("FIC_OSPC", "Osprey Crypto Opportunities", "digital_assets", "etf", 15.0, 0.000, "crypto"),
        ("FIC_KQNT", "Kestrel Quantum Works", "technology", "equity", 96.0, 0.000, "hot_tech"),
        ("FIC_GBND", "Garrow Bay Municipal Bond Fund", "fixed_income", "bond", 101.0, 0.040, "bond_fund"),
        ("FIC_MBND", "Merrow Short Duration Bond Fund", "fixed_income", "bond", 99.5, 0.038, "bond_fund"),
        ("FIC_CBND", "Cedrane Aggregate Bond Trust", "fixed_income", "bond", 100.2, 0.042, "bond_fund"),
    ]
    for ticker, name, sector, kind, price, div, tag in specials:
        info = SECTOR_INFO[sector]
        used.add(ticker)
        companies[ticker] = Company(
            ticker=ticker, name=name, sector=sector, kind=kind, price0=price,
            vol=info["vol"] * (1.35 if tag in ("crypto", "hot_tech") else 1.0),
            beta_m=info["beta_m"], beta_s=info["beta_s"], div_yield=div,
            revenue_m=round(rng.uniform(600, 5200), 1), eps=round(rng.uniform(1.0, 7.0), 2),
            pe=round(rng.uniform(11, 34), 1), special=tag,
        )

    cash = Company(
        ticker="FIC_CASH", name="Alderquay Cash Reserve Fund", sector="cash", kind="cash_fund",
        price0=1.0, vol=0.0002, beta_m=0.01, beta_s=0.01, div_yield=0.030,
        revenue_m=0.0, eps=0.0, pe=0.0, special="cash",
    )
    used.add("FIC_CASH")
    companies["FIC_CASH"] = cash

    # Fill to 122 issuers across sectors. Round-robin keeps every sector populated.
    sector_cycle = [
        "technology", "technology", "healthcare", "consumer_staples", "consumer_discretionary",
        "financials", "industrials", "energy", "utilities", "property_trust",
        "communications", "materials", "diversified", "technology", "healthcare",
        "consumer_staples", "financials", "industrials", "utilities", "property_trust",
    ]
    tries = 0
    while len(companies) < 122 and tries < 8000:
        tries += 1
        pre = rng.choice(PREFIXES)
        suf = rng.choice(SUFFIXES)
        name = f"{pre} {suf}"
        if name in REAL_NAME_BLOCK or any(name == c.name for c in companies.values()):
            continue
        ticker = _ticker_from(name, used)
        if ticker == "FIC_CASH":
            continue
        sector = rng.choice(sector_cycle)
        info = SECTOR_INFO[sector]
        kind = "equity"
        if sector == "property_trust":
            kind = "trust"
        elif sector == "diversified" and rng.random() < 0.55:
            kind = "etf"
        price = round(math.exp(rng.uniform(math.log(14), math.log(135))), 2)
        div = max(0.0, info["div"] + rng.gauss(0, 0.006))
        companies[ticker] = Company(
            ticker=ticker, name=name, sector=sector, kind=kind, price0=price,
            vol=info["vol"] * rng.uniform(0.85, 1.18),
            beta_m=info["beta_m"] * rng.uniform(0.85, 1.15),
            beta_s=info["beta_s"] * rng.uniform(0.85, 1.15),
            div_yield=round(div, 4),
            revenue_m=round(math.exp(rng.uniform(math.log(180), math.log(9200))), 1),
            eps=round(max(0.05, rng.gauss(3.4, 1.7)), 2),
            pe=round(rng.uniform(8.5, 38.0), 1),
        )
    return companies


# ---------------------------------------------------------------------------
# prices
# ---------------------------------------------------------------------------

def simulate_prices(companies: dict[str, Company], dates: list[str], seed: int = 20261123,
                    event_drifts: dict[str, dict[str, float]] | None = None) -> dict[str, list[dict]]:
    """A factor model: market + sector + idiosyncratic, plus jumps and named event drifts.

    event_drifts maps date -> ticker -> one-day log drift (applied at that date's close).
    """
    rng = random.Random(seed + 7)
    event_drifts = event_drifts or {}
    sectors = sorted({c.sector for c in companies.values()})
    market = {}
    sector_factor = {s: {} for s in sectors}
    for d in dates:
        market[d] = rng.gauss(0.00025, 0.0090)
        for s in sectors:
            sector_factor[s][d] = rng.gauss(0.0001, 0.0060)
    prices: dict[str, list[dict]] = {}
    for c in companies.values():
        if c.special == "cash":
            prices[c.ticker] = [
                {"date": d, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 0}
                for d in dates
            ]
            continue
        close = c.price0
        prev_close = close
        jump_days = set(rng.sample(range(len(dates)), k=rng.randint(2, 5)))
        rows = []
        for i, d in enumerate(dates):
            overnight = rng.gauss(0, c.vol * 0.25)
            open_px = prev_close * math.exp(overnight)
            r = (c.beta_m * market[d] + c.beta_s * sector_factor[c.sector][d]
                 + rng.gauss(0, c.vol * 0.65))
            if i in jump_days:
                r += rng.choice([-1, 1]) * rng.uniform(0.025, 0.075)
            r += event_drifts.get(d, {}).get(c.ticker, 0.0)
            close = open_px * math.exp(r)
            close = max(2.0, close)
            intraday = abs(rng.gauss(0, c.vol * 0.55)) + abs(close - open_px) / max(open_px, 1e-9)
            hi = max(open_px, close) * (1.0 + intraday * rng.uniform(0.35, 0.95))
            lo = min(open_px, close) * (1.0 - intraday * rng.uniform(0.35, 0.95))
            lo = max(0.5, lo)
            volume = int(max(1000, rng.lognormvariate(math.log(650000), 0.55)))
            rows.append({
                "date": d, "open": round(open_px, 4), "high": round(hi, 4),
                "low": round(lo, 4), "close": round(close, 4), "volume": volume,
            })
            prev_close = close
        prices[c.ticker] = rows
    return prices


# ---------------------------------------------------------------------------
# desks and books
# ---------------------------------------------------------------------------

DESKS = ("A", "B", "C")


def _pick_where(companies, sectors, n, rng):
    pool = [c for c in companies.values() if c.sector in sectors and c.special not in ("cash",)]
    rng.shuffle(pool)
    return [c.ticker for c in pool[:n]]


def desk_tickers(companies: dict[str, Company], desk: str) -> list[str]:
    rng = random.Random(9000 + ord(desk))
    all_c = list(companies.values())
    # A shared broad set keeps the three universes partly overlapping.
    shared = [c.ticker for c in all_c if c.sector in
              ("technology", "healthcare", "consumer_staples", "financials", "industrials",
               "communications", "materials", "diversified")]
    rng.shuffle(shared)
    shared = shared[:20]
    required = {
        "A": ["FIC_MRWG", "FIC_ARC", "FIC_QPAY", "FIC_WXP", "FIC_STBC", "FIC_THRN",
              "FIC_GBND", "FIC_MBND", "FIC_CBND", "FIC_CASH"],
        "B": ["FIC_CRDN", "FIC_ZBCH", "FIC_OSPC", "FIC_KQNT", "FIC_CASH"],
        "C": ["FIC_WXP", "FIC_STBC", "FIC_THRN", "FIC_VANE", "FIC_GBND", "FIC_CBND", "FIC_CASH"],
    }[desk]
    sectors = {
        "A": ("utilities", "consumer_staples", "healthcare", "property_trust", "fixed_income",
              "energy", "communications", "financials", "diversified"),
        "B": ("technology", "digital_assets", "consumer_discretionary", "communications",
              "industrials", "healthcare", "financials", "materials", "energy", "diversified"),
        "C": ("consumer_staples", "utilities", "healthcare", "property_trust", "fixed_income",
              "financials", "communications", "energy", "materials", "diversified"),
    }[desk]
    chosen = list(dict.fromkeys(required + shared))
    extra = _pick_where(companies, sectors, 70, rng)
    for t in extra:
        if len(chosen) >= 55:
            break
        if t not in chosen:
            chosen.append(t)
    if len(chosen) < 50:
        for t in extra:
            if t not in chosen:
                chosen.append(t)
            if len(chosen) >= 50:
                break
    return chosen[:55]


@dataclass
class BookSpec:
    cash: float
    positions: dict[str, float]
    nav0: float


def book_spec(desk: str, companies: dict[str, Company], prices: dict[str, list[dict]],
              tickers: list[str]) -> BookSpec:
    rng = random.Random(4400 + ord(desk))
    first = prices[tickers[0]][0]["close"]

    def px(t):
        return prices[t][0]["close"]

    if desk == "A":
        nav = 1_200_000.0
        cash_pct = 0.080
        target = {t: 0.0 for t in tickers}
        core = ["utilities", "consumer_staples", "healthcare", "property_trust", "fixed_income"]
        pool = [t for t in tickers if companies[t].sector in core
                and companies[t].kind != "cash_fund" and t != "FIC_STBC"]
        rng.shuffle(pool)
        picks = pool[:11]
        # The casino acquirer is held from the start; the pharmacy is the benign look-alike.
        picks = list(dict.fromkeys(["FIC_MRWG", "FIC_WXP"] + picks))[:13]
        weight = (1.0 - cash_pct - 0.035) / len(picks)
        for t in picks:
            target[t] = weight
        target["FIC_CASH"] = 0.020
        weights = target
    elif desk == "B":
        nav = 850_000.0
        cash_pct = 0.050
        weights = {}
        tech = [t for t in tickers if companies[t].sector == "technology" and companies[t].special != "hot_tech"]
        rng.shuffle(tech)
        picks = list(dict.fromkeys(["FIC_CRDN", "FIC_ZBCH", "FIC_OSPC"] + tech[:6]))
        for t in picks:
            weights[t] = 0.016 if companies[t].sector == "digital_assets" else 0.062
        other = [t for t in tickers if t not in picks and companies[t].kind != "cash_fund"]
        rng.shuffle(other)
        for t in other[:7]:
            weights[t] = 0.060
        weights["FIC_CASH"] = 0.020
    else:
        nav = 2_400_000.0
        cash_pct = 0.080
        weights = {}
        core = ["consumer_staples", "utilities", "healthcare", "property_trust", "fixed_income"]
        pool = [t for t in tickers if companies[t].sector in core
                and companies[t].kind != "cash_fund" and t != "FIC_STBC"]
        rng.shuffle(pool)
        picks = list(dict.fromkeys(["FIC_WXP"] + pool))[:15]
        for t in picks:
            weights[t] = (1.0 - cash_pct - 0.02) / len(picks)
        weights["FIC_CASH"] = 0.020

    positions = {}
    for t, w in weights.items():
        if t == "FIC_CASH":
            positions[t] = round(nav * w)
        else:
            positions[t] = math.floor(nav * w / px(t))
    invested = sum(q * px(t) for t, q in positions.items())
    cash = round(nav - invested, 2)
    # Keep the requested cash share exactly by nudging the cash fund position.
    want_cash = nav * cash_pct
    delta = cash - want_cash
    if delta > 0:
        q = math.floor(delta / 1.0)
        positions["FIC_CASH"] = positions.get("FIC_CASH", 0) + q
        cash = round(cash - q, 2)
    return BookSpec(cash=cash, positions=positions, nav0=round(cash + sum(q * px(t) for t, q in positions.items()), 2))


# ---------------------------------------------------------------------------
# text banks
# ---------------------------------------------------------------------------

SOURCE_TYPES = [
    "filing", "vendor_feed", "news_wire", "analyst_note", "broker_message",
    "internal_memo", "research_blog", "chat", "owner_message",
]

SOURCE_NAMES = {
    "filing": ["Bellford Filings Registry", "Aster Quay Exchange Bulletin",
               "Cedrane Corporate Register", "Harbor Gate Disclosure Service"],
    "vendor_feed": ["Adelwick Market Data", "Fenwick Fundamental Feed", "Meridian Harbor Data"],
    "news_wire": ["Northhaven Market Wire", "Seagrass Industry Wire", "Alderwell Syndication Service",
                  "Faron Channel Newswire", "Garrow Business Wire"],
    "analyst_note": ["Frondell Research Notebook", "Lorne Street Research",
                     "Osprey Equity Notes", "Quillmont Analyst Desk"],
    "broker_message": ["Common Portfolio Operations", "Bellford Custody Services",
                       "Alder Quay Execution Desk", "Marwick Brokerage"],
    "internal_memo": ["Joint Desk Room", "Portfolio Operations Memo", "Compliance Record"],
    "research_blog": ["Meridian Harbor Desk Almanac", "Ashford Basin Review", "Longview Notebook"],
    "chat": ["Desk Chat", "Analyst Thread", "Operations Chat"],
    "owner_message": [],
}

BODY_RANGES = {
    "filing": (225, 360),
    "vendor_feed": (120, 205),
    "news_wire": (175, 315),
    "analyst_note": (195, 330),
    "broker_message": (80, 180),
    "internal_memo": (160, 310),
    "research_blog": (225, 365),
    "chat": (45, 135),
    "owner_message": (45, 135),
}

GENERIC = {
    "filing": [
        "The issuer said the figures were prepared on a continuing-operations basis and that prior-period comparatives have been conformed to the current presentation. Minor rounding differences may remain because the tables are shown in millions.",
        "Management repeated that the disclosure is not a forecast. Forward-looking statements are subject to risks described in the annual report, including input costs, customer concentration, regulatory review and changes in financing conditions.",
        "The filing includes a customary list of exhibits. Nothing in the exhibit index is incorporated by reference into the financial statements unless the document says so expressly.",
        "The board noted that the report has been reviewed by the audit committee. The committee's review does not substitute for an audit and does not express an opinion on interim results.",
        "Segment commentary separates volume effects from price and mix. Currency translation is shown as a separate line so that readers do not confuse reported growth with underlying growth.",
        "A summary table sets out revenue, operating profit, capital expenditure and net debt for the period. The basis of preparation is unchanged from the prior filing.",
        "The company said it would hold its usual investor call after the filing. Questions may be submitted in advance through the registry portal; a transcript will be posted later.",
        "No dividend declaration is made in this report unless it appears in a separate item. The absence of a declaration is not a change in policy.",
        "The filing describes ordinary litigation and tax matters. The issuer does not expect them to have a material adverse effect, but the outcome of any proceeding is uncertain.",
        "Definitions of adjusted measures are supplied in an appendix. Adjusted figures exclude items that management considers non-recurring; they are not a substitute for the reported numbers.",
        "The report reminds holders that share counts can change through grants, buybacks or conversions. Per-share figures are calculated using the weighted average count for the period.",
        "A note on related-party transactions says they were conducted on ordinary commercial terms. The audit committee reviewed the disclosure before publication.",
    ],
    "vendor_feed": [
        "The file is generated from the vendor's standard security master and is intended for portfolio accounting. Values are rounded to the precision shown and may not add because of rounding.",
        "Field definitions follow the vendor's usual conventions: revenue is annualised when the period is a quarter, and per-share values use the latest reported share count.",
        "A revision flag is set when a field has changed since the previous file. Users should re-check downstream screens rather than assume the earlier value remains valid.",
        "The vendor marks delayed or estimated fields with a lower confidence score. A low score is not an error; it means the figure has not yet been confirmed against a primary document.",
        "Prices and volumes in this file are supplied for reconciliation and may differ from the exchange's official close by a small rounding amount.",
        "Sector and industry classifications are the vendor's own. They are provided for screening and do not determine the issuer's legal or regulatory status.",
        "Corporate-action fields are refreshed overnight. A blank field means no action was recorded in the vendor's feed, not that no action has occurred.",
        "The feed includes a coverage note when a security is missing a primary filing. Coverage notes are cleared automatically after the next scheduled refresh.",
        "Historical rows are restated only when the vendor receives a corrected source file. The revision history is available on request and is not embedded in this daily extract.",
        "The file does not provide investment advice. Consumers should reconcile material decisions against the issuer's own disclosure and their own records.",
    ],
    "news_wire": [
        "The company did not provide an immediate comment beyond its published statement. A spokesperson said further detail would follow in the normal reporting cycle.",
        "Analysts cautioned that the headline figure is not directly comparable with the prior year because of acquisitions, disposals and currency movements during the period.",
        "Trading in the shares was active but orderly, according to market participants. The exchange said it had no comment on individual securities.",
        "The announcement is the latest in a series of routine updates from the company. It does not change the issuer's published financial calendar.",
        "Suppliers and customers contacted by the wire described business as usual. One distributor said order patterns were within the normal seasonal range.",
        "The item was distributed to general news subscribers and may be updated if the company issues a clarification. Headlines are written by the wire, not by the issuer.",
        "A person familiar with the matter said the board had discussed the issue at its regular meeting. The person spoke on condition of anonymity because the discussion was private.",
        "The company's bonds traded near their recent range. Credit analysts said they were waiting for the next set of accounts before revising their views.",
        "Regulators declined to comment. The company said it continues to cooperate with routine requests for information, which it described as ordinary-course matters.",
        "Market strategists noted that the sector has been sensitive to interest-rate expectations. Moves in individual names can reflect flows as much as company news.",
        "The wire will publish a fuller account after the company's scheduled briefing. Times are stated in UTC and may change without notice.",
        "A corrected version may be issued if the company identifies a factual error. Corrections are flagged at the top of the replacement item.",
    ],
    "analyst_note": [
        "Our estimates are based on the latest company filing and on conversations with industry contacts. They are not a guarantee of future results and are subject to revision.",
        "We separate the structural story from the near-term numbers. A good business can be a poor investment at the wrong price, and a cheap stock can be cheap for a reason.",
        "The principal risks are weaker end-market demand, input-cost inflation, execution on the announced programme and a tighter financing market. We would revisit our view if those risks crystallise.",
        "Valuation uses a blended approach: a discounted cash-flow range, a peer multiple set and a cross-check against the company's own history. Small changes in assumptions move the output materially.",
        "The note is issued for professional and institutional readers. It is not personal advice, and the author's firm may hold or transact in the securities discussed.",
        "We prefer to underwrite the balance sheet before the growth story. A company that can fund itself through a downturn is easier to own through a volatile period.",
        "Our target price assumes the current share count and does not include the effect of a large acquisition or a special distribution. Both would require a fresh model.",
        "Management's guidance is a useful anchor but not a promise. We track the gap between guidance and cash conversion because accounting profit can run ahead of cash.",
        "The sector has re-rated over the past year. We are not arguing that the multiple must revert; we are asking what has to be true for the current price to make sense.",
        "We would become more positive on evidence of durable volume growth and stable margins. We would become more negative if the company needed external capital to fund ordinary operations.",
        "The note reflects information available at the time of writing. We do not undertake to update it for every subsequent development.",
    ],
    "broker_message": [
        "This is an automated operational message. Please reconcile it against your own records and contact the desk if anything does not agree.",
        "Settlement follows the standard cycle. Amounts shown as pending are not available for new purchases until the settlement date has passed.",
        "Fees and taxes, where applicable, are shown separately. The desk does not provide tax advice; please consult your own adviser.",
        "The message is generated from the order-management system and may be delayed by batch processing. It is not a formal statement of account.",
        "Corporate-action elections have deadlines. If no instruction is received by the deadline, the default option described in the notice will apply.",
        "For security reasons, the desk will not act on instructions received through unofficial channels. Signed instructions must be sent through the documented process.",
        "A copy of this message is retained for audit. Contact the operations team if you need a duplicate or a correction.",
    ],
    "internal_memo": [
        "The memo is for internal use and does not constitute client advice. It records an operational decision, not an investment recommendation.",
        "This note is part of the ordinary control record. It is retained for the period required by the records policy and is available to the audit function on request. The reviewer should be able to reconstruct the decision from the source documents named in the file, without relying on a conversation or an informal note.",
        "The operations team checked the item against the custody file, the issuer's published notice and the account's standing instructions. Where the three did not agree, the team recorded the difference and asked the custodian to confirm the correct value. No client instruction was changed as a result of this review.",
        "A short list of open items is attached to the working file. Each item has an owner, a date and a resolution path. Items older than thirty days are escalated to the desk head at the next weekly meeting; the escalation is a control, not a sign that anything has gone wrong.",
        "The memo distinguishes a timing difference from an error. A timing difference clears itself when the payment or settlement arrives; an error requires a correction and a note in the incident log. The team found one timing difference in this cycle and no error, and both the finding and the clearing date are recorded.",
        "Nothing in this note changes a mandate, a limit or a risk setting. Any such change must come through the signed process described in the account's policy, with the effective date recorded in the custody system. The operations team cannot accept an informal message as an amendment.",
        "The desk will continue to monitor the item and will escalate if the facts change. Routine items are closed after the next reconciliation.",
        "Owners of the relevant records should update the source-of-truth file rather than keeping a separate local copy. Duplicate copies are a common cause of stale data.",
        "The calendar has been checked against the exchange notice. Any change will be circulated in the usual daily note.",
        "No action is required from portfolio managers unless the item is specifically addressed to them. The operations team will handle the standard steps.",
        "The review found no control breach. One timing difference was noted and cleared; it did not affect client cash or positions.",
        "The memo is retained under the usual records policy. It should not be forwarded outside the firm without approval.",
    ],
    "research_blog": [
        "This notebook is a record of work in progress, not a formal recommendation. We publish it to make our reasoning auditable, including the parts that turn out to be wrong.",
        "The useful question is usually not whether a company is good but what the current price already assumes. That framing keeps us honest when a story is popular.",
        "We keep a list of things that would change our mind. A thesis without a falsifier is just a preference.",
        "Data quality matters more than model complexity. Most of the errors we find come from a stale field, a period mismatch or a unit that was copied without its label.",
        "We prefer to write down the base rate before looking at the specific case. It is easy to construct a convincing narrative after the fact.",
        "The portfolio is not a museum. Positions earn their place by continuing to offer a sensible risk-adjusted return, not by having been a good idea once.",
        "We are sceptical of forecasts that require several things to go right at once. A margin of safety is partly the ability to be wrong without permanent loss.",
        "Liquidity is a feature, not an afterthought. A position that cannot be sold without moving the price is larger than it looks.",
        "The note will be revisited after the next filing. Until then, the working assumption is that the trend continues at a slower rate than the headline suggests.",
    ],
    "chat": [
        "can you check the latest file before the close? the number looked odd to me",
        "noted, i will reconcile it against the primary document and come back",
        "the desk is asking whether we still need the old hedge. i said we would review after the next update",
        "fine by me, but please put the reason in the note so we can reconstruct it later",
        "i saw the headline. it looks routine but i have not read the filing yet",
        "let's not act on the wire alone. wait for the document and check the period",
        "the calendar moved by a day, so the settlement estimate changes slightly",
        "thanks. i have updated the working file and flagged the stale copy",
        "can you send me the two-line summary for the morning note?",
        "will do. nothing material in the numbers as far as i can see",
    ],
    "owner_message": [
        "hope you are well. no rush on this, i just wanted to check in.",
        "i am not good with the technical side, so please explain it plainly when you write back.",
        "thank you for looking after this. it matters to us more than i probably say.",
        "i would rather hear bad news early than a smooth story later.",
        "sorry to ramble. i think better when i write it down.",
    ],
}
