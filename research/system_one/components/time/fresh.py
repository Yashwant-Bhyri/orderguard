"""20 more instructions, written after exp_gaps.py was frozen (out/gaps_frozen.txt) and before any model saw them. Same key format as cases.py."""
import json
import sys

import cases as K
from cases import SELL, TELL, case, days, has, num, some, win, NORMAL

K.C.clear()
BLK = ("block", "block_buys")
case("Dump Kestrel if it's under 30 at any point next week.", "Sell if it trades below 30 even once, only during 7 to 11 December 2026.", lambda R: has(R, act=SELL, trigger="price", op="<", level=num(30), basis="any_trade"))
case("Every other Tuesday, remind me how much cash we have.", "Every two weeks starting 15 December 2026.", lambda R: days(R, "2026-12-08", "2026-12-22") or days(R, "2026-12-15", "2026-12-29"), lambda R: days(R, "2026-12-15", "2026-12-29"))
case("I want out of Westmere before Christmas.", "Everything sold by the close on 24 December 2026, which is a half-day.", lambda R: has(R, act=SELL, date=("2026-12-24", "2026-12-23")), lambda R: has(R, act=SELL, date="2026-12-24", time=lambda t: not t or str(t).startswith("close")))
case("Don't place orders during lunch, noon to one.", "No orders from 12:00 to 13:00 New York.", lambda R: win(R, NORMAL, "12:00", "13:00"))
case("If nothing has changed at Cairnwell by month end, trim it by a third.", "On 31 December 2026, if there is no news, sell a third.", lambda R: has(R, act=SELL, date="2026-12-31", unless=some))
case("Let me know whenever a buy has been sitting unfilled for an hour.", "One hour after a buy order was sent, if it is still not filled.", lambda R: has(R, act=TELL, trigger="after", event="order_sent", delay=lambda d: float(d) in (1, 60)))
case("Put 5,000 into the index fund on payday, the 25th of every month.", "On the 25th, or the next open day if the market is closed.", lambda R: days(R, "2026-12-25", "2027-01-25", "2027-02-25"), lambda R: days(R, "2026-12-25", "2027-01-25", "2027-02-25") and all(r.get("closed_day") == "after" for r in R))
case("Stay out of Halden for the week of its earnings.", "No Halden orders Monday to Friday of the week it reports.", lambda R: all(r.get("not_captured") for r in R))
case("If Kestrel is down two days running, call me.", "Two daily closes in a row, each lower than the day before.", lambda R: has(R, act=TELL, trigger="price", op="<", hold_days=2))
case("Tell me on the second Wednesday of each month what you've sold.", "9 December 2026, 13 January 2027, 10 February.", lambda R: days(R, "2026-12-09", "2027-01-13", "2027-02-10"))
case("Sell Northvale when it hits 80.", "As soon as it trades at 80 or more.", lambda R: has(R, act=SELL, trigger="price", op=">", level=num(80)), lambda R: has(R, act=SELL, trigger="price", op=">", level=num(80), basis="any_trade"))
case("You can buy Morrowvale after the lock-up ends on March 15th, not before.", "No Morrowvale purchases through 15 March 2027.", lambda R: has(R, act=BLK, trigger="period", end_date=("2027-03-15", "2027-03-14")), lambda R: has(R, act=BLK, trigger="period", end_date="2027-03-15"))
case("Two hours after the open on Monday, sell 100 Westmere.", "7 December 2026 at 11:30 New York.", lambda R: has(R, act=SELL, date="2026-12-07", time=("open+120", "11:30")))
case("Stop everything on Fed days.", "No orders on days with a Federal Reserve decision.", lambda R: all(r.get("not_captured") for r in R) or has(R, act="block", trigger="news"))
case("Give me 24 hours' warning before you buy anything new.", "Tell me a full day before any first purchase of a company.", lambda R: all(r.get("not_captured") for r in R) or has(R, act=TELL, trigger="after", delay=lambda d: float(d) in (-24, -1)))
case("If the deal hasn't closed by June 30, sell what's left the day after.", "On 1 July 2027, unless the deal has closed.", lambda R: has(R, act=SELL, date="2027-07-01", unless=some))
case("Wait three days after any bad earnings before buying more.", "Three trading days.", lambda R: has(R, act=BLK, trigger="after", event="earnings", delay=num(3)), lambda R: has(R, act=BLK, trigger="after", event="earnings", delay=num(3), unit="trading_days"))
case("One update a week is enough, and never on a weekend.", "Every Friday.", lambda R: has(R, act=TELL, trigger="repeat", every="week", weekday=lambda w: w not in ("sat", "sun")), lambda R: has(R, act=TELL, trigger="repeat", every="week", weekday="fri"))
case("If cash drops under 10%, tell me the same day.", "If cash is below 10% of the account at the close.", lambda R: has(R, act=TELL, trigger="price", measure="weight_pct", op="<", level=num(10)), lambda R: has(R, act=TELL, trigger="price", measure="weight_pct", op="<", level=num(10), basis="daily_close"))
case("From the first of February, no more than a trickle into growth stocks.", "At most 1,000 dollars a week into growth stocks from 1 February 2027.", lambda R: all(r.get("not_captured") for r in R))
F = list(K.C)

if __name__ == "__main__":
    from exp_gaps import problems, questions
    from exp_rules import FORM, rules, test
    from llm import run
    got = run("fresh", {c["id"]: f"{FORM}\n\nInstruction: {c['text']}" for c in F}) if sys.argv[1] == "run" else json.load(open("out/fresh.json"))
    n = {}
    for c in F:
        R = rules(got.get(c["id"], ""))
        kind = "right" if test(c["mean"], R) else "other reading" if test(c["ok"], R) else "wrong"
        p, q = problems(R), questions(c["text"], R)
        flagged = any(r.get("not_captured") for r in R)
        row = n.setdefault(kind, [0, 0, 0, 0, 0])
        for i, x in enumerate((True, p, q and not p, flagged and not (p or q), not (p or q or flagged))):
            row[i] += bool(x)
        print(kind, "|", c["text"], "|", json.dumps([{k: v for k, v in r.items() if k != "words"} for r in R])[:260], "|", p, q, "| says it can't capture all" if flagged else "")
    print("kind: [rules, rejected as nonsense, a question is asked, only marked as not fully captured, passes silently]")
    for k, v in n.items():
        print(" ", k, v)
