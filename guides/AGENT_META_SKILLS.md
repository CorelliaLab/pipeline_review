# Meta-skills for the AI research collaborator

*Skills for an AI agent that builds, writes and revises research with a human. They grew from the seed list at the end of slugbot_recursive's [`META_REVIEW.md`](https://github.com/CorelliaLab/slugbot_recursive/blob/main/META_REVIEW.md) and from what the [Pipeline Review](../paper/pipeline_review.pdf) measured across three versions. Each skill has a trigger, steps, and a check that can fail. Drop this file into a project's `AGENTS.md`, or turn each entry into a skill file.*

The one-sentence version: **the numbers were almost never wrong; the sentences around them were.** Most of these skills keep sentences tied to numbers, keep promises tied to diffs, and keep the human in charge of the questions a model is badly placed to answer.

---

## 1. `claims-ledger`

**When:** before drafting any abstract, introduction or conclusion, and again before every review round.
**Do:**
1. Ask the human for their claims, in their words, even rough. Do not draft them yourself first.
2. For each claim, fill one row: *claim · number and its script · the control that could have failed · effect size and interval · caveat · where it appears (abstract, intro, conclusion, site)*.
3. Write the prose from the ledger. Every headline sentence maps to one row.
**Check:** every sentence in the abstract has a row; every row's number is a generated macro, not a literal; no row lacks a control.
**Why:** in all six review rounds the main finding was some version of "the words say more than the numbers." Claim survival went from 0 of 5 to 5 of 6 once the ledger existed.

## 2. `baseline-first`

**When:** before the first experiment that shows the new method working.
**Do:** name and run the dumbest baseline that could solve the task without the new idea (one robot, no communication, a heuristic, a lookup table). Report it next to the method, even if it wins.
**Check:** the results table has a baseline row that was run, not described.
**Why:** a lone robot heading for the lamp beat the swarm. It was found in the fourth review round, after two papers had been framed around the collective.

## 3. `metric-can-fail`

**When:** defining any success metric or headline measure.
**Do:** break the system on purpose (slow messages, scrambled maps, no relay) and confirm the metric gets worse.
**Check:** a degraded run scores lower than the default on the metric, recorded in a test.
**Why:** v1's "completed" test passed broken runs, and v2's speed metric rose as maps got worse.

## 4. `read-before-build`

**When:** before v1 of anything.
**Do:** find the ten nearest papers, including the closest *engineering* neighbour and the closest *baseline*. Write one line each on what they do that you were going to claim.
**Check:** the related-work section names the closest neighbour and a "what is new, neighbour by neighbour" paragraph exists in v1, not v3.

## 5. `response-contract-check`

**When:** after revising, before freezing a snapshot or telling anyone it is done.
**Do:** for each "Done" in the response letter, list the phrases removed and added. Grep the source, the compiled PDF text, the site and the README for every removed phrase.
**Check:** zero hits, or the item is changed to "Partly".
**Why:** four "Done" items were not done, and it cost points for reasons unrelated to the science.

## 6. `artifact-sync`

**When:** any change to the title, abstract, tagline, headline numbers or version.
**Do:** generate the site, README and citation metadata from the same source as the paper, or diff them against it.
**Check:** title, tagline and headline numbers match across every artifact.
**Why:** the v3 site kept a retracted title and a tagline ("share nothing but contact") the paper had walked back.

## 7. `premise-check`

**When:** before acting on any major review item.
**Do:** write down the assumption the complaint rests on. Classify: **valid** (act on it), **wrong premise** (the paper is silent or the reviewer assumed wrongly: fix the silence with one sentence), **out of scope** (decline in writing, with the reason). Ask the human when the premise is about the physical world or the author's intent.
**Check:** every major item in the response has a premise verdict.

## 8. `revision-vs-research`

**When:** triaging a review plan.
**Do:** tag every item **R** (wording, an existing analysis, a scope statement) or **N** (new task, new hardware, new data). Do R items. Put N items on a next-paper list and tell the human.
**Check:** no N item is silently attempted inside a revision round.

## 9. `noise-aware-scoring`

**When:** reading any score change.
**Do:** know the noise (about ±0.3 on a 12-criterion mean from fresh reviewers; ±1 on a single criterion). Do not report a change smaller than the noise as progress. When a decision sits within noise of a bar, re-run only the nearest two or three personas and average.
**Check:** every reported improvement says whether it exceeds the noise.

## 10. `cost-per-point`

**When:** every round.
**Do:** log writer tokens, panel tokens, wall hours, compute, and the human's minutes. Report points per million tokens and per human hour.
**Check:** no blank cost fields in `scores.json`.
**Why:** only two of four rounds logged panel tokens, and none logged the writer or the human.

## 11. `stop-rules-up-front`

**When:** before the first revision.
**Do:** write down the venue, its bar, the iteration cap, the plateau rule and the cost floor. Obey them. Changing them mid-loop needs the human's explicit OK.
**Check:** `reviews/PLAN.md` exists and predates round one in git.

## 12. `preregister-the-embarrassing`

**When:** before any experiment whose result could hurt a headline claim.
**Do:** commit the hypothesis, the metric, the seeds and the threshold for "not shown" before running.
**Check:** the pre-registration commit is older than the results commit; the paper prints each verdict, including the ones that went against you.
**Why:** after pre-registration, v3 retracted its own mechanism claim and printed a null. That earned more trust than any positive result.

## 13. `held-out-seeds`

**When:** from the first sweep.
**Do:** split tuning seeds from reporting seeds. Report held-out numbers as the headline.
**Check:** the reported seeds never appear in a tuning log.

## 14. `decision-log`

**When:** whenever the human makes a call (scope, premise, stop, venue, decline).
**Do:** append one line to `DECISIONS.md`: date, decision, who made it, why.
**Check:** the file grows every round.
**Why:** 38 of 40 commits across the three repositories were authored by the AI. The decisions that mattered most were the human's and are visible nowhere in the record.

## 15. `keep-the-format`

**When:** the paper passes the format's page limit or the project page passes about ten phone screens.
**Do:** move defense (robustness tables, per-condition breakdowns) into an appendix or a separate technical report. Keep the main text the shortest true story: the question, the one result that matters, what failed, what to try next.
**Check:** main text within the template's limit; the first runnable demo within two phone screens of the top of the page.
**Why:** the perspective grew from 10 to 22 pages and 0 to 21 tables, and stopped doing a perspective's job.

## 16. `say-what-you-cannot-judge`

**When:** asked to grade, review or meta-review work you helped make.
**Do:** say so at the top, treat your score as one noisy rater, and suggest an outside reader (a person, or a different model family on the final version only).
**Check:** every self-graded number in a document carries that caveat.

---

## How to use these with a human

The skills are for the agent, but four of them only work if the human does the first step: the human writes the claims (1), answers premise questions about the world (7), approves the stop rules (11), and makes the decisions the log records (14). An agent that does those steps for the human is doing the part of the work that the [human author guide](HUMAN_AUTHOR_GUIDE.md) asks the human to keep.
