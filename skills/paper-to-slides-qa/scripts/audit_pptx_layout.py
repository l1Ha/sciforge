#!/usr/bin/env python3
"""Zero-dependency OOXML `.pptx` quality auditor: canvas bounds, content overlap, raw math underscores, speaker notes, and AI clichés."""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

EMU_PER_INCH = 914400.0
NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}

AI_CLICHES = (
    r"一句话总结",
    r"具有重要意义",
    r"提供了新的视角",
    r"不是.{1,20}而是",
    r"\bparadigm shift\b",
    r"\bunveil(?:s|ed|ing)?\b",
)

RAW_SUB_SUPER_RE = re.compile(r"[A-Za-z\u0370-\u03ff]_\{?[A-Za-z0-9\u0370-\u03ff*+]|\^\{[^}]+\}")


def get_slide_size(zf: zipfile.ZipFile) -> tuple[float, float]:
    root = ET.fromstring(zf.read("ppt/presentation.xml"))
    sz = root.find("p:sldSz", NS)
    if sz is None:
        return 13.333, 7.500
    return int(sz.attrib["cx"]) / EMU_PER_INCH, int(sz.attrib["cy"]) / EMU_PER_INCH


def extract_shapes(slide_xml: bytes):
    root = ET.fromstring(slide_xml)
    sp_tree = root.find(".//p:spTree", NS)
    items = []
    if sp_tree is None:
        return items

    for elem in list(sp_tree):
        tag = elem.tag.split("}")[-1]
        if tag not in ("sp", "pic", "graphicFrame"):
            continue
        xfrm = elem.find(".//a:xfrm", NS)
        if xfrm is None:
            continue
        off = xfrm.find("a:off", NS)
        ext = xfrm.find("a:ext", NS)
        if off is None or ext is None:
            continue
        x = int(off.attrib.get("x", "0")) / EMU_PER_INCH
        y = int(off.attrib.get("y", "0")) / EMU_PER_INCH
        w = int(ext.attrib.get("cx", "0")) / EMU_PER_INCH
        h = int(ext.attrib.get("cy", "0")) / EMU_PER_INCH
        if w <= 0.02 or h <= 0.02:
            continue

        texts = [t.text for t in elem.findall(".//a:t", NS) if t.text]
        full_text = "".join(texts).strip()
        # Content shape = picture, table/chart graphicFrame, or shape with non-empty text
        is_content = tag in ("pic", "graphicFrame") or bool(full_text)
        nv = elem.find(".//p:cNvPr", NS)
        name = nv.attrib.get("name", tag) if nv is not None else tag
        items.append({"tag": tag, "name": name, "x": x, "y": y, "w": w, "h": h, "text": full_text, "is_content": is_content})
    return items


def intersection_area(a: dict, b: dict, tol: float = 0.03) -> float:
    ix0 = max(a["x"], b["x"]) + tol
    iy0 = max(a["y"], b["y"]) + tol
    ix1 = min(a["x"] + a["w"], b["x"] + b["w"]) - tol
    iy1 = min(a["y"] + a["h"], b["y"] + b["h"]) - tol
    if ix1 > ix0 and iy1 > iy0:
        return (ix1 - ix0) * (iy1 - iy0)
    return 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pptx_path", type=Path, help="Path to .pptx presentation")
    ap.add_argument("--allow-missing-notes", action="store_true", help="Downgrade missing speaker notes to warning")
    args = ap.parse_args()

    ppath = args.pptx_path.resolve()
    if not ppath.is_file():
        print(f"ERROR: {ppath} not found", file=sys.stderr)
        return 2

    high, medium = [], []
    with zipfile.ZipFile(ppath, "r") as zf:
        sw, sh = get_slide_size(zf)
        slide_names = sorted(
            [n for n in zf.namelist() if re.match(r"^ppt/slides/slide\d+\.xml$", n)],
            key=lambda s: int(re.search(r"(\d+)\.xml$", s).group(1)),
        )
        media_files = [n for n in zf.namelist() if n.startswith("ppt/media/")]
        print(f"Auditing {ppath.name}: {len(slide_names)} slides ({sw:.3f} x {sh:.3f} in), {len(media_files)} embedded media")

        for idx, sname in enumerate(slide_names, start=1):
            shapes = extract_shapes(zf.read(sname))
            # 1. Bounds check
            for s in shapes:
                if s["x"] < -0.02 or s["y"] < -0.02 or (s["x"] + s["w"]) > sw + 0.02 or (s["y"] + s["h"]) > sh + 0.02:
                    high.append(
                        f"Slide {idx}: '{s['name']}' out of canvas bounds "
                        f"({s['x']:.2f}, {s['y']:.2f}, {s['x']+s['w']:.2f}, {s['y']+s['h']:.2f})"
                    )
                if s["text"]:
                    m_raw = RAW_SUB_SUPER_RE.search(s["text"])
                    if m_raw and "http" not in s["text"] and ".png" not in s["text"] and ".py" not in s["text"]:
                        medium.append(f"Slide {idx}: possible unformatted sub/superscript '{m_raw.group(0)}' in '{s['name']}'")
                    for pat in AI_CLICHES:
                        mc = re.search(pat, s["text"], re.IGNORECASE)
                        if mc:
                            medium.append(f"Slide {idx}: AI cliché '{mc.group(0)}' in slide text")

            # 2. Pairwise overlap among content shapes
            cshapes = [s for s in shapes if s["is_content"]]
            for i in range(len(cshapes)):
                for j in range(i + 1, len(cshapes)):
                    area = intersection_area(cshapes[i], cshapes[j])
                    if area > 0.01:
                        high.append(
                            f"Slide {idx}: content overlap ({area:.3f} sq.in) between "
                            f"'{cshapes[i]['name']}' and '{cshapes[j]['name']}'"
                        )

            # 3. Speaker notes check
            note_name = f"ppt/notesSlides/notesSlide{idx}.xml"
            note_txt = ""
            if note_name in zf.namelist():
                nroot = ET.fromstring(zf.read(note_name))
                # Exclude slide number field (<a:fld>)
                for sp in nroot.findall(".//p:sp", NS):
                    if sp.find(".//p:ph[@type='sldNum']", NS) is not None:
                        continue
                    note_txt += "".join(t.text for t in sp.findall(".//a:t", NS) if t.text)
            note_txt = note_txt.strip()
            if len(note_txt) < 10:
                msg = f"Slide {idx}: missing or empty speaker notes"
                if args.allow_missing_notes:
                    medium.append(msg)
                else:
                    high.append(msg)
            else:
                for pat in AI_CLICHES:
                    mc = re.search(pat, note_txt, re.IGNORECASE)
                    if mc:
                        medium.append(f"Slide {idx}: AI cliché '{mc.group(0)}' in speaker notes")

    for h in high:
        print(f"  HIGH:   {h}")
    for m in medium:
        print(f"  MEDIUM: {m}")

    print(f"\nSummary: HIGH = {len(high)}, MEDIUM = {len(medium)}")
    return 1 if high else 0


if __name__ == "__main__":
    sys.exit(main())
