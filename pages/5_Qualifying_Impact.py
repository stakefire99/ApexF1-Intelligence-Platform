"""
ApexF1 AI - Module 5: Qualifying Impact Analysis
Statistical analysis of how starting position influences race outcomes.
"""

import streamlit as st
import pandas as pd
from data.data_loader import load_processed
from utils.theme import inject_css, page_header, insight_box
from utils.charts import scatter_grid_vs_finish, bar_chart

st.set_page_config(page_title="Qualifying Impact | ApexF1 AI", page_icon="📊", layout="wide")
inject_css()
page_header("Qualifying Impact Analysis", "How Much Does Qualifying Really Matter?")

master = load_processed("master_results")

# Filter to finishers only for grid-vs-finish analysis
finishers = master[master["is_dnf"] == 0].copy()
finishers = finishers.dropna(subset=["grid", "positionOrder"])
finishers = finishers[finishers["grid"] > 0]

st.markdown("---")

# --- Scatter: Grid vs Finish ----------------------------------------------
st.markdown("### 🎯 Starting Position vs Finishing Position")

fig_scatter = scatter_grid_vs_finish(finishers)
st.plotly_chart(fig_scatter, use_container_width=True)

st.caption("Dashed white line = perfect correlation (finished where they started). "
           "Points below the line indicate drivers who gained positions.")

st.markdown("---")

# --- Win rate by starting position group -----------------------------------
st.markdown("### 🏆 Win Rate by Starting Position Group")


def grid_group(g):
    if g <= 3:
        return "P1-P3"
    elif g <= 6:
        return "P4-P6"
    elif g <= 10:
        return "P7-P10"
    else:
        return "P11+"


master_valid = master.dropna(subset=["grid"]).copy()
master_valid = master_valid[master_valid["grid"] > 0]
master_valid["grid_group"] = master_valid["grid"].apply(grid_group)

group_order = ["P1-P3", "P4-P6", "P7-P10", "P11+"]
win_rates = master_valid.groupby("grid_group")["is_winner"].mean().reindex(group_order) * 100
podium_rates = master_valid.groupby("grid_group")["is_podium"].mean().reindex(group_order) * 100

rate_df = pd.DataFrame({
    "Grid Group": group_order,
    "Win Rate (%)": win_rates.values,
    "Podium Rate (%)": podium_rates.values,
})

col1, col2 = st.columns(2)
with col1:
    fig_win = bar_chart(rate_df, x="Grid Group", y="Win Rate (%)", title="Win Rate by Starting Group")
    st.plotly_chart(fig_win, use_container_width=True)

with col2:
    fig_podium = bar_chart(rate_df, x="Grid Group", y="Podium Rate (%)", title="Podium Rate by Starting Group")
    st.plotly_chart(fig_podium, use_container_width=True)

st.markdown("---")

# --- Position change distribution -----------------------------------------
st.markdown("### 🔁 Average Position Change (Grid → Finish)")

finishers["position_change"] = finishers["grid"] - finishers["positionOrder"]
avg_change_by_grid = finishers.groupby("grid")["position_change"].mean().reset_index()
avg_change_by_grid.columns = ["Grid Position", "Avg Positions Gained/Lost"]

fig_change = bar_chart(
    avg_change_by_grid, x="Grid Position", y="Avg Positions Gained/Lost",
    title="Average Position Change by Starting Grid Slot"
)
st.plotly_chart(fig_change, use_container_width=True)

st.markdown("---")

# --- Insights -----------------------------------------------------------------
st.markdown("### 🧠 Key Insights")

p1_3_win_rate = win_rates["P1-P3"]
p1_3_podium_rate = podium_rates["P1-P3"]
pole_win_rate = master_valid[master_valid["grid"] == 1]["is_winner"].mean() * 100

insight_box(
    f"Drivers starting P1-P3 win {p1_3_win_rate:.0f}% of races and reach the podium "
    f"{p1_3_podium_rate:.0f}% of the time."
)

insight_box(
    f"Pole position (P1) converts to a race win {pole_win_rate:.0f}% of the time — "
    f"qualifying performance is one of the strongest predictors of race outcome."
)

correlation = finishers["grid"].corr(finishers["positionOrder"])
insight_box(
    f"The correlation between starting grid and finishing position is {correlation:.2f}, "
    f"indicating a {'strong' if correlation > 0.6 else 'moderate' if correlation > 0.3 else 'weak'} "
    f"relationship — qualifying {'heavily' if correlation > 0.6 else 'meaningfully' if correlation > 0.3 else 'lightly'} "
    f"influences race results on this dataset."
)
