# How to review this perspective

*Optional advice for a human or agent reviewer.*

**Orient in ten minutes.** Read the abstract and Fig. 1 of `paper/pipeline_review.pdf`, open `site/explorer.html`, then skim `analysis/claims.json`.

**Run one thing.** `bash analysis/fetch_sources.sh && python3 analysis/measure.py` — every measured number regenerates from the frozen sources.

## Claims vs evidence

| Claim in the paper | Script / file |
| --- | --- |
| Claim survival 0/5, 2/7, 5/7 | `analysis/claims.json` (hand-coded), counted in `plot.py` |
| Evidence criteria 4.75 → 6.5; idea criteria 5.0 → 5.5 | `slugbot_recursive/reviews/scores.json` via `measure.py` → `plot.py:score_groups` |
| Reviewer facts held 99% of 148 | `measure.py:postdoc_audit` (verdict column of each Postdoc audit table) |
| Lexical indicators near zero | `measure.py:lexical` (dictionaries in the same file) |
| 4 retired phrases in the v3 paper, 4 on the v3 site | `measure.py:promise_check` |
| Pages, tables, phone screens | `measure.py:paper_metrics`, `ux_probe.mjs` |
| Our grades | `analysis/grades.json` (one grader, reasons per cell) |

## Known soft spots

1. **Circularity.** The same model built, reviewed and graded everything.
2. **One coder** for the claim ledger; "survived" vs "narrowed" is a judgment.
3. **Regex-counted letters and audits.** `response_status` and `postdoc_audit` parse free text; spot-check them.
4. **Lexical lists** are fixed by us and crude.
5. **Commit spans** bound packaging time, not working time.
6. **The confound section** is the human author's perspective, not a finding.

## Please don't

Edit `TODO(author)` items, the author's quoted views, or the credit lines; hand-edit `results/` or `paper/generated/`.
