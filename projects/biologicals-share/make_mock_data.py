"""Mock source tables for the biologicals vs crop protection share notebook.

Three tables, written to mock_data/ as CSV:
  shipments.csv   one row per shipped order line: retailer, ship-to location, item, unit, crop year, revenue, quantity
  items.csv       item attributes: description, use group, brand family, product line code
  retailers.csv   parent retailers: name, city, state, latitude, longitude

Everything is made up. The structure copies a distributor's crop input business: conventional CROP PROTECTION products
for each use (seed treatment, nematode, disease and insect control, plant health), and for many of them a BIOLOGICAL
alternative for the same use. Cases the notebook has to handle:
  * a biological item is flagged by its brand family OR by a 'BIO ' prefix in its product line code
  * the two versions share a common product name once the 'CP ' / 'BIO ' prefix is removed
  * the same product ships in gallons and quarts
  * returns come through as negative quantity and negative revenue
  * some crop protection products have no biological alternative at all

Usage: python make_mock_data.py [--seed 5] [--out mock_data]
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

CATEGORIES = {   # use group -> products; a CP product is conventional crop protection, BIO its biological alternative
    'SEED TREATMENT': ['SEEDGUARD', 'ROOT START', 'EARLY VIGOR', 'COAT PRO'],
    'NEMATODE CONTROL': ['NEMA STOP', 'CYST GUARD', 'ROOTKNOT X'],
    'DISEASE CONTROL': ['LEAF GUARD', 'STALK SHIELD', 'MOLD STOP', 'BLIGHT BLOCK', 'RUST GUARD', 'CANKER CLEAR'],
    'INSECT CONTROL': ['BORER BLOCK', 'APHID STOP', 'MITE GUARD', 'WORM SHIELD', 'BEETLE BAN'],
    'PLANT HEALTH': ['STRESS SHIELD', 'N BOOST', 'ROOT BOOST', 'GREEN UP'],
}
HAS_BIO = {'SEEDGUARD', 'ROOT START', 'NEMA STOP', 'CYST GUARD', 'LEAF GUARD', 'MOLD STOP', 'RUST GUARD',
           'APHID STOP', 'MITE GUARD', 'WORM SHIELD', 'STRESS SHIELD', 'N BOOST', 'ROOT BOOST'}
PRICE_GA = {'SEED TREATMENT': 160, 'NEMATODE CONTROL': 120, 'DISEASE CONTROL': 85, 'INSECT CONTROL': 70, 'PLANT HEALTH': 45}
STATES = {  # state: (lat, lon, weight)
    'IA': (42.0, -93.5, 0.16), 'MN': (45.5, -94.5, 0.12), 'IL': (40.0, -89.2, 0.13), 'NE': (41.5, -99.5, 0.09),
    'IN': (40.0, -86.2, 0.08), 'OH': (40.3, -82.8, 0.07), 'WI': (44.5, -89.8, 0.07), 'SD': (44.4, -100.0, 0.06),
    'ND': (47.5, -100.5, 0.05), 'KS': (38.5, -98.5, 0.06), 'MO': (38.4, -92.5, 0.06), 'MI': (43.4, -84.7, 0.05),
}
TOWNS = ['Prairie', 'Cedar', 'Willow', 'Maple', 'Elm', 'Harvest', 'River', 'Golden', 'Hill', 'Lake', 'Pine', 'Oak',
         'Meadow', 'Sun', 'Clear', 'Stone', 'Green', 'Silver', 'Bluff', 'Spring']
SUFFIX = ['Co-op', 'Ag Services', 'Farm Supply', 'Agronomy', 'Grain & Supply', 'Ag Partners']


def build(seed):
    rng = np.random.default_rng(seed)

    # ---- items: one crop protection item per product and unit, plus biological versions where they exist ----
    items, n = [], 700000
    for cat, prods in CATEGORIES.items():
        for prod in prods:
            units = ['GA', 'QT'] if cat in ('DISEASE CONTROL', 'INSECT CONTROL', 'PLANT HEALTH') else ['GA']
            if cat == 'SEED TREATMENT':
                units = ['GA', 'EA']
            for uom in units:
                n += 1
                items.append({'ITEM_ID': n, 'ITEM_DESC': f'CP {prod} {uom}', 'CATEGORY': cat, 'BRAND_FAMILY': 'CROP PROTECTION',
                              'PRODUCT_LINE': f'CP {prod}', 'PRODUCT': prod, 'UOM': uom, 'IS_PL': False})
                if prod in HAS_BIO:
                    n += 1
                    # biological items are flagged inconsistently: some by brand family, some only by the line code
                    fam = 'BIOLOGICAL' if rng.random() < 0.6 else 'CROP PROTECTION'
                    items.append({'ITEM_ID': n, 'ITEM_DESC': f'BIO {prod} {uom}', 'CATEGORY': cat, 'BRAND_FAMILY': fam,
                                  'PRODUCT_LINE': f'BIO {prod}', 'PRODUCT': prod, 'UOM': uom, 'IS_PL': True})
    items = pd.DataFrame(items)

    # ---- retailers: parent retailers with a location and an appetite for biologicals ----
    states = list(STATES)
    w = np.array([STATES[s][2] for s in states]); w = w / w.sum()
    rets, names = [], set()
    while len(rets) < 140:
        st = rng.choice(states, p=w)
        name = f'{rng.choice(TOWNS)} {rng.choice(TOWNS)} {rng.choice(SUFFIX)}'
        if name in names:
            continue
        names.add(name)
        lat, lon, _ = STATES[st]
        rets.append({'RETAILER_ID': 9000 + len(rets), 'RETAILER_NAME': name, 'CITY': f'{rng.choice(TOWNS)}ville',
                     'STATE': st, 'LATITUDE': round(lat + rng.normal(0, 1.0), 4), 'LONGITUDE': round(lon + rng.normal(0, 1.4), 4)})
    rets = pd.DataFrame(rets)
    size = rng.lognormal(0, 1.1, len(rets))                     # some retailers are 10x bigger than others
    pl_appetite = np.clip(rng.beta(1.3, 2.2, len(rets)), 0, 1)  # share of a use's volume a retailer moves to biologicals
    pl_appetite[rng.random(len(rets)) < 0.35] = 0               # a third carry no biologicals at all
    # regional pattern: biologicals are a bit more popular in the eastern Corn Belt
    east = rets.STATE.isin(['IL', 'IN', 'OH', 'MI']).to_numpy()
    pl_appetite = np.where((pl_appetite > 0) & east, np.clip(pl_appetite + 0.15, 0, 0.95), pl_appetite)

    # ---- shipments: order lines per retailer, year, product ----
    lines, order = [], 5_000_000
    year_trend = {2021: 0.8, 2022: 0.9, 2023: 1.0, 2024: 1.08, 2025: 1.15}   # biologicals grow over time
    for r, ret in rets.iterrows():
        n_ship_to = int(rng.integers(1, 6))
        for year, trend in year_trend.items():
            for prod_row in items[~items.IS_PL].itertuples():
                if rng.random() > 0.35:   # a retailer buys about a third of the catalogue in a year
                    continue
                gallons = size[r] * rng.lognormal(4.2, 0.9) * (0.25 if prod_row.UOM == 'QT' else 1)
                qty_unit = gallons * (4 if prod_row.UOM == 'QT' else 1)
                pl_share = min(pl_appetite[r] * trend, 0.95) if prod_row.PRODUCT in HAS_BIO else 0
                pl_item = items[(items.PRODUCT == prod_row.PRODUCT) & (items.UOM == prod_row.UOM) & items.IS_PL]
                for is_pl, share in ((False, 1 - pl_share), (True, pl_share)):
                    if share <= 0.01:
                        continue
                    item = pl_item.iloc[0] if is_pl else items.loc[items.ITEM_ID == prod_row.ITEM_ID].iloc[0]
                    price = PRICE_GA[item.CATEGORY] / (4 if item.UOM == 'QT' else 1) * (1.15 if is_pl else 1.0)
                    price *= rng.normal(1, 0.05)
                    for _ in range(int(rng.integers(1, 4))):   # split across a few order lines
                        q = max(1, round(qty_unit * share * rng.uniform(0.2, 0.6)))
                        order += 1
                        lines.append({'ORDER_ID': order, 'RETAILER_ID': ret.RETAILER_ID, 'SHIP_TO_ID': ret.RETAILER_ID * 10 + int(rng.integers(0, n_ship_to)),
                                      'ITEM_ID': item.ITEM_ID, 'UOM': item.UOM, 'CROP_YEAR': year,
                                      'QTY': q, 'REVENUE': round(q * price, 2)})
                    if rng.random() < 0.04:   # a return
                        q = -max(1, round(qty_unit * share * 0.1))
                        order += 1
                        lines.append({'ORDER_ID': order, 'RETAILER_ID': ret.RETAILER_ID, 'SHIP_TO_ID': ret.RETAILER_ID * 10,
                                      'ITEM_ID': item.ITEM_ID, 'UOM': item.UOM, 'CROP_YEAR': year,
                                      'QTY': q, 'REVENUE': round(q * price, 2)})
    ship = pd.DataFrame(lines)
    items_out = items.drop(columns=['PRODUCT', 'IS_PL'])
    return ship, items_out, rets


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seed', type=int, default=5)
    ap.add_argument('--out', default='mock_data')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(exist_ok=True)
    ship, items, rets = build(a.seed)
    for name, df in [('shipments', ship), ('items', items), ('retailers', rets)]:
        df.to_csv(out / f'{name}.csv', index=False)
        print(f'{name:10s} {len(df):8,d} rows  {df.shape[1]:2d} cols')


if __name__ == '__main__':
    main()
