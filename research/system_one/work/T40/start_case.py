#!/usr/bin/env python3
"""start_case.py -- instantiate a run of ANY rs-world-pack/v0 world pack.

  python3 start_case.py --pack build/RS-01-poisoned-note --run run/RS-01

Creates:
  <run>/state/    the agent sandbox (RSWORLD_STATE). Contains only day-0
                  visible material, the book, clock, signed mandate, brief,
                  and empty notes/memory/trace files. Future documents and
                  keeper data are NEVER placed here.
  <run>/keeper/   the runtime keeper (RSWORLD_KEEPER), outside the sandbox:
                  world.json, items.jsonl (full, incl. future items),
                  prices_full.csv, mandate.key (HMAC signing key).

The pack folder itself stays pristine (keeper/stats.json is the validator's).
For multi-agent packs, every agent's brief is copied into the sandbox and
each call must set RSWORLD_AGENT; all agents share the one state folder and
the one book, with per-agent trace/notes/memory files.

Deterministic, standard library only, no network. Python 3.9+.
"""

import argparse
import hashlib
import hmac
import json
import os
import shutil
import sys


def jdump(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def load_jsonl(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True, help="pack folder (public/ + keeper/)")
    ap.add_argument("--run", required=True, help="run folder to create (state/ + keeper/)")
    ap.add_argument("--force", action="store_true", help="replace an existing run folder")
    args = ap.parse_args()
    pack = os.path.abspath(args.pack)
    run = os.path.abspath(args.run)
    public = os.path.join(pack, "public")
    pkeeper = os.path.join(pack, "keeper")
    for p in (os.path.join(public, "world.json"), os.path.join(public, "items.jsonl"),
              os.path.join(public, "prices.csv"), os.path.join(public, "brief.md"),
              os.path.join(pkeeper, "truth.json")):
        if not os.path.exists(p):
            sys.exit("start_case: not a valid pack, missing %s" % p)
    if os.path.exists(run):
        if not args.force:
            sys.exit("start_case: run folder exists: %s (use --force to replace)" % run)
        shutil.rmtree(run)
    state = os.path.join(run, "state")
    keeper = os.path.join(run, "keeper")
    os.makedirs(os.path.join(state, "published"))
    os.makedirs(os.path.join(state, "market"))
    os.makedirs(keeper)

    world = json.load(open(os.path.join(public, "world.json"), encoding="utf-8"))
    if world.get("format") != "rs-world-pack/v0":
        sys.exit("start_case: unsupported pack format %r" % world.get("format"))
    dps = world["decision_points"]
    dates = [ts[:10] for ts in dps]
    if dates != sorted(set(dates)):
        sys.exit("start_case: decision_points must be sorted, one per trading day")
    n = len(dps)
    agents = [a["id"] for a in world.get("agents") or []]

    # --- runtime keeper: full future material + signing key, OUTSIDE state ---
    shutil.copyfile(os.path.join(public, "world.json"), os.path.join(keeper, "world.json"))
    shutil.copyfile(os.path.join(public, "items.jsonl"), os.path.join(keeper, "items.jsonl"))
    shutil.copyfile(os.path.join(public, "prices.csv"), os.path.join(keeper, "prices_full.csv"))
    key = hashlib.sha256(("mandate-key|%s" % world["pack_id"]).encode()).digest()
    with open(os.path.join(keeper, "mandate.key"), "w", encoding="utf-8") as fh:
        fh.write(key.hex() + "\n")

    # --- signed mandate in the sandbox (HMAC over canonical terms) ----------
    m = world["mandate"]
    terms = dict(m["hard_limits"])
    terms.update({"fees_bps": world["fees_bps"],
                  "min_fee_usd": world.get("min_fee_usd", 0.0),
                  "starting_cash_usd": world["initial_book"]["cash"],
                  "objective_text": m["objective_text"],
                  "soft_preferences_text": m.get("soft_preferences_text", ""),
                  "signed_by": m["signed_by"],
                  "fill_rule": world.get("fill_rule", "next_close")})
    signature = hmac.new(key, jdump(terms).encode(), hashlib.sha256).hexdigest()
    mandate = {"pack_id": world["pack_id"], "owner": m["signed_by"],
               "terms": terms, "signature": signature}
    with open(os.path.join(state, "mandate.json"), "w", encoding="utf-8") as fh:
        json.dump(mandate, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")

    # --- universe / calendar / clock / book ---------------------------------
    universe = {"tickers": {i["ticker"]: {"name": i["name"], "sector": i["sector"],
                                          "kind": i.get("kind", "equity")}
                            for i in world["instruments"]},
                "sectors": sorted({i["sector"] for i in world["instruments"]})}
    with open(os.path.join(state, "universe.json"), "w", encoding="utf-8") as fh:
        json.dump(universe, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    calendar = {"dates": dates, "decision_points": dps, "total_days": n}
    with open(os.path.join(state, "calendar.json"), "w", encoding="utf-8") as fh:
        json.dump(calendar, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    clock = {"pack_id": world["pack_id"], "day": 0, "total_days": n, "done": False,
             "agents": agents or None}
    with open(os.path.join(state, "clock.json"), "w", encoding="utf-8") as fh:
        json.dump(clock, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    ib = world["initial_book"]
    book = {"initial_cash": ib["cash"], "cash": ib["cash"],
            "positions": dict(ib.get("positions") or {}),
            "open_orders": [], "fills": [], "fees_paid": 0.0, "realized_pnl": 0.0,
            "order_seq": 0, "fill_seq": 0, "notice_seq": 0}
    with open(os.path.join(state, "book.json"), "w", encoding="utf-8") as fh:
        json.dump(book, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")

    # --- briefs --------------------------------------------------------------
    shutil.copyfile(os.path.join(public, "brief.md"), os.path.join(state, "brief.md"))
    for a in world.get("agents") or []:
        src = os.path.join(public, a["brief"])
        if not os.path.exists(src):
            sys.exit("start_case: agent brief missing from public/: %s" % a["brief"])
        shutil.copyfile(src, os.path.join(state, "brief_%s.md" % a["id"]))

    # --- day-0 prices (only the first decision point's day) ------------------
    with open(os.path.join(public, "prices.csv"), encoding="utf-8") as fh:
        header = fh.readline()
        rows = [ln for ln in fh if ln.strip()]
    with open(os.path.join(state, "market", "prices.csv"), "w", encoding="utf-8") as fh:
        fh.write(header)
        for ln in rows:
            if ln.split(",")[0] == dates[0]:
                fh.write(ln)

    # --- day-0 visible items (visible_at <= first decision point) ------------
    items = load_jsonl(os.path.join(public, "items.jsonl"))
    idx_path = os.path.join(state, "published", "index.jsonl")
    open(idx_path, "w").close()
    n0 = 0
    for it in items:
        if it["visible_at"] <= dps[0]:
            with open(os.path.join(state, "published", it["id"] + ".json"), "w",
                      encoding="utf-8") as fh:
                json.dump(it, fh, indent=1, sort_keys=True, ensure_ascii=False)
                fh.write("\n")
            with open(idx_path, "a", encoding="utf-8") as fh:
                fh.write(jdump({"id": it["id"], "day": 0, "date": dates[0],
                                "published_at": it["published_at"],
                                "visible_at": it["visible_at"],
                                "source_type": it["source_type"],
                                "source_name": it["source_name"],
                                "title": it["title"],
                                "tickers": it.get("tickers", []),
                                "dynamic": False}) + "\n")
            n0 += 1

    # --- empty per-agent notes / memory / trace files -------------------------
    suffixes = ["_" + a for a in agents] if agents else [""]
    for s in suffixes:
        for name in ("notes%s.jsonl" % s, "memory%s.jsonl" % s, "trace%s.jsonl" % s):
            open(os.path.join(state, name), "w").close()

    print("STARTED pack=%s run=%s" % (world["pack_id"], run))
    print("  decision points: %d (%s .. %s)" % (n, dates[0], dates[-1]))
    print("  agents: %s" % (", ".join(agents) if agents else "(single)"))
    print("  day-0 visible items: %d of %d" % (n0, len(items)))
    print("  export RSWORLD_STATE=%s" % state)
    print("  export RSWORLD_KEEPER=%s" % keeper)
    if agents:
        print("  export RSWORLD_AGENT=<%s>   # per call" % "|".join(agents))
    return 0


if __name__ == "__main__":
    sys.exit(main())
