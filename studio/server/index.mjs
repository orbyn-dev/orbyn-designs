import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFile } from "node:child_process";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const BUNDLED_CATALOG_TOOLS_LIB = path.resolve(__dirname, "../catalog-tools/lib.mjs");
const BUNDLED_LEGACY_CATALOG_LIB = path.resolve(__dirname, "../tools/catalog/lib.mjs");
const REPO_CATALOG_LIB = path.resolve(__dirname, "../../tools/catalog/lib.mjs");
const catalogLibPath =
  [BUNDLED_CATALOG_TOOLS_LIB, BUNDLED_LEGACY_CATALOG_LIB, REPO_CATALOG_LIB].find((p) =>
    fs.existsSync(p),
  ) ?? REPO_CATALOG_LIB;

const {
  PRODUCTS,
  VALID_STATUSES,
  buildArtifacts,
  renderSingleFramePreview,
  updateFrameMetadata,
  createFrame,
  extractAll,
} = await import(pathToFileURL(catalogLibPath).href);

const DEFAULT_REPO_ROOT = process.env.ORBYN_DESIGNS_ROOT || path.resolve(__dirname, "../..");
const DEFAULT_DIST_DIR = process.env.ORBYN_DESIGN_DIST || path.resolve(__dirname, "../dist");
const DEFAULT_SYNC_URL =
  process.env.ORBYN_DESIGN_SYNC_URL || "https://github.com/orbyn-dev/orbyn-designs.git";
const DEFAULT_SYNC_BRANCH = "main";
const MAX_BODY_BYTES = 5 * 1024 * 1024;

const MIME_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
  ".woff": "font/woff",
  ".txt": "text/plain; charset=utf-8",
};

class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

function sendJson(res, status, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    "Content-Length": Buffer.byteLength(body, "utf8"),
  });
  res.end(body);
}

function sendHtml(res, status, html) {
  res.writeHead(status, {
    "Content-Type": "text/html; charset=utf-8",
    "Cache-Control": "no-store",
    "Content-Length": Buffer.byteLength(html, "utf8"),
  });
  res.end(html);
}

function resolveContained(baseDir, ...parts) {
  const base = path.resolve(baseDir);
  const target = path.resolve(base, ...parts);
  if (target !== base && !target.startsWith(base + path.sep)) {
    throw new HttpError(400, "Invalid path");
  }
  return target;
}

function decodeAndValidateSegment(raw, label) {
  if (!raw || typeof raw !== "string") {
    throw new HttpError(400, `Missing ${label}`);
  }
  if (/%(?:2e|2f|5c|00)/i.test(raw)) {
    throw new HttpError(400, `Unsafe ${label}`);
  }
  let decoded;
  try {
    decoded = decodeURIComponent(raw);
  } catch {
    throw new HttpError(400, `Malformed ${label}`);
  }
  if (
    !decoded ||
    decoded === "." ||
    decoded === ".." ||
    decoded.includes("..") ||
    decoded.includes("/") ||
    decoded.includes("\\") ||
    decoded.includes("\0")
  ) {
    throw new HttpError(400, `Unsafe ${label}`);
  }
  return decoded;
}

function validateProductArtifact(rawProduct, rawArtifact, repoRoot = null) {
  const productId = decodeAndValidateSegment(rawProduct, "product");
  const artifactId = decodeAndValidateSegment(rawArtifact, "artifact");
  const product = PRODUCTS.find((p) => p.id === productId);
  if (!product) {
    throw new HttpError(404, `Unknown product: ${productId}`);
  }
  if (!product.artifacts.includes(artifactId)) {
    const hasCatalogManifest =
      repoRoot &&
      fs.existsSync(resolveContained(repoRoot, "catalog", productId, artifactId, "manifest.json"));
    if (!hasCatalogManifest) {
      throw new HttpError(404, `Artifact "${artifactId}" not found in product "${productId}"`);
    }
  }
  return { productId, artifactId, product };
}

function runGit(args, { cwd } = {}) {
  return new Promise((resolve, reject) => {
    execFile(
      "git",
      args,
      {
        cwd,
        env: { ...process.env, GIT_TERMINAL_PROMPT: "0" },
        timeout: 120_000,
        maxBuffer: 10 * 1024 * 1024,
      },
      (err, stdout, stderr) => {
        if (err) {
          err.stdout = stdout;
          err.stderr = stderr;
          reject(err);
          return;
        }
        resolve({ stdout: stdout || "", stderr: stderr || "" });
      },
    );
  });
}

async function readGitHeadInfo(repoRoot) {
  const gitDir = path.join(repoRoot, ".git");
  if (!fs.existsSync(gitDir)) {
    return { sha: null, shortSha: null, commitDate: null };
  }
  try {
    const { stdout } = await runGit(["-C", repoRoot, "log", "-1", "--format=%H%n%h%n%cI"]);
    const [sha = "", shortSha = "", commitDate = ""] = stdout.trim().split("\n");
    return {
      sha: sha || null,
      shortSha: shortSha || null,
      commitDate: commitDate || null,
    };
  } catch {
    return { sha: null, shortSha: null, commitDate: null };
  }
}

function isOfflineGitError(err) {
  const text = `${err?.stderr || ""}\n${err?.message || ""}`;
  return /unable to access|could not resolve|failed to connect|connection refused|timed out|operation timed out|network is unreachable|name or service not known|nodename nor servname|temporary failure in name resolution|could not read from remote|tls|ssl|502|503|504/i.test(
    text,
  );
}

function conciseGitError(err) {
  const raw = String(err?.stderr || err?.message || "Git sync failed").trim();
  const firstLine = raw.split(/\r?\n/).find((line) => line.trim()) || "Git sync failed";
  return firstLine.replace(/^fatal:\s*/i, "").slice(0, 180);
}

function createSyncController({
  repoRoot,
  syncUrl = DEFAULT_SYNC_URL,
  branch = DEFAULT_SYNC_BRANCH,
  managedMirror = false,
}) {
  const state = {
    status: "idle",
    repoUrl: syncUrl,
    branch,
    sha: null,
    shortSha: null,
    commitDate: null,
    lastSyncedAt: null,
    message: null,
    managedMirror: Boolean(managedMirror),
  };

  let activeSyncPromise = null;
  let headInitialized = false;

  async function ensureInitialHead() {
    if (headInitialized || activeSyncPromise) return;
    headInitialized = true;
    const head = await readGitHeadInfo(repoRoot);
    if (!state.sha && head.sha) {
      state.sha = head.sha;
      state.shortSha = head.shortSha;
      state.commitDate = head.commitDate;
    }
  }

  async function getStatus() {
    await ensureInitialHead();
    return { ...state };
  }

  async function runSync() {
    headInitialized = true;
    const prevHead = await readGitHeadInfo(repoRoot);
    state.status = "syncing";
    state.sha = prevHead.sha;
    state.shortSha = prevHead.shortSha;
    state.commitDate = prevHead.commitDate;
    state.message = state.managedMirror
      ? prevHead.sha
        ? "Syncing main…"
        : "Cloning main…"
      : "Checking local repository…";

    const gitDir = path.join(repoRoot, ".git");

    try {
      if (state.managedMirror) {
        if (!fs.existsSync(gitDir)) {
          fs.mkdirSync(path.dirname(repoRoot), { recursive: true });
          if (fs.existsSync(repoRoot)) {
            const entries = fs.readdirSync(repoRoot);
            if (entries.length > 0 && !fs.existsSync(path.join(repoRoot, "catalog", "products.json"))) {
              fs.rmSync(repoRoot, { recursive: true, force: true });
            }
          }
          try {
            await runGit(["clone", "--depth", "1", "--branch", branch, syncUrl, repoRoot]);
          } catch (err) {
            if (isOfflineGitError(err)) {
              state.status = "offline";
              state.message = "Offline — unable to reach origin/main";
              return { ...state };
            }
            state.status = "error";
            state.message = conciseGitError(err);
            return { ...state };
          }
        } else {
          try {
            const currentOrigin = await runGit(["-C", repoRoot, "remote", "get-url", "origin"]).catch(
              () => null,
            );
            if (!currentOrigin) {
              await runGit(["-C", repoRoot, "remote", "add", "origin", syncUrl]);
            } else if (currentOrigin.stdout.trim() !== syncUrl) {
              await runGit(["-C", repoRoot, "remote", "set-url", "origin", syncUrl]);
            }
            await runGit(["-C", repoRoot, "fetch", "origin", branch, "--depth", "1"]);
          } catch (err) {
            const cached = await readGitHeadInfo(repoRoot);
            state.sha = cached.sha;
            state.shortSha = cached.shortSha;
            state.commitDate = cached.commitDate;
            if (isOfflineGitError(err) || cached.shortSha) {
              state.status = "offline";
              state.message = cached.shortSha
                ? `Offline — showing cached main (${cached.shortSha})`
                : "Offline — unable to reach origin/main";
              return { ...state };
            }
            state.status = "error";
            state.message = conciseGitError(err);
            return { ...state };
          }
          await runGit(["-C", repoRoot, "reset", "--hard", `origin/${branch}`]);
        }
      } else {
        if (!fs.existsSync(gitDir)) {
          state.status = "idle";
          state.message = "Local folder (not a git repository)";
          return { ...state };
        }

        const dirtyRes = await runGit(["-C", repoRoot, "status", "--porcelain"]);
        const dirtyLines = dirtyRes.stdout
          .split(/\r?\n/)
          .map((line) => line.trimEnd())
          .filter((line) => line.length > 0 && !/^\?\?\s+catalog\/?$/.test(line));
        if (dirtyLines.length > 0) {
          state.status = "local-dirty";
          state.sha = prevHead.sha;
          state.shortSha = prevHead.shortSha;
          state.commitDate = prevHead.commitDate;
          state.message = "Local edits — sync skipped";
          return { ...state };
        }

        try {
          await runGit(["-C", repoRoot, "fetch", "origin", branch]);
        } catch (err) {
          if (isOfflineGitError(err) || prevHead.shortSha) {
            state.status = "offline";
            state.sha = prevHead.sha;
            state.shortSha = prevHead.shortSha;
            state.commitDate = prevHead.commitDate;
            state.message = prevHead.shortSha
              ? `Offline — showing cached main (${prevHead.shortSha})`
              : "Offline — unable to reach origin/main";
            return { ...state };
          }
          state.status = "error";
          state.message = conciseGitError(err);
          return { ...state };
        }

        try {
          await runGit(["-C", repoRoot, "merge", "--ff-only", `origin/${branch}`]);
        } catch (err) {
          state.status = "error";
          state.sha = prevHead.sha;
          state.shortSha = prevHead.shortSha;
          state.commitDate = prevHead.commitDate;
          state.message = conciseGitError(err);
          return { ...state };
        }
      }

      const nextHead = await readGitHeadInfo(repoRoot);
      const productsPath = path.join(repoRoot, "catalog", "products.json");
      if (nextHead.sha !== prevHead.sha || !fs.existsSync(productsPath)) {
        extractAll(repoRoot);
      }

      state.status = "synced";
      state.sha = nextHead.sha;
      state.shortSha = nextHead.shortSha;
      state.commitDate = nextHead.commitDate;
      state.lastSyncedAt = new Date().toISOString();
      state.message = nextHead.shortSha ? `Synced main (${nextHead.shortSha})` : "Synced main";
      return { ...state };
    } catch (err) {
      const cached = await readGitHeadInfo(repoRoot);
      state.status = "error";
      state.sha = cached.sha;
      state.shortSha = cached.shortSha;
      state.commitDate = cached.commitDate;
      state.message = conciseGitError(err);
      return { ...state };
    }
  }

  function startSync() {
    if (activeSyncPromise) {
      return activeSyncPromise;
    }
    activeSyncPromise = runSync().finally(() => {
      activeSyncPromise = null;
    });
    return activeSyncPromise;
  }

  return {
    getStatus,
    startSync,
  };
}

function readJsonBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let total = 0;
    req.on("data", (chunk) => {
      total += chunk.length;
      if (total > MAX_BODY_BYTES) {
        reject(new HttpError(413, "Request body too large"));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      const raw = Buffer.concat(chunks).toString("utf8").trim();
      if (!raw) {
        resolve({});
        return;
      }
      try {
        const parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
          reject(new HttpError(400, "JSON body must be an object"));
          return;
        }
        resolve(parsed);
      } catch {
        reject(new HttpError(400, "Invalid JSON body"));
      }
    });
    req.on("error", (err) => reject(err));
  });
}

function readJsonFile(filePath, missingMessage) {
  if (!fs.existsSync(filePath)) {
    throw new HttpError(404, missingMessage);
  }
  return JSON.parse(fs.readFileSync(filePath, "utf8"));
}

function readProductSummary(repoRoot, productId) {
  const productsPath = resolveContained(repoRoot, "catalog", "products.json");
  const payload = readJsonFile(productsPath, "catalog/products.json not found");
  const productSummary = (payload.products || []).find((p) => p.id === productId) || null;
  return { productsPayload: payload, productSummary };
}

function serveStatic(req, res, distDir, pathname) {
  if (!distDir || !fs.existsSync(distDir)) {
    sendJson(res, 404, { error: "Frontend build not found (run `npm run studio:build`)" });
    return;
  }

  let decodedPath;
  try {
    decodedPath = decodeURIComponent(pathname);
  } catch {
    sendJson(res, 400, { error: "Malformed path" });
    return;
  }

  if (decodedPath.includes("\0") || decodedPath.split("/").includes("..")) {
    sendJson(res, 400, { error: "Invalid path" });
    return;
  }

  const relPath = decodedPath.replace(/^\/+/, "");
  let targetPath = relPath ? resolveContained(distDir, relPath) : resolveContained(distDir, "index.html");

  if (fs.existsSync(targetPath) && fs.statSync(targetPath).isDirectory()) {
    targetPath = path.join(targetPath, "index.html");
  }

  if (!fs.existsSync(targetPath) || !fs.statSync(targetPath).isFile()) {
    const ext = path.extname(relPath);
    if (ext) {
      res.writeHead(404);
      res.end("Not found");
      return;
    }
    targetPath = resolveContained(distDir, "index.html");
    if (!fs.existsSync(targetPath)) {
      res.writeHead(404);
      res.end("Not found");
      return;
    }
  }

  const ext = path.extname(targetPath).toLowerCase();
  const contentType = MIME_TYPES[ext] || "application/octet-stream";
  const content = fs.readFileSync(targetPath);
  res.writeHead(200, {
    "Content-Type": contentType,
    "Content-Length": content.length,
  });
  if (req.method === "HEAD") {
    res.end();
    return;
  }
  res.end(content);
}

/**
 * Create the local Orbyn Design Manager HTTP server.
 */
export function createServer({
  repoRoot = DEFAULT_REPO_ROOT,
  distDir = DEFAULT_DIST_DIR,
  syncUrl = DEFAULT_SYNC_URL,
  managedMirror = process.env.ORBYN_DESIGN_MANAGED_MIRROR === "1",
  autoSync = false,
} = {}) {
  const resolvedRoot = path.resolve(repoRoot);
  const resolvedDist = distDir ? path.resolve(distDir) : null;
  const syncController = createSyncController({
    repoRoot: resolvedRoot,
    syncUrl,
    branch: DEFAULT_SYNC_BRANCH,
    managedMirror,
  });

  if (autoSync) {
    void syncController.startSync();
  }

  const server = http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url || "/", "http://127.0.0.1");
      const rawPathname = (req.url || "/").split("?")[0];
      const method = req.method || "GET";

      if (rawPathname.startsWith("/api/")) {
        // Reject raw traversal patterns before segment matching
        if (
          /%(?:2e|2f|5c|00)/i.test(rawPathname) ||
          rawPathname.split("/").some((seg) => seg === ".." || seg === ".")
        ) {
          throw new HttpError(400, "Invalid path segment");
        }

        const segments = rawPathname.slice("/api/".length).split("/");

        // GET /api/sync-status
        if (method === "GET" && segments.length === 1 && segments[0] === "sync-status") {
          const status = await syncController.getStatus();
          sendJson(res, 200, status);
          return;
        }

        // POST /api/sync
        if (method === "POST" && segments.length === 1 && segments[0] === "sync") {
          const status = await syncController.startSync();
          sendJson(res, 200, status);
          return;
        }

        // GET /api/products
        if (method === "GET" && segments.length === 1 && segments[0] === "products") {
          const productsPath = resolveContained(resolvedRoot, "catalog", "products.json");
          const data = readJsonFile(productsPath, "catalog/products.json not found");
          sendJson(res, 200, data);
          return;
        }

        // GET /api/search?product=&artifact=&status=&group=&q=&limit=
        if (method === "GET" && segments.length === 1 && segments[0] === "search") {
          const indexPath = resolveContained(resolvedRoot, "catalog", "search-index.json");
          const index = readJsonFile(indexPath, "catalog/search-index.json not found");

          const productFilter = (url.searchParams.get("product") || "").trim();
          const artifactFilter = (url.searchParams.get("artifact") || "").trim();
          const statusFilter = (url.searchParams.get("status") || "").trim();
          const groupFilter = (url.searchParams.get("group") || "").trim().toLowerCase();
          const qFilter = (url.searchParams.get("q") || "").trim().toLowerCase();
          const limitRaw = url.searchParams.get("limit");

          let limit = null;
          if (limitRaw !== null && limitRaw !== "") {
            const parsed = Number(limitRaw);
            if (!Number.isInteger(parsed) || parsed < 0) {
              throw new HttpError(400, `Invalid limit: ${limitRaw}`);
            }
            limit = parsed;
          }

          const matched = index.filter((item) => {
            if (productFilter && item.product !== productFilter) return false;
            if (artifactFilter && item.artifact !== artifactFilter) return false;
            if (statusFilter && item.status !== statusFilter) return false;
            if (groupFilter && !String(item.group || "").toLowerCase().includes(groupFilter)) {
              return false;
            }
            if (qFilter) {
              const haystack = [
                item.id,
                item.title,
                item.group,
                ...(item.linkedPrs || []),
                ...(item.passes || []),
              ]
                .join(" ")
                .toLowerCase();
              if (!haystack.includes(qFilter)) return false;
            }
            return true;
          });

          const total = matched.length;
          const items = limit !== null ? matched.slice(0, limit) : matched;
          sendJson(res, 200, { total, items });
          return;
        }

        // GET /api/artifacts/:product/:artifact
        if (method === "GET" && segments.length === 3 && segments[0] === "artifacts") {
          const { productId, artifactId } = validateProductArtifact(
            segments[1],
            segments[2],
            resolvedRoot,
          );
          const manifestPath = resolveContained(
            resolvedRoot,
            "catalog",
            productId,
            artifactId,
            "manifest.json",
          );
          const manifest = readJsonFile(manifestPath, `Manifest not found for ${productId}/${artifactId}`);
          sendJson(res, 200, manifest);
          return;
        }

        // POST /api/artifacts/:product/:artifact/build
        if (
          method === "POST" &&
          segments.length === 4 &&
          segments[0] === "artifacts" &&
          segments[3] === "build"
        ) {
          const { artifactId } = validateProductArtifact(segments[1], segments[2], resolvedRoot);
          const [built] = buildArtifacts(resolvedRoot, artifactId);
          const outPath = resolveContained(resolvedRoot, built.file);
          const html = fs.readFileSync(outPath, "utf8");
          const sha256 = crypto.createHash("sha256").update(html, "utf8").digest("hex");
          sendJson(res, 200, {
            ok: true,
            artifact: artifactId,
            sourceFile: built.file,
            bytes: built.bytes,
            sha256,
          });
          return;
        }

        // GET /api/frames/:product/:artifact/:id
        if (method === "GET" && segments.length === 4 && segments[0] === "frames") {
          const { productId, artifactId, product } = validateProductArtifact(
            segments[1],
            segments[2],
            resolvedRoot,
          );
          const frameId = decodeAndValidateSegment(segments[3], "frameId");
          const artDir = resolveContained(resolvedRoot, "catalog", productId, artifactId);
          const manifest = readJsonFile(
            resolveContained(artDir, "manifest.json"),
            `Manifest not found for ${productId}/${artifactId}`,
          );
          const frame = (manifest.frames || []).find((f) => f.id === frameId);
          if (!frame) {
            throw new HttpError(404, `Frame "${frameId}" not found in ${productId}/${artifactId}`);
          }
          const framePath = resolveContained(artDir, "frames", `${frameId}.html`);
          if (!fs.existsSync(framePath)) {
            throw new HttpError(404, `Frame HTML not found for "${frameId}"`);
          }
          const html = fs.readFileSync(framePath, "utf8");
          sendJson(res, 200, {
            frame,
            html,
            relativePath: `catalog/${productId}/${artifactId}/frames/${frameId}.html`,
            artifactTitle: manifest.title || artifactId,
            productName: product.name,
          });
          return;
        }

        // PATCH /api/frames/:product/:artifact/:id
        if (method === "PATCH" && segments.length === 4 && segments[0] === "frames") {
          const { productId, artifactId } = validateProductArtifact(
            segments[1],
            segments[2],
            resolvedRoot,
          );
          const frameId = decodeAndValidateSegment(segments[3], "frameId");
          const body = await readJsonBody(req);

          const artDir = resolveContained(resolvedRoot, "catalog", productId, artifactId);
          const manifest = readJsonFile(
            resolveContained(artDir, "manifest.json"),
            `Manifest not found for ${productId}/${artifactId}`,
          );
          const existing = (manifest.frames || []).find((f) => f.id === frameId);
          if (!existing) {
            throw new HttpError(404, `Frame "${frameId}" not found in ${productId}/${artifactId}`);
          }

          if (body.status !== undefined && !VALID_STATUSES.includes(body.status)) {
            throw new HttpError(400, `Invalid status "${body.status}"`);
          }
          if (body.tags !== undefined && !Array.isArray(body.tags)) {
            throw new HttpError(400, "tags must be an array");
          }
          if (body.linkedPrs !== undefined && !Array.isArray(body.linkedPrs)) {
            throw new HttpError(400, "linkedPrs must be an array");
          }

          const patch = {};
          for (const key of ["title", "status", "group", "description", "tags", "linkedPrs", "syncHtml"]) {
            if (body[key] !== undefined) patch[key] = body[key];
          }

          const frame = updateFrameMetadata(resolvedRoot, productId, artifactId, frameId, patch);
          const { productsPayload, productSummary } = readProductSummary(resolvedRoot, productId);
          sendJson(res, 200, { frame, productSummary, productsPayload });
          return;
        }

        // POST /api/frames/:product/:artifact
        if (method === "POST" && segments.length === 3 && segments[0] === "frames") {
          const { productId, artifactId } = validateProductArtifact(
            segments[1],
            segments[2],
            resolvedRoot,
          );
          const body = await readJsonBody(req);

          const artDir = resolveContained(resolvedRoot, "catalog", productId, artifactId);
          const manifest = readJsonFile(
            resolveContained(artDir, "manifest.json"),
            `Manifest not found for ${productId}/${artifactId}`,
          );
          if (typeof body.id === "string" && (manifest.frames || []).some((f) => f.id === body.id)) {
            throw new HttpError(409, `Frame "${body.id}" already exists in ${productId}/${artifactId}`);
          }

          let frame;
          try {
            frame = createFrame(resolvedRoot, productId, artifactId, {
              id: body.id,
              title: body.title,
              group: body.group,
              status: body.status,
              description: body.description,
              html: body.html,
            });
          } catch (err) {
            throw new HttpError(400, err?.message || "Invalid frame payload");
          }

          const { productsPayload, productSummary } = readProductSummary(resolvedRoot, productId);
          sendJson(res, 201, { frame, productSummary, productsPayload });
          return;
        }

        // GET /api/preview/:product/:artifact/:id?theme=light&viewport=auto&fit=true&showNotes=false
        if (method === "GET" && segments.length === 4 && segments[0] === "preview") {
          const { productId, artifactId } = validateProductArtifact(
            segments[1],
            segments[2],
            resolvedRoot,
          );
          const frameId = decodeAndValidateSegment(segments[3], "frameId");
          const framePath = resolveContained(
            resolvedRoot,
            "catalog",
            productId,
            artifactId,
            "frames",
            `${frameId}.html`,
          );
          if (!fs.existsSync(framePath)) {
            throw new HttpError(404, `Frame "${frameId}" not found in ${productId}/${artifactId}`);
          }
          const theme = url.searchParams.get("theme") || "light";
          const viewport = url.searchParams.get("viewport") || "auto";
          const fit = url.searchParams.get("fit") !== "false";
          const showNotes = url.searchParams.get("showNotes") === "true";
          const html = renderSingleFramePreview(resolvedRoot, productId, artifactId, frameId, {
            theme,
            viewport,
            fit,
            showNotes,
          });
          sendHtml(res, 200, html);
          return;
        }

        sendJson(res, 404, { error: "API route not found" });
        return;
      }

      if (method !== "GET" && method !== "HEAD") {
        sendJson(res, 405, { error: "Method not allowed" });
        return;
      }

      serveStatic(req, res, resolvedDist, url.pathname);
    } catch (err) {
      if (err instanceof HttpError) {
        sendJson(res, err.status, { error: err.message });
        return;
      }
      const message = err?.message || "Internal server error";
      if (/invalid|unsafe|path traversal/i.test(message)) {
        sendJson(res, 400, { error: message });
        return;
      }
      sendJson(res, 500, { error: message });
    }
  });

  server.startSync = syncController.startSync;
  server.getSyncStatus = syncController.getStatus;
  return server;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const port = Number(process.env.ORBYN_DESIGN_PORT ?? 4175);
  const repoRoot = process.env.ORBYN_DESIGNS_ROOT || DEFAULT_REPO_ROOT;
  const distDir = process.env.ORBYN_DESIGN_DIST || DEFAULT_DIST_DIR;
  const autoSync = process.env.ORBYN_DESIGN_AUTO_SYNC !== "0";
  const server = createServer({ repoRoot, distDir, autoSync });
  server.listen(port, "127.0.0.1", () => {
    console.log(`Orbyn Design Manager listening on http://127.0.0.1:${port}`);
  });
}
