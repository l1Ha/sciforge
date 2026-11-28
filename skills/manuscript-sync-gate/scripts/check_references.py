#!/usr/bin/env python3
"""Verify citations across single/multi-file LaTeX manuscripts, `.bib` files, and `references/` PDFs."""
import argparse
import json
import re
import sys
from pathlib import Path

PROPER_NOUNS = (
    "Hamiltonian", "Schrodinger", "Schrödinger", "Fourier", "Laplace", "Gaussian",
    "Gauss", "Poisson", "Navier", "Stokes", "Boltzmann", "Bayesian", "Bayes",
    "Markov", "Markovian", "Langevin", "Hermitian", "Jacobian", "Hessian",
    "Runge", "Kutta", "Monte Carlo", "Dirichlet", "Neumann", "Galerkin",
    "Numerov", "Coulomb", "Wigner", "Brillouin", "Hartree", "Fock", "Kohn", "Sham",
)


def strip_comments(tex: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", tex)


def expand_tex(tex_path: Path, seen: set[Path] | None = None) -> str:
    if seen is None:
        seen = set()
    tex_path = tex_path.resolve()
    if tex_path in seen or not tex_path.is_file():
        return ""
    seen.add(tex_path)
    raw = strip_comments(tex_path.read_text(encoding="utf-8", errors="replace"))
    base = tex_path.parent

    def repl(m):
        target = m.group(1).strip()
        cand = base / (target if target.endswith(".tex") else f"{target}.tex")
        if cand.is_file() and cand.name != "metrics_macros.tex":
            return expand_tex(cand, seen)
        return ""

    return re.sub(r"\\(?:input|include)\{([^}]+)\}", repl, raw)


def extract_cited_keys(tex_text: str) -> list[str]:
    keys = set()
    for pat in (r"\\(?:eq|no)?cite[a-zA-Z*]*\{([^}]*)\}", r"\\citenum\{([^}]*)\}"):
        for m in re.finditer(pat, tex_text):
            for k in m.group(1).split(","):
                k = k.strip()
                if k and k != "*":
                    keys.add(k)
    return sorted(keys)


def discover_bib_paths(root: Path, tex_path: Path, expanded_tex: str, cli_bib: str | None, prof: dict) -> list[Path]:
    if cli_bib:
        return [root / b.strip() for b in cli_bib.split(",") if (root / b.strip()).is_file()]
    paths = []
    # Check \bibliography{a,b} and \addbibresource{a.bib}
    for m in re.finditer(r"\\bibliography\{([^}]+)\}", expanded_tex):
        for item in m.group(1).split(","):
            name = item.strip()
            if name.endswith("Notes"):
                continue
            cand = tex_path.parent / (name if name.endswith(".bib") else f"{name}.bib")
            if cand.is_file():
                paths.append(cand.resolve())
    for m in re.finditer(r"\\addbibresource\{([^}]+)\}", expanded_tex):
        cand = tex_path.parent / m.group(1).strip()
        if cand.is_file():
            paths.append(cand.resolve())
    for b in prof.get("paths", {}).get("bib_files", []):
        cand = (root / b).resolve()
        if cand.is_file() and cand not in paths:
            paths.append(cand)
    if not paths and (root / "ref.bib").is_file():
        paths.append((root / "ref.bib").resolve())
    return list(dict.fromkeys(paths))


def parse_bib(bib_text: str, label: str) -> tuple[dict[str, str], list[str]]:
    entries = {}
    warns = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", bib_text):
        etype = m.group(1).lower()
        if etype in ("comment", "preamble", "string"):
            continue
        key = m.group(2).strip()
        start = m.end()
        depth, i = 1, start
        while i < len(bib_text) and depth > 0:
            if bib_text[i] == "{":
                depth += 1
            elif bib_text[i] == "}":
                depth -= 1
            i += 1
        body = bib_text[start : i - 1]
        if key in entries:
            warns.append(f"{label}: duplicate BibTeX key '{key}'")
        entries[key] = body

        unescaped_dollars = len(re.findall(r"(?<!\\)\$", body))
        if unescaped_dollars % 2 != 0:
            warns.append(f"{label} [{key}]: unbalanced '$' math delimiter ({unescaped_dollars} found)")

        tm = re.search(r"\btitle\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", body, re.IGNORECASE | re.DOTALL)
        if tm:
            tail = tm.group(1)[1:] if tm.group(1) else ""
            for noun in PROPER_NOUNS:
                if re.search(rf"(?<!\{{)\b{re.escape(noun)}\b", tail):
                    warns.append(f"{label} [{key}]: '{noun}' in title may lose capitalization under sentence-case .bst")
                    break
    return entries, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="Project root directory")
    ap.add_argument("--tex", default=None, help="Main .tex path relative to --root")
    ap.add_argument("--bib", default=None, help="Comma-separated .bib paths relative to --root")
    ap.add_argument("--refs-dir", default=None, help="PDF directory relative to --root")
    ap.add_argument("--strict-bib", action="store_true", help="Fail on unprotected title proper nouns")
    args = ap.parse_args()

    root = args.root.resolve()
    prof_path = root / "project_profile.json"
    prof = json.loads(prof_path.read_text(encoding="utf-8")) if prof_path.is_file() else {}
    ppaths = prof.get("paths", {})

    tex_rel = args.tex or ppaths.get("tex_file", "main.tex")
    tex_path = root / tex_rel
    if not tex_path.is_file():
        print(f"ERROR: {tex_path} not found", file=sys.stderr)
        return 2

    expanded = expand_tex(tex_path)
    supp_rel = ppaths.get("supp_tex_file")
    if supp_rel and (root / supp_rel).is_file():
        expanded += "\n" + expand_tex(root / supp_rel)

    cited = extract_cited_keys(expanded)
    print(f"Cited keys across {tex_rel}: {len(cited)}")

    fails, warns = [], []
    bib_paths = discover_bib_paths(root, tex_path, expanded, args.bib, prof)
    if bib_paths:
        all_entries = {}
        for bp in bib_paths:
            ents, bwarns = parse_bib(bp.read_text(encoding="utf-8", errors="replace"), bp.name)
            all_entries.update(ents)
            for w in bwarns:
                if "unbalanced '$'" in w or "duplicate" in w or args.strict_bib:
                    fails.append(w)
                else:
                    warns.append(w)
        missing_in_bib = [k for k in cited if k not in all_entries]
        unused_in_bib = sorted(set(all_entries) - set(cited))
        print(f"Entries in {[p.name for p in bib_paths]}: {len(all_entries)} (unused: {len(unused_in_bib)})")
        if missing_in_bib:
            fails.append(f"Cited keys missing from .bib: {missing_in_bib}")
    else:
        warns.append("No .bib file found; skipped BibTeX database check")

    refs_dir = root / (args.refs_dir or ppaths.get("references_dir", "references"))
    if refs_dir.is_dir() and cited:
        present = [k for k in cited if (refs_dir / f"{k}.pdf").is_file()]
        missing_pdf = [k for k in cited if k not in present]
        print(f"PDFs in {refs_dir.relative_to(root)}/: {len(present)} / {len(cited)} (absent: {len(missing_pdf)})")
        missing_txt = refs_dir / "MISSING.txt"
        if missing_pdf and missing_txt.is_file():
            mtxt = missing_txt.read_text(encoding="utf-8", errors="replace")
            unaccounted = [k for k in missing_pdf if k not in mtxt]
            if unaccounted:
                warns.append(f"{len(unaccounted)} cited keys lack <key>.pdf and MISSING.txt entry: {unaccounted[:10]}")

    for w in warns[:15]:
        print(f"  WARN: {w}")
    for f in fails:
        print(f"  FAIL: {f}")

    if fails:
        print(f"Result: FAILED ({len(fails)} errors)")
        return 1
    print("Result: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
