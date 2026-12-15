# Reproducing data in "An emerging Platynota sp. (Lepidoptera: Tortricidae) infesting blueberry (Vaccinium corymbosum) in the central coast of Peru" with a random number generator

**Summary**

- All 100 "Total parts" cells of Supplementary Table 1, Sheet 2 (fruits per plant in five
  harvest batches, 20 plants each) equal R's `round(rnorm(20, mean = 159, sd = 51.25))`.
- Each batch has its own seed: `set.seed(1111)` for batch I, `2222` for II, `3333` for III,
  `4444` for IV and `5555` for V.
- The paper presents the sheet as field evaluations of "20 plants in three experimental fields"
  and does not say that any value was simulated.
- In every row of the same sheet, "Affected parts" (damaged fruits) equals "Total parts" times a
  two-decimal fraction (0.05 to 0.17). 95 of the 100 damaged-fruit counts are not whole numbers
  (for example 28.799999999999997 damaged fruits out of 192).
- Figure 1E and the Results text ("9.9 ± 2.5%", "13.1 ± 2.7%") match the batch means and SDs of
  this sheet.

**Paper.** Velasquez R., Leiva A. M., Gil-Ordóñez A., Perez-Fuentes L. S., Domínguez V.,
Cuellar W. J. "An emerging Platynota sp. (Lepidoptera: Tortricidae) infesting blueberry
(Vaccinium corymbosum) in the central coast of Peru." *Frontiers in Insect Science* 2025; 5:
1593907. [doi:10.3389/finsc.2025.1593907](https://doi.org/10.3389/finsc.2025.1593907) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12202582).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the article's supplementary file `DataSheet1.zip`
   from the article page (https://doi.org/10.3389/finsc.2025.1593907, "Supplementary Material"),
   or from the PMC Open Access copy at
   https://pmc-oa-opendata.s3.amazonaws.com/PMC12202582.1/DataSheet1.zip. Open
   `SM Table 1.xlsx`, sheet `Sheet2` ("Absolute and relative damage in blueberry fruits caused by
   Platynota sp. Per1 in different harvest batch"). The values are column C, "Total parts",
   cells C3:C102 (batch I = C3:C22, II = C23:C42, III = C43:C62, IV = C63:C82, V = C83:C102).
   `PMC12202582-harvest-batches.csv` in this repository is a transcription of the whole sheet
   (columns A-D, rows 3-102), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Insect-Science-2025-PMC12202582-10.3389--finsc.2025.1593907-blueberry-fruit-counts.git
   cd Frontiers-in-Insect-Science-2025-PMC12202582-10.3389--finsc.2025.1593907-blueberry-fruit-counts
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   `replay.py` rebuilds R's default generator (Mersenne Twister with R's `set.seed`
   scrambling, normal draws by inversion) in plain NumPy. `replay.R` needs only R
   (any version from 3.6.0, the default generator settings).
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Batch   I (set.seed(1111); round(rnorm(20, 159, 51.25))): 20 of 20 cells reproduced
   Batch  II (set.seed(2222); round(rnorm(20, 159, 51.25))): 20 of 20 cells reproduced
   Batch III (set.seed(3333); round(rnorm(20, 159, 51.25))): 20 of 20 cells reproduced
   Batch  IV (set.seed(4444); round(rnorm(20, 159, 51.25))): 20 of 20 cells reproduced
   Batch   V (set.seed(5555); round(rnorm(20, 159, 51.25))): 20 of 20 cells reproduced

   100 of 100 'Total parts' cells of SM Table 1, Sheet 2 reproduced exactly.
   ```
   Success is the last line `100 of 100 ...` and exit status 0. It writes `compare.csv`, with the
   published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain R session:
   ```r
   set.seed(1111)
   x <- round(rnorm(20, mean = 159, sd = 51.25))
   print(x[1:5])
   set.seed(5555)
   print(round(rnorm(20, mean = 159, sd = 51.25))[1:5])
   ```
   Output:
   ```
   [1] 155 227 192 219 165
   [1] 120 136  87 179 197
   ```
   These are Sheet2 cells C3:C7 (batch I: 155, 227, 192, 219, 165) and C83:C87 (batch V: 120,
   136, 87, 179, 197).
6. **The other language.** `Rscript replay.R` prints one line per batch and ends with
   `100 of 100 'Total parts' cells of SM Table 1, Sheet 2 reproduced in R.`

## Dataset

Supplementary Table 1 is a workbook with two sheets:

- **Sheet 1**, "Absolute and relative damage caused by Platynota sp. Per1 in different plant
  process": 180 rows (3 development stages × 3 fields × 20 plants) of "Affected parts", "Total
  parts" and "Damage (%)".
- **Sheet 2**, "Absolute and relative damage in blueberry fruits caused by Platynota sp. Per1 in
  different harvest batch": 100 rows (harvest batches I-V × 20) of "Affected parts", "Total parts"
  and "Damage (%)", the last as the Excel formula `=(B/C)*100`.

What the paper says about these data (Materials and methods, 2.2 Damage assessment): "To assess
pest damage, periodic evaluations were carried out on 20 plants in three experimental fields at
three phenological stages of the blueberry crop." "Similar evaluations were conducted at the
flowering stage (affected and healthy flowers) and fruiting stage (damaged fruits during
development and at five harvests). Percentage damage was calculated for each stage, and mean
values across replicates were reported. Standard deviations (sd) were calculated using R software
(v4.3.0)."

Results (3.1 Pest damage on blueberry crops): "damage levels varied throughout the harvest
season, ranging from a minimum of 9.9 ± 2.5% in the early harvests to a peak of 13.1 ± 2.7% in
the final harvests ( Figure 1E , Supplementary Table 1, Sheet 2 )." Figure 1E is captioned
"Percentage of blueberry fruist damage caused by Platynota sp. Per1 in 5 harvest batches (purple
gradient)."

The data availability statement lists only the sequence accessions ("Mitogenome:
https://www.ncbi.nlm.nih.gov/nuccore/PV282395.1 COI: https://www.ncbi.nlm.nih.gov/nuccore/PQ654007").
No sentence of the article mentions simulation, random numbers or a seed.

## Finding

```r
# Supplementary Table 1, Sheet 2, column "Total parts": 20 plants in each of 5 harvest batches.
mean_fruits <- 159
sd_fruits <- 51.25

# Batch I, cells C3:C22
set.seed(1111)
batch_I <- round(rnorm(20, mean = mean_fruits, sd = sd_fruits))

# Batch II, cells C23:C42
set.seed(2222)
batch_II <- round(rnorm(20, mean = mean_fruits, sd = sd_fruits))

# Batch III, cells C43:C62
set.seed(3333)
batch_III <- round(rnorm(20, mean = mean_fruits, sd = sd_fruits))

# Batch IV, cells C63:C82
set.seed(4444)
batch_IV <- round(rnorm(20, mean = mean_fruits, sd = sd_fruits))

# Batch V, cells C83:C102
set.seed(5555)
batch_V <- round(rnorm(20, mean = mean_fruits, sd = sd_fruits))

print(batch_I)
print(batch_II)
print(batch_III)
print(batch_IV)
print(batch_V)
```

- **Distribution.** Each batch is 20 normal draws with mean 159 and SD 51.25, rounded to whole
  fruits. They range from 9 to 271 fruits per plant; the 9 is a draw 2.93 SDs below the mean.
- **Constants.** 15 pairs of two-decimal constants reproduce all 100 cells (mean 159.00-159.03,
  SD 51.24-51.28); (159, 51.25) is the roundest. `rnorm(20, 159, 51.3)` gives 98 of 100 and
  `rnorm(20, 160, 50)` 29 of 100 (`checks.py`, observation 3).
  The screen fitted each of batches I, II and IV on its own, so *Generator details* below lists
  slightly different per-batch constants (159.1, 51.3; 159, 51.2; 159.04, 51.28); each of those
  reproduces its own batch, and (159, 51.25) reproduces all five.
- **Stream positions.** Each batch uses draws 0-19 of its own seed. The seeds are 1111 × the batch
  number.
- **Derived columns.** "Affected parts" is "Total parts" times a two-decimal fraction, and
  "Damage (%)" is that fraction × 100 (`checks.py`, observation 1). The fractions are not
  reproduced by any generator tried (see *Not explained*).
- The paper does not say that these values were simulated.

How to run it and check it: see *How to reproduce*.

## Published vs generated values

First two and last plant of each batch, from `compare.csv` (all 100 rows are there):

| Batch | Plant | Cell | Affected parts (published) | Total parts: published | Total parts: generated, rounded | generated, unrounded |
|---|---|---|---|---|---|---|
| I | 1 | C3 | 17.05 | 155 | 155 | 154.563 |
| I | 2 | C4 | 27.24 | 227 | 227 | 226.779 |
| I | 20 | C22 | 10.22 | 146 | 146 | 145.795 |
| II | 1 | C23 | 18.46 | 142 | 142 | 141.674 |
| II | 2 | C24 | 16.56 | 207 | 207 | 207.132 |
| II | 20 | C42 | 30.290000000000003 | 233 | 233 | 232.945 |
| III | 1 | C43 | 19.1 | 191 | 191 | 191.228 |
| III | 2 | C44 | 20.64 | 129 | 129 | 129.270 |
| III | 20 | C62 | 21.32 | 164 | 164 | 164.350 |
| IV | 1 | C63 | 40.5 | 270 | 270 | 270.178 |
| IV | 2 | C64 | 5.6000000000000005 | 56 | 56 | 56.308 |
| IV | 20 | C82 | 12.65 | 115 | 115 | 114.635 |
| V | 1 | C83 | 14.399999999999999 | 120 | 120 | 119.580 |
| V | 2 | C84 | 17.68 | 136 | 136 | 136.055 |
| V | 20 | C102 | 39.15 | 261 | 261 | 260.711 |

## Figure 1E compared with Supplementary Table 1, Sheet 2

Figure 1E is a raster image in the article PDF. `make_overlays.py` calibrates its y axis from the
ticks labelled 0 and 15, reads each bar top and upper error bar off the image (one pixel = 0.024 %
damage), and compares them with the mean and mean + SD of "Damage (%)" per batch recomputed from
the sheet (`figure_comparison.csv`):

| Panel | Bars | Rows per bar in the file | Bars equal to the file mean | Upper error bars equal to mean + SD | Tolerance |
|---|---|---|---|---|---|
| 1E | 5 (batches I-V) | 20 | 5 of 5 | 5 of 5 | ±0.05 % |

- **Fig. 1E** plots this sheet: bars 9.91, 10.55, 10.46, 12.16 and 13.10 against file means 9.90,
  10.55, 10.45, 12.15 and 13.10; upper error bars 12.38 to 15.77 against mean + SD 12.39 to 15.77.
  The bar heights depend only on the two-decimal fractions in "Affected parts", not on the
  generated "Total parts" (observation 1).

## Figure overlays

Blue: mean ± SD of "Damage (%)" per batch, recomputed from Sheet 2 and drawn in the figure's own
axis units (an open circle at the mean, caps at mean ± SD).

![Fig. 1E: published, and with the Sheet 2 values drawn on top](overlays/figure_1E_overlay.png)

Fig. 1E of Velasquez et al. 2025 (CC BY 4.0), with the Sheet 2 values drawn on top.

## Blocks by seed

One generator (R's default `rnorm`) and five seeds:

| Seed | Generator | Blocks | Cells | Draws used | Where |
|---|---|---|---|---|---|
| 1111 | R `rnorm` (Mersenne-Twister, Inversion) | 1 | 20 | 0-19 | Sheet2, batch I, 'Total parts' C3:C22 |
| 2222 | R `rnorm` (Mersenne-Twister, Inversion) | 1 | 20 | 0-19 | Sheet2, batch II, 'Total parts' C23:C42 |
| 3333 | R `rnorm` (Mersenne-Twister, Inversion) | 1 | 20 | 0-19 | Sheet2, batch III, 'Total parts' C43:C62 |
| 4444 | R `rnorm` (Mersenne-Twister, Inversion) | 1 | 20 | 0-19 | Sheet2, batch IV, 'Total parts' C63:C82 |
| 5555 | R `rnorm` (Mersenne-Twister, Inversion) | 1 | 20 | 0-19 | Sheet2, batch V, 'Total parts' C83:C102 |
| **Total** | | 5 | 100 | | |

The seeds follow the batch number (1111 × k for batch k), each batch takes the first 20 draws of
its seed, and all five batches share the same mean and SD. The neighbouring seeds 1110, 1112,
2221 and 2223 reproduce 0 of 20 cells.

## Supporting observations (`python checks.py`)

1. **"Affected parts" is "Total parts" × a two-decimal fraction.** In 100 of 100 rows the stored
   value is exactly the floating-point product of the total and a fraction between 0.05 and
   0.17. 95 of the 100 damaged-fruit counts are not whole numbers (row 5: 28.799999999999997 =
   192 × 0.15). Each row's "Damage (%)" is therefore that fraction × 100.
2. **The Results text matches Sheet 2.** Batch I gives 9.90 ± 2.49 and batch V 13.10 ± 2.67, the
   "9.9 ± 2.5%" and "13.1 ± 2.7%" of the Results. Batches II-IV give 10.55 ± 2.21, 10.45 ± 2.48
   and 12.15 ± 2.39.
3. **One mean and SD fit all five batches** (see *Finding*): each batch alone admits 48 to 356
   two-decimal (mean, SD) pairs, and all five together admit 15, around (159, 51.25).
4. **Sheet 1 against the text.** Recomputed from Sheet 1, budding gives 20.40 ± 5.82, fruiting
   12.65 ± 5.26 and blooming 7.41 ± 3.65, against "20.4 ± 5.9%", "12.6 ± 5.2%" and
   "7.4 ± 3.6%" in the Results. The means agree; the budding and fruiting SDs differ in the
   first decimal. All 180 Sheet 1 counts are whole numbers.
5. **Figure 1E** agrees with Sheet 2 for 5 of 5 bars and 5 of 5 upper error bars (±0.05 %).
6. **Screens of the other columns.** `rngdetect screen --deep` (every seed and generator of its
   main index, R, NumPy, Python, MATLAB and Stata streams) on three columns gives no hit: Sheet 2's
   fractions × 100 (100 values), Sheet 1 "Affected parts" and Sheet 1 "Total parts" (180 values
   each). The inputs and outputs are in `screen/`.

## Not explained

- **The fractions behind "Affected parts" and "Damage (%)".** The 100 two-decimal fractions
  (0.05-0.17) were tested (`Rscript rate_search.R`) as `a + b × rnorm()` or `a + b × runif()`
  rounded to 2 decimals over 20 consecutive draws, at every offset 0-2980 of seeds 1111-5555:
  the closest window misses by 0.0251, five times the 0.005 a match allows. As
  `sample(lo:hi, 20, replace = TRUE)` (seeds 1-200 and 1111-5555, fresh or after `rnorm(20)`), at
  most 9 of 20 values agree in any batch. The `rngdetect` screen of the 100 fractions × 100 found nothing (`screen/`).
- **Sheet 1** (180 rows of whole-number counts for the budding, blooming and fruiting stages) is
  not reproduced by any generator tried. The `rngdetect` screen of its "Affected parts" and "Total parts" columns found nothing (`screen/`).
- **Why the constants are 159 and 51.25** is not known. They are not the mean and SD of "Total
  parts" of any Sheet 1 stage or stage × field group (`checks.py`, observation 4).

## Open checks

- Supplementary Table 2 (development times, fecundity and body dimensions behind Table 1) was not
  part of the screen and has not been screened here.
- No earlier version (preprint or thesis) of this work was found or searched for beyond the
  article's own files.
- Whether Figure 1D plots Sheet 1 was not measured.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper presents
> as data or results exactly from a standard random-number generator with a well-known seed. The
> scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used
> that language), so you do not need to trust any detection tool: run them and compare the output
> with the published values.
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
| F1B1 | DataSheet1.zip: SM Table 1.xlsx [Sheet2],  | — (R's generator) | R: `set.seed(1111)`, then `rnorm(20, 159.1, 51.3)` | 0–19 | 20 of 20 |
| F2B1 | DataSheet1.zip: SM Table 1.xlsx [Sheet2],  | — (R's generator) | R: `set.seed(2222)`, then `rnorm(20, 159, 51.2)` | 0–19 | 20 of 20 |
| F3B1 | DataSheet1.zip: SM Table 1.xlsx [Sheet2],  | — (R's generator) | R: `set.seed(4444)`, then `rnorm(20, 159.04, 51.28)` | 0–19 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this description |
| `PMC12202582-harvest-batches.csv` | Supplementary Table 1, Sheet 2, transcribed (sheet row, Batch, Affected parts, Total parts, the Damage (%) formula) |
| `PMC12202582-development-stages.csv` | Supplementary Table 1, Sheet 1, transcribed |
| `replay.py` | regenerates the 100 "Total parts" cells with NumPy (R's generator rebuilt) and compares every cell; writes `compare.csv` |
| `replay.R` | the same recipe in base R |
| `checks.py` | the supporting observations above |
| `rate_search.R` | the search for the "Affected parts" fractions in R's streams (*Not explained*) |
| `compare.csv` | sheet row, cell, batch, plant, seed, draw, published, generated (unrounded) and diff |
| `make_overlays.py` | reads Figure 1E from the article PDF in `sources/`, writes `figure_comparison.csv` and `overlays/figure_1E_overlay.png` |
| `figure_comparison.csv` | Figure 1E bars and upper error bars against the Sheet 2 means and SDs |
| `overlays/figure_1E_overlay.png` | Figure 1E as published and with the Sheet 2 statistics drawn on it |
| `screen/` | `rngdetect screen` output for the columns the published findings did not cover |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
Rscript rate_search.R
python make_overlays.py    # needs sources/10.3389--finsc.2025.1593907.pdf (the article PDF)
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding). "The author(s) declare that financial support was received for the research and/or publication of this article. This work was funded by the Secretary of Technical Cooperation of the – CGIAR and the Ministry of Agriculture in Peru (MINAGRI)."
