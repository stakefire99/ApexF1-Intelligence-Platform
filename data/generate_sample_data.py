"""
ApexF1 AI - Sample Data Generator
Generates a small synthetic Ergast-format dataset so the app runs end-to-end
before the real Kaggle dataset is downloaded. Covers 2023-2024 seasons,
8 drivers, 4 teams, 6 circuits, ~12 races per season.
"""

import os
import random
import pandas as pd
from datetime import date

random.seed(42)

RAW_DIR = os.path.join(os.path.dirname(__file__), "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# --- Reference data -------------------------------------------------------

constructors = [
    {"constructorId": 1, "constructorRef": "red_bull", "name": "Red Bull", "nationality": "Austrian"},
    {"constructorId": 2, "constructorRef": "mclaren", "name": "McLaren", "nationality": "British"},
    {"constructorId": 3, "constructorRef": "ferrari", "name": "Ferrari", "nationality": "Italian"},
    {"constructorId": 4, "constructorRef": "mercedes", "name": "Mercedes", "nationality": "German"},
]

drivers = [
    {"driverId": 1, "driverRef": "verstappen", "forename": "Max", "surname": "Verstappen",
     "nationality": "Dutch", "constructorId": 1, "skill": 0.95},
    {"driverId": 2, "driverRef": "perez", "forename": "Sergio", "surname": "Perez",
     "nationality": "Mexican", "constructorId": 1, "skill": 0.78},
    {"driverId": 3, "driverRef": "norris", "forename": "Lando", "surname": "Norris",
     "nationality": "British", "constructorId": 2, "skill": 0.90},
    {"driverId": 4, "driverRef": "piastri", "forename": "Oscar", "surname": "Piastri",
     "nationality": "Australian", "constructorId": 2, "skill": 0.82},
    {"driverId": 5, "driverRef": "leclerc", "forename": "Charles", "surname": "Leclerc",
     "nationality": "Monegasque", "constructorId": 3, "skill": 0.88},
    {"driverId": 6, "driverRef": "sainz", "forename": "Carlos", "surname": "Sainz",
     "nationality": "Spanish", "constructorId": 3, "skill": 0.84},
    {"driverId": 7, "driverRef": "hamilton", "forename": "Lewis", "surname": "Hamilton",
     "nationality": "British", "constructorId": 4, "skill": 0.85},
    {"driverId": 8, "driverRef": "russell", "forename": "George", "surname": "Russell",
     "nationality": "British", "constructorId": 4, "skill": 0.80},
]

circuits = [
    {"circuitId": 1, "circuitRef": "monaco", "name": "Circuit de Monaco", "location": "Monte Carlo", "country": "Monaco"},
    {"circuitId": 2, "circuitRef": "silverstone", "name": "Silverstone Circuit", "location": "Silverstone", "country": "UK"},
    {"circuitId": 3, "circuitRef": "spa", "name": "Circuit de Spa-Francorchamps", "location": "Spa", "country": "Belgium"},
    {"circuitId": 4, "circuitRef": "suzuka", "name": "Suzuka Circuit", "location": "Suzuka", "country": "Japan"},
    {"circuitId": 5, "circuitRef": "monza", "name": "Autodromo Nazionale Monza", "location": "Monza", "country": "Italy"},
    {"circuitId": 6, "circuitRef": "bahrain", "name": "Bahrain International Circuit", "location": "Sakhir", "country": "Bahrain"},
]

statuses = [
    {"statusId": 1, "status": "Finished"},
    {"statusId": 2, "status": "+1 Lap"},
    {"statusId": 3, "status": "Engine"},
    {"statusId": 4, "status": "Accident"},
    {"statusId": 5, "status": "Collision"},
    {"statusId": 6, "status": "Gearbox"},
]

# Track-specific bias: which constructorIds historically perform better (multiplier)
track_bias = {
    1: {1: 1.0, 2: 1.05, 3: 0.95, 4: 0.85},  # Monaco - McLaren strong
    2: {1: 1.1, 2: 1.0, 3: 0.9, 4: 0.95},     # Silverstone - Red Bull/Mercedes
    3: {1: 1.05, 2: 1.0, 3: 0.95, 4: 1.0},    # Spa - power tracks
    4: {1: 1.1, 2: 1.0, 3: 0.95, 4: 0.9},     # Suzuka - Red Bull strong
    5: {1: 1.0, 2: 1.0, 3: 1.05, 4: 0.9},     # Monza - Ferrari home advantage
    6: {1: 1.1, 2: 0.95, 3: 0.95, 4: 0.95},   # Bahrain - Red Bull strong
}

points_map = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1}

# --- Build races (2023 & 2024 seasons, 6 circuits each = 12 races) --------

races = []
race_id = 1
for year in [2023, 2024]:
    for rnd, circuit in enumerate(circuits, start=1):
        races.append({
            "raceId": race_id,
            "year": year,
            "round": rnd,
            "circuitId": circuit["circuitId"],
            "name": circuit["name"].replace("Circuit", "Grand Prix").replace("Autodromo Nazionale Monza", "Italian Grand Prix")
                    if "Grand Prix" not in circuit["name"] else circuit["name"],
            "date": date(year, 3 + rnd, 1).isoformat(),
        })
        race_id += 1

# Friendlier race names
race_name_map = {
    1: "Monaco Grand Prix",
    2: "British Grand Prix",
    3: "Belgian Grand Prix",
    4: "Japanese Grand Prix",
    5: "Italian Grand Prix",
    6: "Bahrain Grand Prix",
}
for r in races:
    r["name"] = race_name_map[r["circuitId"]]

# --- Simulate results & qualifying -----------------------------------------

results = []
qualifying = []
result_id = 1
quali_id = 1

for race in races:
    circuit_id = race["circuitId"]
    bias = track_bias[circuit_id]

    # Simulate qualifying performance score per driver
    quali_scores = []
    for d in drivers:
        base_skill = d["skill"]
        team_bias = bias.get(d["constructorId"], 1.0)
        noise = random.gauss(0, 0.08)
        score = base_skill * team_bias + noise
        quali_scores.append((d, score))

    # Sort to get grid order (higher score = better/lower position number)
    quali_scores.sort(key=lambda x: x[1], reverse=True)
    grid_positions = {}
    for pos, (d, score) in enumerate(quali_scores, start=1):
        grid_positions[d["driverId"]] = pos
        q1 = f"1:{18 + pos // 2:02d}.{random.randint(100,999)}"
        q2 = f"1:{17 + pos // 2:02d}.{random.randint(100,999)}" if pos <= 15 else ""
        q3 = f"1:{16 + pos // 2:02d}.{random.randint(100,999)}" if pos <= 10 else ""
        qualifying.append({
            "qualifyId": quali_id,
            "raceId": race["raceId"],
            "driverId": d["driverId"],
            "constructorId": d["constructorId"],
            "number": d["driverId"],
            "position": pos,
            "q1": q1, "q2": q2, "q3": q3,
        })
        quali_id += 1

    # Simulate race result: grid position influences finish, with randomness + DNF chance
    race_scores = []
    for d in drivers:
        base_skill = d["skill"]
        team_bias = bias.get(d["constructorId"], 1.0)
        grid_pos = grid_positions[d["driverId"]]
        grid_penalty = (grid_pos - 1) * 0.015  # starting further back hurts
        noise = random.gauss(0, 0.10)
        race_score = base_skill * team_bias - grid_penalty + noise
        dnf = random.random() < 0.06
        race_scores.append((d, race_score, grid_pos, dnf))

    finishers = [r for r in race_scores if not r[3]]
    dnfs = [r for r in race_scores if r[3]]
    finishers.sort(key=lambda x: x[1], reverse=True)

    finish_order = finishers + dnfs  # DNFs placed last
    for pos, (d, score, grid_pos, dnf) in enumerate(finish_order, start=1):
        if dnf:
            status_id = random.choice([3, 4, 5, 6])
            points = 0
            position_text = "R"
        else:
            status_id = 1 if pos <= 10 else random.choice([1, 2])
            points = points_map.get(pos, 0)
            # Fastest lap bonus point (random chance for top 10 finisher)
            if pos <= 10 and random.random() < 0.12:
                points += 1
            position_text = str(pos)

        results.append({
            "resultId": result_id,
            "raceId": race["raceId"],
            "driverId": d["driverId"],
            "constructorId": d["constructorId"],
            "number": d["driverId"],
            "grid": grid_pos,
            "position": position_text,
            "positionOrder": pos,
            "points": points,
            "laps": 0 if dnf else random.randint(55, 70),
            "statusId": status_id,
        })
        result_id += 1

# --- Standings (cumulative per year) ----------------------------------------

driver_standings = []
constructor_standings = []
ds_id = 1
cs_id = 1

for year in [2023, 2024]:
    year_races = [r for r in races if r["year"] == year]
    driver_totals = {d["driverId"]: 0 for d in drivers}
    driver_wins = {d["driverId"]: 0 for d in drivers}
    constructor_totals = {c["constructorId"]: 0 for c in constructors}

    for race in sorted(year_races, key=lambda r: r["round"]):
        race_results = [res for res in results if res["raceId"] == race["raceId"]]
        for res in race_results:
            driver_totals[res["driverId"]] += res["points"]
            constructor_totals[res["constructorId"]] += res["points"]
            if res["positionOrder"] == 1:
                driver_wins[res["driverId"]] += 1

        # snapshot standings after this race
        ranked_drivers = sorted(driver_totals.items(), key=lambda x: x[1], reverse=True)
        for pos, (driver_id, pts) in enumerate(ranked_drivers, start=1):
            driver_standings.append({
                "driverStandingsId": ds_id,
                "raceId": race["raceId"],
                "driverId": driver_id,
                "points": pts,
                "position": pos,
                "wins": driver_wins[driver_id],
            })
            ds_id += 1

        ranked_constructors = sorted(constructor_totals.items(), key=lambda x: x[1], reverse=True)
        for pos, (constructor_id, pts) in enumerate(ranked_constructors, start=1):
            constructor_standings.append({
                "constructorStandingsId": cs_id,
                "raceId": race["raceId"],
                "constructorId": constructor_id,
                "points": pts,
                "position": pos,
                "wins": sum(1 for res in results
                            if res["raceId"] == race["raceId"]
                            and res["constructorId"] == constructor_id
                            and res["positionOrder"] == 1),
            })
            cs_id += 1

# --- Save all to CSV --------------------------------------------------------

pd.DataFrame(constructors).to_csv(os.path.join(RAW_DIR, "constructors.csv"), index=False)
pd.DataFrame(drivers)[["driverId", "driverRef", "forename", "surname", "nationality"]].to_csv(
    os.path.join(RAW_DIR, "drivers.csv"), index=False
)
pd.DataFrame(circuits).to_csv(os.path.join(RAW_DIR, "circuits.csv"), index=False)
pd.DataFrame(races)[["raceId", "year", "round", "circuitId", "name", "date"]].to_csv(
    os.path.join(RAW_DIR, "races.csv"), index=False
)
pd.DataFrame(statuses).to_csv(os.path.join(RAW_DIR, "status.csv"), index=False)
pd.DataFrame(results).to_csv(os.path.join(RAW_DIR, "results.csv"), index=False)
pd.DataFrame(qualifying).to_csv(os.path.join(RAW_DIR, "qualifying.csv"), index=False)
pd.DataFrame(driver_standings).to_csv(os.path.join(RAW_DIR, "driver_standings.csv"), index=False)
pd.DataFrame(constructor_standings).to_csv(os.path.join(RAW_DIR, "constructor_standings.csv"), index=False)

# constructor_results.csv (simple passthrough needed by some pipelines)
constructor_results = [
    {"constructorResultsId": i + 1, "raceId": res["raceId"], "constructorId": res["constructorId"], "points": res["points"]}
    for i, res in enumerate(results)
]
pd.DataFrame(constructor_results).to_csv(os.path.join(RAW_DIR, "constructor_results.csv"), index=False)

print(f"Generated {len(races)} races, {len(results)} results, {len(qualifying)} qualifying entries.")
print("Sample data written to", RAW_DIR)
