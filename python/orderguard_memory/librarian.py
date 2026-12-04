"""The librarian: a model that files items, designs tables and answers questions. `store.py` accepts or refuses everything it proposes.

Every function takes `ask`, any function from a prompt to a reply, so any model can do the job.
"""
from __future__ import annotations

import json
import re
from typing import Callable, Iterable

from .store import Memory, Rejected, SchemaError

Ask = Callable[[str], str]
CAP = 9000

DESIGN = """You keep the memory of an AI agent that trades for someone for months. Everything it receives is stored word for word. You design
database tables on top, so questions can be answered exactly: what is true now, what was known on a past day, totals, counts, rankings, changes.

Rules
- Few, general tables that will fit later items too. Put the kind of thing in a column, not in the table's name. A figure that comes in many kinds
  (revenue, yield, margin...) belongs in one table with columns for who, what and which period, plus the value.
- The key names ONE thing that stays the same thing when its details change: a reference number, or who + what + period. Not the date it was reported.
- Column types. text: copied word for word from the source, like a name or a reference. number: whole units, so 1.5 million is 1500000; percentages
  as printed. date. flag: true or false. label: a short category in your own words, always worded the same way; give "choices" when the list is short.
- Ignore boilerplate and anything nobody would ask about.

Reply with JSON lines only. A new table:
{"op": "add_table", "table": "...", "about": "what one row is, and what it is not", "key": ["..."], "columns": [{"name": "...", "type": "text|number|date|flag|label", "about": "...", "choices": ["only for a label with a short list"]}]}
A new column in an existing table:
{"op": "add_column", "table": "...", "column": {"name": "...", "type": "...", "about": "..."}}"""

FILE = """You file items into the memory of an AI agent that trades for someone. For each item, write one row for every fact that fits a table.

Rules
- Use only what the item itself says. Never work anything out. Code checks every value against its quote and refuses what isn't there.
- `quote` is copied exactly from the item's title or text, short, and must contain the value. Text values must be copied from the quote too.
  Only a label or a flag is your own reading; its quote is the words that show it. Use a label already in use when one fits.
- Names and codes: always use the code (like a ticker or reference number) when the item gives one.
- Numbers in whole units: "USD 1.5 million" is 1500000. Percentages as printed: "8%" is 8. Dates as YYYY-MM-DD.
- Every key column is required. Leave out other columns the item doesn't give.
- Someone's guess, plan or forecast is not a fact, unless the table is for those.
- If the item holds something worth asking about that none of the tables could ever hold, write {"source": "<id>", "missing": "<what, in a few words>"}.
- If it holds nothing worth filing, write nothing for it.

Reply with JSON lines only:
{"source": "<item id>", "table": "...", "values": {"<column>": ["<value>", "<quote>"], ...}}"""

ANSWER = """You answer a question for an AI agent that trades for someone, using its memory. The answer must be what was known at the time given.

Each turn, reply with ONE JSON object and nothing else:
%s{"search": "words"}                      the 8 best matching items, first part of each
{"open": "<item id>"}                    one item in full
{"answer": <number, text or YYYY-MM-DD, or null if the memory doesn't say>, "sources": ["<item ids or row ids>"]}

Numbers in whole units (1.5 million is 1500000), percentages as printed. You have %d turns. Give the answer by the last one."""

SQL = """{"sql": "SELECT ..."}                    one read-only SQLite query over the tables below. Each table shows what stood at that time;
                                         <table>_history also has replaced rows, with known_from and known_until.
                                         Rows were filed by a model and some items may have been missed: check with search if a result looks thin.
"""


def lines(reply: str) -> list[dict]:
    out = []
    for ln in reply.splitlines():
        ln = ln.strip().strip("`").rstrip(",")
        if ln.startswith("{"):
            try:
                d = json.loads(ln)
                out.append(d) if isinstance(d, dict) else None
            except json.JSONDecodeError:
                pass
    if not out:
        dec, i = json.JSONDecoder(), reply.find("{")        # an object spread over several lines
        while i >= 0:
            try:
                d, n = dec.raw_decode(reply[i:])
                out.append(d) if isinstance(d, dict) else None
                i = reply.find("{", i + n)
            except json.JSONDecodeError:
                i = reply.find("{", i + 1)
    return out


def show(doc: dict, cap: int = CAP) -> str:
    return f"[{doc['id']} | {doc['seen_at'][:16]} | {doc['kind']} | {doc['origin']}]\n{doc['title']}\n{doc['body'][:cap]}"


def tables(mem: Memory) -> str:
    """The tables as a model sees them, with the labels in use so it words them the same way."""
    out = []
    for name, t in mem.schema().items():
        cols = []
        for c, v in t["columns"].items():
            used = v["choices"] or [x for (x,) in mem.db.execute(f'SELECT "{c}" FROM "{name}" WHERE "{c}" IS NOT NULL GROUP BY 1 ORDER BY count(*) DESC LIMIT 40')] \
                if v["type"] == "label" else []
            cols.append(f"{c} ({v['type']}{': ' + v['about'] if v['about'] else ''}{'. One of: ' if v['choices'] else '. In use: ' if used else ''}{', '.join(used)})")
        cols = "; ".join(cols)
        out.append(f"{name}: {t['about']}. Key: {', '.join(t['key'])}. Columns: {cols}. Also: row_id, source, known_from, known_until, reopened.")
    return "\n".join(out) or "(none yet)"


def design(ask: Ask, mem: Memory, docs: Iterable[dict], need: Iterable[str] = ()) -> list[dict]:
    """Propose tables or columns. Nothing is applied here."""
    need = list(need)
    p = f"{DESIGN}\n\n## Tables now\n{tables(mem)}\n\n" + ("## What the tables can't hold or answer yet\n" + "\n".join(f"- {n}" for n in need) + "\n\n" if need else "")
    return [d for d in lines(ask(p + "## Items\n" + "\n\n".join(show(d, 2500) for d in docs))) if d.get("op")]


def valid(mem: Memory, ops: list[dict]) -> list[dict]:
    """The proposed changes that are allowed, one by one, so a single bad one doesn't sink the rest."""
    t, ok = mem.copy(), []
    for op in ops:
        try:
            t.apply([op])
            ok.append(op)
        except (SchemaError, KeyError, TypeError, AttributeError):
            pass
    return ok


def read(ask: Ask, mem: Memory, docs: list[dict], complaints: str = "") -> list[dict]:
    """What the model would file from these items. Safe to run in parallel: nothing is written."""
    ids = {d["id"] for d in docs}
    p = f"{FILE}\n\n## Tables\n{tables(mem)}\n\n## Items\n" + "\n\n".join(show(d) for d in docs) + complaints
    return [r for r in lines(ask(p)) if r.get("source") in ids]


def value(typ: str, v):
    """The model writes everything as text or a number; make it the column's type. The store still checks it."""
    if typ == "number" and isinstance(v, str):
        try:
            return float(v.replace(",", ""))
        except ValueError:
            return v
    if typ == "flag" and isinstance(v, str):
        return {"true": True, "false": False, "yes": True, "no": False}.get(v.lower(), v)
    return str(v) if typ in ("text", "date") and v is not None else v


def write(mem: Memory, proposed: list[dict]) -> list[tuple[dict, str]]:
    """File what the model proposed. A bad value in an optional column is left out; a bad key refuses the row. Returns what was refused, with the reason."""
    bad = []
    for r in proposed:
        if r.get("missing"):
            mem.leave_unfiled(r["source"], str(r["missing"]))
            continue
        try:
            t = mem.schema()[r["table"]]
            vals = {c: {"value": value(t["columns"].get(c, {}).get("type", "text"), v[0]), "quote": str(v[1])} for c, v in r["values"].items() if v and v[0] is not None}
            while True:
                try:
                    mem.file(r["source"], r["table"], vals)
                    break
                except Rejected as e:
                    if e.col in t["key"] or e.col not in vals:
                        raise
                    bad.append((r | {"values": {e.col: r["values"][e.col]}}, f"left out: {e}"))
                    del vals[e.col]
        except Rejected as e:
            bad.append((r, str(e)))
        except (KeyError, IndexError, TypeError, AttributeError) as e:
            bad.append((r, f"not in the right form: {e!r}"))
    return bad


def answer(ask: Ask, mem: Memory, question: str, as_of: str, turns: int = 6, use_tables: bool = True) -> dict:
    """Answer from the tables, from search, or say it isn't known. Returns the answer, its sources and the steps taken."""
    log, steps = "", []
    head = ANSWER % (SQL if use_tables else "", turns) + (f"\n\n## Tables\n{tables(mem)}" if use_tables else "") + f"\n\n## Time\n{as_of}\n\n## Question\n{question}"
    for n in range(turns + 1):
        got = lines(ask(f"{head}\n\n## So far\n{log or '(nothing)'}\n\nTurn {min(n + 1, turns)} of {turns}." + (" Answer now." if n >= turns - 1 else "")))
        a = got[0] if got else {}
        steps.append(a)
        if "answer" in a:
            return {"answer": a["answer"], "sources": a.get("sources", []), "steps": steps}
        if a.get("sql") and use_tables:
            r = mem.query(str(a["sql"]), as_of)
            res = json.dumps(r, ensure_ascii=False)[:6000]
        elif a.get("search"):
            res = "\n\n".join(show(d, 900) for d in mem.search(str(a["search"]), 8, as_of)) or "nothing found"
        elif a.get("open"):
            d = mem.get(str(a["open"]))
            res = show(d) if d and d["seen_at"] <= as_of else "no such item"
        else:
            res = "reply with one JSON object in one of the forms above"
        log += f"\n> {json.dumps(a, ensure_ascii=False)[:800]}\n{res}\n"
    return {"answer": None, "sources": [], "steps": steps}
