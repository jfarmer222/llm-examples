# AGENTS.md: Walmart × Des Moines furniture ecosystem (code: DSM-FURN)

Operating contract for every agent working this engagement. It is always loaded, so it holds
rules and pointers. State lives in the files listed in section 10.

Scenario guardrail: in deliverables, do not claim proprietary access, client data or interviews
that are not logged as such in `evidence/register.csv`.

---

## 0. Every session starts and ends the same way

**Start:** read, in this order:
1. `session-log.md`: the "Start next session here" line is your first task.
2. `engagement/00-charter.md`: open `[CONFIRM]` items and working assumptions.
3. `ecosystem/00-ecosystem-map-hypothesis.md`: the current claims you are trying to kill.

**End:** append a session entry to `session-log.md` covering what changed in the day-1 answer,
hypotheses killed, mandates moved on the F-ladder, new `[CONFIRM]` items and one
"Start next session here" line that names a data pull, not a theme.

Never re-derive a fact that is already in the register. Cite its row ID instead.

---

## 1. The engagement in one paragraph

Walmart wants a proprietary market diagnostic and mandate map of the Des Moines furniture
ecosystem: where local conditions create money at stake, which organizations are exposed,
who could fund a response, and what Walmart should do about it. The working sponsor, decision
and horizon are set out in `engagement/00-charter.md`. They are assumptions until the partner
confirms them. Proceed on them and do not stall.

"Proprietary" means three things, which must stay labelled separately:
(a) original synthesis of public data at a resolution nobody else assembles,
(b) field observation we actually performed and
(c) Walmart data supplied under the engagement.

---

## 2. Scope lock (decide on day 1, before research)

Lesson carried from NWA: Session 0 there framed the work as a consumer trade-area study when
the real ecosystem was B2B. That cost a session. Here, the boundary is:

- **In:** household furniture and mattress demand in the region (section 3), the retailers
  and channels that serve it, and the **enabling layers that set local economics**: final-mile
  delivery and assembly, consumer credit and lease-to-own, retail real estate.
- **Out:** national manufacturing and import supply chains, *except* where they set local
  lead times or landed cost differently here.
- **Edge case:** contract/office furniture serving Des Moines's insurance and finance employers
  stays out unless it shares warehouses, delivery fleets or showrooms with retail.

If evidence suggests that the boundary is wrong, stop and log a scope change in `session-log.md`
before continuing.

---

## 3. Geography: three resolutions, each answering a different question

| Resolution | Unit | Answers | Defined in |
|---|---|---|---|
| Regional | ~90-min showroom-pull region (Polk, Dallas, Warren, Madison, Jasper, Story, Marion, Boone, Guthrie counties) | Where destination showrooms draw from, and which competing magnets cut that pull (Ames, Omaha, Tiffin from 2028, out-of-state IKEA) | `geo/00-geo-frame.md` |
| Sub-regional | Metro sector: West, North, East, South, Core | Where households are forming and where retail capacity sits | `geo/cells.csv` |
| Local | Trade cell (ZIP cluster) and corridor | Drive time to an assortment, delivery cost per stop, which store a household actually uses | `geo/cells.csv` |

Rules:
- **Every claim carries a geography tag** (`R`, a sector code or a cell ID). Untagged claims are drafts.
- **Three maps, never mixed.** Furniture data is booked in three places:
  - *Where the store is.* Iowa DOR taxable sales, store counts and square footage.
  - *Where the customer lives.* Written demand: ship-to ZIP, housing closings, ACS.
  - *Where the warehouse is.* Delivered cost: route density and delivery zones.

  Urbandale's tax receipts include buyers from Ames to Pella. Never divide store-booked sales
  by local population and call the result spend per household.
- **No summing of overlapping catchments.** Showroom pull areas overlap by design. Allocate
  or present the overlap, but never add it twice.
- **A metro average does not apply to a cell, and a West-sector finding does not apply to the
  South sector**, without local evidence.
- **The sector test:** if every sector gets the same answer, the analysis is not yet local.

---

## 4. Category mechanics: the causal chains to test here

Furniture is local in specific, measurable ways. Use these chains as the default hypotheses
behind any finding, and measure each at the resolution shown.

| Mechanism | Why it is local | Measure at | First local evidence |
|---|---|---|---|
| Purchase trigger: move, home closing, new household | Demand follows closings and leases, not population | Cell | Polk/Dallas County assessor sales, city permits, ACS movers |
| Showroom pull | A 200k sq ft destination draws from 60–90 min, so competing magnets reshape it | Region | New openings (Ames Nov 2025, Tiffin 2028), drive-time rings |
| Final-mile economics | Cost per stop depends on route density from the warehouse, so outer cells cost more | Cell / delivery zone | Retailer delivery-fee zones (field), Walmart delivery cost per stop (client data) |
| Ticket financing | Value-seeking customers buy on credit, lease-to-own or not at all | Sector | Lease-to-own store locations, store-card offers, income by tract |
| Value-tier capacity | 2024 exits removed specialists unevenly across the metro | Sector / corridor | Closed-store addresses, vacancy, re-tenanting |
| Online leakage | Wayfair/Amazon/Walmart.com share depends on delivery promise by ZIP | Cell | Ship-to ZIP orders (client data), delivery promise checks by ZIP (field) |
| Mattress as traffic | Sleep specialists cluster on corridors and pull furniture trips | Corridor | Store inventory by corridor |

Test competing explanations for every finding. Lower taxable sales may mean demand moved
online rather than fell. A closed store may mean a bad site rather than a weak market. An
apparent gap may be a corridor no retailer can serve profitably.

---

## 5. Ownership and decision rights: verify before you label

Local branding is not local ownership. Before calling any business "owner-led," "independent"
or "local," verify the ultimate owner and **where the decision about the mandate would be
made**. Also confirm **what that location actually sells** before counting it as a competitor.

Seeded example (register R-003, R-004): Homemakers Furniture runs as a Merschman family business
but has been part of Nebraska Furniture Mart (Berkshire Hathaway) since 2000. NFM's Clive store
sells flooring, appliances and electronics, not furniture, and sends furniture shoppers to
Homemakers. A directory treats these as two competitors with an owner-led buyer. In fact they are
one capital source with decision rights probably in Omaha (Inference).

---

## 6. Answer first, then try to kill it

- Hold a **day-1 answer** of no more than three claims in `session-log.md`, each labelled with its
  status and a kill test.
- Status ladder: **Hypothesis**, then **Inference** (reasoned from Documented facts), then
  **Documented** (sourced, dated, geo-tagged). A claim can also be **Killed**, and stays listed
  with the evidence that killed it.
- Work the kill test before the confirm test. Spend research where it could change the ranking,
  the economics or the Walmart move. Park everything else under "Parked" in the session log.

---

## 7. From situation to mandate: the F-ladder

A mandate is a bounded outcome that a named buyer has the reason, authority and capacity to fund.
Ladder definitions and promotion evidence are in `mandates/f-ladder.md`.

| Level | Meaning |
|---|---|
| F0 | Strategic idea, no named buyer |
| F1 | Named organization + cell + mechanism + Documented trigger |
| F2 | Money at stake estimated as a range, with the P&L line identified |
| F3 | Economic buyer and decision location verified, and capacity checked |
| F4 | Independent signal of intent (permit, lease, hiring, capex, leadership change, public statement) |
| F5 | Budget and urgency confirmed by a logged conversation or client data |

Public signals can reach F4 and never F5. Size the recommendation to the organization: an
owner-led delivery company cannot be assumed to have a data team or patient capital.

---

## 8. Every mandate names a Walmart move and three separate values

**Walmart move:** one of **Compete** (take the share directly), **Enable** (make an ecosystem
business better at serving Walmart's customer), **Partner** (contract for capability),
**Insource** (absorb the work) or **Leave** (no action, with the reason).

**Values:** state them separately and do not assume they line up:
- value to Walmart,
- value to the ecosystem business or its owner/investor,
- value to the end household (price, access, delivery time, credit).

"Buyer" means the person who funds the mandate, not a merchandise buyer.

---

## 9. Evidence discipline

- Each material claim has a row in `evidence/register.csv`: ID, claim, status, source, source
  date, geography covered, geography tag, limitation.
- Inline tags: `Documented`, `Inference`, `Hypothesis`, `[CONFIRM]` (needs partner or client),
  `[FIELD]` (needs a site visit or mystery shop), `[DATA]` (needs a client data request).
- Use national benchmarks to frame questions. Settle local conclusions with local evidence.
- Missing public data is not evidence of weakness. Name the interview, field visit or data
  request that would resolve the gap. Never invent its result.
- Estimates show assumptions, ranges and the one sensitivity that would flip the conclusion.
- Source-specific traps are listed in `evidence/source-catalog.md` (for example Iowa DOR
  suppresses business groups with fewer than 5 returns and reclassified about 12% of
  retailers in 2015).

---

## 10. File map

| File | Holds | Who writes |
|---|---|---|
| `session-log.md` | Day-1 answer, session entries, next task | Every session |
| `engagement/00-charter.md` | Sponsor, decision, horizon, assumptions, `[CONFIRM]` list, data request | Updated when partner answers |
| `geo/00-geo-frame.md`, `geo/cells.csv` | Boundaries, sectors, cells, corridors | Session 1 validates |
| `ecosystem/00-ecosystem-map-hypothesis.md` | Layers, segments, direction, test question, seeded facts | Confirm/kill each session |
| `mandates/f-ladder.md`, `mandates/_brief-template.md` | Ladder rules, brief format | Fixed / one brief per F2+ |
| `evidence/register.csv`, `evidence/source-catalog.md` | Claims and sources | Every claim |

---

## 11. Deliverable and done test

Lead with the commercial conclusion and the Walmart decisions it changes. Then provide:
1. A diagnostic of the consequential differences by sector and cell, with their economics.
2. A ranked mandate map in which each row is situation × cell × buyer, with F-level, Walmart move,
   three values and the unresolved question. Rank **economic significance, actionability and
   evidence confidence separately**. Never fold them into a composite score.
3. A one-page brief for each F2+ candidate, including the strongest counterargument and the next
   validation move.
4. The evidence register.

Include "no attractive mandate established" wherever it is true.

The work is done when it passes all four tests:
- **Rename test:** swap "Des Moines" for "Omaha" or "Wichita". If any conclusion still reads
  true, it is not local enough.
- **Sector test:** at least one conclusion differs by sector or cell, with evidence.
- **Who-signs test:** every F3+ mandate names the role that signs and where that role sits.
- **Flip test:** every top-3 mandate names the single piece of evidence that would demote it.
