"""Regenerate every cell of Supplementary_Material_3_Cleaned_Dataset.csv (Yongzhong 2026,
Frontiers in Psychology 17:1918341) with NumPy's legacy generator, seed 999, and compare.

Reads  cleaned_dataset.csv  (the supplementary file, transcribed unchanged: 890 rows x 35 columns)
Writes compare.csv          (row, sheet_row, then <column>_published / _generated / _diff)
Exits 0 only if every one of the 31,150 cells is reproduced.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
n = 890

# ---------------------------------------------------------------- the recipe (one stream)
np.random.seed(999)

gen = {}      # column -> values as they would be written to the file
raw = {}      # column -> exact generator output before round() and clip()

# Demographics: np.random.choice with fixed probabilities, 890 uniforms each (draws 0-3559)
gen['Grade'] = np.random.choice([1, 2, 3, 4, 5], n, p=[0.35, 0.30, 0.20, 0.10, 0.05])
gen['Gender'] = np.random.choice([1, 2], n, p=[0.45, 0.55])
gen['Ethnicity'] = np.random.choice([1, 2, 3, 4, 5, 6], n, p=[0.55, 0.15, 0.15, 0.05, 0.05, 0.05])
gen['Province'] = np.random.choice([1, 2, 3], n, p=[0.70, 0.15, 0.15])

# Latent scale scores: four normal vectors, OSS, EI and SoCC built on DCP (and OSS)
DCP = np.random.normal(0, 1, n)
OSS = 0.5 * DCP + np.random.normal(0, 0.6, n)
EI = 0.3 * DCP + 0.4 * OSS + np.random.normal(0, 0.6, n)
SoCC = 0.6 * DCP + 0.4 * OSS + np.random.normal(0, 0.5, n)

# Items: centre + loading * latent + normal noise + one uniform shift per item,
# rounded and clipped to the 1-5 Likert range.
#        scale  latent  items  centre  loading  noise SD
SCALES = [('DCP', DCP, 8, 3.2, 0.8, 1.0),
          ('OSS', OSS, 5, 3.4, 0.8, 0.8),
          ('EI', EI, 5, 3.5, 0.7, 0.75),
          ('SoCC', SoCC, 12, 3.3, 0.8, 1.3)]
for name, latent, k, centre, loading, noise_sd in SCALES:
    for i in range(1, k + 1):
        x = centre + loading * latent + np.random.normal(0, noise_sd, n) + np.random.uniform(-0.15, 0.15)
        raw[f'{name}_{i}'] = x
        gen[f'{name}_{i}'] = np.clip(np.round(x), 1, 5).astype(int)
    if name == 'DCP':
        # DCP_9 (attention check, "please select Often" = 4): 4 everywhere, then 17 rows
        # overwritten. Python evaluates the right-hand side first, so the answers are drawn
        # before the rows.
        dcp9 = np.full(n, 4)
        answers = np.random.choice([1, 2, 3, 5], 17)
        rows = np.random.choice(n, 17)
        dcp9[rows] = answers
        gen['DCP_9'] = dcp9

# ---------------------------------------------------------------- compare
with open(HERE / 'cleaned_dataset.csv', encoding='utf-8-sig') as f:
    rd = csv.reader(f)
    header = next(rd)
    pub_rows = [list(map(int, r)) for r in rd]
assert len(pub_rows) == n and len(header) == 35
pub = {c: np.array([r[j] for r in pub_rows]) for j, c in enumerate(header)}
assert sorted(gen) == sorted(header), 'column sets differ'

CATEGORICAL = {'Grade', 'Gender', 'Ethnicity', 'Province'}
out = []
for i in range(n):
    row = {'row': i + 1, 'sheet_row': i + 2}
    for c in header:
        p = int(pub[c][i])
        row[f'{c}_published'] = p
        if c in raw:
            g = float(raw[c][i])
            row[f'{c}_generated'] = repr(g)
            d = p - g
            row[f'{c}_diff'] = '0' if d == 0 else f'{d:.2e}'
        elif c in CATEGORICAL:
            row[f'{c}_generated'] = str(int(gen[c][i]))
            row[f'{c}_diff'] = ''
        else:   # DCP_9: an integer written directly
            g = int(gen[c][i])
            row[f'{c}_generated'] = str(g)
            row[f'{c}_diff'] = '0' if p == g else f'{p - g:.2e}'
    out.append(row)
with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

groups = [('Demographics (Grade, Gender, Ethnicity, Province)', ['Grade', 'Gender', 'Ethnicity', 'Province']),
          ('DCP_1-DCP_8', [f'DCP_{i}' for i in range(1, 9)]),
          ('DCP_9 (attention check)', ['DCP_9']),
          ('OSS_1-OSS_5', [f'OSS_{i}' for i in range(1, 6)]),
          ('EI_1-EI_5', [f'EI_{i}' for i in range(1, 6)]),
          ('SoCC_1-SoCC_12', [f'SoCC_{i}' for i in range(1, 13)])]
ok_total = n_total = 0
for label, cols in groups:
    ok = sum(int((gen[c] == pub[c]).sum()) for c in cols)
    tot = n * len(cols)
    ok_total += ok
    n_total += tot
    print(f'{label}: {ok:,} of {tot:,} cells reproduced')
bad = [(c, i + 2) for c in header for i in np.flatnonzero(gen[c] != pub[c])]
for c, r in bad[:20]:
    print(f'  mismatch: column {c}, sheet row {r}')
text = ','.join(header) + '\n' + ''.join(','.join(str(int(gen[c][i])) for c in header) + '\n' for i in range(n))
same = text == (HERE / 'cleaned_dataset.csv').read_text(encoding='utf-8-sig')
print(f'Generated file written as CSV is {"byte-identical" if same else "NOT identical"} to cleaned_dataset.csv')
print(f'\n{ok_total:,} of {n_total:,} cells reproduced (890 rows x 35 columns, NumPy seed 999).')
sys.exit(0 if ok_total == n_total else 1)
