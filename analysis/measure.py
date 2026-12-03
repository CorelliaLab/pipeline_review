#!/usr/bin/env python3
"""Measure the three slugbot perspectives (v1, v2, v3) from their frozen repositories.

Reads sources/<repo> (see analysis/fetch_sources.sh and analysis/sources.json) and
writes results/metrics.json. Every number in the paper and on the site that is not
hand-coded in analysis/claims.json or analysis/grades.json comes from here.

Standard library only, plus `pdfinfo` (poppler) for page counts if available.
"""
import json
import pathlib
import re
import subprocess
from collections import Counter
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"
OUT = ROOT / "results"
CFG = json.loads((ROOT / "analysis/sources.json").read_text())
REPO = {s["key"]: SRC / s["name"] for s in CFG["sources"]}


def sh(args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True).stdout


def git(key, *args):
    return sh(["git", "-C", str(REPO[key]), *args])


def read(p):
    return pathlib.Path(p).read_text(encoding="utf-8", errors="replace")


# ---------------------------------------------------------------- LaTeX helpers
def tex_body(tex):
    """Main text: from \\begin{document} to the appendix or bibliography, comments removed."""
    tex = re.sub(r"(?<!\\)%.*", "", tex)
    start = tex.find("\\begin{document}")
    ends = [i for i in (tex.find("\\appendix"), tex.find("\\bibliography{")) if i > 0]
    return tex[start: min(ends) if ends else len(tex)]


def detex(tex, macros=None):
    """Rough LaTeX -> prose. Generated-number macros are replaced by a placeholder number."""
    t = tex.replace("\\$", " USD ").replace("\\%", " percent ")
    for env in ("table", "table*", "figure", "figure*", "tabular", "equation", "align", "align*"):
        t = re.sub(r"\\begin\{%s\}.*?\\end\{%s\}" % (re.escape(env), re.escape(env)), " ", t, flags=re.S)
    t = re.sub(r"\$\$.*?\$\$", " ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", " MATH ", t)
    t = re.sub(r"\\(cite[pt]?|citep|citet)\{[^}]*\}", " CITE ", t)
    t = re.sub(r"\\(label|ref|eqref|url|href|includegraphics|input|texttt)\{[^}]*\}", " ", t)
    if macros:
        t = re.sub(r"\\(%s)\b(\{\})?" % "|".join(map(re.escape, sorted(macros, key=len, reverse=True))), " 42 ", t)
    t = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}~\\]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def words(text):
    return re.findall(r"[A-Za-z][A-Za-z'\-]*", text)


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text) if len(words(s)) >= 4]


def abstract(tex):
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    return m.group(1) if m else ""


def title(tex):
    m = re.search(r"\\title\{(?:\\vspace\{[^}]*\})?\\textbf\{(.*?)\}\}", tex, re.S)
    return re.sub(r"\s+", " ", m.group(1).replace("\\\\", " ")).strip() if m else ""


def generated_macros(key):
    p = REPO[key] / "paper/generated/numbers.tex"
    if not p.exists():
        return {}
    return dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", read(p)))


# ------------------------------------------------------- lexical slop indicators
# Crude, dictionary-based indicators. They flag text for a human to read; they do
# not decide anything. Lists are fixed here so the counts are reproducible.
HEDGES = ["may", "might", "could", "possibly", "potentially", "perhaps", "likely", "suggests",
          "suggest", "appears", "seems", "arguably", "somewhat", "roughly"]
BOOSTERS = ["clearly", "novel", "remarkable", "remarkably", "crucial", "crucially", "powerful",
            "seamless", "seamlessly", "robust", "robustly", "notably", "importantly", "significantly",
            "dramatically", "fundamental", "fundamentally", "unprecedented", "groundbreaking", "key"]
AI_TELLS = ["delve", "leverage", "leverages", "leveraging", "tapestry", "testament", "realm",
            "underscore", "underscores", "pivotal", "intricate", "multifaceted", "showcase",
            "showcases", "holistic", "synergy", "paradigm", "landscape", "harness", "harnesses"]
GENERIC = [r"plays? an? (crucial|key|important|vital) role", r"paves? the way", r"in today'?s",
           r"it is (worth|important) (noting|to note)", r"a wide range of", r"opens? (up )?new avenues",
           r"in the (field|realm) of", r"has gained (significant|considerable) attention"]
OVERCLAIM_WORDS = ["only", "alone", "every", "all", "no", "never", "always", "entirely", "fully", "without"]


def lexical(prose):
    w = [x.lower() for x in words(prose)]
    n = max(len(w), 1)
    c = Counter(w)
    per_k = lambda lst: round(1000 * sum(c[x] for x in lst) / n, 2)
    sents = sentences(prose)
    anchored = sum(1 for s in sents if re.search(r"\d|CITE|MATH", s))
    return {
        "words": len(w),
        "sentences": len(sents),
        "mean_sentence_words": round(len(w) / max(len(sents), 1), 1),
        "hedges_per_1k": per_k(HEDGES),
        "boosters_per_1k": per_k(BOOSTERS),
        "ai_tells_per_1k": per_k(AI_TELLS),
        "generic_phrases": sum(len(re.findall(g, prose, re.I)) for g in GENERIC),
        "absolutes_per_1k": per_k(OVERCLAIM_WORDS),
        "anchored_sentence_share": round(anchored / max(len(sents), 1), 3),
        "top_boosters": [k for k, _ in Counter({x: c[x] for x in BOOSTERS if c[x]}).most_common(5)],
        "top_ai_tells": [k for k, _ in Counter({x: c[x] for x in AI_TELLS if c[x]}).most_common(5)],
    }


# ----------------------------------------------------------- per-version metrics
def paper_metrics(key):
    r = REPO[key]
    tex = read(r / "paper/slugbot.tex")
    macros = generated_macros(key)
    body = tex_body(tex)
    abs_tex = abstract(tex)
    used = sorted({m for m in re.findall(r"\\(\w+)", body) if m in macros})
    abs_macros = len(re.findall(r"\\(%s)\b" % "|".join(macros), abs_tex)) if macros else 0
    abs_prose = detex(abs_tex)
    abs_literals = len(re.findall(r"(?<![\w.])\d+(\.\d+)?", abs_prose))
    pages = None
    info = sh(["pdfinfo", str(r / "paper/slugbot-perspective.pdf")])
    m = re.search(r"Pages:\s+(\d+)", info)
    if m:
        pages = int(m.group(1))
    bib = read(r / "paper/refs.bib")
    cites = re.findall(r"\\cite[pt]?\{([^}]*)\}", body)
    keys = {k.strip() for c in cites for k in c.split(",")}
    sections = re.findall(r"\\section\{([^}]*)\}", body)
    prose = detex(body, macros)
    return {
        "title": title(tex),
        "pages": pages,
        "body_words": len(words(prose)),
        "sections": len(sections),
        "section_titles": sections,
        "bib_entries": len(re.findall(r"^@\w+\{", bib, re.M)),
        "distinct_cited": len(keys),
        "figures": len(re.findall(r"\\begin\{figure", body)),
        "tables": len(re.findall(r"\\begin\{table", body)) + len(re.findall(r"\\input\{generated/tab_", body)),
        "generated_macros_defined": len(macros),
        "generated_macros_used": len(used),
        "abstract_words": len(words(abs_prose)),
        "abstract_numbers_generated": abs_macros,
        "abstract_numbers_literal": abs_literals,
        "lexical_body": lexical(prose),
        "lexical_abstract": lexical(abs_prose),
    }


def repo_metrics(key):
    r = REPO[key]
    files = git(key, "ls-files").split()
    def count(prefix, suffix=""):
        return sum(1 for f in files if f.startswith(prefix) and f.endswith(suffix))
    def nbytes(prefix, suffix=""):
        return sum((r / f).stat().st_size for f in files if f.startswith(prefix) and f.endswith(suffix))
    log = [l.split("\t") for l in git(key, "log", "--format=%cI\t%an\t%s").strip().splitlines()]
    times = sorted(datetime.fromisoformat(t) for t, _, _ in log)
    authors = Counter(a for _, a, _ in log)
    tests = [f for f in files if re.search(r"(^|/)test_[^/]+\.(mjs|py|js)$", f)]
    return {
        "files": len(files),
        "sims": count("sims/", ".html"),
        "results_json_kb": round(nbytes("experiments/results/", ".json") / 1024),
        "result_files": count("experiments/results/", ".json"),
        "tests": len(tests),
        "workflows": count(".github/workflows/"),
        "commits": len(log),
        "commit_authors": dict(authors),
        "first_commit": times[0].isoformat(),
        "last_commit": times[-1].isoformat(),
        "span_hours": round((times[-1] - times[0]).total_seconds() / 3600, 1),
        "has_prereg": any("PREREG" in f for f in files),
        "has_meta_review": (r / "META_REVIEW.md").exists(),
    }


# ------------------------------------------------------------------- the reviews
ROUNDS = [
    # (round id, label, version reviewed, folder)
    ("r_v1", "v1 review", "v1", REPO["v1"] / "reviews"),
    ("r_v2", "v2 review", "v2", REPO["v2"] / "reviews"),
    ("it00", "iter 00 (v2 rescored)", "v2", REPO["v3"] / "reviews/iter_00"),
    ("it01", "iter 01", "v3", REPO["v3"] / "reviews/iter_01"),
    ("it02", "iter 02", "v3", REPO["v3"] / "reviews/iter_02"),
    ("it03", "iter 03", "v3", REPO["v3"] / "reviews/iter_03"),
]
PERSONAS = ["01-advisor", "02-reviewer-two", "03-champion", "04-builder", "05-naturalist", "06-postdoc-meta"]


def verdict_class(cell):
    c = cell.strip().strip("*").lower()
    if c.startswith(("refuted", "not confirmed", "wrong", "false", "incorrect", "disputed", "does not hold", "not reproduced")):
        return "refuted"
    if c.startswith(("partly", "partially", "mixed", "half")) or ("confirmed" in c and ("unverified" in c or "partly" in c or "refuted" in c or "overstated" in c)):
        return "partly"
    if c.startswith(("confirmed", "holds", "reproduced", "verified", "yes", "true")):
        return "confirmed"
    if c.startswith(("unverified", "not checked", "untested", "not rechecked", "could not")):
        return "unverified"
    return None


def postdoc_audit(path):
    """Count the Postdoc's verdicts on other reviewers' factual claims (table rows)."""
    counts = Counter()
    for line in read(path).splitlines():
        if not line.startswith("|") or line.startswith("| ---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        for cell in cells[1:]:
            v = verdict_class(cell)
            if v:
                counts[v] += 1
                break
    return dict(counts)


RECS = ["Accept", "Minor", "Major", "Reject"]


def recommendation(text):
    m = re.search(r"\*\*Recommendation:?\*\*:?\s*([A-Za-z ]+)", text)
    if not m:
        return None
    for r in RECS:
        if r.lower() in m.group(1).lower():
            return r
    return None


def review_round(rid, label, ver, folder):
    revs = {}
    total_words = 0
    for p in PERSONAS:
        f = folder / f"{p}.md"
        if f.exists():
            t = read(f)
            total_words += len(words(t))
            revs[p] = recommendation(t)
    return {
        "id": rid, "label": label, "version": ver,
        "review_words": total_words,
        "recommendations": revs,
        "postdoc_audit": postdoc_audit(folder / "06-postdoc-meta.md"),
    }


def response_status(path):
    """Count Done / Partly / Declined / Not done answers in a response letter."""
    t = read(path)
    c = Counter()
    pat = (r"(?:\|\s*\*\*|\*\*[^*\n]{1,160}\*\*:?\s*|^\s*[-*]?\s*\*\*)"
           r"(Done|Partly|Partially|Declined|Not done|Not fully done)\b")
    for m in re.finditer(pat, t, re.M):
        k = m.group(1).lower().replace("partially", "partly").replace("not fully done", "partly")
        c[k] += 1
    return dict(c)


def responses():
    return {
        "v2 answers v1 review": response_status(REPO["v2"] / "reviews/RESPONSE.md"),
        "iter 01 answers iter 00": response_status(REPO["v3"] / "reviews/iter_01/RESPONSE.md"),
        "iter 02 answers iter 01": response_status(REPO["v3"] / "reviews/iter_02/RESPONSE.md"),
        "iter 03 answers iter 02": response_status(REPO["v3"] / "reviews/iter_03/RESPONSE.md"),
    }


# ------------------------------------------------------------------------ scores
def scores():
    d = json.loads(read(REPO["v3"] / "reviews/scores.json"))
    its = []
    for it in d["iterations"]:
        its.append({"iter": it["iter"], "final": it["final"], "raw": it["raw"], "rollup": it["rollup"],
                    "cost": it.get("cost", ""), "recommendations": it["recommendations"],
                    "venues": it.get("venues", {})})
    # The v1/v2 reviews used a 1-5 scale; SCORES.md tabulates their means (context only).
    old = {}
    sm = read(REPO["v3"] / "SCORES.md")
    for line in sm.split("## Before this project")[1].splitlines():
        m = re.match(r"\|\s*([A-Z][^|]+?)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", line)
        if m:
            old[m.group(1)] = {"v1": float(m.group(2)), "v2": float(m.group(3))}
    return {"iterations": its, "old_scale_means": old}


# -------------------------------------------------- promised edits and drift
DONE_PHRASES = ["from physical contact alone", "hardware-honest", "senses collectively",
                "sense the gradient collectively", "only from contact", "by contact alone",
                "Built from Contact", "nothing but contact"]


def promise_check():
    """iter 03's own done-criterion, re-run on the frozen v3 text and page."""
    tex = read(REPO["v3"] / "paper/slugbot.tex")
    site = read(REPO["v3"] / "site/index.html")
    return {p: {"paper_hits": tex.count(p), "site_hits": site.count(p)} for p in DONE_PHRASES}


def site_drift(key):
    tex = read(REPO[key] / "paper/slugbot.tex")
    site = read(REPO[key] / "site/index.html")
    h1 = re.search(r"<h1>(.*?)</h1>", site, re.S)
    h1 = re.sub(r"<[^>]+>|\s+", " ", h1.group(1)).strip() if h1 else ""
    t = title(tex)
    def norm(s):
        return re.sub(r"[^a-z ]", "", s.lower().replace("-", " "))
    a = set(norm(t).split())
    b = set(norm(h1).split())
    return {"paper_title": t, "site_h1": h1, "titles_match": norm(t) == norm(h1),
            "title_word_overlap": round(len(a & b) / max(len(a | b), 1), 2)}


def main():
    OUT.mkdir(exist_ok=True)
    m = {
        "cutoff_utc": CFG["cutoff_utc"],
        "sources": {s["key"]: {"name": s["name"], "commit": git(s["key"], "rev-parse", "HEAD").strip()}
                    for s in CFG["sources"]},
        "paper": {k: paper_metrics(k) for k in REPO},
        "repo": {k: repo_metrics(k) for k in REPO},
        "reviews": [review_round(*r) for r in ROUNDS],
        "responses": responses(),
        "scores": scores(),
        "promise_check_v3": promise_check(),
        "site_drift": {k: site_drift(k) for k in REPO},
    }
    for k, s in m["sources"].items():
        want = next(x["commit"] for x in CFG["sources"] if x["key"] == k)
        if s["commit"] != want:
            raise SystemExit(f"{s['name']} is at {s['commit']}, not the frozen {want}. Run analysis/fetch_sources.sh.")
    paper_words = sum(m["paper"][k]["body_words"] for k in REPO)
    review_words = sum(r["review_words"] for r in m["reviews"])
    m["totals"] = {"paper_body_words_all_versions": paper_words, "review_words_all_rounds": review_words,
                   "review_to_paper_word_ratio": round(review_words / paper_words, 1)}
    (OUT / "metrics.json").write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: m[k] for k in ("totals", "responses", "promise_check_v3", "site_drift")}, indent=1))
    for r in m["reviews"]:
        print(r["id"], r["review_words"], r["recommendations"], r["postdoc_audit"])
    for k in REPO:
        p = m["paper"][k]
        print(k, {x: p[x] for x in ("pages", "body_words", "bib_entries", "distinct_cited", "figures", "tables",
                                    "generated_macros_used", "abstract_words", "abstract_numbers_generated", "abstract_numbers_literal")})
        print("  ", p["lexical_body"])
        print("  ", m["repo"][k])


if __name__ == "__main__":
    main()
