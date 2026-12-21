# Reproducing data in "Digital campus governance and cultural identity of multi-ethnic students: a multiple mediation analysis of online social support and sense of community connection" with a random number generator

**Summary**

- Every cell of the paper's supplementary dataset (`Supplementary_Material_3_Cleaned_Dataset.csv`,
  890 respondents × 35 columns, **31,150 of 31,150 cells**) is reproduced by one short NumPy
  program seeded with `np.random.seed(999)`. Written out as CSV, its output is byte-identical to
  the published file (apart from the byte-order mark and line endings).
- The four demographic columns are `np.random.choice` draws with round probabilities. The 30
  Likert items are `round(centre + loading × latent score + normal noise + a small uniform
  shift)`, clipped to 1–5, with round constants. The attention-check item DCP_9 is the
  constant 4 with 17 randomly chosen rows set to 1, 2, 3 or 5.
- The paper presents the file as questionnaire data "collected from 890 students across
  multi-ethnic universities in Southwest China". We found no statement that any of it was
  simulated.
- The paper's Table 1 counts, Cronbach's α values, Table 4 means, SDs and correlations, and Table 5
  regressions are all recomputed exactly from this file. Its Figure 3 box plots are not: in all 8
  boxes the upper quartile is drawn 0.11 to 0.30 higher than the file's.

**Paper.** Xiamu Yongzhong. "Digital campus governance and cultural identity of multi-ethnic
students: a multiple mediation analysis of online social support and sense of community
connection." *Frontiers in Psychology* 2026; 17: 1918341.
[doi:10.3389/fpsyg.2026.1918341](https://doi.org/10.3389/fpsyg.2026.1918341) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13537989).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at
   [doi:10.3389/fpsyg.2026.1918341](https://doi.org/10.3389/fpsyg.2026.1918341) and download its
   Supplementary Material, `Data_Sheet_1.ZIP` (also in the
   [PMC Open Access bucket](https://pmc-oa-opendata.s3.amazonaws.com/PMC13537989.1/Data_Sheet_1.ZIP)).
   Inside is `Supplementary_Material_3_Cleaned_Dataset.csv`: a header row and 890 data rows
   (lines 2–891), columns `Grade`, `Gender`, `Ethnicity`, `Province`, `DCP_1`–`DCP_9`,
   `OSS_1`–`OSS_5`, `EI_1`–`EI_5`, `SoCC_1`–`SoCC_12`. `cleaned_dataset.csv` in this repository is
   that file unchanged except for the removed byte-order mark and Windows line endings, so you can
   check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Psychology-2026-PMC13537989-10.3389--fpsyg.2026.1918341-campus-survey-dataset.git
   cd Frontiers-in-Psychology-2026-PMC13537989-10.3389--fpsyg.2026.1918341-campus-survey-dataset
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed
   between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Demographics (Grade, Gender, Ethnicity, Province): 3,560 of 3,560 cells reproduced
   DCP_1-DCP_8: 7,120 of 7,120 cells reproduced
   DCP_9 (attention check): 890 of 890 cells reproduced
   OSS_1-OSS_5: 4,450 of 4,450 cells reproduced
   EI_1-EI_5: 4,450 of 4,450 cells reproduced
   SoCC_1-SoCC_12: 10,680 of 10,680 cells reproduced
   Generated file written as CSV is byte-identical to cleaned_dataset.csv

   31,150 of 31,150 cells reproduced (890 rows x 35 columns, NumPy seed 999).
   ```
   Success is the last line `31,150 of 31,150 cells reproduced` and exit status 0. It also writes
   `compare.csv`, with the published value, the generated value and their difference for every
   cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   np.random.seed(999)
   grade = np.random.choice([1, 2, 3, 4, 5], 890, p=[0.35, 0.30, 0.20, 0.10, 0.05])
   gender = np.random.choice([1, 2], 890, p=[0.45, 0.55])
   print("Grade, rows 1-5: ", grade[:5])
   print("Gender, rows 1-5:", gender[:5])
   ```
   It prints:
   ```
   Grade, rows 1-5:  [3 2 1 2 1]
   Gender, rows 1-5: [2 1 2 1 2]
   ```
   These are cells A2:A6 (`Grade` = 3, 2, 1, 2, 1) and B2:B6 (`Gender` = 2, 1, 2, 1, 2) of
   `Supplementary_Material_3_Cleaned_Dataset.csv`.

## Dataset

The supplementary file is the per-respondent dataset behind the paper's analysis. The paper says:

- Abstract and Methods: "Utilizing a cross-sectional questionnaire survey method, data were
  collected from 890 students across multi-ethnic universities in Southwest China."
- Sample sampling and data screening: "The questionnaires were distributed online." "A total of
  950 raw questionnaires were collected in this study. During the data cleaning process, the
  research team excluded questionnaires with obviously abnormal response times, consecutive
  identical responses, incorrect answers to attention check questions, and missing key variables.
  Finally, 890 valid questionnaires were retained, with a validity rate of approximately 93.7%."
- Data availability: "The original contributions presented in the study are included in the
  article/Supplementary material, further inquiries can be directed to the corresponding author."
- The codebook in the same ZIP (`Supplementary_Material_2`) describes "the underlying dataset of
  this study (N = 890)" and notes that "Question 9 in the original questionnaire is an 'attention
  check question,' which is only used for the preliminary screening of invalid samples". The
  questionnaire (`Supplementary_Material_1`) words item 9 as "For questionnaire quality assurance,
  please select 'Often' for this question" (Often = 4).

The only use of "simulation" in the article is the Figure 5 simple-slope plot ("simulation
trajectory at ±1 standard deviation of the variables"). It does not refer to the dataset.

## Finding

The whole file is reproduced by this program (it writes `generated_dataset.csv`, identical to
`cleaned_dataset.csv`):

```python
import numpy as np

n = 890                       # respondents (rows of the supplementary dataset)
np.random.seed(999)           # one seed for the whole file

# Demographics, columns 1-4: np.random.choice with fixed probabilities
grade = np.random.choice([1, 2, 3, 4, 5], n, p=[0.35, 0.30, 0.20, 0.10, 0.05])           # Grade
gender = np.random.choice([1, 2], n, p=[0.45, 0.55])                                     # Gender
ethnicity = np.random.choice([1, 2, 3, 4, 5, 6], n, p=[0.55, 0.15, 0.15, 0.05, 0.05, 0.05])  # Ethnicity
province = np.random.choice([1, 2, 3], n, p=[0.70, 0.15, 0.15])                           # Province

# Latent scores of the four scales
DCP = np.random.normal(0, 1, n)                                # digital campus participation
OSS = 0.5 * DCP + np.random.normal(0, 0.6, n)                  # online social support
EI = 0.3 * DCP + 0.4 * OSS + np.random.normal(0, 0.6, n)       # ethnic-cultural identity
SoCC = 0.6 * DCP + 0.4 * OSS + np.random.normal(0, 0.5, n)     # sense of community connection

columns = {'Grade': grade, 'Gender': gender, 'Ethnicity': ethnicity, 'Province': province}

# DCP_1 to DCP_8: centre 3.2, loading 0.8, noise SD 1.0, a shift of up to +-0.15 per item
for i in range(1, 9):
    x = 3.2 + 0.8 * DCP + np.random.normal(0, 1.0, n) + np.random.uniform(-0.15, 0.15)
    columns[f'DCP_{i}'] = np.clip(np.round(x), 1, 5).astype(int)

# DCP_9, the attention check ("please select Often" = 4): 17 rows get another answer.
# The answers are drawn first, then the rows (Python evaluates the right-hand side first).
DCP_9 = np.full(n, 4)
DCP_9[np.random.choice(n, 17)] = np.random.choice([1, 2, 3, 5], 17)
columns['DCP_9'] = DCP_9

# OSS_1 to OSS_5: centre 3.4, loading 0.8, noise SD 0.8
for i in range(1, 6):
    x = 3.4 + 0.8 * OSS + np.random.normal(0, 0.8, n) + np.random.uniform(-0.15, 0.15)
    columns[f'OSS_{i}'] = np.clip(np.round(x), 1, 5).astype(int)

# EI_1 to EI_5: centre 3.5, loading 0.7, noise SD 0.75
for i in range(1, 6):
    x = 3.5 + 0.7 * EI + np.random.normal(0, 0.75, n) + np.random.uniform(-0.15, 0.15)
    columns[f'EI_{i}'] = np.clip(np.round(x), 1, 5).astype(int)

# SoCC_1 to SoCC_12: centre 3.3, loading 0.8, noise SD 1.3
for i in range(1, 13):
    x = 3.3 + 0.8 * SoCC + np.random.normal(0, 1.3, n) + np.random.uniform(-0.15, 0.15)
    columns[f'SoCC_{i}'] = np.clip(np.round(x), 1, 5).astype(int)

# Write the file: 890 rows x 35 columns, in the published column order
table = np.column_stack(list(columns.values()))
np.savetxt('generated_dataset.csv', table, fmt='%d', delimiter=',',
           header=','.join(columns), comments='')
```

- **Demographics, 3,560 of 3,560 cells.** `Grade` (1–5), `Gender` (1–2), `Ethnicity` (1–6) and
  `Province` (1–3) are `np.random.choice` draws with probabilities 0.35/0.30/0.20/0.10/0.05,
  0.45/0.55, 0.55/0.15/0.15/0.05/0.05/0.05 and 0.70/0.15/0.15. They use the stream's first
  3,560 uniform draws, one column after another in file order.
- **Likert items, 26,700 of 26,700 cells.** Four normal vectors make the latent scores. OSS, EI
  and SoCC are built from DCP (and OSS) with coefficients 0.5/0.6, 0.3/0.4/0.6 and 0.6/0.4/0.5.
  Each item adds its own normal noise and one uniform shift in [−0.15, 0.15]. The result is
  rounded half-to-even and clipped to 1–5. Every item is drawn in file order: DCP_1–DCP_8, then
  DCP_9, OSS_1–OSS_5, EI_1–EI_5 and SoCC_1–SoCC_12.
- **Attention check DCP_9, 890 of 890 cells.** 873 rows are 4. The other 17 (sheet rows 115,
  162, 177, 214, 390, 437, 442, 458, 465, 493, 546, 590, 613, 617, 694, 753, 844) are set to a
  random choice of 1, 2, 3 or 5 in random rows drawn with replacement. Here the 17 rows are
  distinct.
- **No derived columns.** The file contains no sums or scale scores. The paper's scale scores are
  item means (codebook: "DCP = Mean(DCP_1 to DCP_8)").
- The paper does not say that any of these values were simulated.

Run and check it as described in [How to reproduce](#how-to-reproduce).

## Published vs generated values

First rows, row 115 (one of the 17 rows where DCP_9 is not 4) and last rows, for 10 of the 35
columns. For the Likert items the generated column shows the printed value and, in small type, the
unrounded value. `compare.csv` holds all 31,150 cells.

<table>
<tr><th rowspan="2">Sheet row</th><th colspan="2">Grade</th><th colspan="2">Gender</th><th colspan="2">Ethnicity</th><th colspan="2">Province</th><th colspan="2">DCP_1</th><th colspan="2">DCP_9</th><th colspan="2">OSS_1</th><th colspan="2">EI_1</th><th colspan="2">SoCC_1</th><th colspan="2">SoCC_12</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>2</td><td>3</td><td>3</td><td>2</td><td>2</td><td>1</td><td>1</td><td>1</td><td>1</td><td>4</td><td>4 <sub>(4.11)</sub></td><td>4</td><td>4</td><td>4</td><td>4 <sub>(4.13)</sub></td><td>3</td><td>3 <sub>(3.28)</sub></td><td>2</td><td>2 <sub>(2.48)</sub></td><td>2</td><td>2 <sub>(1.65)</sub></td></tr>
<tr><td>3</td><td>2</td><td>2</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>2</td><td>2 <sub>(2.41)</sub></td><td>4</td><td>4</td><td>3</td><td>3 <sub>(2.95)</sub></td><td>5</td><td>5 <sub>(4.51)</sub></td><td>2</td><td>2 <sub>(2.22)</sub></td><td>5</td><td>5 <sub>(4.67)</sub></td></tr>
<tr><td>4</td><td>1</td><td>1</td><td>2</td><td>2</td><td>1</td><td>1</td><td>1</td><td>1</td><td>2</td><td>2 <sub>(2.42)</sub></td><td>4</td><td>4</td><td>2</td><td>2 <sub>(1.78)</sub></td><td>3</td><td>3 <sub>(2.55)</sub></td><td>1</td><td>1 <sub>(-0.20)</sub></td><td>3</td><td>3 <sub>(3.09)</sub></td></tr>
<tr><td>115</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td><td>3</td><td>3 <sub>(3.34)</sub></td><td>5</td><td>5</td><td>3</td><td>3 <sub>(2.72)</sub></td><td>5</td><td>5 <sub>(4.60)</sub></td><td>3</td><td>3 <sub>(3.11)</sub></td><td>3</td><td>3 <sub>(3.16)</sub></td></tr>
<tr><td>889</td><td>2</td><td>2</td><td>1</td><td>1</td><td>1</td><td>1</td><td>2</td><td>2</td><td>2</td><td>2 <sub>(1.80)</sub></td><td>4</td><td>4</td><td>4</td><td>4 <sub>(3.83)</sub></td><td>1</td><td>1 <sub>(1.18)</sub></td><td>3</td><td>3 <sub>(3.24)</sub></td><td>3</td><td>3 <sub>(2.97)</sub></td></tr>
<tr><td>890</td><td>2</td><td>2</td><td>2</td><td>2</td><td>1</td><td>1</td><td>3</td><td>3</td><td>2</td><td>2 <sub>(2.26)</sub></td><td>4</td><td>4</td><td>3</td><td>3 <sub>(3.11)</sub></td><td>2</td><td>2 <sub>(1.62)</sub></td><td>2</td><td>2 <sub>(1.55)</sub></td><td>1</td><td>1 <sub>(1.34)</sub></td></tr>
<tr><td>891</td><td>2</td><td>2</td><td>1</td><td>1</td><td>4</td><td>4</td><td>1</td><td>1</td><td>2</td><td>2 <sub>(2.41)</sub></td><td>4</td><td>4</td><td>2</td><td>2 <sub>(2.17)</sub></td><td>2</td><td>2 <sub>(2.43)</sub></td><td>2</td><td>2 <sub>(2.06)</sub></td><td>2</td><td>2 <sub>(2.22)</sub></td></tr>
</table>

## Figures 3 and 5 compared with the supplementary dataset

Figure 3 shows violin-box plots of the four scale scores by ethnic background. Figure 5 shows the
simple slopes of OSS on DCP for Han and minority students. Both are raster images, so we read
Figure 3's box edges and white median dots off the publisher's image, with the axis calibrated on
its own gridlines (reading accuracy ±0.02). For Figure 5 we compared the printed labels.

| panel | compared | agree with the file |
|---|---|---|
| Fig. 3, 4 scales × 2 groups | median (white dot) | 3 of 8 (±0.02) |
| Fig. 3, 4 scales × 2 groups | box (Q1 and Q3) | 0 of 8 (±0.02) |
| Fig. 5, 2 groups × 2 points | value labels (2 dp) | 1 of 4 |

- **Figure 3 does not show the file's quartiles.** In all 8 boxes the published upper edge lies
  0.11 to 0.30 above the file's Q3. In the Han boxes the lower edge also lies 0.06 to 0.21 below
  Q1. The Han medians agree within 0.04, but the four minority medians are drawn 0.06 to 0.17
  higher than the file's (DCP 3.39 against 3.25, EI 3.77 against 3.60). The violins end inside the
  file's range: Minority DCP runs from 1.61 in the figure, while the file's minimum is 1.00.
- **Figure 5 is close to the file but not equal.** The file gives Han 3.044 and 3.726 and
  minority 3.003 and 3.776 at the DCP mean ∓1 SD. The labels are 3.05/3.73 and 2.99/3.77. The
  labelled slopes 0.454 and 0.517 are those of Table 7. The file gives 0.455 and 0.516.

## Figure overlays

Red marks are statistics recomputed from the supplementary dataset (every cell of which
`replay.py` reproduces): Figure 3, a box from Q1 to Q3, a ring at the median and bars at the
minimum and maximum; Figure 5, rings at the file's regression values.

![Fig. 3: published, and with the supplementary dataset's values drawn on top](overlays/figure_3_overlay.png)

Fig. 3 of Yongzhong 2026 (CC BY 4.0), with the supplementary dataset's values drawn on top.

![Fig. 5: published, and with the supplementary dataset's values drawn on top](overlays/figure_5_overlay.png)

Fig. 5 of Yongzhong 2026 (CC BY 4.0), with the supplementary dataset's values drawn on top.

## Supporting observations (`python checks.py`)

1. **Table 1 equals the file's counts.** Gender 403/487, Grade 323/259/187/121 and Han 508 /
   minority 382 all equal the file. Table 1's "Senior/Graduate" row (121) is Grade codes 4 and 5
   together (73 + 48).
2. **Cronbach's α equals the file's:** DCP 0.795, OSS 0.749, SoCC 0.790, EI 0.709 (Table 3 and
   the Measures text).
3. **Table 4 equals the file's.** All four means and SDs (e.g. DCP 3.21 ± 0.75) and all six
   Pearson correlations (e.g. DCP–SoCC 0.670) agree.
4. **Factor analysis.** The first-principal-component loadings of DCP_1–DCP_8 are within 0.001
   of Table 2 (e.g. DCP_1 0.640, DCP_7 0.669). Harman's test gives 25.46% and the full-collinearity
   VIFs 1.337 to 2.087, both as printed. KMO is 0.889 from the file and 0.871 in the paper.
5. **Table 5 equals the file's** when Gender, Grade, Minority and Province are entered as
   numeric covariates. All six B, β and t values agree, e.g. OSS on DCP B 0.483, β 0.508,
   t 17.47.
6. **Table 6's indirect-effect estimates** follow from these coefficients within 0.0002 (a × b
   from the file: 0.1000, 0.0800, 0.0224; printed 0.1002, 0.0799, 0.0224).
7. **Tables 7 and 8 differ slightly from the file.** The group slopes are 0.455 and 0.516
   (printed 0.454 and 0.517). The moderated regression gives an interaction B of 0.061,
   t 1.097, p 0.273 (printed 0.063, 1.145, 0.258).
8. **The attention check.** DCP_9 is not 4 in 17 rows of the retained sample, although the
   paper says questionnaires with "incorrect answers to attention check questions" were
   excluded. No row gives one identical answer to all 30 scale items.
9. **Figures 3 and 5**: the numbers in the section above, printed from `figure_comparison.csv`.

## Earlier versions

Europe PMC lists no preprint or other version of this study by its author.

## Not explained

- Nothing in the file is left unreproduced.
- Figure 3's boxes, minority medians and violin ends, and the small differences in Tables 7 and 8,
  KMO and Figure 5, do not follow from the file. They may come from another version of the data or
  from other analysis settings; we cannot tell which.

## Open checks

- The constants in the program are one round set that reproduces every cell. We did not search
  for other sets that also do.
- Table 3's CR and AVE, the CFA fit indices (Table 2 footnote) and the bootstrap SEs and
  confidence intervals (Table 6) were not recomputed.
- Figure 4 (path coefficients) was not compared with the file.

## Technical notes

- `np.random.choice(a, n, p=...)` takes one double per value (`random_sample`), so the four
  demographic columns use doubles 0–3,559 of the seed-999 stream. The screen found two pieces of
  this: `Grade` at stream positions 0–889, and `Ethnicity` rows 391–650 at positions 2,170–2,429
  (Ethnicity starts at 1,780). Its linear map `a + b·u` approximates `choice`'s step function,
  which is why the kit below reproduces 805 of 910 claimed values rather than all.
- The normals come from the legacy polar (Box–Muller) generator. Each item's `normal(0, s, n)` is
  followed by one `uniform` scalar, which is one double.
- `DCP_9`'s two `choice` calls take 17 32-bit words each: `choice([1, 2, 3, 5], 17)` uses a 2-bit
  mask, and `choice(890, 17)` a 10-bit mask with no rejected words here. These 34 words equal 17
  doubles, so OSS_1's noise starts 17 doubles after DCP_8's shift.

## Status

- Found with `rngdetect` version 0.6.1 (Europe PMC table screen, supplementary CSV, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why
  the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'Grade' | `np.random.seed(999)`, then `0.15065030908747007 + 3.7997101000137192 * np.random.random_sample(890)` | `rng(999)`, then `0.15065030908747007 + 3.7997101000137192 * rand(890, 1)` | 0–889 | 703 of 783 |
| F1B2 | , column 'Ethnicity' | `np.random.seed(999)`, then `-3.2005790950433743 + 8.255469418576688 * np.random.random_sample(2430)` | `rng(999)`, then `-3.2005790950433743 + 8.255469418576688 * rand(2430, 1)` | 2170–2429 | 102 of 127 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `cleaned_dataset.csv` | the supplementary dataset, 890 rows × 35 columns, as published (byte-order mark and CR removed) |
| `replay.py` | regenerates every cell from `np.random.seed(999)`, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | row, sheet row, then published / generated / diff for each of the 35 columns |
| `checks.py` | recomputes the paper's Tables 1–8 statistics, the attention check and the figure comparison from the file |
| `make_overlays.py` | reads Figures 3 and 5 from the publisher's images in `sources/` and writes `overlays/` and `figure_comparison.csv` |
| `figure_comparison.csv` | Figure 3 box statistics and Figure 5 labels, figure against file |
| `overlays/` | `figure_3_overlay.png`, `figure_5_overlay.png` |
| `requirements.txt` | numpy, scipy, pillow, matplotlib |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs the figure images in sources/
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "The author(s) declared that financial support was not received for this work and/or its publication."
