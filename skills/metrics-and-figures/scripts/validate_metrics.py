#!/usr/bin/env python3
"""Validate universal mathematical, statistical, and conservation invariants in `metrics.json`."""
import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

NONNEG_SUFFIXES = ("_std", "_sem", "_se", "_var", "_mae", "_rmse", "_mse", "_l1", "_l2")
NONNEG_EXACT    = {"std", "sem", "se", "var", "mae", "rmse", "mse"}


def walk_validate(node, path: str, max_sr_pct: float, stats: dict, fails: list[str]):
    if isinstance(node, bool) or node is None:
        return
    if isinstance(node, (int, float)):
        if not math.isfinite(node):
            fails.append(f"{path}: non-finite number {node}")
        stats["numbers"] += 1
        return
    if isinstance(node, list):
        for i, item in enumerate(node):
            walk_validate(item, f"{path}[{i}]", max_sr_pct, stats, fails)
        return
    if not isinstance(node, dict):
        return

    for k, v in node.items():
        if k.startswith("_"):
            continue
        sub = f"{path}.{k}" if path else k
        walk_validate(v, sub, max_sr_pct, stats, fails)

    # Numeric entries in this dict level
    num = {k: float(v) for k, v in node.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)}

    # 1. Non-negativity of uncertainties and norms
    for k, val in num.items():
        kl = k.lower()
        if kl in NONNEG_EXACT or kl.endswith(NONNEG_SUFFIXES) or kl.startswith("d_"):
            if val < -1e-15:
                fails.append(f"{path}.{k} = {val:.6g} < 0 (must be non-negative)")

    # 2. Triangle inequality: D_<tag> >= |R_<tag> - 1|
    for k, val in num.items():
        if k.startswith("R_"):
            dk = "D" + k[1:]
            if dk in num:
                stats["rd_pairs"] += 1
                if num[dk] < abs(val - 1.0) - 1e-12:
                    fails.append(f"{path}: {dk}={num[dk]:.6g} < |{k}-1|={abs(val - 1.0):.6g} (violates L1 >= |R-1|)")

    # 3. Cauchy-Schwarz inequality: MAE <= RMSE (exact or matching suffix/prefix)
    for k, mae_val in num.items():
        kl = k.lower()
        rmse_candidates = []
        if kl == "mae":
            rmse_candidates = [rk for rk in num if rk.lower() == "rmse"]
        elif kl.startswith("mae_"):
            suf = k[4:]
            rmse_candidates = [rk for rk in num if rk.lower() == f"rmse_{suf.lower()}"]
        elif kl.endswith("_mae"):
            pre = k[:-4]
            rmse_candidates = [rk for rk in num if rk.lower() == f"{pre.lower()}_rmse"]
        for rk in rmse_candidates:
            stats["mae_rmse_pairs"] += 1
            if mae_val > num[rk] + 1e-12:
                fails.append(f"{path}: {k}={mae_val:.6g} > {rk}={num[rk]:.6g} (violates MAE <= RMSE)")

    # 4. Confidence intervals: ci_low <= mean/estimate <= ci_high
    if {"ci_low", "ci_high"} <= set(num):
        lo, hi = num["ci_low"], num["ci_high"]
        stats["ci_checks"] += 1
        if lo > hi + 1e-12:
            fails.append(f"{path}: ci_low={lo:.6g} > ci_high={hi:.6g}")
        for est_key in ("mean", "value", "estimate", "median"):
            if est_key in num and not (lo - 1e-12 <= num[est_key] <= hi + 1e-12):
                fails.append(f"{path}: {est_key}={num[est_key]:.6g} outside [{lo:.6g}, {hi:.6g}]")

    for k, val in num.items():
        if f"{k}_ci_low" in num and f"{k}_ci_high" in num:
            lo, hi = num[f"{k}_ci_low"], num[f"{k}_ci_high"]
            stats["ci_checks"] += 1
            if not (lo - 1e-12 <= val <= hi + 1e-12):
                fails.append(f"{path}.{k}={val:.6g} outside CI [{lo:.6g}, {hi:.6g}]")

    # 5. R^2 <= 1
    for k, val in num.items():
        if re.fullmatch(r"r2(?:_.*)?|.*_r2", k.lower()):
            stats["r2_checks"] += 1
            if val > 1.0 + 1e-12:
                fails.append(f"{path}.{k} = {val:.6g} > 1.0 (impossible R^2)")

    # 6. Conservation / sum-rule percentage bounds
    for k, val in num.items():
        if "sum_rule_err_pct" in k.lower() or "conservation_err_pct" in k.lower():
            stats["sum_rules"] += 1
            if abs(val) > max_sr_pct:
                fails.append(f"{path}.{k} = {val:.6g}% exceeds threshold {max_sr_pct}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("metrics_json", type=Path, help="Path to metrics.json")
    ap.add_argument("--max-sum-rule-pct", type=float, default=0.1, help="Max conservation/sum-rule error %% (default: 0.1)")
    ap.add_argument("--sync-pair", action="append", default=[], metavar="A:B", help="Assert byte-identical cache copies")
    args = ap.parse_args()

    mpath = args.metrics_json.resolve()
    if not mpath.is_file():
        print(f"ERROR: {mpath} not found", file=sys.stderr)
        return 2

    data = json.loads(mpath.read_text(encoding="utf-8"))
    stats = {"numbers": 0, "rd_pairs": 0, "mae_rmse_pairs": 0, "ci_checks": 0, "r2_checks": 0, "sum_rules": 0}
    fails: list[str] = []
    walk_validate(data, "", args.max_sum_rule_pct, stats, fails)

    for pair in args.sync_pair:
        if ":" not in pair:
            fails.append(f"Invalid --sync-pair (expected A:B): {pair}")
            continue
        pa, pb = [Path(x).resolve() for x in pair.split(":", 1)]
        if not pa.is_file() or not pb.is_file():
            fails.append(f"Missing file in --sync-pair: {pa} vs {pb}")
        elif hashlib.md5(pa.read_bytes()).hexdigest() != hashlib.md5(pb.read_bytes()).hexdigest():
            fails.append(f"MD5 mismatch (stale cache): {pa} != {pb}")

    print(
        f"Validated {mpath.name}: {stats['numbers']} numbers | "
        f"(R,D)={stats['rd_pairs']} | (MAE,RMSE)={stats['mae_rmse_pairs']} | "
        f"CI={stats['ci_checks']} | R2={stats['r2_checks']} | SumRules={stats['sum_rules']}"
    )
    if fails:
        for f in fails:
            print(f"  FAIL: {f}")
        print(f"Result: FAILED ({len(fails)} issues)")
        return 1

    print("Result: PASSED (all mathematical & statistical invariants hold)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
