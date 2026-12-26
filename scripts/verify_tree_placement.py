#!/usr/bin/env python3
"""Test the placement rule on every 2005-06 tree whose NTA the city already published.

Downloads the full census (about 70 MB) unless given a CSV path. Fails if the rule
disagrees with the city's own codes more than 0.5% of the time.
"""
import io
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

from tree_placement import FIELDS, screen_records, supported_zip_pairs

ROOT = Path(__file__).resolve().parents[1]
if len(sys.argv) > 1:
    source = sys.argv[1]
else:
    response = requests.get(
        "https://data.cityofnewyork.us/resource/29bw-z7pj.csv",
        params={"$select": ",".join(FIELDS + ["nta"]), "$limit": "1000000"}, timeout=600,
    )
    response.raise_for_status()
    source = io.StringIO(response.text)
trees = pd.read_csv(source, dtype=str, keep_default_na=False)
trees["city_code"] = trees["nta"].str.strip()
coded = trees[trees["city_code"] != ""]
boundaries = gpd.read_file(ROOT / "data/processed/nta_environmental_snapshot.geojson")
counts = coded.groupby(["zipcode", "city_code"]).size().rename("trees").reset_index()
pairs = supported_zip_pairs(counts.rename(columns={"city_code": "nta_code"}))

checked = screen_records(coded, boundaries, pairs)
checked = checked[checked["accepted"]].merge(coded[["objectid", "city_code"]], on="objectid")
agreement = 100 * (checked["nta_code"] == checked["city_code"]).mean()
print(f"City-coded trees passing the rule: {len(checked):,} of {len(coded):,}")
print(f"Agreement with the city's NTA code: {agreement:.3f}%")
uncoded = trees[(trees["city_code"] == "") & (trees["status"] != "Dead")]
print(f"Uncoded live trees placed: {screen_records(uncoded, boundaries, pairs)['accepted'].sum():,} of {len(uncoded):,}")
sys.exit(0 if agreement >= 99.5 else 1)
