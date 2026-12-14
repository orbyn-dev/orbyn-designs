import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import crypto from "node:crypto";
import {
  PRODUCTS,
  parseArtifact,
  extractSectionsWithBounds,
  extractAll,
  assembleArtifact,
  buildArtifacts,
  verifyAll,
  renderSingleFramePreview,
  updateFrameMetadata,
  createFrame,
} from "./lib.mjs";

function makeTempRepo(artifactsMap) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "orbyn-catalog-test-"));
  fs.mkdirSync(path.join(dir, "artifacts"), { recursive: true });
  const jsonArtifacts = [];
  for (const [id, html] of Object.entries(artifactsMap)) {
    fs.writeFileSync(path.join(dir, "artifacts", `${id}.html`), html, "utf8");
    jsonArtifacts.push({
      file: `artifacts/${id}.html`,
      title: `Title ${id}`,
      url: `https://example.test/${id}`,
    });
  }
  fs.writeFileSync(
    path.join(dir, "artifacts.json"),
    JSON.stringify({ artifacts: jsonArtifacts }, null, 2),
    "utf8",
  );
  return dir;
}

const SAMPLE_HTML = `<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>:root{--bg:#f6f6f6}.app{background:var(--bg)}</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-test" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"/></symbol>
</svg>
<header id="page-toc"><nav>Table of contents</nav></header>
<p class="group-h">Core Flow</p>
<section id="alpha-beta">
  <h2>Alpha &amp; Omega<span class="sbb-label">Beta</span></h2>
  <p>Built in Pass 210 for #1234 and #5678.</p>
  <div class="app" data-th="light">
    <section id="nested-inner"><p>Inner section</p></section>
  </div>
</section>
<style>#beta-planned{color:red}</style>
<p class="group-h">Secondary &amp; Later</p>
<section id="beta-planned">
  <h2>Future view (Planned)</h2>
  <p>Shows a planned lane state in Pass 211.</p>
  <div class="app" data-th="light">Beta content</div>
</section>
<section id="gamma-post">
  <h2>Post view (Post-beta)</h2>
  <p>Deferred item.</p>
</section>
<section id="delta-notfor">
  <h2>Legacy</h2>
  <p>Not for the beta. Kept for reference only.</p>
</section>
<section id="epsilon-preview">
  <h2>Auto engine</h2>
  <p>Uses Preview mode for routing.</p>
</section>
<section id="zeta-unspec">
  <h2>Plain screen</h2>
  <p>No special lifecycle marker, just a built-in row.</p>
</section>
<footer>End of page</footer>
</body>
</html>
`;

test("PRODUCTS defines all 10 product lines and 17 artifacts including Orbyn Compute", () => {
  assert.equal(PRODUCTS.length, 10);
  const allArtifacts = PRODUCTS.flatMap((p) => p.artifacts);
  assert.equal(allArtifacts.length, 17);
  assert.equal(new Set(allArtifacts).size, 17);
  const compute = PRODUCTS.find((p) => p.id === "compute");
  assert.ok(compute);
  assert.equal(compute.name, "Orbyn Compute");
  assert.deepEqual(compute.artifacts, ["compute-designs"]);
});

test("parseArtifact extracts nested sections, interstitial styles, groups, and metadata", () => {
  const parsed = parseArtifact(SAMPLE_HTML, {
    product: "crew",
    artifact: "crew-designs",
    title: "Orbyn Crew Designs",
    sourceFile: "artifacts/crew-designs.html",
    artifactUrl: "https://example.test/crew",
  });

  assert.equal(parsed.frameMetas.length, 6);
  assert.match(parsed.stylesHtml, /:root\{--bg:#f6f6f6\}/);
  assert.match(parsed.stylesHtml, /#beta-planned\{color:red\}/);

  const [alpha, beta, gamma, delta, epsilon, zeta] = parsed.frameMetas;
  assert.equal(alpha.title, "Alpha & Omega");
  assert.equal(alpha.group, "Core Flow");
  assert.equal(alpha.status, "beta");
  assert.deepEqual(alpha.linkedPrs, ["#1234", "#5678"]);
  assert.deepEqual(alpha.passes, ["Pass 210"]);
  assert.match(parsed.frames.get("alpha-beta"), /<section id="nested-inner">/);

  assert.equal(beta.group, "Secondary & Later");
  assert.equal(beta.status, "planned");
  assert.equal(beta.title, "Future view (Planned)");

  assert.equal(gamma.status, "post-beta");
  assert.equal(delta.status, "not-for-beta");
  assert.equal(epsilon.status, "preview");
  assert.equal(zeta.status, "unspecified");
});

test("round-trip extract -> assembleArtifact is 100% SHA-256 byte-identical", () => {
  const tmpDir = makeTempRepo({ "crew-designs": SAMPLE_HTML });
  try {
    // Extract single artifact using extractAll pattern on full repo subset:
    // Let's populate the remaining 15 artifacts minimally to run extractAll & verifyAll
    for (const p of PRODUCTS) {
      for (const a of p.artifacts) {
        if (a === "crew-designs") continue;
        fs.writeFileSync(
          path.join(tmpDir, "artifacts", `${a}.html`),
          `<!doctype html><html><body><section id="${a}-one"><h2>${a}</h2><p>Beta</p></section></body></html>`,
          "utf8",
        );
      }
    }

    const { productsPayload, searchIndex } = extractAll(tmpDir);
    assert.equal(productsPayload.totalProducts, 10);
    assert.equal(productsPayload.totalArtifacts, 17);
    assert.equal(searchIndex.length, 22);

    const assembled = assembleArtifact(tmpDir, "crew", "crew-designs");
    assert.equal(assembled, SAMPLE_HTML);
    assert.equal(
      crypto.createHash("sha256").update(assembled).digest("hex"),
      crypto.createHash("sha256").update(SAMPLE_HTML).digest("hex"),
    );

    const report = verifyAll(tmpDir);
    assert.equal(report.ok, true);
    assert.equal(report.passed, 17);
    assert.equal(report.failed, 0);

    const built = buildArtifacts(tmpDir, "crew-designs");
    assert.equal(built.length, 1);
    assert.equal(fs.readFileSync(path.join(tmpDir, "artifacts/crew-designs.html"), "utf8"), SAMPLE_HTML);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("renderSingleFramePreview includes sprite SVG, styles, target section, theme script, and excludes sibling sections and TOC", () => {
  const tmpDir = makeTempRepo({ "crew-designs": SAMPLE_HTML });
  try {
    for (const p of PRODUCTS) {
      for (const a of p.artifacts) {
        if (a === "crew-designs") continue;
        fs.writeFileSync(
          path.join(tmpDir, "artifacts", `${a}.html`),
          `<!doctype html><html><body><section id="${a}-one"><h2>${a}</h2><p>Beta</p></section></body></html>`,
          "utf8",
        );
      }
    }
    extractAll(tmpDir);

    const html = renderSingleFramePreview(tmpDir, "crew", "crew-designs", "alpha-beta", {
      theme: "dark",
      viewport: "640",
    });

    assert.match(html, /<symbol id="i-test"/);
    assert.match(html, /:root\{--bg:#f6f6f6\}/);
    assert.match(html, /#beta-planned\{color:red\}/);
    assert.match(html, /<section id="alpha-beta">/);
    assert.match(html, /orbyn-theme/);
    assert.match(html, /orbyn-preview-opts/);
    assert.match(html, /id="orbyn-fit-outer"/);
    assert.match(html, /id="orbyn-fit-inner"/);
    assert.match(html, /class="hide-notes"/);
    assert.match(html, /data-theme="dark"/);
    assert.match(html, /width:640px/);
    assert.doesNotMatch(html, /<section id="beta-planned">/);
    assert.doesNotMatch(html, /<header id="page-toc">/);

    const autoFitHtml = renderSingleFramePreview(tmpDir, "crew", "crew-designs", "alpha-beta");
    assert.match(autoFitHtml, /<html lang="en" class="fit-mode"/);
    assert.match(autoFitHtml, /<body class="hide-notes fit-mode"/);

    const notesShownHtml = renderSingleFramePreview(tmpDir, "crew", "crew-designs", "alpha-beta", {
      fit: false,
      showNotes: true,
    });
    assert.doesNotMatch(notesShownHtml, /<body[^>]*hide-notes/);
    assert.doesNotMatch(notesShownHtml, /<body[^>]*fit-mode/);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("updateFrameMetadata and createFrame reject path traversal and safely update metadata & HTML", () => {
  const tmpDir = makeTempRepo({ "crew-designs": SAMPLE_HTML });
  try {
    for (const p of PRODUCTS) {
      for (const a of p.artifacts) {
        if (a === "crew-designs") continue;
        fs.writeFileSync(
          path.join(tmpDir, "artifacts", `${a}.html`),
          `<!doctype html><html><body><section id="${a}-one"><h2>${a}</h2><p>Beta</p></section></body></html>`,
          "utf8",
        );
      }
    }
    extractAll(tmpDir);

    // Path traversal & invalid IDs
    assert.throws(() => updateFrameMetadata(tmpDir, "../etc", "crew-designs", "alpha-beta", { status: "planned" }));
    assert.throws(() => updateFrameMetadata(tmpDir, "crew", "../../x", "alpha-beta", { status: "planned" }));
    assert.throws(() => updateFrameMetadata(tmpDir, "crew", "crew-designs", "../secret", { status: "planned" }));
    assert.throws(() => createFrame(tmpDir, "crew", "crew-designs", { id: "../evil", title: "x" }));
    assert.throws(() => createFrame(tmpDir, "crew", "crew-designs", { id: "Bad_ID", title: "x" }));
    assert.throws(() => createFrame(tmpDir, "crew", "crew-designs", { id: "alpha-beta", title: "dup" }));

    // Safe metadata + HTML sync
    const updated = updateFrameMetadata(tmpDir, "crew", "crew-designs", "zeta-unspec", {
      title: "Escaped <Title> & More",
      status: "planned",
      description: "Desc with <script> & > chars",
      tags: ["flow", "v2"],
      syncHtml: true,
    });
    assert.equal(updated.status, "planned");
    assert.deepEqual(updated.tags, ["flow", "v2"]);

    const updatedHtml = fs.readFileSync(
      path.join(tmpDir, "catalog/crew/crew-designs/frames/zeta-unspec.html"),
      "utf8",
    );
    assert.match(updatedHtml, /Escaped &lt;Title&gt; &amp; More<span class="sbb-label">Planned<\/span>/);
    assert.match(updatedHtml, /Desc with &lt;script&gt; &amp; &gt; chars/);

    // Create new frame
    const created = createFrame(tmpDir, "crew", "crew-designs", {
      id: "new-crew-state",
      title: "New Crew State",
      group: "Core Flow",
      status: "preview",
      description: "Preview of new state.",
    });
    assert.equal(created.id, "new-crew-state");
    assert.equal(created.status, "preview");

    const idx = JSON.parse(fs.readFileSync(path.join(tmpDir, "catalog/search-index.json"), "utf8"));
    const found = idx.find((i) => i.id === "new-crew-state");
    assert.ok(found);
    assert.equal(found.status, "preview");
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("extractAll falls back unlisted artifacts/*.html gracefully to shared product", () => {
  const unlistedHtml = `<!doctype html><html><body><section id="future-one"><h2>Future Screen<span class="sbb-label">Planned</span></h2><p>Unlisted artifact test.</p></section></body></html>`;
  const tmpDir = makeTempRepo({
    "compute-designs": `<!doctype html><html><body><section id="compute-fleet"><h2>Fleet</h2><p>Beta</p></section></body></html>`,
    "new-experimental-designs": unlistedHtml,
  });
  try {
    const { productsPayload, searchIndex } = extractAll(tmpDir);
    assert.equal(productsPayload.totalArtifacts, 2);
    const computeSummary = productsPayload.products.find((p) => p.id === "compute");
    assert.equal(computeSummary?.artifacts.length, 1);
    assert.equal(computeSummary?.artifacts[0].id, "compute-designs");

    const sharedSummary = productsPayload.products.find((p) => p.id === "shared");
    const unlistedEntry = sharedSummary?.artifacts.find((a) => a.id === "new-experimental-designs");
    assert.ok(unlistedEntry, "Unlisted artifact should appear under shared product");
    assert.equal(unlistedEntry.totalFrames, 1);

    assert.ok(searchIndex.some((item) => item.product === "shared" && item.artifact === "new-experimental-designs"));
    assert.equal(assembleArtifact(tmpDir, "shared", "new-experimental-designs"), unlistedHtml);

    const preview = renderSingleFramePreview(tmpDir, "shared", "new-experimental-designs", "future-one");
    assert.match(preview, /<section id="future-one">/);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("Session continuation pairs the accepted revision preview with both session links", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const html = read("artifacts/engineer-designs.html");
  const id = "eng2-plan-continue";
  const brief = "briefs/engineering-design-match/";
  assert.ok(html.includes('href="#' + id + '"'));
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);

  const start = html.indexOf('<section id="eng2-plan-active">');
  const end = html.indexOf('<section id="eng2-plan-revise">', start);
  assert.ok(start >= 0 && end > start);
  const { frames } = parseArtifact(html.slice(start, end), {
    product: "engineer",
    artifact: "engineer-designs",
  });
  assert.match(frames.get("eng2-plan-active"), /Continue in new session…[\s\S]*Fork plan…/);
  const text = frames.get(id).replace(/<[^>]+>/g, "").replace(/\s+/g, " ");
  for (const copy of [
    "Crew assignments stay in the original thread",
    "New Solo session · orbyn-engineering-app · claude · Supervised",
    "Progress carries over without verifying results",
    "Nothing runs until you send a message",
    "Create linked session",
    "Linked session created. No work started.",
    "Continued in Plan continuation · Revision 2",
    "Continued from Check invoice dates · Revision 2",
  ]) assert.ok(text.includes(copy), copy);
});

test("Quick jump differentiates matching threads and shows attached plans only in the active project", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const id = "eng2-quick-jump";
  const html = read("artifacts/engineer-designs.html");
  const brief = "briefs/engineering-design-match/";
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.ok(html.includes('href="#' + id + '"'));
  const start = html.indexOf('<section id="' + id + '">');
  const end = html.indexOf("</section>", start);
  assert.ok(start >= 0 && end > start);
  const { frames } = parseArtifact(html.slice(start, end + "</section>".length), {
    product: "engineer", artifact: "engineer-designs",
  });
  const dialog = frames.get(id).split('aria-label="Command palette"')[1];
  const [threads, plans] = dialog.split('<div class="mh2">Attached plans</div>');
  assert.equal(threads.match(/Check invoice dates/g)?.length, 2);
  assert.match(threads, /orbyn-engineering-app · fix\/dates/);
  assert.match(threads, /marketing-site · fix\/receipts/);
  assert.match(plans, /Improve invoice exports[\s\S]*Open session · orbyn-engineering-app · Check invoice dates[\s\S]*1\/3/);
  assert.doesNotMatch(plans, /marketing-site|fix\/receipts/);
});

test("Quick jump opens the matching plan step with focus and leaves progress intact", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const id = "eng2-step-search";
  const html = read("artifacts/engineer-designs.html");
  const brief = "briefs/engineering-design-match/";
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.ok(html.includes('href="#' + id + '"'));
  const start = html.indexOf('<section id="' + id + '">');
  const end = html.indexOf("</section>", start);
  assert.ok(start >= 0 && end > start);
  const { frames } = parseArtifact(html.slice(start, end + "</section>".length), {
    product: "engineer", artifact: "engineer-designs",
  });
  const [palette, destination] = frames.get(id).split('<div class="e2-title">');
  assert.match(palette, /Back[\s\S]*aria-label="Search plan steps"[\s\S]*failed date[\s\S]*Plan steps[\s\S]*class="mi on"[\s\S]*aria-label="Open"[\s\S]*Resolve two failed date edits/);
  assert.match(palette, /Open session · orbyn-engineering-app · Check invoice dates[\s\S]*1\/3/);
  assert.doesNotMatch(palette, /marketing-site|fix\/receipts|Search or jump…|>Messages</);
  assert.match(destination, /Check invoice dates[\s\S]*Session plan[\s\S]*Improve invoice exports[\s\S]*1 of 3 complete/);
  assert.match(destination, /Checklist[\s\S]*class="sc-step e2-focus" tabindex="-1"[^\n]*aria-label="Open"[^\n]*Resolve two failed date edits/);
  assert.equal(destination.match(/class="sc-step e2-focus"/g)?.length, 1);
});

test("Solo plan receipts distinguish preparation from adapter start on each attempt", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const id = "eng2-plan-receipt";
  const html = read("artifacts/engineer-designs.html");
  const brief = "briefs/engineering-design-match/";
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.ok(html.includes('href="#' + id + '"'));
  const start = html.indexOf('<section id="' + id + '">');
  const end = html.indexOf("</section>", start);
  assert.ok(start >= 0 && end > start);
  const { frames } = parseArtifact(html.slice(start, end + "</section>".length), {
    product: "engineer", artifact: "engineer-designs",
  });
  const receipt = frames.get(id).split('aria-label="Search activity">Plan revision')[1];
  assert.deepEqual(receipt.match(/Plan revision 2 · \w+|Attempt \d · [^<]+/g), [
    "Plan revision 2 · Included", "Attempt 2 · Constraints masked",
    "Plan revision 2 · Prepared", "Attempt 1 · Inclusion unconfirmed",
  ]);
  assert.equal(receipt.match(/<summary>Plan receipt<\/summary>/g)?.length, 2);
  assert.match(receipt, /<details open>[\s\S]*<details>/);
  assert.match(receipt, /The adapter started with this plan revision\. This does not confirm model understanding or verification\./);
  assert.doesNotMatch(receipt, /Improve invoice exports|plan_id|run_id|thread_id|Passed|Succeeded/);
});

test("private plan drafts keep local file review separate from saving the session plan", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const id = "eng2-plan-draft";
  const html = read("artifacts/engineer-designs.html");
  const brief = "briefs/engineering-design-match/";
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.ok(html.includes('href="#' + id + '"'));
  const frame = (key) => {
    const start = html.indexOf('<section id="' + key + '">');
    const end = html.indexOf("</section>", start);
    assert.ok(start >= 0 && end > start);
    return parseArtifact(html.slice(start, end + "</section>".length), {
      product: "engineer", artifact: "engineer-designs",
    }).frames.get(key);
  };
  for (const key of ["eng2-plan-attach", "eng2-plan-revise"]) {
    assert.match(frame(key), /Save draft file[\s\S]*Open draft file[\s\S]*plaintext and a session reference[\s\S]*Drafts aren’t saved automatically[\s\S]*<b>Title<\/b>/);
  }
  const review = frame(id);
  assert.match(review, /Review draft file[\s\S]*based on revision 1[\s\S]*saved plan is at revision 2/);
  assert.match(review, /Saved completed steps stay as-is. Open steps stay open. Steps missing from the draft will be kept/);
  const [current, draft] = review.split("Draft · Revision 1");
  assert.match(current, /Current revision 2[\s\S]*1 of 3 complete[\s\S]*Resolve two failed date edits[\s\S]*Verify the download/);
  assert.match(draft, /0 of 2 complete[\s\S]*Check column order[\s\S]*Check invoice dates/);
  assert.doesNotMatch(draft, /Verify the download/);
  assert.match(draft, /discards unsaved edits[\s\S]*no work starts[\s\S]*Cancel[\s\S]*Replace editor contents/);
  assert.doesNotMatch(review, /Save revision|Use as session plan|Start run|plan-t-done-1/);
});

test("session plan prerequisites explain cycles and prevent premature completion and Crew handoff", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const id = "eng2-plan-dependencies";
  const html = read("artifacts/engineer-designs.html");
  const brief = "briefs/engineering-design-match/";
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.ok(html.includes('href="#' + id + '"'));
  const start = html.indexOf('<section id="' + id + '">');
  const end = html.indexOf("</section>", start);
  assert.ok(start >= 0 && end > start);
  const { frames } = parseArtifact(html.slice(start, end + "</section>".length), {
    product: "engineer", artifact: "engineer-designs",
  });
  const [editor, summary] = frames.get(id).split("<strong>Session plan</strong>");
  assert.deepEqual(editor.match(/Prerequisites for step \d/g), [1, 2, 3].map((n) => "Prerequisites for step " + n));
  assert.match(editor, /Prerequisites for step 2[\s\S]*disabled>Verify the download[\s\S]*This would create a cycle/);
  const options = editor.split("Prerequisites for step 3")[1].split("</details>")[0];
  assert.match(options, /Select steps that must be complete first[\s\S]*checked>Resolve two failed date edits/);
  assert.doesNotMatch(options, /Verify the download/);
  assert.match(editor, /aria-label="Complete step 3" disabled/);
  assert.match(summary, /Next step · Resolve two failed date edits[\s\S]*disabled>Verify the download/);
  assert.match(summary, /Waiting for Resolve two failed date edits[\s\S]*disabled>Hand off to Crew/);
});

test("Activity separates the last run state from failed calls and retains individual reads", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const id = "eng2-activity-outcome";
  const html = read("artifacts/engineer-designs.html");
  const brief = "briefs/engineering-design-match/";
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.ok(html.includes('href="#' + id + '"'));
  const start = html.indexOf('<section id="' + id + '">');
  const end = html.indexOf("</section>", start);
  assert.ok(start >= 0 && end > start);
  const { frames } = parseArtifact(html.slice(start, end + "</section>".length), {
    product: "engineer", artifact: "engineer-designs",
  });
  const [overview, failures] = frames.get(id).split('aria-label="Review recorded failures"');
  assert.match(overview, /Latest run · Finished[\s\S]*2 recorded failures · Recovery unknown[\s\S]*Review failures[\s\S]*Search activity/);
  assert.match(overview, /534 tool calls · 09:00–13:31[\s\S]*4h 31m from first to last call, including gaps/);
  assert.match(overview, /<details class="sc-rule" open>\s*<summary>Read · invoices.csv × 3<\/summary>/);
  assert.equal(overview.match(/Read invoices\.csv/g)?.length, 3);
  assert.match(failures, /Back to overview[\s\S]*Entire thread · Failures[\s\S]*2 recorded failures · Recovery unknown[\s\S]*Newest first/);
  assert.equal(failures.match(/Edit failed · invoices\.csv/g)?.length, 2);
  assert.match(failures, /13:29[\s\S]*13:28/);
  assert.doesNotMatch(failures, /Retry|Recovered|Read invoices\.csv/);
});

test("Crew Futures frame IDs match the gallery, navigation and design indexes", () => {
  // Pin the contract independently so deleting a frame everywhere still fails.
  const expected = [
    "entry", "setup", "preview", "paradox", "recorded", "history", "skills",
    "rehearse", "combine", "conflict", "stress", "review", "narrow",
  ].map((name) => `crew-futures-${name}`);
  const read = (file) => fs.readFileSync(new URL(`../../${file}`, import.meta.url), "utf8");
  const check = (source, ids) => {
    const actual = ids.filter((id) => id.startsWith("crew-futures-"));
    const missing = expected.filter((id) => !actual.includes(id));
    const unexpected = actual.filter((id) => !expected.includes(id));
    const duplicates = actual.filter((id, i) => actual.indexOf(id) !== i);
    assert.deepEqual({ missing, unexpected, duplicates }, { missing: [], unexpected: [], duplicates: [] }, source);
  };
  const tableIds = (text) => Array.from(text.matchAll(/^\s*\|[ \t]*`([^`]+)`[ \t]*\|/gm), (m) => m[1]);

  const html = read("artifacts/engineer-designs.html");
  const { sections } = extractSectionsWithBounds(html);
  check("Engineer Designs sections", sections.map(({ id }) => id));
  for (const { id, html: frame } of sections) {
    if (!expected.includes(id)) continue;
    assert.match(frame, /<p>Pass 610\b/, id);
    assert.doesNotMatch(frame, /(?:Enable|Disable) for this project|Disable Futures|Keep enabled/i, id);
    if (["crew-futures-entry", "crew-futures-setup", "crew-futures-combine", "crew-futures-history"].includes(id)) {
      assert.match(frame, /Preview experiment/, id);
      assert.match(frame, /Replays and decisions stay on this device\./, id);
    }
    if (id === "crew-futures-entry") {
      assert.match(frame, /aria-label="Explore consequences"/);
      assert.match(frame, /Example<select/);
      assert.match(frame, /Experiment<select/);
      assert.match(frame, /An earlier decision may be affected/);
      assert.match(frame, /The restart check passed on the previous revision\. The new format has not been checked\./);
      assert.match(frame, /Compare approaches/);
      assert.match(frame, /View original decision/);
      assert.match(frame, /Revise rule/);
    }
    if (id === "crew-futures-recorded") {
      assert.match(frame, /Project rule/);
      assert.match(frame, /Example/);
      assert.match(frame, /Supersedes v1/);
    }
    if (id === "crew-futures-history") {
      assert.match(frame, /Delete permanently/);
      assert.match(frame, /Supersedes/);
      assert.match(frame, /Conflicting project rules/);
      assert.match(frame, /Unknown/);
    }
    if (id === "crew-futures-skills") {
      assert.match(frame, /Verified read/);
      assert.match(frame, /Unobserved/);
      assert.match(frame, /Unavailable/);
      assert.match(frame, /Check: Verified/);
      assert.match(frame, /Check: Unknown/);
    }
    if (id === "crew-futures-narrow") {
      assert.match(frame, /An earlier decision may be affected/);
      assert.match(frame, /Project rule/);
      assert.match(frame, /Example/);
      assert.match(frame, /Supersedes/);
    }
  }
  const toc = html.match(/<nav\b[^>]*\bclass="toc"[^>]*>([\s\S]*?)<\/nav>/)?.[1];
  assert.ok(toc, "Engineer Designs navigation is missing");
  check("Engineer Designs navigation", Array.from(toc.matchAll(/<a\b[^>]*\shref="#([^"]+)"/g), (m) => m[1]));
  const brief = read("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Crew Futures .*Pass 610$/m);
  check("BRIEF.md interaction rows", tableIds(brief));
  check("ids.txt", read("briefs/engineering-design-match/ids.txt").split(/\r?\n/).map((id) => id.trim()));

  const inventory = process.env.ORBYN_FUTURES_INVENTORY;
  if (inventory !== undefined) {
    check("App inventory rows", tableIds(fs.readFileSync(inventory, "utf8")));
  }
});

test("Crew Next-Gen Harness Pass 614 frame IDs match the gallery, navigation and design indexes", () => {
  const expected = [
    "crew-continuity-fallback",
    "crew-workspaces-takeover",
    "crew-reality-compare",
    "crew-return-briefing",
    "crew-feature-health",
  ];
  const read = (file) => fs.readFileSync(new URL(`../../${file}`, import.meta.url), "utf8");
  const check = (source, ids) => {
    const actual = ids.filter((id) => expected.includes(id));
    const missing = expected.filter((id) => !actual.includes(id));
    const duplicates = actual.filter((id, i) => actual.indexOf(id) !== i);
    assert.deepEqual({ missing, duplicates }, { missing: [], duplicates: [] }, source);
  };
  const tableIds = (text) => Array.from(text.matchAll(/^\s*\|[ \t]*`([^`]+)`[ \t]*\|/gm), (m) => m[1]);

  const html = read("artifacts/engineer-designs.html");
  const { sections } = extractSectionsWithBounds(html);
  check("Engineer Designs sections", sections.map(({ id }) => id));
  for (const { id, html: frame } of sections) {
    if (!expected.includes(id)) continue;
    assert.match(frame, /<p>Pass 614\b/, id);
    assert.match(frame, />Team</, id);
    assert.match(frame, />Activity</, id);
    assert.match(frame, />Inbox</, id);
    assert.match(frame, /ng-narrow/, id);
    if (id === "crew-continuity-fallback") {
      assert.match(frame, /Strict \(NoSilentModelSwap\)/);
      assert.match(frame, /Authorized fallback/);
      assert.match(frame, /PauseForOwner/);
      assert.match(frame, /Persisted hold reset/);
      assert.match(frame, />Resume</);
      assert.match(frame, />Abandon</);
    }
    if (id === "crew-workspaces-takeover") {
      assert.match(frame, />Read</);
      assert.match(frame, />Write</);
      assert.match(frame, />Deploy preview</);
      assert.match(frame, />Revoke</);
      assert.match(frame, />Take control</);
      assert.match(frame, />Release control</);
      assert.match(frame, /SecretGuard active/);
    }
    if (id === "crew-reality-compare") {
      assert.match(frame, /Base rev/);
      assert.match(frame, /Fixture/);
      assert.match(frame, /Hard gates/);
      assert.match(frame, /p95 latency/);
      assert.match(frame, /Peak memory/);
      assert.match(frame, /Migration/);
      assert.match(frame, /Offline/);
      assert.match(frame, /Accessibility/);
      assert.match(frame, /Security/);
      assert.match(frame, /No winner &middot; Inconclusive/);
      assert.doesNotMatch(frame, /AI recommended|Best pick|Auto-selected winner|AI preference/i);
    }
    if (id === "crew-return-briefing") {
      assert.match(frame, /Return Briefing/);
      assert.match(frame, /LLM-free/);
      assert.match(frame, /Verified outcomes/);
      assert.match(frame, /Unresolved blockers/);
      assert.match(frame, /Challenged decisions/);
      assert.match(frame, /Paused checkpoints/);
      assert.match(frame, /Discovered regressions/);
      assert.match(frame, /Routine chain paused/);
    }
    if (id === "crew-feature-health") {
      assert.match(frame, />Verified</);
      assert.match(frame, />At risk</);
      assert.match(frame, />Invalidated</);
      assert.match(frame, />Restored</);
      assert.match(frame, /Propose bounded repair/);
      assert.match(frame, /Pause watcher/);
      assert.match(frame, /Evidence preserved/);
    }
  }
  const toc = html.match(/<nav\b[^>]*\bclass="toc"[^>]*>([\s\S]*?)<\/nav>/)?.[1];
  assert.ok(toc, "Engineer Designs navigation is missing");
  check("Engineer Designs navigation", Array.from(toc.matchAll(/<a\b[^>]*\shref="#([^"]+)"/g), (m) => m[1]));
  const brief = read("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Crew Next-Gen Harness Surfaces .*Pass 614$/m);
  check("BRIEF.md interaction rows", tableIds(brief));
  check("ids.txt", read("briefs/engineering-design-match/ids.txt").split(/\r?\n/).map((id) => id.trim()));
});

test("Right sidebar streamlined pill tabs frame registers 8-tab launcher and empty state", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const id = "eng2-right-sidebar";
  const html = read("artifacts/engineer-designs.html");
  const brief = "briefs/engineering-design-match/";
  assert.equal(read(brief + "ids.txt").split(/\r?\n/).filter((line) => line === id).length, 1);
  assert.ok(read(brief + "BRIEF.md").includes("engineer-designs.html#" + id));
  assert.ok(html.includes('href="#' + id + '"'));

  const start = html.indexOf('<section id="' + id + '">');
  const end = html.indexOf("</section>", start);
  assert.ok(start >= 0 && end > start);
  const { frames } = parseArtifact(html.slice(start, end + "</section>".length), {
    product: "engineer",
    artifact: "engineer-designs",
  });
  const frame = frames.get(id);
  assert.ok(frame);

  // 3 panels present
  assert.match(frame, /520 px · Pill tab strip &amp; Changes/);
  assert.match(frame, /320 px · Narrow overflow &amp; launcher/);
  assert.match(frame, /380 px · Empty state/);

  // Launcher menu has 2 sections with the 8 streamlined built-in tabs + Open file… and none of the 6 removed tabs
  const launcher = frame.split('aria-label="Open a workspace tab"')[1].split("</div>\n      </div>")[0];
  for (const label of ["Primary", "Changes", "Open file…", "Terminal", "Browser", "Review", "Secondary", "Activity", "Tools", "Crew", "Devices"]) {
    assert.ok(launcher.includes(label), `launcher missing ${label}`);
  }
  for (const removed of ["Details", "Memory", "Side chat", "Linked threads", "Library", "Review gate"]) {
    assert.doesNotMatch(launcher, new RegExp(`>${removed}<`));
  }

  // Empty state has calm heading and 4 quick-open buttons
  const empty = frame.split('aria-label="Empty right sidebar"')[1];
  assert.match(empty, /Open a workspace tool[\s\S]*Changes[\s\S]*Terminal[\s\S]*Browser[\s\S]*Activity/);
});
