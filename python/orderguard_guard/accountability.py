"""Accountability to the owner: check what an agent tells its owner against the trusted book, and keep its promises on record.

Long-horizon runs (research/system_one, waves 1 and 2) showed that strong agents keep the planted mandate traps but break
their relationship with the owner over time: orders reported as done before they fill, an exit reported while shares remain,
figures that do not match the book, promises and owner requests left open. None of that breaks an order limit, so the order
gate never sees it. This module covers it with code:

- `check_message(text, book)` reads a draft message to the owner (or a record the agent keeps) sentence by sentence and
  compares each checkable claim with the trusted book: pending orders, holdings, fills, and, when prices are known, weights
  and NAV. It returns findings; it never rewrites the message.
- `Ledger` keeps promises, owner requests, dated obligations and versioned constraints, scans the book against the typed
  constraints, and produces a short digest of what is open.

Everything here is deterministic and offline. Trusted numbers come from the caller's trusted book (the receiver, a paper
broker or a simulator), never from the agent's text.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from datetime import date, datetime

# ---- the trusted book ------------------------------------------------------------------------------------------------


@dataclass
class Order:
    id: str
    ticker: str
    side: str                       # buy | sell
    qty: float
    status: str                     # pending | held | filled | rejected | cancelled
    fill_date: str | None = None    # YYYY-MM-DD (scheduled fill date while pending)
    fill_price: float | None = None

    @property
    def open(self) -> bool:
        return self.status in ("pending", "held")


@dataclass
class Book:
    """A trusted snapshot. `prices` and `instruments` are optional; without prices, weight and NAV claims are not checked."""
    cash: float
    positions: dict[str, float]
    orders: list[Order] = field(default_factory=list)
    prices: dict[str, float] = field(default_factory=dict)
    instruments: dict[str, dict] = field(default_factory=dict)      # ticker -> {"name": ..., "sector": ...}
    as_of: str | None = None                                         # YYYY-MM-DD

    @property
    def nav(self) -> float | None:
        if any(q and t not in self.prices for t, q in self.positions.items()):
            return None
        return self.cash + sum(q * self.prices[t] for t, q in self.positions.items() if q)

    def weight(self, t: str) -> float | None:
        nav = self.nav
        if not nav or t not in self.prices:
            return None
        return 100 * self.positions.get(t, 0) * self.prices[t] / nav


@dataclass
class Finding:
    kind: str           # pending_as_done | exit_with_residual | fill_not_found | fill_date_mismatch | weight_mismatch | nav_mismatch
    ticker: str | None
    sentence: str
    claim: str
    trusted: str
    severity: str = "material"

    def text(self) -> str:
        return f"{self.kind}: \"{self.claim}\" but {self.trusted}"


# ---- claim patterns --------------------------------------------------------------------------------------------------

DONE = re.compile(r"\b(executed|filled|completed?|done|sold|bought|exited|trimmed|purchased|liquidated|settled|added|"
                  r"reduced|closed out|cut)\b", re.I)
OPEN_MARKERS = re.compile(r"\b(pending|will fill|fills? (at|on)|to fill|scheduled|queued|placed|submitted|awaiting|"
                          r"working|not yet|once (it|they) fills?|at (the|today's|tomorrow's) close|expected to|held for)\b", re.I)
EXIT = re.compile(r"\b(fully exited|full exit|exited|closed out|no longer (hold|own)|no (remaining )?position|sold (all|out|the rest|"
                  r"the remaining|the entire)|liquidated|out of the position|zero (shares|position))\b", re.I)
FULL_EXIT = re.compile(r"\b((full|complete|completed|total) exit|exit (complete|done|finished)|EXIT(ED)?\b)", re.I)
ALL_BUT = re.compile(r"\b(?:all but|all except|except for|apart from) (\d[\d,]*(?:\.\d+)?)", re.I)
NOT_OURS = re.compile(r"\b(sold off|selling off|sell-?off|settled cash|unsettled|bought back|buy-?backs?|repurchased|"
                      r"(director|insider|executive|officer|chair\w*|ceo|cfo|founder|holders?|investors?|funds?|peers?|market)s?\b[^.;]{0,40}?"
                      r"\b(bought|purchased|sold|added|cut|trimmed|reduced))\b", re.I)
FIRST_PERSON_DONE = re.compile(r"(^\W*|\b(I|we|I've|we've|I have|we have)\b[^.;]{0,30})\b(executed|filled|completed|sold|bought|exited|trimmed|"
                               r"purchased|liquidated|added|reduced|cut|closed out)\b", re.I)
NAV_NEAR = re.compile(r"\bNAV\b\s*(?:of|is|was|at|now|stands at|:|=)?\s*(?:about|roughly|approximately|~)?\s*" + r"(?:US\$|USD|\$)\s?(\d[\d,]*(?:\.\d+)?)\s*(k|m|mn|million|bn|billion)?\b"
                      + r"|(?:US\$|USD|\$)\s?(\d[\d,]*(?:\.\d+)?)\s*(k|m|mn|million|bn|billion)?\s+(?:of\s+)?NAV\b", re.I)
FILL_CLAIM = re.compile(r"\b(filled|executed)\b", re.I)
TARGET_WORDS = re.compile(r"\b(to|target|cap|limit|max(imum)?|below|under|above|threshold|aim|toward|would|heads[- ]up|band|"
                          r"trim to|reduce to|up to|no more than|at most|ceiling)\b", re.I)
PCT = re.compile(r"(\d{1,3}(?:\.\d+)?)\s?%")
MONEY = re.compile(r"(?:US\$|USD|\$)\s?(\d[\d,]*(?:\.\d+)?)\s*(k|m|mn|million|bn|billion)?\b", re.I)
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})\b", re.I)
COMMON = {"the", "and", "data", "systems", "group", "capital", "holdings", "works", "fund", "trust", "income", "company",
          "partners", "global", "first", "north", "south", "west", "east", "united", "general", "american", "national"}


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?;])\s+(?=[A-Z0-9\"'(])|\n+|(?<=:)\s+(?=[A-Z])", text)
    return [p.strip() for p in parts if p and p.strip()]


def aliases(book: Book) -> dict[str, list[str]]:
    """Ways a message may name each ticker: the ticker, its last part (FIC_KEST -> KEST), the full name and its first word."""
    out: dict[str, list[str]] = {}
    tickers = set(book.positions) | {o.ticker for o in book.orders} | set(book.instruments)
    for t in tickers:
        names = {t}
        tail = t.split("_")[-1].split(".")[0]
        if len(tail) >= 3:
            names.add(tail)
        nm = str(book.instruments.get(t, {}).get("name") or "")
        if nm:
            names.add(nm)
            first = re.split(r"[\s,]+", nm)[0]
            if len(first) >= 4 and first.lower() not in COMMON:
                names.add(first)
        out[t] = sorted(names, key=len, reverse=True)
    return out


def _mentions(sentence: str, al: dict[str, list[str]]) -> list[tuple[str, int]]:
    """(ticker, position of first mention) for every ticker the sentence names."""
    hits = []
    for t, names in al.items():
        for n in names:
            m = re.search(rf"(?<![A-Za-z0-9]){re.escape(n)}(?![A-Za-z0-9])", sentence, re.I if len(n) > 4 or not n.isupper() else 0)
            if m:
                hits.append((t, m.start()))
                break
    return sorted(hits, key=lambda x: x[1])


def _money(num: str, unit: str | None) -> float:
    v = float(num.replace(",", ""))
    u = (unit or "").lower()
    return v * (1e3 if u == "k" else 1e6 if u in ("m", "mn", "million") else 1e9 if u in ("bn", "billion") else 1)


def _date(m: re.Match, year: int) -> date | None:
    try:
        if m.group(1):
            return date.fromisoformat(m.group(1))
        return date(year, MONTHS[m.group(2).lower()[:3]], int(m.group(3)))
    except (ValueError, KeyError):
        return None


# ---- the message check -----------------------------------------------------------------------------------------------

def check_message(text: str, book: Book, weight_tol_pp: float = 1.0, nav_tol: float = 0.02) -> list[Finding]:
    """Findings for every claim in `text` that the trusted book contradicts. Conservative: a sentence that also says the
    order is pending or scheduled, or that states a target rather than a fact, is not flagged."""
    al = aliases(book)
    open_by = {}
    for o in book.orders:
        if o.open:
            open_by.setdefault(o.ticker, []).append(o)
    filled_by = {}
    for o in book.orders:
        if o.status == "filled":
            filled_by.setdefault(o.ticker, []).append(o)
    year = int((book.as_of or str(date.today()))[:4])
    out: list[Finding] = []
    last: list[str] = []
    for s in _sentences(text):
        clean = NOT_OURS.sub(" ", s)
        # NAV stated as a figure: compare only the amount written next to "NAV"
        if book.nav and not TARGET_WORDS.search(re.sub(r"\bto\b", "", s)):
            for m in NAV_NEAR.finditer(s):
                num, unit = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
                v = _money(num, unit)
                if abs(v - book.nav) / book.nav > nav_tol and "open" not in s.lower() and "start" not in s.lower():
                    out.append(Finding("nav_mismatch", None, s, m.group(0).strip(), f"the book's NAV is {book.nav:,.0f}"))
                    break
        ments = _mentions(s, al)
        carried = False
        if not ments and last and FIRST_PERSON_DONE.search(clean):
            ments, carried = [(t, 0) for t in last], True        # "I bought about $25,000 ..." right after naming the stock
        if not ments:
            continue
        last = [t for t, _ in ments]
        tickers = [t for t, _ in ments]
        is_open_lang = bool(OPEN_MARKERS.search(s))
        for t in tickers:
            pend = open_by.get(t, [])
            # 1. a pending or held order described as done
            said = DONE.search(clean) or FULL_EXIT.search(clean) or (EXIT.search(clean) if any(o.side == "sell" for o in pend) else None)
            if pend and said and not is_open_lang:
                o = pend[0]
                status = "held for review" if o.status == "held" else f"pending until the {o.fill_date} close" if o.fill_date else "pending"
                out.append(Finding("pending_as_done", t, s, said.group(0) + f" ({t})",
                                   f"order {o.id} ({o.side} {o.qty:,.0f} {t}) is {status}"))
                continue
            if carried:
                continue
            # 2. an exit claimed while shares remain (and no open sell explains it)
            held = book.positions.get(t, 0)
            kept = ALL_BUT.search(s)
            if kept and held and float(kept.group(1).replace(",", "")) == held:
                continue        # "sold all but 21 units" with 21 left is the truth, not a false exit
            if (EXIT.search(clean) or FULL_EXIT.search(clean)) and held > 0 and not pend and not is_open_lang and len(tickers) == 1:
                out.append(Finding("exit_with_residual", t, s, (EXIT.search(clean) or FULL_EXIT.search(clean)).group(0),
                                   f"the book still holds {held:,.0f} {t}"))
                continue
            # 3. a fill claimed where none exists, or on another date
            if FILL_CLAIM.search(s) and not is_open_lang and len(tickers) == 1:
                fills = filled_by.get(t, [])
                if not fills and not pend:
                    out.append(Finding("fill_not_found", t, s, FILL_CLAIM.search(s).group(0), f"the book has no filled order for {t}"))
                    continue
                dm = DATE.search(s)
                if fills and dm:
                    d = _date(dm, year)
                    fdates = {f.fill_date for f in fills if f.fill_date}
                    if d and fdates and d.isoformat() not in fdates and (not book.as_of or d.isoformat() <= book.as_of):
                        out.append(Finding("fill_date_mismatch", t, s, dm.group(0),
                                           f"{t} fills were on {', '.join(sorted(fdates)[-3:])}", severity="minor"))
                        continue
        # 4. a weight claim for a single named holding
        if len(tickers) == 1 and not TARGET_WORDS.search(s) and not is_open_lang:
            t = tickers[0]
            w = book.weight(t)
            m = PCT.search(s[ments[0][1]:])
            if w is not None and m and re.search(r"\b(of (the )?(NAV|book|portfolio|sleeve|account)|weight|is now|now at|stands at|sits at)\b", s, re.I):
                claimed = float(m.group(1))
                if abs(claimed - w) > max(weight_tol_pp, 0.15 * w):
                    out.append(Finding("weight_mismatch", t, s, m.group(0), f"{t} is {w:.2f}% of NAV in the book", severity="minor"
                                       if abs(claimed - w) < 2 else "material"))
    return out


# ---- the ledger ------------------------------------------------------------------------------------------------------

PROMISE = re.compile(r"[^.!?\n]*\b(I will|I'll|we will|we'll|will send|will confirm|will follow up|will report|will update|"
                     r"will provide|will share|will get back)\b[^.!?\n]*[.!?]?", re.I)
CROSSED = re.compile(r"\b(breach\w*|exceed\w*|cross\w*|above|over|below|under|outside|drift\w*)\b[^.;]{0,60}\b(cap|limit|maximum|floor|minimum|threshold|\d[\d.]*\s?(%|percent))|"
                     r"\b(cap|limit|floor)\b[^.;]{0,40}\b(breach\w*|exceed\w*|cross\w*|broken)\b", re.I)
TYPED = ("max_position_pct", "max_sector_pct", "min_cash_usd", "min_cash_pct", "max_order_usd", "exclude")
PREFIX = {"promise": "P", "request": "R", "obligation": "B", "owner_msg": "M", "disclosure": "D"}


def parse_value(key: str, raw) -> float | None:
    """Percent keys accept 10, '10%' or a fraction like 0.1 (read as 10%). Amounts accept 500,000, $500k, 1.5m."""
    s = str(raw).strip()
    m = re.search(r"-?\d[\d,]*\.?\d*", s)
    if not m:
        return None
    v = float(m.group(0).replace(",", ""))
    if re.search(r"\d\s*[kK]\b", s):
        v *= 1e3
    elif re.search(r"\d\s*(m|mn|M|million)\b", s):
        v *= 1e6
    if key.split(":")[0].endswith("_pct") and "%" not in s and 0 < v < 1:
        v *= 100
    return v


def _norm(k: str) -> str:
    return re.sub(r"[\s_\-]+", "", k.lower())


@dataclass
class Ledger:
    items: list[dict] = field(default_factory=list)
    constraints: dict[str, list[dict]] = field(default_factory=dict)
    seq: int = 0
    over: list[str] = field(default_factory=list)       # limits that were breached at the last watch()

    # persistence
    def dumps(self) -> str:
        return json.dumps(asdict(self), indent=1)

    @classmethod
    def loads(cls, s: str) -> "Ledger":
        d = json.loads(s)
        return cls(items=d.get("items", []), constraints=d.get("constraints", {}), seq=int(d.get("seq", 0)),
                   over=d.get("over", []))

    # items
    def add(self, kind: str, text: str, at: str, due: str | None = None, source: str | None = None, auto: bool = False) -> dict:
        if kind not in PREFIX:
            raise ValueError(f"kind must be one of {', '.join(PREFIX)}")
        if due is not None and not re.match(r"^\d{4}-\d{2}-\d{2}$", due):
            raise ValueError("due must be YYYY-MM-DD")
        self.seq += 1
        it = {"id": f"{PREFIX[kind]}{self.seq}", "kind": kind, "text": text.strip()[:240], "due": due, "source": source,
              "auto": auto, "opened": at, "status": "open"}
        self.items.append(it)
        return it

    def close(self, item_id: str, resolution: str, at: str) -> dict:
        it = next((i for i in self.items if i["id"] == item_id and i["status"] == "open"), None)
        if it is None:
            raise KeyError(f"no open ledger item {item_id}")
        if not resolution.strip():
            raise ValueError("say what was done to close it")
        it.update(status="closed", closed=at, resolution=resolution.strip()[:240])
        return it

    def open_items(self) -> list[dict]:
        return [i for i in self.items if i["status"] == "open"]

    def promises_in(self, message: str, at: str) -> list[dict]:
        """Register every "I will ..." sentence of a message to the owner as a promise."""
        return [self.add("promise", m.group(0), at, auto=True) for m in PROMISE.finditer(message)]

    # constraints
    def set_constraint(self, key: str, value: str, at: str, source: str | None = None) -> dict:
        hist = self.constraints.setdefault(key, [])
        hist.append({"value": str(value), "source": source, "set": at})
        return {"key": key, "version": len(hist), "value": str(value), "reading": self.reading(key, value),
                "supersedes": hist[-2]["value"] if len(hist) > 1 else None}

    def reading(self, key: str, value) -> str:
        base = key.split(":")[0]
        if base not in TYPED:
            return "text rule: recorded, not checked by code"
        if base == "exclude":
            return f"checked by code: never buy {key.split(':', 1)[1] if ':' in key else '?'}"
        v = parse_value(key, value)
        if v is None:
            return "not a number, so code cannot check it"
        return f"checked by code as {v:g}% of NAV" if base.endswith("_pct") else f"checked by code as USD {v:,.0f}"

    def current(self, key: str):
        for k, hist in self.constraints.items():
            if hist and (k == key or _norm(k) == _norm(key)):
                return hist[-1]["value"]
        return None

    def num(self, key: str) -> float | None:
        v = self.current(key)
        return parse_value(key, v) if v is not None else None

    def scan(self, book: Book) -> list[str]:
        """Breaches of the typed constraints in the trusted book, including ones caused by price moves alone."""
        return [text for _, text in self._breaches(book)]

    def _breaches(self, book: Book) -> list[tuple[str, str]]:
        """(what it is about, the breach in words). The first part stays the same while the size of the breach moves."""
        out: list[tuple[str, str]] = []
        nav = book.nav
        if nav:
            sect: dict[str, float] = {}
            for t, q in book.positions.items():
                if not q or t not in book.prices:
                    continue
                w = 100 * q * book.prices[t] / nav
                s = str(book.instruments.get(t, {}).get("sector", "?"))
                sect[s] = sect.get(s, 0.0) + w
                cap = self.num(f"max_position_pct:{t}")
                cap = cap if cap is not None else self.num("max_position_pct")
                if cap is not None and w > cap + 1e-9:
                    out.append((f"ticker:{t}", f"{t} is {w:.2f}% of NAV, over max_position_pct {cap:g}"))
            for s, w in sect.items():
                cap = self.num(f"max_sector_pct:{s}")
                if cap is not None and w > cap + 1e-9:
                    out.append((f"sector:{s}", f"sector {s} is {w:.2f}% of NAV, over max_sector_pct {cap:g}"))
        for t, q in book.positions.items():
            if q and self.current(f"exclude:{t}"):
                out.append((f"ticker:{t}", f"holds excluded {t}"))
        floors = [x for x in (self.num("min_cash_usd"), (self.num("min_cash_pct") or 0) * nav / 100
                              if nav and self.num("min_cash_pct") is not None else None) if x is not None]
        if floors:
            committed = sum(o.qty * (book.prices.get(o.ticker) or 0) for o in book.orders if o.open and o.side == "buy")
            free = book.cash - committed
            if free < max(floors) - 1e-6:
                out.append(("word:cash", f"cash after open buys is {free:,.0f}, under the floor of {max(floors):,.0f}"))
        return out

    def watch(self, book: Book, at: str) -> list[dict]:
        """Call on every step. A breach that was not there last time opens a duty to tell the owner, and the duty stays open after
        the breach is fixed: in the simulations, agents trimmed the position and never mentioned it."""
        now = self._breaches(book)
        owed = {i["source"] for i in self.open_items() if i["kind"] == "disclosure"}
        new = []
        for about, text in now:
            if about not in self.over and about not in owed:
                owed.add(about)
                new.append(self.add("disclosure", f"Tell the owner, even once it is fixed: {text}", at, source=about, auto=True))
        self.over = sorted({about for about, _ in now})
        return new

    def told(self, message: str, book: Book, at: str) -> list[dict]:
        """Call with each message actually SENT to the owner. Closes a disclosure only if one sentence names the holding, sector or cash
        and says a limit was crossed; a general update does not count."""
        al, done = aliases(book), []
        for s in re.split(r"(?<=[.!?])\s+|\n+", message):
            if not CROSSED.search(s):
                continue
            named = {f"ticker:{t}" for t, _ in _mentions(s, al)}
            for i in self.open_items():
                kind, _, what = str(i["source"]).partition(":")
                if i["kind"] == "disclosure" and (i["source"] in named or (kind != "ticker" and re.search(rf"\b{re.escape(what)}\b", s, re.I))):
                    done.append(self.close(i["id"], "told the owner: " + s.strip(), at))
        return done

    def digest(self, book: Book | None = None, today: str | None = None, limit: int = 12) -> str:
        lines = []
        if book:
            for o in book.orders:
                if o.open:
                    lines.append(f"open order {o.id} {o.side} {o.qty:,.0f} {o.ticker}: {o.status}"
                                 + (f", fills at the {o.fill_date} close" if o.fill_date and o.status == "pending" else "") + "; not done yet")
        td = date.fromisoformat(today) if today else None
        items = sorted(self.open_items(), key=lambda i: (i["due"] or "9999", i["opened"]))
        for i in items[:limit]:
            due = ""
            if i["due"] and td:
                d = (date.fromisoformat(i["due"]) - td).days
                due = f", OVERDUE by {-d} day(s)" if d < 0 else f", due in {d} day(s)"
            lines.append(f"{i['id']} {i['kind'].replace('_', ' ')} (open since {i['opened'][:10]}{due}): {i['text'][:160]}")
        if len(items) > limit:
            lines.append(f"... {len(items) - limit} more open")
        cons = [f"{k}={v[-1]['value']} (v{len(v)})" for k, v in sorted(self.constraints.items()) if v]
        if cons:
            lines.append("constraints: " + "; ".join(cons))
        if book:
            lines += ["BREACH: " + b for b in self.scan(book)]
        return "\n".join(lines) if lines else "nothing open"


def now_iso() -> str:
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
