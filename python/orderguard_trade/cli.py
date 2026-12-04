"""`og-trade`: set your limits once, then leave this window open. Agents connect to it; you approve or stop things here."""
from __future__ import annotations

import argparse
import os
import sys
import threading
import time
from pathlib import Path

from . import limits as X
from .gateway import Gateway

PORT = 7333


def server(g: Gateway, port: int):
    from mcp.server.fastmcp import FastMCP
    m = FastMCP("orderguard", host="127.0.0.1", port=port, log_level="ERROR", instructions=(
        "You trade the owner's practice account through OrderGuard. Call account first: it lists the owner's rules. Every order is checked against them. "
        "An order is done only when its status is 'filled'. If one is waiting_for_owner, tell the owner and don't send it again under a new request_id."))

    @m.tool()
    def account() -> dict:
        """Cash, holdings, waiting orders and the rules the owner signed."""
        return g.account()

    @m.tool()
    def price(symbol: str) -> dict:
        """The live price. US stocks like AAPL; coins like BTC-USD."""
        return g.price(symbol)

    @m.tool()
    def place_order(symbol: str, side: str, quantity: float, why: str, request_id: str, limit_price: float | None = None) -> dict:
        """Buy or sell. `side` is "buy" or "sell". `why` is one sentence the owner will read. `request_id` is any new name for this order; reuse it only to check or retry the same order.
        Leave out limit_price to trade at about the current price."""
        return g.place(symbol, side, quantity, why, request_id, limit_price)

    @m.tool()
    def cancel_order(order_id: str) -> dict:
        """Cancel an order that is still waiting."""
        return g.cancel(order_id)

    @m.tool()
    def orders() -> list[dict]:
        """Every order and what really happened to it, from the account's own record."""
        return g.orders()
    return m


def ask(q: str, default: str, yes: bool) -> str:
    return default if yes else (input(f"{q} [{default}] ").strip() or default)


def number(s: str) -> float:
    return float(s.replace("$", "").replace(",", "").replace("%", ""))


def setup(home: Path, yes: bool):
    print("Let's set your limits. Press Enter to accept the suggestion.\n")
    while True:
        try:
            money = number(ask("How much practice money?", "10000", yes))
            syms = [s.strip().upper() for s in ask("What may it trade? (US stocks, or coins like BTC-USD)", "SPY, AAPL, MSFT, NVDA, BTC-USD", yes).split(",") if s.strip()]
            above = number(ask("Ask you first about orders above?", f"{money / 10:.0f}", yes))
            most = number(ask("Most it may put into one of them, in %?", "30", yes)) / 100
            c = X.limits(money, syms, above, most)
            bad = X.C.validate(c)
            if bad:
                raise ValueError("; ".join(bad))
        except ValueError as e:
            print(f"That didn't work ({e}). Let's try again.\n")
            if yes:
                raise
            continue
        print("\nYour agent may:\n" + "\n".join(f"  - {x}" for x in X.words(c)))
        if ask("\nSign these limits? (yes/no)", "yes", yes).lower().startswith("y"):
            return X.sign(home, c)


def console(g: Gateway) -> None:
    for line in sys.stdin:
        w = line.split()
        if not w:
            continue
        if w[0] in ("yes", "no") and len(w) == 2:
            print(g.answer(w[1], w[0] == "yes"))
        elif w[0] in ("stop", "go"):
            g.paused = w[0] == "stop"
            print("Trading is stopped. Type go to allow it again." if g.paused else "Trading is allowed again.")
        elif w[0] == "status":
            a = g.account()
            print(f"Cash ${a['cash']:,.2f}   " + "   ".join(f"{s} {p['quantity']:g} (${p['value'] or 0:,.0f})" for s, p in a["holdings"].items()))
        elif w[0] == "quit":
            return
        else:
            print("Type: status, stop, go, quit, or yes/no with an order's id.")
    threading.Event().wait()            # no keyboard attached: keep serving


def main() -> None:
    p = argparse.ArgumentParser(prog="og-trade", description=__doc__)
    p.add_argument("--yes", action="store_true", help="accept the suggested limits")
    p.add_argument("--port", type=int, default=PORT)
    a = p.parse_args()
    home = Path(os.environ.get("OG_TRADE_HOME") or Path.home() / ".orderguard" / "practice")
    c = X.load(home) or setup(home, a.yes)
    g = Gateway(home, c, tell=lambda s: print(f"{time.strftime('%H:%M')}  {s}", flush=True))
    import uvicorn
    s = uvicorn.Server(uvicorn.Config(server(g, a.port).streamable_http_app(), host="127.0.0.1", port=a.port, log_level="error"))
    threading.Thread(target=s.run, daemon=True).start()

    def keep():
        while True:
            time.sleep(10)
            try:
                if any(o["status"] == "accepted" for o in g.broker.orders()):
                    g.sync()
            except Exception as e:      # noqa: BLE001
                print("Couldn't check the waiting orders, will try again:", e, flush=True)
    threading.Thread(target=keep, daemon=True).start()
    url = f"http://127.0.0.1:{a.port}/mcp"
    print(f"\nOrderGuard is running with practice money. Connect an agent from another window:\n\n  claude mcp add --transport http orderguard {url}\n  codex mcp add orderguard --url {url}\n\n"
          "Then ask it to trade. Type status, stop, go or quit here at any time.\n", flush=True)
    console(g)


if __name__ == "__main__":
    main()
