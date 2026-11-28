# Universal Scientific Writing, Epistemic Audit & Domain Checklists

Applicable across physical sciences, theoretical/computational chemistry, materials modeling, continuum engineering (CFD/FEM), applied mathematics, and scientific machine learning (SciML).

---

## 1. Seven Non-Negotiable Scientific-Integrity Rules

1. **No fabrication**: Never invent values, error bars, confidence intervals, timings, convergence rates, citations, or mechanisms.
2. **No causal upgrade**: Do not rewrite a correlation or model-dependent behavior as a demonstrated mechanism unless backed by an in-place ablation or control test.
3. **No novelty/SOTA upgrade**: Reserve *first*, *unprecedented*, *novel*, and *state-of-the-art* for documented,commensurate literature/benchmark comparisons.
4. **No precision upgrade**: Match significant figures to numerical discretization or statistical error ($\pm \mathrm{SEM}$ / CI).
5. **No scope upgrade**: Bound conclusions to the tested dimensionality, equations, potential/dataset, and parameter regime.
6. **No hidden repair**: Resolve discrepancies between code, equations, `metrics.json`, figures, and prose before editing language.
7. **Unresolved is acceptable**: Explicitly state which secondary hypotheses or additional parameter regimes remain open.

---

## 2. Genre-Specific Structural Models

- **Standard IMRaD (`jcp`, `aps`, `acs`, `rsc`, `ieee`)**:
  - *Intro (4 paragraphs)*: Scientific context & observables -> Bottleneck -> Literature & explicit non-self-defeating gap -> Present method & roadmap (no Results numbers).
  - *Methods*: Governing formulation -> Numerical/algorithmic protocol -> Baselines, ablations, & error metrics.
  - *Results*: Organized by scientific questions (`Phenomenon -> Quantitative anchor -> Control/ablation -> Mechanism -> Implication`), never as a code-log tour of files.
  - *Discussion & Conclusions*: Cross-regime synthesis, scaling/complexity tradeoffs, and explicit model limitations; concise Conclusion ($\le 200$ words) answering the Intro question with zero newly introduced numbers.
- **Sectionless Letters (`prl`, `nature`, `science`)**:
  - Immediate broad significance in ¶1; self-contained logical transitions replacing section headers; essential numerical/experimental controls summarized quantitatively in the main text and proven in Methods / Supplemental Material.
- **Algorithm / Numerical Analysis (`siam`, `elsevier` CPC / J. Comput. Phys.)**:
  - Mathematical formulation & stability/consistency properties -> Algorithmic complexity ($O(\cdot)$ time/memory) -> Analytical/MMS order-of-accuracy verification -> Challenging benchmark suite & cost–accuracy Pareto comparison.

---

## 3. Pluggable Domain Verification Checklists

Select the checklist matching the current project's domain:

### A. Quantum, Atomic, Molecular & Electronic Structure
- Coordinate frame, reduced masses, electronic/spin statistical weights, energy zeros, and units ($E_h, \mathrm{eV}, \mathrm{cm}^{-1}$).
- Basis set / grid cutoffs, active space / functional & dispersion corrections, CAPs, asymptotic matching windows, unitarity / sum-rule conservation, and coherent vs. incoherent channel summation.

### B. Atomistic MD, Monte Carlo & Statistical Mechanics
- Ensemble (`NVE`, `NVT`, `NPT`, $\mu VT$), thermostat/barostat time constants, cutoff radii & long-range electrostatics (PME/Ewald), time step vs. fastest vibrational period.
- Equilibration discard window, autocorrelation / block-averaging time, number of independent replicas, finite-size scaling ($L \to \infty$), and free-energy hysteresis checks.

### C. Continuum PDEs, CFD, Optics & Solid Mechanics
- Nondimensional groups ($\mathrm{Re}, \mathrm{Ma}, \mathrm{Kn}, \mathrm{Pe}$), boundary & initial conditions, conservation form (mass/momentum/energy/divergence-free), CFL number, shock/interface capturing or stabilization, and 3-grid Richardson convergence order $p$.

### D. Scientific Machine Learning (SciML / PINNs / Neural Potentials)
- Exact train / validation / test split protocol preventing data leakage (split by trajectory, crystal prototype, or out-of-distribution regime rather than correlated random frames!).
- Loss function weights, architecture parameter count, optimizer schedule, multi-seed mean $\pm$ SEM/SD, physical symmetry/equivariance & energy-force conservation ($F = -\nabla E$), and inference speed vs. classical solver baseline on explicitly named hardware.
