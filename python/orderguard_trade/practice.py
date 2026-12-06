"""A practice account: pretend money, real prices. It keeps its own record on disk, as a broker would, and that record is the truth."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from .prices import Quote

TABLES = """CREATE TABLE IF NOT EXISTS orders(order_id TEXT PRIMARY KEY, idempotency_key TEXT UNIQUE, symbol TEXT, side TEXT, quantity REAL, limit_price REAL,
 status TEXT, filled REAL DEFAULT 0, price REAL, at REAL, note TEXT);
CREATE TABLE IF NOT EXISTS account(start REAL);"""


class PracticeBroker:
    def __init__(self, path: str | Path, start: float):
        self.db = sqlite3.connect(str(path), check_same_thread=False)      # the gateway's lock lets one thread in at a time
        self.db.row_factory = sqlite3.Row
        self.db.executescript(TABLES)
        if not self.db.execute("SELECT 1 FROM account").fetchone():
            self.db.execute("INSERT INTO account VALUES(?)", (start,))
        self.db.commit()

    def orders(self) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM orders ORDER BY at, rowid")]

    def positions(self) -> dict[str, float]:
        rows = self.db.execute("SELECT symbol, sum(CASE side WHEN 'buy' THEN filled ELSE -filled END) FROM orders GROUP BY symbol")
        return {s: q for s, q in rows if abs(q) > 1e-9}

    def cash(self) -> float:
        spent = self.db.execute("SELECT coalesce(sum((CASE side WHEN 'buy' THEN 1 ELSE -1 END) * filled * coalesce(price, 0)), 0) FROM orders").fetchone()[0]
        return self.db.execute("SELECT start FROM account").fetchone()[0] - spent

    def place(self, order_id: str, key: str, o: dict, at: float) -> None:
        """Accept the order, or reject it. The same key twice is one order."""
        wait = lambda side, what: self.db.execute(f"SELECT coalesce(sum({what}), 0) FROM orders WHERE status='accepted' AND side=?", (side,)).fetchone()[0]  # noqa: E731
        note = None
        if o["side"] == "buy" and o["quantity"] * o["limit_price"] > self.cash() - wait("buy", "quantity * limit_price") + 1e-6:
            note = "not enough cash"
        self.db.execute("INSERT OR IGNORE INTO orders(order_id, idempotency_key, symbol, side, quantity, limit_price, status, at, note) VALUES(?,?,?,?,?,?,?,?,?)",
                        (order_id, key, o["symbol"], o["side"], o["quantity"], o["limit_price"], "rejected" if note else "accepted", at, note))
        self.db.commit()

    def cancel(self, order_id: str, note: str | None = None) -> None:
        self.db.execute("UPDATE orders SET status='canceled', note=? WHERE order_id=? AND status='accepted'", (note, order_id))
        self.db.commit()

    def tick(self, q: Quote) -> None:
        """Fill waiting orders this price reaches: buys at the asking price, sales at the bid."""
        for side, price, ok in (("buy", q.ask, "limit_price >= ?"), ("sell", q.bid, "limit_price <= ?")):
            self.db.execute(f"UPDATE orders SET status='filled', filled=quantity, price=? WHERE status='accepted' AND symbol=? AND side=? AND {ok}", (price, q.symbol, side, price))
        self.db.commit()
