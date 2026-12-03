# AGENTS.md — brief for AI agents (and humans)

## The idea in one paragraph

Three repositories hold three versions of one research perspective (slugbot v1, slugbot_redux v2, slugbot_recursive v3), built by a human and an AI and reviewed by fresh instances of the same AI. This repository measures them as data, frozen at 2026-12-03 12:25 UTC, to ask what the build-review-revise process improved (calibration, evidence) and what it did not (the idea's significance, the format's readability). It also ships a kit of guides for the next human–AI pair.

## Repo map

| Path | What | Notes |
| --- | --- | --- |
| `analysis/sources.json` | Frozen commits | `measure.py` refuses to run on other commits |
| `analysis/measure.py` | All measured numbers | Standard library + `pdfinfo` |
| `analysis/ux_probe.mjs` | Page measurements | Playwright/Chromium |
| `analysis/claims.json` | Claim ledger | Hand-coded; every entry cites its source and the deciding review |
| `analysis/grades.json` | One grader's scores | Circular by construction; say so wherever used |
| `analysis/plot.py` | Figures, `paper/generated/numbers.tex`, tables | Every number in the paper comes from here |
| `paper/pipeline_review.tex` | The paper | Uses only generated numbers for measured values |
| `guides/*.md` | Companion kit | Cited from the paper's Sec. 8 |
| `tools/build_site.py` | Site | Title, abstract and checklist are read from the `.tex`, so they cannot drift |

## House rules

1. **Read-only on the sources.** Never write to slugbot, slugbot_redux or slugbot_recursive.
2. **Every number from a script.** Hand-coded judgments live only in `claims.json` and `grades.json`, with reasons.
3. **One source of truth.** Rebuild the site after any paper change (`tools/build_site.py`).
4. **Say what you cannot judge.** The same model built, reviewed and graded this work.
5. **Human-only text** (the author's views in Sec. 6, the tweet tag) stays the author's; mark gaps `TODO(author)`.
6. References must pass `python3 paper/tools/check_refs.py` (and `--online` in CI).

## Open questions (same list as the paper)

1. Outside calibration: re-score the three final versions with a different model family and two human swarm-robotics researchers, blind to version.
2. Separate the human from the pipeline: run the v3 loop on a fresh idea with no human steering, and with an expert steering.
3. Does the loop help ideas at all? Add an explicit research step (a task the collective must win) and see whether significance moves.
4. A reader persona: does a "would I pick this up?" reviewer stop the drift from perspective to full paper?
5. Cost-aware stopping: log writer, panel and human cost per round; compare a points-per-token stop rule with the plateau rule.
6. Blind A/B by readers (optional and expensive).

## Suggested first tasks

1. Have a second coder (human or a different model) recode `analysis/claims.json` blind, and report agreement.
2. Add a `--repo` mode to `measure.py` so it can measure any Open Perspective repository.
3. Turn the edit-landed and artifact-sync checks from `guides/AGENT_META_SKILLS.md` into a script and run it on slugbot_recursive.
4. Implement the Reader persona from `guides/SELF_REVIEW_TEMPLATE_v2.md` and run it once on each slugbot page.
