# Polyglot Build, CLI Provenance & Cluster/GPU Job Templates

## 1. Python / SciML / NumPy Reproducible Runner (`run.py`)

```python
#!/usr/bin/env python3
import argparse, json, platform, subprocess, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

def git_info() -> dict:
    try:
        sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], text=True).strip())
        return {"git_commit": sha, "dirty": dirty}
    except Exception:
        return {"git_commit": "unknown", "dirty": None}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--outdir", type=Path, default=Path("output"))
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--nx-override", type=int, default=None)
    ap.add_argument("--dt-override", type=float, default=None)
    ap.add_argument("--disable-coupling", action="store_true", help="In-place mechanism ablation")
    ap.add_argument("--slice", nargs=2, type=int, metavar=("START", "END"), default=None)
    ap.add_argument("--check-input", "--dry-run", dest="dry_run", action="store_true")
    args = ap.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    if args.nx_override is not None: cfg["nx"] = args.nx_override
    if args.dt_override is not None: cfg["dt"] = args.dt_override
    if args.disable_coupling:        cfg["enable_coupling"] = False

    args.outdir.mkdir(parents=True, exist_ok=True)
    meta = {
        **git_info(),
        "python": platform.python_version(),
        "seed": args.seed,
        "slice": args.slice,
        "resolved_config": cfg,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    (args.outdir / "run_meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    if args.dry_run:
        print("Validated config; wrote", args.outdir / "run_meta.json")
        return

    rng = np.random.default_rng(args.seed)
    t0 = time.perf_counter()
    # ... run simulation / training on cfg & rng ...
    meta["wall_seconds"] = round(time.perf_counter() - t0, 4)
    (args.outdir / "run_meta.json").write_text(json.dumps(meta, indent=2) + "\n")

if __name__ == "__main__":
    main()
```

---

## 2. C / C++ / CUDA Out-of-Source `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.20)
project(sci_solver LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(OpenMP)
add_executable(solver.x src/solver.cpp app/main.cpp)
target_include_directories(solver.x PRIVATE include)
if(OpenMP_CXX_FOUND)
  target_link_libraries(solver.x PRIVATE OpenMP::OpenMP_CXX)
endif()
# Build cleanly out-of-source:
#   cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
```

---

## 3. Fortran Isolated `Makefile` (`ifort` / `gfortran`)

```makefile
COMPILER ?= gnu
OBJDIR   := obj
SRCDIR   := src
APPDIR   := app
TARGET   := solver.x

ifeq ($(COMPILER),intel)
  FC := ifort
  FFLAGS := -qmkl -O3 -qopenmp -traceback -module $(OBJDIR)
else
  FC := gfortran
  FFLAGS := -O3 -fopenmp -fbacktrace -ffree-line-length-none -J$(OBJDIR)
endif

SRCS := $(SRCDIR)/mod_params.f90 $(SRCDIR)/mod_solver.f90 $(APPDIR)/main.f90
OBJS := $(SRCS:%.f90=$(OBJDIR)/%.o)

all: $(OBJDIR) $(TARGET)
$(OBJDIR):
	mkdir -p $(OBJDIR)/$(SRCDIR) $(OBJDIR)/$(APPDIR)
$(OBJDIR)/%.o: %.f90 | $(OBJDIR)
	$(FC) $(FFLAGS) -c $< -o $@
$(TARGET): $(OBJS)
	$(FC) $(FFLAGS) $^ -o $@
clean:
	rm -rf $(OBJDIR) $(TARGET)
```

---

## 4. Multi-Backend Execution Templates (Local Parallel, Slurm CPU/GPU, PBS)

### A. Local Multi-Core Sweep (`GNU Parallel` / `xargs`)
```bash
seq 0 63 | xargs -n 1 -P 8 -I {} python3 run.py --config configs/prod.json --slice {} {} --outdir output/task_{}
```

### B. Slurm CPU / GPU Job Array (`submit.slurm`)
```bash
#!/bin/bash
#SBATCH --job-name=sci_sweep
#SBATCH --partition=compute        # or gpu (add #SBATCH --gres=gpu:1)
#SBATCH --cpus-per-task=8
#SBATCH --array=0-31%8
#SBATCH --output=logs/slurm_%A_%a.out

set -euo pipefail
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8}
ID=${SLURM_ARRAY_TASK_ID}
[[ "${ID}" -eq 0 ]] && ./solver_cmd --config configs/prod.json --dry-run
./solver_cmd --config configs/prod.json --slice "${ID}" "${ID}" --outdir "output/task_${ID}"
```

### C. PBS / Torque Array (`submit.pbs`)
```bash
#!/bin/bash
#PBS -N sci_sweep
#PBS -l nodes=1:ppn=8,walltime=24:00:00
#PBS -t 0-31%8
#PBS -j oe
cd "${PBS_O_WORKDIR}"
ID=${PBS_ARRAYID}
./solver_cmd --config configs/prod.json --slice "${ID}" "${ID}" --outdir "output/task_${ID}"
```
