"""
ApexF1 AI - Module 6: Team Performance Hub
Compare F1 constructors across wins, podiums, reliability and trends.
"""

import streamlit as st
import pandas as pd
import numpy as np
from data.data_loader import load_processed
from utils.theme import inject_css, page_header, insight_box
from utils.charts import bar_chart, trend_line, heatmap

st.set_page_config(page_title="Team Performance | ApexF1 AI", page_icon="🏗️", layout="wide")
inject_css()
page_header("Team Performance Hub", "Constructor Comparison & Season Trends")

master = load_processed("master_results")
constructor_standings = load_processed("constructor_standings")
qualifying = load_processed("qualifying")

teams = sorted(master["constructor_name"].dropna().unique())
years = sorted(master["year"].unique(), reverse=True)

selected_year = st.selectbox("Season", years)
selected_teams = st.multiselect("Teams to Compare", teams, default=teams[:4])

if not selected_teams:
    st.warning("Select at least one team.")
    st.stop()

season_data = master[(master["year"] == selected_year) & (master["constructor_name"].isin(selected_teams))]

st.markdown("---")

# --- KPI Cards per team -------------------------------------------------------
st.markdown("### 📊 Season Statistics by Team")

kpi_rows = []
for team in selected_teams:
    t = season_data[season_data["constructor_name"] == team]
    wins = int(t["is_winner"].sum())
    podiums = int(t["is_podium"].sum())
    avg_finish = round(t["positionOrder"].mean(), 2)
    dnfs = int(t["is_dnf"].sum())
    races = t["raceId"].nunique()
    points = round(t["points"].sum(), 1)
    reliability = round((1 - t["is_dnf"].mean()) * 100, 1)
    kpi_rows.append({
        "Team": team, "Races": races, "Wins": wins, "Podiums": podiums,
        "Avg Finish": avg_finish, "DNFs": dnfs, "Points": points,
        "Reliability (%)": reliability,
    })

kpi_df = pd.DataFrame(kpi_rows)
st.dataframe(kpi_df.set_index("Team"), use_container_width=True)

st.markdown("---")

# --- Bar: Wins & Podiums -------------------------------------------------
st.markdown("### 🏆 Wins & Podiums Comparison")
col1, col2 = st.columns(2)

with col1:
    fig_wins = bar_chart(kpi_df, x="Team", y="Wins", title="Wins by Team", color="Team")
    fig_wins.update_layout(showlegend=False)
    st.plotly_chart(fig_wins, use_container_width=True)

with col2:
    fig_pod = bar_chart(kpi_df, x="Team", y="Podiums", title="Podiums by Team", color="Team")
    fig_pod.update_layout(showlegend=False)
    st.plotly_chart(fig_pod, use_container_width=True)

st.markdown("---")

# --- Line: Points progression -----------------------------------------------
st.markdown("### 📈 Championship Points Progression")

cs_all = constructor_standings.merge(
    master[["constructorId", "constructor_name"]].drop_duplicates(), on="constructorId", how="left"
)
season_races = master[master["year"] == selected_year][["raceId", "round"]].drop_duplicates()
cs_season = cs_all[
    (cs_all["raceId"].isin(season_races["raceId"])) &
    (cs_all["constructor_name"].isin(selected_teams))
].merge(season_races, on="raceId", how="left")
cs_season["Race"] = "R" + cs_season["round"].astype(str)

fig_trend = trend_line(
    cs_season, x="Race", y="points", color="constructor_name",
    title=f"{selected_year} — Constructor Points Progression"
)
st.plotly_chart(fig_trend, use_container_width=True)

st.markdown("---")

# --- Heatmap: Avg finish by circuit ------------------------------------------
st.markdown("### 🗺️ Average Finishing Position by Circuit (Heatmap)")

hm_df = season_data.groupby(["constructor_name", "circuit_name"])["positionOrder"].mean().unstack(fill_value=10)
if not hm_df.empty:
    fig_hm = heatmap(hm_df.round(1), title="Avg Finish Position by Team & Circuit")
    st.plotly_chart(fig_hm, use_container_width=True)
    st.caption("Lower number = better (1 = winner). Darker cell = worse performance.")

st.markdown("---")

# --- Reliability bar -------------------------------------------------------
st.markdown("### 🔧 Team Reliability")

fig_rel = bar_chart(kpi_df, x="Team", y="Reliability (%)", title="Reliability Rate (%)", color="Team")
fig_rel.update_layout(showlegend=False, yaxis_range=[0, 100])
st.plotly_chart(fig_rel, use_container_width=True)

st.markdown("---")

# --- Insights ---------------------------------------------------------------
st.markdown("### 🧠 Key Insights")

if not kpi_df.empty:
    best_team = kpi_df.sort_values("Wins", ascending=False).iloc[0]
    most_reliable = kpi_df.sort_values("Reliability (%)", ascending=False).iloc[0]
    best_avg = kpi_df.sort_values("Avg Finish").iloc[0]

    insight_box(
        f"**{best_team['Team']}** leads in race wins with {int(best_team['Wins'])} victories "
        f"and {int(best_team['Podiums'])} podiums in the {selected_year} season."
    )
    insight_box(
        f"**{most_reliable['Team']}** is the most reliable team with a {most_reliable['Reliability (%)']:.1f}% "
        f"finish rate — critical for consistent championship points accumulation."
    )
    if best_avg["Team"] != best_team["Team"]:
        insight_box(
            f"**{best_avg['Team']}** boasts the best average finishing position "
            f"(P{best_avg['Avg Finish']:.1f}), showing depth of performance beyond pure wins."
        )
