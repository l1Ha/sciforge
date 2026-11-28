<div align="center">
  <img src="assets/logo.svg" width="112" height="112" alt="SciForge Logo" />
  <h1>SciForge</h1>
  <p><strong>End-to-End Computational Science &amp; Quantitative Research Agent Suite</strong></p>
  <p>
    <a href="./README_CN.md">简体中文文档</a> ·
    <a href="#installation">Installation</a> ·
    <a href="#architecture">Architecture</a> ·
    <a href="#cli-toolkit">CLI Toolkit</a>
  </p>
  <p>
    <img src="https://img.shields.io/badge/version-2.0.0-0ea5e9" alt="Version 2.0.0" />
    <img src="https://img.shields.io/badge/license-MIT-10b981" alt="MIT License" />
    <img src="https://img.shields.io/badge/python-3.10%2B-3b82f6" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/agent--skills-compatible-8b5cf6" alt="Agent Skills Compatible" />
  </p>
</div>

---

**SciForge** turns general-purpose coding agents into a disciplined, verification-first computational research partner. Built for **computational physics & chemistry, atomistic modeling (DFT/MD/MC), continuum PDEs (CFD/FEM/optics), numerical analysis, and scientific machine learning (SciML/PINNs)**, it enforces an auditable closed loop from simulation source code to submission-ready LaTeX manuscripts and presentation slides.

## Why SciForge?

AI-assisted research projects routinely suffer from four silent failure modes:
1. **Code ↔ Equation Drift**: Sign flips, missing $2\pi$ prefactors, or mismatched boundary conditions between production code and manuscript equations.
2. **Stale Numbers & Metric Conflation**: Hand-copied table numbers surviving after a rerun, or confusing net integral shift $|R - 1|$ with $L^1$ distribution difference $D$, or $\mathrm{MAE}$ with $\mathrm{RMSE}$.
3. **Co-Varied Convergence & Unbacked Claims**: Auto-scaled grids silently changing domain size during convergence tests, or model correlations phrased as proven mechanisms without an in-place ablation.
4. **Late-Stage Editing Regressions**: Broken `\ref`/`\label` links across multi-file `.tex` + Supplementary Information, `Overfull \hbox` overflows, or overlapping low-DPI screenshots in talk slides.

SciForge eliminates these failure modes through **1 always-on integrity constitution**, **3 specialized subagents**, **5 progressive-disclosure skills**, and **9 standalone Python verification & scaffolding CLI scripts**.

---

## Architecture

```mermaid
flowchart LR
    subgraph S0["0. Onboarding / Bootstrap"]
        P0["Brownfield Auto-Discovery\ndiscover_workspace.py"] --> P1["project_profile.json\nor bootstrap_project.py"]
    end
    subgraph S1["1-2. Polyglot Compute & Verification"]
        P1 --> A["Python / C++ / Fortran / Julia / Rust / CUDA\n5-Pillar Verification Matrix + run_meta.json"]
        A --> B["Local / GPU / Slurm / PBS\naudit_solver_suite.py"]
    end
    subgraph S3["3. Authoritative Metrics & Figures"]
        B --> C["metrics.json + metrics_macros.tex\nvalidate_metrics.py (6 Invariant Classes)"]
        C --> D["11-Venue Journal Style (style_*.py)\nVector PDF + 600-DPI PNG"]
    end
    subgraph S4["4-5. Manuscript Gate & High-DPI Slides"]
        C --> E["Multi-file .tex + SI + .bib\nIMRaD / PRL-Nature Letter / Thesis"]
        D --> E
        E --> F["8-Class Regression Gate & 600-DPI Auto-Crop\nZero-Overlap .pptx QA"]
    end
```

---

## What's Included

### 1. Research Integrity Rules (`rules/AGENTS.md`)
Always-on guardrails enforcing:
- **Zero fabrication & epistemic calibration** (matching verb strength to direct calculation vs. ablation-backed inference vs. candidate hypothesis).
- **Four-way single source of truth** (`Code ↔ Equations ↔ metrics.json ↔ Manuscript/Slides`).
- **Mathematical & statistical metric invariants** ($D \ge |R - 1|$, $\mathrm{MAE} \le \mathrm{RMSE}$, `ci_low <= mean <= ci_high`, non-negative SEMs, $R^2 \le 1$, conservation bounds).
- **Decoupled single-variable convergence & seed controls** (`*_override` flags and pinned PRNG seeds).

### 2. Specialized Subagents (`agents/`)
| Agent | Role |
| :--- | :--- |
| **`sci-solver-architect`** | Polyglot solver & SciML engineer (`Makefile`, `CMake`, `pyproject.toml`, `Cargo.toml`, `Project.toml`, `fpm`); implements the 5-Pillar Verification Matrix, `run_meta.json` provenance, and Slurm/PBS/GNU Parallel job arrays. |
| **`sci-data-figure`** | Curates single-source `metrics.json` & `\Metric{}` LaTeX macros, validates statistical/physical invariants, and builds colorblind-safe Okabe–Ito figures sized to exact journal column widths. |
| **`sci-manuscript-auditor`** | Verifies code-to-equation consistency, executes the genre-aware 4-Round Scientific Editing Workflow (IMRaD, Algorithm/Benchmark, or PRL/Nature Letters), audits `.bib` files, and runs the 8-class regression gate. |

### 3. Modular Skills & CLI Toolkit (`skills/`)

| Skill | Scope | Built-in Python CLI Scripts |
| :--- | :--- | :--- |
| **`comp-sci-lifecycle`** | Zero-rename brownfield repo discovery, multi-archetype workspace scaffolding, parallel multi-agent workflows | `discover_workspace.py`, `bootstrap_project.py` |
| **`hpc-solver-pipeline`** | Polyglot build-isolation & reproducibility audit, 5-Pillar Verification Matrix, cluster/GPU templates | `audit_solver_suite.py` |
| **`metrics-and-figures`** | 6-class mathematical/statistical invariant validator, `\Metric{}` LaTeX macro generator, 11-venue plot styler | `validate_metrics.py`, `export_tex_macros.py`, `init_pub_style.py` |
| **`manuscript-sync-gate`** | Recursive `\input`/`\include` + SI expansion, multi-`.bib`/`biblatex` verifier, 8-class `.tex`/`.log` regression gate | `run_manuscript_gate.py`, `check_references.py` |
| **`paper-to-slides-qa`** | Auto-locating 600-DPI PDF equation/table cropper (`--search`), 4 talk archetypes, zero-overlap OOXML `.pptx` auditor | `extract_pdf_equations.py`, `audit_pptx_layout.py` |

---

## Installation

### Option A: Google Antigravity (Global Plugin — Recommended)
Clone directly into your global Antigravity plugins directory; all rules, subagents, and skills become active across every workspace automatically:

```bash
git clone https://github.com/l1Ha/sciforge.git ~/.gemini/config/plugins/sciforge
```

### Option B: Project-Local Installation (Team Sharing via Git)
Add SciForge to a specific repository's `.agents/plugins/` directory:

```bash
mkdir -p .agents/plugins
git clone https://github.com/l1Ha/sciforge.git .agents/plugins/sciforge
```

### Option C: Claude Code / Codex / Standalone Skills
Copy or symlink `skills/*` into `~/.claude/skills/` or `~/.codex/skills/` (and `agents/*` into `~/.claude/agents/`). All 9 Python scripts under `skills/*/scripts/` run standalone on Python 3.10+ (only `init_pub_style` outputs require `matplotlib`/`numpy`, and `extract_pdf_equations.py` uses `pymupdf` + `numpy`; all core audit & gate scripts use the Python standard library alone).

---

## CLI Toolkit Quickstart

```bash
SCIFORGE=~/.gemini/config/plugins/sciforge/skills

# 1a. Onboard an existing repository without renaming any folders
python3 "$SCIFORGE/comp-sci-lifecycle/scripts/discover_workspace.py" --root . --write-profile

# 1b. Or scaffold a new project (archetypes: simulation | algorithm | sciml | general)
python3 "$SCIFORGE/comp-sci-lifecycle/scripts/bootstrap_project.py" \
  --root ./new-study --title "Fast Spectral PDE Solver" --system "2D Navier-Stokes" \
  --archetype algorithm --lang cpp --venue siam

# 2. Generate a journal-compliant Matplotlib style sheet (jcp|aps|prl|acs|rsc|nature|science|elsevier|ieee|siam)
python3 "$SCIFORGE/metrics-and-figures/scripts/init_pub_style.py" \
  --output plot/style_siam.py --venue siam

# 3. Audit codebase build isolation, CLI/config hooks, and output NaN/Inf integrity
python3 "$SCIFORGE/hpc-solver-pipeline/scripts/audit_solver_suite.py" .

# 4. Validate metrics.json invariants & export \Metric{...} LaTeX macros
python3 "$SCIFORGE/metrics-and-figures/scripts/validate_metrics.py" metrics.json
python3 "$SCIFORGE/metrics-and-figures/scripts/export_tex_macros.py" \
  --metrics metrics.json --output metrics_macros.tex --sigfigs 4

# 5. Run bibliography checks & the 8-class LaTeX manuscript regression gate
python3 "$SCIFORGE/manuscript-sync-gate/scripts/check_references.py" --root .
python3 "$SCIFORGE/manuscript-sync-gate/scripts/run_manuscript_gate.py" --root .

# 6. Auto-locate & crop Eq. (1) at 600 DPI from main.pdf and audit a .pptx presentation
python3 "$SCIFORGE/paper-to-slides-qa/scripts/extract_pdf_equations.py" \
  --pdf main.pdf --search "(1)" --out slides/assets/equations/eq1.png
python3 "$SCIFORGE/paper-to-slides-qa/scripts/audit_pptx_layout.py" slides/talk.pptx
```

---

## License

Released under the [MIT License](./LICENSE).
