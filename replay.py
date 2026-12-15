"""Regenerate the 100 'Total parts' cells of Supplementary Table 1, Sheet 2 of PMC12202582
from R's set.seed(); rnorm(), with NumPy only.

Paper: "An emerging Platynota sp. (Lepidoptera: Tortricidae) infesting blueberry (Vaccinium
corymbosum) in the central coast of Peru", Frontiers in Insect Science 5, 2025.
https://doi.org/10.3389/finsc.2025.1593907

The sheet (SM Table 1.xlsx, Sheet2, column C 'Total parts', rows 3-102: five harvest batches
I-V of 20 rows each) is transcribed in PMC12202582-harvest-batches.csv. Every batch equals

    set.seed(1111 * k)                      # k = 1, 2, 3, 4, 5 for batches I-V
    round(rnorm(20, mean = 159, sd = 51.25))

R's generator is implemented below from its documented algorithm (set.seed scrambling,
Mersenne Twister, two uniforms per normal, Wichura's AS241 inverse normal); `Rscript replay.R`
gives the same numbers from R itself.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC12202582-harvest-batches.csv"
BATCHES = ["I", "II", "III", "IV", "V"]
SEEDS = [1111, 2222, 3333, 4444, 5555]
MEAN, SD = 159.0, 51.25


# ---------------------------------------------------------------- R's RNG, in NumPy -------
def r_set_seed(seed):
    """R's set.seed(seed) for the default Mersenne-Twister: scramble, then load the state."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(625):
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    key = np.array(words[1:], dtype=np.uint32)   # words[0] is R's dummy[0] (mti), reset to 624
    rs = np.random.RandomState()
    rs.set_state(("MT19937", key, 624, 0, 0.0))
    return rs


def unif_rand(rs, n):
    """n uniforms in (0, 1) as R's unif_rand(): 32-bit word * 2^-32, nudged off 0 and 1."""
    w = rs.randint(0, 2**32, size=n, dtype=np.uint32).astype(np.float64)
    u = w * 2.3283064365386963e-10
    i32 = 2.328306437080797e-10
    return np.where(u <= 0.0, 0.5 * i32, np.where(1.0 - u <= 0.0, 1.0 - 0.5 * i32, u))


def _poly(coefs, x):
    r = 0.0
    for c in reversed(coefs):
        r = r * x + c
    return r


def qnorm(p):
    """Wichura's AS241 (PPND16), as in R's qnorm()."""
    q = p - 0.5
    if abs(q) <= 0.425:
        r = 0.180625 - q * q
        return q * _poly([3.3871328727963666080, 1.3314166789178437745e+2, 1.9715909503065514427e+3,
                          1.3731693765509461125e+4, 4.5921953931549871457e+4, 6.7265770927008700853e+4,
                          3.3430575583588128105e+4, 2.5090809287301226727e+3], r) / \
            _poly([1.0, 4.2313330701600911252e+1, 6.8718700749205790830e+2, 5.3941960214247511077e+3,
                   2.1213794301586595867e+4, 3.9307895800092710610e+4, 2.8729085735721942674e+4,
                   5.2264952788528545610e+3], r)
    r = p if q < 0 else 1.0 - p
    r = np.sqrt(-np.log(r))
    if r <= 5.0:
        r -= 1.6
        val = _poly([1.42343711074968357734, 4.63033784615654529590, 5.76949722146069140550,
                     3.64784832476320460504, 1.27045825245236838258, 2.41780725177450611770e-1,
                     2.27238449892691845833e-2, 7.74545014278341407640e-4], r) / \
            _poly([1.0, 2.05319162663775882187, 1.67638483018380384940, 6.89767334985100004550e-1,
                   1.48103976427480074590e-1, 1.51986665636164571966e-2, 5.47593808499534494600e-4,
                   1.05075007164441684324e-9], r)
    else:
        r -= 5.0
        val = _poly([6.65790464350110377720, 5.46378491116411436990, 1.78482653991729133580,
                     2.96560571828504891230e-1, 2.65321895265761230930e-2, 1.24266094738807843860e-3,
                     2.71155556874348757815e-5, 2.01033439929228813265e-7], r) / \
            _poly([1.0, 5.99832206555887937690e-1, 1.36929880922735805310e-1, 1.48753612908506148525e-2,
                   7.86869131145613259100e-4, 1.84631831751005468180e-5, 1.42151175831644588870e-7,
                   2.04426310338993978564e-15], r)
    return -val if q < 0 else val


def rnorm_std(rs, n):
    """n standard normals as R's default 'Inversion': two uniforms per normal."""
    big = 134217728.0
    out = np.empty(n)
    for k in range(n):
        u1, u2 = unif_rand(rs, 2)
        u = float(int(big * u1)) + u2
        out[k] = qnorm(u / big)
    return out


def r_round(x):
    """R's round(x) to an integer: halves go to the even integer (none occur here)."""
    return float(np.round(x))


def generate():
    """{batch: list of 20 unrounded draws 159 + 51.25 z}, one seed per batch."""
    out = {}
    for batch, seed in zip(BATCHES, SEEDS):
        rs = r_set_seed(seed)
        out[batch] = list(MEAN + SD * rnorm_std(rs, 20))
    return out


def main():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    gen = generate()
    seen = {b: 0 for b in BATCHES}
    out, ok, n = [], 0, 0
    per_batch = {b: [0, 0] for b in BATCHES}
    for r in rows:
        b = r["Batch"]
        i = seen[b]
        seen[b] += 1
        g = gen[b][i]
        pub = float(r["Total parts"])
        d = pub - g
        good = r_round(g) == pub
        ok += good
        n += 1
        per_batch[b][0] += good
        per_batch[b][1] += 1
        out.append({"sheet_row": r["sheet_row"], "cell": f"C{r['sheet_row']}", "Batch": b,
                    "plant": i + 1, "seed": SEEDS[BATCHES.index(b)], "draw": i,
                    "published": r["Total parts"], "generated": repr(float(g)),
                    "diff": "0" if d == 0 else f"{d:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    for b in BATCHES:
        k, m = per_batch[b]
        print(f"Batch {b:>3} (set.seed({SEEDS[BATCHES.index(b)]}); round(rnorm(20, 159, 51.25))): "
              f"{k} of {m} cells reproduced")
    print(f"\n{ok} of {n} 'Total parts' cells of SM Table 1, Sheet 2 reproduced exactly.")
    return 0 if ok == n else 1


if __name__ == "__main__":
    sys.exit(main())
