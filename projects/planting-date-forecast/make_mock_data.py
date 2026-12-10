"""Mock source tables for the planting date notebook.

Writes six CSV files that stand in for the source tables named in the notebook's TABLES cell:

    field_seasons.csv   one row per field per season: crop, yield, planting day, weather (monthly and Jan-Mar)
    field_soils.csv     SSURGO-style component and surface-horizon attributes per field
    season_facts.csv    N/P/K rates per field-season plus keys to the three management tables
    nutrient_mgmt.csv   is_lime_applied
    tile_drainage.csv   is_tile_drainage_system
    water_source.csv    is_irrigated

Everything is simulated. Planting day depends on latitude, crop, soil drainage and texture, each grower's
habit, the year (2019 is a very wet, late spring) and January-March weather, which partly signals how late
the year runs. Noise (sd 7 days) and late shocks on 7% of field-seasons (replants, wet spots) are
calibrated so errors land near the original's real-data RMSE of about 11 days. The data also carries the messiness the notebook has to handle: fields with gaps in their
history, fields that start late, rows with missing values, rare crops, and wheat classes to collapse.

Usage:  python make_mock_data.py [--fields 3000] [--seed 7] [--with-2025] [--out mock_data]
"""
import argparse
import uuid
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

STATES = {  # state: (fips, latitude)
    "IA": ("19", 42.0), "IL": ("17", 40.0), "IN": ("18", 40.0), "OH": ("39", 40.3), "MN": ("27", 45.5),
    "NE": ("31", 41.5), "KS": ("20", 38.5), "SD": ("46", 44.0), "ND": ("38", 47.5), "MO": ("29", 38.5),
}
STATE_WEIGHTS = [0.18, 0.16, 0.10, 0.07, 0.12, 0.10, 0.08, 0.07, 0.06, 0.06]
YEAR_EFFECT = {2018: 5, 2019: 16, 2020: -3, 2021: -6, 2022: 6, 2023: -2, 2024: 1, 2025: -1}
BASE_DOY = {"Corn": 121, "Soybeans": 133, "Spring Wheat": 112, "Winter Wheat": 280,
            "Sorghum": 140, "Oats": 105, "Sunflowers": 150}
YIELD = {"Corn": (195, 25), "Soybeans": (58, 8), "Spring Wheat": (62, 10), "Winter Wheat": (68, 10),
         "Sorghum": (105, 18), "Oats": (80, 12), "Sunflowers": (1800, 300)}
N_RATE = {"Corn": (165, 30), "Soybeans": (0, 0), "Spring Wheat": (95, 20), "Winter Wheat": (90, 20),
          "Sorghum": (110, 25), "Oats": (60, 15), "Sunflowers": (80, 20)}
NOISE_SD = 7.0     # day-to-day noise in planting date, set from --noise-sd
LATE_RATE = 0.07  # share of field-seasons hit by a late shock, set from --late-rate
MONTHS = ["04", "05", "06", "07", "08", "09"]
DRAINAGE = ["Well drained", "Moderately well drained", "Somewhat poorly drained", "Poorly drained"]
DRAINAGE_SHIFT = {d: s for d, s in zip(DRAINAGE, [-2, 0, 3, 6])}
# Days of delay per mm of Jan-Mar precipitation above the state normal. Wetter-than-usual winters delay
# planting more on poorly drained fields; each field also gets its own random part.
DRAINAGE_PRECIP_SLOPE = {d: s for d, s in zip(DRAINAGE, [0.06, 0.10, 0.16, 0.22])}
CROP_PRECIP_FACTOR = {"Corn": 1.1, "Soybeans": 0.9, "Spring Wheat": 0.8, "Sorghum": 0.7, "Oats": 0.8,
                      "Sunflowers": 0.7, "Winter Wheat": 0.0}  # winter wheat is sown the fall before
YEAR_DIRECT = 0.25  # share of the year effect not carried by Jan-Mar precipitation


def uid(rng):
    return str(uuid.UUID(bytes=rng.bytes(16), version=4))


FIRST_NAMES = ["John", "Jane", "Jim", "Mary", "Bob", "Sue", "Tom", "Ann", "Bill", "Kate", "Joe", "Lisa", "Dan",
               "Amy", "Sam", "Beth", "Ben", "Jill", "Ron", "Pam", "Ted", "Meg", "Ray", "Kim"]
LAST_NAMES = ["Doe", "Roe", "Smith", "Miller", "Brown", "Jones", "Clark", "Hall", "Young", "King", "Wright",
              "Hill", "Green", "Baker", "Adams", "Nelson", "Carter", "Parker", "Evans", "Moore"]


def field_names(n, seed):
    """Readable field IDs like 'JohnDoe-0421-F2': a made-up grower, a grower number and a field number.
    Uses its own random stream, so the rest of the mock data does not change."""
    rng = np.random.default_rng(seed + 1000)
    names, grower = [], 0
    while len(names) < n:
        grower += 1
        who = f"{rng.choice(FIRST_NAMES)}{rng.choice(LAST_NAMES)}-{grower:04d}"
        for k in range(1, int(rng.integers(1, 7)) + 1):
            names.append(f"{who}-F{k}")
    return names[:n]


def make_fields(rng, n):
    states = rng.choice(list(STATES), size=n, p=STATE_WEIGHTS)
    rows = []
    for st in states:
        fips, lat = STATES[st]
        county = f"{fips}{rng.choice(np.arange(1, 200, 2)):03d}"
        rotation = rng.choice(["CS", "SC", "CC", "CSW", "OTHER"], p=[0.38, 0.38, 0.10, 0.09, 0.05])
        rows.append({
            "field_id": uid(rng), "state_code": st, "county_fips": county,
            "lat": lat + rng.normal(0, 0.8), "habit": rng.normal(0, 4.5), "rotation": rotation,
            # history coverage: most fields complete, some with gaps, some starting late
            "first_year": rng.choice([2018, 2019, 2020, 2021, 2022], p=[0.80, 0.07, 0.05, 0.04, 0.04]),
            "gap_rate": rng.choice([0.0, 0.12, 0.30], p=[0.78, 0.15, 0.07]),
        })
    return pd.DataFrame(rows)


def crop_for(rotation, year, state, rng):
    if rotation == "CS":
        return "Corn" if year % 2 == 0 else "Soybeans"
    if rotation == "SC":
        return "Soybeans" if year % 2 == 0 else "Corn"
    if rotation == "CC":
        return "Corn"
    if rotation == "CSW":
        wheat = "Winter Wheat" if state in ("KS", "NE", "MO", "SD") else "Spring Wheat"
        return ["Corn", "Soybeans", wheat][year % 3]
    # OTHER: mostly sorghum, plus a few oats and sunflowers that the notebook should drop as too rare
    return rng.choice(["Sorghum", "Corn", "Soybeans", "Oats", "Sunflowers"], p=[0.55, 0.15, 0.15, 0.08, 0.07])


def make_soils(rng, fields):
    rows = []
    for f in fields.itertuples():
        sand = float(np.clip(rng.normal(25, 15), 3, 85))
        clay = float(np.clip(rng.normal(26, 8), 5, 55))
        silt = max(0.0, 100 - sand - clay)
        drain = rng.choice(DRAINAGE, p=[0.35, 0.30, 0.22, 0.13])
        rows.append({
            "field_id": f.field_id,
            "co_slope_r": round(float(np.clip(rng.gamma(1.6, 1.8), 0, 18)), 1),
            "co_slopelenusle_r": int(rng.integers(30, 120)),
            "co_wei": int(rng.choice([38, 48, 56, 86])),
            "co_elev_r": round(float(250 + (f.lat - 38) * 25 + rng.normal(0, 40)), 1),
            "co_ffd_r": int(np.clip(200 - (f.lat - 38) * 8 + rng.normal(0, 6), 100, 220)),
            "co_soilmoistdep": int(rng.integers(30, 200)),
            "co_runoff": rng.choice(["Negligible", "Low", "Medium", "High"], p=[0.15, 0.40, 0.30, 0.15]),
            "co_erocl": rng.choice(["Class 1", "Class 2", "Class 3"], p=[0.6, 0.3, 0.1]),
            "co_tfact": int(rng.choice([3, 4, 5], p=[0.2, 0.3, 0.5])),
            "co_drainagecl": drain,
            "co_hydgrp": rng.choice(["A", "B", "C", "D", "B/D", "C/D"], p=[0.08, 0.35, 0.25, 0.07, 0.15, 0.10]),
            "co_taxorder": rng.choice(["Mollisols", "Alfisols", "Entisols", "Inceptisols"], p=[0.6, 0.2, 0.1, 0.1]),
            "soil_taxpartsize": "coarse-loamy" if sand > 50 else ("fine" if clay > 35 else "fine-silty"),
            "soil_texture_type": "Sandy loam" if sand > 50 else ("Silty clay loam" if clay > 30 else "Silt loam"),
            "ch_claytotal_r": round(clay, 1), "ch_sandtotal_r": round(sand, 1), "ch_silttotal_r": round(silt, 1),
            "ch_om_r": round(float(np.clip(rng.normal(3.2, 1.0), 0.5, 8)), 2),
            "ch_ksat_r": round(float(np.clip(2 + sand * 0.4 - clay * 0.1 + rng.normal(0, 2), 0.5, 60)), 2),
            "ch_awc_r": round(float(np.clip(0.22 - sand * 0.0015 + rng.normal(0, 0.02), 0.05, 0.3)), 3),
            "ch_kwfact": round(float(rng.choice([0.24, 0.28, 0.32, 0.37, 0.43])), 2),
            "ch_kffact": round(float(rng.choice([0.24, 0.28, 0.32, 0.37, 0.43])), 2),
            "ch_caco3_r": round(float(max(0, rng.normal(1, 2))), 1),
            "ch_ec_r": round(float(max(0, rng.normal(0.4, 0.3))), 2),
            "ch_cec7_r": round(float(np.clip(5 + clay * 0.6 + rng.normal(0, 3), 2, 45)), 1),
            "ch_pH": round(float(np.clip(rng.normal(6.5, 0.6), 4.8, 8.2)), 1),
        })
    soils = pd.DataFrame(rows)
    # about 3% of fields have no soil record
    return soils.drop(soils.sample(frac=0.03, random_state=int(rng.integers(1e9))).index)


def spring_weather(rng, years):
    """January-March weather by state and year. Wetter, cooler winters lean toward a later spring."""
    rows = []
    for st, (_, lat) in STATES.items():
        for y in years:
            e = YEAR_EFFECT[y] + rng.normal(0, 3)
            rows.append({"state_code": st, "season_year": y,
                         "mon_temp_avg_123": round(-2 - (lat - 40) * 1.1 - 0.15 * e + rng.normal(0, 1.2), 2),
                         "mon_precip_sum_123": round(max(20, 140 - (lat - 40) * 8 + 4.5 * e + rng.normal(0, 18)), 1),
                         "mon_evotransp_avg_123": round(max(5, 45 - (lat - 40) * 2 - 0.4 * e + rng.normal(0, 4)), 2)})
    return pd.DataFrame(rows)


def make_seasons(rng, fields, soils, years):
    soil_by_field = soils.set_index("field_id")
    precip_slope = {}
    for f in fields.itertuples():
        base = (DRAINAGE_PRECIP_SLOPE[soil_by_field.loc[f.field_id, "co_drainagecl"]]
                if f.field_id in soil_by_field.index else 0.10)
        precip_slope[f.field_id] = float(np.clip(base + rng.normal(0, 0.04), 0, 0.4))
    weather = spring_weather(rng, years).set_index(["state_code", "season_year"])
    rows = []
    for f in fields.itertuples():
        for y in years:
            if y < f.first_year or (y < max(years) and rng.random() < f.gap_rate):
                continue
            if y == 2024 and rng.random() < 0.05:  # some fields have no 2024 record
                continue
            crop = crop_for(f.rotation, y, f.state_code, rng)
            w = weather.loc[(f.state_code, y)]
            s = soil_by_field.loc[f.field_id] if f.field_id in soil_by_field.index else None
            soil_shift = 0.0 if s is None else DRAINAGE_SHIFT[s.co_drainagecl] + 0.06 * (s.ch_claytotal_r - 26)
            normal_precip = 140 - (STATES[f.state_code][1] - 40) * 8
            precip_effect = precip_slope[f.field_id] * CROP_PRECIP_FACTOR[crop] * (w.mon_precip_sum_123 - normal_precip)
            doy = (BASE_DOY[crop] + 2.3 * (f.lat - 41) + f.habit + YEAR_DIRECT * YEAR_EFFECT[y]
                   + precip_effect + soil_shift + rng.normal(0, NOISE_SD))
            if rng.random() < LATE_RATE:  # replants, wet spots, equipment or labour delays
                doy += rng.uniform(10, 35)
            if crop == "Winter Wheat":  # sown the previous fall, so latitude works the other way
                doy = BASE_DOY[crop] - 2.0 * (f.lat - 41) + rng.normal(0, 6)
            late = max(0.0, doy - BASE_DOY[crop] - 10)
            mu, sd = YIELD[crop]
            n_mu, n_sd = N_RATE[crop]
            n_app = 0.0 if n_sd == 0 else max(0.0, rng.normal(n_mu, n_sd))
            avg_temp = 20.5 - (f.lat - 41) * 0.6 + rng.normal(0, 0.8)
            avg_precip = max(0.8, rng.normal(3.0, 0.5) + 0.03 * YEAR_EFFECT[y])
            uid(rng)  # drawn and unused, so the random stream (and every other value) matches earlier versions
            row = {
                "field_id": f.field_id, "season_field_id": f"{f.field_id}-{y}", "season_year": y,
                "state_code": f.state_code, "county_fips": f.county_fips,
                "county": f"County {f.county_fips[-3:]}", "summer_crop": crop,
                "winter_crop": rng.choice(["None", "Cereal Rye", "Winter Wheat", "Oats"], p=[0.78, 0.14, 0.04, 0.04]),
                "planting_day_of_year": int(round(doy)),
                "planting_date": (date(int(y), 1, 1) + timedelta(days=int(round(doy)) - 1)).isoformat(),
                "yield": round(max(0.2 * mu, rng.normal(mu, sd) - 0.6 * late * mu / 100), 1),
                "avg_temp": round(avg_temp, 2), "avg_min_air_temp": round(avg_temp - 6, 2),
                "avg_max_air_temp": round(avg_temp + 6, 2), "avg_precipitation": round(avg_precip, 2),
                "soil_type": None if s is None else s.soil_texture_type,
                # carbon-model outputs and scores that the notebook drops
                "nitrogen": round(n_app, 1), "nue": round(rng.uniform(0.5, 1.5), 2),
                "field_score": int(rng.integers(40, 100)), "carbon_intensity": round(rng.uniform(10, 60), 1),
                "co2e_total": round(rng.uniform(0.2, 1.5), 3), "co2_fert": round(rng.uniform(0.05, 0.6), 3),
                "co2_diesel": round(rng.uniform(0.01, 0.1), 3), "co2_soil": round(rng.normal(0, 0.2), 3),
                "n2o_soil": round(rng.uniform(0.05, 0.5), 3), "ci_score": int(rng.integers(1, 6)),
                "earliest_pc_year": f.first_year, "latest_pc_year": max(years),
            }
            for m in MONTHS:  # monthly growing-season weather; the notebook drops these and keeps *_123
                row[f"mon_temp_avg_{m}"] = round(avg_temp - 4 + 1.5 * MONTHS.index(m) + rng.normal(0, 1), 2)
                row[f"mon_precip_sum_{m}"] = round(max(0, rng.normal(95, 30)), 1)
                row[f"mon_evotransp_avg_{m}"] = round(max(0, rng.normal(110, 20)), 1)
            row.update(w.to_dict())  # the three *_123 columns must stay last among the 'mon' columns
            row["_n_app"] = n_app
            rows.append(row)
    seasons = pd.DataFrame(rows)

    # scattered missing values, which the notebook imputes
    for col, frac in [("yield", 0.03), ("avg_temp", 0.02), ("avg_precipitation", 0.02),
                      ("planting_day_of_year", 0.02), ("winter_crop", 0.05)]:
        seasons.loc[seasons.sample(frac=frac, random_state=int(rng.integers(1e9))).index, col] = None
    return seasons


def make_facts(rng, seasons):
    n = len(seasons)
    facts = pd.DataFrame({
        "season_field_id": seasons.season_field_id,
        "field_nitrogen_pounds_per_acre": seasons._n_app.round(1),
        "field_phosphorous_pounds_per_acre": np.round(np.clip(rng.normal(45, 15, n), 0, None), 1),
        "field_potassium_pounds_per_acre": np.round(np.clip(rng.normal(70, 25, n), 0, None), 1),
        "nutrient_management_id": np.arange(n) + 1,
        "tile_drainage_system_id": np.arange(n) + 1,
        "water_source_id": np.arange(n) + 1,
    })
    facts.loc[facts.sample(frac=0.04, random_state=1).index, "field_nitrogen_pounds_per_acre"] = None
    nm = pd.DataFrame({"nutrient_management_id": facts.nutrient_management_id,
                       "is_lime_applied": rng.random(n) < 0.12})
    tds = pd.DataFrame({"tile_drainage_system_id": facts.tile_drainage_system_id,
                        "is_tile_drainage_system": rng.random(n) < 0.45})
    ws = pd.DataFrame({"water_source_id": facts.water_source_id,
                       "is_irrigated": np.where(seasons.state_code.isin(["NE", "KS"]), rng.random(n) < 0.4,
                                                rng.random(n) < 0.05)})
    return facts, nm, tds, ws


def main():
    global NOISE_SD, LATE_RATE
    ap = argparse.ArgumentParser()
    ap.add_argument("--fields", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--with-2025", action="store_true",
                    help="also write 2025 seasons, to see the lag-year leakage (known issue 5)")
    ap.add_argument("--noise-sd", type=float, default=NOISE_SD)
    ap.add_argument("--late-rate", type=float, default=LATE_RATE)
    ap.add_argument("--out", default=str(Path(__file__).with_name("mock_data")))
    a = ap.parse_args()

    NOISE_SD, LATE_RATE = a.noise_sd, a.late_rate
    rng = np.random.default_rng(a.seed)
    years = list(range(2018, 2026 if a.with_2025 else 2025))
    fields = make_fields(rng, a.fields)
    fields["field_id"] = field_names(len(fields), a.seed)
    soils = make_soils(rng, fields)
    seasons = make_seasons(rng, fields, soils, years)
    facts, nm, tds, ws = make_facts(rng, seasons)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tables = {"field_seasons": seasons.drop(columns="_n_app"), "field_soils": soils, "season_facts": facts,
              "nutrient_mgmt": nm, "tile_drainage": tds, "water_source": ws}
    for name, df in tables.items():
        df.to_csv(out / f"{name}.csv", index=False)
        print(f"{name:14s} {len(df):>7,} rows  {df.shape[1]:>3} cols")


if __name__ == "__main__":
    main()
