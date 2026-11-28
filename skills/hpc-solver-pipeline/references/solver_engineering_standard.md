# Domain-General Numerical Verification & Reproducibility Standard

Applicable across **PDEs/CFD/FEM, quantum & atomistic simulations (DFT/MD/MC/TDWP), dynamical systems, optimization, and scientific machine learning (SciML)**.

---

## 1. Universal Numerical Guardrails Across Disciplines

### A. Overdetermined Least-Squares Extraction Over Pointwise Matching
Whenever extracting asymptotic coefficients, decay rates, spectral residues, or continuum phase shifts from numerical fields:
- Avoid 2-point finite-difference or $2\times 2$ Wronskian determinants at arbitrary grid points (which suffer catastrophic cancellation near nodes).
- Fit basis functions across a multi-point window via linear least squares / QR / SVD, and vary the window bounds to record extraction sensitivity directly.

### B. Smooth Windowing & Recurrence / Aliasing Control
- **Time- / Frequency-Domain Transforms**: Apply smooth turn-on ramps ($\sin^2$ or Hann/Tukey tapers) to external sources or truncated time series to suppress $O(1/\omega)$ Gibbs spectral leakage.
- **Discretized Continua / Periodic Boxes**: Monitor wrap-around / Poincare recurrence times ($T_{\mathrm{rec}} = 2\pi/\Delta E$ for discretized spectra; $L / c_{\max}$ for periodic FFT/spectral boxes) so simulation times never exceed causal domain bounds without commensurate mesh/CAP refinement.

### C. Empirical Order of Accuracy ($p$) & Richardson Extrapolation
For deterministic PDE/ODE/quadrature solvers on grid/step sequence $h, h/r, h/r^2$ ($r = 2$):
- When exact solution $u_*$ is known: $p = \ln(\|u_h - u_*\| / \|u_{h/r} - u_*\|) / \ln r$.
- When exact solution is unknown (three-grid self-convergence):
  $$p = \frac{\ln\!\bigl(\|u_h - u_{h/r}\| / \|u_{h/r} - u_{h/r^2}\|\bigr)}{\ln r}.$$
  Always verify that measured $p$ matches the theoretical order of the scheme (e.g., $p \approx 2$ for Strang/Crank–Nicolson, $p \approx 4$ for Numerov/RK4) — a drop to $p \approx 1$ immediately diagnoses a boundary-condition, source-term, or discontinuity bug!

### D. Stochastic / Monte Carlo / SciML Reproducibility Hygiene
- Pin and log **all** PRNG seeds (`python`, `numpy`, `torch`/`jax`, C++/Fortran RNG state) in `run_meta.json`.
- Report metrics over $M \ge 3$–$10$ independent seeds or cross-validation folds with explicit uncertainty convention ($\bar{x} \pm \mathrm{SEM}$ or $95\%$ bootstrap CI), and verify strict train/validation/test leakage prevention (e.g., grouping molecular conformations or trajectory frames by system/trajectory rather than random frame split!).

### E. Structured Provenance Log (`run_meta.json`)
Every production run writes a compact provenance file alongside its outputs:
```json
{
  "git_commit": "a1b2c3d",
  "dirty_worktree": false,
  "command": "python -m solver.run --config configs/prod.json --seed 42",
  "timestamp_utc": "2026-11-28T08:00:00Z",
  "resolved_config": {"nx": 512, "dt": 0.01, "ablate_nonlocal": false},
  "invariants": {"max_conservation_err": 1.2e-11, "nan_count": 0}
}
```
