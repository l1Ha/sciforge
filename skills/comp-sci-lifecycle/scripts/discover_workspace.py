#!/usr/bin/env python3
"""Auto-discover layout, languages, build systems, figure folders, and LaTeX entry points of an existing repo.

Writes an optional `project_profile.json` so all `sciforge` gate scripts adapt without renaming folders.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CODE_CANDIDATES = ("codes", "src", "simulations", "solvers", "models", "packages", "code")
FIG_CANDIDATES  = ("pic", "figures", "figs", "plots", "images", "manuscript/figures")
PLOT_CANDIDATES = ("plot", "plotting", "scripts/plot", "scripts", "notebooks")
REF_CANDIDATES  = ("references", "refs", "literature", "papers")


def detect_languages_and_builds(root: Path) -> tuple[list[str], list[str]]:
    langs, builds = set(), set()
    ext_map = {
        ".f90": "fortran", ".F90": "fortran", ".f": "fortran",
        ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp", ".cu": "cuda", ".c": "c",
        ".py": "python", ".jl": "julia", ".rs": "rust", ".m": "matlab",
    }
    build_map = {
        "Makefile": "make", "CMakeLists.txt": "cmake", "pyproject.toml": "pyproject",
        "setup.py": "setuptools", "requirements.txt": "pip", "Cargo.toml": "cargo",
        "Project.toml": "julia-pkg", "fpm.toml": "fpm", "environment.yml": "conda",
    }
    for p in root.rglob("*"):
        if any(part.startswith((".", "__", "_archive", "obj", "build", "target", "node_modules")) for part in p.parts):
            continue
        if p.is_file():
            if p.suffix in ext_map:
                langs.add(ext_map[p.suffix])
            if p.name in build_map:
                builds.add(build_map[p.name])
    return sorted(langs), sorted(builds)


def expand_inputs_quick(tex_path: Path, txt: str) -> str:
    def repl(m):
        t = m.group(1).strip()
        c = tex_path.parent / (t if t.endswith(".tex") else f"{t}.tex")
        return c.read_text(encoding="utf-8", errors="replace") if c.is_file() else ""
    return re.sub(r"\\(?:input|include)\{([^}]+)\}", repl, txt)


def find_tex_root(root: Path) -> tuple[str | None, str | None, str]:
    candidates = []
    for p in sorted(root.rglob("*.tex")):
        rel = p.relative_to(root)
        if any(part.startswith((".", "_archive")) for part in rel.parts):
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        if "\\documentclass" in txt and "\\begin{document}" in txt:
            candidates.append((p, str(rel), txt))

    main_tex, supp_tex, mode = None, None, "imrad"
    for p_abs, rel, txt in candidates:
        low = rel.lower()
        if any(tag in low for tag in ("supp", "si.", "si_", "appendix")):
            if supp_tex is None:
                supp_tex = rel
        elif main_tex is None or p_abs.name.lower() in ("main.tex", "paper.tex", "manuscript.tex"):
            main_tex = rel
            full_txt = expand_inputs_quick(p_abs, txt)
            if re.search(r"\\documentclass[^\n]*(?:prl|nature|scibull)", full_txt, re.I) or "\\section{" not in full_txt:
                mode = "letter"
            else:
                mode = "imrad"
    return main_tex, supp_tex, mode


def first_existing_dir(root: Path, names: tuple[str, ...], fallback: str) -> str:
    for n in names:
        if (root / n).is_dir():
            return n
    return fallback


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="Workspace root directory")
    ap.add_argument("--write-profile", action="store_true", help="Write discovered mapping to project_profile.json")
    args = ap.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        print(f"ERROR: {root} is not a directory", file=sys.stderr)
        return 2

    langs, builds = detect_languages_and_builds(root)
    main_tex, supp_tex, mode = find_tex_root(root)
    bib_files = [
        str(p.relative_to(root))
        for p in sorted(root.rglob("*.bib"))
        if not any(part.startswith((".", "_archive")) for part in p.relative_to(root).parts)
        and not p.name.endswith("Notes.bib")
    ]
    metrics_candidates = [
        str(p.relative_to(root))
        for p in sorted(root.rglob("*metrics*.json"))
        if not any(part.startswith((".", "_archive")) for part in p.relative_to(root).parts)
    ]

    profile = {
        "project_name": root.name,
        "languages": langs,
        "build_systems": builds,
        "paths": {
            "code_dir": first_existing_dir(root, CODE_CANDIDATES, "codes"),
            "plot_dir": first_existing_dir(root, PLOT_CANDIDATES, "plot"),
            "figure_dir": first_existing_dir(root, FIG_CANDIDATES, "pic"),
            "references_dir": first_existing_dir(root, REF_CANDIDATES, "references"),
            "metrics_file": metrics_candidates[0] if metrics_candidates else "metrics.json",
            "tex_file": main_tex or "main.tex",
            "supp_tex_file": supp_tex,
            "bib_files": bib_files or ["ref.bib"],
        },
        "manuscript_mode": mode,
    }

    print(json.dumps(profile, indent=2, ensure_ascii=False))
    if args.write_profile:
        out = root / "project_profile.json"
        out.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nWrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
