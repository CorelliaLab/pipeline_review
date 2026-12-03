# Self-review template, v2

*An updated version of the six-persona self-review from [slugbot](https://github.com/CorelliaLab/slugbot/blob/main/SELF_REVIEW_TEMPLATE.md), rewritten after three rounds of using it (slugbot, slugbot_redux, slugbot_recursive). The evidence behind each change is in the [Pipeline Review perspective](../paper/pipeline_review.pdf). This template is for the review **inside** a revision cycle. The human authors' end-of-project checks, including the slop audit, live in a separate document, [`FINAL_REVIEW_GUIDE.md`](FINAL_REVIEW_GUIDE.md), on purpose.*

---

## What changed from v1, and why

| Change | Why (what happened in the slugbot runs) |
| --- | --- |
| **Premise column** in the Postdoc's audit: valid / wrong premise / out of scope | Reviewers' facts held 99% of the time; their mistakes were premises (lamp in the plane of the robots) and scope (bench data for a project with no hardware). Only valid items should cost points. |
| **R/N tags** on every Must item: revision or new research | One persona's bar ("a task the collective must win") was new research, so it could never move. N items go to a next-paper list. |
| **Edit-landed check** before freezing a snapshot | Four "Done" items in a response letter were still in the text, and the project page was never updated. |
| **Artifact sync**: paper, site, README, `CITATION.cff` checked against one source | The v3 site kept an old title and a tagline the paper had retracted. |
| **A reader persona** (7th reviewer, optional) | Nothing in the panel asked "would I pick this up?", and the perspective drifted into a 22-page defense. |
| **One human-written question per round** | Same-model reviewers share blind spots; nobody asked where the lamp was. |
| **Required cost logging**, writer and panel, plus the human's minutes | Costs were half logged, so the stop rule saw score and never cost. |
| **Stop rules and venue bar written before the first round** | Kept the loop from polishing noise; worked well in v3, so it is now required. |
| **No slop audit here** | Lexical slop was near zero in all three versions; the real problems were claim-level and are already covered by the Advisor and Postdoc. A style audit belongs to the humans at the end. |

Everything else from v1 of the template still holds: it is optional, it runs only when the author asks after the perspective is complete, and the reviews are published unedited.

---

## Before you start

**Run it only on request.** A panel costs on the order of a million tokens. Most perspectives do not need one. The author decides which ideas earn a review.

**Write these down first** (in `reviews/PLAN.md`), and do not change them mid-loop without asking the author:

1. **The venue and its bar.** Which venue, which article type, and what score profile you think it implies. One venue per paper.
2. **The stop rules.** Iteration cap, plateau threshold (two rounds under a gain about the size of reviewer noise), target met, blocked.
3. **The cost floor.** Stop when a round buys fewer than *x* points per million tokens (start with 0.1), or when the human's time per point stops being worth it.
4. **The claims ledger** (see [`HUMAN_AUTHOR_GUIDE.md`](HUMAN_AUTHOR_GUIDE.md)): each headline claim, its evidence, the control that could have failed, and the caveat. Written by the human, roughly, before the first round.

**Honest caveat for the review page.** The reviewers are usually the same model that built the project. Fresh agents remove memory, not shared blind spots. Say so on the page. This is a rehearsal for human review, not a substitute.

---

## The panel

Every reviewer reviews the **whole repository**: paper, code, results, site, `AGENTS.md`.

| # | Name | Aim | Scores (0–10) |
| --- | --- | --- | --- |
| 1 | **The Advisor** (PI) | Red-mark everything; say what to keep; never soften what's weak. | A1 claims match evidence · A2 rigor |
| 2 | **Reviewer 2** | Argue for rejection with true, evidenced criticism only. | R1 robustness to hostile probing · R2 novelty and positioning |
| 3 | **The Champion** | Articulate the value better than the authors; smallest credible fixes. | C1 significance · C2 clarity |
| 4 | **The Builder** (industry engineer) | Will it work in the real world? | B1 realism of the model · B2 path to a build |
| 5 | **The Naturalist** (expert from the inspiration's field) | Fidelity to the real phenomenon; what to borrow next. | N1 mechanistic fidelity · N2 borrowed mechanisms tested, not decorative |
| 6 | **The Postdoc** (meta) | Review the reviewers, verify claims against the repo, write the plan. | P1 verified soundness · P2 reproducibility and hand-off; final vector |
| 7 | **The Reader** (optional) | A smart newcomer from a neighbouring field with ten minutes. | D1 "would I pick this up?" · D2 time to first insight |

Use the anchors from the slugbot_recursive [`RUBRIC.md`](https://github.com/CorelliaLab/slugbot_recursive/blob/main/reviews/RUBRIC.md): 0–2 missing or invalidating, 3–4 critical flaw, 5–6 major problems, 7–8 minor problems, 9–10 exemplary. Whole numbers. Equal weights. Report the vector, not only the mean: the criteria that never move are the research agenda, the ones that move are the writing agenda.

**The Reader persona prompt.** "You are a researcher from a neighbouring field who found this project page on social media. You have ten minutes and no obligation. Open the project page on a phone-sized screen first, then the paper. Report: what you understood after one minute, three minutes and ten; the first thing you would try; what made you want to stop; and whether you would forward it to a colleague, and why. Do not review the rigor; others do that." Score **D1** (would pick it up) and **D2** (time to the first real insight). Skip this persona for full-paper venues if tokens are tight; keep it for perspectives.

---

## Process

1. **Revise.** Answer the last plan. Update files in place.
2. **Write `reviews/RESPONSE.md`.** For each Must/Should item: Done / Partly / Declined because… / Next paper (N items). For each Done, list the exact phrases removed and added.
3. **Run the edit-landed check** (script, not an agent). For every Done item, grep the paper source, the compiled PDF text, the site and the README for each removed phrase. Any hit blocks the freeze. Then run the **artifact sync** check: title, tagline, abstract and version string must match across paper, site, README and `CITATION.cff`, or be generated from one source.
4. **Freeze a snapshot** at a commit and record the hash. Remove score files and old rubric tables from the reviewers' copy so they cannot anchor.
5. **Add one human question.** The human author writes one question for the panel this round, about the world rather than the text (e.g. "Where is the lamp?"). It goes into the brief.
6. **Launch reviewers 1–5 (and 7) in parallel** as fresh agents with no memory of building the project. They do not read each other.
7. **Launch the Postdoc** with the snapshot, the brief and the reviews. Besides the plan, it fills the audit table below.
8. **Score.** Parse the final vector into `scores.json`, together with the round's cost line.
9. **Publish unedited** and **decide**: apply the stop rules, then hand the plan to the next round or stop.

### The Postdoc's audit table (now with a premise column)

| Claim | Reviewer | Fact | Premise | How I checked |
| --- | --- | --- | --- | --- |
| "Bodies shade the lamp" | R2 | Confirmed in code (no occlusion model) | **Wrong premise** if the lamp is overhead; the paper never says. Fix the silence. | read `sim:439` |
| "No bench data" | Builder | Confirmed | **Out of scope** for a perspective with no hardware. Decline with reason. | — |

Only rows whose premise is **valid** may lower a score. Wrong premises become one-line clarifications in the paper; out-of-scope items become declines in the response.

### The revision plan (now tagged)

Each Must / Should / Nice item has: effort (S/M/L), **type (R revision / N new research)**, the concerns it answers, and a done-when that a script can check where possible. N items are moved to `reviews/NEXT_PAPER.md` and do not count against this paper.

### The cost line (required)

```
cost: writer_tokens=…  panel_tokens=…  writer_hours=…  panel_hours=…  human_minutes=…  compute="…"
```

`SCORES.md` shows **points per million tokens** and **points per human hour** next to the roll-up.

---

## Shared brief additions

Add these to the v1 brief:

```markdown
## Also this round
- The author's question for this round: <one question, written by the human>.
- For every major criticism, state the assumption it rests on (about the physical setup,
  the scope of a perspective, or the venue). If the paper is silent on that assumption, say so.
- Tag every request as R (revision of this paper) or N (new research for a later paper).
- Check that the project page says the same thing as the paper (title, tagline, headline numbers).
```

---

## Stop and report

When a stop rule fires, the final report names: the best iteration and its commit, the vector at each round, the cost per round, the items moved to the next paper, and which criteria never moved. Then the human authors run the [final review](FINAL_REVIEW_GUIDE.md) before anything is posted.

---

## Checklist

- [ ] The author asked for this review, after the perspective was complete
- [ ] `reviews/PLAN.md` names the venue, bar, stop rules, cost floor and the human's claims ledger, written before round one
- [ ] `RESPONSE.md` lists removed and added phrases for every Done item
- [ ] The edit-landed and artifact-sync checks passed before the snapshot was frozen
- [ ] The human's question for the round is in the brief
- [ ] Reviewers were fresh, independent, read-only, and could not see old scores
- [ ] The Postdoc's audit has fact **and** premise verdicts; only valid premises cost points
- [ ] Every Must item is tagged R or N; N items moved to `NEXT_PAPER.md`
- [ ] The cost line is complete, including the human's minutes
- [ ] Reviews published unedited, with the same-model caveat
