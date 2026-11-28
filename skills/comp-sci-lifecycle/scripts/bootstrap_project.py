#!/usr/bin/env python3
"""Scaffold a domain-general computational or quantitative science workspace.

Supports multiple research archetypes (simulation, algorithm, sciml, general),
languages (python, fortran, cpp, julia, rust, mixed), and 10 journal families.
Safe by default: never overwrites existing files unless --force is passed.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

VENUE_NAMES = {
    "jcp":      ("The Journal of Chemical Physics (AIP / REVTeX 4.2)", "imrad"),
    "aps":      ("Physical Review A/B/E/X (APS / REVTeX 4.2)", "imrad"),
    "prl":      ("Physical Review Letters (APS Letter Mode)", "letter"),
    "acs":      ("ACS (JCTC / JACS / J. Phys. Chem.)", "imrad"),
    "rsc":      ("RSC (PCCP / Chemical Science)", "imrad"),
    "nature":   ("Nature Portfolio (Results-First / Methods-After)", "letter"),
    "science":  ("Science / Science Advances", "letter"),
    "elsevier": ("Elsevier (Comput. Phys. Commun. / J. Comput. Phys.)", "imrad"),
    "ieee":     ("IEEE Transactions / Conference", "imrad"),
    "siam":     ("SIAM J. Sci. Comput. / Numer. Anal.", "imrad"),
}

ARCHETYPE_MODULES = {
    "simulation": "01_Primary_Solver,02_CrossCheck_Solver,03_Baseline_Reference",
    "algorithm":  "01_Proposed_Method,02_Exact_or_Dense_Ref,03_Literature_Baselines",
    "sciml":      "01_Data_and_Features,02_Model_Training,03_Baselines_and_Ablations",
    "general":    "01_Core_Method,02_Validation_and_Controls",
}


def write_safe(path: Path, content: str, force: bool, dry_run: bool, created: list, skipped: list):
    if path.exists() and not force:
        skipped.append(str(path))
        return
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    created.append(str(path))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="Target workspace root directory")
    ap.add_argument("--title", default="Working Manuscript Title", help="Project or manuscript title")
    ap.add_argument("--system", default="Target System / Benchmark", help="System, equation, or benchmark dataset")
    ap.add_argument("--archetype", choices=sorted(ARCHETYPE_MODULES), default="simulation", help="Research archetype")
    ap.add_argument("--lang", choices=("python", "fortran", "cpp", "julia", "rust", "mixed"), default="python")
    ap.add_argument("--venue", choices=sorted(VENUE_NAMES), default="jcp", help="Target venue family")
    ap.add_argument("--solvers", default=None, help="Optional comma-separated module folders under codes/")
    ap.add_argument("--hpc-archive", default="cluster:/scratch/user/project/data_final/", help="Data archive URI")
    ap.add_argument("--force", action="store_true", help="Overwrite existing template files")
    ap.add_argument("--dry-run", action="store_true", help="Preview files without writing")
    args = ap.parse_args()

    root = args.root.resolve()
    venue_label, ms_mode = VENUE_NAMES[args.venue]
    mod_str = args.solvers or ARCHETYPE_MODULES[args.archetype]
    modules = [s.strip() for s in mod_str.split(",") if s.strip()]
    today = date.today().isoformat()

    dirs = [
        root / "codes" / "04_Postprocess_and_Metrics",
        root / "plot",
        root / "pic",
        root / "references" / "docs",
        root / "_archive" / "01_old_manuscripts_and_audits",
        root / "_archive" / "02_supplementary_removed",
        root / "_archive" / "03_legacy_scripts",
    ]
    sub_folders = ("src", "tests", "configs") if args.lang in ("python", "julia", "rust") else ("src", "app", "examples")
    for m in modules:
        for sub in sub_folders:
            dirs.append(root / "codes" / m / sub)

    if not args.dry_run:
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)

    created, skipped = [], []

    readme = f"""# {args.title} (`{root.name}`)

Research workspace for *{args.title}* (`{args.system}`), targeting **{venue_label}** (`archetype={args.archetype}`, `lang={args.lang}`).

## Workspace Layout

- `main.tex`, `ref.bib` — Manuscript source and bibliography (`latexmk -pdf main.tex`).
- `project_profile.json` — Machine-readable workspace path and mode configuration.
- `OUTLINE.md` — Architectural outline, claim-to-figure mapping, and section budgets.
- `CONCEPTS_GUIDE.md` — Mathematical derivations, unit/normalization contracts, verification matrix, and terminology.
- `metrics.json` — Single-source quantitative metrics and statistical benchmarks.
- `codes/` — Clean, reproducible codebase:
""" + "".join(f"  - `{m}/` — Module (`{', '.join(sub_folders)}`).\n" for m in modules) + f"""  - `04_Postprocess_and_Metrics/` — Master data-to-`metrics.json` and figure pipeline.
- `plot/` — Shared journal style module (`style_*.py`), `.npz`/`.h5` caches, and modular plot scripts.
- `pic/` — Active publication figures only (`.pdf` + 600-DPI `.png`).
- `references/` — Cited `<bibkey>.pdf`, `SOURCES.tsv`, and `MISSING.txt`.
- `_archive/` — Superseded drafts, unused figures, and retired exploratory scripts.
- **External Data Archive**: `{args.hpc_archive}`
"""

    if ms_mode == "letter":
        macro_table = """| Block | Target Length | Attached Visuals | Core Responsibility |
| :--- | :--- | :--- | :--- |
| **Abstract** | 120–150 words | — | Broad advance, approach, headline quantitative benchmark, and implication |
| **Opening & Problem** | 2–3 paragraphs | Fig. 1 | Physical/scientific stakes, bottleneck in prior work, and core idea |
| **Primary Evidence** | 4–6 paragraphs | Figs. 2–3 | Main quantitative results, cross-method/analytical verification, and mechanism ablation |
| **Generality & Outlook** | 2–3 paragraphs | Fig. 4 / Table I | Scaling/regime generality, key limitations, and falsifiable prediction |
| **Methods / Supplement** | End-matter / SI | Figs. S1–SN | Full governing equations, discretization/training details, and convergence controls |"""
    else:
        macro_table = """| Section | Title | Paragraphs | Visuals | Core Responsibility |
| :--- | :--- | ---: | :--- | :--- |
| **Abstract** | Abstract | 1 | — | Problem, methodology, headline metrics (`metrics.json`), mechanism & scope |
| **Sec. I** | Introduction | 4 | — | Context & observables -> bottleneck -> prior work & bounded gap -> present approach |
| **Sec. II** | Methods / Formulation | 6–12 | Fig. 1, Table I | Governing equations/model -> numerical/algorithmic scheme -> baselines, ablations & metrics |
| **Sec. III** | Results | 8–16 | Figs. 2–N, Tables II–III | Analytical/convergence verification -> main benchmarks -> mechanism/ablation analysis |
| **Sec. IV** | Discussion | 4–6 | — | Synthesis across regimes, complexity/scaling comparison, and explicit limitations |
| **Sec. V** | Conclusions | 1–2 | — | Direct answer to Intro question (no Results number dump) and concrete next step |"""

    outline = f"""# Manuscript Outline & Section Architecture (`{ms_mode.upper()}` Mode)

> **Target Venue**: {venue_label}
> **Working Title**: {args.title}
> **System / Benchmark**: {args.system}
> **Updated**: {today}

---

## 1. Macro Architecture

{macro_table}
"""

    concepts = r"""# Governing Equations, Verification Matrix & Terminology Guide

> **System / Benchmark**: __SYSTEM__
> **Purpose**: Single reference for unskipped derivations, unit/sign/normalization conventions, the 5-pillar numerical verification matrix, and standard domain terminology.

---

## 1. Formulation, Units & Sign Conventions
- State coordinate system, unit system (SI / CGS / atomic / dimensionless), Fourier convention, objective/loss weights, and boundary conditions.

## 2. Five-Pillar Verification Matrix

| Pillar | Test Description | Code Flag / Config | Acceptance Criterion |
| :--- | :--- | :--- | :--- |
| **1. Analytical / MMS Limit** | Exact solvable or manufactured limit | `configs/exact_limit.*` | Discrepancy $\le$ discretization truncation |
| **2. Cross-Method Check** | Independent solver / baseline agreement | Module `01` vs `02` | $D$ or RMSE within target tolerance |
| **3. Invariants / Conservation** | Energy / norm / mass / flux / symmetry | Logged in `run_meta.json` | Residual $\le \epsilon_{\mathrm{tol}}$ |
| **4. Convergence / Ensemble** | Single-parameter mesh/step refinement or $M$-seed SEM | `*_override`, fixed `seed` | Empirical order $p$ matches theory; CI valid |
| **5. In-Place Ablation** | Toggle key physical/model term on identical mesh/seed | `disable_<term> = true` | Isolates causal contribution |

## 3. Terminology & Metric Discipline

| Symbol | Standard Term | Avoid / Retired | Definition |
| :--- | :--- | :--- | :--- |
| $R, \|R-1\|$ | integrated ratio / net shift | conflating with $D$ | $\|\int f / \int f_{\mathrm{ref}} - 1\|$ |
| $D$ | normalized $L^1$ difference | — | $\int \|f - f_{\mathrm{ref}}\| / \int \|f_{\mathrm{ref}}\| \ge \|R - 1\|$ |
| $\mathrm{MAE}, \mathrm{RMSE}$ | mean abs. / root-mean-square error | — | Always satisfies $\mathrm{MAE} \le \mathrm{RMSE}$ |
""".replace("__SYSTEM__", args.system)

    codes_readme = f"""# Codebase & Verification Suite (`{args.system}`)

- **Primary Language**: `{args.lang}` | **Archetype**: `{args.archetype}`
- Every runnable module validates inputs cleanly (`--check-input` / `--dry-run`), logs resolved parameters & git SHA to `run_meta.json` or `alog.dat`, and isolates build/cache artifacts outside `src/`.

## Modules
""" + "".join(f"- `{m}/`\n" for m in modules) + "- `04_Postprocess_and_Metrics/`: Deterministic `metrics.json` + `metrics_macros.tex` + figure builder.\n"

    profile = {
        "project_name": root.name,
        "archetype": args.archetype,
        "languages": [args.lang],
        "venue": args.venue,
        "manuscript_mode": ms_mode,
        "paths": {
            "code_dir": "codes",
            "plot_dir": "plot",
            "figure_dir": "pic",
            "references_dir": "references",
            "metrics_file": "metrics.json",
            "tex_file": "main.tex",
            "supp_tex_file": None,
            "bib_files": ["ref.bib"],
        },
    }

    sentinels = ["\\begin{document}", "\\end{document}", "\\begin{abstract}", "\\end{abstract}", "\\maketitle"]
    if ms_mode == "imrad":
        sentinels.append("\\section{Conclusions}")

    gate_config = {
        "mode": ms_mode,
        "tex_file": "main.tex",
        "metrics_file": "metrics.json",
        "sentinels": sentinels,
        "retired_patterns": [
            {"pattern": "\\bcrucially\\b", "reason": "promotional filler adverb"},
            {"pattern": "\\bremarkably\\b", "reason": "unquantified promotional adverb"},
            {"pattern": "\\bunveil(?:s|ed|ing)?\\b", "reason": "AI cliché verb"},
            {"pattern": "\\bparadigm\\b", "reason": "inflated terminology"},
        ],
        "must_appear": [],
        "must_absent": [],
        "cache_sync_pairs": [],
    }

    gitignore = """# Compiled / build / environment artifacts
*.o
*.mod
*.smod
*.so
*.dylib
*.x
build/
target/
codes/**/obj/
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/
.venv/
*.ckpt
*.pt

# LaTeX intermediates
*.aux
*.bbl
*.bcf
*.blg
*.fdb_latexmk
*.fls
*.log
*.out
*.run.xml
*.synctex.gz
*Notes.bib

# OS & Matplotlib
.mplconfig/
.DS_Store
"""

    write_safe(root / "README.md", readme, args.force, args.dry_run, created, skipped)
    write_safe(root / "project_profile.json", json.dumps(profile, indent=2) + "\n", args.force, args.dry_run, created, skipped)
    write_safe(root / "OUTLINE.md", outline, args.force, args.dry_run, created, skipped)
    write_safe(root / "CONCEPTS_GUIDE.md", concepts, args.force, args.dry_run, created, skipped)
    write_safe(root / "codes" / "README.md", codes_readme, args.force, args.dry_run, created, skipped)
    write_safe(
        root / "references" / "docs" / "review_audit.md",
        f"# Scientific & Manuscript Audit Log\n\n## {today} — Initialized `{args.archetype}` workspace (`{args.venue}`)\n",
        args.force, args.dry_run, created, skipped,
    )
    write_safe(root / "references" / "SOURCES.tsv", "bibkey\tyear\tjournal\tdoi\troute\turl\tnote\n", args.force, args.dry_run, created, skipped)
    write_safe(root / "references" / "MISSING.txt", "# Closed-access cited keys (bibkey\tDOI\tjournal)\n", args.force, args.dry_run, created, skipped)
    write_safe(
        root / "metrics.json",
        json.dumps({"_meta": {"system": args.system, "archetype": args.archetype, "updated": today}}, indent=2) + "\n",
        args.force, args.dry_run, created, skipped,
    )
    write_safe(root / "gate_config.json", json.dumps(gate_config, indent=2) + "\n", args.force, args.dry_run, created, skipped)
    write_safe(root / ".gitignore", gitignore, args.force, args.dry_run, created, skipped)

    tag = "DRY-RUN" if args.dry_run else "INITIALIZED"
    print(f"[{tag}] {root} (archetype={args.archetype}, lang={args.lang}, venue={args.venue}, mode={ms_mode})")
    print(f"  Created: {len(created)}, Skipped: {len(skipped)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
