import test from "node:test";
import assert from "node:assert/strict";
import { extractSections, diffSections } from "./sections.mjs";
import { buildComment, MARKER } from "./comment.mjs";

const page = (body) => `<html><body><nav>x</nav>${body}</body></html>`;
const sec = (id, inner) => `<section id="${id}"><h2>${id}</h2>${inner}</section>`;

test("extractSections finds frames in order, including nested sections", () => {
  const src = page(sec("a", "<p>1</p>") + sec("b", `<section id="inner">z</section>`) + sec("c", ""));
  assert.deepEqual(extractSections(src).map((s) => s.id), ["a", "b", "c"]);
});

test("diffSections reports added, changed and removed, ignoring whitespace", () => {
  const base = page(sec("a", "<p>one</p>") + sec("b", "<p>two</p>") + sec("gone", ""));
  const head = page(sec("a", "<p>one</p>\n") + sec("b", "<p>TWO</p>") + sec("new", ""));
  assert.deepEqual(diffSections(base, head), [
    { id: "b", kind: "changed" },
    { id: "new", kind: "added" },
    { id: "gone", kind: "removed" },
  ]);
});

test("a brand new page reports every frame as added; a deleted page, removed", () => {
  const head = page(sec("a", "") + sec("b", ""));
  assert.deepEqual(diffSections(null, head).map((d) => d.kind), ["added", "added"]);
  assert.deepEqual(diffSections(head, null).map((d) => d.kind), ["removed", "removed"]);
});

test("buildComment carries the marker, folds Dark and Dim, and links the run", () => {
  const md = buildComment({
    units: [{ page: "planner-designs", id: "p-today", kind: "changed", images: { "after-light": "i/a.png", "before-light": "i/b.png", "after-dark": "i/ad.png", "after-dim": "i/am.png" } }],
    skipped: [{ page: "planner-designs", id: "p-more", kind: "changed" }],
    url: (r) => `https://example.test/${r}?raw=true`,
    runUrl: "https://example.test/run/1",
    sha: "abcdef0123",
    selftest: false,
    noFrames: [],
  });
  assert.ok(md.startsWith(MARKER));
  assert.match(md, /2 changed/);
  assert.match(md, /<details><summary>Dark and Dim<\/summary>/);
  assert.match(md, /not rendered \(over the limit\)/);
  assert.match(md, /example\.test\/run\/1/);
  assert.match(md, /i\/a\.png\?raw=true/);
});
