"""
ApexF1 AI - Module 4: Race Prediction Engine
RandomForest-based race winner/podium probability predictor.
"""

import streamlit as st
import pandas as pd
import numpy as np
from data.data_loader import load_processed
from utils.theme import inject_css, page_header, insight_box
from utils.charts import probability_chart

st.set_page_config(page_title="Race Prediction | ApexF1 AI", page_icon="🔮", layout="wide")
inject_css()
page_header("Race Prediction Engine", "AI-Powered Win Probability Forecasting")

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import LabelEncoder
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

master = load_processed("master_results")
qualifying = load_processed("qualifying")

circuits = sorted(master["circuit_name"].dropna().unique())
drivers = sorted(master["driver_name"].dropna().unique())

st.markdown("---")
st.markdown("### 🏁 Configure Upcoming Race")

col1, col2 = st.columns(2)
with col1:
    selected_circuit = st.selectbox("Select Circuit", circuits)
with col2:
    n_races_form = st.slider("Recent Form Window (races)", 3, 10, 5)


# --- Feature Engineering --------------------------------------------------

def compute_features(master_df, circuit_name, n=5):
    """Build a feature table per driver for a given circuit."""
    rows = []
    all_races = master_df.sort_values(["year", "round"])
    driver_names = master_df["driver_name"].dropna().unique()

    for driver in driver_names:
        d_all = all_races[all_races["driver_name"] == driver]

        # Recent form: last N races
        recent = d_all.tail(n)
        recent_avg_finish = recent["positionOrder"].mean() if len(recent) > 0 else 10.0
        recent_avg_points = recent["points"].mean() if len(recent) > 0 else 0.0
        recent_win_rate = recent["is_winner"].mean() if len(recent) > 0 else 0.0
        recent_podium_rate = recent["is_podium"].mean() if len(recent) > 0 else 0.0
        recent_dnf_rate = recent["is_dnf"].mean() if len(recent) > 0 else 0.0

        # Track history
        d_track = d_all[d_all["circuit_name"] == circuit_name]
        track_wins = d_track["is_winner"].sum() if len(d_track) > 0 else 0
        track_avg_finish = d_track["positionOrder"].mean() if len(d_track) > 0 else 10.0
        track_podiums = d_track["is_podium"].sum() if len(d_track) > 0 else 0

        # Team form
        team = d_all["constructor_name"].iloc[-1] if len(d_all) > 0 else "Unknown"
        team_recent = all_races[
            (all_races["constructor_name"] == team)
        ].tail(n * 2)
        team_avg_finish = team_recent["positionOrder"].mean() if len(team_recent) > 0 else 10.0

        # Qualifying at this circuit
        driver_id = d_all["driverId"].iloc[0] if len(d_all) > 0 else None
        circuit_id = master_df[master_df["circuit_name"] == circuit_name]["circuitId"].iloc[0] \
            if len(master_df[master_df["circuit_name"] == circuit_name]) > 0 else None
        if driver_id and circuit_id is not None:
            q_hist = qualifying[
                (qualifying["driverId"] == driver_id) &
                (qualifying["circuitId"] == circuit_id)
            ] if "circuitId" in qualifying.columns else pd.DataFrame()
        else:
            q_hist = pd.DataFrame()
        avg_quali_pos = q_hist["position"].mean() if len(q_hist) > 0 else 8.0

        rows.append({
            "driver_name": driver,
            "constructor_name": team,
            "recent_avg_finish": recent_avg_finish,
            "recent_avg_points": recent_avg_points,
            "recent_win_rate": recent_win_rate,
            "recent_podium_rate": recent_podium_rate,
            "recent_dnf_rate": recent_dnf_rate,
            "track_wins": track_wins,
            "track_avg_finish": track_avg_finish,
            "track_podiums": track_podiums,
            "team_avg_finish": team_avg_finish,
            "avg_quali_pos": avg_quali_pos,
        })

    return pd.DataFrame(rows)


def heuristic_predictions(features_df):
    """
    Scoring-based prediction when sklearn is unavailable or training data is small.
    Lower score = better (like finishing position).
    """
    df = features_df.copy()
    df["score"] = (
        df["recent_avg_finish"] * 0.30 +
        df["track_avg_finish"] * 0.25 +
        df["avg_quali_pos"] * 0.20 +
        df["team_avg_finish"] * 0.15 -
        df["recent_win_rate"] * 20 * 0.10
    )
    min_s, max_s = df["score"].min(), df["score"].max()
    # Convert: lower score → higher probability
    df["raw_prob"] = 1 - (df["score"] - min_s) / (max_s - min_s + 1e-9)
    # Softmax-style normalization
    exp_prob = np.exp(df["raw_prob"] * 3)
    df["win_probability"] = (exp_prob / exp_prob.sum()) * 100
    df["podium_probability"] = np.clip(df["win_probability"] * 2.5, 0, 95)
    return df.sort_values("win_probability", ascending=False)


def ml_predictions(master_df, circuit_name, features_df):
    """RandomForest trained on historical data."""
    train = master_df.dropna(subset=["positionOrder", "grid", "points"]).copy()
    if len(train) < 20:
        return None

    le_driver = LabelEncoder()
    le_team = LabelEncoder()
    le_circuit = LabelEncoder()

    train["driver_enc"] = le_driver.fit_transform(train["driver_name"].fillna("Unknown"))
    train["team_enc"] = le_team.fit_transform(train["constructor_name"].fillna("Unknown"))
    train["circuit_enc"] = le_circuit.fit_transform(train["circuit_name"].fillna("Unknown"))
    train["is_podium"] = train["is_podium"].astype(int)

    feature_cols = ["driver_enc", "team_enc", "circuit_enc", "grid", "points"]
    X = train[feature_cols].fillna(0)
    y = train["is_podium"]

    if y.nunique() < 2:
        return None

    rf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=6)
    rf.fit(X, y)

    # Build prediction rows
    circuit_val = le_circuit.transform([circuit_name])[0] if circuit_name in le_circuit.classes_ else 0
    pred_rows = []
    for _, row in features_df.iterrows():
        driver_val = le_driver.transform([row["driver_name"]])[0] \
            if row["driver_name"] in le_driver.classes_ else 0
        team_val = le_team.transform([row["constructor_name"]])[0] \
            if row["constructor_name"] in le_team.classes_ else 0
        pred_rows.append({
            "driver_enc": driver_val,
            "team_enc": team_val,
            "circuit_enc": circuit_val,
            "grid": row["avg_quali_pos"],
            "points": row["recent_avg_points"],
        })

    pred_X = pd.DataFrame(pred_rows).fillna(0)
    proba = rf.predict_proba(pred_X)[:, 1] * 100

    features_df = features_df.copy()
    features_df["podium_probability"] = proba
    # Win probability = rough fraction of podium probability
    features_df["win_probability"] = proba / 3
    # Normalize win probabilities to sum to ~100
    total = features_df["win_probability"].sum()
    if total > 0:
        features_df["win_probability"] = features_df["win_probability"] / total * 100

    return features_df.sort_values("win_probability", ascending=False)


# --- Run Prediction -------------------------------------------------------

if st.button("🔮 Generate Race Prediction", use_container_width=True):
    with st.spinner("Computing predictions..."):
        features_df = compute_features(master, selected_circuit, n=n_races_form)

        if HAS_SKLEARN and len(master) >= 30:
            result = ml_predictions(master, selected_circuit, features_df)
            model_label = "RandomForest ML Model"
        else:
            result = None
            model_label = "Heuristic Scoring Model"

        if result is None:
            result = heuristic_predictions(features_df)
            model_label = "Heuristic Scoring Model"

        result = result.reset_index(drop=True)

    st.markdown(f"---\n### 🏁 Predicted Race: **{selected_circuit}**")
    st.caption(f"Prediction engine: {model_label} | Form window: last {n_races_form} races")

    top5 = result.head(5)

    # Win probability chart
    fig = probability_chart(
        top5["driver_name"].tolist(),
        top5["win_probability"].round(1).tolist(),
        title=f"Win Probability — {selected_circuit}",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Podium probability chart
    fig2 = probability_chart(
        top5["driver_name"].tolist(),
        top5["podium_probability"].round(1).tolist(),
        title=f"Podium Probability — {selected_circuit}",
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### 📋 Full Driver Predictions")
    display_cols = [
        "driver_name", "constructor_name", "win_probability", "podium_probability",
        "recent_avg_finish", "track_wins", "avg_quali_pos"
    ]
    display_df = result[display_cols].copy()
    display_df.columns = [
        "Driver", "Team", "Win Prob (%)", "Podium Prob (%)",
        "Recent Avg Finish", "Track Wins", "Avg Quali Pos"
    ]
    display_df = display_df.round(2)
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # Insights
    leader = result.iloc[0]
    second = result.iloc[1] if len(result) > 1 else None

    insight_box(
        f"**{leader['driver_name']}** is the predicted favourite at {selected_circuit} "
        f"with a {leader['win_probability']:.1f}% win probability, "
        f"based on recent form, track history, team performance and qualifying data."
    )

    if second is not None:
        gap = leader["win_probability"] - second["win_probability"]
        if gap < 8:
            insight_box(
                f"This is a close call — {leader['driver_name']} leads {second['driver_name']} "
                f"by only {gap:.1f} percentage points. Expect a competitive race."
            )
        else:
            insight_box(
                f"{leader['driver_name']} holds a clear edge over {second['driver_name']} "
                f"({gap:.1f}pp margin), driven primarily by track record and recent form."
            )
else:
    st.info("Select a circuit and click **Generate Race Prediction** to see AI-powered win probabilities.")
