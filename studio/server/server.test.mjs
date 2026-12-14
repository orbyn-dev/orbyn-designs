import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import crypto from "node:crypto";
import net from "node:net";
import { execFileSync } from "node:child_process";
import { PRODUCTS, extractAll } from "../../tools/catalog/lib.mjs";
import { createServer } from "./index.mjs";

const SAMPLE_ENGINEER_HTML = `<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>:root{--bg:#f6f6f6}.app{background:var(--bg)}</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-test" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"/></symbol>
</svg>
<header id="page-toc"><nav>TOC</nav></header>
<p class="group-h">Core Flow</p>
<section id="eng-alpha">
  <h2>Alpha Screen<span class="sbb-label">Beta</span></h2>
  <p>Built in Pass 210 for #1234.</p>
  <div class="app" data-th="light">Alpha content</div>
</section>
<p class="group-h">Planning Lane</p>
<section id="eng-beta">
  <h2>Beta Screen (Planned)</h2>
  <p>Planned state in Pass 211.</p>
  <div class="app" data-th="light">Beta content</div>
</section>
</body>
</html>
`;

function makeTempRepo() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "orbyn-studio-server-test-"));
  fs.mkdirSync(path.join(dir, "artifacts"), { recursive: true });
  const jsonArtifacts = [];
  for (const product of PRODUCTS) {
    for (const artifactId of product.artifacts) {
      const html =
        artifactId === "native-gpui-designs"
          ? SAMPLE_ENGINEER_HTML
          : `<!doctype html><html><body><section id="${artifactId}-one"><h2>${artifactId}</h2><p>Beta</p></section></body></html>`;
      fs.writeFileSync(path.join(dir, "artifacts", `${artifactId}.html`), html, "utf8");
      jsonArtifacts.push({
        file: `artifacts/${artifactId}.html`,
        title: `Title ${artifactId}`,
        url: `https://example.test/${artifactId}`,
      });
    }
  }
  fs.writeFileSync(
    path.join(dir, "artifacts.json"),
    JSON.stringify({ artifacts: jsonArtifacts }, null, 2),
    "utf8",
  );
  extractAll(dir);
  return dir;
}

async function startTestServer(repoRoot, distDir = null, extraOpts = {}) {
  const server = createServer({ repoRoot, distDir, ...extraOpts });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  const baseUrl = `http://127.0.0.1:${address.port}`;
  return {
    baseUrl,
    close: () => new Promise((resolve, reject) => server.close((err) => (err ? reject(err) : resolve()))),
  };
}

test("GET /api/products, /api/search, /api/artifacts, /api/frames, and /api/preview", async () => {
  const repoRoot = makeTempRepo();
  const srv = await startTestServer(repoRoot);
  try {
    const prodRes = await fetch(`${srv.baseUrl}/api/products`);
    assert.equal(prodRes.status, 200);
    const prodData = await prodRes.json();
    assert.equal(prodData.totalProducts, 9);
    assert.equal(prodData.totalArtifacts, 13);
    assert.equal(prodData.totalFrames, 14);

    const searchRes = await fetch(`${srv.baseUrl}/api/search?product=engineer&q=1234&limit=5`);
    assert.equal(searchRes.status, 200);
    const searchData = await searchRes.json();
    assert.equal(searchData.total, 1);
    assert.equal(searchData.items[0].id, "eng-alpha");

    const groupSearch = await fetch(`${srv.baseUrl}/api/search?product=engineer&status=planned&group=planning`);
    assert.equal(groupSearch.status, 200);
    const groupData = await groupSearch.json();
    assert.equal(groupData.total, 1);
    assert.equal(groupData.items[0].id, "eng-beta");

    const artRes = await fetch(`${srv.baseUrl}/api/artifacts/engineer/native-gpui-designs`);
    assert.equal(artRes.status, 200);
    const artData = await artRes.json();
    assert.equal(artData.artifact, "native-gpui-designs");
    assert.equal(artData.frames.length, 2);

    const frameRes = await fetch(`${srv.baseUrl}/api/frames/engineer/native-gpui-designs/eng-alpha`);
    assert.equal(frameRes.status, 200);
    const frameData = await frameRes.json();
    assert.equal(frameData.frame.id, "eng-alpha");
    assert.equal(frameData.relativePath, "catalog/engineer/native-gpui-designs/frames/eng-alpha.html");
    assert.equal(frameData.productName, "Orbyn Engineer");
    assert.match(frameData.html, /<section id="eng-alpha">/);

    const prevRes = await fetch(`${srv.baseUrl}/api/preview/engineer/native-gpui-designs/eng-alpha?theme=dim&viewport=640`);
    assert.equal(prevRes.status, 200);
    assert.match(prevRes.headers.get("content-type") || "", /text\/html/);
    const prevHtml = await prevRes.text();
    assert.match(prevHtml, /data-theme="dim"/);
    assert.match(prevHtml, /width:640px/);
    assert.match(prevHtml, /orbyn-theme/);
    assert.match(prevHtml, /orbyn-preview-opts/);
    assert.match(prevHtml, /class="hide-notes"/);
    assert.doesNotMatch(prevHtml, /<section id="eng-beta">/);

    const prevNotesRes = await fetch(`${srv.baseUrl}/api/preview/engineer/native-gpui-designs/eng-alpha?fit=false&showNotes=true`);
    assert.equal(prevNotesRes.status, 200);
    const prevNotesHtml = await prevNotesRes.text();
    assert.doesNotMatch(prevNotesHtml, /<body[^>]*hide-notes/);
    assert.doesNotMatch(prevNotesHtml, /<body[^>]*fit-mode/);
  } finally {
    await srv.close();
    fs.rmSync(repoRoot, { recursive: true, force: true });
  }
});

function rawGetStatus(baseUrl, rawPath) {
  return new Promise((resolve, reject) => {
    const u = new URL(baseUrl);
    const req = http.request(
      {
        hostname: u.hostname,
        port: u.port,
        path: rawPath,
        method: "GET",
      },
      (res) => {
        res.resume();
        res.on("end", () => resolve(res.statusCode));
      },
    );
    req.on("error", reject);
    req.end();
  });
}

test("rejects path traversal with 400", async () => {
  const repoRoot = makeTempRepo();
  const srv = await startTestServer(repoRoot);
  try {
    const rawPaths = [
      "/api/artifacts/..%2Fetc/native-gpui-designs",
      "/api/artifacts/engineer/%2e%2e",
      "/api/frames/engineer/native-gpui-designs/..%2Fsecret",
      "/api/preview/engineer/native-gpui-designs/%2e%2e%2fetc",
      "/api/artifacts/../engineer/native-gpui-designs",
    ];
    for (const p of rawPaths) {
      const status = await rawGetStatus(srv.baseUrl, p);
      assert.equal(status, 400, `Expected 400 for ${p}, got ${status}`);
    }
  } finally {
    await srv.close();
    fs.rmSync(repoRoot, { recursive: true, force: true });
  }
});

test("PATCH frame metadata, POST create frame, and POST build artifact", async () => {
  const repoRoot = makeTempRepo();
  const srv = await startTestServer(repoRoot);
  try {
    const patchRes = await fetch(`${srv.baseUrl}/api/frames/engineer/native-gpui-designs/eng-beta`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: "Beta Updated",
        status: "beta",
        group: "Core Flow",
        tags: ["ready", "v2"],
        linkedPrs: ["#4321"],
        description: "Promoted to beta in Pass 220.",
        syncHtml: true,
      }),
    });
    assert.equal(patchRes.status, 200);
    const patchData = await patchRes.json();
    assert.equal(patchData.frame.title, "Beta Updated");
    assert.equal(patchData.frame.status, "beta");
    assert.equal(patchData.frame.group, "Core Flow");
    assert.deepEqual(patchData.frame.tags, ["ready", "v2"]);
    assert.deepEqual(patchData.frame.linkedPrs, ["#4321"]);
    assert.equal(patchData.productSummary.statusBreakdown.beta, 2);
    assert.equal(patchData.productSummary.statusBreakdown.planned, 0);

    const updatedHtml = fs.readFileSync(
      path.join(repoRoot, "catalog/engineer/native-gpui-designs/frames/eng-beta.html"),
      "utf8",
    );
    assert.match(updatedHtml, /Beta Updated<span class="sbb-label">Beta<\/span>/);
    assert.match(updatedHtml, /Promoted to beta in Pass 220\./);

    const createRes = await fetch(`${srv.baseUrl}/api/frames/engineer/native-gpui-designs`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        id: "eng-gamma-new",
        title: "Gamma New",
        group: "Core Flow",
        status: "preview",
        description: "Created via API test.",
      }),
    });
    assert.equal(createRes.status, 201);
    const createData = await createRes.json();
    assert.equal(createData.frame.id, "eng-gamma-new");
    assert.equal(createData.frame.status, "preview");
    assert.equal(createData.productSummary.totalFrames, 3);

    // Duplicate ID returns 409
    const dupRes = await fetch(`${srv.baseUrl}/api/frames/engineer/native-gpui-designs`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        id: "eng-gamma-new",
        title: "Dup",
        group: "Core Flow",
        status: "preview",
      }),
    });
    assert.equal(dupRes.status, 409);

    // Build artifact
    const buildRes = await fetch(`${srv.baseUrl}/api/artifacts/engineer/native-gpui-designs/build`, {
      method: "POST",
    });
    assert.equal(buildRes.status, 200);
    const buildData = await buildRes.json();
    assert.equal(buildData.ok, true);
    assert.equal(buildData.artifact, "native-gpui-designs");
    assert.equal(buildData.sourceFile, "artifacts/native-gpui-designs.html");
    const builtContent = fs.readFileSync(path.join(repoRoot, buildData.sourceFile), "utf8");
    const expectedSha = crypto.createHash("sha256").update(builtContent, "utf8").digest("hex");
    assert.equal(buildData.sha256, expectedSha);
    assert.match(builtContent, /<section id="eng-gamma-new">/);
  } finally {
    await srv.close();
    fs.rmSync(repoRoot, { recursive: true, force: true });
  }
});

test("serves static distDir assets and index.html fallback when distDir exists", async () => {
  const repoRoot = makeTempRepo();
  const distDir = fs.mkdtempSync(path.join(os.tmpdir(), "orbyn-studio-dist-test-"));
  fs.mkdirSync(path.join(distDir, "assets"), { recursive: true });
  fs.writeFileSync(path.join(distDir, "index.html"), "<!doctype html><html><body>Studio SPA</body></html>");
  fs.writeFileSync(path.join(distDir, "assets", "app.js"), "console.log('ok');");

  const srv = await startTestServer(repoRoot, distDir);
  try {
    const indexRes = await fetch(`${srv.baseUrl}/`);
    assert.equal(indexRes.status, 200);
    assert.match(await indexRes.text(), /Studio SPA/);

    const spaRes = await fetch(`${srv.baseUrl}/engineer/native-gpui-designs`);
    assert.equal(spaRes.status, 200);
    assert.match(await spaRes.text(), /Studio SPA/);

    const jsRes = await fetch(`${srv.baseUrl}/assets/app.js`);
    assert.equal(jsRes.status, 200);
    assert.match(jsRes.headers.get("content-type") || "", /javascript/);
    assert.equal(await jsRes.text(), "console.log('ok');");

    const apiMissing = await fetch(`${srv.baseUrl}/api/nonexistent`);
    assert.equal(apiMissing.status, 404);
  } finally {
    await srv.close();
    fs.rmSync(repoRoot, { recursive: true, force: true });
    fs.rmSync(distDir, { recursive: true, force: true });
  }
});

function gitExec(args, cwd) {
  return execFileSync("git", args, {
    cwd,
    env: {
      ...process.env,
      GIT_AUTHOR_NAME: "Test Bot",
      GIT_AUTHOR_EMAIL: "test@orbyn.dev",
      GIT_COMMITTER_NAME: "Test Bot",
      GIT_COMMITTER_EMAIL: "test@orbyn.dev",
      GIT_TERMINAL_PROMPT: "0",
    },
    encoding: "utf8",
  }).trim();
}

function createBareOriginWithMain() {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), "orbyn-git-sync-test-"));
  const bareDir = path.join(base, "origin.git");
  const workDir = path.join(base, "work");
  fs.mkdirSync(bareDir, { recursive: true });
  fs.mkdirSync(workDir, { recursive: true });

  gitExec(["init", "--bare", "-b", "main", bareDir], base);
  gitExec(["init", "-b", "main", workDir], base);

  fs.mkdirSync(path.join(workDir, "artifacts"), { recursive: true });
  fs.writeFileSync(
    path.join(workDir, "artifacts", "compute-designs.html"),
    `<!doctype html><html><head><title>Orbyn Compute Designs</title></head><body><section id="compute-fleet"><h2>Fleet Overview<span class="sbb-label">Beta</span></h2><p>Initial compute fleet.</p></section></body></html>`,
    "utf8",
  );
  fs.writeFileSync(
    path.join(workDir, "artifacts.json"),
    JSON.stringify({ artifacts: [{ file: "artifacts/compute-designs.html", title: "Orbyn Compute Designs" }] }),
    "utf8",
  );
  gitExec(["add", "-A"], workDir);
  gitExec(["commit", "-m", "initial main"], workDir);
  gitExec(["remote", "add", "origin", bareDir], workDir);
  gitExec(["push", "-u", "origin", "main"], workDir);
  const sha1 = gitExec(["rev-parse", "HEAD"], workDir);
  const short1 = gitExec(["rev-parse", "--short", "HEAD"], workDir);

  return { base, bareDir, workDir, sha1, short1 };
}

async function getUnusedPort() {
  const srv = net.createServer();
  await new Promise((resolve) => srv.listen(0, "127.0.0.1", resolve));
  const { port } = srv.address();
  await new Promise((resolve) => srv.close(resolve));
  return port;
}

test("GET /api/sync-status and managed mirror POST /api/sync + offline fallback", async () => {
  const { base, bareDir, workDir, sha1, short1 } = createBareOriginWithMain();
  const mirrorDir = path.join(base, "mirror");
  const srv = await startTestServer(mirrorDir, null, {
    syncUrl: bareDir,
    managedMirror: true,
  });

  try {
    const initialRes = await fetch(`${srv.baseUrl}/api/sync-status`);
    assert.equal(initialRes.status, 200);
    const initialStatus = await initialRes.json();
    assert.equal(initialStatus.status, "idle");
    assert.equal(initialStatus.branch, "main");
    assert.equal(initialStatus.managedMirror, true);
    assert.equal(initialStatus.repoUrl, bareDir);

    // Concurrent POST /api/sync calls coalesce cleanly and clone + extract
    const [syncA, syncB] = await Promise.all([
      fetch(`${srv.baseUrl}/api/sync`, { method: "POST" }),
      fetch(`${srv.baseUrl}/api/sync`, { method: "POST" }),
    ]);
    assert.equal(syncA.status, 200);
    assert.equal(syncB.status, 200);
    const syncData = await syncA.json();
    assert.equal(syncData.status, "synced");
    assert.equal(syncData.sha, sha1);
    assert.equal(syncData.shortSha, short1);
    assert.ok(syncData.lastSyncedAt);

    const prodRes = await fetch(`${srv.baseUrl}/api/products`);
    assert.equal(prodRes.status, 200);
    const prodData = await prodRes.json();
    const computeProd = prodData.products.find((p) => p.id === "compute");
    assert.ok(computeProd);
    assert.equal(computeProd.totalFrames, 1);

    // Push a second commit to origin/main and sync again
    fs.writeFileSync(
      path.join(workDir, "artifacts", "compute-designs.html"),
      `<!doctype html><html><head><title>Orbyn Compute Designs</title></head><body><section id="compute-fleet"><h2>Fleet Overview</h2><p>Beta</p></section><section id="compute-shell"><h2>Remote Shell</h2><p>Planned</p></section></body></html>`,
      "utf8",
    );
    gitExec(["add", "-A"], workDir);
    gitExec(["commit", "-m", "add remote shell"], workDir);
    gitExec(["push", "origin", "main"], workDir);
    const sha2 = gitExec(["rev-parse", "HEAD"], workDir);
    const short2 = gitExec(["rev-parse", "--short", "HEAD"], workDir);

    const sync2Res = await fetch(`${srv.baseUrl}/api/sync`, { method: "POST" });
    assert.equal(sync2Res.status, 200);
    const sync2Data = await sync2Res.json();
    assert.equal(sync2Data.status, "synced");
    assert.equal(sync2Data.sha, sha2);
    assert.equal(sync2Data.shortSha, short2);

    const prod2Res = await fetch(`${srv.baseUrl}/api/products`);
    const prod2Data = await prod2Res.json();
    assert.equal(prod2Data.products.find((p) => p.id === "compute")?.totalFrames, 2);
  } finally {
    await srv.close();
  }

  // Offline handling preserves cached mirror & catalog
  const closedPort = await getUnusedPort();
  const offlineUrl = `http://127.0.0.1:${closedPort}/orbyn-designs.git`;
  const offlineSrv = await startTestServer(mirrorDir, null, {
    syncUrl: offlineUrl,
    managedMirror: true,
  });
  try {
    const offRes = await fetch(`${offlineSrv.baseUrl}/api/sync`, { method: "POST" });
    assert.equal(offRes.status, 200);
    const offData = await offRes.json();
    assert.equal(offData.status, "offline");
    assert.match(offData.message, /^Offline — showing cached main \(/);
    assert.ok(offData.shortSha);

    // Cached catalog still served
    const cachedProdRes = await fetch(`${offlineSrv.baseUrl}/api/products`);
    assert.equal(cachedProdRes.status, 200);
    const cachedProd = await cachedProdRes.json();
    assert.equal(cachedProd.products.find((p) => p.id === "compute")?.totalFrames, 2);
  } finally {
    await offlineSrv.close();
    fs.rmSync(base, { recursive: true, force: true });
  }
});

test("custom local folder mode respects local-dirty edits and fast-forwards when clean", async () => {
  const { base, bareDir, workDir, short1 } = createBareOriginWithMain();
  const localDir = path.join(base, "local-checkout");
  gitExec(["clone", "--branch", "main", bareDir, localDir], base);
  extractAll(localDir);

  // Make local uncommitted edit
  fs.writeFileSync(path.join(localDir, "local-notes.txt"), "wip edits\n", "utf8");

  const srv = await startTestServer(localDir, null, {
    syncUrl: bareDir,
    managedMirror: false,
  });

  try {
    const dirtyRes = await fetch(`${srv.baseUrl}/api/sync`, { method: "POST" });
    assert.equal(dirtyRes.status, 200);
    const dirtyData = await dirtyRes.json();
    assert.equal(dirtyData.status, "local-dirty");
    assert.equal(dirtyData.message, "Local edits — sync skipped");
    assert.equal(dirtyData.shortSha, short1);
    assert.equal(dirtyData.managedMirror, false);
    assert.equal(fs.readFileSync(path.join(localDir, "local-notes.txt"), "utf8"), "wip edits\n");

    // Clean local edits and push upstream commit, then sync should ff-only merge + re-extract
    fs.rmSync(path.join(localDir, "local-notes.txt"));
    fs.writeFileSync(
      path.join(workDir, "artifacts", "compute-designs.html"),
      `<!doctype html><html><head><title>Orbyn Compute Designs</title></head><body><section id="compute-fleet"><h2>Fleet</h2><p>Beta</p></section><section id="compute-jobs"><h2>Encrypted Jobs</h2><p>Beta</p></section></body></html>`,
      "utf8",
    );
    gitExec(["add", "-A"], workDir);
    gitExec(["commit", "-m", "add encrypted jobs"], workDir);
    gitExec(["push", "origin", "main"], workDir);
    const sha2 = gitExec(["rev-parse", "HEAD"], workDir);

    const ffRes = await fetch(`${srv.baseUrl}/api/sync`, { method: "POST" });
    assert.equal(ffRes.status, 200);
    const ffData = await ffRes.json();
    assert.equal(ffData.status, "synced");
    assert.equal(ffData.sha, sha2);

    const prodRes = await fetch(`${srv.baseUrl}/api/products`);
    const prodData = await prodRes.json();
    assert.equal(prodData.products.find((p) => p.id === "compute")?.totalFrames, 2);
  } finally {
    await srv.close();
    fs.rmSync(base, { recursive: true, force: true });
  }
});
