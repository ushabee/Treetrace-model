import sqlite3
import pandas as pd
import folium
from folium.plugins import MarkerCluster

DB = "database/treetrace.db"

def load():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM trees", conn)
    conn.close()
    return df


def map_create(df):
    m = folium.Map(location=[27.7, 85.33], zoom_start=13)

    cluster = MarkerCluster().add_to(m)

    for _, r in df.iterrows():
        color = "green" if r["health_status"] == "Healthy" else "orange" if r["health_status"] == "Moderate" else "red"

        folium.Marker(
            location=[r["latitude"], r["longitude"]],
            popup=f"{r['tree_id']} | {r['species']} | {r['priority']}",
            icon=folium.Icon(color=color)
        ).add_to(cluster)

    m.save("outputs/map.html")
    print("Map created")


if __name__ == "__main__":
    df = load()
    map_create(df)