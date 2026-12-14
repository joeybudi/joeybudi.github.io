"""Mock source tables for the products_all matching notebook.

Three tables, written to mock_data/ as CSV:
  product_ratings.csv   rated products (brand, product name, relative maturity, four response ratings)
  trial_products.csv   trial product catalogue (brand, product name, trait, relative maturity, year, ...)
  products_all.csv      the product catalogue being matched to: one row per SKU (product x trait x packaging)

Brands and product codes are made up; trait package names are the real (public) ones. Each brand copies the *shape* of a real naming
convention so that every case the matcher handles shows up:
  NORTHFIELD  NF0142-3120-EZ1 (trait number after the code), short old codes N15J-3110 (hyphen rule)
  PRAIRIE     PRC52-30RIB, PRC077-26RIB (code spans two digit runs, leading zeros), one-digit-off siblings,
              catalogue rows whose two name fields disagree
  CROPLINE    CL3499VT3P/RIB (trait glued to the code), ~28% of rated products missing from the catalogue
  BRAVO       B01V22AM (code = digits + letter + digits; many products share the first digit run)
  MAYFIELD    2A627PCE and MY0240YHR (two formats; YHR is not a known trait)
  ANVIL       A1717VT2P, few rows, catalogue rows naming one product and describing another
  PINNACLE    rated, but the catalogue uses a different code system, so nothing can match
Trial products add brands that are not in the catalogue (CHAMPLAIN 28G25 GT, CHANNING 180-24R, ...).

Usage: python make_mock_data.py [--seed 11] [--out mock_data]
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# ---- trait vocabulary: catalogue ITEM_TRAIT -> how it is written after the code in names ------------------
#   (seed_trait, tokens a rated name may use, suffix in the catalogue description ITEM_DESC)
AGRISURE_TRAITS = [  # NORTHFIELD
    ('AGRISURE 3120 EZ1', ['3120-EZ1', '3120'], '-3120-EZ1'),
    ('AGRISURE 3000GT (BT11)', ['3000GT'], '-3000GT'),
    ('AGRISURE VIPTERA 3110', ['3110'], '-3110'),
    ('AGRISURE VIPTERA 3111', ['3111'], '-3111'),
    ('AGRISURE 3122 EZ1', ['3122'], '-3122-EZ1'),
    ('AGRISURE VIPTERA 3220 EZ1', ['3220', 'V'], '-3220-EZ1'),
    ('AGRISURE 3120A EZ1', ['3120A'], '-3120A-EZ1'),
    ('AGRISURE DURACADE 5122 EZ1', ['5122', 'D'], '-5122-EZ1'),
    ('AGRISURE DURACADE 5222 EZ1', ['DV'], '-5222-EZ1'),
    ('AGRISURE VIPTERA 3330A EZ1', ['3330'], '-3330A-EZ1'),  # names say 3330, trait_dict only knows 3330A: a vocabulary gap
]
PRAIRIE_TRAITS = [('SS-RIB', 'SS-RIB'), ('SS', 'SS'), ('VT2P-RIB', 'VT2P-RIB'), ('SS/RA', 'SS/RA')]
CROPLINE_TRAITS = [('VT2P-RIB', 'VT2P/RIB'), ('VT3P-RIB', 'VT3P/RIB'), ('SS/RA', 'SS/RA'), ('VT2P', 'VT2P')]
BRAVO_TRAITS = [('OPTIMUM ACREMAX', 'AM'), ('OPTIMUM ACREMAX LEPTRA', 'AML'), ('OPTIMUM ACREMAX XTREME', 'AMXT'),
                ('POWER CORE/ENLIST', 'PCE'), ('QROME', 'Q'), ('POWER CORE REFUGE ADV', 'PW')]
MAYFIELD_TRAITS = [('POWER CORE/ENLIST', 'PCE'), ('VORCEED ENLIST', 'V'), ('QROME', 'Q'), ('OPTIMUM ACREMAX', 'AM')]
ANVIL_TRAITS = [('VT2P-RIB', 'VT2P'), ('VT2P/DG-RIB', 'DGVT2P'), ('SS-RIB', 'SS')]
PACKS = ['SP50', 'SP80', 'MB40', 'BX45', 'TOTE']


class Catalog:
    """Collects catalogue (products_all) rows; one row per SKU."""

    def __init__(self, rng):
        self.rng, self.rows, self.next_item = rng, [], 100001

    def add(self, brand, name_im, desc2, seed_trait, n_skus=None, dnu_rate=0.06):
        for pack in self.rng.choice(PACKS, size=n_skus or int(self.rng.integers(2, 6)), replace=False):
            desc1 = f'{desc2} {pack}'
            if self.rng.random() < dnu_rate:
                desc1 = f'DNU {desc1}'  # discontinued items: filtered out when the catalogue is loaded
            self.rows.append({'ITEM_ID': self.next_item, 'ITEM_LABEL': desc1, 'ITEM_DESC': desc2,
                              'SEGMENT': 'SEED', 'CROP_LINE': 'CORN',
                              'BRAND': brand, 'PRODUCT': name_im,
                              'ITEM_TRAIT': seed_trait})
            self.next_item += 1


def unique_codes(rng, make, n):
    seen, out = set(), []
    while len(out) < n:
        c = make()
        if c not in seen:
            seen.add(c); out.append(c)
    return out


def build(seed):
    rng = np.random.default_rng(seed)
    cat = Catalog(rng)
    rated = []  # (brand, name)
    trial = []  # (brand, name, trait)

    def pick(seq, k):
        return [seq[i] for i in rng.choice(len(seq), size=k, replace=False)]

    # ---------------- NORTHFIELD: NF#### + trait number, plus short old codes N##X ----------------
    nf_codes = unique_codes(rng, lambda: f'NF{rng.integers(1, 9999):04d}', 230)
    short = unique_codes(rng, lambda: f'N{rng.integers(10, 99)}{rng.choice(list("ABCDHJKLPTX"))}', 30)
    for code in nf_codes + short:
        traits = pick(AGRISURE_TRAITS[:9], int(rng.integers(1, 3)))
        in_cat = rng.random() < 0.9
        if in_cat:
            for st, _, suf in traits:
                cat.add('NORTHFIELD', code, code + suf, st)
        if rng.random() < 0.03 and in_cat:  # vocabulary gap: trait not in trait_dict
            cat.add('NORTHFIELD', code, code + '-3330A-EZ1', 'AGRISURE VIPTERA 3330A EZ1')
            rated.append(('NORTHFIELD', f'{code}-3330'))
            continue
        st, toks, _ = traits[0]
        if rng.random() < 0.8:
            rated.append(('NORTHFIELD', f'{code}-{rng.choice(toks)}'))
        elif rng.random() < 0.5:
            trial.append(('NORTHFIELD BRAND', f'{code}-{rng.choice(toks)}', st))
    # catalogue-only neighbours one character away (near misses), e.g. N15T vs N35T
    for code in pick(short, 8):
        sib = code[0] + str((int(code[1]) + 2) % 10) + code[2:]
        cat.add('NORTHFIELD', sib, f'{sib}-3110', 'AGRISURE VIPTERA 3110')

    # ---------------- PRAIRIE: PRC##-## (RM + number), RIB names, siblings one digit off ----------------
    def prc():
        rm = int(rng.integers(42, 68))
        rm_s = f'0{rng.integers(70, 99)}' if rng.random() < 0.08 else str(rm)
        return f'PRC{rm_s}-{rng.integers(10, 99)}'
    prc_codes = unique_codes(rng, prc, 300)
    for code in prc_codes:
        traits = pick(PRAIRIE_TRAITS, int(rng.integers(1, 4)))
        in_cat = rng.random() < 0.82
        if in_cat:
            for st, suf in traits:
                cat.add('PRAIRIE', code, code + suf, st)
        elif rng.random() < 0.6:  # rated product missing, but a sibling one digit off is in the catalogue
            sib = code[:-1] + str((int(code[-1]) + int(rng.integers(1, 9))) % 10)
            cat.add('PRAIRIE', sib, sib + 'SS-RIB', 'SS-RIB')
        r = rng.random()
        name = code + ('RIB' if r < 0.7 else ('' if r < 0.88 else traits[0][1].replace('-RIB', '')))
        if rng.random() < 0.85:
            rated.append(('PRAIRIE', name))
        else:
            trial.append(('PRAIRIE', name, traits[0][0]))
    # catalogue rows whose NAME_IM names one product and ITEM_DESC another (ITEM_DESC decides)
    for code in pick(prc_codes, 10):
        other = code[:-2] + f'{rng.integers(10, 99)}'
        cat.add('PRAIRIE', other, code + 'SS-RIB', 'SS-RIB', n_skus=2)

    # ---------------- CROPLINE: CL#### + trait glued on; many rated products not in the catalogue ----------------
    cl_codes = unique_codes(rng, lambda: f'CL{rng.integers(2000, 6999)}', 260)
    for code in cl_codes:
        traits = pick(CROPLINE_TRAITS, int(rng.integers(1, 3)))
        if rng.random() < 0.72:
            for st, suf in traits:
                cat.add('CROPLINE', code, code + suf, st)
        st, suf = traits[0]
        if rng.random() < 0.06:  # rated with a trait the catalogue doesn't carry for this product
            suf = 'VT3P/RIB' if suf != 'VT3P/RIB' else 'VT2P/RIB'
        name = code + (suf if rng.random() < 0.85 else '')
        if rng.random() < 0.7:
            rated.append(('CROPLINE', name))
        else:
            trial.append(('CROPLINE', name, st))

    # ---------------- BRAVO: B##L## + trait; the first digit run is shared by many products ----------------
    br_codes = unique_codes(rng, lambda: f'B{rng.integers(0, 12):02d}{rng.choice(list("VXHMRT"))}{rng.integers(10, 99)}', 130)
    for code in br_codes:
        traits = pick(BRAVO_TRAITS, int(rng.integers(1, 3)))
        if rng.random() < 0.95:
            for st, suf in traits:
                cat.add('BRAVO', code, code + suf, st)
        st, suf = traits[0]
        if rng.random() < 0.05:  # stated trait the catalogue doesn't have for this product (B01X44V vs PCE)
            suf = 'V'
        name = code + suf
        if rng.random() < 0.75:
            rated.append(('BRAVO', name))
        else:
            trial.append(('BRAVO', name, st))

    # ---------------- MAYFIELD: #L### (most) and MY#### + suffix not in the vocabulary ----------------
    my_a = unique_codes(rng, lambda: f'{rng.integers(1, 9)}{rng.choice(list("ABCDEFGH"))}{rng.integers(100, 999)}', 120)
    my_b = unique_codes(rng, lambda: f'{rng.integers(0, 2)}{rng.integers(100, 999)}', 30)
    for code in my_a:
        traits = pick(MAYFIELD_TRAITS, int(rng.integers(1, 3)))
        if rng.random() < 0.85:
            for st, suf in traits:
                cat.add('MAYFIELD', code, f'MY{code} {suf}', st)
        name = code + (traits[0][1] if rng.random() < 0.7 else '')
        (rated.append(('MAYFIELD', name)) if rng.random() < 0.8 else trial.append(('MAYFIELD', name, traits[0][0])))
    for code in my_b:
        st, suf = MAYFIELD_TRAITS[0]
        if rng.random() < 0.85:
            cat.add('MAYFIELD', code, f'MY{code} {suf}', st)
        rated.append(('MAYFIELD', f'MY{code}{rng.choice(["YHR", "CYXR"])}'))

    # ---------------- ANVIL: A#### + trait; few rows; NAME_IM vs ITEM_DESC disagree ----------------
    an_codes = unique_codes(rng, lambda: f'{rng.integers(1000, 1999)}', 14)
    for i, code in enumerate(an_codes):
        st, suf = ANVIL_TRAITS[i % len(ANVIL_TRAITS)]
        if i % 2 == 0:
            cat.add('ANVIL', code, f'A{code} {st}', st)
        if i % 4 == 1:  # NAME_IM says this product, ITEM_DESC describes another one
            cat.add('ANVIL', code, f'A{an_codes[(i + 3) % len(an_codes)]} {st}', st, n_skus=2)
        rated.append(('ANVIL', f'A{code}{suf}'))

    # ---------------- PINNACLE: rated, but the catalogue uses another code system ----------------
    for _ in range(120):
        rated.append(('PINNACLE', f'P{rng.integers(0, 2)}{rng.integers(100, 999)}{rng.choice(["AM", "Q", "AML", ""])}'))
    for _ in range(60):
        c = f'PN{rng.integers(10, 99)}{rng.choice(list("KLMNY"))}{rng.integers(10, 99)}'
        cat.add('PINNACLE', c, c + ' AM', 'OPTIMUM ACREMAX')

    # ---------------- trial-only brands not in the catalogue (pattern core cases) ----------------
    def many(brand, make, n, trait):
        for _ in range(n):
            trial.append((brand, make(), trait))
    many('CHAMPLAIN', lambda: f'{rng.integers(10, 99)}{rng.choice(list("GHKR"))}{rng.integers(10, 99)}{rng.choice([" GT", " VT2PRIB", "SS", ""])}', 160, 'GT')
    many('CHANNING', lambda: f'{rng.integers(100, 215)}-{rng.integers(10, 99)}{rng.choice(["R", "STXRIB", "VT2PRIB", ""])}', 170, 'VT2P')
    many('MAVERICK', lambda: f'{rng.integers(3000, 6999)}{rng.choice(["VT2P", "SS", "RR", "PCE"])}', 120, 'VT2P')
    many('SEEDCREST', lambda: f'SC {rng.integers(10, 99)}{rng.choice(list("QRT"))}{rng.integers(10, 99)}V4{rng.choice([" (RIB)", ""])}', 60, 'V4')
    many('PROUD', lambda: f'A{rng.integers(4000, 6999)}{rng.choice(list("GHKMPRT"))}{rng.integers(1, 9)} RIB', 12, 'G')
    many('BECKER', lambda: f'{rng.integers(4000, 6999)}{rng.choice(["D2", "AM", "Q", "SS"])}', 90, '')
    many('EXPERIMENTAL', lambda: f'EXP{rng.integers(1000, 9999)}', 25, '')
    # trial rows that duplicate a rated product (dropped: the rated row wins) and one product under two brands
    for b, n in pick(rated, 30):
        trial.append((b + (' BRAND' if b == 'NORTHFIELD' else ''), n, ''))

    # ---------------- assemble ----------------
    ratings = pd.DataFrame(rated, columns=['BRAND', 'PRODUCT_NAME'])
    ratings = pd.concat([ratings, ratings.sample(10, random_state=seed)], ignore_index=True)  # a few duplicates
    ratings['RM'] = rng.integers(85, 118, len(ratings))
    for c in ['RESP_N', 'RESP_POP', 'RESP_CC', 'RESP_P']:
        ratings[c] = rng.integers(1, 10, len(ratings))
    ratings['INSERT_DATE'] = pd.to_datetime('2025-01-01') + pd.to_timedelta(rng.integers(0, 600, len(ratings)), 'D')

    trials = pd.DataFrame(trial, columns=['BRAND', 'PRODUCT_ID', 'TRAIT'])
    trials.insert(0, 'ID', np.arange(5001, 5001 + len(trials)))
    trials['CROP'] = 'Corn'
    trials['RM'] = rng.integers(85, 120, len(trials))
    trials['COMMERCIAL_YEAR'] = rng.integers(2019, 2027, len(trials))
    trials['PRODUCT_TYPE'] = 'PRODUCT'
    trials['STATUS'] = rng.choice(['ACTIVE', 'RETIRED'], len(trials), p=[0.8, 0.2])

    items = pd.DataFrame(cat.rows)
    return ratings.sample(frac=1, random_state=seed).reset_index(drop=True), trials, items


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--out', default='mock_data')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(exist_ok=True)
    ratings, trials, items = build(a.seed)
    for name, df in [('product_ratings', ratings), ('trial_products', trials), ('products_all', items)]:
        df.to_csv(out / f'{name}.csv', index=False)
        print(f'{name:16s} {len(df):7,d} rows  {df.shape[1]:2d} cols')
    print('rated by brand:', ratings.BRAND.value_counts().to_dict())
    print('catalogue SKUs by brand:', items.BRAND.value_counts().to_dict())


if __name__ == '__main__':
    main()
