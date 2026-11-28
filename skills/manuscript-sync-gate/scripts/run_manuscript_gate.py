#!/usr/bin/env python3
"""Universal 8-class regression gate (`[A]`-`[H]`) for single/multi-file scientific LaTeX manuscripts.

Supports:
  - Recursive \\input{} / \\include{} multi-file manuscripts + optional Supplementary Information
  - Genre auto-detection (`imrad`, `letter` for PRL/Nature/Science, `chinese` for ctex/theses)
  - `project_profile.json` and `gate_config.json` customization
  - Universal `metrics.json` invariants (D >= |R-1|, MAE <= RMSE, CI bounds, R^2 <= 1)
"""
import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

DEFAULT_RETIRED = [
    {"pattern": r"\bcrucially\b", "reason": "promotional filler adverb"},
    {"pattern": r"\bremarkably\b", "reason": "unquantified promotional adverb"},
    {"pattern": r"\bunveil(?:s|ed|ing)?\b", "reason": "AI cliché verb"},
]


def strip_comments(tex: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", tex)


def expand_tex_tree(tex_path: Path, seen: set[Path] | None = None) -> str:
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
            return expand_tex_tree(cand, seen)
        return m.group(0)

    return re.sub(r"\\(?:input|include)\{([^}]+)\}", repl, raw)


def detect_mode(tex: str, cfg: dict, prof: dict, cli_mode: str) -> str:
    if cli_mode != "auto":
        return cli_mode
    if "mode" in cfg:
        return cfg["mode"]
    if "manuscript_mode" in prof:
        return prof["manuscript_mode"]
    if re.search(r"\\documentclass[^\n]*(?:ctex|thuthesis|pkuthss)", tex) or "\\section{结论}" in tex:
        return "chinese"
    if re.search(r"\\documentclass[^\n]*(?:prl|nature)", tex, re.I) or "\\section{" not in tex:
        return "letter"
    return "imrad"


def default_sentinels_for_mode(mode: str, tex: str) -> list[str]:
    base = ["\\begin{document}", "\\end{document}"]
    if "\\begin{abstract}" in tex:
        base.extend(["\\begin{abstract}", "\\end{abstract}"])
    if "\\maketitle" in tex:
        base.append("\\maketitle")
    if mode == "imrad":
        if "\\section{Conclusion}" in tex and "\\section{Conclusions}" not in tex:
            base.append("\\section{Conclusion}")
        elif "\\section{Conclusions and Outlook}" not in tex:
            base.append("\\section{Conclusions}")
    return base


def check_metrics_tree(node, path: str, counts: dict, fails: list[tuple[str, str]]):
    if isinstance(node, (int, float)) and not isinstance(node, bool):
        if not math.isfinite(node):
            fails.append(("B", f"metrics {path}: non-finite value {node}"))
        return
    if isinstance(node, list):
        for i, v in enumerate(node):
            check_metrics_tree(v, f"{path}[{i}]", counts, fails)
        return
    if not isinstance(node, dict):
        return
    for k, v in node.items():
        if not k.startswith("_"):
            check_metrics_tree(v, f"{path}.{k}" if path else k, counts, fails)

    num = {k: float(v) for k, v in node.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)}
    for k, val in num.items():
        if k.startswith("R_"):
            dk = "D" + k[1:]
            if dk in num:
                counts["rd"] += 1
                if num[dk] < abs(val - 1.0) - 1e-12:
                    fails.append(("B", f"{path}: {dk}={num[dk]} < |{k}-1|={abs(val - 1.0)}"))
        kl = k.lower()
        if kl == "mae" and "rmse" in {x.lower() for x in num}:
            rk = next(x for x in num if x.lower() == "rmse")
            counts["mae_rmse"] += 1
            if val > num[rk] + 1e-12:
                fails.append(("B", f"{path}: {k}={val} > {rk}={num[rk]}"))
        elif kl.startswith("mae_"):
            suf = k[4:].lower()
            for rk in num:
                if rk.lower() == f"rmse_{suf}":
                    counts["mae_rmse"] += 1
                    if val > num[rk] + 1e-12:
                        fails.append(("B", f"{path}: {k}={val} > {rk}={num[rk]}"))
    if {"ci_low", "ci_high"} <= set(num):
        counts["ci"] += 1
        if num["ci_low"] > num["ci_high"] + 1e-12:
            fails.append(("B", f"{path}: ci_low > ci_high"))
        for ek in ("mean", "value", "estimate"):
            if ek in num and not (num["ci_low"] - 1e-12 <= num[ek] <= num["ci_high"] + 1e-12):
                fails.append(("B", f"{path}: {ek}={num[ek]} outside CI [{num['ci_low']}, {num['ci_high']}]"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="Workspace root directory")
    ap.add_argument("--config", type=Path, default=None, help="Optional gate_config.json")
    ap.add_argument("--tex", default=None, help="Override main .tex path relative to --root")
    ap.add_argument("--supp", default=None, help="Optional supplementary .tex path for cross-label resolution")
    ap.add_argument("--metrics", default=None, help="Override metrics.json path relative to --root")
    ap.add_argument("--mode", choices=("auto", "imrad", "letter", "chinese"), default="auto", help="Manuscript genre mode")
    ap.add_argument("--overfull-pt", type=float, default=5.0, help="Max allowed Overfull \\hbox in pt (default: 5.0)")
    ap.add_argument("--allow-unused-eq", default="", help="Comma-separated eq: labels exempt from unused check")
    args = ap.parse_args()

    root = args.root.resolve()
    prof_path = root / "project_profile.json"
    prof = json.loads(prof_path.read_text(encoding="utf-8")) if prof_path.is_file() else {}
    ppaths = prof.get("paths", {})

    cfg_path = args.config or (root / "gate_config.json")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}

    tex_rel = args.tex or cfg.get("tex_file") or ppaths.get("tex_file", "main.tex")
    met_rel = args.metrics or cfg.get("metrics_file") or ppaths.get("metrics_file", "metrics.json")
    supp_rel = args.supp or cfg.get("supp_tex_file") or ppaths.get("supp_tex_file")

    tex_path = root / tex_rel
    met_path = root / met_rel
    if not tex_path.is_file():
        print(f"ERROR: {tex_path} does not exist", file=sys.stderr)
        return 2

    tex = expand_tex_tree(tex_path)
    supp_tex = expand_tex_tree(root / supp_rel) if supp_rel and (root / supp_rel).is_file() else ""
    mode = detect_mode(tex, cfg, prof, args.mode)

    fails: list[tuple[str, str]] = []

    def fail(cls: str, msg: str):
        fails.append((cls, msg))

    def ok(cls: str, msg: str):
        if not any(c == cls for c, _ in fails):
            print(f"  ok   [{cls}] {msg}")

    # ---------------- [G] Structure sentinels & brace balance ----------------
    sentinels = cfg.get("sentinels") or default_sentinels_for_mode(mode, tex)
    for s in sentinels:
        cnt = tex.count(s)
        if cnt != 1:
            fail("G", f"sentinel '{s}' appears {cnt} times (expected 1 in mode={mode})")
    if "\\begin{document}" in tex:
        body = tex[tex.find("\\begin{document}") :]
        body_no_dbl = re.sub(r"\\\\", "", body)
        n_open = len(re.findall(r"(?<!\\)\{", body_no_dbl))
        n_close = len(re.findall(r"(?<!\\)\}", body_no_dbl))
        if n_open != n_close:
            fail("G", f"brace imbalance in expanded body: {n_open} '{{' vs {n_close} '}}'")
        if "??metric:" in body:
            fail("G", "unresolved \\Metric{...} placeholder ('??metric:') in manuscript")
        ok("G", f"mode={mode}, {len(sentinels)} sentinels present, braces balanced ({n_open} pairs)")

    # ---------------- [A] & [B] Cache provenance & Universal metric semantics ----------------
    if met_path.is_file():
        mdata = json.loads(met_path.read_text(encoding="utf-8"))
        for a, b in cfg.get("cache_sync_pairs", []):
            pa, pb = root / a, root / b
            if not (pa.is_file() and pb.is_file()):
                fail("A", f"missing cache sync file: {a} or {b}")
            elif hashlib.md5(pa.read_bytes()).hexdigest() != hashlib.md5(pb.read_bytes()).hexdigest():
                fail("A", f"MD5 mismatch between {a} and {b} (stale cache)")
        ok("A", f"{met_rel} present and cache sync checks clean")

        counts = {"rd": 0, "mae_rmse": 0, "ci": 0}
        check_metrics_tree(mdata, "", counts, fails)
        ok("B", f"metric invariants verified ((R,D)={counts['rd']}, (MAE,RMSE)={counts['mae_rmse']}, CI={counts['ci']})")
    else:
        print(f"  note [A/B] {met_rel} not present yet; skipped metric checks")

    # ---------------- [C] Retired wording & AI clichés ----------------
    retired = cfg.get("retired_patterns", DEFAULT_RETIRED)
    for item in retired:
        m = re.search(item["pattern"], tex, flags=re.IGNORECASE)
        if m:
            fail("C", f"retired wording '{m.group(0)}' present ({item.get('reason', 'retired')})")
    ok("C", f"{len(retired)} retired/cliché patterns absent")

    # ---------------- [D] Duplicated prose ----------------
    start_idx = tex.find("\\begin{abstract}") if "\\begin{abstract}" in tex else tex.find("\\begin{document}")
    if start_idx >= 0:
        prose = tex[start_idx:]
        prose = re.sub(r"\\begin\{(?:figure|table)\*?\}.*?\\end\{(?:figure|table)\*?\}", " ", prose, flags=re.S)
        prose = re.sub(r"\\begin\{(?:equation|align|gather|subequations)\*?\}.*?\\end\{(?:equation|align|gather|subequations)\*?\}", " ", prose, flags=re.S)
        sents = [
            re.sub(r"\s+", " ", s.strip())
            for s in re.split(r"(?<=[.!?])\s+", prose)
            if len(s.strip()) > 95 and not s.strip().startswith("\\")
        ]
        for sent, count in Counter(sents).items():
            if count > 1:
                fail("D", f"sentence repeated {count}x: '{sent[:85]}...'")
        ok("D", "zero duplicated sentences (>95 chars)")

    # ---------------- [E] Cross-references across multi-file .tex (+ optional SI) ----------------
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
    supp_labels = set(re.findall(r"\\label\{([^}]+)\}", supp_tex)) if supp_tex else set()
    all_known_labels = labels | supp_labels

    expanded_refs = set()
    for r in re.findall(r"\\(?:eq|auto|c|C)?ref\{([^}]+)\}", tex):
        for part in r.split(","):
            if part.strip():
                expanded_refs.add(part.strip())
    missing_refs = sorted(expanded_refs - all_known_labels)
    if missing_refs:
        fail("E", f"undefined \\ref/\\eqref targets: {missing_refs}")

    exempt_eq = {x.strip() for x in args.allow_unused_eq.split(",") if x.strip()}
    unused = labels - expanded_refs - exempt_eq
    unused_floats = sorted(l for l in unused if l.startswith(("fig:", "tab:")))
    unused_eqs = sorted(l for l in unused if l.startswith("eq:"))
    if unused_floats:
        fail("E", f"numbered fig:/tab: labels never referenced: {unused_floats}")
    if unused_eqs:
        fail("E", f"numbered eq: labels never referenced (cite or use equation*): {unused_eqs}")
    ok("E", f"{len(expanded_refs)} cross-references resolve; zero unreferenced fig/tab/eq labels")

    # ---------------- [F] Project-specific needles ----------------
    must_appear = cfg.get("must_appear", [])
    must_absent = cfg.get("must_absent", [])
    for item in must_appear:
        needle = item["needle"] if isinstance(item, dict) else item
        label = item.get("label", "") if isinstance(item, dict) else ""
        if needle not in tex:
            fail("F", f"missing required needle '{needle[:40]}' ({label})")
    for item in must_absent:
        needle = item["needle"] if isinstance(item, dict) else item
        label = item.get("label", "") if isinstance(item, dict) else ""
        if needle in tex:
            fail("F", f"forbidden stale needle '{needle[:40]}' still present ({label})")
    if must_appear or must_absent:
        ok("F", f"{len(must_appear)} must-appear and {len(must_absent)} must-absent checks clean")

    # ---------------- [H] LaTeX log inspection ----------------
    log_path = tex_path.with_suffix(".log")
    if log_path.is_file():
        log_txt = log_path.read_text(encoding="utf-8", errors="replace")
        if re.search(r"^!\s+LaTeX Error:", log_txt, re.M):
            fail("H", f"{log_path.name} contains LaTeX Error")
        if "There were undefined references" in log_txt or "There were undefined citations" in log_txt:
            fail("H", f"{log_path.name} reports undefined references or citations")
        overfulls = [
            float(m.group(1))
            for m in re.finditer(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", log_txt)
            if float(m.group(1)) > args.overfull_pt
        ]
        if overfulls:
            fail("H", f"{log_path.name} has {len(overfulls)} Overfull \\hbox > {args.overfull_pt}pt (max {max(overfulls):.1f}pt)")
        ok("H", f"{log_path.name} clean (zero LaTeX errors, undefined refs, or Overfull > {args.overfull_pt}pt)")

    if fails:
        print(f"\nRegression Gate FAILED ({len(fails)} issues):")
        for cls, msg in fails:
            print(f"  FAIL [{cls}] {msg}")
        return 1

    print("\nRegression Gate PASSED (0 failures)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
