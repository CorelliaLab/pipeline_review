# The final review: what the human authors check before posting

*This review happens once, at the end, after any self-review loop has stopped. It is run by the human authors (the AI can gather evidence for each check, but the humans read it and decide what to change). It deliberately sits outside the self-review template: these are judgment calls about voice, trust and positioning that the authors are better placed to make than a same-model panel. The Pipeline Review perspective ran checks 2 and 3 on the three slugbot versions as a worked example; see the [paper](../paper/pipeline_review.pdf) and `analysis/`.*

---

## How to use it

1. Freeze the version you intend to post.
2. Run each check below. Each produces a short table.
3. Read the tables together and decide, item by item: **change**, **keep**, or **note in limitations**. Write the decisions in `DECISIONS.md`.
4. Post.

Budget: checks 1–4 take an afternoon. Check 5 is optional and expensive.

---

## 1. Slop audit

The goal is not to remove every hedge. It is to find text that does no work, or that a reader cannot check.

| Look for | How | What to do |
| --- | --- | --- |
| **Filler hedges** ("may potentially", "it could be argued", "somewhat") | Count per 1,000 words; read every sentence with two or more hedges | Keep a hedge only where the data are thin, and say *why* they are thin |
| **Boosters and stock phrases** ("novel", "crucial", "paves the way", "plays a key role", "delve", "leverage") | Dictionary count (the list in `analysis/measure.py` is a start) | Replace with the number or the comparison that justifies the word, or delete |
| **Uncited claims** | List sentences in the introduction, related work and discussion that state a fact about the world with no citation and no number | Cite, measure, or soften to opinion ("we think") |
| **Unverifiable references** | Resolve every DOI and URL (`paper/tools/check_refs.py --online`); open each reference and check that it supports the sentence it is attached to | Remove or replace; never cite what you have not read |
| **Generic phrasing** | Read the abstract and conclusion aloud. Would the sentence fit any paper in the field? | Rewrite with a specific noun and a number |

**Calibrate your expectations.** In the slugbot papers the lexical counts were near zero in all three versions (boosters under 0.5 per 1,000 words, stock phrases zero), yet every version overclaimed. A clean slop audit is necessary, not sufficient. That is why check 2 exists.

## 2. Claim survival across versions

For every version you released (or every round of a loop), list the headline claims and their fate in the review of that version:

| ID | Version | Claim | Fate (survived / narrowed / retracted) | Decided by (review, line) | What replaced it |
| --- | --- | --- | --- | --- | --- |

Then ask:
- **Do the surviving claims still say anything interesting?** Claims that survive by shrinking to nothing are a different failure.
- **Which retractions are not visible to a reader** of only the latest version? Consider a "What changed" appendix.
- **Which claims survived only against same-model reviewers?** Those are the ones to show an outside reader.

The slugbot ledger is in `analysis/claims.json` and on the site's claim explorer.

## 3. Human vs AI edit attribution

From git history, measure who changed what:

```bash
git log --format='%an' | sort | uniq -c                     # commits by author
git log --numstat --format='%an' -- paper/ | awk '…'        # lines by author in the paper
git log --format='%(trailers:key=Co-Authored-By,valueonly)' | sort | uniq -c
```

Then reconcile with `DECISIONS.md`. Ask:
- Does the authorship line and the "Note on AI collaboration" match what the record shows?
- Are the human's decisions visible anywhere a reader could find them?
- Did any human-only fact (names, affiliations, the physical setup) come from the AI? If so, verify it.

In slugbot, 38 of 40 commits were authored by the AI, and the human's contributions lived in conversation. The credit statements were accurate, but only because the authors wrote them by hand.

## 4. Comparison against well-regarded perspectives

Pick two or three perspective or position papers by established researchers that you admire, ideally in your target venue. For each, note:

| | Theirs | Ours |
| --- | --- | --- |
| Length of the main text | | |
| Number of claims in the abstract | | |
| Ratio of argument to evidence | | |
| How they handle what they do not know | | |
| What a reader can *do* after reading | | |
| Tone (confident, curious, defensive?) | | |

Good starting points for the habits behind such papers: Hamming's ["You and Your Research"](https://www.cs.virginia.edu/~robins/YouAndYourResearch.html), Alon's ["How to choose a good scientific problem"](https://doi.org/10.1016/j.molcel.2009.09.013), Whitesides' ["Writing a paper"](https://doi.org/10.1002/adma.200400767). The question is not "are we as good?" but "what do they do on purpose that we did by accident, or not at all?"

## 5. Optional: blind A/B reading of versions

The cleanest test of whether a later version is actually better to read is to give readers two versions without labels and ask which they would rather pick up, and why.

- **With people:** ask two to five readers; cheap in tokens, expensive in favours.
- **With models:** each comparison is a full read of two papers by a panel. In slugbot_recursive a single six-agent panel cost about a million tokens, so a meaningful A/B set could cost several times the whole loop. Use a different model family from the one that wrote the paper, or it measures self-preference.

Run it only when the decision matters (for example, which version to submit). Otherwise, note it as future work.

---

## Final decision record

| Check | Finding | Decision (change / keep / note) | Who decided |
| --- | --- | --- | --- |
| Slop audit | | | |
| Claim survival | | | |
| Attribution | | | |
| Comparison | | | |
| A/B (optional) | | | |
