"""Consistency checks that need no generator: recompute the paper's reported statistics from
cleaned_dataset.csv (the supplementary dataset) and compare them with the printed values.

Published values are typed in below from the article (Tables 1-8, the Results text and
Figure 5's labels). figure_comparison.csv is written by make_overlays.py.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
with open(HERE / 'cleaned_dataset.csv', encoding='utf-8-sig') as f:
    rd = csv.reader(f)
    header = next(rd)
    data = np.array([list(map(int, r)) for r in rd], dtype=float)
col = {c: data[:, j] for j, c in enumerate(header)}
n = len(data)

ITEMS = {'DCP': [f'DCP_{i}' for i in range(1, 9)], 'OSS': [f'OSS_{i}' for i in range(1, 6)],
         'SoCC': [f'SoCC_{i}' for i in range(1, 13)], 'EI': [f'EI_{i}' for i in range(1, 6)]}
S = {s: np.column_stack([col[c] for c in cs]).mean(1) for s, cs in ITEMS.items()}
minority = (col['Ethnicity'] > 1).astype(float)


def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + list(X))
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ b
    df = len(y) - X.shape[1]
    se = np.sqrt(np.diag(res @ res / df * np.linalg.inv(X.T @ X)))
    r2 = 1 - (res @ res) / ((y - y.mean()) @ (y - y.mean()))
    return b, se, b / se, 2 * stats.t.sf(np.abs(b / se), df), r2, df


def alpha(cols):
    X = np.column_stack([col[c] for c in cols])
    k = X.shape[1]
    return k / (k - 1) * (1 - X.var(0, ddof=1).sum() / X.sum(1).var(ddof=1))


k = 0


def obs(title):
    global k
    k += 1
    print(f'\n{k}. {title}')


obs('Table 1 (demographics) equals the file\'s counts')
rows = [('Male (Gender=1)', (col['Gender'] == 1).sum(), 403), ('Female (Gender=2)', (col['Gender'] == 2).sum(), 487),
        ('Freshman (Grade=1)', (col['Grade'] == 1).sum(), 323), ('Sophomore (Grade=2)', (col['Grade'] == 2).sum(), 259),
        ('Junior (Grade=3)', (col['Grade'] == 3).sum(), 187),
        ('Senior/Graduate (Grade=4 or 5)', (col['Grade'] >= 4).sum(), 121),
        ('Han (Ethnicity=1)', (col['Ethnicity'] == 1).sum(), 508),
        ('Ethnic minority (Ethnicity=2-6)', (col['Ethnicity'] > 1).sum(), 382)]
for name, got, paper in rows:
    print(f'   {name:34s} file {got:4d}   Table 1 {paper:4d}   {"equal" if got == paper else "DIFFERENT"}')
print(f'   Grade=4 (Senior): {(col["Grade"] == 4).sum()}, Grade=5 (Postgraduate): {(col["Grade"] == 5).sum()}; '
      f'Province 1/2/3: {[int((col["Province"] == v).sum()) for v in (1, 2, 3)]} (Province is not in Table 1)')

obs("Cronbach's alpha (Table 3 and the Measures text) equals the file's")
for s, paper in [('DCP', 0.795), ('OSS', 0.749), ('SoCC', 0.790), ('EI', 0.709)]:
    a = alpha(ITEMS[s])
    print(f'   {s:5s} file {a:.4f}   paper {paper:.3f}   {"equal at 3 dp" if round(a, 3) == paper else "DIFFERENT"}')

obs('Table 4 means, SDs and Pearson correlations equal the file\'s scale means (items averaged)')
for s, m, sd in [('DCP', 3.21, 0.75), ('OSS', 3.39, 0.71), ('SoCC', 3.23, 0.71), ('EI', 3.50, 0.64)]:
    print(f'   {s:5s} M {S[s].mean():.4f} (paper {m:.2f})  SD {S[s].std(ddof=1):.4f} (paper {sd:.2f})   '
          f'{"equal" if round(S[s].mean(), 2) == m and round(S[s].std(ddof=1), 2) == sd else "DIFFERENT"}')
for a_, b_, paper in [('DCP', 'OSS', 0.508), ('DCP', 'SoCC', 0.670), ('DCP', 'EI', 0.422),
                      ('OSS', 'SoCC', 0.554), ('OSS', 'EI', 0.422), ('SoCC', 'EI', 0.430)]:
    r = np.corrcoef(S[a_], S[b_])[0, 1]
    print(f'   r({a_},{b_}) file {r:.4f}   paper {paper:.3f}   {"equal" if round(r, 3) == paper else "DIFFERENT"}')

obs('Table 2 loadings within 0.001, Harman\'s test and the VIF range equal the file\'s; KMO differs')
X = np.column_stack([col[c] for c in ITEMS['DCP']])
R = np.corrcoef(X.T)
w, v = np.linalg.eigh(R)
load = np.abs(v[:, -1]) * np.sqrt(w[-1])
paper = [0.640, 0.665, 0.649, 0.632, 0.648, 0.617, 0.669, 0.612]
for c, l, p in zip(ITEMS['DCP'], load, paper):
    print(f'   {c}: first principal component loading {l:.4f}   Table 2 {p:.3f}   difference {l - p:+.4f}')
Ri = np.linalg.inv(R)
part = -Ri / np.sqrt(np.outer(np.diag(Ri), np.diag(Ri)))
off = ~np.eye(len(R), dtype=bool)
kmo = (R[off] ** 2).sum() / ((R[off] ** 2).sum() + (part[off] ** 2).sum())
print(f'   KMO (8 DCP items) {kmo:.4f}   paper 0.871')
allitems = np.column_stack([col[c] for s in ITEMS.values() for c in s])
ev = np.linalg.eigvalsh(np.corrcoef(allitems.T))
print(f'   Harman: first unrotated component of the 30 scale items explains {100 * ev[-1] / len(ev):.2f}% (paper 25.46%)')
vifs = []
for s in S:
    others = [S[t] for t in S if t != s]
    vifs.append(1 / (1 - ols(S[s], others)[4]))
print(f'   Full-collinearity VIF of the four scale means: {min(vifs):.3f} to {max(vifs):.3f} (paper 1.337 to 2.087)')

obs('Table 5 regressions equal the file\'s, with Gender, Grade, Minority and Province entered as numbers')
cov = [col['Gender'], col['Grade'], minority, col['Province']]
t5 = [('OSS', ['DCP'], {'DCP': (0.483, 0.508, 17.47)}),
      ('SoCC', ['DCP', 'OSS'], {'OSS': (0.287, 0.287, 10.55), 'DCP': (0.495, 0.521, 19.12)}),
      ('EI', ['DCP', 'OSS', 'SoCC'], {'SoCC': (0.162, 0.178, 4.27), 'OSS': (0.207, 0.229, 6.39),
                                      'DCP': (0.160, 0.186, 4.63)})]
coef = {}
for y, xs, paper in t5:
    b, se, t, p, r2, df = ols(S[y], [S[x] for x in xs] + cov)
    for j, x in enumerate(xs):
        beta = b[1 + j] * S[x].std(ddof=1) / S[y].std(ddof=1)
        pb, pbeta, pt = paper[x]
        same = round(b[1 + j], 3) == pb and round(beta, 3) == pbeta and round(t[1 + j], 2) == pt
        coef[(y, x)] = b[1 + j]
        print(f'   {y} on {x}: B {b[1 + j]:.4f} (paper {pb:.3f})  beta {beta:.4f} (paper {pbeta:.3f})  '
              f't {t[1 + j]:.3f} (paper {pt:.2f})   {"equal" if same else "DIFFERENT"}')
print('   (with Gender, Grade and Province as dummy variables instead, the t-values differ in the 2nd decimal)')

obs('Table 6 indirect-effect point estimates follow from the Table 5 coefficients of the file')
for name, val, paper in [('DCP -> OSS -> EI', coef[('OSS', 'DCP')] * coef[('EI', 'OSS')], 0.1002),
                         ('DCP -> SoCC -> EI', coef[('SoCC', 'DCP')] * coef[('EI', 'SoCC')], 0.0799),
                         ('DCP -> OSS -> SoCC -> EI', coef[('OSS', 'DCP')] * coef[('SoCC', 'OSS')] * coef[('EI', 'SoCC')], 0.0224)]:
    print(f'   {name:26s} a*b from the file {val:.4f}   Table 6 {paper:.4f}   difference {val - paper:+.4f}')
print('   (the bootstrap SEs and CIs depend on the resampling and are not rechecked)')

obs('Table 7, Table 8 and Figure 5 (moderation by ethnic background) differ slightly from the file')
slopes = {}
for g, label, paper in [(0, 'Han (n = 508)', 0.454), (1, 'Minority (n = 382)', 0.517)]:
    m = minority == g
    b = ols(S['OSS'][m], [S['DCP'][m]])[0]
    slopes[g] = b
    print(f'   {label:20s} n {int(m.sum())}  slope of OSS on DCP {b[1]:.4f}   Table 7 {paper:.3f}')
print(f'   difference {slopes[1][1] - slopes[0][1]:.4f}   Table 7 0.063')
dc = S['DCP'] - S['DCP'].mean()
b, se, t, p, r2, df = ols(S['OSS'], [dc, minority, dc * minority])
for j, (name, pb, pse, pt, pp) in enumerate([('DCP_c', 0.454, 0.037, 12.166, None),
                                             ('Minority', 0.005, 0.042, 0.119, 0.905),
                                             ('DCP_c x Minority', 0.063, 0.055, 1.145, 0.258)], start=1):
    print(f'   Table 8 {name:17s} B {b[j]:.4f} (paper {pb:.3f})  SE {se[j]:.4f} (paper {pse:.3f})  '
          f't {t[j]:.3f} (paper {pt:.3f})  p {p[j]:.3f}' + (f' (paper {pp:.3f})' if pp else ' (paper <0.001)'))
m_, sd_ = S['DCP'].mean(), S['DCP'].std(ddof=1)
for g, label, paper in [(0, 'Han', (3.05, 3.73)), (1, 'Minority', (2.99, 3.77))]:
    lo, hi = (slopes[g][0] + slopes[g][1] * x for x in (m_ - sd_, m_ + sd_))
    print(f'   Figure 5 {label:8s} predicted OSS at DCP mean -1 SD / +1 SD: {lo:.3f} / {hi:.3f}   '
          f'labels {paper[0]:.2f} / {paper[1]:.2f}')

obs('The attention-check item DCP_9 ("please select Often") is not 4 in 17 retained rows')
bad = np.flatnonzero(col['DCP_9'] != 4)
print(f'   rows (sheet row numbers) {[int(i) + 2 for i in bad]}')
print(f'   values {[int(v) for v in col["DCP_9"][bad]]}')
print('   The paper says questionnaires with "incorrect answers to attention check questions" were excluded.')
straight = sum(len(set(r)) == 1 for r in allitems)
print(f'   Rows with one identical answer to all 30 scale items: {straight}')

obs('Figures 3 and 5 compared with the file (figure_comparison.csv, written by make_overlays.py)')
p = HERE / 'figure_comparison.csv'
if p.exists():
    rows = list(csv.DictReader(open(p, encoding='utf-8')))
    for r in rows:
        print('   ' + ', '.join(f'{k} {v}' for k, v in r.items() if v != ''))
    f3 = [r for r in rows if r['panel'] != 'Figure 5']
    for stat in ('median', 'q1', 'q3'):
        d = [float(r[f'{stat}_figure']) - float(r[f'{stat}_file']) for r in f3]
        print(f'   Figure 3 {stat}: figure minus file, 8 boxes: {min(d):+.2f} to {max(d):+.2f}; '
              f'Han {[round(x, 2) for x in d[0::2]]}, Minority {[round(x, 2) for x in d[1::2]]}')
else:
    print('   figure_comparison.csv not found: run make_overlays.py')
