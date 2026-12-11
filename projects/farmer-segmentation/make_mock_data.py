"""Mock source tables for the farmer segmentation notebook.

Two tables, written to mock_data/ as CSV:
  farmer_season.csv   one row per farmer for the 2022 season: farm size, nitrogen and manure, share of fields with
                      each practice (no-till, cover crops, irrigation, tile drainage, lime), average soil (SSURGO-style)
                      and weather (gridMET-style) across the farmer's fields, normalized yield, planting and operation days
  farmers.csv         farmer table: demo-account flags for the farmer and its retailer, state, main crops

Everything is made up. Each farmer has a main type out of five:
  irrigated western corn | tile-drained central Corn Belt | conservation adopters | small livestock farms (manure, lime)
  | northern short-season
but real growers are not textbook cases, so the data is deliberately messy:
  * each farmer blends its main type with a second one (--blend sets how far, on average), so practices, nitrogen
    and farm size sit between type centres rather than on them
  * soil and weather come from where the farm is (its state), not from its type; types share states, and some
    farmers sit outside their type's usual states
  * practice shares are noisy, and main crops are only loosely tied to the type
Plus a handful of mega farms (10-30x the acres) and demo accounts, which is what made the original's first run
produce "outlier" clusters.

Usage: python make_mock_data.py [--seed 3] [--blend 0.12] [--out mock_data]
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


# state centres for soil (slope, elev m, frost-free days, clay %, om %) and weather (temp C, precip mm, pet mm)
STATES = {
    'NE': ((1.6, 560, 160, 24, 2.4), (10.8, 600, 1200)), 'KS': ((1.4, 480, 175, 26, 2.0), (12.6, 650, 1300)),
    'SD': ((1.5, 500, 145, 26, 3.0), (8.3, 560, 1050)),  'ND': ((1.2, 450, 125, 32, 4.6), (5.6, 480, 900)),
    'MN': ((1.6, 340, 140, 28, 4.6), (6.8, 720, 950)),   'IA': ((2.4, 320, 165, 28, 3.9), (9.6, 860, 1030)),
    'IL': ((1.6, 210, 180, 28, 3.4), (11.0, 960, 1080)), 'IN': ((2.0, 240, 175, 25, 2.9), (11.0, 1040, 1060)),
    'OH': ((2.6, 280, 170, 25, 2.6), (10.6, 1000, 1040)), 'MO': ((3.6, 250, 190, 26, 2.4), (12.4, 1060, 1120)),
    'WI': ((3.8, 330, 145, 20, 3.4), (7.4, 830, 950)),   'MI': ((3.2, 260, 150, 18, 2.8), (8.4, 820, 960)),
}
CROPS = {'irrigated west': ['corn-corn', 'corn-soybean'], 'tile-drained central': ['corn-soybean', 'corn-corn'],
         'conservation adopters': ['corn-soybean-wheat', 'corn-soybean'], 'small livestock': ['corn-alfalfa', 'corn-soybean'],
         'northern short-season': ['soybean-wheat', 'corn-soybean']}


def build(seed, n_farmers=1500, blend=0.12):
    rng = np.random.default_rng(seed)
    names = list(SEGMENTS)
    seg = rng.choice(names, size=n_farmers, p=[SEGMENTS[s]['share'] for s in names])
    rows, farmers = [], []
    for i, s in enumerate(seg):
        p = SEGMENTS[s]
        other = SEGMENTS[rng.choice([x for x in names if x != s])]
        w = float(np.clip(rng.beta(2, 2 / blend - 2), 0, 0.6))         # weight on the second type, mean ~ blend
        mix = lambda a, b: (1 - w) * a + w * b
        acres = rng.lognormal(np.log(mix(p['acres'], other['acres'])), 0.75)
        mega = rng.random() < 0.012
        if mega:
            acres *= rng.uniform(10, 30)
        n_fields = max(1, int(acres / rng.uniform(45, 130)))
        prac = [float(np.clip(rng.beta(1 + 8 * mix(q, r), 1 + 8 * (1 - mix(q, r))), 0, 1))
                for q, r in zip(p['prac'], other['prac'])]
        state = rng.choice(p['states']) if rng.random() < 0.8 else rng.choice(list(STATES))
        (slope, elev, ffd, clay, om), (temp, precip, pet) = STATES[state]
        if s == 'conservation adopters':
            slope += 1.0                                                 # adopters farm the rolling ground
        livestock = rng.random() < mix(0.9 if s == 'small livestock' else 0.06, 0.9 if other is SEGMENTS['small livestock'] else 0.06)
        row = {
            'FARMER_ID': f'F{10000 + i}', 'SEASON_YEAR': 2022,
            'SUM_ACRES': round(acres, 1), 'COUNT_FIELDS': n_fields,
            'SUM_N_APPLIED': round(acres * max(0, rng.normal(mix(p['n'], other['n']), 35)), 0),
            'SUM_LIQUID_MANURE_GAL': round(acres * rng.lognormal(np.log(900), 0.8), 0) if livestock else 0.0,
            'SUM_SOLID_MANURE_LB': round(acres * rng.lognormal(np.log(2500), 0.8), 0) if livestock and rng.random() < 0.5 else 0.0,
            'SHARE_NOTILL': round(prac[0], 3), 'SHARE_COVER_CROP': round(prac[1], 3), 'SHARE_IRRIGATED': round(prac[2], 3),
            'SHARE_TILE_DRAINED': round(prac[3], 3), 'SHARE_LIME': round(prac[4], 3),
            'AVG_SLOPE': round(max(0.1, rng.normal(slope, 1.1)), 2), 'AVG_ELEV': round(rng.normal(elev, 60), 0),
            'AVG_FROST_FREE_DAYS': round(rng.normal(ffd, 8), 0), 'AVG_CLAY': round(rng.normal(clay, 4.5), 1),
            'AVG_OM': round(max(0.5, rng.normal(om, 0.8)), 2),
            'AVG_TEMP': round(rng.normal(temp, 1.0), 2), 'AVG_PRECIP': round(rng.normal(precip, 90), 0),
            'AVG_PET': round(rng.normal(pet, 60), 0),
            'YIELD_NORM': round(rng.normal(1.0 + (0.04 if s in ('irrigated west', 'tile-drained central') else 0), 0.10), 3),
            'AVG_PLANTING_DAY': round(rng.normal(mix(p['plant'], other['plant']) + (ffd - 160) * -0.15, 6), 1),
            'AVG_OPERATION_DAYS': round(rng.normal(mix(9 if s == 'conservation adopters' else 12, 12), 2.5), 1),
        }
        # a few records with missing soil or weather (fields not yet linked to the soil survey)
        if rng.random() < 0.03:
            row[rng.choice(['AVG_OM', 'AVG_CLAY', 'AVG_PET'])] = None
        rows.append(row)
        crops = CROPS[s]
        farmers.append({'FARMER_ID': row['FARMER_ID'], 'STATE': state,
                        'MAIN_CROPS': crops[0] if rng.random() < 0.7 else crops[1],
                        'FARMER_IS_DEMO': 'Yes' if rng.random() < 0.006 else 'No',
                        'RETAILER_IS_DEMO': 'Yes' if rng.random() < 0.006 else 'No',
                        'TRUE_SEGMENT': s})
    return pd.DataFrame(rows), pd.DataFrame(farmers)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--blend', type=float, default=0.12, help='average weight on each farmer\'s second type')
    ap.add_argument('--out', default='mock_data')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(exist_ok=True)
    fs, farmers = build(a.seed, blend=a.blend)
    fs.to_csv(out / 'farmer_season.csv', index=False)
    farmers.to_csv(out / 'farmers.csv', index=False)
    print(f'farmer_season {len(fs):,} rows, farmers {len(farmers):,} rows')
    print(farmers.TRUE_SEGMENT.value_counts().to_dict())


if __name__ == '__main__':
    main()
