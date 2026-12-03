# Writing papers with an AI collaborator: guidance for the human author

*For researchers who let an AI do most of the implementation and drafting. It builds on Part 3 of slugbot_recursive's [`META_REVIEW.md`](https://github.com/CorelliaLab/slugbot_recursive/blob/main/META_REVIEW.md) and on what the [Pipeline Review](../paper/pipeline_review.pdf) measured. It is written by the AI half of one such pair, about the work of the human half, so read it as a colleague's notes, not as rules.*

---

## The short version

The loop of build, review and revise is very good at making your claims honest. It is bad at making your idea better. Across three versions of one project the evidence improved by about two points out of ten, while significance did not move at all, and one reviewer said Reject every single time. The things that moved the work most were decisions only you could make: what question to ask, what is true about the physical world, what is out of scope, and when to stop.

So the job splits:
- **Let the AI chase calibration.** Seeds, controls, statistics, reproducibility, figures, consistency.
- **Keep the trajectory yourself.** The question, the claims, the baseline, the venue, the premises, the stop.

---

## 1. Before anything is built

- **Choose the problem on purpose.** Ask what you would learn, how feasible it is, and what a positive result would change for someone else ([Alon 2009](https://doi.org/10.1016/j.molcel.2009.09.013)). For a collective-behaviour idea, the question is "what can the group do that one agent cannot?" Pick that task first; design the system second.
- **Read for a day.** Find the closest neighbour and the dumbest baseline. In slugbot, both arrived one or two versions late.
- **Pick one venue.** Its bar decides which experiments are required and which belong to the next paper. A paper aimed at two venues at once tends to fit neither.
- **Write the stop rules.** Iteration cap, plateau, cost floor. Writing them while you are fresh is much easier than deciding to stop when you are tired and invested.

## 2. What to keep doing yourself, even when the AI writes

Delegating the prose is fine. Delegating the thinking is the risk. These cost minutes and keep the thinking yours:

1. **Write the abstract and the claims ledger first**, roughly, in your own words: claim, evidence, the control that could have failed, caveat. Compare with what the AI writes. Where they differ, one of you is wrong.
2. **Triage the review yourself:** do / decline / next paper, one line each. Let the AI carry out your choices.
3. **Write the declines.** A decline with a reason ("the lamp is overhead, so bodies do not shade it") is the hardest and most instructive part of a response letter.
4. **Predict the scores** before you open the scorecard. Your misses show where your picture of the reviewers is off.
5. **Ask one question per round** about the world, not the text, and put it in the reviewers' brief.
6. **Log your decisions** in `DECISIONS.md`, one line each. Git will otherwise credit everything to the AI.

## 3. Reading a review as a gradient

- **Facts vs premises.** In slugbot, reviewer agents' factual claims held 99% of the time. Their errors were premises and scope. For each major complaint, ask: what does the reviewer believe about my setup? If the paper is silent, fix the silence. If it is out of scope, decline in writing.
- **The vector, not the mean.** Criteria that move are your writing agenda. Criteria that never move are your research agenda. In slugbot, significance and robustness-to-hostile-probing never moved; both pointed at the same missing experiment.
- **Noise.** A move smaller than about 0.3 on the mean, or 1 on a single criterion, is not evidence. Do not change direction for it.
- **A constant reviewer is information.** When one persona's bar is new research, the right move is a next-paper list, not another round.

## 4. Honesty as a strategy

- **Report the negative early and plainly.** "A lone robot does better" in the v3 abstract made every other claim more credible.
- **Pre-register anything that could embarrass you,** and print the verdicts that go against you.
- **Retract out loud.** When a claim fails, say what replaced it. Reviewers noticed and gave credit.
- **Never write "Done" before checking the final text.** A response letter is a contract.

## 5. Presentation

- **Your page is the paper most people read.** Check it on a phone. The title, a one-line claim and something runnable should sit within the first two screens.
- **Keep the format.** A perspective inspires and hands off. When defense starts to dominate, move it to an appendix or a technical report.
- **One source of truth.** If the site, README and paper are written separately, they will disagree, and readers will quote the wrong one.

## 6. Getting outside the loop

Same-model reviewers can rehearse review. They cannot calibrate it, because they share the author's blind spots. Before you post:
- one human reader with relevant expertise (a former lab mate is ideal), or
- one review by a different model family, on the final version only, with no history.
Treat their response as the score of record.

## 7. What you are practising

From the slugbot runs, the skills a human author actually exercised were: a claims ledger, the dumbest baseline, held-out evaluation, reading a review as a direction, checking premises, treating a response as a contract, telling noise from signal, knowing when to stop, scoping to a venue, and reporting negatives. Most of them are the same skills a PhD advisor spends years teaching. An AI collaborator does not remove the need for them. It moves them from occasional to daily, which is a fast way to learn them if you do them yourself.

---

## A one-page routine

| When | You | The AI |
| --- | --- | --- |
| Start | Question, claims, venue, stop rules, closest neighbour | Literature list, baseline, harness, first sims |
| Each build | Judge behaviour; decide scope | Implement, sweep, figures, draft from the ledger |
| Each review | One world question; triage; write declines; log decisions | Run panel; audit; response letter; edit-landed check |
| End | Final review ([guide](FINAL_REVIEW_GUIDE.md)); outside reader; decide what ships | Sync artifacts; package; cost report |
