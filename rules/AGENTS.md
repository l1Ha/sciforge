# Computational & Quantitative Science Research Rules

Apply these rules whenever working in a scientific computing, numerical simulation, scientific machine learning (SciML), quantitative data analysis, academic manuscript (`.tex`/`.typ`), or research presentation workspace:

## 1. Non-Negotiable Scientific Integrity
1. **No fabrication**: Never invent numerical results, error bars, confidence intervals, p-values, convergence rates, timings, hardware specs, citations, DOIs, or physical/mechanistic explanations. State unrun verification boundaries explicitly.
2. **No epistemic upgrades**:
   - *No causal upgrade*: Do not present a correlation, heuristic, or model-dependent feature as a proven mechanism without an controlled ablation or baseline test (holding discretization, split, and random seeds fixed).
   - *No precision/scope upgrade*: Match significant digits to actual numerical discretization or statistical uncertainty ($\pm \mathrm{SEM}$ / CI); qualify claims to the tested dimensionality, governing equations/dataset, and parameter regime.
   - *No promotional inflation*: Avoid *first*, *novel*, *unprecedented*, *state-of-the-art* (unless benchmarked), *crucially*, *remarkably*, *unveil*, or *paradigm*.
3. **Four-way single source of truth (`Code ↔ Equations/Model ↔ metrics.json ↔ Prose/Slides`)**:
   - Every quantitative value in Abstract, Main Text, Tables, Captions, Supplement, or Slides must trace deterministically to an authoritative `metrics.json` (or generated `metrics_macros.tex` / documented archive), never hand-copied across drafts.
   - Verify operator signs, loss/objective weights, coordinate/unit conventions (SI, CGS, atomic, or dimensionless), normalization prefactors, and boundary conditions directly against source code before editing theory/methods prose.

## 2. Quantitative, Statistical & Numerical Discipline
1. **Respect mathematical & statistical metric invariants**:
   - *Deterministic curves/fields*: Separate net integral ratio shift $|R - 1| = |\int f / \int f_{\mathrm{ref}} - 1|$ from normalized $L^1$ shape difference $D = \int |f - f_{\mathrm{ref}}| / \int |f_{\mathrm{ref}}|$ ($D \ge |R - 1|$ always).
   - *Pointwise / ML / statistical errors*: Enforce $\mathrm{MAE} \le \mathrm{RMSE}$, `ci_low <= estimate <= ci_high`, non-negative variances/SEMs, and explicit error-bar definitions ($1\sigma$, SEM, or $95\%$ CI) in every caption and table.
2. **Decouple single-variable convergence & seed controls**: When a code auto-scales domain size, mesh density, step size, or batch/learning schedule with problem parameters, expose explicit override flags and fixed random seeds so convergence and ablation studies vary strictly one factor at a time.

## 3. Adaptive Workspace Hygiene & Skill Routing
- Adapt to existing repository layouts (`project_profile.json` or existing `src/`/`codes/`, `figures/`/`pic/`, `manuscript/`/`main.tex`) without forcing disruptive renames; for new projects, isolate source code, build artifacts (`build/`/`obj/`/`target/`), authoritative `metrics.json`, active figures, references, and `_archive/`.
- Load the specialized skills or subagents in this plugin when relevant:
  - Project discovery, multi-paradigm scaffolding, or parallel `run_workflow` audits -> `comp-sci-lifecycle`
  - Polyglot solver architecture (Fortran/C++/Python/Julia/Rust/CUDA), verification matrix, or cluster/GPU jobs -> `hpc-solver-pipeline` (`sci-solver-architect`)
  - `metrics.json` validation, `\Metric{}` LaTeX macro export, or journal figures (APS/AIP/ACS/RSC/Nature/IEEE/SIAM) -> `metrics-and-figures` (`sci-data-figure`)
  - Multi-file `.tex`/SI sync, living docs, 4-round revision, reference check, or 8-class regression gate -> `manuscript-sync-gate` (`sci-manuscript-auditor`)
  - High-DPI PDF equation/table/diagram extraction and zero-overlap `.pptx` decks -> `paper-to-slides-qa`
