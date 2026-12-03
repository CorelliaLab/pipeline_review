// Measure the three project pages the way a reader meets them: a phone and a laptop.
// Rebuilds each site as its own Pages workflow does (site/ + sims/ + paper figures + media),
// opens it in headless Chromium and writes results/ux.json plus above-the-fold screenshots.
// Usage: node analysis/ux_probe.mjs   (needs playwright; sources/ from analysis/fetch_sources.sh)
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, "analysis/sources.json"), "utf8"));
const OUT = path.join(ROOT, "results");
const SHOTS = path.join(ROOT, "results/ux");
fs.mkdirSync(SHOTS, { recursive: true });

function assemble(repo) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "site-"));
  const cp = (from, to) => fs.existsSync(from) && fs.cpSync(from, to, { recursive: true });
  cp(path.join(repo, "site"), dir);
  cp(path.join(repo, "sims"), path.join(dir, "sims"));
  cp(path.join(repo, "paper/figures"), path.join(dir, "figures"));
  cp(path.join(repo, "media"), path.join(dir, "media"));
  return dir;
}

const VIEWPORTS = { phone: { width: 390, height: 844 }, laptop: { width: 1280, height: 800 } };
const browser = await chromium.launch();
const out = {};
for (const s of cfg.sources) {
  const site = assemble(path.join(ROOT, "sources", s.name));
  out[s.key] = {};
  for (const [vp, size] of Object.entries(VIEWPORTS)) {
    const page = await browser.newPage({ viewport: size, deviceScaleFactor: 1 });
    await page.goto("file://" + path.join(site, "index.html"), { waitUntil: "load" });
    await page.waitForTimeout(400);
    const m = await page.evaluate(() => {
      const H = document.documentElement.scrollHeight, vh = innerHeight;
      const y = (el) => (el ? el.getBoundingClientRect().top + scrollY : null);
      const firstSim = document.querySelector('a[href*="sims/"]');
      const firstFig = document.querySelector("figure img, figure video, video");
      const text = document.body.innerText;
      return {
        page_height_px: H,
        screens: +(H / vh).toFixed(1),
        words_on_page: (text.match(/[A-Za-z][A-Za-z'-]*/g) || []).length,
        sections_h2: document.querySelectorAll("h2").length,
        header_buttons: document.querySelectorAll("header .btn, .buttons .btn").length,
        images: document.querySelectorAll("img").length,
        videos: document.querySelectorAll("video").length,
        embeds: document.querySelectorAll("iframe").length,
        first_visual_screens: firstFig ? +(y(firstFig) / vh).toFixed(2) : null,
        first_sim_link_screens: firstSim ? +(y(firstSim) / vh).toFixed(2) : null,
        horizontal_overflow: document.documentElement.scrollWidth > innerWidth + 1,
      };
    });
    out[s.key][vp] = m;
    if (vp === "phone") await page.screenshot({ path: path.join(SHOTS, `${s.key}-phone-top.png`) });
    await page.close();
  }
  // Size of the self-review page, if any, as a reader would scroll it.
  const rp = path.join(site, "review.html");
  if (fs.existsSync(rp)) {
    const page = await browser.newPage({ viewport: VIEWPORTS.laptop });
    await page.goto("file://" + rp, { waitUntil: "load" });
    out[s.key].review_page = await page.evaluate(() => ({
      words_on_page: (document.body.innerText.match(/[A-Za-z][A-Za-z'-]*/g) || []).length,
      screens: +(document.documentElement.scrollHeight / innerHeight).toFixed(1),
    }));
    await page.close();
  }
  fs.rmSync(site, { recursive: true, force: true });
}
await browser.close();
fs.writeFileSync(path.join(OUT, "ux.json"), JSON.stringify(out, null, 1) + "\n");
console.log(JSON.stringify(out, null, 1));
