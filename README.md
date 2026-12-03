# Pipeline Review

**One idea, three AI-built perspectives, and what a review loop did and did not improve.**

A perspective (in the [Open Perspective](https://github.com/CorelliaLab/slugbot/blob/main/PERSPECTIVE_TEMPLATE.md) format) that reads three versions of the same project as data: [slugbot](https://github.com/CorelliaLab/slugbot) (v1), [slugbot_redux](https://github.com/CorelliaLab/slugbot_redux) (v2) and [slugbot_recursive](https://github.com/CorelliaLab/slugbot_recursive) (v3, a scored revise-review loop). Evidence frozen **2026-12-03 12:25 UTC** at the commits in [`analysis/sources.json`](analysis/sources.json).

- **Project page:** https://corellialab.github.io/pipeline_review/
- **Paper:** [`paper/pipeline_review.pdf`](paper/pipeline_review.pdf)
- **Explorer** (claim ledger and score vectors): `site/explorer.html`
- **Companion guides:** [`guides/`](guides/) — [self-review template v2](guides/SELF_REVIEW_TEMPLATE_v2.md), [meta-skills for the AI agent](guides/AGENT_META_SKILLS.md), [guidance for human authors](guides/HUMAN_AUTHOR_GUIDE.md), [final review for the human authors](guides/FINAL_REVIEW_GUIDE.md)
- **Self-review:** [`reviews/SELF_REVIEW.md`](reviews/SELF_REVIEW.md) · **Tweet thread draft:** [`TWEETS.md`](TWEETS.md)

## Reproduce

```bash
bash analysis/fetch_sources.sh      # clones the three source repos at the frozen commits into sources/
python3 analysis/measure.py         # -> results/metrics.json
node analysis/ux_probe.mjs          # -> results/ux.json, results/ux/*.png (needs playwright)
python3 analysis/plot.py            # -> paper/figures/*.png, paper/generated/*.tex
cd paper && pdflatex pipeline_review && bibtex pipeline_review && pdflatex pipeline_review && pdflatex pipeline_review && cd ..
python3 tools/build_site.py         # -> site/ (needs `pip install markdown`)
```

## Repo map

| Path | What it is |
| --- | --- |
| `analysis/sources.json` | The evidence freeze: repos, commits, cutoff |
| `analysis/measure.py` | Measures papers, repos, reviews, response letters, scores, drift |
| `analysis/ux_probe.mjs` | Opens each project page at phone and laptop width |
| `analysis/claims.json` | Hand-coded claim ledger (one coder) |
| `analysis/grades.json` | One grader's scores of each released version, with reasons |
| `analysis/plot.py` | Figures, generated numbers and tables for the paper |
| `results/` | Measured outputs (committed) |
| `paper/` | LaTeX source, bibliography, reference checker, PDF |
| `guides/` | The four companion guides |
| `site/` | Project page, explorer, guides page, self-review page (generated) |
| `tools/build_site.py` | Builds `site/` from the same sources as the paper |

## Credits

Von Simmons (independent researcher; contact via [issues](https://github.com/CorelliaLab/pipeline_review/issues)) and **Claude Opus 5.5** (Anthropic), AI collaborator: analysis scripts, figures, drafting, guides and site, at medium reasoning effort. The analysis is of work the same model did; see the paper's limitations.

Code: MIT ([`LICENSE`](LICENSE)). Paper, guides, figures and text: CC BY 4.0 ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)). `paper/tools/check_refs.py` is reused from slugbot (MIT, same authors).
