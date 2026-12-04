# Finance agents, broker/OMS order semantics, and compliance (as of Dec 2026)

Scope: open-source finance agents, broker and FIX order-state models, OMS reconciliation, and investment-manager compliance. Items marked **[unverified]** were not confirmed from a primary source in this pass. Items marked **[older]** predate 2025. Several planned searches (Qlib/RD-Agent, FinRobot, FinAgent, FinGPT, OpenBB, Alpaca and IBKR MCP servers, FinSearchComp, drop-copy and breach-register sources) were not completed because the search quota ran out. They are listed under Gaps.

## 1. Finance agent projects

### Takeaway
Research agents mostly reason over prices and news and keep memory as text or ranked events. None of the ones checked verify the agent's claimed order or position state against a broker. Risk control is a role in the prompt, not an enforced limit. AI-Trader's paper reports that most agents managed risk poorly.

### Cited findings
- TradingAgents (multi-agent firm: analysts, researchers, trader, risk team, portfolio manager) — has a risk team that checks exposure and reports to the portfolio manager — [arXiv 2412.20138](https://arxiv.org/pdf/2412.20138); project repo [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents). Memory is a decision log appended to a markdown file, per third-party README mirrors (version details differ) — [mirror example](https://github.com/wsbm393/tradingagents); **[unverified]** against the official repo. Licence **[unverified]**; check the LICENSE file in the official repo.
- FinMem — three modules: profiling (character and risk tolerance), layered memory, and decision. Memory ranks events by a linear combination of recency, relevance and importance. An access counter promotes events to deeper layers, and less relevant events fade — [arXiv 2311.13743](https://arxiv.org/pdf/2311.13743.pdf); [AAAI workshop version](https://ojs.aaai.org/index.php/AAAI-SS/article/view/31290). Training does not trade; only testing produces actions (same paper). Results are the authors' own. [older, 2023–24]
- FinMem's layered memory is reused by InvestorBench — [arXiv 2412.18174](https://arxiv.org/pdf/2412.18174).
- virattt/ai-hedge-fund — the README says the system does not make real trades and is a proof-of-concept for research. A risk-manager agent calculates risk metrics and sets position limits — [GitHub repo](https://github.com/virattt/ai-hedge-fund) (fetched via search mirror; **[unverified]** directly). Licence reported as MIT by several mirrors — [repo](https://github.com/virattt/ai-hedge-fund); **[unverified]** against the LICENSE file. A newer aihf 2.5.0 release reorganises around "mandates" and "alpha models"; its layout is **[unverified]**.
- AI-Trader (HKU, arXiv 2512.10971, submitted 1 Dec 2025) — a live, automated benchmark over US stocks, A-shares and crypto. Six LLMs; "most agents exhibiting poor returns and weak risk management"; "risk control capability determines cross-market robustness" — [arXiv 2512.10971](https://arxiv.org/abs/2512.10971). Code: [HKUDS/AI-Trader](https://github.com/HKUDS/AI-Trader) (per the paper).
- StockBench (Tsinghua/BUPT, arXiv 2510.02209, v2 March 2026) — daily back-trading on DJIA stocks. Each day the agent reviews holdings, prior actions and news, then picks increase/decrease/hold per stock. Performance of almost all agents declined as tradable stocks went from 5 to 30. Static financial QA scores did not carry over to trading — [arXiv 2510.02209](https://arxiv.org/abs/2510.02209); [project page](https://stockbench.github.io). Code: [ChenYXxxx/stockbench](https://github.com/ChenYXxxx/stockbench) (per search results).
- Related live benchmarks: "When Agents Trade" [arXiv 2510.11695](https://arxiv.org/pdf/2510.11695); LiveTradeBench [arXiv 2511.03628](https://www.arxiv.org/pdf/2511.03628).

### Inferences
- Memory in these projects is for recall of market views. None store a typed ledger of orders, fills, cash obligations or breaches. That is the gap our harness must fill.
- Holdings tracking in StockBench is the agent's own record, not broker state. A harness that trusts that record would reproduce the "reported as executed while pending" failure.
- Risk in ai-hedge-fund and TradingAgents is advisory text or limits the model reads. No hard pre-trade gate is described in the sources read.

### Gaps
- Could not check any project's risk code path or whether it reconciles with a broker. Qlib, RD-Agent, FinRobot, FinAgent, FinGPT, OpenBB, Alpaca/IBKR MCP servers and FinSearchComp are not covered.
- No 2025–26 robo-advisor-agent project was found in this pass.

## 2. Broker and OMS order-state semantics

### Takeaway
Each broker has its own status enum, and some statuses are transient (pending, presubmitted, held). Status pushes can repeat and may not be ordered. Fills should be tracked separately from order status. A harness should use a state machine keyed on order id, with idempotent events and periodic polling as the source of truth.

### Cited findings — Alpaca
- Order changes are pushed on the `trade_updates` WebSocket stream (wss://paper-api.alpaca.markets/stream for paper). Alpaca calls streaming "the recommended method of maintaining order state" — [Websocket streaming](https://docs.alpaca.markets/docs/websocket-streaming); [Orders at Alpaca](https://alpaca.markets/docs/trading/orders).
- Statuses in the Alpaca orders doc: `new`, `partially_filled`, `filled`, `done_for_day`, `canceled`, `expired`, `replaced`, `pending_cancel`, `pending_replace` (cancel requests rejected in this state), `accepted`, `pending_new`, `accepted_for_bidding`, `stopped`, `rejected`, `suspended`, `calculated`. `filled`, `canceled`, `expired`, `rejected` are final — [Orders at Alpaca](https://docs.alpaca.markets/docs/orders-at-alpaca). The doc does not say which statuses the stream emits, nor whether a replace creates a new order id. **[unverified]** for both.
- Replace is `PATCH /v2/orders`. Bracket/OCO support limit and stop price; OTO orders cannot be replaced; notional orders cannot be replaced — same doc.
- Community Rust client lists `pending_cancel`, `replaced`, `order_replace_rejected` — [apca](https://docs.rs/crate/apca/latest/source/src/api/v2/updates.rs) (third-party).

### Cited findings — Futu OpenAPI (OpenD)
- Order status is pushed by OpenD to a callback after you subscribe to transaction push — [Orders Push Callback](https://openapi.futunn.com/futu-api-doc/en/trade/update-order.html); [Subscribe to Transaction Push](https://openapi.futunn.com/futu-api-doc/en/trade/sub-acc-push.html).
- Push payload includes `order_status`, `order_id`, `qty`, `dealt_qty`, `dealt_avg_price`, `last_err_msg`, `updated_time` — same page.
- Fills come through a separate Deals Push Callback, which the docs say works only for live trading, not paper — [Deals Push Callback](https://openapi.futunn.com/futu-api-doc/en/trade/update-order-fill.html). This matters: paper-account fills may need polling. **[unverified]** whether paper orders get status pushes.
- Not found: the `order_status` enum values (linked to a separate Trading Definitions page, not retrieved), duplicate-push behaviour, and reconnect or resubscribe behaviour. Gap.

### Cited findings — IBKR TWS API
- Statuses: `PendingSubmit`, `PreSubmitted`, `Submitted`, `Filled`, `Inactive`, `PendingCancel`, `PreCancelled`, `Cancelled`, `WarnState`. `PreSubmitted` has two meanings: a simulated order accepted but not triggered, or a native order accepted by the exchange but awaiting trigger — [Understanding order status message](https://www.interactivebrokers.com/docs/tws-api/doc/order-management/order-status/understanding-order-status-message.md).
- `PendingCancel` means the cancel was requested but not confirmed. The docs say `orderStatus` callbacks often repeat, so handlers must be idempotent — same page.
- Filled and cancelled orders cannot be retrieved through the open-orders request — same page. [older-stable]

### Cited findings — FIX
- `OrdStatus` (tag 39) is the order's current state. Venues use a common core with differences: 0 New, 1 Partially Filled, 2 Filled, 3 Done for Day, 4 Canceled, 8 Rejected, 5 Replaced (Coinbase labels 5 "Modify"), 6 Pending Cancel, A Pending New, C Expired — [Coinbase code sets](https://docs.cdp.coinbase.com/derivatives/fix/code-sets); [Kraken Prime ER](https://docs.kraken.com/api/docs/prime-api/fix/er-fix); [BitGo](https://developers.bitgo.com/reference/tradefixtradingexecutionreport).
- Bybit's UTA keeps amended orders at 0 New; no Replaced value — [Bybit FIX ER](https://bybit-exchange.github.io/docs/fix-api/execution-report).
- BitGo: use OrdStatus together with LeavesQty (151) to decide whether an order is terminal, because a canceled report can still show open quantity — [BitGo](https://developers.bitgo.com/reference/tradefixtradingexecutionreport).
- A counterparty rejected 39=5 as out of bounds on FIX 4.4 — [FIX forum](https://forum.fixtrading.org/t/39-5-rejection/12884). [older]
- The FIX Trading "Order State Changes" page (precedence rule: the highest-precedence state is reported when an order is in more than one) was not retrievable (404). The precedence claim comes from a search snippet only — **[unverified]**: [fixtrading.org/?p=55656](https://www.fixtrading.org/?p=55656).
- Standard FIX ExecType and OrdStatus values for `E` (Pending Replace) were not confirmed in this pass.

### Cited findings — OMS reconciliation (practitioner sources only)
- Position reconciliation is usually daily: custodian end-of-day file against the PMS/OMS position ledger. One guide treats it as zero-tolerance, including fractional DRIP differences; transaction recon is typically T+1. Cash breaks are often timing (trade T, settle T+1) — [Skills marketplace reconciliation guide](https://skills.sh/joellewis/finance_skills/reconciliation). **[unverified]** The figures come from a mirrored vendor-style page, not a standard. Check against a firm procedure before use.
- End-of-day snapshots can miss trades opened and closed the same day — [DTCC podcast](https://dtcc.com/podcasts/2023/april/12/the-rise-of-reconciliation-requirements).
- Firms define a tolerance threshold so that a reportable break is set in advance — same guide (unverified).
- Not found: a primary reference for drop-copy handling and trade-break workflow. Gap.

### Inferences
- The agent harness should not infer state from its own actions. It should store an order record with a broker id and status, move between states only on broker events, and treat `PendingCancel`, `PreSubmitted`, `pending_replace` and `pending_new` as non-final.
- Fill quantities should be summed from fill events, not from a status string. The harness should check `LeavesQty`-style fields (FIX 151) against `cum + leaves = ordered`.
- Because paper fill pushes may be missing (Futu), the harness needs a polling reconciler as the authority.

## 3. Compliance practice for investment managers

### Takeaway
US and EU rules require written procedures, an annual review that tests effectiveness, and records of supervision. Passive versus active breach handling and client notice are not covered in the sources found. Those are gaps.

### Cited findings
- FINRA Rule 3110 requires a supervisory system and written procedures for reviewing incoming and outgoing written communications — [FINRA 3110](https://www.finra.org/rules-guidance/rulebooks/finra-rules/3110). [current]
- FINRA Rule 2210 sorts communications into correspondence, retail and institutional categories. Institutional communications can be distributed without prior principal approval under written procedures — [FINRA 2210](https://www.finra.org/finramanual/rules/r2210/); [2210 FAQ](https://www.finra.org/rules-guidance/guidance/faqs/advertising-regulation). FINRA has proposed a risk-based replacement for advance approval; this is a proposal, not an adopted rule — [NSCP comment letter, 10 Sep 2026](https://www.finra.org/sites/default/files/NoticeComment/NSCP_26-14_9.10.26.pdf). [proposal]
- SEC Rule 206(4)-7 requires an annual review of compliance policies for adequacy and effectiveness. Rule 204-2 requires records of that review — [SEC examiner guidance on annual reviews](https://www.sec.gov/info/cco/ann_review_oversight.htm). A Division of Examinations risk alert of 14 Sep 2026 found advisers that treated training or attestations as the annual review, and non-compliance found during reviews that was neither fixed nor recorded — [SEC risk alert (Sep 2026)](https://www.sec.gov/files/examinations-observations-regarding-investment-adviser-annual-compliance-review-091426.pdf); [Kroll summary](https://www.kroll.com/en/publications/financial-compliance-regulation/sec-risk-alert-investment-adviser-annual-compliance-reviews). The 2026 alert's full text was not read; the findings come from the search summary, so treat them as **[unverified]** in detail.
- MiFID II best execution is Article 27, with RTS 28 execution-quality reports (annual). The search query's "Article 25" was wrong; Article 25 covers suitability — [ESMA Q&A on investor protection](https://www.esma.europa.eu/sites/default/files/library/esma35-43-349_mifid_ii_qas_on_investor_protection_topics.pdf); [ESMA best-execution reports review (2022)](https://www.dirittobancario.it/wp-content/uploads/2022/05/ESMA-final-report-review-of-MiFID-II-framework-on-best-execution-reports.pdf). Whether the newer RTS removes execution-quality reports is **[unverified]**: [Deloitte note](https://www.deloitte.com/lu/en/our-thinking/future-of-advice/impacts-of-mifid-iii-rts).
- Order and transaction records: MiFID II Art. 16(6)–(7) and Delegated Regulation 2017/565 Arts. 69–70 — cited from a legislation annex snippet; **[unverified]** text: [legislation.gov.uk annex](https://legislation.gov.uk/eur/2017/565/annexes/2020-01-31).
- Not found: a primary source on passive versus active investment-guideline breaches, breach registers, or client breach notification. Gap.

### Inferences
- The regulators' test is effectiveness and evidence, not a checklist. A harness should log each check, its input state, and its outcome, so an annual review can be shown from records.
- Communications records are likely to cover agent-to-client messages. Any message that reports an order status must carry the broker-confirmed state and a timestamp.

## What we should reuse or copy, ranked

1. **Order state machine keyed on broker order id, with explicit non-final states.** Copy the Alpaca and IBKR lists. Treat `pending_*`, `PreSubmitted`, `PendingCancel` and `held` as non-final. Only broker events move an order forward. Source: sections 2 above.
2. **Idempotent event handling plus a polling reconciler as authority.** IBKR documents repeated statuses; Futu paper fills may not push. Reconcile open orders and positions from the broker on a schedule and on reconnect.
3. **Fill ledger separate from order status.** Sum fills by execution id; check cumulative plus leaves against ordered quantity. Source: FIX LeavesQty note (BitGo).
4. **Daily position reconciliation with tolerance thresholds and a break register.** Compare the agent's holdings and cash ledger to broker positions; log each break with an owner and resolution. Source: practitioner guide (unverified details), DTCC point on intraday trades.
5. **Pre-trade limit check against broker-confirmed state, not the agent's record.** Limits such as position size and cash must use reconciled state. Source: ai-hedge-fund risk role (unverified) and AI-Trader's finding that risk control determines robustness.
6. **Annual-review-ready compliance log.** Record every check, input and outcome, plus the review's findings and fixes. Source: SEC Rule 206(4)-7 guidance and Sep 2026 alert.
7. **Memory as ranked, typed events with promotion.** FinMem's recency/relevance/importance scoring is reusable for market notes. Keep order, fill and obligation records out of this memory; store them in the ledger. Source: FinMem.
8. **Dated cash-obligation calendar with T+1 settlement awareness.** Source: T+1 settlement timing noted in the reconciliation guide (unverified); model as a typed obligation.

Caveats on this ranking: items 4 and 8 rest on practitioner sources. Item 7 rests on a 2023 paper's own results. Everything with **[unverified]** should be checked before it goes into a design document.
