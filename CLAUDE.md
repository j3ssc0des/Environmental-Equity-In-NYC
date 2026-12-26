# NYC Environmental Atlas: project guidelines

A public-impact project that helps New Yorkers understand environmental conditions in their neighborhoods. Residents and community groups come first.

Live site: https://j3ssc0des.github.io/Environmental-Equity-In-NYC/

## What we build

1. **Useful beats impressive.** Every feature should help someone understand their neighborhood or decide what to do next. If it doesn't, skip it.
2. **Plain language first.** A first-time visitor should get it in about 30 seconds without knowing terms like "NTA" or "HVI". Keep technical detail one click away.
3. **Works for everyone.** Design for phones, keyboards, and screen readers. Small text needs at least 4.5:1 contrast.
4. **Build with people.** Get feedback from residents or community groups before deciding on big features.

## Data and honesty

1. **Every number is traceable** to an official source, year, and geography. Register sources in `data/sources.json` and document methods in `docs/methodology.md`.
2. **Missing is never zero,** and a low or missing score never means "safe".
3. **Patterns are not causes.** Don't claim that one thing caused another.
4. **Don't mix geographies.** Trees use 2010 NTAs, heat uses 2020 NTAs, and flood uses census tracts. Any conversion must be documented, tested, and labeled as an estimate.
5. **Avoid circular comparisons.** The city's heat score already includes income, so compare income with surface temperature or green space instead.
6. **Handle race and income with care.** Describe conditions and systems. Never rank or label communities as "bad" or hopeless.
7. **No AI-generated text on the live site.** Explanations come from the tested rules in `assets/interpretation.mjs`.

## How Claude should work here

1. **Plan first.** Say what will change, why, and in which files. Wait for approval before editing.
2. **One idea per pull request,** small enough to review.
3. **Data before design.** Show the numbers before building a chart, even if the result is weak or surprising.
4. **Jessie decides** the research questions, the wording of findings, and what gets published.
5. **Ask before adding** tools, dependencies, costs, or data sources.
6. **Never push to `main` or merge** unless asked. Merging redeploys the live site.
7. **Test before saying "done",** and say plainly what failed or wasn't checked.
8. **Explain changes** well enough that Jessie could explain them to someone else.

## Checks

Use Python 3.11 and Node 20 or newer. See `README.md` for setup.

```bash
python scripts/audit_sources.py    # official sources are reachable
python nyc_trees_analysis.py       # rebuild data and map
python scripts/validate_build.py   # validate output
npm test                           # interpretation rules
npm run test:e2e                   # browser tests
```

`nyc_trees_map.html` and `data/processed/` are generated. Change `nyc_trees_analysis.py` and rebuild instead of editing them by hand.
