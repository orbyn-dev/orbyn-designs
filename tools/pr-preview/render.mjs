// Renders the design frames a pull request changes, before and after, in Light, Dark and Dim.
//
//   node render.mjs --base <dir> --head <dir> --changed <file> --out <dir> [--max 12] [--url <prefix>] [--run-url <url>] [--sha <sha>]
//
// <dir> are checkouts of the base and head commits. <file> lists the changed paths, one per line.
// Writes <out>/images/…png, <out>/manifest.json and <out>/comment.md.
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { diffSections, hasSections } from "./sections.mjs";
import { buildComment } from "./comment.mjs";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, a, i, all) => (a.startsWith("--") ? [...acc, [a.slice(2), all[i + 1]?.startsWith("--") ? true : (all[i + 1] ?? true)]] : acc), []),
);
const baseDir = path.resolve(args.base);
const headDir = path.resolve(args.head);
const outDir = path.resolve(args.out);
const max = Number(args.max ?? 12);
const urlPrefix = String(args.url ?? "images");
const runUrl = String(args["run-url"] ?? "");
const sha = String(args.sha ?? "0000000");
const THEMES = ["light", "dark", "dim"];
const MAX_HEIGHT = 2600;
const WIDTH = 1280;

const read = (dir, rel) => {
  const f = path.join(dir, rel);
  return fs.existsSync(f) ? fs.readFileSync(f, "utf8") : null;
};

const changed = fs
  .readFileSync(args.changed, "utf8")
  .split("\n")
  .map((l) => l.trim())
  .filter((l) => /^(artifacts|previews)\/[^/]+\.html$/.test(l));

/** @type {{page:string,file:string,id:string,kind:string}[]} */
let queue = [];
const noFrames = [];
for (const rel of changed) {
  const head = read(headDir, rel);
  const base = read(baseDir, rel);
  const page = path.basename(rel, ".html");
  if (!hasSections(head) && !hasSections(base)) {
    noFrames.push(rel);
    continue;
  }
  for (const d of diffSections(base, head)) queue.push({ page, file: rel, ...d });
}
let selftest = false;
if (!queue.length && !noFrames.length && args.selftest) {
  selftest = true;
  const rel = "artifacts/components.html";
  const head = read(headDir, rel);
  const ids = [...head.matchAll(/<section\b[^>]*\bid="([^"]+)"/g)].map((m) => m[1]).slice(0, 2);
  queue = ids.map((id) => ({ page: "components", file: rel, id, kind: "changed" }));
}
const skipped = queue.slice(max);
queue = queue.slice(0, max);

fs.mkdirSync(path.join(outDir, "images"), { recursive: true });
const browser = await chromium.launch();

async function setTheme(page, theme) {
  await page.evaluate((v) => {
    const btn = document.querySelector(`#th button[data-v="${v}"]`);
    if (btn) {
      btn.click();
      return;
    }
    document.querySelectorAll(".app").forEach((a) => (a.dataset.th = v));
  }, theme);
}

async function shoot(page, id, file) {
  const loc = page.locator(`section[id="${id}"]`).first();
  await loc.scrollIntoViewIfNeeded();
  const box = await loc.boundingBox();
  if (!box) return false;
  const height = Math.min(Math.ceil(box.height), MAX_HEIGHT);
  const y = box.y + (await page.evaluate(() => window.scrollY));
  await page.screenshot({
    path: file,
    fullPage: true,
    clip: { x: Math.max(0, Math.floor(box.x)), y: Math.max(0, Math.floor(y)), width: Math.min(Math.ceil(box.width), WIDTH), height },
  });
  return true;
}

async function open(dir, rel) {
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: 900 }, deviceScaleFactor: 1, colorScheme: "light", reducedMotion: "reduce" });
  const page = await ctx.newPage();
  await page.goto("file://" + path.join(dir, rel), { waitUntil: "load" });
  await page.evaluate(() => (document.fonts ? document.fonts.ready : null)).catch(() => {});
  await page.addStyleTag({ content: "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}" });
  return { page, ctx };
}

const units = [];
const pages = new Map(); // `${side}:${file}` -> { page, ctx }
async function getPage(side, rel) {
  const key = `${side}:${rel}`;
  if (!pages.has(key)) pages.set(key, await open(side === "before" ? baseDir : headDir, rel));
  return pages.get(key).page;
}

for (const u of queue) {
  const images = {};
  const sides = u.kind === "added" ? ["after"] : u.kind === "removed" ? ["before"] : ["before", "after"];
  for (const side of sides) {
    const page = await getPage(side, u.file);
    for (const theme of THEMES) {
      await setTheme(page, theme);
      const rel = `images/${u.page}/${u.id}/${side}-${theme}.png`;
      fs.mkdirSync(path.dirname(path.join(outDir, rel)), { recursive: true });
      try {
        if (await shoot(page, u.id, path.join(outDir, rel))) images[`${side}-${theme}`] = rel;
      } catch (e) {
        console.error(`could not render ${u.page}/${u.id} ${side} ${theme}: ${e.message}`);
      }
    }
  }
  units.push({ page: u.page, id: u.id, kind: u.kind, images });
  console.log(`${u.page}/${u.id} (${u.kind}): ${Object.keys(images).length} images`);
}
for (const { ctx } of pages.values()) await ctx.close();
await browser.close();

const comment = buildComment({
  units,
  skipped: skipped.map(({ page, id, kind }) => ({ page, id, kind })),
  url: (rel) => `${urlPrefix.replace(/\/$/, "")}/${rel}?raw=true`,
  runUrl,
  sha,
  selftest,
  noFrames,
});
fs.writeFileSync(path.join(outDir, "comment.md"), comment);
fs.writeFileSync(path.join(outDir, "manifest.json"), JSON.stringify({ sha, selftest, units, skipped, noFrames }, null, 2));
console.log(`done: ${units.length} frames rendered, ${skipped.length} skipped`);
