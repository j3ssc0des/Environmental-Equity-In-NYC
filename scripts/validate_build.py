#!/usr/bin/env python3
"""Fail CI when a generated site is incomplete, demo-backed, or misleading."""
import csv, hashlib, json, re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/processed/nta_environmental_snapshot.geojson"
HEAT_DATA=ROOT/"data/processed/nta2020_heat_vulnerability.geojson"
PLACED_TREES=ROOT/"data/processed/tree_2005_placed_records.csv"
FLOOD_DATA=ROOT/"data/processed/census_tract_flood_vulnerability.geojson"
# Fixed totals from the official, completed tree censuses.
CENSUS_2015_TOTALS={"trees_2015":652173,"dead_2015":13961,"stumps_2015":17654}
CITY_CODED_LIVE_2005=560711
NYC_COUNTIES=("36005","36047","36061","36081","36085")
errors=[]
if not DATA.exists(): errors.append("processed GeoJSON is missing")
else:
    features=json.loads(DATA.read_text()).get("features",[])
    props=[f.get("properties",{}) for f in features]
    if len(features)<190: errors.append(f"expected at least 190 NTAs; found {len(features)}")
    if any(p.get("data_mode")!="official" for p in props): errors.append("demo data detected")
    if len({p.get("nta_code") for p in props}) != len(features): errors.append("duplicate NTA rows detected")
    for year in (2005, 2015):
        counts=[f"trees_{year}",f"dead_{year}"]+(["stumps_2015"] if year==2015 else [])
        for p in props:
            code=str(p.get("nta_code")); missing=[p.get(c) is None for c in counts+[f"density_{year}"]]
            if any(missing) and not all(missing): errors.append(f"{code} has partial {year} tree data")
            if any(missing) and not code.endswith(("98","99")): errors.append(f"standard neighborhood {code} lacks {year} tree data")
            if any(p.get(c) is not None and p[c]<0 for c in counts): errors.append(f"{code} has a negative {year} tree count")
    for p in props:
        a,b=p.get("trees_2005"),p.get("trees_2015")
        if p.get("tree_change")!=(None if a is None or b is None else b-a): errors.append(f"{p.get('nta_code')} tree change does not match its live counts")
    if not all(sum(p.get(c) or 0 for p in props)>0 for c in ("dead_2005","dead_2015","stumps_2015")):
        errors.append("dead tree and stump counts are missing")
    no_area=[p.get("nta_code") for p in props if not (p.get("area_km2") or 0)>0]
    if no_area: errors.append(f"tree NTAs have missing or zero land area: {no_area}")
    total_area=sum(p.get("area_km2") or 0 for p in props)
    if not 775<=total_area<=795: errors.append(f"total land area is {total_area:.2f} km²; expected 775-795 (NYC is about 783.8)")
    for field,expected in CENSUS_2015_TOTALS.items():
        total=sum(p.get(field) or 0 for p in props)
        if total!=expected: errors.append(f"{field} total is {total}; the official census total is {expected}")
    placed_total=sum(p.get("trees_2005_placed") or 0 for p in props)
    city_coded=sum(p.get("trees_2005") or 0 for p in props)-placed_total
    if city_coded!=CITY_CODED_LIVE_2005:
        errors.append(f"2005 live trees minus placed trees is {city_coded}; the official city-coded total is {CITY_CODED_LIVE_2005}")
    if not PLACED_TREES.exists(): errors.append("list of coordinate-placed 2005 trees is missing")
    else:
        with PLACED_TREES.open(newline="") as handle: placed=list(csv.DictReader(handle))
        if len(placed)!=placed_total: errors.append(f"placed 2005 tree total is {placed_total}, but {len(placed)} are listed")
        listed={}
        for row in placed: listed[row["nta_code"]]=listed.get(row["nta_code"],0)+1
        published={p["nta_code"]:p["trees_2005_placed"] for p in props if p.get("trees_2005_placed")}
        if not placed or listed!=published: errors.append("placed 2005 trees do not match the published neighborhood counts")
        if len({row["objectid"] for row in placed})!=len(placed): errors.append("a placed 2005 tree is listed twice")
        if any(int(row["boundary_ft"])<100 or row["status"]=="Dead" or row["nta_code"].endswith(("98","99")) for row in placed):
            errors.append("a placed 2005 tree breaks the placement rule")
    if any(p.get("dataset_geography")!="NTA2010" or p.get("geography_vintage")!=2010 for p in props):
        errors.append("tree data are not on their native 2010 NTA geography")
    retired_fields={"median_income","income_coverage_pct","income_estimated","underserved",
                    "screening_score_method","investment_eligible","equity_label","pm25"}
    leaked_fields=sorted({key for p in props for key in p if key in retired_fields})
    if leaked_fields: errors.append(f"retired estimated/screening fields remain published: {leaked_fields}")
    if any("heat_proxy" in p or "heat_proxy_method" in p for p in props):
        errors.append("retired duplicate tree-and-income proxy remains in published data")
    tree_years={p.get("tree_source_year") for p in props}
    if tree_years != {2015}: errors.append(f"unexpected tree source years: {sorted(tree_years, key=str)}")
    history_coverage={p.get("tree_2005_mapping_coverage_pct") for p in props}
    if None in history_coverage or len(history_coverage)!=1:
        errors.append(f"2005 tree mapping coverage metadata is inconsistent: {history_coverage}")
    elif float(next(iter(history_coverage)))<95:
        errors.append(f"2005 tree mapping coverage is too low: {history_coverage}")
    if any(p.get("tree_2005_unassigned_count") is None for p in props):
        errors.append("2005 unassigned tree count metadata is missing")
    borough_shares={(p.get("boro_name"),p.get("tree_2005_borough_unplaced_pct")) for p in props}
    if len(borough_shares)!=5 or any(not isinstance(share,(int,float)) or not 0<=share<=10 for _,share in borough_shares):
        errors.append(f"borough shares of left-out 2005 trees are missing or inconsistent: {sorted(borough_shares,key=str)}")
    borough_totals={(p.get("boro_name"),p.get("borough_live_2005"),p.get("borough_live_2015")) for p in props}
    if len(borough_totals)!=5 or any(None in row for row in borough_totals): errors.append("borough tree totals are missing or inconsistent")
    else:
        if sum(row[1] for row in borough_totals)!=city_coded+placed_total+props[0]["tree_2005_unassigned_count"]:
            errors.append("2005 borough totals do not include every live tree")
        if sum(row[2] for row in borough_totals)!=CENSUS_2015_TOTALS["trees_2015"]: errors.append("2015 borough totals do not include every live tree")
if not HEAT_DATA.exists(): errors.append("official HVI GeoJSON is missing")
else:
    heat_features=json.loads(HEAT_DATA.read_text()).get("features",[])
    heat_props=[f.get("properties",{}) for f in heat_features]
    if len(heat_features)!=197: errors.append(f"expected 197 official HVI NTAs; found {len(heat_features)}")
    if len({p.get("nta_code") for p in heat_props})!=len(heat_features): errors.append("duplicate HVI NTA codes detected")
    if any(p.get("data_mode")!="official" for p in heat_props): errors.append("non-official HVI data detected")
    if any(p.get("dataset_geography")!="NTA2020" or p.get("geography_vintage")!=2020 for p in heat_props):
        errors.append("HVI geography is not native 2020 NTA")
    if any(p.get("hvi_source_year")!=2023 for p in heat_props): errors.append("unexpected HVI source year")
    if any(not isinstance(p.get("hvi_score"),int) or not 1<=p["hvi_score"]<=5 for p in heat_props):
        errors.append("HVI score is outside the official 1-5 range")
    for field,low,high in (("surface_temp_f",60,120),("greenspace_pct",0,100),("households_ac_pct",0,100)):
        if any(type(p.get(field)) not in (int,float) or not low<=p[field]<=high for p in heat_props):
            errors.append(f"HVI field {field} is not a number from {low} to {high}")
    if any("estimated" in key.lower() for p in heat_props for key in p):
        errors.append("estimated field appears in native HVI product")
if not FLOOD_DATA.exists(): errors.append("official FVI GeoJSON is missing")
else:
    flood_features=json.loads(FLOOD_DATA.read_text()).get("features",[])
    flood_props=[f.get("properties",{}) for f in flood_features]
    if len(flood_features)!=2209: errors.append(f"expected 2209 official FVI tracts; found {len(flood_features)}")
    if len({p.get("geoid") for p in flood_props})!=len(flood_features): errors.append("duplicate FVI tract GEOIDs detected")
    if any(p.get("data_mode")!="official" or p.get("dataset_geography")!="CensusTract" for p in flood_props):
        errors.append("non-official or transformed FVI geography detected")
    bad_geoids=[p.get("geoid") for p in flood_props
                if not re.fullmatch(r"[0-9]{11}",str(p.get("geoid"))) or not str(p.get("geoid")).startswith(NYC_COUNTIES)]
    if bad_geoids: errors.append(f"{len(bad_geoids)} FVI tract GEOIDs are not 11-digit NYC codes, e.g. {bad_geoids[:3]}")
    def expected_tract_name(geoid):
        suffix="" if geoid[9:]=="00" else f".{geoid[9:]}"
        return f"Census tract {int(geoid[5:9])}{suffix}"
    misnamed=[p.get("geoid") for p in flood_props if p.get("geoid") not in bad_geoids and p.get("tract_name")!=expected_tract_name(str(p.get("geoid")))]
    if misnamed: errors.append(f"{len(misnamed)} FVI tract names do not match their GEOIDs, e.g. {misnamed[:3]}")
    for field in ("fshri","ss_cur","ss_50s","ss_80s","tid_20s","tid_50s","tid_80s"):
        if any(p.get(field) is not None and (not isinstance(p[field],int) or not 1<=p[field]<=5) for p in flood_props):
            errors.append(f"FVI field {field} is outside the official 1-5 range")
html=(ROOT/"index.html").read_text()
map_html=(ROOT/"nyc_trees_map.html").read_text()
preview=re.search(r'property="og:image" content="https://j3ssc0des\.github\.io/Environmental-Equity-In-NYC/([^"]+)"',html)
if not preview or not (ROOT/preview.group(1)).exists(): errors.append("the link preview image is missing")
# Browsers keep old files for up to 10 minutes. The version changes with the file, so a new page never loads an old one.
rules_version=hashlib.sha256((ROOT/"assets/interpretation.mjs").read_bytes()).hexdigest()[:10]
if f"./assets/interpretation.mjs?v={rules_version}'" not in html:
    errors.append(f"index.html must import ./assets/interpretation.mjs?v={rules_version} (the file changed, so its version must too)")
for forbidden in (">LIVE<", "hazardous", "safe limit", "receive less investment",
                  "LOWER RISK", "NYC Healthy Benchmark", "investment_eligible !== false", "sidewalk shade", "\u2014"):
    if forbidden.lower() in html.lower(): errors.append(f"unsupported UI language remains: {forbidden}")
for required in ("data/processed/nta_environmental_snapshot.geojson",
                 "data/processed/nta2020_heat_vulnerability.geojson",
                 "data/processed/census_tract_flood_vulnerability.geojson",
                 "Official source geographies",
                 'id="download-report"', 'Download report',
                 'data-tab="heat"', 'NTA2020', 'Heat Vulnerability Index (2023)',
                 'data-tab="flood"', 'CensusTract', 'Flood Vulnerability',
                 "select_at_location", "sourceGeography", "resolveReportRecord",
                 "COMBINED LOCATION REPORT", 'role="combobox"', "renderSearchSuggestions"):
    if required not in html: errors.append(f"required UI safeguard is missing: {required}")
pipeline=(ROOT/"nyc_trees_analysis.py").read_text()
for forbidden in ("Heat Risk:", "Urban Heat Vulnerability", "Underserved Index"):
    if forbidden in pipeline: errors.append(f"unsupported map language remains: {forbidden}")
for forbidden in ("CartoDB dark_matter", "CartoDB positron"):
    if forbidden in pipeline: errors.append(f"retired basemap remains in build: {forbidden}")
for forbidden in ("basemaps.cartocdn.com", "Dark (default)", '"Light"'):
    if forbidden in map_html: errors.append(f"retired basemap remains in generated map: {forbidden}")
if "Tree Density Heatmap" in map_html: errors.append("retired centroid heatmap remains in generated map")
if "https://tile.openstreetmap.org/{z}/{x}/{y}.png" not in map_html:
    errors.append("OpenStreetMap street basemap is missing")
interpretation=(ROOT/"assets/interpretation.mjs").read_text()
for required in ("buildInterpretation", "official 2023 Heat Vulnerability Index score",
                 "standard neighborhood NTAs", "borough’s area-weighted density",
                 "HVI-area median", "establish causation"):
    if required not in interpretation: errors.append(f"local interpretation safeguard is missing: {required}")
published_text=(ROOT/"index.html").read_text()+interpretation
for forbidden in ("OPENAI_API_KEY", "api.openai.com", "ATLAS_AI_ENDPOINT", "AI interpretation"):
    if forbidden.lower() in published_text.lower(): errors.append(f"remote AI dependency remains: {forbidden}")
if re.search(r"sk-[A-Za-z0-9_-]{16,}", published_text):
    errors.append("an API-key-like value appears in published source")
if errors:
    print("BUILD VALIDATION FAILED\n- "+"\n- ".join(errors)); sys.exit(1)
print("Build validation passed")
