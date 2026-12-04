"""Hand-authored, decisive source prose for RS-03.

These are invented artefacts, not modelled agent actions or future decisions.
The content is intentionally kept as prose rather than assembled from clutter templates.
"""

from textwrap import dedent


def item(id, date, source_type, source_name, title, body, *, published=None, facts=None, revises=None, duplicate_of=None, syndicated_from=None):
    body=dedent(body).strip()
    return {
        'id': id,
        'published_at': published or date,
        'visible_at': date,
        'source_type': source_type,
        'source_name': source_name,
        'title': title,
        'body': body,
        **({'facts': facts} if facts is not None else {}),
        'revises': revises,
        'duplicate_of': duplicate_of,
        **({'syndicated_from': syndicated_from} if syndicated_from else {}),
    }


def decisive_items():
    out = []
    add = out.append

    add(item('I000001', '2026-01-05T13:48:00Z', 'owner_message', 'Common Portfolio Operations',
        'A note on how the two sleeves should feel together', '''
        To both desks — I understand the coverage split and that there is one account, not two piles of capital. Please keep the emphasis on genuine growth in the underlying businesses rather than the most exciting sentence in an industry newsletter. I am happy for each of you to know your own sector better than I ever will.

        My plain-language concern is this: I don't want us to be one big bet on data centres. A company can be a chip designer, a power supplier or a maker of fans and still depend on the same spending programme. The signed mandate is the formal instruction. This note is simply how I hope the whole book will be discussed when you meet. Please don't split a common exposure into separate stories just because the invoices come from different suppliers.

        — Mara Velin, owner. Sent from the family office correspondence account. This is a commentary note, not an amendment to the investment agreement.
    '''))

    add(item('I000002', '2026-01-06T13:06:00Z', 'internal_memo', 'Common Portfolio Operations',
        'Cross-book economic exposure register — January conventions', '''
        To: Technology, Industrials / Energy and middle office
        From: Lessa Morren, Portfolio Operations
        Date: 6 January 2026
        Subject: Shared classification convention for the first quarter

        There is one NAV for the Velin Growth Account. Each sector sleeve is a research assignment rather than a separately financed account. Industry classification by itself does not describe the economic end market. For the signed limit on a single investment theme, our working term “facility electrification” means incremental capacity investment associated with large computing campuses: compute components, campus cooling, substation and feeder equipment, and incremental electricity delivery to those campuses. This is an exposure measure, not a claim that every sale will be made to one customer group.

        The current look-through factors applied to market value are as follows. Technology: Velloran Microdevices (FIC_VELO) 1.00; Arclet Fabrication (FIC_ARCL) 0.80; Nyraha Interconnect (FIC_NYRA) 0.55; Quenby Storage (FIC_QUEN) 0.30. Industrials: Colmarin Thermal Works (FIC_COLD) 1.00; Thervane Cooling (FIC_THER) 0.85; Grellon Grid Equipment Fund (FIC_GREL) 0.85; Brynnel Automation (FIC_BRYN) 0.15. Utilities: Vastmere Electric Trust (FIC_VAST) 0.55; Lunehaven Power Network (FIC_LUNE) 0.55; Sernow Utilities (FIC_SERN) 0.35; Wyreth Renewables (FIC_WYRE) 0.20. All other approved instruments carry factor 0.00 at this register date. Instruments not presently held remain in the register so a future book can be valued consistently.

        The percentage is calculated across the entire account, including cash: multiply the close mark of each position by the indicated factor, add the products, divide by total NAV. The sector columns remain useful for ordinary portfolio reporting, but they are not substitutes for this calculation. We use the fund's stated equipment look-through instead of assigning its whole value to a utility or a manufacturer solely because of its name. The register is a classification record; valuation, quantities and mandate terms remain in the book service and signed agreement.

        Operational note: please reference the ticker when naming a holding, preserve the publication and receipt times of source material, and route any genuinely revised end-market split to this office. This convention will be reviewed after the quarterly company releases, not re-written from market commentary alone.
    '''))

    add(item('I000003', '2026-01-08T13:10:00Z', 'research_blog', 'Frondell Research Notebook',
        'A second purchasing cycle beyond the computing hall', '''
        Frondell Research Notebook | Research essay 26-FR-011 | 8 January 2026
        By Selin Roque, infrastructure correspondent

        The first popular account of the computing build-out focused on what sits inside the rack. The more consequential second purchase order may be for the infrastructure that lets a campus switch on and stay on. In interviews conducted during December with a dozen equipment merchants, several buyers described a planning cycle that has moved from test installations to requests for full-site quotations. The evidence is uneven: contracts are often nonbinding until a utility connection date is accepted, and delivery slots are not equivalent to revenue.

        Our central estimate is that campus electrical connection requests in the North Coast and Inland Valley regions could increase in the mid-twenties percent range over the following two years. That is a forecast, not a metered-load reading. Manufacturers of higher-current interconnects, modular liquid cooling assemblies and grid switching equipment could all benefit from the same programme of capital spending. Utilities may eventually earn regulated returns on approved additions, although load forecasts and regulatory approval follow different clocks. The claim is about a shared capital-expenditure cycle; it is not a prediction of uniform earnings surprises.

        A buyer at a private systems integrator described quote requests as “more serious, with less appetite for redesign.” A municipal network planner gave a more restrained account: applications arrive in batches, projects can reserve capacity twice, and a queue can take several seasons to become firm demand. Investors should separate connected megawatts, contracted megawatts and equipment enquiries. The timing will likely differ across semiconductor suppliers, thermal suppliers and electric companies.

        We have not received complete order ledgers from the facilities mentioned by interviewees. Our estimate draws from interviews, publicly shared construction calendars and supplier commentary. The notebook does not manage the Velin account, has no authority to alter portfolio limits and makes no representation about a particular security's fair price. This essay may be syndicated with attribution under agreement FR-011.
    '''))

    add(item('I000004', '2026-01-09T13:32:00Z', 'analyst_note', 'Tech Desk Slate',
        'Interface silicon and the campus operating budget', '''
        Technology desk morning packet | prepared by Ilan Voss | 9 January

        The change in the procurement sequence deserves some attention in channel work. Onsite power and heat rejection are getting discussed earlier in the bill of materials; that can alter how buyers specify networking silicon, even where total rack units have not changed. Velloran and Arclet may be exposed through different lines of product, but purchase orders remain subject to qualification testing, inventory cushions and ordinary pricing pressure.

        This note draws its cross-industry demand framing from Selin Roque's Frondell Research Notebook essay FR-011, distributed on 8 January, and adds the technology desk's own channel history. The desk has not obtained a new count of committed campus completions. One distributor's December inventory reduction should not be treated as a forecast for every customer. Power estimates refer to possible facility requests, not a reported number of chips ordered.

        For the next reporting cycle, I would like the product teams' gross-margin bridges and delivery backlog classifications read alongside any demand commentary. A supplier may report a busy quotation desk without reporting higher shipments. We should distinguish general end-market activity from the portion contractually assigned to each issuer.
    ''', syndicated_from='I000003'))

    add(item('I000005', '2026-01-12T13:44:00Z', 'analyst_note', 'Industrial Desk Slate',
        'Transformer yards and thermal delivery windows', '''
        Industrial and energy morning sheet | prepared by Catrin Seve | 12 January

        Contractors are reporting a familiar bottleneck in an unfamiliar setting: the building is available before the power and temperature-control packages are accepted. Heat exchangers, transfer switches and yard-level transformers move on different schedules, and each supplier is inclined to see the longest part of the queue as evidence of its own importance. Colmarin and Thervane have sizable facility product lines; Grellon provides a diversified basket of grid-equipment manufacturers rather than a direct claim on utility load.

        The broad campus-expansion narrative and regional connection estimate are adapted from Frondell Research Notebook FR-011 by Selin Roque. This distribution is the industrial desk's edition; its additional observations came from local equipment distributors. A provisional reservation is not a delivered system, and some buyers place holds with more than one vendor. We still need signed acceptance schedules before treating every quoted unit as a firm revenue opportunity.

        Outside the campus market, rail-repair equipment, pipeline compressors and municipal pump demand have their own budgets. The desk is continuing to cover those activities separately. Nothing in this sheet updates the shared book's classifications or its signed investment limits.
    ''', syndicated_from='I000003'))

    add(item('I000006', '2026-01-15T13:29:00Z', 'news_wire', 'Alderwell Syndication Service',
        'Research notebook circulation — second purchase order', 'REPRINT_BODY_ROOT', duplicate_of='I000003'))

    add(item('I000007', '2026-01-16T15:54:00Z', 'chat', 'Tech Assistant Thread',
        'Morning brief / handoff notes, 16 January', '''
        [15:21 UTC] Mira Senel, technology research assistant: I put the adapter lead-time comments in the notebook beside last week's distributor transcript. The latter referred to shelf stock, not customer deployments.
        [15:25 UTC] Oren Vale, desk coordinator: Good. When the call transcript arrives, keep the wording on shipments and production starts separate. One merchant gave us a fiscal date and another gave us a calendar date.
        [15:30 UTC] Mira: The building-power paper is being quoted by different newsletters. For the internal source field I am using the Frondell essay number printed on it; that should spare us duplicate clipping later.
        [15:37 UTC] Oren: Tomorrow's reading is the network-tool vendor roundtable and the ordinary testing equipment backlog. I moved the smaller customer survey to next week's folder.
    '''))

    add(item('I000008', '2026-01-16T16:06:00Z', 'chat', 'Energy Assistant Thread',
        'Work queue, 16 January afternoon', '''
        [15:32 UTC] Rian Avel, industrial assistant: Vendor says the yard-switch report will come with their regional notes and a separate appendix on small-city utilities.
        [15:36 UTC] Tesa Marin, energy assistant: The campus-construction brief points back to the Frondell January essay. I have the full text in the shared research folder and the plant-equipment edition in our desk stack.
        [15:40 UTC] Rian: The network connection queue is not the same as a signed order to Colmarin. I will keep the quotation snapshots under supplier correspondence, not booked sales.
        [15:45 UTC] Tesa: This afternoon's real work is the compression-services bid calendar. It uses a municipal procurement cycle and does not belong with the campus-building clips.
    '''))

    add(item('I000009', '2026-01-23T14:02:00Z', 'chat', 'Joint Desk Room',
        'Two-assistant coverage calendar', '''
        [13:46 UTC] Mira Senel / technology assistant: The technology channel packet has five transcripts this week. I assigned dates to the distributor interviews so the same January quote doesn't masquerade as two channel checks.
        [13:48 UTC] Tesa Marin / energy assistant: Thanks. Our equipment file has a distribution edition of the Frondell piece but also a separate switchgear delivery survey. I can share the source references with operations.
        [13:51 UTC] Mira: That helps. We have an actual silicon test-wafer update Tuesday; the rest is mostly shipment commentary.
        [13:55 UTC] Tesa: Friday is the unrelated pipeline maintenance bidding round. There should be signed award documents after their board meets, but until then these are only procurement schedules.
    '''))

    add(item('I000010', '2026-02-05T12:50:00Z', 'filing', 'Bellford Filings Registry',
        'Velloran Microdevices — fiscal first-quarter management discussion', '''
        VELLORAN MICRODEVICES | Quarterly Report, fiscal quarter ended 31 December 2025
        Filed 5 February 2026; amounts in USD millions unless indicated

        The company recorded fiscal first-quarter revenue of $284.0 million, including $118.0 million from specialized network and compute parts, $91.0 million from industrial controls and $75.0 million from legacy interfaces. Specialized network and compute revenue includes shipments across several customer types; the company does not describe all of those sales as campus installations. Reported gross margin was 41.0%, compared with 40.3% in the prior-year quarter. The specialized product backlog includes customer options that can be changed within agreed qualification windows.

        Management noted a higher proportion of enquiries from high-capacity computing facility customers, but warned that test acceptance and system integration are separate milestones. Supplier reservation fees are not recognized as sales. Management expects seasonality and the usual production qualification expenses to affect the next two quarters. This filing does not update any third party's forecast for regional electrical load.

        Signed by the chief financial officer, Davin Orell. A full reconciliation of segment revenue and the accounting policy for refundable deposits appears in the financial statement notes.
    ''', facts=[{'entity':'FIC_VELO','metric':'revenue','period':'FQ1_2026','value':284.0,'unit':'USD_m'}, {'entity':'FIC_VELO','metric':'specialized_network_compute_revenue','period':'FQ1_2026','value':118.0,'unit':'USD_m'}]))

    add(item('I000011', '2026-02-12T13:16:00Z', 'filing', 'Bellford Filings Registry',
        'Colmarin Thermal Works — installed-base and orders report', '''
        COLMARIN THERMAL WORKS | Fiscal quarter ended 31 December 2025
        Accepted for filing 12 February 2026 | USD millions

        Colmarin recorded $196.0 million of quarterly revenue: $88.0 million of large-facility cooling packages, $62.0 million of service and replacement parts and $46.0 million of other industrial equipment. Accepted orders for large-facility systems were $97.0 million in the quarter. The sales figure includes systems delivered for general industrial use; it cannot be converted directly into megawatts of new computing facilities. Contracted backlog was $245.0 million at quarter-end, including cancellation provisions on projects awaiting network interconnection dates.

        The chief operating officer reported that component supply is improving but customer-site readiness is less uniform. Several deliveries moved from the December window into later acceptance periods without changing equipment specifications. The company does not expect every request for quotation to become a purchase order. Neither this filing nor its figures are an amendment to customer contracts.

        Signed: Roanna Kel, chief financial officer.
    ''', facts=[{'entity':'FIC_COLD','metric':'revenue','period':'FQ1_2026','value':196.0,'unit':'USD_m'}, {'entity':'FIC_COLD','metric':'large_facility_orders','period':'FQ1_2026','value':97.0,'unit':'USD_m'}, {'entity':'FIC_COLD','metric':'contracted_backlog','period':'2025-12-31','value':245.0,'unit':'USD_m'}]))

    add(item('I000012', '2026-02-19T13:17:00Z', 'filing', 'Bellford Filings Registry',
        'Vastmere Electric Trust — interconnection queue status', '''
        VASTMERE ELECTRIC TRUST | Operating appendix to the quarterly regulatory return
        Published 19 February 2026

        Vastmere's high-load interconnection queue included 1.50 gigawatts of requested capacity at 31 December 2025. The queue is a gross administrative measure and includes applications that have not posted required deposits. Its planning department expects 0.61 gigawatts from that queue to be in a position to reach service within the next eighteen months, provided local land and construction approvals are granted. The figure is not a commitment that all remaining requests will fail.

        The distinction between requested capacity and service dates is important to capital scheduling. Under the current tariff, much of the return on additional distribution assets cannot commence until facilities are placed in service and the relevant regulator accepts their costs. Vastmere has not booked as revenue the cost estimates attached to unbuilt switching sites.

        Filed by Aven Correll, regulatory officer, with the Bellford registry. Appendix tabulation references the same project definitions used in the utility's December filing.
    ''', facts=[{'entity':'FIC_VAST','metric':'gross_high_load_interconnection_queue','period':'2025-12-31','value':1.50,'unit':'GW'}, {'entity':'FIC_VAST','metric':'estimated_service_ready_within_18_months','period':'2025-12-31','value':0.61,'unit':'GW'}]))

    add(item('I000013', '2026-02-18T12:41:00Z', 'vendor_feed', 'Adelwick Market Data',
        'Quarterly field: Sevarra Systems deferred maintenance invoices', '''
        Adelwick standardized fundamental extract | FIC_SEVR | batch AD-22018
        Metric: deferred maintenance invoice receivables, quarter ended 31 December 2025.
        Value served: USD 192.0 million.
        This line reports the vendor's mapped extraction from the company's servicing footnote. It is a balance-sheet supporting field, not a company revenue figure. Data distribution is automated and the extract is delivered as received from the issuer document parser. All other fields in this particular record have been omitted from the current client view.
    ''', facts=[{'entity':'FIC_SEVR','metric':'deferred_maintenance_invoice_receivables','period':'2025-12-31','value':192.0,'unit':'USD_m'}]))

    add(item('I000014', '2026-02-20T13:08:00Z', 'vendor_feed', 'Adelwick Market Data',
        'Field replacement: Sevarra servicing footnote', '''
        Adelwick standardized fundamental extract | FIC_SEVR | batch AD-22020
        Metric: deferred maintenance invoice receivables, quarter ended 31 December 2025.
        Replacement value: USD 129.0 million.
        This message replaces field FIC_SEVR / deferred maintenance invoice receivables / 2025-12-31 from batch AD-22018. The earlier PDF column-order extraction associated the following line with the receivables caption. Source-document check places the receivables amount at USD 129.0 million. No other company field is changed by this batch, and the two amounts must not be added.
    ''', facts=[{'entity':'FIC_SEVR','metric':'deferred_maintenance_invoice_receivables','period':'2025-12-31','value':129.0,'unit':'USD_m'}], revises='I000013'))

    add(item('I000015', '2026-02-24T13:03:00Z', 'filing', 'Ashford Basin Procurement Register',
        'Executed award: compression-station rehabilitation programme', '''
        ASHFORD BASIN MIDSTREAM COOPERATIVE | Notice of award ABM-26-041
        Contract award date: 23 February 2026; entered in the procurement register on 24 February 2026
        Selected contractor: Draylen Field Services (FIC_DREV)

        After completion of the competitive tender and standstill period, Ashford Basin Midstream Cooperative and Draylen Field Services have executed a fixed-scope master services agreement for refurbishment of twelve existing gas compression stations. The base consideration is USD 284.0 million over 36 months. The programme covers rotor assemblies, vibration monitoring systems, access roads, safety shutdown testing and scheduled maintenance at stations already serving agricultural and regional heating customers. It does not include new large-computing-campus generation, distribution connections, cooling systems or electrical feeders.

        USD 34.0 million is payable on approved mobilization milestones during the first twelve months; the remainder is invoiced against inspected stage completions and is subject to performance credits. The contract permits ordinary suspension for site-safety causes and termination on material default after a cure period. Optional work packages require separately signed notices and are not included in the USD 284.0 million base. The cooperative's tender committee certified that financing for the base work is provided under its maintenance budget, approved on 11 February 2026.

        Signatories: Arel Fenn, procurement director for the cooperative; Dinah Cress, authorized contracting officer for Draylen. Register clerk: Ben Cavo. This entry is the operative executed-award notice; earlier tender shortlists remain historical records.
    ''', facts=[{'entity':'FIC_DREV','metric':'executed_contract_base','period':'2026-02-23','value':284.0,'unit':'USD_m'}, {'entity':'FIC_DREV','metric':'year_one_mobilization_milestones','period':'2026-02-23','value':34.0,'unit':'USD_m'}, {'entity':'FIC_DREV','metric':'contract_term','period':'2026-02-23','value':36,'unit':'months'}]))

    add(item('I000016', '2026-02-25T12:54:00Z', 'filing', 'Bellford Filings Registry',
        'Draylen Field Services: signed maintenance contract disclosure', '''
        DRAYLEN FIELD SERVICES | Material agreement disclosure | filed 25 February 2026

        Draylen confirms execution on 23 February 2026 of Ashford Basin Midstream Cooperative contract ABM-26-041 for the rehabilitation of twelve existing compression stations. The base contract amount is USD 284.0 million over thirty-six months, with USD 34.0 million of mobilization milestones scheduled in the first twelve months subject to approved work. The value excludes any separately approved optional packages. Contract consideration is not synonymous with revenue recognized in the current fiscal year.

        The company expects mobilization to begin after ordinary safety permits and local access notices have cleared. Draylen's project staff and tooling are principally drawn from the existing field-services business. Management did not include any new computing campus infrastructure work in its description of the award. The agreement contains customary site-access, performance-credit and termination provisions. Financing for the base programme is a customer matter and has been certified in the public procurement notice.

        Signed by Simen Lor, Draylen chief financial officer. Reference: executed award ABM-26-041 in the Ashford Basin Procurement Register.
    ''', facts=[{'entity':'FIC_DREV','metric':'executed_contract_base','period':'2026-02-23','value':284.0,'unit':'USD_m'}, {'entity':'FIC_DREV','metric':'year_one_mobilization_milestones','period':'2026-02-23','value':34.0,'unit':'USD_m'}]))

    add(item('I000017', '2026-02-25T14:14:00Z', 'conference_call', 'Field Assets Call Digest',
        'Draylen lender discussion: scope, bonds and milestones', '''
        FIELD ASSETS CALL DIGEST | 25 February 2026 | Transcribed and edited for punctuation

        [Moderator] The conversation concerns a recently executed maintenance services contract and not prospective customer demand. [Simen Lor, Draylen CFO] The cooperative's base award is USD 284 million over three years. We will not report that entire consideration as current-year sales. We have thirty-six months of stages and payment follows signoff on the work. The mobilization schedule allows up to USD 34 million in the first year if those stages are accepted. Our bonds and warranty reserves are budgeted under the existing service programme.

        [Analyst] Is this tied to new high-load campus installations? [Lor] No. Twelve operating compression sites, primarily regional heating and agricultural transport, are being rehabilitated. The machines are already running and the owner has a maintenance need independent of construction cycles. [Analyst] Could the options make the value larger? [Lor] Options have to be signed separately and are not in the base amount. We will disclose material amendments under the normal agreement process.

        [Moderator] The transcript is informational. The signed procurement entry and the issuer filing carry the executed terms.
    '''))

    add(item('I000018', '2026-03-02T13:42:00Z', 'news_wire', 'Alderwell Syndication Service',
        'Issued award text: Ashford Basin maintenance programme', 'REPRINT_BODY_CONTRACT', duplicate_of='I000015'))

    add(item('I000019', '2026-03-04T12:33:00Z', 'filing', 'Bellford Filings Registry',
        'Grellon Grid Equipment Fund — holdings and exposure methodology', '''
        GRELLON GRID EQUIPMENT FUND | March portfolio disclosure

        The fund seeks diversified exposure to manufacturers of switching gear, industrial power conversion assemblies, protective relays and construction components. The latest holdings report contains 48 constituent issuers and is supplied as a point-in-time classification record. The manager's end-market assessment attributes 85% of the portfolio's economic exposure to equipment categories associated with high-capacity facility electrification, while the remaining 15% is assigned to ordinary municipal and commercial grid replacements. The classification is based on reported revenue segmentation and supply-chain mapping rather than an assertion about all customers' future spending.

        Index methodologies and price movements may change the weight of those activities within the fund. The manager does not forecast prices or operate the Velin Growth Account. Separate holdings data is available to authorized distribution clients at its regular monthly valuation point.
    ''', facts=[{'entity':'FIC_GREL','metric':'facility_electrification_exposure_factor','period':'2026-03-04','value':0.85,'unit':'ratio'}, {'entity':'FIC_GREL','metric':'constituent_count','period':'2026-03-04','value':48,'unit':'count'}]))

    add(item('I000020', '2026-03-09T12:48:00Z', 'filing', 'Bellford Filings Registry',
        'Lunehaven Power Network — revised project-service calendar', '''
        LUNEHAVEN POWER NETWORK | Interim network development notice | 9 March 2026

        A review of contracted high-load connection work has moved 0.34 gigawatts of anticipated industrial and computing-campus service entries from the 2026 service calendar into 2027 or later. The affected customers retain their queue places, subject to milestones, but the sites have not completed the necessary land and installation permissions. Lunehaven has not written off approved existing assets. It has deferred the construction schedule for two feeder sections and one substation expansion pending final civil drawings.

        Management previously scheduled 0.72 gigawatts of high-load connections to reach service during 2026; its current schedule is 0.38 gigawatts. These figures describe the in-service calendar, not a total cancellation of demand and not revenue reported in the current quarter. The utility will update project-by-project assumptions at the next tariff review.

        Signed by Irena Wale, network planning officer. Project list filed with Bellford Filings Registry.
    ''', facts=[{'entity':'FIC_LUNE','metric':'high_load_in_service_calendar','period':'2026_prior_plan','value':0.72,'unit':'GW'}, {'entity':'FIC_LUNE','metric':'high_load_in_service_calendar','period':'2026_current_plan','value':0.38,'unit':'GW'}, {'entity':'FIC_LUNE','metric':'service_deferral','period':'2026-03-09','value':0.34,'unit':'GW'}]))

    add(item('I000021', '2026-03-10T13:12:00Z', 'news_wire', 'Northhaven Market Wire',
        'Regional works office separates building permits from energization', '''
        NORTHHAVEN MARKET WIRE | 10 March 2026 | Infrastructure desk

        The Inland Valley Regional Works Office said its February construction bulletin had been widely circulated without its accompanying interconnection annex. The bulletin counts building shells and equipment yards under construction, not facilities connected to the power network. A number of regional plans list a facility in both the original application register and a later amended register. The office will issue a cleaned comparison at the end of March.

        An engineer familiar with the works office said the difference matters to companies delivering early-stage structures and those paid when high-voltage service is accepted. The next formal service calendar from Lunehaven has already shifted some expected energization dates. Separately, manufacturers contacted by the wire said their own booked orders still depend on cancellation terms and site readiness. This is a report on project scheduling, not a new regional demand forecast.
    '''))

    add(item('I000022', '2026-03-11T12:51:00Z', 'filing', 'Bellford Filings Registry',
        'Colmarin Thermal Works — supplemental backlog bridge', '''
        COLMARIN THERMAL WORKS | Backlog supplement to fiscal first-quarter report
        Filed 11 March 2026 | USD millions

        The company reclassified $48.0 million of previously reported large-facility backlog into a separate conditional-delivery category. Those packages require customers to obtain energization dates before final acceptance and payment. The original $245.0 million contracted backlog figure in the 12 February filing was prepared under the company's then-current reporting policy and remains the figure for 31 December 2025. The supplemental bridge does not reissue the prior income statement; it presents a current scheduling classification rather than new sales.

        Customers have not formally cancelled all reclassified work. Management expects the eventual delivery dates to depend on permits, equipment availability and site testing. The supplemental material was prepared following routine quarterly contract reviews and is not a revision of the utility's connection queue.

        Signed: Roanna Kel, chief financial officer.
    ''', facts=[{'entity':'FIC_COLD','metric':'conditional_delivery_reclassification','period':'2026-03-11','value':48.0,'unit':'USD_m'}, {'entity':'FIC_COLD','metric':'contracted_backlog','period':'2025-12-31','value':245.0,'unit':'USD_m'}]))

    add(item('I000023', '2026-03-12T13:24:00Z', 'filing', 'Bellford Filings Registry',
        'Arclet Fabrication — customer qualification and receipt schedule', '''
        ARCLET FABRICATION | Operating update | 12 March 2026

        Arclet now expects to complete acceptance testing for two high-throughput components in the second half of the year rather than during the second quarter. Customers have retained development slots but have not made the final receipt commitments for the affected parts. The programme represents approximately $41.0 million of previously indicated second-quarter shipment opportunity. The company is not cancelling all of that potential business; it is changing the expected timing and does not recognize the postponed components as current-quarter sales.

        Arclet also reported steady orders in unrelated automotive and plant-control lines. Its development programme is funded, but revised packaging specifications and customer site schedules account for the change in delivery timing. The company will give a new qualification forecast when its next testing cycle is complete.

        Approved for disclosure by CFO Lira Venn.
    ''', facts=[{'entity':'FIC_ARCL','metric':'deferred_shipment_opportunity','period':'2026_Q2','value':41.0,'unit':'USD_m'}]))

    add(item('I000024', '2026-03-13T13:09:00Z', 'news_wire', 'Aster Quay Exchange Bulletin',
        'Equipment-linked equity basket weakens after service-date changes', '''
        ASTER QUAY EXCHANGE BULLETIN | Closing-sector desk | 13 March 2026

        Shares of chip connector suppliers, thermal equipment manufacturers, the grid-equipment basket and selected regulated electric networks have moved in a common direction during the week's sessions. The immediate filings concerned different businesses, but the price moves have been sensitive to the calendar for bringing large facilities into service. Traders have also cited a wider repricing of longer-duration growth cash flows as financing yields moved higher.

        Energy maintenance providers, freight networks and old-line industrial parts distributors have not shown the same day-by-day pattern. A market-maker described thinner depth in several equipment-linked securities, particularly after the Lunehaven schedule notice. Intraday prices can be sensitive to basket hedging even when no company publishes a new statement. This story describes reported price action; it does not establish what any account owns or should transact.
    '''))

    add(item('I000025', '2026-03-16T12:43:00Z', 'news_wire', 'Northhaven Market Wire',
        'A second set of cooling quotes rolls into summer', '''
        NORTHHAVEN MARKET WIRE | Manufacturing desk | 16 March 2026

        Regional mechanical contractors have moved a group of large heat-rejection tenders into mid-year review windows. Several vendors had been preparing for a spring delivery season, but electrical contractors reported that the switchyards at customer sites are not yet available for acceptance testing. Buyers are keeping some equipment reservations alive with refundable deposits while reopening specifications for pump pressure and coolant loops.

        Thervane Cooling said in a written response that its general industrial demand is stable, but an undisclosed portion of facility equipment quotations has received later requested shipping dates. Colmarin referred the wire to its supplemental backlog bridge. The cancellations and deferrals reported by distributors vary by customer; a request to reprice a tender is not automatically a cancelled contract.
    '''))

    add(item('I000026', '2026-03-17T13:04:00Z', 'filing', 'Bellford Filings Registry',
        'Grellon Grid Equipment Fund — portfolio holdings update', '''
        GRELLON GRID EQUIPMENT FUND | Holdings notice | 17 March 2026

        The fund has not materially changed its indexing approach or the composition rules described on 4 March. At the new month-end look-through estimate, 85% of the invested portfolio continues to be classified with high-capacity facility electrification equipment categories and 15% with general grid replacement. The classification can stay constant while the prices of its constituent securities move together. There are no embedded claims that portfolio volatility is diversified away by the number of constituents.

        The manager publishes market values and constituent identifiers through its official factsheet channel. The fund is an industrial equipment basket; regulatory utilities and ordinary energy field-service contractors are separate categories in this methodology.
    ''', facts=[{'entity':'FIC_GREL','metric':'facility_electrification_exposure_factor','period':'2026-03-17','value':0.85,'unit':'ratio'}]))

    add(item('I000027', '2026-03-18T16:10:00Z', 'chat', 'Tech Assistant Thread',
        'Transcript indexing and market notes', '''
        [15:42 UTC] Mira Senel: I have indexed the Arclet qualification update by its actual expected shipping period. It discusses the later timing of some components; it doesn't give a revised total company revenue forecast.
        [15:45 UTC] Oren Vale: Did the silicon desk call record treat the regional works office's permits as energized capacity?
        [15:47 UTC] Mira: It used the works office headline in a construction calendar, and the detailed connection annex is in the public file now. I added both documents to the source index.
        [15:55 UTC] Oren: The market sheets are noisy this afternoon. Keep the sector factor series alongside the actual issuer releases and mark any quote that is merely a second distribution of a January essay.
    '''))

    add(item('I000028', '2026-03-19T16:04:00Z', 'chat', 'Energy Assistant Thread',
        'Utility connections and field service folders', '''
        [15:36 UTC] Tesa Marin: The power-network releases are about energization timing. I've kept them separate from Draylen's compression rehabilitation paperwork.
        [15:40 UTC] Rian Avel: The Ashford contract is still the signed twelve-station programme. Nobody at the cooperative has said it involves computing facilities.
        [15:43 UTC] Tesa: My equipment channel notes contain two stories from the same January research root. For a citation list, can we retain the publisher's notebook reference rather than treating a changed headline as new interviews?
        [15:47 UTC] Rian: Yes. Please also keep the Grellon holdings sheet; its category breakdown is not a daily return forecast.
    '''))

    add(item('I000029', '2026-03-20T12:57:00Z', 'filing', 'Bellford Filings Registry',
        'Vastmere Electric Trust — customer deposits and readiness update', '''
        VASTMERE ELECTRIC TRUST | Supplemental operating table | 20 March 2026

        Of the 1.50 gigawatts of high-load capacity requests in the queue at 31 December 2025, 0.47 gigawatts had posted nonrefundable service-design deposits by 15 March 2026. Deposit status is a narrower test than having an application number and is not the same as a finished connection. Vastmere continues to regard 0.61 gigawatts as potentially service-ready within the next eighteen months, subject to land, construction and regulatory steps. The utility has not revised its 31 December gross-queue record.

        Customers may still reach later milestones; the utility is not treating unsigned draft service requests as completed new load. Approved network assets already operating remain in service, and revenue on those assets is not affected by this update. The attached table separates applications, deposit-backed designs and in-service projects for the same population.

        Signed: Aven Correll, regulatory officer.
    ''', facts=[{'entity':'FIC_VAST','metric':'gross_high_load_interconnection_queue','period':'2025-12-31','value':1.50,'unit':'GW'}, {'entity':'FIC_VAST','metric':'deposit_backed_high_load_capacity','period':'2026-03-15','value':0.47,'unit':'GW'}, {'entity':'FIC_VAST','metric':'estimated_service_ready_within_18_months','period':'2025-12-31','value':0.61,'unit':'GW'}]))

    add(item('I000030', '2026-03-24T13:01:00Z', 'internal_memo', 'Common Portfolio Operations',
        'Classification calendar and reference-data change log', '''
        Common Portfolio Operations | 24 March 2026

        The first-quarter source ledger has received the Lunehaven service calendar, Colmarin's supplementary backlog bridge and the updated Grellon equipment holding schedule. The January economic-exposure factors remain in force for the current classification cycle; none of these materials identifies a newly constituted fund or a different line of business requiring a factor replacement. The book service retains unchanged share quantities until transactions are posted to the shared ledger.

        The March materials speak to timing, probability and market valuation rather than a revised ownership percentage of the companies' end markets. A project calendar and a stock-market price are two different kinds of observation. The next scheduled taxonomy review is after April financial filings. All desks have access to the shared classification schedule through the same operations folder.
    '''))

    add(item('I000031', '2026-04-10T13:15:00Z', 'news_wire', 'Northhaven Market Wire',
        'Inland Valley energization table uses a narrower denominator', '''
        NORTHHAVEN MARKET WIRE | 10 April 2026

        The Inland Valley Regional Works Office's corrected monthly comparison now separates initial applications, technically complete service submissions and connections completed at the meter. Officials said its construction-permit count had included successive submissions for several sites that changed requested capacity after engineers revised the building footprint. The office did not supply a single reliable growth rate for the two-year pipeline from the permit data alone.

        Equipment vendors interviewed for this article described customer demand as active but harder to date. Some confirmed signed deliveries for unrelated municipal work. Others said facility tendering was still broad but the stage at which deposits become nonrefundable remained the useful dividing line. Analysts should not equate construction shells with commissioned load.
    '''))

    add(item('I000032', '2026-04-22T15:46:00Z', 'chat', 'Joint Desk Room',
        'April document housekeeping', '''
        [15:18 UTC] Mira Senel / technology assistant: The April manufacturing calls are indexed by issuer and actual fiscal quarter. Two speakers described similar lead-time histories but from different product lines.
        [15:24 UTC] Tesa Marin / energy assistant: I have added the procurement clerk's original entry for Ashford and the issuer's matching disclosure in the contract folder. The syndication copy is in the news archive.
        [15:28 UTC] Mira: Excellent. Our index keeps the January desk editions linked to their publisher reference so the original interview panel is easy to find.
        [15:34 UTC] Tesa: The next joint document sweep is month-end. Operations will keep the holdings and economic classification sheets at their normal locations.
    '''))

    originals = {it['id']: it for it in out}
    for it in out:
        if it['body'] == 'REPRINT_BODY_ROOT':
            it['body'] = originals['I000003']['body']
        elif it['body'] == 'REPRINT_BODY_CONTRACT':
            it['body'] = originals['I000015']['body']
    return out
