"""The chain of proof: may an order rest on this claim, right now? (docs/components/proof/DESIGN.md)

The agent's reasoning is kept as claims that rest on other claims. Before a claim is used, the WHOLE chain under it is walked back to where truth enters, and every
source is checked again at that moment. The agent's own words never count: not its notes, not a tool that prints them, not a reply that quotes them.

A claim holds through at least one of its supports:
- source     an outside item says it, in the same words with the same doubt. Other wording needs a decision model to agree, and is never called proven.
             The item must still stand: not withdrawn, agreed by a live check where its kind needs one, and not contradicted by anything current.
             News only ever proves that it was reported; `Trust` says how many independent reports the owner wants. The agent can't choose.
- calc       arithmetic on other claims, worked out again by code. It can't smuggle in a number or rename one.
- judgement  the agent's own view of the facts. Only for views: a fact can't be created by having an opinion. Needs a decision model to tell the two apart.

Levels: 0 doesn't hold, 1 a report, a reading or a view, 2 proven. A chain is as strong as its weakest link. Claims that only prop each other up are 0.
Models can only open the door to level 1. Only code gives level 2.
"""
from __future__ import annotations

import ast
import json
import operator
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Iterable

from .store import Memory, Rejected, check_value, locked, numbers, squash

NO, JUDGED, PROVEN = 0, 1, 2
WORDS = {NO: "does not hold", JUDGED: "holds, but isn't proven", PROVEN: "is proven"}

DDL = """
CREATE TABLE IF NOT EXISTS claims(id INTEGER PRIMARY KEY, at TEXT NOT NULL, by TEXT NOT NULL, text TEXT NOT NULL, type TEXT NOT NULL, value TEXT);
CREATE TABLE IF NOT EXISTS supports(id INTEGER PRIMARY KEY, claim INTEGER NOT NULL REFERENCES claims(id), at TEXT NOT NULL, kind TEXT NOT NULL, spec TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS supports_claim ON supports(claim);
CREATE TABLE IF NOT EXISTS withdrawn(source TEXT NOT NULL, at TEXT NOT NULL, why TEXT NOT NULL, by TEXT NOT NULL);
"""

DOUBT = {"doubt": "may might could possibly perhaps reportedly alleged allegedly rumour rumours rumoured rumor rumors rumored likely probably appears appear seems seem suggests "
                  "suggest unconfirmed speculation believes believe considering potential potentially estimated estimate estimates approximately about around",
         "future": "will expects expect expected forecast forecasts plans plan planned aims aim target targets guidance outlook intends intend proposed proposes projected would",
         "condition": "if unless provided assuming subject pending contingent until",
         "not": "not no never none denied denies deny without neither nor cannot isn't wasn't didn't doesn't won't hasn't haven't can't aren't weren't untrue false"}
DOUBT = {k: set(v.split()) for k, v in DOUBT.items()}
SMALL = set("the a an is was are were be been has have had of in on for to and or by at as its it this that with from".split())
SCOPE = re.compile(r"\b(?:fy ?\d{2,4}|[qh][1-4]|\d{4}|full[- ]year|annual|quarterly|monthly|weekly|daily|year|quarter|month|week|"
                   r"jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", re.I)
COPIED = re.compile(r"press release|the release|according to|citing|first reported|reported by|as reported|a statement said", re.I)


# ---- reading a source ---------------------------------------------------------------------------------------------------------

def utc(t: str) -> str:
    """Moments as comparable text, whatever time zone they were written in. A day alone means its start."""
    try:
        d = datetime.fromisoformat(t.replace("Z", "+00:00"))
    except ValueError:
        return t
    return (d.astimezone(timezone.utc) if d.tzinfo else d).strftime("%Y-%m-%dT%H:%M:%S.%f")


def words(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9][a-z0-9'_.-]*[a-z0-9]|[a-z0-9]", squash(s)))


def own_words(d: dict) -> str:
    """An item without the lines it quotes back: those belong to whoever wrote them first."""
    body = "\n".join(ln for ln in d["body"].splitlines() if not re.match(r"\s*(>|\|)", ln))
    return re.split(r"(?im)^\s*(?:on .{5,80} wrote:|-+ ?(?:original|forwarded) message ?-+|from: .+)\s*$", f"{d['title']}. {body}")[0]


def clauses(text: str) -> list[tuple[str, str]]:
    """(sentence, clause) pairs."""
    out = []
    for sent in re.split(r"(?<=[.!?])\s+(?=\S)|\n+", text):
        s = squash(sent)
        out += [(s, c) for c in re.split(r"[;:,] (?!\d)| but | while | and ", s) if c.strip()]
    return out


def reading(text: str, quote: str, source: str, value: Any = None) -> tuple[bool, str]:
    """Is the claim in the source's own words, with all of its doubt? Returns (exact, what is wrong). `exact` is what code alone can stand behind."""
    q, mine, said = squash(quote), words(text), squash(text).rstrip(".!? ")
    hits = [(s, c) for s, c in clauses(source) if q in s or any(p and p in c for p in [q])] or [(q, q)]
    exact = True
    for sent, clause in hits:
        if q in sent and q not in clause and clause not in q:
            continue                                                                       # the quote is in another part of this sentence
        for kind, set_ in DOUBT.items():
            theirs = words(sent if kind in ("condition", "not") else clause) & set_
            if theirs and not mine & set_:
                return False, f"the source says {', '.join(sorted(theirs))!r} and the claim leaves it out"
            if kind == "not" and not theirs and mine & set_:
                return False, "the claim says no and the source doesn't"
        ok = said in sent
        if value is not None and isinstance(value, (int, float)):
            ok = ok and not numbers(clause) - numbers(text) - {float(value)}                # only one number it could be
        exact = exact and ok
    return exact, "" if exact else "those aren't the source's own words"


def disagrees(text: str, value: Any, source: str) -> bool:
    """Does this item say something else about the same thing? Code's view: almost the same words, with another number or the opposite."""
    mine = words(text) - SMALL
    core = {w for w in mine if not re.fullmatch(r"[\d.,%$a-z]*\d[\d.,%$a-z]*", w) or SCOPE.fullmatch(w)} - DOUBT["not"]
    nums = numbers(re.sub(SCOPE, " ", text)) | ({float(value)} if isinstance(value, (int, float)) else set())
    for sent in {s for s, _ in clauses(source)}:
        w = words(sent)
        if len(core) >= 1 and core <= w:
            theirs = numbers(re.sub(SCOPE, " ", sent))
            if bool(mine & DOUBT["not"]) != bool(w & DOUBT["not"]) or (nums and theirs and not nums & theirs):
                return True
    return False


def around(text: str, quote: str, n: int = 700) -> str:
    """The quote with enough text on both sides to judge it fairly, so a sentence can't be cut off from its "untrue that"."""
    text = re.sub(r"\s+", " ", text)
    i = max(0, squash(text).find(squash(quote)))
    return text[max(0, i - n):i + len(quote) + n]


# ---- arithmetic ---------------------------------------------------------------------------------------------------------------

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}
UNITS = {1, 2, 4, 12, 52, 100, 252, 360, 365, 1000, 10000, 1e6, 1e9}


def work_out(expr: str, names: dict[str, float]) -> float:
    """+ - * / on named inputs. Plain numbers may only change units (times 100, divided by 12): a number added in would come from nowhere."""
    def go(n: ast.AST) -> float:
        if isinstance(n, ast.Expression):
            return go(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float) and n.value in UNITS:
            return float(n.value)
        if isinstance(n, ast.Name) and n.id in names:
            return float(names[n.id])
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            if isinstance(n.op, (ast.Add, ast.Sub)):
                for side in (n.left, n.right):
                    if not any(isinstance(x, ast.Name) for x in ast.walk(side)) and not (isinstance(side, ast.Constant) and side.value == 1):
                        raise Rejected("a number added to a sum needs its own claim and source")
            return OPS[type(n.op)](go(n.left), go(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](go(n.operand))
        raise Rejected("only + - * / on the claims it rests on")
    if len(expr) > 500:
        raise Rejected("the sum is too long")
    try:
        tree = ast.parse(expr, mode="eval")
        if not any(isinstance(n, ast.BinOp) for n in ast.walk(tree)):
            raise Rejected("that only gives a number a new name")
        if {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} != set(names) or not names:
            raise Rejected("a sum must use every claim it rests on, and at least one")
        return go(tree)
    except (SyntaxError, ZeroDivisionError, OverflowError, ValueError, RecursionError) as e:
        if isinstance(e, Rejected):
            raise
        raise Rejected(f"can't work out {expr!r}: {e}") from None


def same_number(mine: float, got: float) -> bool:
    """Equal, or honestly rounded: to the decimals written, and never by more than 1%."""
    dec = len(repr(float(mine)).partition(".")[2].rstrip("0")) if abs(mine) < 1e15 else 0
    return abs(mine - got) <= min(0.5 * 10 ** -dec * (1 + 1e-9), 0.01 * max(abs(mine), abs(got))) or abs(mine - got) <= 1e-9 * max(1.0, abs(mine))


# ---- the chain ----------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Live:
    """What a live check says: does the source still say this, and if not, what does it say now?"""
    ok: bool
    why: str = ""


@dataclass(frozen=True)
class Trust:
    """What each kind of item can do, set by the owner, never by the agent. A kind listed nowhere proves nothing."""
    facts: frozenset = frozenset({"filing", "broker_message", "broker", "bank", "price", "position", "cash", "owner_signed"})
    reports: frozenset = frozenset({"news", "news_wire", "analyst_note", "research_blog", "conference_call", "owner_message", "vendor_feed"})
    need: int = 2                                                                            # independent reports before one may be leaned on
    live: frozenset = frozenset({"price", "position", "cash", "owner_signed"})                # never believed without checking again now


@dataclass
class Proof:
    claim: int
    level: int
    weak: list[dict] = field(default_factory=list)        # where the chain breaks: each with the path down to it
    soft: list[int] = field(default_factory=list)         # the reports, readings and views it rests on, to be shown, not hidden
    sources: list[str] = field(default_factory=list)      # every log item checked on the way
    checked: int = 0

    @property
    def holds(self) -> bool:
        return self.level > NO


class Proofs:
    """`live` maps an item's kind to a check that runs each time a claim is used: check(item, value, now) -> Live. `root` says where an item really comes from.
    Decision models, each a function that says yes or no: `judge(passage, claim)` does the passage establish the claim; `is_view(text)` is this an opinion or a
    decision, and not a fact about the world; `conflict(passage, claim)` does a newer passage change the claim. Without them the strict code rules apply.
    In our test word rules alone let 45 of 60 false paraphrases through; a small general model let 0 of 59."""

    def __init__(self, mem: Memory, live: dict[str, Callable[[dict, Any, str], Live]] | None = None, trust: Trust = Trust(),
                 root: Callable[[dict], str] | None = None, judge: Callable[[str, str], bool] | None = None, is_view: Callable[[str], bool] | None = None,
                 conflict: Callable[[str, str], bool] | None = None, must_be_live: Iterable[str] = ()):
        self.lock = mem.lock
        self.mem, self.live, self.trust, self.must = mem, live or {}, trust, set(trust.live) | set(must_be_live)
        self.root = root or (lambda d: "copied" if d["kind"] in trust.reports and COPIED.search(own_words(d)) else squash(d["origin"]))
        self.judge, self.is_view, self.conflict, self._asked = judge, is_view, conflict, {}
        for stmt in DDL.split(";"):
            if stmt.strip():
                mem.db.execute(stmt)

    # ---- saying things ----------------------------------------------------------------------------------------------------
    @locked
    def claim(self, at: str, by: str, text: str, value: Any = None, type: str = "text") -> int:
        """Write down a claim. It starts as a guess: nothing supports it yet."""
        return self.mem.db.execute("INSERT INTO claims(at, by, text, type, value) VALUES(?,?,?,?,?)", (at, by, text, type, json.dumps(value))).lastrowid

    @locked
    def get(self, cid: int) -> dict:
        r = self.mem.db.execute("SELECT id, at, by, text, type, value FROM claims WHERE id=?", (cid,)).fetchone()
        if not r:
            raise Rejected(f"there is no claim {cid}")
        return dict(zip(("id", "at", "by", "text", "type", "value"), r)) | {"value": json.loads(r[5])}

    def from_source(self, cid: int, at: str, quotes: dict[str, str], need: int = 1) -> int:
        """Support a claim with quotes from log items: {item id: exact words}. `need` can only raise the number of sources the owner wants."""
        c = self.get(cid)
        if not quotes:
            raise Rejected("a source support needs at least one quote")
        exact = True
        for sid, quote in quotes.items():
            d = self.mem.get(sid)
            if not d:
                raise Rejected(f"no item {sid!r} in the log")
            if d["kind"] not in self.trust.facts | self.trust.reports:
                raise Rejected(f"a {d['kind']} can't prove anything: go to where it comes from")
            text = own_words(d)
            if not quote.strip() or squash(quote) not in squash(text):
                raise Rejected(f"{quote!r} is not in {sid}" + (", except where it quotes someone else" if squash(quote) in squash(d["body"]) else ""))
            if c["value"] is not None:
                check_value(c["type"], c["value"], quote, int(d["seen_at"][:4]))
            same, wrong = reading(c["text"], quote, text, c["value"])
            if not same:
                exact = False
                if not self.judge or not self.judge(around(text, quote), c["text"] if c["value"] is None else f"{c['text']}: {c['value']}"):
                    raise Rejected(f"{sid} doesn't say that: {wrong}")
        return self._support(cid, at, "source", {"quotes": quotes, "need": need, "exact": exact})

    def from_calc(self, cid: int, at: str, expr: str, inputs: dict[str, int]) -> int:
        """Support a number with arithmetic on other claims: from_calc(c, at, "a * b", {"a": 3, "b": 7})."""
        mine, got = self._number(cid), work_out(expr, {k: self._number(i) for k, i in inputs.items()})
        if not same_number(mine, got):
            raise Rejected(f"{expr} is {got:g}, not {mine:g}")
        scope = lambda t: {re.sub(r"\W", "", x.lower()) for x in SCOPE.findall(t)}             # noqa: E731
        ours, theirs = scope(self.get(cid)["text"]), set().union(*(scope(self.get(i)["text"]) for i in inputs.values()))
        if ours != theirs:
            raise Rejected(f"the sum is about {', '.join(sorted(theirs)) or 'no period'}, and the claim is about {', '.join(sorted(ours)) or 'no period'}")
        return self._support(cid, at, "calc", {"expr": expr, "on": list(inputs.values())})

    def from_judgement(self, cid: int, at: str, why: str, on: Iterable[int]) -> int:
        """Support a VIEW with the claims it rests on. A view can't create a fact, and a view resting on nothing is a guess."""
        on, c = list(dict.fromkeys(on)), self.get(cid)
        for i in on:
            self.get(i)
        if on and not (self.is_view and self.is_view(c["text"])):
            raise Rejected("that is a fact about the world, so it needs a source" if self.is_view else "there is no model here to tell a view from a fact")
        return self._support(cid, at, "judgement" if on else "guess", {"why": why, "on": on})

    def _number(self, cid: int) -> float:
        v = self.get(cid)["value"]
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise Rejected(f"claim {cid} is not a number")
        return float(v)

    @locked
    def _support(self, cid: int, at: str, kind: str, spec: dict) -> int:
        return self.mem.db.execute("INSERT INTO supports(claim, at, kind, spec) VALUES(?,?,?,?)", (cid, at, kind, json.dumps(spec))).lastrowid

    def withdraw(self, source: str, at: str, why: str, by: str) -> list[int]:
        """A source was corrected or turned out false. Returns every claim that no longer holds because of it, however far up the chain."""
        below = self._below([i for (i,) in self.mem.db.execute("SELECT id FROM claims").fetchall()])
        before = self._levels(below, "9999", now_checks=False)[0]
        with self.lock:
            self.mem.db.execute("INSERT INTO withdrawn VALUES(?,?,?,?)", (source, at, why, by))
        after = self._levels(below, "9999", now_checks=False)[0]
        return sorted(c for c in before if after[c] < before[c])

    # ---- checking ---------------------------------------------------------------------------------------------------------
    def check(self, cid: int, now: str) -> Proof:
        """May something rest on this claim now? Walks the whole chain and checks every source again."""
        self.get(cid)
        below = self._below([cid])
        level, why, seen, n = self._levels(below, now)
        p = Proof(cid, level[cid], checked=n, sources=sorted(seen))
        if p.level == NO:
            self._blame(cid, below, level, why, p.weak)
        else:
            p.soft = self._soft(cid, below, why)
        return p

    def explain(self, p: Proof) -> str:
        """The result in plain words, written for the agent that has to fix it."""
        head = f'"{self.get(p.claim)["text"]}" {WORDS[p.level]}.'
        if p.level == NO:
            return head + "".join("\n- " + " rests on ".join(f'"{self.get(i)["text"]}"' for i in w["path"]) + f": {w['why']}" for w in p.weak[:5]) + \
                "\nProve what is missing, drop it, or ask the owner."
        return head + (" It depends on reports, readings or views: " + "; ".join(f'"{self.get(i)["text"]}"' for i in p.soft) + "." if p.soft else "")

    @locked
    def _below(self, start: list[int]) -> dict[int, list]:
        """Every claim reachable from these, with its supports."""
        out, todo = {}, list(start)
        while todo:
            c = todo.pop()
            if c in out:
                continue
            out[c] = [(sid, kind, json.loads(spec)) for sid, kind, spec in
                      self.mem.db.execute("SELECT id, kind, spec FROM supports WHERE claim=? ORDER BY id", (c,)).fetchall()]
            todo += [i for _, _, s in out[c] for i in s.get("on", [])]
        return out

    def _levels(self, below: dict[int, list], now: str, now_checks: bool = True):
        """The level of every claim: all start at 'doesn't hold' and only rise when something under them does, so circles never hold."""
        with self.lock:                                                          # live checks run outside the lock: a slow feed must not stop everyone
            gone = {s: w for s, a, w in self.mem.db.execute("SELECT source, at, why FROM withdrawn").fetchall() if utc(a) <= utc(now)}
            vals = {c: (x, json.loads(v)) for c, x, v in self.mem.db.execute("SELECT id, text, value FROM claims").fetchall() if c in below}
        fixed: dict[int, tuple[int, str]] = {}                                   # source and guess supports don't depend on other claims
        cache: dict[tuple, Live] = {}
        seen: set[str] = set()
        for c, sups in below.items():
            for sid, kind, spec in sups:
                if kind == "source":
                    fixed[sid] = self._source(spec, *vals[c], now, gone, cache, seen, now_checks)
                elif kind == "guess":
                    fixed[sid] = (NO, "it is a guess")
        level, best = dict.fromkeys(below, NO), {}
        up: dict[int, set[int]] = {c: set() for c in below}
        for c, sups in below.items():
            for _, _, s in sups:
                for i in s.get("on", []):
                    up[i].add(c)
        todo = list(below)
        while todo:
            c = todo.pop()
            for sid, kind, spec in below[c]:
                lv = fixed[sid][0] if sid in fixed else min([JUDGED if kind == "judgement" else PROVEN] + [level[i] for i in spec["on"]])
                if lv > level[c]:
                    level[c], best[c] = lv, sid
                    todo += up[c]
        return level, (fixed, best), seen, len(cache)

    def _source(self, spec, text, value, now, gone, cache, seen, now_checks) -> tuple[int, str]:
        facts, reports, bad = set(), set(), []
        for s in spec["quotes"]:
            seen.add(s)
            d, k = self.mem.get(s), (s, json.dumps(value))
            if k not in cache:
                cache[k] = self._look(d, value, now, gone, now_checks)
            if not cache[k].ok:
                bad.append(f"{s}: {cache[k].why}")
            elif d["kind"] in self.trust.facts:
                facts.add(self.root(d))
            else:
                reports.add(self.root(d))
        if not (len(facts) >= spec["need"] or (not facts and len(reports) >= max(spec["need"], self.trust.need))):
            return NO, "; ".join(bad) or f"only {len(facts) or len(reports)} of {max(spec['need'], 1 if facts else self.trust.need)} independent sources"
        against = self._against(spec, text, value, now, gone) if now_checks else None
        if against:
            return NO, f"{against} says something else"
        return (PROVEN if facts and spec["exact"] else JUDGED), ""

    def _against(self, spec, text, value, now, gone) -> str | None:
        """Anything official and current that disagrees. Looked up by us, so the agent can't leave out bad news."""
        mine = [self.mem.get(s) for s in spec["quotes"]]
        first = min(utc(d["seen_at"]) for d in mine if d)
        origins = {d["origin"] for d in mine if d}
        for d in self.mem.search(text, 12):
            when = utc(d["seen_at"])
            if d["id"] in spec["quotes"] or d["id"] in gone or d["kind"] not in self.trust.facts or not first <= when <= utc(now):
                continue
            k = (d["id"], text, json.dumps(value))
            if k not in self._asked:
                said = own_words(d)
                self._asked[k] = self.conflict(around(said, "", 3000), text if value is None else f"{text}: {value}") if self.conflict else disagrees(text, value, said)
            if self._asked[k] and (when > first or d["origin"] not in origins):
                return d["id"]
        return None

    def _look(self, d: dict | None, value: Any, now: str, gone: dict[str, str], now_checks: bool) -> Live:
        if d is None:
            return Live(False, "it is not in the log")
        if utc(d["seen_at"]) > utc(now):
            return Live(False, "it had not arrived yet")
        if d["id"] in gone:
            return Live(False, f"withdrawn: {gone[d['id']]}")
        if not now_checks:
            return Live(True)
        check = self.live.get(d["kind"])
        if check:
            try:
                return check(d, value, now)
            except Exception as e:      # noqa: BLE001  a check that fails to run proves nothing
                return Live(False, f"could not be checked just now ({type(e).__name__})")
        return Live(False, f"a {d['kind']} must be checked live, and nothing can") if d["kind"] in self.must else Live(True)

    def _blame(self, c, below, level, why, out) -> None:
        """Follow the claims that don't hold down to where the truth is missing."""
        stack, done = [(c, [c])], set()
        while stack and len(out) < 20:
            c, path = stack.pop()
            if c in done:
                continue
            done.add(c)
            if not below[c]:
                out.append({"claim": c, "path": path, "why": "nothing supports it"})
            deeper = False
            for sid, _, spec in below[c]:
                if sid in why[0]:
                    out.append({"claim": c, "path": path, "why": why[0][sid][1]})
                    deeper = True
                else:
                    new = [i for i in spec["on"] if level[i] == NO and i not in done]
                    stack += [(i, path + [i]) for i in new]
                    deeper = deeper or bool(new)
            if below[c] and not deeper:
                out.append({"claim": c, "path": path, "why": "it only rests on claims that rest on it"})

    def _soft(self, c, below, why) -> list[int]:
        """Every step that code alone doesn't stand behind."""
        out, todo, done = [], [c], set()
        while todo:
            c = todo.pop()
            if c in done:
                continue
            done.add(c)
            sid, kind, spec = next(s for s in below[c] if s[0] == why[1][c])
            if kind == "judgement" or (kind == "source" and why[0][sid][0] < PROVEN):
                out.append(c)
            todo += spec.get("on", [])
        return sorted(out)
