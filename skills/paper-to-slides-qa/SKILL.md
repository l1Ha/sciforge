---
name: paper-to-slides-qa
description: >-
  High-DPI academic presentation (PPTX) pipeline for any discipline from a
  compiled PDF (main.pdf), publication figures, and metrics.json. Supports
  600-DPI auto-located or box-cropped equations/tables/schematics, 4 talk
  archetypes (5-min lightning, 15-min conference, 30-min group report, 45-min
  defense), bilingual OOXML font & super/subscript formatting, speaker notes,
  and automated XML overlap/bounds/cliché QA. Triggers on: 论文转组会PPT,
  学术报告PPT, 答辩PPT, 提取PDF高清公式或表格切片, PPT版面重叠自检,
  manuscript to PPTX, extract 600 DPI equations, audit pptx layout.
---

# Universal Paper-to-Slides & Visual QA Pipeline (`paper-to-slides-qa`)

Converts any verified manuscript workspace (`main.pdf` + active figures + `metrics.json` + `CONCEPTS_GUIDE.md`) into a crisp, zero-overlap 16:9 `.pptx` deck tailored to the talk duration and audience.

---

## 1. Talk Archetypes & Slide Budgets

Choose the slide budget before layout design:
- **Lightning / Poster Pitch (`3–5 min`, `4–5 slides`)**: Problem & Stakes -> Key Idea / Formulation -> Headline Quantitative Benchmark -> Takeaway.
- **Conference Talk (`12–15 min`, `10–12 slides`)**: Context & Bottleneck (`2`) -> Formulation & Algorithm (`2`) -> Verification & Convergence (`1`) -> Main Results & Ablations (`4–5`) -> Limitations & Summary (`1–2`).
- **Group Meeting / Monthly Report (`20–30 min`, `12–18 slides`)**: Include intermediate derivations, control experiments, diagnosed numerical failure modes & fixes, and concrete next milestones.
- **Thesis Defense / Seminar (`40–45 min`, `25–35 slides`)**: Unify multiple chapters/works under one overarching framework with navigation divider slides and backup appendix slides.

---

## 2. Step-by-Step Workflow

### Step 1: Extract 600-DPI Equations / Tables / Schematics (`extract_pdf_equations.py`)
Extract razor-sharp `600 DPI` ink-cropped assets either by **searching a text/equation tag** (`--search "(1)"`, `--search "Algorithm 1"`) or specifying fractional coordinates (`--crop x0,y0,x1,y1`):

```bash
# Auto-locate equation tag "(1)" across main.pdf (handles single- or two-column layouts!)
python3 <SKILL_DIR>/scripts/extract_pdf_equations.py \
  --pdf /path/to/main.pdf \
  --search "(1)" \
  --out /path/to/ppt_dir/assets/equations/eq1.png

# Or crop an explicit fractional box on a given 1-based page
python3 <SKILL_DIR>/scripts/extract_pdf_equations.py \
  --pdf /path/to/main.pdf \
  --page 4 --crop 0.10,0.18,0.90,0.34 \
  --out /path/to/ppt_dir/assets/equations/eq_custom.png
```
Copy full-resolution `.png` figures from the project's figure folder without cropping axes, colorbars, or legends, and log pixel dimensions in `asset_manifest.md`.

### Step 2: Non-Overlapping Layout & OOXML Typography
1. **One Claim / One Multi-Panel Figure per Slide**: Never stack multiple 4-panel figures onto a single slide.
2. **Decoupled Flat Containers**: Place text-free rounded cards (with PowerPoint drop shadows stripped via `a:effectLst`) behind independent child text boxes and aspect-locked image slots.
3. **Native OOXML Sub/Superscripts & Bilingual Font Tags**: Convert all `_{...}` and `^{...}` tokens to `baseline="-25000"` / `"30000"`, and write both `<a:latin>` and `<a:ea>` font tags ([slide_decoupling_and_qa.md](./references/slide_decoupling_and_qa.md)).
4. **Grounded Speaker Notes**: Populate non-cliché oral notes on every slide directly from `metrics.json` and `CONCEPTS_GUIDE.md`.

### Step 3: Automated XML & Headless Visual QA
```bash
python3 <SKILL_DIR>/scripts/audit_pptx_layout.py /path/to/ppt_dir/deck.pptx
```
Confirm `HIGH = 0` (zero canvas overflows, zero content-box overlaps, 100% speaker notes), render slide previews via `soffice -env:UserInstallation=file:///tmp/lo_prof --headless --convert-to pdf` + `pymupdf`, visually inspect with `read_file`, and log in `qa_report.md`.
