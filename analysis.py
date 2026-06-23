import sqlite3
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from datetime import datetime

DB = "database/treetrace.db"

def load():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM trees", conn)
    conn.close()
    return df


def process(df):
    df["age"] = 2026 - df["planting_year"]
    return df


def add_geometry(df):
    df["geometry"] = df.apply(lambda r: Point(r["longitude"], r["latitude"]), axis=1)
    return gpd.GeoDataFrame(df, geometry="geometry", crs="EPSG:4326")


def assign_zones(gdf):
    zones = gpd.read_file("zones.geojson")
    joined = gpd.sjoin(gdf, zones, how="left", predicate="within")
    return joined


def save(df):
    conn = sqlite3.connect(DB)
    df.drop(columns=["geometry"], errors="ignore").to_sql("trees", conn, if_exists="replace", index=False)
    conn.close()


if __name__ == "__main__":
    df = load()
    df = process(df)
    gdf = add_geometry(df)
    gdf = assign_zones(gdf)

    print("\nTREE COUNT:", len(gdf))
    print("\nZONE WISE COUNT:")
    print(gdf["zone"].value_counts())

    print("\nHEALTH COUNT:")
    print(gdf["health_status"].value_counts())

    save(gdf)

    print("Analysis done")