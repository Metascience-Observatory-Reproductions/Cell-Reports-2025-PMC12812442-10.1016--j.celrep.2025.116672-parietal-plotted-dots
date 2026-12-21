"""Consistency checks that need no generator: the paper's stated statistics against the plotted
dots, the bars, error bars and labels of the same panels, and a control with other seeds.

Reads <name>.csv and figure_marks.csv (written by extract_figure_points.py) and replay.py's recipe
(for observation 6 only). Needs numpy and scipy.
"""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
NAME = "Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots"

dots = defaultdict(list)
for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
    dots[r["figure"], r["panel"], r["row"], r["group"]].append(float(r["value"]))
dots = {k: np.array(v) for k, v in dots.items()}
marks = {}
for r in csv.DictReader(open(HERE / "figure_marks.csv", encoding="utf-8")):
    marks[r["figure"], r["panel"], r["row"], r["group"], r["mark"]] = float(r["value"])


def sem(v):
    return v.std(ddof=1) / np.sqrt(len(v))


def half_bar(key):
    return (marks[key + ("error bar top",)] - marks[key + ("error bar bottom",)]) / 2


print("1. Figure S2C (15 No Opto and 15 Opto dots). Generator constants: normal(71.6, 9.3) and normal(73.2, 8.2).")
print('   Main text (Results): "control no-opto mean, 71.6% +/- 9.3%; control opto mean, 73.2% +/- 8.1%; p = 0.48".')
print('   Supplement caption: "No opto mean = 71.3 +/- 4.2, Opto mean = 70.6 +/- 3.1, p= 0.48".')
for g in ("No Opto", "Opto"):
    k = ("S2", "C", "", g)
    v = dots[k]
    print(f"   {g}: plotted dots mean {v.mean():.2f}, SD {v.std(ddof=1):.2f}, SEM {sem(v):.2f}; mean marker at "
          f"{marks[k + ('mean marker',)]:.2f}, error bar +/- {half_bar(k):.2f}")
a, b = dots["S2", "C", "", "No Opto"], dots["S2", "C", "", "Opto"]
print(f"   Wilcoxon signed-rank test on the 15 dot pairs (in drawing order): p = {stats.wilcoxon(a, b).pvalue:.3f}")
print(f"   Mann-Whitney U test on the two groups: p = {stats.mannwhitneyu(a, b).pvalue:.3f}")

print("\n2. Figure S3 (12 dots per bar; the panels say 'n=2 mice (10 total sessions)'). Bars and error bars vs dots:")
caption = {("A", "Trial t"): (-1.1, 0.8, 0.561), ("A", "Trial t+1"): (-0.2, 0.8, 0.367),
           ("B", "Trial t"): (-18.6, 3.7, 0.006), ("B", "Trial t+1"): (-1.2, 1.1, 0.4),
           ("C", "Trial t"): (1.1, 0.5, 0.8), ("C", "Trial t+1"): (-9.8, 3.9, 0.021)}
print("   panel  group      caption mean+/-SEM (p)   bar end  error bar   dots mean  dots SEM  Wilcoxon p (dots vs 0)")
for (panel, group), (cm, cs, cp) in caption.items():
    k = ("S3", panel, "", group)
    v = dots[k]
    print(f"   {panel}      {group:<10} {cm:6.1f} +/- {cs:3.1f} ({cp:<5})     {marks[k + ('bar end',)]:7.2f}  "
          f"+/-{half_bar(k):5.2f}    {v.mean():7.2f}   {sem(v):6.2f}    {stats.wilcoxon(v).pvalue:.3f}")
print("   The bar ends and error bars equal the generator's mean and SEM (replay.py), not the mean and SEM of")
print("   the dots drawn on them. Caption and bars differ for A Trial t (SEM 0.8 vs 0.3) and C Trial t (mean 1.1 vs 0.1).")

print("\n3. Figures S9 and S11: printed labels (mean +/- SEM, read off the figures) vs the plotted dots")
labels = {
    "S9": {("A", "AC"): (30.50, 8.03, 35.50, 4.54, 0.469), ("B", "AC"): (9.43, 1.29, 9.65, 2.18, 0.812),
           ("C", "AC"): (6.70, 1.09, 8.32, 1.81, 0.469), ("A", "PPC"): (15.16, 0.64, 22.31, 1.36, 0.016),
           ("B", "PPC"): (11.39, 0.71, 12.93, 0.71, 0.195), ("C", "PPC"): (9.97, 0.56, 12.94, 1.13, 0.008)},
    "S11": {("A", "AC"): (30.96, 4.69, 37.88, 3.77, 0.109), ("B", "AC"): (7.68, 1.00, 9.17, 1.57, 0.219),
            ("C", "AC"): (7.12, 0.96, 8.91, 0.78, 0.156), ("D", "AC"): (6.97, 0.60, 6.67, 0.89, 0.938),
            ("A", "PPC"): (11.82, 1.12, 18.64, 1.23, 0.008), ("B", "PPC"): (13.19, 0.93, 13.33, 1.66, 1.000),
            ("C", "PPC"): (10.46, 0.23, 11.82, 1.60, 0.547), ("D", "PPC"): (16.83, 1.19, 8.80, 1.13, 0.008)},
}
n_lab = n_lab_ok = n_p = n_p_ok = 0
print("   fig  panel row  label state 1 / all state       dots state 1 / all state       printed p  MWU p  paired Wilcoxon p")
for fig, lab in labels.items():
    for (panel, row), (m1, s1, m2, s2, p) in lab.items():
        v1, v2 = dots[fig, panel, row, "State 1"], dots[fig, panel, row, "All State"]
        got = (round(v1.mean(), 2), round(sem(v1), 2), round(v2.mean(), 2), round(sem(v2), 2))
        n_lab += 4
        n_lab_ok += sum(abs(x - y) < 0.006 for x, y in zip(got, (m1, s1, m2, s2)))
        print(f"   {fig:<4} {panel}     {row:<4} {m1:6.2f}+/-{s1:4.2f} / {m2:6.2f}+/-{s2:4.2f}       "
              f"{got[0]:6.2f}+/-{got[1]:4.2f} / {got[2]:6.2f}+/-{got[3]:4.2f}       {p:<5}      "
              f"{stats.mannwhitneyu(v1, v2).pvalue:.3f}  {stats.wilcoxon(v1, v2).pvalue:.3f}")
        n_p += 1
        n_p_ok += round(stats.wilcoxon(v1, v2).pvalue, 3) == p
print(f"   {n_p_ok} of {n_p} printed p-values equal the paired Wilcoxon signed-rank p of the two groups' dots "
      "(dots paired in drawing order); the captions name the Mann-Whitney U test.")
print(f"   {n_lab_ok} of {n_lab} printed label numbers equal the mean or SEM of the plotted dots (to 0.01).")
mk = [(k, v) for k, v in marks.items() if k[0] in ("S9", "S11") and k[4] == "mean marker"]
dev = max(abs(v - dots[k[:4]].mean()) for k, v in mk)
dev_bar = max(abs(half_bar(k[:4]) - sem(dots[k[:4]])) for k, v in mk)
print(f"   The {len(mk)} large mean markers sit at the dots' mean (largest difference {dev:.4f}); the error bars are "
      f"+/- the dots' SEM (largest difference {dev_bar:.4f}).")

print("\n4. Fit of each group to its stream block (least squares, value = mean + sd * z). Except in S2C,\n"
      "   sd / sqrt(n) is a one-decimal number: the generator's SD is a one-decimal SEM times sqrt(n).")
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location("replay", HERE / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)
legacy = np.random.RandomState(42).standard_normal(200)
pcg = np.random.default_rng(42).standard_normal(200)
for k, (start, _) in replay.generate().items():
    v = dots[k]
    z = (legacy if k[0] in ("S2", "S3") else pcg)[start:start + len(v)]
    sd, mean = np.polyfit(z, v, 1)
    print(f"   {k[0]:<3} {k[1]} {k[2]:<3} {k[3]:<9} draws {start:3d}-{start + len(v) - 1:3d}: mean {mean:8.4f}, "
          f"sd {sd:7.4f}, sd/sqrt(n) {sd / np.sqrt(len(v)):6.4f}")

print("\n5. Control: the same recipe with every seed from 0 to 999 except 42.")
tol = {f: replay.TOL_PT / replay.PT_PER_UNIT[f] for f in replay.PT_PER_UNIT}
best = (-1, -1)
for seed in range(1000):
    if seed == 42:
        continue
    hits = sum(int(np.sum(np.abs(dots[k] - g) <= tol[k[0]])) for k, (s, g) in replay.generate(seed).items())
    best = max(best, (hits, seed))
print(f"   Most dots reproduced by any other seed: {best[0]} of {sum(len(v) for v in dots.values())} (seed {best[1]}).")

print("\n6. Values below zero on the 'total abs(beta weight)' axis of Figures S9 and S11 (a sum of absolute values):")
neg = [(k, i + 1, x) for k, v in dots.items() if k[0] in ("S9", "S11") for i, x in enumerate(v) if x < 0]
for k, i, x in neg:
    print(f"   Figure {k[0]}{k[1]} {k[2]} {k[3]}, dot {i}: {x:.2f} (drawn just below the x axis)")
print(f"   {len(neg)} dot(s) below zero.")
