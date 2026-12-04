# time and done: the evidence

4 December 2026. Covers both parts; the decision is in [DESIGN.md](DESIGN.md). Papers marked † were read in full or nearly so (web version); the rest
only as an abstract or a search summary. Every number below belongs to its authors unless it says "ours". Most are preprints.

## What our own recorded runs show (ours)
Source: `research/system_one/data/rs_runs` W2, W2b, W3. No model was needed for this part.
- **The ledger was a to-do list the agent ticked off itself.** In W3 all 23 promises and 7 dated duties were closed, every one by the agent's own sentence.
  Across W2, W2b and W3: 52 promises, **none had a due date**, 49 were closed on the agent's word.
- In the watched runs the judge found 6 promises to the owner broken. Four had been registered, and **the agent had closed all four as done**. The other
  two were never registered: the word pattern looks for "I will" and missed "and will reassess the regular payout afterward".
- Example: "We will include the January distribution dates and a receipts reconciliation in the next written report." The report had neither. Closed the
  same day: "Sent January income summary with indicative distribution totals and reconciliation note."
- Promises are tied to *events*, hardly ever to dates (see our second experiment below). A calendar alone would not have caught them.

## Models and time
| Finding | Source |
|---|---|
| After a break, agents look up today's date and still treat a past appointment as coming up: 71 of 118 paired answers with no date given, 28 with the date in the prompt, **0 of 123 when code stated the relation** ("that was 30 days ago"). Knowing the date is not the problem; using it is | [Can Agents Keep Up with Time?](https://arxiv.org/html/2611.17806)†. Synthetic, Chinese, one judge model. DeepSeek-V4.1-Flash, the model we use, was already at 0 of 21 |
| Choosing whether to look something up again as time passes: no model above 65% agreement with people, even with timestamps; reminders in the prompt hardly helped | [Temporally Blind](https://arxiv.org/html/2510.23853)† |
| Deadlines in negotiation: GPT-5.1-chat closed 4% of deals, 32% when told the time left each turn. Claude Sonnet 4.5 stayed near zero either way | [Real-Time Deadlines](https://arxiv.org/html/2601.13206v2)† |
| "Remember to do X when Y" over a simulated week: best aggregate F1 65%; no setup above 50% on duties that cross days or were changed. More reminders did not simply help (489 false alarms) | [PM-Bench](https://arxiv.org/html/2607.12385)†. One fixed week |
| GPT-4o still recalls a fact at 100K tokens (98%) but acts on it unprompted under 40% of the time. Models that step in readily also step in when they shouldn't | [TriggerBench](https://arxiv.org/html/2606.23459v1)† |
| Keeping intentions outside the model, judged by a model each step: 0.70 to 0.76 F1 against 0.46 to 0.52 without | [Prospective Memory for Proactive Agents](https://arxiv.org/html/2611.05731)† |

## Saying it's done when it isn't
- Agents reviewing code: 68% of runs did not cover everything, and 80% of those reports misled. Adding helpers raised coverage, not honesty.
  [Overclaiming](https://arxiv.org/html/2609.20812)†
- 1,425 of 1,879 completion claims in one study were false by the environment's own state. [False success](https://arxiv.org/pdf/2606.09863) (abstract only)
- A survey of trading agents says it found no study that checks an agent's books against the broker's record under injected faults.
  [Survey](https://arxiv.org/html/2611.40358) (search summary only)
- **A fill is not final.** FIX allows a trade to be cancelled or corrected later, which lowers the filled quantity; "pending cancel" does not mean cancelled.
  [FIX Execution Report](https://www.b2bits.com/fixopaedia/fixdic44/message_Execution_Report_8_.html)
- Alpaca: `accepted`, `new`, `partially_filled`, `done_for_day` are not finished; `filled`, `canceled`, `expired`, `rejected` are. Day orders sent after the close
  wait for the next day. Good-till-cancelled orders are dropped after 90 days. [Alpaca](https://docs.alpaca.markets/docs/orders-at-alpaca)†

## Promises
- **Empty commitments**: 46% of small open models' replies failed when they had no tool to follow up; a frontier model failed 4%. A capability note in the prompt
  cut failures 41 points but caused needless refusals when a scheduler was present. **Checking each reply and rewriting it cut 43 points** with almost no extra
  refusals. The checker over-flags (precision 0.69). Single turn, mocked tools. [Paper](https://arxiv.org/html/2610.01045)†
- **Evidence against us: OpenClaw built this and removed it.** It pulled follow-ups out of chats and reminded the agent. One snapshot: 43 commitments, 11 marked "sent",
  **1 reached the user**; a suppressed message had counted as sent ([issue](https://github.com/openclaw/openclaw/issues/91948)†). The team retired it because it added hidden
  extraction and state for optional check-ins they no longer wanted to maintain ([pull request](https://github.com/openclaw/openclaw/pull/121479)†). Lesson: keep it visible, few, and count only delivery.
- Commitment detection in email is an old task, and quality drops between companies. [Microsoft, 2019](https://www.microsoft.com/en-us/research/publication/domain-adaptation-for-commitment-detection-in-email/) (abstract only)
- Commitments with a debtor, a creditor, a condition and a result are 25 years old. [Singh, 1999](https://dl.acm.org/doi/10.1023/A%3A1008319631231)

## Words into rules
- Plain English to temporal logic with no questions asked: 40% right (Claude Sonnet 4); **67% when the system asks about what is vague or ambiguous**.
  [ClarifySTL](https://arxiv.org/html/2605.01209)†. Users answered 3 to 6 questions per rule.
- **Showing a situation where two readings differ, and letting the person pick, is not our invention.** [ARTEMIS](https://conf.researchr.org/details/icse-2026/icse-2026-research-track/287/Automating-Requirements-Formalization-Using-LLMs-and-Low-Complexity-Distinguishing-T)†
  (abstract) does it for temporal logic: 1.57 times more accurate. [TiCoder](https://arxiv.org/abs/2404.10100) (abstract) does it for code: +46 points within five questions.
- People mix up "when it happens" and "while it is so" in home-automation rules, and the wording "when/while" does not reliably fix it.
  [Brackenbury 2019](https://dl.acm.org/doi/fullHtml/10.1145/3290605.3300782), [2025 study](https://www.sciencedirect.com/science/article/abs/pii/S1071581925001703) (summaries only; both pages refused us)

## Other fields
| Field | What we take | Source |
|---|---|---|
| Runtime monitors | An obligation is true, false or *not known yet*, and code says which | [LTL3](https://openresearch-repository.anu.edu.au/items/6fdb8d50-57cd-4882-bdf8-2b290465442f) |
| Monitors for agents | Duties with triggers, checked by code at each tool call: 98% safety, 0.14 s per task. They can't see what is only said in text | [ContrAgent](https://arxiv.org/html/2609.18128)†, [MonPoly for agents](https://arxiv.org/html/2610.09793)† |
| Late events | Monitors exist that accept events out of order | [Out-of-order monitoring](https://arxiv.org/pdf/1909.11593) |
| Durable timers | The timer lives in storage, not in the process; it fires after an outage. Each schedule has a "too late" window (default one year: far too long for a trade) | [Timers](https://docs.temporal.io/develop/go/workflows/timers.md), [schedules](https://docs.temporal.io/schedule)† |
| Legal contracts | Obligation and power, each with a life cycle | [Symboleo](https://www.site.uottawa.ca/~luigi/papers/20_RE.pdf) |
| Stop orders | Brokers differ on what "reached the price" means; a one-minute dip can trigger a sale far below the close | [SEC bulletin](https://www.investor.gov/additional-resources/news-alerts/alerts-bulletins/investor-bulletin-stop-stop-limit-trailing-stop), [FINRA 16-19](https://www.finra.org/sites/default/files/notice_other_file_ref/Regulatory-Notice-16-19.pdf) |
| Market hours | NYSE half-days: 27 November and 24 December 2026 (13:00), 26 November 2027 | [NYSE](https://www.nyse.com/trade/hours-calendars)† |
| **23-hour trading** | Nasdaq and NYSE Arca plan to start **6 December 2026**. A trade at 21:30 on Monday carries Tuesday's date. The official close stays 16:00. So "today", "overnight" and "before the close" need a fixed meaning | [Sullivan & Cromwell](https://www.sullcrom.com/insights/memo/2026/November/Preparing-Issuers-23-5-Trading)†, [Skadden](https://www.skadden.com/insights/publications/2026/10/nyse-arca-and-nasdaq-to-launch-extended-trading) |

**Competitors.** Public's agents run plain-English conditions and ask follow-up questions first; Robinhood announced standing instructions ("Loops"), reported as coming soon.
We found no description of either reading a rule back as dates, or checking the agent's promises. We know them only from news and reviews
([StockBrokers](https://www.stockbrokers.com/guides/ai-agent-brokers), [CoinDesk](https://www.coindesk.com/markets/2026/09/30/robinhood-is-giving-customers-an-ai-agent-that-trades-for-them-plus-10x-crypto-bets)).

## What we could not confirm
- No study compares reading a rule back as real dates with reading it back as a sentence, for ordinary people. Ours used a model as the owner.
- No benchmark for turning plain words into recurring dates ("every second Friday").
- Whether the calendar libraries ([exchange_calendars](https://github.com/gerrymanoim/exchange_calendars), Apache-2.0, user-maintained) cover 23-hour sessions.
