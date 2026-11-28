# Templates for Living Project Documents & `gate_config.json`

## 1. `gate_config.json` Schema (Project Root)

Lock verified benchmarks into `must_appear` and retired buggy numbers/phrases into `must_absent` + `retired_patterns` so no later editing pass can regress a resolved issue:

```json
{
  "mode": "imrad",
  "tex_file": "main.tex",
  "metrics_file": "metrics.json",
  "sentinels": [
    "\\begin{document}",
    "\\end{document}",
    "\\begin{abstract}",
    "\\end{abstract}",
    "\\maketitle",
    "\\section{Conclusions}"
  ],
  "retired_patterns": [
    {"pattern": "\\bcrucially\\b", "reason": "promotional adverb"},
    {"pattern": "\\bremarkably\\b", "reason": "unquantified promotional adverb"},
    {"pattern": "\\bunveil(?:s|ed|ing)?\\b", "reason": "AI cliché verb"}
  ],
  "must_appear": [
    {"needle": "eq:governing", "label": "governing equation label"},
    {"needle": "0.998", "label": "headline test R^2 from metrics.json"}
  ],
  "must_absent": [
    {"needle": "TODO", "label": "draft placeholder"}
  ],
  "cache_sync_pairs": []
}
```

---

## 2. `review_audit.md` Entry Template

Append every substantive audit or data-backed manuscript fix to `references/docs/review_audit.md`:

```markdown
## YYYY-MM-DD — <Short Title of Audit / Pass>

1. **Issue & Location**: <Section / Eq / Table, file:line>
   - **Verification**: Checked `<solver/script/dataset>` (`<exact values>`).
   - **Resolution**: <Exact mathematical or quantitative correction applied>.
2. **Verification Boundary**: <State explicitly if no new simulation/training runs were launched and list any open runs or author placeholders>.
3. **Build & Gate QA**: `latexmk -pdf main.tex` -> `<N>` pages, 0 LaTeX errors, 0 undefined citations/refs, 0 overfull boxes; `run_manuscript_gate.py` -> PASSED; `check_references.py` -> PASSED.
```
