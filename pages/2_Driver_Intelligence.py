"""
ApexF1 AI - Module 2: Driver Intelligence
Head-to-head driver comparison with radar, bar, and trend visuals.
"""

import streamlit as st
import pandas as pd
import numpy as np
from data.data_loader import load_processed
from utils.theme import inject_css, page_header, insight_box
from utils.charts import radar_chart, bar_chart, trend_line

st.set_page_config(page_title="Driver Intelligence | ApexF1 AI", page_icon="🏎️", layout="wide")
inject_css()
page_header("Driver Intelligence", "Head-to-Head Driver Comparison")

master = load_processed("master_results")
drivers = sorted(master["driver_name"].dropna().unique())

col1, col2 = st.columns(2)
with col1:
    driver_a = st.selectbox("Driver A", drivers, index=drivers.index("Max Verstappen") if "Max Verstappen" in drivers else 0)
with col2:
    default_b = "Charles Leclerc" if "Charles Leclerc" in drivers else drivers[1]
    driver_b = st.selectbox("Driver B", drivers, index=drivers.index(default_b))


def driver_stats(name):
    d = master[master["driver_name"] == name]
    races = d["raceId"].nunique()
    wins = int(d["is_winner"].sum())
    podiums = int(d["is_podium"].sum())
    avg_finish = round(d["positionOrder"].mean(), 2)
    poles = int((d["grid"] == 1).sum())
    dnfs = int(d["is_dnf"].sum())
    points = round(d["points"].sum(), 1)
    return {
        "Races": races, "Wins": wins, "Podiums": podiums,
        "Average Finish": avg_finish, "Pole Positions": poles,
        "DNFs": dnfs, "Championship Points": points,
    }


stats_a = driver_stats(driver_a)
stats_b = driver_stats(driver_b)

st.markdown("---")

# --- KPI comparison row ---------------------------------------------------
metrics = ["Wins", "Podiums", "Average Finish", "Pole Positions", "DNFs", "Championship Points"]
cols = st.columns(len(metrics))
for col, m in zip(cols, metrics):
    col.metric(m, stats_a[m], delta=None)

st.markdown(f"**↑ {driver_a}**")

cols2 = st.columns(len(metrics))
for col, m in zip(cols2, metrics):
    col.metric(m, stats_b[m], delta=None)

st.markdown(f"**↑ {driver_b}**")

st.markdown("---")

# --- Radar chart -----------------------------------------------------------
st.markdown("### 🕸️ Performance Radar")


def normalize(value, metric):
    # Normalize each metric to a 0-100 scale for radar comparison
    if metric == "Average Finish":
        # Lower is better -> invert
        return max(0, 100 - (value - 1) * 10)
    if metric == "DNFs":
        return max(0, 100 - value * 15)
    if metric == "Championship Points":
        return min(100, value / 5)
    if metric == "Wins":
        return min(100, value * 10)
    if metric == "Podiums":
        return min(100, value * 8)
    if metric == "Pole Positions":
        return min(100, value * 10)
    return value


radar_categories = ["Wins", "Podiums", "Pole Positions", "Avg Finish", "Reliability", "Points"]
radar_a = [
    normalize(stats_a["Wins"], "Wins"),
    normalize(stats_a["Podiums"], "Podiums"),
    normalize(stats_a["Pole Positions"], "Pole Positions"),
    normalize(stats_a["Average Finish"], "Average Finish"),
    normalize(stats_a["DNFs"], "DNFs"),
    normalize(stats_a["Championship Points"], "Championship Points"),
]
radar_b = [
    normalize(stats_b["Wins"], "Wins"),
    normalize(stats_b["Podiums"], "Podiums"),
    normalize(stats_b["Pole Positions"], "Pole Positions"),
    normalize(stats_b["Average Finish"], "Average Finish"),
    normalize(stats_b["DNFs"], "DNFs"),
    normalize(stats_b["Championship Points"], "Championship Points"),
]

fig_radar = radar_chart(radar_categories, radar_a, radar_b, driver_a, driver_b)
st.plotly_chart(fig_radar, use_container_width=True)

# --- Bar chart: side by side --------------------------------------------------
st.markdown("### 📊 Statistical Comparison")

bar_df = pd.DataFrame({
    "Metric": metrics * 2,
    "Value": [stats_a[m] for m in metrics] + [stats_b[m] for m in metrics],
    "Driver": [driver_a] * len(metrics) + [driver_b] * len(metrics),
})
fig_bar = bar_chart(bar_df, x="Metric", y="Value", color="Driver", title="Driver A vs Driver B")
st.plotly_chart(fig_bar, use_container_width=True)

# --- Trend graph: points over season -------------------------------------------
st.markdown("### 📈 Points Trend Across Races")

trend_df = master[master["driver_name"].isin([driver_a, driver_b])].sort_values(["year", "round"])
trend_df["race_label"] = trend_df["year"].astype(str) + " R" + trend_df["round"].astype(str)
trend_df["cumulative_points"] = trend_df.groupby("driver_name")["points"].cumsum()

fig_trend = trend_line(
    trend_df, x="race_label", y="cumulative_points", color="driver_name",
    title="Cumulative Championship Points Over Time",
)
st.plotly_chart(fig_trend, use_container_width=True)

# --- Insight -------------------------------------------------------------------
better_finisher = driver_a if stats_a["Average Finish"] < stats_b["Average Finish"] else driver_b
more_wins = driver_a if stats_a["Wins"] > stats_b["Wins"] else (driver_b if stats_b["Wins"] > stats_a["Wins"] else "Both drivers")

insight_box(
    f"{better_finisher} has the stronger average finishing position. "
    f"{more_wins} {'lead' if more_wins == 'Both drivers' else 'leads'} in race wins "
    f"({stats_a['Wins']} vs {stats_b['Wins']})."
)
