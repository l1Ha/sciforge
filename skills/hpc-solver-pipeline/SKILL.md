---
name: hpc-solver-pipeline
description: >-
  Polyglot scientific software, numerical solver, and SciML engineering standard
  (Python/JAX/PyTorch, C/C++/CUDA, Fortran, Julia, Rust, MATLAB) across local
  multi-core/GPU and HPC schedulers (Slurm, PBS, LSF, GNU Parallel). Covers
  out-of-source build hygiene, unified dry-run/provenance CLI (run_meta.json),
  the 5-pillar verification matrix (analytical/MMS limit, cross-solver check,
  conservation/symmetry invariants, decoupled convergence order & seed SEM,
  in-place ablation), and zero-copy dataset archival. Triggers on: 求解器构建,
  科学计算代码规范, 收敛性测试, 消融实验设计, 集群作业脚本, 多语言代码审计,
  solver architecture, scientific code audit, convergence order, HPC/GPU pipeline.
---

# Polyglot Scientific Solver & Compute Pipeline (`hpc-solver-pipeline`)

Establishes language-agnostic software hygiene, reproducible execution metadata, and rigorous numerical/statistical verification across simulation, numerical analysis, and SciML codebases.

---

## 1. The Five-Pillar Universal Verification Matrix

Design every computational project so its claims rest on five independent, machine-checkable pillars:

1. **Pillar 1 — Analytical / Manufactured-Solution (MMS) Limit**:
   - Validate every solver on at least one closed-form or manufactured exact limit (e.g., constant/harmonic/Eckart potential, Poiseuille/Taylor–Green flow, linear Gaussian model, toy synthetic ground truth) before running complex regimes.
2. **Pillar 2 — Cross-Formulation / Baseline Equivalence**:
   - Cross-check two distinct algorithms in an overlapping regime (e.g., time-domain vs. stationary/frequency-domain, iterative/matrix-free vs. dense exact on small $N$, Monte Carlo vs. deterministic PDE, neural surrogate vs. reference solver).
   - Document an explicit **Normalization & Unit Contract** (SI, CGS, atomic, or dimensionless; $2\pi$ Fourier conventions; extensive vs. intensive normalization) and verify agreement to target tolerance.
3. **Pillar 3 — Physical Invariants, Symmetries & Positivity**:
   - Log conservation residuals (energy, mass, probability/norm, charge, momentum, detailed balance), symmetries (rotational/translational/permutation equivariance), and positivity/bounds at runtime.
4. **Pillar 4 — Decoupled Single-Variable Convergence & Uncertainty**:
   - **Prevent co-variation traps**: When codes auto-scale domain size, CFL time step, or learning-rate schedules with physical/model parameters, provide explicit override controls (`dt_override`, `nx_override`, `tol_override`, fixed `seed`) so convergence tables vary **strictly one parameter at a time**.
   - Compute empirical convergence order $p = \ln(\|e(h_1)\|/\|e(h_2)\|) / \ln(h_1/h_2)$ for deterministic solvers, and report multi-seed ensemble mean $\pm$ SEM / $95\%$ CI for stochastic/MC/SciML runs.
5. **Pillar 5 — In-Place Mechanism Ablation**:
   - Implement clean config switches (`disable_term_X = true`, `ablate_coupling = true`) inside the *same* codebase so causal mechanism claims compare identical grids, splits, and random seeds.

---

## 2. Polyglot Build Isolation & Provenance CLI Contract

### Supported Languages & Out-of-Source Isolation
- **Python (`pyproject.toml` / `uv` / `pytest`)**: Source in `src/<pkg>/`, tests in `tests/`, configs in `configs/`; keep `.pt`/`.ckpt`/`__pycache__` out of VCS.
- **C / C++ / CUDA (`CMakeLists.txt` / `Makefile`)**: Out-of-source `cmake -B build && cmake --build build`; zero `.o`/binaries in `src/`.
- **Fortran (`Makefile` / `fpm.toml`)**: Isolate all `.o` and `.mod` files in `obj/` (`-Jobj` / `-module obj`) in topological module order.
- **Rust (`Cargo.toml`) / Julia (`Project.toml`)**: Standard `target/` isolation and `Manifest.toml` environment pinning.

### Mandatory Entry-Point Contract
Every production executable or CLI runner (`python -m pkg.run`, `./solver.x`, `julia --project scripts/run.jl`) should support:
- `--check-input` / `--dry-run`: Validate config/namelist/YAML/JSON, write resolved parameters + git SHA + software/hardware metadata to `run_meta.json` (or `alog.dat`), and exit `0`.
- `--count-tasks` and `--slice <start> <end>` (or `--task-id <id>`): Run embarrassingly parallel parameter points, trajectories, k-points, or random seeds cleanly across GNU Parallel, Slurm, PBS, or LSF without output filename collisions.

Read [solver_engineering_standard.md](./references/solver_engineering_standard.md) and [templates_makefile_slurm.md](./references/templates_makefile_slurm.md) for mathematical guardrails and polyglot templates (Python CLI + `run_meta.json`, CMake, Fortran Makefile, Slurm GPU/CPU arrays, PBS, GNU Parallel).

---

## 3. Auditing Any Scientific Codebase

Run [audit_solver_suite.py](./scripts/audit_solver_suite.py) on any workspace or code directory (`codes/`, `src/`, or repo root):

```bash
python3 <SKILL_DIR>/scripts/audit_solver_suite.py /path/to/workspace_or_code_dir
```
Auto-detects Python, C/C++/CUDA, Fortran, Julia, and Rust layouts; verifies artifact isolation, config/dry-run & override/seed hooks, and scans `.dat`/`.csv`/`.json` outputs for `NaN`/`Inf` corruption.
