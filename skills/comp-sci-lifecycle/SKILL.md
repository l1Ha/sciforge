---
name: comp-sci-lifecycle
description: >-
  Domain-agnostic end-to-end architecture, brownfield workspace auto-discovery,
  multi-paradigm project scaffolding (simulation, PDE/CFD, DFT/MD, SciML,
  numerical algorithms), stage-gate management, and multi-agent run_workflow
  orchestration. Use when onboarding an existing research repo, starting a new
  computational/quantitative project in any language (Python, C++, Fortran,
  Julia, Rust, CUDA), or running parallel multi-agent verification workflows.
  Triggers on: 初始化科研项目, 识别现有项目结构, 搭建计算项目, 项目全流程推进,
  一体化科研工作流, initialize computational project, onboard research repo,
  research pipeline orchestration.
---

# Computational & Quantitative Project Lifecycle (`comp-sci-lifecycle`)

Connects **code & numerical models -> local/cluster/GPU runs -> authoritative `metrics.json` & statistical invariants -> publication figures -> single/multi-file LaTeX manuscripts & SI -> presentation decks** across any computational discipline and programming language.

---

## 1. Zero-Rename Brownfield Onboarding vs. Greenfield Scaffolding

### A. Onboarding an Existing Project (`discover_workspace.py`)
Never force an existing repository (`src/`, `simulations/`, `figures/`, `manuscript/paper.tex`) to rename its folders. Run the auto-discovery tool first to detect languages, build systems, figure directories, multi-file `.tex` trees, and paper genre (`imrad` vs `letter`), optionally saving `project_profile.json`:

```bash
python3 <SKILL_DIR>/scripts/discover_workspace.py --root /path/to/repo --write-profile
```

All downstream scripts in this plugin automatically read `project_profile.json` when present!

### B. Scaffolding a New Project (`bootstrap_project.py`)
For a new study, scaffold a clean workspace tailored to the research archetype (`simulation`, `algorithm`, `sciml`, `general`), primary language (`python`, `fortran`, `cpp`, `julia`, `rust`, `mixed`), and venue (`jcp`, `aps`, `prl`, `acs`, `rsc`, `nature`, `science`, `elsevier`, `ieee`, `siam`):

```bash
python3 <SKILL_DIR>/scripts/bootstrap_project.py \
  --root /path/to/new_project \
  --title "Working Title" \
  --system "System / Benchmark / Dataset" \
  --archetype sciml \
  --lang python \
  --venue ieee
```

For local-to-cluster/cloud synchronization rules (`MANIFEST.md`, zero-copy hardlink archival, `project_profile.json` schema, and the Living Documentation Triad), read [architecture_blueprint.md](./references/architecture_blueprint.md).

---

## 2. Universal Five-Stage Research Gates

| Stage | Goal | Skill / Subagent | Universal Exit Gate |
| :--- | :--- | :--- | :--- |
| **Stage 1: Code & Verification Setup** | Build clean polyglot solver/model, dry-run config validation, analytical/MMS limit & cross-method check | `hpc-solver-pipeline` / `sci-solver-architect` | Clean out-of-source build or unit test pass; `--check-input`/`--dry-run` writes `run_meta.json`/`alog.dat`; analytical/overlap test passes |
| **Stage 2: Production, Convergence & Ablation** | Run parameter sweeps, single-variable convergence (`*_override` / mesh / sample size $N$), seed ensembles, and in-place ablations | `hpc-solver-pipeline` / `sci-solver-architect` | `audit_solver_suite.py` passes; zero `NaN`/`Inf`; conservation/symmetry residuals & convergence order $p$ or $\pm\mathrm{SEM}$ recorded |
| **Stage 3: Metrics, Macros & Figures** | Consolidate all quantitative results into `metrics.json` (+ optional `metrics_macros.tex`) and render unified journal figures | `metrics-and-figures` / `sci-data-figure` | `validate_metrics.py` passes ($D \ge \|R-1\|$, $\mathrm{MAE} \le \mathrm{RMSE}$, valid CIs, conservation bounds); visual PNG inspection clean |
| **Stage 4: Manuscript, SI & Gate** | Sync `OUTLINE.md` + `CONCEPTS_GUIDE.md`, revise `.tex` (+ `\input` files & SI) in 4 passes, verify `.bib`, run 8-class gate | `manuscript-sync-gate` / `sci-manuscript-auditor` | `run_manuscript_gate.py` & `check_references.py` exit `0`; `latexmk -pdf` has 0 errors, 0 undefined refs, 0 severe overfull boxes |
| **Stage 5: Presentation & Transfer** | Extract 600-DPI equations/tables/schematics from PDF, build archetype-matched `.pptx` with speaker notes | `paper-to-slides-qa` | `audit_pptx_layout.py` reports `HIGH = 0`; headless PDF/PNG slide preview clean |

---

## 3. Multi-Agent Parallel Workflows (`run_workflow`)

Use `run_workflow` to fan out across `sci-solver-architect`, `sci-data-figure`, and `sci-manuscript-auditor` for parallel 4-angle pre-submission audits or automated post-run manuscript synchronization. See [workflow_pipelines.md](./references/workflow_pipelines.md).
