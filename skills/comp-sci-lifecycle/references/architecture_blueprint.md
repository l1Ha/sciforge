# Universal Research Workspace & Data Provenance Blueprint

Designed to scale across **quantum/atomistic simulations, continuum PDEs/CFD, computational materials, statistical mechanics, numerical analysis, and scientific machine learning (SciML)** — supporting both **new greenfield projects** and **existing brownfield repositories**.

---

## 1. Adaptive Path Mapping (`project_profile.json`)

Existing repositories often use `src/` instead of `codes/`, `figures/` instead of `pic/`, or `manuscript/paper.tex` instead of `main.tex`. Run `discover_workspace.py --write-profile` to generate `project_profile.json` at the workspace root:

```json
{
  "project_name": "my-research-repo",
  "archetype": "sciml",
  "languages": ["python", "cpp"],
  "venue": "ieee",
  "manuscript_mode": "imrad",
  "paths": {
    "code_dir": "src",
    "plot_dir": "scripts/plot",
    "figure_dir": "figures",
    "references_dir": "references",
    "metrics_file": "results/metrics.json",
    "tex_file": "manuscript/paper.tex",
    "supp_tex_file": "manuscript/supplement.tex",
    "bib_files": ["manuscript/refs.bib"]
  }
}
```
All gate tools (`audit_solver_suite.py`, `validate_metrics.py`, `run_manuscript_gate.py`, `check_references.py`) inspect `project_profile.json` automatically when present, requiring **zero folder renaming**.

---

## 2. Compute Cluster / GPU Storage <-> Manuscript Repo Separation

Separate **high-volume raw outputs** (trajectories, wavefunctions, volumetric meshes, model checkpoints) from **lightweight, Git-friendly authoritative artifacts**:

1. **On Compute Storage (`data_final/` + `MANIFEST.md`)**:
   - Freeze verified production runs into categorized subdirectories using zero-copy hardlinks (`cp -al <run_dir> <data_final/category/run_name>`) alongside `run_meta.json` / `alog.dat` recording git commit SHA, software environment, hardware, seeds, and resolved parameters.
   - Explicitly list superseded prototype codes or invalidated runs under **"Retired / Do NOT Use"** in `MANIFEST.md` so no downstream script accidentally mixes incompatible runs.
2. **In Active Manuscript Workspace**:
   - Keep clean source code + unit/smoke tests, `metrics.json` (+ optional `metrics_macros.tex`), compact `.npz`/`.h5`/`.parquet` plot caches, active `.pdf` + 600-DPI `.png` figures, and `.tex`/`.bib` sources.
   - Quarantine superseded manuscript snapshots, dropped SI figures, and exploratory scripts inside `_archive/`.

---

## 3. The Living Documentation Triad

1. **`OUTLINE.md`**: Maps every section/block (IMRaD, Algorithm/Benchmark, or sectionless PRL/Nature Letter) to its single claim, attached figures/tables, and length budget.
2. **`CONCEPTS_GUIDE.md`**: Unskipped derivations, coordinate/unit/Fourier/loss conventions, the 5-pillar verification matrix, and canonical domain terminology.
3. **`references/docs/review_audit.md`**: Chronological verification ledger recording `file:line` equation audits, metric updates, build/gate passes, and explicit boundaries for any unrun experiments.
