# Source catalog: DSM-FURN

Local sources ranked by how much they can change a conclusion. Each entry lists **which of the
three maps it measures** (store, customer or warehouse; see AGENTS.md section 3) and its trap.

| Source | Map | Resolution | Answers | Trap |
|---|---|---|---|---|
| Iowa DOR quarterly sales and use tax reports (R-013) | Store | County × business group; city totals | Did Home Furnishings taxable sales in Polk/Dallas fall or shift after the 2024 exits? | Groups with fewer than 5 returns are suppressed ("S"). 2015 reclassification breaks comparisons with earlier years. Sales are booked where the store is, not where the buyer lives. Online sellers' remittance changes the base over time. |
| Polk County / Dallas County assessor sales | Customer | Parcel | Home closings by cell and year, the furniture purchase trigger | Exclude non-arm's-length sales. New construction appears with a lag. |
| City building permits (Waukee, Ankeny, Bondurant, Norwalk, Grimes) | Customer | Parcel | Pipeline of new households for the next 24 months | Single-family vs multifamily split matters: different baskets |
| Census ACS 5-year (tract/ZCTA) | Customer | Tract | Income, tenure, movers, household size by cell | Five-year pooling lags fast-growth suburbs. Pair it with permits. |
| Census population estimates (city) | Customer | City | Growth rates (replace R-009 secondary figures) | Use the vintage, not news summaries |
| BLS QCEW, NAICS 449110 furniture retailers, 449129 other home furnishings (2022 NAICS; 442 before 2022), 4842 specialized freight, 4885 freight arrangement | Store / warehouse | County | Employment and wages in retail and final-mile | The 2022 NAICS recode breaks the time series. Small counties are suppressed. Delivery contractors are often 1099 workers and do not appear. |
| Field inventory: store visits, square footage, sets on floor, price points, delivery-fee quotes by ZIP | All three | Store / ZIP | Value-tier assortment depth by corridor, delivery pricing zones | Log date, observer and method. A single visit is one observation, not a trend. |
| Business Record, Des Moines Register, city council agendas | Store | Site | Openings, closures, re-tenanting, incentives | Announcements are not openings. Confirm in the field. |
| Walmart client data (charter data request) | Customer / warehouse | ZIP / store | Ship-to demand, cost per stop, store sales | Label it as client data in every exhibit |

## Sources deliberately not used for local conclusions

- National furniture market sizes, the HFA/Furniture Today national surveys and national per-household spend: use them to frame questions, never to size Des Moines.
- Third-party revenue estimates for private companies (they conflict for Homemakers, R-003).
