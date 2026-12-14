"""Mock source tables for the product response notebook.

Two tables, written to mock_data/ as CSV:
  plots.csv     one row per plot: season, location (name, state, lat/lon, soil texture), block, product and its relative
                maturity, trial and trial program (PHOS = phosphorus fertilizer applied, CHECK = check with no added phosphorus with low / mid / high
                N treatments, PERF = performance trials), treatment, seeding population, yield environment, yield
  ratings.csv   agronomist ratings per product (response to phosphorus, nitrogen, population, corn-on-corn)
  truth.csv     the responses built into the mock data (mock only: real data has no answer key)

Everything is made up: products AX / BX / CX / DX / EX, invented towns. Each product has a true phosphorus response
(2 / 6 / 12 bu/ac), nitrogen response, population and soil preferences; locations differ in yield level; blocks
within a trial differ by field position. Yield environment is entered inconsistently ('H' or 'High').
The agronomist ratings agree with the true phosphorus response about 80% of the time.

Usage: python make_mock_data.py [--out mock_data]
"""
import argparse
from pathlib import Path


def build():
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(2025)

    states = {"IA": (42.0, -93.5), "MN": (44.6, -94.5), "IL": (40.3, -89.0), "NE": (41.3, -98.0),
              "SD": (44.0, -97.5), "WI": (43.8, -89.8), "IN": (40.2, -86.3), "ND": (46.8, -97.2)}
    textures = ["Fine - silty clay loam", "Fine - clay loam", "Medium - silt loam", "Medium - loam",
                "Coarse - sandy loam", "Coarse - loamy sand"]
    town_names = ["Oak Ridge", "Pine Flats", "Elm Creek", "Maple Hill", "Cedar Bend", "Willow Lake", "Ash Grove",
                  "Birch Point", "Aspen Valley", "Hickory Corners", "Spruce Bluff", "Linden Prairie", "Sycamore",
                  "Cottonwood", "Juniper", "Walnut Grove", "Chestnut", "Poplar", "Alder", "Laurel", "Magnolia",
                  "Redbud", "Hawthorn", "Buckeye", "Larch", "Hemlock", "Locust", "Mulberry", "Sassafras", "Tamarack"]
    locs = []
    for i, name in enumerate(town_names):
        st = list(states)[i % len(states)]
        lat, lon = states[st]
        locs.append({"loc_name": f"{name} {st}", "loc_state": st,
                     "loc_lat": round(lat + rng.normal(0, 0.8), 4), "loc_lon": round(lon + rng.normal(0, 1.0), 4),
                     "soil_texture": textures[rng.integers(len(textures))] if rng.random() > 0.05 else None,
                     "loc_eff": rng.normal(0, 18)})
    locs = pd.DataFrame(locs)

    products = []
    for b in ["AX", "BX", "CX", "DX", "EX"]:
        for k in range(int(rng.integers(6, 10))):
            rm = int(rng.choice(range(95, 116)))
            products.append({"product_name": f"{b}{rm}-{rng.integers(10, 99)}", "product_rm": rm,
                            "h_eff": rng.normal(0, 10), "rtp": rng.choice([2, 6, 12], p=[0.35, 0.4, 0.25]),
                            "rtn": rng.choice([3, 8, 15]), "pop": rng.normal(0, 4),
                            "soil": {"Fine": rng.normal(0, 6), "Medium": rng.normal(0, 6), "Coarse": rng.normal(0, 6)}})
    hyb = pd.DataFrame(products)

    n_rate = {"LOW N": -1.0, "MID N": 0.0, "HIGH N": 0.6}
    rows = []
    for season in [2023, 2024, 2025]:
        for _, L in locs.iterrows():
            loc_mean = 205 + L.loc_eff + rng.normal(0, 6)
            env = "H" if loc_mean > 215 else ("M" if loc_mean > 195 else "L")
            env = {"H": ["H", "High"], "M": ["M", "Medium"], "L": ["L", "Low"]}[env][rng.integers(2)]
            entries = hyb.sample(int(rng.integers(14, 24)), random_state=int(rng.integers(1e6)))
            soil_grp = (L.soil_texture or "Medium").split(" - ")[0]
            for program, treatments in [("PHOS", ["MID N STARTER", "HIGH N STARTER", "MID N BROADCAST", "HIGH N BROADCAST"]),
                                        ("CHECK", ["LOW N", "MID N", "HIGH N"]), ("PERF", ["STANDARD"])]:
                trial = f"{season}-{program}-{L.loc_name[:3].upper()}{_:02d}"
                block_effect = {b: rng.normal(0, 5) for b in [1, 2, 3]}   # field position, shared by every plot in the block
                for trt in treatments:
                    pop = int(rng.choice([26000, 28000, 30000, 32000, 34000], p=[0.05, 0.1, 0.25, 0.35, 0.25]))
                    for block in [1, 2, 3]:
                        block_eff = block_effect[block]
                        for _, H in entries.iterrows():
                            n_lvl = next((v for k_, v in n_rate.items() if k_ in trt), 0.0)
                            y = (loc_mean + H.h_eff + H.soil[soil_grp] + (H.rtp if program == "PHOS" else 0)
                                 + n_lvl * H.rtn + (pop - 30000) / 2000 * H["pop"] / 2 + block_eff + rng.normal(0, 9))
                            rows.append({"season": season, "loc_name": L.loc_name, "loc_state": L.loc_state,
                                         "loc_lat": L.loc_lat, "loc_lon": L.loc_lon,
                                         "soil_texture": L.soil_texture, "plot_block": block,
                                         "product_rm": H.product_rm, "product_name": H.product_name, "trial_name": trial, "trial_program_code": program,
                                         "trt_name": trt, "rep_population": pop, "yield_env": env,
                                         "plot_yield": round(float(y), 1), "is_reportable_yield": bool(rng.random() > 0.03)})
    plots = pd.DataFrame(rows)

    ratings = hyb.assign(RTP_RATING=lambda d: d.rtp.map({2: "Low", 6: "Moderate", 12: "High"}),
                         RTN_RATING=lambda d: d.rtn.map({3: "Low", 8: "Moderate", 15: "High"}))
    ratings = ratings.sample(frac=0.8, random_state=1)
    ratings = pd.DataFrame({"PRODUCT_NAME": ratings.product_name, "TRAIT_RTP": "TRAIT-A", "RELATIVE_MATURITY": ratings.product_rm,
                            "RTP_RATING": np.where(rng.random(len(ratings)) < 0.8, ratings.RTP_RATING,
                                                   rng.choice(["Low", "Moderate", "High"], len(ratings))),
                            "RTN_RATING": ratings.RTN_RATING, "RTPOP_RATING": "Moderate", "RTCC_RATING": "Moderate"})
    truth = pd.DataFrame({'PRODUCT_NAME': hyb.product_name,
                          'TRUE_RTP': hyb.rtp.map({2: 'Low', 6: 'Moderate', 12: 'High'}),
                          'TRUE_RTN': hyb.rtn.map({3: 'Low', 8: 'Moderate', 15: 'High'})})
    return plots, ratings, truth


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default='mock_data')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(exist_ok=True)
    plots, ratings, truth = build()
    plots.to_csv(out / 'plots.csv', index=False)
    ratings.to_csv(out / 'ratings.csv', index=False)
    truth.to_csv(out / 'truth.csv', index=False)   # the built-in responses, to check each method against
    print(f'plots {len(plots):,} rows, ratings {len(ratings)} rows')


if __name__ == '__main__':
    main()
