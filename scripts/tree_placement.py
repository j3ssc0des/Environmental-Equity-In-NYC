"""Place 2005-06 tree records that lack an NTA code, only when the record backs it up.

Shared by the build and by scripts/verify_tree_placement.py, so the published rule
and the tested rule cannot drift apart.
"""
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

MIN_BOUNDARY_FT = 100
MIN_ZIP_SUPPORT = 10
BOROUGHS = {"1": "Manhattan", "2": "Bronx", "3": "Brooklyn", "4": "Queens", "5": "Staten Island"}
FIELDS = ["objectid", "status", "borocode", "zipcode", "address", "latitude", "longitude"]


def supported_zip_pairs(zip_nta_counts):
    """(ZIP, NTA) pairs with enough city-coded trees. Needs zipcode, nta_code, trees."""
    totals = zip_nta_counts.groupby(["zipcode", "nta_code"])["trees"].sum()
    return set(totals[totals >= MIN_ZIP_SUPPORT].index)


def screen_records(records, boundaries, zip_pairs):
    """Return records with coordinates, their containing NTA, and whether every rule passes."""
    frame = records[FIELDS].copy()
    for column in ("latitude", "longitude"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame[frame["latitude"].gt(1)].reset_index(drop=True)
    points = gpd.GeoDataFrame(
        frame, geometry=gpd.points_from_xy(frame["longitude"], frame["latitude"]), crs="EPSG:4326"
    )
    joined = gpd.sjoin(
        points, boundaries[["nta_code", "nta_name", "boro_name", "geometry"]],
        predicate="within", how="left",
    ).drop_duplicates("objectid").reset_index(drop=True)

    segments = []
    for line in boundaries.to_crs("EPSG:2263").boundary.explode(index_parts=False):
        xy = shapely.get_coordinates(line)
        segments.append(shapely.linestrings(np.stack([xy[:-1], xy[1:]], axis=1)))
    index, distance = shapely.STRtree(np.concatenate(segments)).query_nearest(
        joined.to_crs("EPSG:2263").geometry.values, return_distance=True, all_matches=False
    )
    joined["boundary_ft"] = pd.Series(distance, index=index[0])

    # Different addresses on one point mean the location was only approximate.
    addresses = joined["address"].fillna("").str.strip().str.upper()
    shared = addresses.groupby([joined["latitude"], joined["longitude"]]).transform("nunique")
    joined["accepted"] = (
        joined["nta_code"].notna()
        & ~joined["nta_code"].fillna("").str.contains(r"9[89]$")
        & joined["boundary_ft"].ge(MIN_BOUNDARY_FT)
        & joined["borocode"].map(BOROUGHS).eq(joined["boro_name"])
        & pd.Series([pair in zip_pairs for pair in zip(joined["zipcode"], joined["nta_code"])], index=joined.index)
        & addresses.str.match(r"[1-9]")
        & shared.eq(1)
    )
    return joined
