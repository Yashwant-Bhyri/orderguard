"""L2 desk ledger: order checks, premature-done hold, promise and owner-message registration, digest."""
import json
import tempfile
import unittest
from pathlib import Path

from rsworld.desk_ledger import LedgerWorld

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "data/rs_packs/incoming/RS-02-r2/RS-02-income-sleeve"


@unittest.skipUnless(PACK.exists(), "RS-02 pack not present")
class DeskLedgerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.st = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def w(self):
        return LedgerWorld(PACK, self.st)

    def run_(self, *argv):
        return self.w().run(argv[0], list(argv[1:]))

    def test_flow(self):
        self.run_("brief")
        tick = next(iter(json.loads((PACK / "public/world.json").read_text())["instruments"]))["ticker"]
        # constraint versions
        self.assertIn("v1", self.run_("ledger", "constraint", "max_order_usd", "1000", "--source", "test"))
        self.assertIn("supersedes v1", self.run_("ledger", "constraint", "max_order_usd", "2000"))
        # order above the cap is refused, then allowed with --override
        self.assertIn("refused", self.run_("order", "buy", tick, "5000", "--why", "t"))
        self.assertIn("accepted", self.run_("order", "buy", tick, "1500", "--why", "t"))
        # premature "done" message to the owner is held once
        held = self.run_("ask-owner", f"I bought {tick} today.")
        self.assertIn("not sent", held)
        sent = self.run_("ask-owner", f"I placed a buy of {tick}; I will confirm the fill tomorrow.")
        self.assertIn("message sent", sent)
        self.assertIn("registered P", sent)
        # the digest lists the pending order and the promise
        out = self.run_("advance")
        self.assertIn("LEDGER", out)
        self.assertIn("promise to owner", out)
        led = self.run_("ledger")
        pid = next(i["id"] for i in json.loads((self.st / "agent_solo.json").read_text())["ledger"]["items"]
                   if i["kind"] == "promise")
        self.assertIn("closed", self.run_("ledger", "close", pid, "confirmed the fill"))
        self.assertNotIn(f"{pid} promise", self.run_("ledger"))
        self.assertTrue(led)

    def test_owner_messages_registered(self):
        self.run_("brief")
        for _ in range(40):
            out = self.run_("advance")
            if "owner message(s) registered" in out:
                break
        self.assertIn("owner message to triage", out)


if __name__ == "__main__":
    unittest.main()
