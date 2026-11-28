# Domain-General Multi-Agent `run_workflow` Orchestration Scripts

Use Antigravity's `run_workflow` tool to orchestrate `sci-solver-architect`, `sci-data-figure`, and `sci-manuscript-auditor` across any computational physics, chemistry, materials, engineering, PDE, or SciML workspace.

---

## Workflow 1: Parallel 4-Angle Pre-Submission Audit

```python
FINDING_SCHEMA = {
    "type": "object",
    "properties": {
        "angle": {"type": "string"},
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "severity": {"type": "string", "enum": ["Critical", "Major", "Moderate", "Minor"]},
                    "location": {"type": "string"},
                    "evidence": {"type": "string"},
                    "fix": {"type": "string"}
                },
                "required": ["severity", "location", "evidence", "fix"]
            }
        }
    },
    "required": ["angle", "findings"]
}

ANGLES = [
    (
        "sci-solver-architect",
        "Code <-> Formulation Audit",
        "Audit every governing equation, loss/objective term, operator sign, 2*pi/Fourier convention, "
        "unit conversion, boundary condition, and normalization in the manuscript against the production "
        "codebase. Verify single-parameter convergence/seed controls. Do not edit files; report file:line anchors."
    ),
    (
        "sci-data-figure",
        "Metrics & Uncertainty <-> Prose/Table Audit",
        "Cross-check every numerical value, uncertainty (+/- SD, SEM, or 95% CI), ratio R, L1 difference D, "
        "MAE/RMSE/R^2, and ordered tuple across Abstract, Main Text, Tables, Captions, and Supplement against "
        "metrics.json (and metrics_macros.tex). Flag any metric-type conflation."
    ),
    (
        "sci-data-figure",
        "Figure & Visual Consistency Audit",
        "Inspect all active figures and plot scripts against manuscript captions and prose: verify panel tags, "
        "units, error-bar disclosures, consistent Okabe-Ito method colors across panels, and zero label/legend overlaps."
    ),
    (
        "sci-manuscript-auditor",
        "Architecture, Epistemic Calibration & Bib Audit",
        "Audit manuscript (.tex + \\input files + SI) and .bib files for: (1) Intro gap clarity without self-injury, "
        "(2) Results number echoing in Intro/Discussion/Conclusions, (3) unsupported causal/novelty/SOTA upgrades or "
        "AI clichés, and (4) citation accuracy, BibTeX capitalization/math balance, and cross-references."
    ),
]

phase("Parallel 4-Angle Audit")
reports = await parallel(
    ANGLES,
    lambda item: agent(
        prompt=item[2],
        schema=FINDING_SCHEMA,
        role=item[1],
        type_name=item[0],
        workspace="inherit",
    ),
)

phase("Synthesize Action Plan")
summary = await agent(
    prompt=(
        "Synthesize these 4 specialist audit reports into a deduplicated, evidence-verified "
        "revision plan ordered Critical -> Major -> Moderate -> Minor:\n\n" + str(reports)
    ),
    schema={"type": "string"},
    role="Lead Scientific Editor",
    type_name="sci-manuscript-auditor",
)
print(summary)
```

---

## Workflow 2: Post-Run Metrics, Figures & Manuscript Sync Pipeline

```python
phase("Stage 1: Rebuild Metrics, Macros & Figures")
data_step = await agent(
    prompt=(
        "Recompute metrics.json (and metrics_macros.tex if used) plus affected figures from updated outputs. "
        "Run validate_metrics.py and visually inspect updated .png figures via read_file."
    ),
    schema={
        "type": "object",
        "properties": {
            "changed_metrics": {"type": "array", "items": {"type": "string"}},
            "updated_figures": {"type": "array", "items": {"type": "string"}},
            "validation_passed": {"type": "boolean"}
        },
        "required": ["changed_metrics", "updated_figures", "validation_passed"]
    },
    role="Metrics & Figure Curator",
    type_name="sci-data-figure",
)
assert data_step["validation_passed"], f"Metrics validation failed: {data_step}"

phase("Stage 2: Sync Manuscript & Run Gate")
ms_step = await agent(
    prompt=(
        f"Updated metrics and figures: {data_step}.\n"
        "Update all affected prose/table values, run check_references.py and run_manuscript_gate.py, "
        "compile via latexmk -pdf with zero errors/overfull boxes, and append to review_audit.md."
    ),
    schema={"type": "string"},
    role="Manuscript Gatekeeper",
    type_name="sci-manuscript-auditor",
)
print(ms_step)
```
