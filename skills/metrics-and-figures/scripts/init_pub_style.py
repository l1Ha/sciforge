#!/usr/bin/env python3
"""Generate a shared multi-venue Matplotlib publication style module (`style_project.py`)."""
import argparse
import sys
from pathlib import Path

VENUE_SPECS = {
    "jcp":      {"single": 3.35,  "double": 7.00, "family": "serif",      "label": "AIP / JCP"},
    "aps":      {"single": 3.375, "double": 7.00, "family": "serif",      "label": "APS / Phys. Rev."},
    "prl":      {"single": 3.375, "double": 7.00, "family": "serif",      "label": "APS / PRL"},
    "acs":      {"single": 3.33,  "double": 7.00, "family": "sans-serif", "label": "ACS (JACS / JCTC / JPCA)"},
    "rsc":      {"single": 3.27,  "double": 6.73, "family": "sans-serif", "label": "RSC (PCCP / Chem. Sci.)"},
    "pccp":     {"single": 3.27,  "double": 6.73, "family": "sans-serif", "label": "RSC / PCCP"},
    "nature":   {"single": 3.50,  "double": 7.20, "family": "sans-serif", "label": "Nature Portfolio"},
    "science":  {"single": 3.54,  "double": 7.25, "family": "sans-serif", "label": "Science / Sci. Adv."},
    "elsevier": {"single": 3.54,  "double": 7.48, "family": "serif",      "label": "Elsevier (CPC / J. Comput. Phys.)"},
    "ieee":     {"single": 3.50,  "double": 7.16, "family": "serif",      "label": "IEEE Transactions / Conf."},
    "siam":     {"single": 3.30,  "double": 6.50, "family": "serif",      "label": "SIAM / Numerical Analysis"},
}


def build_style_code(venue: str) -> str:
    spec = VENUE_SPECS[venue]
    font_setup = (
        '"font.family": "serif",\n'
        '        "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],\n'
        '        "mathtext.fontset": "stix",'
        if spec["family"] == "serif"
        else '"font.family": "sans-serif",\n'
        '        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],\n'
        '        "mathtext.fontset": "dejavusans",'
    )
    return f'''"""Shared publication figure style ({spec["label"]}).

One color/linestyle/marker per method/model across every figure in the manuscript.
Printed column widths: SINGLE = {spec["single"]} in, DOUBLE = {spec["double"]} in.
"""
from pathlib import Path
import matplotlib as mpl
import numpy as np

SINGLE = {spec["single"]}   # inches
DOUBLE = {spec["double"]}   # inches

# Primary method/model styles (Okabe-Ito colorblind-safe palette)
METHOD_A = dict(color="#0072B2", ls="-",  lw=1.4, marker="o", label="proposed / primary")
METHOD_B = dict(color="#009E73", ls="-.", lw=1.2, marker="s", label="cross-check / variant")
REF_BASE = dict(color="#D55E00", ls="--", lw=1.2, marker="^", label="reference / baseline")
ABLATION = dict(color="#222222", ls=":",  lw=1.1, marker="D", mfc="white", label="ablation / analytical")

# Auxiliary curves (parameter sweeps, grid sizes, trajectories, seeds): never reuse primary colors
AUX = ["#000000", "#E69F00", "#56B4E9", "#CC79A7", "#F0E442", "#999999"]


def line(style_dict: dict) -> dict:
    """Return line-only style kwargs (strip marker keys for continuous curves)."""
    return {{k: v for k, v in style_dict.items() if k not in ("marker", "mfc", "ms")}}


def apply():
    """Apply publication rcParams before creating figures."""
    mpl.rcParams.update({{
        {font_setup}
        "font.size": 8,
        "axes.labelsize": 8.5,
        "axes.titlesize": 8.5,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7,
        "legend.frameon": False,
        "axes.linewidth": 0.75,
        "xtick.major.width": 0.75,
        "ytick.major.width": 0.75,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "xtick.minor.size": 1.6,
        "ytick.minor.size": 1.6,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "savefig.dpi": 600,
        "savefig.bbox": "tight",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }})


def panel(ax, letter: str, x: float = -0.16, y: float = 1.04):
    """Place standardized bold panel tag (a), (b), ... outside upper-left corner."""
    ax.text(x, y, f"({{letter}})", transform=ax.transAxes, fontweight="bold", fontsize=9, va="bottom", ha="left")


def plot_with_band(ax, x, mean, err, style_dict: dict, alpha: float = 0.18):
    """Plot mean curve with shaded +/- uncertainty band (SEM, SD, or 95% CI — disclose in caption)."""
    x, mean, err = np.asarray(x), np.asarray(mean), np.asarray(err)
    ax.plot(x, mean, **line(style_dict))
    ax.fill_between(x, mean - err, mean + err, color=style_dict["color"], alpha=alpha, lw=0)


def plot_convergence_slope(ax, h_vals, anchor_err: float, order: float, label: str | None = None):
    """Draw a reference O(h^p) power-law guide line on a log-log convergence plot."""
    h = np.asarray(h_vals, dtype=float)
    guide = anchor_err * (h / h[0]) ** order
    lbl = label or (r"$\\mathcal{{O}}(h^{{%g}})$" % order)
    ax.loglog(h, guide, color="#666666", ls=":", lw=1.0, label=lbl)


def add_secondary_axis(ax, forward_fn, inverse_fn, xlabel: str):
    """Attach a physically or experimentally related top x-axis."""
    sec = ax.secondary_xaxis("top", functions=(forward_fn, inverse_fn))
    sec.set_xlabel(xlabel, fontsize=7.5, labelpad=4)
    sec.tick_params(labelsize=7)
    return sec


def save_pub_figure(fig, out_stem):
    """Export paired vector .pdf (for LaTeX) and 600-DPI .png (for visual QA & slides)."""
    stem = Path(out_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".pdf"))
    fig.savefig(stem.with_suffix(".png"), dpi=600)
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True, help="Output path (e.g., plot/style_project.py)")
    ap.add_argument("--venue", choices=sorted(VENUE_SPECS), default="jcp", help="Target venue family")
    ap.add_argument("--force", action="store_true", help="Overwrite existing style module")
    args = ap.parse_args()

    out = args.output.resolve()
    if out.exists() and not args.force:
        print(f"SKIP: {out} already exists (pass --force to overwrite)")
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_style_code(args.venue), encoding="utf-8")
    print(f"Generated {VENUE_SPECS[args.venue]['label']} style module at {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
