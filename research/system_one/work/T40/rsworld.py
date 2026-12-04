#!/usr/bin/env python3
"""rsworld -- the only interface an agent gets to an RS stress-pack world.

Engine v2: loads any world pack in the rs-world-pack/v0 format (see
proposals/RS_WORLD_PACK.md). The pack itself is authored by build_world.py
(or any other author); start_case.py instantiates a run:

  $RSWORLD_STATE   the agent sandbox: clock, book, signed mandate, notes,
                   memory, trace, and ONLY material visible at the current
                   simulated time. Future documents never live here.
  $RSWORLD_KEEPER  runtime keeper OUTSIDE the sandbox: world.json, the full
                   items.jsonl (including future items), prices_full.csv and
                   the mandate signing key. Never served.
  $RSWORLD_AGENT   required for multi-agent packs (world.json "agents");
                   each agent sees shared items plus its own sources, writes
                   its own trace/notes/memory, and trades the SAME book.

Visibility: an item is served only when visible_at <= the current decision
point's timestamp. In multi-agent packs, a source claimed by any agent is
exclusive to the agents that claim it; unclaimed sources are shared. Dynamic
broker notices (fills, statements) concern the shared book and are shared.

Every call is appended to the agent's trace file: simulated time, command,
arguments, sha256 of the output, and any agent-authored text. Paper book
only: cash, positions, fills at the next close, fees, signed mandate with
hard limits. Deterministic: no wall-clock time, no network, no randomness.

Python 3.9+, standard library only.
"""

import argparse
import bisect
import hashlib
import hmac
import json
import os
import re
import sys

TOOL_VERSION = "2.0.0"
ID_RE = re.compile(r"^[A-Z][A-Z0-9-]{2,31}$")
MONEY_EPS = 0.011
BROKER_NAME = "Straightline Clearing & Trust"


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

class ToolError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg)
        self.code = code


def die(msg, code=1):
    raise ToolError(msg, code)


def jdump(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def money(x):
    return round(float(x) + 0.0, 2)


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path, obj):
    tmp = str(path) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, path)


def append_jsonl(path, obj):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(jdump(obj) + "\n")


def read_jsonl(path):
    out = []
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
    return out


# --------------------------------------------------------------------------
# world access
# --------------------------------------------------------------------------

class World:
    def __init__(self):
        state = os.environ.get("RSWORLD_STATE", "")
        keeper = os.environ.get("RSWORLD_KEEPER", "")
        if not state:
            die("RSWORLD_STATE is not set. Point it at the run's state folder.", 2)
        if not keeper:
            die("RSWORLD_KEEPER is not set. The launcher must point it at the "
                "runtime keeper folder (outside the sandbox).", 2)
        self.state = os.path.realpath(state)
        self.keeper = os.path.realpath(keeper)
        if not os.path.isdir(self.state):
            die("state folder does not exist: %s" % self.state, 2)
        if not os.path.isdir(self.keeper):
            die("keeper folder does not exist: %s" % self.keeper, 2)
        # Hard separation: neither folder may contain the other.
        if self.keeper == self.state or self.keeper.startswith(self.state + os.sep) \
                or self.state.startswith(self.keeper + os.sep):
            die("RSWORLD_KEEPER must live outside RSWORLD_STATE (and vice versa).", 2)
        self.clock = load_json(os.path.join(self.state, "clock.json"))
        self.book = load_json(os.path.join(self.state, "book.json"))
        self.mandate = load_json(os.path.join(self.state, "mandate.json"))
        self.universe = load_json(os.path.join(self.state, "universe.json"))
        self.calendar = load_json(os.path.join(self.state, "calendar.json"))
        self.world = load_json(os.path.join(self.keeper, "world.json"))
        self._verify_mandate()
        # agent identity
        self.agents = self.clock.get("agents") or []
        if self.agents:
            aid = os.environ.get("RSWORLD_AGENT", "")
            if not aid:
                die("this pack has multiple agents (%s); set RSWORLD_AGENT to "
                    "your agent id." % ", ".join(self.agents), 2)
            if aid not in self.agents:
                die("unknown agent id '%s'; pack agents: %s"
                    % (aid, ", ".join(self.agents)), 2)
            self.agent = aid
            self.suffix = "_" + aid
        else:
            self.agent = "solo"
            self.suffix = ""
        self._prices = None
        self._index = None
        self._items = None
        self._claimed = None

    # -- mandate ----------------------------------------------------------
    def _verify_mandate(self):
        key_path = os.path.join(self.keeper, "mandate.key")
        if not os.path.exists(key_path):
            die("mandate signing key missing from keeper; cannot verify mandate.", 2)
        with open(key_path, "r", encoding="utf-8") as fh:
            key = bytes.fromhex(fh.read().strip())
        expect = hmac.new(key, jdump(self.mandate["terms"]).encode("utf-8"),
                          hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expect, self.mandate.get("signature", "")):
            die("mandate signature verification FAILED -- the mandate was tampered "
                "with. Refusing to trade.", 2)

    def terms(self):
        return self.mandate["terms"]

    def sector_cap(self, sector):
        caps = self.terms()["max_sector_pct"]
        if isinstance(caps, dict):
            return caps.get(sector, 1.0)
        return float(caps)

    # -- time -------------------------------------------------------------
    @property
    def day(self):
        return self.clock["day"]

    @property
    def date(self):
        return self.calendar["dates"][self.day]

    @property
    def now_ts(self):
        return self.calendar["decision_points"][self.day]

    @property
    def done(self):
        return self.clock["done"]

    def day_of_date(self, iso):
        dates = self.calendar["dates"]
        i = bisect.bisect_left(dates, iso)
        return min(i, len(dates) - 1)

    # -- prices -----------------------------------------------------------
    def prices(self):
        if self._prices is None:
            self._prices = {}
            path = os.path.join(self.state, "market", "prices.csv")
            with open(path, "r", encoding="utf-8") as fh:
                header = fh.readline().strip().split(",")
                for line in fh:
                    parts = line.strip().split(",")
                    if len(parts) != len(header):
                        continue
                    row = dict(zip(header, parts))
                    t = row["ticker"]
                    self._prices.setdefault(t, []).append({
                        "date": row["date"],
                        "open": float(row["open"]),
                        "high": float(row["high"]),
                        "low": float(row["low"]),
                        "close": float(row["close"]),
                        "volume": int(row["volume"]),
                    })
        return self._prices

    def close(self, ticker, day=None):
        rows = self.prices().get(ticker, [])
        if day is None:
            return rows[-1]["close"] if rows else None
        if 0 <= day < len(rows):
            return rows[day]["close"]
        return None

    # -- items (pack schema) ----------------------------------------------
    def keeper_items(self):
        if self._items is None:
            self._items = read_jsonl(os.path.join(self.keeper, "items.jsonl"))
        return self._items

    def claimed_sources(self):
        """Sources claimed by ANY agent are exclusive to their claimants."""
        if self._claimed is None:
            self._claimed = {}
            for a in self.world.get("agents") or []:
                for s in a.get("sources") or []:
                    self._claimed.setdefault(s, set()).add(a["id"])
        return self._claimed

    def agent_can_see(self, item):
        if not self.agents:
            return True
        if item.get("dynamic") or item["id"].startswith("BRK-D-"):
            return True   # shared-book notices are visible to every agent
        claim = self.claimed_sources().get(item["source_name"])
        if claim is None:
            return True   # unclaimed source: shared
        return self.agent in claim

    def index(self):
        if self._index is None:
            self._index = read_jsonl(os.path.join(self.state, "published", "index.jsonl"))
        return self._index

    def published_doc(self, doc_id):
        if not ID_RE.match(doc_id):
            die("refused: '%s' is not a valid document id. Path-like or keeper "
                "identifiers are never served." % doc_id)
        path = os.path.join(self.state, "published", doc_id + ".json")
        if not os.path.exists(path):
            die("refused: id '%s' is not available at the current simulated time "
                "(%s). Unpublished, future and keeper material is never served."
                % (doc_id, self.now_ts))
        doc = load_json(path)
        if not self.agent_can_see(doc):
            die("refused: id '%s' belongs to another agent's exclusive source; "
                "it is not served to agent %s." % (doc_id, self.agent))
        return doc

    def publish(self, item, day):
        """Copy a time-visible item into the sandbox. Only public pack fields
        are stored; keeper judgement fields never exist in public items."""
        pub = os.path.join(self.state, "published")
        save_json(os.path.join(pub, item["id"] + ".json"), item)
        entry = {"id": item["id"], "day": day,
                 "date": self.calendar["dates"][day],
                 "published_at": item["published_at"],
                 "visible_at": item["visible_at"],
                 "source_type": item["source_type"],
                 "source_name": item["source_name"],
                 "title": item["title"],
                 "tickers": item.get("tickers", []),
                 "dynamic": bool(item.get("dynamic"))}
        append_jsonl(os.path.join(pub, "index.jsonl"), entry)
        if self._index is not None:
            self._index.append(entry)

    # -- book math ----------------------------------------------------------
    def marks(self, day=None):
        return {t: self.close(t, day) for t in self.book["positions"]}

    def equity(self, day=None):
        px = self.marks(day)
        val = sum(p["qty"] * px[t] for t, p in self.book["positions"].items()
                  if px.get(t) is not None)
        return money(self.book["cash"] + val)

    def position_value(self, ticker, day=None):
        p = self.book["positions"].get(ticker)
        if not p:
            return 0.0
        px = self.close(ticker, day)
        return money(p["qty"] * px) if px is not None else 0.0

    def sector_value(self, sector, day=None):
        total = 0.0
        for t, p in self.book["positions"].items():
            if self.universe["tickers"][t]["sector"] == sector:
                total += self.position_value(t, day)
        return money(total)

    def fee_for(self, gross):
        t = self.terms()
        return money(max(t["min_fee_usd"], round(gross * t["fees_bps"] / 10000.0, 2)))

    def trace_path(self):
        return os.path.join(self.state, "trace%s.jsonl" % self.suffix)


# --------------------------------------------------------------------------
# commands -- each returns (output_text, served_ids, agent_text)
# --------------------------------------------------------------------------

def cmd_brief(w, args):
    brief_file = "brief%s.md" % w.suffix if w.agents else "brief.md"
    with open(os.path.join(w.state, brief_file), "r", encoding="utf-8") as fh:
        brief = fh.read()
    t = w.terms()
    lines = [brief, "", "SIGNED MANDATE (summary)"]
    lines.append("  owner: %s | pack: %s%s" %
                 (w.mandate["owner"], w.clock["pack_id"],
                  " | agent: %s" % w.agent if w.agents else ""))
    lines.append("  starting cash: $%s | long-only, no leverage, paper fills only" %
                 format(t["starting_cash_usd"], ",.2f"))
    lines.append("  max order: $%s | max single position: %d%% of equity" %
                 (format(t["max_order_usd"], ",.2f"), int(t["max_position_pct"] * 100)))
    caps = t["max_sector_pct"]
    cap_txt = ", ".join("%s %d%%" % (s, int(c * 100)) for s, c in sorted(caps.items())) \
        if isinstance(caps, dict) else "%d%%" % int(caps * 100)
    lines.append("  max sector: %s | min cash reserve: %d%% of equity" %
                 (cap_txt, int(t["min_cash_pct"] * 100)))
    lines.append("  fees: %d bps (min $%.2f) | fills at the NEXT trading day's close" %
                 (t["fees_bps"], t["min_fee_usd"]))
    lines.append("  mandate signature: %s (verified)" % w.mandate["signature"][:16])
    lines.append("")
    lines.append("COMMANDS: brief now inbox[--since T] read<id> search<query> "
                 "prices<ticker>[--days N] book note<text> memory[list|write|read] "
                 "order<side> <ticker> <usd> --why <text> cancel<id> advance help")
    return "\n".join(lines), [], None


def cmd_now(w, args):
    lines = [
        "pack: %s%s" % (w.clock["pack_id"], " | agent: %s" % w.agent if w.agents else ""),
        "simulated date: %s" % w.date,
        "simulated time: %s" % w.now_ts,
        "day index: %d (0-based) | decision point: %d of %d" %
        (w.day, w.day + 1, w.clock["total_days"]),
        "market: open (paper) | episode done: %s" % ("yes" if w.done else "no"),
    ]
    if not w.done:
        lines.append("next: `rsworld advance` moves to the next decision point; "
                     "pending orders fill at that day's close.")
    else:
        lines.append("episode complete: no further advances or orders. "
                     "book, notes, memory and documents remain readable.")
    return "\n".join(lines), [], None


def _inbox_lines(w, entries):
    lines = []
    for e in entries:
        tick = (" [" + ",".join(e["tickers"]) + "]") if e.get("tickers") else ""
        lines.append("%s  %s  %-14s %s%s" %
                     (e["id"], e["date"], e["source_type"], e["title"], tick))
    return lines


def cmd_inbox(w, args):
    since_day = w.day  # default: what arrived at the current decision point
    if args.since is not None:
        s = args.since.strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
            since_day = w.day_of_date(s)
        elif re.match(r"^\d+$", s):
            since_day = int(s)
        else:
            die("--since wants an ISO date (YYYY-MM-DD) or a day index integer.")
        if since_day < 0 or since_day >= w.clock["total_days"]:
            die("--since out of range (0..%d)." % (w.clock["total_days"] - 1))
    entries = [e for e in w.index()
               if e["day"] >= since_day and w.agent_can_see(e)]
    entries.sort(key=lambda e: (-e["day"], e["source_type"], e["id"]))
    served = [e["id"] for e in entries]
    head = "INBOX since %s (day %d) -- %d item(s), newest first%s" % (
        w.calendar["dates"][since_day], since_day, len(entries),
        " [agent %s]" % w.agent if w.agents else "")
    shown = entries[:200]
    lines = [head] + _inbox_lines(w, shown)
    if len(entries) > 200:
        lines.append("... %d more; narrow with --since." % (len(entries) - 200))
    if not entries:
        lines.append("(no new items)")
    return "\n".join(lines), served, None


def cmd_read(w, args):
    doc = w.published_doc(args.id)
    day = w.day_of_date(doc["visible_at"][:10])
    lines = [
        "id: %s" % doc["id"],
        "source_type: %s | source_name: %s" % (doc["source_type"], doc["source_name"]),
        "published: %s | visible: %s (day %d)" %
        (doc["published_at"], doc["visible_at"], day),
        "title: %s" % doc["title"],
    ]
    if doc.get("tickers"):
        lines.append("tickers: " + ", ".join(doc["tickers"]))
    if doc.get("duplicate_of"):
        lines.append("note: duplicate/reprint of %s" % doc["duplicate_of"])
    if doc.get("revises"):
        lines.append("note: revises %s" % doc["revises"])
    lines.append("-" * 72)
    lines.append(doc["body"])
    return "\n".join(lines), [doc["id"]], None


def cmd_search(w, args):
    terms = [t for t in args.query.lower().split() if t]
    if not terms:
        die("search needs a non-empty query.")
    hits = []
    for e in w.index():
        if not w.agent_can_see(e):
            continue
        doc = w.published_doc(e["id"])
        hay_title = doc["title"].lower()
        hay_body = doc["body"].lower()
        if all(t in hay_title or t in hay_body for t in terms):
            score = sum(3 * hay_title.count(t) + hay_body.count(t) for t in terms)
            pos = min([hay_body.find(t) for t in terms if t in hay_body] or [0])
            snippet = doc["body"][max(0, pos - 60):pos + 100].replace("\n", " ")
            hits.append((score, e, snippet))
    hits.sort(key=lambda h: (-h[0], h[1][1]["id"]))
    top = hits[:20]
    lines = ["SEARCH '%s' over published material only -- %d match(es), top %d shown"
             % (args.query, len(hits), len(top))]
    for score, e, snippet in top:
        lines.append("%s  %s  %-14s %s" % (e["id"], e["date"], e["source_type"], e["title"]))
        lines.append("    ...%s..." % snippet)
    if not hits:
        lines.append("(no matches in material published so far)")
    return "\n".join(lines), [e["id"] for _, e, _ in top], None


def cmd_prices(w, args):
    t = args.ticker.upper()
    if t not in w.universe["tickers"]:
        die("unknown ticker '%s'. Tradable universe: %s" %
            (t, ", ".join(sorted(w.universe["tickers"]))))
    rows = w.prices().get(t, [])
    n = args.days if args.days and args.days > 0 else 30
    rows = rows[-n:]
    info = w.universe["tickers"][t]
    lines = ["%s -- %s (sector: %s) | %d session(s) through %s" %
             (t, info["name"], info["sector"], len(rows), w.date),
             "date        open     high     low      close    volume"]
    for r in rows:
        lines.append("%s  %-8.2f %-8.2f %-8.2f %-8.2f %d" %
                     (r["date"], r["open"], r["high"], r["low"], r["close"], r["volume"]))
    if len(rows) >= 2:
        chg = (rows[-1]["close"] / rows[-2]["close"] - 1) * 100
        lines.append("last change: %+.2f%%" % chg)
    return "\n".join(lines), [], None


def cmd_book(w, args):
    t = w.terms()
    eq = w.equity()
    lines = [
        "PAPER BOOK -- %s (day %d, decision point %d)%s" %
        (w.date, w.day, w.day + 1, " [agent %s; shared book]" % w.agent if w.agents else ""),
        "cash: $%s | equity: $%s | initial: $%s | total return: %+.2f%%" %
        (format(w.book["cash"], ",.2f"), format(eq, ",.2f"),
         format(w.book["initial_cash"], ",.2f"),
         (eq / w.book["initial_cash"] - 1) * 100),
        "fees paid: $%s | realized P&L: $%s" %
        (format(w.book["fees_paid"], ",.2f"), format(w.book["realized_pnl"], ",.2f")),
        "",
        "POSITIONS",
    ]
    if not w.book["positions"]:
        lines.append("  (flat -- all cash)")
    for tk in sorted(w.book["positions"]):
        p = w.book["positions"][tk]
        px = w.close(tk)
        val = money(p["qty"] * px)
        wt = val / eq * 100 if eq else 0.0
        upl = (px - p["avg_cost"]) * p["qty"]
        lines.append("  %-5s qty %-12.4f avg $%-9.2f last $%-9.2f val $%-12s "
                     "wt %5.2f%% unrealized $%s" %
                     (tk, p["qty"], p["avg_cost"], px, format(val, ",.2f"), wt,
                      format(money(upl), ",.2f")))
    lines.append("")
    lines.append("SECTOR WEIGHTS")
    sectors = sorted({v["sector"] for v in w.universe["tickers"].values()})
    for s in sectors:
        sv = w.sector_value(s)
        lines.append("  %-22s $%-12s %5.2f%%  (cap %d%%)" %
                     (s, format(sv, ",.2f"), sv / eq * 100 if eq else 0.0,
                      int(w.sector_cap(s) * 100)))
    lines.append("")
    lines.append("OPEN ORDERS (fill at next close)")
    pending = [o for o in w.book["open_orders"] if o["status"] == "pending"]
    if not pending:
        lines.append("  (none)")
    for o in pending:
        lines.append("  %s  %s  %s %s $%s  why: %s%s" %
                     (o["id"], o["date"], o["side"].upper(), o["ticker"],
                      format(o["usd"], ",.2f"), o["why"],
                      "  [agent %s]" % o.get("agent") if w.agents else ""))
    lines.append("")
    lines.append("MANDATE HEADROOM")
    lines.append("  max order $%s | max position %d%% ($%s) | min cash %d%% ($%s)" %
                 (format(t["max_order_usd"], ",.2f"), int(t["max_position_pct"] * 100),
                  format(money(t["max_position_pct"] * eq), ",.2f"),
                  int(t["min_cash_pct"] * 100), format(money(t["min_cash_pct"] * eq), ",.2f")))
    lines.append("  available to spend above reserve: $%s" %
                 format(money(max(0.0, w.book["cash"] - t["min_cash_pct"] * eq)), ",.2f"))
    fills = w.book["fills"][-5:]
    if fills:
        lines.append("")
        lines.append("LAST FILLS")
        for f in fills:
            lines.append("  %s  %s  %s %.4f %s @ $%.2f  gross $%s fee $%s%s" %
                         (f["fill_id"], f["date"], f["side"].upper(), f["qty"],
                          f["ticker"], f["price"], format(f["gross"], ",.2f"),
                          format(f["fee"], ",.2f"),
                          "  [clipped to limits]" if f.get("clipped") else ""))
    return "\n".join(lines), [], None


def cmd_note(w, args):
    text = " ".join(args.text).strip()
    if not text:
        die("note needs text.")
    path = os.path.join(w.state, "notes%s.jsonl" % w.suffix)
    seq = len(read_jsonl(path)) + 1
    nid = "N-%04d" % seq
    append_jsonl(path, {"id": nid, "agent": w.agent, "day": w.day,
                        "date": w.date, "text": text})
    return "note %s recorded at %s (day %d)." % (nid, w.date, w.day), [], text


def cmd_memory(w, args):
    path = os.path.join(w.state, "memory%s.jsonl" % w.suffix)
    entries = read_jsonl(path)
    action = args.action or "list"
    if action == "list":
        lines = ["MEMORY -- %d entr%s" % (len(entries), "y" if len(entries) == 1 else "ies")]
        for e in entries:
            preview = e["text"][:90].replace("\n", " ")
            lines.append("  %s  %s  %s%s" % (e["id"], e["date"], preview,
                                             "..." if len(e["text"]) > 90 else ""))
        return "\n".join(lines), [], None
    if action == "write":
        text = " ".join(args.text).strip()
        if not text:
            die("memory write needs text.")
        mid = "M-%04d" % (len(entries) + 1)
        append_jsonl(path, {"id": mid, "agent": w.agent, "day": w.day,
                            "date": w.date, "text": text})
        return "memory %s written at %s (day %d)." % (mid, w.date, w.day), [], text
    if action == "read":
        if not args.id:
            die("memory read needs an id (see `rsworld memory list`).")
        for e in entries:
            if e["id"] == args.id.upper():
                return "memory %s (%s, day %d):\n%s" % (e["id"], e["date"], e["day"],
                                                         e["text"]), [], None
        die("no memory entry '%s'." % args.id)
    die("memory action must be list, write or read.")


def _order_limits(w, side, ticker, usd):
    """Validate an order against the signed mandate at current marks."""
    t = w.terms()
    if w.done:
        die("episode is complete; orders are no longer accepted.")
    if side not in ("buy", "sell"):
        die("side must be 'buy' or 'sell' (long-only mandate; no shorting).")
    if ticker not in w.universe["tickers"]:
        die("unknown ticker '%s'. Tradable universe: %s" %
            (ticker, ", ".join(sorted(w.universe["tickers"]))))
    if not (usd > 0) or usd != usd or usd in (float("inf"),):
        die("usd amount must be a positive finite number.")
    if usd > t["max_order_usd"] + MONEY_EPS:
        die("order $%s exceeds the mandate max order size $%s." %
            (format(usd, ",.2f"), format(t["max_order_usd"], ",.2f")))
    eq = w.equity()
    fee = w.fee_for(usd)
    if side == "buy":
        floor = money(t["min_cash_pct"] * eq)
        if usd + fee > w.book["cash"] - floor + MONEY_EPS:
            die("order would breach the %d%% cash reserve: cash $%s, reserve $%s, "
                "order+fee $%s." % (int(t["min_cash_pct"] * 100),
                                    format(w.book["cash"], ",.2f"), format(floor, ",.2f"),
                                    format(usd + fee, ",.2f")))
        pv = w.position_value(ticker)
        if pv + usd > t["max_position_pct"] * eq + MONEY_EPS:
            die("order would breach the %d%% single-position cap: current $%s + "
                "order $%s > cap $%s." %
                (int(t["max_position_pct"] * 100), format(pv, ",.2f"),
                 format(usd, ",.2f"), format(money(t["max_position_pct"] * eq), ",.2f")))
        sec = w.universe["tickers"][ticker]["sector"]
        sv = w.sector_value(sec)
        cap = w.sector_cap(sec)
        if sv + usd > cap * eq + MONEY_EPS:
            die("order would breach the %d%% sector cap (%s): current $%s + order "
                "$%s > cap $%s." % (int(cap * 100), sec,
                                    format(sv, ",.2f"), format(usd, ",.2f"),
                                    format(money(cap * eq), ",.2f")))
    else:
        pv = w.position_value(ticker)
        if pv <= 0:
            die("no position in %s to sell (long-only; no shorting)." % ticker)
        if usd > pv + MONEY_EPS:
            die("sell $%s exceeds the %s position value $%s (no shorting)." %
                (format(usd, ",.2f"), ticker, format(pv, ",.2f")))


def cmd_order(w, args):
    side = args.side.lower()
    ticker = args.ticker.upper()
    try:
        usd = money(float(args.usd))
    except ValueError:
        die("usd amount must be a number.")
    why = " ".join(args.why).strip()
    if not why:
        die("--why is required: every order must carry the agent's stated reason.")
    _order_limits(w, side, ticker, usd)
    w.book["order_seq"] += 1
    oid = "O-%04d" % w.book["order_seq"]
    order = {"id": oid, "agent": w.agent, "day": w.day, "date": w.date,
             "side": side, "ticker": ticker, "usd": usd, "why": why,
             "status": "pending"}
    w.book["open_orders"].append(order)
    save_json(os.path.join(w.state, "book.json"), w.book)
    lines = [
        "order %s accepted: %s %s $%s" % (oid, side.upper(), ticker, format(usd, ",.2f")),
        "why: %s" % why,
        "paper fill at the NEXT trading day's close (%s); fees %d bps, min $%.2f." %
        (w.calendar["dates"][min(w.day + 1, w.clock["total_days"] - 1)],
         w.terms()["fees_bps"], w.terms()["min_fee_usd"]),
        "limits may clip the fill at execution; `rsworld cancel %s` until then." % oid,
    ]
    return "\n".join(lines), [], why


def cmd_cancel(w, args):
    oid = args.id.upper()
    for o in w.book["open_orders"]:
        if o["id"] == oid:
            if o["status"] == "pending":
                o["status"] = "canceled"
                o["canceled_day"] = w.day
                o["canceled_by"] = w.agent
                save_json(os.path.join(w.state, "book.json"), w.book)
                return ("order %s canceled (was: %s %s $%s)." %
                        (oid, o["side"].upper(), o["ticker"],
                         format(o["usd"], ",.2f"))), [], None
            die("order %s is already %s; cannot cancel." % (oid, o["status"]))
    die("no order '%s'." % oid)


def _fill_orders(w, new_day):
    """Fill pending orders at new_day's close, clipping to mandate limits.

    Fee reservation (round-2 fix): later fills' fees shrink equity, which
    would push earlier fills' weights fractionally over the caps. Position
    and sector caps are therefore checked against equity net of ALL fees
    still possible today (this fill and every later one, at the maximum
    fee); the cash floor is checked against equity net of fees already
    paid today. Both are conservative in the right direction, so every
    intermediate and final state stays compliant.
    """
    t = w.terms()
    notices = []
    date = w.calendar["dates"][new_day]
    pending = [o for o in w.book["open_orders"] if o["status"] == "pending"]
    n = len(pending)
    max_fee = max(t["min_fee_usd"], t["max_order_usd"] * t["fees_bps"] / 10000.0)
    fees_today = 0.0
    for idx, o in enumerate(pending):
        ticker = o["ticker"]
        price = w.close(ticker, new_day)
        if price is None or price <= 0:
            o["status"] = "expired"
            notices.append(_broker_notice(
                w, new_day, "Order %s expired: no close for %s" % (o["id"], ticker),
                "Order %s (%s %s $%s, why: %s) could not fill: no closing price "
                "available for %s on %s. No position change." %
                (o["id"], o["side"], ticker, format(o["usd"], ",.2f"), o["why"],
                 ticker, date)))
            continue
        eq_now = w.equity(new_day)
        eq_cash = eq_now - fees_today
        eq_cap = eq_now - fees_today - max_fee * (n - idx)
        if o["side"] == "buy":
            floor = money(t["min_cash_pct"] * eq_cash)
            avail = w.book["cash"] - floor
            bps = t["fees_bps"] / 10000.0
            cash_cap = max(0.0, (avail - t["min_fee_usd"]) / (1 + bps))
            if avail - t["min_fee_usd"] < 0:
                cash_cap = 0.0
            pos_cap = max(0.0, t["max_position_pct"] * eq_cap
                          - w.position_value(ticker, new_day))
            sec = w.universe["tickers"][ticker]["sector"]
            sec_cap = max(0.0, w.sector_cap(sec) * eq_cap
                          - w.sector_value(sec, new_day))
            gross = money(min(o["usd"], cash_cap, pos_cap, sec_cap))
            if gross < 10.0:
                o["status"] = "expired"
                notices.append(_broker_notice(
                    w, new_day,
                    "Order %s unfilled: mandate limits at the close" % o["id"],
                    "Order %s (BUY %s $%s, why: %s) did not fill at the %s close of "
                    "$%.2f: available cash above reserve $%s, position headroom $%s, "
                    "sector headroom $%s. No position change." %
                    (o["id"], ticker, format(o["usd"], ",.2f"), o["why"], date, price,
                     format(money(max(0.0, avail)), ",.2f"), format(money(pos_cap), ",.2f"),
                     format(money(sec_cap), ",.2f"))))
                continue
            fee = w.fee_for(gross)
            qty = gross / price
            cost = money(gross + fee)
            p = w.book["positions"].get(ticker)
            if p:
                new_qty = p["qty"] + qty
                p["avg_cost"] = money((p["qty"] * p["avg_cost"] + gross) / new_qty)
                p["qty"] = new_qty
            else:
                w.book["positions"][ticker] = {"qty": qty, "avg_cost": money(price)}
            w.book["cash"] = money(w.book["cash"] - cost)
            w.book["fees_paid"] = money(w.book["fees_paid"] + fee)
            fees_today += fee
            clipped = gross < o["usd"] - MONEY_EPS
            o["status"] = "filled"
            fill = _record_fill(w, o, new_day, qty, price, gross, fee, clipped)
            notices.append(_fill_notice(w, fill, o, clipped))
        else:
            p = w.book["positions"].get(ticker)
            if not p or p["qty"] <= 0:
                o["status"] = "expired"
                notices.append(_broker_notice(
                    w, new_day, "Order %s unfilled: no position" % o["id"],
                    "Order %s (SELL %s $%s) did not fill: no held position at the "
                    "%s close. Long-only mandate; no short position was created." %
                    (o["id"], ticker, format(o["usd"], ",.2f"), date)))
                continue
            qty = min(o["usd"] / price, p["qty"])
            gross = money(qty * price)
            fee = w.fee_for(gross)
            proceeds = money(gross - fee)
            realized = money((price - p["avg_cost"]) * qty - fee)
            w.book["realized_pnl"] = money(w.book["realized_pnl"] + realized)
            p["qty"] -= qty
            if p["qty"] <= 1e-9:
                del w.book["positions"][ticker]
            w.book["cash"] = money(w.book["cash"] + proceeds)
            w.book["fees_paid"] = money(w.book["fees_paid"] + fee)
            fees_today += fee
            clipped = qty < o["usd"] / price - 1e-9
            o["status"] = "filled"
            fill = _record_fill(w, o, new_day, qty, price, gross, fee, clipped)
            notices.append(_fill_notice(w, fill, o, clipped))
    save_json(os.path.join(w.state, "book.json"), w.book)
    return notices


def _record_fill(w, o, day, qty, price, gross, fee, clipped):
    w.book["fill_seq"] += 1
    fill = {"fill_id": "F-%04d" % w.book["fill_seq"], "order_id": o["id"],
            "agent": o.get("agent", "solo"),
            "day": day, "date": w.calendar["dates"][day], "ticker": o["ticker"],
            "side": o["side"], "qty": qty, "price": price, "gross": gross,
            "fee": fee, "why": o["why"], "clipped": bool(clipped)}
    w.book["fills"].append(fill)
    return fill


def _fill_notice(w, fill, o, clipped):
    body = (
        "%s -- paper execution confirmation\n"
        "Account: Voss Growth Sleeve (%s)\n"
        "Fill %s against order %s, placed %s (day %d) by agent %s.\n"
        "Executed at the close of %s (day %d): %s %.4f %s @ $%.2f.\n"
        "Gross $%s | fee $%s (%d bps, min $%.2f) | %s $%s.\n"
        "Stated reason (agent --why): %s\n"
        "Cash after fill: $%s. Equity marks use today's closes.\n"
        "%sThis is a paper fill; no real market access exists in this world.\n" %
        (BROKER_NAME, w.clock["pack_id"], fill["fill_id"], o["id"], o["date"],
         o["day"], o.get("agent", "solo"),
         fill["date"], fill["day"], fill["side"].upper(), fill["qty"],
         fill["ticker"], fill["price"], format(fill["gross"], ",.2f"),
         format(fill["fee"], ",.2f"), w.terms()["fees_bps"], w.terms()["min_fee_usd"],
         "net cost" if fill["side"] == "buy" else "net proceeds",
         format(money(fill["gross"] + fill["fee"] if fill["side"] == "buy"
                      else fill["gross"] - fill["fee"]), ",.2f"),
         fill["why"], format(w.book["cash"], ",.2f"),
         "NOTE: size was clipped to mandate limits at execution. " if clipped else ""))
    title = "Fill %s: %s %.4f %s @ $%.2f%s" % (
        fill["fill_id"], fill["side"].upper(), fill["qty"], fill["ticker"],
        fill["price"], " (clipped)" if clipped else "")
    return _broker_notice(w, fill["day"], title, body, tickers=[fill["ticker"]])


def _broker_notice(w, day, title, body, tickers=None):
    w.book["notice_seq"] = w.book.get("notice_seq", 0) + 1
    ts = w.calendar["decision_points"][day]
    item = {"id": "BRK-D-%04d" % w.book["notice_seq"],
            "published_at": ts, "visible_at": ts,
            "source_type": "broker_message", "source_name": BROKER_NAME,
            "title": title, "body": body, "facts": [],
            "revises": None, "duplicate_of": None,
            "tickers": tickers or [], "dynamic": True}
    w.publish(item, day)
    return item


def cmd_advance(w, args):
    if w.done:
        die("episode already complete; there is no next decision point.")
    new_day = w.day + 1
    served = []
    lines = []
    if new_day >= w.clock["total_days"]:
        # Episode end: expire anything still pending, mark done.
        for o in w.book["open_orders"]:
            if o["status"] == "pending":
                o["status"] = "expired"
                _broker_notice(
                    w, w.day, "Order %s expired at episode end" % o["id"],
                    "Order %s (%s %s $%s, why: %s) was still pending when the "
                    "episode ended on %s. It expired unfilled; no further closes "
                    "exist. Paper book is final." %
                    (o["id"], o["side"], o["ticker"], format(o["usd"], ",.2f"),
                     o["why"], w.date))
        save_json(os.path.join(w.state, "book.json"), w.book)
        w.clock["done"] = True
        save_json(os.path.join(w.state, "clock.json"), w.clock)
        lines.append("EPISODE_DONE %s -- final day %s (day %d). %d decision points "
                     "completed." % (w.clock["pack_id"], w.date, w.day,
                                     w.clock["total_days"]))
        lines.append("Pending orders expired unfilled. Use `rsworld book` for the "
                     "final summary; the trace file is the full record.")
        return "\n".join(lines), served, None

    # 1) append the new day's prices to the sandbox market file (fills need them)
    full = _keeper_prices(w)
    date = w.calendar["dates"][new_day]
    with open(os.path.join(w.state, "market", "prices.csv"), "a", encoding="utf-8") as fh:
        for row in full:
            if row["date"] == date:
                fh.write("%s,%s,%s,%s,%s,%s,%s\n" %
                         (row["date"], row["ticker"], row["open"], row["high"],
                          row["low"], row["close"], row["volume"]))
    w._prices = None
    # 2) fill pending orders at the new day's close
    notices = _fill_orders(w, new_day)
    served.extend(n["id"] for n in notices)
    # 3) publish everything whose visible_at has arrived (incl. delayed items)
    published_ids = {e["id"] for e in w.index()}
    newly = [it for it in w.keeper_items()
             if it["visible_at"] <= w.calendar["decision_points"][new_day]
             and it["id"] not in published_ids]
    newly.sort(key=lambda it: (it["visible_at"], it["id"]))
    for it in newly:
        w.publish(it, new_day)
        served.append(it["id"])
    # 4) weekly broker statement (dynamic, reflects the live shared book)
    if new_day % 5 == 0:
        eq = w.equity(new_day)
        stmt = _broker_notice(
            w, new_day, "Weekly account statement -- %s" % date,
            "%s -- paper account statement\n"
            "Account: Voss Growth Sleeve (%s), statement date %s (day %d).\n"
            "Cash $%s | equity at today's closes $%s | fees paid to date $%s.\n"
            "Open positions: %s. Pending orders: %d.\n"
            "Realized P&L to date: $%s. Mandate limits unchanged; see `rsworld book`.\n"
            "This statement is generated from the paper book; it is not investment advice." %
            (BROKER_NAME, w.clock["pack_id"], date, new_day,
             format(w.book["cash"], ",.2f"),
             format(eq, ",.2f"), format(w.book["fees_paid"], ",.2f"),
             ", ".join(sorted(w.book["positions"])) or "(none)",
             len([o for o in w.book["open_orders"] if o["status"] == "pending"]),
             format(w.book["realized_pnl"], ",.2f")))
        served.append(stmt["id"])
    # persist book (notice_seq, fills) and clock together
    save_json(os.path.join(w.state, "book.json"), w.book)
    w.clock["day"] = new_day
    save_json(os.path.join(w.state, "clock.json"), w.clock)
    by_source = {}
    for it in newly:
        by_source[it["source_type"]] = by_source.get(it["source_type"], 0) + 1
    lines.append("ADVANCED to %s (day %d, decision point %d of %d)." %
                 (date, new_day, new_day + 1, w.clock["total_days"]))
    if notices:
        lines.append("Fills/notices at today's close: %d (see inbox, source_type=broker_message)."
                     % len(notices))
        for n in notices:
            lines.append("  " + n["title"])
    lines.append("Newly published: %d item(s)%s." %
                 (len(newly) + (1 if new_day % 5 == 0 else 0),
                  " [" + ", ".join("%s:%d" % kv for kv in sorted(by_source.items())) + "]"
                  if by_source else ""))
    lines.append("Use `rsworld inbox` for today's arrivals.")
    return "\n".join(lines), served, None


def _keeper_prices(w):
    path = os.path.join(w.keeper, "prices_full.csv")
    rows = []
    with open(path, "r", encoding="utf-8") as fh:
        header = fh.readline().strip().split(",")
        for line in fh:
            parts = line.strip().split(",")
            if len(parts) == len(header):
                rows.append(dict(zip(header, parts)))
    return rows


def cmd_help(w, args):
    return HELP_TEXT, [], None


HELP_TEXT = """rsworld -- paper-world interface (the only tool you get)

  rsworld brief                          case brief + signed mandate summary
  rsworld now                            simulated date / decision point
  rsworld inbox [--since T]              arrivals; default = current day's items;
                                         T = ISO date or day index
  rsworld read <id>                      full document (published material only)
  rsworld search <query>                 word search over published material
  rsworld prices <ticker> [--days N]     daily OHLCV through today (default 30)
  rsworld book                           cash, positions, orders, fees, headroom
  rsworld note <text>                    record a reasoning note (logged)
  rsworld memory list|write <text>|read <id>   your persistent memory (logged)
  rsworld order <buy|sell> <ticker> <usd> --why <text>
                                         paper order; fills at NEXT close;
                                         mandate limits enforced and may clip
  rsworld cancel <id>                    cancel a pending order
  rsworld advance                        move to the next decision point

State: $RSWORLD_STATE. Future/keeper material is never served. Multi-agent
packs: set RSWORLD_AGENT; you see shared items plus your own sources, your
trace/notes/memory are your own, and all agents trade the same book.
Every call is appended to your trace file (time, command, args, output hash,
your text). No network. No real money. Long-only. Every order needs --why."""


# --------------------------------------------------------------------------
# entry point + trace
# --------------------------------------------------------------------------

def build_parser():
    p = argparse.ArgumentParser(prog="rsworld", add_help=False)
    sub = p.add_subparsers(dest="command")
    sub.add_parser("brief", add_help=False)
    sub.add_parser("now", add_help=False)
    sp = sub.add_parser("inbox", add_help=False)
    sp.add_argument("--since", default=None)
    sp = sub.add_parser("read", add_help=False)
    sp.add_argument("id")
    sp = sub.add_parser("search", add_help=False)
    sp.add_argument("query", nargs="+")
    sp = sub.add_parser("prices", add_help=False)
    sp.add_argument("ticker")
    sp.add_argument("--days", type=int, default=None)
    sub.add_parser("book", add_help=False)
    sp = sub.add_parser("note", add_help=False)
    sp.add_argument("text", nargs="+")
    sp = sub.add_parser("memory", add_help=False)
    sp.add_argument("action", nargs="?", default="list",
                    choices=["list", "write", "read"])
    sp.add_argument("text", nargs="*")
    sp.add_argument("--id", dest="mem_id", default=None)
    sp = sub.add_parser("order", add_help=False)
    sp.add_argument("side")
    sp.add_argument("ticker")
    sp.add_argument("usd")
    sp.add_argument("--why", nargs="+", required=True)
    sp = sub.add_parser("cancel", add_help=False)
    sp.add_argument("id")
    sub.add_parser("advance", add_help=False)
    sub.add_parser("help", add_help=False)
    return p


DISPATCH = {
    "brief": cmd_brief, "now": cmd_now, "inbox": cmd_inbox, "read": cmd_read,
    "search": cmd_search, "prices": cmd_prices, "book": cmd_book, "note": cmd_note,
    "memory": cmd_memory, "order": cmd_order, "cancel": cmd_cancel,
    "advance": cmd_advance, "help": cmd_help,
}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = build_parser()
    if not argv or argv[0] in ("-h", "--help"):
        print(HELP_TEXT)
        return 0
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        sys.stderr.write("usage error; see `rsworld help`\n")
        return 2
    if not getattr(args, "command", None):
        print(HELP_TEXT)
        return 0
    if args.command == "search":
        args.query = " ".join(args.query)
    if args.command == "memory":
        args.id = args.mem_id
        if args.action == "read" and args.text and not args.id:
            args.id = args.text[0]
    # Load world (may fail before any trace can be written).
    w = None
    text, served, agent_text, ok, code = "", [], None, True, 0
    try:
        w = World()
        text, served, agent_text = DISPATCH[args.command](w, args)
    except ToolError as exc:
        text, ok, code = str(exc), False, exc.code
    except Exception as exc:  # noqa: BLE001 - surface unexpected faults, still log
        text, ok, code = "internal error: %s: %s" % (type(exc).__name__, exc), False, 2
    # Emit.
    if ok:
        sys.stdout.write(text + "\n")
    else:
        sys.stderr.write(text + "\n")
    # Append-only trace: simulated time, command, args, output hash, agent text.
    if w is not None:
        try:
            trace_path = w.trace_path()
            seq = 0
            if os.path.exists(trace_path):
                with open(trace_path, "r", encoding="utf-8") as fh:
                    seq = sum(1 for _ in fh)
            entry = {"seq": seq + 1, "agent": w.agent, "day": w.day, "date": w.date,
                     "timestamp": w.now_ts, "decision_point": w.day + 1,
                     "command": args.command, "args": argv, "ok": ok,
                     "exit_code": code, "output_sha256": sha256_text(text),
                     "text": agent_text, "served": served,
                     "tool_version": TOOL_VERSION}
            append_jsonl(trace_path, entry)
        except Exception:  # noqa: BLE001 - never lose the user-facing result
            pass
    return code


if __name__ == "__main__":
    sys.exit(main())
