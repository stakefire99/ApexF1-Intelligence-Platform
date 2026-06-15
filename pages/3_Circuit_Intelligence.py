"""
ApexF1 AI - Module 3: Circuit Intelligence
Track-specific historical analytics and insights.
"""

import streamlit as st
import pandas as pd
from data.data_loader import load_processed
from utils.theme import inject_css, page_header, insight_box
from utils.charts import bar_chart

st.set_page_config(page_title="Circuit Intelligence | ApexF1 AI", page_icon="🏁", layout="wide")
inject_css()
page_header("Circuit Intelligence", "Track-Specific Historical Analysis")

master = load_processed("master_results")
circuits = sorted(master["circuit_name"].dropna().unique())

selected_circuit = st.selectbox("Select Circuit", circuits)

circuit_data = master[master["circuit_name"] == selected_circuit]

st.markdown("---")

# --- Historical Winners ----------------------------------------------------
st.markdown("### 🏆 Historical Winners")

winners = circuit_data[circuit_data["is_winner"] == 1].sort_values(["year"], ascending=False)
winners_display = winners[["year", "driver_name", "constructor_name", "grid"]].rename(
    columns={"year": "Year", "driver_name": "Winner", "constructor_name": "Team", "grid": "Started From"}
)
st.dataframe(winners_display, use_container_width=True, hide_index=True)

# --- Most successful team -------------------------------------------------
st.markdown("### 🏗️ Most Successful Team")

team_wins = winners.groupby("constructor_name").size().reset_index(name="Wins").sort_values("Wins", ascending=False)
fig_team = bar_chart(team_wins, x="constructor_name", y="Wins", title=f"Wins by Team at {selected_circuit}")
st.plotly_chart(fig_team, use_container_width=True)

top_team = team_wins.iloc[0] if not team_wins.empty else None

# --- Fastest lap history (using points/laps proxy if no FL data) ----------
st.markdown("### ⏱️ Driver Win Frequency")

driver_wins = winners.groupby("driver_name").size().reset_index(name="Wins").sort_values("Wins", ascending=False)
fig_driver = bar_chart(driver_wins, x="driver_name", y="Wins", title=f"Driver Wins at {selected_circuit}")
st.plotly_chart(fig_driver, use_container_width=True)

# --- Average winning grid position -----------------------------------------
st.markdown("### 🎯 Starting Position Analysis")

avg_grid = winners["grid"].mean()
top3_start_rate = (winners["grid"] <= 3).mean() * 100
pole_to_win_rate = (winners["grid"] == 1).mean() * 100

col1, col2, col3 = st.columns(3)
col1.metric("Average Winning Grid Position", f"{avg_grid:.2f}")
col2.metric("Wins Starting Top 3", f"{top3_start_rate:.0f}%")
col3.metric("Wins From Pole (P1)", f"{pole_to_win_rate:.0f}%")

st.markdown("---")

# --- Insights -----------------------------------------------------------------
st.markdown("### 🧠 Key Insights")

if top_team is not None:
    insight_box(
        f"At {selected_circuit}, {top_team['constructor_name']} has been the most dominant "
        f"team with {int(top_team['Wins'])} wins recorded."
    )

insight_box(
    f"Winners at {selected_circuit} start from the top 3 grid positions "
    f"{top3_start_rate:.0f}% of the time, and from pole position {pole_to_win_rate:.0f}% of the time. "
    f"The average winning grid slot is P{avg_grid:.1f}."
)

if top3_start_rate > 70:
    insight_box(
        f"Qualifying is critical here — securing a top-3 grid slot at {selected_circuit} "
        f"strongly predicts race victory."
    )
elif top3_start_rate < 40:
    insight_box(
        f"{selected_circuit} has historically allowed for strong overtaking — "
        f"race outcomes are less dependent on grid position."
    )
