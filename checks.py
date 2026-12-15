"""Consistency checks on Supplementary Table 1 of PMC12202582 (no random-number generator
needed, except observation 3, which uses the NumPy port of R's rnorm in replay.py).

Run:  python checks.py
"""

import csv
import json
from pathlib import Path

import numpy as np

from replay import BATCHES, SEEDS, r_set_seed, rnorm_std

HERE = Path(__file__).resolve().parent
S2 = list(csv.DictReader(open(HERE / "PMC12202582-harvest-batches.csv", encoding="utf-8")))
S1 = list(csv.DictReader(open(HERE / "PMC12202582-development-stages.csv", encoding="utf-8")))


def mean_sd(x):
    x = np.asarray(x, float)
    return x.mean(), x.std(ddof=1)


print("1. Sheet 2 'Affected parts' = 'Total parts' x a two-decimal fraction, as computed in floating point")
n_exact, n_nonint, rates = 0, 0, []
for r in S2:
    aff, tot = float(r["Affected parts"]), float(r["Total parts"])
    rate = round(aff / tot, 2)
    rates.append(rate)
    n_exact += (tot * rate == aff)
    n_nonint += not aff.is_integer()
print(f"   {n_exact} of {len(S2)} rows: Affected parts is exactly Total parts * rate "
      f"(IEEE double product), rate = a two-decimal number from {min(rates):.2f} to {max(rates):.2f}")
print(f"   {n_nonint} of {len(S2)} 'Affected parts' cells (counts of damaged fruits) are not whole numbers, "
      f"e.g. row 5: {S2[2]['Affected parts']} = {S2[2]['Total parts']} x 0.15")
print("   so every row's 'Damage (%)' (=(B/C)*100) is the two-decimal rate x 100, whatever 'Total parts' is")

print("\n2. Sheet 2 batch means and SDs of 'Damage (%)' against the Results text")
quoted = {"I": "9.9 ± 2.5% in the early harvests", "V": "13.1 ± 2.7% in the final harvests"}
for b in BATCHES:
    pct = [float(r["Affected parts"]) / float(r["Total parts"]) * 100 for r in S2 if r["Batch"] == b]
    m, s = mean_sd(pct)
    print(f"   batch {b:>3}: n = {len(pct)}, {m:.2f} ± {s:.2f}  ->  {m:.1f} ± {s:.1f}"
          + (f"   paper: \"{quoted[b]}\"" if b in quoted else ""))

print("\n3. Which (mean, sd) in round(rnorm(20, mean, sd)) reproduce each batch of 'Total parts'")
Z, T = {}, {}
for b, seed in zip(BATCHES, SEEDS):
    Z[b] = rnorm_std(r_set_seed(seed), 20)
    T[b] = np.array([float(r["Total parts"]) for r in S2 if r["Batch"] == b])
grid_a = np.round(np.arange(158.50, 159.50 + 1e-9, 0.01), 2)
grid_b = np.round(np.arange(50.80, 51.80 + 1e-9, 0.01), 2)
common = None
for b in BATCHES:
    ok = {(a, s) for a in grid_a for s in grid_b if np.all(np.round(a + s * Z[b]) == T[b])}
    common = ok if common is None else common & ok
    aa = [p[0] for p in ok]
    bb = [p[1] for p in ok]
    print(f"   batch {b:>3} (seed {SEEDS[BATCHES.index(b)]}): {len(ok)} two-decimal pairs reproduce all 20; "
          f"mean {min(aa):.2f}-{max(aa):.2f}, sd {min(bb):.2f}-{max(bb):.2f}")
aa = sorted({p[0] for p in common})
bb = sorted({p[1] for p in common})
print(f"   all five batches: {len(common)} pairs, mean {aa[0]:.2f}-{aa[-1]:.2f}, sd {bb[0]:.2f}-{bb[-1]:.2f}; "
      f"(159, 51.25) in it: {(159.0, 51.25) in common}")
for a, s in [(159.0, 51.3), (159.0, 51.2), (160.0, 50.0), (159.0, 51.0)]:
    n = sum(int(np.sum(np.round(a + s * Z[b]) == T[b])) for b in BATCHES)
    print(f"   rnorm(20, {a:g}, {s:g}) instead: {n} of 100 cells")
allz = np.concatenate([Z[b] for b in BATCHES])
allt = np.concatenate([T[b] for b in BATCHES])
lo = int(np.argmin(allt))
print(f"   smallest totals: {int(allt[lo])} fruits (draw z = {allz[lo]:.3f}); "
      f"next {int(np.sort(allt)[1])}; largest {int(allt.max())}")
print("   control: the same recipe with the neighbouring seeds 1110, 1112, 2221, 2223 reproduces "
      + ", ".join(str(int(np.sum(np.round(159 + 51.25 * rnorm_std(r_set_seed(s), 20)) == T[b]))) for s, b in
                  [(1110, "I"), (1112, "I"), (2221, "II"), (2223, "II")]) + " of 20 cells")

print("\n4. Sheet 1 (development stages) against the Results text")
quoted1 = {"budding": "20.4 ± 5.9%", "fruiting": "12.6 ± 5.2%", "blooming": "7.4 ± 3.6%"}
for st in ["budding", "fruiting", "blooming"]:
    rows = [r for r in S1 if r["Development stage"] == st]
    pct = [float(r["Affected parts"]) / float(r["Total parts"]) * 100 for r in rows]
    m, s = mean_sd(pct)
    print(f"   {st:>8}: n = {len(pct)}, {m:.2f} ± {s:.2f}   paper: \"{quoted1[st]}\"")
groups = []
for st in ["budding", "blooming", "fruiting"]:
    for fld in ["", "1", "2", "3"]:
        tot = [float(r["Total parts"]) for r in S1 if r["Development stage"] == st and (not fld or r["Field"] == fld)]
        m, s = mean_sd(tot)
        groups.append(f"{st}{' field ' + fld if fld else ''} {m:.2f} ± {s:.2f}")
print("   Sheet 1 'Total parts' mean ± SD per stage and per stage x field (none is 159 ± 51.25):")
for i in range(0, len(groups), 4):
    print("     " + "; ".join(groups[i:i + 4]))
print(f"   all {len(S1)} Sheet 1 'Affected parts' and 'Total parts' cells are whole numbers: "
      f"{all(float(r['Affected parts']).is_integer() and float(r['Total parts']).is_integer() for r in S1)}")

print("\n5. Figure 1E against Sheet 2 (figure_comparison.csv, written by make_overlays.py)")
fc = list(csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")))
for r in fc:
    print(f"   batch {r['batch']:>3}: bar {r['published_bar']} vs mean {r['file_mean']}; "
          f"upper error bar {r['published_upper_cap']} vs mean + SD {r['file_mean_plus_sd']}")
n_ok = sum(r["bar_agrees"] == "True" and r["cap_agrees"] == "True" for r in fc)
print(f"   {n_ok} of {len(fc)} bars and upper error bars agree within ±0.05 % (read off the raster image)")

print("\n6. rngdetect screens of the columns the published findings do not cover (screen/)")
print("   col_s2_rate_pct = Sheet 2 fraction x 100; col_s1_affected / col_s1_total = Sheet 1 columns C / D")
for p in sorted((HERE / "screen").glob("*.json")):
    d = json.load(open(p, encoding="utf-8"))
    print(f"   {p.name}: {d.get('n_sequences')} sequence(s) tested, {len(d.get('hits', []))} hit(s)"
          + (f"; note: {d['error']}" if d.get("error") else ""))
