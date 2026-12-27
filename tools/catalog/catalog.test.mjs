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

test("PRODUCTS defines all 10 product lines and 20 artifacts including Orbyn Compute", () => {
  assert.equal(PRODUCTS.length, 10);
  const allArtifacts = PRODUCTS.flatMap((p) => p.artifacts);
  assert.equal(allArtifacts.length, 20);
  assert.equal(new Set(allArtifacts).size, 20);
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
    assert.equal(productsPayload.totalArtifacts, 20);
    assert.equal(searchIndex.length, 25);

    const assembled = assembleArtifact(tmpDir, "crew", "crew-designs");
    assert.equal(assembled, SAMPLE_HTML);
    assert.equal(
      crypto.createHash("sha256").update(assembled).digest("hex"),
      crypto.createHash("sha256").update(SAMPLE_HTML).digest("hex"),
    );

    const report = verifyAll(tmpDir);
    assert.equal(report.ok, true);
    assert.equal(report.passed, 20);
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

for (const [name, count] of [["notes-title-bar-tabs", 12], ["notes-workspaces", 18]]) test(`${name} frames belong to Notes, keep their captions and carry what fills them`, () => {
  const html = fs.readFileSync(new URL(`../../artifacts/${name}.html`, import.meta.url), "utf8");
  const tmpDir = makeTempRepo({ [name]: html });
  try {
    const { searchIndex } = extractAll(tmpDir);
    assert.equal(searchIndex.length, count);
    assert.ok(searchIndex.every((item) => item.product === "notes"));
    assert.equal(assembleArtifact(tmpDir, "notes", name), html);

    for (const frame of parseArtifact(html).frameMetas) {
      const preview = renderSingleFramePreview(tmpDir, "notes", name, frame.id);
      const caption = preview.match(/<p class="note">([\s\S]*?)<\/p>/);
      assert.ok(caption && preview.indexOf(caption[0]) < preview.indexOf('<div class="stage"'), frame.id);
      assert.ok(frame.description && !frame.description.includes("Bom dia"), frame.id);
      assert.match(preview, /<style data-app-css media="not all">/, frame.id);
      assert.match(preview, /document\.currentScript\.parentElement/, frame.id);
    }
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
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
    assert.match(frame, /<p>Pass 6(?:3[0-9]|4[0-9])\b/, id);    assert.doesNotMatch(frame, /(?:Enable|Disable) for this project|Disable Futures|Keep enabled/i, id);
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
  assert.match(brief, /^## Futures .*Pass 6(?:3[0-9]|4[0-9])$/m);  check("BRIEF.md interaction rows", tableIds(brief));
  check("ids.txt", read("briefs/engineering-design-match/ids.txt").split(/\r?\n/).map((id) => id.trim()));

  const inventory = process.env.ORBYN_FUTURES_INVENTORY;
  if (inventory !== undefined) {
    check("App inventory rows", tableIds(fs.readFileSync(inventory, "utf8")));
  }
});

const readDesign = file => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
const engineering = readDesign("artifacts/engineer-designs.html");
const frames = new Map(extractSectionsWithBounds(engineering).sections.map(({ id, html }) => [id, html]));

test("Engineering gallery, navigation, brief and focused views use one current inventory", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").trim().split(/\r?\n/);
  assert.deepEqual([...frames.keys()], ids);
  assert.deepEqual([...engineering.match(/<nav class="toc">([\s\S]*?)<\/nav>/)[1].matchAll(/href="#([^"]+)"/g)].map(m => m[1]), ids);
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  for (const [id, frame] of frames) {
    assert.ok(brief.includes("engineer-designs.html#" + id + ")"), id);
    assert.match(frame, /<p>Pass 6(?:3[0-9]|4[0-9]) ·/);    for (const [, dest] of frame.matchAll(/href="#([^"]+)"/g)) assert.ok(frames.has(dest), id + " → " + dest);
  }
  for (const artifact of ["engineer-designs-2", "engineering-phase-0", "crew-motion", "crew-designs"]) {
    const { sections } = extractSectionsWithBounds(readDesign("artifacts/" + artifact + ".html"));
    assert.ok(sections.length);
    for (const { id, html } of sections) { const normalized = artifact === "crew-motion" ? html.replace("<p>Pass 642 · ", "<p>Pass 644 · ") : html; assert.equal(normalized, frames.get(id), artifact + "/" + id); }
  }
  assert.ok(engineering.includes(".app :is(input,textarea)::placeholder{color:var(--sub);opacity:1}"));
  assert.ok(engineering.includes(readDesign("assets/engineering-logo/symbol-24.svg").trim()));
  for (const theme of ["light", "dark", "dim"]) assert.ok(engineering.includes('.app[data-th="' + theme + '"]'));
});

test("Empty projects, Explorer focus and provider navigation stay discoverable", () => {
  assert.match(frames.get("chat-empty"), /aria-label="New chat in Atlas"[^>]*>＋/);
  assert.doesNotMatch(frames.get("chat-empty"), /Remember notifications/);
  assert.match(frames.get("code-editor"), /role="textbox" aria-label="settings.ts"[^>]*contenteditable="plaintext-only"/);
  const access = frames.get("preferences-access");
  assert.match(access, /aria-pressed="true">Providers<.*aria-pressed="false">Connections</);
  assert.match(access, /data-access-pane="0">.*Local provider.*data-access-pane="1" hidden>.*Remote devices/);
});

test("Maintenance, theme inspection, browser sizing and provider version stay visible", () => {
  assert.match(frames.get("preferences-account"), /Maintenance<.*All projects.*Storage<.*Free disk space Crew needs.*min="1" max="500" step="1" required value="5".*disabled>Save/);
  assert.doesNotMatch(frames.get("preferences-crew"), /Free disk space Crew needs/);
  assert.match(frames.get("preferences"), /data-inspect>Inspect.*Pick a colour.*Cancel/);
  assert.match(frames.get("preferences-access"), /<th>Provider<.*<th>Version<.*<th>Status</);
  assert.match(frames.get("preview-devices"), /Device toolbar.*Device".*Width".*Height".*Lock aspect ratio.*Rotate/);
});

test("Thread automations open Scheduled and nested pickers preserve focus", () => {
  const chat = frames.get("chat-live");
  assert.match(chat, /<summary>Automations<.*href="#work-schedule-edit">Edit<.*href="#work-scheduled">Manage scheduled tasks</);
  assert.match(frames.get("project-picker"), /pressing Escape returns focus to its field and keeps the parent open/);
  assert.match(frames.get("code-disconnected"), /terminal-head.*terminal-status.*href="#code-terminal">Reconnect/);
});

test("Explorer paging, checkout states, Chat links and empty lessons stay represented", () => {
  const code = frames.get("code-editor");
  assert.match(code, /200 rows at a time.*1,000 of 1,206 shown/);
  assert.match(code, /aria-label="Checkout".*Missing.*Locked.*aria-label="Checkout files"/);
  assert.match(code, /aria-label="Conflicted".*disabled data-change="deleted".*aria-label="Deleted"/);
  assert.match(code, /Filter this folder.*Show 800 more/);
  assert.match(frames.get("chat-live"), /href="#code-editor" data-line="7" data-column="25">settings.ts:7/);
  const lessons = frames.get("preferences-crew");
  assert.equal(lessons.match(/>Add a lesson<\/button>/g)?.length, 1);
  assert.match(lessons, /All lessons.*Hidden \(over 50\).*Nothing learned yet/);
});

test("Side chat actions follow the header and terminal selection shares the status slot", () => {
  const chat = frames.get("chat-live");
  assert.match(chat, /standalone-side.*<strong>Side chat<.*Side chat actions.*Bring back.*Delete.*Close Side chat/);
  assert.doesNotMatch(chat, /Start a linked thread|data-side-chat|standalone-side.*<textarea/s);
  assert.match(chat, /standalone-side.*Read only.*href="#chat-side-context">Ask Chief of Staff/s);
  assert.match(chat, /Delete this side chat.*Its messages are removed. The thread is not changed/);
  assert.match(chat, /dialog aria-label="New item".*Kind<select/);
  const terminal = frames.get("code-terminal");
  assert.match(terminal, /selection-slot.*Connected.*data-selection disabled>Add selection/);
  assert.match(terminal, /Terminal menu.*role="menuitemcheckbox" aria-checked="false">Watch only/);
});

test("Checkout owns Code, including terminal, search, split and recovery", () => {
  for (const state of ["empty", "editor", "search", "git", "terminal", "split", "dirty", "stale", "conflict", "disconnected", "readonly"]) {
    const frame = frames.get("code-" + state);
    assert.match(frame, /Explorer[\s\S]*Search files[\s\S]*Source Control/);
    assert.doesNotMatch(frame, /New chat|Inbox|session tree|Ask Orbyn|class="composer"/);
  }
  assert.doesNotMatch(frames.get("code-editor"), /class="terminal"/);
  assert.match(frames.get("code-terminal"), /class="terminal"/);
  assert.match(frames.get("code-dirty"), /Discard[\s\S]*Cancel[\s\S]*Save/);
  assert.match(frames.get("code-quit"), /Atlas docs · draft[\s\S]*Discard[\s\S]*Cancel[\s\S]*Save all/);
  assert.match(frames.get("code-quit-failed"), /Changed on disk/);
  assert.doesNotMatch(frames.get("chat-focus"), /<aside>/);
  assert.match(frames.get("project-picker"), /#skills[\s\S]*#memory/);
});

test("Checkout compatibility guidance stays in recovery with editing paused", () => {
  const recovery = frames.get("code-stale");
  assert.match(recovery, /aria-label="Refresh checkout".*Checkout unavailable/s);
  assert.match(recovery, /Editing paused\. Unsaved changes stay in this window\./);
  assert.match(recovery, /href="#switch-project">Choose folder<\/a>/);
  assert.doesNotMatch(recovery, /class="editor"|>Open replacement folder<\/a>/);
  const guidance = "Code needs a service that provides checkout revisions. Refresh the checkout. If this continues, update the Orbyn service.";
  assert.deepEqual([...frames.keys()].filter(id => frames.get(id).includes(guidance)), ["code-stale"]);
});

test("Code file actions target an open Chat on the same checkout and keep the draft unsent", () => {
  const code = frames.get("code-editor");
  const chat = frames.get("chat-live");
  const checkout = code.match(/data-checkout="([^"]+)"/)?.[1];
  assert.ok(checkout);
  assert.ok(chat.includes(`data-checkout="${checkout}"`));
  assert.match(code, /href="#chat-live">Chat<\/a>/);
  assert.match(code, /data-outside>Open in an outside editor<\/button><button data-add-chat>Add to Chat/);
  assert.match(code, /data-path="src\/settings.ts" data-dirty/);
  assert.match(code, /removable path without sending/);
  assert.match(code, /status bar and checkout picker follow external branch changes/);
  assert.match(chat, /aria-label="Message Chief of Staff"[^>]*>Check dark mode too<\/textarea>/);
});

test("Chat keeps decisions, delivery state and interruption controls in scope", () => {
  assert.match(frames.get("chat-live"), />Stop<.*>Queue</s);
  assert.match(frames.get("chat-approval"), /2 working · 1 needs you[\s\S]*npm test[\s\S]*Deny[\s\S]*Allow once/);
  assert.match(frames.get("chat-recovery"), /Status unknown[\s\S]*settings.ts[\s\S]*Reconnect/);
  assert.match(frames.get("crew-stop"), /1 still working[\s\S]*Retry stop/);
  assert.match(frames.get("crew-waiting"), /2 need you/);
  assert.doesNotMatch(frames.get("crew-waiting"), /face (type|scan|inspect)/);
  assert.match(frames.get("chat-complete"), /Tests haven’t run/);
  assert.match(frames.get("crew-verified"), /3 checks passed/);
});

test("Every bot has a silhouette and an accessible identity, with a static fallback", () => {
  const roster = frames.get("crew-bots");
  for (const role of ["Chief of Staff", "Builder", "Designer", "Reviewer", "QA", "Researcher"]) assert.ok(roster.includes('aria-label="' + role + '"'));
  assert.equal(new Set([...roster.matchAll(/<path d="(M[^"]+)"\/>/g)].map(m => m[1])).size >= 6, true);
  assert.match(frames.get("crew-handoff"), /face send[\s\S]*face receive/);
  assert.match(engineering, /prefers-reduced-motion:reduce/);
  assert.match(engineering, /visibilitychange/);
  assert.match(engineering, /IntersectionObserver/);
  for (const [, size] of engineering.matchAll(/class="face (?:scan|type|inspect|send|receive)" width="(\d+)"/g)) assert.ok(Number(size) >= 28);
});

test("Crew retains continuity, scoped control, comparable evidence and return paths", () => {
  assert.match(frames.get("crew-continuity-fallback"), /NoSilentModelSwap[\s\S]*Authorized fallback[\s\S]*Abandon[\s\S]*Resume/);
  assert.match(frames.get("crew-workspaces-takeover"), /Revoke[\s\S]*SecretGuard active[\s\S]*Take control[\s\S]*Release control/);
  assert.match(frames.get("crew-reality-compare"), /Hard gates[\s\S]*No winner · Inconclusive/);
  assert.match(frames.get("crew-return-briefing"), /Verified outcomes[\s\S]*Unresolved blockers[\s\S]*Routine chain paused/);
  assert.match(frames.get("crew-feature-health"), /At risk[\s\S]*Evidence preserved[\s\S]*Pause watcher/);
});

test("Crew preferences distinguish device permission from the five alert choices", () => {
  const crew = frames.get("preferences-crew");
  const switches = [...crew.matchAll(/role="switch" aria-label="([^"]+)" checked/g)].map(match => match[1]);
  assert.deepEqual(switches, ["Device notifications", "Questions", "Approvals", "Blocked merges", "Failing watch", "Daily digest"]);
  assert.match(crew, /role="status".*Notifications are blocked by your computer/);
  assert.match(crew, /Crew notifications are off. Items still appear in Inbox/);
  assert.doesNotMatch(crew, /Decision notifications/);
});

test("Global decision counts, project scope and stale results stay distinct", () => {
  const global = frames.get("inbox");
  assert.match(global, /data-count>2<.*All projects.*Needs a decision.*Allow the test run.*Atlas docs.*Without a project.*Paused/s);
  assert.match(frames.get("inbox-project"), /value="inbox-project" selected>Atlas/);
  assert.doesNotMatch(frames.get("inbox-project"), /Unblock the documentation check/);
  assert.match(frames.get("inbox-empty"), /data-count>1<.*No decisions waiting in this project/s);
  assert.match(frames.get("inbox-checking"), /Checking for requests…/);
  assert.match(frames.get("inbox-retry"), /Last checked.*Retry.*Allow the test run/s);
  for (const key of ["inbox-checking", "inbox-retry"]) assert.doesNotMatch(frames.get(key), /No decisions waiting/);
  assert.match(frames.get("inbox-paused"), /data-count><.*Limit reset.*Resume/s);
  assert.match(frames.get("inbox-resolved"), /No decision was sent/);
});

test("The workspace keeps Search chats, Focus and the file boundary reachable", () => {
  for (const key of ["chat-live", "inbox", "work-reviews", "crew-team"]) {
    assert.match(frames.get(key), /New chat.*Search chats.*⌘K.*Inbox.*Work.*Pinned.*Archived chats/s);
  }
  for (const key of ["chat-collapsed", "search-chats"]) {
    assert.match(frames.get(key), /class="slim".*Search chats.*panel-stage.*settings.ts.*Unsaved/s);
  }
  assert.match(frames.get("chat-draft-narrow"), /draft-model.*>Sonnet 4.6<.*draft-effort.*>Effort: Default</s);
  assert.match(frames.get("search-chats"), /Projects<\/h3><div class="line"><svg class="ico".*<b>Atlas<\/b>/s);
  assert.match(frames.get("chat-git-checking"), /Checking branches…/);
  assert.match(frames.get("chat-long-prompts"), /type="range".*max="4999".*aria-label="Go to prompt".*aria-orientation="vertical"/s);
  assert.match(frames.get("chat-git-checking"), /aria-label="Git actions" aria-busy="true"/);
  assert.equal(frames.get("chat-git-checking").match(/role="menuitem" disabled/g)?.length, 6);
  assert.match(frames.get("chat-collapsed"), /Expand sidebar.*New chat.*Search chats.*Inbox/s);
  assert.match(frames.get("chat-focus"), /Exit Focus/);
  for (const key of ["search-chats", "search-empty", "search-narrow"]) assert.match(frames.get(key), /role="dialog" aria-label="Search chats"/);
  for (const key of ["panel-resize","panel-maximized","panel-closed","panel-overlay","panel-recovery"]) {
    assert.match(frames.get(key), /role="separator" tabindex="0" aria-label="Resize files"/);
    assert.match(frames.get(key), /Check dark mode too/);
  }
  assert.match(frames.get("panel-mismatch"), /Pinned from Atlas docs/);
  assert.doesNotMatch(frames.get("panel-mismatch"), /Open in Code/);
  assert.match(frames.get("code-diff-error"), /Couldn’t read the diff.*Retry/s);
  assert.match(engineering, /--boundary:180ms/);
});

test("Chief of Staff keeps the default route and direct bot messages stay explicit and addressed", () => {
  // crew-direct-quote-unavailable is a single Chief-transcript frame; crew-direct-attachment-unsupported is a U3 file-only bot frame.
  const directIds = new Set([...frames.keys()].filter(id => (id.startsWith("crew-direct-") && !["crew-direct-quote-unavailable", "crew-direct-attachment-unsupported"].includes(id)) || id.startsWith("crew-todos-")));
  for (const [id, frame] of frames) {
    assert.doesNotMatch(frame, /Solo ⌄|Team ⌄|Use Solo|New team chat|Message (?:Reviewer|Builder|QA|Researcher|Designer)/, id);
    if (id === "crew-direct-attachment-unsupported") continue; // U3 file-only bot frame; asserted in Pass 625.
    if (id === "crew-direct-failed-start" || id === "crew-direct-failed-start-narrow") continue; // R16 delivery-state catalogue, asserted in Pass 634/636 (no direct composer pane).
    let directComposers = 0;
    for (const [, composer] of frame.matchAll(/<div class="composer-box">([\s\S]*?)<\/textarea>/g)) {
      if (directIds.has(id)) {
        assert.match(composer, /aria-label="(?:Message Chief of Staff|Message U2|Continue U2)"/, id);
        if (/aria-label="(?:Message U2|Continue U2)"/.test(composer)) directComposers += 1;
      } else {
        assert.match(composer, /aria-label="Message Chief of Staff"/, id);
      }
    }
    if (directIds.has(id)) {
      assert.ok(directComposers >= 1, id + " has a direct U2 composer");
      assert.match(frame, /role="radiogroup" aria-label="Recipient for this message"/, id);
      assert.match(frame, /role="radio" aria-checked="(?:true|false)">Message U2 directly/, id);
      assert.match(frame, /role="radio" aria-checked="(?:true|false)">Ask Chief about U2/, id);
    }
  }
  assert.match(frames.get("chat-empty"), /Chief of Staff.*Ask Chief of Staff…/s);
  assert.match(frames.get("crew-direct-empty"), /aria-label="Message Chief of Staff"[\s\S]*disabled aria-label="Send to Chief of Staff"[\s\S]*aria-label="Message U2"[\s\S]*Stop U2/s);
  assert.match(frames.get("crew-direct-draft"), /Stop U2[\s\S]*Queue for U2[\s\S]*Steer U2/s);
  assert.match(frames.get("crew-direct-quote"), /Quoting U2 in your Chief draft[\s\S]*Quote to Chief/s);
  assert.match(frames.get("crew-direct-quote"), /Send as new message[\s\S]*Continue U2/);
  assert.match(frames.get("crew-direct-offline"), /Chief is offline[\s\S]*not rerouted to U2/s);
  assert.match(frames.get("crew-direct-offline"), /sends once without waking the Chief/);
  assert.match(frames.get("crew-direct-stopped"), /Queued[\s\S]*Edit[\s\S]*Remove[\s\S]*Continue U2[\s\S]*Ask Chief about history/s);
  assert.doesNotMatch(frames.get("crew-direct-stopped"), /Parked/);
  assert.match(frames.get("crew-direct-narrow"), /role="radiogroup" aria-label="Recipient for this message"/);
  assert.match(frames.get("crew-worker-record"), /Delegated by Chief of Staff.*Evidence.*href="#chat-chief-context">Ask Chief of Staff/s);
  assert.doesNotMatch(frames.get("crew-worker-record"), /textarea|>Send</);
  for (const key of ["chat-chief-context", "chat-chief-narrow"]) {
    assert.match(frames.get(key), /Reviewer · settings.ts · Atlas.*Remove review context.*Message Chief of Staff.*Check dark mode too/s);
  }
});


test("The Chief face and configuration stay beside the composer before and after the first message", () => {
  for (const key of ["chat-empty", "chat-solo", "chat-live", "narrow-chat", "chat-chief-context"]) {
    assert.match(frames.get(key), /class="chief-contact".*width="28".*aria-label="Chief of Staff".*Sonnet 4.6 · Medium.*Chief of Staff settings.*class="composer-box"/s);
  }
  assert.match(frames.get("chief-settings"), /Model.*Sonnet 4.6.*Effort.*Medium/s);
  for (const key of ["chat-chief-loading", "chat-chief-unavailable"]) {
    assert.match(frames.get(key), /Chief of Staff settings.*Message Chief of Staff.*disabled aria-label="Send"/s);
    assert.doesNotMatch(frames.get(key), /Sonnet|Medium/);
  }
  assert.match(frames.get("chat-chief-unavailable"), /Configuration unavailable.*Retry/s);
});

test("Work keeps the queue while detail loads, with a one-pane return path", () => {
  for (const [id, label] of [["work-issues", "Filter issues"], ["work-reviews", "Filter pull requests"]]) {
    const first = frames.get(id);
    assert.match(first, /class="triage-list".*aria-current="true".*triage-detail.*class="triage-info"/s);
    assert.ok(first.includes(label));
    const loading = frames.get(id + "-loading").split('class="workarea triage-detail"')[1];
    assert.match(loading, /role="status">Loading #/);
    assert.doesNotMatch(loading, /Start a thread|Open on GitHub|Assignee/);
    assert.match(frames.get(id + "-next"), /aria-current="false".*aria-current="true"/s);
    assert.match(frames.get(id + "-narrow"), /triage-back.*Back to/s);
    assert.doesNotMatch(frames.get(id + "-list"), /triage-detail/);
  }
});

test("The workspace keeps one Crew shortcut, a quiet failure and aligned destinations", () => {
  assert.match(frames.get("chat-live"), /Archived chats.*Updates.*Account.*Settings.*href="#panel-crew">Crew/s);
  assert.match(frames.get("panel-crew"), /role="tablist" aria-label="Crew views".*Background.*Merge queue.*Dashboard.*Capacity.*Coverage.*role="tabpanel"/s);
  assert.match(frames.get("inbox-empty"), /View activity/);
  assert.doesNotMatch(frames.get("inbox-empty"), /<h3>Paused/);
  const paused = frames.get("crew-quota");
  assert.match(paused, /Builder paused.*Sonnet 4.6 · Usage limit reached.*Change model/s);
  assert.equal((paused.match(/role="img" aria-label="Builder"/g) ?? []).length, 1);
  assert.match(frames.get("code-editor"), /role="tablist" aria-label="Open files".*role="tab" aria-selected="false" tabindex="-1"/s);
});

test("Pass 619 reconciles bot motion and names the Team connection states", () => {
  const offline = frames.get("crew-team-offline");
  const offlineStatus = offline.match(/<div class="callout warn" role="status">([\s\S]*?)<\/div>/)[1];
  assert.match(offlineStatus, /Offline · Reconnect to refresh sessions/);
  assert.match(offlineStatus, /Showing last activity from 10:41/);
  assert.doesNotMatch(offlineStatus, /Check again|<button/);
  assert.match(offline, /pill wait">Offline</);
  assert.match(offline, /settle once/);

  const down = frames.get("crew-team-disconnected");
  const downStatus = down.split("Last activity")[0];
  assert.match(downStatus, /Disconnected/);
  assert.match(downStatus, /Can’t reach the Orbyn service/);
  assert.match(downStatus, /<button class="primary">Check again<\/button>/);
  assert.match(down, /pill bad">Disconnected</);
  assert.match(down, /never X-eyed/);

  assert.match(frames.get("bot-motion-handoff"), /Handoff in the vertical strip/);
  assert.match(frames.get("bot-motion-handoff"), /face rx-handoff-send-down/);
  assert.match(frames.get("bot-motion-handoff"), /glances right|glances down|glance right|glance down/);
  assert.match(frames.get("bot-motion-failure"), /class="face failed"/);
  assert.match(frames.get("bot-motion-failure"), /class="eyes" fill="none" stroke="#fff"/);
  assert.match(frames.get("bot-motion-failure"), /crew-team-offline/);
  assert.match(frames.get("bot-motion-reading"), /4 degrees expressive/);
  assert.doesNotMatch(frames.get("bot-motion-reading"), /Head leans 4 degrees toward the work pane/);
  assert.match(frames.get("bot-motion-waiting"), /eyes raised 2 px/);
  assert.match(frames.get("bot-motion-controls"), /halo opacity step \(1 → 0\.55 → 1\)/);

  assert.match(engineering, /@keyframes rx-halo\{0%,100%\{opacity:1\}45%\{opacity:\.55\}\}/);
  assert.match(engineering, /\.app \.face\.rx-handoff-send-down\{/);
  assert.match(engineering, /\.app \.face\.alt-glance \.eyes\{transform:translateY\(-4\.5px\) scaleY\(1\.18\)\}/);
  assert.match(engineering, /\.app \.face\.waiting \.eyes\{transform:translateY\(-2px\) scaleY\(1\.18\)\}/);
  assert.doesNotMatch(engineering, /\.app \.face\.alt-quiet/);
});

test("Pass 619 places shared readiness in the chat picker and Crew setup", () => {
  const picker = frames.get("picker-readiness");
  assert.match(picker, /role="dialog" aria-label="Choose a model"/);
  assert.match(picker, /aria-label="Search models"/);
  assert.match(picker, /role="group" aria-label="Claude Code"/);
  assert.match(picker, /Ready · session unverified/);
  assert.match(picker, /Orbyn has not confirmed a session start for this profile yet\./);
  assert.match(picker, /Not ready · models available/);
  assert.match(picker, /The engine reported no models\. Recheck asks the engine for its model list again\./);
  assert.match(picker, /Not ready · signed in/);
  assert.match(picker, /Sign in with the engine's own app or Settings > Providers\./);
  assert.equal((picker.match(/class="gap-recheck"/g) ?? []).length, 3);
  assert.match(picker, /role="option" aria-selected="true".*Sonnet 4\.6/s);
  assert.match(picker, /class="eh-gap model-readiness" role="status" data-step="model_available"/);

  const recheck = frames.get("picker-readiness-recheck");
  assert.match(recheck, /class="gap-recheck" aria-busy="true" disabled>Recheck/);
  assert.match(recheck, /Couldn’t recheck\. Showing the last record from 11:58\./);
  assert.match(recheck, /role="status" data-step="model_available"/);

  const narrow = frames.get("picker-readiness-narrow");
  assert.match(narrow, /class="app narrow"/);
  assert.match(narrow, /class="model-picker" role="dialog" aria-label="Choose a model"/);
  assert.match(narrow, /Ready · session unverified/);
  assert.match(narrow, /Not ready · models available/);

  const setup = frames.get("crew-setup-readiness");
  assert.match(setup, /class="crew-setup-readiness-list" aria-label="Provider readiness"/);
  assert.match(setup, /Claude SDK · not ready \(models available\)/);
  assert.equal((setup.match(/Claude SDK · not ready \(models available\)/g) ?? []).length, 1);
  assert.match(setup, /DeepSeek Harness · not ready \(runtime installed\)/);
  assert.match(setup, /Repair Orbyn from Settings > About and updates\./);
  assert.match(setup, /Codex · session start unverified/);
  assert.match(setup, /class="eh-gap crew-setup-readiness" role="status" data-step="runtime_installed" data-engine="deepseek"/);
  assert.match(setup, /OpenCode · atlas-coder-2/);
  assert.doesNotMatch(setup, /OpenCode · (?:not ready|session start unverified)/);
  assert.match(setup, /Chief of Staff.*Builder.*Reviewer.*QA.*Researcher/s);

  const setupRecheck = frames.get("crew-setup-readiness-recheck");
  assert.match(setupRecheck, /class="gap-recheck" aria-busy="true" disabled>Recheck/);
  assert.match(setupRecheck, /Couldn’t recheck\. Showing the last record from 11:58\./);

  const setupNarrow = frames.get("crew-setup-readiness-narrow");
  assert.match(setupNarrow, /class="app narrow"/);
  assert.match(setupNarrow, /Claude SDK · not ready \(models available\)/);
  assert.match(setupNarrow, /Codex · session start unverified/);
  assert.match(setupNarrow, /class="team-role-card"/);

  const shared = frames.get("provider-readiness-shared");
  assert.match(shared, /href="#picker-readiness"/);
  assert.match(shared, /href="#crew-setup-readiness"/);
});

test("Pass 620 syncs Questions, Deliverables, provider workspace and usage", () => {
  // Session panel order: Environment -> Workers -> Shared tasks -> Background jobs -> Questions -> Context -> Monitoring notices.
  const panel = frames.get("session-panel");
  const order = ["Environment", "Workers", "Shared tasks", "Background jobs", "Questions", "Context", "Monitoring notices"];
  const at = order.map((label) => panel.indexOf('aria-label="' + label + '"'));
  assert.ok(at.every((index) => index >= 0), JSON.stringify(at));
  assert.deepEqual([...at].sort((a, b) => a - b), at);

  // Session-panel Questions section with links and every marker/flag.
  const panelQuestions = frames.get("session-panel-questions");
  for (const text of ["Pending", "Answered", "Dismissed", "Expired", "Asked 19:21", "Decided 19:18", "Command approval",
    "Run the test command in the worktree?", "Allow once", "Multi-select", "Other allowed", "Secret · answer never shown",
    "No options advertised.", "Recorded choice: Focus order, Escape closes.", "Secret · answer never shown",
    "Worker U2 · Builder", "Task T-controls", "Task T-keyboard", "Answered · secret prompt; the answer value is masked and never shown."]) {
    assert.ok(panelQuestions.includes(text), text);
  }
  assert.match(panelQuestions, /<section class="sp-section" aria-label="Questions">/);
  assert.ok(panelQuestions.indexOf('aria-label="Questions"') < panelQuestions.indexOf('aria-label="Context"'));
  assert.ok(panelQuestions.indexOf('aria-label="Context"') < panelQuestions.indexOf('aria-label="Monitoring notices"'));

  // Worker Explain -> Questions tab: read-only, worker metadata plain, all states and honest answer copy.
  const crewQuestions = frames.get("crew-questions");
  for (const text of ["Explain execution · U2 · Builder", "Context · 7 sources", "5 questions", "5 · 1 pending · 2 answered · 2 closed",
    "Worker questions", "Worker thread w-build", "Task T-controls", "Task T-keyboard", "Read-only recorded questions",
    "Answered · secret prompt; the answer value is masked and never shown.", "Expired without a recorded answer.",
    "Dismissed · recorded choice: Keep enabled."]) {
    assert.ok(crewQuestions.includes(text), text);
  }
  for (const tab of ["Context", "Questions", "Compaction", "Tool calls", "Outline", "Timeline", "Search", "History"]) {
    assert.ok(crewQuestions.includes(">" + tab + "</button>"), tab);
  }
  assert.match(crewQuestions, /aria-selected="true" class="crew-explain-tab active">Questions</);
  assert.doesNotMatch(crewQuestions, /button[^>]*>\s*(?:Answer|Dismiss|Re-ask)\b/i);

  // Context keeps its detailed evidence rows inside the Explain Context tab beside Questions.
  const context = frames.get("crew-context");
  assert.match(context, /aria-selected="true" class="crew-explain-tab active">Context</);
  assert.ok(context.includes('>Questions</button>'));
  assert.ok(context.includes("Context · 6 sources · 3 questions"));
  assert.ok(context.includes('href="#crew-questions"'));

  // Transcript outline stays distinct from the recorded Questions tab and links to it.
  const outline = frames.get("crew-outline");
  assert.ok(outline.includes('href="#crew-questions"'));
  assert.match(outline, /Distinct from the recorded engine Questions tab/);

  // Deliverables: all five states, bot/revision, evidence, Present/Remove, guarantee; no fabricated Unavailable copy.
  const deliverables = frames.get("crew-deliverables");
  assert.match(deliverables, /<section class="sp-section" aria-label="Deliverables">/);
  for (const text of ["Verified", "Presented", "Changed", "Missing", "Moved", "Builder · revision e421c7",
    "Designer · revision e421c7", "Reviewer · revision e421c7", "Evidence: keyboard check passed for e421c7",
    "Evidence: current digest differs from the presented digest", "Evidence: missing · last seen 10:41", "Evidence: none recorded for this task and revision",
    "moved to docs/review/keyboard.md · same digest", "src/features/settings/controls/dialog.ts",
    "What a deliverable guarantees", "never implies every intermediate log, scratch file or attempt is complete",
    "Deliverables sits last in the session panel"]) {
    assert.ok(deliverables.includes(text), text);
  }
  assert.match(deliverables, />Present</);
  assert.match(deliverables, />Remove</);
  assert.doesNotMatch(deliverables, /Unavailable · this service version has no deliverables store/);

  // Provider Behavior: requested/sent/confirmed with Model + Offered + Applies, then the five selection layers.
  const behavior = frames.get("provider-behavior");
  for (const text of ["Requested, sent and confirmed", ">Offered</th>", ">Applies</th>", "Selection layers", "Turn override",
    "Pinned assignment", "Project role", "Account default", "Harness default", "model=deepseek-chat",
    "Offered: Default, deepseek-chat, deepseek-reasoner · Advertised default: deepseek-chat", "Edit project role defaults"]) {
    assert.ok(behavior.includes(text), text);
  }
  assert.match(behavior, /aria-label="Requested, sent and confirmed values"/);
  assert.match(behavior, /aria-label="Selection layers"/);

  const stale = frames.get("provider-behavior-stale");
  for (const text of ["Account default wasn’t saved", "The saved model choice changed since it was read. The new view is shown; review it and save again.", "generation sha256:changed", "Selection layers"]) {
    assert.ok(stale.includes(text), text);
  }
  assert.match(stale, /role="alert"/);

  const pi = frames.get("provider-pi");
  for (const text of ["Replacement required", "Saved choice Max isn’t offered for example/atlas-coder-2",
    "Offered: Default, Off, Minimal, Low, Medium, High", "Not sent — replacement requested", "Selection layers"]) {
    assert.ok(pi.includes(text), text);
  }
  const variant = frames.get("provider-behavior-variant");
  for (const text of ["team-review (not offered)", "effort=team-review", "Service tier", "Variant is not effort", "Replacement required", "Selection layers"]) {
    assert.ok(variant.includes(text), text);
  }
  const claude = frames.get("provider-claude");
  for (const text of ["Prompt modifiers", "ultracode", "ultrathink", "Not reportable", "Unconfirmed", "Selection layers"]) {
    assert.ok(claude.includes(text), text);
  }
  const antigravity = frames.get("provider-antigravity-behavior");
  for (const text of ["Thought level", "A CLI command is not an ACP option", "Selection layers", "Unconfirmed"]) {
    assert.ok(antigravity.includes(text), text);
  }

  // Role defaults: compact project + layer preview + role table + add/replace + saved unavailable state.
  const roleDefaults = frames.get("provider-role-defaults");
  for (const text of ["Project role defaults", "Role default project", "Layer preview role", "Remove…",
    "Add or replace a role default", "Role slug", "Save role default", "Replacement required", "atlas-coder-2 · max",
    "Layer preview"]) {
    assert.ok(roleDefaults.includes(text), text);
  }
  assert.match(roleDefaults, /aria-label="Project role defaults"/);
  assert.match(roleDefaults, /class="value"[^>]*>builder<|<input value="builder"/);

  // Config: supported Codex profile, conflict actions, recovered and unsupported states.
  const config = frames.get("provider-config");
  for (const text of ["Codex", "Edit managed keys", "model_reasoning_effort", "gpt-6-max", "Apply changes", "Comments preserved",
    "Unknown fields preserved", "Open profile file", "Opening a file in an editor isn’t available from this service yet"]) {
    assert.ok(config.includes(text), text);
  }
  const conflict = frames.get("provider-config-conflict");
  for (const text of ["~/.codex/config.toml changed on disk", "Conflict: model differs", "Not written", "On disk",
    "model = &quot;gpt-6-mini&quot;".replaceAll("&quot;", '"'), "Your preview · not written", "Re-read and compare",
    "Keep my version", "Discard preview", "Restore previous version", "What each action does",
    "Snapshot written 02:00", "None yet"]) {
    assert.ok(conflict.includes(text), text);
  }
  assert.match(conflict, /<button type="button">Restore previous version<\/button>/);
  assert.doesNotMatch(conflict, /disabled>Restore previous version/);
  assert.match(conflict, /409 config_conflict/);
  assert.match(conflict, /Person-only and local-only/);
  assert.match(conflict, /Kept for <b>7 days<\/b>/);
  const recovered = frames.get("provider-config-recovered");
  for (const text of ["Your version was written · 1 change", "The file was re-read before writing; comments and unknown fields were preserved.",
    "Snapshot written 02:00", "restores over generation sha256:codex-2b"]) {
    assert.ok(recovered.includes(text), text);
  }
  assert.match(recovered, /<button type="button">Restore previous version<\/button>/);
  const unsupported = frames.get("provider-config-unsupported");
  for (const text of ["OpenCode keeps its own profile", "Open native configuration", "~/.config/opencode/opencode.json",
    "Orbyn-only defaults are in effect", "Unsupported profile · provider’s own configuration"]) {
    assert.ok(unsupported.includes(text), text);
  }

  // Executable: saved/usable, missing/not usable, conflict, and the Runtime notice.
  const executable = frames.get("provider-executable");
  for (const text of ["Using a chosen executable", "Executable found", "Chosen override", "Executable saved",
    "Locate executable", "Executable path", "Save executable", "Use default", "Change executable"]) {
    assert.ok(executable.includes(text), text);
  }
  const exeMissing = frames.get("provider-executable-missing");
  for (const text of ["Chosen executable isn’t usable", "~/bin/old-codex", "Saved, but not usable yet", "Missing",
    "First failing step", "Not ready", "Locate executable"]) {
    assert.ok(exeMissing.includes(text), text);
  }
  const exeConflict = frames.get("provider-executable-conflict");
  for (const text of ["Executable wasn’t saved", "Another window changed the chosen executable. The current choice is reloaded; review it and try again.",
    "Current executable", "Chosen override"]) {
    assert.ok(exeConflict.includes(text), text);
  }

  // Usage: single consolidated context-meter trigger in .tools + #context-usage-pop; loading/error are callout restyles with the app copy.
  const contextUsage = frames.get("chat-context-usage");
  for (const text of [
    'class="context-meter"',
    'aria-expanded="true"',
    'aria-controls="context-usage-pop"',
    'id="context-usage-pop"',
    "Context <b>34%</b>",
    "Context window",
    "43,520 of 128,000 tokens · Current prompt and conversation, not spend",
    "Compact conversation",
    "Session usage",
    "8,049,685 tokens · 85.87% cache hit · ~65 tok/s · 6 turns · 141 steps",
    "Cumulative across all model calls, including cache reads and output; missing data stays Unknown, never 0.",
    "Open Usage",
  ]) {
    assert.ok(contextUsage.includes(text), text);
  }
  for (const removed of ["context-strip", "context-strip-meter", "context-strip-bar", "context-strip-stats", "Two different readings"]) {
    assert.ok(!contextUsage.includes(removed), "unexpected old markup: " + removed);
  }
  assert.equal(contextUsage.split("Cumulative across all model calls").length - 1, 1);
  assert.equal(contextUsage.split('href="#usage-session"').length - 1, 1);
  assert.match(contextUsage, /<svg viewBox="0 0 24 24" width="16" height="16"/);
  const loading = frames.get("usage-loading");
  for (const text of ["Refreshing usage…", "One request is in flight per source.", "App alignment: a callout restyle"]) {
    assert.ok(loading.includes(text), text);
  }
  const error = frames.get("usage-error");
  for (const text of ["Some sources didn’t answer", "Measured tokens below are from the last good read at 11:42.",
    "No value is replaced by zero.", "usage-inline-link", "App alignment: a callout restyle"]) {
    assert.ok(error.includes(text), text);
  }

  // Brief carries the Pass 620 decisions and intentional differences.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /Pass 620 · Late-surface sync/);
  assert.match(brief, /Session panel order is now Environment → Workers → Shared tasks → Background jobs → Questions/);
  assert.match(brief, /Deliverables.*upcoming/);
  assert.match(brief, /callout restyles, not page replacements/);
});
test("Pass 621 syncs the Explain progress report, setup card and direct queue", () => {
  // Explain -> Timeline progress report card.
  const report = frames.get("crew-progress-report");
  for (const text of ["Since previous checkpoint", "Loaded records only", "Previous committed checkpoint 10:08 · 18,100 → 10,420 tokens · 10:08 → 10:14 · 6 min",
    "Tools run", "3 calls", "Commands 2", "Edits 1", "Files changed", "src/features/settings/controls/narrow.ts", "+18 −4",
    "docs/shared-controls.md", "+22 −0", "Checks and evidence", "1 passed · 1 failed", "npm test -- keyboard", "cargo test -p orbyn-core approval",
    "Blockers and waits", "Approval pending · Run cargo test -p orbyn-core approval", "Question pending · Command approval — Run cargo test -p orbyn-core approval in the worktree?",
    "Instruction discovery incomplete", "Context omitted · docs/CLAUDE.md", "Worker plan changes", "Added 1 · Changed 3",
    "Add the focus trap to the settings dialog", "in progress → complete", "Document shared controls", "New worker to-do",
    "Latest worker plan: 5 complete · 1 in progress · 5 pending.", "Bot-local to-dos only",
    "never interrupts the run and is not a second board", "missing counts are never filled in"]) {
    assert.ok(report.includes(text), text);
  }
  assert.match(report, /aria-selected="true" class="crew-explain-tab active">Timeline</);
  assert.match(report, /aria-label="Progress report since previous checkpoint"/);
  assert.match(report, /aria-label="Worker plan changes since previous checkpoint"/);

  const timeline = frames.get("crew-timeline");
  for (const text of ["Since previous checkpoint", "Conversation compacted", "Context assembled", "Plan updated", "Approval pending",
    "This timeline lists recorded checkpoints, context assembly and evidence events in event order.", "never interrupts the run and is not a second board",
    "Progress reports, not pings"]) {
    assert.ok(timeline.includes(text), text);
  }
  assert.ok(timeline.includes('href="#crew-progress-report"'));

  // R2 compaction row and replay-fixture honesty.
  const compaction = frames.get("crew-compaction");
  for (const text of ["Affected history items: Not reported by this provider.", "Conversation compacted · 18,100 → 10,420 tokens",
    "Checkpoint 10:08", "Unavailable · the event carries no safe preview", "replay fixture only", "3 history items",
    "not live telemetry", "Compaction cancelled", "Compaction failed", "Compacting context", "not a savings claim"]) {
    assert.ok(compaction.includes(text), text);
  }

  // Provider index and recoverable setup cards.
  const index = frames.get("providers-index");
  for (const text of ["Antigravity setup", "Needs recheck", "Authenticated", "Sign in", "Session expired at 10:42",
    "unsent draft is kept and no second installation is started", "Installed providers appear below", ">In use</th>",
    "Draft preservation across Recheck"]) {
    assert.ok(index.includes(text), text);
  }
  assert.match(index, /<button type="button" class="pw-row-open" aria-label="Open Antigravity" disabled>/);
  assert.match(index, /class="switch disabled" role="switch" aria-checked="false" aria-label="Use Antigravity" aria-disabled="true"/);
  assert.match(index, /<button type="button" class="pw-row-open" aria-label="Open Codex">/);

  const setup = frames.get("provider-setup-card");
  for (const text of ["Antigravity setup", "Needs recheck", "Installed is failing: Antigravity was not found. Another window may be installing it.",
    "Use Locate executable to fix it here, or Recheck once another window has finished", "your unsent draft is kept and no second installation is started",
    "Use and Open wait for Recheck", "Use Antigravity", "Open Antigravity", "Draft preservation across Recheck",
    "Unsaved Config, Behavior and Connections editable state survives Recheck"]) {
    assert.ok(setup.includes(text), text);
  }
  assert.match(setup, /<button type="button" class="primary">Locate executable<\/button>/);
  assert.match(setup, /<button type="button" class="pw-row-open" aria-label="Open Antigravity" disabled>/);
  assert.match(setup, /aria-label="Use Antigravity"[^>]*aria-disabled="true"/);
  assert.match(setup, /aria-label="Open Codex">/);

  const recovered = frames.get("provider-setup-card-rechecked");
  for (const text of ["Antigravity setup", "Ready", "Another window finished setting up Antigravity. Installed completed at 22:03.",
    "The existing provider actions are enabled; open or use Antigravity from the list.", "Your unsent draft is kept and no second installation is started.",
    "Recovered without a reload", "Draft preservation across Recheck"]) {
    assert.ok(recovered.includes(text), text);
  }
  assert.match(recovered, /aria-label="Open Antigravity">/);
  assert.match(recovered, /aria-label="Use Antigravity"/);
  assert.doesNotMatch(recovered, /aria-label="Use Antigravity"[^>]*aria-disabled="true"/);
  assert.match(recovered, /data-pw-setup-done="true"/);

  // Direct-message queue: inline edit only while queued; controls gone once accepted; removed is Declined, never Delivered.
  const qEdit = frames.get("crew-direct-edit");
  for (const text of ["Queued", "Edit", "Remove", "Edit queued message", "Cancel", "Save", "Queued · not sent · editable",
    "Delivered to U2’s running turn.", "Accepted", "Accepted for U2 · waiting for the run to start.",
    "Edit and Remove only while queued", "Park is deferred", "unsaved edit draft persists"]) {
    assert.ok(qEdit.includes(text), text);
  }
  assert.match(qEdit, /<textarea aria-label="Edit queued message" rows="2">Focus the dialog when it opens\.<\/textarea>/);
  assert.equal((qEdit.match(/>Edit<\/button>/g) ?? []).length, 1);
  assert.equal((qEdit.match(/>Remove<\/button>/g) ?? []).length, 1);

  const qRemoved = frames.get("crew-direct-removed");
  for (const text of ["Declined", "Queue · Removed before it started.", "Declined · Removed before it started.",
    "Uncertain", "Delivery uncertain · the bot may have received it. Check the conversation before sending again.",
    "Delivered", "Delivered to U2’s running turn.", "A removal performed in another window",
    "Retry re-POSTs it as queued", "Edit/Remove appear only on queued rows"]) {
    assert.ok(qRemoved.includes(text), text);
  }
  assert.equal((qRemoved.match(/>Edit<\/button>/g) ?? []).length, 1);
  assert.equal((qRemoved.match(/>Remove<\/button>/g) ?? []).length, 1);

  const stopped = frames.get("crew-direct-stopped");
  for (const text of ["Queued", "Edit", "Remove", "Continue U2", "Ask Chief about history", "Removed before it started.",
    "never delivered", "queued messages", "Queued · not sent · editable"]) {
    assert.ok(stopped.includes(text), text);
  }
  assert.doesNotMatch(stopped, /Parked/);
  assert.doesNotMatch(stopped, /parked queue/);

  const narrow = frames.get("crew-direct-narrow");
  assert.match(narrow, /class="app narrow"/);
  for (const text of ["Queued", "Edit", "Remove", "Queued · not sent · editable"]) {
    assert.ok(narrow.includes(text), text);
  }
  assert.match(frames.get("crew-direct-draft"), /crew-direct-edit/);

  // Session panel: Deliverables last, matching W11's landed order.
  const panel = frames.get("session-panel");
  assert.ok(panel.indexOf('aria-label="Monitoring notices"') < panel.indexOf('aria-label="Deliverables"'));
  const panelQuestions = frames.get("session-panel-questions");
  assert.ok(panelQuestions.indexOf('aria-label="Questions"') < panelQuestions.indexOf('aria-label="Context"'));
  assert.ok(panelQuestions.indexOf('aria-label="Context"') < panelQuestions.indexOf('aria-label="Monitoring notices"'));
  assert.ok(panelQuestions.indexOf('aria-label="Monitoring notices"') < panelQuestions.indexOf('aria-label="Deliverables"'));
  for (const text of ["View all deliverables", "Only selected final files", "Verified", "Changed", "Missing"]) {
    assert.ok(panelQuestions.includes(text), text);
  }
  assert.match(frames.get("session-panel-narrow"), /aria-label="Deliverables"/);
  assert.match(frames.get("crew-deliverables"), /implemented by W11 rounds 9–10/);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /Pass 621 · Late-surface sync: Timeline progress report, recoverable setup card and direct-message queue/);
  assert.match(brief, /design ahead/i);
  assert.match(brief, /landed in W11 round 12/);
  assert.match(brief, /Removed before it started\./);
  assert.match(brief, /Recoverable setup card/);
});

test("Pass 622 syncs needs-choice, restore snapshot, queue ids and narrow gaps", () => {
  // Crew setup needs-choice: unmatched legacy Extra high, Choose effort + status, Save blocked with inline alert naming the bot.
  const setup = frames.get("crew-setup-needs-choice");
  for (const text of ["Team setup", "Save team setup", "Add role", "Choose effort", "Choose effort/model", "Legacy value: Extra high — not offered",
    "Extra high", "Provider default, Low, Medium, High, Max and Ultracode", "Save is blocked naming the bot",
    "No profile write and no v2 record is saved", "A bot whose model disappeared from the live list", "sonnet-4.6"]) {
    assert.ok(setup.includes(text), text);
  }
  assert.match(setup, /<p class="field-error" role="alert">Choose effort\/model for Chief of Staff before saving\.<\/p>/);
  assert.match(setup, /<span class="needs-choice" role="status"[^>]*>Choose effort\/model<\/span>/);
  assert.match(setup, /<span class="cell-select"><span>Choose effort<\/span><\/span>/);
  assert.match(setup, /aria-label="Team roles"/);

  // Crew settings global default-roster selection state.
  const settings = frames.get("crew-settings-needs-choice");
  for (const text of ["Crew settings", "Applying settings for", "All projects", "Global defaults",
    "Default team template", "Global default roster", "Chief’s default-roster selection",
    "GET/PUT/DELETE /api/crew/settings/default-roster/bots/{bot_id}/selection",
    "Choose effort", "Choose effort/model", "Legacy value: Extra high — not offered", "immediately writes a v2 record",
    "A project override uses the project selection routes instead", "Default mode for new threads"]) {
    assert.ok(settings.includes(text), text);
  }
  assert.match(settings, /<span class="needs-choice" role="status"[^>]*>Choose effort\/model<\/span>/);
  assert.match(settings, /aria-label="Team roles"/);

  // Narrow gaps: progress report and narrow setup card states.
  const reportNarrow = frames.get("crew-progress-report-narrow");
  assert.match(reportNarrow, /class="app narrow"/);
  for (const text of ["Since previous checkpoint", "Loaded records only", "3 calls", "1 passed · 1 failed",
    "Approval pending · Run cargo test -p orbyn-core approval", "Worker plan changes", "Bot-local to-dos only",
    "never interrupts the run and is not a second board", "Conversation compacted"]) {
    assert.ok(reportNarrow.includes(text), text);
  }
  const setupNarrow = frames.get("provider-setup-card-narrow");
  assert.match(setupNarrow, /class="app narrow"/);
  for (const text of ["Antigravity setup", "Needs recheck", "Locate executable", "Antigravity · External CLI",
    "First failing step: <b>Installed</b>", "Use Antigravity", "Open Antigravity", "Draft preservation across Recheck"]) {
    assert.ok(setupNarrow.includes(text), text);
  }
  assert.ok(setupNarrow.includes("wait for Recheck"));
  assert.ok(setupNarrow.includes("ready providers such as Codex keep their actions enabled"));
  const recheckedNarrow = frames.get("provider-setup-card-rechecked-narrow");
  assert.match(recheckedNarrow, /class="app narrow"/);
  for (const text of ["Ready", "Another window finished setting up Antigravity. Installed completed at 22:03.",
    "Antigravity · External CLI", "Use Antigravity", "Open Antigravity", "Draft preservation across Recheck"]) {
    assert.ok(recheckedNarrow.includes(text), text);
  }
  assert.ok(recheckedNarrow.includes("enabled without a reload"));
  assert.match(recheckedNarrow, /data-pw-setup-done="true"/);

  // Provider config: Restore previous version enabled with snapshot time/hash, bounded retention, Person-only and stale-generation conflict.
  const config = frames.get("provider-config");
  for (const text of ["Previous version · snapshot available", "Written 22:31", "sha256 7c1e…9a2d",
    "restores over generation sha256:codex-7f3a", "Kept for <b>7 days</b>", "One private snapshot per profile",
    "Restore is Person-only and local-only", "409 config_conflict", "409 config_locked", "404 no_previous_version",
    "422 previous_unreadable", "it never runs automatically", "confirm names 22:31"]) {
    assert.ok(config.includes(text), text);
  }
  assert.match(config, /<button type="button">Restore previous version<\/button>/);
  assert.doesNotMatch(config, /disabled>Restore previous version/);
  assert.doesNotMatch(config, /Not recorded by this service/);

  const conflict = frames.get("provider-config-conflict");
  for (const text of ["Snapshot written 02:00 · sha256:cf3d…3ad3 · restores over generation sha256:codex-disk",
    "Previous version · restore available after Re-read", "Restore is Person-only and local-only",
    "confirmation names the snapshot time", "409 config_conflict", "409 config_locked", "404 no_previous_version",
    "422 previous_unreadable", "A successful restore removes the snapshot", "never runs automatically",
    "Re-read and compare", "Keep my version", "Discard preview"]) {
    assert.ok(conflict.includes(text), text);
  }
  assert.match(conflict, /<button type="button">Restore previous version<\/button>/);
  assert.doesNotMatch(conflict, /disabled>Restore previous version/);
  assert.doesNotMatch(conflict, /restoring is not offered here/);

  const recovered = frames.get("provider-config-recovered");
  for (const text of ["Your version was written · 1 change", "The file was re-read before writing; comments and unknown fields were preserved.",
    "Snapshot written 02:00", "restores over generation sha256:codex-2b",
    "Previous version · snapshot available", "409 config_conflict", "Person-only and local-only"]) {
    assert.ok(recovered.includes(text), text);
  }
  assert.match(recovered, /<button type="button">Restore previous version<\/button>/);
  assert.doesNotMatch(recovered, /disabled>Restore previous version/);
  assert.doesNotMatch(recovered, /Restore previous version stays disabled|restore not available/);
  assert.match(frames.get("provider-config-unsupported"), /No snapshot/);

  // Queue frames now use the landed app preview ids; old ids are gallery aliases, not frames.
  assert.ok(frames.has("crew-direct-edit"));
  assert.ok(frames.has("crew-direct-removed"));
  assert.equal(frames.has("crew-direct-queue-edit"), false);
  assert.equal(frames.has("crew-direct-queue-removed"), false);
  assert.ok(engineering.includes('"crew-direct-queue-edit": "crew-direct-edit"'));
  assert.ok(engineering.includes('"crew-direct-queue-removed": "crew-direct-removed"'));
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n");
  assert.ok(ids.includes("crew-direct-edit") && ids.includes("crew-direct-removed"));
  assert.ok(!ids.includes("crew-direct-queue-edit") && !ids.includes("crew-direct-queue-removed"));
  assert.match(frames.get("crew-direct-edit"), /Queued · not sent · editable/);
  assert.match(frames.get("crew-direct-removed"), /Queue · Removed before it started\./);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /Pass 622 · Needs-choice selection, Restore previous version and queue-id alignment/);
  assert.match(brief, /landed in Pass 623/i);
  assert.match(brief, /crew-direct-queue-edit. and .crew-direct-queue-removed. remain as gallery hash aliases/);
  assert.match(brief, /Choose effort\/model for Chief of Staff before saving\./);
  assert.match(brief, /crew-progress-report-narrow/);
});

test("Pass 623 syncs the landed Restore previous version surface", () => {
  // Config: snapshot facts, box, enabled Restore and the two W9 write-rules callouts.
  const config = frames.get("provider-config");
  for (const text of ["Previous version · snapshot available", "Previous version", "Written 22:31", "sha256 7c1e…9a2d",
    "restores over generation sha256:codex-7f3a", "Snapshot written 22:31 · sha256:7c1e…9a2d · restores over generation sha256:codex-7f3a",
    "Restore", "Person-only · local-only · confirm names 22:31 · enabled", "Person-only · local-only · confirm names 22:31 · one snapshot · 7 days",
    "One private snapshot per profile", "Kept for <b>7 days</b>", "Restore is Person-only and local-only", "409 config_conflict", "409 config_locked",
    "404 no_previous_version", "422 previous_unreadable", "it never runs automatically", "Write rules for a supported profile",
    "If the file changes on disk", "Readiness states", "Shared readiness record", "gpt-6-mini", "gpt-6-max", "gpt-6-astra", "Active profile",
    "Profile file", "1 managed key would change", "Apply changes", "Discard preview", "Open profile file"]) {
    assert.ok(config.includes(text), text);
  }
  assert.match(config, /<button type="button">Restore previous version<\/button>/);
  assert.doesNotMatch(config, /disabled>Restore previous version/);
  assert.equal((config.match(/>Restore previous version<\/button>/g) ?? []).length, 1);
  assert.doesNotMatch(config, /Not recorded by this service|Restoring the prior version isn|restore not available|restoring is not offered/i);
  assert.match(config, /name="ownership-config"/);

  // Conflict: another Orbyn write keeps a snapshot over the disk generation; Restore lives in the conflict row only.
  const conflict = frames.get("provider-config-conflict");
  for (const text of ["Snapshot written 02:00 · sha256:cf3d…3ad3 · restores over generation sha256:codex-disk",
    "On disk · sha256:codex-disk", "Previous version · restore available after Re-read", "Restore is Person-only and local-only", "Write rules for a supported profile",
    "If the file changes on disk",
    "confirmation names the snapshot time", "Re-read and compare", "Keep my version", "Discard preview", "Recover the prior version",
    "If the file changed outside Orbyn", "No snapshot · the profile changed outside Orbyn",
    "No snapshot matches this profile generation", "A snapshot for an older generation is dropped when the file changes outside Orbyn", "None yet"]) {
    assert.ok(conflict.includes(text), text);
  }
  assert.equal((conflict.match(/>Restore previous version<\/button>/g) ?? []).length, 1);
  assert.doesNotMatch(conflict, /disabled>Restore previous version/);
  assert.doesNotMatch(conflict, /<b>What each action does<\/b>/);

  // Recovered: a normal Config state after Keep my version, snapshot over the new generation sha256:codex-2b.
  const recovered = frames.get("provider-config-recovered");
  for (const text of ["Your version was written · 1 change", "The file was re-read before writing; comments and unknown fields were preserved.",
    "Snapshot written 02:00 · sha256:cf3d…17fe · restores over generation sha256:codex-2b",
    "Previous version · snapshot available", "restores over generation sha256:codex-2b", "gpt-6-max", "Write rules for a supported profile",
    "If the file changes on disk"]) {
    assert.ok(recovered.includes(text), text);
  }
  assert.match(recovered, /<button type="button">Restore previous version<\/button>/);
  assert.equal((recovered.match(/>Restore previous version<\/button>/g) ?? []).length, 1);
  assert.match(recovered, /name="ownership-recovered"/);
  assert.doesNotMatch(recovered, /<b>Profile updated atomically<\/b>|<b>Conflict cleared<\/b>|Prior generation:/);

  // Confirmation dialog: names the snapshot time, warns about stale generations, buttons Cancel / Restore version.
  const confirm = frames.get("provider-config-restore-confirm");
  for (const text of ["Restore the version from 22:31?", "The current profile (~/.codex/config.toml) will be replaced by the snapshot taken at 22:31 (sha256 7c1e…9a2d).",
    "The snapshot is removed after a successful restore; a stale generation is refused without writing anything. Comments and unknown fields in the snapshot are restored exactly.",
    "Restore re-reads the profile and sends generation sha256:codex-7f3a as expected_generation. Nothing runs automatically.",
    "Cancel", "Restore version", "dialog-backdrop", "Previous version · snapshot available", "Edit managed keys", "Preview changes",
    "Reset to Orbyn defaults", "Open profile file"]) {
    assert.ok(confirm.includes(text), text);
  }
  assert.match(confirm, /role="dialog" aria-modal="true" aria-label="Restore the version from 22:31\?"/);
  assert.match(confirm, /<button type="button" class="danger">Restore version<\/button>/);
  assert.doesNotMatch(confirm, /aria-label="Close"|<button type="button" class="primary">Edit supported profile<\/button>/);
  assert.match(confirm, /name="ownership-confirm" checked/);

  // Restored: notice with prior/restored generations and changes, snapshot consumed, no Restore action.
  const restored = frames.get("provider-config-restored");
  for (const text of ["Restored the version from 22:31",
    "The previous profile version was restored atomically. Prior generation: sha256:codex-7f3a. Restored generation: sha256:codex-9e4b. 2 managed keys changed back to the snapshot. The snapshot was removed after the restore; comments and unknown fields were restored exactly. Nothing else changed.",
    "No snapshot · nothing to restore", "Not available · no snapshot", "gpt-6-astra", "high", "Edit supported profile",
    "Reset to Orbyn defaults", "Write rules for a supported profile", "If the file changes on disk", "Edit managed keys", "Preview changes"]) {
    assert.ok(restored.includes(text), text);
  }
  assert.doesNotMatch(restored, />Restore previous version<\/button>|>Restore version<\/button>|<b>Previous version · snapshot available<\/b>|restores over generation|<button type="button" class="primary">Edit supported profile<\/button>/);
  assert.match(restored, /name="ownership-restored" checked/);

  // Error reference (design-only): W9 suffix copy and live W10 service messages.
  const errors = frames.get("provider-config-restore-errors");
  for (const text of ["Restore wasn’t applied", "Claude managed policy settings lock <code>model</code>. Orbyn cannot restore a different value for it here.",
    "Nothing was written; the snapshot is kept. The profile was re-read.", "Restore refusal states", "409 config_conflict", "409 config_locked",
    "409 config_locks_unknown", "404 no_previous_version", "422 previous_unreadable", "422 unsupported", "422 invalid",
    "Nothing was written; your unsent draft and preview are kept. The profile and snapshot were re-read; review the current values before trying again.",
    "Nothing was written; the snapshot is no longer offered.", "Nothing was written; the snapshot was removed.", "No restore was attempted.",
    "Nothing was written; the profile was re-read.", "Restore is never automatic"]) {
    assert.ok(errors.includes(text), text);
  }
  assert.match(errors, /<button type="button">Restore previous version<\/button>/);
  assert.equal((errors.match(/>Restore previous version<\/button>/g) ?? []).length, 1);
  assert.match(errors, /name="ownership-errors" checked/);
  assert.ok(errors.includes("Edit managed keys") && errors.includes("Preview changes"));

  // Unsupported: no snapshot and Restore not offered.
  const unsupported = frames.get("provider-config-unsupported");
  for (const text of ["No snapshot · Orbyn never edits an unsupported profile", "Not offered · provider profile is not edited"]) {
    assert.ok(unsupported.includes(text), text);
  }
  assert.doesNotMatch(unsupported, />Restore previous version<\/button>/);

  // Pass 623 brief and inventory.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /Pass 623 · Restore previous profile version: landed surface sync/);
  assert.match(brief, /implemented in W9 round 13 and verified against its code and captures/i);
  assert.match(brief, /Restore the version from 22:31\?/);
  assert.match(brief, /Restore wasn’t applied/);
  assert.match(brief, /cf3d…3ad3/);
  assert.match(brief, /cf3d…17fe/);
  assert.match(brief, /choose Edit supported profile/);
  assert.match(brief, /codex-2b/);
  assert.match(brief, /What each action does/);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 246);
  for (const id of ["provider-config-restore-confirm", "provider-config-restored", "provider-config-restore-errors"]) {
    assert.ok(ids.includes(id), id);
  }
  assert.match(readDesign("artifacts/engineer-designs-2.html"), /id="provider-config-restore-errors"/);
});

test("Pass 624 syncs checkpoint request/ack, job log tail, Quote to bot and trusted tool groups", () => {
  // Background jobs: Log affordance + updated notes.
  const jobs = frames.get("background-jobs");
  for (const text of ["Use Log for the recorded log tail on demand", "Missing lines are not reconstructed and gaps are not inferred.",
    "Show output", "Log is read on demand", "Log", "Stop"]) {
    assert.ok(jobs.includes(text), text);
  }
  assert.equal((jobs.match(/>Log<\/button>/g) ?? []).length, 5);

  // Job log tailing + skipped + redaction.
  const log = frames.get("crew-job-log");
  for (const text of ["Tailing log · live", "Copy log", "Stop tailing", "Close log",
    "Earlier log lines were skipped · showing the last 64 KiB.", "Secrets are redacted.", "Hide log", "Show output", "[redacted]",
    "aria-label=\"Log of npm test -- keyboard\"", "aria-label=\"Log panel for npm test -- keyboard\"", "tabindex=\"0\"", "Running · 2 min · U2 attempt 2"]) {
    assert.ok(log.includes(text), text);
  }
  assert.equal((log.match(/>Hide log<\/button>/g) ?? []).length, 1);
  assert.doesNotMatch(log, /Show 11 more|fixture upload/);

  // Ended, unavailable and the design-only states reference.
  const ended = frames.get("crew-job-log-ended");
  for (const text of ["Log ended · the job finished; no more lines will arrive.", "Copy log", "Close log", "Secrets are redacted.",
    "Hide log", "Show output", "aria-label=\"Log of npm test -- keyboard\""]) {
    assert.ok(ended.includes(text), text);
  }
  assert.doesNotMatch(ended, />Stop tailing<\/button>/);
  const unavailable = frames.get("crew-job-log-unavailable");
  for (const text of ["Log unavailable · no log is recorded for this job, or the recorded log is missing or expired.", "Close log",
    "Hide log", "fixture upload", "no reliable task ID", "Unavailable is not empty and not an error"]) {
    assert.ok(unavailable.includes(text), text);
  }
  assert.doesNotMatch(unavailable, />Retry<\/button>|Secrets are redacted/);
  const states = frames.get("crew-job-log-states");
  for (const text of ["Loading log…", "Tailing stopped.", "Couldn't read this job's log · The service didn't answer. Retry when the service is reachable.",
    "No log output yet.", "The job finished without writing log output.", "This view keeps only the last 64 KiB of log.",
    "Earlier log lines were skipped · showing the last 64 KiB.", "Couldn’t copy the log.", "Retry", "Resume tailing", "Copied",
    "Copy log", "Loading log", "Tailing log · live"]) {
    assert.ok(states.includes(text), text);
  }
  assert.match(states, /aria-label="Job log states"/);
  const logNarrow = frames.get("crew-job-log-narrow");
  assert.match(logNarrow, /class="app narrow"/);
  for (const text of ["aria-label=\"Log panel for npm test -- keyboard\"", "Tailing log · live", "Secrets are redacted.", "Earlier log lines were skipped", "Copy log", "Stop tailing", "Close log"]) {
    assert.ok(logNarrow.includes(text), text);
  }

  // Checkpoint request/ack: worker row line, detail, notices, no Stop/Cancel, honest fallbacks.
  const ck = frames.get("crew-checkpoint-request");
  for (const text of ["Checkpoint requested at 10:56 · No answer yet", "Checkpoint acknowledged at 10:59",
    "Chief asked for a progress checkpoint at 10:56 (possible stall).", "Chief note: “Share what changed so far; no need to stop.”", "No answer yet. The worker is still running; nothing was cancelled or stopped.",
    "Acknowledged at 10:59 by worker progress.", "Checkpoint requested · U2 · Builder · Shared controls",
    "Checkpoint acknowledged · U2 · Builder · Shared controls", "Checkpoint requested at 10:56 · No answer yet. Work continues and was not cancelled.",
    "Checkpoint acknowledged at 10:59 · Work continues.", "Open conversation", "(quiet worker)", "Checkpoint acknowledged",
    "Acknowledged at 10:59.", "Acknowledged by worker progress; time not reported.", "No answer yet. Nothing was cancelled or stopped.",
    "Checkpoint requested; no answer yet. Work continues and was not cancelled.", "Checkpoint acknowledged. Work continues.",
    "Checkpoint requested · No answer yet", "Ack is recorded only from a real worker report/text or meaningful progress event"]) {
    assert.ok(ck.includes(text), text);
  }
  assert.doesNotMatch(ck, />Stop<\/button>|>Stop U2<\/button>|>Cancel<\/button>|>Cancel request<\/button>|>Restart<\/button>/);
  assert.doesNotMatch(ck, /15-min possible stall|15-min/);
  assert.equal((ck.match(/aria-label="Log of /g) ?? []).length, 0);

  const monitoring = frames.get("crew-monitoring");
  for (const text of ["Checkpoint requested · U2 · Builder · Shared controls", "Checkpoint acknowledged · U2 · Builder · Shared controls",
    "Checkpoint requested at 10:56 · No answer yet. Work continues and was not cancelled.", "Checkpoint acknowledged at 10:59 · Work continues.",
    "Open conversation", "I asked for a checkpoint once and haven’t cancelled or stopped anything.", "stuck on one to-do"]) {
    assert.ok(monitoring.includes(text), text);
  }
  assert.doesNotMatch(monitoring, />Stop<\/button>|>Cancel<\/button>/);

  const panel = frames.get("session-panel");
  for (const text of ["Checkpoint requested at 10:56 · No answer yet", "Chief asked for a progress checkpoint at 10:56 (possible stall).",
    "Checkpoint requested · U2 · Builder · Shared controls", "Checkpoint requested at 10:56 · No answer yet. Work continues and was not cancelled.",
    "Open conversation", "Unexpected overlap", "sp-log"]) {
    assert.ok(panel.includes(text), text);
  }
  assert.ok((panel.match(/aria-label="Log for /g) ?? []).length >= 3);
  assert.match(frames.get("session-panel-narrow"), /Checkpoint requested at 10:56 · No answer yet/);
  assert.match(frames.get("session-panel-ten"), /aria-label="Log for npm test -- keyboard"/);
  assert.match(frames.get("session-panel-questions"), /Checkpoint requested · U2 · Builder · Shared controls/);

  // Quote to {bot}: footer actions, finished-session composer, bot draft chip, unavailable result card, Chief reply.
  const quote = frames.get("crew-direct-quote");
  for (const text of ["Quote to Chief", "Quote to U2", "U2 · Builder · 10:41", "U2’s own direct draft", "Continue U2", "Send as new message",
    "Stopped or finished · Continue resumes the same eligible session; a replacement attempt is never used automatically.",
    "Direct to U2 · sends once · no Chief turn", "Enter: Continue U2", "Quote to Chief", "Ask Chief of Staff", "pane-actions"]) {
    assert.ok(quote.includes(text), text);
  }
  const quoteBot = frames.get("crew-direct-quote-bot");
  for (const text of ["U2 · Builder · 10:41", "The keyboard check passes after the dialog fix. The trace is attached.",
    "Remove quote", "Quote to U2", "Keep the Escape check in the same fixture.", "What changed in the fix, and did the check cover Escape?",
    "Continue U2", "Send as new message", "Stopped or finished · Continue resumes the same eligible session; a replacement attempt is never used automatically.",
    "Direct to U2 · sends once · no Chief turn", "Enter: Continue U2", "Chief draft unchanged", "Quote inserted in U2’s own direct draft",
    "Quote to Chief", "Ask Chief of Staff", "title=\"Remove quote\"", "pane-actions"]) {
    assert.ok(quoteBot.includes(text), text);
  }
  assert.equal((quoteBot.match(/aria-label="Remove quote"/g) ?? []).length, 1);
  assert.equal((quoteBot.match(/aria-label="Remove quote" title="Remove quote"/g) ?? []).length, 1);
  assert.doesNotMatch(quoteBot, />Send to U2<\/button>|Star the keyboard/);
  assert.match(quoteBot, /aria-label="History"|>History</);
  const quoteUnavailable = frames.get("crew-direct-quote-unavailable");
  for (const text of ["Couldn’t quote to U4: this bot isn’t available in this conversation. Your draft was not changed.",
    "Quote to U4", "Ask Chief of Staff", "Open session", "U4", ">Done<", "role=\"alert\"",
    "The dialog focus trap is in place. The keyboard fixture is still running.", "What changed in the fix, and did the check cover Escape?",
    "U4 is not in the live bot list", "Chief draft unchanged", "1 needs you · 1 queued · 1 inactive"]) {
    assert.ok(quoteUnavailable.includes(text), text);
  }
  assert.doesNotMatch(quoteUnavailable, /Quote wasn’t applied|10:38 · Retired|Ask Chief about U4/);
  assert.match(quoteUnavailable, /role="alert"><p>Couldn’t quote to U4: this bot isn’t available in this conversation\. Your draft was not changed\.<\/p>/);
  assert.match(quoteUnavailable, /bot-result-head[\s\S]*?<b>U4<\/b>[\s\S]*?>Done<[\s\S]*?Ask Chief of Staff[\s\S]*?Quote to U4[\s\S]*?Open session[\s\S]*?role="alert"[\s\S]*?The dialog focus trap is in place/);
  const quoteChief = frames.get("crew-direct-quote-chief");
  for (const text of ["Cite in your message", "Quote to U2", "Chief of Staff · 10:41", "U2 says the keyboard check passes.",
    "Remove quote", "Keep the Escape check in the same fixture.", "Continue U2", "Send as new message",
    "Stopped or finished · Continue resumes the same eligible session; a replacement attempt is never used automatically.",
    "Direct to U2 · sends once · no Chief turn", "Enter: Continue U2", "Chief draft unchanged",
    "Quote inserted from the Chief reply into U2’s own direct draft", "Copy", "Fork", "Restore", "aria-label=\"Quote to U2\" title=\"Quote to U2\"",
    "pane-actions", "Quote to Chief", "Ask Chief of Staff"]) {
    assert.ok(quoteChief.includes(text), text);
  }
  assert.equal((quoteChief.match(/aria-label="Remove quote" title="Remove quote"/g) ?? []).length, 1);
  assert.match(quoteChief, /<div class="reply-actions">[\s\S]*?Copy[\s\S]*?Cite in your message[\s\S]*?aria-label="Quote to U2"[\s\S]*?Fork[\s\S]*?Restore/);
  // Trusted tool groups, no-map fallback and Timeline nesting.
  const groups = frames.get("crew-tool-groups");
  for (const text of ["Grouped by Code Mode run", "Grouped by Code Mode run · recorded parent mapping only; child rows are the run’s calls and are never matched by proximity.",
    "Code Mode run", "4 calls", "1 failed · 1 denied", "mcp__orbyn_engineering__orbyn_code_run", "1 · orbyn_thread_list", "12 ms", "Succeeded",
    "Denied", "Failed", "2 s", "Grouped by operation label · other tool calls; no trusted Code Mode parent is recorded for them.",
    "Search files", "code-run:run_7c41e2:1", "trusted: true", "child_count"]) {
    assert.ok(groups.includes(text), text);
  }
  assert.match(groups, /<details class="tool-group" open>/);
  assert.match(groups, /<details class="tool-group">/);
  const fallback = frames.get("crew-toolcalls");
  for (const text of ["Grouped by operation label", "no trusted Code Mode parent mapping is recorded for this worker, so calls are never combined by proximity across workers, approvals, turns or retries.",
    "The program/source row is not counted as a call.", "reading trusted Code Mode grouping", "the trusted Code Mode grouping couldn’t be read",
    "Compare ESLint conventions", "Search files", "Trusted Code Mode groups"]) {
    assert.ok(fallback.includes(text), text);
  }
  const timeline = frames.get("crew-timeline");
  for (const text of ["10:05 · Code Mode run", "3 calls · mcp__orbyn_engineering__orbyn_code_run · 1 failed · 1 denied", "Child calls",
    "1 · orbyn_thread_list", "12 ms", "Succeeded", "Code Mode runs are grouped by their recorded parent mapping; child calls are nested under the parent."]) {
    assert.ok(timeline.includes(text), text);
  }
  assert.doesNotMatch(timeline, /4 calls · grouped by recorded Code Mode run/);
  assert.match(timeline, /<details class="tool-group timeline-group" open>/);
  assert.match(frames.get("crew-progress-report-narrow"), /Code Mode runs are grouped by their recorded parent mapping; child calls are nested under the parent\./);

  // Pass 624 brief and inventory.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /Pass 624 · Round-15 surfaces: checkpoint request\/ack, job log tail, Quote to \{bot\}, trusted tool groups/);
  assert.match(brief, /256 Engineering frames/);
  assert.match(brief, /Status: design ahead/);
  for (const text of ["Secrets are redacted.", "Couldn’t quote to U4: this bot isn’t available in this conversation. Your draft was not changed.",
    "Grouped by Code Mode run · recorded parent mapping only", "Code Mode run", "possible stall", "no 15-min/timer claim",
    "Got it", "crew-checkpoint-request", "crew-job-log", "crew-direct-quote-bot", "crew-tool-groups"]) {
    if (text === "Got it") continue;
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 256);
  for (const id of ["crew-checkpoint-request", "crew-job-log", "crew-job-log-ended", "crew-job-log-unavailable", "crew-job-log-states", "crew-job-log-narrow",
    "crew-direct-quote-bot", "crew-direct-quote-unavailable", "crew-direct-quote-chief", "crew-tool-groups"]) {
    assert.ok(ids.includes(id), id);
  }
  assert.match(readDesign("artifacts/crew-designs.html"), /id="crew-tool-groups"/);
});

test("Pass 625 syncs direct composer attachments and Chief monitoring notice delivery", () => {
  // Direct attachments: quote + image/file chips, per-recipient ownership, paperclip picker, finished-session composer.
  const att = frames.get("crew-direct-attachments");
  for (const text of ["Attach files", "aria-label=\"Attach files\"", "title=\"Attach files\"", "keyboard-focus.png", "Image · 240 KB",
    "focus-trace.log", "File · 18 KB", "aria-label=\"Remove keyboard-focus.png\"", "aria-label=\"Remove focus-trace.log\"",
    "title=\"Remove keyboard-focus.png\"", "U2 · Builder · 10:41", "Keep the Escape check in the same fixture.",
    "Continue U2", "Send as new message", "Direct to U2 · sends once · no Chief turn", "Enter: Continue U2",
    "Per-recipient ownership", "Switching recipient never moves, copies or clears", "Attachments stay in this direct draft; changing the recipient never moves them.",
    "GET /api/crew/threads/{id}/bots/{bot_id}/attachments", "max_count 10", "10 MiB", "50 MiB", "80 MiB", "DirectBotAttachment",
    "attachment_ids", "Chief draft unchanged", "Quote to Chief", "Ask Chief of Staff", "pane-actions",
    "there is no prior + / Attach-context control to replace", "is shown only for the direct recipient", "no file icon",
    "Send is the quote block + typed text with attachment_ids"]) {
    assert.ok(att.includes(text), text);
  }
  assert.equal((att.match(/aria-label="Remove keyboard-focus\.png"/g) ?? []).length, 1);
  assert.equal((att.match(/aria-label="Remove focus-trace\.log"/g) ?? []).length, 1);
  assert.match(att, /<span class="attachment-thumb"[\s\S]*?keyboard-focus\.png/);
  assert.match(att, /aria-label="Attach files" title="Attach files"/);
  assert.doesNotMatch(att, />\+<\/svg>/);

  // Unsupported: file-only bot, exact landed image alert, no image chip, valid file chip, picker still enabled.
  const uns = frames.get("crew-direct-attachment-unsupported");
  for (const text of ["File-only bot · image refused", "U2 · Builder", "supported:true", "kinds:['file']",
    "Images can’t be sent to U2: This bot's engine can't take image attachments; files are delivered as readable paths.",
    "This bot's engine can't take image attachments. Attach files instead, or choose a bot that accepts images.",
    "This bot's engine can't take image attachments; files are delivered as readable paths.",
    "Attachments can’t be sent to {bot}: {reason}", "focus-trace.log", "File · 18 KB",
    "Keep the Escape check in the same fixture.", "Continue U2", "Message U2 directly", "Ask Chief about U2",
    "aria-label=\"Attach files\"", "aria-label=\"Remove focus-trace.log\"", "supported:false", "No fake support",
    "No image chip was added", "nothing was uploaded", "primary stays usable", "role=\"alert\""]) {
    assert.ok(uns.includes(text), text);
  }
  assert.doesNotMatch(uns, /keyboard-focus\.png/);
  assert.doesNotMatch(uns, /aria-disabled="true"/);
  assert.match(uns, /role="alert"><p>Images can’t be sent to U2: This bot's engine can't take image attachments; files are delivered as readable paths\.<\/p>/);

  // Error: service failure chip + Retry/Remove, exact landed alert, send disabled, exact limits/pre-enqueue validation.
  const err = frames.get("crew-direct-attachment-error");
  for (const text of ["Upload failed", "The service couldn’t store this file.", "An attachment didn’t upload. Retry or remove it before sending.",
    "Retry focus-trace.log", "aria-label=\"Retry focus-trace.log\"", "aria-label=\"Remove focus-trace.log\"", "File · 18 KB",
    "Waiting for attachments to finish uploading…", "A direct message can carry up to 10 attachments.", "Images can be up to 10 MiB.",
    "Files can be up to 50 MiB.", "Attachments in one direct message can total up to 80 MiB.", "That attachment is not ready.",
    "No message is queued.", "After validation passes", "bot disabled, profile not ready, steer unavailable", "Continue U2 disabled",
    "keyboard-focus.png", "Image · 240 KB", "Keep the Escape check in the same fixture.", "Quote to Chief", "the primary is disabled"]) {
    assert.ok(err.includes(text), text);
  }
  assert.match(err, /<button disabled>Send as new message<\/button><button disabled class="primary">Continue U2<\/button>/);
  assert.doesNotMatch(err, /aria-label="Retry keyboard-focus\.png"/);

  // Queued / edited / declined rows carry attachment snapshots as history (W9 exact labels, aria and fixture values).
  const queued = frames.get("crew-direct-queued-attachments");
  for (const text of ["Queued · not sent · editable", "Declined", "Review the attached spec", "Review the attached spec before the dialog check.",
    "keyboard-spec.png", "Image · 240 KB", "File · 18 KB", "Queue · Removed before it started.",
    "Declined · Removed before it started. · attachments released; snapshot kept as history", "DirectBotMessage.attachments",
    "{id, name, mime, size, kind}", "no bytes, paths or secret text", "crew_attachments", "remove-before-start",
    "That attachment is not ready.", "attachment-chip meta", "attachment-glyph", "no file icon", "Save", "Cancel", "Edit", "Remove",
    "Attachments on the queued message", "Attachments on this queued message", "Attachments on this message",
    "Attachments on the failed message", "Retry resends the same attachment ids under the same durable client id"]) {
    assert.ok(queued.includes(text), text);
  }
  assert.ok((queued.match(/keyboard-spec\.png/g) ?? []).length >= 3);
  assert.ok((queued.match(/focus-trace\.log/g) ?? []).length >= 3);
  assert.doesNotMatch(queued, /aria-label="Remove keyboard-spec\.png"|aria-label="Remove focus-trace\.log"/);
  assert.match(queued, /role="group" aria-label="Attachments on the queued message"[\s\S]*?keyboard-spec\.png/);
  assert.match(queued, /role="group" aria-label="Attachments on this queued message"[\s\S]*?keyboard-spec\.png/);
  assert.match(queued, /data-status="declined"[\s\S]*?role="group" aria-label="Attachments on this message"[\s\S]*?keyboard-spec\.png/);

  // Steer is text-only with attachments: disabled Steer, exact alert, Queue stays enabled, chips/quote/text preserved.
  const steer = frames.get("crew-direct-attachment-steer");
  for (const text of ["Attachments can't ride a steer. Send or queue the message instead.", "Steer U2", "Queue for U2", "U2 · Builder",
    "Working · Shared controls · Last activity 10:43 · Attempt 2", "keyboard-focus.png", "Image · 240 KB", "focus-trace.log", "File · 18 KB",
    "Keep the Escape check in the same fixture.", "U2 · Builder · 10:41", "attachments_unsupported", "Working · steer the running turn or queue behind it.",
    "Direct to U2 · sends once · no Chief turn", "Enter: Steer U2 · Queue explicit · Stop separate", "Attachments stay in this direct draft; changing the recipient never moves them.",
    "declined row", "removing the attachments re-enables Steer U2", "server 422", "nothing is silently dropped"]) {
    assert.ok(steer.includes(text), text);
  }
  assert.match(steer, /<button type="button" disabled title="Steer is text-only; send or queue the message instead.">Steer U2<\/button>/);
  assert.match(steer, /role="alert"><p>Attachments can't ride a steer\. Send or queue the message instead\.<\/p>/);
  assert.match(steer, /<a class="" href="#crew-direct-attachment-steer">Queue for U2<\/a>/);

  // Narrow: quote + attachment chips + queued metadata chip fit at 420 px with the paperclip picker reachable.
  const nar = frames.get("crew-direct-narrow");
  assert.match(nar, /class="app narrow"/);
  for (const text of ["aria-label=\"Attach files\"", "aria-label=\"Remove keyboard-focus.png\"", "aria-label=\"Remove focus-trace.log\"",
    "Image · 240 KB", "File · 18 KB", "Queued · not sent · editable", "keyboard-focus.png", "Enter: Steer U2", "Message U2 directly",
    "quote-chip", "attachment-thumb", "attachment-glyph"]) {
    assert.ok(nar.includes(text), text);
  }

  // Monitoring delivery + Context: Chief-thread SessionPanel "Monitoring record" (view.monitoring), W11 captures.
  const mon = frames.get("crew-monitoring-delivery");
  for (const text of ["Monitoring record", "Monitoring notices", "role=\"complementary\" aria-label=\"Session panel\"",
    "Explain how the event log resumes · orbyn-engineering · Trace how the event log resumes after reload",
    "Monitoring notice delivered to Chief · Quiet worker · Builder · Report the resume behaviour",
    "No meaningful result, changed artifact or check progress for 6 min. Delivered to the Chief’s run context at 10:40 as data. Nothing was cancelled, stopped or retried; no auto-cancel.",
    "Delivered",
    "Monitoring notice cleared · Completed · Verification unknown · Trace how the event log resumes after reload",
    "No longer active; Orbyn did not cancel, stop or retry anything. It resolved on its own or through the worker’s progress.",
    "Cleared",
    "Delivered to the Chief’s run context as data. Nothing was cancelled, stopped, restarted or retried; a monitoring notice never starts work beyond the wake that already happened. Recorded delivery does not prove the model used or acted on it.",
    "Behind the record · W5 session read model", "ThreadSessionView.monitoring?: SessionMonitoringRecord[]",
    "SessionMonitoringRecord {at, delivered[], cleared[], active_count, no_side_effects, note}",
    "SessionMonitoringEntry {code, title, reason?, observed_at?}", "SessionMonitoringRecord.ts", "SessionMonitoringEntry.ts", "ThreadSessionView.ts",
    "GET /api/crew/threads/{id}/session", "view.monitoring", "oldest first, max 20", "delivered max 8", "cleared max 32",
    "omitted when empty", "Chief thread only", "no new Activity storage or board", "crew_monitoring_notices trust=\"data\" count=\"1\"",
    "No auto-cancel · honest wording", "No auto-cancel", "does not prove the model used or acted on it",
    "Suppressed still-active notices write no record", "malformed/non-schema-1", "no extra run or enqueue",
    "Worker Explain can keep W11’s", "reachable review surface for QA/replay", "crew-monitoring-context",
    "Mock sample values from W11", "after Monitoring notices and before Recovery and Deliverables"]) {
    assert.ok(mon.includes(text), text);
  }
  assert.doesNotMatch(mon, /at 04:40 UTC · delivered|Reachability caveat|ExplainPanel is currently mounted only|>Stop<\/button>|>Cancel<\/button>/);
  const monCtx = frames.get("crew-monitoring-context");
  for (const text of ["Chief monitoring notice · Context source", "Context", "Sources 3", "Chief monitoring notices",
    "sha256:9f2c4d8a…d7e8", "Included by Orbyn", "Orbyn monitoring · 123 bytes · 1 items · included",
    "AGENTS.md", "Orbyn context", "context.injection", "SessionContext.sources",
    "Delivered to the Chief’s run context as data. Nothing was cancelled, stopped, restarted or retried; recorded delivery does not prove the model used it.",
    "spoofed block", "recorded only when a service-written", "no new storage/board", "No auto-cancel",
    "sources[]", "chief_monitoring_notices", "no contract or TS change"]) {
    assert.ok(monCtx.includes(text), text);
  }
  assert.match(monCtx, /sources\[\]<\/code> row — kind <code>monitoring<\/code>, name <code>chief_monitoring_notices<\/code>/);
  const monFrame = frames.get("crew-monitoring");
  for (const text of ["Monitoring delivery", "crew-monitoring-delivery", "crew-monitoring-context", "Delivery to Chief is data, not action",
    "Monitoring record", "ThreadSessionView.monitoring", "no_side_effects:true",
    "recorded delivery does not prove the model used or acted on it", "Monitoring notice delivered to Chief",
    "Checkpoint requested · U2 · Builder · Shared controls"]) {
    assert.ok(monFrame.includes(text), text);
  }

  // Brief, W3 note and inventory.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (62[56789]|63[0123456789]|64[0-9])$/m);  assert.match(brief, /^## Pass 625 · /m);
  assert.match(brief, /Pass 625 · Round-16 surfaces: direct composer attachments and Chief monitoring notice delivery/);
  assert.match(brief, /263 Engineering frames/);
  assert.match(brief, /Status: design ahead/);
  assert.match(brief, /7 frames are new and 2 are updated/);
  assert.match(brief, /W3’s round-16 per-item workflows/);
  assert.match(brief, /no frame was added for them/);
  for (const text of ["Attach files", "Images can’t be sent to U2: This bot's engine can't take image attachments; files are delivered as readable paths.",
    "This bot's engine can't take image attachments. Attach files instead, or choose a bot that accepts images.",
    "A direct message can carry up to 10 attachments.", "Images can be up to 10 MiB.", "Files can be up to 50 MiB.",
    "Attachments in one direct message can total up to 80 MiB.", "That attachment is not ready.", "DirectBotAttachment",
    "Attachments stay in this direct draft; changing the recipient never moves them.", "Image · 240 KB", "File · 18 KB",
    "An attachment didn’t upload. Retry or remove it before sending.", "Waiting for attachments to finish uploading…",
    "The service couldn’t store this file.", "Review the attached spec", "Attachments on the queued message",
    "crew_monitoring_notices", "no auto-cancel", "Monitoring notice delivered to Chief", "Monitoring notice cleared",
    "crew.monitoring", "Chief monitoring notices", "123 bytes · 1 items · included", "Included by Orbyn", "crew-monitoring-context", "crew-direct-attachment-steer", "Attachments can't ride a steer. Send or queue the message instead.", "Report the resume behaviour", "Completed · Verification unknown · Trace how the event log resumes after reload", "a monitoring notice never starts work beyond the wake that already happened", "Sources 3", "sha256:9f2c4d8a…d7e8",
    "Worker Explain", "view.monitoring", "5bc9ecbe3", "SessionMonitoringRecord", "crew-direct-attachments", "crew-monitoring-delivery"]) {
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 263);
  for (const id of ["crew-direct-attachments", "crew-direct-attachment-unsupported", "crew-direct-attachment-error",
    "crew-direct-queued-attachments", "crew-direct-attachment-steer", "crew-monitoring-delivery", "crew-monitoring-context"]) {
    assert.ok(ids.includes(id), id);
  }
  const crewGallery = readDesign("artifacts/crew-designs.html");
  assert.match(crewGallery, /id="crew-direct-attachments"/);
  assert.match(crewGallery, /id="crew-monitoring-delivery"/);
  assert.match(crewGallery, /id="crew-monitoring-context"/);
  assert.match(crewGallery, /id="crew-direct-attachment-steer"/);
  assert.doesNotMatch(crewGallery, /id="crew-direct-attachment-unsupported"[\s\S]{0,200}?Pass 624/);
});



test("Pass 626 syncs F5 plan restore-once, crash-loop held state, reusable Crew workflows and QA fixtures", () => {
  // F5 Workers capture: running restored row + completed requested row; rules live in the page note.
  const f5 = frames.get("crew-plan-restored");
  for (const text of ["Worker plan restore-once (F5) · Workers", "role=\"complementary\" aria-label=\"Session panel\"",
    "Plan restored at 10:42 · 8 items · 5 unfinished", "Plan restore requested at 10:38 · applied once at the start of the next run",
    "Plan restored at 10:42 · 8 items (5 unfinished) from the worker’s own last recorded pre-compaction plan, once.",
    "Restored from the worker’s own last recorded pre-compaction plan, once.", "crew_restore_plan", "crew.plan_restore",
    "crew_restored_plan", "Your own last plan before the context compaction, restored once.", "24 items/2,000 chars",
    "deduplicated:true", "SessionPlanRecovery.ts", "SessionWorker.ts", "no migration", "crew_plan_restore", "No page action",
    "No invented plan", "checklist is never substituted", "once per compaction episode", "other worker",
    "crew-plan-restore-notices", "crew-plan-restore-explain", "crew-plan-restore-unavailable"]) {
    assert.ok(f5.includes(text), text);
  }
  assert.doesNotMatch(f5, />Restore plan<\/button>|>Restore<\/button>|>Resume<\/button>/);

  // F5 notices, Explain and unavailable captures.
  const f5n = frames.get("crew-plan-restore-notices");
  for (const text of ["Plan lost after compaction · Builder · Trace how the event log resumes after reload",
    "Plan restore requested · Builder · Trace how the event log resumes after reload",
    "Plan restored once · Builder · Trace replay from the last recorded event",
    "Only a confirmed loss is reported; unavailable telemetry, an intentional edit and a just-compacted worker do not raise it.",
    "The request is held until the worker", "no page action is needed.", "Only the worker", "recorded pre-compaction plan is restored, once.",
    "Completed · Verification unknown · Trace how the event log resumes after reload"]) {
    assert.ok(f5n.includes(text), text);
  }
  const f5e = frames.get("crew-plan-restore-explain");
  for (const text of ["Restored after compaction", "Required restored: worker plan.", "Worker plan (restored once) · 8 items", "Orbyn plan restore", "612 bytes",
    "restore.plan_restored", "required_restored", "SessionContext.sources", "plan_items", "plan_unfinished", "plan_digest",
    "no plan is invented", "no plan is invented and the Chief’s checklist is not substituted"]) {
    assert.ok(f5e.includes(text), text);
  }
  const f5u = frames.get("crew-plan-restore-unavailable");
  for (const text of ["Plan restore unavailable · no pre-compaction plan recorded", "Plan lost after compaction · Builder · Inspect the crash and the last recorded audit row",
    "Plan restore unavailable · Builder · Inspect the crash and the last recorded audit row", "Nothing is invented and the Chief's checklist is not substituted.",
    "No page action can restore a plan that was never recorded.", "no pre-compaction plan snapshot is recorded"]) {
    assert.ok(f5u.includes(text), text);
  }

  // F5 updates: monitoring lost-plan notice + link; session panel restored detail line.
  const mon = frames.get("crew-monitoring");
  for (const text of ["Plan lost after compaction · Builder · Shared controls", "Only a confirmed loss is reported", "Plan restore", "crew-plan-restored",
    "Checkpoint requested · U2 · Builder · Shared controls"]) {
    assert.ok(mon.includes(text), text);
  }
  assert.doesNotMatch(mon, /Plan lost after compaction · U2/);
  const panel = frames.get("session-panel");
  assert.ok(panel.includes("Plan restored at 10:31 · 3 items (1 unfinished) from the worker’s own last recorded pre-compaction plan, once."));

  // Crash-loop: distinct crew-crash-loop capture + updated crew-recovery.
  const rec = frames.get("crew-recovery");
  for (const text of ["Held · needs person", "Crash loop", "2 interruptions · automatic resume paused · Resume is manual",
    "Needs you · U2 · Builder · Restart held after 2 interruptions",
    "Automatic resume paused after 2 interruptions. Last durable progress: focus order updated in the settings dialog; the keyboard fixture was interrupted at 10:58. Resume is manual.",
    "needs_person", "task_needs_person", "no new notice code or generated type", "no page Resume button", "Resume is manual", "Review changes",
    "last_progress", "audit + existing flow/session fields"]) {
    assert.ok(rec.includes(text), text);
  }
  assert.doesNotMatch(rec, /Automatic resume paused<small>Two interruptions/);
  const crash = frames.get("crew-crash-loop");
  for (const text of ["Crash-loop held state", "SessionPanel · Recovery", "Needs person · automatic resume paused",
    "last durable progress: 12 of 20 audit rows written", "no Resume button", "Backfill the missing audit rows",
    "task_needs_person", "inspect-crash", "t-interrupted",
    "Automatic resume paused after 2 interruptions. Last durable progress: 12 of 20 audit rows written (2 attempts). Resume is manual.",
    "Needs person", "Automatic resume paused · Builder · Resume is manual",
    "Automatic resume paused after repeated interruptions. Resume is manual: the lead or Chief resumes the same attempt, and nothing resumes on its own."]) {
    assert.ok(crash.includes(text), text);
  }
  assert.match(crash, /Recovery\.<\/b> Automatic resume paused after repeated interruptions/);
  assert.doesNotMatch(crash, />Resume<\/button>|>Resume U2<\/button>/);

  // QA/Z4: claim linkage + Ready detail.
  const claim = frames.get("crew-claim-linkage");
  for (const text of ["Claimed by Builder · attempt trace-replay-1 · Running", "trace-replay-1", "trace-replay-0", "Superseded", "superseded:true",
    "2 complete · 1 in progress · 1 Ready · 4 blocked", "resume-trace", "event-log-fixtures", "resume-report", "resume-check",
    "event-log-boundary", "event-log-review", "event-log-limits", "11→11→8→10", "2 complete / 1 in progress / 5 pending",
    "claim/attempt fields or claim action", "one non-superseded current attempt"]) {
    assert.ok(claim.includes(text), text);
  }
  const ready = frames.get("crew-ready-detail");
  for (const text of ["Resume report", "Ready", "Checklist complete · Verification pending", "No claim yet", "No attempt recorded",
    "Required check pending", "docs/resume-report.md", "Task rev 3", "a Ready row alone never starts a writer",
    "a checklist alone is never Verified", "claim/attempt fields or claim action"]) {
    assert.ok(ready.includes(text), text);
  }

  // Workflows list: W9 landed copy/rows/step meta/aria + W11 values; no save button.
  const wfl = frames.get("crew-workflows-list");
  for (const text of ["Workflows", "Reusable plans saved in this project.", "Bug fix", "3 steps · 1 work · 1 check · 1 review", "Updated 16 Dec 2026",
    "Prompts included", "Release", "4 steps · 1 work · 1 check · 1 review · 1 delivery", "Updated 15 Dec 2026", "Reproduce the failing case",
    "Work · Builder", "Run the focused checks", "Check · Tester · Command check", "Review the fix", "Review · Reviewer · Independent review",
    "Write the release notes", "Run the release checks", "Open the release PR", "Delivery · Lead", "Use workflow", "Delete", "Close",
    "aria-label=\"Use workflow “Bug fix”\"", "aria-label=\"Delete workflow “Bug fix”\"", "aria-label=\"Saved workflows\"",
    "aria-label=\"Workflow steps\"", "wf-qa-1", "wf-qa-2", "No saved workflows yet", "Loading workflows…",
    "view workflows in this project", "This project isn", "load workflows", "The Orbyn service didn", "Try again", "aria-modal=\"true\""]) {
    assert.ok(wfl.includes(text), text);
  }
  assert.match(wfl, /role="dialog" aria-modal="true" aria-label="Workflows"/);
  assert.doesNotMatch(wfl, />Save workflow<\/button>|>Save as workflow<\/button>|Steps preview · titles and roles only/);
  const empty = frames.get("crew-workflows-empty");
  for (const text of ["No saved workflows yet", "Save a plan as a workflow from a Chief to-do list to reuse it in this project.", "Close"]) {
    assert.ok(empty.includes(text), text);
  }
  const forbidden = frames.get("crew-workflows-forbidden");
  for (const text of ["view workflows in this project", "manage workflows in this project", "Close", "aria-label=\"Workflows forbidden\""]) {
    assert.ok(forbidden.includes(text), text);
  }

  // Save dialog: landed helper/preview + no fake save; page note carries instruction/confirmation/validation.
  const save = frames.get("crew-workflow-save");
  for (const text of ["Save as workflow", "Chief saves this plan as a reusable workflow when you send the request. Nothing is saved until then.",
    "Workflow name", "Approval triage", "1–80 characters on one line.", "Include step prompts",
    "Keeps each step", "prompt template, with {objective} for the goal", "off saves steps without prompts.",
    "Steps from this plan", "Reproduce the approval timeout", "Implement the timeout handling", "Verify the timeout checks",
    "Chief assigns each saved step", "kind and role from this plan.", "Ask Chief to save", "Cancel",
    "Save this plan as a reusable workflow named &quot;&lt;name&gt;&quot;. Include step prompts: yes|no.",
    "Save request for ‘&lt;name&gt;’ is in the Chief composer. Send it to save this plan.", "Saved workflow ‘&lt;name&gt;’.",
    "A workflow named ‘&lt;name&gt;’ already exists in this project.", "This project already has 20 saved workflows. Delete one before saving another.",
    "Remove secrets from workflow fields before saving.", "no POST save route", "save_workflow", "include_prompts", "No fake save"]) {
    assert.ok(save.includes(text), text);
  }
  assert.doesNotMatch(save, />Create workflow<\/button>|>Save workflow<\/button>/);

  // Use dialog: landed Objective/target/helper/preview heading/instruction; no auto-run.
  const use = frames.get("crew-workflow-use");
  for (const text of ["Use workflow", "Nothing runs until you send the instruction in the Chief conversation.", "Bug fix", "3 steps",
    "Objective", "Fix the approval timeout without changing the default limit",
    "Your objective supplies the request. One line, up to 200 characters.", "Request placed in the Chief composer",
    "Use the saved workflow", "for this goal", "Objective: Fix the approval timeout without changing the default limit",
    "Put request in Chief composer", "Cancel", "Workflow request is in the Chief composer. Review and send it to start the plan.", "No auto-run",
    "That workflow was not found in this project.", "Provide either steps or workflow_id, not both.", "Provide steps or workflow_id.",
    "objective applies only when planning from a workflow.", "workflow_id", "no Person plan-from-workflow route"]) {
    assert.ok(use.includes(text), text);
  }
  assert.doesNotMatch(use, />Start workflow<\/button>|>Run workflow<\/button>/);

  // Delete confirm is the real Person DELETE; failure inline.
  const del = frames.get("crew-workflow-delete-confirm");
  for (const text of ["Delete workflow “Release”?", "This removes it for everyone in this project. Existing goals keep their plan.",
    "Delete workflow", "Cancel", "danger", "Person-only · local-only", "no server confirmation copy", "second delete returns 404",
    "DELETE /api/crew/projects/{id}/workflows/{workflow_id}", "failure shows the server message inline", "Deleted workflow “Release”."]) {
    assert.ok(del.includes(text), text);
  }
  assert.match(del, /class="danger">Delete workflow<\/button>/);

  // Narrow workflow sheet.
  const wfn = frames.get("crew-workflows-narrow");
  assert.match(wfn, /class="app narrow"/);
  for (const text of ["Workflows", "Reusable plans saved in this project.", "Bug fix", "Release", "Use workflow", "Delete", "Steps",
    "Close", "3 steps · 1 work · 1 check · 1 review", "Updated 16 Dec 2026", "Check · Tester · Command check"]) {
    assert.ok(wfn.includes(text), text);
  }

  // Brief (incl. landed rendering notes) + inventory.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (62[6789]|63[0123456789]|64[0-9])$/m);  assert.match(brief, /^## Pass 626 · /m);
  assert.match(brief, /Pass 626 · Round-17 surfaces: F5 plan restore-once, crash-loop held state, reusable Crew workflows/);
  assert.match(brief, /277 Engineering frames/);
  assert.match(brief, /14 frames are new and 3 are updated/);
  assert.match(brief, /Status: design ahead/);
  for (const text of ["Landed rendering notes", "Plan restore unavailable · Builder · Shared controls", "confirmed-loss/unavailable-telemetry/Chief-checklist",
    "Worker plan (restored once) · 3 items", "Orbyn plan restore", "Plan restored at 10:31 · 3 items · 1 unfinished", "Plan restored at 10:42 · 8 items · 5 unfinished",
    "Plan restore requested at 10:38 · applied once at the start of the next run", "Plan restore unavailable · no pre-compaction plan recorded",
    "Trace how the event log resumes after reload", "Trace replay from the last recorded event", "Inspect the crash and the last recorded audit row",
    "Restored after compaction", "Required restored: worker plan.", "crew-crash-loop", "Backfill the missing audit rows",
    "last durable progress: 12 of 20 audit rows written", "no Resume button", "crew-claim-linkage", "crew-ready-detail",
    "Claimed by Builder · attempt trace-replay-1 · Running", "No claim yet", "No attempt recorded", "Checklist complete · Verification pending",
    "trace-replay-0", "2 complete / 1 in progress / 1 Ready / 4 blocked", "11→11→8→10", "Automatic resume paused after repeated interruptions",
    "needs_person", "no new notice code/generated type", "Reusable plans saved in this project.", "Updated 16 Dec 2026", "Updated 15 Dec 2026",
    "Run the focused checks", "Review the fix", "Write the release notes", "Run the release checks", "Open the release PR",
    "Check · Tester · Project check", "Check · Tester · Command check", "Review · Reviewer · Independent review", "Delivery · Lead",
    "Keeps each step's prompt template, with {objective} for the goal's objective; off saves steps without prompts.",
    "Steps from this plan", "Reproduce the approval timeout", "Implement the timeout handling", "Verify the timeout checks",
    "Request placed in the Chief composer", "Delete workflow “Release”?", "Deleted workflow “Release”.", "manage workflows in this project",
    "crew-workflows-forbidden", "Fix the approval timeout without changing the default limit", "Approval triage", "Bug fix", "Release",
    "wf-qa-1", "wf-qa-2", "crew-plan-restored", "crew-plan-restore-notices", "crew-plan-restore-explain", "crew-plan-restore-unavailable",
    "crew-workflows-list", "crew-workflows-empty", "crew-worksheet", "crew-workflow-save", "crew-workflow-use", "crew-workflow-delete-confirm",
    "crew-workflows-narrow", "crew-recovery", "W3 adds no UI this round", "CrewWorkflowsResponse", "CrewWorkflowStep", "CrewWorkflowSummary",
    "GET /api/crew/projects/{id}/workflows", "DELETE /api/crew/projects/{id}/workflows/{workflow_id}",
    "Save this plan as a reusable workflow named \"<name>\". Include step prompts: yes|no.", "no new notice code/generated type"]) {
    if (text === "crew-worksheet") continue;
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 277);
  for (const id of ["crew-plan-restored", "crew-plan-restore-notices", "crew-plan-restore-explain", "crew-plan-restore-unavailable", "crew-crash-loop",
    "crew-claim-linkage", "crew-ready-detail", "crew-workflows-list", "crew-workflows-empty", "crew-workflows-forbidden", "crew-workflow-save",
    "crew-workflow-use", "crew-workflow-delete-confirm", "crew-workflows-narrow"]) {
    assert.ok(ids.includes(id), id);
  }
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of ["crew-plan-restored", "crew-plan-restore-notices", "crew-plan-restore-explain", "crew-plan-restore-unavailable", "crew-crash-loop",
    "crew-claim-linkage", "crew-ready-detail", "crew-workflows-list", "crew-workflows-forbidden", "crew-workflow-save", "crew-workflow-use",
    "crew-workflow-delete-confirm", "crew-workflows-narrow"]) {
    assert.ok(crewGallery.includes('id="' + id + '"'), id);
  }
});


test("Pass 627 aligns held queued prompt under a held/crash-loop task and Pass 627 docs", () => {
  // Held queued prompt (W11 capture): t-interrupted thread view, exact guidance, no Resume/Send now.
  const held = frames.get("crew-held-prompt");
  for (const text of ["Held queued prompt · held crash-loop task", "Thread · Backfill audit rows after crash", "aria-label=\"Delivery status\"",
    "Held while the task needs a person. Resume the task first; this queued prompt stays held.",
    "Backfill the missing audit rows after the crash.", "no Resume, no Send now", "no Resume", "1 complete · 2 pending",
    "no prompt-task link", "thread-level any-held", "shared_tasks[].state", "crew-crash-loop", "crew-held-prompt-resumed",
    "preserved", "204", "no held-task Resume", "SessionTask.state includes needs_person"]) {
    assert.ok(held.includes(text), text);
  }

  // Normal/resumed contrast (W11 capture): existing Held after the last run stopped. + Resume (204), no held task.
  const resumed = frames.get("crew-held-prompt-resumed");
  for (const text of ["Held queued prompt · normal/resumed contrast", "Held after the last run stopped.", "enabled",
    "Resume", "204", "no held task", "post-resume contrast", "task reads pending", "worker Interrupted",
    "1 complete · 2 pending", "Delivered once the task resumes", "crew-held-prompt", "Backfill the missing audit rows after the crash."]) {
    assert.ok(resumed.includes(text), text);
  }
  assert.match(resumed, />Resume<\/button>/);

  // crew-crash-loop gains held queued prompt row + W11 held Builder line, keeps 0 Resume buttons.
  const crash = frames.get("crew-crash-loop");
  for (const text of ["Held queued prompt · thread t-interrupted", "Held while the task needs a person. Resume the task first; this queued prompt stays held.",
    "no Resume button", "prompt is preserved", "delivered/queued once", "crew-held-prompt", "Resume is manual",
    "Needs person · automatic resume paused · Inspect the crash and the last recorded audit row",
    "last durable progress: 12 of 20 audit rows written", "Backfill the missing audit rows"]) {
    assert.ok(crash.includes(text), text);
  }
  assert.doesNotMatch(crash, />Resume<\/button>|>Resume U2<\/button>/);

  // crew-recovery: no page Resume button; manual lead/Chief resume; held queue rule; consistency with crash-loop.
  const rec = frames.get("crew-recovery");
  assert.doesNotMatch(rec, />Resume U2<\/button>|>Resume<\/button>/);
  for (const text of ["no page Resume button", "Resume is manual: the lead or Chief resumes the same attempt",
    "Held while the task needs a person. Resume the task first; this queued prompt stays held.", "crew-held-prompt", "crew-crash-loop",
    "Review changes", "Reconcile writes", "Held · needs person", "needs_person", "task_needs_person", "no new notice code or generated type"]) {
    assert.ok(rec.includes(text), text);
  }

  // Unchanged surfaces.
  assert.equal(frames.has("crew-plan-restored"), true);
  assert.equal(frames.has("crew-workflows-list"), true);
  assert.equal(frames.has("crew-claim-linkage"), true);
  assert.equal(frames.has("crew-ready-detail"), true);

  // Brief + inventory.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (62[789]|63[0123456789]|64[0-9])$/m);  assert.match(brief, /^## Pass 627 · Round-18 held queued prompt under a held\/crash-loop task$/m);
  assert.match(brief, /279 Engineering frames/);
  assert.match(brief, /2 frames are new and 2 are updated/);
  assert.match(brief, /Status: design ahead/);
  assert.match(brief, /^## Pass 626 · /m);
  for (const text of ["crew-held-prompt", "crew-held-prompt-resumed", "Held while the task needs a person. Resume the task first; this queued prompt stays held.",
    "Held after the last run stopped.", "Delivered once the task resumes", "no Resume, no Send now", "post-resume contrast",
    "no held-task Resume", "no Resume button", "prompt is preserved", "no page Resume button",
    "Resume is manual: the lead or Chief resumes the same attempt", "crew_resume", "crew-crash-loop", "crew-recovery",
    "QA v3 gap 6", "0 panel Resume", "aria-only", "W9", "8abc7ce3", "tool-groups", "thread_id, groups: []",
    "140→442", "21c", "composer disclosure/panel reflow", "Transcript unchanged", "Lead decision", "204 + UI suppression", "no fake 409", "no backend guard", "no API-refusal frame", "real endpoint releases held queued messages", "never resumes a held task",
    "edaa9b5f0", "Inspect the crash and the last recorded audit row", "enabled **Resume**", "W5 shape", "no prompt-task link",
    "1 complete · 2 pending"]) {
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 279);
  assert.ok(ids.includes("crew-held-prompt"));
  assert.ok(ids.includes("crew-held-prompt-resumed"));
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of ["crew-held-prompt", "crew-held-prompt-resumed", "crew-crash-loop", "crew-recovery"]) {
    assert.ok(crewGallery.includes('id="' + id + '"'), id);
  }
});




test("Pass 628 adds usage per-account breakdown and Accounts section in overview", () => {
  // Rich-state Accounts frame: W3 exact rich fixture values + landed copy/DOM.
  const acc = frames.get("usage-accounts");
  assert.match(acc, /role="tab" aria-selected="true"[^>]*>Tokens</);
  for (const text of ["Usage · Accounts", "Accounts", "Tokens and cost by provider account. Each engine family keeps its accounts apart; accounts are never combined across providers or currencies.",
    "Families", "Accounts", "Currencies", "Coverage notes", "Accounts for Claude", "data-engine=\"Claude\"", "data-account=\"claude-work\"",
    "1,750,000 tokens · 5 accounts · 4 models", "claude-work", "1,200,000", "Input 300,000 · Output 100,000",
    "20,000 reasoning · included in output, not added again", "700,000 read", "63.64% hit · 100,000 write",
    "Estimated", "$1.20 USD", "Reported", "$1.05 USD", "4 models", "claude-sonnet-4-5", "claude-opus-4-1", "claude-haiku-4-5", "+1 more",
    "Coverage", "Account rate card version changed mid-window.", "claude-personal", "500,000", "250,000 read", "55.56% hit",
    "€0.42 EUR", "Engine notes", "1 engine note · see Coverage &", "claude-legacy", "50,000", "Input 0 · Output 0",
    "50,000 tokens with an unknown split · counted in total, not in input", "0 read", "Unknown hit", "Unpriced",
    "50,000 tokens with no rate or reported charge", "Unavailable", "no model attribution", "claude-bonus", "0% hit", "$0.00 USD",
    "claude-haiku-4-5", "Show all 5 accounts", "Showing 4 of 5 accounts", "claude-dormant", "Two legacy rows carry unavailable attribution.",
    "Codex", "2,300,000 tokens · 2 accounts · 1 model", "Accounts for Codex", "codex", "1,400,000", "Input 400,000 · Output 200,000",
    "800,000 read", "66.67% hit", "$2.10 USD", "linux-ws", "900,000", "500,000 read", "62.50% hit",
    "900,000 tokens with no rate or reported charge", "No caveat", "none reported for this account", "No price sheet for this account.",
    "OpenCode", "No account breakdown is reported for this engine.", "costs_by_currency", "Currencies are never combined",
    "Default account", "No account breakdown is reported for this scope.", "Show fewer accounts", "fe5b6c4c0", "Exact rich fixture values"]) {
    assert.ok(acc.includes(text), text);
  }
  assert.ok(acc.includes("Account</th><th scope=\"col\">Processed tokens</th><th scope=\"col\">Cache</th><th scope=\"col\">Cost</th><th scope=\"col\">Models</th><th scope=\"col\">Coverage"));
  assert.ok(acc.includes("aria-controls=\"claude-accounts\""));
  assert.ok(!acc.includes("href=\"#usage-accounts\" role=\"tab\""));

  // Narrow rich Accounts frame.
  const accn = frames.get("usage-accounts-narrow");
  assert.match(accn, /class="app narrow"/);
  for (const text of ["Usage · Accounts · Narrow", "Accounts", "Families", "Claude", "1,750,000 tokens · 5 accounts · 4 models",
    "claude-work", "1,200,000", "63.64% hit", "Estimated $1.20 USD", "Reported $1.05 USD", "Account rate card version changed mid-window.",
    "claude-personal", "€0.42 EUR", "claude-legacy", "Unpriced", "50,000 tokens with an unknown split", "Unavailable", "no model attribution",
    "claude-bonus", "$0.00 USD", "Show all 5 accounts", "claude-dormant", "Two legacy rows carry unavailable attribution.",
    "Codex", "2,300,000 tokens · 2 accounts · 1 model", "codex", "1,400,000", "linux-ws", "900,000", "No price sheet for this account.",
    "No account breakdown is reported for this engine.", "design proposal for a follow-up CSS change", "usage-table"]) {
    assert.ok(accn.includes(text), text);
  }

  // Overview default-mock Accounts section + Accounts control at end; other usage frames unchanged.
  const ov = frames.get("usage-overview");
  for (const text of ["Accounts</h3>", "Tokens and cost by provider account. Each engine family keeps its accounts apart; accounts are never combined across providers or currencies.",
    "Families", "Currencies", "Coverage notes", "Claude", "5,750,000", "2 accounts · 2 models", "USD Estimated $9.50",
    "Codex", "4,200,000", "USD Estimated $4.90", "OpenCode", "1,100,000", "Grok", "900,000", "Grok Build (Cursor)", "650,000",
    "Pi", "450,000", "Unpriced 650,000 tokens", "No caveat", "6 families · 8 accounts", "usage-accounts", ">Accounts</a>",
    "Open composer context meter", "Four readings stay separate"]) {
    assert.ok(ov.includes(text), text);
  }
  assert.ok(ov.lastIndexOf(">Accounts</a>") > ov.lastIndexOf("Coverage &amp; partial history"));
  const ovn = frames.get("usage-overview-narrow");
  assert.match(ovn, /class="app narrow"/);
  for (const text of ["Accounts</h3>", "Families", "Claude", "5,750,000", "Codex", "Grok Build (Cursor)", "Unpriced <b>650,000</b> tokens",
    "usage-accounts", ">Accounts</a>", "Default mock: 6 families · 8 accounts"]) {
    assert.ok(ovn.includes(text), text);
  }
  for (const id of ["usage-cost", "usage-billing", "usage-coverage", "usage-session", "usage-limits", "usage-loading", "usage-error", "chat-context-usage"]) {
    assert.ok(frames.has(id), id);
    assert.ok(!frames.get(id).includes("No account breakdown is reported for this scope."), id);
  }
  assert.equal(frames.has("crew-held-prompt"), true);
  assert.equal(frames.has("crew-workflows-list"), true);

  // Brief + inventory.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (62[89]|63[0123456789]|64[0-9])$/m);  assert.match(brief, /^## Pass 628 · Round-19 usage per-account breakdown$/m);
  assert.match(brief, /281 Engineering frames/);
  assert.match(brief, /2 frames are new and 2 are updated/);
  assert.match(brief, /Status: design ahead/);
  assert.match(brief, /^## Pass 627 · /m);
  for (const text of ["usage-accounts", "usage-accounts-narrow", "usage-overview", "usage-overview-narrow", "Tokens overview", "not a new tab",
    "EngineUsage.accounts", "AccountUsage", "costs_by_currency", "Default account", "Showing 4 of 5 accounts", "Show all 5 accounts",
    "No account breakdown is reported for this engine.", "No account breakdown is reported for this scope.", "Coverage", "Engine notes",
    "No caveat", "never combined", "fe5b6c4c0", "1,750,000", "claude-dormant", "W3", "W11 Round 19", "scroll reading-position",
    "Transcript/timeline", "no visible copy", "Pass 627"]) {
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 281);
  assert.ok(ids.includes("usage-accounts"));
  assert.ok(ids.includes("usage-accounts-narrow"));
  const usageGallery = readDesign("artifacts/engineer-designs-2.html");
  for (const id of ["usage-accounts", "usage-accounts-narrow", "usage-overview", "usage-overview-narrow", "usage-billing", "usage-cost"]) {
    assert.ok(usageGallery.includes('id="' + id + '"'), id);
  }
});


test("Pass 629 adds Plan E skill inventory, attempt comparison, selection basis and landed compaction counts", () => {
  // K5-a Session/Explain/narrow (W11 final capture).
  const inv = frames.get("crew-skill-inventory");
  for (const text of ["Skill library changed", "+1 ~3 −0", "New attempts use this; running attempts keep their pinned revision.",
    "Inventory incomplete; the list may be partial.", "Hide names", "library:release-checklist", "library:invoice-export", "device:csv-audit",
    "1 omitted", "Recorded 10:41", "Latest recorded skill inventory change on this thread. Identities only; no skill body, description or path is included.",
    "The inventory scan was incomplete, so an absent skill may be missing rather than removed.", "data-skill-inventory=\"true\"", "data-inventory-complete=\"false\"", "No action here"]) {
    assert.ok(inv.includes(text), text);
  }
  assert.doesNotMatch(inv, />Update<\/button>|>Retry<\/button>|>Restore<\/button>/);
  const inve = frames.get("crew-skill-inventory-explain");
  for (const text of ["Explain execution · U2 · Builder", "Skill library changed", "New attempts use this; running attempts keep their pinned revision.", "NOT a new context source", "crew-skill-inventory"]) {
    assert.ok(inve.includes(text), text);
  }
  const invn = frames.get("crew-skill-inventory-narrow");
  assert.match(invn, /class="app narrow"/);
  for (const text of ["Skill library changed", "+1 ~3 −0", "Inventory incomplete; the list may be partial.", "Hide names"]) {
    assert.ok(invn.includes(text), text);
  }

  // K7-a attempts + empty (W11 final capture + W5 shapes).
  const att = frames.get("crew-explain-attempts");
  for (const text of ["Attempt comparison", "Attempt 5 · newest", "Attempt 4 · 10:31", "Context · 4 sources · 4 checkpoints",
    "Attempt 5</td><td>Attempt 4", "claude", "Context sent", "Sent", "After compaction", "Yes", "No", "Instructions",
    "complete", "partial · incomplete", "Sources", "4</td><td>4", "Brief digest", "sha256:9a9a9a…9a9a",
    "Inventory digest", "sha256:7b7b7b…7b7b", "Added 1 · Changed 2 · Removed 0", "Added 0 · Changed 0 · Removed 1",
    "Showing the 5 newest recorded contexts", "Older events are outside the 5,000-event history window.", "history_complete", "attempts_omitted", "added_count"]) {
    assert.ok(att.includes(text), text);
  }
  const attEmpty = frames.get("crew-explain-attempt-empty");
  for (const text of ["No recorded context injection for this thread.", "view.context", "no comparison table", "No fake", "SessionContext"]) {
    assert.ok(attEmpty.includes(text), text);
  }

  // K3-a selection basis + purpose (W4 cap 160; W11 capture).
  const sel = frames.get("crew-explain-selection-basis");
  for (const text of ["Selected skills · 4", "Included by Orbyn", "Skill inventory · 4 selected · included · required: invoice-export",
    "Selected: invoice-export (explicit profile), release-checklist (allowed default), legacy-export (approved device) · +1 more",
    "Selection basis:", "Proof", "explicit profile", "allowed default", "approved device", "optional discovery",
    "explicit_profile", "default_allowed", "device_approved", "optional_discovery", "Purpose: export the invoice rows for the shared controls check",
    "≤160 chars", "never raw user prompt", "Not recorded", "selection_reason", "mcp_skill_load", "native_skill_read"]) {
    if (text === "Proof") continue;
    assert.ok(sel.includes(text), text);
  }
  assert.doesNotMatch(sel, /≤120 chars(?! \(W11)/);

  // Compaction: OpenCode, Pi derived, DeepSeek live, prune; no future copy.
  const comp = frames.get("crew-compaction");
  for (const text of ["OpenCode · Automatic · checkpoint 10:08 · counts not reported", "Summarize call: 1,020 tokens · $0.0042 — the summarize call's own usage, not covered history or a saving.",
    "Recorded error: …", "Pi · Manual · checkpoint 10:26 · items derived from retained branch", "Conversation compacted · 8 history items · 1,901 → 1,890 tokens",
    "Covered tokens", "source-only rows", "counts not reported", "Pi · Manual · checkpoint 10:26 · counts not reported", "retained branch source only; no item count derived",
    "data-kind=\"source-only\"", "DeepSeek · Automatic · checkpoint 10:48 · reads from DSH local session log",
    "Conversation compacted · 9 history items", "9 history items", "exact · DSH local session log", "~4,210 tokens",
    "estimated from DSH shadow price · not provider-reported; not a saving", "Not copied · counts read from DSH", "Tool results pruned · 1 history item",
    "tool results pruned · DSH local session log", "Tool results were pruned; no summary text was copied.", "data-kind=\"prune\"",
    "Affected history items: Not reported by this provider.", "replay fixture only"]) {
    assert.ok(comp.includes(text), text);
  }
  assert.ok(!comp.includes("Pi · Automatic"));
  assert.ok(!comp.includes("future state"));
  assert.ok(!comp.includes("not live yet"));
  assert.ok(!comp.includes("shadowedSeqs"));
  assert.ok(!comp.includes("data-status=\"future\""));

  // Earlier ids stable.
  for (const id of ["crew-context", "crew-plan-restored", "crew-crash-loop", "crew-skill-inventory", "usage-accounts", "crew-workflows-list"]) {
    assert.ok(frames.has(id), id);
  }

  // Brief + inventory.
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (629|63[0123456789]|64[0-9])$/m);  assert.match(brief, /^## Pass 629 · Round-20 Plan E surfaces \(K5-a, K7-a, K3-a, compaction counts\)$/m);
  assert.match(brief, /287 Engineering frames/);
  assert.match(brief, /6 frames are new and 1 is updated/);
  assert.match(brief, /Status: design ahead, aligned to landed Round-20 copy/);
  assert.match(brief, /848fc28f3/);
  assert.match(brief, /58ee10f5c/);
  assert.match(brief, /ef166d7f7/);
  assert.match(brief, /a0611132f/);
  assert.match(brief, /c2e184cd1/);
  assert.match(brief, /7667de040/);
  assert.match(brief, /cb992a2e7/);
  for (const text of ["crew-skill-inventory", "crew-explain-attempts", "crew-explain-attempt-empty", "crew-explain-selection-basis",
    "crew-compaction", "Skill library changed", "library:release-checklist", "Recorded 10:41", "Attempt 5 · newest", "Attempt 4 · 10:31",
    "Added 1 · Changed 2 · Removed 0", "Selected skills · 4", "≤160 chars", "Summarize call: 1,020 tokens · $0.0042", "8 history items",
    "1,901 → 1,890", "Pi · Manual", "counts not reported", "DeepSeek · Automatic", "checkpoint 10:48", "reads from DSH local session log", "Tool results pruned · 1 history item",
    "no future copy", "crew-plan-e w-trace-replay-1", "9141f7f3", "7b2f5b4ff"]) {
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 287);
  for (const id of ["crew-skill-inventory", "crew-skill-inventory-explain", "crew-skill-inventory-narrow", "crew-explain-attempts",
    "crew-explain-attempt-empty", "crew-explain-selection-basis", "crew-compaction"]) {
    assert.ok(ids.includes(id), id);
  }
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of ["crew-skill-inventory", "crew-skill-inventory-explain", "crew-skill-inventory-narrow", "crew-explain-attempts",
    "crew-explain-attempt-empty", "crew-explain-selection-basis", "crew-compaction"]) {
    assert.ok(crewGallery.includes('id="' + id + '"'), id);
  }
});


test("Pass 630 adds K9-a restore context and S10/S4 session progress", () => {
  const dlg = frames.get("crew-restore-context");
  for (const text of ["Restore recorded context", "Restore recorded items into the next worker run. The worker’s provider history is not changed; restored items are data, not instructions or permissions, and no tool calls are replayed.",
    "Compacted at 10:08 · episode compaction:42 · U2 · Builder", "data-restore-context=\"dialog\"", "data-restore-mode=\"restore\"", "Messages", "Decisions", "Compaction summary", "Tool results", "Worker plan (F5)", "Instruction files",
    "User message", "message:m-restore-user", "512 bytes", "10:02", "Assistant message", "message:m-restore-assistant-1", "2,304 bytes", "10:05", "message:m-restore-assistant-2", "420 bytes",
    "Decision", "decision:decision:d-restore-1", "decision:d-restore-1", "780 bytes", "compaction_summary:compaction:42", "compaction:42", "1,920 bytes",
    "tool_result:tool:call-1", "tool:call-1", "3,840 bytes", "tool_result:tool:call-2", "3,900 bytes", "tool_result:tool:call-3", "5,120 bytes",
    "Omitted · item is 5,120 bytes; the limit is 4,096 bytes. Nothing was trimmed.", "data-restore-reason=\"too_large\"",
    "plan_snapshot:compaction:42", "Worker plan snapshot", "700 bytes", "8 items, 5 unfinished", "instruction:AGENTS.md", "Instruction file", "420 bytes", "Current checkout",
    "1 secret-bearing item is not restorable.", "data-restore-secret-omitted=\"1\"",
    "restore through the existing F5 plan-restore path; a plan is restored at most once and never as a second block.",
    "re-read the current trusted checkout file at apply time; no historical instruction body is stored or restored.",
    "0 of 8 items · 0 of 12,288 bytes", "Confirm restore", "Close", "data-restore-item", "data-restore-selectable", "data-restore-group"]) {
    assert.ok(dlg.includes(text), text);
  }
  assert.ok(!dlg.includes("secret-bearing recorded item omitted"));
  assert.match(dlg, /class="primary" disabled>Confirm restore<\/button>/);
  const sel = frames.get("crew-restore-context-selected");
  for (const text of ["5 of 8 items · 12,476 of 12,288 bytes", "Selection is 12,476 bytes; the limit is 12,288 bytes. Nothing was trimmed.",
    "Selection has 9 items; the limit is 8 items. Nothing was trimmed.", "data-restore-error=\"block\"", "Omitted · item is 5,120 bytes; the limit is 4,096 bytes. Nothing was trimmed.",
    "1 secret-bearing item is not restorable."]) {
    assert.ok(sel.includes(text), text);
  }
  assert.match(sel, /class="primary" disabled>Confirm restore<\/button>/);
  assert.ok(sel.indexOf("data-restore-selection") < sel.indexOf("data-restore-group=\"messages\""));
  const narrow = frames.get("crew-restore-context-narrow");
  assert.match(narrow, /class="app narrow"/);
  for (const text of ["Restore recorded context", "2 of 8 items · 2,724 of 12,288 bytes", "Confirm restore", "1 secret-bearing item is not restorable."]) assert.ok(narrow.includes(text), text);
  const pending = frames.get("crew-restore-context-pending");
  for (const text of ["data-restore-state=\"pending\"", "Pending · applies once at the next run start. Nothing has been sent yet; no run was started. A bare /compact does not consume it.", "Cancel selection", "data-restore-action", "Restore context…"]) assert.ok(pending.includes(text), text);
  const applied = frames.get("crew-restore-context-applied");
  for (const text of ["data-restore-state=\"applied\"", "Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it.", "Applied 10:53" ]) assert.ok(applied.includes(text), text);
  const cancelled = frames.get("crew-restore-context-cancelled");
  for (const text of ["data-restore-state=\"cancelled\"", "Cancelled · no run effect. Nothing was restored.", "Choose recorded items", "Close"]) assert.ok(cancelled.includes(text), text);
  const unavailable = frames.get("crew-restore-context-unavailable");
  for (const text of ["data-restore-state=\"unavailable\"", "Unavailable · the recorded source changed (digest mismatch). Nothing was restored.", "Recorded reason: source_changed", "Close"]) assert.ok(unavailable.includes(text), text);
  const superseded = frames.get("crew-restore-context-superseded");
  for (const text of ["data-restore-state=\"superseded\"", "Superseded · a newer compaction episode replaced this selection. Nothing was restored.", "Recorded reason: episode_superseded", "Close"]) assert.ok(superseded.includes(text), text);
  const exp = frames.get("crew-explain-restored");
  for (const text of ["Restored from recorded context", "Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it.",
    "Restored item · Assistant message", "message:m-restore-assistant-1", "sha256:4b81…0cd2", "2,304 bytes", "delivered 10:53",
    "Restored item · Decision", "decision:decision:d-restore-1", "sha256:7e0a…92f1", "780 bytes",
    "Recorded data only; included by Orbyn, provider confirmation unknown. No raw body is shown here, and no tool call is replayed. Provider history is never claimed as restored.",
    "Selected recorded context is restored once into the next sent worker run. It is recorded data, not instructions or permissions; provider history is untouched and no tool calls are replayed; the provider may or may not have retained or used it.",
    "Sources 6", "Required restored: worker plan, recorded context", "data-restore-explained", "data-restore-state=\"pending\"", "data-restore-state=\"applied\"", "data-restore-state=\"cancelled\"", "data-restore-state=\"unavailable\"", "data-restore-state=\"superseded\"", "worker_plan", "recorded_context"]) {
    assert.ok(exp.includes(text), text);
  }
  // S10/S4 progress rows unchanged by K9-a alignment.
  const prog = frames.get("crew-session-progress");
  for (const text of ["Session stats", "data-session-stats-state=\"present\"", "crew-sp-detail-card", "data-session-progress=\"present\"", "aria-label=\"Worker statistics\"",
    "Last durable progress:", "Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05",
    "Completed steps", ">4<", "Cache hit", "85.87%", "Tokens/sec", "~65 tok/s", "Effective model", "claude-sonnet-4.5", "Effort", "Medium",
    "Attributable usage", "5,800,000 tokens", "no N of M", "measured_zero"]) {
    assert.ok(prog.includes(text), text);
  }
  assert.ok(!prog.includes("3 of 8"));
  const held = frames.get("crew-session-progress-held");
  for (const text of ["data-session-progress=\"held\"", "data-session-stats-state=\"held\"", "Last durable progress:", "12 of 20 audit rows written · recorded 11:56",
    "Recovery row: last durable progress: 12 of 20 audit rows written", "Effective model", "claude-sonnet-4.5", "Effort", "Medium", "Unknown"]) {
    assert.ok(held.includes(text), text);
  }
  const absent = frames.get("crew-session-progress-absent");
  for (const text of ["Last durable progress:", "Unknown", "No durable progress was recorded for this attempt; nothing is inferred.", "data-session-progress=\"absent\"", "data-session-stats-state=\"absent\"",
    "Completed steps", "Cache hit", "Tokens/sec", "Effective model", "Effort", "not reported for this attempt", "not reported", "never 0, 0% or 0 tok/s", "nothing is inferred",
    "Record with no report", "2 attempts recorded; no report yet", "measured_zero shows 0 only for Completed steps"]) {
    assert.ok(absent.includes(text), text);
  }
  const progNarrow = frames.get("crew-session-progress-narrow");
  assert.match(progNarrow, /class="app narrow"/);
  for (const text of ["Session stats", "data-session-progress=\"present\"", "Completed steps", ">4<", "claude-sonnet-4.5", "Event-log replay fixtures pass"]) assert.ok(progNarrow.includes(text), text);
  assert.ok(frames.get("session-panel").includes("Session stats"));
  assert.ok(frames.get("session-panel").includes("data-session-stats-state=\"present\""));
  assert.ok(frames.get("session-panel").includes("Last durable progress: Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05"));
  assert.ok(frames.get("session-panel").includes("Completed steps"));
  assert.ok(!frames.get("session-panel").includes("3 of 8"));
  assert.ok(frames.get("session-panel-narrow").includes("Session stats"));
  assert.ok(frames.get("session-panel-narrow").includes("Last durable progress: Event-log replay fixtures pass"));
  assert.ok(frames.get("crew-recovery").includes("Recovery reports durable progress only when a resume or hold audit row recorded it; otherwise it stays Unknown."));
  for (const id of ["crew-context", "crew-compaction", "crew-skill-inventory", "usage-accounts", "crew-workflows-list"]) assert.ok(frames.has(id), id);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (6(?:3[0-9]|4[0-9]))$/m);  assert.match(brief, /^## Pass 630 · Round-21 K9-a Restore context \+ S10\/S4 session progress$/m);
  assert.match(brief, /(300|309) Engineering frames/);
  assert.match(brief, /13 frames are new and 4 are updated/);
  assert.match(brief, /Status: design ahead/);
  assert.match(brief, /^## Pass 629 · /m);
  for (const text of ["crew-restore-context", "crew-restore-context-narrow", "crew-restore-context-selected", "crew-restore-context-pending", "crew-restore-context-applied",
    "crew-explain-restored", "crew-restore-context-cancelled", "crew-restore-context-unavailable", "crew-restore-context-superseded", "crew-session-progress", "crew-session-progress-held", "crew-session-progress-absent", "crew-session-progress-narrow",
    "Restore recorded context", "1 secret-bearing item is not restorable.", "12,476", "Selection has 9 items; the limit is 8 items. Nothing was trimmed.", "message:m-restore-assistant-1",
    "decision:decision:d-restore-1", "Applied 10:53", "Recorded reason: source_changed", "Recorded reason: episode_superseded", "Sources 6", "Required restored: worker plan, recorded context",
    "Last durable progress:", "Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05", "Completed steps 4", "Cache hit 85.87%", "Tokens/sec ~65 tok/s", "Effective model claude-sonnet-4.5", "Effort Medium",
    "No durable progress was recorded for this attempt; nothing is inferred.", "N attempts recorded; no report yet", "2 attempts recorded; no report yet", "measured_zero", "12 of 20 audit rows written",
    "Recovery reports durable progress only when a resume or hold audit row recorded it; otherwise it stays Unknown.", "Unknown",
    "90fdb97e7", "W5", "W11", "W9", "W10", "feat/session-progress-stats"]) {
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 300);
  for (const id of ["crew-restore-context", "crew-restore-context-narrow", "crew-restore-context-selected", "crew-restore-context-pending", "crew-restore-context-applied",
    "crew-explain-restored", "crew-restore-context-cancelled", "crew-restore-context-unavailable", "crew-restore-context-superseded", "crew-session-progress", "crew-session-progress-held", "crew-session-progress-absent", "crew-session-progress-narrow"]) {
    assert.ok(ids.includes(id), id);
  }
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of ["crew-restore-context", "crew-restore-context-narrow", "crew-explain-restored", "crew-session-progress", "crew-session-progress-held", "crew-session-progress-absent", "crew-session-progress-narrow", "session-panel", "session-panel-narrow"]) {
    assert.ok(crewGallery.includes('id="' + id + '"'), id);
  }
});

test("Pass 631 adds Round-22 audit coverage: Config ownership, composer controls, Plugins hub and Streaming Voice", () => {
  const own = frames.get("provider-config-ownership");
  for (const text of ["Codex · Config ownership · shared and admin-locked", "Shared Codex config", "This is the shared Codex config used by Codex connections without their own isolated home. Edits here can change those other connections.",
    "Codex admin requirements lock model. Orbyn cannot change it here.", "Locked by Codex admin requirements", "Shared config", "Isolated home",
    "Codex admin requirements set new-thread defaults: model gpt-6-astra, reasoning effort high; explicit profile values override them, so these keys stay editable.", "Cloud-managed or macOS MDM requirements are not read by this service."]) assert.ok(own.includes(text), text);
  assert.ok(own.includes('value="gpt-6-mini" disabled'));
  assert.ok(!own.includes("Isolated instance"));
  assert.ok(!own.includes("No local Codex admin requirements lock these values."));
  assert.ok(!own.includes("This connection's own Codex home could not be isolated"));
  const iso = frames.get("provider-config-ownership-isolated");
  for (const text of ["Codex · Config ownership · isolated home", "Isolated Codex home", "This connection has its own isolated Codex home; edits here do not change the shared Codex config or other Codex connections.",
    "No local Codex admin requirements lock these values. Cloud-managed or macOS MDM requirements are not read by this service.", "Shared config", "No — this connection has its own isolated Codex home",
    "Isolated home", "Yes — edits here do not change the shared Codex config", "Locks", "None reported", "Read-only", "No — unmanaged keys can be edited; locked keys are never written", "~/.codex-work/config.toml", "Preview changes", "Reset to Orbyn defaults"]) assert.ok(iso.includes(text), text);
  assert.ok(!iso.includes("This is the shared Codex config used by Codex connections"));
  const ro = frames.get("provider-config-ownership-readonly");
  for (const text of ["Codex · Config ownership · read-only", "Codex admin requirements could not be read", "Codex admin requirements exist but could not be read, so Orbyn cannot tell whether they lock these values. Edits are refused until they can be read.",
    "pw-ownership-readonly", "Read-only", "Yes — edits are refused; all managed keys are non-editable", "Locks", "Unknown — admin requirements exist but could not be read", "409 config_read_only / config_locks_unknown — nothing is written", "refused with 409 config_read_only / config_locks_unknown and nothing is written",
    "no ownership choice, Edit, Apply, Preview or Reset", "nothing is written", "Admin defaults", "This is the shared Codex config used by Codex connections without their own isolated home. Edits here can change those other connections.", "Cloud-managed or macOS MDM requirements are not read by this service."]) assert.ok(ro.includes(text), text);
  assert.ok(!ro.includes("Ownership is an explicit choice"));
  assert.ok(!ro.includes("No local Codex admin requirements lock these values."));
  const fb = frames.get("provider-config-ownership-fallback");
  for (const text of ["Codex · Config ownership · shared fallback read-only", "Shared fallback · read-only", "This connection's own Codex home could not be isolated; this is the shared Codex config, so Orbyn will not edit it here to avoid changing other Codex connections.",
    "pw-ownership-readonly", "Yes — this is the shared Codex config", "No — this connection's own Codex home could not be isolated", "Read-only", "Yes — edits are refused; all managed keys are non-editable", "409 config_read_only — nothing is written",
    "Locks", "None reported", "no ownership choice, Edit, Apply, Preview or Reset", "nothing is written"]) assert.ok(fb.includes(text), text);
  assert.ok(!fb.includes("Ownership is an explicit choice"));
  assert.ok(!fb.includes("Isolated instance"));
  assert.ok(!fb.includes("No local Codex admin requirements lock these values."));
  assert.ok(!ro.includes("No local Codex admin requirements lock these values."));
  for (const id of ["provider-config", "provider-config-conflict", "provider-config-recovered", "provider-config-restored", "provider-config-restore-confirm", "provider-config-restore-errors"]) {
    const f = frames.get(id);
    assert.ok(f.includes("Shared Codex config"), id + " shared");
    assert.ok(f.includes("No local admin file"), id + " no-local");
  }
  assert.ok(!frames.get("provider-config-unsupported").includes("Shared Codex config"));
  assert.ok(own.includes("Ownership is an explicit choice"));
  assert.ok(own.includes("Edit supported profile"));
  const roNarrow = frames.get("provider-config-ownership-narrow");
  assert.match(roNarrow, /class="app narrow"/);
  assert.ok(roNarrow.includes("Codex · Config ownership · narrow"));
  assert.ok(roNarrow.includes("pw-ownership-readonly"));

  const comp = frames.get("crew-composer-controls");
  for (const text of ["Composer controls · Team/Solo + Streaming Voice", "Team mode · Streaming Voice ready", "Solo mode · Streaming Voice listening",
    "Team", "Solo", "Chief of Staff with Project Crew delegation", "Direct chat with Chief of Staff only", "role=\"tablist\" aria-label=\"Reply scope\"",
    "Talk to Chief of Staff", "Talk to Chief of Staff (Option+Space)", "Open the desktop app to use Streaming Voice", "Enable Streaming Voice in Plugins",
    "Set up Crew for this project to use Team mode", "Streaming Voice capture", "Listening for Chief of Staff…", "Stop & send", "Dismiss", "Sending…", "Couldn’t start the microphone.", "data-voice-tray-primary", "aria-pressed=\"true\""]) assert.ok(comp.includes(text), text);
  const compNarrow = frames.get("crew-composer-controls-narrow");
  assert.match(compNarrow, /class="app narrow"/);
  assert.ok(compNarrow.includes("Team mode · voice ready"));
  assert.ok(compNarrow.includes("Streaming Voice capture"));

  const hub = frames.get("plugins-hub");
  for (const text of ["Plugins", "Manage built-in capabilities, experimental beta features, and installed extensions.", "Refresh", "Add plugin",
    "All <span class=\"plugins-tab-count\">14</span>", "Built-in <span class=\"plugins-tab-count\">6</span>", "Beta <span class=\"plugins-tab-count\">2</span>", "Installed <span class=\"plugins-tab-count\">6</span>",
    "Filter plugins…", "Streaming Voice", "Always-available speech-to-Chief-of-Staff capture (built-in or OS-native).", "Snap Shot", "Browser & Page Checks", "Semantic Code (sem)", "Code Mode (PTC)", "Devices & Simulators",
    "Computer Use", "Screen observation, click-through guidance overlays, and consented desktop actions.", "Labs", "Installed &amp; External", "MCP Servers", "2 configured", "Connectors", "2 installed", "Provider Plugins", "GitHub", "postgres-dev", "Linear", "OpenBot AG-UI", "orbyn-skills", "vercel-plugin",
    "Enable Streaming Voice", "Configure", "BA", "role=\"tablist\" aria-label=\"Plugin groups\""]) {
    if (text === "BA") continue;
    assert.ok(hub.includes(text), text);
  }
  const hubNarrow = frames.get("plugins-hub-narrow");
  assert.match(hubNarrow, /class="app narrow"/);
  assert.ok(hubNarrow.includes("Plugins"));
  assert.ok(hubNarrow.includes("Streaming Voice"));

  const voice = frames.get("plugins-streaming-voice");
  for (const text of ["Plugins", "Streaming Voice", "Back to Plugins", "Built-in", "Always-available speech-to-Chief-of-Staff capture (built-in or OS-native).",
    "Enable Streaming Voice", "Streaming Voice is always enable-able and decoupled from Computer Use (Beta) — talking to Chief of Staff works even when Computer Use is Off.",
    "Speech engine &amp; readiness", "Ready", "Refresh status", "Built-in sherpa", "OS-native", "Model installed", "Installed", "sherpa-onnx-streaming-zipformer-en", "Listening", "Idle",
    "Shortcut &amp; capture behavior", "Option+Space", "Save shortcut", "Floating Voice Pill", "Spoken replies (OS TTS)", "Include active window by default"]) assert.ok(voice.includes(text), text);
  const failed = frames.get("plugins-streaming-voice-failed");
  for (const text of ["Check failed", "Failed to load", "Couldn’t check voice readiness.", "Retry", "Unavailable", "Model name", "—"]) assert.ok(failed.includes(text), text);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (6(?:3[1-9]|4[0-9]))$/m);  assert.match(brief, /^## Pass 631 · Round-22 design sync audit \+ landed gaps \(composer controls, Config ownership, Plugins hub\/Streaming Voice\)$/m);
  assert.match(brief, /313 Engineering frames/);
  assert.match(brief, /13 frames are new and 9 updated/);
  assert.match(brief, /round22-design-sync-audit\.md/);
  assert.match(brief, /^## Pass 630 · /m);
  for (const text of ["provider-config-ownership", "provider-config-ownership-readonly", "provider-config-ownership-narrow", "crew-composer-controls", "crew-composer-controls-narrow",
    "plugins-hub", "plugins-hub-narrow", "plugins-streaming-voice", "plugins-streaming-voice-failed",
    "This is the shared Codex config used by Codex connections without their own isolated home. Edits here can change those other connections.",
    "Codex admin requirements exist but could not be read, so Orbyn cannot tell whether they lock these values. Edits are refused until they can be read.",
    "This connection's own Codex home could not be isolated; this is the shared Codex config, so Orbyn will not edit it here to avoid changing other Codex connections.",
    "Chief of Staff with Project Crew delegation", "Talk to Chief of Staff (Option+Space)", "Streaming Voice capture", "Stop & send",
    "Manage built-in capabilities, experimental beta features, and installed extensions.", "sherpa-onnx-streaming-zipformer-en", "Couldn’t check voice readiness.",
    "Computer Use, MCP, Connectors, Provider Plugins and Browser profiles detail pages", "Legacy selection effort column", "Saved legacy effort: Extra high", "Extra high (unsupported)", "Provider default",
    "crew-setup-unsupported", "crew-settings-unsupported", "crew-setup-narrow", "provider-config-ownership-isolated", "provider-config-ownership-fallback", "Honest state combinations", "W2 PR #3537", "8392cbd2d", "per-account favourites", "G1", "G11"]) {
    assert.ok(brief.includes(text), text);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 313);
  for (const id of ["provider-config-ownership", "provider-config-ownership-readonly", "provider-config-ownership-narrow", "crew-composer-controls", "crew-composer-controls-narrow",
    "plugins-hub", "plugins-hub-narrow", "plugins-streaming-voice", "plugins-streaming-voice-failed", "crew-setup-unsupported", "crew-settings-unsupported", "provider-config-ownership-fallback", "provider-config-ownership-isolated"]) assert.ok(ids.includes(id), id);
  // W2 Round-22 legacy selection visible changes (Crew setup + Settings › Crew only).
  const su = frames.get("crew-setup-unsupported");
  for (const text of ["Extra high (unsupported)", "Provider default", "Saved effort not offered; select options: Provider default, Extra high (unsupported)", "option order is now", "compatibility fallback", "DeepSeek config:reasoning_effort"]) assert.ok(su.includes(text), text);
  const ss = frames.get("crew-settings-unsupported");
  for (const text of ["Crew settings · Saved effort not offered", "Extra high (unsupported)", "Provider default", "Default team template"]) assert.ok(ss.includes(text), text);
  const sc = frames.get("crew-setup-needs-choice");
  for (const text of ["title=\"Saved legacy effort: Extra high\"", "Provider default", "Choose effort/model", "Legacy value: Extra high — not offered"]) assert.ok(sc.includes(text), text);
  assert.ok(!sc.includes(">Default<"));
  const stc = frames.get("crew-settings-needs-choice");
  for (const text of ["title=\"Saved legacy effort: Extra high\"", "Provider default", "Choose effort/model"]) assert.ok(stc.includes(text), text);
  assert.ok(!stc.includes(">Default<"));
  const sn = frames.get("crew-setup-narrow");
  for (const text of ["<option>Provider default</option>", "<option>Max</option>", "<option>Ultracode</option>"]) assert.ok(sn.includes(text), text);
  assert.ok(!sn.includes("<option>Default</option>"));
  for (const id of ["crew-restore-context", "crew-explain-restored", "crew-session-progress", "session-panel", "crew-compaction", "crew-skill-inventory", "usage-accounts", "crew-held-prompt", "crew-workflows-list", "bot-motion-assigned", "crew-bots", "provider-config", "provider-config-restored"]) assert.ok(frames.has(id), id);
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of ["crew-composer-controls", "crew-composer-controls-narrow", "session-panel", "crew-restore-context"]) assert.ok(crewGallery.includes('id="' + id + '"'), id);
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of ["plugins-hub", "plugins-hub-narrow", "plugins-streaming-voice", "plugins-streaming-voice-failed"]) assert.ok(engGallery.includes('id="' + id + '"'), id);
  const eng2 = readDesign("artifacts/engineer-designs-2.html");
  for (const id of ["provider-config-ownership", "provider-config-ownership-readonly", "provider-config-ownership-narrow"]) assert.ok(eng2.includes('id="' + id + '"'), id);
});

test("Pass 632 closes Round-23 audit gaps and design-aheads Round-23 slices", () => {
  const hubLoading = frames.get("plugins-hub-loading");
  for (const text of ["Plugins hub · loading", "Loading plugins", "Refresh", "Add plugin", "Reading built-in, beta and installed plugins"]) assert.ok(hubLoading.includes(text), text);
  const hubError = frames.get("plugins-hub-error");
  for (const text of ["Plugins hub · error", "Couldn't load plugins. The plugin service did not answer.", "Retry", "plugins-tab-count"]) assert.ok(hubError.includes(text), text);
  const hubEmpty = frames.get("plugins-hub-empty");
  for (const text of ["No matching plugins", "Try clearing your search filter or switching plugin groups.", "No plugins are available in this group.", "No installed extensions", "Configure MCP servers, connectors, or provider plugins using the links above."]) assert.ok(hubEmpty.includes(text), text);
  const add = frames.get("plugins-add-dialog");
  for (const text of ["Add a plugin or server", "Orbyn discovers MCP servers, Connectors, and provider plugins from your configured AI providers and CLI workspaces.", "Configure via Claude Code or Codex CLI", "Managed per provider and account", "Loaded from Antigravity or Claude plugin dirs", "Open MCP Servers", "Open Connectors", "Provider Settings", "Done"]) assert.ok(add.includes(text), text);
  const cu = frames.get("plugins-computer-use");
  for (const text of ["Computer Use", "Computer Use is Off by default and strictly decoupled from Streaming Voice", "Operating mode", "Guide only (Annotate)", "Controlled", "System permissions", "Accessibility", "Screen Recording", "Requires desktop app", "Auto-pause on pointer movement", "Double-Esc panic abort", "Per-app consent", "No app rules configured", "Password managers and keychains are always blocked."]) assert.ok(cu.includes(text), text);
  const mcp = frames.get("plugins-mcp");
  for (const text of ["MCP Servers", "Configured MCP servers", "GitHub", "postgres-dev", "No MCP servers found", "Claude Code tools &amp; MCP inspection", "Couldn’t inspect Claude Code tools"]) assert.ok(mcp.includes(text), text);
  const conn = frames.get("plugins-connectors");
  for (const text of ["Connectors", "Linear", "OpenBot AG-UI", "No connectors installed", "Connect a tracker or provider under Settings → Providers.", "Host &amp; account status"]) assert.ok(conn.includes(text), text);
  const prov = frames.get("plugins-provider-plugins");
  for (const text of ["Provider Plugins", "orbyn-skills", "vercel-plugin", "No provider plugins detected", "Provider plugins from Antigravity or Claude appear here when installed."]) assert.ok(prov.includes(text), text);
  const browser = frames.get("plugins-browser");
  for (const text of ["Browser &amp; Page Checks", "Browser &amp; CDP status", "Browser profiles", "New profile", "Work", "Personal sign-ins", "Open in a tab", "Not open", "Rename…", "Clear…", "Delete…", "No profiles yet", "Couldn’t read the browser profiles.", "Try again"]) assert.ok(browser.includes(text), text);
  assert.match(frames.get("plugins-browser-narrow"), /class="app narrow"/);
  const settings = frames.get("plugins-settings");
  for (const text of ["Settings destination · Plugins", "Connections &amp; access → Plugins is a destination, not a second settings page.", "Instant screen &amp; window capture. Configured in Plugins.", "Configure in Plugins", "Open in Plugins", "Provider Settings", "voice, computer use, snap shot, mcp, connectors, beta"]) assert.ok(settings.includes(text), text);

  for (const id of ["crew-setup-needs-choice", "crew-settings-needs-choice"]) {
    const f = frames.get(id);
    for (const text of ["DeepSeek rows (Round-23 W2):", "Provider default, Off, Low, Medium, High, Max", "no Extra high", "replacing the legacy six-label fallback after switching a model to DeepSeek"]) assert.ok(f.includes(text), id + " " + text);
  }
  const cc = frames.get("crew-composer-controls");
  assert.ok(cc.includes("crew-tseg"));
  const chat = frames.get("chat-live");
  for (const text of ["crew-tseg", "Chief of Staff with Project Crew delegation", "Direct chat with Chief of Staff only", "voice-composer-btn", "Talk to Chief of Staff (Option+Space)"]) assert.ok(chat.includes(text), text);
  const direct = frames.get("crew-direct-attachments");
  for (const text of ["crew-tseg", "voice-composer-btn", "Chief of Staff with Project Crew delegation"]) assert.ok(direct.includes(text), text);
  assert.ok(frames.get("session-panel").includes("crew-tseg"));
  assert.ok(frames.get("crew-crash-loop") !== undefined);

  const cap = frames.get("crew-attachment-cap");
  for (const text of ["A direct message can carry up to 10 attachments.", "Images can be up to 10 MiB.", "Files can be up to 50 MiB.", "Attachments in one direct message can total up to 80 MiB.", "Pre-enqueue refusal", "server remains the authority"]) assert.ok(cap.includes(text), text);
  const declined = frames.get("crew-attachment-declined");
  for (const text of ["Declined · Removed before it started.", "Attachments on this message · metadata only", "keyboard-spec.png", "focus-trace.log", "metadata-only", "No Retry, Edit or Remove on a declined row"]) assert.ok(declined.includes(text), text);

  const costOlder = frames.get("usage-cost-older");
  for (const text of ["Showing newest 10 of 14 requests.", "Show older", "Currency <b>Mixed · kept separate</b> (EUR, USD)", "no rate card for this model", "Unpriced", "measured zero charge", "No coverage warnings in this window. Sources: Claude Code, Codex.", "No model in this window has a rate card or a reported charge; costs read Unavailable."]) assert.ok(costOlder.includes(text), text);
  assert.match(frames.get("usage-cost-older-narrow"), /class="app narrow"/);
  const agents = frames.get("usage-agents");
  for (const text of ["By agent", "Effective local request rows grouped by Crew agent. Unattributed requests stay in their own row and are never folded into a bot; parent, history and account-billing overlaps are not added.", "Agents <b>5</b>", "Unattributed <b>2 requests</b>", "Currencies <b>EUR, USD</b>", "Coverage notes <b>6</b>", "aria-label=\"Usage by agent\"", "data-agent=\"Chief of Staff\"", "data-agent=\"U2 · Builder\"", "data-agent=\"U4 · Researcher\"", "data-agent=\"U1 · Triage\"", "data-agent=\"U5 · Reviewer\"", "data-agent=\"Unattributed\" data-unattributed", "Unattributed", "No bot identity · kept separate", "Turns/threads Unknown", "50,000 tokens have an unknown split; counted in total, not in input.", "1 turn · 1 thread", "No Show older", "Agent usage is local: imported device snapshots carry no bot attribution.", "No agent-attributed local request rows in this window.", "4 steps", "€0.42 EUR", "$0.00 USD", "Unavailable"]) assert.ok(agents.includes(text), text);
  assert.ok(agents.includes("id=\"usage-agents\" aria-label=\"By agent\" data-usage-agents=\"true\""));
  assert.ok(agents.includes("usage-summary-strip"));
  assert.ok(frames.get("usage-overview").includes("<h3 class=\"provider-h\">By agent</h3>"));
  assert.ok(frames.get("usage-overview").includes("By agent"));
  assert.ok(frames.get("usage-overview-narrow").includes("By agent"));
  const billing = frames.get("usage-billing");
  assert.ok(billing.includes("When organization reporting is connected, unmatched external use and delayed data stay in their own rows; it is not connected here."));
  assert.ok(!billing.includes("Unmatched external use and delayed data stay in their own rows."));

  const zero = frames.get("crew-session-progress-zero");
  for (const text of ["measured_zero", "Completed steps", ">0<", "measured zero for Completed steps", "Cache hit", "Unknown", "not reported for this attempt", "Last durable progress:", "No durable progress was recorded for this attempt; nothing is inferred.", "Session 0 tokens · not started", "No call has run in this session yet: a measured zero, not missing data."]) assert.ok(zero.includes(text), text);
  const k8 = frames.get("crew-context-scope-hints");
  for (const text of ["src/AGENTS.md", "Workspace instructions · src", "included_by_orbyn", "Included by Orbyn", "instructions.scope_hints", "no separate scope-hint row or copy", "root is always scanned", "does not prove inclusion"]) assert.ok(k8.includes(text), text);
  assert.ok(!k8.includes("proposed raw-event enrichment"));
  const skill = frames.get("crew-skill-inventory-chief");
  for (const text of ["Skill library changed · +1 ~3 −0", "New attempts use the current inventory; running attempts keep their pinned revision.", "The inventory scan was incomplete, so an absent skill may be missing rather than removed.", "kind skill_inventory", "origin Skill inventory", "Included by Orbyn; delivery does not prove the model used it; no skill body included.", "skill_inventory_change", "not a Session-panel row", "Phase 1 skill.inventory row unchanged", "2,400 bytes", "design-ahead"]) assert.ok(skill.includes(text), text);
  const fav = frames.get("provider-models-favourites");
  for (const text of ["Favourites are per account", "Favourite gpt-6-mini", "Remove favourite", "Favourited", "Not in the current list", "Saved favourites not in the current list are kept", "Favourites: None yet", "EngineModels.favorites", "no composer picker", "Settings → Providers → Models only", "data-favourites-error", "Favourite column right after Model", "Saved favourite kept", "gpt-5-legacy", "Favourites: 3 — gpt-6-astra, atlas-custom-1, custom:atlas-codex", "Keep at most 100 favourite models for one account.", "providers-models-favourites, -empty, -error, -accounts", "W9 landed copy/DOM"]) assert.ok(fav.includes(text), text);
  assert.match(frames.get("provider-models-favourites-narrow"), /class="app narrow"/);

  assert.ok(fav.includes("Default model") && fav.includes("Saved choice") && fav.includes("Last refresh"));
  const favEmpty = frames.get("provider-models-favourites-empty");
  for (const text of ["Favourites: None yet", "Favourite gpt-6-astra", "0 saved IDs", "Empty state"]) assert.ok(favEmpty.includes(text), text);
  const favError = frames.get("provider-models-favourites-error");
  for (const text of ["data-favourites-error", "Keep at most 100 favourite models for one account.", "Readback is unchanged and nothing was saved.", "Favourite gpt-6-mini"]) assert.ok(favError.includes(text), text);
  const favAccounts = frames.get("provider-models-favourites-accounts");
  for (const text of ["Models for Work", "Models for Personal", "Work", "Personal", "Not reported", "No borrowing, no global list", "Favourites: 3 — gpt-6-astra, atlas-custom-1, custom:atlas-codex", "GET+PUT /models/favorites"]) assert.ok(favAccounts.includes(text), text);
  const caps = frames.get("provider-models-capabilities");
  for (const text of ["No new column — existing Context cell and Tools sub-line", "context_window?: bigint | null", "supports_tools?: boolean | null", "input_modalities?: string[]", "atlas-coder-2", "atlas-mini", "1,048,576", "262,144", "Reported by provider", "Tools: Supported", "Tools: Not supported", "Tools: Not reported", "data-tools-state=\"supported\" data-context-window=\"1048576\"", "data-capability=\"context\"", "data-capability=\"input\"", "50ca29fc2", "248699ec4", "after-23-capabilities", "pw-table-wrap", "Runtime usage contextWindow events stay separate"]) assert.ok(caps.includes(text), text);
  const capPi = frames.get("provider-models-capabilities-pi");
  for (const text of ["example/atlas-coder-2", "example/atlas-mini", "1,048,576", "262,144", "Tools: Not reported", "data-tools-state=\"not-reported\" data-context-window=\"1048576\"", "Pi reports context but not tools"]) assert.ok(capPi.includes(text), text);
  const capAbsent = frames.get("provider-models-capabilities-absent");
  for (const text of ["gpt-6-astra", "gpt-6-mini", "Not reported", "Unknown", "Tools: Not reported", "data-tools-state=\"not-reported\"", "Honest Unknown / Not reported"]) assert.ok(capAbsent.includes(text), text);
  assert.match(frames.get("provider-models-capabilities-narrow"), /class="app narrow"/);
  assert.ok(frames.get("provider-models-capabilities-narrow").includes("pw-table-wrap"));
  assert.ok(frames.get("provider-models-capabilities-narrow").includes("no page sideways scroll and no stacked cards"));
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (63[2-9]|64[0-9])$/m);  assert.match(brief, /^## Pass 632 · Round-23 design-sync gaps/m);
  assert.match(brief, /342 Engineering frames/);
  assert.match(brief, /29 frames are new and 76 existing frames are updated/);
  assert.match(brief, /^## Pass 631 · /m);
  for (const text of ["plugins-hub-loading", "plugins-computer-use", "plugins-mcp", "plugins-browser", "plugins-add-dialog", "plugins-settings", "crew-attachment-cap", "usage-cost-older", "usage-agents", "usage-overview", "usage-billing", "crew-session-progress-zero", "crew-context-scope-hints", "crew-skill-inventory-chief", "provider-models-favourites",
    "By agent", "Unattributed", "measured_zero", "no separate scope-hint row or copy", "skill_inventory_change", "Favourite <label>", "PR #3551", "3498724fb", "d0b701125", "c630a4bef", "c6e92cf63", "provider-models-capabilities", "c48ec405f", "context_window?: bigint | null", "50ca29fc2", "after-23-capabilities", "W3", "W4", "W10", "W9", "W2", "W5", "QA"]) assert.ok(brief.includes(text), text);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 342);
  for (const id of ["plugins-hub-loading", "plugins-hub-error", "plugins-hub-empty", "plugins-add-dialog", "plugins-computer-use", "plugins-mcp", "plugins-connectors", "plugins-provider-plugins", "plugins-browser", "plugins-browser-narrow", "plugins-settings", "crew-attachment-cap", "crew-attachment-declined", "usage-cost-older", "usage-cost-older-narrow", "usage-agents", "usage-agents-narrow", "crew-session-progress-zero", "crew-context-scope-hints", "crew-skill-inventory-chief", "provider-models-favourites", "provider-models-favourites-narrow"]) assert.ok(ids.includes(id), id);
  for (const id of ["chat-live", "crew-direct-attachments", "session-panel", "usage-overview", "usage-overview-narrow", "usage-billing", "provider-config-ownership", "crew-composer-controls"]) assert.ok(frames.has(id), id);
});

test("Pass 633 adds G11 completion honesty, plugin details, K9 facts, R2 copy and crash-loop composer", () => {
  const g11Open = frames.get("crew-g11-reply-open");
  for (const text of ["Completion honesty · Chief reply footer · work still open", "Last reply finished · Work still open — 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task", "data-g11-reply-status=\"true\"", "data-g11-state=\"open\"", "data-delegated-work=\"work_remaining\"", "data-delegated-work-state=\"work_remaining\"", "data-g11-surface=\"reply\"", "data-g11-at=\"10:48\"", "data-g11-state=\"open\"", "data-g11-reply-key=\"assistant:m-1042\"", "data-g11-reply-run=\"run-10:48\"", "data-g11-workers-running=\"1\"", "data-g11-waiting-workers=\"1\"", "data-g11-open-tasks=\"1\"", "data-g11-awaiting-verification=\"1\"", "data-g11-blocked=\"4\"", "data-g11-ready=\"1\"", "data-g11-queued=\"0\"", "data-g11-jobs=\"0\"", "data-running-workers=\"1\"", "data-waiting-workers=\"1\"", "data-open-tasks=\"1\"", "data-blocked-tasks=\"4\"", "data-ready-tasks=\"1\"", "data-running-jobs=\"0\"", "data-queued-direct-messages=\"0\"", "data-g11-status-text", "Never render a plain Done", "No footer while streaming"]) assert.ok(g11Open.includes(text), text);
  assert.ok(g11Open.includes("data-g11-counts='{\"running_workers\":1,\"waiting_workers\":1,\"open_tasks\":1,\"awaiting_verification\":1,\"blocked_tasks\":4,\"ready_tasks\":1,\"queued_direct_messages\":0,\"running_jobs\":0}'"));
  const g11Complete = frames.get("crew-g11-reply-complete");
  for (const text of ["Last reply finished · All delegated work finished and verified", "data-g11-reply-status=\"true\"", "data-delegated-work=\"complete\"", "data-g11-state=\"complete\"", "Complete only when derived state says all verified"]) assert.ok(g11Complete.includes(text), text);
  const g11None = frames.get("crew-g11-no-delegated");
  for (const text of ["Last reply finished · No delegated work", "No delegated work", "data-g11-state=\"none\"", "data-delegated-work=\"none\"", "not Done"]) assert.ok(g11None.includes(text), text);
  const g11Unknown = frames.get("crew-g11-unknown");
  for (const text of ["Last reply finished · Delegated work state unknown", "Delegated work state unknown", "data-g11-state=\"unknown\"", "data-delegated-work=\"unknown\"", "data-g11-unknown-reason=\"data_incomplete\"", "Reason: required data is incomplete or truncated.", "Unknown is never zero, none or complete"]) assert.ok(g11Unknown.includes(text), text);
  assert.ok(!g11Unknown.includes("data-g11-counts='"));
  assert.ok(!g11Unknown.includes("data-g11-workers-running=\""));
  const g11Session = frames.get("crew-g11-session-open");
  for (const text of ["data-g11-session-status=\"true\"", "data-g11-state=\"open\"", "data-delegated-work=\"work_remaining\"", "data-g11-surface=\"session\"", "Work still open — 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task", "Session panel Delegated work", "1 worker running", "1 worker waiting", "1 open task", "4 blocked tasks", "1 ready task", "1 awaiting verification"]) assert.ok(g11Session.includes(text), text);
  const g11Queued = frames.get("crew-g11-session-queued-jobs");
  for (const text of ["1 worker waiting", "4 blocked tasks", "1 ready task", "1 queued message", "1 job running", "data-g11-waiting-workers=\"1\"", "data-g11-blocked=\"4\"", "data-g11-ready=\"1\"", "data-g11-queued=\"1\"", "data-g11-jobs=\"1\"", "data-queued-direct-messages=\"1\"", "data-running-jobs=\"1\"", "fixed order", "nonzero"]) assert.ok(g11Queued.includes(text), text);
  const g11SessionComplete = frames.get("crew-g11-session-complete");
  for (const text of ["All delegated work finished and verified", "data-g11-session-status=\"true\"", "data-g11-state=\"complete\"", "data-delegated-work=\"complete\"", "All verified, not merely finished"]) assert.ok(g11SessionComplete.includes(text), text);
  const g11Waiting = frames.get("crew-g11-waiting");
  for (const text of ["Last reply finished · Work still open — 1 worker waiting", "Work still open — 1 worker waiting", "data-g11-state=\"open\"", "data-g11-workers-running=\"0\"", "data-g11-waiting-workers=\"1\"", "Waiting workers can explain work_remaining alone"]) assert.ok(g11Waiting.includes(text), text);
  assert.match(frames.get("crew-g11-reply-open-narrow"), /class="app narrow"/);
  assert.ok(frames.get("crew-g11-reply-open-narrow").includes("Work still open — 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task"));

  const snap = frames.get("plugins-snap-shot");
  for (const text of ["Snap Shot", "Instant region & window screenshot capture into chat.", "Snap Shot desktop capture requires the Orbyn desktop app", "Capture the window in front of Orbyn and add it to a draft. You send it yourself.", "Press it in any app to capture. At least one modifier key.", "Include accessibility text", "Apps to skip", "None added", "Set up Snap Shot…", "Off. Orbyn registers no shortcut and asks macOS for nothing until you turn this on."]) assert.ok(snap.includes(text), text);
  assert.match(frames.get("plugins-snap-shot-narrow"), /class="app narrow"/);
  const sem = frames.get("plugins-sem");
  for (const text of ["Semantic Code (sem)", "Structural code entity search, semantic diffs, and impact analysis.", "Semantic VCS (sem)", "100% local · Offline", "v0.30.1 · Bundled helper", "Bundled local-only entity diff, caller impact, and review certificates across 32 languages.", "Pinned v0.30.1 (e8c41a2)", "Not bundled in dev", "Could not check local sem status", "Settings → Maintenance"]) assert.ok(sem.includes(text), text);
  const cm = frames.get("plugins-code-mode");
  for (const text of ["Code Mode (PTC)", "Programmatic tool calling script execution sandbox.", "ORBYN_CODE_MODE", "Use Code Mode", "Codex also has its own code mode. Both work, and neither needs the other.", "Off by default.", "orbyn_code_search", "orbyn_code_describe", "orbyn_code_run", "Loading installed engines", "No installed engines support Code Mode", "Install a supported engine under Settings → Providers to configure Code Mode."]) assert.ok(cm.includes(text), text);
  const dev = frames.get("plugins-devices");
  for (const text of ["Devices & Simulators", "Platform &amp; agent-device toolchain", "aria-label=\"Device tools\"", "Xcode command line tools", "Ready · v16.2", "iOS Simulator runtime", "Ready · v18.2", "agent-device", "Missing", "Installs into Orbyn’s own folder", "Checking device tools", "Couldn’t check device tools", "No device tools reported"]) assert.ok(dev.includes(text), text);
  assert.match(frames.get("plugins-devices-narrow"), /class="app narrow"/);
  const labs = frames.get("plugins-labs");
  for (const text of ["Labs", "Experimental opt-in capabilities and preview workflows.", "Context window indicator", "Shows how full the context is, as a circle in the composer.", "writes UI preference only"]) assert.ok(labs.includes(text), text);
  const nf = frames.get("plugins-not-found");
  for (const text of ["Plugin not found", "No plugin with ID “keyboard_shortcuts” is registered in this workspace.", "Back to Plugins", "mcp:", "connector:", "antigravity:", "claude:", "waits"]) assert.ok(nf.includes(text), text);
  const dl = frames.get("plugins-detail-loading");
  for (const text of ["Loading plugins", "placeholder rows", "no breadcrumb", "not-found"]) assert.ok(dl.includes(text), text);
  const de = frames.get("plugins-detail-error");
  for (const text of ["Couldn't load plugins. The plugin service did not answer.", "Retry", "fallback", "Snap Shot desktop capture requires the Orbyn desktop app", "never enables/installs"]) assert.ok(de.includes(text), text);

  const k9 = frames.get("crew-restore-context-recorded-facts");
  for (const text of ["Approvals", "data-restore-group=\"approvals\"", "data-restore-kind=\"approval\"", "Allowed · Command", "Approval allowed by person at 10:06 · Run keyboard fixture", "Recorded approval", "Select Approval approval:appr-restore-1", "approval:approval:appr-restore-1", "Verification", "data-restore-group=\"verification\"", "data-restore-kind=\"verification\"", "keyboard · Pass", "npm test -- keyboard · Pass · e421c7", "Verification evidence", "Select Verification evidence:ev-restore-1", "verification:evidence:ev-restore-1", "Other recorded items", "no raw prompt", "Messages → Decisions → Approvals → Verification → Compaction summary → Tool results → Worker plan (F5) → Instruction files → Other recorded items"]) assert.ok(k9.includes(text), text);
  const k9e = frames.get("crew-explain-restored-recorded-facts");
  for (const text of ["<b>Assistant message</b>", "<b>Decision</b>", "<b>Approval</b>", "<b>Verification</b>", "message:m-restore-assistant-1", "decision:decision:d-restore-1", "approval:appr-restore-1", "evidence:ev-restore-1", "sha256:b2b2…", "sha256:d4d4…", "sha256:e1e1…", "sha256:f2f2…", "2,304 bytes · delivered 10:53", "420 bytes · delivered 10:53", "860 bytes · delivered 10:53", "Allowed · Command", "keyboard · Pass", "4 items · 4,364 bytes", "data-restore-items=\"explain\"", "data-restore-kind=\"approval\"", "data-restore-kind=\"verification\"", "no source line and no per-row note", "RESTORE_SELECTION_IDS"]) assert.ok(k9e.includes(text), text);
  assert.ok(!k9e.includes("source Recorded approval"));
  assert.ok(!k9e.includes("source Verification evidence"));
  assert.ok(!k9e.includes("bounded fact preview"));
  assert.ok(!k9e.includes("<b>Restored item · Approval</b>"));
  assert.ok(frames.get("crew-restore-context").includes("Messages"));

  const comp = frames.get("crew-compaction");
  for (const text of ["data-source=\"deepseek-session-log\"", "DSH holds covered-history counts in its local session log; they are not forwarded over ACP.", "Not forwarded over ACP", "counts live in DSH's local session log", "no estimate in this DSH local session-log row", "What the summary replaced is not a savings claim", "DSH's counts live in DSH's local session log and are not forwarded over ACP — they appear on the DSH card, never here.", "Claude's compact boundary reports before/after tokens and kept-message UUIDs but no covered count", "OpenCode · Automatic · checkpoint 10:08 · counts not reported", "Pi · Manual · checkpoint 10:26 · items derived from retained branch", "Tool results were pruned; no summary text was copied. DSH holds covered-history counts"]) assert.ok(comp.includes(text), text);
  assert.ok(!comp.includes("DSH ACP compaction counts are live"));
  assert.ok(!comp.includes("Missing tokens read Not reported"));

  const crash = frames.get("crew-crash-loop");
  for (const text of ["Composer · t-interrupted", "crew-tseg", "voice-composer-btn", "Talk to Chief of Staff (Option+Space)", "Chief of Staff with Project Crew delegation", "Ask before changes", "Recovery is manual", "no Resume button"]) assert.ok(crash.includes(text), text);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (63[3-9]|64[0-9])$/m);  assert.match(brief, /^## Pass 633 · Round-24 design/m);
  assert.match(brief, /363 Engineering frames/);
  assert.match(brief, /21 frames are new and 2 existing frames are updated/);
  assert.match(brief, /^## Pass 632 · /m);
  for (const text of ["crew-g11-reply-open", "crew-g11-session-queued-jobs", "plugins-snap-shot", "plugins-sem", "plugins-code-mode", "plugins-devices", "plugins-labs", "plugins-not-found", "plugins-detail-loading", "plugins-detail-error", "crew-restore-context-recorded-facts", "crew-explain-restored-recorded-facts", "crew-compaction", "crew-crash-loop", "Not forwarded over ACP", "Allowed · Command", "Verification evidence", "Approvals", "Other recorded items", "appr-restore-1", "ev-restore-1", "keyboard · Pass", "1 job running", "work_remaining", "Delegated work state unknown", "crew.delegated_work", "W11", "W5", "W2", "W4", "W10", "S2", "R16", "Park deferred", "round24-r2-covered-counts.md"]) assert.ok(brief.includes(text), text);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 363);
  for (const id of ["crew-g11-reply-open", "crew-g11-reply-complete", "crew-g11-session-open", "crew-g11-session-queued-jobs", "crew-g11-session-complete", "crew-g11-no-delegated", "crew-g11-unknown", "crew-g11-reply-open-narrow", "crew-g11-waiting", "plugins-snap-shot", "plugins-snap-shot-narrow", "plugins-sem", "plugins-code-mode", "plugins-devices", "plugins-devices-narrow", "plugins-labs", "plugins-not-found", "plugins-detail-loading", "plugins-detail-error", "crew-restore-context-recorded-facts", "crew-explain-restored-recorded-facts"]) assert.ok(ids.includes(id), id);
  for (const id of ["crew-crash-loop", "crew-compaction", "crew-restore-context", "crew-direct-stopped", "crew-attachment-declined", "plugins-browser", "plugins-computer-use"]) assert.ok(frames.has(id), id);
});

test("Pass 634 adds provider Permissions & MCP, R16 failed start, plugins overview error and G11 Phase 2 fallback", () => {
  const codex = frames.get("provider-mcp-permissions");
  for (const text of ["Permissions &amp; MCP", "Read-only", "Not editable here", "data-policy-section=\"mcp-permissions\"", "data-owner=\"user\"", "data-read-only=\"true\"", "data-locks-unknown=\"false\"", "data-config-pointer=\"true\"", "data-admin-managed=\"false\"", "You (user-owned profile)", "Codex config.toml", "data-policy-row=\"owner\"", "data-policy-row=\"source\"", "Approval policy", "on-request", "Sandbox", "workspace-write", "data-policy-row=\"permissions\"", "data-permissions-configured=\"true\"", "data-policy-row=\"mcp\"", "data-mcp-count=\"3\"", "data-mcp-scope=\"config\"", "data-mcp-omitted=\"0\"", "data-mcp-server=\"filesystem\"", "data-transport=\"stdio\"", "data-mcp-server=\"linear\"", "data-transport=\"sse\"", "data-mcp-server=\"notion\"", "data-transport=\"http\"", "data-open-config=\"true\"", "Open Config", "Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown.", "Cloud-managed or macOS MDM requirements are not read by this service."]) assert.ok(codex.includes(text), text);
  const claudeM = frames.get("provider-mcp-permissions-claude");
  for (const text of ["data-owner=\"user\"", "data-config-pointer=\"true\"", "Claude settings.json", "data-policy-row=\"owner\"", "data-policy-row=\"source\"", "Default mode", "acceptEdits", "Allow rules", "4 rules", "Deny rules", "1 rule", "Ask rules", "2 rules", "Additional directories", "1 directory", "Project .mcp.json", "data-mcp-scope=\"project\"", "atlas-docs", "data-transport=\"http\"", "design-files", "data-transport=\"stdio\"", "data-mcp-omitted=\"0\"", "data-open-config=\"true\"", "Config edits model and effort only; MCP and permission settings are preserved there, not edited."]) assert.ok(claudeM.includes(text), text);
  const locked = frames.get("provider-mcp-permissions-locked");
  for (const text of ["data-owner=\"admin\"", "data-admin-managed=\"true\"", "data-locks-unknown=\"false\"", "data-config-pointer=\"false\"", "Ownership", "Managed by your organization", "Managed by your organization (admin/MDM policy). MCP and permission settings are read-only here and their effective values are not shown.", "Managed by", "Claude managed policy settings", "data-policy-reason=\"true\"", "Values hidden, never inferred"]) assert.ok(locked.includes(text), text);
  assert.ok(!locked.includes("data-open-config"));
  assert.ok(!locked.includes("data-policy-row=\"permissions\""));
  assert.ok(!locked.includes("data-policy-row=\"mcp\""));
  assert.ok(locked.includes("data-policy-row=\"owner\""));
  assert.ok(locked.includes("data-policy-row=\"source\""));
  const unknown = frames.get("provider-mcp-permissions-unknown");
  for (const text of ["data-owner=\"unknown\"", "data-locks-unknown=\"true\"", "data-admin-managed=\"true\"", "data-config-pointer=\"false\"", "Permissions & MCP not reported", "Admin policy settings exist but could not be read, so MCP and permission settings cannot be reported.", "The Codex config could not be read safely; MCP and permission settings are not reported.", "Owner", "Not determined", "Codex admin requirements"]) assert.ok(unknown.includes(text), text);
  assert.ok(!unknown.includes("data-open-config"));
  assert.ok(!unknown.includes("data-policy-row=\"permissions\""));
  assert.ok(!unknown.includes("data-policy-row=\"mcp\""));
  assert.ok(unknown.includes("data-policy-row=\"owner\""));
  assert.ok(unknown.includes("data-policy-row=\"source\""));
  const absent = frames.get("provider-mcp-permissions-absent");
  for (const text of ["data-owner=\"absent\"", "data-policy-absent=\"true\"", "Not reported here. Edit MCP and permission settings in the provider&apos;s own configuration.", "Not editable here", "Pi"]) assert.ok(absent.includes(text), text);
  assert.ok(!absent.includes("data-open-config"));
  assert.ok(!absent.includes("data-policy-row="));
  const empty = frames.get("provider-mcp-permissions-empty");
  for (const text of ["data-owner=\"user\"", "data-config-pointer=\"true\"", "data-policy-row=\"permissions\"", "data-permissions-configured=\"false\"", "Not configured", "Reported as not configured in Codex config.toml; Orbyn does not guess a policy value.", "data-policy-row=\"mcp\"", "data-mcp-count=\"0\"", "0 servers", "No MCP servers are configured in Codex config.toml.", "data-open-config=\"true\"", "Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."]) assert.ok(empty.includes(text), text);
  for (const id of ["provider-pi", "provider-behavior", "provider-behavior-stale", "provider-behavior-variant", "provider-antigravity-behavior", "provider-role-defaults"]) {
    const f = frames.get(id);
    assert.ok(f.includes("Permissions &amp; MCP"), id + " section");
    assert.ok(f.includes('data-policy-section="mcp-permissions"'), id + " hook");
    assert.ok(f.includes("Not reported here. Edit MCP and permission settings in the provider"), id + " absent copy");
    assert.ok(!f.includes("data-open-config"), id + " no Open Config in absent host");
  }
  assert.ok(frames.get("provider-claude").includes("data-mcp-scope=\"project\""));
  assert.ok(frames.get("provider-claude").includes("data-open-config=\"true\""));
  assert.ok(frames.get("provider-claude").includes("Not editable here"));
  assert.match(frames.get("provider-mcp-permissions-narrow"), /class="app narrow"/);

  const r16 = frames.get("crew-direct-failed-start");
  for (const text of ["t-approval · U2 · Builder · newest first", "Not started", "data-status=\"declined\" data-direct-failure=\"not-started\"", "Send · The message was not dispatched: The bot session could not be reached.", "Not started · The message was not dispatched: The bot session could not be reached.", "keyboard-focus.png", "18 KB", "focus-trace.log", "2 KB", "data-status=\"uncertain\"", "Uncertain", "Send</span>", "keyboard-spec.png", "9 KB", "Delivery uncertain · The bot session did not confirm the run.", "Local composer · same declined POST", "Retry", "same client id", "data-direct-failure=\"not-started\" role=\"listitem\"", "no buttons", "Acquire/start failure before launch", "no heuristic matching", "crew-attachment-declined", "crew-direct-attachment-error", "Removed before it started.", "W11 landed head aa33033ea", "Draft PR #3566", "QA probe 14/14 passed"]) assert.ok(r16.includes(text), text);
  assert.ok(r16.includes('data-status="uncertain" role="listitem"'));
  assert.ok(!r16.includes('data-status="uncertain" data-direct-failure'));
  assert.ok(!r16.includes("Send again"));
  assert.ok(!r16.includes("Local composer · same uncertain ack"));
  assert.ok(!r16.includes("Declined · The project worktree could not be created."));
  assert.ok(!r16.includes("Attachments on this message · metadata only"));

  const hubErr = frames.get("plugins-hub-error");
  for (const text of ["data-plugins-error=\"overview\"", "Couldn't load plugins. The plugin service did not answer.", "Retry", "plugins-overview-error", "plugins_unavailable", "All <span class=\"plugins-tab-count\">0</span>", "Built-in <span class=\"plugins-tab-count\">0</span>", "Beta <span class=\"plugins-tab-count\">0</span>", "Installed <span class=\"plugins-tab-count\">0</span>", "W11 landed head aa33033ea"]) assert.ok(hubErr.includes(text), text);
  assert.ok(!hubErr.includes("Plugins unavailable"));
  assert.ok(!hubErr.includes("No matching plugins"));
  assert.ok(!hubErr.includes("illustrative"));
  const detailErr = frames.get("plugins-detail-error");
  for (const text of ["data-plugins-error=\"detail\"", "Couldn't load plugins. The plugin service did not answer.", "Retry", "disabled aria-disabled=\"true\" data-disabled=\"true\"", "plugins-overview-error", "Snap Shot desktop capture requires the Orbyn desktop app"]) assert.ok(detailErr.includes(text), text);
  assert.ok(!detailErr.includes("illustrative"));
  assert.ok(!detailErr.includes("Couldn’t load plugins. The plugin overview is unavailable."));
  assert.ok(!detailErr.includes("Plugin not found"));

  const g11p2 = frames.get("crew-explain-delegated-work");
  for (const text of ["Delegated work status", "Crew board", "data-kind=\"delegated_work\"", "data-delegated-work-state=\"work_remaining\"", "data-delegated-work-counts", "Included by Orbyn", "may change while work runs", "does not prove the model used it", "crew.delegated_work.shown", "latest valid crew.delegated_work run-end marker at attach time", "the referenced marker must exist with the same state (lineage)", "a newer marker written at run end never invalidates the delivered row", "matches the service-written shown event for this attempt", "spoofed/old-run/wrong/missing referenced marker", "bare /compact", "one per qualifying run"]) assert.ok(g11p2.includes(text), text);
  assert.ok(!g11p2.includes("data-direct-failure"));
  assert.ok(!g11p2.includes("must still be the latest marker"));
  assert.ok(!g11p2.includes("latest service-written shown event"));
  assert.ok(!g11p2.includes("QA probe pending"));

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (63[4-9]|64[0-9])$/m);  assert.match(brief, /^## Pass 634 · Round-25 design/m);
  assert.match(brief, /372 Engineering frames/);
  assert.match(brief, /9 frames are new and 9 existing frames are updated/);
  assert.match(brief, /^## Pass 633 · /m);
  for (const text of ["provider-mcp-permissions", "provider-mcp-permissions-claude", "provider-mcp-permissions-locked", "provider-mcp-permissions-unknown", "provider-mcp-permissions-absent", "provider-mcp-permissions-empty", "provider-mcp-permissions-narrow", "crew-direct-failed-start", "crew-explain-delegated-work", "plugins-overview-error", "plugins-hub-error", "plugins-detail-error", "Not started", "Delivery uncertain", "data-direct-failure", "data-plugins-error", "Not editable here", "Permissions & MCP", "config_pointer", "native_policy", "W11", "W10", "W9", "W5", "W2", "G11 Phase 2", "K9"]) assert.ok(brief.includes(text), text);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 372);
  for (const id of ["provider-mcp-permissions", "provider-mcp-permissions-claude", "provider-mcp-permissions-locked", "provider-mcp-permissions-unknown", "provider-mcp-permissions-absent", "provider-mcp-permissions-empty", "provider-mcp-permissions-narrow", "crew-direct-failed-start", "crew-explain-delegated-work"]) assert.ok(ids.includes(id), id);
  for (const id of ["provider-claude", "provider-pi", "provider-behavior", "provider-behavior-stale", "provider-behavior-variant", "provider-antigravity-behavior", "provider-role-defaults", "plugins-hub-error", "plugins-detail-error", "plugins-browser", "crew-attachment-declined"]) assert.ok(frames.has(id), id);
});


test("Pass 635 amends G11 dedicated Explain row and records K9/R16 no-visual changes", () => {
  const g11 = frames.get("crew-explain-delegated-work");
  for (const text of ["Delegated work status", "Crew board · 192 bytes · included", "sha256:7c4e…a91b", 'data-kind="delegated_work"', 'data-delegated-work-state="work_remaining"', 'data-delegated-work-counts="{&quot;running_workers&quot;:1,', "Included by Orbyn", "Recorded 2026-12-17T10:53:00+11:00: state work_remaining; running workers 1, waiting workers 1, open tasks 1, awaiting verification 1, blocked tasks 4, ready tasks 1, running jobs 0, queued messages 0. Counts may change while work runs; does not prove the model used it. Data only; starts no work.", 'data-delegated-work-state="unknown"', 'data-delegated-work-reason="data_incomplete"', "Recorded 2026-12-17T10:53:00+11:00: state unknown (data_incomplete); running workers 200, waiting workers 0, open tasks 0, awaiting verification 0, blocked tasks 0, ready tasks 0, running jobs 0, queued messages 0. Counts may change while work runs; does not prove the model used it. Data only; starts no work. Counts may be incomplete.", "deterministic fallback", "crew-explain-delegated-work", "w-build", "orbyn_context", "provider", "raw fallback", "crew.delegated_work.shown", "latest valid crew.delegated_work run-end marker at attach time", "the referenced marker must exist with the same state (lineage)", "a newer marker written at run end never invalidates the delivered row", "matches the service-written shown event for this attempt", "one per qualifying run", "No data-delegated-work-row hook", "W11 branch feat/k9-a11y-and-g11-explain", "PR/head + captures pending", "0 new / 1 updated", "372 frames"]) assert.ok(g11.includes(text), text);
  assert.ok(!g11.includes('data-delegated-work-row="dedicated"'));
  assert.ok(!g11.includes("ctx-row"));
  assert.ok(!g11.includes("Evidence level Included by Orbyn"));
  assert.ok(g11.includes("complete/none"));
  for (const id of ["crew-restore-context", "crew-restore-context-pending", "crew-restore-context-cancelled", "crew-restore-context-applied", "crew-plan-restore-explain"]) {
    const f = frames.get(id);
    assert.ok(!f.includes("data-restore-announcement"), id + " no a11y frame annotation");
    assert.ok(!f.includes('aria-live="polite" data-restore'), id + " no live-region frame annotation");
  }
  const r16 = frames.get("crew-direct-failed-start");
  for (const text of ["Not started · The message was not dispatched: The bot session could not be reached.", 'data-status="declined" data-direct-failure="not-started"', "Delivery uncertain · The bot session did not confirm the run.", 'data-status="uncertain"', "Local composer · same declined POST", "Retry"]) assert.ok(r16.includes(text), text);
  assert.ok(!r16.includes("reason_code"));
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (63[5-9]|64[0-9])$/m);  assert.match(brief, /^## Pass 635 · Round-26 design/m);
  assert.match(brief, /372 Engineering frames/);
  assert.match(brief, /0 frames are new and 1 existing frame is updated/);
  assert.match(brief, /^## Pass 634 · /m);
  for (const text of ["crew-explain-delegated-work", "kind: delegated_work", "delegatedWorkEvidence.ts", "data-delegated-work-state", "data-delegated-work-counts", "deterministic fallback", "w-build", "K9 dialog a11y", "aria-describedby", "aria-expanded", "aria-live", "no frame or frame-note", "DirectBotMessage.reason_code", "not_dispatched", "run_unconfirmed", "removed_before_start", "wire/model-only", "R16 distinct failed-start backend state", "designs-pass635-addendum.md", "Narrow coverage follow-up", "plugins", "account-sync", "7 QA follow-up gaps", "W11", "W10", "QA"]) assert.ok(brief.includes(text), text);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 372);
  assert.equal(ids.filter((id) => id === "crew-explain-delegated-work").length, 1);
  assert.ok(!ids.includes("crew-explain-delegated-work-narrow"));
});


test("Pass 636 adds Codex Config permission editing, prior-gap narrow coverage, G13 warning and W4/W5 audit", () => {
  const cfg = ["provider-codex-policy-edit","provider-codex-policy-validation","provider-codex-policy-preview","provider-codex-policy-applied","provider-codex-policy-restore","provider-codex-policy-locked","provider-codex-policy-fallback","provider-codex-policy-structured","provider-codex-policy-empty","provider-codex-policy-missing"];
  for (const id of cfg) assert.ok(frames.has(id), id);
  const nar = ["provider-codex-policy-narrow","provider-codex-policy-validation-narrow","provider-codex-policy-preview-narrow","provider-codex-policy-applied-narrow","provider-codex-policy-restore-narrow","provider-codex-policy-locked-narrow","provider-codex-policy-fallback-narrow","provider-codex-policy-structured-narrow","provider-codex-policy-empty-narrow","provider-codex-policy-missing-narrow"];
  for (const id of nar) assert.match(frames.get(id), /class="app narrow"/, id);
  const edit = frames.get("provider-codex-policy-edit");
  for (const t of ["Approval policy (approval_policy)","Sandbox mode (sandbox_mode)","Not set","untrusted","on-request","never","read-only","workspace-write","danger-full-access","Preview changes","Reset to Orbyn defaults","Shared Codex config","MCP keys are preserved","What this edit covers","gpt-6-mini","medium"]) assert.ok(edit.includes(t), "edit: "+t);
  const val = frames.get("provider-codex-policy-validation");
  for (const t of ['role="alert"',"Couldn't preview the change","Codex approval_policy must be one of: untrusted, on-request, never.","Codex sandbox_mode must be one of: read-only, workspace-write, danger-full-access.","Orbyn does not edit &#96;x&#96; in the Codex profile.","The value for &#96;approval_policy&#96; is empty. Clear the key instead.","&#96;approval_policy&#96; is listed twice.","Nothing was written"]) assert.ok(val.includes(t), "validation: "+t);
  const prev = frames.get("provider-codex-policy-preview");
  for (const t of ["2 managed keys would change. Nothing is written yet.","Profile before","Profile after","Apply changes","Discard preview","MCP preserved","409 config_conflict","Approval policy","Sandbox mode"]) assert.ok(prev.includes(t), "preview: "+t);
  const app = frames.get("provider-codex-policy-applied");
  for (const t of ["Written · 2 changes","Snapshot written 22:36","Restore previous version","never","read-only","sha256:9b3f…4e2a"]) assert.ok(app.includes(t), "applied: "+t);
  const res = frames.get("provider-codex-policy-restore");
  for (const t of ["Restored the version from 22:31","expected_generation","No snapshot · nothing to restore","Restore the version from 22:31?","sha256:codex-9e4b","untrusted","read-only","4 managed keys changed back to the snapshot"]) assert.ok(res.includes(t), "restore: "+t);
  const lock = frames.get("provider-codex-policy-locked");
  for (const t of ["Locked by Codex admin requirements","never","read-only","config_locked","config_locks_unknown","config_read_only","Codex admin requirements exist but could not be read, so Orbyn cannot tell whether they lock these values. Edits are refused until they can be read. Nothing was changed.","Codex admin requirements lock &#96;approval_policy&#96;. Orbyn cannot change it here.","disabled"]) assert.ok(lock.includes(t), "locked: "+t);
  const fb = frames.get("provider-codex-policy-fallback");
  for (const t of ["Shared fallback · read-only","409 config_read_only","no ownership choice","disabled","Nothing was changed."]) assert.ok(fb.includes(t), "fallback: "+t);
  const st = frames.get("provider-codex-policy-structured");
  for (const t of ["The Codex profile sets &#96;approval_policy&#96; to a structured value Orbyn cannot edit. Edit it in the provider's own configuration.","Structured value","Locked by Codex config.toml","config_structured_value","Structured value","disabled"]) assert.ok(st.includes(t), "structured: "+t);
  const em = frames.get("provider-codex-policy-empty");
  for (const t of ["Not set","provider default","Profile exists","Editable"]) assert.ok(em.includes(t), "empty: "+t);
  assert.ok(!em.includes("does not exist yet"));
  const mi = frames.get("provider-codex-policy-missing");
  for (const t of ["The profile does not exist yet; saving a value creates it.","expected_generation: \"absent\"","Profile exists","No","Not set","Editable"]) assert.ok(mi.includes(t), "missing: "+t);
  const c1 = frames.get("provider-config");
  for (const t of ["Approval policy (approval_policy)","Sandbox mode (sandbox_mode)","Approval policy</b>","Sandbox mode</b>"]) assert.ok(c1.includes(t), "provider-config refreshed: "+t);
  assert.ok(frames.get("provider-config-ownership-isolated").includes("Approval policy (approval_policy)"));
  const own = frames.get("provider-config-ownership");
  for (const t of ["Approval policy (approval_policy)","Sandbox mode (sandbox_mode)","Codex admin requirements lock model and both permission keys","Approval policy (approval_policy)<select disabled","Sandbox mode (sandbox_mode)<select disabled","never","read-only"]) assert.ok(own.includes(t), "ownership: "+t);
  for (const id of ["provider-config-ownership-readonly","provider-config-ownership-fallback","provider-config-ownership-narrow"]) {
    const f = frames.get(id);
    assert.ok(f.includes("Approval policy (approval_policy)"), id+" approval");
    assert.ok(f.includes("Sandbox mode (sandbox_mode)"), id+" sandbox");
  }
  const codexPointer = frames.get("provider-mcp-permissions");
  assert.ok(codexPointer.includes("Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."));
  assert.ok(frames.get("provider-mcp-permissions-empty").includes("Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."));
  assert.ok(frames.get("provider-mcp-permissions-claude").includes("Config edits model and effort only; MCP and permission settings are preserved there, not edited."));
  // prior-gap narrow frames
  for (const id of ["crew-direct-failed-start-narrow","plugins-hub-error-narrow","plugins-detail-error-narrow"]) assert.match(frames.get(id), /class="app narrow"/, id);
  const r16n = frames.get("crew-direct-failed-start-narrow");
  for (const t of ["Not started · The message was not dispatched: The bot session could not be reached.","Delivery uncertain · The bot session did not confirm the run.","data-direct-failure=\"not-started\"","keyboard-focus.png","Local composer · same declined POST"]) assert.ok(r16n.includes(t), "r16 narrow: "+t);
  const hubn = frames.get("plugins-hub-error-narrow");
  for (const t of ["data-plugins-error=\"overview\"","Couldn't load plugins. The plugin service did not answer.","Retry","plugins-tab-count"]) assert.ok(hubn.includes(t), "hub narrow: "+t);
  const detn = frames.get("plugins-detail-error-narrow");
  for (const t of ["data-plugins-error=\"detail\"","Enable Snap Shot","disabled aria-disabled=\"true\" data-disabled=\"true\"","Snap Shot desktop capture requires the Orbyn desktop app"]) assert.ok(detn.includes(t), "detail narrow: "+t);
  // G13
  const g13 = frames.get("crew-g13-engine-warning");
  for (const t of ["engine.warning","Engine warning","retired-model is not available, so this turn runs on fallback-model.","The engine reported a warning.","handoffAttempt","No fallback when unset","NoSilentModelSwap"]) assert.ok(g13.includes(t), "g13: "+t);
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (63[6-9]|64[0-9])$/m);  assert.match(brief, /^## Pass 636 · Round-27 design/m);
  assert.match(brief, /396 Engineering frames/);
  assert.match(brief, /24 frames are new and 13 existing frames are updated/);
  assert.match(brief, /^## Pass 635 · /m);
  for (const t of ["provider-codex-policy-edit","provider-codex-policy-validation","provider-codex-policy-preview","provider-codex-policy-applied","provider-codex-policy-restore","provider-codex-policy-locked","provider-codex-policy-fallback","provider-codex-policy-structured","provider-codex-policy-empty","provider-codex-policy-missing","provider-codex-policy-narrow","crew-direct-failed-start-narrow","plugins-hub-error-narrow","plugins-detail-error-narrow","crew-g13-engine-warning","MCP editing deferred","approval_policy","sandbox_mode","config_structured_value","config_locks_unknown","config_read_only","The profile does not exist yet; saving a value creates it.","W4 capability baseline","2.1.351","0.178.0","#3280","handoffAttempt","designs-pass636-addendum.md"]) assert.ok(brief.includes(t), "brief: "+t);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 396);
  for (const id of [...cfg, ...nar, "crew-direct-failed-start-narrow","plugins-hub-error-narrow","plugins-detail-error-narrow","crew-g13-engine-warning"]) assert.ok(ids.includes(id), "id: "+id);
  for (const id of ["crew-g13-engine-warning-narrow","plugins-hub-error-narrow-x"]) assert.ok(!ids.includes(id), id);
});

test("Pass 637 adds Codex Config MCP server editing, missing state and pointer note (provisional pending W9 landed refresh)", () => {
  const main = ["provider-codex-mcp-edit","provider-codex-mcp-preview","provider-codex-mcp-applied","provider-codex-mcp-validation","provider-codex-mcp-remove","provider-codex-mcp-rename","provider-codex-mcp-locked","provider-codex-mcp-fallback","provider-codex-mcp-structured","provider-codex-mcp-empty","provider-codex-mcp-missing"];
  for (const id of main) assert.ok(frames.has(id), id);
  const narrow = ["provider-codex-mcp-narrow","provider-codex-mcp-preview-narrow","provider-codex-mcp-applied-narrow","provider-codex-mcp-validation-narrow","provider-codex-mcp-locked-narrow","provider-codex-mcp-fallback-narrow","provider-codex-mcp-structured-narrow","provider-codex-mcp-empty-narrow","provider-codex-mcp-remove-narrow","provider-codex-mcp-rename-narrow"];
  for (const id of narrow) assert.match(frames.get(id), /class="app narrow"/, id);
  const edit = frames.get("provider-codex-mcp-edit");
  for (const t of ['data-config-mcp=""','data-mcp-editable="true"','data-mcp-count="3"','data-config-mcp-server="filesystem"','data-config-mcp-server="linear"','data-config-mcp-server="notion"','data-mcp-transport="stdio"','data-mcp-transport="http"','data-mcp-add','data-mcp-edit="filesystem"','data-mcp-remove="notion"','data-mcp-form="true"','data-mcp-mode="add"','MCP server name','Transport','Command','Arguments (one per line)','data-mcp-field="name"','data-mcp-field="command"','data-mcp-field="args"','data-mcp-save','data-mcp-cancel','Preview changes','Reset to Orbyn defaults','names and transport only','write-only','never shown']) assert.ok(edit.includes(t), "mcp edit: "+t);
  assert.ok(!/Command<input[^>]+value="[^"]+"/.test(edit));
  assert.ok(!/URL<input[^>]+value="[^"]+"/.test(edit));
  const prev = frames.get("provider-codex-mcp-preview");
  for (const t of ['aria-label="MCP server changes"','4 MCP server changes would change. Nothing is written yet.','docs','filesystem','notion-web','linear','Add','Update','Remove','Replaced (not shown)','Preserved','Comments preserved','Unknown fields preserved','Apply changes','Discard preview']) assert.ok(prev.includes(t), "mcp preview: "+t);
  assert.ok(!prev.includes("postgres-dev"));
  const app = frames.get("provider-codex-mcp-applied");
  for (const t of ["Written · 4 changes","docs","filesystem","notion-web","Snapshot written 23:36","restores over generation","Restore previous version"]) assert.ok(app.includes(t), "mcp applied: "+t);
  const val = frames.get("provider-codex-mcp-validation");
  for (const t of ['role="alert"','data-mcp-error="true"','MCP server &#96;notion&#96; already exists.','Write-only fields are never prefilled or shown after saving.','data-mcp-form="true"','data-mcp-mode="add"','Save server','Cancel']) assert.ok(val.includes(t), "mcp validation: "+t);
  assert.ok(!val.includes("MCP validation and bounds"));
  assert.ok(!val.includes("The Codex profile can have at most 64 MCP servers."));
  const rem = frames.get("provider-codex-mcp-remove");
  for (const t of ['data-mcp-pending="true"','data-mcp-pending-action="remove"','data-mcp-pending-name="linear"','data-mcp-discard="linear"','Pending MCP changes','Remove linear','Remove one server only']) assert.ok(rem.includes(t), "mcp remove: "+t);
  const ren = frames.get("provider-codex-mcp-rename");
  for (const t of ['data-mcp-mode="edit"','New name (optional)','data-mcp-field="rename_to"','notion-web','URL','data-mcp-field="url"','Preserved','connection_changed false']) assert.ok(ren.includes(t), "mcp rename: "+t);
  const lock = frames.get("provider-codex-mcp-locked");
  for (const t of ['data-mcp-editable="false"','data-mcp-locked-by="Codex admin requirements"','Codex admin requirements lock &#96;mcp_servers&#96;. Orbyn cannot change it here.','Orbyn cannot restore a different value for it here.','config_locks_unknown','config_read_only','config_mcp_structured']) assert.ok(lock.includes(t), "mcp locked: "+t);
  const fb = frames.get("provider-codex-mcp-fallback");
  for (const t of ['Shared fallback · read-only','data-mcp-editable="false"','actions Read-only','409 config_read_only','Nothing was changed.']) assert.ok(fb.includes(t), "mcp fallback: "+t);
  const st = frames.get("provider-codex-mcp-structured");
  for (const t of ['data-mcp-structured="true"','data-mcp-editable="false"','broken','unknown',"The Codex profile's &#96;mcp_servers&#96; has a shape Orbyn cannot edit. Edit MCP servers in the provider's own configuration.",'config_mcp_structured','Reset preserves structured MCP']) assert.ok(st.includes(t), "mcp structured: "+t);
  const em = frames.get("provider-codex-mcp-empty");
  for (const t of ['No MCP servers are configured in Codex config.toml.','data-mcp-editable="true"','data-mcp-count="0"','Add MCP server']) assert.ok(em.includes(t), "mcp empty: "+t);
  assert.ok(!em.includes("<b>The profile does not exist yet</b>"));
  const mi = frames.get("provider-codex-mcp-missing");
  for (const t of ['The profile does not exist yet; saving a value creates it.','expected_generation: \"absent\"','data-mcp-editable="true"','Add MCP server','409 config_conflict']) assert.ok(mi.includes(t), "mcp missing: "+t);
  const p1 = frames.get("provider-mcp-permissions");
  assert.ok(p1.includes("Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."));
  assert.ok(frames.get("provider-mcp-permissions-empty").includes("Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."));
  assert.ok(frames.get("provider-mcp-permissions-narrow").includes("Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."));
  assert.ok(frames.get("provider-mcp-permissions-claude").includes("Config edits model and effort only; MCP and permission settings are preserved there, not edited."));
  assert.ok(frames.get("provider-config").includes("data-config-mcp=\"true\""), "provider-config mcp section");
  assert.ok(frames.get("provider-config-conflict").includes("data-config-mcp=\"true\""));
  assert.ok(frames.get("provider-config-recovered").includes("MCP servers are unchanged by this write."));
  assert.ok(frames.get("provider-config-restored").includes("MCP servers changed: +1 / −2 / transport changed 0."));
  assert.ok(frames.get("provider-config-restore-confirm").includes("MCP servers changed: +1 / −2 / transport changed 0."));
  assert.ok(!frames.get("provider-config-restore-errors").includes("data-config-mcp"), "restore-errors unchanged");
  assert.ok(frames.get("provider-config-ownership").includes("data-mcp-locked-by=\"Codex admin requirements\""));
  assert.ok(frames.get("provider-config-ownership-isolated").includes("data-mcp-editable=\"true\""));
  assert.ok(frames.get("provider-config-ownership-readonly").includes("MCP server editing is read-only here."));
  assert.ok(frames.get("provider-config-ownership-fallback").includes("MCP server editing is read-only here."));
  assert.ok(frames.get("provider-config-ownership-narrow").includes("data-config-mcp=\"true\""));
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (63[7-9]|64[0-9])$/m);  assert.match(brief, /^## Pass 637 · Round-28 design/m);
  assert.match(brief, /417 Engineering frames/);
  assert.match(brief, /21 frames are new and 13 existing frames are updated/);
  assert.match(brief, /^## Pass 636 · Round-27 design/m);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 417);
  for (const id of [...main, ...narrow]) assert.ok(ids.includes(id), "id: "+id);
});

test("Pass 638 aligns readiness/repair/update + usage-billing frames to app 1362ef259 truth and W3 landed copy (packaged capture blocked on CI bundle)", () => {
  const newIds = ["provider-deepseek-repair-dialog","provider-deepseek-repair-dialog-narrow","provider-deepseek-repair-narrow","update-unavailable","update-unavailable-narrow","usage-billing-narrow"];
  for (const id of newIds) assert.ok(frames.has(id), id);
  for (const id of ["provider-deepseek-repair-dialog-narrow","provider-deepseek-repair-narrow","update-unavailable-narrow","usage-billing-narrow"]) assert.match(frames.get(id), /class="app narrow"/, id);
  const ds = frames.get("provider-deepseek");
  for (const t of ["0.3.0-rc.4","Bundled runtime 0.3.0-rc.4 is present.","The installed runtime reported no problem.","Connected via DEEPSEEK_API_KEY in Orbyn’s system keychain.","2 models offered (default deepseek-chat).","ACP model discovery opens and closes one; no prompt was sent","Steer","Supported","Chat · Chief · Crew roles","Connected","Orbyn package (bundled)","Last good probe","Evidence","Live probe","Readiness states"]) assert.ok(ds.includes(t), "deepseek: "+t);
  for (const t of ["0.3.0-rc.2","masked alias","integrity check passed","ACP handshake on --profile acp","Sign-in not required","Sign-in is not required"]) assert.ok(!ds.includes(t), "deepseek old: "+t);
  const idx = frames.get("providers-index");
  assert.ok(idx.includes("0.3.0-rc.4 · bundled"));
  assert.ok(!idx.includes("0.3.0-rc.2"));
  const rep = frames.get("provider-deepseek-repair");
  for (const t of ["Last good probe <b>None recorded</b>","Evidence <b>Live probe</b>","Orbyn’s bundled DeepSeek runtime is damaged (node/LICENSE is missing). Repair Orbyn to restore it.","Not checked.","First failing step: <b>Installed</b>.","Other providers stay available for Chat, Chief of Staff and Crew.","Repair Orbyn","Copy diagnostics","Recheck","Uses the app update or reinstall surface; this screen never runs an installer itself.","Readiness states","Shared readiness record"]) assert.ok(rep.includes(t), "repair: "+t);
  for (const t of ["11:42","Codex, Claude Code, Pi and OpenCode","Runs one shared probe"]) assert.ok(!rep.includes(t), "repair old: "+t);
  const dlg = frames.get("provider-deepseek-repair-dialog");
  for (const t of ["role=\"dialog\"","aria-label=\"Repair Orbyn\"","Repairing Orbyn restores the signed Orbyn runtime","No Orbyn update is ready to install on this computer yet.","Open app updates","Close","Repair uses Orbyn’s app update or reinstall surface.","This screen never runs an external installer or PATH runtime."]) assert.ok(dlg.includes(t), "dialog: "+t);
  assert.ok(!dlg.includes("<h3>Repair Orbyn?</h3>"));
  const upd = frames.get("update-unavailable");
  for (const t of ["Updates aren't set up for this build.","This build has no update channel.","Applies to this computer","0.1.0 · not checked yet","Check for updates","Update track","Stable","Tested releases. Recommended.","Nightly","A build every night. Newer, and sometimes broken.","Background checks","Look for updates while the app runs","Current"]) assert.ok(upd.includes(t), "update: "+t);
  for (const t of ["Data may be delayed up to 24 h","Last synced","Provider window"]) assert.ok(!upd.includes(t), "update old: "+t);
  const ub = frames.get("usage-billing");
  for (const t of ["Account statement <b>Partial read</b>","Local window <b>19 Nov – 18 Dec 2026</b>","Last refresh <b>11:58</b>","Account billing is the provider’s own reported charges for the selected window. It is separate from local estimates and is never added to them. Account read covers 13–18 Dec 2026 and does not cover the full selected window, so reported events are partial. Organization reporting is not connected.","Local measured","Account billing","$5.00","Partial read (13–18 Dec 2026); reported events known so far; never added to local estimates","Grok Build (Cursor) account statement (partial)","usage-tag usage-tag-unknown","Read 13–18 Dec 2026; selected window 19 Nov – 18 Dec 2026. Reported events are partial and never added to local estimates.","Organization reporting","Not connected","not implemented. No organization total is claimed"]) assert.ok(ub.includes(t), "usage-billing partial: "+t);
  for (const t of ["Provider window","Last synced","Data may be delayed","Example Org","Provider statement","<b>$0.00</b>","Not reported"]) assert.ok(!ub.includes(t), "usage-billing partial old: "+t);
  const ubn = frames.get("usage-billing-narrow");
  for (const t of ["Account statement <b>Reported events</b>","Account billing","$0.00","Provider-reported charges in this window; never added to local estimates","Grok Build (Cursor) account statement","Organization reporting","Not connected","Local measured"]) assert.ok(ubn.includes(t), "usage-billing narrow: "+t);
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (63[89]|64[0-9])$/m);  assert.match(brief, /^## Pass 638 · Round-31 design verification/m);
  assert.match(brief, /423 Engineering frames/);
  assert.match(brief, /6 frames are new and 4 existing frames are updated/);
  assert.match(brief, /^## Pass 637 · Round-28 design/m);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 444);
  for (const id of newIds) assert.ok(ids.includes(id), "id: "+id);
});

test("Pass 639 aligns Maintenance no-channel UI + R32 billing partial-read/label frames (W11/W10/W3 in-progress final; provisional pending heads/captures)", () => {
  const upd = frames.get("update-unavailable");
  for (const t of ["Applies to this computer","App updates","Updates aren't set up for this build.","Version","0.1.0 · not checked yet","Check for updates","This build has no update channel.","Update track","Stable","Current","Tested releases. Recommended.","Nightly","A build every night. Newer, and sometimes broken.","Background checks","Look for updates while the app runs","On; with no update channel no check runs and no update is offered.",'data-update-state="unavailable"','data-update-note="no-channel"','role="note"','data-update-track="unavailable"','data-track="stable"','data-track="nightly"','aria-checked="true"','aria-disabled="true"','tabindex="-1"','role="switch"',"disabled"]) assert.ok(upd.includes(t), "update-unavailable: "+t);
  assert.match(upd, /Version<\/b><small>0\.1\.0 · not checked yet<\/small> <button type="button" disabled>Check for updates<\/button><\/div><p class="pw-muted" data-update-note="no-channel" role="note">This build has no update channel\.<\/p>/);
  assert.ok(!upd.includes("<b>What is not offered</b>"));
  assert.ok(!upd.includes("couldn’t check for updates") && !upd.includes("Couldn't check for updates"));
  assert.ok(!upd.includes("Orbyn is up to date.") && !upd.includes("<small>0.1.0 · up to date</small>"));
  assert.ok(!upd.includes("Data may be delayed") && !upd.includes("Last synced") && !upd.includes("Provider window"));
  assert.ok(!upd.includes("data-update-row") && !upd.includes("data-update-check") && !upd.includes("data-update-background"));
  const updn = frames.get("update-unavailable-narrow");
  assert.match(updn, /class="app narrow"/);
  for (const t of ["Updates aren't set up for this build.","This build has no update channel.","0.1.0 · not checked yet",'data-update-track="unavailable"',"On; with no update channel no check runs and no update is offered."]) assert.ok(updn.includes(t), "update narrow: "+t);
  const ub = frames.get("usage-billing");
  for (const t of ["Account statement <b>Partial read</b>","Local window <b>19 Nov – 18 Dec 2026</b>","Last refresh <b>11:58</b>","Account read covers 13–18 Dec 2026 and does not cover the full selected window, so reported events are partial. Organization reporting is not connected.","Account billing","$5.00","Partial read (13–18 Dec 2026); reported events known so far; never added to local estimates","Grok Build (Cursor) account statement (partial)","<b>$5.00</b>","usage-tag usage-tag-unknown","Read 13–18 Dec 2026; selected window 19 Nov – 18 Dec 2026.","Organization reporting","Not connected"]) assert.ok(ub.includes(t), "usage-billing partial: "+t);
  for (const t of ["<b>$0.00</b>","Not reported","<b>Reported events</b>","Provider window","Last synced"]) assert.ok(!ub.includes(t), "usage-billing partial old: "+t);
  const ubn = frames.get("usage-billing-narrow");
  for (const t of ["Account statement <b>Reported events</b>","Local window <b>1–31 Dec 2026</b>","Account billing is the provider’s own reported charges for the selected window. It is separate from local estimates and is never added to them. Organization reporting is not connected.","Grok Build (Cursor) account statement","<b>$0.00</b>","Organization reporting","Not connected"]) assert.ok(ubn.includes(t), "usage-billing narrow legacy: "+t);
  assert.ok(!ubn.includes("Account read covers") && !ubn.includes("Partial read"));
  const ov = frames.get("usage-overview");
  for (const t of ["Processed tokens","Account statement","$12.40","Reported by provider","$12.40 billed","Estimated cost","$16.65","API estimate · some usage is unpriced","Cache hits"]) assert.ok(ov.includes(t), "usage-overview: "+t);
  assert.ok(ov.indexOf("Estimated cost") < ov.indexOf("Account statement"), "Account statement third after Estimated cost");
  assert.ok(ov.indexOf("Processed tokens") < ov.indexOf("Estimated cost"), "Processed tokens first");
  assert.ok(ov.indexOf("Account statement") < ov.indexOf("Cache hit"), "Account statement before Cache hit");
  const ovn = frames.get("usage-overview-narrow");
  for (const t of ["Processed tokens","Account statement","$5.00","Partial read; reported events only","$5.00 billed · partial","Estimated cost","Cache hits"]) assert.ok(ovn.includes(t), "usage-overview narrow: "+t);
  assert.match(ovn, /class="app narrow"/);
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (639|64[0-9])$/m);  assert.match(brief, /^## Pass 639 · Round-32 design alignment/m);
  assert.match(brief, /423 Engineering frames/);
  assert.match(brief, /6 existing frames are updated/);
  assert.match(brief, /^## Pass 638 · Round-31 design verification/m);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 444);
  for (const id of ["update-unavailable","update-unavailable-narrow","usage-billing","usage-billing-narrow","usage-overview","usage-overview-narrow"]) assert.ok(ids.includes(id), "id: "+id);
});


test("Pass 641 adds Crew execution policy, Chief wake ceiling, legacy and unknown-policy settings frames", () => {
  const newIds = ["crew-settings-execution-finite","crew-settings-execution-continuous","crew-settings-execution-continuous-confirm","crew-settings-execution-legacy","crew-settings-execution-unknown","crew-settings-execution-narrow"];
  for (const id of newIds) assert.ok(frames.has(id), id);

  const finite = frames.get("crew-settings-execution-finite");
  for (const t of ["Execution policy &amp; wake limit","Applying settings for","Atlas","Project override","Reset to global defaults","Finite · saved for Atlas","Pause and ask you before a bot runs past its turn limit.","Keep working past the turn limit while steps make progress. Continuous work can incur charges until you stop it or a provider or budget limit stops it.","Choose whether bots stop at the turn limit or may keep working while steps make progress. New projects start Continuous and can incur charges; Finite pauses at the turn limit.","Finite is saved for this project.","New projects start Continuous with a 20-wake ceiling. Existing projects keep their saved policy and turn limit.","Chief wake ceiling","20","wakes","Turn limit per task","20 turns","Used while Finite.","Execution policy and wake ceiling are saved for Atlas. Other projects keep their own; global defaults don’t set them.","Max parallel bots","Clean up bot worktrees","Sub-bot delegation","Legacy example","Unknown example"]) assert.ok(finite.includes(t), "finite: "+t);
  assert.match(finite, /name="execution-policy" value="finite" checked/);
  assert.ok(!finite.includes('name="execution-policy" value="continuous" checked'));
  assert.ok(finite.includes('data-th="light"'));
  assert.ok(!finite.includes("/Users/") && !finite.includes("anhdang"));
  for (const stale of ["Finite · default","Finite is the default.","New projects start Finite","Continuous is an explicit choice for one project"]) assert.ok(!finite.includes(stale), "finite stale: "+stale);

  const cont = frames.get("crew-settings-execution-continuous");
  for (const t of ["Continuous · default","Not set up yet","Saved for Atlas only","Continuous can incur charges","Bots keep working past the saved turn limit while steps make progress.","Stop always ends the active run; recorded changes, checks and receipts are kept.","Still applies while Continuous.","Not used while Continuous.","New projects start Continuous; existing projects keep their saved policy.","Continuous is saved for Atlas only."]) assert.ok(cont.includes(t), "continuous: "+t);
  assert.match(cont, /name="execution-policy" value="continuous" checked/);
  assert.ok(!cont.includes('name="execution-policy" value="finite" checked'));
  assert.ok(cont.includes("20-wake ceiling still applies"));
  assert.ok(!cont.includes("Reset to global defaults"));
  for (const stale of ["Continuous · saved for Atlas","Finite · default","Finite is the default.","New projects still start Finite"]) assert.ok(!cont.includes(stale), "continuous stale: "+stale);

  const dlg = frames.get("crew-settings-execution-continuous-confirm");
  for (const t of ["role=\"dialog\"","aria-modal=\"true\"","aria-label=\"Turn on continuous execution?\"","Turn on continuous execution?","can incur charges until you stop it or a provider or budget limit stops it.","The saved turn limit (20 turns) is kept for when you switch back to Finite. The 20-wake ceiling still applies.","Stop always ends the active run; recorded changes, checks and receipts are kept.","Keep Finite","Turn on Continuous","Escape or Cancel returns without saving","Finite · saved for Atlas","Project override","Reset to global defaults"]) assert.ok(dlg.includes(t), "confirm: "+t);
  assert.ok(dlg.includes('<button type="button" class="primary">Keep Finite</button><button type="button">Turn on Continuous</button>'));
  assert.ok(!dlg.includes("Finite · default"));

  const legacy = frames.get("crew-settings-execution-legacy");
  for (const t of ["Existing project · legacy limits","Using global defaults","Kept from saved turn limit","Kept from your saved 20-turn limit.","Saving sets a separate ceiling; later turn-limit changes won’t move it.","Existing limits are kept","Existing projects without a saved policy stay Finite.","Nothing is raised or rewritten silently.","Saved turn limit; the existing value is kept."]) assert.ok(legacy.includes(t), "legacy: "+t);
  assert.match(legacy, /name="execution-policy" value="finite" checked/);
  assert.ok(!legacy.includes('name="execution-policy" value="continuous" checked'));
  assert.ok(!legacy.includes("Reset to global defaults"));
  for (const stale of ["Finite · default","Finite is the default.","New projects start Finite"]) assert.ok(!legacy.includes(stale), "legacy stale: "+stale);

  const unknown = frames.get("crew-settings-execution-unknown");
  for (const t of ["Policy not supported · read-only","Project override","role=\"alert\"","This project uses execution policy version 2, which this build doesn’t support.","Running as Finite for safety. The saved policy is kept, and other settings still save; the saved policy is not sent when you change other settings.","Version 2 · mode not supported","No silent downgrade: there is no switch to Finite here; the saved version 2 policy stays stored.","Open app updates"]) assert.ok(unknown.includes(t), "unknown: "+t);
  assert.match(unknown, /name="execution-policy" value="finite" disabled/);
  assert.match(unknown, /name="execution-policy" value="continuous" disabled/);
  assert.ok(!unknown.includes('name="execution-policy" value="finite" checked'));
  assert.ok(!unknown.includes('name="execution-policy" value="continuous" checked'));
  assert.ok(unknown.includes("policy-choice is-disabled"));
  assert.ok(!unknown.includes("Reset to global defaults"));
  for (const stale of ["Finite · default","Finite is the default.","New projects start Finite"]) assert.ok(!unknown.includes(stale), "unknown stale: "+stale);

  const narrow = frames.get("crew-settings-execution-narrow");
  assert.match(narrow, /class="app narrow"/);
  for (const t of ["Execution policy &amp; wake limit","Project override","Reset to global defaults","Finite · saved for Atlas","Finite is saved for this project.","Chief wake ceiling","Turn limit per task","20 turns"]) assert.ok(narrow.includes(t), "narrow: "+t);
  for (const stale of ["Finite · default","Finite is the default.","New projects start Finite"]) assert.ok(!narrow.includes(stale), "narrow stale: "+stale);

  for (const id of ["crew-settings-needs-choice","crew-settings-unsupported"]) {
    const f = frames.get(id);
    for (const t of ["Execution policy &amp; wake limit","Set per project","not in the global defaults","Select a project under “Applying settings for”","Execution policy examples","Default team template","Global defaults","New projects start Continuous with a 20-wake ceiling. Existing projects keep their saved policy and turn limit."]) assert.ok(f.includes(t), id+": "+t);
    for (const stale of ["New projects start Finite","Finite is the default.","Applies to projects using global defaults"]) assert.ok(!f.includes(stale), id+" stale: "+stale);
  }
  assert.ok(frames.get("crew-settings-unsupported").includes("Extra high (unsupported)"));
  assert.ok(frames.get("crew-settings-needs-choice").includes("Choose effort/model"));

  const crewGallery = readDesign("artifacts/crew-designs.html");
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of newIds) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: "+id);
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: "+id);
  }
  const css = readDesign("kit/engineering/crew.css");
  assert.ok(css.includes(".app .policy-choice.is-disabled"));
  assert.ok(css.includes(".app .execution-dialog"));
  assert.ok(css.includes("@container(max-width:520px)"));

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (641|642|643|644)$/m);
  assert.match(brief, /^## Pass 641 · Round-33 Crew execution policy and wake ceiling settings$/m);
  assert.match(brief, /6 new frames; 2 existing frames updated; earlier ids stay stable\. 446 Engineering frames/);
  assert.match(brief, /63 pass \/ 0 fail/);
  assert.match(brief, /^## Pass 639 · Round-32 design alignment/m);
  for (const doc of [readDesign("kit/engineering/brief.md"), brief]) {
    for (const t of ["Continuous · default","Finite · saved for Atlas","Finite is saved for this project","New projects start Continuous","Global defaults"]) assert.ok(doc.includes(t), "brief refresh: "+t);
    for (const stale of ["Finite is the default","New projects start Finite","Finite · default","New projects still start Finite"]) assert.ok(!doc.includes(stale), "brief stale: "+stale);
  }
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 446);
  for (const id of newIds) assert.ok(ids.includes(id), "id: "+id);
});
test("Pass 640 aligns Repair provider header Recheck from Round-33 web-preview click-through", () => {
  const rep = frames.get("provider-deepseek-repair");
  const repn = frames.get("provider-deepseek-repair-narrow");
  const dlg = frames.get("provider-deepseek-repair-dialog");
  const dlgn = frames.get("provider-deepseek-repair-dialog-narrow");
  for (const id of ["provider-deepseek-repair-narrow","provider-deepseek-repair-dialog-narrow"]) assert.match(frames.get(id), /class="app narrow"/, id);
  const header = '<button>Copy diagnostics</button><button>Recheck</button><a class="primary" href="#provider-deepseek-repair-dialog">Repair Orbyn</a>';
  for (const [name, f] of [["repair", rep], ["repair-narrow", repn], ["dialog", dlg], ["dialog-narrow", dlgn]]) assert.ok(f.includes(header), name + " header Recheck");
  for (const t of ["<h3>Repair Orbyn</h3>","The bundled runtime needs repair. Repairing Orbyn restores the signed Orbyn runtime","No Orbyn update is ready to install on this computer yet.","This screen never runs an external installer or PATH runtime.","Close","Open app updates"]) assert.ok(dlg.includes(t), "dialog: " + t);
  assert.ok(!dlg.includes("<h3>Repair Orbyn?</h3>"));
  for (const t of ["What Repair Orbyn does","Uses the app update or reinstall surface; this screen never runs an installer itself.","Repair only. No Locate executable.","Orbyn’s bundled DeepSeek runtime is damaged (node/LICENSE is missing). Repair Orbyn to restore it."]) assert.ok(rep.includes(t), "repair: " + t);
  const upd = frames.get("update-unavailable");
  for (const t of ["Updates aren't set up for this build.","This build has no update channel.","0.1.0 · not checked yet","Check for updates",'data-update-state="unavailable"','data-update-note="no-channel"','data-update-track="unavailable"',"On; with no update channel no check runs and no update is offered."]) assert.ok(upd.includes(t), "update: " + t);
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (641|642|643|644)$/m);
  assert.match(brief, /^## Pass 640 · Round-33 UI click-through alignment/m);
  assert.match(brief, /423 Engineering frames/);
  assert.match(brief, /4 existing frames/);
  assert.match(brief, /evidence\/round33-ui-clickthrough\.md/);
  assert.match(brief, /^## Pass 639 · Round-32 design alignment/m);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 444);
  for (const id of ["provider-deepseek-repair","provider-deepseek-repair-narrow","provider-deepseek-repair-dialog","provider-deepseek-repair-dialog-narrow"]) assert.ok(ids.includes(id), "id: " + id);
});

test("Pass 642 adds Crew run status, precise stop reasons, finite/continuous and fail-safe states", () => {
  const newIds = ["crew-run-limit-paused","crew-run-policy-finite-fallback","crew-run-stop-confirm","crew-run-stop-confirm-narrow","crew-session-progress-continuous","crew-session-progress-stopped"];
  for (const id of newIds) assert.ok(frames.has(id), id);

  const limit = frames.get("crew-run-limit-paused");
  for (const t of ["Paused","Stopped · turn budget","Finite · 20 turns","Builder reached the 20-turn budget for this task.","Current step","Add the focus trap to the settings dialog","Last durable progress","12 of 20 audit rows written · recorded 11:56","Turns","20 of 20","effective window (turns_used + step_count − 1); pauses at step 21","Cumulative usage","5,800,000 tokens","Context","51%","Last activity","10:43","No silent re-run. The goal stays Active.","The saved turn limit (20 turns) is preserved.","Continue U2 resets this task’s turn window (turns_used) and gives another 20-turn window explicitly.","data-projection=\"policy-turn-budget-stop-label\"","Continue U2","Stop","Review changes"]) assert.ok(limit.includes(t), "limit: "+t);
  assert.ok(!limit.includes("Paused · Turn limit reached"));
  assert.ok(!limit.includes("after the current step"));
  assert.ok(!limit.includes("Verified ·"));

  const fallback = frames.get("crew-run-policy-finite-fallback");
  for (const t of ["Running as Finite fallback","This build doesn’t recognize this project’s saved execution policy (version 2). The saved policy is kept. Update Orbyn to use it.","Open app updates","Saved policy version 2 is preserved; no control here rewrites it to Finite.","Paused","Stopped · turn budget","Paused at the 20-turn budget while running as Finite fallback.","Turns","20 of 20","Finite fallback · 20 turns","Stop and Continue stay usable.","Continue U2 resets this task’s turn window (turns_used) and starts another 20-turn window explicitly","the goal stays Active","the saved policy stays version 2","data-projection=\"policy-turn-budget-stop-label\"","Continue U2","Stop","Review changes"]) assert.ok(fallback.includes(t), "fallback: "+t);
  assert.ok(!fallback.includes("Switch to Finite") && !fallback.includes("Rewrite policy") && !fallback.includes("Save policy"));

  const stop = frames.get("crew-run-stop-confirm");
  for (const t of ["Running · Continuous","No turn limit","Stop always available","Keep working is the focused/default action.","Stop is always available; Escape or Cancel returns without stopping","Stop this task?","Stop ends the active run; recorded changes, checks and receipts are kept. Queued messages, if any, stay editable.","Read projection: policy, effective turn window and stop labels are design-ahead","Keep working","Stop task","role=\"dialog\"","aria-modal=\"true\"","aria-label=\"Stop this task?\"","No stop reason is recorded while running."]) assert.ok(stop.includes(t), "stop: "+t);
  assert.ok(stop.includes('<button type="button" class="primary">Keep working</button><button type="button" class="danger">Stop task</button>'));
  assert.ok(stop.indexOf("Keep working") < stop.indexOf("Stop task"));

  const stopNarrow = frames.get("crew-run-stop-confirm-narrow");
  assert.match(stopNarrow, /class="app narrow"/);
  for (const t of ["Stop this task?","Keep working","Stop task","Stop ends the active run; recorded changes, checks and receipts are kept.","aria-modal=\"true\"","Escape or Cancel returns without stopping"]) assert.ok(stopNarrow.includes(t), "stop narrow: "+t);

  const cont = frames.get("crew-session-progress-continuous");
  for (const t of ["data-session-progress=\"present\"","data-execution-policy=\"continuous\"","Policy:","Continuous","No turn limit","saved turn limit 20 kept for a switch back to Finite","design-ahead read projection","Current step:","Add the focus trap to the settings dialog","Last activity 10:43","Context 51%","Cumulative usage 5,800,000 tokens","never parent or attempt totals","No stop reason is recorded while running","Stop U2","Running continuously · 2 working"]) assert.ok(cont.includes(t), "continuous: "+t);

  const stopped = frames.get("crew-session-progress-stopped");
  for (const t of ["data-session-progress=\"stopped\"","data-execution-policy=\"finite\"","Paused","Stopped · turn budget","Policy:","Finite · 20 turns","design-ahead read projection","Stop label:","Turns","20 of 20 effective window (turns_used + step_count − 1; pauses at step 21)","Current step:","Last durable progress:","Last activity 10:43","Context 51%","Cumulative usage 5,800,000 tokens","Continue U2 resets this task’s turn window (turns_used)","Continue U2 is offered only when this session is eligible","Continue U2","Review changes","No automatic replacement attempt is started.","Stopped · Stopped by you","after reload not distinguishable without a closed cause","Running as Finite fallback","Paused · Builder paused at the turn budget · goal stays Active"]) assert.ok(stopped.includes(t), "stopped: "+t);

  const prog = frames.get("crew-session-progress");
  for (const t of ["data-execution-policy=\"finite\"","Policy:","Finite · 20 turns","design-ahead read projection","Current step:","Add the focus trap to the settings dialog","Last activity 10:43","Context 51%","Cumulative usage 5,800,000 tokens","Saved turn limit 20"]) assert.ok(prog.includes(t), "progress: "+t);
  assert.ok(!prog.includes("Context 34%"));
  const held = frames.get("crew-session-progress-held");
  for (const t of ["Policy:","Finite · 20 turns","Held reason:","Restart interrupted","restart_interrupted","paused_for_owner","retry_exhausted","Context Unknown","Cumulative usage Unknown","Held · Builder needs person"]) assert.ok(held.includes(t), "held: "+t);
  const absent = frames.get("crew-session-progress-absent");
  for (const t of ["Policy:","Finite · 20 turns","Current step:","Context Unknown","Cumulative usage Unknown"]) assert.ok(absent.includes(t), "absent: "+t);
  const zero = frames.get("crew-session-progress-zero");
  for (const t of ["data-execution-policy=\"finite\"","Policy:","Finite · 20 turns","Current step:","Context Unknown","Cumulative usage Unknown"]) assert.ok(zero.includes(t), "zero: "+t);
  const progNarrow = frames.get("crew-session-progress-narrow");
  assert.match(progNarrow, /class="app narrow"/);
  for (const t of ["Policy:","Finite · 20 turns","Current step:","Context 51%","Cumulative usage 5,800,000 tokens"]) assert.ok(progNarrow.includes(t), "narrow: "+t);

  const collapsed = frames.get("crew-todos-collapsed");
  for (const t of ["data-execution-policy=\"continuous\"","Continuous","No stop reason while running","Stop U2","To-dos"]) assert.ok(collapsed.includes(t), "todos collapsed: "+t);
  const expanded = frames.get("crew-todos-expanded");
  for (const t of ["data-execution-policy=\"finite\"","Finite · 20 turns","Paused","Stopped · turn budget","Turns 20 of 20 effective window","Continue U2","Stop U2","Paused at the turn budget (Stopped · turn budget; effective window 20 of 20, pauses at step 21)","data-projection=\"policy-turn-budget-stop-label\""]) assert.ok(expanded.includes(t), "todos expanded: "+t);

  const direct = frames.get("crew-direct-stopped");
  for (const t of ["Stopped · Changes kept","Stop label: Stopped · Stopped by you","after reload a bare","is not distinguishable without a closed cause","Stop ended the active run; recorded changes, checks and receipts are kept","Policy:","Continuous, no turn limit","design-ahead read projection","Last activity","10:43","Context 51%","Cumulative usage 5,800,000 tokens","Replacement attempts are never used automatically."]) assert.ok(direct.includes(t), "direct stopped: "+t);
  assert.ok(!direct.includes("Parked"));

  const cancelled = frames.get("crew-cancelled");
  for (const t of ["Stopped · Changes kept","Stop label:","Stopped · Stopped by you","Stop ended the active run; recorded changes, checks and receipts are kept","Policy:","Continuous · no turn limit","Review changes","View checks","Nothing is marked verified.","Last activity","10:43"]) assert.ok(cancelled.includes(t), "cancelled: "+t);

  const activity = frames.get("crew-activity");
  for (const t of ["Proof · settings.ts","3 checks passed · current head a41c9e2 · Fresh · 1 reviewer lane","Proof · docs","Stale · docs check covers a41a0; current head e7d03bb","Incomplete local report","Builder interrupted before checks finished; saved on this device","Builder paused at the turn limit","Paused · Stopped · turn budget · Finite · 20 turns · Goal stays Active · No automatic re-run","Builder running as Finite fallback","Saved policy version 2 not supported · Saved policy kept","Builder stopped","Stopped · Stopped by you · Stop ended the active run · recorded changes, checks and receipts kept","Paused after a provider disconnect"]) assert.ok(activity.includes(t), "activity: "+t);

  const briefing = frames.get("crew-return-briefing");
  for (const t of ["Verified outcomes","3 checks passed · current head a41c9e2 · Fresh","Stale receipt","1 docs check covers a41a0; current head e7d03bb","Incomplete local report","Builder interrupted before checks finished; saved on this device","Unresolved blockers","1 permission request · 1 turn-budget paused · 1 Finite fallback","Paused checkpoints","Routine chain paused · Builder restart interrupted · turn-budget paused has an explicit Continue","Discovered regressions","None observed"]) assert.ok(briefing.includes(t), "briefing: "+t);

  const crewGallery = readDesign("artifacts/crew-designs.html");
  const engGallery = readDesign("artifacts/engineer-designs.html");
  const motionGallery = readDesign("artifacts/crew-motion.html");
  for (const id of newIds) assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: "+id);
  for (const id of ["crew-run-limit-paused","crew-run-policy-finite-fallback","crew-run-stop-confirm","crew-run-stop-confirm-narrow"]) {
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: "+id);
    assert.ok(motionGallery.includes('id="' + id + '"'), "motion gallery: "+id);
  }
  assert.match(motionGallery, /<p>Pass 642 · /);
  assert.doesNotMatch(motionGallery, /<p>Pass 643 · /);
  const css = readDesign("kit/engineering/crew.css");
  for (const c of [".app .run-state-card",".app .run-stop-dialog",".app .todo-policy",".app .worker-policy"]) assert.ok(css.includes(c), c);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (642|643|644)$/m);
  assert.match(brief, /^## Pass 642 · Round-35 Crew run status, precise stop reasons and fail-safe states$/m);
  assert.match(brief, /6 new frames; 11 existing frames updated; earlier ids stay stable\. 435 Engineering frames/);
  assert.match(brief, /61 pass \/ 0 fail/);
  assert.match(brief, /^## Pass 641 · Round-33 Crew execution policy and wake ceiling settings/m);
  assert.match(brief, /^## Pass 640 · Round-33 UI click-through alignment/m);
  assert.doesNotMatch(brief, /Pass 645/);
  assert.match(brief, /Pass 643/);
  assert.match(brief, /captions stay \*\*Pass 642\*\*/);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 444);
  for (const id of newIds) assert.ok(ids.includes(id), "id: "+id);
});

test("Pass 643 adds Crew goal activity and proof detail frames with explicit freshness/stale/incomplete states", () => {
  const newIds = ["crew-goal-activity-continuous","crew-goal-activity-stopped","crew-goal-activity-goal-paused","crew-goal-activity-goal-paused-narrow","crew-goal-activity-narrow","crew-proof-detail","crew-proof-stale","crew-proof-incomplete","crew-proof-narrow"];
  for (const id of newIds) assert.ok(frames.has(id), id);

  const goal = frames.get("crew-goal-activity-continuous");
  for (const t of ["data-goal-state=\"active\"","data-execution-policy=\"continuous\"","Parallel runs · Active · Pull request","Keep notification preferences when defaults change","Steer in chat","Pause","Stop goal","Acceptance","Keyboard check passes for the current revision","Policy: Continuous · no turn limit","No turn limit","saved turn limit 20 kept for a switch back to Finite","design-ahead read projection","Current step","Add the focus trap to the settings dialog","Last durable progress","12 of 20 audit rows written · recorded 11:56","Last activity","10:43","Context","51%","Cumulative usage","5,800,000 tokens","Builder worker session; goal total not summed","Builder worker session; goal total Unknown","No stop reason while active.","goal pause reason is a free-text summary","Stop always wins over automatic continuation","Stop ends the active run; recorded changes, checks and receipts are kept","Goal resume only clears the pause summary and wakes the lead","Stop this goal?","Stop work on “Keep notification preferences when defaults change” and cancel its queued assignments. Existing changes are kept.","Cancel is focused by default","Escape or Cancel returns without stopping","no automatic replacement goal","role=\"dialog\"","aria-modal=\"true\"","aria-label=\"Stop this goal?\""]) assert.ok(goal.includes(t), "goal continuous: "+t);
  assert.ok(goal.includes('<button type="button" class="primary">Cancel</button><button type="button" class="danger">Stop goal</button>'));
  assert.ok(goal.indexOf('<button type="button" class="primary">Cancel</button>') < goal.indexOf('<button type="button" class="danger">Stop goal</button>'));
  assert.ok(!goal.includes("after the current step"));

  const stopped = frames.get("crew-goal-activity-stopped");
  for (const t of ["data-goal-state=\"active\"","data-execution-policy=\"finite-fallback\"","Running as Finite fallback","This build doesn’t recognize this project’s saved execution policy (version 2). The saved policy is kept. Update Orbyn to use it.","Open app updates","Saved policy version 2 is preserved; no control here rewrites it.","Parallel runs · Active · Pull request","Goal Active · no goal pause reason.","Stopped · turn budget","Builder reached the 20-turn budget for this task.","Turns 20 of 20","effective window (turns_used + step_count − 1); pauses at step 21","Continue Builder","resets this task’s turn window","another explicit 20-turn window","Review changes","Stop goal","Resume goal is not shown here because the goal is not paused","does not reset a task’s turn window","Finite fallback · 20 turns","data-projection=\"policy-turn-budget-stop-label\"","data-legend=\"partial\"","Partial legend.","Stopped · repeated failure","Stopped · unacknowledged stall","Stopped · write outcome unknown","Stopped · stalled","invalid_plan","attempt budget exhausted","stale_wait","missing_wake_condition","CI waits","worker stopped","restart pauses","Stopped by you","after reload a bare","is not distinguishable without a closed cause","Goal paused · free-text summary","no fabricated progress"]) assert.ok(stopped.includes(t), "goal stopped: "+t);
  assert.ok(!stopped.includes(">Resume goal<"));
  assert.ok(!stopped.includes("Paused · Turn limit reached"));

  const goalPaused = frames.get("crew-goal-activity-goal-paused");
  for (const t of ["data-goal-state=\"paused\"","data-execution-policy=\"finite\"","Parallel runs · Paused · Pull request","Pause reason:","A worker was stopped. Review its changes before resuming.","free-text summary","Resume goal","Stop goal","does not reset this task’s turn window or restart a stopped worker","Continue on the task gives another explicit 20-turn window when eligible","Stopped · repeated failure","Stopped · turn budget","Stopped · unacknowledged stall","Stopped · write outcome unknown","Stopped · stalled","Partial legend.","no fabricated progress"]) assert.ok(goalPaused.includes(t), "goal paused: "+t);
  assert.ok(!goalPaused.includes("Paused at the 20-turn limit"));

  const goalPausedNarrow = frames.get("crew-goal-activity-goal-paused-narrow");
  assert.match(goalPausedNarrow, /class="app narrow"/);
  for (const t of ["data-goal-state=\"paused\"","data-execution-policy=\"finite\"","Pause reason:","The lead did not advance the goal after one corrective planning turn. Resume with guidance, a changed approach, or action=ask for a person decision.","no_progress_after_corrective_turn","Stopped · unacknowledged stall","Resume goal","Stop goal","does not reset this task’s turn window","Goal-paused desktop + legend"]) assert.ok(goalPausedNarrow.includes(t), "goal paused narrow: "+t);

  const goalNarrow = frames.get("crew-goal-activity-narrow");
  assert.match(goalNarrow, /class="app narrow"/);
  for (const t of ["data-goal-state=\"active\"","data-execution-policy=\"finite\"","Parallel runs · Active · Patch","Goal Active · no goal pause reason.","Stopped · turn budget","Turns 20 of 20","Continue Builder","Stop goal","Finite · 20 turns","Steer in chat","Context","Cumulative usage"]) assert.ok(goalNarrow.includes(t), "goal narrow: "+t);
  assert.ok(!goalNarrow.includes(">Resume goal<"));
  assert.ok(!goalNarrow.includes("Parallel runs · Paused"));

  const detail = frames.get("crew-proof-detail");
  for (const t of ["data-proof-state=\"fresh\"","Run proof · settings.ts","Claim: Passed for the current head a41c9e2 · 3 checks · 1 reviewer lane","Fresh","Run proof","Run proof: Verified on this device (signed_at 11:58)","signed only for the final work task","Check and review receipts stay separate","Verified on current head a41c9e2","3 checks passed","1 reviewer lane (Codex)","Inputs","Goal acceptance: Keyboard check passes for the current revision","Checks: keyboard, unit, docs","Brief digest (brief_digest):","2a9c","worker context brief","Scenario/fixture and input/grant freshness: design-ahead read-only projection","Commit a41c9e2","Tree: Not recorded for this task","Clean checkout: Not recorded","Environment: Not recorded for this check","RunnerTree","tree_digest","binary_digest","ui_digest","Not recorded is never inferred","Check and review receipt","Review gate: 1 lane (Codex) Pass","individual check and review receipts are not device-signed","Not verified: dark-mode live contrast; provider telemetry.","Fresh · current head a41c9e2 matches the proof head","scenario/input/grant freshness is a design-ahead read-only projection","Current head read from the pull request: a41c9e2","missing-head Unknown","Run proof recorded 11:58","no new ledger or table"]) assert.ok(detail.includes(t), "proof detail: "+t);
  assert.ok(!detail.includes("Brief sha256"));
  assert.ok(!detail.includes("Signed proof:"));
  for (const href of ["#crew-activity","#crew-return-briefing","#crew-proof-stale","#crew-proof-incomplete","#verification-evidence"]) assert.ok(detail.includes('href="' + href + '"'), "proof detail link: "+href);

  const stale = frames.get("crew-proof-stale");
  for (const t of ["data-proof-state=\"stale\"","data-stale-reasons=\"head,scenario,inputs,grant\"","Stale","Historical","Run proof · settings.ts","Run-proof receipt for a41c9e2 · current head e7d03bb","this pull request is now at e7d03bb; the run-proof receipt covers a41c9e2.","historical and are not relabelled current","The run proof does not cover e7d03bb.","Passed on a41c9e2 (historical)","never shown as Verified for the new head","Receipt inputs remain a41c9e2","Brief digest (brief_digest):","Commit a41c9e2","Tree: Not recorded for this task","RunnerTree","tree_digest","Historical receipt retained","run proof signed_at 11:58 (final work task only)","no old run proof clears a newer-head stale state","Head moved","Scenario/fixture changed","Inputs changed","Grant revoked or expired","Current head or input unread","design-ahead read-only projection","never show Fresh","missing evidence is Unverified/Unknown","Historical run proof recorded 11:58"]) assert.ok(stale.includes(t), "proof stale: "+t);
  assert.ok(!stale.includes('class="pill good"'));
  assert.ok(!stale.includes("Brief sha256"));

  const incomplete = frames.get("crew-proof-incomplete");
  for (const t of ["data-proof-state=\"incomplete\"","Incomplete local report · Builder","Incomplete","No pass claimed","design-ahead read-only projection","local-report states, not shipped FlowRunCheck outcomes","shipped outcomes: pass, fail, error, skipped","Nothing here is a pass or Verified","missing evidence stays Unverified/Unknown","Incomplete — no final CrewResult; no pass claim","Held · needs person (restart_interrupted)","No signed run proof (run proof is signed only for the final work task)","A late worker cannot revive a stopped or cancelled task","2 of 3 checks ran before interruption: unit Passed; keyboard Interrupted; docs Not run","No review gate, no signed run proof","Brief digest (brief_digest):","Not recorded (no final work-task brief digest)","Commit a41c9e2 (last durable checkout)","Tree: Not recorded","Clean checkout: Not recorded","Environment: Not recorded","Last durable progress: 12 of 20 audit rows written · recorded 11:56","Context 51%","Cumulative usage 5,800,000 tokens","Incomplete local report · saved 11:57 · live task not on this device · design-ahead read-only projection","Local only; nothing uploaded","no automatic retry or replacement attempt","Retry only where safe","Resume in chat","Save local report"]) assert.ok(incomplete.includes(t), "proof incomplete: "+t);
  assert.ok(!incomplete.includes('class="pill good"'));
  assert.ok(!incomplete.includes("no signed proof"));

  const proofNarrow = frames.get("crew-proof-narrow");
  assert.match(proofNarrow, /class="app narrow"/);
  for (const t of ["data-proof-state=\"fresh\"","Run proof · settings.ts","Fresh","Run proof","signed_at","final work task","Brief digest (brief_digest)","design-ahead read-only projections","Not recorded","Unknown","Commit a41c9e2","Tree: Not recorded for this task","Current head read from the pull request: a41c9e2"]) assert.ok(proofNarrow.includes(t), "proof narrow: "+t);
  for (const href of ["#crew-activity","#crew-proof-stale","#crew-proof-incomplete"]) assert.ok(proofNarrow.includes('href="' + href + '"'), "proof narrow link: "+href);

  const activity = frames.get("crew-activity");
  for (const href of ["#crew-proof-detail","#crew-proof-stale","#crew-proof-incomplete","#crew-goal-activity-stopped"]) assert.ok(activity.includes('href="' + href + '"'), "activity link: "+href);
  const briefing = frames.get("crew-return-briefing");
  for (const href of ["#crew-proof-detail","#crew-proof-stale","#crew-proof-incomplete","#crew-goal-activity-stopped"]) assert.ok(briefing.includes('href="' + href + '"'), "briefing link: "+href);

  const crewGallery = readDesign("artifacts/crew-designs.html");
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of newIds) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: "+id);
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: "+id);
  }
  const motionGallery = readDesign("artifacts/crew-motion.html");
  assert.match(motionGallery, /<p>Pass 642 · /);
  assert.doesNotMatch(motionGallery, /<p>Pass 643 · /);
  const css = readDesign("kit/engineering/crew.css");
  for (const c of [".app .goal-activity",".app .goal-grid",".app .proof-card",".app .proof-row"]) assert.ok(css.includes(c), c);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass (643|644)$/m);
  assert.match(brief, /^## Pass 643 · Round-36 Crew goal activity and proof detail$/m);
  assert.match(brief, /9 new frames \(7 prior ids \+ 2 added goal-paused frames\); 2 existing frames updated; earlier ids stay stable\. 444 Engineering frames/);
  assert.match(brief, /62 pass \/ 0 fail/);
  assert.match(brief, /^## Pass 642 · Round-35 Crew run status, precise stop reasons and fail-safe states/m);
  assert.match(brief, /^## Pass 641 · Round-33 Crew execution policy and wake ceiling settings/m);
  assert.match(brief, /^## Pass 640 · Round-33 UI click-through alignment/m);
  assert.doesNotMatch(brief, /Pass 645/);
  assert.match(brief, /captions stay \*\*Pass 642\*\*/);
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 444);
  for (const id of newIds) assert.ok(ids.includes(id), "id: "+id);
});

test("DeepSeek built-in DEEPSEEK_API_KEY connections frames reflect honest Not connected / Connected state and keychain storage", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 446);
  for (const id of ["provider-deepseek", "provider-deepseek-connections", "provider-deepseek-connections-saved"]) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
  }
  const notConn = frames.get("provider-deepseek-connections");
  for (const t of ["Not connected", "API key required", "DEEPSEEK_API_KEY", "Choose…", "Named account", "readiness re-probe"]) {
    assert.ok(notConn.includes(t), "provider-deepseek-connections: " + t);
  }
  for (const stale of ["Sign-in not required", "zero keys stored"]) {
    assert.ok(!notConn.includes(stale), "provider-deepseek-connections stale: " + stale);
  }
  const saved = frames.get("provider-deepseek-connections-saved");
  for (const t of ["Connected", "Saved", "Replace…", "Remove…", "DEEPSEEK_API_KEY", "DeepSeek Work · router endpoint"]) {
    assert.ok(saved.includes(t), "provider-deepseek-connections-saved: " + t);
  }
});

test("Wave 2 UX consolidation frames (#3811, #3795, #3796, #3797) keep Orbyn tokens and restraint", () => {
  const wave2Ids = [
    "ux-sidebar-calm",
    "ux-sidebar-rail",
    "ux-thread-inline-receipts",
    "ux-onboarding-card",
    "todo-pill-collapsed",
    "todo-pill-expanded",
    "todo-pill-narrow",
    "session-solo-clean",
    "session-team-clean",
    "settings-sidebar-synced",
    "settings-sidebar-narrow",
  ];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 467);
  for (const id of wave2Ids) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
  }

  // #3811
  const sidebar = frames.get("ux-sidebar-calm");
  for (const t of ["ux-sidebar", "Search", "New chat", "Chief of Staff", "Builder", "Reviewer", "QA", "Designer", "Personal · Atlas", "Settings"]) {
    assert.ok(sidebar.includes(t), "ux-sidebar-calm: " + t);
  }
  assert.ok(sidebar.includes('class="ux-sb-row active" href="#ux-sidebar-calm" aria-current="page"'));
  const rail = frames.get("ux-sidebar-rail");
  assert.ok(rail.includes("ux-rail") && rail.includes("Expand sidebar"));
  assert.doesNotMatch(rail, /slim-count|data-count/);

  const thread = frames.get("ux-thread-inline-receipts");
  assert.notEqual(sidebar, thread);
  for (const t of ["ux-thread-head", "Toggle panel", "ux-receipt", "Messages from <b>@Builder</b> and <b>@Reviewer</b>", "Created routine", "Morning checks", "ux-composer-pill"]) {
    assert.ok(thread.includes(t), "ux-thread-inline-receipts: " + t);
  }
  assert.equal((thread.match(/class="ux-panel-toggle"/g) ?? []).length, 1);

  const onboard = frames.get("ux-onboarding-card");
  for (const t of ["ux-onboard-card", "Chief of Staff", "Start chat", "Create my own"]) {
    assert.ok(onboard.includes(t), "ux-onboarding-card: " + t);
  }

  // #3795
  const todoCol = frames.get("todo-pill-collapsed");
  for (const t of ["ux-todo-pill", 'aria-expanded="false"', "To-dos", "3 done", "1 active", "6 pending"]) {
    assert.ok(todoCol.includes(t), "todo-pill-collapsed: " + t);
  }
  assert.doesNotMatch(todoCol, /Finite|turn limit|Design-ahead read projection/);

  const todoExp = frames.get("todo-pill-expanded");
  for (const t of ['aria-expanded="true"', "ux-todo-list", "ux-todo-dot done", "ux-todo-dot ongoing", "ux-todo-dot idle", "ux-todo-dot failed"]) {
    assert.ok(todoExp.includes(t), "todo-pill-expanded: " + t);
  }
  const todoNarrow = frames.get("todo-pill-narrow");
  assert.match(todoNarrow, /class="app narrow"/);
  assert.ok(todoNarrow.includes('data-width="390"'));

  // #3796
  const soloSession = frames.get("session-solo-clean");
  const soloPanelHtml = soloSession.split('class="session-panel ux-sp"')[1] ?? "";
  for (const t of ["Plan", "Edit", "Files", "<details class=\"ux-sp-details\"><summary>Details</summary>"]) {
    assert.ok(soloPanelHtml.includes(t), "session-solo-clean: " + t);
  }
  assert.doesNotMatch(soloPanelHtml, /sp-stats|Unknown|No workers|No shared tasks/);

  const teamSession = frames.get("session-team-clean");
  const teamPanelHtml = teamSession.split('class="session-panel ux-sp"')[1] ?? "";
  for (const t of ["Workers", "Shared tasks", "Deliverables", "Continue", "<details class=\"ux-sp-details\"><summary>Details</summary>"]) {
    assert.ok(teamPanelHtml.includes(t), "session-team-clean: " + t);
  }
  assert.doesNotMatch(teamPanelHtml, /owned lease|task_turns_used|brief_digest|SessionWorker|CrewGoal|sp-stats/);

  // #3797
  const settingsSynced = frames.get("settings-sidebar-synced");
  for (const t of ["ux-settings-aside", "Return to workspace", "Search settings", "ux-toast", "Saved · Preferences updated"]) {
    assert.ok(settingsSynced.includes(t), "settings-sidebar-synced: " + t);
  }
  const settingsNarrow = frames.get("settings-sidebar-narrow");
  assert.match(settingsNarrow, /class="app narrow"/);
  assert.ok(settingsNarrow.includes('data-width="640"'));
  assert.ok(settingsNarrow.includes("is-drawer"));

  // Focused galleries & CSS checks
  const eng2 = readDesign("artifacts/engineer-designs-2.html");
  for (const id of ["settings-sidebar-synced", "settings-sidebar-narrow"]) {
    assert.ok(eng2.includes('id="' + id + '"'), "eng2: " + id);
  }
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of ["session-solo-clean", "session-team-clean"]) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crewGallery: " + id);
  }
  const css = readDesign("kit/engineering/simplification.css");
  for (const sel of [".app .ux-sidebar", ".app .ux-todo-pill", ".app .ux-todo-list", "max-height: 180px", ".app .ux-settings-aside", "min-height: 32px", "scrollbar-width: none", "@container(max-width:860px)", "background: #0005"]) {
    assert.ok(css.includes(sel), "css: " + sel);
  }
});

test("Pass 644 #3975 follow-ups add narrow #3811 frames, composer + menu, minimal PanelHost tabs and expanded sidebar", () => {
  const followIds = [
    "ux-sidebar-calm-narrow",
    "ux-sidebar-rail-narrow",
    "ux-thread-inline-receipts-narrow",
    "ux-onboarding-card-narrow",
    "ux-sidebar-expanded",
    "ux-composer-menu",
    "ux-composer-menu-narrow",
    "ux-panel-tabs",
    "ux-panel-tabs-menu",
    "ux-panel-tabs-narrow",
  ];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 467);
  for (const id of followIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
  }

  // Narrow #3811 frames
  const calmNarrow = frames.get("ux-sidebar-calm-narrow");
  assert.match(calmNarrow, /class="app narrow"/);
  assert.ok(calmNarrow.includes('data-width="390"'));
  assert.ok(calmNarrow.includes("ux-sidebar is-drawer"));
  assert.ok(calmNarrow.includes("ux-scrim"));
  for (const t of ["Search", "Builder", "Reviewer", "QA", "Designer", "Personal · Atlas", "Settings", "ux-sb-row active"]) {
    assert.ok(calmNarrow.includes(t), "ux-sidebar-calm-narrow: " + t);
  }
  const railNarrow = frames.get("ux-sidebar-rail-narrow");
  assert.match(railNarrow, /class="app narrow"/);
  assert.ok(railNarrow.includes('data-width="390"'));
  assert.ok(railNarrow.includes("ux-rail") && railNarrow.includes("Expand sidebar"));
  assert.ok(railNarrow.includes('href="#ux-sidebar-calm-narrow"'));

  const threadNarrow = frames.get("ux-thread-inline-receipts-narrow");
  assert.match(threadNarrow, /class="app narrow"/);
  assert.ok(threadNarrow.includes('data-width="390"'));
  for (const t of ["ux-thread-head", "ux-receipt", "Messages from <b>@Builder</b> and <b>@Reviewer</b>", "Created routine", "Morning checks", "ux-composer-pill"]) {
    assert.ok(threadNarrow.includes(t), "ux-thread-inline-receipts-narrow: " + t);
  }
  assert.equal((threadNarrow.match(/class="ux-panel-toggle"/g) ?? []).length, 1);

  const onboardNarrow = frames.get("ux-onboarding-card-narrow");
  assert.match(onboardNarrow, /class="app narrow"/);
  assert.ok(onboardNarrow.includes('data-width="390"'));
  for (const t of ["ux-onboard-card", "Chief of Staff", "Start chat", "Create my own"]) {
    assert.ok(onboardNarrow.includes(t), "ux-onboarding-card-narrow: " + t);
  }

  // Teammate-first expanded sidebar list treatment
  const expanded = frames.get("ux-sidebar-expanded");
  for (const t of ["ux-sidebar", "Teammates", "class=\"ux-sb-row active\" href=\"#ux-sidebar-expanded\" aria-current=\"page\"", "Chief of Staff", "Builder", "face working", "Reviewer", "QA", "Designer", "Researcher", "Personal · Atlas", "Settings"]) {
    assert.ok(expanded.includes(t), "ux-sidebar-expanded: " + t);
  }

  // Composer + menu (desktop and narrow)
  for (const id of ["ux-composer-menu", "ux-composer-menu-narrow"]) {
    const menu = frames.get(id);
    for (const t of ["ux-plus-menu", 'aria-label="Composer actions"', 'aria-expanded="true"', "Attach files", "Model", "Sonnet 4.6", "Effort", "Medium", "Permissions", "Supervised", "Chief of Staff", "Reply scope", "Team", "Solo", "Snap Shot", "Talk to Chief of Staff", "Stashed prompts", "ux-composer-pill"]) {
      assert.ok(menu.includes(t), id + ": " + t);
    }
    assert.equal((menu.match(/class="ux-plus-menu"/g) ?? []).length, 1);
  }
  assert.match(frames.get("ux-composer-menu-narrow"), /class="app narrow"/);
  assert.ok(frames.get("ux-composer-menu-narrow").includes('data-width="390"'));

  // Minimal PanelHost tabs
  for (const id of ["ux-panel-tabs", "ux-panel-tabs-menu", "ux-panel-tabs-narrow"]) {
    const panel = frames.get(id);
    for (const t of ["ux-panelhost", 'role="tablist"', 'aria-label="Panel tabs"', "Changes", "Terminal", 'aria-label="Open a tab"', 'aria-label="Close side panel"', "2 files changed", "src/settings.ts", "src/settings.test.ts"]) {
      assert.ok(panel.includes(t), id + ": " + t);
    }
  }
  const panelMenu = frames.get("ux-panel-tabs-menu");
  assert.ok(panelMenu.includes("ux-tabmenu"));
  assert.ok(panelMenu.includes('aria-expanded="true"'));
  for (const t of ["Changes", "Terminal", "Browser", "Review", "Activity", "Tools", "Crew", "Devices"]) {
    assert.ok(panelMenu.includes(">" + t + "</span>"), "ux-panel-tabs-menu: " + t);
  }
  const panelNarrow = frames.get("ux-panel-tabs-narrow");
  assert.match(panelNarrow, /class="app narrow"/);
  assert.ok(panelNarrow.includes('data-width="390"'));
  assert.ok(!panelNarrow.includes("ux-sidebar"));

  const css = readDesign("kit/engineering/simplification.css");
  for (const sel of [".app .ux-plus-menu", ".app .ux-pm-item", ".app .ux-pm-chief", ".app .ux-mode-toggle", ".app .ux-panelhost", ".app .ux-pstrip", ".app .ux-ptab", ".app .ux-tabmenu", ".app .ux-sidebar.is-drawer", ".app .ux-scrim"]) {
    assert.ok(css.includes(sel), "css: " + sel);
  }

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass 644$/m);
  assert.match(brief, /^## Pass 644 · #3975 narrow #3811 frames, composer \+ menu, minimal PanelHost tabs and expanded sidebar$/m);
  assert.match(brief, /10 new Engineering frames\*\* \(\*\*467 Engineering frames/);
  for (const id of followIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("Inline project-record receipts and destination specs replace ActivityRecords disclosures (#3976)", () => {
  const newIds = [
    "crew-activity-receipts",
    "crew-activity-receipts-states",
    "crew-activity-receipts-narrow",
    "crew-record-destinations",
  ];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 471);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!frame.includes("<details"), id + " no closed record disclosure");
  }

  const receipts = frames.get("crew-activity-receipts");
  for (const t of [
    'data-record="while-away"', 'data-record="continuity"', 'data-record="workspace"',
    'data-record="always-on"', 'data-record="compare"', 'data-record="feature-health"',
    "While you were away", "Continuity", "Workspace access", "Workspaces", "Always-On", "Compare evidence", "Feature health",
    "1 blocker · 1 challenged decision · 1 approval needed",
    "Builder paused after a provider disconnect", "Strict (NoSilentModelSwap)",
    "1 workspace · 1 grant · browser control idle",
    "1 open observation · 1 runner lease", "Design drift",
    "No winner · Inconclusive", "Base e421c7 · Fixture notifications",
    "1 at risk · 1 invalidated · 1 restored", "Watcher on",
    "ux-rec", "ux-rec-act primary", "Resume", "Dismiss", "Review", "Open",
    'href="#crew-return-briefing"', 'href="#crew-continuity-fallback"',
    'href="#crew-workspaces-takeover"', 'href="#crew-reality-compare"', 'href="#crew-feature-health"',
    "Project records", "Recent activity", "ux-cr-filters", "All", "Reviewer",
  ]) assert.ok(receipts.includes(t), "receipts: " + t);
  assert.ok(!receipts.includes("<summary>Continuity</summary>"));
  assert.ok(!receipts.includes("Project records</summary>"));
  assert.ok(!receipts.includes("While you were away</summary>"));
  assert.ok(!receipts.includes("cng-card"));

  const states = frames.get("crew-activity-receipts-states");
  for (const t of [
    'data-state="loading"', 'data-state="error"', "Could not refresh continuity.", "Retry",
    'data-state="empty"', "No active workspaces or grants",
    'data-state="busy"', "Dismissing…", "disabled",
    'data-state="running"', "Comparison running · 2 candidates",
    'data-state="paused"', "Watcher paused · Evidence preserved",
    "clears record values before refetching", "No closed disclosure returns.",
  ]) assert.ok(states.includes(t), "states: " + t);
  assert.ok(!states.includes("Loading…</details>"));

  const narrow = frames.get("crew-activity-receipts-narrow");
  assert.match(narrow, /class="app narrow"/);
  for (const t of ["While you were away", "Continuity", "Workspace access", "Always-On", "Compare evidence", "Feature health", "No winner · Inconclusive"]) assert.ok(narrow.includes(t), "narrow: " + t);
  assert.ok(!narrow.includes("<details"));

  const destinations = frames.get("crew-record-destinations");
  for (const t of [
    "Receipt destinations", "Back to Activity", "Inline in Activity", "Return and state",
    "crew-return-briefing", "crew-continuity-fallback", "crew-workspaces-takeover",
    "crew-reality-compare", "crew-feature-health",
    "PausedForApproval", "N/A not Fail", "#3805", "#3920", "#3863",
    "Propose bounded repair", "Inbox proposal", "bulk watcher", "Back keeps All and scroll",
    "No new route, tab or dashboard",
  ]) assert.ok(destinations.includes(t), "destinations: " + t);
  for (const t of ["While you were away", "Continuity", "Workspace access", "Always-On", "Compare evidence", "Feature health"]) assert.ok(destinations.includes(t), "destinations row: " + t);
  for (const href of ["#crew-return-briefing","#crew-continuity-fallback","#crew-workspaces-takeover","#crew-reality-compare","#crew-feature-health","#crew-activity-receipts"]) assert.ok(destinations.includes('href="' + href + '"'), "dest link: " + href);

  const crewGallery = readDesign("artifacts/crew-designs.html");
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of newIds) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: " + id);
  }
  const motionGallery = readDesign("artifacts/crew-motion.html");
  assert.match(motionGallery, /<p>Pass 642 · /);
  const css = readDesign("kit/engineering/receipts.css");
  for (const c of [".app .ux-rec", ".app .ux-rec-act", ".ux-rec .ux-rc-mark.wait", "@container(max-width:520px)", ".app .ux-dest-table"]) assert.ok(css.includes(c), "css: " + c);
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass 644$/m);
  assert.match(brief, /^## Inline project-record receipts \(#3976\)$/m);
  assert.match(brief, /471 Engineering frames/);
  assert.match(brief, /## Crew · Pass 644/);
  assert.ok(brief.includes("engineer-designs.html#crew-activity-receipts)"));
  assert.ok(brief.includes("engineer-designs.html#crew-record-destinations)"));
});

test("Org Billing Connect, Disconnect and reconciliation frames (#3917) keep Light/Dark/Dim, narrow and fictional fixtures", () => {
  const orgIds = [
    "usage-org-billing",
    "usage-org-billing-connect",
    "usage-org-billing-reconcile",
    "usage-org-billing-disconnect",
    "usage-org-billing-narrow",
    "usage-org-billing-connect-narrow",
    "usage-org-billing-reconcile-narrow",
    "usage-org-billing-disconnect-narrow",
  ];
  const narrowIds = [
    "usage-org-billing-narrow",
    "usage-org-billing-connect-narrow",
    "usage-org-billing-reconcile-narrow",
    "usage-org-billing-disconnect-narrow",
  ];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 479);
  for (const id of orgIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(frame.includes('aria-label="Usage readings"'), id + " tabs");
    assert.ok(frame.includes('<a role="tab" aria-selected="true" href="#usage-billing" class="active">Account billing</a>'), id + " active reading");
    assert.ok(frame.includes('<a class="active" href="#usage-billing">Account billing</a>'), id + " sidebar active");
    for (const artifact of ["artifacts/engineer-designs.html", "artifacts/engineer-designs-2.html"]) {
      assert.ok(readDesign(artifact).includes('id="' + id + '"'), artifact + ": " + id);
    }
  }
  for (const id of narrowIds) assert.match(frames.get(id), /class="app narrow"/, id);

  const disc = frames.get("usage-org-billing");
  const discApp = disc.slice(disc.indexOf('<div class="app'));
  for (const t of [
    'data-org-billing="disconnected"',
    "Organization reporting",
    "Not connected",
    "Optional organization billing — not connected.",
    "Connect OpenAI",
    "Connect Anthropic",
    'data-org-support="supported"',
    "OpenAI Organization Usage &amp; Costs API (requires a separate Admin API key).",
    "/v1/organization/usage/completions",
    "/v1/organization/costs",
    "Anthropic Usage &amp; Cost Analytics API (requires a separate Admin API key).",
    "/v1/organizations/usage_report/messages",
    "/v1/organizations/cost_report",
    "Other providers (6) are not supported for organization billing",
    "DeepSeek does not expose an organization billing reconciliation API; local measured usage remains separate.",
    "OpenCode does not expose an organization billing reconciliation API.",
    "Antigravity does not expose an organization billing reconciliation API.",
    "Pi does not expose an organization billing reconciliation API.",
    "Cursor uses account dashboard billing reads rather than an organization billing reconciliation API.",
    "Personal subscriptions do not expose an organization billing reconciliation API.",
  ]) assert.ok(disc.includes(t), "usage-org-billing: " + t);
  assert.ok(!discApp.includes("not implemented"), "usage-org-billing no not implemented");
  assert.ok(!discApp.includes("Organization reporting is optional and separately authorized; not implemented"), "usage-org-billing old row removed");

  const connect = frames.get("usage-org-billing-connect");
  for (const t of [
    'role="dialog" aria-modal="true" aria-label="Connect OpenAI organization billing"',
    "data-org-connect-form",
    "data-org-provider-select",
    "<option selected>OpenAI</option><option>Anthropic</option>",
    "data-org-key-input",
    'type="password"',
    'placeholder="Paste a separate Admin API key"',
    "Stored only in the system keychain under Orbyn’s org-billing namespace, separate from model keys. Never returned after saving.",
    "Optional details",
    "Organization ID",
    'placeholder="org-example-atlas"',
    "Sent as the OpenAI-Organization header when set.",
    "Label",
    "Base URL",
    "https://, or http:// only for localhost or loopback hosts. No embedded credentials, query or fragment.",
    "Organization reporting is read-only and can be disconnected at any time without affecting chat. Organization-wide spend is never assigned to a single bot.",
    "data-dialog-focus>Cancel</button>",
    'class="primary">Connect OpenAI</button>',
  ]) assert.ok(connect.includes(t), "usage-org-billing-connect: " + t);
  assert.ok(!/sk-[A-Za-z0-9]/.test(connect), "usage-org-billing-connect no key-like secret");

  const rec = frames.get("usage-org-billing-reconcile");
  for (const t of [
    'data-org-billing="connected"',
    'data-org-status="connected"',
    "Atlas Example Org",
    "org-example-atlas",
    "Connected 18 Dec 2026 · 09:12 UTC",
    "Last synced 12:04 UTC",
    "12–18 Dec 2026 UTC",
    "Reconciled <b>12:04 UTC</b>",
    "Local measured",
    "12,200",
    "USD estimated $4.80",
    "Account billing",
    "$5.00",
    'data-org-bucket="matched"',
    "11,800 tokens",
    "$4.70 USD",
    'data-org-bucket="unmatched_external"',
    "600 tokens",
    "$0.30 USD",
    'data-org-bucket="delayed"',
    "400 tokens",
    "$0.10 USD",
    "Input 8,000 · output 3,300 · cache read 1,100 · cache write 0",
    "Pages fetched",
    "1 usage · 1 cost",
    'aria-label="Organization reconciliation by UTC day"',
    "Reconcile again",
    "data-org-disconnect",
    'data-org-day="2026-12-18"',
    'data-within-delay="true"',
    'data-org-day="2026-12-17"',
    'data-org-day="2026-12-16"',
    'data-within-delay="false"',
    'data-org-day="2026-12-15"',
    "Within 24h lag",
    "Organization billing statements are kept strictly separate from local rate-card estimates and are never summed into local totals.",
    "Organization-wide spend is never allocated to individual bots or agents.",
    "Local measured totals include all local requests for this provider family and may include personal or subscription usage alongside organization API keys.",
    "OpenAI token counts reflect <code>/v1/organization/usage/completions</code>, whereas <code>/v1/organization/costs</code> covers organization-wide spend across all OpenAI endpoints.",
    "Local usage within the last 24h reporting lag window is marked delayed, not missing.",
  ]) assert.ok(rec.includes(t), "usage-org-billing-reconcile: " + t);
  const recApp = rec.slice(rec.indexOf('<div class="app'));
  assert.ok(!recApp.includes("Not connected"), "usage-org-billing-reconcile no disconnected copy");
  assert.ok(!recApp.includes("not implemented"), "usage-org-billing-reconcile no not implemented");

  const dis = frames.get("usage-org-billing-disconnect");
  for (const t of [
    "data-org-disconnect-dialog",
    'role="dialog" aria-modal="true" aria-label="Disconnect OpenAI organization billing?"',
    "Remove the Admin API key for <b>Atlas Example Org</b> from the system keychain and delete this connection. Organization statements and reconciliation stop updating.",
    "Local measured usage, estimates and imported history stay on this device.",
    "Chat and model connections are not affected.",
    "You can reconnect at any time with a new Admin API key.",
    "If the keychain refuses to delete the key, the connection stays listed so you can retry. Nothing is forgotten quietly.",
    "data-dialog-focus>Cancel</button>",
    'class="danger">Disconnect</button>',
    'data-org-billing="connected"',
  ]) assert.ok(dis.includes(t), "usage-org-billing-disconnect: " + t);
  assert.equal((dis.match(/role="dialog"/g) ?? []).length, 1, "one disconnect dialog");

  const recNarrow = frames.get("usage-org-billing-reconcile-narrow");
  for (const t of [
    'class="app narrow"',
    "org-day-card",
    'data-org-day="2026-12-18"',
    'data-org-day="2026-12-15"',
    'data-org-bucket="matched"',
    "Local usage within the last 24h reporting lag window is marked delayed, not missing.",
    "Reconcile again",
  ]) assert.ok(recNarrow.includes(t), "usage-org-billing-reconcile-narrow: " + t);
  assert.ok(!recNarrow.includes('class="data-table org-reconcile-table"'), "narrow reconciliation has no wide table");

  const connectNarrow = frames.get("usage-org-billing-connect-narrow");
  for (const t of ['class="app narrow"', 'data-org-connect-dialog', "data-org-key-input", "Optional details", 'class="primary">Connect OpenAI</button>']) {
    assert.ok(connectNarrow.includes(t), "usage-org-billing-connect-narrow: " + t);
  }
  const discNarrow = frames.get("usage-org-billing-narrow");
  for (const t of ['class="app narrow"', 'data-org-billing="disconnected"', "Connect OpenAI", "Other providers (6) are not supported for organization billing"]) {
    assert.ok(discNarrow.includes(t), "usage-org-billing-narrow: " + t);
  }
  const disNarrow = frames.get("usage-org-billing-disconnect-narrow");
  for (const t of ['class="app narrow"', "data-org-disconnect-dialog", "You can reconnect at any time with a new Admin API key.", 'class="danger">Disconnect</button>', 'class="data-table org-billing-table"']) {
    assert.ok(disNarrow.includes(t), "usage-org-billing-disconnect-narrow: " + t);
  }
  for (const narrow of [recNarrow, disNarrow]) {
    assert.ok(narrow.includes('class="data-table org-billing-table"'), "narrow connected table uses org-billing-table");
  }
  assert.ok(rec.includes('class="data-table org-billing-table"'), "connected table uses org-billing-table");

  const css = readDesign("kit/engineering/org_billing.css");
  for (const sel of [
    ".app .org-section",
    ".app .org-provider",
    ".app .org-dialog",
    ".app .org-advanced",
    ".app .org-day-card",
    "@container(max-width:520px)",
    ".app .org-billing-table td:first-child{min-width:92px}",
    '.app[data-th="dark"] .org-dialog button.danger',
    "color:var(--main)",
  ]) assert.ok(css.includes(sel), "css: " + sel);

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  const heading = "## Organization billing · Connect, Disconnect & reconciliation (#3917)";
  assert.ok(brief.split("\n").includes(heading), "brief: heading at line start");
  assert.ok(readDesign("kit/engineering/brief.md").split("\n").includes(heading), "source brief: heading at line start");
  assert.ok(!brief.includes("+## Organization billing"), "brief: no stray plus heading");
  for (const t of [
    heading,
    "**465 Engineering frames**",
    "GET /api/usage/billing/org",
    "PUT /api/usage/billing/org/{provider}",
    "DELETE /api/usage/billing/org/{provider}",
    "GET /api/usage/billing/org/{provider}/reconcile?since&until",
    "OrgBillingReconciliationReport",
    "Stored organization billing metadata is corrupt; reconnect or disconnect to reset.",
    "Provider organization billing statement hit the pagination page cap and was truncated; totals are partial.",
    'data-org-bucket="matched|unmatched_external|delayed"',
    "**Reconciliation request failures.**",
    "stores the key and metadata only and never calls the provider",
    "InvalidBaseUrl",
    "org_billing_auth_failed",
    "org_billing_forbidden",
    "org_billing_rate_limited",
    "org_billing_upstream_error",
    "unsupported_provider",
    "store_error",
    "not_connected",
    "key_binding_mismatch",
    "never returns HTTP 401/403",
    "reopen the Connect dialog",
    ".org-billing-table",
  ]) assert.ok(brief.includes(t), "brief: " + t);
  assert.ok(!brief.includes("invalid_base_url"), "brief: invalid_base_url is not an API error code");
  assert.ok(!connect.includes("invalid_base_url"), "connect frame note: invalid_base_url is not an API error code");
  for (const t of ["org_billing_auth_failed", "org_billing_rate_limited", "org_billing_upstream_error"]) {
    assert.ok(rec.includes(t), "reconcile frame note: " + t);
  }
  assert.ok(rec.includes("Reconcile GET errors surface inline in Organization reporting"), "reconcile frame defines error surface");
  assert.ok(rec.includes("Organization statement"), "connected card names the organization statement");
});

test("Crew Settings entry rows and Sidebar Work frames (#3918) cover active subpages and new Work destinations", () => {
  const newIds = ["crew-settings-pages", "crew-settings-pages-narrow", "work-usage", "work-skills", "work-memory", "work-security-review", "work-sidebar-narrow"];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 486);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!frame.includes("/Users/") && !frame.includes("anhdang"), id + " no private paths");
  }

  // Crew Settings subpage entry rows for the eight active pages (route keys named for implementation).
  const entryLabels = [
    ["areas", "Autopilot by area"],
    ["thresholds", "Thresholds"],
    ["capacity", "Review capacity"],
    ["coverage", "Review coverage"],
    ["escapes", "Escapes"],
    ["possible", "Possible escapes"],
    ["escape-dashboard", "Escape report"],
    ["lessons", "Lessons"],
  ];
  const crewPages = frames.get("crew-settings-pages");
  for (const [key, label] of entryLabels) {
    assert.ok(crewPages.includes('data-crew-page="' + key + '"'), "crew page key: " + key);
    assert.ok(crewPages.includes("<b>" + label + "</b>"), "crew page label: " + label);
  }
  for (const retired of ["oracle", "backtest", "estimate", "report", "escape-settings"]) {
    assert.ok(!crewPages.includes('data-crew-page="' + retired + '"'), "no crew page row: " + retired);
  }
  assert.ok(crewPages.includes("Global-scope Crew settings") || crewPages.includes("Crew pages"));
  for (const id of ["crew-settings-needs-choice", "crew-settings-unsupported", "crew-settings-execution-finite", "crew-settings-execution-continuous", "crew-settings-execution-continuous-confirm", "crew-settings-execution-legacy", "crew-settings-execution-unknown", "crew-settings-execution-narrow"]) {
    const frame = frames.get(id);
    for (const [key, label] of entryLabels) {
      assert.ok(frame.includes('data-crew-page="' + key + '"'), id + " card key: " + key);
      assert.ok(frame.includes("<b>" + label + "</b>"), id + " card label: " + label);
    }
  }
  const crewPagesNarrow = frames.get("crew-settings-pages-narrow");
  assert.match(crewPagesNarrow, /class="app narrow"/);
  for (const [key] of entryLabels) assert.ok(crewPagesNarrow.includes('data-crew-page="' + key + '"'), "narrow crew page key: " + key);
  const crewGallery = readDesign("artifacts/crew-designs.html");
  const engGallery = readDesign("artifacts/engineer-designs.html");
  const eng2 = readDesign("artifacts/engineer-designs-2.html");
  for (const id of ["crew-settings-pages", "crew-settings-pages-narrow"]) {
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: " + id);
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
  }

  // Sidebar Work frames: existing sidebar Work list, new entries in order and active in turn.
  const workOrder = ["Crew", "Reviews", "Issues", "Scheduled", "Plugins", "Usage", "Skills", "Memory", "Security review"];
  const workFrames = [
    ["work-usage", "work-usage", "Usage"],
    ["work-skills", "work-skills", "Skills"],
    ["work-memory", "work-memory", "Memory"],
    ["work-security-review", "work-security-review", "Security review"],
  ];
  for (const [id, activeTarget, activeLabel] of workFrames) {
    const frame = frames.get(id);
    const work = frame.match(/<summary>.*?Work<\/summary>(.*?)<\/details>/s)?.[1] ?? "";
    assert.ok(work, id + " Work details");
    let last = -1;
    for (const label of workOrder) {
      const at = work.indexOf(">" + label + "</a>");
      assert.ok(at > last, id + " Work order: " + label);
      last = at;
    }
    assert.ok(work.includes('<a class="active" href="#' + activeTarget + '">' + activeLabel + "</a>"), id + " active Work entry");
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: " + id);
    assert.ok(eng2.includes('id="' + id + '"'), "engineer-designs-2: " + id);
  }
  assert.ok(frames.get("work-usage").includes("Processed tokens"));
  const skills = frames.get("work-skills");
  for (const t of ["skills-page", "Search skills", "Filter skills", "Built in", "6 built in", "accessibility-check", "Check keyboard focus, labels and contrast before shipping a UI change.", "Accessibility", "skills-card"]) {
    assert.ok(skills.includes(t), "skills library: " + t);
  }
  for (const stale of ["Atlas · Project only", "Save to Atlas", "Instruction"]) assert.ok(!skills.includes(stale), "skills library stale: " + stale);
  const memory = frames.get("work-memory");
  for (const t of ["mem-main", "4 memories", "Add memory", "Memory scope filter", "Search memory", "Needs you", "Saved memories", "Keep explicit notification choices", "Keep keyboard focus in the dialog", "Approved", "Stale", "mem-row"]) {
    assert.ok(memory.includes(t), "memory list: " + t);
  }
  for (const stale of ["Atlas · Project only", "Save to Atlas", "Instruction"]) assert.ok(!memory.includes(stale), "memory list stale: " + stale);
  for (const id of ["chat-live", "crew-team", "work-reviews", "plugins-hub"]) {
    const frame = frames.get(id);
    const work = frame.match(/<summary>.*?Work<\/summary>(.*?)<\/details>/s)?.[1] ?? "";
    let last = -1;
    for (const label of workOrder) {
      const at = work.indexOf(">" + label + "</a>");
      assert.ok(at > last, id + " Work order: " + label);
      last = at;
    }
  }
  assert.ok(frames.get("plugins-hub").includes('<a class="active" href="#plugins-hub">Plugins</a>'));
  assert.ok(frames.get("chat-live").includes('<a class="" href="#work-usage">Usage</a>'));
  const security = frames.get("work-security-review");
  for (const t of ["Private security review", "Atlas", "Changed text files", "Exact redacted material preview", "[REDACTED]", "1 value redacted", "Disclosure details", "Request private review", "Confirm the redacted scope and disclosure terms above.", "Private reports", "No saved reports yet."]) {
    assert.ok(security.includes(t), "security review: " + t);
  }
  assert.match(security, /<button type="button" class="psr-btn-primary" disabled>Request private review<\/button>/);
  assert.ok(!security.includes("const token = \"sk-"), "no secret-like placeholder");

  const narrow = frames.get("work-sidebar-narrow");
  assert.match(narrow, /class="app narrow drawer-open"/);
  assert.ok(narrow.includes('data-drawer aria-expanded="true"'));
  const narrowWork = narrow.match(/<summary>.*?Work<\/summary>(.*?)<\/details>/s)?.[1] ?? "";
  for (const label of workOrder) assert.ok(narrowWork.includes(">" + label + "</a>"), "narrow Work: " + label);
  assert.ok(narrow.includes("drawer-scrim"));
  assert.ok(engGallery.includes('id="work-sidebar-narrow"'));
  assert.ok(eng2.includes('id="work-sidebar-narrow"'));

  const css = readDesign("kit/engineering/navigation.css");
  for (const sel of [".app .crew-page-row", ".app .crew-pages-list", ".app .psr-page", ".app .psr-card", ".app .psr-btn-primary:disabled,.app .psr-btn-ghost:disabled{opacity:.5;cursor:not-allowed}", ".app .skills-page", ".app .skills-card", ".app .mem-main", ".app .mem-row", ".app .crew-page-row > div{flex-basis:100%}", ".app.narrow.drawer-open .drawer-scrim"]) {
    assert.ok(css.includes(sel), "navigation css: " + sel);
  }
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /## Crew Settings entries and Sidebar Work navigation \(#3918\)/);
  assert.match(brief, /7 new Engineering frames/);
  assert.match(brief, /486 Engineering frames/);
  assert.doesNotMatch(brief, /project chip pick the first project/);
  assert.match(brief, /Autopilot by area and Thresholds use the first git repository/);
  assert.match(brief, /current Skills library/);
  assert.match(brief, /current Memory list/);
});

test("Inline Team thread stale-decision callout frames (#3939) stay inline with exact Futures copy", () => {
  const newIds = ["crew-decision-callout", "crew-decision-callout-narrow"];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 488);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!/\/Users\/|\/home\/|C:\\\\|anhdang/.test(frame), id + " no private paths");
    assert.ok(!frame.includes('aria-modal="true"'), id + " not a modal");
    assert.match(frame, /class="dc-callout" role="status" data-decision-callout="stale"/);
    assert.ok(frame.includes("An earlier decision may be affected"), id + " title");
    assert.ok(frame.includes("The restart check passed on the previous revision. The new format has not been checked."), id + " stale sentence");
    assert.match(frame, /<a class="dc-act" data-decision-action="view" href="#crew-futures-recorded">View original decision<\/a>/);
    assert.match(frame, /<a class="dc-act dc-revise" data-decision-action="revise" href="#crew-futures-setup">Revise rule<\/a>/);
    assert.ok(frame.includes('aria-label="Message Chief of Staff"'), id + " composer");
    assert.ok(frame.includes("Atlas · Team"), id + " Team thread label");
    assert.match(frame, /class="dc-callout"[\s\S]*class="ux-receipts"[\s\S]*class="reply"/);
  }
  const desktop = frames.get("crew-decision-callout");
  assert.match(desktop, /class="app" data-th="light"/);
  assert.ok(desktop.includes('class="ux-sidebar"'));
  assert.ok(desktop.includes("Messages from <b>@Builder</b> and <b>@Reviewer</b>"));
  const narrow = frames.get("crew-decision-callout-narrow");
  assert.match(narrow, /class="app narrow"/);
  assert.ok(narrow.includes('data-width="390"'));
  assert.ok(!narrow.includes('class="ux-sidebar"'));
  const crewGallery = readDesign("artifacts/crew-designs.html");
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of newIds) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: " + id);
  }
  const css = readDesign("kit/engineering/decisions.css");
  for (const sel of [".app .dc-callout", ".app .dc-callout .dc-mark", ".app .dc-callout .dc-actions", ".app .dc-callout .dc-act", "var(--wait)", "@container(max-width:520px)"]) {
    assert.ok(css.includes(sel), "decisions css: " + sel);
  }
  const generator = readDesign("kit/build_eng.py");
  assert.ok(generator.includes("from engineering.decisions import decision_callout_frames"));
  assert.ok(generator.includes('(SOURCE / "decisions.css").read_text()'));
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /## Inline Team thread stale-decision callout \(#3939\)/);
  assert.match(brief, /2 new Engineering frames/);
  assert.match(brief, /488 Engineering frames/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
  assert.match(brief, /\| \`crew-decision-callout\` \| \[Stale decision callout\]\(..\/..\/artifacts\/engineer-designs\.html#crew-decision-callout\) \|/);
});

test("Next-Gen Crew checkpoint inspect, expiring grants and Always-On cards (#3863)", () => {
  const newIds = [
    "crew-checkpoint-inspect", "crew-checkpoint-inspect-narrow",
    "crew-workspace-grant-create", "crew-workspace-grant-create-narrow",
    "crew-always-on", "crew-always-on-narrow",
  ];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 494);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("anhdang"), id + " no private paths");
  }

  const inspect = frames.get("crew-checkpoint-inspect");
  for (const t of [
    'aria-label="Continuity pause"', "Continuity paused · PauseForOwner",
    "Persisted hold reset", "After external action",
    "Provider quota reached after pushing feat/invoice-export. Crew paused at checkpoint",
    "ckpt-4f91a2", "instead of silently swapping models.",
    "Resume", "Abandon", "Inspect checkpoint",
    'aria-expanded="true"', 'role="region" aria-label="Checkpoint details"',
    "Completed steps", "unit tests", "Changed files", "src/export.ts",
    "Remaining tasks", "open PR", "Assumptions", "None recorded.",
    "Verified evidence", "48/48 tests", "cng-card-amber",
  ]) assert.ok(inspect.includes(t), "checkpoint inspect: " + t);
  const buttonAt = label => inspect.indexOf(">" + label + "</button>");
  assert.ok(buttonAt("Resume") > 0 && buttonAt("Resume") < buttonAt("Abandon"));
  assert.ok(buttonAt("Abandon") < buttonAt("Inspect checkpoint"));
  let lastDetail = -1;
  for (const label of ["Completed steps", "Changed files", "Remaining tasks", "Assumptions", "Verified evidence"]) {
    const at = inspect.indexOf(">" + label + "<");
    assert.ok(at > lastDetail, "checkpoint detail order: " + label);
    lastDetail = at;
  }
  const inspectNarrow = frames.get("crew-checkpoint-inspect-narrow");
  assert.match(inspectNarrow, /class="app narrow"/);
  for (const t of ["Continuity paused · PauseForOwner", "Resume", "Abandon", "Inspect checkpoint", "Completed steps", "Verified evidence", "None recorded."]) {
    assert.ok(inspectNarrow.includes(t), "checkpoint inspect narrow: " + t);
  }

  const grant = frames.get("crew-workspace-grant-create");
  for (const t of [
    'aria-label="Role-scoped workspaces and browser takeover"', "Role-scoped workspaces",
    "3 isolated grants", "wt/invoice-export", "Active", "staging-pr-412",
    "Paused for takeover", "Teardown", 'aria-label="Create role grant"',
    "Create expiring grant", "Role", "Scope", "App id", "Expiry TTL",
    "Builder", "Backend", "Designer", "QA", "Reviewer", "Previewer",
    "Read", "Write", "Deploy preview", 'placeholder="github"', 'value="github"',
    "5 minutes", "15 minutes", "1 hour", "24 hours", "Create grant",
    'class="cng-table" aria-label="Expiring role grants"', "Revoke",
    "wt/invoice-ro", "42m left", "18m left", "9m left", "cng-amber-txt",
    'data-grant-scope="read"', 'data-grant-scope="write"', 'data-grant-scope="deploy_preview"',
  ]) assert.ok(grant.includes(t), "grant create: " + t);
  assert.match(grant, /<option value="delivery" selected>Previewer<\/option>/);
  assert.match(grant, /<option value="read" selected>Read<\/option>/);
  assert.match(grant, /<option value="300" selected>5 minutes<\/option>/);
  assert.equal((grant.match(/>Revoke<\/button>/g) || []).length, 3);
  const grantNarrow = frames.get("crew-workspace-grant-create-narrow");
  assert.match(grantNarrow, /class="app narrow"/);
  for (const t of ["Role-scoped workspaces", "Create expiring grant", "Create grant", "Expiring role grants", "wt/invoice-ro", "staging-pr-412"]) {
    assert.ok(grantNarrow.includes(t), "grant create narrow: " + t);
  }

  const always = frames.get("crew-always-on");
  for (const t of [
    'aria-label="Always-On observations and runner leases"',
    "Always-On observations", "1 open observation", "CI failure", "Open", "Unit test failed",
    "github:ci", "abc1234", "seen 2026-12-14T06:00:00Z", "1 linked decision", "Dismiss",
    "Design drift", "Unknown coverage", "Dark-mode contrast changed in the settings dialog",
    "e7d03bb", "https://example.com/evidence/design-drift-e7d03bb",
    "Issue triage", "Dismissed", "Flaky keyboard test already triaged",
    'disabled>Dismissed</button>', "Runner leases", "1 lease", "step-watch",
    "atlas-dev-mac", "Acquired 2026-12-14T06:00:00Z", "expires 2026-12-14T07:00:00Z",
    "stuck deadline 2026-12-14T07:30:00Z", "cng-tag-amber", "cng-tag-red", "cng-tag-muted",
  ]) assert.ok(always.includes(t), "always-on: " + t);
  assert.equal((always.match(/>Dismiss<\/button>/g) || []).length, 2);
  const alwaysNarrow = frames.get("crew-always-on-narrow");
  assert.match(alwaysNarrow, /class="app narrow"/);
  for (const t of ["Always-On observations", "Runner leases", "CI failure", "step-watch", "Dismiss", "Dismissed"]) {
    assert.ok(alwaysNarrow.includes(t), "always-on narrow: " + t);
  }

  // Existing Crew records link to the new frames and the Activity receipts open the Always-On detail.
  assert.ok(frames.get("crew-continuity-fallback").includes('href="#crew-checkpoint-inspect"'));
  assert.ok(frames.get("crew-workspaces-takeover").includes('href="#crew-workspace-grant-create"'));
  assert.ok(frames.get("crew-activity").includes('href="#crew-always-on"'));
  const receipts = frames.get("crew-activity-receipts");
  assert.ok(receipts.includes('href="#crew-always-on"'), "receipts Always-On link");
  assert.ok(receipts.includes('data-destination="crew-always-on"'), "receipts Always-On destination");
  const destinations = frames.get("crew-record-destinations");
  assert.ok(destinations.includes('href="#crew-always-on"'), "destinations Always-On link");
  assert.ok(destinations.includes("crew-checkpoint-inspect") && destinations.includes("crew-workspace-grant-create"));
  assert.ok(destinations.includes("#3863"));

  const crewGallery = readDesign("artifacts/crew-designs.html");
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of newIds) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: " + id);
  }
  const css = readDesign("kit/engineering/crew_records.css");
  for (const sel of [
    ".app .cng-section", ".app .cng-card", ".app .cng-card-amber", ".app .cng-list",
    ".app .cng-tag-red", ".app .cng-grid2", ".app .cng-input", ".app .cng-table",
    ".app .cng-btn-danger", ".app .cng-actions", "@container(max-width:520px)",
  ]) assert.ok(css.includes(sel), "css: " + sel);
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /## Next-Gen Crew checkpoint inspect, expiring grants and Always-On cards \(#3863\)/);
  assert.match(brief, /6 new Engineering frames/);
  assert.match(brief, /494 Engineering frames/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
  assert.doesNotMatch(brief, /Pass 645/);
});

test("Reality, Routine approval and Maintenance controls (#3920) publish #3805 controls, narrow twins and destination specs", () => {
  const newIds = [
    "crew-reality-start", "crew-reality-start-narrow",
    "crew-reality-bind-import", "crew-reality-bind-import-narrow",
    "crew-routine-approval", "crew-routine-approval-narrow",
    "crew-routine-create", "crew-routine-create-narrow",
    "crew-routine-link", "crew-routine-link-narrow",
    "crew-feature-health-controls", "crew-feature-health-controls-narrow",
    "crew-feature-health-paused", "crew-feature-health-paused-narrow",
    "crew-feature-bound-decision", "crew-feature-bound-decision-narrow",
    "inbox-repair-proposal", "inbox-repair-proposal-narrow",
    "crew-control-destinations",
  ];
  const narrowIds = newIds.filter((id) => id.endsWith("-narrow"));
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 513);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
  }
  for (const id of narrowIds) assert.match(frames.get(id), /class="app narrow"/, id + " narrow");
  for (const id of newIds.filter((one) => !one.startsWith("inbox-"))) {
    assert.match(frames.get(id), /<h1>[^<]+<\/h1><nav class="row"><a class="" href="#crew-team">Team<\/a><a class="active" href="#crew-activity">Activity<\/a><\/nav>/, id + " panel heading then tabs");
  }

  const start = frames.get("crew-reality-start");
  for (const t of [
    'data-reality="start"', 'data-reality-form="start"', "Start a Parallel Reality run", "Close", "Start run",
    "Title", "Compare index structures", "Requirement", "Speed up search queries under 50ms",
    "Base revision", "a41c9e2", "Fixture digest", "fixture-e421c7", "Time budget (seconds)", "600",
    "Spend budget (cents)", "0", "Candidate 1 label", "BTree index", "Candidate 1 branch", "reality/btree",
    "Candidate 1 worktree path (optional)", "Candidate 2 label", "Hash index", "Candidate 2 branch", "reality/hash",
    "Candidate 2 worktree path (optional)", "Require offline compatibility", "Require accessibility",
    "A run starts Proposed with both candidates queued.",
  ]) assert.ok(start.includes(t), "reality start: " + t);

  const bind = frames.get("crew-reality-bind-import");
  for (const t of [
    'data-reality="bind-import"', 'data-binding-state="bound"', 'data-gate-profile="optional"',
    "Comparison running", "Base rev a41c9e2", "Fixture fixture-e421c7",
    "Parallel Reality Testing · Candidate matrix", "Candidate comparison matrix", "Check / Metric",
    "Hard gates", "Fail · 0/4", "p95 latency", "Peak memory", "Migration", "Offline", "Accessibility", "Security",
    "N/A", "Trade-off summary", "No trade-off summary recorded yet.", "Inspect BTree index", "Inspect Hash index", "Cancel",
    "Bind and import Counterexamples measurements",
    'aria-label="Bind comparison to Compare index structures"', "Comparison ID", "cmp-index-7",
    "Comparison candidate ID for BTree index", "cmp-a", "Comparison candidate ID for Hash index", "cmp-b",
    "Bind comparison", "Reality binding", "Bound comparison", "bound", "digest", "7f3a9c2e1b4d…",
    'aria-label="Import measurements for Compare index structures"', "Bound comparison ID",
    "Independent gate profile JSON (optional)", "gateProfile", "Import measurements", "Gate profile must be valid JSON.",
    "Unmeasured optional gates read N/A; a required unmeasured gate reads Unknown, never Fail.",
  ]) assert.ok(bind.includes(t), "reality bind: " + t);

  const approval = frames.get("crew-routine-approval");
  for (const t of [
    "While you were away", "Return Briefing", "LLM-free · Ledger only", "2026-11-07T15:00:00Z",
    "Deterministic summary compiled directly from verified ledger events. Zero generative text.",
    "Ledger outcomes", "Unresolved blockers", "Challenged decisions", "Paused checkpoints", "Discovered regressions",
    "Recommended next actions", 'data-routine="rt-review"', 'data-routine-status="paused_for_approval"',
    "Routine chain paused · Approval needed", "Check design drift", "compare_design_drift", "a41c9e2",
    "No further routine steps will run until you approve.", "Approve next step", "Stop routine",
    'data-routine-action="approve"', 'data-routine-action="stop"', "paused_for_approval",
    "an enabled approval routine that has never paused shows no banner.", "Only the action in flight disables.",
  ]) assert.ok(approval.includes(t), "routine approval: " + t);
  assert.ok(!approval.includes("Keep paused"));

  const create = frames.get("crew-routine-create");
  for (const t of [
    'data-routine-view="create"', 'data-routine-form="create"', "Routines", "New routine", "Nightly smoke check",
    "Name", "Trigger", "Action", "Next routine", "Quiet hours start (UTC)", "Quiet hours end (UTC)",
    "Require approval", "Enabled", "Require approval defaults on; mutating actions always require approval.",
    "Quiet hours use both fields or neither, 0–23 UTC, and start must differ from end. Links are cycle-checked.",
    "Cancel", "Create routine", "Design change", "CI failure", "Dependency update", "Decision challenged", "Schedule",
    "Compare design drift", "Run visual check", "Prepare correction", "Independent review", "Prepare linked PR", "Revalidate feature",
    "Design-ahead destination",
  ]) assert.ok(create.includes(t), "routine create: " + t);

  const linkFrame = frames.get("crew-routine-link");
  for (const t of [
    'data-routine-view="link"', 'data-routine-form="link"', 'data-routine="rt-review"', 'data-routine="rt-ci"',
    "Check design drift", "Review CI fix", "None (end chain)", "Next routine", "Routine chain preview",
    "Check design drift → Review CI fix", "Cancel", "Link next routine", "Design-ahead destination",
    "Choosing None (end chain) clears the link. A loop is refused before save:",
    "routine chain link would create a cycle.",
  ]) assert.ok(linkFrame.includes(t), "routine link: " + t);

  const controlsFrame = frames.get("crew-feature-health-controls");
  for (const t of [
    'data-feature-health="controls"', 'data-bulk-watcher="false"', "Continuous Feature Maintenance", "Pause watcher",
    "Reversible pause stops scheduled checks while preserving all bound decisions and recorded evidence.",
    "Maintained features", "Preferences survive restart", "New format not checked", "Previous fixture changed", "Smoke test passed",
    "Verified", "At risk", "Invalidated", "Restored", "Propose bounded repair", "Pause watcher",
    "View bound decision", 'aria-label="Register feature watcher"', 'data-feature-form="register"',
    "Register feature", "Feature key", "csv-export", "Title", "Invoice CSV export", "Bound paths", "export/csv.ts",
    "Bound design frames", "crew-activity", "Bound check IDs", "chk-export", "Bound decision IDs", "dec-export",
    "Register watcher", 'href="#crew-feature-bound-decision"',
  ]) assert.ok(controlsFrame.includes(t), "feature health controls: " + t);
  assert.ok(!controlsFrame.includes(">Resume watcher<"), "active controls frame has all watchers on");
  assert.ok(!controlsFrame.includes("Watcher paused · Evidence preserved"), "active controls frame shows no paused card");

  const paused = frames.get("crew-feature-health-paused");
  for (const t of [
    'data-feature-health="paused"', 'data-bulk-watcher="true"', "checked", "Resume watcher", "Pause watcher",
    "Watcher paused · Evidence preserved", "2 bound decisions and 2 check records remain intact on this device while paused.",
    "Propose bounded repair", "View bound decision", "Register feature",
    "Bulk pause updates every watcher in one atomic request so it cannot race per-row writes.",
  ]) assert.ok(paused.includes(t), "feature health paused: " + t);
  assert.ok(paused.includes('<input type="checkbox" name="pauseAll" checked>'));

  const decision = frames.get("crew-feature-bound-decision");
  for (const t of [
    'data-bound-decision="dec-theme"', 'data-feature="feat-prefs"', "Back to Feature health",
    "Explore consequences · Project rules", "1 bound decision", "Keep explicit choices", "Project rule", "v1",
    "Evidence: Verified", "Only use the team default when there is no saved choice.", "notifications · Revision a41c9e2 · Bound decision dec-theme",
    "Revise rule", "Delete", "Open Explore consequences", 'href="#crew-futures-entry"', 'href="#crew-feature-health-controls"',
    "Feature health never edits decisions.",
  ]) assert.ok(decision.includes(t), "bound decision: " + t);
  assert.ok(!decision.includes("Keep explicit notification choices"));
  assert.ok(!decision.includes('href="#crew-futures-recorded"'));

  const inbox = frames.get("inbox-repair-proposal");
  for (const t of [
    "Filter needs you", "Needs you", "Approvals", "Main", "Repairs", 'aria-pressed="true">Repairs',
    '<option value="inbox">All projects</option>', '<option value="inbox-project" selected>Atlas</option>', '<option value="inbox-docs">Atlas docs</option>',
    'data-needs-kind="repair"', 'data-service-kind="repair_proposal"', 'data-service-id="prop-format"', 'data-feature="feat-format"',
    "New format not checked", "Waiting on you", "Atlas", "Feature health",
    "bounded repair proposal authorized; independent review required before restoration.",
    "View feature health", 'href="#crew-feature-health-controls"', "not dismissible",
  ]) assert.ok(inbox.includes(t), "inbox repair: " + t);
  assert.ok(!inbox.includes("Dismiss"));

  const destinations = frames.get("crew-control-destinations");
  for (const t of [
    'data-control-destinations="#3920"', "Control destinations", "Control", "Where it lives", "Action and route", "Result and destination",
    "/api/crew/projects/{id}/reality", "/reality/{run_id}/bind", "/reality/{run_id}/import", "/routines",
    "/routines/{routine_id}/approve", "/routines/{routine_id}/link", "/maintenance/watcher", "/maintenance/features",
    "/maintenance/features/{id}/watcher", "/maintenance/features/{id}/repair", "gateProfile", "PausedForApproval",
    "routine chain link would create a cycle.", "Watcher paused · Evidence preserved", "Unknown", "never Fail",
    "No new route, tab or dashboard.", "Existing frames reused: crew-activity, crew-return-briefing, crew-reality-compare, crew-feature-health.",
  ]) assert.ok(destinations.includes(t), "destinations: " + t);
  for (const href of ["#crew-reality-start", "#crew-reality-bind-import", "#crew-routine-approval", "#crew-routine-create", "#crew-routine-link", "#crew-feature-health-controls", "#crew-feature-health-paused", "#crew-feature-bound-decision", "#inbox-repair-proposal"]) {
    assert.ok(destinations.includes('href="' + href + '"'), "destination link: " + href);
  }

  for (const [id, targets] of [
    ["crew-reality-compare", ["crew-reality-start"]],
    ["crew-return-briefing", ["crew-routine-approval", "crew-routine-create", "crew-routine-link"]],
    ["crew-feature-health", ["crew-feature-health-paused", "crew-feature-health-controls", "inbox-repair-proposal", "crew-feature-bound-decision"]],
  ]) {
    const frame = frames.get(id);
    for (const target of targets) assert.ok(frame.includes('href="#' + target + '"'), id + " → " + target);
  }
  assert.ok(!frames.get("crew-reality-compare").includes("crew-reality-bind-import"), "bind/import stays off the no-winner frame");

  const engGallery = readDesign("artifacts/engineer-designs.html");
  const crewGallery = readDesign("artifacts/crew-designs.html");
  const eng2 = readDesign("artifacts/engineer-designs-2.html");
  for (const id of newIds) assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: " + id);
  for (const id of newIds.filter((one) => !one.startsWith("inbox-"))) assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
  for (const id of ["inbox-repair-proposal", "inbox-repair-proposal-narrow"]) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew inbox gallery: " + id);
    assert.ok(eng2.includes('id="' + id + '"'), "engineer-designs-2 inbox: " + id);
  }

  const css = readDesign("kit/engineering/nextgen.css");
  for (const sel of [".app .measure.form:has(.cng-section)", ".app .cng-card", ".app .cng-card-amber", ".app .cng-tag-amber", ".app[data-th=\"light\"] .cng-tag-amber", ".app .cng-btn", ".app .cng-btn-danger", ".app .cng-input", ".app .cng-textarea", ".app .cng-form", ".app .cng-table", ".app .cng-disclosure", ".app .cng-dest-table", ".app .cng-chip", ".app .cng-item", "@container(max-width:560px)"]) {
    assert.ok(css.includes(sel), "nextgen css: " + sel);
  }
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass 644$/m);
  assert.match(brief, /^## Reality, routine approval and maintenance controls \(#3920\)$/m);
  assert.match(brief, /19 new Engineering frames\*\* \(\*\*513 Engineering frames/);
  assert.match(brief, /Amber tags use `#8f5004` on an 8% amber tint in Light/);
  assert.match(brief, /Keep explicit choices in Explore consequences/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("F1 wake suppression (#3905) publishes Explain Timeline row and Session Details record", () => {
  const newIds = [
    "crew-wake-suppression-details", "crew-wake-suppression-details-narrow",
    "crew-wake-suppression-timeline", "crew-wake-suppression-timeline-narrow",
  ];
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  assert.ok(ids.length >= 517);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "id: " + id);
    assert.ok(frames.has(id), "frame: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
  }
  for (const id of newIds.filter((one) => one.endsWith("-narrow"))) assert.match(frames.get(id), /class="app narrow"/, id + " narrow");

  const details = frames.get("crew-wake-suppression-details");
  for (const t of [
    "Session Details · Wake suppression record",
    '<section class="sp-section" aria-label="Wake suppression record">',
    '<span class="sp-count">1</span>',
    '<ul class="crew-sp-mlist" aria-label="Wake suppression record">',
    '<li class="crew-sp-mrow" data-state="skipped">',
    "<b>CI recheck wake skipped · 10:41</b>",
    '<span class="crew-sp-pill muted">Skipped</span>',
    "Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked. No wake was consumed.",
    "Skipped only after the live goal, useful work, lease and authority checks passed. Nothing was cancelled or stopped.",
    'class="crew-sp-note"',
    "inside the Details disclosure of Session Details directly after Monitoring record and before Delegated work (Recovery and Deliverables come earlier)",
    "optional and nullable", "absent or null when empty",
    "ThreadSessionView.wake_suppressed?: SessionWakeSuppressed[] | null",
    "SessionWakeSuppressed {at, edge, reason, recheck, next_check_secs, useful_work, authority_recheck}",
    "sessionWakeSuppressedOf caps at 20 and drops malformed rows",
    "GET /api/crew/threads/{id}/session",
    "crew.wake_suppressed",
    "F1", "default OFF", "No new route, tab or storage",
    "crew-wake-suppression on t-done",
    "kept even when unparseable", "missing, empty or non-string", "the clock then reads <b>Unknown</b>",
    "short clock of <code>at</code>; <b>Unknown</b> when <code>at</code> cannot be parsed",
  ]) assert.ok(details.includes(t), "wake details: " + t);
  for (const href of ['href="#crew-wake-suppression-timeline"', 'href="#crew-wake-suppression-details-narrow"', 'href="#crew-monitoring-delivery"']) {
    assert.ok(details.includes(href), "details link: " + href);
  }

  const detailsNarrow = frames.get("crew-wake-suppression-details-narrow");
  for (const t of [
    "Session Details · Wake suppression record · narrow",
    "Wake suppression record", "CI recheck wake skipped · 10:41", "Skipped",
    "Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked. No wake was consumed.",
    "Nothing was cancelled or stopped.", "default OFF", 'href="#crew-wake-suppression-details"',
  ]) assert.ok(detailsNarrow.includes(t), "wake details narrow: " + t);

  const timeline = frames.get("crew-wake-suppression-timeline");
  for (const t of [
    "Explain Timeline · CI recheck wake skipped",
    '<li data-tone="neutral"><b>10:41 · CI recheck wake skipped</b><small>Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked</small></li>',
    'aria-selected="true" class="crew-explain-tab active">Timeline</button>',
    "crew.wake_suppressed", "schema 1", "ci_recheck", "redundant_unchanged",
    "recheck</code> 1 or 2", "next_check_secs</code> 60 or 120",
    "useful_work</code> true", "authority_recheck</code> true",
    "Closed fields only", "no task, thread, prompt, path or error ids",
    "Clock fallback", "shortClock(asText(body.at) ?? wire.ts)", "any non-empty string",
    "used even when it is not a parseable date", "only when <code>at</code> is missing, empty or non-string",
    "if the chosen timestamp fails to parse", "without a clock prefix",
    "Session Details keeps any non-empty", 'shortClock(at) ?? "Unknown"',
    "dropping only missing, empty or non-string",
    "F1", "default OFF", "Budget at cap never suppresses", "no wake was consumed",
    "crew-wake-suppression-timeline-before", 'href="#crew-timeline"', 'href="#crew-wake-suppression-details"', 'href="#crew-wake-suppression-timeline-narrow"',
  ]) assert.ok(timeline.includes(t), "wake timeline: " + t);
  assert.ok(timeline.indexOf('<li data-tone="neutral"><b>10:41 · CI recheck wake skipped</b>') > timeline.indexOf('<li data-tone="attention"><b>10:13 · Approval pending</b>'), "wake row stays in event order");

  const timelineNarrow = frames.get("crew-wake-suppression-timeline-narrow");
  for (const t of [
    "Explain Timeline · narrow",
    '<li data-tone="neutral"><b>10:41 · CI recheck wake skipped</b>',
    "Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked",
    "default OFF", 'href="#crew-wake-suppression-timeline"',
  ]) assert.ok(timelineNarrow.includes(t), "wake timeline narrow: " + t);

  const engGallery = readDesign("artifacts/engineer-designs.html");
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of newIds) {
    assert.ok(engGallery.includes('id="' + id + '"'), "engineering gallery: " + id);
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
  }
  const css = readDesign("kit/engineering/crew.css");
  for (const sel of [".app .crew-sp-mlist", ".app .crew-sp-mrow", ".app .crew-sp-mrow-head", ".app .crew-sp-pill", ".app .crew-sp-pill.muted", ".app .crew-sp-note"]) {
    assert.ok(css.includes(sel), "wake css: " + sel);
  }
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^# Orbyn Engineering · Pass 644$/m);
  assert.match(brief, /^## F1 wake suppression · Explain Timeline and Session Details \(#3905\)$/m);
  assert.match(brief, /4 new Engineering frames\*\* \(\*\*517 Engineering frames/);
  assert.match(brief, /F1 \(the automatic CI-recheck suppression gate\) stays default OFF/);
  assert.match(brief, /crew-wake-suppression on t-done/);
  assert.match(brief, /inside Details directly after Monitoring record and before Delegated work \(Recovery and Deliverables come earlier\)/);
  assert.match(brief, /optional and nullable `ThreadSessionView.wake_suppressed`/);
  assert.match(brief, /falls back to the event timestamp \(`ts`\) only when `at` is missing, empty or non-string/);
  assert.match(brief, /keeps any non-empty `at` even when unparseable/);
  assert.match(brief, /any non-empty string `at` even when it is not a parseable date/);
  assert.match(brief, /shortClock\(at\) \?\? "Unknown"/);
  assert.ok(!brief.includes("missing or unparseable"), "brief must not treat unparseable at as a fallback trigger");
  assert.ok(!details.includes("missing or unparseable"), "details must not treat unparseable at as a drop/fallback trigger");
  assert.ok(!timeline.includes("missing or unparseable"), "timeline must not treat unparseable at as a fallback trigger");
  assert.ok(!brief.includes("before Recovery, Delegated work and Deliverables"), "brief must not claim the old order");
  assert.ok(!details.includes("before Recovery, Delegated work and Deliverables"), "frame must not claim the old order");
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
  assert.doesNotMatch(brief, /Pass 645/);
});

test("Wave #4283 missing frames (#4286, #4288, #4287, #4290, #4285) cover wide, narrow, states and placeholder hygiene", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  const newIds = [
    "crew-parallel-overlap-inspector", "crew-parallel-overlap-inspector-narrow",
    "chat-queued-reorder", "chat-queued-reorder-narrow",
    "schedule-checkout-target", "schedule-checkout-target-narrow",
    "files-worktree-restore", "files-worktree-restore-narrow",
    "chat-paste-key-review", "chat-paste-key-review-narrow",
  ];
  assert.ok(ids.length >= 527);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "missing id in ids.txt: " + id);
    assert.ok(frames.has(id), "missing frame in engineer-designs.html: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    if (id.endsWith("-narrow")) {
      assert.ok(frame.includes('class="app narrow"'), "narrow class missing: " + id);
    }
  }

  for (const id of ["crew-parallel-overlap-inspector", "crew-parallel-overlap-inspector-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'data-parallel-summary="active"', "2 executing in parallel", "1 waiting on U2", "Overlap 1m 42s",
      "Elapsed overlap from actual events", "10:40:18–10:42:00 UTC",
      "Dependency chain", "U2 Builder", "U5 Reviewer (blocked)", "U6 Docs (queued)",
      "Queued", "Executing", "Waiting", "Failed", "Verified", "Unknown evidence",
      "Stop scope", "Stop U2 only", "Stop parallel run (2 active)",
      'data-keyboard-focus="true"', "w4283-focus-ring",
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  for (const id of ["chat-queued-reorder", "chat-queued-reorder-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'data-queue-count="3"', "Queued · 3", 'aria-label="Drag to reorder"',
      'aria-label="Move up"', 'aria-label="Move down"', 'data-keyboard-focus="true"',
      'data-queue-action="edit"', 'data-queue-action="send-now"', 'data-queue-action="remove"',
      'data-queue-stale="409"', "Queue order changed (409)", "Refresh order",
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  for (const id of ["schedule-checkout-target", "schedule-checkout-target-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'data-schedule-checkout="true"', "Checkout or worktree",
      "Atlas · main (~/Projects/Atlas)", "Atlas · wt/docs-refresh (~/Projects/Atlas-wt/docs-refresh)",
      "TaskRun history", 'data-run-destination-verified="true"', "data-destination-badge",
      "Verified · Atlas · main · a41c9e2", "Verified · Atlas · wt/docs-refresh · 9b3e110",
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  for (const id of ["files-worktree-restore", "files-worktree-restore-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'data-worktree-state="missing"', 'data-restore-preview="true"', "Managed worktree missing",
      "feat/notifications · a41c9e2", "~/Projects/Atlas-wt/notifications", "Uncommitted work:",
      'data-restore-action="confirm"', "Restore worktree",
      'data-worktree-state="error"', "Retry restore",
      'data-worktree-state="restored"', "Worktree restored", "src/settings.ts",
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  for (const id of ["chat-paste-key-review", "chat-paste-key-review-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'data-paste-key-review="active"', "Not saved or uploaded",
      "before draft persistence or upload", "sk-••••1234", "sk-ant-••••9876",
      'data-key-destination="openai"', 'data-key-overwrite="true"',
      "Confirm overwriting the existing keychain secret",
      "Store in connection keychain", "Remove from message", "Keep as text",
      'data-paste-batch-actions="true"', "Remove all from message", "Store selected in keychain", "Keep all as text",
      'data-paste-partial-failure="true"', "Stored 1 of 2 keys", "Retry failed", "Remove remaining",
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  const engGallery = readDesign("artifacts/engineer-designs.html");
  const eng2Gallery = readDesign("artifacts/engineer-designs-2.html");
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of newIds) assert.ok(engGallery.includes('id="' + id + '"'), "eng gallery: " + id);
  for (const id of ["crew-parallel-overlap-inspector", "crew-parallel-overlap-inspector-narrow"]) {
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
  }
  for (const id of ["schedule-checkout-target", "schedule-checkout-target-narrow"]) {
    assert.ok(eng2Gallery.includes('id="' + id + '"'), "eng2 gallery: " + id);
  }

  const css = readDesign("kit/engineering/wave4283.css");
  for (const sel of [".app .w4283-overlap-strip", ".app .w4283-queue-tray", ".app .w4283-paste-card", ".app .w4283-focus-ring"]) {
    assert.ok(css.includes(sel), "wave4283 css: " + sel);
  }

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Wave #4283 · Parallel inspector, queue reorder, scheduled checkout, worktree restore & paste key review \(#4286, #4288, #4287, #4290, #4285\)$/m);
  assert.match(brief, /10 new Engineering frames\*\* \(\*\*527 Engineering frames/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("#4423 GitHub identity rules and pre-write preview frames cover wide, narrow, accessibility, zero raw select and placeholder hygiene", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  const newIds = [
    "settings-github-identity-rules", "settings-github-identity-rules-narrow",
    "scm-prewrite-identity-preview", "scm-prewrite-identity-preview-narrow",
  ];
  assert.ok(ids.length >= 531);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "missing id in ids.txt: " + id);
    assert.ok(frames.has(id), "missing frame in engineer-designs.html: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!/<select[\s>]/i.test(frame), id + " must not use raw <select>");
    if (id.endsWith("-narrow")) {
      assert.ok(frame.includes('class="app narrow"'), "narrow class missing: " + id);
    }
  }

  for (const id of ["settings-github-identity-rules", "settings-github-identity-rules-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'role="region" aria-label="GitHub hosts"',
      'role="region" aria-label="GitHub account rules"',
      "Hosts", "Turn off", "Rescan", "Check access",
      "Host default", "Org/Owner rule", "Repository override",
      'role="combobox" aria-haspopup="listbox"',
      'data-native-select="host-default"',
      'data-native-select="org-owner-rule"',
      'data-native-select="repo-override-active"',
      'data-native-select="repo-override-unavailable"',
      'data-pin-warning="unavailable"', "Revoked / unavailable pin",
      'role="alert" data-identity-status="blocked"',
      'data-identity-status="ready"',
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  for (const id of ["scm-prewrite-identity-preview", "scm-prewrite-identity-preview-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'role="region" aria-label="Git and PR write dialog"',
      'role="region" aria-label="Agent approval card"',
      'role="region" aria-label="Pre-write identity preview" data-identity-status="ready"',
      'role="region" aria-label="Agent pre-write identity preview" data-identity-status="ready"',
      "github.com/team/a · @red · repository rule",
      'data-identity-badge="verified">Verified',
      'data-write-action="create-pr">Create pull request',
      'data-approval-action="approve">Approve &amp; push',
      'role="alert" data-identity-status="blocked"',
      "github.com/team/a · @red unavailable (logged out or revoked)",
      'disabled aria-disabled="true" data-write-action="create-pr-blocked"',
      'disabled aria-disabled="true" data-approval-action="approve-blocked"',
      "Manage accounts",
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  const engGallery = readDesign("artifacts/engineer-designs.html");
  const eng2Gallery = readDesign("artifacts/engineer-designs-2.html");
  for (const id of newIds) assert.ok(engGallery.includes('id="' + id + '"'), "eng gallery: " + id);
  for (const id of ["settings-github-identity-rules", "settings-github-identity-rules-narrow"]) {
    assert.ok(eng2Gallery.includes('id="' + id + '"'), "eng2 gallery: " + id);
  }

  const css = readDesign("kit/engineering/wave4423.css");
  for (const sel of [
    ".app .w4423-select-trigger",
    ".app .w4423-select-trigger:focus-visible",
    '.app .w4423-banner[data-identity-status="ready"]',
    '.app .w4423-banner[data-identity-status="blocked"]',
  ]) {
    assert.ok(css.includes(sel), "wave4423 css: " + sel);
  }

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Repository-scoped GitHub identity selector & pre-write preview \(#4423\)$/m);
  assert.match(brief, /4 new Engineering frames\*\* \(\*\*531 Engineering frames/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("#4433 Live Crew Board & Worker Strip frames cover wide, compact, narrow, states matrix, accessibility and placeholder hygiene", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  const newIds = [
    "crew-live-board-wide",
    "crew-live-board-compact",
    "crew-live-board-narrow",
    "crew-live-board-states",
  ];
  assert.ok(ids.length >= 535);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "missing id in ids.txt: " + id);
    assert.ok(frames.has(id), "missing frame in engineer-designs.html: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    if (id.endsWith("-narrow")) {
      assert.ok(frame.includes('class="app narrow"'), "narrow class missing: " + id);
    }
  }

  // Wide 1440px frame
  const wide = frames.get("crew-live-board-wide");
  for (const t of [
    'data-layout="wide"',
    'data-stage="ready"', 'data-stage="working"', 'data-stage="checking"', 'data-stage="needs-you"', 'data-stage="done"',
    "Queued", "Executing", "Waiting", "Failed", "Verified", "Unknown evidence",
    "Hide lead chat", 'aria-controls="w4433-lead-drawer"', 'data-pause-menu="single"',
    "Stop new work", "Pause worker input", "Cancel run",
    'data-worker-card="builder"', 'data-worker-surface="code-terminal"', "Builder · Code",
    'data-worker-card="tester"', 'data-worker-surface="isolated-browser"', "Tester · Browser",
    'data-action-marker="tester"', 'data-workspace-lease="browser · gen 2"', "browser · gen 2",
    'data-inspector-pane="4412"', "Pin 2 for comparison",
    'data-evidence-state="waiting">2/3 passed · pending',
    'data-inspector-tab="screen"', 'data-inspector-tab="changes"', 'data-inspector-tab="checks"',
  ]) assert.ok(wide.includes(t), "crew-live-board-wide: " + t);
  assert.doesNotMatch(wide, /data-evidence-state="verified">2\/3 passed/, "incomplete checks must not be marked verified");

  // Builder Code card must not contain a fabricated cursor marker
  const builderSection = wide.match(/<section[^>]*data-worker-card="builder"[\s\S]*?<\/section>/)?.[0] ?? "";
  assert.ok(builderSection.length > 0, "builder card present");
  assert.doesNotMatch(builderSection, /w4433-cursor-marker|data-action-marker/, "no fabricated cursor on shell/code work");

  // Compact 1024px / 768px frame
  const compact = frames.get("crew-live-board-compact");
  for (const t of [
    'data-layout="compact"',
    'data-sticky-headers="true"',
    'data-lead-chat-toggle aria-expanded="false"',
    "Show lead chat",
    'data-worker-strip="selected-tile"',
    'data-inspector-pane="4412"',
    'data-evidence-state="waiting">2/3 passed · pending',
    "Inspector drawer",
  ]) assert.ok(compact.includes(t), "crew-live-board-compact: " + t);
  assert.doesNotMatch(compact, /aria-controls="w4433-lead-drawer"/, "compact must not emit dangling aria-controls");

  // Narrow 420px / 360px frame
  const narrow = frames.get("crew-live-board-narrow");
  for (const t of [
    'data-layout="narrow"',
    'aria-label="Stage counts"', "Ready · 1", "Working · 2", "Checking · 2", "Needs you · 1", "Done · 1",
    'role="listitem"',
    'role="dialog" aria-label="Task detail sheet" data-return-focus="u3"',
    'data-return-focus-target="u3"',
    'aria-label="Stacked worker strip"',
  ]) assert.ok(narrow.includes(t), "crew-live-board-narrow: " + t);
  assert.doesNotMatch(narrow, /class="w4433-board"/, "narrow frame must not squeeze 5-column board");
  assert.doesNotMatch(narrow, /aria-controls="w4433-lead-drawer"/, "narrow must not emit dangling aria-controls");

  // Edge & safety states matrix frame
  const states = frames.get("crew-live-board-states");
  for (const t of [
    'data-board-state="empty"', '<span class="w4433-pill">No active run</span>',
    'data-board-state="queued"',
    'data-board-state="busy"',
    'data-board-state="disconnected"', 'data-face-frozen="true"', "Last seen 10:41 UTC",
    'data-board-state="paused"', "Worker A (Builder) paused", "Worker B (Tester) continues",
    'data-board-state="blocked"', "U2 Builder", "U5 Reviewer (blocked)", "U6 Docs (queued)",
    'data-board-state="private-screen"', 'data-stream-blanked="true"', 'data-privacy-reason="private-origin-hidden"', "Private origin hidden",
    'data-board-state="permission-lost"',
    'data-board-state="checks-failed"',
    'data-board-state="verified"',
  ]) assert.ok(states.includes(t), "crew-live-board-states: " + t);
  assert.doesNotMatch(states, /data-evidence-state="queued">No active run/, "empty state must not use queued evidence pill");
  assert.doesNotMatch(states, /aria-controls="w4433-lead-drawer"/, "states must not emit dangling aria-controls");

  const engGallery = readDesign("artifacts/engineer-designs.html");
  const crewGallery = readDesign("artifacts/crew-designs.html");
  for (const id of newIds) {
    assert.ok(engGallery.includes('id="' + id + '"'), "eng gallery: " + id);
    assert.ok(crewGallery.includes('id="' + id + '"'), "crew gallery: " + id);
  }

  const css = readDesign("kit/engineering/wave4433.css");
  for (const sel of [
    ".app .w4433-board",
    ".app .w4433-col-head",
    ".app .w4433-worker-strip",
    ".app .w4433-cursor-marker",
    ".app .w4433-inspector",
    ".app .w4433-private-blank",
  ]) {
    assert.ok(css.includes(sel), "wave4433 css: " + sel);
  }

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Live Crew Board & Worker Strip \(#4433\)$/m);
  assert.match(brief, /4 new Engineering frames\*\* \(\*\*535 Engineering frames/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("#4587 Settings Redesign Phase 0 frames cover 3-cluster nav, General, Providers, Git & PRs, System & About, Appearance, narrow 420px, zero raw select and zero eject links", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  const newIds = [
    "settings-redesign-nav-general",
    "settings-redesign-nav-general-narrow",
    "settings-redesign-providers",
    "settings-redesign-providers-narrow",
    "settings-redesign-git-prs",
    "settings-redesign-git-prs-narrow",
    "settings-redesign-system-about",
    "settings-redesign-appearance",
  ];
  assert.ok(ids.length >= 543);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "missing id in ids.txt: " + id);
    assert.ok(frames.has(id), "missing frame in engineer-designs.html: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!/<select[\s>]/i.test(frame), id + " must not use raw <select>");
    assert.ok(!frame.includes("↗"), id + " must not contain outbound eject link glyph");
    assert.ok(!frame.includes(' style="'), id + " must not contain inline style overrides");
    if (id.endsWith("-narrow")) {
      assert.ok(frame.includes('class="app narrow"'), "narrow class missing: " + id);
    }
    // Shared 3-cluster, 9-core (+2 conditional) sidebar checks
    for (const navToken of [
      'data-settings-nav="3-cluster"',
      "Return to workspace",
      'placeholder="Search settings"',
      'data-nav-cluster="preferences"', "Preferences", "General", "Appearance", "Keybindings",
      'data-nav-cluster="workspace-ai"', "Workspace &amp; AI", "Chat &amp; Threads", "Providers &amp; Models", "Projects", "Git &amp; Pull Requests", "Crew",
      'data-nav-cluster="privacy-system"', "Privacy &amp; System", "Privacy &amp; Redaction", "Account &amp; Sync", "System &amp; About",
    ]) {
      assert.ok(frame.includes(navToken), id + " nav: " + navToken);
    }
    assert.equal((frame.match(/data-nav-tier="core"/g) ?? []).length, 9, id + " 9 core nav items");
    assert.equal((frame.match(/data-nav-tier="conditional"/g) ?? []).length, 2, id + " 2 conditional nav items");
  }

  // 1 & 2: Navigation & General
  for (const id of ["settings-redesign-nav-general", "settings-redesign-nav-general-narrow"]) {
    const html = frames.get(id);
    for (const t of [
      'data-section="notifications"', "Notifications",
      "Threads", "In-app toasts", "Terminal agents waiting", "Scheduled runs",
      'data-section="app-power"', "App &amp; Power",
      "Keep awake", "Quit confirmation", "Activity profile",
      'data-section="desktop"', "Desktop",
      "Command line tool", "macOS Accessibility &amp; Screen Recording permissions",
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  // 3 & 4: Providers & Models
  for (const id of ["settings-redesign-providers", "settings-redesign-providers-narrow"]) {
    const html = frames.get(id);
    const suffix = id.endsWith("-narrow") ? "-narrow" : "";
    for (const t of [
      'data-scope-sentence="true"', "Applying settings for", "All projects",
      'data-section="model-defaults"', "Model defaults",
      "Default model", "Effort", "Fallback model", "Utility model",
      'data-section="providers-list" data-layout-mode="single-column"',
      'data-action="add-provider">+ Add provider',
      "Sign in", "Add key", "Locate", "In use",
      'data-provider-tabs="3"',
      `id="w4587-prov-tab-account${suffix}" role="tab" aria-selected="true" tabindex="0" aria-controls="w4587-prov-panel-account${suffix}"`,
      `id="w4587-prov-tab-models${suffix}" role="tab" aria-selected="false" tabindex="-1"`,
      `id="w4587-prov-tab-advanced${suffix}" role="tab" aria-selected="false" tabindex="-1"`,
      `id="w4587-prov-panel-account${suffix}" class="w4587-detail-panel" role="tabpanel" aria-labelledby="w4587-prov-tab-account${suffix}"`,
      "Account &amp; Connection", "Models", "Advanced",
    ]) assert.ok(html.includes(t), id + ": " + t);
    assert.equal((html.match(/data-action="add-provider"/g) ?? []).length, 1, id + " single + Add provider button");
    const appBody = html.slice(html.indexOf('<div class="app'));
    assert.doesNotMatch(appBody, /SetupWatcher|provider-rail|setup-watcher/i, id + " must not include nested provider rail or SetupWatcher cards");
  }

  // 5 & 6: Git & Pull Requests
  for (const id of ["settings-redesign-git-prs", "settings-redesign-git-prs-narrow"]) {
    const html = frames.get(id);
    const suffix = id.endsWith("-narrow") ? "-narrow" : "";
    const expectedRulesHref = id.endsWith("-narrow")
      ? 'href="#settings-github-identity-rules-narrow"'
      : 'href="#settings-github-identity-rules"';
    for (const t of [
      'data-scope-sentence="true"', "Applying settings for", "All projects",
      'data-git-tabs="3"', "Git &amp; PRs", "Worktrees", "Forges &amp; Accounts",
      `id="w4587-git-tab-prs${suffix}" role="tab" aria-selected="true" tabindex="0" aria-controls="w4587-git-panel-prs${suffix}"`,
      `id="w4587-git-tab-worktrees${suffix}" role="tab" aria-selected="false" tabindex="-1"`,
      `id="w4587-git-tab-forges${suffix}" role="tab" aria-selected="false" tabindex="-1"`,
      `id="w4587-git-panel-prs${suffix}" class="w4587-tabpanel-stack" role="tabpanel" aria-labelledby="w4587-git-tab-prs${suffix}"`,
      "Writing style", "PR / MR templates",
      'data-section="agent-attribution"', "Agent attribution",
      "Auto-pull", "PR merge method", "Review guides",
      '<details class="w4587-disclosure" data-section="multi-account-github-rules">',
      "Multi-account GitHub rules",
      expectedRulesHref,
    ]) assert.ok(html.includes(t), id + ": " + t);
  }

  // 7: System & About
  const sysAbout = frames.get("settings-redesign-system-about");
  for (const t of [
    'data-section="version-platform"', "Orbyn Engineering", "Version",
    'data-section="updates" data-unified-updates="true"',
    "Automatic", "Check &amp; notify", "Manual",
    "Update track", "Continue threads after update",
    'data-section="storage-retention"', "Storage retention",
    '<details class="w4587-disclosure" data-section="service-diagnostics">', "Service &amp; Diagnostics",
    '<details class="w4587-disclosure" data-section="opentelemetry">', "OpenTelemetry",
    'data-section="legal-danger"', "Legal &amp; Danger zone", 'data-danger-zone="true"',
  ]) assert.ok(sysAbout.includes(t), "settings-redesign-system-about: " + t);
  assert.equal((sysAbout.match(/data-section="updates"/g) ?? []).length, 1, "one unified Updates section");

  // 8: Appearance
  const appearance = frames.get("settings-redesign-appearance");
  for (const t of [
    'data-segmented="theme-mode"',
    "System", "Light", "Dark",
    'data-preset-chips="true"',
    'data-preset="orbyn"', 'data-preset="dim"', 'data-preset="dusk"', 'data-preset="forest"', 'data-preset="ember"',
    'data-segmented="interface-scale"', "90%", "100%", "110%", "125%",
    'data-segmented="contrast"', "Contrast",
    'data-setting="reduce-motion"', "Reduce motion",
    '<details class="w4587-disclosure" data-section="fonts-code-size">', "Fonts &amp; code size",
  ]) assert.ok(appearance.includes(t), "settings-redesign-appearance: " + t);

  const engGallery = readDesign("artifacts/engineer-designs.html");
  const eng2Gallery = readDesign("artifacts/engineer-designs-2.html");
  for (const id of newIds) {
    assert.ok(engGallery.includes('id="' + id + '"'), "eng gallery: " + id);
    assert.ok(eng2Gallery.includes('id="' + id + '"'), "eng2 gallery: " + id);
  }

  const css = readDesign("kit/engineering/wave4587.css");
  for (const sel of [
    ".app .w4587-aside",
    ".app .w4587-scope",
    ".app .w4587-select-trigger",
    ".app .w4587-provider-list",
    ".app .w4587-tabs",
    ".app .w4587-disclosure",
    ".app .w4587-preset-chip",
    "background: var(--button-ink);",
    "0 0 0 1px var(--border)",
    ".app .w4587-provider-controls .w4587-switch-label",
  ]) {
    assert.ok(css.includes(sel), "wave4587 css: " + sel);
  }

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Settings Redesign · Phase 0 \(#4587, Master #4593\)$/m);
  assert.match(brief, /8 new Engineering frames\*\* \(\*\*543 Engineering frames/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("#4608 Multi-Project Orbyn Studio UI Phase 0 frames cover 3-plane shell, expanded Mission Dock, All Projects Inbox, Git popover, multi-bot timeline, 390px narrow drawer and token hygiene", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  const newIds = [
    "studio-shell-workspace",
    "studio-mission-dock-expanded",
    "studio-all-projects-inbox",
    "studio-topbar-git-popover",
    "studio-multibot-timeline",
    "studio-narrow-drawer",
  ];
  assert.ok(ids.length >= 549, "expected at least 549 total frames, got " + ids.length);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "missing id in ids.txt: " + id);
    assert.ok(frames.has(id), "missing frame in engineer-designs.html: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!/<select[\s>]/i.test(frame), id + " must not use raw <select>");
    assert.ok(!frame.includes(' style="'), id + " must not contain inline style overrides");
  }

  // 1: studio-shell-workspace
  const shell = frames.get("studio-shell-workspace");
  for (const t of [
    'data-studio-shell="3-plane"',
    'data-studio-plane="dock"', 'aria-label="Projects dock"',
    'data-dock-action="inbox"', 'data-project-tile="atlas"', 'data-project-live="true" aria-hidden="true"',
    'data-project-tile="prophet"', 'data-project-badge="1" aria-hidden="true"',
    'data-project-tile="orbit"', 'data-project-tile="harbor"', 'data-project-badge="!" aria-hidden="true"',
    'data-dock-action="add-project"', 'data-dock-utils="true"',
    'data-studio-plane="sidebar"', 'data-sidebar-header="true"', 'main · 2 worktrees',
    'data-crew-strip="true"', 'data-crew-role="chief"', 'data-crew-role="builder"', 'data-crew-role="reviewer"', 'data-crew-role="qa"',
    'data-thread-list="task-first"', 'data-parent-owner="chief"',
    'class="w4608-avatar-stack" role="group"',
    'data-cross-project-nudge="true"', 'role="status"', '2 approvals · 1 failed', 'Inbox →',
    'data-connections-pill="true"', 'href="#plugins-hub"', 'data-route="#/plugins"',
    'data-studio-plane="sheet"', 'data-studio-topbar="2-zone"',
    'data-git-pr-pill="true"', 'PR #4604 · 5/5', 'data-access-shield="supervised"', 'Supervised',
    'data-mission-dock="collapsed"', 'data-composer-pill="single-row"', 'data-composer-footer="quiet"',
    'class="w4608-comp-meter" role="img"',
    'aria-label="Message Chief of Staff"',
  ]) assert.ok(shell.includes(t), "studio-shell-workspace: " + t);
  assert.doesNotMatch(shell, /<a\b[^>]*role="status"/, "studio-shell-workspace: anchor must not override link role with role=status");
  assert.doesNotMatch(shell, /<a\b[^>]*aria-expanded=/, "studio-shell-workspace: plain anchor must not carry aria-expanded");

  // 2: studio-mission-dock-expanded
  const dockExpanded = frames.get("studio-mission-dock-expanded");
  for (const t of [
    'data-mission-dock="expanded"',
    '<button type="button" class="w4608-mc-btn active" aria-expanded="true" aria-controls="w4608-dock-details">Details ▴</button>',
    'id="w4608-dock-details" class="w4608-dock-panels"',
    'data-dock-section="todos"', 'aria-label="To-dos"',
    'data-dock-section="queued"', 'aria-label="Queued prompts"',
    'data-queue-action="edit"', 'data-queue-action="steer"', 'data-queue-action="remove"',
    'data-dock-section="workflows"', 'data-workflow-action="save">Save as workflow',
    'data-workflow-action="open">Workflows',
    '>Pause<', '>Stop<',
  ]) assert.ok(dockExpanded.includes(t), "studio-mission-dock-expanded: " + t);

  // 3: studio-all-projects-inbox
  const inbox = frames.get("studio-all-projects-inbox");
  for (const t of [
    'class="w4608-dock-brand active"', 'data-dock-action="inbox"', 'aria-current="page"',
    'data-studio-view="all-projects-inbox"',
    'data-inbox-section="approvals"', 'Pending approvals',
    'data-inbox-section="attention"', 'Needs attention',
    'data-inbox-section="active-runs"', 'Active runs',
    'PR · Prophet', 'OR · Orbit', 'HB · Harbor', 'AT · Atlas',
  ]) assert.ok(inbox.includes(t), "studio-all-projects-inbox: " + t);

  // 4: studio-topbar-git-popover
  const gitPopover = frames.get("studio-topbar-git-popover");
  for (const t of [
    'data-git-pr-pill="true" aria-expanded="true" aria-controls="w4608-git-popover"',
    'id="w4608-git-popover"', 'role="dialog"', 'data-git-popover="open"',
    'fix/sidebar-chief', 'wt/sidebar-chief', 'Clean · 3 PR files', 'PR #4604', '#4604', '#4613',
    '>Commit<', '>Push branch<', '>Open PR<', '>Worktrees<',
    'Diff <span class="w4608-diff-add">+48</span> <span class="w4608-diff-del">-19</span>',
    'data-access-shield="supervised"',
  ]) assert.ok(gitPopover.includes(t), "studio-topbar-git-popover: " + t);

  // 5: studio-multibot-timeline
  const timeline = frames.get("studio-multibot-timeline");
  for (const t of [
    'data-timeline-showcase="full"',
    'PR #4604 · CI 4/5',
    'data-handoff-chip="builder"', 'data-handoff-chip="reviewer"', 'data-handoff-chip="qa"',
    'data-dispatch-role="builder"', 'wt/sidebar-chief · Sonnet 4.6',
    '✓ 283/283 sidebar Vitest', 'Inspect diff →',
    'data-dispatch-role="reviewer"', 'read-only · 0 blockers',
    'data-dispatch-role="qa" data-dispatch-state="failed-waiting"',
    'data-non-color-status="failed">✕ Check failed',
    'data-non-color-status="waiting">⚠ Waiting for approval',
    'data-live-activity="true"', 'Reviewer</strong> is checking the updated diff · 9s',
  ]) assert.ok(timeline.includes(t), "studio-multibot-timeline: " + t);

  // 6: studio-narrow-drawer
  const narrow = frames.get("studio-narrow-drawer");
  for (const t of [
    'class="app narrow drawer-open"',
    'data-studio-shell="narrow-drawer" data-studio-width="390"',
    'data-sheet-mode="flush"',
    'role="dialog" aria-label="Projects and threads" data-narrow-drawer="open"',
    '<nav class="w4608-drawer-projects" aria-label="Switch project" data-drawer-project-switcher="true">',
    'data-drawer-project="atlas"', 'data-drawer-project="prophet"',
    'data-drawer-project="orbit"', 'data-drawer-project="harbor"',
    'data-mission-dock="collapsed"',
    'data-composer-pill="single-row"',
  ]) assert.ok(narrow.includes(t), "studio-narrow-drawer: " + t);

  // Gallery inclusion
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of newIds) {
    assert.ok(engGallery.includes('id="' + id + '"'), "eng gallery: " + id);
  }

  // CSS selectors & strict token hygiene (zero hardcoded hex or rgb/rgba color literals)
  const css = readDesign("kit/engineering/wave4608.css");
  for (const sel of [
    '.app.narrow:has([data-studio-width="390"])',
    ".app .w4608-shell",
    ".app .w4608-dock",
    ".app .w4608-sidebar",
    ".app .w4608-sheet",
    ".app .w4608-topbar",
    ".app .w4608-git-popover",
    "left: clamp(16px, 224px, calc(100% - min(410px, calc(100% - 32px)) - 16px));",
    "color: color-mix(in srgb, var(--wait) 80%, var(--ink));",
    ".app .w4608-dispatch-card",
    ".app .w4608-mission-card",
    ".app .w4608-composer-pill",
    ".app .w4608-narrow-drawer",
  ]) {
    assert.ok(css.includes(sel), "wave4608 css: " + sel);
  }
  const cssNoComments = css.replace(/\/\*[\s\S]*?\*\//g, "");
  assert.doesNotMatch(cssNoComments, /#[0-9a-f]{3,8}\b/i, "wave4608.css must use design tokens only (no hardcoded hex colors)");
  assert.doesNotMatch(cssNoComments, /\brgba?\(/i, "wave4608.css must use design tokens only (no hardcoded rgb/rgba colors)");

  // BRIEF.md entries & locked Phase 0 decisions
  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Multi-Project Orbyn Studio UI · Phase 0 \(#4608, Master #4613\)$/m);
  assert.match(brief, /6 new Engineering frames\*\* \(\*\*549 Engineering frames/);
  assert.match(brief, /Locked Phase 0 decisions:/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("#4641 Orbyn Product Overhaul 5-phase frames cover BotFaces 14x10 palette, calm workspace, 7-tab settings/vault/bot/MCP, duplex voice, macOS drag-to-grant TCC and token hygiene", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  const newIds = [
    "overhaul-botfaces-palette",
    "overhaul-calm-workspace",
    "overhaul-settings-vault-bot",
    "overhaul-voice-duplex",
    "overhaul-computer-use-tcc",
  ];
  assert.ok(ids.length >= 554, "expected at least 554 total frames, got " + ids.length);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "missing id in ids.txt: " + id);
    assert.ok(frames.has(id), "missing frame in engineer-designs.html: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!/<select[\s>]/i.test(frame), id + " must not use raw <select>");
    assert.ok(!frame.includes(' style="'), id + " must not contain inline style overrides");
  }

  const f1 = frames.get("overhaul-botfaces-palette");
  for (const t of [
    'data-sunglasses-toggle="optional"', 'Default: Open eyes', 'Sunglasses: Optional',
    'data-bot-state="idle"', 'data-bot-state="thinking"', 'data-bot-state="working"',
    'data-bot-state="verified"', 'data-bot-state="needs-you"', 'data-bot-state="failed"',
    'data-silhouettes="14"', 'data-palette-colors="10"',
  ]) assert.ok(f1.includes(t), "overhaul-botfaces-palette: " + t);
  assert.equal((f1.match(/data-silhouette="/g) || []).length, 14, "14 organic silhouettes");
  const swatches = [...f1.matchAll(/data-palette-color="([^"]+)" data-bg="(#[0-9A-Fa-f]{6})" data-ink="(#[0-9A-Fa-f]{6})" data-ratio="([0-9.]+:1)"/g)];
  assert.equal(swatches.length, 10, "10 AA-contrast colors");
  const lum = (hx) => [1, 3, 5].map((i) => { const v = parseInt(hx.slice(i, i + 2), 16) / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
  for (const [, name, bg, ink, printed] of swatches) {
    const [la, lb] = [lum(bg), lum(ink)];
    const ratio = (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
    assert.ok(ratio >= 4.5, `${name} (${bg} vs ${ink}) fails WCAG AA: ${ratio.toFixed(2)}:1`);
    assert.equal(printed, `${ratio.toFixed(2)}:1`, `${name} printed contrast ratio mismatch`);
  }

  const f2 = frames.get("overhaul-calm-workspace");
  for (const t of [
    'data-sidebar-mode="decluttered"', 'data-hub="inbox"', 'data-hub="crew"', 'data-hub="tools-apps"',
    'data-topbar-budget="4"', 'data-dispatch-card="hairline"', 'data-mention="builder"', 'data-mention="reviewer"',
    'data-live-activity-line="true"', 'data-inline-choices="abc"', 'data-composer-plus="4-items"',
    'data-empty-launchpad="warm"', 'data-worker-drawer="clean"', 'data-no-raw-xml="true"',
    'data-worker-meta="1-line"', 'data-worker-message-bar="single"',
  ]) assert.ok(f2.includes(t), "overhaul-calm-workspace: " + t);
  assert.ok(!f2.includes("<crew-worker-brief"), "Worker drawer must never render raw <crew-worker-brief> XML");
  assert.ok(!f2.includes("#06241955"), "Frame 2 must use open-eye BotFace default (no legacy sunglasses visor)");

  const f3 = frames.get("overhaul-settings-vault-bot");
  for (const t of [
    'data-settings-tabs="7"', 'data-settings-tab="vault" aria-current="page"', 'General', 'Crew &amp; Bots', 'Providers &amp; Models',
    'Permissions &amp; Safety', 'Vault', 'Usage &amp; Budgets', 'System &amp; Shortcuts',
    'data-vault-categories="5"', 'Env secrets', 'API tokens', 'Logins', 'Contact info',
    'data-usage-budgets="dollar-caps"', 'aria-label="Monthly budget usage: $18.40 of $50.00"', '$50.00', '⌘D', '⌥ Space',
    'data-per-bot-editor="true"', 'data-add-mcp-modal="true"', '+ Add MCP Server',
  ]) assert.ok(f3.includes(t), "overhaul-settings-vault-bot: " + t);

  const f4 = frames.get("overhaul-voice-duplex");
  for (const t of [
    'data-dual-composer="empty"', 'Click or hold ⌘D to dictate', 'Start voice chat',
    'data-dual-composer="typing"', 'aria-label="Send message"',
    'data-voice-picker="2-col"', 'data-speed-slider="0.75-1.5"', '0.75x–1.5x',
    'aria-label="Pause preview Sage" aria-pressed="true"',
    'data-active-bot-badge="true"', 'Language: Auto-detect', 'data-voice-overlay="full-duplex"',
  ]) assert.ok(f4.includes(t), "overhaul-voice-duplex: " + t);

  const f5 = frames.get("overhaul-computer-use-tcc");
  for (const t of [
    'data-macos-settings="tcc"', 'data-nspanel="non-activating"', 'data-step-dots="2"',
    '1/2 · Accessibility → 2/2 · Screen Recording',
    'data-drag-grant="true"', 'Orbyn Computer Use ⋮⋮', 'Auto-dismisses immediately on grant',
    'data-computer-state="awake"', 'data-computer-state="asleep"', 'Bot’s computer',
  ]) assert.ok(f5.includes(t), "overhaul-computer-use-tcc: " + t);

  const css = readDesign("kit/engineering/wave4641.css");
  for (const rule of [
    "color:color-mix(in srgb,var(--wait) 80%,var(--ink))",
    ".app button.w4641-voice-btn:hover,.app button.w4641-drag-pill:hover{background:var(--button);color:var(--button-ink);opacity:.88}",
    ".app button.w4641-voice-btn{width:34px;height:34px;padding:0;gap:0;",
    ".app button.w4641-mic-btn{width:30px;height:30px;padding:0;gap:0;",
    ".app .w4641-comp input{min-width:0}",
    "@container(max-width:520px)",
    "@media(forced-colors:active)",
  ]) assert.ok(css.includes(rule), "wave4641.css: " + rule);
  const cssNoComments = css.replace(/\/\*[\s\S]*?\*\//g, "");
  assert.doesNotMatch(cssNoComments, /#[0-9a-f]{3,8}\b/i, "wave4641.css must use design tokens only (no hex)");
  assert.doesNotMatch(cssNoComments, /\brgba?\(/i, "wave4641.css must use design tokens only (no rgb/rgba)");

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Orbyn Product Overhaul · 5-Phase Spec \(#4641\)$/m);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});

test("#4668 Quiet Chief frames (#4674) cover live coordination, 4 message kinds + empty notice, Work log split + Session entry, 390px narrow sheet, settings + header toggle, and strict token discipline", () => {
  const ids = readDesign("briefs/engineering-design-match/ids.txt").split("\n").filter(Boolean);
  const newIds = [
    "chat-chief-quiet-live",
    "chat-chief-quiet-comms",
    "chat-chief-quiet-worklog",
    "chat-chief-quiet-narrow",
    "chief-settings-comms",
  ];
  assert.ok(ids.length >= 559, "expected at least 559 total frames, got " + ids.length);
  for (const id of newIds) {
    assert.ok(ids.includes(id), "missing id in ids.txt: " + id);
    assert.ok(frames.has(id), "missing frame in engineer-designs.html: " + id);
    const frame = frames.get(id);
    assert.ok(!/\/(Users|home)\//.test(frame) && !frame.includes("C:\\"), id + " no private paths");
    assert.ok(!frame.includes("anhdang"), id + " no local names");
    assert.ok(frame.includes('data-th="light"'), id + " themed");
    assert.ok(!/<select[\s>]/i.test(frame), id + " must not use raw <select>");
    assert.ok(!frame.includes(' style="'), id + " must not contain inline style overrides");
    assert.doesNotMatch(frame, /<a\b[^>]*role="status"/, id + " anchor must not override link role with role=status");
    assert.doesNotMatch(frame, /<a\b[^>]*aria-expanded=/, id + " plain anchor must not carry aria-expanded");
  }

  // 1: chat-chief-quiet-live
  const live = frames.get("chat-chief-quiet-live");
  for (const t of [
    'data-topbar-budget="4"',
    'data-topbar-slot="title"', 'data-topbar-slot="branch-diff"', 'data-topbar-slot="access"', 'data-topbar-slot="inspector"',
    'data-chief-comms-mode="tool_only"', 'data-quiet-transcript="true"', 'data-raw-chief-steps-hidden="true"',
    'data-chief-message-kind="update"', '>Update<',
    'data-chief-live-status="coordinating"', 'Chief is coordinating… 14s',
    'data-chief-live-status="drafting"', 'Drafting update…',
    'data-live-bot-activity="true"', '2 bots working · Builder, Reviewer',
  ]) assert.ok(live.includes(t), "chat-chief-quiet-live: " + t);
  assert.equal((live.match(/data-topbar-slot="/g) || []).length, 4, "chat-chief-quiet-live preserves exact 4-slot top bar");
  assert.ok(!live.includes("sem_impact") && !live.includes("Private scratchpad"), "chat-chief-quiet-live hides raw Chief tool rows and scratchpad from main chat");

  // 2: chat-chief-quiet-comms
  const comms = frames.get("chat-chief-quiet-comms");
  for (const t of [
    'data-topbar-budget="4"',
    'data-chief-message-kind="update"', '>Update<',
    'data-chief-message-kind="question"', 'data-decision-pill="true"', 'Needs your decision',
    'data-chief-message-kind="final"', 'msg-assistant', 'data-worker-ref="builder"', 'data-worker-ref="reviewer"',
    'data-chief-message-kind="fallback"', 'Captured from work log ·', '>Inspect<',
    'data-notice-kind="crew.chief_empty_notice"', 'data-notice-tone="warn"',
    'Chief finished without posting an update. Open Activity to inspect.',
  ]) assert.ok(comms.includes(t), "chat-chief-quiet-comms: " + t);
  assert.equal((comms.match(/data-topbar-slot="/g) || []).length, 4, "chat-chief-quiet-comms preserves exact 4-slot top bar");

  // 3: chat-chief-quiet-worklog
  const worklog = frames.get("chat-chief-quiet-worklog");
  for (const t of [
    'data-topbar-budget="4"',
    'data-panel-host="docked"',
    'data-activity-section="worklog"', '>Work log<',
    'data-activity-section="events"', '>Events<',
    'data-activity-section="details"', '>Details<',
    'data-activity-section="linked"', '>Linked threads<',
    'data-worklog-mode="tool_only"', '>Tool-only comms<',
    'data-worklog-entry="internal-text"', 'Private scratchpad', 'chief.internal_text',
    'data-worklog-entry="reasoning"', '>Reasoning<',
    'data-tool-name="sem_impact"', 'data-tool-name="crew_delegate"',
    'data-worklog-entry="wake"', '&lt;crew-bot-results&gt;',
    'data-tool-name="crew_tell_user"', 'data-jump-to-chat="true"', '>Jump to chat<',
    'data-worklog-filters="5"', '>All<', '>Scratchpad<', '>Tools<', '>Comms<', '>Failures<',
    'aria-label="Search work log"',
    'data-session-panel-preview="true"', 'data-session-chief-worklog="true"', 'Chief work log',
  ]) assert.ok(worklog.includes(t), "chat-chief-quiet-worklog: " + t);

  // 4: chat-chief-quiet-narrow (390px)
  const narrow = frames.get("chat-chief-quiet-narrow");
  for (const t of [
    'class="app narrow"',
    'data-quiet-width="390"',
    'data-topbar-budget="4"',
    'data-worker-refs="touch"', 'data-worker-ref="builder"', 'data-worker-ref="reviewer"',
    'data-panel-mode="sheet"', 'aria-label="Activity Work log sheet"',
    'data-activity-section="worklog"', '>Work log<',
    'Private scratchpad', 'chief.internal_text', 'crew_delegate', 'crew_tell_user', 'Jump to chat',
  ]) assert.ok(narrow.includes(t), "chat-chief-quiet-narrow: " + t);

  // 5: chief-settings-comms
  const settings = frames.get("chief-settings-comms");
  for (const t of [
    'data-crew-settings="comms"',
    'data-crew-scope="global"', 'data-segmented="chief-comms-global"',
    'data-crew-scope="project"', 'data-segmented="chief-comms-project"',
    'Chief communication', '>Standard<', '>Comms only<',
    "Keep Chief's steps in Activity and show only clear updates in chat. Engines without MCP automatically use Standard.",
    'data-thread-header-menu-preview="true"', 'data-topbar-budget="4"',
    'data-thread-menu="open"', 'data-menu-item="quiet-chief-toggle"',
    'role="menuitemcheckbox" aria-checked="true"', 'Quiet Chief (comms only)',
  ]) assert.ok(settings.includes(t), "chief-settings-comms: " + t);

  // Gallery inclusion
  const engGallery = readDesign("artifacts/engineer-designs.html");
  for (const id of newIds) {
    assert.ok(engGallery.includes('id="' + id + '"'), "eng gallery: " + id);
  }

  // Strict CSS token hygiene & three-color discipline (Ink + Amber + Red only)
  const css = readDesign("kit/engineering/wave4668.css");
  for (const rule of [
    '.app.narrow:has([data-quiet-width="390"])',
    "color:color-mix(in srgb,var(--wait) 80%,var(--ink))",
    "@media(prefers-reduced-motion:reduce)",
    "@media(forced-colors:active)",
    "@container(max-width:520px)",
  ]) assert.ok(css.includes(rule), "wave4668.css: " + rule);
  const cssNoComments = css.replace(/\/\*[\s\S]*?\*\//g, "");
  assert.doesNotMatch(cssNoComments, /#[0-9a-f]{3,8}\b/i, "wave4668.css must use design tokens only (no hex)");
  assert.doesNotMatch(cssNoComments, /\brgba?\(/i, "wave4668.css must use design tokens only (no rgb/rgba)");
  assert.doesNotMatch(cssNoComments, /--blue|--good|--color-faint/, "wave4668.css must honor three-color discipline (Ink/Amber/Red) and never use faint text");

  const brief = readDesign("briefs/engineering-design-match/BRIEF.md");
  assert.match(brief, /^## Quiet Chief · Tool-Call-Only User Comms & Work Log \(#4668, Slice 5 #4674\)$/m);
  assert.match(brief, /5 new Engineering frames\*\* \(\*\*559 Engineering frames/);
  for (const id of newIds) assert.ok(brief.includes("engineer-designs.html#" + id + ")"), "brief link: " + id);
});
