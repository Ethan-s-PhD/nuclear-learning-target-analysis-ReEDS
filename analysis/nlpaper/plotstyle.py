"""The plot style of the analysis: the formatting standard (2026-08-17).

Every plotting notebook imports this module and applies it in its setup cell
(``nlpaper.setup()`` calls ``apply()``). This file is the only source of the
figure formatting. Style blocks inside single notebooks are not allowed.

How to import from a notebook::

    import nlpaper
    nlpaper.setup()                      # applies these rcParams
    from nlpaper import plotstyle as ps

Port note (public repository, 2026-09-25). This module is a port of the
``plotstyle.py`` of the original working analysis. The port changes no colour,
label, size or rcParam. Four things changed:

- ``to2025`` reads the deflator through ``nlpaper.paths.deflator_path()``.
- ``resolve_font`` is new (``compose`` uses it for the Arial Bold panel letters).
- ``plotly_layout`` was dropped, because only two retired plotly notebooks of
  the original analysis called it.
- The import recipe of the docstring changed.

At least one notebook that makes paper figures uses every other public name,
or uses a name that depends on it (CYCLE feeds ``apply``, and PAPER_WIDTH_IN
feeds ``fonts``).

Fonts. ``apply()`` does not set a font family, so figures render in the default
matplotlib font, DejaVu Sans, on every machine (as the figures of the paper do).
Only the panel letters that ``compose`` stamps use Arial Bold. Where Arial is
not installed, ``resolve_font`` uses Liberation Sans (metric-compatible with
Arial) or DejaVu Sans instead, and warns once. Pixel identity with the composed
figures of the paper needs Arial.

The standard
============
1.  Saved figures use ``plotstyle.savefig`` (dpi 300, tight bbox, opaque
    white background). The author tried transparency on 2026-08-17 and
    rejected it, because alpha fill-between bands need an opaque background to
    composite correctly. Inline display stays at figure.dpi 110.
2.  Titles follow the Nature Energy convention: saved figures carry no
    suptitle and no descriptive title. The description goes in the caption
    (paper items) or in the adjacent markdown cell (analysis notebooks).
    Text inside a panel is allowed only for short categorical labels that
    distinguish panels that are otherwise identical (schedule name, tech name).
    Where a title must remain, it is left-aligned (rcParam
    ``axes.titlelocation: left``). Move title text that encodes a legend to a
    legend, an in-axes annotation, or the caption. Never drop it.
3.  Panel letters: heterogeneous multi-panel figures letter their axes with
    ``letter_panels`` (bold lowercase, Nature style). Homogeneous
    small-multiples grids, whose panels differ only by a categorical label
    (the 2x3 schedule grids), are not lettered. In a composed paper figure,
    the letters must be unique and continuous across the whole page (a, b,
    c, ... in reading order). A source figure that has its own letters carries
    the final letters for its panels, even when it then starts at "c" on its
    own. ``nlpaper.compose`` stamps letters only on source images that carry
    none (pass ``letters=`` with a blank entry for each image that has its own
    letters). Never letter the same panel at both levels. An audit on
    2026-08-17 found that this produced duplicate a/b letters inside lettered
    figures.
4.  Colors come from the semantic palettes below. One concept has one hue
    everywhere:
    - schedules use SCHED_C;
    - the two techs use COL;
    - the percentile weight uses PCT_STYLE;
    - the market conditions of step4 use SENS_C;
    - the strata of the experience base use C_TINY / C_FULL.
    Ad-hoc hex codes in notebooks are not allowed. One-off accents come from
    ACCENT.
5.  Axis labels are lowercase with units in parentheses. Build the money units
    with ``usd``: ``(2022$/kW)`` for Monte Carlo (MC) quantities on the basis
    of the Annual Technology Baseline (ATB), which are in 2022 dollars, and
    ``(2024$/kW-yr)`` / ``(2024$B/yr)`` for quantities on the ReEDS side. Put
    no spaces inside the unit. The dollar year is a prefix, never a suffix.
    Mathtext stays on (``text.parse_math`` default True). Without it, log-axis
    tick labels, which are mathtext, render as raw ``$mathdefault{10^4}$``
    strings (with a leading backslash). This was found on 2026-08-17 in the
    ATB inversion figure. A single literal ``$`` in a label renders literally.
    Never put two ``$`` in one rendered string, because matplotlib would parse
    the span between them as math.
6.  Grids are on (rc), light, and always below artists. The top and right
    spines are off. Legends are frameless. Do not call ``ax.grid(alpha=...)``
    locally, because the rc grid supersedes it. Heatmaps call
    ``ax.grid(False)``.
7.  Existing output file names are fixed, because the figure and draft
    builders of the original analysis reference them by name. One exception
    is accepted: the PNGs of the original Monte Carlo cost-trajectory notebook
    carry no ``mc_`` prefix.
8.  (Retired: the plotly figures and their ``plotly_layout`` helper are not
    part of the public analysis.)

Provenance of the tokens: a retired notebook of the original analysis, cell 2
("dataviz reference palette, light mode"), collected through the paper-figure
helper (now ``nlpaper.compose``). The viridis schedule ramp and PCT_STYLE come
from cell 2 of the original step-3 analysis notebook. SENS_C (Okabe-Ito) comes
from the original step-4 analysis notebook. dpi 300, the scope of all
notebooks, and the Nature title convention are decisions of the author of
2026-08-17.
"""

from __future__ import annotations

import warnings
from functools import lru_cache
from pathlib import Path

from . import paths as _paths

# ---------------------------------------------------------------------------
# Saved-figure resolution. Inline display stays at figure.dpi 110.
# ---------------------------------------------------------------------------
STD_DPI = 300

# ---------------------------------------------------------------------------
# Ink / surface tokens (canonical names). Two notebooks of the original analysis
# used other names for the same hexes (INK2/MUTED/GRID/BASE).
# ---------------------------------------------------------------------------
INK, MUTED, FAINT = "#0b0b0b", "#52514e", "#898781"
GRID_C, EDGE_C = "#e1e0d9", "#c3c2b7"
# SURFACE is the figure/axes background. It is pure white (the author, 2026-08-17;
# it was the off-white #fcfcfb), so that saved figures match a journal page.
SURFACE, NEUTRAL = "#ffffff", "#f0efec"

# ---------------------------------------------------------------------------
# Semantic palettes: one concept has one hue in every notebook.
# ---------------------------------------------------------------------------
COL = {"large": "#2a78d6", "smr": "#eb6834"}  # tech identity
TECH_LABEL = {"large": "Large LWR (1 GWe)", "smr": "SMR (300 MWe)"}

C_TINY, C_FULL = "#1baf7a", "#4a3aa7"  # experience-base strata (aqua / violet)

# Schedule identity: a fixed viridis segment, ordered by ambition (perceptually
# ordered, colorblind-safe). Values = mpl.cm.viridis(linspace(0.02, 0.72, 6)),
# hardcoded so that an import of this module never needs matplotlib.
SCHED_ORDER = ["eia", "aj", "iaea", "mck", "cop28", "eo"]
SCHED_C = {
    "eia": "#46085c", "aj": "#453781", "iaea": "#355f8d",
    "mck": "#26828e", "cop28": "#20a386", "eo": "#4ec36b",
}

# Names that the figures show. A plain-language pass set them on 2026-09-03 for
# the coauthor review. On 2026-09-18 they took the terms of the paper: a Monte
# Carlo draw is a "sample", never a "world", and the Abou-Jaoude schedule is the
# "ATB moderate" target. There is one short name per schedule code, one label per
# cost-sample percentile, and one name per priced program. Every figure that
# labels a schedule, a percentile sample or a program uses these names, so the
# same word means the same thing on every panel. The internal codes (eia/aj/..,
# p05/p50/p95, smr100/large100) stay in file names, column names and case names
# only. They never appear in saved pixels.
# 2026-09-23 (review comments of the author): target names are proper names, so
# every word is capitalized wherever a figure or a caption prints one.
SCHED_SHORT = {"eia": "EIA AEO High", "aj": "ATB Moderate", "iaea": "IAEA High",
               "mck": "McKinsey", "cop28": "COP28", "eo": "2025 EO"}
SCHED_GW = {"eia": 117, "aj": 134, "iaea": 172, "mck": 200, "cop28": 300, "eo": 400}
SCHED_LABEL = {k: f"{SCHED_SHORT[k]} ({SCHED_GW[k]} GW)" for k in SCHED_ORDER}
# 2026-09-23 (a review comment of the author, the SI pass): a percentile case is named by
# its percentile, never by an adjective and never as "median sample". The word "median"
# names the median statistic of a distribution, not one drawn cost sample.
PCT_LABEL = {"p05": "P5 sample", "p50": "P50 sample", "p95": "P95 sample"}
PCT_SHORT = {"p05": "P5", "p50": "P50", "p95": "P95"}
PROGRAM_LABEL = {"smr100": "SMR program", "large100": "large-reactor program"}

# Percentile weight inside a schedule hue: p05 light, p50 solid, p95 dashed.
PCT_STYLE = {
    "p05": dict(lw=1.2, alpha=0.55, ls="-"),
    "p50": dict(lw=2.2, alpha=1.00, ls="-"),
    "p95": dict(lw=1.6, alpha=0.85, ls="--"),
}

# Market conditions of step 4: Okabe-Ito (colorblind-safe). The base market stays
# ink-grey. Okabe-Ito is reserved for these conditions. Never reuse it for schedules.
SENS_C = {
    "gaslo": "#56b4e9", "gashi": "#0072b2", "demhi": "#e69f00",
    "relo": "#009e73", "rehi": "#d55e00", "translim": "#cc79a7",
    "co2cap": "#a89f00",   # the seventh market condition (batch 3, 2026-09-18): Okabe-Ito yellow, darker for print
}
BASE_C = "#4a4945"

# One-off accents for quantities with no semantic palette of their own.
ACCENT = {
    "blue": "#2a78d6", "orange": "#eb6834", "green": "#1baf7a",
    "violet": "#4a3aa7", "red": "#c2404f", "gold": "#b5850a",
}
CYCLE = list(ACCENT.values())  # default prop_cycle

# Colormaps: CMAP_SEQ for sequential heatmaps. CMAP_DIV for anything that
# diverges around a large-vs-smr midpoint (blue -> neutral -> orange).
CMAP_SEQ = "cividis"


def cmap_div():
    """The diverging colormap of the analysis: COL['large'] -> NEUTRAL -> COL['smr']."""
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list(
        "large_smr", [COL["large"], NEUTRAL, COL["smr"]])


# Figsize width bands (inches): single / wide-single / full multi-panel.
# Each figure sets its own height.
W1, W2, W3 = 6.4, 9.0, 13.0


# ---------------------------------------------------------------------------
# Paper type specification (2026-09-24, a review comment of the author)
# ---------------------------------------------------------------------------
# One type specification for every main figure. The author: "Figure text should be
# consistent throughout the paper. We can't have different tick label and legend
# sizes between figures. Find a middle ground that is readable but fits the
# denser figures."
#
# PAPER_FONT is stated in printed points: the size that the reader measures on the
# page, where every main figure is placed at PAPER_WIDTH_IN inches wide. The page
# shrinks a figure drawn on a wider canvas. The points that an emitter asks
# matplotlib for must therefore be larger than the printed points, by the ratio
# canvas width / printed width. `fonts()` does that arithmetic. PAPER_CANVAS_IN
# records the composed canvas width of each main figure. One dict and one
# function therefore decide the type of the whole figure set.
#
# The values are the middle ground that the author asked for. They are readable at
# 6.5 in, and they fit Fig 5, the densest figure (two 2x3 blocks of panels plus a
# legend strip).
PAPER_WIDTH_IN = 6.5          # the width every main figure is printed at

PAPER_FONT = dict(
    tick=8.0,                 # tick labels
    axis_label=9.0,           # x and y axis labels
    panel_title=9.5,          # the name above a panel
    legend=8.0,               # legend entries
    annotation=8.0,           # text drawn inside a panel (end labels, notes)
    panel_letter=10.0,        # the bold a, b, ... stamps
)

# Composed width of each main figure, in inches, as `compose.compose` saves it
# (the source panels at their own size plus a 0.16 in pad on each side). If the
# layout of a figure changes, measure the composed PNG and update this table.
# The comments name the source panels by the export names of the original analysis.
PAPER_CANVAS_IN = {
    "fig1": 6.65,             # literature comparison e11, one panel row
    "fig2": 6.65,             # step-3 f01b over the Monte Carlo 2x2 block
    "fig3": 8.62,             # requirement map n104c
    "fig4": 8.62,             # requirement map n105 over n106
    "fig5": 8.62,             # market transfer y05, y03, y06
    "fig6": 8.62,             # value of information y01
}


def fonts(canvas_width_in=PAPER_WIDTH_IN, **overrides):
    """PAPER_FONT converted to the points to author on a canvas this wide.

    Pass the composed width, in inches, of the figure that the emitter feeds
    (the PAPER_CANVAS_IN entry for it). The returned sizes print at the
    PAPER_FONT values after the page scales that canvas to PAPER_WIDTH_IN. Two
    figures composed at different widths therefore carry the same type on the
    page. Keyword overrides replace single entries and are scaled the same way.
    """
    spec = dict(PAPER_FONT)
    spec.update(overrides)
    scale = float(canvas_width_in) / PAPER_WIDTH_IN
    return {k: round(v * scale, 2) for k, v in spec.items()}


def font_rc(canvas_width_in=PAPER_WIDTH_IN, **overrides):
    """`fonts()` as an rcParams dict, for `matplotlib.rc_context`.

    The dict covers the sizes that an emitter usually leaves to the defaults.
    A size that the emitter sets explicitly still takes precedence, so set those
    sizes from `fonts()` too.
    """
    f = fonts(canvas_width_in, **overrides)
    return {"font.size": f["tick"], "axes.labelsize": f["axis_label"],
            "axes.titlesize": f["panel_title"], "xtick.labelsize": f["tick"],
            "ytick.labelsize": f["tick"], "legend.fontsize": f["legend"]}


# ---------------------------------------------------------------------------
# rcParams
# ---------------------------------------------------------------------------
def apply():
    """Apply the plot style to matplotlib. Call it once per notebook, at setup."""
    import matplotlib as mpl
    from cycler import cycler

    mpl.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE, "axes.edgecolor": EDGE_C,
        "axes.labelcolor": MUTED, "text.color": INK,
        "xtick.color": FAINT, "ytick.color": FAINT,
        "axes.grid": True, "grid.color": GRID_C, "grid.linewidth": 0.6,
        "axes.axisbelow": True, "axes.linewidth": 0.8,
        "font.size": 9, "axes.titlesize": 10, "axes.titlecolor": INK,
        "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.dpi": 110, "legend.frameon": False,
        # parse_math stays True (mpl default): log tick labels are mathtext.
        # Money labels carry a SINGLE literal $ and render literally.
        "axes.prop_cycle": cycler(color=CYCLE),
    })


# ---------------------------------------------------------------------------
# Saving and lettering
# ---------------------------------------------------------------------------
def savefig(fig, path, dpi=None):
    """Save a figure the standard way: STD_DPI, tight bbox, white background."""
    path = Path(path)
    fig.savefig(path, dpi=dpi or STD_DPI, bbox_inches="tight",
                facecolor=SURFACE)
    try:
        shown = path.relative_to(Path.cwd())
    except ValueError:
        shown = _paths.rel(path)   # repo-relative, so no machine path is printed
    print(f"saved -> {shown}")
    return path


def panel_letter(ax, letter, size=None):
    """Stamp one Nature-style panel letter: bold lowercase, top-left.

    The letter sits just left of the left edge of the axes (right-aligned at
    x=-0.02), so that it never overlaps a left-aligned categorical panel title
    that starts at x=0. `size` defaults to PAPER_FONT["panel_letter"]. A main
    figure on a wider canvas passes fonts(width)["panel_letter"].
    """
    ax.text(-0.02, 1.02, letter, transform=ax.transAxes,
            fontsize=PAPER_FONT["panel_letter"] if size is None else size,
            fontweight="bold", color=INK, ha="right", va="bottom")


def letter_panels(axes, size=None):
    """Letter axes a, b, c, ... in reading order."""
    import numpy as np

    flat = np.ravel(axes)
    for ax, letter in zip(flat, "abcdefghijklmnop"):
        panel_letter(ax, letter, size=size)


# ---------------------------------------------------------------------------
# Unit-label grammar
# ---------------------------------------------------------------------------
def usd(per, basis):
    """Money unit string: usd('kW', 2022) -> '(2022$/kW)'."""
    return f"({basis}$/{per})"


# ---------------------------------------------------------------------------
# Dollar-year conversion (2026-09-23: the paper reports 2025 dollars)
# ---------------------------------------------------------------------------
PAPER_DOLLAR_YEAR = 2025


def to2025(from_year):
    """Multiplier that takes a value in ``from_year`` dollars to 2025 dollars.

    The paper reports every money quantity in 2025 dollars (the author, 2026-09-23).
    The exports of the notebooks keep their native dollar years: 2022$ for the
    MC quantities on the ATB basis, 2024$ for the quantities on the ReEDS side,
    and 2004$ for raw ReEDS accounts. Convert at the point of display with this
    multiplier. The function reads ``inputs/financials/deflator.csv`` (the table
    of the model itself), never a literal: to2025(2024) = 1.0260,
    to2025(2022) = 1.0990, to2025(2004) = 1.7021.
    """
    import pandas as pd
    path = _paths.require(_paths.deflator_path(), "the ReEDS fork (inputs/financials)")
    defl = pd.read_csv(path)
    defl.columns = ["year", "deflator"]
    d = defl.set_index("year")["deflator"]
    return float(d.loc[int(from_year)] / d.loc[PAPER_DOLLAR_YEAR])


# ---------------------------------------------------------------------------
# Font resolution (public-repository addition, 2026-09-25)
# ---------------------------------------------------------------------------
FONT_FALLBACKS = ("Liberation Sans", "DejaVu Sans")


@lru_cache(maxsize=None)
def resolve_font(family="Arial", weight="normal"):
    """Path of the font file for ``family`` at ``weight`` ("normal" or "bold").

    The function looks the family up with the font manager of matplotlib, never
    with a hard-coded file path. If ``family`` is not installed, the function
    tries Liberation Sans (metric-compatible with Arial) and then DejaVu Sans
    (bundled with matplotlib). It then warns once and names the substitute. The
    composed figures of the paper were stamped in Arial Bold, so pixel identity
    needs Arial.
    """
    from matplotlib import font_manager
    from matplotlib.font_manager import FontProperties

    for fam in (family, *[f for f in FONT_FALLBACKS if f != family]):
        try:
            path = font_manager.findfont(FontProperties(family=fam, weight=weight),
                                         fallback_to_default=False)
        except ValueError:
            continue
        if fam != family:
            msg = (f"nlpaper.plotstyle: font {family!r} ({weight}) is not installed; "
                   f"using {fam!r} ({Path(path).name}). Composed figures will not be "
                   f"pixel-identical to the paper; install {family} for that.")
            warnings.warn(msg, stacklevel=2)
            print("WARNING:", msg)
        return path
    raise RuntimeError(f"nlpaper.plotstyle: no usable font for {family!r} ({weight}).")
