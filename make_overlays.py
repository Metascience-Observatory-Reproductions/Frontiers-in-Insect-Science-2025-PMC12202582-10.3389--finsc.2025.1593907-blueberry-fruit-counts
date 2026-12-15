"""Draw the Sheet 2 values on Figure 1E of the article and compare the bars.

Figure 1E ("Percentage of blueberry fruist damage caused by Platynota sp. Per1 in 5 harvest
batches") is a raster image in the article PDF. This script
  1. takes the figure image from sources/10.3389--finsc.2025.1593907.pdf (page 4; the PDF is
     not redistributed: fetch it from the PMC Open Access bucket, see README),
  2. calibrates the y axis from two labelled ticks of panel E (constants below),
  3. reads each published bar top and the top of each upper error bar off the image,
  4. recomputes mean and SD of 'Damage (%)' per batch from PMC12202582-harvest-batches.csv
     (Damage (%) = Affected parts / Total parts * 100, the sheet's own formula),
  5. writes figure_comparison.csv and overlays/figure_1E_overlay.png.

Run:  python make_overlays.py      (needs numpy, matplotlib, pymupdf)
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
import pymupdf                    # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--finsc.2025.1593907.pdf"
DATA = HERE / "PMC12202582-harvest-batches.csv"
OUT = HERE / "overlays"
BATCHES = ["I", "II", "III", "IV", "V"]

# Axis calibration, in pixels of the embedded Figure 1 image (2182 x 1750 px), measured on the
# tick marks of panel E's y axis (dark-weighted centre row of each tick, columns 1196-1204):
TICK_0_Y = 1574.7     # the tick labelled "0"
TICK_15_Y = 950.5     # the tick labelled "15"
# Horizontal extent of each bar (columns where the bar outline is, read along row 1500):
BAR_X = {"I": (1252, 1380), "II": (1434, 1563), "III": (1617, 1745), "IV": (1799, 1928),
         "V": (1981, 2110)}
CROP = (1080, 870, 2182, 1750)   # x0, y0, x1, y1 of panel E in the image
READ_ACCURACY = 0.05             # % damage; one pixel is 15 / 624 = 0.024 %


def y_to_val(y):
    return (TICK_0_Y - y) / (TICK_0_Y - TICK_15_Y) * 15.0


def val_to_y(v):
    return TICK_0_Y - v / 15.0 * (TICK_0_Y - TICK_15_Y)


def figure_image():
    doc = pymupdf.open(PDF)
    page = doc[3]
    xref = page.get_images()[0][0]
    pix = pymupdf.Pixmap(doc, xref)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    return img.copy()


def read_bar(gray, batch):
    """Published bar top and upper error-bar cap (values in % damage) of one bar."""
    x0, x1 = BAR_X[batch]
    xc = (x0 + x1) // 2
    col = gray[880:1600, xc + 35]                        # inside the bar, clear of the error bar
    top = 880 + int(np.argmax(col < 120))                # first dark row = bar outline
    start = int(val_to_y(16.4))                          # below the panel letter and frame
    cap = gray[start:top, xc - 8:xc - 3].mean(axis=1)    # cap line, left of the error bar's stem
    dark = np.where(cap < 180)[0]                        # the 1-2 px cap is anti-aliased grey
    cap_y = start + (dark[0] + dark[-1] if dark[-1] - dark[0] <= 2 else 2 * dark[0]) / 2
    return y_to_val(top + 0.5), y_to_val(cap_y + 0.5)


def file_stats():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    stats = {}
    for b in BATCHES:
        pct = np.array([float(r["Affected parts"]) / float(r["Total parts"]) * 100
                        for r in rows if r["Batch"] == b])
        stats[b] = (pct.mean(), pct.std(ddof=1), len(pct))
    return stats


def main():
    img = figure_image()
    gray = img.mean(axis=2)
    stats = file_stats()
    rows = []
    for b in BATCHES:
        bar, cap = read_bar(gray, b)
        m, s, n = stats[b]
        rows.append({"panel": "1E", "batch": b, "n_rows": n,
                     "file_mean": f"{m:.3f}", "published_bar": f"{bar:.2f}",
                     "file_mean_plus_sd": f"{m + s:.3f}", "published_upper_cap": f"{cap:.2f}",
                     "bar_agrees": bool(abs(bar - m) <= READ_ACCURACY),
                     "cap_agrees": bool(abs(cap - (m + s)) <= READ_ACCURACY)})
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n_ok = sum(r["bar_agrees"] and r["cap_agrees"] for r in rows)

    x0, y0, x1, y1 = CROP
    crop = img[y0:y1, x0:x1]
    h, w_ = crop.shape[:2]
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_ / 100, h / 100 + 1.4), dpi=100)
    for ax in axes:
        ax.imshow(crop, extent=(x0, x1, y1, y0))
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.axis("off")
    axes[0].set_title("Fig. 1E as published", fontsize=17)
    ax = axes[1]
    for b in BATCHES:
        m, s, _ = stats[b]
        bx0, bx1 = BAR_X[b]
        xc = (bx0 + bx1) / 2
        ax.plot([bx0 + 8, bx1 - 8], [val_to_y(m)] * 2, color="#1f5fd6", lw=2.2)
        ax.plot([xc, xc], [val_to_y(m - s), val_to_y(m + s)], color="#1f5fd6", lw=1.6)
        for v in (m - s, m + s):
            ax.plot([xc - 14, xc + 14], [val_to_y(v)] * 2, color="#1f5fd6", lw=1.6)
        ax.plot(xc, val_to_y(m), "o", mfc="none", mec="#1f5fd6", ms=11, mew=2)
    ax.plot([], [], color="#1f5fd6", marker="o", mfc="none", lw=2,
            label="mean ± SD of 'Damage (%)', recomputed from Sheet 2 (20 rows per batch)")
    fig.legend(loc="lower right", fontsize=15, frameon=False)
    ax.set_title(f"Fig. 1E: {n_ok} of 5 bars and upper error bars equal the Sheet 2 "
                 f"mean ± SD (±{READ_ACCURACY} %)", fontsize=17)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "figure_1E_overlay.png", dpi=100)
    for r in rows:
        print(r)
    print(f"Fig. 1E: {n_ok} of 5 bars and upper error bars equal the Sheet 2 mean ± SD")


if __name__ == "__main__":
    main()
