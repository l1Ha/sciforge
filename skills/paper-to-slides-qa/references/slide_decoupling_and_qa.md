# Slide Decoupling, OOXML Typography & Visual QA Recipes

Production OOXML patterns for zero-overlap widescreen (`13.333 × 7.500 in`) scientific presentations with high-DPI equations and publication figures.

---

## 1. `python-pptx` OOXML Helpers

### A. Disable Default Shape Drop Shadows & Effect Lists
PowerPoint's default `add_shape` inherits theme outer shadows that muddy clean academic cards. Strip them explicitly:

```python
from lxml import etree

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

def clean_flat_card(shape):
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    for eff in spPr.findall(f"{{{A_NS}}}effectLst"):
        spPr.remove(eff)
    etree.SubElement(spPr, f"{{{A_NS}}}effectLst")
```

### B. Native OOXML Super/Subscripts (`_{...}` and `^{...}`)
Never leave bare ASCII underscores (`R_σ`, `D_θ`, `N_E`) in slide text or table cells. Parse `_{...}` and `^{...}` tokens into native runs with `baseline`:

```python
import re

TOKEN_RE = re.compile(r"(_\{[^}]+\}|\^\{[^}]+\}|_[A-Za-z0-9\u0370-\u03ff*+]|\^[A-Za-z0-9\u0370-\u03ff*+-])")

def add_rich_scientific_text(paragraph, text: str, font_name="Hiragino Sans GB", pt_size=14, bold=False, rgb=None):
    from pptx.util import Pt
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            r = paragraph.add_run()
            r.text = text[pos:m.start()]
            _style_run(r, font_name, pt_size, bold, rgb)
        tok = m.group(0)
        is_sub = tok.startswith("_")
        payload = tok[2:-1] if tok[1] == "{" else tok[1:]
        r = paragraph.add_run()
        r.text = payload
        _style_run(r, font_name, pt_size, bold, rgb)
        r._r.get_or_add_rPr().set("baseline", "-25000" if is_sub else "30000")
        pos = m.end()
    if pos < len(text):
        r = paragraph.add_run()
        r.text = text[pos:]
        _style_run(r, font_name, pt_size, bold, rgb)

def _style_run(run, font_name, pt_size, bold, rgb):
    from lxml import etree
    from pptx.util import Pt
    run.font.name = font_name
    run.font.size = Pt(pt_size)
    run.font.bold = bold
    if rgb is not None:
        run.font.color.rgb = rgb
    # Explicitly set <a:ea> East Asian typeface so CJK glyphs render in headless LibreOffice & macOS Keynote
    rPr = run._r.get_or_add_rPr()
    for old in rPr.findall(f"{{{A_NS}}}ea"):
        rPr.remove(old)
    etree.SubElement(rPr, f"{{{A_NS}}}ea", typeface=font_name)
```

### C. Aspect-Ratio-Locked Image Slot Placement
Fit high-resolution `pic/*.png` and `assets/equations/*.png` inside a target bounding slot `(slot_x, slot_y, slot_w, slot_h)` without stretching or overflowing:

```python
from PIL import Image
from pptx.util import Inches

def add_fitted_image(slide, img_path, slot_x, slot_y, slot_w, slot_h):
    with Image.open(img_path) as im:
        pw, ph = im.size
    scale = min(slot_w / pw, slot_h / ph)
    w_in, h_in = pw * scale, ph * scale
    x_in = slot_x + 0.5 * (slot_w - w_in)
    y_in = slot_y + 0.5 * (slot_h - h_in)
    return slide.shapes.add_picture(
        str(img_path), Inches(x_in), Inches(y_in), width=Inches(w_in), height=Inches(h_in)
    )
```

---

## 2. Headless Render + Visual Inspection Loop

After `audit_pptx_layout.py` reports `HIGH = 0`, verify actual glyph rendering and formula legibility at `150 DPI`:

```bash
soffice --headless --convert-to pdf --outdir /tmp/pptx_qa deck.pptx
python3 -c "
import fitz
doc = fitz.open('/tmp/pptx_qa/deck.pdf')
for i, page in enumerate(doc, 1):
    page.get_pixmap(dpi=150).save(f'/tmp/pptx_qa/slide_{i:02d}.png')
print('Rendered', len(doc), 'slides')
"
```
Inspect rendered `/tmp/pptx_qa/slide_*.png` images using `read_file`.
