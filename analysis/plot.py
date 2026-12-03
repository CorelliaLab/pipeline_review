#!/usr/bin/env python3
"""results/metrics.json + analysis/claims.json + analysis/grades.json -> paper/figures/*.png
and paper/generated/numbers.tex (every number the paper prints).

Usage: python3 analysis/plot.py
"""
import json
import pathlib
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.image import imread

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIG = ROOT / "paper/figures"
GEN = ROOT / "paper/generated"
FIG.mkdir(parents=True, exist_ok=True)
GEN.mkdir(parents=True, exist_ok=True)

M = json.loads((ROOT / "results/metrics.json").read_text())
C = json.loads((ROOT / "analysis/claims.json").read_text())
G = json.loads((ROOT / "analysis/grades.json").read_text())
UX = json.loads((ROOT / "results/ux.json").read_text())

V = ["v1", "v2", "v3"]
VNAME = {"v1": "v1  slugbot", "v2": "v2  redux", "v3": "v3  recursive"}
# Validated categorical slots (reference palette): fates are identities, always direct-labelled.
FATE = {"survived": "#00b894", "narrowed": "#257de0", "retracted": "#f47230"}
VER = {"v1": "#9ec5f4", "v2": "#4f95e6", "v3": "#1b5fae"}  # sequential blue: version order
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "figure.dpi": 200, "savefig.bbox": "tight", "legend.frameon": False,
})


def fate_counts():
    out = {v: Counter() for v in V}
    for c in C["claims"]:
        out[c["version"]][c["fate"]] += 1
    return out


def score_groups():
    its = M["scores"]["iterations"]
    groups = {
        "Evidence (A1, A2, P1, N2)": ["A1", "A2", "P1", "N2"],
        "Idea (R2 novelty, C1 significance)": ["R2", "C1"],
        "Clarity (C2)": ["C2"],
    }
    x = [it["iter"] for it in its]
    return x, {g: [sum(it["final"][k] for k in ks) / len(ks) for it in its] for g, ks in groups.items()}, [it["rollup"] for it in its]


# --------------------------------------------------------------- hero figure
def hero():
    fc = fate_counts()
    fig = plt.figure(figsize=(11, 3.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1.15, 0.9], wspace=0.42)

    # (a) claim fates
    ax = fig.add_subplot(gs[0])
    for i, v in enumerate(V):
        left = 0
        for f in ("survived", "narrowed", "retracted"):
            n = fc[v][f]
            if n:
                ax.barh(i, n, left=left, color=FATE[f], height=0.56, edgecolor="white", linewidth=2)
                ax.text(left + n / 2, i, str(n), ha="center", va="center", color="white", fontsize=9, fontweight="bold")
            left += n
    ax.set_yticks(range(3), [VNAME[v] for v in V])
    ax.invert_yaxis()
    ax.set_xlabel("headline claims")
    ax.grid(axis="y", visible=False)
    ax.set_title("a  Do the headline claims survive review?", loc="left", fontsize=10, color=INK)
    handles = [plt.Rectangle((0, 0), 1, 1, color=FATE[f]) for f in FATE]
    ax.legend(handles, list(FATE), loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=3, fontsize=8.5,
              handlelength=1, columnspacing=1)

    # (b) what the loop moved
    ax = fig.add_subplot(gs[1])
    x, groups, roll = score_groups()
    cols = ["#257de0", "#f47230", "#6a4ce2"]
    ax.axhline(6.5, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.text(-0.1, 6.56, "Frontiers perspective bar", fontsize=7.5, color=MUTED, ha="left", va="bottom")
    nudge = {"Evidence": 0.12, "Clarity": -0.12, "Idea": 0}
    for (g, y), c in zip(groups.items(), cols):
        ax.plot(x, y, color=c, lw=2, marker="o", ms=5, markeredgecolor="white", markeredgewidth=1.5)
        name = g.split(" (")[0]
        ax.text(3.15, y[-1] + nudge[name], name, color=INK, fontsize=8, va="center")
    ax.plot(x, roll, color=INK, lw=1.2, ls=":", marker="s", ms=3)
    ax.text(3.15, roll[-1] + 0.1, "roll-up", color=MUTED, fontsize=8, va="center")
    ax.set_xticks(x, [f"it {i:02d}" for i in x])
    ax.set_xlim(-0.2, 3.9)
    ax.set_ylim(4, 7.6)
    ax.set_ylabel("in-loop score (0-10)")
    ax.set_title("b  The loop moved evidence, not the idea", loc="left", fontsize=10, color=INK)

    # (c) length vs page limit
    ax = fig.add_subplot(gs[2])
    pages = [M["paper"][v]["pages"] for v in V]
    ax.axhspan(6, 10, color="#eef5fd", zorder=0)
    ax.bar(range(3), pages, color=[VER[v] for v in V], width=0.56)
    for i, p in enumerate(pages):
        t = M["paper"][V[i]]["tables"]
        ax.text(i, p + 0.6, f"{p} pp\n{t} tables", ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(range(3), V)
    ax.set_xlim(-0.5, 2.85)
    ax.set_ylim(0, 28)
    ax.set_ylabel("PDF pages")
    ax.grid(axis="x", visible=False)
    ax.set_title("c  ...and the perspective became a paper", loc="left", fontsize=10, color=INK)
    fig.savefig(FIG / "fig_hero.png")
    plt.close(fig)


# ------------------------------------------------------ 12-criterion heatmap
def scores_heat():
    its = M["scores"]["iterations"]
    keys = list(its[0]["final"].keys())
    import numpy as np
    Z = np.array([[it["final"][k] for it in its] for k in keys])
    fig, ax = plt.subplots(figsize=(4.6, 4.4))
    ax.imshow(Z, cmap="Blues", vmin=2, vmax=10, aspect="auto")
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            d = "" if j == 0 else ("+" if Z[i, j] > Z[i, j - 1] else ("-" if Z[i, j] < Z[i, j - 1] else ""))
            ax.text(j, i, f"{int(Z[i, j])}{d}", ha="center", va="center", fontsize=9,
                    color="white" if Z[i, j] >= 7 else INK)
    ax.set_xticks(range(len(its)), [f"it {it['iter']:02d}" for it in its])
    ax.set_yticks(range(len(keys)), keys)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Final score per criterion (0-10); + / - vs previous", fontsize=9.5, loc="left")
    fig.savefig(FIG / "fig_scores.png")
    plt.close(fig)


# ---------------------------------------------------- review audits & letters
def reviews_fig():
    R = M["reviews"]
    cats = [("confirmed", "#00b894"), ("partly", "#257de0"), ("refuted", "#f47230"), ("unverified", "#bdbdbd")]
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.0), gridspec_kw={"width_ratios": [1.2, 1], "wspace": 0.35})
    ax = axs[0]
    for i, r in enumerate(R):
        left = 0
        for c, col in cats:
            n = r["postdoc_audit"].get(c, 0)
            if n:
                ax.barh(i, n, left=left, color=col, height=0.6, edgecolor="white", linewidth=1.5)
                if n >= 3:
                    ax.text(left + n / 2, i, str(n), ha="center", va="center", fontsize=8, color="white" if c != "unverified" else INK)
            left += n
    ax.set_yticks(range(len(R)), [r["label"] for r in R])
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("reviewer claims checked by the Postdoc")
    ax.set_title("a  Reviewers' facts almost always held", loc="left", fontsize=10)
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for _, c in cats], [c for c, _ in cats],
              ncol=4, fontsize=8, loc="lower center", bbox_to_anchor=(0.45, -0.45), handlelength=1)
    ax = axs[1]
    letters = M["responses"]
    order = [("done", "#00b894"), ("partly", "#257de0"), ("declined", "#6a4ce2"), ("not done", "#f47230")]
    labels = ["v2 <- v1 review", "it01 <- it00", "it02 <- it01", "it03 <- it02"]
    for i, (k, d) in enumerate(letters.items()):
        left = 0
        for c, col in order:
            n = d.get(c, 0)
            if n:
                ax.barh(i, n, left=left, color=col, height=0.6, edgecolor="white", linewidth=1.5)
                ax.text(left + n / 2, i, str(n), ha="center", va="center", fontsize=8, color="white")
            left += n
    ax.set_yticks(range(4), labels)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("items in the response letter")
    ax.set_title("b  What each response letter claimed", loc="left", fontsize=10)
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for _, c in order], [c for c, _ in order],
              ncol=4, fontsize=8, loc="lower center", bbox_to_anchor=(0.45, -0.45), handlelength=1)
    fig.savefig(FIG / "fig_reviews.png")
    plt.close(fig)


# ------------------------------------------------------------ the grades
def grades_fig():
    crit = list(G["criteria"].keys())
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    off = {"v1": -0.22, "v2": 0, "v3": 0.22}
    for v in V:
        ys = [G["grades"][v][c][0] for c in crit]
        ax.scatter([i + off[v] for i in range(len(crit))], ys, s=46, color=VER[v], edgecolor="white", linewidth=1.5, zorder=3, label=v)
    ax.set_xticks(range(len(crit)), [c.replace("_", " ") for c in crit])
    ax.set_ylim(0, 10)
    ax.set_ylabel("grade (0-10)")
    ax.axhspan(7, 10, color="#f4f9f4", zorder=0)
    ax.text(len(crit) - 0.5, 9.4, "minor-revision band", ha="right", fontsize=7.5, color=MUTED)
    ax.legend(ncol=3, loc="lower left", fontsize=8.5)
    ax.set_title("One grader's scores of each released version", loc="left", fontsize=10)
    fig.savefig(FIG / "fig_grades.png")
    plt.close(fig)


# ---------------------------------------------------------- page UX strips
def ux_fig():
    fig, axs = plt.subplots(1, 3, figsize=(8.4, 6.2))
    for ax, v in zip(axs, V):
        ax.imshow(imread(ROOT / f"results/ux/{v}-phone-top.png"))
        ax.axis("off")
        p = UX[v]["phone"]
        ax.set_title(f"{v}: {p['header_buttons']} buttons, {p['screens']:.0f} screens,\nfirst sim link at screen {p['first_sim_link_screens']:.1f}",
                     fontsize=8.5, color=INK)
    fig.savefig(FIG / "fig_ux.png")
    plt.close(fig)


# --------------------------------------------------------------- numbers.tex
def numbers():
    P, R = M["paper"], M["repo"]
    fc = fate_counts()
    its = M["scores"]["iterations"]
    audit = Counter()
    for r in M["reviews"]:
        audit.update(r["postdoc_audit"])
    checked = audit["confirmed"] + audit["partly"] + audit["refuted"]
    roman = {"v1": "One", "v2": "Two", "v3": "Three"}
    lines = []
    def put(name, val):
        lines.append(f"\\newcommand{{\\{name}}}{{{val}}}")
    put("cutoff", "2026-12-03 12:25 UTC")
    for v in V:
        r = roman[v]
        put(f"pages{r}", P[v]["pages"])
        put(f"words{r}", f"{P[v]['body_words']:,}".replace(",", "{,}"))
        put(f"tables{r}", P[v]["tables"])
        put(f"refs{r}", P[v]["bib_entries"])
        put(f"macros{r}", P[v]["generated_macros_used"])
        put(f"absWords{r}", P[v]["lexical_abstract"]["words"])
        put(f"anchored{r}", round(100 * P[v]["lexical_body"]["anchored_sentence_share"]))
        put(f"hedges{r}", P[v]["lexical_body"]["hedges_per_1k"])
        put(f"boosters{r}", P[v]["lexical_body"]["boosters_per_1k"])
        put(f"tells{r}", P[v]["lexical_body"]["ai_tells_per_1k"])
        put(f"commits{r}", R[v]["commits"])
        put(f"span{r}", R[v]["span_hours"])
        put(f"resultsKB{r}", f"{R[v]['results_json_kb']:,}".replace(",", "{,}"))
        put(f"survived{r}", fc[v]["survived"])
        put(f"narrowed{r}", fc[v]["narrowed"])
        put(f"retracted{r}", fc[v]["retracted"])
        put(f"claims{r}", sum(fc[v].values()))
        for k in ("phone",):
            put(f"screens{r}", round(UX[v][k]["screens"]))
            put(f"buttons{r}", UX[v][k]["header_buttons"])
            put(f"simAt{r}", UX[v][k]["first_sim_link_screens"])
        put(f"gradeMean{r}", round(sum(x[0] for x in G["grades"][v].values()) / len(G["grades"][v]), 2))
    for it in its:
        put("rollup" + ["Zero", "One", "Two", "Three"][it["iter"]], f"{it['rollup']:.2f}")
    put("reviewWords", f"{M['totals']['review_words_all_rounds']:,}".replace(",", "{,}"))
    put("reviewRatio", M["totals"]["review_to_paper_word_ratio"])
    put("auditConfirmed", audit["confirmed"])
    put("auditPartly", audit["partly"])
    put("auditRefuted", audit["refuted"])
    put("auditUnverified", audit["unverified"])
    put("auditChecked", checked)
    put("auditHeldPct", round(100 * (audit["confirmed"] + audit["partly"]) / checked))
    put("rounds", len(M["reviews"]))
    l3 = M["responses"]["iter 03 answers iter 02"]
    put("lastDone", l3.get("done", 0))
    put("lastItems", sum(l3.values()))
    pc = M["promise_check_v3"]
    put("staleInPaper", sum(1 for d in pc.values() if d["paper_hits"]))
    put("staleOnSite", sum(1 for d in pc.values() if d["site_hits"]))
    (GEN / "numbers.tex").write_text("% Generated by analysis/plot.py. Do not edit.\n" + "\n".join(lines) + "\n")


def tex_escape(t):
    for a, b in [("\\", "/"), ("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("~", "--"), ("+/-", "$\\pm$")]:
        t = t.replace(a, b)
    return t


def tables():
    P, R = M["paper"], M["repo"]
    fc = fate_counts()
    rows = [
        ("Question asked", "Can we write it this way?", "Can a review make it better?", "Can a loop reach a venue bar?"),
        ("Revision rounds", "0 (built, then reviewed once)", "1", "3 scored rounds after a baseline"),
        ("PDF pages", *[str(P[v]["pages"]) for v in V]),
        ("Main-text words", *[f"{P[v]['body_words']:,}" for v in V]),
        ("Tables / figures", *[f"{P[v]['tables']} / {P[v]['figures']}" for v in V]),
        ("References", *[str(P[v]["bib_entries"]) for v in V]),
        ("Generated numbers used", *[str(P[v]["generated_macros_used"]) for v in V]),
        ("Simulation results (JSON)", *[f"{R[v]['results_json_kb']:,} kB" for v in V]),
        ("Tests in the repo", *[str(R[v]["tests"]) for v in V]),
        ("Commits / span (h)", *[f"{R[v]['commits']} / {R[v]['span_hours']:.0f}" for v in V]),
        ("Headline claims: survived / narrowed / retracted", *[f"{fc[v]['survived']} / {fc[v]['narrowed']} / {fc[v]['retracted']}" for v in V]),
        ("Phone screens on the project page", *[f"{UX[v]['phone']['screens']:.0f}" for v in V]),
    ]
    out = ["\\begin{tabularx}{\\linewidth}{@{}>{\\raggedright\\arraybackslash}p{1.55in} X X X@{}}", "\\toprule",
           " & v1 \\texttt{slugbot} & v2 \\texttt{slugbot\\_redux} & v3 \\texttt{slugbot\\_recursive} \\\\", "\\midrule"]
    out += [" & ".join(tex_escape(c) for c in r) + " \\\\" for r in rows]
    out += ["\\bottomrule", "\\end{tabularx}"]
    (GEN / "tab_versions.tex").write_text("\n".join(out) + "\n")

    out = ["\\begin{tabularx}{\\linewidth}{@{}l X l@{}}", "\\toprule", "ID & Claim, and what the review found & Fate \\\\", "\\midrule"]
    for c in C["claims"]:
        out.append(f"\\texttt{{{tex_escape(c['id'])}}} & \\emph{{{tex_escape(c['claim'])}}} {tex_escape(c['what_happened'])} & {c['fate']} \\\\")
    out += ["\\bottomrule", "\\end{tabularx}"]
    (GEN / "tab_claims.tex").write_text("\n".join(out) + "\n")

    crit = list(G["criteria"].keys())
    out = ["\\begin{tabular}{@{}l" + "c" * len(crit) + "c@{}}", "\\toprule",
           " & " + " & ".join(c.replace("_", " ").capitalize() for c in crit) + " & Mean \\\\", "\\midrule"]
    for v in V:
        g = [G["grades"][v][c][0] for c in crit]
        out.append(f"{v} & " + " & ".join(map(str, g)) + f" & {sum(g)/len(g):.2f} \\\\")
    out += ["\\bottomrule", "\\end{tabular}"]
    (GEN / "tab_grades.tex").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    tables()
    hero()
    scores_heat()
    reviews_fig()
    grades_fig()
    ux_fig()
    numbers()
    print("figures:", sorted(p.name for p in FIG.glob("*.png")))
    print((GEN / "numbers.tex").read_text())
