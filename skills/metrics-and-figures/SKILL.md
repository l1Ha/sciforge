---
name: metrics-and-figures
description: >-
  Domain-agnostic quantitative post-processing (metrics.json, .npz/.h5/.parquet
  caches, and auto-generated LaTeX \Metric{} macros), universal mathematical and
  statistical invariant validation (D >= |R-1|, MAE <= RMSE, CI bounds, R^2 <= 1,
  conservation/sum rules), and multi-venue publication figure pipelines (APS, AIP,
  ACS, RSC, Nature, Science, Elsevier, IEEE, SIAM). Triggers on: 汇总指标,
  生成metrics.json, 导出LaTeX数值宏, 出版级配图规范, 统一科研绘图样式, 误差棒与置信区间校验,
  authoritative metrics, export tex macros, publication figure style, Okabe-Ito.
---

# Universal Metrics, LaTeX Macros & Publication Figures (`metrics-and-figures`)

Eliminates stale numbers, statistical/metric-semantics errors, and visual inconsistency across any computational, experimental, or SciML project via **one deterministic `metrics.json` pipeline**, **optional `\Metric{}` LaTeX macro generation**, and **one shared multi-venue Matplotlib style module**.

---

## 1. Universal Mathematical & Statistical Invariants (`validate_metrics.py`)

Run [validate_metrics.py](./scripts/validate_metrics.py) on any `metrics.json` (nested to arbitrary depth by regime, dataset, Reynolds number, or model):

```bash
python3 <SKILL_DIR>/scripts/validate_metrics.py /path/to/metrics.json --max-sum-rule-pct 0.1
```

Automatically enforces six classes of invariants wherever matching keys appear:
1. **Finite Values**: Zero `NaN` or `Inf` anywhere in `metrics.json`.
2. **Curve / Field Triangle Inequality**: `D_<tag> >= |R_<tag> - 1|` (normalized $L^1$ difference always bounds net integral shift).
3. **Cauchy–Schwarz Error Inequality**: `0 <= mae <= rmse` (and `mae_<tag> <= rmse_<tag>`).
4. **Statistical Uncertainty & Confidence Intervals**: Non-negative `std` / `sem` / `err`, and `ci_low <= mean <= ci_high` (for both `{mean, ci_low, ci_high}` objects and `<k>`, `<k>_ci_low`, `<k>_ci_high` triples).
5. **Coefficient of Determination**: `r2 <= 1.0`.
6. **Conservation / Sum-Rule Residuals & Cache Sync**: `|*sum_rule_err_pct*| <= threshold` and byte-identical MD5 parity across `--sync-pair A:B` files.

---

## 2. Zero-Drift LaTeX Macro Export (`export_tex_macros.py`)

To eliminate manual number copying into tables and prose altogether, export `metrics.json` to `metrics_macros.tex`:

```bash
python3 <SKILL_DIR>/scripts/export_tex_macros.py \
  --metrics /path/to/metrics.json \
  --output /path/to/metrics_macros.tex \
  --sigfigs 4
```

Then `\input{metrics_macros.tex}` in `main.tex` and reference values directly as `\Metric{DatasetA.ModelB.rmse}` or `\Metric{BenchmarkA.SolverB.error}`!

---

## 3. Ten-Venue Journal Style & Plot Archetypes (`init_pub_style.py`)

Generate a unified journal Matplotlib module (`jcp`, `aps`, `prl`, `acs`, `rsc`, `nature`, `science`, `elsevier`, `ieee`, `siam`):

```bash
python3 <SKILL_DIR>/scripts/init_pub_style.py \
  --output /path/to/plot/style_project.py \
  --venue aps
```

### Universal Visual Standards
1. **One Method / Model = One Visual Identity**: Fixed Okabe–Ito color, linestyle, and marker across all figures in the paper; never reuse primary method colors for auxiliary parameter sweeps or grid sizes.
2. **True Print Widths & Editable Vector Fonts**: Exact single/double column widths in inches, `pdf.fonttype = 42`, `ps.fonttype = 42`, `savefig.dpi = 600`.
3. **Built-In Scientific Plot Helpers**:
   - `plot_with_band(ax, x, mean, err, style)`: Shaded $\pm 1\sigma$ / SEM / $95\%$ CI uncertainty bands (always state which error bar is plotted in the caption!).
   - `plot_convergence_slope(ax, h, err_ref, order)`: Reference $O(h^p)$ power-law guide on log–log mesh/step convergence plots.
   - `add_secondary_axis(ax, fwd, inv, label)`: Dual unit/physical coordinate axes.
4. **Post-Render Visual QA**: Export paired `.pdf` + 600-DPI `.png` and inspect every `.png` via `read_file` to verify zero legend-curve collisions and unclipped labels.

Read [metrics_and_plotting_guide.md](./references/metrics_and_plotting_guide.md) for deterministic, PDE, Monte Carlo, and SciML recipes.
