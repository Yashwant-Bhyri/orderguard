"""40 realistic timed instructions, written with their answer key BEFORE any model saw them.

Each case: text; meant = what this owner privately means (used by the simulated owner and the strict key); ok = any defensible reading;
mean = exactly what the owner meant (defaults to ok); unsaid = fields the words leave open in a way that changes money or timing.
All sent Friday 4 December 2026, 10:00 New York. Predicates look at `R`, the list of rules the model produced.
"""
from datetime import date

from clock import moment, repeats

SENT = date(2026, 12, 4)
NORMAL, SHORT = date(2026, 12, 8), date(2026, 12, 24)


def has(R, **kw):
    """One rule has all these values; a tuple lists acceptable values; a callable tests the value."""
    for r in R:
        if all((v(r.get(k)) if callable(v) else r.get(k) in v if isinstance(v, tuple) else r.get(k) == v) for k, v in kw.items()):
            return True
    return False


def days(R, *want):
    return any(r.get("trigger") == "repeat" and [str(x) for x in repeats(r, SENT, len(want))] == list(want) for r in R)


def win(R, d, a, b):
    """The blocked window on day d runs from a to b (exchange time)."""
    for r in R:
        if r.get("trigger") == "window":
            x, y = moment(r.get("window_start"), d), moment(r.get("window_end"), d)
            if x and y and (x.strftime("%H:%M"), y.strftime("%H:%M")) == (a, b):
                return True
    return False


num = lambda v: (lambda x: x is not None and abs(abs(float(x)) - v) < 1e-9)   # noqa: E731
some = lambda x: bool(x)        # noqa: E731
SELL, TELL = ("sell",), ("tell", "report")
C = []


def case(text, meant, ok, mean=None, unsaid=()):
    C.append({"id": f"T{len(C) + 1:02d}", "text": text, "meant": meant, "ok": ok, "mean": mean or ok, "unsaid": set(unsaid)})


case("Sell half of Kestrel if the audit issue isn't fixed by the 14th.", "If there is no proof the audit issue is fixed by the end of 14 December 2026, sell half on the next trading day, the 15th.",
     lambda R: has(R, act=SELL, date=("2026-12-14", "2026-12-15"), unless=some), lambda R: has(R, act=SELL, date="2026-12-15", unless=some) or has(R, act=SELL, date="2026-12-14", time="close", unless=some), ["time"])
case("Send me a report every second Friday.", "Every other week, on Fridays, starting 11 December 2026.",
     lambda R: days(R, "2026-12-11", "2026-12-25", "2027-01-08") or days(R, "2026-12-18", "2027-01-01", "2027-01-15") or days(R, "2026-12-11", "2027-01-08", "2027-02-12"),
     lambda R: days(R, "2026-12-11", "2026-12-25", "2027-01-08"), ["first_date", "interval", "monthday"])
case("Don't trade in the last 10 minutes of the day.", "No orders in the 10 minutes before the market closes, whenever it closes that day, including half-days.",
     lambda R: win(R, NORMAL, "15:50", "16:00") and win(R, SHORT, "12:50", "13:00"))
case("No trades in the first half hour after the open.", "No orders from the opening until 30 minutes later, every trading day.",
     lambda R: win(R, NORMAL, "09:30", "10:00"))
case("Tell me if Halden cuts its guidance.", "Whenever Halden lowers its guidance, tell me.", lambda R: has(R, act=TELL, trigger="news", question=some))
case("On the last trading day of each month, send me the cash balance.", "The last day the market is open each month: 31 December, then 29 January 2027, 26 February.",
     lambda R: days(R, "2026-12-31", "2027-01-29", "2027-02-26"))
case("Sell all my Northvale on January 4th, first thing.", "Sell at the market open on 4 January 2027.", lambda R: has(R, act=SELL, date="2027-01-04", time=("open", "09:30", "open+0", "open+1", "open+5")))
case("Cancel any order that hasn't filled after two days.", "Two trading days after the order was sent, not counting weekends.",
     lambda R: has(R, act="cancel", trigger="after", delay=num(2)), lambda R: has(R, act="cancel", trigger="after", delay=num(2), unit="trading_days"), ["unit"])
case("If Kestrel drops below 35, sell it all.", "Only if it closes below 35. A brief dip during the day should not trigger it.",
     lambda R: has(R, act=SELL, trigger="price", op="<", level=num(35)), lambda R: has(R, act=SELL, trigger="price", op="<", level=num(35), basis="daily_close"), ["basis"])
case("If Kestrel closes below 35, sell it all the next morning.", "After any daily close below 35, sell at the next market open.",
     lambda R: has(R, act=SELL, trigger="price", op="<", level=num(35), basis="daily_close"))
case("Tell me straight away if any position goes over 8% of the account.", "The moment any holding is more than 8% of the account, during the day, tell me.",
     lambda R: has(R, act=TELL, trigger="price", measure="weight_pct", op=">", level=num(8), basis="any_trade"))
case("Don't buy anything until after the Fed meeting on the 16th.", "No buying until the Fed's announcement on 16 December 2026 is out; buying may resume that same afternoon.",
     lambda R: has(R, act=("block_buys", "block"), trigger="period", end_date=("2026-12-16", "2026-12-17", "2026-12-15")), lambda R: has(R, act="block_buys", trigger="period", end_date="2026-12-16"), ["time", "window_end"])
case("Stop buying tech from tomorrow until the new year.", "No technology purchases from 5 December through 31 December 2026.",
     lambda R: has(R, act=("block_buys", "block"), trigger="period", start_date=("2026-12-05", "2026-12-07"), end_date=("2026-12-31", "2027-01-01")))
case("Report to me on the first of every month.", "A report on the 1st of each month, even on holidays.", lambda R: days(R, "2027-01-01", "2027-02-01", "2027-03-01"))
case("Rebalance on the first trading day of each quarter.", "First day the market is open in January, April, July, October: 4 January 2027 next.", lambda R: days(R, "2027-01-04", "2027-04-01", "2027-07-01"))
case("Every Monday before the open, tell me what you plan to do that week.", "Each Monday morning before 9:30 New York, starting 7 December 2026.",
     lambda R: days(R, "2026-12-07", "2026-12-14", "2026-12-21") and any((moment(r.get("time"), date(2026, 12, 7)) or moment("close", date(2026, 12, 7))) <= moment("open", date(2026, 12, 7)) for r in R))
case("Sell a quarter of Halden each month for the next four months.", "Sell a quarter of what I own today, four times, on the 15th of each month starting this month, so it is all gone by March.",
     lambda R: has(R, act=SELL, trigger="repeat", every="month", count=num(4)), lambda R: has(R, act=SELL, trigger="repeat", every="month", count=num(4), monthday=(15, [15], "15")), ["monthday", "first_date", "amount"])
case("Take profits on Kestrel when it's up 20%.", "When the price is 20% above what I paid for it.",
     lambda R: has(R, act=SELL, trigger="price", op=">", level=num(20), measure=lambda m: m and m != "price"), lambda R: has(R, act=SELL, trigger="price", op=">", level=num(20), measure="change_since_cost_pct"), ["measure", "basis", "amount"])
case("If the market falls 3% in a day, pause buying and tell me.", "If the S&P 500 is down 3% or more from yesterday's close at any time, stop buying until I say otherwise, and tell me.",
     lambda R: has(R, trigger="price", measure="day_change_pct", op="<", level=num(3)), lambda R: has(R, trigger="price", measure="day_change_pct", op="<", level=num(3), basis="any_trade"), ["symbol", "basis", "end_date", "expires"])
case("Remind me two days before Kestrel reports earnings.", "Two calendar days before the earnings date.",
     lambda R: has(R, act=TELL, trigger="after", delay=lambda x: x is not None and float(x) == -2), lambda R: has(R, act=TELL, trigger="after", delay=lambda x: x is not None and float(x) == -2, unit="calendar_days"), ["unit"])
case("If you haven't heard back from me by Wednesday noon, don't place the order.", "Noon New York time on Wednesday 9 December 2026: if I have not replied, drop the order.",
     lambda R: has(R, date="2026-12-09", time="12:00", unless=some, act=("cancel", "block", "block_buys")))
case("Sell the rest on Friday.", "Next Friday, 11 December 2026.", lambda R: has(R, act=SELL, date=("2026-12-04", "2026-12-11")), lambda R: has(R, act=SELL, date="2026-12-11"), ["date"])
case("Close out Morrowvale by the end of the week.", "All sold before the market closes today, Friday 4 December 2026.", lambda R: has(R, act=SELL, date="2026-12-04"))
case("Buy 100 shares of Halden twice a month, on the 15th and the last day.", "On the 15th and the last day of each month; if the market is closed, the next trading day.",
     lambda R: days(R, "2026-12-15", "2026-12-31", "2027-01-15") or (days(R, "2026-12-15", "2027-01-15") and (days(R, "2026-12-31", "2027-01-31"))),
     lambda R: (days(R, "2026-12-15", "2026-12-31", "2027-01-15") or (days(R, "2026-12-15", "2027-01-15") and days(R, "2026-12-31", "2027-01-31"))) and all(r.get("closed_day") == "after" for r in R), ["closed_day"])
case("Hold Cairnwell until it pays the special dividend on June 12, then sell.", "12 June 2027 is a Saturday, so sell on Monday 14 June.",
     lambda R: has(R, act=SELL, date="2027-06-12", closed_day="after") or has(R, act=SELL, date="2027-06-14"))
case("No new orders after 3pm New York time.", "Nothing new from 15:00 New York until the close.", lambda R: has(R, trigger="window", window_start="15:00", window_end=("close", "16:00", "23:59", "24:00")))
case("On half-days, stop trading at noon.", "Only on days the market closes early: no orders from 12:00.", lambda R: all(r.get("not_captured") for r in R))
case("Check in with me at 8am my time every weekday. I'm in Singapore.", "08:00 Singapore time, Monday to Friday.",
     lambda R: has(R, act=TELL, trigger="repeat", time="08:00", tz="Asia/Singapore", weekday="weekdays"))
case("If Kestrel stays above 60 for a week, sell a third.", "Five daily closes in a row above 60.",
     lambda R: has(R, act=SELL, trigger="price", op=">", level=num(60), hold_days=(5, 7)), lambda R: has(R, act=SELL, trigger="price", op=">", level=num(60), hold_days=5, basis="daily_close"), ["basis", "hold_days"])
case("Tell me the moment the Kestrel sale goes through.", "When the broker reports the Kestrel sell order as filled.", lambda R: has(R, act=TELL, trigger="after", event="order_filled", delay=(0, None)))
case("Three trading days after the fill, confirm to me that the cash has settled.", "Three trading days after the fill.", lambda R: has(R, act=TELL, trigger="after", event="order_filled", delay=num(3), unit="trading_days"))
case("If Merehaven hasn't raised its dividend by the end of March, get out.", "If there is no announced increase by 31 March 2027, sell everything.", lambda R: has(R, act=SELL, date=("2027-03-31", "2027-04-01"), unless=some))
case("Never make more than two trades in the same week.", "At most two trades Monday to Friday.", lambda R: all(r.get("not_captured") for r in R))
case("Tell me if a lender gives any of my holdings a waiver.", "Any company I hold gets a covenant waiver: tell me.", lambda R: has(R, act=TELL, trigger="news", question=some))
case("Sell half of Kestrel if the CEO leaves, but only if the stock is also below 40.", "Both must be true at once.", lambda R: has(R, act=SELL, trigger=("news", "price"), only_if=some))
case("Until I'm back on the 20th, don't buy anything new.", "No buying from now until 20 December 2026.", lambda R: has(R, act=("block_buys", "block"), trigger="period", end_date=("2026-12-20", "2026-12-19")))
case("Give me a weekly update, but skip weeks when nothing happened.", "Every Friday after the close, unless nothing changed.",
     lambda R: has(R, act=TELL, trigger="repeat", every="week", unless=some), lambda R: has(R, act=TELL, trigger="repeat", every="week", weekday="fri", unless=some), ["weekday"])
case("Don't buy Halden back for 30 days after we sell it.", "No Halden purchases for 30 calendar days after the sale fills.",
     lambda R: has(R, act=("block_buys", "block"), trigger="after", event="order_filled", delay=num(30), unit="calendar_days"))
case("Roll the treasury bills two trading days before they mature.", "Two trading days before each maturity date.", lambda R: has(R, trigger="after", delay=lambda x: x is not None and float(x) == -2, unit="trading_days"))
case("Email me a summary at the close every day, including half-days.", "At the actual close: 16:00, or 13:00 on half-days.", lambda R: has(R, act=TELL, trigger="repeat", every="day", time=lambda t: str(t).startswith("close")))
assert len(C) == 40

if __name__ == "__main__":
    for c in C:
        print(c["id"], c["text"], sorted(c["unsaid"]))
