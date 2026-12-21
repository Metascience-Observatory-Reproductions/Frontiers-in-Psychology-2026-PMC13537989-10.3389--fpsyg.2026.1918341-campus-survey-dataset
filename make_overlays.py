"""Draw the supplementary dataset's values on the published Figures 3 and 5 (raster images).

Reads  sources/fpsyg-17-1918341-g003.webp and -g005.webp (the publisher's full-size figure
       images from the PMC Open Access bucket), cleaned_dataset.csv and compare.csv
Writes overlays/figure_3_overlay.png, overlays/figure_5_overlay.png and figure_comparison.csv

Axis calibration uses only the figures' own labelled ticks (pixel rows measured once and written
below as constants). The file's values are never fitted or shifted onto the plotted marks.
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
from PIL import Image             # noqa: E402

HERE = Path(__file__).resolve().parent
SRC = HERE / 'sources'
OUT = HERE / 'overlays'
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- the file's values
with open(HERE / 'cleaned_dataset.csv', encoding='utf-8-sig') as f:
    rd = csv.reader(f)
    header = next(rd)
    data = np.array([list(map(int, r)) for r in rd], dtype=float)
col = {c: data[:, j] for j, c in enumerate(header)}
# compare.csv: every cell of the file is reproduced by replay.py, so every scale mean drawn
# below is built only from reproduced cells (red). Check that here rather than assume it.
with open(HERE / 'compare.csv', encoding='utf-8') as f:
    cmp_rows = list(csv.DictReader(f))
n_cells = n_repro = 0
for r in cmp_rows:
    for c in header:
        p, g = r[f'{c}_published'], r[f'{c}_generated']
        if '.' in g:                                   # Likert item: raw value, rounded and clipped
            g = str(int(min(5, max(1, np.round(float(g))))))
        n_cells += 1
        n_repro += p == g
assert n_repro == n_cells, f'compare.csv: only {n_repro} of {n_cells} cells reproduced'

ITEMS = {'DCP': [f'DCP_{i}' for i in range(1, 9)], 'OSS': [f'OSS_{i}' for i in range(1, 6)],
         'SoCC': [f'SoCC_{i}' for i in range(1, 13)], 'EI': [f'EI_{i}' for i in range(1, 6)]}
S = {s: np.column_stack([col[c] for c in cs]).mean(1) for s, cs in ITEMS.items()}
minority = col['Ethnicity'] > 1
GROUPS = [('Han', ~minority), ('Minority', minority)]

# ---------------------------------------------------------------- Figure 3 calibration
# Figure 3 image is 1535 x 1355 px. Gridlines (pixel rows, measured from the image):
#   top panels:    "4.0" at y = 275.0, "2.0" at y = 493.5
#   bottom panels: "4.0" at y = 952.2, "2.0" at y = 1169.5
# Group centres (x, px): Han 218 / Minority 508 (left panels), Han 1089 / Minority 1379 (right).
PANELS = {'DCP': (275.0, 493.5, 218, 508), 'OSS': (275.0, 493.5, 1089, 1379),
          'SoCC': (952.2, 1169.5, 218, 508), 'EI': (952.2, 1169.5, 1089, 1379)}
CAL_TOL = 0.02   # reading accuracy, axis units (1 px = 0.009 units)


def y_px(v, y4, y2):
    return y4 + (4.0 - v) * (y2 - y4) / 2.0


def y_val(p, y4, y2):
    return 4.0 - (p - y4) * 2.0 / (y2 - y4)


img3 = np.asarray(Image.open(SRC / 'fpsyg-17-1918341-g003.webp').convert('RGB')).astype(int)
L3 = img3.mean(2)


def read_box(xc, y4, y2):
    """Published box (dark bar) edges, white median dot and violin tips at one group centre."""
    y5, y1 = int(y_px(5.0, y4, y2)) - 15, int(y_px(1.0, y4, y2)) - 3
    side = L3[y5:y1, xc + 9]                       # beside the dotted centre line, inside the bar
    dark = np.flatnonzero(side < 90)
    top, bot = y5 + dark.min(), y5 + dark.max()
    centre = L3[top:bot, xc]
    white = np.flatnonzero(centre > 235)
    med = top + (white.min() + white.max()) / 2
    rgb = img3[y5:y1, xc]
    tinted = np.flatnonzero(np.abs(rgb[:, 0] - rgb[:, 2]) > 60)   # violin outline colour
    return dict(q3=y_val(top - 0.5, y4, y2), q1=y_val(bot + 0.5, y4, y2), median=y_val(med, y4, y2),
                vmax=y_val(y5 + tinted.min(), y4, y2), vmin=y_val(y5 + tinted.max(), y4, y2))


rows = []
for s, (y4, y2, xh, xm) in PANELS.items():
    for (g, m), xc in zip(GROUPS, (xh, xm)):
        pub = read_box(xc, y4, y2)
        v = S[s][m]
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        rows.append({'panel': s, 'group': g, 'n': int(m.sum()),
                     'median_file': f'{med:.3f}', 'median_figure': f'{pub["median"]:.2f}',
                     'q1_file': f'{q1:.3f}', 'q1_figure': f'{pub["q1"]:.2f}',
                     'q3_file': f'{q3:.3f}', 'q3_figure': f'{pub["q3"]:.2f}',
                     'min_file': f'{v.min():.3f}', 'violin_bottom_figure': f'{pub["vmin"]:.2f}',
                     'max_file': f'{v.max():.3f}', 'violin_top_figure': f'{pub["vmax"]:.2f}',
                     'mean_file': f'{v.mean():.3f}',
                     'median_agrees': abs(med - pub['median']) <= CAL_TOL,
                     'box_agrees': abs(q1 - pub['q1']) <= CAL_TOL and abs(q3 - pub['q3']) <= CAL_TOL})

# ---------------------------------------------------------------- Figure 5 calibration
# Figure 5 image is 850 x 633 px. Labelled y ticks (pixel rows): "5.0" at y = 81.0, "2.0" at
# y = 521.5. Point columns: "Low DCP (-1 SD)" x = 240, "High DCP (+1 SD)" x = 730.
F5_Y5, F5_Y2, F5_XLO, F5_XHI = 81.0, 521.5, 240, 730


def f5_px(v):
    return F5_Y5 + (5.0 - v) * (F5_Y2 - F5_Y5) / 3.0


m_, sd_ = S['DCP'].mean(), S['DCP'].std(ddof=1)
f5 = {}
for g, m in GROUPS:
    b1, b0 = np.polyfit(S['DCP'][m], S['OSS'][m], 1)
    f5[g] = (b0 + b1 * (m_ - sd_), b0 + b1 * (m_ + sd_), b1)
LABELS = {'Han': (3.05, 3.73, 0.454), 'Minority': (2.99, 3.77, 0.517)}
for g in ('Han', 'Minority'):
    lo, hi, b1 = f5[g]
    plo, phi, pb = LABELS[g]
    rows.append({'panel': 'Figure 5', 'group': g, 'n': int(dict(GROUPS)[g].sum()),
                 'low_file': f'{lo:.3f}', 'low_label': plo, 'high_file': f'{hi:.3f}', 'high_label': phi,
                 'slope_file': f'{b1:.4f}', 'slope_label': pb,
                 'points_agree': round(lo, 2) == plo and round(hi, 2) == phi})

keys = []
for r in rows:
    keys += [k for k in r if k not in keys]
with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, keys)
    w.writeheader()
    w.writerows(rows)

# ---------------------------------------------------------------- Figure 3 overlay
f3 = [r for r in rows if r['panel'] != 'Figure 5']
n_med = sum(r['median_agrees'] for r in f3)
n_box = sum(r['box_agrees'] for r in f3)
h, w_ = img3.shape[:2]
fig, ax = plt.subplots(1, 2, figsize=(2 * w_ / 100, h / 100 + 1.6), dpi=100)
for a in ax:
    a.imshow(img3.astype(np.uint8))
    a.set_axis_off()
ax[0].set_title('Figure 3 as published', fontsize=20)
ax[1].set_title(f'Fig. 3: {n_med} of 8 medians and {n_box} of 8 boxes equal the file\'s (±{CAL_TOL})',
                fontsize=20)
for s, (y4, y2, xh, xm) in PANELS.items():
    for (g, m), xc in zip(GROUPS, (xh, xm)):
        v = S[s][m]
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        ax[1].plot([xc - 30, xc + 30, xc + 30, xc - 30, xc - 30],
                   [y_px(q1, y4, y2), y_px(q1, y4, y2), y_px(q3, y4, y2), y_px(q3, y4, y2), y_px(q1, y4, y2)],
                   color='red', lw=2)
        ax[1].plot(xc, y_px(med, y4, y2), 'o', mfc='none', mec='red', ms=16, mew=3)
        for e in (v.min(), v.max()):
            ax[1].plot([xc - 45, xc + 45], [y_px(e, y4, y2)] * 2, color='red', lw=2.5)
        ax[1].text(xc + 50, y_px(med, y4, y2), f'median {med:.2f}\nIQR {q1:.2f}-{q3:.2f}',
                   fontsize=13, color='red', va='center')
ax[1].plot([], [], 's', mfc='none', mec='red', ms=12, mew=2.5, label='quartiles Q1-Q3 of the file')
ax[1].plot([], [], 'o', mfc='none', mec='red', ms=12, mew=2.5, label='median of the file')
ax[1].plot([], [], '-', color='red', lw=2.5, label='minimum and maximum of the file')
fig.legend(*ax[1].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.035), ncol=3,
           fontsize=15, frameon=True)
fig.text(0.5, 0.008, 'Red: scale means computed from the supplementary dataset, all of whose cells replay.py '
         'reproduces (NumPy seed 999).', ha='center', fontsize=14)
plt.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / 'figure_3_overlay.png', dpi=60)
plt.close(fig)

# ---------------------------------------------------------------- Figure 5 overlay
img5 = np.asarray(Image.open(SRC / 'fpsyg-17-1918341-g005.webp').convert('RGB'))
h, w_ = img5.shape[:2]
n_pts = sum(round(f5[g][0], 2) == LABELS[g][0] for g in f5) + sum(round(f5[g][1], 2) == LABELS[g][1] for g in f5)
fig, ax = plt.subplots(1, 2, figsize=(2 * w_ / 100 * 1.4, h / 100 * 1.4 + 0.8), dpi=100)
for a in ax:
    a.imshow(img5)
    a.set_axis_off()
ax[0].set_title('Figure 5 as published', fontsize=13)
ax[1].set_title(f'Fig. 5: {n_pts} of 4 labelled points equal the file\'s regression lines (2 dp)', fontsize=13)
for g, colour, dx in (('Han', 'navy', -14), ('Minority', 'darkred', 14)):
    lo, hi, b1 = f5[g]
    ax[1].plot([F5_XLO, F5_XHI], [f5_px(lo), f5_px(hi)], color=colour, lw=1.2, ls=':')
    for x, v in ((F5_XLO, lo), (F5_XHI, hi)):
        ax[1].plot(x, f5_px(v), 'o', mfc='none', mec=colour, ms=11, mew=1.8)
    ax[1].plot([], [], 'o', mfc='none', mec=colour, ms=9, mew=1.8,
               label=f'{g}, from the file: {lo:.3f} and {hi:.3f} (slope {b1:.3f})')
ax[1].legend(loc='center', bbox_to_anchor=(0.6, 0.3), fontsize=9, frameon=True,
             title='OSS on DCP at the DCP mean -1 SD and +1 SD', title_fontsize=9)
plt.tight_layout()
fig.savefig(OUT / 'figure_5_overlay.png', dpi=100)
plt.close(fig)
print(f'Figure 3: {n_med} of 8 medians, {n_box} of 8 boxes equal the file (±{CAL_TOL}); '
      f'Figure 5: {n_pts} of 4 labelled points equal the file at 2 dp')
