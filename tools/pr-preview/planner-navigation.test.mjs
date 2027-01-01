import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { extractSections } from "./sections.mjs";

const page = readFileSync(new URL("../../artifacts/planner-designs.html", import.meta.url), "utf8");
const frames = extractSections(page);

function frame(state) {
  const id = "p-nav-" + state;
  const matches = frames.filter(f => f.id === id);
  assert.equal(matches.length, 1, id);
  assert.ok(page.includes('href="#' + id + '"'));
  return matches[0].html;
}

function nav(html, name) {
  return html.split('<nav aria-label="' + name + '">')[1].split("</nav>")[0];
}

const labels = html => Array.from(html.matchAll(/<button[^>]*aria-label="([^"]+)"/g), m => m[1]);
const top = ["Today", "Tasks, 3 due", "Calendar", "Progress"];

test("Open sidebar selects Assistant under New task before Projects and the month", () => {
  const html = frame("sidebar");
  assert.deepEqual(labels(nav(html, "Primary")), top);
  assert.deepEqual(labels(nav(html, "Pages")), ["Assistant", "Projects"]);
  assert.match(html, /New task.*<nav aria-label="Pages">.*aria-current="page".*#i-chat.*Assistant.*Projects.*January 2027/s);
});

test("Collapsed strip keeps named icons between New task and Settings", () => {
  const side = frame("collapsed").split("<aside")[1].split("</aside>")[0];
  assert.deepEqual(labels(side), ["New task", "Assistant", "Projects", "Lists", "Settings"]);
  assert.match(side, /#i-plus.*#i-chat.*#i-folder.*#i-list.*#i-gear/s);
  assert.doesNotMatch(side, />[^<\s]/);
  assert.match(page, /\.pn-collapsed\s*\{[^}]*var\(--sp-48\)/);
});

test("Compact 900 px bar retains all four visible names and the amber count", () => {
  const html = frame("compact");
  assert.match(page, /\.pn-compact\s*\{[^}]*900px/);
  const bar = nav(html, "Primary");
  assert.deepEqual(labels(bar), top);
  assert.match(bar, />Today<.*>Tasks<.*class="n amber">3<.*>Calendar<.*>Progress</s);
  assert.doesNotMatch(html, /Orbyn Planner|Sam Lee<\/button>/);
});

test("Moving Tasks moves its due count between Assistant and Projects", () => {
  const html = frame("tasks-side");
  assert.deepEqual(labels(nav(html, "Primary")), ["Today", "Calendar", "Progress"]);
  assert.deepEqual(labels(nav(html, "Pages")), ["Assistant", "Tasks, 3 due", "Projects"]);
  assert.match(nav(html, "Pages"), />Tasks<.*class="n amber">3</s);
  assert.equal(html.match(/class="n amber"/g).length, 1);
});

test("Planning shows six default placements after Appearance and a disabled reset", () => {
  const html = frame("settings");
  assert.match(nav(html, "Settings"), /aria-current="page"[^>]*>.*Planning/s);
  assert.doesNotMatch(html, /aria-label="Pages"/);
  assert.match(html, /Appearance.*Navigation.*disabled[^>]*>Reset to default/s);
  const rows = html.split('role="radiogroup"').slice(1);
  const names = ["Today", "Assistant", "Tasks", "Calendar", "Projects", "Progress"];
  assert.equal(rows.length, names.length);
  rows.forEach((row, i) => {
    const side = ["Assistant", "Projects"].includes(names[i]);
    assert.ok(row.includes('aria-label="Where ' + names[i] + ' appears"'));
    assert.ok(row.includes('aria-checked="' + !side + '">Top bar<'));
    assert.ok(row.includes('aria-checked="' + side + '">Sidebar<'));
  });
  assert.ok(rows.at(-1).includes("Pages in the sidebar show when you leave Settings."));
});
