# Reproducing data in "Parietal cortex is causally required for state-dependent decisions" with a random number generator

**Summary**

- All 312 plotted dots in Supplementary Figures S2C, S3, S9 and S11 equal seeded NumPy normal draws, to within 0.0004 axis units (0.01 pt is the tolerance). There are 36 groups of dots.
- Each group is `normal(mean, sem * sqrt(n), n)` with a one-decimal mean and SEM (in S2C the second number is the SD). Figures S2C and S3 use `np.random.seed(42)`, Figures S9 and S11 use `np.random.default_rng(42)`, and each figure draws its groups from a fresh seed: panel by panel in S2C and S3, and in S9 and S11 by region and state, then panel.
- The paper presents the dots as per-session task accuracies (S2C, S3) and per-dataset encoding-model β weights (S9, S11), and tests them statistically. It does not say they were generated.
- The main text's Figure S2 statistics, "71.6% ± 9.3%" and "73.2%", are the generator's constants. The bars and error bars of Figure S3 equal the generator's mean and SEM, not those of the dots drawn on them. The 14 p-values printed in Figures S9 and S11 equal paired Wilcoxon tests of the dots, although the captions name the Mann-Whitney U test.

## Paper

Akhil C. Bandi, John P. McCann, Rachel M. Carpenter, Mason J. Lower, Jordyn N. Long, Caroline A. Runyan. "Parietal cortex is causally required for state-dependent decisions". *Cell Reports* 44(12), 116672 (2025). DOI: [10.1016/j.celrep.2025.116672](https://doi.org/10.1016/j.celrep.2025.116672). Europe PMC: [PMC12812442](https://europepmc.org/article/PMC/PMC12812442).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** They are the dots of four figures in the Supplementary Material PDF, `NIHMS2131471-supplement-Supplementary_Material.pdf`. You can get it from the article's Europe PMC page ([PMC12812442](https://europepmc.org/article/PMC/PMC12812442), "Supplementary Material") or from the PMC Open Access bucket: `https://pmc-oa-opendata.s3.amazonaws.com/PMC12812442.1/NIHMS2131471-supplement-Supplementary_Material.pdf`. The figures are:
   - Figure S2C on page 3 (Accuracy (%), No Opto and Opto, 15 dots each);
   - Figure S3A-C on page 4 (Δ Accuracy (%), Trial t and Trial t+1, 12 dots each);
   - Figure S9A-C on page 10 and Figure S11A-D on page 12 (total abs(β weight), State 1 and All State; 7 dots per AC group, 8 per PPC group).

   The dots are vector shapes. `Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots.csv` in this repository holds each dot's PDF coordinates and its value read off the y axis, as written by `python extract_figure_points.py`, which reads them from the PDF saved in `sources/`.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots.git
   cd Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`) and its `default_rng` (PCG64). NumPy keeps both streams stable across versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Figure S2C (np.random.seed(42), normal): 30 of 30 dots reproduced; largest |published - generated| 0.00011 (tolerance 0.00624 axis units = 0.01 pt)
   Figure S3 (np.random.seed(42), normal): 72 of 72 dots reproduced; largest |published - generated| 0.00033 (tolerance 0.00818 axis units = 0.01 pt)
   Figure S9 (default_rng(42), normal): 90 of 90 dots reproduced; largest |published - generated| 0.00014 (tolerance 0.00578 axis units = 0.01 pt)
   Figure S11 (default_rng(42), normal): 120 of 120 dots reproduced; largest |published - generated| 0.00024 (tolerance 0.00578 axis units = 0.01 pt)

   312 of 312 plotted dots reproduced within 0.01 pt.
   ```
   Success looks like this: the last line reads `312 of 312`, and the exit status is 0. It also writes `compare.csv`, which lists the published value, the generated value and their difference for every dot.
5. **Check it by hand, without this repository's code.** Paste this into Python:
   ```python
   import numpy as np
   np.random.seed(42)                            # Figure S2C
   no_opto = np.random.normal(71.6, 9.3, 15)     # No Opto, 15 sessions
   print(np.round(no_opto[:4], 3))
   rng = np.random.default_rng(42)               # Figure S9
   ac_sound_state1 = rng.normal(36.4, 7.2 * np.sqrt(7), 7)
   print(np.round(ac_sound_state1[:3], 3))
   ```
   It prints `[76.219 70.314 77.624 85.764]` and `[42.205 16.589 50.696]`. These equal the first dots the PDF draws in each group, read off the y axis:

   | dot | printed by the snippet | value in the PDF |
   |---|---|---|
   | Figure S2C, No Opto, dot 1 | 76.219 | 76.219 |
   | Figure S2C, No Opto, dot 2 | 70.314 | 70.314 |
   | Figure S2C, No Opto, dot 4 | 85.764 | 85.764 |
   | Figure S9A AC, State 1, dot 1 | 42.205 | 42.205 |
   | Figure S9A AC, State 1, dot 3 | 50.696 | 50.696 |

## Dataset

Each dot is one recording session (S2C, S3) or one imaging dataset (S9, S11). The paper says:

- Results: "When identical illumination patterns were applied to control animals not injected with stGtACR2, task performance was not impacted (control no-opto mean, 71.6% ± 9.3%; control opto mean, 73.2% ± 8.1%; p = 0.48, Wilcoxon signed-rank test; N = 3 mice, n = 15 total sessions; Figure S2)."
- Figure S2C caption (supplement): "Effect of control LED activation of PPC on task accuracy (n=3 mice, 15 total sessions, No opto mean = 71.3 ± 4.2, Opto mean = 70.6 ± 3.1, p= 0.48, Wilcoxon signed rank test)." Each Figure S3 panel is labelled "n=2 mice (10 total sessions)".
- Results: "(state 1 model mean, 15.16 ± 0.64; all-state model mean, 22.31 ± 1.36; p = 0.016; Mann-Whitney U Test; Figure S9A, bottom)" and "(PPC—state 1 model mean, 16.83 ± 1.19; all-state mean, 8.80 ± 1.13, p = 0.008, Mann-Whitney U test; Figure S11D)".
- Figure S9 caption (supplement): "(AC: 7 datasets, 329 neurons; PPC: 8 datasets, 4254 neurons, Mann-Whitney U-test)".
- Data and code availability: "All original code has been deposited at https://doi.org/10.5281/zenodo.17478824". The Methods mention one random step, in the encoding-model fits: "This train and test procedure was repeated ten times, with random subsamples of the data included in train and test segments." The paper mentions no simulated or generated values.

## Finding

The complete program:

```python
import numpy as np

# Figure S2C: task accuracy (%) per session, 15 sessions; second number is the SD
np.random.seed(42)
s2c_no_opto = np.random.normal(71.6, 9.3, 15)        # draws 0-14
s2c_opto = np.random.normal(73.2, 8.2, 15)           # draws 15-29

# Figure S3: change in accuracy (%), 12 dots per bar; (panel, group, mean, SEM)
np.random.seed(42)
n = 12
s3 = {}
for panel, group, mean, sem in [("A", "Trial t", -1.1, 0.3), ("A", "Trial t+1", -0.2, 0.8),
                                ("B", "Trial t", -18.6, 3.7), ("B", "Trial t+1", -1.2, 1.1),
                                ("C", "Trial t", 0.1, 0.5), ("C", "Trial t+1", -9.8, 3.9)]:
    s3[panel, group] = np.random.normal(mean, sem * np.sqrt(n), n)    # draws 0-71 in this order

# Figure S9 (panels A-C) and Figure S11 (panels A-D): total abs(beta weight) per dataset.
# Order of draws: AC State 1 for every panel, AC All State, PPC State 1, PPC All State.
# (mean, SEM) per panel; 7 AC datasets, 8 PPC datasets.
s9_params = {("AC", "State 1"): [(36.4, 7.2), (8.3, 1.8), (6.9, 1.6)],
             ("AC", "All State"): [(34.2, 6.8), (8.1, 2.2), (7.2, 2.3)],
             ("PPC", "State 1"): [(14.3, 1.4), (11.6, 0.8), (9.9, 0.6)],
             ("PPC", "All State"): [(24.2, 1.8), (12.6, 1.4), (13.6, 1.9)]}
s11_params = {("AC", "State 1"): [(34.4, 4.2), (6.8, 1.4), (7.3, 1.4), (6.8, 0.9)],
              ("AC", "All State"): [(35.2, 3.8), (8.2, 2.0), (7.9, 1.6), (7.6, 1.3)],
              ("PPC", "State 1"): [(11.8, 1.1), (13.6, 1.1), (10.4, 0.4), (18.4, 2.1)],
              ("PPC", "All State"): [(19.7, 1.4), (14.3, 1.8), (13.6, 1.9), (9.2, 1.3)]}
dots = {}
for figure, params in [("S9", s9_params), ("S11", s11_params)]:
    rng = np.random.default_rng(42)
    for (area, state), groups in params.items():
        n = 7 if area == "AC" else 8
        for panel, (mean, sem) in zip("ABCD", groups):
            dots[figure, panel, area, state] = rng.normal(mean, sem * np.sqrt(n), n)
```

- **Distributions.** Every group is normal. In Figures S3, S9 and S11 the SD is a one-decimal SEM times √n (12, 7 or 8). In Figure S2C it is 9.3 and 8.2.
- **Stream positions.** One stream per figure, with the groups drawn one after another: S2C uses draws 0-29 and S3 uses draws 0-71 of `np.random.seed(42)`; S9 uses draws 0-89 and S11 draws 0-119 of `default_rng(42)`. No draw is skipped.
- **Derived values.** No dot is derived. The mean markers, error bars and printed labels of S2C, S9 and S11 are the mean ± SEM of the drawn dots. The bars and error bars of S3 are the constants themselves (see observations).
- The paper does not say these values were simulated.

How to run and check it: see "How to reproduce" above.

## Published vs generated values

Values are in the figure's y-axis units (Accuracy %, Δ Accuracy %, total abs(β weight)). "Published" is the dot's centre read off the y axis using the panel's tick marks. The screen's kit in `rngdetect_replay_kit/` reports "0 of 95" because it requires agreement to about 4e-08 pt in page coordinates, which is finer than the PDF stores them. Its blocks fit to within 0.0001 pt, and `replay.py` uses 0.01 pt.

| Figure | panel | group | dot | stream position | published (axis units) | generated | diff |
|---|---|---|---|---|---|---|---|
| S2 | C | No Opto | 1 | 0 | 76.2194 | 76.2194 | -2.16e-05 |
| S2 | C | No Opto | 2 | 1 | 70.3141 | 70.3141 | -2.20e-05 |
| | | | | | (26 more rows in `compare.csv`) | | |
| S2 | C | Opto | 14 | 28 | 68.2747 | 68.2748 | -6.27e-05 |
| S2 | C | Opto | 15 | 29 | 70.8080 | 70.8081 | -6.13e-05 |
| S3 | A | Trial t | 1 | 0 | -0.5835 | -0.5838 | 2.80e-04 |
| S3 | A | Trial t | 2 | 1 | -1.2435 | -1.2437 | 2.18e-04 |
| | | | | | (68 more rows in `compare.csv`) | | |
| S3 | C | Trial t+1 | 11 | 70 | -4.9173 | -4.9175 | 2.07e-04 |
| S3 | C | Trial t+1 | 12 | 71 | 10.9792 | 10.9789 | 2.82e-04 |
| S9 | A AC | State 1 | 1 | 0 | 42.2046 | 42.2047 | -5.04e-05 |
| S9 | A AC | State 1 | 2 | 1 | 16.5888 | 16.5889 | -1.07e-04 |
| | | | | | (86 more rows in `compare.csv`) | | |
| S9 | C PPC | All State | 7 | 88 | 16.1835 | 16.1835 | -1.81e-05 |
| S9 | C PPC | All State | 8 | 89 | 15.9996 | 15.9997 | -5.37e-05 |
| S11 | A AC | State 1 | 1 | 0 | 37.7859 | 37.7861 | -1.34e-04 |
| S11 | A AC | State 1 | 2 | 1 | 22.8434 | 22.8435 | -1.45e-04 |
| | | | | | (116 more rows in `compare.csv`) | | |
| S11 | D PPC | All State | 7 | 118 | 15.0896 | 15.0897 | -6.93e-05 |
| S11 | D PPC | All State | 8 | 119 | 8.3199 | 8.3199 | -3.01e-05 |

## Figure overlays

The article is licensed CC BY-NC-ND, so these images contain no pixels of the published figures. Each panel is redrawn from the coordinates read out of the PDF: dots in their own colours, mean markers, error bars and bars. The top half is the redraw with nothing added. In the bottom half, a red ring marks a dot the generator reproduces, a black `+` marks the generated value, and a grey ring would mark a dot that is not reproduced (there are none).

![Figure S2: 30 of 30 points reproduced](overlays/figure_S2_overlay.png)
Figure S2C of Bandi et al. 2025 (CC BY-NC-ND 4.0), redrawn from its dot coordinates, with markers added.

![Figure S3: 72 of 72 points reproduced](overlays/figure_S3_overlay.png)
Figure S3 of Bandi et al. 2025 (CC BY-NC-ND 4.0), redrawn from its dot coordinates, with markers added.

![Figure S9: 90 of 90 points reproduced](overlays/figure_S9_overlay.png)
Figure S9 of Bandi et al. 2025 (CC BY-NC-ND 4.0), redrawn from its dot coordinates, with markers added.

![Figure S11: 120 of 120 points reproduced](overlays/figure_S11_overlay.png)
Figure S11 of Bandi et al. 2025 (CC BY-NC-ND 4.0), redrawn from its dot coordinates, with markers added.

## Blocks by seed

Two NumPy generators are used, both with seed 42. The legacy `RandomState` is restarted for each of two figures, and `default_rng` is restarted for each of two more.

| seed | generator | figure | groups | dots | draws used |
|---|---|---|---|---|---|
| 42 | `np.random.seed(42)` (legacy) | Figure S2C | 2 | 30 | 0-29 |
| 42 | `np.random.seed(42)` (legacy) | Figure S3 | 6 | 72 | 0-71 |
| 42 | `np.random.default_rng(42)` | Figure S9 | 12 | 90 | 0-89 |
| 42 | `np.random.default_rng(42)` | Figure S11 | 16 | 120 | 0-119 |
| **total** | | | 36 | 312 | |

Because the seed is restarted, S2C and S3 share their first 30 standard-normal draws, and so do S9 and S11 for their first 90. The groups differ only in the mean and SD applied to the draws. No draw is skipped within a figure.

## Supporting observations

`python checks.py` prints these with their numbers:

1. **Figure S2C.** The generator constants 71.6 and 9.3 are the main text's "71.6% ± 9.3%", and 73.2 is its Opto mean (the text gives ± 8.1; the generator's SD is 8.2). The dots themselves have mean ± SD 71.70 ± 9.25 and 70.03 ± 6.38, and the mean markers and error bars show these values. The supplement caption's "71.3 ± 4.2" and "70.6 ± 3.1" match neither. A Wilcoxon signed-rank test on the 15 dot pairs gives p = 0.489; the printed value is "p = 0.48".
2. **Figure S3.** Each bar's end and half error bar equal the generator's mean and SEM (for example −18.60 ± 3.70 for B, Trial t). They are not the mean and SEM of the 12 dots on the bar (−21.08 ± 3.32). The caption's values equal the bars except for A, Trial t (caption ± 0.8, bar ± 0.30) and C, Trial t (caption mean 1.1, bar 0.10). Each bar has 12 dots, while the panels say "10 total sessions". Wilcoxon tests of the dots against 0 give p = 0.001 to 0.470; none equals a printed p-value.
3. **Figures S9 and S11.** All 56 printed label numbers (mean and ± SEM above each group) equal the dots' own mean and SEM. So do the 28 mean markers and their error bars. The generator constants differ (S9A AC State 1 is drawn with mean 36.4 and labelled 30.50 ± 8.03). All 14 printed p-values equal a paired Wilcoxon signed-rank test of the two groups' dots, paired in drawing order. A Mann-Whitney U test, which the captions name, gives other values (S9A PPC 0.000 against the printed 0.016).
4. **Fit.** Each of the 36 groups, fitted freely as mean + sd × z, gives back the one-decimal constants in the program above to within 0.0003.
5. **Control.** Running the same recipe with every other seed from 0 to 999 reproduces at most 6 of the 312 dots (seed 589).
6. **A negative value.** One dot of Figure S9A (AC, State 1) is at −0.77 on the "total abs(β weight)" axis, a sum of absolute values. It is drawn just below the x axis. Its generated value is −0.77 as well.

## Earlier version

The bioRxiv preprint (10.1101/2024.05.23.595581, version 2) has the same Figures S2C, S3, S9 and S11. A repository for the preprint (see Related reproductions) reproduces them with the same seeds, stream positions and constants as the program above, together with 101 dots in its main Figures 2, 3 and 5. There is one difference. For S2C Opto, that repository fitted a mean of 73.3291 because it read the star markers at their bounding-box centre. Read at the star's centre (the mean of its 10 vertices), as `extract_figure_points.py` does, the mean is 73.2, the main text's value.

## Code deposit

The deposit named in the paper (Zenodo 10.5281/zenodo.17478824, "Code for Bandi et al 2025 (Accepted)") is not redistributed here. Its `functions_for_making_plots.py` contains a function that seeds the legacy generator with 42 and pads a group with normal draws:

```
np.random.seed(42)
...
additional_data1 = np.random.normal(mean_data1, std_data1, 10 - len(data1))
```

Its `Figure 3.ipynb` calls this function before the Mann-Whitney U tests on β weights. The deposit holds no code that draws the dots of Figures S2C, S3, S9 or S11, so the program above is not the authors' code. Its stored outputs give other group means (for example "Sound Predictors : [37.373726, 34.173725]" for AC).

## Not explained

- Where the one-decimal constants of Figures S3, S9 and S11 come from. Some equal numbers printed in the paper (S2C, most of the S3 caption). We found none of the S9 and S11 constants printed as a β-weight value in the article or the supplement.
- Why S3 has 12 dots per bar when its panels say "10 total sessions", and why the S2C caption's means and SDs differ from the main text's.
- The x positions (horizontal spread) of the dots were not examined.

## Open checks

- The main-article figures in this author-manuscript version are raster images and were not screened. In the preprint, Figures 2C, 2F, 3C and 5B-E are reproduced by the same recipe. The published Figures 1-5 (Cell Reports version) should be compared with them.
- The other dot-like marks in the supplement (Figures S4, S6 and S10, five to eight group means each) were not tested beyond the screen.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

- [bioRxiv-2025-PMC11142168-10.1101--2024.05.23.595581-parietal-cortex-figure-dots](https://github.com/Metascience-Observatory-Reproductions/bioRxiv-2025-PMC11142168-10.1101--2024.05.23.595581-parietal-cortex-figure-dots): Bandi AC, McCann JP, Carpenter RM, Lower MJ, Long JN, Runyan CA. "Parietal cortex is causally required for state-dependent decisions". bioRxiv preprint 10.1101/2024.05.23.595581 (2025). All six authors are shared. It is the preprint of this article; it reproduces the same supplementary figures with the same constants, plus 101 dots of its main Figures 2, 3 and 5.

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
| F1B1 | NIHMS2131471-supplement-Supplementary_Material.pdf | `rng = np.random.default_rng(42)`, then `425.68938275611913 + -8.805496809055967 * rng.standard_normal(74)` | — | 66–73 | 0 of 6 |
| F1B2 | NIHMS2131471-supplement-Supplementary_Material.pdf | `rng = np.random.default_rng(42)`, then `442.8120190564047 + -6.848656037132574 * rng.standard_normal(50)` | — | 42–49 | 0 of 8 |
| F2B1 | NIHMS2131471-supplement-Supplementary_Material.pdf | `rng = np.random.default_rng(42)`, then `453.1168275258145 + -6.359520969327274 * rng.standard_normal(120)` | — | 112–119 | 0 of 7 |
| F3B1 | NIHMS2131471-supplement-Supplementary_Material.pdf | `np.random.seed(42)`, then `332.96538631669154 + -14.907012814443105 * np.random.standard_normal(15)` | — | 0–14 | 0 of 14 |
| F3B2 | NIHMS2131471-supplement-Supplementary_Material.pdf | `np.random.seed(42)`, then `330.1938055500439 + -13.1438322772314 * np.random.standard_normal(30)` | — | 15–29 | 0 of 14 |
| F4B1 | NIHMS2131471-supplement-Supplementary_Material.pdf | `np.random.seed(42)`, then `368.08315636210955 + -15.661379738199585 * np.random.standard_normal(36)` | — | 24–35 | 0 of 12 |
| F4B2 | NIHMS2131471-supplement-Supplementary_Material.pdf | `np.random.seed(42)`, then `346.8219637672443 + -4.656072982380189 * np.random.standard_normal(48)` | — | 36–47 | 0 of 12 |
| F4B3 | NIHMS2131471-supplement-Supplementary_Material.pdf | `np.random.seed(42)`, then `345.23347372689847 + -2.116387688613793 * np.random.standard_normal(60)` | — | 48–59 | 0 of 11 |
| F4B4 | NIHMS2131471-supplement-Supplementary_Material.pdf | `np.random.seed(42)`, then `357.3303644721197 + -16.50794779467763 * np.random.standard_normal(72)` | — | 60–71 | 0 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Cell-Reports-2025-PMC12812442-10.1016--j.celrep.2025.116672-parietal-plotted-dots.csv` | the 312 plotted dots: figure, panel, group, PDF coordinates, y-axis value |
| `axes.csv` | y-axis tick positions and labels of every panel |
| `figure_marks.csv` | mean markers, error-bar ends and bar ends, in axis units |
| `extract_figure_points.py` | reads the three CSV files above out of the supplementary PDF |
| `replay.py` | regenerates every dot and writes `compare.csv` |
| `compare.csv` | published, generated and diff for each dot |
| `checks.py` | supporting observations 1-6 |
| `make_overlays.py`, `overlays/` | the figure redraws with markers |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgments). "This work was supported by the NIH Predoctoral Training Grant in Basic Neuroscience T32NS126122-02, Pew Biomedical Scholars Program, the Searle Scholars Program, the Klingenstein-Simons Fellowship Award in Neuroscience, and NIH grants NIMH DP2MH122404 and NINDS R01NS121913."
