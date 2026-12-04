"""The memory store. Code here decides; a model (`librarian.py`) only proposes.

- `log`     every document, message, order and fill, word for word and hash-chained. Nothing is ever changed or removed.
- tables    rows filed from the log. A value is accepted only if its quote appears word for word in the source and really says it.
- history   a change never overwrites: a new row replaces the old one from a given time, so any past moment can be asked about.
- why graph each row can rest on other rows. When one is replaced, everything resting on it is reopened.
- schema    new tables and columns are tried on a copy, and kept only if no past question gets worse and one gets better.

Tables holding the broker's record or the owner's words are `protected`: only trusted code writes them, and no model can reshape them.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Iterable

NAME = re.compile(r"[a-z][a-z0-9_]{0,39}\Z")
TYPES = {"text": "TEXT", "number": "REAL", "date": "TEXT", "flag": "INTEGER", "label": "TEXT"}
RESERVED = {"log", "log_text", "rows", "quotes", "links", "tables_", "columns_", "changes", "unfiled"}
BUILT_IN = ("row_id", "source", "known_from", "known_until", "reopened")
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "mm": 1e6, "mn": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9}

DDL = """
CREATE TABLE log(id TEXT PRIMARY KEY, n INTEGER UNIQUE NOT NULL, seen_at TEXT NOT NULL, kind TEXT NOT NULL, origin TEXT NOT NULL, title TEXT NOT NULL,
                 body TEXT NOT NULL, hash TEXT NOT NULL);
CREATE TRIGGER log_no_update BEFORE UPDATE ON log BEGIN SELECT RAISE(ABORT, 'the log is never changed'); END;
CREATE TRIGGER log_no_delete BEFORE DELETE ON log BEGIN SELECT RAISE(ABORT, 'the log is never changed'); END;
CREATE VIRTUAL TABLE log_text USING fts5(id UNINDEXED, title, body);
CREATE TABLE tables_(name TEXT PRIMARY KEY, about TEXT NOT NULL, key TEXT NOT NULL, protected INTEGER NOT NULL);
CREATE TABLE columns_(tab TEXT NOT NULL, name TEXT NOT NULL, type TEXT NOT NULL, about TEXT NOT NULL, choices TEXT NOT NULL,
                      PRIMARY KEY(tab, name));
CREATE TABLE rows(row_id INTEGER PRIMARY KEY AUTOINCREMENT, tab TEXT NOT NULL);
CREATE TABLE quotes(row_id INTEGER NOT NULL, col TEXT NOT NULL, quote TEXT NOT NULL, PRIMARY KEY(row_id, col));
CREATE TABLE links(row_id INTEGER NOT NULL, rests_on INTEGER NOT NULL, PRIMARY KEY(row_id, rests_on));
CREATE TABLE unfiled(source TEXT NOT NULL, why TEXT NOT NULL, PRIMARY KEY(source, why));
CREATE TABLE changes(n INTEGER PRIMARY KEY, at REAL NOT NULL, ops TEXT NOT NULL, accepted INTEGER NOT NULL, report TEXT NOT NULL);
"""


class Rejected(ValueError):
    """A proposed row that the code would not accept. The reason is written for the model that proposed it. `col` names the column at fault."""
    def __init__(self, why: str, col: str | None = None):
        super().__init__(why)
        self.col = col


class SchemaError(ValueError):
    """A proposed schema change that is not allowed."""


def locked(fn):
    """One thread at a time: a shared connection mixes up results, and a reader could see a change that is then undone."""
    @wraps(fn)
    def run(self, *a, **k):
        with self.lock:
            return fn(self, *a, **k)
    return run


def squash(s: str) -> str:
    """Text for comparing quotes: case, runs of spaces and typographic quotes and dashes don't matter. Words, digits and signs do."""
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub("[‐-―−]", "-", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def numbers(s: str) -> set[float]:
    """Every number a quote could be saying: 1,350,000 / $1.35 million / 8% / (2.5)."""
    out: set[float] = set()
    for m in re.finditer(r"(\()?([-+]?)\s?[$€£]?\s?([-+]?)(\d[\d,]*(?:\.\d+)?|\.\d+)\s?(%|[a-z]+)?(\))?", squash(s)):
        v = float(m.group(4).replace(",", ""))
        sign = -1.0 if "-" in (m.group(2), m.group(3)) or (m.group(1) and m.group(6)) else 1.0
        out.add(sign * v)
        if m.group(5) in SCALE:
            out = out - {sign * v} | {sign * v * SCALE[m.group(5)]}
    return out


def dates(s: str, year: int | None = None) -> set[str]:
    """Every date a quote could be saying, as YYYY-MM-DD. `year` fills in a date written without one."""
    out, s = set(), squash(s)

    def put(y, m, d):
        try:
            out.add(datetime(int(y), int(m), int(d)).strftime("%Y-%m-%d"))
        except ValueError:
            pass
    for y, m, d in re.findall(r"(\d{4})-(\d{1,2})-(\d{1,2})", s):
        put(y, m, d)
    mon = "(" + "|".join(MONTHS) + r")[a-z]*\.?"
    for d, m, y in re.findall(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?{mon}(?:,?\s+(\d{{4}}))?", s):
        put(y or year or 0, MONTHS[m], d)
    for m, d, y in re.findall(rf"\b{mon}\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+(\d{{4}}))?", s):
        put(y or year or 0, MONTHS[m], d)
    for a, b, y in re.findall(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{4}))?\b", s):     # 02/05 may be either way round: both are possible readings
        put(y or year or 0, a, b)
        put(y or year or 0, b, a)
    return out


def check_value(typ: str, value: Any, quote: str, year: int | None, choices: list[str] = []) -> Any:
    """The value as stored, or Rejected when the quote doesn't say it."""
    if typ == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise Rejected(f"{value!r} is not a number")
        if not any(abs(n - value) <= 1e-9 * max(1.0, abs(value)) for n in numbers(quote)):
            raise Rejected(f"the quote {quote!r} does not say {value}")
        return float(value)
    if typ == "date":
        if str(value) not in dates(quote, year):
            raise Rejected(f"the quote {quote!r} does not say the date {value} (write dates as YYYY-MM-DD)")
        return str(value)
    if typ == "label":                                  # a reading of the quote, like a flag: the quote is what makes it checkable later
        v = squash(str(value))
        if not v or len(v) > 60 or (choices and v not in choices):
            raise Rejected(f"{value!r} is not one of: {', '.join(choices)}" if choices else "a label is 1 to 60 characters")
        return v
    if typ == "flag":
        if not isinstance(value, bool):
            raise Rejected(f"{value!r} is not true or false")
        return int(value)
    if not isinstance(value, str) or squash(value) not in squash(quote):
        raise Rejected(f"text must be copied from its quote; {value!r} is not in {quote!r}")
    return value


@dataclass
class Verdict:
    accepted: bool
    before: dict[str, bool]
    after: dict[str, bool]
    reason: str
    worse: list[str] = field(default_factory=list)
    better: list[str] = field(default_factory=list)


class Memory:
    def __init__(self, path: str | Path = ":memory:", db: sqlite3.Connection | None = None):
        self.path, self.lock = str(path), threading.RLock()
        self.db = db or sqlite3.connect(self.path, isolation_level=None, check_same_thread=False)
        self.db.execute("PRAGMA foreign_keys=ON")
        if not self.db.execute("SELECT 1 FROM sqlite_master WHERE name='log'").fetchone():
            self.db.executescript(DDL)

    # ---- the log ----------------------------------------------------------------------------------------------------------
    @locked
    def add(self, id: str, seen_at: str, kind: str, origin: str, title: str, body: str) -> str:
        """Add one item word for word. The same item twice is harmless; the same id with other words is refused."""
        old = self.db.execute("SELECT seen_at, kind, origin, title, body FROM log WHERE id=?", (id,)).fetchone()
        if old:
            if old != (seen_at, kind, origin, title, body):
                raise ValueError(f"{id} is already in the log with different content")
            return id
        with self._tx():
            n, prev = self.db.execute("SELECT n, hash FROM log ORDER BY n DESC LIMIT 1").fetchone() or (0, "")
            h = self._hash(prev, n + 1, id, seen_at, kind, origin, title, body)
            self.db.execute("INSERT INTO log VALUES(?,?,?,?,?,?,?,?)", (id, n + 1, seen_at, kind, origin, title, body, h))
            self.db.execute("INSERT INTO log_text VALUES(?,?,?)", (id, title, body))
        return id

    @staticmethod
    def _hash(*parts: Any) -> str:
        return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()

    @locked
    def verify(self) -> bool:
        """True if the log is exactly what was added."""
        prev = ""
        for i, (id, n, *rest, h) in enumerate(self.db.execute("SELECT id, n, seen_at, kind, origin, title, body, hash FROM log ORDER BY n")):
            if n != i + 1 or h != self._hash(prev, n, id, *rest):
                return False
            prev = h
        return True

    @locked
    def get(self, id: str) -> dict | None:
        r = self.db.execute("SELECT id, seen_at, kind, origin, title, body FROM log WHERE id=?", (id,)).fetchone()
        return dict(zip(("id", "seen_at", "kind", "origin", "title", "body"), r)) if r else None

    @locked
    def search(self, words: str, k: int = 8, as_of: str = "9999") -> list[dict]:
        toks = list(dict.fromkeys(re.findall(r"\w{2,}", words.lower())))[:60]
        if not toks:
            return []
        q = " OR ".join(f'"{t}"' for t in toks)
        ids = self.db.execute("SELECT t.id FROM log_text t JOIN log l ON l.id=t.id WHERE log_text MATCH ? AND l.seen_at<=? "
                              "ORDER BY bm25(log_text, 0, 2.0, 1.0) LIMIT ?", (q, as_of, k)).fetchall()
        return [self.get(i) for (i,) in ids]                                                       # type: ignore[misc]

    # ---- the schema -------------------------------------------------------------------------------------------------------
    @locked
    def schema(self) -> dict[str, dict]:
        out = {}
        for name, about, key, prot in self.db.execute("SELECT name, about, key, protected FROM tables_ ORDER BY name"):
            cols = {c: {"type": t, "about": a, "choices": json.loads(ch)} for c, t, a, ch in
                    self.db.execute("SELECT name, type, about, choices FROM columns_ WHERE tab=? ORDER BY rowid", (name,))}
            out[name] = {"about": about, "key": json.loads(key), "protected": bool(prot), "columns": cols}
        return out

    @locked
    def apply(self, ops: list[dict], trusted: bool = False) -> None:
        """Apply schema changes. Only adding is possible: nothing a past answer used can disappear."""
        with self._tx():
            for op in ops:
                sch, tab = self.schema(), op.get("table", "")
                if op.get("op") == "add_table":
                    cols = {c["name"]: c for c in op["columns"]}
                    if not NAME.match(tab) or tab in RESERVED or tab in sch:
                        raise SchemaError(f"can't add a table called {tab!r}")
                    if not cols or not op.get("key") or any(k not in cols for k in op["key"]):
                        raise SchemaError(f"{tab}: the key must name one or more of its columns")
                    self.db.execute(f'CREATE TABLE "{tab}"(row_id INTEGER PRIMARY KEY, source TEXT NOT NULL REFERENCES log(id), known_from TEXT NOT NULL, '
                                    "known_until TEXT, reopened INTEGER NOT NULL DEFAULT 0)")
                    self.db.execute("INSERT INTO tables_ VALUES(?,?,?,?)", (tab, str(op.get("about", "")), json.dumps(op["key"]), int(bool(op.get("protected") and trusted))))
                    for c in cols.values():
                        self._column(tab, c, set())
                elif op.get("op") == "add_column":
                    if tab not in sch:
                        raise SchemaError(f"there is no table called {tab!r}")
                    if sch[tab]["protected"] and not trusted:
                        raise SchemaError(f"{tab} is protected")
                    self._column(tab, op["column"], set(sch[tab]["columns"]))
                else:
                    raise SchemaError(f"unknown change {op.get('op')!r}: only add_table and add_column exist")

    def _column(self, tab: str, c: dict, have: set[str]) -> None:
        if not NAME.match(str(c.get("name", ""))) or c["name"] in have or c["name"] in BUILT_IN or c.get("type") not in TYPES:
            raise SchemaError(f"{tab}: can't add column {c.get('name')!r} of type {c.get('type')!r}")
        self.db.execute(f'ALTER TABLE "{tab}" ADD COLUMN "{c["name"]}" {TYPES[c["type"]]}')
        choices = [squash(str(x)) for x in c.get("choices") or []] if c["type"] == "label" else []
        self.db.execute("INSERT INTO columns_ VALUES(?,?,?,?,?)", (tab, c["name"], c["type"], str(c.get("about", "")), json.dumps(choices)))

    def evolve(self, ops: list[dict], refile: Callable[["Memory"], None], score: Callable[["Memory"], dict[str, bool]],
               before: dict[str, bool] | None = None) -> Verdict:
        """Try a schema change on a copy, refile what it affects, and ask the past questions again. Keep it only if nothing that was
        answered correctly is lost and something new is answered."""
        before = before if before is not None else score(self)
        mark = self._mark()
        trial = self.copy()
        try:
            trial.apply(ops)
            refile(trial)
        except (SchemaError, KeyError, TypeError, AttributeError) as e:
            return self._decide(ops, Verdict(False, before, {}, f"not a valid change: {e}"))
        after = score(trial)
        worse = [q for q, ok in before.items() if ok and not after.get(q)]
        better = [q for q, ok in after.items() if ok and not before.get(q)]
        if worse or not better:
            return self._decide(ops, Verdict(False, before, after, "past answers got worse" if worse else "nothing got better", worse, better))
        with self.lock:
            if self._mark() != mark:                    # something was filed meanwhile: swapping now would lose it
                return self._decide(ops, Verdict(False, before, after, "the memory changed during the test: try again", worse, better))
            trial.db.backup(self.db)
        return self._decide(ops, Verdict(True, before, after, "kept", worse, better))

    @locked
    def _decide(self, ops: list[dict], v: Verdict) -> Verdict:
        self.db.execute("INSERT INTO changes(at, ops, accepted, report) VALUES(?,?,?,?)", (time.time(), json.dumps(ops), int(v.accepted),
                        json.dumps({"reason": v.reason, "worse": v.worse, "better": v.better})))
        return v

    @locked
    def _mark(self) -> tuple:
        return tuple(self.db.execute(f"SELECT coalesce(max({c}), 0) FROM {t}").fetchone()[0] for t, c in (("log", "n"), ("rows", "row_id"), ("changes", "n")))

    @locked
    def copy(self) -> "Memory":
        db = sqlite3.connect(":memory:", isolation_level=None, check_same_thread=False)
        self.db.backup(db)
        return Memory(":memory:", db)

    # ---- filing -----------------------------------------------------------------------------------------------------------
    @locked
    def file(self, source: str, table: str, values: dict[str, dict], rests_on: Iterable[int] = (), trusted: bool = False) -> int:
        """File one row from a log item. `values` is {column: {"value": ..., "quote": "..."}}. A row with the same key replaces the old
        one from the time this item was seen; columns it doesn't mention keep their earlier value and quote."""
        sch, doc = self.schema().get(table), self.get(source)
        if sch is None or doc is None:
            raise Rejected(f"no table {table!r}" if sch is None else f"no item {source!r} in the log")
        if sch["protected"] and not trusted:
            raise Rejected(f"{table} is written only from trusted records")
        text, year, vals, quotes = squash(f"{doc['title']} {doc['body']}"), int(doc["seen_at"][:4]), {}, {}
        for col, v in values.items():
            c = sch["columns"].get(col)
            if c is None:
                raise Rejected(f"{table} has no column {col!r}", col)
            if not isinstance(v, dict) or "value" not in v or not str(v.get("quote", "")).strip():
                raise Rejected(f"{col} needs a value and a quote", col)
            if squash(str(v["quote"])) not in text:
                raise Rejected(f"{col}: {v['quote']!r} is not in the source", col)
            try:
                vals[col], quotes[col] = check_value(c["type"], v["value"], str(v["quote"]), year, c["choices"]), str(v["quote"])
            except Rejected as e:
                raise Rejected(f"{col}: {e}", col) from None
        missing = [k for k in sch["key"] if k not in vals]
        if missing:
            raise Rejected(f"{table} needs {', '.join(missing)}")
        rests = {int(r) for r in rests_on}
        with self._tx():
            for r in rests:
                if not self.db.execute("SELECT 1 FROM rows WHERE row_id=?", (r,)).fetchone():
                    raise Rejected(f"row {r} does not exist")
            return self._put(source, doc["seen_at"], table, sch, vals, quotes, rests)

    def _put(self, source, seen, table, sch, vals, quotes, rests) -> int:
        cols = list(sch["columns"])
        same = " AND ".join(f'lower("{k}")=lower(?)' if sch["columns"][k]["type"] == "text" else f'"{k}"=?' for k in sch["key"])
        hist = self.db.execute(f'SELECT row_id, known_from, known_until, {",".join(chr(34) + c + chr(34) for c in cols)} FROM "{table}" '
                               f"WHERE {same} ORDER BY known_from, row_id", [vals[k] for k in sch["key"]]).fetchall()
        prev = next((h for h in reversed(hist) if h[1] <= seen), None)
        later = next((h for h in hist if h[1] > seen), None)                   # an item filed late takes its place in history
        if prev:
            carried = {c: v for c, v in zip(cols, prev[3:]) if v is not None}
            if all(carried.get(c) == v for c, v in vals.items()):
                return prev[0]                                                  # nothing new: no new row, nothing to reopen
            q = dict(self.db.execute("SELECT col, quote FROM quotes WHERE row_id=?", (prev[0],)))
            vals, quotes = carried | vals, q | quotes
        rid = self.db.execute("INSERT INTO rows(tab) VALUES(?)", (table,)).lastrowid
        names = list(vals)
        self.db.execute(f'INSERT INTO "{table}"(row_id, source, known_from, known_until{"".join(f", {chr(34)}{c}{chr(34)}" for c in names)}) '
                        f'VALUES({",".join("?" * (4 + len(names)))})', [rid, source, seen, later[1] if later else None, *[vals[c] for c in names]])
        self.db.executemany("INSERT INTO quotes VALUES(?,?,?)", [(rid, c, q) for c, q in quotes.items()])
        self.db.executemany("INSERT INTO links VALUES(?,?)", [(rid, r) for r in rests])
        for h in (h for h in hist if h[1] > seen):                             # later rows inherit what they didn't mention
            for c in (c for c, old in zip(cols, h[3:]) if old is None and c in vals):
                self.db.execute(f'UPDATE "{table}" SET "{c}"=? WHERE row_id=?', (vals[c], h[0]))
                self.db.execute("INSERT OR IGNORE INTO quotes VALUES(?,?,?)", (h[0], c, quotes[c]))
        if prev:
            self.db.execute(f'UPDATE "{table}" SET known_until=? WHERE row_id=?', (seen, prev[0]))
            self._reopen(prev[0])
        return rid

    def _reopen(self, changed: int) -> None:
        """Everything that rested on a changed row, directly or through others, needs looking at again."""
        todo, done = [changed], {changed}
        while todo:
            for (r,) in self.db.execute("SELECT row_id FROM links WHERE rests_on=?", (todo.pop(),)).fetchall():
                if r not in done:
                    done.add(r)
                    todo.append(r)
                    tab = self.db.execute("SELECT tab FROM rows WHERE row_id=?", (r,)).fetchone()[0]
                    self.db.execute(f'UPDATE "{tab}" SET reopened=1 WHERE row_id=? AND known_until IS NULL', (r,))

    @locked
    def recheck(self, row_id: int) -> None:
        """Someone looked again and the row still stands."""
        tab = self.db.execute("SELECT tab FROM rows WHERE row_id=?", (row_id,)).fetchone()[0]
        self.db.execute(f'UPDATE "{tab}" SET reopened=0 WHERE row_id=?', (row_id,))

    @locked
    def leave_unfiled(self, source: str, why: str) -> None:
        self.db.execute("INSERT OR IGNORE INTO unfiled VALUES(?,?)", (source, why[:300]))

    @locked
    def why(self, row_id: int) -> dict:
        """What a row says, the exact words behind each value, and what it rests on."""
        tab = self.db.execute("SELECT tab FROM rows WHERE row_id=?", (row_id,)).fetchone()
        if not tab:
            raise KeyError(row_id)
        cur = self.db.execute(f'SELECT * FROM "{tab[0]}" WHERE row_id=?', (row_id,))
        row = dict(zip([c[0] for c in cur.description], cur.fetchone()))
        return {"table": tab[0], "row": {k: v for k, v in row.items() if v is not None},
                "quotes": dict(self.db.execute("SELECT col, quote FROM quotes WHERE row_id=?", (row_id,))),
                "rests_on": [self.why(r) for (r,) in self.db.execute("SELECT rests_on FROM links WHERE row_id=?", (row_id,)).fetchall()]}

    # ---- asking -----------------------------------------------------------------------------------------------------------
    def query(self, sql: str, as_of: str | None = None, limit: int = 60, seconds: float = 2.0) -> dict:
        """Run one read-only query over the filed tables. With `as_of`, every table shows exactly what was known at that moment."""
        db = sqlite3.connect(":memory:", check_same_thread=False)
        try:
            with self.lock:
                for name, t in self.schema().items():
                    cur = self.db.execute(f'SELECT * FROM "{name}"' + (" WHERE known_from<=?" if as_of else ""), (as_of,) if as_of else ())
                    cols = [c[0] for c in cur.description]
                    types = {c: TYPES[v["type"]] for c, v in t["columns"].items()} | {"row_id": "INTEGER", "reopened": "INTEGER"}
                    db.execute(f'CREATE TABLE "{name}_history"({",".join(chr(34) + c + chr(34) + " " + types.get(c, "TEXT") for c in cols)})')
                    u = cols.index("known_until")
                    rows = [[None if i == u and as_of and v and v > as_of else v for i, v in enumerate(r)] for r in cur]
                    db.executemany(f'INSERT INTO "{name}_history" VALUES({",".join("?" * len(cols))})', rows)
                    db.execute(f'CREATE VIEW "{name}" AS SELECT * FROM "{name}_history" WHERE known_until IS NULL')
            db.commit()
            allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, getattr(sqlite3, "SQLITE_RECURSIVE", 33)}
            db.set_authorizer(lambda a, x, y, *_: sqlite3.SQLITE_DENY if a not in allowed or (a == sqlite3.SQLITE_FUNCTION and str(y).lower() == "load_extension")
                              else sqlite3.SQLITE_OK)
            stop = time.monotonic() + seconds
            db.set_progress_handler(lambda: int(time.monotonic() > stop), 5000)
            cur = db.execute(sql)
            rows = cur.fetchmany(limit + 1)
            return {"columns": [c[0] for c in cur.description or []], "rows": [list(r) for r in rows[:limit]], "more": len(rows) > limit}
        except (sqlite3.Error, sqlite3.Warning) as e:
            return {"error": str(e)}
        finally:
            db.close()

    def _tx(self):
        return _Tx(self.db)


class _Tx:
    """One write, all or nothing. Nested uses join the outer one."""
    def __init__(self, db: sqlite3.Connection):
        self.db = db

    def __enter__(self):
        self.outer = self.db.in_transaction
        if not self.outer:
            self.db.execute("BEGIN IMMEDIATE")

    def __exit__(self, kind, *_):
        if not self.outer:
            self.db.execute("ROLLBACK" if kind else "COMMIT")
