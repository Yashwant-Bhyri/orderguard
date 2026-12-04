"""Live prices that need no account. Only these count as the price: never a number the agent gives."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from zoneinfo import ZoneInfo

import httpx

OLD = 15 * 60           # a price older than this means the market is closed or the feed has stopped


@dataclass(frozen=True)
class Quote:
    symbol: str
    bid: float
    ask: float
    at: float           # when the market set it, in seconds since 1970

    @property
    def mid(self) -> float:
        return (self.bid + self.ask) / 2


def stock(symbol: str) -> Quote:
    r = httpx.get("https://qt.gtimg.cn/q=us" + symbol, timeout=10).raise_for_status()
    f = r.content.decode("gbk", "replace").split("~")
    if len(f) < 40 or f[35] != "USD":
        raise ValueError(f"no US stock called {symbol}")
    last, bid, ask = float(f[3]), float(f[9] or 0), float(f[19] or 0)
    if not (bid > 0 and ask >= bid and ask / bid < 1.01):      # outside trading hours these are missing or far apart
        bid = ask = last
    at = dt.datetime.strptime(f[30], "%Y-%m-%d %H:%M:%S").replace(tzinfo=ZoneInfo("America/New_York"))
    return Quote(symbol, bid, ask, at.timestamp())


def coin(symbol: str) -> Quote:
    """Priced in USDT, a token that follows the dollar."""
    r = httpx.get("https://data-api.binance.vision/api/v3/ticker/bookTicker", params={"symbol": symbol.replace("-USD", "USDT")}, timeout=10).raise_for_status()
    return Quote(symbol, float(r.json()["bidPrice"]), float(r.json()["askPrice"]), dt.datetime.now(dt.timezone.utc).timestamp())


def live(symbol: str) -> Quote:
    return coin(symbol) if symbol.endswith("-USD") else stock(symbol)
