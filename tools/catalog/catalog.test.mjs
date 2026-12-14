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

test("PRODUCTS defines all 9 product lines and 13 artifacts including Orbyn Engineer GPUI and Orbyn Compute", () => {
  assert.equal(PRODUCTS.length, 9);
  const allArtifacts = PRODUCTS.flatMap((p) => p.artifacts);
  assert.equal(allArtifacts.length, 13);
  assert.equal(new Set(allArtifacts).size, 13);
  const engineer = PRODUCTS.find((p) => p.id === "engineer");
  assert.ok(engineer);
  assert.deepEqual(engineer.artifacts, ["native-gpui-designs"]);
  const compute = PRODUCTS.find((p) => p.id === "compute");
  assert.ok(compute);
  assert.equal(compute.name, "Orbyn Compute");
  assert.deepEqual(compute.artifacts, ["compute-designs"]);
});

test("parseArtifact extracts nested sections, interstitial styles, groups, and metadata", () => {
  const parsed = parseArtifact(SAMPLE_HTML, {
    product: "engineer",
    artifact: "native-gpui-designs",
    title: "Orbyn Engineering — Pure Rust GPUI & Unified Web/Mobile Designs",
    sourceFile: "artifacts/native-gpui-designs.html",
    artifactUrl: "https://example.test/engineer",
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
  const tmpDir = makeTempRepo({ "native-gpui-designs": SAMPLE_HTML });
  try {
    // Extract single artifact using extractAll pattern on full repo subset:
    // Let's populate the remaining 12 artifacts minimally to run extractAll & verifyAll
    for (const p of PRODUCTS) {
      for (const a of p.artifacts) {
        if (a === "native-gpui-designs") continue;
        fs.writeFileSync(
          path.join(tmpDir, "artifacts", `${a}.html`),
          `<!doctype html><html><body><section id="${a}-one"><h2>${a}</h2><p>Beta</p></section></body></html>`,
          "utf8",
        );
      }
    }

    const { productsPayload, searchIndex } = extractAll(tmpDir);
    assert.equal(productsPayload.totalProducts, 9);
    assert.equal(productsPayload.totalArtifacts, 13);
    assert.equal(searchIndex.length, 18);

    const assembled = assembleArtifact(tmpDir, "engineer", "native-gpui-designs");
    assert.equal(assembled, SAMPLE_HTML);
    assert.equal(
      crypto.createHash("sha256").update(assembled).digest("hex"),
      crypto.createHash("sha256").update(SAMPLE_HTML).digest("hex"),
    );

    const report = verifyAll(tmpDir);
    assert.equal(report.ok, true);
    assert.equal(report.passed, 13);
    assert.equal(report.failed, 0);

    const built = buildArtifacts(tmpDir, "native-gpui-designs");
    assert.equal(built.length, 1);
    assert.equal(fs.readFileSync(path.join(tmpDir, "artifacts/native-gpui-designs.html"), "utf8"), SAMPLE_HTML);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("renderSingleFramePreview includes sprite SVG, styles, target section, theme script, and excludes sibling sections and TOC", () => {
  const tmpDir = makeTempRepo({ "native-gpui-designs": SAMPLE_HTML });
  try {
    for (const p of PRODUCTS) {
      for (const a of p.artifacts) {
        if (a === "native-gpui-designs") continue;
        fs.writeFileSync(
          path.join(tmpDir, "artifacts", `${a}.html`),
          `<!doctype html><html><body><section id="${a}-one"><h2>${a}</h2><p>Beta</p></section></body></html>`,
          "utf8",
        );
      }
    }
    extractAll(tmpDir);

    const html = renderSingleFramePreview(tmpDir, "engineer", "native-gpui-designs", "alpha-beta", {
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

    const autoFitHtml = renderSingleFramePreview(tmpDir, "engineer", "native-gpui-designs", "alpha-beta");
    assert.match(autoFitHtml, /<html lang="en" class="fit-mode"/);
    assert.match(autoFitHtml, /<body class="hide-notes fit-mode"/);

    const notesShownHtml = renderSingleFramePreview(tmpDir, "engineer", "native-gpui-designs", "alpha-beta", {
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
  const tmpDir = makeTempRepo({ "native-gpui-designs": SAMPLE_HTML });
  try {
    for (const p of PRODUCTS) {
      for (const a of p.artifacts) {
        if (a === "native-gpui-designs") continue;
        fs.writeFileSync(
          path.join(tmpDir, "artifacts", `${a}.html`),
          `<!doctype html><html><body><section id="${a}-one"><h2>${a}</h2><p>Beta</p></section></body></html>`,
          "utf8",
        );
      }
    }
    extractAll(tmpDir);

    // Path traversal & invalid IDs
    assert.throws(() => updateFrameMetadata(tmpDir, "../etc", "native-gpui-designs", "alpha-beta", { status: "planned" }));
    assert.throws(() => updateFrameMetadata(tmpDir, "engineer", "../../x", "alpha-beta", { status: "planned" }));
    assert.throws(() => updateFrameMetadata(tmpDir, "engineer", "native-gpui-designs", "../secret", { status: "planned" }));
    assert.throws(() => createFrame(tmpDir, "engineer", "native-gpui-designs", { id: "../evil", title: "x" }));
    assert.throws(() => createFrame(tmpDir, "engineer", "native-gpui-designs", { id: "Bad_ID", title: "x" }));
    assert.throws(() => createFrame(tmpDir, "engineer", "native-gpui-designs", { id: "alpha-beta", title: "dup" }));

    // Safe metadata + HTML sync
    const updated = updateFrameMetadata(tmpDir, "engineer", "native-gpui-designs", "zeta-unspec", {
      title: "Escaped <Title> & More",
      status: "planned",
      description: "Desc with <script> & > chars",
      tags: ["flow", "v2"],
      syncHtml: true,
    });
    assert.equal(updated.status, "planned");
    assert.deepEqual(updated.tags, ["flow", "v2"]);

    const updatedHtml = fs.readFileSync(
      path.join(tmpDir, "catalog/engineer/native-gpui-designs/frames/zeta-unspec.html"),
      "utf8",
    );
    assert.match(updatedHtml, /Escaped &lt;Title&gt; &amp; More<span class="sbb-label">Planned<\/span>/);
    assert.match(updatedHtml, /Desc with &lt;script&gt; &amp; &gt; chars/);

    // Create new frame
    const created = createFrame(tmpDir, "engineer", "native-gpui-designs", {
      id: "new-engineer-state",
      title: "New Engineer State",
      group: "Core Flow",
      status: "preview",
      description: "Preview of new state.",
    });
    assert.equal(created.id, "new-engineer-state");
    assert.equal(created.status, "preview");

    const idx = JSON.parse(fs.readFileSync(path.join(tmpDir, "catalog/search-index.json"), "utf8"));
    const found = idx.find((i) => i.id === "new-engineer-state");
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

test("Native GPUI Design System frames and TOC match tokens/native-tokens.json", () => {
  const read = (file) => fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
  const expectedIds = [
    "ng-tokens-motion",
    "ng-components-botfaces",
    "ng-main-workspace",
    "ng-living-crew-hub",
    "ng-workbench-terminal",
    "ng-tray-popover",
    "ng-secondary-mobile",
  ];

  const html = read("artifacts/native-gpui-designs.html");
  const { sections, unbalanced } = extractSectionsWithBounds(html);
  assert.equal(unbalanced, false);
  assert.deepEqual(
    sections.map((s) => s.id),
    expectedIds,
  );

  const toc = html.match(/<nav\b[^>]*\bclass="toc"[^>]*>([\s\S]*?)<\/nav>/)?.[1];
  assert.ok(toc, "Native GPUI navigation is missing");
  assert.deepEqual(
    Array.from(toc.matchAll(/<a\b[^>]*\shref="#([^"]+)"/g), (m) => m[1]),
    expectedIds,
  );

  const parsed = parseArtifact(html, {
    product: "engineer",
    artifact: "native-gpui-designs",
    sourceFile: "artifacts/native-gpui-designs.html",
  });
  assert.equal(parsed.frameMetas.length, 7);

  const tokens = JSON.parse(read("tokens/native-tokens.json"));
  assert.deepEqual(Object.keys(tokens.themes), ["light", "dark", "dim"]);
  assert.equal(tokens.meta.fonts.ui, "Geist");
  assert.equal(tokens.meta.fonts.mono, "JetBrains Mono");
  assert.equal(tokens.meta.fonts.monoLigatures, false);
  assert.equal(tokens.motion.fpsTarget, 120);
  assert.deepEqual(Object.keys(tokens.botFaces), [
    "idle",
    "thinking",
    "coding",
    "reviewing",
    "waiting",
    "done",
    "failed",
  ]);
  for (const [state, spec] of Object.entries(tokens.botFaces)) {
    assert.deepEqual(spec.gpuProperties, ["transform", "opacity"], state);
  }
});
