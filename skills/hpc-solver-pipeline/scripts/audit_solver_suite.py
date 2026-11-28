#!/usr/bin/env python3
"""Polyglot scientific codebase auditor (Python, C/C++/CUDA, Fortran, Julia, Rust).

Accepts either a workspace root (using `project_profile.json` if present) or a direct code directory.
Checks build/artifact isolation, dry-run/validation & override/seed reproducibility hooks, and output NaN/Inf integrity.
"""
import argparse
import json
import re
import sys
from pathlib import Path

BUILD_MARKERS = ("Makefile", "CMakeLists.txt", "pyproject.toml", "setup.py", "Cargo.toml", "Project.toml", "fpm.toml")
SOURCE_EXTS   = (".py", ".f90", ".F90", ".f", ".c", ".cpp", ".cc", ".cu", ".jl", ".rs")


def resolve_code_root(target: Path) -> Path:
    prof = target / "project_profile.json"
    if prof.is_file():
        cfg = json.loads(prof.read_text(encoding="utf-8"))
        cdir = target / cfg.get("paths", {}).get("code_dir", "codes")
        if cdir.is_dir():
            return cdir
    if (target / "codes").is_dir():
        return target / "codes"
    return target


def discover_modules(code_root: Path) -> list[Path]:
    # If code_root itself has a build marker or src/, and no multi-solver numbered subfolders, audit code_root directly
    subdirs = [
        d for d in sorted(code_root.iterdir())
        if d.is_dir()
        and not d.name.startswith((".", "__", "obj", "build", "target", "tests", "docs"))
        and not any(tag in d.name for tag in ("Observables", "Figures", "Postprocess"))
    ]
    module_subdirs = [
        d for d in subdirs
        if any((d / m).exists() for m in BUILD_MARKERS) or (d / "src").is_dir() or list(d.glob("*.py")) or list(d.glob("*.f90"))
    ]
    if module_subdirs and not any((code_root / m).exists() for m in ("pyproject.toml", "CMakeLists.txt", "Cargo.toml", "Project.toml", "fpm.toml")):
        return module_subdirs
    return [code_root]


def audit_module(mdir: Path) -> tuple[str, list[str], list[str]]:
    warns, fails = [], []
    markers = [m for m in BUILD_MARKERS if (mdir / m).exists()]

    src_files = [
        p for p in mdir.rglob("*")
        if p.is_file()
        and p.suffix in SOURCE_EXTS
        and not any(part.startswith((".", "__", "obj", "build", "target", ".venv")) for part in p.relative_to(mdir).parts)
    ]
    langs = sorted({p.suffix.lstrip(".").lower() for p in src_files})
    kind = f"{','.join(langs) or 'empty'} | {','.join(markers) or 'script'}"

    if not src_files:
        warns.append(f"{mdir.name}: no source files detected")
        return kind, warns, fails

    # 1. Build-system specific isolation checks
    if "Makefile" in markers:
        mk_txt = (mdir / "Makefile").read_text(errors="replace")
        if any(ext in langs for ext in ("f90", "f", "c", "cpp", "cu")) and not re.search(r"\b(?:OBJDIR|BUILDDIR|obj|build)\b", mk_txt):
            warns.append(f"{mdir.name}: Makefile does not appear to isolate compiled objects in obj/ or build/")
        if "clean" not in mk_txt:
            warns.append(f"{mdir.name}: Makefile lacks a 'clean' target")

    # Stray compiled objects in source tree (outside obj/, build/, target/)
    stray_objs = [
        p for p in mdir.rglob("*")
        if p.is_file()
        and p.suffix in (".o", ".mod", ".smod")
        and not any(part in ("obj", "build", "target") for part in p.relative_to(mdir).parts)
    ]
    if stray_objs:
        fails.append(f"{mdir.name}: {len(stray_objs)} stray .o/.mod artifacts outside obj/build (e.g., {stray_objs[0].name})")

    # 2. Reproducibility & CLI/config hooks
    combined = "\n".join(p.read_text(errors="replace") for p in src_files[:80])
    has_validation_hook = any(
        tok in combined
        for tok in ("--check-input", "--dry-run", "--validate", "argparse", "typer", "click", "namelist", "Hydra", "pydantic")
    )
    if not has_validation_hook:
        warns.append(f"{mdir.name}: no CLI/config validation hook (--check-input, --dry-run, argparse, or namelist) found")

    has_repro_override = any(
        tok in combined
        for tok in ("_override", "seed", "manual_seed", "random_state", "PRNGKey", "disable_", "ablat")
    )
    if not has_repro_override:
        warns.append(f"{mdir.name}: no convergence override ('*_override'), random 'seed', or ablation hook detected")

    # 3. Scan sample output text files for NaN / Inf / Fortran '***' overflow
    for out_file in sorted(mdir.rglob("*")):
        if not out_file.is_file() or out_file.suffix not in (".dat", ".csv", ".tsv"):
            continue
        if out_file.stat().st_size > 5_000_000:
            continue
        txt = out_file.read_text(errors="replace")
        if re.search(r"(?<![A-Za-z])(?:NaN|Infinity|-Infinity)(?![A-Za-z])|\*{4,}", txt):
            fails.append(f"{mdir.name}/{out_file.relative_to(mdir)}: contains NaN, Infinity, or '***' overflow")

    return kind, warns, fails


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target", type=Path, nargs="?", default=Path.cwd(), help="Workspace root or code directory")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero on warnings")
    args = ap.parse_args()

    target = args.target.resolve()
    if not target.is_dir():
        print(f"ERROR: {target} is not a directory", file=sys.stderr)
        return 2

    code_root = resolve_code_root(target)
    modules = discover_modules(code_root)

    all_warns, all_fails = [], []
    # Check workspace root for stray Fortran .mod/.o files
    ws_root = code_root.parent if code_root != target else target
    root_stray = list(ws_root.glob("*.mod")) + list(ws_root.glob("*.o"))
    if root_stray:
        all_warns.append(f"Workspace root ({ws_root.name}/) has {len(root_stray)} stray .mod/.o files (e.g., {root_stray[0].name})")

    print(f"Auditing scientific codebase at {code_root} ({len(modules)} module(s))...")
    for m in modules:
        kind, w, f = audit_module(m)
        status = "FAIL" if f else ("WARN" if w else "OK")
        print(f"  [{status}] {m.name} ({kind})")
        all_warns.extend(w)
        all_fails.extend(f)

    for w in all_warns:
        print(f"  WARN: {w}")
    for f in all_fails:
        print(f"  FAIL: {f}")

    if all_fails or (args.strict and all_warns):
        print(f"\nResult: FAILED ({len(all_fails)} errors, {len(all_warns)} warnings)")
        return 1
    print(f"\nResult: PASSED ({len(all_fails)} errors, {len(all_warns)} warnings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
