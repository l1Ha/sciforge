#!/usr/bin/env python3
"""Render and auto-ink-crop an equation, table, or schematic from a compiled PDF at 600 DPI.

Supports EITHER:
  1) Automatic text/equation-number search (`--search "(1)"`, auto-detecting single vs. two-column bounds), OR
  2) Explicit 1-based `--page` and normalized `--crop x0,y0,x1,y1`.
"""
import argparse
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", type=Path, required=True, help="Compiled PDF path (e.g., main.pdf)")
    ap.add_argument("--search", default=None, help="Auto-locate first occurrence of text/tag (e.g., '(1)' or 'Table I')")
    ap.add_argument("--vspan-pt", type=float, default=14.0, help="Vertical half-window in PDF points around --search hit")
    ap.add_argument("--page", type=int, default=None, help="1-based page number (required if --search is not used)")
    ap.add_argument("--crop", default="0.08,0.08,0.92,0.92", help="Normalized 'x0,y0,x1,y1' in [0,1]")
    ap.add_argument("--dpi", type=int, default=600, help="Rasterization DPI (default: 600)")
    ap.add_argument("--pad", type=int, default=16, help="Uniform white margin in pixels around ink (default: 16)")
    ap.add_argument("--threshold", type=int, default=245, help="Grayscale ink threshold < value (default: 245)")
    ap.add_argument("--out", type=Path, required=True, help="Output PNG path")
    args = ap.parse_args()

    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        import numpy as np
    except ImportError as exc:
        print(f"ERROR: Missing dependency ({exc}). Install pymupdf and numpy.", file=sys.stderr)
        return 2

    pdf_path = args.pdf.resolve()
    if not pdf_path.is_file():
        print(f"ERROR: {pdf_path} not found", file=sys.stderr)
        return 2

    doc = fitz.open(str(pdf_path))

    if args.search:
        clip = None
        page = None
        pno_found = None
        for idx, p in enumerate(doc, start=1):
            if args.page and idx != args.page:
                continue
            hits = p.search_for(args.search)
            if hits:
                r = hits[0]
                pw, ph = p.rect.width, p.rect.height
                # Detect whether hit sits in left column, right column, or full-width equation
                if r.x1 > 0.72 * pw and r.x0 > 0.52 * pw:
                    # Could be right column of 2-col layout OR right-aligned tag of 1-col layout:
                    # Check if text exists near center gap x in [0.48*pw, 0.52*pw] on this page
                    blocks = p.get_text("blocks")
                    two_col = sum(1 for b in blocks if b[2] < 0.51 * pw) >= 2 and sum(1 for b in blocks if b[0] > 0.49 * pw) >= 2
                    x0 = 0.51 * pw if two_col else 0.06 * pw
                    x1 = 0.96 * pw
                elif r.x1 <= 0.52 * pw:
                    x0, x1 = 0.04 * pw, 0.49 * pw
                else:
                    x0, x1 = 0.06 * pw, 0.94 * pw
                y0 = max(p.rect.y0 + 4.0, r.y0 - args.vspan_pt)
                y1 = min(p.rect.y1 - 4.0, r.y1 + args.vspan_pt)
                clip = fitz.Rect(x0, y0, x1, y1)
                page = p
                pno_found = idx
                break
        if page is None:
            print(f"ERROR: '{args.search}' not found in {pdf_path.name}", file=sys.stderr)
            return 1
    else:
        if args.page is None or not (1 <= args.page <= len(doc)):
            print(f"ERROR: specify valid --page 1..{len(doc)} (or use --search)", file=sys.stderr)
            return 2
        page = doc[args.page - 1]
        pno_found = args.page
        rect = page.rect
        fx0, fy0, fx1, fy1 = [float(x) for x in args.crop.split(",")]
        clip = fitz.Rect(
            rect.x0 + fx0 * rect.width,
            rect.y0 + fy0 * rect.height,
            rect.x0 + fx1 * rect.width,
            rect.y0 + fy1 * rect.height,
        )

    pix = page.get_pixmap(dpi=args.dpi, clip=clip, alpha=False)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    gray = arr.mean(axis=2)
    ys, xs = np.where(gray < args.threshold)
    if len(xs) == 0:
        print("ERROR: No ink pixels detected in target region!", file=sys.stderr)
        return 1

    pad = args.pad
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(pix.height, int(ys.max()) + 1 + pad)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(pix.width, int(xs.max()) + 1 + pad)

    cropped = np.ascontiguousarray(arr[y0:y1, x0:x1])
    out_pix = fitz.Pixmap(fitz.csRGB, cropped.shape[1], cropped.shape[0], cropped.tobytes(), False)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    out_pix.save(str(args.out))
    print(f"Saved {args.out} ({cropped.shape[1]} x {cropped.shape[0]} px @ {args.dpi} DPI, p.{pno_found})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
