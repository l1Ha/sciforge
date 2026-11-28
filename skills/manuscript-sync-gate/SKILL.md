---
name: manuscript-sync-gate
description: >-
  Cross-disciplinary code-equation-data-LaTeX synchronization, multi-file .tex
  (\input/\include + Supplementary Information) and multi-.bib verification,
  genre-aware 4-round scientific editing (IMRaD, algorithm/benchmark papers,
  PRL/Nature sectionless Letters, Chinese/English theses), and 8-class automated
  regression gating. Triggers on: 论文四轮审校, 回归门控, 检查公式与代码一致性,
  核对正文与metrics数据, 多文件LaTeX核查, 参考文献核验, manuscript regression gate,
  code-equation sync, scientific paper audit.
---

# Universal Manuscript Sync, 4-Round Audit & Regression Gate (`manuscript-sync-gate`)

Synchronizes source code, `metrics.json` (and `metrics_macros.tex`), living project guides (`OUTLINE.md`, `CONCEPTS_GUIDE.md`, `review_audit.md`), `.bib` databases, and single- or multi-file LaTeX manuscripts (`main.tex` + `\input` sections + Supplementary Information) across any scientific discipline and journal format.

> **Skill Interoperability**: Acts as the quantitative & structural truth gate; combines cleanly with `science-research-writing`, `humanizer`, `latex-paper-en`, `venue-templates`, and `paper-audit` / `academic-paper-reviewer`.

---

## 1. Pre-Edit Synchronization: Code ↔ Equations ↔ `metrics.json`

1. **Source Code ↔ Mathematical Formulation**:
   - Verify operator signs, objective/loss weights, $2\pi$ / Fourier conventions, discretization stencils, unit systems (SI, CGS, atomic, dimensionless), hyperparameters, and boundary conditions directly against source files.
2. **Prose / Tables / SI ↔ `metrics.json`**:
   - Trace every number, uncertainty ($\pm \mathrm{SD}$, $\pm \mathrm{SEM}$, or $95\%$ CI), inequality, and ordered tuple across Abstract, Main Text, Tables, Captions, and Supplement to `metrics.json` (or `\Metric{...}` macros).
   - Never confuse $|R - 1|$ with $D$, or $\mathrm{MAE}$ with $\mathrm{RMSE}$, or standard deviation with standard error of the mean.

---

## 2. Genre-Aware Four-Round Revision Workflow

Adapt structural rules to `--mode imrad` (JCP, PRA/PRB, JCTC, CPC, IEEE, SIAM), `--mode letter` (PRL, Nature, Science), or `--mode chinese` (full details & 4 domain checklists in [scientific_writing_and_audit.md](./references/scientific_writing_and_audit.md)):

1. **Round 1 — Macro Architecture & Paragraph Anatomy**:
   - *IMRaD / Benchmark*: 4-paragraph Introduction funnel ending in a non-self-defeating gap; zero Results-number echoing in Intro/Discussion/Conclusions; one claim per paragraph (`Claim -> Evidence -> Mechanism/Analysis -> Scope`).
   - *Sectionless Letter (`PRL` / `Nature`)*: Immediate broad significance in ¶1, compact self-contained evidence arc across 3–4 figures, essential technical controls linked to Methods/SI without leaving claims unsubstantiated.
2. **Round 2 — Claim–Evidence & Epistemic Calibration**:
   - Enforce the 7 integrity rules (no fabrication, no causal/novelty/precision/scope upgrades, no hidden repair, unresolved is acceptable) and 7-class uncertainty taxonomy.
3. **Round 3 — Domain-Standard Prose & De-AI**:
   - Old-to-New flow; split overloaded (`>45`-word) sentences; fix dangling participles and comma splices; unify model/method aliases across text and figure legends; remove AI clichés (*"not X, but Y"*, *"crucially"*, *"remarkably"*, *"unveil"*, *"paradigm"*).
4. **Round 4 — Multi-Bib Check, 8-Class Regression Gate & Clean Build**:
   - Verify `.bib` math balance and capitalization protection, run both gate scripts below, compile cleanly with `latexmk -pdf`, and record changes in `review_audit.md` ([living_docs_templates.md](./references/living_docs_templates.md)).

---

## 3. Multi-File Reference & Regression Gate Scripts

Both scripts automatically honor `project_profile.json` (if present) and recursively expand `\input{...}` / `\include{...}` across multi-file manuscripts:

### A. Multi-Bib & PDF Corpus Verifier
Supports `\bibliography{...}` and `biblatex` `\addbibresource{...}`:
```bash
python3 <SKILL_DIR>/scripts/check_references.py --root /path/to/project
```

### B. 8-Class Regression Gate (`[A]`–`[H]`, `imrad` / `letter` / `chinese` auto-mode)
Checks `[A]` cache sync, `[B]` universal `metrics.json` invariants ($D \ge |R-1|$, $\mathrm{MAE} \le \mathrm{RMSE}$, CIs), `[C]` retired phrases/AI clichés, `[D]` duplicated prose, `[E]` cross-file `\ref`/`\label` (+ optional `--supp` SI labels), `[F]` `gate_config.json` needles, `[G]` genre-aware sentinels & brace balance, and `[H]` `.log` errors/undefined refs/overfull boxes:
```bash
python3 <SKILL_DIR>/scripts/run_manuscript_gate.py --root /path/to/project
```
