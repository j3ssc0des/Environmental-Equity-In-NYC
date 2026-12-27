# NYC Environmental Atlas

A public-impact site that helps New Yorkers understand environmental conditions in their neighborhoods. Residents and community groups come first, so write for a phone user who has never heard of an "NTA" or "HVI".

## How it works

A Python script turns official data into GeoJSON and a Folium map. The site is plain HTML and JavaScript with no framework or bundler, hosted on GitHub Pages.

- `nyc_trees_analysis.py`: fetches sources, builds the data and map
- `index.html`: the whole interface; loads the map in an iframe
- `assets/interpretation.mjs`: rules that write the neighborhood explanations. After editing it, update its `?v=` in `index.html` so browsers don't load an old copy; validation prints the right value
- `data/sources.json`: source registry
- `docs/methodology.md`: methods and limitations

**Don't hand-edit `nyc_trees_map.html` or `data/processed/`.** They are generated, so the next build overwrites changes. Edit the script and rebuild.

## Commands

```bash
python scripts/audit_sources.py          # sources reachable, fields unchanged
python nyc_trees_analysis.py             # rebuild data and map (needs internet)
python scripts/validate_build.py         # validate output
python scripts/verify_tree_placement.py  # check the 2005 tree-placement rule
python scripts/check_docs.py             # docs match the sources and data
npm test                                 # interpretation rules
npm run test:e2e                         # browser tests
python3 -m http.server 8000              # preview locally
```

## Data rules

- **Missing is never zero, and low or missing never means "safe".** People could make safety decisions from this site.
- **Don't mix geographies.** Trees use 2010 NTAs, heat uses 2020 NTAs, and flood uses 2020 census tracts; their boundaries don't match. Any conversion must be documented, tested, and labeled as an estimate.
- **Don't compare income with the 1-5 heat score.** The city builds that score partly from income, so the comparison is circular. Use surface temperature or green space.
- **Describe patterns, not causes.** The data can't show why a difference exists.
- **Describe conditions, not communities.** Comparing measured conditions is fine. Never describe a community itself as bad, especially alongside race or income.
- **No AI-generated text on the live site.** Explanations must come from tested rules so they can't invent facts.
- **Area averages don't describe individuals.** A hot neighborhood doesn't mean every home in it is hot, and redrawing the boundaries can change the result.
- **Show uncertainty.** Survey estimates such as income have margins of error. Show them, or say when the source doesn't publish them.
- New sources go in `data/sources.json`, with methods and limits in `docs/methodology.md`.

## GIS rules

- **Measure in EPSG:2263 (feet), never in raw latitude and longitude.** Publish GeoJSON in EPSG:4326. Use official land area for density, because polygons can include water.
- **Join on official codes, not names.** After every join, check that no areas were dropped or duplicated.
- **Map rates, not raw counts.** Larger areas have more of everything, so color by density or percent.
- **Expect nearby areas to be similar.** This can make a correlation look more certain than it is, so say so in any finding.

## Done means

- **Docs only:** links and commands are correct.
- **Interface or wording:** `npm test` and `npm run test:e2e` pass, and it was checked at phone width. Small text has at least 4.5:1 contrast.
- **Data or map:** all of the above, plus audit, rebuild, and validation. Update the methodology if a method changed.
- **Every change:** update the affected docs in the same pull request. Stale docs mislead readers and future sessions.
- Say plainly what failed or wasn't checked.

## Deploying

Merging to `main` publishes the live site, so work on a branch and open a pull request. The site also rebuilds from live sources every Monday, so an upstream data change can break a deploy without a code change.

## Known problems

- Use Python 3.11. The pinned `shapely` failed to install on 3.14.
