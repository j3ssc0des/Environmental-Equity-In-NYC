# Methodology and limitations

This site is an environmental-data exploration tool. It is not a risk assessment, regulatory designation, or causal analysis.

## Core geography

Tree mode uses 2010 Neighborhood Tabulation Areas (NTAs), matching the codes carried by the 2005–06 and 2015–16 Street Tree Census products. Heat mode uses 2020 NTAs, matching the official 2023 HVI file. The two boundary systems are switched as separate layers and are never treated as interchangeable.

The 2010 NTA shapes are assembled from the US Census Bureau's 2010 tract boundaries (`gz_2010_36_140_00_500k`), joined to NTAs with NYC Planning's official tract-to-NTA table. These boundaries are simplified for mapping at 1:500,000 scale, so edges are approximate. Land area is the sum of each tract's published `CENSUSAREA`, which excludes water, converted from square miles to square kilometers.

When a visitor switches between tree and heat modes, the interface preserves the selected map location and opens the polygon from the other dataset that contains that point. This is a navigation aid, not a data crosswalk: the panel and report continue to identify each record by its own NTA name, code, vintage, and source year.

The downloadable combined location report applies the same point-in-polygon navigation rule. It presents the resulting 2010 tree NTA and 2020 heat NTA as separate records with separate analyses and source notes; it does not merge, average, or transfer values between the boundary systems.

## Street trees

Tree counts come from the NYC Parks 2005–06 and 2015–16 Street Tree Censuses. The interface lets you switch the active census wave while retaining the same NTA geography. Density is count divided by land area, not total polygon area. Street-tree counts do not represent park trees, private trees, forest, wetlands, or total canopy.

Counts, density, and change use live trees only. For 2015–16 that means records with status `Alive`; `Dead` (13,961) and `Stump` (17,654) records are published separately. For 2005–06 it means `Excellent`, `Good`, or `Poor`; `Dead` records (8,120) are published separately. The map shows 7,634 of those dead records because the other 486 have a blank NTA code and are not placed in a neighborhood. The 2005–06 file has no stump status, so the two waves do not classify removed trees identically.

The official 2005 file contains 584,252 live-tree records, but 23,541 of them carry only a blank NTA code. The project keeps the city's own code for the other 560,711 and places 5,329 of the blank-code records using their published coordinates. A record is placed only when all of these hold:

- its coordinates fall inside a standard neighborhood NTA, at least 100 feet from any NTA boundary;
- its recorded borough matches that NTA;
- its ZIP code already has at least 10 city-coded trees in that NTA;
- its address starts with a real building number; and
- no other blank-code live tree with a different address has the same coordinates, because that indicates an approximate location.

Applied to trees the city did code, the same rule accepts 387,211 records and agrees with the city's NTA code for 99.950% of them. `scripts/verify_tree_placement.py` reproduces that test. This shows that the coordinates reproduce the city's assignments; it cannot prove that each original field record was located correctly. Every placed tree is listed in `data/processed/tree_2005_placed_records.csv` with its source `objectid`, and each NTA publishes its placed count as `trees_2005_placed`. Dead blank-code records are not placed.

The remaining 18,212 live records are left out rather than guessed, giving 96.9% coverage. Because they are missing only from the earlier wave, neighborhood gains may be overstated and losses understated. The interface gives the borough share beside each neighborhood change.

The left-out trees are not spread evenly, so neighborhood changes are affected more in some boroughs than in others. Borough totals avoid the problem: they use the borough recorded for each tree and include every live tree in both waves.

| Borough | 2005–06 trees with no neighborhood | All live trees, 2005–06 | All live trees, 2015–16 | Change |
|---|---|---|---|---|
| Bronx | 5.4% | 58,759 | 80,585 | +37.1% |
| Brooklyn | 2.0% | 141,322 | 169,744 | +20.1% |
| Manhattan | 2.2% | 49,223 | 62,427 | +26.8% |
| Queens | 3.4% | 236,523 | 237,974 | +0.6% |
| Staten Island | 3.2% | 98,425 | 101,443 | +3.1% |

Citywide, live trees rose from 584,252 to 652,173 (+11.6%). The site's street-tree change finding uses these complete totals. The two waves were separate surveys, so some of the difference may come from how trees were counted. The share left out in a single neighborhood is unknown. Each NTA publishes its borough's values as `tree_2005_borough_unplaced_pct`, `borough_live_2005`, and `borough_live_2015`.

The tree-change map is colored by percent change in live trees, not by the number of trees, so large neighborhoods do not stand out only because of their size. "Little change" means within 5% either way. Percentages can look extreme where the 2005–06 count was small, so the map shows the change in trees beside each percentage and adds a note where that count was under 1,000.

Seven special-purpose NTAs have no 2015–16 street-tree records, and two of those also have none for 2005–06. They are published as missing and drawn in gray, never as zero trees.

Borough density is total live trees divided by total land area across standard neighborhood NTAs, not an average of neighborhood densities.

All official NTA records remain available on the map. Comparisons described as neighborhood rankings, citywide neighborhood benchmarks, or borough-average neighborhood density exclude 2010 NTA special-purpose codes ending in `98` or `99`, which represent areas such as airports, Rikers Island, parks, and cemeteries. Their Street Tree Census count is not a measure of all trees or shade within those areas.

## Air quality

NYC DOHMH annual PM2.5 estimates are published for health geographies such as UHF42 areas. They are modeled area estimates, not neighborhood monitors. Values must never be assigned by fuzzy name matching. A future NTA conversion must use a documented spatial or population-weighted crosswalk and report coverage.

## Heat

The atlas displays NYC DOHMH's official 2023 Heat Vulnerability Index directly. The source file's 2020 NTA codes are joined directly to NYC Planning's 2020 NTA polygons. No crosswalk, interpolation, or project-created neighborhood heat score is used. HVI ranges from 1 (lowest relative vulnerability) to 5 (highest); a lower score does not mean no heat risk. Surface temperature, green space, and household air-conditioning values shown in the panel are the values published in the same official HVI file.

The summer heat finding compares the daytime summer surface temperature published with the index, not the 1-5 score. Surface temperature describes surfaces such as pavement and roofs and is different from air temperature. In these neighborhood averages, green space and surface temperature are only weakly related, so the site does not claim that greener neighborhoods are cooler. That does not mean vegetation has no cooling effect; averages over large areas can hide it.

Green space and household air conditioning describe different dimensions of heat vulnerability. Green space is an outdoor environmental indicator; household AC is an area-level estimate of access to indoor cooling. The green-space percentage is not labeled or interpreted as tree-canopy coverage. Likewise, the separate Street Tree Census layer reports counts and density of recorded street trees, not canopy area. These measures must remain separately labeled and must not be substituted for one another.

## Interpretation

Mapped associations do not prove that trees caused heat outcomes or that observed differences reflect a specific investment history.

The optional neighborhood interpretation is generated locally from explicit rules in `assets/interpretation.mjs`; it does not call an AI model or remote interpretation service. Tree analysis reports a percentile among standard neighborhood NTAs, an area-weighted borough comparison, and exact recorded change. Heat analysis reports the official score distribution and compares the source file’s published temperature, green-space, and air-conditioning values with medians calculated across the same 197 HVI-covered 2020 NTAs. These comparisons are descriptive arithmetic, not new environmental measurements or causal findings. Automated tests run every published neighborhood through the relevant rules and reject causal or hazardous language.

## Flood vulnerability

Flood mode uses New York City's official Flood Vulnerability Index (`mrjc-v9pm`) directly on the dataset's 2020 census-tract polygons. The default flood layer is the published present storm-surge FVI (`ss_cur`), scored from 1 to 5. The inspector also reports the Flood Susceptibility to Harm and Recovery Index and the published 2050s and 2080s storm-surge scenarios. No tract-to-NTA conversion is performed.

Most tracts do not have a score for every hazard scenario. Missing means that the official dataset does not publish a score for that tract and scenario; it is not converted to zero, “low risk,” or “safe.” The FVI is an area-level relative index, not a parcel flood map, insurance determination, or prediction of a specific event.

## Planned income and screening analysis

Income context and multi-factor screening are planned, but are not part of the current published metrics. Income will retain its official source geography and reference period unless a documented, tested conversion is necessary; a converted value will be clearly identified as an estimate rather than an official neighborhood statistic.

If a combined screening method is introduced, the interface will expose its component indicators and calculation choices. The documentation will state normalization, direction, weights, missing-data handling, geographic compatibility, year alignment, and sensitivity to alternate weights. The result will be described as a project-created exploratory method and will not be presented as an official score or funding recommendation.
