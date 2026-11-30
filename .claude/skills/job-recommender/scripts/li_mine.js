#!/usr/bin/env node
/* My own LinkedIn, read lightly: job picks, hiring in my network, saved jobs.

   node li_mine.js            # my picks and saved jobs -> data/linkedin_mine.json
   node li_mine.js search     # Jobs home, my alerts and six searches from BRIEF.md -> data/linkedin_search.json

   Both open a separate Chrome window with its own profile (data/linkedin_profile).

   The first time, I log in myself in that window; the script never sees or stores a password.
   It reads three pages, slowly, once, and closes. Results: data/linkedin_mine.json.
   It stops at any checkpoint or verification page instead of working around it.
   LinkedIn's terms do not allow automated access: keep this to one light read a day. */
const path = require("path"), fs = require("fs");
const SKILL = path.dirname(__dirname), DATA = path.join(SKILL, "data");
const { chromium } = require(path.join(DATA, "pw", "node_modules", "playwright-core"));
const MODE = process.argv[2] === "search" ? "search" : "mine";
const OUT = path.join(DATA, MODE === "search" ? "linkedin_search.json" : "linkedin_mine.json");
const WEEK = "r604800", MONTH = "r2592000";
const q = (keywords, location, extra) => "https://www.linkedin.com/jobs/search/?" + new URLSearchParams(
  Object.assign({ keywords, location, sortBy: "DD" }, extra)).toString();
const PAGES = MODE === "search" ? [
  ["home", "https://www.linkedin.com/jobs/"],
  ["pmm_la_month", q('"product marketing" OR "product marketer"', "Los Angeles Metropolitan Area", { f_TPR: MONTH })],
  ["pmm_remote_week", q('"product marketing" OR "product marketer"', "United States", { f_TPR: WEEK, f_WT: "2" })],
  ["pmm_sf_week", q('"product marketing" OR "product marketer"', "San Francisco Bay Area", { f_TPR: WEEK })],
  ["founding_us_month", q('"founding marketer" OR "founding growth" OR "first marketer" OR "founding GTM"', "United States", { f_TPR: MONTH })],
  ["in_my_network_month", q('"product marketing" OR "growth" OR "go-to-market"', "United States", { f_TPR: MONTH, f_JIYN: "true" })],
  ["growth_gtm_lead_remote_week", q('"growth lead" OR "GTM lead" OR "go-to-market lead" OR "head of growth"', "United States", { f_TPR: WEEK, f_WT: "2" })],
] : [
  ["picks", "https://www.linkedin.com/jobs/collections/recommended/"],
  ["saved", "https://www.linkedin.com/my-items/saved-jobs/"],
];
const pause = (page, a, b) => page.waitForTimeout(a + Math.random() * (b - a));
const blocked = (u) => /checkpoint|challenge|authwall|uas\/login|\/login|signup/.test(u);

(async () => {
  const out = { at: new Date().toISOString(), status: "started", pages: {} };
  const save = () => fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
  const ctx = await chromium.launchPersistentContext(path.join(DATA, "linkedin_profile"),
    { channel: "chrome", headless: false, viewport: { width: 1280, height: 900 } });
  try {
    const page = ctx.pages()[0] || (await ctx.newPage());
    await page.goto("https://www.linkedin.com/feed/", { waitUntil: "domcontentloaded", timeout: 60000 });
    const deadline = Date.now() + 7 * 60 * 1000;          // time for me to log in by hand
    while (Date.now() < deadline && !/linkedin\.com\/feed/.test(page.url())) await page.waitForTimeout(2000);
    if (!/linkedin\.com\/feed/.test(page.url())) { out.status = "not_logged_in"; out.url = page.url(); save(); return; }
    out.status = "logged_in"; save();
    for (const [name, url] of PAGES) {
      await pause(page, 3000, 6000);
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
      await pause(page, 4000, 6000);
      if (blocked(page.url())) { out.status = "stopped_at_checkpoint"; out.url = page.url(); break; }
      for (let i = 0; i < 6; i++) {                        // scroll the list a little, as a reader would
        await page.evaluate(() => {                         // every tall scrolling pane, and the page itself
          for (const el of document.querySelectorAll("main *")) {
            if (el.clientHeight < 300 || el.scrollHeight < el.clientHeight + 200) continue;
            if (/(auto|scroll)/.test(getComputedStyle(el).overflowY)) el.scrollBy(0, 700);
          }
          document.scrollingElement.scrollBy(0, 700);
        });
        await pause(page, 1200, 2400);
      }
      const jobs = await page.evaluate(() => {
        const seen = new Map();
        for (const a of document.querySelectorAll('a[href*="/jobs/view/"]')) {
          const m = a.href.match(/\/jobs\/view\/(?:[^/?]*-)?(\d{6,})/); if (!m) continue;
          const box = a.closest("li") || a.closest("div[data-job-id]") || a.parentElement;
          const text = (box ? box.innerText : a.innerText).split("\n").map((s) => s.trim()).filter(Boolean);
          const prev = seen.get(m[1]);
          if (!prev || text.join(" ").length > prev.lines.join(" ").length) seen.set(m[1], { id: m[1], url: "https://www.linkedin.com/jobs/view/" + m[1], lines: [...new Set(text)].slice(0, 12) });
        }
        return [...seen.values()];
      });
      // The search and home pages do not link each card, so keep the visible text and any job ids too.
      const text = await page.evaluate(() => ((document.querySelector("main") || document.body).innerText || "").split("\n").map((s) => s.trim()).filter(Boolean).slice(0, 700));
      const links = await page.evaluate(() => [...document.querySelectorAll("a[href]")].map((a) => [a.href, (a.innerText || "").trim().split("\n")[0].slice(0, 90)])
        .filter(([h, t]) => /currentJobId=|\/jobs\/view\/|\/jobs\/collections\//.test(h) || /^show all/i.test(t)).slice(0, 200));
      out.pages[name] = { url: page.url(), count: jobs.length, jobs, text, links };
      save();
    }
    if (out.status === "logged_in") out.status = "done";
  } catch (e) { out.status = "error"; out.error = String(e).slice(0, 400); }
  finally { save(); await ctx.close().catch(() => {}); console.log(out.status, Object.entries(out.pages).map(([k, v]) => k + ":" + v.count).join(" ")); }
})();
