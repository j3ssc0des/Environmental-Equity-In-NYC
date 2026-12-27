#!/usr/bin/env python3
"""Fail CI when the docs miss a data source, disagree with the data, or name a missing file."""
import json, re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def read(path): return (ROOT/path).read_text()
def props(name): return [f["properties"] for f in json.loads(read(f"data/processed/{name}.geojson"))["features"]]

errors=[]
sources=json.loads(read("data/sources.json"))
active=[s for s in sources if s["status"]=="active"]
pipeline=read("nyc_trees_analysis.py")

# Every dataset the build downloads must be registered as active.
registered={s["id"] for s in active}|{s["url"] for s in active if "url" in s}
downloads=set(re.findall(r"data\.cityofnewyork\.us/(?:resource|d|api/views)/([a-z0-9]{4}-[a-z0-9]{4})",pipeline))
downloads|=set(re.findall(r"https?://[^\s\"']+\.(?:csv|zip)",pipeline))
for item in sorted(downloads-registered): errors.append(f"the build downloads {item}, but data/sources.json does not list it as active")

# Every active source must be credited where readers look for it.
for path in ("README.md","docs/data-catalog.md","index.html"):
    text=read(path)
    for source in active:
        links=[source["id"],source.get("url",source["id"])]
        if source["id"]=="nyc-dohmh-hvi-nta2020": links.append("IndicatorPublic/data-features/hvi/")
        if not any(link in text for link in links): errors.append(f"{path} does not credit {source['name']} ({source['id']})")

# Numbers quoted in the docs must match the published data.
trees,flood=props("nta_environmental_snapshot"),props("census_tract_flood_vulnerability")
def total(field): return sum(p.get(field) or 0 for p in trees)
unplaced=trees[0]["tree_2005_unassigned_count"]
heat=sorted(props("nta2020_heat_vulnerability"),key=lambda p:-p["surface_temp_f"])
boroughs={p["boro_name"]:(p["borough_live_2005"],p["borough_live_2015"]) for p in trees}
growth={name:100*(after/before-1) for name,(before,after) in boroughs.items()}
city_growth=100*(sum(b for _,b in boroughs.values())/sum(a for a,_ in boroughs.values())-1)
densities=[p["density_2015"] for p in trees if p["density_2015"] is not None and not p["nta_code"].endswith(("98","99"))]
queens_hot=sum(p["boro_name"]=="Queens" for p in heat[:10])
if not 0<growth["Queens"]<1: errors.append("README.md says Queens tree growth is less than 1%, which no longer matches the data")
facts={
    "README.md":{
        "citywide tree growth":f"about {city_growth:.0f}% more living street trees", "Bronx tree growth":f"The Bronx grew about {growth['Bronx']:.0f}%",
        "street-tree density range":f"from {min(densities):,.0f} to {max(densities):,.0f}",
        "surface temperature range":f"about {heat[0]['surface_temp_f']-heat[-1]['surface_temp_f']:.0f}°F between neighborhoods",
        "hottest neighborhoods in Queens":f"{queens_hot} of the 10 hottest are in Queens",
    },
    "docs/methodology.md":{
        "dead 2015 trees":f"{total('dead_2015'):,}", "2015 stumps":f"{total('stumps_2015'):,}",
        "city-coded 2005 trees":f"{total('trees_2005')-total('trees_2005_placed'):,}",
        "placed 2005 trees":f"{total('trees_2005_placed'):,}", "unplaced 2005 trees":f"{unplaced:,}",
        **{f"{boro} trees left out":f"| {boro} | {share}% | {a:,} | {b:,} | {100*(b/a-1):+.1f}% |" for boro,share,a,b in
           sorted({(p["boro_name"],p["tree_2005_borough_unplaced_pct"],p["borough_live_2005"],p["borough_live_2015"]) for p in trees})},
        "2005 coverage":f"{trees[0]['tree_2005_mapping_coverage_pct']}%",
    },
    "docs/data-catalog.md":{
        "placed 2005 trees":f"{total('trees_2005_placed'):,}", "unplaced 2005 trees":f"{unplaced:,}",
        "tracts without a present flood score":f"{sum(p['ss_cur'] is None for p in flood):,} of {len(flood):,}",
        "NTAs without 2015 trees":f"{sum(p['trees_2015'] is None for p in trees)} of {len(trees)}",
    },
}
for path,values in facts.items():
    text=read(path)
    for label,value in values.items():
        if value not in text: errors.append(f"{path} should give {label} as {value}")

# Files named in the docs must exist.
for path in ("README.md","CLAUDE.md","docs/methodology.md","docs/data-catalog.md"):
    if not (ROOT/path).exists(): continue
    text=read(path)
    names=re.findall(r"`([\w./-]+\.(?:py|mjs|json|geojson|csv|md|html|yml|txt))`",text)
    names+=[n for n in re.findall(r"\]\(([^)#]+)\)",text) if "://" not in n]
    for name in sorted(set(names)):
        if not (ROOT/name).exists() and not (ROOT/path).parent.joinpath(name).exists():
            errors.append(f"{path} mentions {name}, which does not exist")

if errors:
    print("DOCUMENTATION CHECK FAILED\n- "+"\n- ".join(errors)); sys.exit(1)
print("Documentation check passed")
