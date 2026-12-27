# NYC environmental data catalog

Last reviewed: 2026-12-27. “Available” means the dataset is integrated, validated, and visible. “Catalogued” means it is documented but intentionally absent from neighborhood metrics until it can be shown on its native geography.

| Domain | Dataset | Publisher | Native geography | Role |
|---|---|---|---|---|
| Green space | 2005 and 2015 Street Tree Census | NYC Parks | Tree point / 2010 NTA fields | Available |
| Canopy | Previous 2010–2017 candidate (`by9k-vhck`) | NYC Parks | Published product | Retired; source ID unavailable, replacement research required |
| Heat | 2023 Heat Vulnerability Index | NYC DOHMH | 2020 NTA | Available; direct code join to official 2020 NTA polygons |
| Flooding | NYC Flood Vulnerability Index (`mrjc-v9pm`) | NYC MOCEJ | 2020 census tract | Available on native tracts; present storm-surge map plus official scenario fields |
| Boundaries | 2010 Census tract boundaries and land area | US Census Bureau | 2010 census tract | Available; assembled into 2010 NTAs and used for tree density |
| Air | Environment & Health Data Portal (`c3uy-2p5r`) | NYC DOHMH | UHF42 and other areas | Catalogued; not shown at NTA level |
| Income | Median income in the 2023 HVI file (`MEDIAN_INCOME`) | NYC DOHMH | 2020 NTA | Catalogued; the preferred option because it needs no conversion. The file gives no margins of error |
| Income | ACS five-year B19013 | US Census Bureau | Census tract | Catalogued; not displayed because the previous 2010-NTA conversion was project-created |
| Demographics | Percent Black population in the 2023 HVI file (`PCT_BLACK_POP`) | NYC DOHMH | 2020 NTA | Catalogued; not displayed |
| Demographics | ACS poverty, age, race/ethnicity, disability, housing burden | US Census Bureau | Census tract | Planned |
| Climate resources | Cooling centers, fountains, spray showers | NYC | Point | Planned |
| Pollution | State cleanup sites, brownfields, waste transfer facilities | NYS/NYC | Point/polygon | Planned |
| Water | CSO outfalls, harbor sampling, beach advisories | NYC DEP/DOHMH | Point/site | Planned |

## Datasets in use

| Dataset | Identifier | Period | Publisher's update schedule | Missing values |
|---|---|---|---|---|
| [2015 Street Tree Census](https://data.cityofnewyork.us/d/uvpi-gqnh) | `uvpi-gqnh` | 2015–16 | Historical; not updated | 7 of 195 NTAs, all special-purpose, have no records |
| [2005 Street Tree Census](https://data.cityofnewyork.us/d/29bw-z7pj) | `29bw-z7pj` | 2005–06 | Historical; not updated | 2 of 195 NTAs have no records; 18,212 live trees could not be placed |
| [2010 tract-to-NTA table](https://data.cityofnewyork.us/d/8ius-dhrr) | `8ius-dhrr` | 2010 | Historical; not updated | None known |
| [2010 Census tract boundaries](https://www2.census.gov/geo/tiger/GENZ2010/gz_2010_36_140_00_500k.zip) | `census-gz-2010-tracts-ny` | 2010 | Fixed 2010 file | No NTA lacks land area |
| [Heat Vulnerability Index](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/) | `nyc-dohmh-hvi-nta2020` | 2023 | Not stated | None in the 197 published NTAs |
| [2020 NTA boundaries](https://data.cityofnewyork.us/d/9nt8-h7nd) | `9nt8-h7nd` | 2020 | Quarterly | None in the NTAs used |
| [Flood Vulnerability Index](https://data.cityofnewyork.us/d/mrjc-v9pm) | `mrjc-v9pm` | 2024 release | As needed | 1,848 of 2,209 tracts have no present storm-surge score |

Units and transformations are in the [methodology](methodology.md). The site rebuilds from these sources every Monday and on every merge.

Before a new dataset is integrated, record its source URL, identifier, reference period, unit, native geography, transformation method, missingness, and update schedule.

The deployed products contain no project-created crosswalk estimate or combined screening score. Tree density and change are arithmetic from published census records and official land area, including 5,329 blank-code 2005–06 trees placed by their published coordinates under a documented rule; HVI values are published directly by NYC DOHMH; FVI values are published directly by NYC MOCEJ on census tracts. A missing flood-scenario score is displayed as unavailable, never as zero risk.

## Future income and multi-factor screening module

Income context remains planned, but it will be published only after the project documents an official source, reference period, native geography, uncertainty, missingness, and any required geographic transformation. A tract-derived value must never be labeled as an official NTA median.

A future multi-factor screening view must keep every official input visible and independently selectable. Any normalization, direction, weight, aggregation, missing-data rule, and sensitivity test must be documented and reproducible. Its result must be labeled as a project-created screening method—not an official NYC score, risk assessment, eligibility decision, or causal finding.
