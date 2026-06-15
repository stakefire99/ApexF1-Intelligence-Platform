"""
ApexF1 AI - Data Loader
Loads and processes Ergast-format F1 datasets (Kaggle: rohanrao/formula-1-world-championship-1950-2020
or similar, updated through 2024/2025).

Expected files in data/raw/:
    circuits.csv, constructors.csv, constructor_results.csv, constructor_standings.csv,
    drivers.csv, driver_standings.csv, races.csv, results.csv, qualifying.csv,
    pit_stops.csv, lap_times.csv, status.csv

Output: cleaned, merged tables saved as parquet in data/processed/
"""

import os
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "raw")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "processed")

os.makedirs(PROCESSED_DIR, exist_ok=True)


def _load_csv(name):
    path = os.path.join(RAW_DIR, name)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Missing {name} in data/raw/. Download the Ergast F1 dataset from Kaggle "
            f"(search 'Formula 1 World Championship 1950-2024') and place CSVs in data/raw/."
        )
    return pd.read_csv(path, na_values=r"\N")


def load_raw_tables():
    """Load all raw Ergast CSVs into a dict of DataFrames."""
    tables = {}
    files = {
        "circuits": "circuits.csv",
        "constructors": "constructors.csv",
        "constructor_results": "constructor_results.csv",
        "constructor_standings": "constructor_standings.csv",
        "drivers": "drivers.csv",
        "driver_standings": "driver_standings.csv",
        "races": "races.csv",
        "results": "results.csv",
        "qualifying": "qualifying.csv",
        "status": "status.csv",
    }
    # pit_stops and lap_times are large/optional
    optional = {"pit_stops": "pit_stops.csv", "lap_times": "lap_times.csv"}

    for key, fname in files.items():
        tables[key] = _load_csv(fname)

    for key, fname in optional.items():
        path = os.path.join(RAW_DIR, fname)
        if os.path.exists(path):
            tables[key] = pd.read_csv(path, na_values=r"\N")

    return tables


def build_master_results(tables):
    """Merge results with races, drivers, constructors, circuits, status into one wide table."""
    results = tables["results"].copy()
    races = tables["races"][["raceId", "year", "round", "circuitId", "name", "date"]].rename(
        columns={"name": "race_name"}
    )
    drivers = tables["drivers"][["driverId", "driverRef", "forename", "surname", "nationality"]].copy()
    drivers["driver_name"] = drivers["forename"] + " " + drivers["surname"]
    constructors = tables["constructors"][["constructorId", "constructorRef", "name", "nationality"]].rename(
        columns={"name": "constructor_name", "nationality": "constructor_nationality"}
    )
    circuits = tables["circuits"][["circuitId", "circuitRef", "name", "location", "country"]].rename(
        columns={"name": "circuit_name"}
    )
    status = tables["status"]

    df = results.merge(races, on="raceId", how="left")
    df = df.merge(drivers, on="driverId", how="left")
    df = df.merge(constructors, on="constructorId", how="left")
    df = df.merge(circuits, on="circuitId", how="left")
    df = df.merge(status, on="statusId", how="left")

    # Type cleanup
    df["grid"] = pd.to_numeric(df["grid"], errors="coerce")
    df["positionOrder"] = pd.to_numeric(df["positionOrder"], errors="coerce")
    df["points"] = pd.to_numeric(df["points"], errors="coerce")
    df["is_winner"] = (df["positionOrder"] == 1).astype(int)
    df["is_podium"] = (df["positionOrder"] <= 3).astype(int)
    df["is_dnf"] = (~df["status"].str.contains("Finished|\\+", na=False)).astype(int)

    return df


def build_qualifying_table(tables):
    """Merge qualifying results with race/driver/constructor info."""
    quali = tables["qualifying"].copy()
    races = tables["races"][["raceId", "year", "round", "circuitId", "name", "date"]].rename(
        columns={"name": "race_name"}
    )
    drivers = tables["drivers"][["driverId", "driverRef", "forename", "surname"]].copy()
    drivers["driver_name"] = drivers["forename"] + " " + drivers["surname"]
    constructors = tables["constructors"][["constructorId", "constructorRef", "name"]].rename(
        columns={"name": "constructor_name"}
    )

    df = quali.merge(races, on="raceId", how="left")
    df = df.merge(drivers, on="driverId", how="left")
    df = df.merge(constructors, on="constructorId", how="left")
    df["position"] = pd.to_numeric(df["position"], errors="coerce")
    return df


def build_driver_season_form(master_results, n_races=5):
    """Compute rolling 'last N races' form metrics per driver, ordered by date."""
    df = master_results.sort_values(["driverId", "date"]).copy()
    df["recent_avg_points"] = (
        df.groupby("driverId")["points"]
        .transform(lambda s: s.shift(1).rolling(n_races, min_periods=1).mean())
    )
    df["recent_avg_finish"] = (
        df.groupby("driverId")["positionOrder"]
        .transform(lambda s: s.shift(1).rolling(n_races, min_periods=1).mean())
    )
    df["recent_podium_rate"] = (
        df.groupby("driverId")["is_podium"]
        .transform(lambda s: s.shift(1).rolling(n_races, min_periods=1).mean())
    )
    return df


def save_processed(tables=None):
    """Run full pipeline and save processed parquet files."""
    if tables is None:
        tables = load_raw_tables()

    master = build_master_results(tables)
    quali = build_qualifying_table(tables)
    form = build_driver_season_form(master)

    master.to_parquet(os.path.join(PROCESSED_DIR, "master_results.parquet"), index=False)
    quali.to_parquet(os.path.join(PROCESSED_DIR, "qualifying.parquet"), index=False)
    form.to_parquet(os.path.join(PROCESSED_DIR, "driver_form.parquet"), index=False)

    # Standings tables passthrough
    tables["driver_standings"].to_parquet(
        os.path.join(PROCESSED_DIR, "driver_standings.parquet"), index=False
    )
    tables["constructor_standings"].to_parquet(
        os.path.join(PROCESSED_DIR, "constructor_standings.parquet"), index=False
    )

    print("Processed data saved to", PROCESSED_DIR)
    return {
        "master_results": master,
        "qualifying": quali,
        "driver_form": form,
    }


def load_processed(name):
    """Load a processed parquet table by name."""
    path = os.path.join(PROCESSED_DIR, f"{name}.parquet")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{name}.parquet not found. Run `python data/data_loader.py` first to build processed data."
        )
    return pd.read_parquet(path)


if __name__ == "__main__":
    save_processed()
