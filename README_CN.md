<div align="center">
  <img src="assets/logo.svg" width="112" height="112" alt="SciForge Logo" />
  <h1>SciForge（简体中文说明）</h1>
  <p><strong>跨学科计算科学与定量科研全链路智能体套件</strong></p>
  <p><a href="./README.md">English README</a></p>
</div>

---

**SciForge** 是一套**领域无关、多语言兼容、同时支持存量仓库与新建课题**的一体化科研智能体插件。适用于**理论与计算物理/化学、原子分子与材料模拟（DFT/MD/MC）、连续介质与偏微分方程（CFD/FEM/光学）、数值分析算法以及科学机器学习（SciML/PINNs/势能面拟合）**，打通 **「数值/算法代码 → 本地或集群大规模计算 → 权威指标与统计检验 → 顶刊级配图 → 多文件 LaTeX/SI 审校门控 → 高清学术汇报 PPT」** 闭环。

## 核心亮点

1. **零改名接入存量仓库（`discover_workspace.py`）**：自动识别任意已有项目的编程语言、构建系统、`src/`/`figures/`/`manuscript/` 路径及论文体裁（常规 IMRaD / PRL·Nature 无章节号快报 / 中文论文），生成 `project_profile.json`。
2. **多语言与五维数值验证矩阵（`hpc-solver-pipeline`）**：原生支持 **Python、C/C++/CUDA、Fortran、Julia、Rust、MATLAB**，内置「解析/构造解极限、跨方法互检、守恒律与对称性、单变量解耦收敛阶 $p$ 与随机种子标准误、原位消融开关」五维验证标准及本地多核 / Slurm / PBS 作业模板。
3. **普适数学/统计不变量与 LaTeX 宏导出（`metrics-and-figures`）**：自动校验 $D \ge |R - 1|$、$\mathrm{MAE} \le \mathrm{RMSE}$、置信区间 `ci_low <= mean <= ci_high`、$R^2 \le 1$ 与守恒残差；支持一键将 `metrics.json` 导出为 `\Metric{...}` LaTeX 宏，并提供 **APS / PRL / AIP / ACS / RSC / Nature / Science / Elsevier / IEEE / SIAM** 等 11 套出版级绘图样式。
4. **多文件 LaTeX 四轮审校与八类回归门控（`manuscript-sync-gate`）**：递归解析 `\input`/`\include` 多文件手稿与补充材料（SI），支持多 `.bib` 与 `biblatex`，自动拦截断链引用、未引用公式/图表、重复长句、AI 套话与 `Overfull \hbox` 排版越界。
5. **600 DPI 自动寻址切片与零重叠 PPT 审计（`paper-to-slides-qa`）**：支持 `--search "(1)"` 自动识别单/双栏 PDF 公式或表格并按墨迹边界精裁 600 DPI 切片，内置 OOXML 零重叠、上下标与备注完整性审计。

## 一键安装

### Google Antigravity 全局安装（推荐，对本机所有项目自动生效）
```bash
git clone https://github.com/l1Ha/sciforge.git ~/.gemini/config/plugins/sciforge
```

### Claude Code / Codex / 独立命令行使用
可将 `skills/*` 软链接或复制到 `~/.claude/skills/` 或 `~/.codex/skills/`；所有核心审计与门控脚本仅依赖 Python 3.10+ 标准库，开箱即用。

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
