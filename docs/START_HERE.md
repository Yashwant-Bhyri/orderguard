# Start here: what is going on in this branch

For a person or agent inspecting the project. Written 4 December 2026.

**What we are building:** [`docs/ORDERGUARD.md`](ORDERGUARD.md). It wins over every other document. Older plans in `docs/vision/` are history.

| Look at | For |
|---|---|
| `docs/components/` | One folder per part: the founder's ideas, the evidence, the design |
| `python/orderguard_guard`, `orderguard_autonomy` | The order check, limits, shared cash: built and tested |
| `python/orderguard_memory` | New: the self-organising memory (`store.py`, `librarian.py`) and the chain of proof (`proof.py`) |
| `research/system_one/experiments/` | The tests behind every claim. Results are in `experiments/out/` |
| `research/system_one/components/` | Experiments by the agents researching drift, proof, time and memory. Unfinished |
| `research/system_one/lab/devin/` | Devin's work loop, its tasks, and its results waiting for review (`inbox/`) |

**Run the core tests** (608 pass): `PYTHONPATH=python python3.12 -m pytest -q python/tests/guard python/tests/mcp python/tests/autonomy python/tests/memory python/tests/test_autonomy_pathways.py`


## Try it
```bash
uv run --python 3.12 og-trade
```
Sets your limits, then runs a practice account (pretend money, live prices) that any MCP agent can connect to. Code: `python/orderguard_trade/`. Tested with GPT-6.2
trading Bitcoin on 4 Dec 2026. Not tested yet: US stocks while the market is open, and an outside broker. An agent that can run commands on the same computer could get around
the limits by editing files; keeping it out needs a separate user or machine.

## Honest state
- **Not working yet:** there is no engine or broker gateway, so nothing trades end to end. The memory and the chain of proof are not connected to orders.
- **The harness has not lowered failures:** 7.5 per run with it, 5.5 without, in our live test. Owners did hear bad news sooner.
- **Memory:** 20 of 20 questions on the account it was developed on (search alone 7). On one account it had never seen, 18 of 21 (search alone 14). A second unseen account is **void**: its tables were never built because a sign-in had expired, so its score means nothing.
- **Search as memory grows** (83 questions): all needed documents shown in 51 cases with one account's documents, 40 with nine accounts' (5.3 million tokens). With a model picking
  from the best 60, 63 and 50.
- **Chain of proof:** passes 23 edge cases it was built against. In 352 recorded orders we found none that was wrong because of an unproven claim, so its value is not shown yet.

**What would help most:** attack the designs in `docs/components/`, `python/orderguard_memory/`, and the way the experiments are scored.

Left out of this branch on purpose: training data, copies of outside benchmarks, hidden test answers, and raw simulation data.
