#!/usr/bin/env python3
r"""Export scalar entries from `metrics.json` to a LaTeX `\Metric{dot.path}` macro file.

Usage in LaTeX preamble:
  \\input{metrics_macros.tex}
Usage in text or tables:
  The test RMSE is $\\Metric{QM9.PINN.rmse}$ meV.
"""
import argparse
import json
import math
import sys
from pathlib import Path


def flatten_scalars(obj, prefix="") -> list[tuple[str, int | float | str]]:
    items = []
    if isinstance(obj, bool) or obj is None:
        return items
    if isinstance(obj, (int, float)):
        if math.isfinite(obj):
            items.append((prefix, obj))
    elif isinstance(obj, str) and prefix and not prefix.startswith("_meta"):
        items.append((prefix, obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k.startswith("_"):
                continue
            sub = f"{prefix}.{k}" if prefix else k
            items.extend(flatten_scalars(v, sub))
    return items


def format_val(val, sigfigs: int, decimals: int | None) -> str:
    if isinstance(val, int):
        return str(val)
    if isinstance(val, str):
        return val
    if decimals is not None:
        return f"{val:.{decimals}f}"
    if val == 0.0:
        return "0"
    exp = int(math.floor(math.log10(abs(val))))
    if exp < -3 or exp >= 5:
        mant = val / (10.0 ** exp)
        return rf"{mant:.{max(sigfigs - 1, 1)}f}\times 10^{{{exp}}}"
    return f"{val:.{sigfigs}g}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metrics", type=Path, required=True, help="Input metrics.json path")
    ap.add_argument("--output", type=Path, default=Path("metrics_macros.tex"), help="Output .tex file")
    ap.add_argument("--sigfigs", type=int, default=4, help="Significant figures for floats (default: 4)")
    ap.add_argument("--decimals", type=int, default=None, help="Fixed decimal places (overrides --sigfigs)")
    args = ap.parse_args()

    mpath = args.metrics.resolve()
    if not mpath.is_file():
        print(f"ERROR: {mpath} not found", file=sys.stderr)
        return 2

    data = json.loads(mpath.read_text(encoding="utf-8"))
    entries = flatten_scalars(data)

    lines = [
        "% Auto-generated from metrics.json by export_tex_macros.py — DO NOT EDIT BY HAND",
        r"\makeatletter",
        r"\newcommand{\DefMetric}[2]{\expandafter\def\csname sci@metric@#1\endcsname{#2}}",
        r"\providecommand{\Metric}[1]{%",
        r"  \@ifundefined{sci@metric@#1}{\textbf{??metric:#1??}}{\csname sci@metric@#1\endcsname}%",
        r"}",
    ]
    for key, val in entries:
        lines.append(rf"\DefMetric{{{key}}}{{{format_val(val, args.sigfigs, args.decimals)}}}")
    lines.append(r"\makeatother")

    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Exported {len(entries)} \\Metric{{...}} entries to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
