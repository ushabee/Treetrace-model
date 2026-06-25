import sqlite3
import pandas as pd
import streamlit as st
import folium
import plotly.express as px

from streamlit_folium import st_folium
from folium.plugins import MarkerCluster

# ----------------------------
# PAGE CONFIG
# ----------------------------
st.set_page_config(page_title="TreeTrace GIS", layout="wide")

DB = "database/treetrace.db"

# ----------------------------
# SESSION STATE
# ----------------------------
if "selected_tree" not in st.session_state: st.session_state.selected_tree = None
if "chart_species" not in st.session_state: st.session_state.chart_species = None
if "chart_zone"    not in st.session_state: st.session_state.chart_zone    = None
if "chart_health"  not in st.session_state: st.session_state.chart_health  = None

# ----------------------------
# CUSTOM CSS
# ----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', 'Segoe UI', sans-serif; }

.tt-header { text-align:center; padding:1.4rem 0 0.6rem; }
.tt-header h1 { color:#1a3a2a; font-size:2rem; font-weight:700;
    letter-spacing:-0.5px; margin-bottom:0.2rem; }
.tt-header p { color:#6b7280; font-size:0.88rem; margin:0;
    letter-spacing:0.03em; text-transform:uppercase; }
.tt-divider { border:none; border-top:1px solid #e5e7eb; margin:0.6rem 0 1.2rem; }

.panel-title { font-size:0.70rem; font-weight:700; color:#9ca3af;
    text-transform:uppercase; letter-spacing:0.09em; margin-bottom:0.5rem; }

.stat-card { border-radius:10px; padding:10px 14px; margin-bottom:8px; }
.stat-card .label { font-size:0.72rem; font-weight:600; text-transform:uppercase;
    letter-spacing:0.06em; margin-bottom:2px; }
.stat-card .value { font-size:1.45rem; font-weight:700; line-height:1.2; }

.card-total  { background:#eef2ff; border-left:4px solid #6366f1; }
.card-total  .label { color:#6366f1; } .card-total  .value { color:#3730a3; }
.card-green  { background:#f0fdf4; border-left:4px solid #22c55e; }
.card-green  .label { color:#16a34a; } .card-green  .value { color:#15803d; }
.card-orange { background:#fff7ed; border-left:4px solid #f97316; }
.card-orange .label { color:#ea580c; } .card-orange .value { color:#c2410c; }
.card-red    { background:#fef2f2; border-left:4px solid #ef4444; }
.card-red    .label { color:#dc2626; } .card-red    .value { color:#b91c1c; }
.card-teal   { background:#f0fdfa; border-left:4px solid #14b8a6; }
.card-teal   .label { color:#0d9488; } .card-teal   .value { color:#0f766e; }

.legend-box { background:#f8fafc; border:1px solid #e2e8f0;
    border-radius:10px; padding:10px 14px; margin-top:6px; }
.legend-row { display:flex; align-items:center; font-size:0.83rem;
    color:#374151; margin-bottom:5px; }
.legend-dot { width:12px; height:12px; border-radius:50%;
    margin-right:9px; flex-shrink:0; }

.tree-detail { background:#f8fafc; border:1px solid #e2e8f0;
    border-radius:10px; padding:12px 14px; margin-top:10px; font-size:0.82rem;
    line-height:1.9; color:#374151; }
.tree-detail b { color:#1a3a2a; }
</style>
""", unsafe_allow_html=True)

# ----------------------------
# LOAD DATA
# ----------------------------
@st.cache_data
def load_data():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM trees", conn)
    conn.close()
    return df

df = load_data()

# ----------------------------
# HEADER
# ----------------------------
st.markdown("""
<div class="tt-header">
    <h1>TreeTrace GIS</h1>
    <p>Urban Tree Monitoring · Kathmandu</p>
</div>
<hr class="tt-divider">
""", unsafe_allow_html=True)

# ----------------------------
# LAYOUT
# ----------------------------
left, center, right = st.columns([1.2, 2.8, 1.2])

# ----------------------------
# LEFT — Filters + Legend + Tree detail
# ----------------------------
with left:
    st.markdown('<p class="panel-title">Filters</p>', unsafe_allow_html=True)

    search_id = st.text_input("🔍 Tree ID", placeholder="e.g. T-042")

    health_filter   = st.selectbox("Health Status", ["All"] + sorted(df["health_status"].dropna().unique().tolist()))
    priority_filter = st.selectbox("Priority",      ["All"] + sorted(df["priority"].dropna().unique().tolist()))
    species_filter  = st.selectbox("Species",       ["All"] + sorted(df["species"].dropna().unique().tolist()))
    zone_filter     = st.selectbox("Zone",          ["All"] + sorted(df["zone"].dropna().unique().tolist()))

    # Active chart filters
    active = []
    if st.session_state.chart_species: active.append(("Species", "chart_species"))
    if st.session_state.chart_zone:    active.append(("Zone",    "chart_zone"))
    if st.session_state.chart_health:  active.append(("Health",  "chart_health"))

    if active:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="panel-title">Chart Filters Active</p>', unsafe_allow_html=True)
        for label, key in active:
            val = st.session_state[key]
            cols = st.columns([3, 1])
            cols[0].markdown(f'<span style="font-size:0.8rem;color:#374151;">{label}: <b>{val}</b></span>', unsafe_allow_html=True)
            if cols[1].button("✕", key=f"clear_{key}"):
                st.session_state[key] = None
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="panel-title">Map Legend</p>', unsafe_allow_html=True)
    st.markdown("""
    <div class="legend-box">
        <div class="legend-row">
            <div class="legend-dot" style="background:#22c55e;"></div> Healthy
        </div>
        <div class="legend-row">
            <div class="legend-dot" style="background:#f97316;"></div> Moderate
        </div>
        <div class="legend-row">
            <div class="legend-dot" style="background:#ef4444;"></div> Damaged
        </div>
        <div class="legend-row">
            <div class="legend-dot" style="background:transparent;border:2.5px solid #1f4e79;"></div> Selected
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Selected tree detail card
    if st.session_state.selected_tree is not None:
        tid = st.session_state.selected_tree
        row = df[df["tree_id"] == tid]
        if not row.empty:
            r = row.iloc[0]
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="panel-title">Selected Tree</p>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="tree-detail">
                <b>ID:</b> {r['tree_id']}<br>
                <b>Species:</b> {r['species']}<br>
                <b>Age:</b> {r['age']} yrs<br>
                <b>Planted:</b> {r['planting_year']}<br>
                <b>Health:</b> {r['health_status']}<br>
                <b>Priority:</b> {r['priority']}<br>
                <b>Zone:</b> {r['zone']}<br>
                <b>CO₂:</b> {r['co2']} kg/yr
            </div>
            """, unsafe_allow_html=True)
            if st.button("✕ Clear selection", use_container_width=True):
                st.session_state.selected_tree = None
                st.rerun()

# ----------------------------
# FILTER LOGIC
# ----------------------------
filtered = df.copy()

if search_id:
    filtered = filtered[filtered["tree_id"].astype(str).str.contains(search_id, case=False, na=False)]
if health_filter != "All":
    filtered = filtered[filtered["health_status"] == health_filter]
if priority_filter != "All":
    filtered = filtered[filtered["priority"] == priority_filter]
if species_filter != "All":
    filtered = filtered[filtered["species"] == species_filter]
if zone_filter != "All":
    filtered = filtered[filtered["zone"] == zone_filter]

if st.session_state.chart_species:
    filtered = filtered[filtered["species"] == st.session_state.chart_species]
if st.session_state.chart_zone:
    filtered = filtered[filtered["zone"] == st.session_state.chart_zone]
if st.session_state.chart_health:
    filtered = filtered[filtered["health_status"] == st.session_state.chart_health]

# ----------------------------
# MAP
# ----------------------------
with center:
    st.markdown('<p class="panel-title">Map View</p>', unsafe_allow_html=True)

    locate_tree = st.session_state.selected_tree

    center_lat = filtered["latitude"].mean() if not filtered.empty else 27.7172
    center_lon = filtered["longitude"].mean() if not filtered.empty else 85.3240

    if locate_tree is not None:
        sel_row = df[df["tree_id"] == locate_tree]
        if not sel_row.empty:
            center_lat = sel_row.iloc[0]["latitude"]
            center_lon = sel_row.iloc[0]["longitude"]

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=14 if locate_tree else 13,
        tiles="CartoDB positron"
    )

    cluster = MarkerCluster().add_to(m)

    for _, row in filtered.iterrows():
        if row["health_status"] == "Healthy":
            color = "#22c55e"
        elif row["health_status"] == "Moderate":
            color = "#f97316"
        else:
            color = "#ef4444"

        popup_html = f"""
        <div style="font-family:'Inter',sans-serif;font-size:12px;line-height:1.8;min-width:160px;">
            <b style="font-size:13px;color:#1a3a2a;">Tree {row['tree_id']}</b><br>
            <span style="color:#4b7a5e;">🌿 {row['species']}</span><br>
            <hr style="border:none;border-top:1px solid #e5e7eb;margin:4px 0;">
            <b>Age:</b> {row['age']} yrs &nbsp;|&nbsp; <b>Planted:</b> {row['planting_year']}<br>
            <b>Health:</b> {row['health_status']}<br>
            <b>Priority:</b> {row['priority']}<br>
            <b>Zone:</b> {row['zone']}<br>
            <b>CO₂:</b> {row['co2']} kg/yr
        </div>
        """

        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=6,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.85,
            popup=folium.Popup(popup_html, max_width=220)
        ).add_to(cluster)

        if locate_tree is not None and str(row["tree_id"]) == str(locate_tree):
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=16,
                color="#1f4e79",
                weight=3,
                fill=False
            ).add_to(m)

    st_folium(m, width=900, height=580)

# ----------------------------
# ANALYTICS (right panel)
# ----------------------------
with right:
    st.markdown('<p class="panel-title">Analytics</p>', unsafe_allow_html=True)

    total    = len(filtered)
    healthy  = len(filtered[filtered["health_status"] == "Healthy"])
    moderate = len(filtered[filtered["health_status"] == "Moderate"])
    damaged  = len(filtered[filtered["health_status"] == "Damaged"])
    co2_sum  = round(filtered["co2"].sum(),  2) if not filtered.empty else 0
    co2_mean = round(filtered["co2"].mean(), 2) if not filtered.empty else 0

    st.markdown(f"""
    <div class="stat-card card-total">
        <div class="label">Total Trees</div>
        <div class="value">{total}</div>
    </div>
    <div class="stat-card card-green">
        <div class="label">🟢 Healthy</div>
        <div class="value">{healthy}</div>
    </div>
    <div class="stat-card card-orange">
        <div class="label">🟠 Moderate</div>
        <div class="value">{moderate}</div>
    </div>
    <div class="stat-card card-red">
        <div class="label">🔴 Damaged</div>
        <div class="value">{damaged}</div>
    </div>
    <div class="stat-card card-teal" style="margin-top:14px;">
        <div class="label">Total CO₂ kg/yr</div>
        <div class="value">{co2_sum}</div>
    </div>
    <div class="stat-card card-teal">
        <div class="label">Avg CO₂ kg/yr</div>
        <div class="value">{co2_mean}</div>
    </div>
    """, unsafe_allow_html=True)

# ----------------------------
# BOTTOM — Tabs
# ----------------------------
st.markdown("---")
tab_charts, tab_table = st.tabs(["📊 Charts", "📋 Attribute Table"])

color_map = {"Healthy": "#22c55e", "Moderate": "#f97316", "Damaged": "#ef4444"}

with tab_charts:
    c1, c2 = st.columns(2)

    # ── Species — simple bar chart ──
    with c1:
        st.markdown('<p class="panel-title">Species Distribution</p>', unsafe_allow_html=True)
        st.bar_chart(filtered["species"].value_counts())

    # ── Health donut (clickable, keep as-is) ──
    with c2:
        st.markdown('<p class="panel-title">Health Breakdown — click slice to filter</p>', unsafe_allow_html=True)

        health_counts = filtered["health_status"].value_counts().reset_index()
        health_counts.columns = ["status", "count"]

        fig_h = px.pie(
            health_counts, names="status", values="count",
            hole=0.55,
            color="status",
            color_discrete_map=color_map,
        )
        fig_h.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=12, color="#374151"),
            margin=dict(t=30, b=10, l=10, r=10),
            hoverlabel=dict(bgcolor="white", font_size=12, font_color="#111111"),
        )
        fig_h.update_traces(textposition="outside", textinfo="label+percent",
                            marker=dict(line=dict(color="white", width=2)))

        ev_h = st.plotly_chart(fig_h, use_container_width=True, on_select="rerun", key="chart_h")
        if ev_h and ev_h.get("selection", {}).get("points"):
            clicked = ev_h["selection"]["points"][0]["label"]
            if st.session_state.chart_health != clicked:
                st.session_state.chart_health = clicked
                st.rerun()

    c3, c4 = st.columns(2)

    # ── Zone — simple bar chart ──
    with c3:
        st.markdown('<p class="panel-title">Trees by Zone</p>', unsafe_allow_html=True)
        st.bar_chart(filtered["zone"].value_counts())

    # ── CO₂ scatter (keep as-is) ──
    with c4:
        st.markdown('<p class="panel-title">Age vs CO₂ Absorption</p>', unsafe_allow_html=True)

        fig_sc = px.scatter(
            filtered, x="age", y="co2",
            color="health_status",
            color_discrete_map=color_map,
            labels={"age": "Age (yrs)", "co2": "CO₂ (kg/yr)"},
            hover_data=["tree_id", "species", "zone"],
        )
        fig_sc.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=12, color="#374151"),
            margin=dict(t=30, b=10, l=10, r=10),
            hoverlabel=dict(bgcolor="white", font_size=12, font_color="#111111"),
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="#f3f4f6"),
        )
        fig_sc.update_traces(marker=dict(size=8, line=dict(width=1, color="white")))
        st.plotly_chart(fig_sc, use_container_width=True, key="chart_sc")

# ----------------------------
# TABLE TAB
# ----------------------------
with tab_table:
    tc1, tc2, tc3 = st.columns([2, 2, 1])

    with tc1:
        table_search = st.text_input("Search", label_visibility="collapsed", placeholder="Search records…")
    with tc2:
        sort_by = st.selectbox(
            "Sort",
            ["tree_id", "species", "age", "planting_year", "co2", "priority", "zone"],
            label_visibility="collapsed"
        )

    table = filtered.copy()
    if table_search:
        mask = table.astype(str).apply(
            lambda x: x.str.contains(table_search, case=False, na=False)
        ).any(axis=1)
        table = table[mask]
    table = table.sort_values(sort_by).reset_index(drop=True)

    with tc3:
        csv = table.to_csv(index=False).encode("utf-8")
        st.download_button("⬇ Export CSV", csv, "treetrace_export.csv", "text/csv")

    st.caption(f"{len(table)} records  •  Click a row to highlight that tree on the map")

    event = st.dataframe(
        table,
        use_container_width=True,
        height=400,
        on_select="rerun",
        selection_mode="single-row",
        key="attr_table",
        column_config={
            "tree_id":       st.column_config.TextColumn("Tree ID"),
            "species":       st.column_config.TextColumn("Species"),
            "age":           st.column_config.NumberColumn("Age", format="%d yrs"),
            "planting_year": st.column_config.NumberColumn("Planted"),
            "health_status": st.column_config.TextColumn("Health"),
            "priority":      st.column_config.TextColumn("Priority"),
            "zone":          st.column_config.TextColumn("Zone"),
            "co2":           st.column_config.NumberColumn("CO₂ kg/yr", format="%.1f"),
            "latitude":      None,
            "longitude":     None,
        }
    )

    if event and event.get("selection", {}).get("rows"):
        row_idx = event["selection"]["rows"][0]
        clicked_id = table.iloc[row_idx]["tree_id"]
        if st.session_state.selected_tree != clicked_id:
            st.session_state.selected_tree = clicked_id
            st.rerun()