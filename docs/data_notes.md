# Data Alignment Notes

## Known limitation: BOCSAR suburb boundaries vs ABS SA2 boundaries

BOCSAR crime data uses NSW's gazetted suburb/locality names (e.g. "Bondi"),
while ABS population data and our OSM polygons use SA2 statistical areas
(e.g. "Bondi Beach - North Bondi"). These two boundary systems don't align
perfectly — SA2 areas sometimes split or merge what people colloquially
think of as a single suburb.

For this project, we approximate by matching each SA2 to the closest
corresponding BOCSAR suburb name:
- Surry Hills -> Surry Hills (exact match)
- Newtown (NSW) -> Newtown (exact match)
- Bondi Beach - North Bondi -> Bondi (approximate — BOCSAR's "Bondi" 
  may include a slightly different area than the SA2 boundary)

This is a documented simplification. A more precise approach would use
an address-level suburb-to-SA2 concordance file, which was out of scope
for this project's timeline.



## Known limitation: some suburb groupings merge in a neighboring suburb

When grouping SA2 areas into real-world suburb names, 10 groups out of 334
combine in a genuinely different neighboring suburb's SA2 (not just a
compass-direction split of the same suburb). For these, our data reflects
a combined area, not the suburb in isolation:

- Baulkham Hills (includes part of Bella Vista)
- Blacktown (includes Kings Park, Marayong)
- Schofields (includes Colebee)
- Sydney CBD (includes Millers Point, Haymarket)
- Panania (includes Milperra, Picnic Point)
- Canterbury (includes Ashbury)
- Kingsgrove (includes Bardwell Park)
- Chatswood (includes part of Lane Cove North)
- Wahroonga (includes Waitara, Warrawee)
- Dee Why (includes North Curl Curl)

This was accepted as a reasonable simplification, consistent with our
BOCSAR/SA2 naming approximation, given the scope of this project.



## Frontend design decision: weight selection UI

Users will NOT get 4 independent 1-100 sliders (naive users would max
out everything, silently producing the same result as default equal
weighting, with no real customization happening).

Instead: a 100-point budget allocator — a single stacked bar/allocation
of exactly 100 points across the 4 categories (safety, amenity, green
space, transit). Moving one category up forces others down, since the
total is fixed at 100. This makes the safety-vs-amenity-vs-etc. tradeoff
unavoidable and teaches "relative importance" through the interaction
itself.

Backend: `compute_composite_score(row, weights)` already normalizes
whatever weight dict it receives, so it works correctly regardless of
which UI style is used — no backend changes needed for this decision.



## Crime trend forecasting

Uses full BOCSAR history (1995-2026) to compute a 12-month rolling annual
total, then fits a linear trend on the most recent 18 months (captures
current momentum rather than blending old and new regimes together).
A separate 3-year comparison is reported for long-term context.

5-year projections use a DAMPED trend (each subsequent year's rate of
change shrinks by a factor of 0.75) rather than naive linear extrapolation,
since real crime trends do not sustain a constant rate of change
indefinitely. Only trends with p < 0.05 are treated as "real" (Increasing/
Decreasing); otherwise, the suburb is labeled "Stable" and projected at
its current level with a volatility-based range.

3 suburbs skipped due to no BOCSAR name match: Punchbowl, St Clair, Epping- West.

A realism cap is applied on top of damping: no 5-year projection may fall
below 51% or rise above 268.4% of the suburb's current annual total.
These bounds are NOT arbitrary — they come from the actual empirical
distribution of 5-year percentage changes observed across all 318
suburbs' full 1995-2026 history (96,026 overlapping 60-month-apart
comparisons, one month at a time). The cap uses the 1st percentile
(-49%) and 99th percentile (+168.4%) of that real distribution: a
projection is only clamped if it claims something more extreme than
the most extreme swing that has genuinely occurred anywhere in 30
years of NSW crime history.

Caveat: this distribution pools all historical eras together (e.g.
pre-2000, COVID-era, present-day), so it answers "what's the most
extreme swing that has EVER happened" rather than "what's likely
given today's specific conditions" — appropriate for a safety cap,
not intended as a predictive claim about current dynamics.






Postcode-to-Suburb Correspondence (population-weighted, self-built)

ABS does not publish an authoritative postcode-to-SA2 correspondence file — ABS's own guidance states postcode boundaries are not authoritative and recommends Mesh Block-based allocation instead. Built our own population-weighted correspondence using three official ABS sources, joined on MB_CODE_2021 (2021 Mesh Blocks):

MB_2021_AUST.xlsx (ASGS allocation files): Mesh Block -> SA2
POA_2021_AUST.xlsx (ASGS allocation files): Mesh Block -> Postal Area (postcode)
Mesh Block Counts, 2021.xlsx (Census): Mesh Block -> resident population ("Person")

For each suburb, computed the population-weighted share of each overlapping postcode, restricted to the 321 scored suburbs (excludes the 13 non-residential SA2 groups already excluded from scoring). All 321 suburbs matched to at least one postcode. Zero-population mesh block overlaps (industrial/non-residential land) are dropped before weighting.

Note: Census mesh block population counts have cells randomly adjusted by ABS to prevent identification of individuals in small areas — standard census privacy practice. This affects the precision of the population weights slightly but not their validity as relative weights.

Output: processed/postcode_suburb_correspondence.csv (suburb, postcode, population_in_overlap, suburb_total_population, weight).

Rental Data Coverage Gap (Postcode Rent sheet)

Of 321 scored suburbs, 287 (89%) have at least one postcode present in the Postcode Rent sheet. 34 suburbs have none of their overlapping postcodes present in the rent data at all (confirmed: postcode absent from the file entirely, not merely suppressed for low bond volume in every quarter). This is a genuine source-coverage gap in the underlying rental bonds data, not a matching bug in the correspondence table above.

Affected suburbs fall into two groups:

Central Coast (~30 suburbs) — consistent with the same narrower "Sydney" definition already documented for development approvals coverage.
A small number of Blue Mountains / outer Hornsby-Wollondilly fringe suburbs (Bargo, Berowra - Brooklyn - Cowan, Galston - Laughtondale, Lawson - Hazelbrook - Linden) — lower-density areas the rental bonds data source apparently does not track as separate postcode markets.

These 34 suburbs will show no rent forecast (NULL/no-data, not zero), consistent with the has_data: false pattern already used for development approvals.



















Your three, with honest tractability

1. Rental price now + 5-year forecast — this is trickier than it first looks. To forecast forward, we need real historical time series, not a single snapshot. ABS Census only gives us 2-3 data points total (2011, 2016, 2021, eventually 2026) — nowhere near enough to forecast meaningfully. The NSW DCJ data we just found does have real quarterly history since 2011 (~60 data points), but it's locked in either a Tableau dashboard or individual PDFs. Realistic compromise: pull maybe 8-10 representative quarterly PDFs (not all 60) to build a genuine trend/growth-rate estimate at the LGA level, then apply that trend on top of ABS's current point-in-time rent as the anchor. Real work, but tractable.

2. Crime rate forecasting — genuinely the easiest of the three, and ready to go right now. Remember: your BOCSAR file already contains monthly data back to 1995 — you have 30 years of real time series sitting unused on disk. This needs zero new data sourcing, just applying a proper forecasting model (ARIMA or Facebook's Prophet) per suburb.

3. Undervalued suburbs — needs the property price data we were sourcing before. Given today's licensing/format friction, worth deciding: official Valuer General .DAT files (harder, cleaner provenance) or the third-party pre-cleaned CSV (faster, less authoritative) — your call, we discussed this tradeoff earlier.

Additional ideas genuinely useful for property investors

A. Development Application (DA) pipeline signal (real NLP) — NSW Planning Portal publishes open Development Application data. Using NLP to classify/summarize DA descriptions per suburb (residential upzoning vs. commercial vs. infrastructure) gives a genuine leading indicator of upcoming growth — investors care a lot about "what's being approved to be built here soon." This is real NLP work on legitimately open government text data.

B. Environmental risk overlay (flood/bushfire) — NSW's SEED (Sharing and Enabling Environmental Data) platform publishes free, open flood-prone and bushfire-prone land layers. A genuinely practical "climate/environmental risk" flag per suburb — directly relevant to property investment decisions, and something most consumer real-estate tools don't surface clearly.

C. "Growth Score" — combine population growth rate (you already have this from ABS), the crime trend (from #2 above), and DA pipeline volume (from A) into one forward-looking composite — distinct from your existing City Soul Score (which measures "how good is it now"), this measures "where is this heading."




## Development Approvals — Central Coast Coverage Gap

`greater_sydney_approvals.xlsx` (NSW Planning Portal, Urban Development Program) has zero
coverage for the ~30 Central Coast SA2s (code prefix `102`) that ABS's GCCSA boundary file
classifies as "Greater Sydney" (post-2016 revision). This is a genuine mismatch between two
official sources' definitions of "Greater Sydney," not a matching bug — confirmed by checking
that Central Coast SA2 codes (e.g. Avoca Beach - Copacabana: 102011028) never appear among the
395 unique SA2 codes present in the approvals file, despite having valid GCC_NAME21 ==
"Greater Sydney" boundaries.

Effect: 30 of 321 suburbs (all Central Coast) have NULL/no development_approvals data.
These suburbs are excluded from any development-approvals scoring/display, not scored as zero.





## Undervalued Suburb Finder

Source: `Postcode Sales` sheet, same Planning Portal XLSX as approvals/rent. Quarterly data,
2017-04 to 2024-01. Filtered to `Dwelling Type == 'Total'` and `Aggregated Dwelling Type ==
'Total'`, same suppression-avoidance reasoning as rent forecasting. Uses the same
population-weighted postcode-to-suburb correspondence and the same reliability filter (a postcode
only contributes to a suburb's blend if it reports in >=50% of the recent window) validated for
rent forecasting.

**Definition of "undervalued"**: combines two signals, chosen deliberately over several
alternatives (price-to-livability-score, pure geographic proximity) discussed and rejected as less
aligned with what "undervalued" should mean for a prospective buyer/investor:
1. **Price-to-rent yield** -- cheap relative to achievable rent.
2. **Growth lag vs peers** -- price growth that has underperformed the suburb's own
   `similar_suburbs` matches (the two-stage filtered lifestyle-profile matches, not a generic
   citywide average), i.e. "room to catch up."

Combined via percentile rank (not a raw weighted sum -- yield % and growth-lag percentage points
aren't naturally comparable magnitudes, so blending raw values would let whichever has the larger
numeric range dominate arbitrarily).

**Known caveat, by design of yield itself**: rental yield is mechanically higher in cheaper
suburbs almost regardless of "true" value (price grows slower than rent moving to less desirable
areas), so a yield-only ranking would just reproduce "cheapest suburbs in Sydney." Combining it
with peer-relative growth lag is what makes this a genuine "underpriced vs comparable suburbs"
signal rather than a raw affordability ranking. Sanity-checked: yield distribution across the
final 285-suburb result sits in a realistic 1.55%-6.56% range, not dominated by one or two extreme
outlier suburbs (see below for how that range was arrived at).

**Data error found and excluded**: postcode 2152 showed a single-quarter (2019-10) median sale
price of $17.5M against a stable $665k-1,208k every other quarter (21.5x its own median) --
confirmed the only such outlier across all 4,930 Total/Total rows via systematic scan (>3x/<0.33x
a postcode's own median). Excluded explicitly as a known bad row, not silently trusted or
guessed-and-replaced.

**Growth calculation went through several iterations, each driven by a real problem found in the
data, not preemptive engineering:**
1. Raw single-quarter endpoints (first vs last quarter of the recent window) -- failed on Mascot
   (postcode 2020): a single genuinely volatile final quarter ($398k vs $855-946k every other
   recent quarter -- small-sample noise from ~50-100 sales/quarter, not a data error, confirmed by
   checking `Sales No` was normal) produced an impossible-looking -57.93% "decline."
2. 2-quarter mean at each endpoint -- only partially fixed Mascot, since the corrupted value was
   one of only two points being averaged: (865+398)/2 = 631.5, still contaminated.
3. 3-quarter median at each endpoint -- correctly discarded Mascot's single outlier
   (median(891,865,398) = 865), but failed on Kingsford (postcode 2032): `Sales No` sits at
   ~30-50/quarter throughout, causing GENUINE multi-quarter volatility (965, 1938, 1650, 1178,
   1870... within about a year), not a single bad point a 3-point median could reliably filter.
4. **Final approach, split into two different methods for two different needs:**
   - `growth_pct`: linear regression across the full ~9-quarter recent window (same core method as
     rent forecasting) -- uses every quarter instead of just the edges, which fixed Kingsford.
   - `current_price_000s` (used for yield): 3-quarter median of ACTUAL observed prices, NOT the
     regression's fitted/extrapolated endpoint. Found and fixed a real bug here: using the fitted
     endpoint for "current price" let the same noise that makes a trend unreliable also
     contaminate the price snapshot -- Mascot's fitted endpoint came out at $687.7k (dragged down
     by the same volatile final quarter), inflating its calculated yield to an implausible 7.18%.
     Switching to a 3-quarter median of real observed values corrected this to $865k (matching the
     suburb's real, stable recent trading range) and yield to a realistic 5.71%.

**Confidence weighting**: `growth_lag_pct` (suburb's growth minus peer average growth) is
multiplied by the suburb's own `trend_r_squared` before ranking (but NOT before display -- raw
values are always shown as-is). Rationale: a suburb whose apparent price decline vs peers comes
from a strong, well-fit trend (high r_squared, e.g. Austral - Greendale at 0.979) is a stronger
"genuinely underpriced" signal than one where the same decline is mostly small-sample noise (e.g.
Chippendale at r_squared=0.049) -- without this, a suburb could rank as "highly undervalued"
partly because its data happens to be noisy, not because it's genuinely lagging.

**Coverage**: 285 of 321 suburbs have an undervalued score. 36 excluded -- missing sales data,
missing rent data, or no similar_suburbs peers with usable data of their own (peers are never
imputed/guessed).

**Growth horizon**: 2 years (8 quarters), same choice as rent forecasting, kept for consistency
between the two combined signals. Sales data's own volatility distribution was checked
independently before this decision -- unlike rent, sales data's 5-year window still shows a
genuine downside tail (1st percentile -28.0%, 5th percentile -10.2%), consistent with Sydney
property going through two distinct down-cycles in this window (a pre-COVID correction ~2017-2019
and a rate-hike correction in 2022), so a longer horizon may be revisited later -- 2 years was
chosen primarily for consistency with rent forecasting's timeframe, not because 5 years was ruled
out on data-support grounds the way it was for rent.

Schema: `undervalued_suburbs` -- `suburb`, `current_price_000s`, `current_rent`, `yield_pct`,
`growth_pct`, `peer_avg_growth_pct`, `growth_lag_pct`, `trend_r_squared`,
`confidence_weighted_growth_lag`, `n_peers_used`, `yield_percentile`, `catchup_percentile`,
`undervalued_score`.