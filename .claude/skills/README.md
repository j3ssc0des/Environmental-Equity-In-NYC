# Claude skills

These skills are working aids for Claude Code sessions in this repo. They are not part of the website: the build does not run them, and the deploy does not publish them.

**The atlas's accuracy is enforced by `scripts/validate_build.py` and the GitHub workflows, not by these skills.** If a skill's advice conflicts with `docs/methodology.md`, follow the methodology. For example, keep the limitations when summarizing results.

## Sources

All skills are unmodified copies, used under the MIT License.

### data-analytics-skills

From [nimrodfisher/data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills) at commit `edf0420`. Copyright (c) 2026 Nimrod Fisher; see [LICENSE-data-analytics-skills](LICENSE-data-analytics-skills).

| Skill | Use it to |
|---|---|
| `programmatic-eda` | Profile a new dataset before using it |
| `data-quality-audit` | Check completeness, duplicates, valid ranges, and freshness |
| `data-context-setup` | Write down data rules and definitions |
| `explain-methodology` | Explain a method in plain language |
| `executive-summary` | Condense results into a short summary |

### geosql

From [dekart-xyz/geosql](https://github.com/dekart-xyz/geosql) at commit `971bd64`. Copyright (c) 2026 dekart.xyz; see [LICENSE-geosql](LICENSE-geosql).

| Skill | Use it to |
|---|---|
| `geosql` | Write and check geospatial SQL, and optionally map results in Dekart |

Dekart is a separate service that is not set up for this project. Using it would upload the mapped data there.
