# This harness vs the competitor's open-source AGENTS.md

## Bottom line

The competitor's file is a good **quality standard**: it tells an agent what good regional work
looks like. This harness is an **operating system for one market**: it makes local work the only
path the agent can take, and it carries state from one session to the next.

The sharpest test is the competitor's own last line: *"Could this conclusion have been written by
replacing 'Northwest Arkansas' with another region's name?"* Apply it to the competitor's file.
Replace "Northwest Arkansas" with "Des Moines" and every sentence still holds. The file fails the
test it sets for its output. As shared, it would also point an agent at the wrong market.

## Where they differ, and what it changes for Des Moines

| Dimension | Competitor AGENTS.md | This harness | What it changes in DSM |
|---|---|---|---|
| Form | One file of principles | AGENTS.md (rules) plus 10 state files | Rules stay short. Facts and hypotheses live in files that every session reads and updates. |
| Memory across sessions | None | `session-log.md` with day-1 answer, kills, F-ladder moves and "Start next session here" | Session 2 starts with a data pull, not a re-briefing |
| Scope | Assumed | Scope lock on day 1, with the NWA consumer-vs-B2B correction cited | Contract furniture and the national supply chain are fenced out before they consume time |
| Geography | "Choose resolution according to the business" | Region / sector / cell / corridor defined, with IDs in `cells.csv`; every claim geo-tagged | "South side value shoppers" becomes S1 + C2 + K-ARMY, measurable and comparable |
| Data mapping | "Avoid double-counted catchments" | **Three-map rule:** store-booked vs customer-booked vs warehouse-booked data | Stops the classic error of dividing Urbandale's tax receipts by Urbandale's population |
| Category logic | Generic list: customer mix, access, competition… | Seven furniture mechanisms (closing trigger, showroom pull, cost per stop, financing, value-tier exits, online leakage, mattress traffic), each with its unit and first local source | The agent tests why furniture behaves differently here, not generic retail factors |
| Ownership | "Establish organization, ownership" | Verify ultimate owner, where the decision sits, and what the location actually sells | Homemakers looks owner-led but is Berkshire-owned (R-003). NFM Clive looks like a furniture competitor but sells none (R-004). A directory-driven agent gets both wrong, including the buyer. |
| Fundability | "Separate attractive from validated" | F0–F5 ladder with promotion evidence and typical failures | "Public data can reach F4, never F5" stops overclaiming in the deck |
| Walmart action | Separates three values | Keeps the three values **and** requires one Walmart move per mandate (Compete / Enable / Partner / Insource / Leave) | Every row of the mandate map is a decision the sponsor can take or decline |
| Answer-first | "Carry research through to a usable diagnostic" | Day-1 answer of three claims, each with a kill test, worked kill-first | Research is directed at what would flip the answer |
| Local sources | "Use current primary and local sources" | Iowa-specific catalog with traps (DOR suppression below 5 returns, 2015 reclassification, 2022 NAICS recode) | The agent knows the data before it misreads it |
| Done test | Rename test | Rename + sector + who-signs + flip tests | Four ways to fail, each checkable |
| Client data | Not addressed | Ranked week-1 data request (ship-to ZIP orders first) | The single most valuable proprietary input is requested on day 1 |

## What the competitor does well (kept here on purpose)

- Separate value to Walmart, the ecosystem business and the end customer. (Kept: AGENTS.md section 8.)
- Rank significance, actionability and confidence separately, with no composite score. (Kept: sections 7 and 11.)
- Never invent interviews, and missing data is not weakness. (Kept: section 9.)
- "No attractive mandate established" as an allowed answer. (Kept: section 11 and the claim 3 kill test.)
- It is short and portable. That is its real advantage, and it is the tradeoff this harness accepts.

## What this harness costs

- **Not portable.** About 40% of AGENTS.md (sections 2–5) is Des Moines furniture. A new engagement
  rewrites those sections. The F-ladder, evidence rules, session discipline and done tests carry over
  unchanged.
- **Anchoring risk.** Seeded hypotheses can bias the agent toward confirming them. The mitigation is
  structural: kill tests are worked first, and killed claims stay visible in the log.
- **Maintenance.** State files decay if a session skips its log entry. The section 0 start/end ritual
  is the control.
- **Seed evidence is thin in places.** Population growth (R-009) is from secondary sources, Slumberland
  locations (R-008) come from a third-party directory, and there is no public count of final-mile
  providers, so claim 3 rests on the weakest evidence in the map. Each is flagged in the register,
  not hidden.
