"""Regenerate the plotted dots of Supplementary Figures S2C, S3, S9 and S11 and compare them with
the dots read from the supplementary PDF (<name>.csv, written by extract_figure_points.py).

Every group of dots is np.random.normal(mean, sem * sqrt(n), n) with a one-decimal mean and SEM.
Figures S2C and S3 use NumPy's legacy generator (np.random.seed(42)); Figures S9 and S11 use
np.random.default_rng(42). Each figure starts again from seed 42 and draws its groups in order.

A dot counts as reproduced when its value read off the y axis is within 0.01 pt of the generated
value (converted to axis units with the same tick calibration). Writes compare.csv and exits
non-zero if any dot is not reproduced.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots"
TOL_PT = 0.01                      # tolerance in PDF points
PT_PER_UNIT = {"S2": 96.174 / 60,  # tick spacing: 16.029 pt per 10 % accuracy
               "S3": 24.438 / 20,  # 24.438 pt per 20 % change in accuracy
               "S9": 17.2955 / 10, "S11": 17.2955 / 10}   # 17.2955 pt per 10 units of abs(beta weight)


def generate(seed=42):
    """Return {(figure, panel, row, group): (first stream position, generated values)}.

    The paper's dots use seed 42; checks.py calls this with other seeds as a control."""
    out = {}

    # Figure S2C: task accuracy (%) per session, 15 sessions, NumPy legacy generator
    np.random.seed(seed)
    out["S2", "C", "", "No Opto"] = (0, np.random.normal(71.6, 9.3, 15))
    out["S2", "C", "", "Opto"] = (15, np.random.normal(73.2, 8.2, 15))

    # Figure S3: change in task accuracy (%), 12 dots per bar: (mean, SEM) of each bar
    np.random.seed(seed)
    n = 12
    s3 = [("A", "Trial t", -1.1, 0.3), ("A", "Trial t+1", -0.2, 0.8),
          ("B", "Trial t", -18.6, 3.7), ("B", "Trial t+1", -1.2, 1.1),
          ("C", "Trial t", 0.1, 0.5), ("C", "Trial t+1", -9.8, 3.9)]
    for k, (panel, group, mean, sem) in enumerate(s3):
        out["S3", panel, "", group] = (k * n, np.random.normal(mean, sem * np.sqrt(n), n))

    # Figures S9 and S11: total abs(beta weight) per dataset, 7 AC and 8 PPC datasets,
    # NumPy default_rng; (mean, SEM) per panel, AC state 1, AC all state, PPC state 1, PPC all state
    for fig, panels, ac1, ac_all, ppc1, ppc_all in (
        ("S9", "ABC",
         [(36.4, 7.2), (8.3, 1.8), (6.9, 1.6)], [(34.2, 6.8), (8.1, 2.2), (7.2, 2.3)],
         [(14.3, 1.4), (11.6, 0.8), (9.9, 0.6)], [(24.2, 1.8), (12.6, 1.4), (13.6, 1.9)]),
        ("S11", "ABCD",
         [(34.4, 4.2), (6.8, 1.4), (7.3, 1.4), (6.8, 0.9)], [(35.2, 3.8), (8.2, 2.0), (7.9, 1.6), (7.6, 1.3)],
         [(11.8, 1.1), (13.6, 1.1), (10.4, 0.4), (18.4, 2.1)], [(19.7, 1.4), (14.3, 1.8), (13.6, 1.9), (9.2, 1.3)]),
    ):
        rng = np.random.default_rng(seed)
        pos = 0
        for row, group, n, params in (("AC", "State 1", 7, ac1), ("AC", "All State", 7, ac_all),
                                      ("PPC", "State 1", 8, ppc1), ("PPC", "All State", 8, ppc_all)):
            for panel, (mean, sem) in zip(panels, params):
                out[fig, panel, row, group] = (pos, rng.normal(mean, sem * np.sqrt(n), n))
                pos += n
    return out


def main():
    gen = generate()
    dots = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
    rows, tally, worst = [], {}, {}
    for d in dots:
        key = (d["figure"], d["panel"], d["row"], d["group"])
        start, values = gen[key]
        i = int(d["dot"]) - 1
        g = float(values[i])
        pub = float(d["value"])
        tol = TOL_PT / PT_PER_UNIT[d["figure"]]
        diff = pub - g
        ok = abs(diff) <= tol
        t = tally.setdefault(d["figure"], [0, 0])
        t[0] += ok
        t[1] += 1
        worst[d["figure"]] = max(worst.get(d["figure"], 0.0), abs(diff))
        rows.append({"figure": d["figure"], "panel": d["panel"], "row": d["row"], "group": d["group"],
                     "dot": d["dot"], "stream_position": start + i, "published": d["value"],
                     "generated": repr(g), "diff": "0" if diff == 0 else f"{diff:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    names = {"S2": "Figure S2C (np.random.seed(42), normal)", "S3": "Figure S3 (np.random.seed(42), normal)",
             "S9": "Figure S9 (default_rng(42), normal)", "S11": "Figure S11 (default_rng(42), normal)"}
    for fig, (ok, n) in tally.items():
        print(f"{names[fig]}: {ok} of {n} dots reproduced; largest |published - generated| "
              f"{worst[fig]:.5f} (tolerance {TOL_PT / PT_PER_UNIT[fig]:.5f} axis units = {TOL_PT} pt)")
    ok = sum(t[0] for t in tally.values())
    n = sum(t[1] for t in tally.values())
    print(f"\n{ok} of {n} plotted dots reproduced within {TOL_PT} pt.")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
