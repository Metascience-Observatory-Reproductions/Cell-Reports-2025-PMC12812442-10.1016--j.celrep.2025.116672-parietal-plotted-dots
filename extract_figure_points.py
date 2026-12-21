"""Read the plotted dots of Supplementary Figures S2C, S3, S9 and S11 out of the supplementary PDF.

Needs PyMuPDF (`pip install pymupdf`) and the supplement saved as
sources/NIHMS2131471-supplement-Supplementary_Material.pdf (open access from PMC, not
redistributed with this repository). Writes the CSV files the other scripts read:

  <name>.csv          one row per plotted dot: figure, panel, row (AC / PPC for S9 and S11), group
                      (the x-axis category), dot number in drawing order, PDF x and y (pt) and the
                      value read off the y axis
  axes.csv            the y-axis tick marks of every panel (PDF y coordinate and tick label)
  figure_marks.csv    the other marks of each group: the large mean marker, the error-bar caps,
                      and (Figure S3) the top of the bar, read off the same y axis

How it works. The figures are vector graphics (matplotlib). Every dot is a small filled path: a
circle (8 Bezier curves, 3.0-4.3 pt wide) or, for the Opto group of Figure S2C, a star (10 line
segments). Its centre is the centre of its bounding box (circles) or the mean of its 10 vertices (stars,
whose bounding box is not centred on the star). The tick labels are drawn as glyph
outlines, not text, so their values are written below (TICK_LABELS, read off the figure); the
tick positions come from the PDF. value = a + b * y_pt is fitted over the ticks of each panel and
the largest tick residual is printed. Dots are kept in the order in which the PDF draws them.

Run:  python extract_figure_points.py
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "NIHMS2131471-supplement-Supplementary_Material.pdf"
NAME = "Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots"
OUT, AXES, MARKS = HERE / f"{NAME}.csv", HERE / "axes.csv", HERE / "figure_marks.csv"

# PDF page -> figure, y-axis tick labels from top to bottom (as printed), panel letters from left
# to right, panel rows from top to bottom, and the two x-axis categories from left to right
FIGURES = {
    3: ("S2", [100, 90, 80, 70, 60, 50, 40], ["C"], [""], ["No Opto", "Opto"]),
    4: ("S3", [20, 0, -20, -40], ["A", "B", "C"], [""], ["Trial t", "Trial t+1"]),
    10: ("S9", [70, 60, 50, 40, 30, 20, 10, 0], ["A", "B", "C"], ["AC", "PPC"], ["State 1", "All State"]),
    12: ("S11", [70, 60, 50, 40, 30, 20, 10, 0], ["A", "B", "C", "D"], ["AC", "PPC"], ["State 1", "All State"]),
}
COLOURS = {(0.89, 0.13, 0.09): "red", (0.23, 0.28, 0.6): "blue", (0.21, 0.66, 0.88): "light blue",
           (0.53, 0.52, 0.52): "grey"}


def centre(r):
    return (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2


def read_page(page):
    """Dots, larger mean markers, short horizontal lines (ticks, caps) and bars, in drawing order."""
    dots, big, hlines, bars = [], [], [], []
    for order, d in enumerate(page.get_drawings()):
        ops = "".join(it[0] for it in d["items"])
        r = d["rect"]
        fill = tuple(round(float(v), 2) for v in (d.get("fill") or ()))
        if d["type"] == "fs" and ops in ("cccccccc", "llllllllll") and abs(r.width - r.height) < (1.0 if ops[0] == "l" else 0.3):
            if ops[0] == "l":   # star: the centre is the mean of its 10 vertices, not of its bounding box
                x = float(np.mean([it[1].x for it in d["items"]]))
                y = float(np.mean([it[1].y for it in d["items"]]))
            else:
                x, y = centre(r)
            item = {"order": order, "x": x, "y": y, "fill": fill, "shape": "star" if ops[0] == "l" else "circle"}
            if 2.5 < r.width < 4.5:
                dots.append(item)
            elif 4.5 <= r.width < 12:
                big.append(item)
        elif ops == "l" and r.height == 0 and 1 < r.width < 8:
            hlines.append({"x0": r.x0, "x1": r.x1, "y": r.y0, "fill": fill})
        elif ops == "re" and d["type"] == "f" and fill == (0.21, 0.66, 0.88) and 30 < r.width < 45:
            bars.append({"x0": r.x0, "x1": r.x1, "y0": r.y0, "y1": r.y1})
    return dots, big, hlines, bars


def axes_of(hlines, labels):
    """y axes: the tick marks (width < 3 pt) that share an x position and have len(labels) ticks per row."""
    by_x = defaultdict(list)
    for h in hlines:
        if h["x1"] - h["x0"] < 2.9:
            by_x[round(h["x0"], 1)].append(h["y"])
    axes = []
    for x, ys in sorted(by_x.items()):
        ys = sorted(set(round(y, 3) for y in ys))
        for k in range(0, len(ys), len(labels)):
            chunk = ys[k:k + len(labels)]
            if len(chunk) == len(labels) and np.ptp(np.diff(chunk)) < 0.01:
                axes.append({"x": x, "ticks": chunk})
    return axes


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the supplementary PDF there first")
    doc = fitz.open(str(PDF))
    out_rows, axes_rows, mark_rows = [], [], []
    for pno, (fig, labels, letters, rows, cats) in FIGURES.items():
        page = doc[pno - 1]
        dots, big, hlines, bars = read_page(page)
        axes = axes_of(hlines, labels)
        tops = sorted(set(a["ticks"][0] for a in axes))
        for a in axes:
            a["row"] = rows[tops.index(a["ticks"][0])]
            same = sorted(b["x"] for b in axes if b["ticks"][0] == a["ticks"][0])
            a["panel"] = letters[same.index(a["x"])]
            y, v = np.array(a["ticks"]), np.array(labels, float)
            a["b"], a["a"] = np.polyfit(y, v, 1)
            print(f"Figure {fig}{a['panel']} {a['row'] or ''}: {len(y)} ticks, value = {a['a']:.5f} + "
                  f"{a['b']:.7f} * y, largest tick residual {np.abs(a['a'] + a['b'] * y - v).max():.6f}")
            for yy, vv in zip(y, v):
                axes_rows.append({"figure": fig, "panel": a["panel"], "row": a["row"], "tick_y_pt": f"{yy:.3f}",
                                  "tick_label": f"{vv:g}"})

        def axis_for(x, y):
            cand = [a for a in axes if a["x"] < x and a["ticks"][0] - 15 < y < a["ticks"][-1] + 15]
            return max(cand, key=lambda a: a["x"]) if cand else None

        # groups: panel x colour, then the two x categories split at the largest gap in x
        by = defaultdict(list)
        for d in dots:
            a = axis_for(d["x"], d["y"])
            by[(id(a), d["fill"])].append(d)
        groups = []
        for (aid, fill), ds in by.items():
            a = next(a for a in axes if id(a) == aid)
            if fig == "S2":   # both groups share one panel; the category is the marker (circle / star)
                for cat, shape in zip(cats, ("circle", "star")):
                    if any(d["shape"] == shape for d in ds):
                        groups.append((a, cat, [d for d in ds if d["shape"] == shape]))
                continue
            xs = sorted(d["x"] for d in ds)
            cut = xs[int(np.argmax(np.diff(xs)))] + 0.01
            groups.append((a, cats[0], [d for d in ds if d["x"] < cut]))
            groups.append((a, cats[1], [d for d in ds if d["x"] >= cut]))
        for a, cat, ds in groups:
            ds.sort(key=lambda d: d["order"])
            xc = float(np.mean([d["x"] for d in ds]))
            for i, d in enumerate(ds, 1):
                out_rows.append({"figure": fig, "panel": a["panel"], "row": a["row"], "group": cat, "dot": i,
                                 "colour": COLOURS.get(d["fill"], str(d["fill"])), "x_pt": f"{d['x']:.3f}",
                                 "y_pt": f"{d['y']:.4f}", "value": f"{a['a'] + a['b'] * d['y']:.5f}"})
            # the group's other marks: mean marker, error-bar caps and bar, nearest to the group centre
            def val(y):
                return f"{a['a'] + a['b'] * y:.4f}"
            base = {"figure": fig, "panel": a["panel"], "row": a["row"], "group": cat}
            for m in big:
                if axis_for(m["x"], m["y"]) is a and abs(m["x"] - xc) < 12 and (fig != "S2" or
                                                                               m["shape"] == ds[0]["shape"]):
                    if m["fill"] == ds[0]["fill"] or fig == "S2":
                        mark_rows.append({**base, "mark": "mean marker", "y_pt": f"{m['y']:.4f}", "value": val(m["y"])})
            caps = sorted(h["y"] for h in hlines if h["x1"] - h["x0"] >= 2.9 and abs((h["x0"] + h["x1"]) / 2 - xc) < 12
                          and axis_for((h["x0"] + h["x1"]) / 2, h["y"]) is a)
            if fig in ("S2", "S9", "S11"):
                caps = [y for y in caps if any(h["y"] == y and h["fill"] == ds[0]["fill"] for h in hlines)]
            if len(caps) == 2:
                mark_rows.append({**base, "mark": "error bar top", "y_pt": f"{caps[0]:.4f}", "value": val(caps[0])})
                mark_rows.append({**base, "mark": "error bar bottom", "y_pt": f"{caps[1]:.4f}", "value": val(caps[1])})
            for b in bars:
                if b["x0"] < xc < b["x1"]:
                    zero = a["ticks"][labels.index(0)]
                    end = b["y1"] if abs(b["y0"] - zero) < 0.01 else b["y0"]
                    mark_rows.append({**base, "mark": "bar end", "y_pt": f"{end:.4f}", "value": val(end)})
    for name, rows_, path in (("dots", out_rows, OUT), ("ticks", axes_rows, AXES), ("marks", mark_rows, MARKS)):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_[0]))
            w.writeheader()
            w.writerows(rows_)
        print(f"wrote {path.name}: {len(rows_)} {name}")
    n = defaultdict(int)
    for r in out_rows:
        n[r["figure"]] += 1
    print("dots per figure: " + ", ".join(f"Figure {k} {v}" for k, v in n.items()))


if __name__ == "__main__":
    main()
