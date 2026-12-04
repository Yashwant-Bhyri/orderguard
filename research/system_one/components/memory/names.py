"""Does filing keep calling the same thing by the same name? The first version finds conflicts by matching keys, so a second name hides a conflict.

    python components/memory/names.py count
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from live import DB, OUT, Memory  # noqa: E402


def count() -> None:
    m = Memory(str(DB))
    q = lambda s, *a: m.db.execute(s, a).fetchall()                                                   # noqa: E731
    bal = "measure='closing available balance' AND known_until IS NULL AND (who LIKE '%demand reserve%' OR who LIKE '%demand-reserve%' OR who LIKE '%kethorvale%')"
    res = {"names of the one bank account": q(f"SELECT who, count(*), min(known_from) FROM figures WHERE {bal} GROUP BY 1 ORDER BY 3"),
           "current closing balances": q(f"SELECT count(*), count(DISTINCT period_end) FROM figures WHERE {bal}")[0],
           "days with two or more current rows": q(f"SELECT count(*) FROM (SELECT 1 FROM figures WHERE {bal} GROUP BY period_end HAVING count(*)>1)")[0][0],
           "days whose current rows DISAGREE": q(f"SELECT period_end, group_concat(who||'='||value, ' | ') FROM figures WHERE {bal} GROUP BY period_end HAVING count(DISTINCT value)>1"),
           "names given to rules about the cash floor": q("SELECT applies_to, topic, kind, value, status, min(known_from), count(*) FROM rules WHERE (topic LIKE '%floor%' OR rule LIKE '%floor%') AND known_until IS NULL GROUP BY 1,2 ORDER BY 6")}
    growth = []
    docs = [(i, t) for i, t in q("SELECT id, seen_at FROM log ORDER BY n")]
    for frac in (.125, .25, .5, 1):
        t = docs[int(len(docs) * frac) - 1][1]
        growth.append({"documents": int(len(docs) * frac), "different names in 'who'": q("SELECT count(DISTINCT who) FROM figures WHERE known_from<=?", t)[0][0],
                       "different measures": q("SELECT count(DISTINCT measure) FROM figures WHERE known_from<=?", t)[0][0],
                       "different rule subjects (applies_to + topic)": q("SELECT count(*) FROM (SELECT DISTINCT applies_to, topic FROM rules WHERE known_from<=?)", t)[0][0]})
    res["growth"] = growth
    (OUT / "names.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"count": count}[sys.argv[1]]()
