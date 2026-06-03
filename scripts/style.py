"""Shared plotting theme — clean, editorial look with the Inter typeface.

import style; style.use()    # call once at top of a plotting script
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# ---- palette ----------------------------------------------------------------
INK      = "#1d2433"   # titles / near-black text
MUTED    = "#5b6472"   # secondary text, ticks
FAINT     = "#9aa3b0"  # de-emphasised
GRID     = "#e8ebef"
SPINE    = "#c9cfd8"
COLD     = "#1b6ca8"   # regime A (low injection / cold)
WARM     = "#d1495b"   # regime B (high injection / warm)
GREEN    = "#2a9d8f"
ORANGE   = "#e8902a"
PURPLE   = "#6a4c93"
BLUE     = "#2C6E9B"

CYCLE = [BLUE, WARM, GREEN, ORANGE, PURPLE, "#8d99ae"]

_FONT_DIR = Path.home() / ".local/share/fonts/static"
_REGISTERED = False


def _register_fonts():
    global _REGISTERED
    if _REGISTERED:
        return
    for w in ["Regular", "Medium", "SemiBold", "Bold"]:
        f = _FONT_DIR / f"Inter_18pt-{w}.ttf"
        if f.exists():
            fm.fontManager.addfont(str(f))
    _REGISTERED = True


def use():
    _register_fonts()
    plt.rcParams.update({
        "font.family": "Inter",
        "font.size": 11.5,
        "text.color": INK,
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.edgecolor": SPINE,
        "axes.linewidth": 1.0,
        "axes.titlesize": 13.5,
        "axes.titleweight": "semibold",
        "axes.titlelocation": "left",
        "axes.titlecolor": INK,
        "axes.titlepad": 10,
        "axes.labelsize": 11.5,
        "axes.labelcolor": MUTED,
        "axes.labelpad": 6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 1.0,
        "xtick.color": MUTED, "ytick.color": MUTED,
        "xtick.labelcolor": MUTED, "ytick.labelcolor": MUTED,
        "xtick.labelsize": 10, "ytick.labelsize": 10,
        "xtick.major.size": 0, "ytick.major.size": 0,
        "xtick.major.pad": 6, "ytick.major.pad": 6,
        "legend.frameon": False,
        "legend.fontsize": 10,
        "legend.handletextpad": 0.5,
        "lines.solid_capstyle": "round",
        "lines.linewidth": 2.0,
        "figure.dpi": 120,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "axes.prop_cycle": plt.cycler(color=CYCLE),
    })


def titles(fig, title, subtitle=None, x=0.01, y=0.99):
    """Editorial figure title: bold heading + muted subtitle, left-aligned."""
    fig.text(x, y, title, ha="left", va="top", fontsize=17, fontweight="bold",
             color=INK)
    if subtitle:
        fig.text(x, y - 0.052, subtitle, ha="left", va="top", fontsize=11,
                 color=MUTED)


def dot(ax, x, y, color, label=None, s=46, **kw):
    """Scatter with a thin white edge for separation."""
    return ax.scatter(x, y, s=s, c=color, edgecolors="white", linewidths=0.8,
                      zorder=3, label=label, **kw)
