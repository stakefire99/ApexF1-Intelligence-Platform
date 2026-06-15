"""
ApexF1 AI - Module 7: Race Battle Simulator (Redesigned)
User picks any drivers, selects a circuit, and the AI scores them head-to-head
using real stats — then shows predicted finishing order + championship impact.
"""

import streamlit as st
import pandas as pd
import numpy as np
from data.data_loader import load_processed
from utils.theme import inject_css, page_header, insight_box
from utils.charts import bar_chart, probability_chart

st.set_page_config(
    page_title="Race Battle Simulator | ApexF1 AI",
    page_icon="🧮",
    layout="wide",
)
inject_css()
page_header("Race Battle Simulator", "Pick Any Drivers · Choose a Circuit · See Who Wins")

# ── Data ──────────────────────────────────────────────────────────────────────
master           = load_processed("master_results")
driver_standings = load_processed("driver_standings")
qualifying       = load_processed("qualifying")

POINTS_MAP = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1}

all_drivers  = sorted(master["driver_name"].dropna().unique())
all_circuits = sorted(master["circuit_name"].dropna().unique())
all_years    = sorted(master["year"].unique(), reverse=True)

# ── Step 1 — Pick your grid ───────────────────────────────────────────────────
st.markdown("## Step 1 — Build Your Grid")
st.caption("Select 2 to 8 drivers you want to battle it out.")

selected_drivers = st.multiselect(
    "Choose Drivers",
    all_drivers,
    default=all_drivers[:4],
    max_selections=8,
)

if len(selected_drivers) < 2:
    st.warning("Pick at least 2 drivers to simulate a race.")
    st.stop()

st.markdown("---")

# ── Step 2 — Choose circuit & season ─────────────────────────────────────────
st.markdown("## Step 2 — Choose Circuit & Season")

col1, col2, col3 = st.columns(3)
with col1:
    selected_circuit = st.selectbox("Circuit", all_circuits)
with col2:
    selected_year = st.selectbox("Base Season for Stats", all_years)
with col3:
    form_window = st.slider("Recent Form Window (races)", 3, 10, 5)

st.markdown("---")

# ── Step 3 — Driver stat cards ────────────────────────────────────────────────
st.markdown("## Step 3 — Driver Stats at a Glance")

def get_driver_stats(name, circuit, year, n=5):
    d_all   = master[master["driver_name"] == name].sort_values(["year", "round"])
    d_year  = d_all[d_all["year"] == year]
    d_track = d_all[d_all["circuit_name"] == circuit]
    recent  = d_all.tail(n)

    team = d_all["constructor_name"].iloc[-1] if len(d_all) > 0 else "Unknown"

    return {
        "driver":           name,
        "team":             team,
        "season_points":    round(d_year["points"].sum(), 0),
        "season_wins":      int(d_year["is_winner"].sum()),
        "season_podiums":   int(d_year["is_podium"].sum()),
        "track_wins":       int(d_track["is_winner"].sum()),
        "track_podiums":    int(d_track["is_podium"].sum()),
        "track_avg_finish": round(d_track["positionOrder"].mean(), 2) if len(d_track) > 0 else 10.0,
        "recent_avg_pts":   round(recent["points"].mean(), 2) if len(recent) > 0 else 0.0,
        "recent_avg_fin":   round(recent["positionOrder"].mean(), 2) if len(recent) > 0 else 10.0,
        "recent_win_rate":  round(recent["is_winner"].mean() * 100, 1) if len(recent) > 0 else 0.0,
        "dnf_rate":         round(d_all["is_dnf"].mean() * 100, 1) if len(d_all) > 0 else 0.0,
    }

stats_list = [get_driver_stats(d, selected_circuit, selected_year, form_window) for d in selected_drivers]
stats_df   = pd.DataFrame(stats_list)

# Display stat cards
cols = st.columns(len(selected_drivers))
for col, row in zip(cols, stats_df.itertuples()):
    with col:
        st.markdown(f"### {row.driver}")
        st.caption(row.team)
        st.metric("Season Points",    int(row.season_points))
        st.metric("Track Wins",       row.track_wins)
        st.metric("Track Avg Finish", row.track_avg_finish)
        st.metric("Recent Avg Pts",   row.recent_avg_pts)
        st.metric("DNF Rate",         f"{row.dnf_rate}%")

st.markdown("---")

# ── Scoring engine ────────────────────────────────────────────────────────────
def compute_scores(stats_df):
    """
    Weighted multi-factor score per driver.
    Lower result score = better (like a finishing position proxy).
    Win probability is derived from inverted & softmax-normalized scores.
    """
    df = stats_df.copy()

    # Individual factor scores (all normalised 0-1, lower = better)
    max_pts   = df["season_points"].max()   + 1e-9
    max_t_win = df["track_wins"].max()      + 1e-9
    max_r_pts = df["recent_avg_pts"].max()  + 1e-9

    df["f_season"]  = 1 - df["season_points"]    / max_pts        # season dominance
    df["f_track"]   = 1 - df["track_wins"]        / max_t_win      # circuit specialist
    df["f_form"]    = 1 - df["recent_avg_pts"]    / max_r_pts      # hot streak
    df["f_finish"]  = (df["track_avg_finish"] - 1) / 19            # track avg finish (norm)
    df["f_recent_f"]= (df["recent_avg_fin"]   - 1) / 19            # recent avg finish (norm)
    df["f_dnf"]     = df["dnf_rate"] / 100                         # reliability risk

    # Weighted composite (tune weights here)
    df["score"] = (
        df["f_season"]   * 0.20 +
        df["f_track"]    * 0.25 +
        df["f_form"]     * 0.20 +
        df["f_finish"]   * 0.15 +
        df["f_recent_f"] * 0.15 +
        df["f_dnf"]      * 0.05
    )

    # Convert to win probability via softmax on inverted score
    inverted   = 1 - df["score"]
    exp_vals   = np.exp(inverted * 5)
    df["win_prob"]    = (exp_vals / exp_vals.sum()) * 100

    # Podium probability (roughly win_prob * 2.5, capped at 95)
    df["podium_prob"] = np.clip(df["win_prob"] * 2.5, 0, 95)

    # Predicted finishing order (sort by score ascending = best first)
    df = df.sort_values("score").reset_index(drop=True)
    df["predicted_position"] = range(1, len(df) + 1)

    return df

# ── Run & Display ─────────────────────────────────────────────────────────────
st.markdown("## Results — Predicted Race Outcome")
st.caption(f"Circuit: **{selected_circuit}** · Season stats: **{selected_year}** · Form window: last **{form_window}** races")

result = compute_scores(stats_df)

# ── Podium visual ─────────────────────────────────────────────────────────────
st.markdown("### 🏆 Predicted Podium")

podium_cols = st.columns(3)
podium_labels = ["🥇 P1 — Winner", "🥈 P2", "🥉 P3"]
for i, (col, label) in enumerate(zip(podium_cols, podium_labels)):
    if i < len(result):
        row = result.iloc[i]
        with col:
            st.markdown(
                f"""
                <div style='background:#1A1A1D;border:2px solid #E10600;
                border-radius:10px;padding:18px;text-align:center;'>
                <div style='font-size:1.1rem;color:#8E8E93;'>{label}</div>
                <div style='font-size:1.6rem;font-weight:700;color:#FFFFFF;margin:6px 0;'>
                {row['driver']}</div>
                <div style='color:#E10600;font-size:1rem;'>{row['team']}</div>
                <div style='color:#FFD500;font-size:1.3rem;font-weight:600;margin-top:8px;'>
                {row['win_prob']:.1f}% win chance</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.markdown("---")

# ── Win probability chart ────────────────────────────────────────────────────
st.markdown("### 📊 Win Probability")
fig_prob = probability_chart(
    result["driver"].tolist(),
    result["win_prob"].round(1).tolist(),
    title=f"Win Probability — {selected_circuit}",
)
st.plotly_chart(fig_prob, use_container_width=True)

# ── Full predicted finishing order ───────────────────────────────────────────
st.markdown("### 🏁 Full Predicted Finishing Order")

finish_df = result[["predicted_position", "driver", "team",
                     "win_prob", "podium_prob",
                     "track_wins", "track_avg_finish",
                     "recent_avg_pts", "dnf_rate"]].copy()
finish_df.columns = [
    "Pos", "Driver", "Team",
    "Win Prob (%)", "Podium Prob (%)",
    "Track Wins", "Track Avg Finish",
    "Recent Avg Pts", "DNF Rate (%)",
]
finish_df = finish_df.round(2)
st.dataframe(finish_df, use_container_width=True, hide_index=True)

st.markdown("---")

# ── Factor breakdown bar ──────────────────────────────────────────────────────
st.markdown("### 🔍 What's Driving the Prediction?")

factor_df = pd.DataFrame({
    "Driver":          result["driver"].tolist() * 4,
    "Factor":          (
        ["Track Record"] * len(result) +
        ["Season Form"]  * len(result) +
        ["Recent Form"]  * len(result) +
        ["Reliability"]  * len(result)
    ),
    "Score (higher = better)": (
        (1 - result["f_track"]).tolist() +
        (1 - result["f_season"]).tolist() +
        (1 - result["f_form"]).tolist() +
        (1 - result["f_dnf"]).tolist()
    ),
})
fig_factors = bar_chart(
    factor_df, x="Factor", y="Score (higher = better)",
    color="Driver", title="Performance Factor Breakdown per Driver"
)
st.plotly_chart(fig_factors, use_container_width=True)

st.markdown("---")

# ── Championship impact ───────────────────────────────────────────────────────
st.markdown("### 🏆 Championship Points Impact")
st.caption("If this race played out as predicted, here's how many points each driver would gain.")

points_gained = []
for _, row in result.iterrows():
    pos   = int(row["predicted_position"])
    pts   = POINTS_MAP.get(pos, 0)
    points_gained.append({"Driver": row["driver"], "Team": row["team"],
                           "Predicted Position": f"P{pos}", "Points Gained": pts})

pts_df = pd.DataFrame(points_gained)
fig_pts = bar_chart(pts_df, x="Driver", y="Points Gained",
                    title="Championship Points if Race Ends as Predicted", color="Driver")
fig_pts.update_layout(showlegend=False)
st.plotly_chart(fig_pts, use_container_width=True)

st.markdown("---")

# ── Insights ──────────────────────────────────────────────────────────────────
st.markdown("### 🧠 Key Insights")

winner  = result.iloc[0]
second  = result.iloc[1] if len(result) > 1 else None
biggest_track_specialist = result.sort_values("track_wins", ascending=False).iloc[0]

insight_box(
    f"**{winner['driver']}** is predicted to win at {selected_circuit} "
    f"with a {winner['win_prob']:.1f}% probability, driven by "
    f"{'strong track history' if winner['track_wins'] > 0 else 'recent form and season consistency'}."
)

if second is not None:
    gap = winner["win_prob"] - second["win_prob"]
    if gap < 8:
        insight_box(
            f"Extremely close call — **{winner['driver']}** leads **{second['driver']}** "
            f"by just {gap:.1f} percentage points. Any single variable could flip this."
        )
    else:
        insight_box(
            f"**{winner['driver']}** holds a clear {gap:.1f}pp edge over "
            f"**{second['driver']}** — this circuit strongly favours their profile."
        )

if biggest_track_specialist["track_wins"] > 0 and biggest_track_specialist["driver"] != winner["driver"]:
    insight_box(
        f"Watch out for **{biggest_track_specialist['driver']}** — they have "
        f"{int(biggest_track_specialist['track_wins'])} win(s) at {selected_circuit} historically "
        f"and could outperform their current season form suggests."
    )

most_reliable = result.sort_values("dnf_rate").iloc[0]
least_reliable = result.sort_values("dnf_rate", ascending=False).iloc[0]
if least_reliable["dnf_rate"] > 10:
    insight_box(
        f"**{least_reliable['driver']}** carries the highest DNF risk ({least_reliable['dnf_rate']:.0f}%) "
        f"— reliability could be a deciding factor in a long race."
    )

st.caption("ApexF1 AI — predictions based on historical stats: track record, season form, recent results & reliability.")
