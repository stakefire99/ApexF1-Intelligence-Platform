"""
ApexF1 AI - Standalone Model Training Script
Trains a RandomForestClassifier on historical race data and saves the model.
Run this independently before launching the app if you want a pre-trained model.

Usage:
    python models/train_model.py
"""

import os
import sys
import pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data.data_loader import load_processed

MODELS_DIR = os.path.dirname(__file__)


def train_podium_model():
    print("Loading processed race data...")
    master = load_processed("master_results")

    df = master.dropna(subset=["positionOrder", "grid", "points", "driver_name",
                                "constructor_name", "circuit_name"]).copy()

    # Encode categoricals
    le_driver = LabelEncoder()
    le_team = LabelEncoder()
    le_circuit = LabelEncoder()

    df["driver_enc"] = le_driver.fit_transform(df["driver_name"])
    df["team_enc"] = le_team.fit_transform(df["constructor_name"])
    df["circuit_enc"] = le_circuit.fit_transform(df["circuit_name"])
    df["is_podium"] = df["is_podium"].astype(int)

    feature_cols = ["driver_enc", "team_enc", "circuit_enc", "grid", "points"]
    X = df[feature_cols].fillna(0)
    y = df["is_podium"]

    if y.nunique() < 2:
        print("Not enough class variety in target. Use a larger dataset.")
        return

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training RandomForestClassifier (100 estimators)...")
    rf = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)

    y_pred = rf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\nAccuracy: {acc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["No Podium", "Podium"]))

    # Feature importance
    print("\nFeature Importances:")
    for name, imp in sorted(zip(feature_cols, rf.feature_importances_), key=lambda x: -x[1]):
        print(f"  {name}: {imp:.4f}")

    # Save model + encoders
    model_data = {
        "model": rf,
        "le_driver": le_driver,
        "le_team": le_team,
        "le_circuit": le_circuit,
        "feature_cols": feature_cols,
    }

    model_path = os.path.join(MODELS_DIR, "race_predictor.pkl")
    with open(model_path, "wb") as f:
        pickle.dump(model_data, f)

    print(f"\nModel saved to {model_path}")
    return model_data


if __name__ == "__main__":
    train_podium_model()
