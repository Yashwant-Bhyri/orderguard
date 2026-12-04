"""The limits an owner signs, in plain words, and the contract the order check enforces."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, fields, replace
from pathlib import Path

from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from orderguard_autonomy import contract as C
from orderguard_autonomy._crypto import public_b64

AGENT = "agent"


def limits(money: float, symbols: list[str], ask_above: float, most_in_one: float) -> C.AutonomyContract:
    """`most_in_one` is a share of the money, such as 0.3."""
    flat = C.RuleProposer(tuple(symbols), {s: "crypto" if s.endswith("-USD") else "stocks" for s in symbols}).propose(C.Intent("", "owner")).limits
    flat |= {"portfolio.capital_usd": money, "portfolio.max_gross_usd": money, "portfolio.max_issuer_weight": most_in_one, "portfolio.max_sector_weight": 1.0,
             "portfolio.scenarios": [], "portfolio.max_scenario_loss_usd": money, "portfolio.risk_budget_usd": money,
             "trading.max_order_usd": money * most_in_one, "autonomy.review_above_usd": ask_above, "autonomy.max_orders_per_minute": 10,
             "autonomy.max_state_age_s": 60.0}
    return C.contract_from_limits(flat, contract_id="owner-limits", principal="owner", agents=(AGENT,))


def words(c: C.AutonomyContract) -> list[str]:
    t, p, a = c.trading, c.portfolio, c.autonomy
    return [f"Use up to ${p['capital_usd']:,.0f} of practice money.", f"Trade only {', '.join(t['symbols'])}.",
            f"Put at most ${p['capital_usd'] * p['max_issuer_weight']:,.0f} into any one of them.",
            f"Ask me first about any order above ${a['review_above_usd']:,.0f}.", f"Place at most {a['max_orders_per_minute']} orders a minute.",
            f"Never pay or accept a price more than {t['price_band_pct']:g}% from the market.", "Never borrow, and never sell what I don't own."]


def sign(home: Path, c: C.AutonomyContract) -> C.AutonomyContract:
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    f = home / "owner.key"
    if not f.exists():
        with os.fdopen(os.open(f, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as w:
            w.write(Ed25519PrivateKey.generate().private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()))
    signed = C.sign_contract(c, ser.load_pem_private_key(f.read_bytes(), None))
    (home / "limits.json").write_text(json.dumps(asdict(signed), indent=1))
    return signed


def load(home: Path) -> C.AutonomyContract | None:
    f = home / "limits.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text())
    c = C.AutonomyContract(**{k.name: d[k.name] for k in fields(C.AutonomyContract)})
    c = replace(c, authorized_agents=tuple(c.authorized_agents))
    bad = C.verify_contract(c, {public_b64(ser.load_pem_private_key((home / "owner.key").read_bytes(), None))})
    if bad:
        raise SystemExit("The limits file was changed after you signed it, so nothing will trade: " + "; ".join(bad))
    return c
