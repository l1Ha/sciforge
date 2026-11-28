# Universal Quantitative Metrics & Visualization Guide

Covers deterministic simulations (PDEs, quantum/classical dynamics, electronic structure) and stochastic / data-driven studies (Monte Carlo, MD ensembles, SciML, experimental benchmarks).

---

## 1. Choosing & Reporting the Right Discrepancy Metric

| Domain / Data Type | Primary Metrics | Mathematical Invariant | Mandatory Disclosure |
| :--- | :--- | :--- | :--- |
| **Continuous spectra / distributions / PDE profiles** | Integral ratio $R = \int f / \int f_{\mathrm{ref}}$, normalized $L^1$ difference $D = \int \|f - f_{\mathrm{ref}}\| / \int \|f_{\mathrm{ref}}\|$ | $D \ge \|R - 1\|$ | Quadrature rule & integration domain |
| **Pointwise regression / potential fitting / SciML** | $\mathrm{MAE} = \frac{1}{N}\sum \|e_i\|$, $\mathrm{RMSE} = \sqrt{\frac{1}{N}\sum e_i^2}$, $R^2$ | $0 \le \mathrm{MAE} \le \mathrm{RMSE}$, $R^2 \le 1$ | Units, test split definition ($N_{\mathrm{test}}$), out-of-distribution vs. in-distribution |
| **Mesh / time-step convergence** | $L^2$ or $L^\infty$ error vs. step $h$; order $p = \frac{\ln(e_1/e_2)}{\ln(h_1/h_2)}$ | $p > 0$ matching scheme order | Which other parameters were held fixed (`*_override`) |
| **Monte Carlo / MD / multi-seed ensembles** | Sample mean $\bar{x}$, SD $s$, $\mathrm{SEM} = s/\sqrt{M}$, $95\%$ CI $[\mathrm{ci}_{\mathrm{low}}, \mathrm{ci}_{\mathrm{high}}]$ | $\mathrm{ci}_{\mathrm{low}} \le \bar{x} \le \mathrm{ci}_{\mathrm{high}}$, $\mathrm{SEM} \le s$ | Number of independent seeds/blocks $M$ & block-averaging decorrelation time |

---

## 2. Four Canonical Multi-Panel Figure Archetypes

1. **Cross-Method & Ablation Benchmark ($2\times 2$)**:
   - `(a)` Primary observable across methods; `(b)` Secondary/complementary observable; `(c)` In-place mechanism ablation vs. analytical/limiting baseline; `(d)` Conservation law / residual / time-domain diagnostic.
2. **Numerical Convergence & Cost–Accuracy Pareto ($1\times 2$ or $2\times 2$)**:
   - `(a)` Log–log error $\|u_h - u_{\mathrm{ref}}\|$ vs. mesh/step $h$ with `plot_convergence_slope(ax, h, anchor, p)` guide line; `(b)` Error vs. wall-clock CPU/GPU time (Pareto frontier across algorithms).
3. **SciML / Potential Fitting Parity & Residual Diagnostic ($1\times 2$)**:
   - `(a)` Parity scatter/hexbin ($y_{\mathrm{pred}}$ vs. $y_{\mathrm{ref}}$) with exact $y=x$ diagonal and inset $\mathrm{MAE}$/$\mathrm{RMSE}$ from `metrics.json`; `(b)` Error distribution or error vs. physical coordinate/regime.
4. **2D Phase Diagram / Spatiotemporal Field**:
   - Use perceptually uniform colormaps (`viridis`, `cividis`, `plasma`, or diverging `RdBu_r` centered strictly at `0` via `TwoSlopeNorm(vcenter=0)`). Always label colorbar units explicitly.
