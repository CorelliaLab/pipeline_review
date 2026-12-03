#!/usr/bin/env python3
"""Build the project site from the same sources as the paper.

- site/index.html    project page; title, abstract and headline numbers come from
                     paper/pipeline_review.tex and paper/generated/numbers.tex
- site/explorer.html claim ledger and score explorer (data from analysis/ and results/)
- site/guides.html   the four companion guides, the checklist and the tweet thread
- site/review.html   the single self-review (reviews/SELF_REVIEW.md)

Usage: python3 tools/build_site.py   (needs the `markdown` package)
"""
import html
import json
import pathlib
import re
import shutil

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
TEX = (ROOT / "paper/pipeline_review.tex").read_text()
NUM = {k: v.replace("{,}", ",") for k, v in re.findall(r"^\\newcommand\{\\(\w+)\}\{(.*)\}$", (ROOT / "paper/generated/numbers.tex").read_text(), re.M)}
M = json.loads((ROOT / "results/metrics.json").read_text())
CLAIMS = json.loads((ROOT / "analysis/claims.json").read_text())
GRADES = json.loads((ROOT / "analysis/grades.json").read_text())
SRC = json.loads((ROOT / "analysis/sources.json").read_text())
REPO = "https://github.com/CorelliaLab/pipeline_review"


def tex_to_html(t):
    """Enough LaTeX -> HTML for the title and abstract."""
    t = re.sub(r"\\(\w+)\{\}", lambda m: NUM.get(m.group(1), m.group(0)), t)
    t = re.sub(r"\\(\w+)(?![\w{])", lambda m: NUM.get(m.group(1), m.group(0)), t)
    t = t.replace("{,}", ",").replace("\\%", "%").replace("~", " ").replace("\\noindent", "")
    t = re.sub(r"``(.*?)''", r"“\1”", t)
    t = re.sub(r"\\emph\{([^}]*)\}|\\textit\{([^}]*)\}", lambda m: f"<i>{m.group(1) or m.group(2)}</i>", t)
    t = re.sub(r"\\cite\{[^}]*\}", "", t)
    t = t.replace("\\\\", " ").replace("--", "–")
    return re.sub(r"\s+", " ", t).strip()


TITLE = tex_to_html(re.search(r"\\textbf\{(.*?)\}\}\n\\author", TEX, re.S).group(1))
ABSTRACT = tex_to_html(re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", TEX, re.S).group(1))
CHECKLIST = re.findall(r"\\item (.*)", re.search(r"\\section\{A checklist for the next pair\}(.*?)\\end\{enumerate\}", TEX, re.S).group(1))
CHECKLIST = [tex_to_html(c.replace("\\texttt{", "<code>").replace(".md}", ".md</code>")) for c in CHECKLIST]
CAPTION = {k: tex_to_html(v) for k, v in re.findall(r"\\includegraphics\[[^\]]*\]\{figures/(fig_\w+)\.png\}\s*\\caption\{(.*?)\}\s*\\label", TEX, re.S)}

CSS = """
:root{color-scheme:light;--bg:#f7f4ee;--card:#fffdf9;--ink:#2b2d35;--muted:#62656f;--line:#e4ded2;
 --teal:#2f8f88;--teal-soft:#e3f1ef;--gold:#c99a1e;--gold-soft:#f6edd2;--rust:#b4442f;
 --s1:#00b894;--s2:#257de0;--s3:#f47230;--s4:#6a4ce2}
*{box-sizing:border-box} html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif}
.sans,.btn,.kicker,nav,table,.tabs,button,select,label{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,Arial,sans-serif}
main{max-width:900px;margin:0 auto;padding:48px 16px 40px}
header{text-align:center}
.kicker{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--teal);font-weight:600}
h1{font-size:clamp(27px,5vw,42px);line-height:1.15;margin:.35em 0 .3em;font-weight:600}
.tagline{color:var(--muted);font-size:clamp(16px,2.4vw,19px);margin:0 auto 1.2em;max-width:650px;font-style:italic}
.authors{font-size:16px;line-height:1.8}.authors .ai{color:var(--muted);font-size:14.5px}
.buttons{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:22px 0 6px}
.btn{display:inline-flex;align-items:center;padding:9px 16px;border-radius:999px;background:var(--ink);color:var(--bg);text-decoration:none;font-size:15px;font-weight:500}
.btn.alt{background:var(--card);color:var(--ink);border:1px solid var(--line)}
figure{margin:32px 0} figure img{width:100%;display:block;border-radius:12px;border:1px solid var(--line);background:#fff}
figcaption{color:var(--muted);font-size:14.5px;margin-top:10px;line-height:1.5}
h2{font-size:25px;font-weight:600;margin:52px 0 12px}
h2::before{content:"";display:block;width:36px;height:3px;background:var(--gold);border-radius:2px;margin-bottom:12px}
h3{font-size:19px;margin:28px 0 8px}
.abstract{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 24px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;text-decoration:none;color:inherit;display:flex;flex-direction:column}
a.card:hover{border-color:var(--teal)}
.card .tag{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--teal);font-weight:600}
.card h3{margin:.3em 0 .3em;font-size:18px}.card p{margin:0;color:var(--muted);font-size:15px;line-height:1.5}
.card .go{margin-top:auto;padding-top:10px;font-size:14px;font-weight:600;color:var(--teal)}
.card.featured{border:1.5px solid var(--teal);background:linear-gradient(180deg,var(--teal-soft),var(--card) 70%)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.stat b{display:block;font-size:26px;font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif}
.stat span{color:var(--muted);font-size:13.5px;font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;line-height:1.35;display:block}
blockquote{margin:14px 0;padding:10px 18px;border-left:3px solid var(--gold);background:var(--card);border-radius:0 10px 10px 0}
blockquote p{margin:.3em 0}
.note{background:var(--teal-soft);border-radius:14px;padding:16px 20px}
pre{background:#25272e;color:#e9e6de;border-radius:12px;padding:16px 18px;overflow-x:auto;font:13px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.86em;background:var(--gold-soft);padding:1px 5px;border-radius:4px}
pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0;display:block;overflow-x:auto}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600}
ol li,ul li{margin:.35em 0}
footer{border-top:1px solid var(--line);margin-top:60px;padding-top:20px;color:var(--muted);font-size:14px;text-align:center}
a{color:var(--teal)} .card{color:inherit} a.btn{color:var(--bg)} a.btn.alt{color:var(--ink)}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin:18px 0;position:sticky;top:0;background:var(--bg);padding:8px 0;z-index:2}
.tabs button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:7px 14px;font-size:14px;cursor:pointer}
.tabs button[aria-selected=true]{background:var(--ink);color:var(--bg)}
.panel{display:none}.panel.on{display:block}
@media (max-width:640px){main{padding-top:30px}.abstract{padding:16px}}
"""


def page(title, body, desc=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:image" content="figures/fig_hero.png">
<style>{CSS}</style>
</head>
<body>
<main>
{body}
<footer>Code: MIT · Paper, guides, figures and text: CC BY 4.0 · Built by <code>tools/build_site.py</code> from the same sources as the paper.
Page style after the <a href="https://corellialab.github.io/slugbot/">slugbot</a> project pages.</footer>
</main>
</body>
</html>
"""


AUTHORS = """<div class="authors sans">Von Simmons<sup>*</sup> &nbsp;·&nbsp; Claude Opus 5.5<sup>†</sup><br>
<span class="ai"><sup>*</sup>Independent researcher · Contact: <a href="https://github.com/CorelliaLab/pipeline_review/issues">open an issue</a><br>
<sup>†</sup>Anthropic, AI collaborator (analysis, figures, drafting, guides, site; medium reasoning effort)</span></div>"""


def fig(name, alt, narrow=False):
    style = ' style="max-width:620px;margin-left:auto;margin-right:auto"' if narrow else ""
    return f'<figure{style}><img src="figures/{name}.png" alt="{html.escape(alt)}" loading="lazy"><figcaption>{CAPTION.get(name, "")}</figcaption></figure>'


def index():
    n = NUM
    commit = {s["key"]: s["commit"][:7] for s in SRC["sources"]}
    stats = [
        (f"{n['survivedOne']} → {n['survivedTwo']} → {n['survivedThree']}", f"main claims that still held after reviewers checked them, in versions 1, 2 and 3 (out of {n['claimsOne']}, {n['claimsTwo']} and {n['claimsThree']})"),
        ("6 out of 10", "how important reviewers rated the idea, in every round of the automatic loop"),
        (f"{n['auditHeldPct']}%", f"of the AI reviewers’ factual statements were correct when re-checked ({n['auditChecked']} checked)"),
        (f"{n['pagesOne']} → {n['pagesThree']}", "pages: how long the paper grew, against a 10-page limit for this format"),
    ]
    stat_html = "".join(f'<div class="stat"><b>{a}</b><span>{b}</span></div>' for a, b in stats)
    checklist = "".join(f"<li>{c}</li>" for c in CHECKLIST)
    body = f"""
<header>
  <div class="kicker">Perspective · December 3, 2026 · evidence frozen {n['cutoff']}</div>
  <h1>{TITLE}</h1>
  <p class="tagline">One idea, written up three times by a human and an AI, each version trying to beat the last. What got better, and what didn’t?</p>
  {AUTHORS}
  <div class="buttons">
    <a class="btn" href="pipeline_review.pdf">Paper (PDF)</a>
    <a class="btn alt" href="explorer.html">Explorer</a>
    <a class="btn alt" href="guides.html">Companion guides</a>
    <a class="btn alt" href="#checklist">Checklist</a>
    <a class="btn alt" href="review.html">Self-review</a>
    <a class="btn alt" href="{REPO}">Code &amp; data</a>
  </div>
</header>

<h2>What happened</h2>
<p>In late November 2026, Von Simmons and an AI collaborator (Claude) wrote up an old robot-swarm idea, <b>Slugbot</b>, as a short open paper with simulations you can run in a browser. Then they had fresh copies of the same AI act as six peer reviewers, and rewrote the paper to answer them: first once (version 2, <i>slugbot_redux</i>), then in an automatic loop that rewrote and re-reviewed itself until the review scores stopped improving (version 3, <i>slugbot_recursive</i>). Each version was trying to beat the last. This page looks back at all three to ask what that AI review-and-rewrite process actually improved. The short answer: the papers became much more honest about what their numbers show, but the core idea did not become more important, and the paper more than doubled in length.</p>

<figure><a href="figures/fig_hero.png"><img src="figures/fig_hero.png" alt="Three panels: what happened to each version’s main claims; scores in the automatic loop; page count per version"></a><figcaption><b>Left:</b> what happened to each version’s main claims once reviewers checked them against the code and data. <b>Middle:</b> in the automatic loop, scores for the quality of the evidence went up; scores for the idea itself barely moved. <b>Right:</b> every rewrite made the paper longer. Tap the figure to enlarge it.</figcaption></figure>

<h2>Three takeaways</h2>
<div class="grid sans">
  <div class="card"><div class="tag">1</div><h3>The claims got more honest</h3><p>In version 1, none of the five main claims held up as written when reviewers checked the code. By version 3, five of seven did. The fixes came from more careful experiments, not nicer wording.</p></div>
  <div class="card"><div class="tag">2</div><h3>The core idea didn’t get bigger</h3><p>Reviewers rated the idea’s importance 6 out of 10 in every round. What would make it matter (a task the swarm does better than a single robot) needs new research, which a rewrite loop can’t do. So far, one robot alone does better.</p></div>
  <div class="card"><div class="tag">3</div><h3>The slop was in the claims, not the wording</h3><p>The papers had almost none of the usual tells of AI writing. They still overclaimed, in plain, confident sentences. Re-checking the numbers caught it; a style check would not have.</p></div>
</div>

<div class="stats">{stat_html}</div>

<h2>Abstract</h2>
<div class="abstract">{ABSTRACT}</div>

<h2 id="explore">Explore it in your browser</h2>
<div class="grid sans">
  <a class="card featured" href="explorer.html"><div class="tag">Interactive</div><h3>Claim and score explorer</h3><p>Follow every headline claim through its review, with links to the line that decided it, and plot any of the twelve scored criteria across the loop.</p><span class="go">Open the explorer →</span></a>
  <a class="card" href="guides.html"><div class="tag">Companion kit</div><h3>Four guides</h3><p>Self-review template v2, meta-skills for the AI agent, guidance for human authors, and the final review the humans run before posting.</p><span class="go">Read the guides →</span></a>
</div>

<h2>The details</h2>
<h3>Claims got truer, not bigger</h3>
<p>Every review round, in all three versions, said some version of the same thing: <i>the words around the numbers say more than the numbers do.</i> The numbers were almost never wrong. Across versions the words came down to meet them: the share of sentences anchored to a number or citation went from {n['anchoredOne']}% to {n['anchoredThree']}%, and generated numbers in the text from {n['macrosOne']} to {n['macrosThree']}.</p>
<h3>The loop moved evidence, not the idea</h3>
<p>The scored loop added pre-registration, held-out seeds, paired tests and an honest negative (a lone robot beats the swarm on both benchmarks). Significance sat at 6 in every round and Reviewer 2 said Reject every time. The question that decides significance, a task the collective must win, was named in the first review and is new research, not revision.</p>
{fig("fig_scores", "Heatmap of twelve criteria across four iterations", narrow=True)}
<h3>Reviewers were right about facts, wrong about premises</h3>
<p>The meta-reviewer re-checked {n['auditChecked']} factual claims by other reviewers; {n['auditHeldPct']}% held. The mistakes were premises (bodies shading a lamp that is actually overhead) and scope (bench data for a project with no hardware), which only the human could settle.</p>
{fig("fig_reviews", "Reviewer audit verdicts per round, and response-letter statuses")}
<h3>The slop was in the claims, not the words</h3>
<p>Hedges, boosters, “AI words” and stock phrases were near zero in all three papers. They still overclaimed in every version, in plain, confident sentences. A style checker would have passed them all. What caught the problems was someone re-running the numbers.</p>
<h3>The format strained under defense</h3>
<p>The Open Perspective was built to inspire and hand off. Under a review loop it grew from {n['pagesOne']} to {n['pagesThree']} pages and {n['tablesOne']} to {n['tablesThree']} tables; on a phone the page grew from {n['screensOne']} to {n['screensThree']} screens, and the first runnable simulation moved from screen {n['simAtOne']} to {n['simAtThree']}. The v3 page also kept a title and tagline the paper had retracted.</p>
{fig("fig_ux", "First phone screen of each project page", narrow=True)}
{fig("fig_grades", "One grader's scores of each version on six criteria", narrow=True)}

<h2>Human learning or a better pipeline?</h2>
<p>The three versions confound two things: the pipeline improved, and the human running it learned. The data cannot separate them. Here is the human author's view, from notes recorded over lunch. It is a perspective, not a finding.</p>
<blockquote><p>“Working with agents feels like being an equestrian. It's apt that the thing is called a harness: you put a harness on the horse and then you can ride it. It takes you further, but it comes with its own challenges and tricks.”</p></blockquote>
<blockquote><p>“Getting research out into the unknown is like throwing objects into a viscous fluid. A rock won't hit the bottom of a lake. A javelin might go all the way through and stick in the ground. So I'm trying to build a javelin, or a railgun, for research.”</p></blockquote>
<blockquote><p>“If you project a trajectory far enough from where you stand, it doesn't matter how smart you are. You can't map all of that space. So I think people still have a role in charting courses.”</p></blockquote>
<p>The paper's Section 6 has the rest: what counts as a paper now (completing technology readiness level 6, or an autonomous review loop), why expertise shows up in the prompt, and whether a master's or a PhD still matters.</p>

<h2>Honest feedback for a junior researcher</h2>
<div class="two grid">
<div class="card"><div class="tag">Keep doing</div><ul>
<li>Shipping: a shelved idea became three public, runnable versions in a week.</li>
<li>Publishing critics unedited, including a Reject every round.</li>
<li>Setting stop rules first, and obeying them.</li>
<li>Letting data retract claims, and putting the negative in the abstract.</li>
<li>Pushing back on reviewers with reasons.</li></ul></div>
<div class="card"><div class="tag">Grow here</div><ul>
<li>Choose the problem first: the task the collective must win.</li>
<li>Read for a day before building; run the dumbest baseline in week one.</li>
<li>Write the claims yourself, before the prose.</li>
<li>One venue per paper.</li>
<li>One reader from outside the loop before posting.</li>
<li>Keep your decisions in the record.</li></ul></div>
</div>

<h2 id="checklist">A checklist for the next pair</h2>
<ol>{checklist}</ol>

<h2>Use it with your AI agent</h2>
<pre><code>git clone {REPO}
cd pipeline_review &amp;&amp; bash analysis/fetch_sources.sh
# then tell your agent:
"Read AGENTS.md. Pick an open question from the paper and propose how to answer it with analysis/."</code></pre>

<h2>The three projects under review</h2>
<div class="grid sans">
  <a class="card" href="https://corellialab.github.io/slugbot/"><div class="tag">v1 · {commit['v1']}</div><h3>slugbot</h3><p>Can one person and an AI write an idea up as an Open Perspective? Built, then reviewed once.</p><span class="go">Project page →</span></a>
  <a class="card" href="https://corellialab.github.io/slugbot_redux/"><div class="tag">v2 · {commit['v2']}</div><h3>slugbot_redux</h3><p>Can a version built from that review be better? One revision, one fresh review.</p><span class="go">Project page →</span></a>
  <a class="card" href="https://corellialab.github.io/slugbot_recursive/"><div class="tag">v3 · {commit['v3']}</div><h3>slugbot_recursive</h3><p>Can a scored revise-review loop reach a venue's bar? Four rounds, a stop rule, a meta-review.</p><span class="go">Project page →</span></a>
</div>

<h2>How this was made</h2>
<div class="note">The project and its questions, and the views on the human-learning question, are Von Simmons's. Claude Opus 5.5 wrote the analysis scripts, coded the claim ledger, graded the versions, made the figures and this site, and drafted the paper and guides. It is analyzing its own work, so its grades are not independent; outside calibration is open question 1. Per the author's choice there was no review loop, only a single self-review at the end.</div>

<h2>Citation</h2>
<pre><code>@misc{{simmons2026pipelinereview,
  author = {{Simmons, Von and {{Claude Opus 5.5}}}},
  title  = {{Pipeline Review: One Idea, Three AI-Built Perspectives, and What a Review Loop Did and Did Not Improve}},
  year   = {{2026}},
  month  = {{dec}},
  note   = {{Perspective, December 3, 2026}},
  url    = {{{REPO}}}
}}</code></pre>
"""
    (SITE / "index.html").write_text(page("Pipeline Review", body, "A meta-analysis of three AI-built versions of one research perspective."))


def explorer():
    its = M["scores"]["iterations"]
    rubric_names = {"A1": "Claims match evidence", "A2": "Statistical and experimental rigor", "R1": "Robustness to hostile probing",
                    "R2": "Novelty and positioning", "C1": "Significance", "C2": "Clarity and narrative", "B1": "Hardware realism",
                    "B2": "Path to a physical build", "N1": "Mechanistic fidelity", "N2": "Biology used for function",
                    "P1": "Verified soundness", "P2": "Reproducibility and hand-off"}
    data = {
        "claims": CLAIMS["claims"],
        "commits": {s["name"]: s["commit"] for s in SRC["sources"]},
        "iters": [{"iter": it["iter"], "final": it["final"], "raw": it["raw"], "rollup": it["rollup"], "cost": it["cost"]} for it in its],
        "names": rubric_names,
        "grades": GRADES["grades"],
    }
    body = """
<header>
  <div class="kicker">Pipeline Review · Explorer</div>
  <h1>Claims and scores, round by round</h1>
  <div class="buttons"><a class="btn alt" href="index.html">← Project page</a><a class="btn alt" href="pipeline_review.pdf">Paper</a><a class="btn alt" href="guides.html">Guides</a></div>
</header>

<h2>The claim ledger</h2>
<p>Each card is a headline claim from one version's abstract, and what the review of that version did to it. Links open the frozen files on GitHub. Coded by one coder; borderline cases could move.</p>
<div class="tabs" id="cf" role="tablist"></div>
<div id="claims" class="grid sans"></div>

<h2>The score vector</h2>
<p>slugbot_recursive scored twelve criteria (0–10) in each of four rounds. Pick criteria to compare. The grey band is the ±0.3 reviewer noise around the baseline roll-up; the dashed line is the 6.5 bar the loop aimed for.</p>
<div class="tabs" id="sf"></div>
<div style="position:relative"><svg id="chart" viewBox="0 0 640 320" style="width:100%;height:auto;display:block" role="img" aria-label="Score per iteration"></svg>
<div id="tip" class="sans" style="position:absolute;pointer-events:none;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 9px;font-size:13px;display:none"></div></div>
<details class="sans" style="margin-top:10px"><summary>Table view</summary><div id="stable"></div></details>
<p class="sans" id="costs" style="color:var(--muted);font-size:14px"></p>

<script>
const D = __DATA__;
const FATE = {survived:"var(--s1)", narrowed:"var(--s2)", retracted:"var(--s3)"};
const GH = (path) => {
  const m = path.match(/^(slugbot_recursive|slugbot_redux|slugbot)\\/([^ ,;]+)/);
  if (!m) return null;
  return `https://github.com/CorelliaLab/${m[1]}/blob/${D.commits[m[1]]}/${m[2]}`;
};
const linkify = (s) => s.split(/;\\s*/).map(p => { const u = GH(p.trim()); return u ? `<a href="${u}">${p.trim()}</a>` : p.trim(); }).join("; ");
let cv = "all";
function drawClaims(){
  const el = document.getElementById("claims");
  el.innerHTML = D.claims.filter(c => cv==="all" || c.version===cv || c.fate===cv).map(c => `
    <div class="card"><div class="tag">${c.version} · <span style="color:${FATE[c.fate]}">●</span> ${c.fate}</div>
    <h3 style="font-size:16.5px">${c.claim}</h3><p>${c.what_happened}</p>
    <p style="margin-top:8px;font-size:13px">Stated in: ${linkify(c.source)}<br>Decided by: ${linkify(c.evidence)}</p></div>`).join("");
}
const cf = document.getElementById("cf");
["all","v1","v2","v3","survived","narrowed","retracted"].forEach(k => {
  const b = document.createElement("button"); b.textContent = k; b.setAttribute("aria-selected", k===cv);
  b.onclick = () => { cv = k; [...cf.children].forEach(x => x.setAttribute("aria-selected", x===b)); drawClaims(); };
  cf.appendChild(b);
});
drawClaims();

const COLORS = ["#257de0","#f47230","#00b894","#6a4ce2","#c99a1e","#b4442f"];
const keys = Object.keys(D.names);
let sel = ["A1","P1","C1","R2"];
const sf = document.getElementById("sf");
function buttons(){
  sf.innerHTML = "";
  ["roll-up", ...keys].forEach(k => {
    const b = document.createElement("button"); b.textContent = k; b.title = D.names[k] || "mean of all 12";
    b.setAttribute("aria-selected", sel.includes(k));
    b.onclick = () => { sel = sel.includes(k) ? sel.filter(x => x!==k) : (sel.length < 6 ? [...sel, k] : sel); buttons(); chart(); };
    sf.appendChild(b);
  });
}
function val(it, k){ return k==="roll-up" ? it.rollup : it.final[k]; }
const s0 = document.getElementById("chart").parentElement;
function chart(){
  const s = document.getElementById("chart"), W=Math.max(340, Math.min(860, s0.clientWidth||640)), H=W<500?300:340, L=30, R=W<500?120:170, T=16, B=34;
  s.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const x = i => L + i*(W-L-R)/(D.iters.length-1), y = v => T + (10-v)*(H-T-B)/7;  // 3..10
  let g = "";
  for (let v=3; v<=10; v++) g += `<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${L-8}" y="${y(v)+4}" font-size="11" text-anchor="end" fill="var(--muted)">${v}</text>`;
  const r0 = D.iters[0].rollup;
  g += `<rect x="${L}" width="${W-L-R}" y="${y(r0+0.3)}" height="${y(r0-0.3)-y(r0+0.3)}" fill="var(--muted)" opacity=".12"/>`;
  g += `<line x1="${L}" x2="${W-R}" y1="${y(6.5)}" y2="${y(6.5)}" stroke="var(--muted)" stroke-dasharray="4 3"/>`;
  D.iters.forEach((it,i) => g += `<text x="${x(i)}" y="${H-12}" font-size="12" text-anchor="middle" fill="var(--muted)">it ${String(it.iter).padStart(2,"0")}</text>`);
  const ends = [];
  sel.forEach((k,j) => {
    const c = COLORS[j % COLORS.length];
    const pts = D.iters.map((it,i) => [x(i), y(val(it,k))]);
    g += `<polyline fill="none" stroke="${c}" stroke-width="2" points="${pts.map(p=>p.join(",")).join(" ")}"/>`;
    pts.forEach((p,i) => g += `<circle cx="${p[0]}" cy="${p[1]}" r="5" fill="${c}" stroke="var(--bg)" stroke-width="2" data-k="${k}" data-i="${i}"/>`);
    ends.push({k, c, y: pts[pts.length-1][1]});
  });
  ends.sort((a,b)=>a.y-b.y); let last=-99;
  ends.forEach(e => { const yy = Math.max(e.y, last+14); last = yy;
    g += `<text x="${W-R+10}" y="${yy+4}" font-size="12" fill="var(--ink)">${e.k}${D.names[e.k] ? " " + (W<500 ? "" : D.names[e.k].split(" ").slice(0,2).join(" ")) : ""}</text>`; });
  s.innerHTML = g;
  const tip = document.getElementById("tip");
  s.querySelectorAll("circle").forEach(c => {
    c.addEventListener("mouseenter", ev => { const it = D.iters[+c.dataset.i], k = c.dataset.k;
      tip.innerHTML = `<b>${k}</b> ${D.names[k]||"roll-up"}<br>iteration ${it.iter}: <b>${val(it,k)}</b>${k!=="roll-up" && it.raw[k]!==it.final[k] ? ` (reviewer ${it.raw[k]}, moved by the Postdoc)` : ""}`;
      tip.style.display="block"; const r = s.getBoundingClientRect(), cr = c.getBoundingClientRect();
      tip.style.left = Math.min(cr.left - r.left + 10, r.width - 180) + "px"; tip.style.top = (cr.top - r.top - 50) + "px"; });
    c.addEventListener("mouseleave", () => tip.style.display="none");
  });
  document.getElementById("stable").innerHTML = "<table><tr><th>ID</th><th>Criterion</th>" + D.iters.map(it=>`<th>it ${it.iter}</th>`).join("") + "</tr>" +
    keys.map(k => `<tr><td>${k}</td><td>${D.names[k]}</td>` + D.iters.map(it=>`<td>${it.final[k]}</td>`).join("") + "</tr>").join("") +
    "<tr><td></td><td><b>Roll-up</b></td>" + D.iters.map(it=>`<td><b>${it.rollup.toFixed(2)}</b></td>`).join("") + "</tr></table>";
}
document.getElementById("costs").textContent = "Cost lines as logged: " + D.iters.map(it => `it ${it.iter}: ${it.cost || "not recorded"}`).join(" · ");
buttons(); chart();
addEventListener("resize", chart);
</script>
""".replace("__DATA__", json.dumps(data, ensure_ascii=False))
    (SITE / "explorer.html").write_text(page("Pipeline Review: explorer", body, "Claim ledger and score explorer for the slugbot perspectives."))


def md(path):
    text = (ROOT / path).read_text()
    text = text.replace("](../paper/pipeline_review.pdf)", "](pipeline_review.pdf)")
    for g in ("SELF_REVIEW_TEMPLATE_v2", "AGENT_META_SKILLS", "HUMAN_AUTHOR_GUIDE", "FINAL_REVIEW_GUIDE"):
        text = text.replace(f"]({g}.md)", f"](guides.html#{g.lower()})")
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def guides():
    tabs = [
        ("self_review_template_v2", "Self-review template v2", "guides/SELF_REVIEW_TEMPLATE_v2.md"),
        ("agent_meta_skills", "Meta-skills for the AI agent", "guides/AGENT_META_SKILLS.md"),
        ("human_author_guide", "Guidance for human authors", "guides/HUMAN_AUTHOR_GUIDE.md"),
        ("final_review_guide", "Final review (humans)", "guides/FINAL_REVIEW_GUIDE.md"),
        ("tweets", "Tweet thread draft", "TWEETS.md"),
    ]
    btns = "".join(f'<button data-t="{t}">{name}</button>' for t, name, _ in tabs)
    panels = "".join(f'<section class="panel" id="{t}"><p class="sans" style="font-size:14px"><a href="{REPO}/blob/main/{p}">Markdown source</a></p>{md(p)}</section>' for t, _, p in tabs)
    body = f"""
<header>
  <div class="kicker">Pipeline Review · Companion guides</div>
  <h1>A kit for researcher–AI pairs</h1>
  <p class="tagline">Four documents another pair can use tomorrow, drawn from three rounds of building, reviewing and revising one idea.</p>
  <div class="buttons"><a class="btn alt" href="index.html">← Project page</a><a class="btn alt" href="pipeline_review.pdf">Paper</a><a class="btn alt" href="explorer.html">Explorer</a></div>
</header>
<nav class="tabs" role="tablist">{btns}</nav>
{panels}
<script>
const show = (t) => {{ document.querySelectorAll(".panel").forEach(p => p.classList.toggle("on", p.id===t));
  document.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.t===t)); }};
document.querySelectorAll(".tabs button").forEach(b => b.onclick = () => {{ history.replaceState(null, "", "#"+b.dataset.t); show(b.dataset.t); }});
show((location.hash || "#{tabs[0][0]}").slice(1));
</script>
"""
    (SITE / "guides.html").write_text(page("Pipeline Review: guides", body, "Self-review template, agent meta-skills, human-author guidance and final review guide."))


def review():
    p = ROOT / "reviews/SELF_REVIEW.md"
    if not p.exists():
        return
    body = f"""
<header>
  <div class="kicker">Pipeline Review · Self-review</div>
  <h1>A single self-review</h1>
  <div class="buttons"><a class="btn alt" href="index.html">← Project page</a><a class="btn alt" href="pipeline_review.pdf">Paper</a><a class="btn alt" href="{REPO}/blob/main/reviews/SELF_REVIEW.md">Read as Markdown</a></div>
</header>
{md("reviews/SELF_REVIEW.md")}
"""
    (SITE / "review.html").write_text(page("Pipeline Review: self-review", body, "The perspective's own self-review."))


if __name__ == "__main__":
    SITE.mkdir(exist_ok=True)
    (SITE / "figures").mkdir(exist_ok=True)
    for f in (ROOT / "paper/figures").glob("*.png"):
        shutil.copy(f, SITE / "figures" / f.name)
    if (ROOT / "paper/pipeline_review.pdf").exists():
        shutil.copy(ROOT / "paper/pipeline_review.pdf", SITE / "pipeline_review.pdf")
    index()
    explorer()
    guides()
    review()
    print("built:", sorted(p.name for p in SITE.glob("*.html")))
