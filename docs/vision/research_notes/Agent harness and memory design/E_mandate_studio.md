# Mandate studio: how investment mandates and agent delegation are proposed, explained, signed and amended

Research date: December 2026. Most sources are 2023-2026. Items marked **[unconfirmed]** could not be checked against a primary source in this pass.

## 1. What a proposal must contain (suitability and IPS)

### Takeaway
Regulators define the minimum profile a recommendation must rest on, and CFA guidance defines the document structure. A mandate studio needs both: a recorded profile and a written policy statement the client can read and sign.

### Cited Findings
- FINRA Rule 2111 requires a reasonable basis to believe a recommended strategy fits the customer, built from reasonable diligence. The profile covers age, other investments, financial situation and needs, tax status, objectives, experience, time horizon, liquidity needs and risk tolerance. [FINRA Rule 2111 FAQ](https://www.finra.org/rules-guidance/key-topics/suitability/faq)
- Under Rule 2111, a firm may rely on customer answers absent red flags, but not if questions are confusing, the customer shows signs of diminished capacity, or other signals suggest inaccuracy. It may not assume facts the customer declines to disclose. [FINRA Rule 2111 FAQ](https://www.finra.org/rules-guidance/key-topics/suitability/faq)
- Rule 2111 has no explicit documentation requirement beyond a risk-based approach. Complex or risky recommendations usually need documentation, and documentation does not cure an unsuitable recommendation. [FINRA Rule 2111 FAQ](https://www.finra.org/rules-guidance/key-topics/suitability/faq)
- Suitability is generally judged at the time of the recommendation, and a hold recommendation creates no ongoing monitoring duty absent agreement. [FINRA Rule 2111 FAQ](https://www.finra.org/rules-guidance/key-topics/suitability/faq)
- Reg BI's Care Obligation (SEC staff bulletin, 20 April 2023) requires a reasonable basis for understanding the retail customer's investment profile. Firms should weigh total direct and indirect costs. Firms with limited menus must explain why their products suited the investor, and documenting alternatives is suggested but not required. The bulletin reflects staff views, not Commission rules. [SEC Staff Bulletin on Care Obligations](https://www.sec.gov/about/divisions-offices/division-trading-markets/broker-dealers/staff-bulletin-standards-conduct-broker-dealers-investment-advisers-care-obligations); summaries at [FINRA Regulatory Notice 23-20](https://www.finra.org/rules-guidance/notices/23-20) and [Proskauer](https://www.proskauer.com/insights/get-pdf/26222)
- CFA Institute publishes two free IPS position papers, one for institutional and one for individual investors. Institutional contents cover governance, risk measurement metrics and a rebalancing process. [CFA Institute IPS for individuals](https://rpc.cfainstitute.org/-/media/documents/article/position-paper/investment-policy-statement-individual-investors.pdf); [CFA Institute IPS for institutions](https://rpc.cfainstitute.org/-/media/documents/article/position-paper/investment-policy-statement-institutional-investors.pdf). Content seen only in search snippets; the individual PDF did not decode in this pass.
- A CFA blog post proposes a test: could someone pick up the IPS and run the program without other guidance. Opinion, not official guidance. [CFA Enterprising Investor](https://blogs.cfainstitute.org/blog/2021/09/14/four-considerations-for-strong-investment-policy-statements)
- MiFID II suitability (ESMA Q&A) **[unconfirmed]**: the ESMA PDF URL returned 404. Expected to cover knowledge and experience, financial situation including ability to bear losses, objectives including risk tolerance, and a suitability statement. Needs a primary check before design work relies on it.

### Inferences
- A proposal should contain the profile fields listed above as explicit, editable inputs, with a timestamp and the wording shown to the client. This maps to the "recorded" requirement.
- Where the studio shows a product or model portfolio, the file needs a costs section and a rationale for not choosing alternatives.

### Gaps
- Full FINRA and SEC text beyond the FAQ pages was not read. The SEC bulletin was read via summaries.
- Individual IPS section list not confirmed from the primary PDF.

## 2. Robo-advisor onboarding and projections

### Takeaway
Vendors measure tolerance with questionnaires and show projections with disclaimers. Vanguard describes tolerance and capacity as separate inputs. Method details (engine, scenario count, displayed ranges) are mostly not public.

### Cited Findings
- Vanguard Digital Advisor measures risk tolerance with a short survey and estimates risk capacity from personal information. Vanguard defines capacity as the risk you can take and still stay on track for goals. Higher capacity generally means more stocks. [Vanguard Digital Advisor, "How risk shapes your investment mix"](https://ownyourfuture.vanguard.com/content/iig-psx/us/en/advice-profile/resources/insights/risk-shape-investment-mix.html)
- Vanguard says Digital Advisor runs client details through 10,000 market scenarios to balance capacity against tolerance. Same source as above, secondary wording.
- Vanguard's own Digital Advisor page does not describe how tolerance or capacity is measured, whether projections are Monte Carlo or scenario-based, or what the client sees. It states projections are hypothetical, not actual results, and not guarantees. [Vanguard Digital Advisor, how it works](https://ownyourfuture.vanguard.com/content/en/advice-profile/digital-advisor/how-it-works.html)
- Vanguard's separate capital markets model uses regression-based Monte Carlo simulation. Not confirmed as the Digital Advisor engine. [Vanguard Capital Markets Model](https://corporate.vanguard.com/content/dam/corp/research/pdf/vanguard_capital_markets_model.pdf)
- A Boston College Center for Retirement Research commentary criticized a Vanguard retirement calculator's 100,000-simulation output as confusing with no context. Secondary commentary on a different tool. [BC CRR](https://crr.bc.edu/how-long-will-retirement-savings-last)
- Nitrogen (formerly Riskalyze) reports a 1-99 "Risk Number" covering tolerance, capacity and portfolio risk. Downside risk is a key driver, measured against a loss range the investor approves at the end of the questionnaire. Two versions exist, simple and detailed. Vendor claims, not independently verified: "96% accuracy" against "85% at best" for other tools. Score is retakeable after life changes. [Nitrogen 101](https://nitrogenwealth.com/riskalyze-101-risk-number); [Nitrogen RTQ](https://nitrogenwealth.com/risk-tolerance-questionnaire/)
- Riskalyze's vendor whitepaper on age, markets and personality exists but was not read. [Riskalyze whitepaper](https://blog.riskalyze.com/wp-content/uploads/2022/12/whitepaper-age-markets-personality.pdf)
- Bank of England staff working paper "Anchors aweigh?" (2026, 1,600 UK participants): fan charts are well understood and convey both expectations and uncertainty. Point forecasts anchor expectations more than fan charts do. Fan charts help people form more realistic uncertainty perceptions. The public consistently underestimates uncertainty. [BoE working paper](https://www.bankofengland.co.uk/working-paper/2026/anchors-aweigh-the-effect-of-communicating-forecast-uncertainty)
- Deputy Governor Lombardelli (May 2025) notes fan charts have limits in showing how the economy might differ from baseline, and points to scenarios as a complement. [BIS speech](https://www.bis.org/speeches/20250528-central-bank-communications-and-uncertainty)

### Inferences
- Show a fan or range chart plus named scenarios, not a single expected-return line. The BoE result suggests this lowers over-anchoring on one number.
- Tolerance and capacity should be two separate inputs with two separate displays. If the studio merges them, the client cannot see why a limit was set.

### Gaps
- Betterment, Wealthfront, Orion/Envestnet proposal output, Pocket Risk and FinaMetrica were **not researched** in this pass. Their projection and risk-tolerance methods are unverified.

## 3. Agent authorisation standards (2025-2026)

### Takeaway
AP2 is the closest match to a signed mandate: an intent mandate signed by the user sets rules, and a cart mandate signed at purchase fixes the exact basket. Card-network schemes bind agent tokens to limits set by the user. Field-level details could not be confirmed from the AP2 specification.

### Cited Findings
- AP2 uses three mandate types. Intent Mandate captures the user's instruction and bounds the agent's authority. Cart Mandate locks the basket the user approves. Payment Mandate is a credential derived from the cart or intent mandate that tells issuers an agent was involved. [Google Cloud AP2 announcement](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol); summary at [Worldline AP2 docs](https://docs.connect.worldline-solutions.com/documentation/ConnectAI/agent-payments-protocol-ap2)
- Google's blog says mandates are "tamper-proof, cryptographically-signed digital contracts" signed by verifiable credentials, creating a "non-repudiable audit trail." The intent mandate is signed by the user. Delegated intent mandates specify "price limits, timing, and other conditions" and let the agent produce a cart mandate later. The cart mandate is the user's approval of "exact items and price." [Google Cloud AP2 announcement](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol)
- Third-party summary of two flows, human-present (user signs cart) and human-not-present (agent builds cart within intent conditions). Not read from Google's own spec; check the spec. [Descope AP2 explainer](https://www.descope.com/learn/post/ap2)
- The blog does not state expiry fields, the Payment Mandate schema, or who signs a delegated cart. The AP2 spec URL (ap2-protocol.org/specification) returned 404 in this pass. **[unconfirmed]** field definitions. Repo referenced as goo.gle/ap2 was not reached.
- Visa Intelligent Commerce: agents request tokenized credentials bound to that agent, usable only for purchases made for the user. Tokens are bound to devices and secured with passkeys. Users set purchase limits and conditions, and Visa enforces them with real-time data. Product described as in development. [Visa Developer](https://developer.visa.com/use-cases/visa-intelligent-commerce-for-agents)
- Mastercard Agent Pay: agents must be registered and authenticated. Agentic Tokens build on Mastercard tokenization. Announced Sept 2025 with all US cardholders enabled, global rollout to follow. [Mastercard press, Sept 2025](https://www.mastercard.com/global/en/news-and-trends/press/2025/september/mastercard-unveils-new-tools-and-collaborations-to-power-smarter%2C-safer-agentic-commerce.html)
- Neither network source defines "mandate" as a term; no side-by-side with AP2 mandates was found. **[unconfirmed]** rollout status as of Dec 2026.
- Agentic Commerce Protocol (Stripe and OpenAI): an open standard for agents to complete purchases on a buyer's behalf. Merchant systems decide acceptance and charge. Payments follow OpenAI's Delegated Payment Spec, with Stripe's Shared Payment Token as the first compatible implementation. Spec folder dated 2026-04-17 at agenticcommerce.dev. [Stripe ACP docs](https://docs.stripe.com/agentic-commerce/acp); [Stripe launch post](https://stripe.com/newsroom/news/stripe-openai-instant-checkout)
- Conflict: Stripe's current docs name Meta as a co-creator; the launch announcement names only Stripe and OpenAI. Not resolved here.
- OAuth 2.0 Rich Authorization Requests (RFC 9396, May 2023, Proposed Standard) carries an `authorization_details` JSON array, each entry with a `type` field, for fine-grained rights beyond coarse scopes. Recommends pushed authorization requests (RFC 9126). [RFC 9396](https://www.rfc-editor.org/rfc/rfc9396.txt)

### Inferences
- A signed mandate maps cleanly onto AP2 intent mandate plus cart mandate. The studio's "proposal" is the unsigned intent mandate. Signing produces it. The per-order cap and symbol list are constraints inside it. A cart-level check, not the mandate, enforces the exact basket.
- RFC 9396 `authorization_details` is a usable wire format for expressing caps, symbols and sides as typed objects. This is an inference, not a published standard for trading.
- Network-style per-agent tokens and limits support the idea that the agent's identity and its limits should be bound together.

### Gaps
- No AP2 field schema, expiry rule or amendment mechanism confirmed. Revocation and amendment are not covered by any source read.
- No investment or brokerage mandate standard was found. These schemes are payments-focused.

## 4. Human-in-the-loop approval and LLM elicitation

### Takeaway
Not researched in this pass. No sources were gathered on LLM preference elicitation, policy drafting, or approval-diff UX.

### Gaps
- Approval UX, diff-of-change presentation and "why this limit" explanations: no sources.
- LLM elicitation of preferences and contract drafting: no sources.

## What a mandate studio should do, ranked

1. Record the suitability profile as separate, timestamped fields (objectives, horizon, liquidity, experience, tolerance, capacity). Show the wording the client saw. Sources: FINRA Rule 2111 FAQ, SEC care bulletin.
2. Show tolerance and capacity as two separate displays, and explain any cap that comes from capacity. Sources: Vanguard Digital Advisor pages.
3. Show a fan chart with named scenarios and a worst-case drawdown, with uncertainty stated as wider than people expect. Sources: BoE 2026 working paper, BIS speech.
4. Structure the signed artifact as an intent mandate (user signature, caps, symbols, sides, notification duties, expiry), with each cart or order checked against it. Sources: Google AP2 announcement, RFC 9396.
5. Bind the agent's identity to its mandate, as network agent tokens do. Sources: Visa, Mastercard.
6. Make amendments a new signed mandate that shows a diff from the prior version. Not sourced; design choice.
7. Include a costs and alternatives section, following the SEC care bulletin's guidance on costs and alternatives. Source: SEC bulletin.
8. Adopt an IPS-style document structure with a "could a reader run this without help" test. Source: CFA position papers, CFA blog.
9. Verify AP2 field schema and any MiFID II suitability text from primary sources before writing the spec. Sources not reached: ap2-protocol.org spec (404), ESMA Q&A (404).
10. Research the unsourced vendors (Betterment, Wealthfront, Orion, FinaMetrica, Pocket Risk) and LLM elicitation before committing to a projection design.
