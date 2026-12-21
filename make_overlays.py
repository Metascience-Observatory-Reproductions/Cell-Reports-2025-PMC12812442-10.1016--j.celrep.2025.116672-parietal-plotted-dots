"""Draw, for each figure, which plotted dots the generator reproduces.

Reads <name>.csv, axes.csv and figure_marks.csv (extract_figure_points.py) and compare.csv
(replay.py). The article is CC BY-NC-ND, so the committed images contain no pixels of the
published figure: overlays/figure_<N>_overlay.png redraws each panel from the coordinates read
out of the PDF (dots in their own colours and shapes, mean markers, error bars, bars, y ticks).
  top:    the panel redrawn as read from the PDF, nothing added;
  bottom: the same, with a red ring around every dot replay.py reproduces, a black + at the
          generated value (same x, y from the generated value through the tick calibration),
          a grey ring around any dot not reproduced, and the stream positions and constants
          of each group.
If sources/NIHMS2131471-supplement-Supplementary_Material.pdf is present, the same markers are
also drawn on the published page crop, for local checking only, in
sources/overlays_local/figure_<N>_published_overlay.png (not committed).

Run:  python make_overlays.py   (after python replay.py)
"""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
NAME = "Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots"
PDF = HERE / "sources" / "NIHMS2131471-supplement-Supplementary_Material.pdf"
PX_PER_PT = 6
# figure -> PDF page, crop (x0, y0, x1, y1 in pt), generator call shown in the title
FIGS = {
    "S2": (3, (330, 268, 540, 412), "np.random.seed(42); np.random.normal()"),
    "S3": (4, (88, 296, 524, 408), "np.random.seed(42); np.random.normal()"),
    "S9": (10, (92, 196, 522, 482), "np.random.default_rng(42).normal()"),
    "S11": (12, (22, 196, 596, 484), "np.random.default_rng(42).normal()"),
}
COL = {"grey": "#878584", "light blue": "#36a9e1", "red": "#e3221a", "blue": "#3a4699"}
# the generator constants of each group, as in replay.py, for the labels
CONST = {}


def read():
    dots = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
    comp = {(r["figure"], r["panel"], r["row"], r["group"], r["dot"]): r
            for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    ticks = defaultdict(list)
    for r in csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")):
        ticks[r["figure"], r["panel"], r["row"]].append((float(r["tick_y_pt"]), float(r["tick_label"])))
    marks = defaultdict(dict)
    for r in csv.DictReader(open(HERE / "figure_marks.csv", encoding="utf-8")):
        marks[r["figure"], r["panel"], r["row"], r["group"]][r["mark"]] = float(r["y_pt"])
    return dots, comp, ticks, marks


def constants():
    """Mean and SD of each group from replay.py's own generate(), via the fit of its output."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("replay", HERE / "replay.py")
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    legacy = np.random.RandomState(42).standard_normal(200)
    pcg = np.random.default_rng(42).standard_normal(200)
    for k, (start, g) in replay.generate().items():
        z = (legacy if k[0] in ("S2", "S3") else pcg)[start:start + len(g)]
        sd, mean = np.polyfit(z, g, 1)
        CONST[k] = (start, start + len(g) - 1, mean, sd)
    return replay


def redraw(ax, fig, dots, ticks, marks):
    """The panel as read from the PDF: y ticks and axis, bars, error bars, mean markers, dots."""
    for (f, panel, row), tk in ticks.items():
        if f != fig:
            continue
        ys = [t[0] for t in tk]
        xs = [float(d["x_pt"]) for d in dots if d["figure"] == f and d["panel"] == panel and d["row"] == row]
        x_axis = min(xs) - 22
        ax.plot([x_axis, x_axis], [min(ys), max(ys)], color="k", lw=0.6)
        for y, lab in tk:
            ax.plot([x_axis - 2, x_axis], [y, y], color="k", lw=0.6)
            ax.text(x_axis - 3, y, f"{lab:g}", ha="right", va="center", fontsize=4)
        ax.text(x_axis, min(ys) - 4, f"{fig}{panel} {row}", fontsize=5, ha="left")
    for (f, panel, row, group), m in marks.items():
        if f != fig:
            continue
        gx = [float(d["x_pt"]) for d in dots if (d["figure"], d["panel"], d["row"], d["group"]) == (f, panel, row, group)]
        xc = float(np.mean(gx))
        colour = COL[next(d["colour"] for d in dots if (d["figure"], d["panel"], d["row"], d["group"]) == (f, panel, row, group))]
        if "bar end" in m:
            zero = [t[0] for t in ticks[f, panel, row] if t[1] == 0][0]
            ax.fill_between([xc - 19, xc + 19], zero, m["bar end"], color=colour, alpha=0.6, lw=0)
        if "error bar top" in m:
            ax.plot([xc, xc], [m["error bar top"], m["error bar bottom"]], color="k" if f == "S3" else colour, lw=0.8)
        if "mean marker" in m:
            ax.plot([xc], [m["mean marker"]], "o", ms=4, color=colour)
        ax.text(xc, max(t[0] for t in ticks[f, panel, row]) + 8, group, ha="center", fontsize=4)
    for d in dots:
        if d["figure"] != fig:
            continue
        shape = "*" if (fig == "S2" and d["group"] == "Opto") else "o"
        ax.plot(float(d["x_pt"]), float(d["y_pt"]), shape, ms=2.2, color=COL[d["colour"]], mec="none", alpha=0.85)


def markers(ax, fig, dots, comp, ticks, replay):
    """Red ring: reproduced; black +: generated value; grey ring: not reproduced; group labels."""
    tol = replay.TOL_PT / replay.PT_PER_UNIT[fig]
    n_ok = n = 0
    worst = 0.0
    groups = defaultdict(list)
    for d in dots:
        if d["figure"] != fig:
            continue
        key = (d["figure"], d["panel"], d["row"], d["group"])
        c = comp[key + (d["dot"],)]
        tk = ticks[d["figure"], d["panel"], d["row"]]
        b, a = np.polyfit([t[0] for t in tk], [t[1] for t in tk], 1)   # value = a + b * y_pt
        x, y = float(d["x_pt"]), float(d["y_pt"])
        g = float(c["generated"])
        diff = float(c["published"]) - g
        ok = abs(diff) <= tol
        n += 1
        n_ok += ok
        worst = max(worst, abs(diff))
        ax.plot(x, y, "o", ms=4.2, mfc="none", mec="red" if ok else "grey", mew=0.5)
        if ok:
            ax.plot(x, (g - a) / b, "+", ms=2.6, color="black", mew=0.4)
        groups[key].append((x, y))
    for key, pts in groups.items():
        s, e, mean, sd = CONST[key]
        xs = [p[0] for p in pts]
        tk = ticks[key[0], key[1], key[2]]
        if key[0] in ("S9", "S11"):   # inside the panel, below the 70 tick (empty there)
            ylab = min(t[0] for t in tk) + 4
        else:                          # below the x-axis category names
            ylab = max(t[0] for t in tk) + (20 if key[0] == "S2" else 13)
        ax.text(float(np.mean(xs)), ylab, f"draws {s}-{e}\n{mean:.1f} + {sd:.2f} z", ha="center",
                va="top", fontsize=3.4, color="darkred")
    return n_ok, n, worst


def legend(ax, worst):
    ax.plot([], [], "o", mfc="none", mec="red", ms=4, label="dot reproduced by the generator")
    ax.plot([], [], "+", color="black", ms=4, label="generated value")
    ax.plot([], [], "o", mfc="none", mec="grey", ms=4, label="dot not reproduced")
    ax.legend(loc="upper right", fontsize=4.5, frameon=True,
              title=f"largest |published - generated| = {worst:.5f}", title_fontsize=4.5)


def main():
    replay = constants()
    dots, comp, ticks, marks = read()
    (HERE / "overlays").mkdir(exist_ok=True)
    for fig, (page, (x0, y0, x1, y1), call) in FIGS.items():
        w, h = (x1 - x0) / 72, (y1 - y0 + 30) / 72
        for local in (False, True):
            if local and not PDF.exists():
                continue
            f, axs = plt.subplots(2, 1, figsize=(w * 1.6, 2 * h * 1.6), dpi=PX_PER_PT * 72 / 1.6)
            for k, ax in enumerate(axs):
                if local:
                    import fitz
                    pix = fitz.open(str(PDF))[page - 1].get_pixmap(dpi=PX_PER_PT * 72,
                                                                  clip=fitz.Rect(x0, y0, x1, y1 + 30))
                    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
                    ax.imshow(img[:, :, :3], extent=(x0, x1, y1 + 30, y0))
                else:
                    redraw(ax, fig, dots, ticks, marks)
                ax.set_xlim(x0, x1)
                ax.set_ylim(y1 + 30, y0)
                ax.set_aspect("equal")
                ax.axis("off")
            n_ok, n, worst = markers(axs[1], fig, dots, comp, ticks, replay)
            legend(axs[1], worst)
            what = "published page crop" if local else "redrawn from the dot coordinates in the PDF"
            axs[0].set_title(f"Figure {fig}{'C' if fig == 'S2' else ''}, {what}", fontsize=6)
            axs[1].set_title(f"Figure {fig}: {n_ok} of {n} dots reproduced by {call}", fontsize=6)
            f.tight_layout()
            if local:
                out = HERE / "sources" / "overlays_local" / f"figure_{fig}_published_overlay.png"
                out.parent.mkdir(exist_ok=True)
            else:
                out = HERE / "overlays" / f"figure_{fig}_overlay.png"
            f.savefig(out)
            plt.close(f)
            print(f"wrote {out.relative_to(HERE)}: {n_ok} of {n} dots reproduced")


if __name__ == "__main__":
    main()
