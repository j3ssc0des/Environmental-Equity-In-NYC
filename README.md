# NYC Environmental Atlas

[View the deployed site](https://j3ssc0des.github.io/Environmental-Equity-In-NYC)

Created by [Jessie You](https://github.com/j3ssc0des).

An expanding, source-transparent atlas of New York City environmental conditions. It currently presents the 2005–06 and 2015–16 NYC Street Tree Censuses, NYC DOHMH's official 2023 Heat Vulnerability Index, and NYC's Flood Vulnerability Index on their native official geographies.

## Research objective

This project asks how neighborhood-scale environmental conditions vary across New York City and how public data can be compared without erasing differences in geography, time period, or measurement. It is designed as an exploratory research and communication tool—not a causal analysis, risk assessment, or official equity designation.

The current release focuses on three questions:

- How did recorded street-tree counts and density change between the 2005–06 and 2015–16 censuses?
- How does the official 2023 Heat Vulnerability Index vary across 2020 NTAs?
- How does NYC's official Flood Vulnerability Index vary across 2020 census tracts and future storm-surge scenarios?

### What this does not measure yet

Despite the repository name, the atlas does not currently include income, race, or other demographic data. It shows how environmental conditions vary by place, not who is affected or whether those conditions are equitable. Income context is planned; see the [data catalog](docs/data-catalog.md).

## Current module

- Live street-tree counts and density, with dead trees and stumps listed separately
- Historical tree change, mapped by percent and shown with exact counts
- Official 2023 Heat Vulnerability Index scores and published component values
- Official present and future Flood Vulnerability Index scenario values
- Separate, explicitly labeled 2010 NTA, 2020 NTA, and 2020 census-tract geographies
- A compact map-first interface with expandable neighborhood details
- A persistent interpretation sidebar with source-bound neighborhood narratives
- A predictive, keyboard-accessible neighborhood search that preserves location across metrics
- Combined location reports with separate tree, heat, and flood records
- A deterministic explanation engine that runs entirely in the browser with no API key or usage fees
- Validated GeoJSON products used by the map, findings, downloads, and localhost preview

Street trees are not total canopy, and an HVI score of 1 does not mean no heat risk. Read [methodology](docs/methodology.md) before interpreting results.

## Research use

The atlas prioritizes reproducibility and interpretive caution. Source datasets are registered in `data/sources.json`; derived products are validated before deployment; and descriptive comparisons are kept separate from causal or policy claims. The [methodology](docs/methodology.md) documents geographic compatibility, missingness, transformations, and limitations.

## Roadmap

The [data catalog](docs/data-catalog.md) tracks official heat, flooding, canopy, air, pollution, water, health, and community-vulnerability sources. Trees, heat, and NYC's Flood Vulnerability Index are now published on their native official geographies. A dataset is promoted only after its geography, uncertainty, transformation, missingness behavior, and update cadence are documented and tested.

The optional interpretation disclosure uses transparent rules, links directly to public sources, and states each metric's limitations. It runs locally in the visitor's browser, so the deployed site needs no API key, serverless function, paid AI service, or credit card.

## Reliability

- `data/sources.json` is the source registry.
- `scripts/verify_tree_placement.py` tests the 2005 tree-placement rule against every tree the city already coded.
- `scripts/audit_sources.py` checks availability and schema drift.
- `scripts/check_docs.py` fails pull requests when the docs miss a source, disagree with the data, or point to a missing file.
- Pull requests build from official sources and validate output without deploying.
- `main` deploys to GitHub Pages only after rebuilding, validating, and passing the browser tests.
- A weekly scheduled build detects upstream changes.
- Builds fail closed when an official source is unavailable; there is no demo fallback.
- Playwright exercises metric switching, legends, map clicks, search replacement, report downloads, and mobile layout in Chromium.

## Local build

You need Python 3.11 (the pinned packages failed to install on 3.14) and Node 20 or newer.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm ci
npx playwright install chromium
python scripts/audit_sources.py
python nyc_trees_analysis.py
python scripts/validate_build.py
python scripts/check_docs.py
npm test
npm run test:e2e
python3 -m http.server 8000
```

Then open `http://127.0.0.1:8000/`. The interface reads validated GeoJSON directly and fails closed if it is unavailable, so it cannot silently fall back to old embedded defaults.

## Primary sources

- [NYC Street Tree Census 2015](https://data.cityofnewyork.us/d/uvpi-gqnh)
- [NYC Street Tree Census 2005](https://data.cityofnewyork.us/d/29bw-z7pj)
- [2010 tract-to-NTA crosswalk](https://data.cityofnewyork.us/d/8ius-dhrr)
- [2010 Census tract boundaries and land area](https://www.census.gov/geographies/mapping-files/time-series/geo/carto-boundary-file.html) from the US Census Bureau ([file](https://www2.census.gov/geo/tiger/GENZ2010/gz_2010_36_140_00_500k.zip))
- [NYC DOHMH Heat Vulnerability Index 2023](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/)
- [NYC Planning 2020 Neighborhood Tabulation Areas](https://data.cityofnewyork.us/d/9nt8-h7nd)
- [NYC Flood Vulnerability Index](https://data.cityofnewyork.us/d/mrjc-v9pm)

## License

Code is released under the [MIT License](LICENSE). Source datasets remain subject to the terms of their respective publishers.
