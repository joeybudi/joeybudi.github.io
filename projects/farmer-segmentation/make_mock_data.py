"""Mock source tables for the farmer segmentation notebook.

Two tables, written to mock_data/ as CSV:
  farmer_season.csv   one row per farmer for the 2022 season: farm size, nitrogen and manure, share of fields with
                      each practice (no-till, cover crops, irrigation, tile drainage, lime), average soil (SSURGO-style)
                      and weather (gridMET-style) across the farmer's fields, normalized yield, planting and operation days
  farmers.csv         farmer table: demo-account flags for the farmer and its retailer, state, main crops

Everything is made up. Farmers are drawn from five latent segments, so the clustering has something real to find:
  irrigated western corn | tile-drained central Corn Belt | conservation adopters | small livestock farms (manure, lime)
  | northern short-season. Plus a handful of mega farms (10-30x the acres) and demo accounts, which is what made the
  original's first run produce "outlier" clusters.

Usage: python make_mock_data.py [--seed 3] [--out mock_data]
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

SEGMENTS = {
    # name: share, states, acres (lognormal median), N lb/ac, practice probs (notill, cover, irrig, tile, lime),
    #       soil (slope, elev m, ffd days, clay %, om %), weather (temp C, precip mm, pet mm), planting day
    'irrigated west': dict(share=0.18, states=['NE', 'KS', 'SD'], acres=1800, n=185, prac=(0.45, 0.08, 0.85, 0.05, 0.05),
                           soil=(1.5, 520, 165, 22, 2.2), wx=(11.5, 560, 1250), plant=118),
    'tile-drained central': dict(share=0.30, states=['IA', 'IL', 'IN', 'MN'], acres=1100, n=165, prac=(0.20, 0.06, 0.02, 0.85, 0.10),
                                 soil=(1.8, 300, 165, 30, 4.3), wx=(10.2, 900, 1050), plant=122),
    'conservation adopters': dict(share=0.20, states=['IA', 'IL', 'MO', 'OH', 'IN'], acres=700, n=140, prac=(0.85, 0.60, 0.03, 0.45, 0.20),
                                  soil=(3.8, 270, 175, 26, 3.1), wx=(11.0, 980, 1080), plant=125),
    'small livestock': dict(share=0.20, states=['WI', 'MN', 'IA', 'MI'], acres=320, n=95, prac=(0.25, 0.30, 0.02, 0.30, 0.65),
                            soil=(4.5, 330, 150, 20, 3.6), wx=(8.0, 850, 960), plant=130),
    'northern short-season': dict(share=0.12, states=['ND', 'MN', 'SD'], acres=1500, n=120, prac=(0.55, 0.10, 0.05, 0.35, 0.05),
                                  soil=(1.2, 400, 125, 32, 4.8), wx=(5.5, 520, 900), plant=136),
}


def build(seed, n_farmers=1500):
    rng = np.random.default_rng(seed)
    names = list(SEGMENTS)
    seg = rng.choice(names, size=n_farmers, p=[SEGMENTS[s]['share'] for s in names])
    rows, farmers = [], []
    for i, s in enumerate(seg):
        p = SEGMENTS[s]
        acres = rng.lognormal(np.log(p['acres']), 0.55)
        mega = rng.random() < 0.012
        if mega:
            acres *= rng.uniform(10, 30)
        n_fields = max(1, int(acres / rng.uniform(55, 110)))
        prac = [float(np.clip(rng.beta(1 + 8 * q, 1 + 8 * (1 - q)), 0, 1)) for q in p['prac']]
        slope, elev, ffd, clay, om = p['soil']
        temp, precip, pet = p['wx']
        livestock = s == 'small livestock' or rng.random() < 0.06
        row = {
            'FARMER_ID': f'F{10000 + i}', 'SEASON_YEAR': 2022,
            'SUM_ACRES': round(acres, 1), 'COUNT_FIELDS': n_fields,
            'SUM_N_APPLIED': round(acres * max(0, rng.normal(p['n'], 22)), 0),
            'SUM_LIQUID_MANURE_GAL': round(acres * rng.lognormal(np.log(900), 0.6), 0) if livestock else 0.0,
            'SUM_SOLID_MANURE_LB': round(acres * rng.lognormal(np.log(2500), 0.6), 0) if livestock and rng.random() < 0.5 else 0.0,
            'SHARE_NOTILL': round(prac[0], 3), 'SHARE_COVER_CROP': round(prac[1], 3), 'SHARE_IRRIGATED': round(prac[2], 3),
            'SHARE_TILE_DRAINED': round(prac[3], 3), 'SHARE_LIME': round(prac[4], 3),
            'AVG_SLOPE': round(max(0.1, rng.normal(slope, 0.8)), 2), 'AVG_ELEV': round(rng.normal(elev, 45), 0),
            'AVG_FROST_FREE_DAYS': round(rng.normal(ffd, 6), 0), 'AVG_CLAY': round(rng.normal(clay, 3.5), 1),
            'AVG_OM': round(max(0.5, rng.normal(om, 0.6)), 2),
            'AVG_TEMP': round(rng.normal(temp, 0.7), 2), 'AVG_PRECIP': round(rng.normal(precip, 60), 0),
            'AVG_PET': round(rng.normal(pet, 45), 0),
            'YIELD_NORM': round(rng.normal(1.0 + (0.06 if s in ('irrigated west', 'tile-drained central') else 0), 0.08), 3),
            'AVG_PLANTING_DAY': round(rng.normal(p['plant'], 4), 1),
            'AVG_OPERATION_DAYS': round(rng.normal(9 if s == 'conservation adopters' else 12, 2), 1),
        }
        # a few records with missing soil or weather (fields not yet linked to the soil survey)
        if rng.random() < 0.03:
            row[rng.choice(['AVG_OM', 'AVG_CLAY', 'AVG_PET'])] = None
        rows.append(row)
        farmers.append({'FARMER_ID': row['FARMER_ID'], 'STATE': rng.choice(p['states']),
                        'MAIN_CROPS': {'irrigated west': 'corn-corn', 'tile-drained central': 'corn-soybean',
                                       'conservation adopters': 'corn-soybean-wheat', 'small livestock': 'corn-alfalfa',
                                       'northern short-season': 'soybean-wheat'}[s],
                        'FARMER_IS_DEMO': 'Yes' if rng.random() < 0.006 else 'No',
                        'RETAILER_IS_DEMO': 'Yes' if rng.random() < 0.006 else 'No',
                        'TRUE_SEGMENT': s})
    return pd.DataFrame(rows), pd.DataFrame(farmers)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--out', default='mock_data')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(exist_ok=True)
    fs, farmers = build(a.seed)
    fs.to_csv(out / 'farmer_season.csv', index=False)
    farmers.to_csv(out / 'farmers.csv', index=False)
    print(f'farmer_season {len(fs):,} rows, farmers {len(farmers):,} rows')
    print(farmers.TRUE_SEGMENT.value_counts().to_dict())


if __name__ == '__main__':
    main()
