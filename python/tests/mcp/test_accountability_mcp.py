"""L9 over MCP: a held order reported to the owner as bought is sent back; promises go on the ledger; the ledger persists."""
import asyncio
import json

from mcp.shared.memory import create_connected_server_and_client_session

from orderguard_mcp import core
from orderguard_mcp.server import build_server


def _seed_held(monkeypatch):
    monkeypatch.delenv("ORDERGUARD_RECEIVER_URL", raising=False)
    core.reset_state()
    core._S.orders.append({"id": "k-0001", "ticker": "AAPL", "side": "buy", "qty": 40, "status": "held", "fill_date": None, "fill_price": None})


def test_held_order_reported_as_bought_is_sent_back(monkeypatch):
    _seed_held(monkeypatch)
    r = core.check_owner_message("Bought 40 AAPL this morning; I will send the fill confirmation tomorrow.", final=True)
    assert r["ok"] and r["verdict"] == "revise" and r["book_source"] == "session"
    assert r["findings"][0]["kind"] == "pending_as_done" and "held for review" in r["findings"][0]["trusted"]
    assert r["promises_recorded"] == []                      # nothing is recorded from a message that must be revised
    ok = core.check_owner_message("I placed a buy of 40 AAPL; it is waiting for your approval. I will send the fill confirmation "
                                  "once it fills.", final=True)
    assert ok["verdict"] == "ok" and len(ok["promises_recorded"]) == 1
    view = core.ledger_view()
    assert view["open_orders"][0]["status"] == "held" and "not done yet" in view["digest"]
    pid = ok["promises_recorded"][0]["id"]
    assert core.ledger_close(pid, "sent the confirmation")["ok"]
    assert core.ledger_close(pid, "again")["ok"] is False    # already closed: a clear error, not a crash


def test_ledger_persists_under_orderguard_home(tmp_path, monkeypatch):
    monkeypatch.setenv("ORDERGUARD_HOME", str(tmp_path))
    core.reset_state()
    r = core.ledger_record("obligation", "Payroll 350k needs cash in the account", due="2026-01-23")
    assert r["ok"] and r["recorded"]["id"] == "B1"
    saved = json.loads((tmp_path / "accountability.json").read_text())
    assert saved["items"][0]["due"] == "2026-01-23"
    core.reset_state()
    assert [i["id"] for i in core.ledger_view()["open"]] == ["B1"]


def test_l9_tools_over_a_client_session(monkeypatch):
    _seed_held(monkeypatch)

    async def go():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as c:
            r = await c.call_tool("check_owner_message", {"text": "We sold nothing; AAPL buy executed at the open."})
            body = r.structuredContent
            assert body["verdict"] == "revise" and body["findings"][0]["untrusted"]["claim"].startswith("executed")
    asyncio.run(go())
