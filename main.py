import sqlite3
import pandas as pd
import folium
from folium.plugins import MarkerCluster, Fullscreen, Search

DB = "database/treetrace.db"


# ---------------------------
# LOAD DATA
# ---------------------------
def load():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM trees", conn)
    conn.close()
    return df


# ---------------------------
# LEGEND
# ---------------------------
def add_legend(m):
    legend_html = """
    <div style="
        position: fixed;
        bottom: 50px;
        left: 50px;
        z-index:9999;
        background-color:white;
        padding:10px;
        border:2px solid grey;
        font-size:14px;
        border-radius:8px;
    ">
    <b>Tree Health Legend</b><br>
    <i style="color:green">●</i> Healthy<br>
    <i style="color:orange">●</i> Moderate<br>
    <i style="color:red">●</i> Damaged
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))


# ---------------------------
# DASHBOARD
# ---------------------------
def add_dashboard(m, df):
    total = len(df)
    healthy = len(df[df["health_status"] == "Healthy"])
    moderate = len(df[df["health_status"] == "Moderate"])
    damaged = len(df[df["health_status"] == "Damaged"])

    dashboard = f"""
    <div style="
        position: fixed;
        top: 10px;
        left: 10px;
        z-index:9999;
        background:white;
        padding:12px;
        border-radius:10px;
        box-shadow: 0 0 10px rgba(0,0,0,0.3);
        font-size:14px;
    ">
    <b>🌳 Tree Dashboard</b><br>
    Total: {total}<br>
    🟢 Healthy: {healthy}<br>
    🟠 Moderate: {moderate}<br>
    🔴 Damaged: {damaged}
    </div>
    """

    m.get_root().html.add_child(folium.Element(dashboard))


# ---------------------------
# MAP CREATION
# ---------------------------
def create_map(df):

    # 🛰️ Satellite view (you can change tiles if you want)
    m = folium.Map(
        location=[27.7, 85.33],
        zoom_start=13,
        tiles="Esri.WorldImagery"
    )

    Fullscreen().add_to(m)
    cluster = MarkerCluster().add_to(m)

    # -----------------------
    # SEARCH FEATURE
    # -----------------------
    search_layer = folium.FeatureGroup(name="Search Layer")

    # -----------------------
    # MARKERS
    # -----------------------
    for _, r in df.iterrows():

        color = (
            "green" if r["health_status"] == "Healthy"
            else "orange" if r["health_status"] == "Moderate"
            else "red"
        )

        popup_html = f"""
        <div style="font-family:Arial; width:220px">
            <h4>{r['tree_id']}</h4>
            <b>Species:</b> {r['species']}<br>
            <b>Age:</b> {r.get('age','-')}<br>
            <b>Health:</b> {r['health_status']}<br>
            <b>CO2:</b> {r['co2']:.2f}<br>
            <b>Priority:</b> {r['priority']}<br><br>

            <button onclick="alert('Selected Tree: {r['tree_id']}')">
                Select Tree
            </button>
        </div>
        """

        # Main marker (clustered)
        folium.Marker(
            [r["latitude"], r["longitude"]],
            popup=folium.Popup(popup_html, max_width=250),
            icon=folium.Icon(color=color)
        ).add_to(cluster)

        # Search marker (hidden layer)
        folium.Marker(
            [r["latitude"], r["longitude"]],
            popup=r["tree_id"],
            icon=folium.Icon(color="blue")
        ).add_to(search_layer)

    search_layer.add_to(m)

    # search tool
    Search(
        layer=search_layer,
        search_label="popup",
        placeholder="Search Tree ID...",
        collapsed=False
    ).add_to(m)

    # -----------------------
    # UI ELEMENTS
    # -----------------------
    add_legend(m)
    add_dashboard(m, df)

    # -----------------------
    # SAVE
    # -----------------------
    m.save("outputs/map.html")
    print("Map upgraded → outputs/map.html")


# ---------------------------
# RUN
# ---------------------------
if __name__ == "__main__":
    df = load()
    create_map(df)