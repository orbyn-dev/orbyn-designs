import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

export const PRODUCTS = [
  {
    id: "engineer",
    name: "Orbyn Engineering",
    description: "Chat, checkout-based Code, project work, preferences and recovery",
    artifacts: ["engineer-designs", "engineer-designs-2", "engineering-phase-0"],
  },
  {
    id: "crew",
    name: "Orbyn Crew",
    description: "Project team, decisions, evidence, role faces and run motion",
    artifacts: ["crew-designs", "crew-motion"],
  },
  {
    id: "planner",
    name: "Orbyn Planner",
    description: "Planning, calendar, booking, desktop shell, task flows",
    artifacts: ["planner-designs", "planner-desktop-shell", "planner-title-bar-tabs"],
  },
  {
    id: "notes",
    name: "Orbyn Notes",
    description: "Notes editor, journal, study, linked tasks",
    artifacts: ["notes-designs", "notes-title-bar-tabs", "notes-workspaces"],
  },
  {
    id: "studio",
    name: "Orbyn Studio",
    description: "Media studio editor, storyboard, export queue",
    artifacts: ["studio-designs"],
  },
  {
    id: "compute",
    name: "Orbyn Compute",
    description: "Distributed compute fleet, node telemetry, encrypted jobs, remote shell",
    artifacts: ["compute-designs"],
  },
  {
    id: "account",
    name: "Orbyn Account",
    description: "Account auth, devices, compute, approvals",
    artifacts: ["account-designs"],
  },
  {
    id: "recap",
    name: "Orbyn Recap",
    description: "Recap views and motion studies",
    artifacts: ["recap-designs", "recap-motion"],
  },
  {
    id: "orbyn-dev",
    name: "orbyn.dev",
    description: "Marketing site and interactive previews",
    artifacts: ["orbyn-dev-designs"],
  },
  {
    id: "shared",
    name: "Shared & Platform",
    description: "Shared UI components, motion language, platform plan",
    artifacts: ["components", "motion-designs", "platform-plan"],
  },
];

export const PRODUCT_DEFS = PRODUCTS;

export const VALID_STATUSES = [
  "beta",
  "planned",
  "post-beta",
  "not-for-beta",
  "preview",
  "unspecified",
];

const MAX_ARTIFACT_BYTES = 16_600_000;
const FRAME_ID_RE = /^[a-z0-9][a-z0-9-]{1,80}$/;

const NAMED_ENTITIES = {
  amp: "&",
  lt: "<",
  gt: ">",
  quot: '"',
  apos: "'",
  nbsp: " ",
  middot: "·",
  ndash: "–",
  mdash: "—",
  lsquo: "‘",
  rsquo: "’",
  ldquo: "“",
  rdquo: "”",
  hellip: "…",
  rarr: "→",
  larr: "←",
  times: "×",
  rsaquo: "›",
  lsaquo: "‹",
  copy: "©",
  reg: "®",
  trade: "™",
  check: "✓",
  bull: "•",
};

/** Decode HTML named and numeric entities to plain text. */
export function decodeHtmlEntities(str) {
  if (!str) return "";
  return str.replace(/&(#x[0-9a-fA-F]+|#\d+|[a-zA-Z][a-zA-Z0-9]+);/g, (full, ent) => {
    if (ent[0] === "#") {
      const code =
        ent[1] === "x" || ent[1] === "X"
          ? Number.parseInt(ent.slice(2), 16)
          : Number.parseInt(ent.slice(1), 10);
      if (Number.isFinite(code) && code >= 0 && code <= 0x10ffff) {
        try {
          return String.fromCodePoint(code);
        } catch {
          return full;
        }
      }
      return full;
    }
    return Object.hasOwn(NAMED_ENTITIES, ent) ? NAMED_ENTITIES[ent] : full;
  });
}

function stripTags(html) {
  return html.replace(/<[^>]*>/g, "");
}

function collapseWhitespace(str) {
  return str.replace(/\s+/g, " ").trim();
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function sha256(text) {
  return crypto.createHash("sha256").update(text, "utf8").digest("hex");
}

/**
 * Balanced <section id="...">...</section> extraction matching tools/pr-preview/sections.mjs.
 * Returns { sections: [{ id, start, end, html }], unbalanced: boolean }.
 */
export function extractSectionsWithBounds(src) {
  const sections = [];
  const open = /<section\b[^>]*\bid="([^"]+)"[^>]*>/g;
  let unbalanced = false;
  let m;
  while ((m = open.exec(src))) {
    const start = m.index;
    let depth = 0;
    const tag = /<(\/?)section\b[^>]*>/g;
    tag.lastIndex = start;
    let t;
    let end = -1;
    while ((t = tag.exec(src))) {
      depth += t[1] ? -1 : 1;
      if (depth < 0) {
        unbalanced = true;
        break;
      }
      if (depth === 0) {
        end = t.index + t[0].length;
        break;
      }
    }
    if (end < 0) {
      unbalanced = true;
      break;
    }
    sections.push({ id: m[1], start, end, html: src.slice(start, end) });
    open.lastIndex = end;
  }
  return { sections, unbalanced };
}

function checkBalancedSections(html) {
  let depth = 0;
  const tag = /<(\/?)section\b[^>]*>/g;
  let t;
  while ((t = tag.exec(html))) {
    depth += t[1] ? -1 : 1;
    if (depth < 0) return false;
  }
  return depth === 0;
}

function findLatestGroup(chunk, currentGroup) {
  const re = /<p class="group-h"[^>]*>([\s\S]*?)<\/p>/g;
  let latest = currentGroup;
  let m;
  while ((m = re.exec(chunk))) {
    const text = collapseWhitespace(decodeHtmlEntities(stripTags(m[1])));
    if (text) latest = text;
  }
  return latest;
}

function detectStatusFromLabel(text) {
  const s = text.trim();
  if (!s) return null;
  if (/\bnot for(?: the)? beta\b/i.test(s)) return "not-for-beta";
  if (/\bpost[- ]?beta\b/i.test(s)) return "post-beta";
  if (/\bplanned\b/i.test(s)) return "planned";
  if (/\bpreview\b/i.test(s)) return "preview";
  const withoutNotBuilt = s.replace(/\bnot\s+built\b/gi, "");
  if (/\bbeta\b/i.test(withoutNotBuilt) || /\bbuilt(?!-in)\b/i.test(withoutNotBuilt)) {
    return "beta";
  }
  return null;
}

function detectStatus(h2InnerHtml, descriptionText) {
  if (h2InnerHtml) {
    const sbbMatch = h2InnerHtml.match(/<span\b[^>]*class="[^"]*\bsbb-label\b[^"]*"[^>]*>([\s\S]*?)<\/span>/i);
    if (sbbMatch) {
      const labelText = collapseWhitespace(decodeHtmlEntities(stripTags(sbbMatch[1])));
      const fromSbb = detectStatusFromLabel(labelText);
      if (fromSbb) return fromSbb;
    }
    const cleanH2 = collapseWhitespace(
      decodeHtmlEntities(
        stripTags(
          h2InnerHtml.replace(/<span\b[^>]*class="[^"]*\bsbb-label\b[^"]*"[^>]*>[\s\S]*?<\/span>/gi, ""),
        ),
      ),
    );
    const suffixMatch = cleanH2.match(/\(([^()]+)\)\s*$/);
    if (suffixMatch) {
      const fromSuffix = detectStatusFromLabel(suffixMatch[1]);
      if (fromSuffix) return fromSuffix;
    }
  }

  const head = (descriptionText || "").slice(0, 180);
  if (/\bnot for(?: the)? beta\b/i.test(head)) return "not-for-beta";
  if (/\bpost[- ]?beta\b/i.test(head)) return "post-beta";
  if (/\bplanned\b/i.test(head)) return "planned";
  const headWithoutNotBuilt = head.replace(/\bnot\s+built\b/gi, "");
  if (/\bbeta\b/i.test(headWithoutNotBuilt) || /\bbuilt(?!-in)\b/i.test(headWithoutNotBuilt)) {
    return "beta";
  }
  if (/\bpreview\b/i.test(head)) return "preview";
  return "unspecified";
}

function extractFrameMetadata(sectionHtml, { id, order, group }) {
  const h2Match = sectionHtml.match(/<h2\b[^>]*>([\s\S]*?)<\/h2>/i);
  const h2Inner = h2Match ? h2Match[1] : "";
  const title = h2Inner
    ? collapseWhitespace(
        decodeHtmlEntities(
          stripTags(
            h2Inner.replace(/<span\b[^>]*class="[^"]*\bsbb-label\b[^"]*"[^>]*>[\s\S]*?<\/span>/gi, ""),
          ),
        ),
      )
    : id;

  const pMatch = sectionHtml.match(/<p\b[^>]*>([\s\S]*?)<\/p>/i);
  const pPlain = pMatch ? collapseWhitespace(decodeHtmlEntities(stripTags(pMatch[1]))) : "";
  const status = detectStatus(h2Inner, pPlain);

  const linkedPrs = [];
  const seenPrs = new Set();
  for (const m of pPlain.matchAll(/#\d{3,5}\b/g)) {
    if (!seenPrs.has(m[0])) {
      seenPrs.add(m[0]);
      linkedPrs.push(m[0]);
    }
  }

  const passes = [];
  const seenPasses = new Set();
  for (const m of pPlain.matchAll(/\bPass\s+(\d+)\b/gi)) {
    const token = `Pass ${m[1]}`;
    if (!seenPasses.has(token)) {
      seenPasses.add(token);
      passes.push(token);
    }
  }

  return {
    id,
    file: `frames/${id}.html`,
    order,
    bytes: Buffer.byteLength(sectionHtml, "utf8"),
    title,
    group,
    status,
    description: pPlain,
    tags: [],
    linkedPrs,
    passes,
  };
}

/**
 * Parse a design artifact HTML document into shell parts, ordered blocks, frames, styles, and metadata.
 */
export function parseArtifact(html, { product, artifact, title, sourceFile, artifactUrl } = {}) {
  const { sections } = extractSectionsWithBounds(html);
  const stylesHtml = [...html.matchAll(/<style\b[^>]*>[\s\S]*?<\/style>/gi)]
    .map((m) => m[0])
    .join("\n");

  const frames = new Map();
  const frameMetas = [];
  const blocks = [];

  if (sections.length === 0) {
    return {
      product,
      artifact,
      title: title || artifact || "",
      sourceFile: sourceFile || "",
      artifactUrl: artifactUrl || null,
      preamble: html,
      postamble: "",
      blocks,
      frames,
      frameMetas,
      stylesHtml,
    };
  }

  const preamble = html.slice(0, sections[0].start);
  const postamble = html.slice(sections[sections.length - 1].end);

  let currentGroup = findLatestGroup(preamble, "General");
  let fragmentCount = 0;

  for (let i = 0; i < sections.length; i++) {
    const sec = sections[i];
    if (i > 0) {
      const between = html.slice(sections[i - 1].end, sec.start);
      if (between.length > 0) {
        fragmentCount += 1;
        const file = `fragments/${String(fragmentCount).padStart(4, "0")}.html`;
        blocks.push({ type: "fragment", file, content: between });
        currentGroup = findLatestGroup(between, currentGroup);
      }
    }

    frames.set(sec.id, sec.html);
    blocks.push({ type: "frame", id: sec.id });
    frameMetas.push(
      extractFrameMetadata(sec.html, {
        id: sec.id,
        order: i,
        group: currentGroup,
      }),
    );
  }

  return {
    product,
    artifact,
    title: title || artifact || "",
    sourceFile: sourceFile || "",
    artifactUrl: artifactUrl || null,
    preamble,
    postamble,
    blocks,
    frames,
    frameMetas,
    stylesHtml,
  };
}

function assertSafeSegment(value, label) {
  if (typeof value !== "string" || !value) {
    throw new Error(`Invalid ${label}`);
  }
  if (value.includes("/") || value.includes("\\") || value.includes("..") || value.includes("\0")) {
    throw new Error(`Unsafe ${label}: ${value}`);
  }
}

function resolveContained(baseDir, ...parts) {
  const base = path.resolve(baseDir);
  const target = path.resolve(base, ...parts);
  if (target !== base && !target.startsWith(base + path.sep)) {
    throw new Error(`Path traversal rejected: ${target}`);
  }
  return target;
}

function listKnownArtifactIds() {
  const known = new Set();
  for (const p of PRODUCTS) {
    for (const a of p.artifacts) known.add(a);
  }
  return known;
}

function discoverUnlistedArtifacts(repoRoot) {
  const artifactsDir = path.join(repoRoot, "artifacts");
  if (!fs.existsSync(artifactsDir)) return [];
  const known = listKnownArtifactIds();
  const extra = [];
  for (const entry of fs.readdirSync(artifactsDir, { withFileTypes: true })) {
    if (!entry.isFile() || !entry.name.endsWith(".html")) continue;
    const artifactId = path.basename(entry.name, ".html");
    if (!artifactId || known.has(artifactId)) continue;
    extra.push(artifactId);
  }
  extra.sort();
  return extra;
}

function getProductArtifactsForCatalog(repoRoot, product) {
  const list = [...product.artifacts];
  const seen = new Set(list);
  const productCatalogDir = path.join(repoRoot, "catalog", product.id);
  if (fs.existsSync(productCatalogDir)) {
    const extra = [];
    for (const entry of fs.readdirSync(productCatalogDir, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      if (seen.has(entry.name)) continue;
      if (fs.existsSync(path.join(productCatalogDir, entry.name, "manifest.json"))) {
        extra.push(entry.name);
      }
    }
    extra.sort();
    for (const id of extra) {
      seen.add(id);
      list.push(id);
    }
  }
  return list;
}

function findProductForArtifact(artifactId) {
  for (const p of PRODUCTS) {
    if (p.artifacts.includes(artifactId)) return p;
  }
  return null;
}

function validateProductAndArtifact(productId, artifactId, repoRoot = null) {
  assertSafeSegment(productId, "productId");
  assertSafeSegment(artifactId, "artifactId");
  const product = PRODUCTS.find((p) => p.id === productId);
  if (!product) throw new Error(`Unknown product: ${productId}`);
  if (!product.artifacts.includes(artifactId)) {
    const hasCatalogManifest =
      repoRoot &&
      fs.existsSync(resolveContained(repoRoot, "catalog", productId, artifactId, "manifest.json"));
    if (!hasCatalogManifest) {
      throw new Error(`Artifact "${artifactId}" does not belong to product "${productId}"`);
    }
  }
  return product;
}

function countStatuses(frames) {
  const counts = Object.fromEntries(VALID_STATUSES.map((s) => [s, 0]));
  for (const f of frames) {
    const key = Object.hasOwn(counts, f.status) ? f.status : "unspecified";
    counts[key] += 1;
  }
  return counts;
}

function mergeStatuses(target, delta) {
  for (const k of VALID_STATUSES) {
    target[k] = (target[k] || 0) + (delta[k] || 0);
  }
}

function readArtifactsJson(repoRoot) {
  const p = path.join(repoRoot, "artifacts.json");
  const byId = new Map();
  if (!fs.existsSync(p)) return byId;
  const data = JSON.parse(fs.readFileSync(p, "utf8"));
  for (const entry of data.artifacts || []) {
    const id = path.basename(entry.file, ".html");
    byId.set(id, entry);
  }
  return byId;
}

function extractHtmlTitle(html, fallback) {
  const m = html.match(/<title\b[^>]*>([\s\S]*?)<\/title>/i);
  if (!m) return fallback;
  const text = collapseWhitespace(decodeHtmlEntities(stripTags(m[1])));
  return text || fallback;
}

/**
 * Rebuild catalog/products.json and catalog/search-index.json from extracted manifests on disk.
 */
export function rebuildCatalogIndexes(repoRoot) {
  const catalogRoot = path.join(repoRoot, "catalog");
  fs.mkdirSync(catalogRoot, { recursive: true });

  const productSummaries = [];
  const searchIndex = [];
  const globalStatus = Object.fromEntries(VALID_STATUSES.map((s) => [s, 0]));
  let totalFrames = 0;
  let totalArtifacts = 0;

  for (const product of PRODUCTS) {
    const productStatus = Object.fromEntries(VALID_STATUSES.map((s) => [s, 0]));
    let productFrames = 0;
    const artifactSummaries = [];

    for (const artifactId of getProductArtifactsForCatalog(repoRoot, product)) {
      const manifestPath = path.join(catalogRoot, product.id, artifactId, "manifest.json");
      if (!fs.existsSync(manifestPath)) continue;
      const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
      const frames = manifest.frames || [];
      const artStatus = countStatuses(frames);
      mergeStatuses(productStatus, artStatus);
      mergeStatuses(globalStatus, artStatus);
      productFrames += frames.length;
      totalFrames += frames.length;
      totalArtifacts += 1;

      const groups = [];
      const seenGroups = new Set();
      for (const f of frames) {
        if (!seenGroups.has(f.group)) {
          seenGroups.add(f.group);
          groups.push(f.group);
        }
        searchIndex.push({
          product: product.id,
          artifact: artifactId,
          id: f.id,
          title: f.title,
          group: f.group,
          status: f.status,
          file: f.file,
          linkedPrs: f.linkedPrs || [],
          passes: f.passes || [],
        });
      }

      artifactSummaries.push({
        id: artifactId,
        title: manifest.title,
        sourceFile: manifest.sourceFile,
        artifactUrl: manifest.artifactUrl ?? null,
        totalFrames: frames.length,
        totalBytes: manifest.totalBytes ?? 0,
        statusBreakdown: artStatus,
        groups,
      });
    }

    productSummaries.push({
      id: product.id,
      name: product.name,
      description: product.description,
      totalFrames: productFrames,
      statusBreakdown: productStatus,
      artifacts: artifactSummaries,
    });
  }

  const productsPayload = {
    totalProducts: productSummaries.length,
    totalArtifacts,
    totalFrames,
    statusBreakdown: globalStatus,
    products: productSummaries,
  };

  fs.writeFileSync(path.join(catalogRoot, "products.json"), JSON.stringify(productsPayload, null, 2) + "\n");
  fs.writeFileSync(path.join(catalogRoot, "search-index.json"), JSON.stringify(searchIndex, null, 2) + "\n");

  return { productsPayload, searchIndex };
}

/**
 * Extract all artifacts (configured PRODUCTS + any unlisted artifacts/*.html under "shared")
 * into catalog/<product>/<artifact>/ and generate index JSON files.
 */
export function extractAll(repoRoot) {
  const metaMap = readArtifactsJson(repoRoot);
  const catalogRoot = path.join(repoRoot, "catalog");
  fs.mkdirSync(catalogRoot, { recursive: true });

  const unlisted = discoverUnlistedArtifacts(repoRoot);
  const extracted = [];

  for (const product of PRODUCTS) {
    const artifactIds =
      product.id === "shared" ? [...product.artifacts, ...unlisted] : product.artifacts;
    for (const artifactId of artifactIds) {
      const sourceRel = `artifacts/${artifactId}.html`;
      const sourcePath = path.join(repoRoot, sourceRel);
      if (!fs.existsSync(sourcePath)) continue;
      const html = fs.readFileSync(sourcePath, "utf8");
      const jsonMeta = metaMap.get(artifactId);
      const title = jsonMeta?.title || extractHtmlTitle(html, artifactId);
      const artifactUrl = jsonMeta?.url || null;

      const parsed = parseArtifact(html, {
        product: product.id,
        artifact: artifactId,
        title,
        sourceFile: sourceRel,
        artifactUrl,
      });

      const artDir = path.join(catalogRoot, product.id, artifactId);
      const shellDir = path.join(artDir, "shell");
      const framesDir = path.join(artDir, "frames");
      const fragmentsDir = path.join(artDir, "fragments");

      fs.rmSync(framesDir, { recursive: true, force: true });
      fs.rmSync(fragmentsDir, { recursive: true, force: true });
      fs.mkdirSync(shellDir, { recursive: true });
      fs.mkdirSync(framesDir, { recursive: true });

      fs.writeFileSync(path.join(shellDir, "preamble.html"), parsed.preamble, "utf8");
      fs.writeFileSync(path.join(shellDir, "postamble.html"), parsed.postamble, "utf8");
      fs.writeFileSync(path.join(shellDir, "styles.html"), parsed.stylesHtml, "utf8");

      const manifestBlocks = [];
      let hasFragments = false;
      for (const b of parsed.blocks) {
        if (b.type === "frame") {
          manifestBlocks.push({ type: "frame", id: b.id });
        } else {
          if (!hasFragments) {
            fs.mkdirSync(fragmentsDir, { recursive: true });
            hasFragments = true;
          }
          const fragPath = resolveContained(artDir, b.file);
          fs.writeFileSync(fragPath, b.content, "utf8");
          manifestBlocks.push({ type: "fragment", file: b.file });
        }
      }

      for (const [id, frameHtml] of parsed.frames.entries()) {
        assertSafeSegment(id, "frameId");
        const framePath = resolveContained(framesDir, `${id}.html`);
        fs.writeFileSync(framePath, frameHtml, "utf8");
      }

      const manifest = {
        product: product.id,
        artifact: artifactId,
        title,
        sourceFile: sourceRel,
        artifactUrl,
        totalFrames: parsed.frameMetas.length,
        totalBytes: Buffer.byteLength(html, "utf8"),
        blocks: manifestBlocks,
        frames: parsed.frameMetas,
      };

      fs.writeFileSync(path.join(artDir, "manifest.json"), JSON.stringify(manifest, null, 2) + "\n");
      extracted.push({
        product: product.id,
        artifact: artifactId,
        frames: parsed.frameMetas.length,
        bytes: manifest.totalBytes,
      });
    }
  }

  const { productsPayload, searchIndex } = rebuildCatalogIndexes(repoRoot);
  return { extracted, productsPayload, searchIndex };
}

/**
 * Reconstruct the exact HTML string from catalog/<product>/<artifact>/.
 */
export function assembleArtifact(repoRoot, productId, artifactId) {
  validateProductAndArtifact(productId, artifactId, repoRoot);
  const artDir = resolveContained(repoRoot, "catalog", productId, artifactId);
  const manifestPath = resolveContained(artDir, "manifest.json");
  if (!fs.existsSync(manifestPath)) {
    throw new Error(`Missing manifest for ${productId}/${artifactId}: ${manifestPath}`);
  }

  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
  const preamble = fs.readFileSync(resolveContained(artDir, "shell", "preamble.html"), "utf8");
  const postamble = fs.readFileSync(resolveContained(artDir, "shell", "postamble.html"), "utf8");

  const parts = [preamble];
  for (const block of manifest.blocks || []) {
    if (block.type === "frame") {
      assertSafeSegment(block.id, "frameId");
      const framePath = resolveContained(artDir, "frames", `${block.id}.html`);
      parts.push(fs.readFileSync(framePath, "utf8"));
    } else if (block.type === "fragment") {
      const fragPath = resolveContained(artDir, block.file);
      parts.push(fs.readFileSync(fragPath, "utf8"));
    } else {
      throw new Error(`Unknown block type: ${block.type}`);
    }
  }
  parts.push(postamble);
  return parts.join("");
}

/**
 * Assemble and write artifacts back to artifacts/<artifact>.html.
 */
export function buildArtifacts(repoRoot, filterArtifact) {
  const results = [];
  let matched = false;

  for (const product of PRODUCTS) {
    for (const artifactId of getProductArtifactsForCatalog(repoRoot, product)) {
      if (filterArtifact && filterArtifact !== artifactId) continue;
      const manifestPath = resolveContained(repoRoot, "catalog", product.id, artifactId, "manifest.json");
      if (!fs.existsSync(manifestPath)) continue;
      matched = true;
      const html = assembleArtifact(repoRoot, product.id, artifactId);
      const bytes = Buffer.byteLength(html, "utf8");
      if (bytes >= MAX_ARTIFACT_BYTES) {
        throw new Error(`Artifact ${artifactId} exceeds size limit (${bytes} >= ${MAX_ARTIFACT_BYTES})`);
      }
      if (!checkBalancedSections(html)) {
        throw new Error(`Artifact ${artifactId} has unbalanced <section> tags`);
      }
      const { sections } = extractSectionsWithBounds(html);
      const seenIds = new Set();
      for (const s of sections) {
        if (seenIds.has(s.id)) {
          throw new Error(`Artifact ${artifactId} has duplicate section id: ${s.id}`);
        }
        seenIds.add(s.id);
      }

      const outPath = resolveContained(repoRoot, "artifacts", `${artifactId}.html`);
      fs.writeFileSync(outPath, html, "utf8");
      results.push({
        product: product.id,
        artifact: artifactId,
        file: `artifacts/${artifactId}.html`,
        bytes,
        frames: sections.length,
      });
    }
  }

  if (filterArtifact && !matched) {
    throw new Error(`Unknown artifact: ${filterArtifact}`);
  }
  return results;
}

/**
 * Verify every artifact in PRODUCTS is 100% SHA-256 identical, has unique IDs, and balanced sections.
 */
export function verifyAll(repoRoot) {
  const artifacts = [];
  let passed = 0;
  let failed = 0;

  for (const product of PRODUCTS) {
    for (const artifactId of getProductArtifactsForCatalog(repoRoot, product)) {
      const sourceRel = `artifacts/${artifactId}.html`;
      const sourcePath = resolveContained(repoRoot, sourceRel);
      const manifestPath = resolveContained(repoRoot, "catalog", product.id, artifactId, "manifest.json");
      if (!fs.existsSync(sourcePath) && !fs.existsSync(manifestPath)) continue;
      const sourceHtml = fs.readFileSync(sourcePath, "utf8");
      const assembledHtml = assembleArtifact(repoRoot, product.id, artifactId);

      const sourceSha256 = sha256(sourceHtml);
      const assembledSha256 = sha256(assembledHtml);
      const identical = sourceSha256 === assembledSha256 && sourceHtml === assembledHtml;

      const { sections, unbalanced } = extractSectionsWithBounds(assembledHtml);
      const ids = sections.map((s) => s.id);
      const uniqueIds = new Set(ids).size === ids.length;
      const balancedSections = !unbalanced && checkBalancedSections(assembledHtml);
      const ok = identical && uniqueIds && balancedSections;

      if (ok) passed += 1;
      else failed += 1;

      artifacts.push({
        product: product.id,
        artifact: artifactId,
        sourceFile: sourceRel,
        frames: sections.length,
        bytes: Buffer.byteLength(assembledHtml, "utf8"),
        sha256: assembledSha256,
        sourceSha256,
        identical,
        uniqueIds,
        balancedSections,
        ok,
      });
    }
  }

  return {
    ok: failed === 0,
    total: artifacts.length,
    passed,
    failed,
    artifacts,
  };
}

function extractSpriteSvgs(preambleHtml) {
  const sprites = [];
  for (const m of preambleHtml.matchAll(/<svg\b[^>]*>[\s\S]*?<\/svg>/gi)) {
    const svg = m[0];
    if (/display\s*:\s*none|width=["']?0["']?|<defs\b|<symbol\b/i.test(svg)) {
      sprites.push(svg);
    }
  }
  return sprites.join("\n");
}

function extractHeadLinks(preambleHtml) {
  return [...preambleHtml.matchAll(/<link\b[^>]*>/gi)].map((m) => m[0]).join("\n");
}

/**
 * Render a fast standalone HTML document for a single frame inside an iframe.
 */
export function renderSingleFramePreview(
  repoRoot,
  productId,
  artifactId,
  frameId,
  { theme = "light", viewport = "auto", fit = true, showNotes = false } = {},
) {
  validateProductAndArtifact(productId, artifactId, repoRoot);
  assertSafeSegment(frameId, "frameId");

  const validTheme = theme === "dark" || theme === "dim" ? theme : "light";
  const initialFit = fit !== false;
  const initialShowNotes = showNotes === true;
  const artDir = resolveContained(repoRoot, "catalog", productId, artifactId);
  const preambleHtml = fs.readFileSync(resolveContained(artDir, "shell", "preamble.html"), "utf8");
  const stylesHtml = fs.readFileSync(resolveContained(artDir, "shell", "styles.html"), "utf8");
  const frameHtml = fs.readFileSync(resolveContained(artDir, "frames", `${frameId}.html`), "utf8");

  const sprites = extractSpriteSvgs(preambleHtml);
  const headLinks = extractHeadLinks(preambleHtml);

  const vpStr = String(viewport);
  const viewportWidth = vpStr === "1280" || vpStr === "640" || vpStr === "320" ? Number(vpStr) : null;
  const viewportCss = viewportWidth
    ? `.orbyn-preview-stage{width:${viewportWidth}px;max-width:100%;margin:0 auto}
.orbyn-preview-stage section{margin:0!important;max-width:100%}
.orbyn-preview-stage .app{max-width:100%}`
    : `.orbyn-preview-stage{width:100%}
.orbyn-preview-stage section{margin:0!important}`;

  const fallbackDimCss = `<style id="orbyn-preview-theme-fallbacks">
:root[data-theme="dim"]{--page:#101010;--ink:#f1f1ef;--ink2:#a3a3a0;--ink3:#74746f;--rule:#242423;--chip:#181818;--chip-on:#f1f1ef;--chip-on-ink:#0b0b0b;color-scheme:dark}
</style>`;

  const wrapperCss = `<style id="orbyn-preview-wrapper">
html,body{margin:0;padding:0;min-height:100%;box-sizing:border-box}
html.fit-mode,body.fit-mode{overflow-x:hidden}
body{padding:20px;background:var(--page,var(--th-bg-page,var(--bg,#f6f6f6)));color:var(--ink,var(--th-text-body,var(--t1,#141413)));transition:background-color .15s ease,color .15s ease}
body.fit-mode{padding:0}
#orbyn-fit-outer{width:100%;box-sizing:border-box}
body.fit-mode #orbyn-fit-outer{padding-top:20px;overflow:hidden}
#orbyn-fit-inner{box-sizing:border-box}
body.hide-notes section:has(.stage,.app,.demo,.phone) > h2,
body.hide-notes section:has(.stage,.app,.demo,.phone) > p{display:none!important}
${viewportCss}
</style>`;

  const bodyClasses = [
    initialShowNotes ? "" : "hide-notes",
    initialFit && !viewportWidth ? "fit-mode" : "",
  ]
    .filter(Boolean)
    .join(" ");
  const htmlClassAttr = initialFit && !viewportWidth ? ' class="fit-mode"' : "";
  const bodyClassAttr = bodyClasses ? ` class="${bodyClasses}"` : "";

  const themeScript = `<script>
(function(){
  var currentFit = ${initialFit ? "true" : "false"};
  var currentShowNotes = ${initialShowNotes ? "true" : "false"};
  var hasFixedViewport = ${viewportWidth ? "true" : "false"};
  var lastOuterWidth = -1;

  function applyTheme(t){
    if(t!=='light'&&t!=='dark'&&t!=='dim') return;
    document.documentElement.dataset.theme=t;
    document.documentElement.dataset.th=t;
    if(document.body){
      document.body.dataset.theme=t;
      document.body.dataset.th=t;
    }
    document.querySelectorAll('.app,.phone').forEach(function(el){
      el.dataset.th=t;
    });
  }

  function applyNotes(show){
    currentShowNotes = Boolean(show);
    if(document.body){
      document.body.classList.toggle('hide-notes', !currentShowNotes);
    }
  }

  function updateFit(){
    var outer = document.getElementById('orbyn-fit-outer');
    var inner = document.getElementById('orbyn-fit-inner');
    if(!outer || !inner) return;

    var useFit = currentFit && !hasFixedViewport;
    document.documentElement.classList.toggle('fit-mode', useFit);
    if(document.body){
      document.body.classList.toggle('fit-mode', useFit);
    }

    if(!useFit){
      inner.style.transform = '';
      inner.style.transformOrigin = '';
      inner.style.width = '';
      inner.style.marginLeft = '';
      outer.style.height = '';
      return;
    }

    inner.style.transform = '';
    inner.style.transformOrigin = '';
    inner.style.marginLeft = '';
    outer.style.height = '';

    var winW = window.innerWidth || document.documentElement.clientWidth || 800;
    var availableWidth = Math.max(200, winW - 40);
    inner.style.width = availableWidth + 'px';

    var target = inner.querySelector('.stage > .app, .stage > .phone, .stage > .window, .stage, .cmpair, .demo') || inner;
    var naturalWidth = Math.max(target.scrollWidth || 0, target.getBoundingClientRect().width || 0);
    if(naturalWidth <= 0) naturalWidth = availableWidth;

    var scale = naturalWidth > availableWidth ? Math.min(1, availableWidth / naturalWidth) : 1;
    var hasVisualTarget = Boolean(inner.querySelector('.stage, .app, .cmpair, .demo, .phone'));
    var layoutWidth = naturalWidth;
    if(scale < 1){
      layoutWidth = naturalWidth;
    } else if(hasVisualTarget && naturalWidth < availableWidth){
      layoutWidth = currentShowNotes ? Math.min(availableWidth, Math.max(naturalWidth, 720)) : naturalWidth;
    } else {
      layoutWidth = availableWidth;
    }

    inner.style.width = layoutWidth + 'px';
    var naturalHeight = inner.scrollHeight || target.scrollHeight || 0;
    inner.style.transformOrigin = 'top left';
    inner.style.transform = scale < 1 ? ('scale(' + scale + ')') : '';
    inner.style.marginLeft = Math.max(0, (winW - layoutWidth * scale) / 2) + 'px';
    outer.style.height = Math.ceil(naturalHeight * scale + 40) + 'px';
  }

  applyTheme(${JSON.stringify(validTheme)});
  applyNotes(currentShowNotes);
  updateFit();

  if(typeof ResizeObserver !== 'undefined'){
    var outerEl = document.getElementById('orbyn-fit-outer');
    if(outerEl){
      var ro = new ResizeObserver(function(entries){
        var w = entries[0] ? Math.round(entries[0].contentRect.width) : outerEl.clientWidth;
        if(w !== lastOuterWidth){
          lastOuterWidth = w;
          updateFit();
        }
      });
      ro.observe(outerEl);
    }
  }
  window.addEventListener('resize', updateFit);
  window.addEventListener('load', updateFit);

  window.addEventListener('message',function(e){
    if(!e||!e.data) return;
    if(e.data.type==='orbyn-theme'){
      applyTheme(e.data.theme);
    } else if(e.data.type==='orbyn-preview-opts'){
      if(typeof e.data.fit==='boolean') currentFit = e.data.fit;
      if(typeof e.data.showNotes==='boolean') applyNotes(e.data.showNotes);
      updateFit();
    }
  });
})();
</script>`;

  return `<!doctype html>
<html lang="en"${htmlClassAttr} data-theme="${validTheme}" data-th="${validTheme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escapeHtml(artifactId)} / ${escapeHtml(frameId)}</title>
${headLinks}
${fallbackDimCss}
${stylesHtml}
${wrapperCss}
</head>
<body${bodyClassAttr} data-theme="${validTheme}" data-th="${validTheme}">
${sprites}
<main class="orbyn-preview-stage">
<div id="orbyn-fit-outer"><div id="orbyn-fit-inner">
${frameHtml}
</div></div>
</main>
${themeScript}
</body>
</html>
`;
}

function badgeForStatus(status) {
  switch (status) {
    case "beta":
      return '<span class="sbb-label">Beta</span>';
    case "planned":
      return '<span class="sbb-label">Planned</span>';
    case "post-beta":
      return '<span class="sbb-label">Post-beta</span>';
    case "not-for-beta":
      return '<span class="sbb-label">Not for the beta</span>';
    case "preview":
      return '<span class="sbb-label">Preview</span>';
    default:
      return "";
  }
}

function syncFrameHtml(frameHtml, patch) {
  let updated = frameHtml;

  if (patch.title !== undefined || patch.status !== undefined) {
    const h2Re = /<h2(\b[^>]*)>([\s\S]*?)<\/h2>/i;
    const m = updated.match(h2Re);
    if (m) {
      const attrs = m[1];
      const existingInner = m[2];
      const existingSbb = existingInner.match(
        /<span\b[^>]*class="[^"]*\bsbb-label\b[^"]*"[^>]*>[\s\S]*?<\/span>/i,
      );
      const existingTitleText = collapseWhitespace(
        decodeHtmlEntities(
          stripTags(
            existingInner.replace(/<span\b[^>]*class="[^"]*\bsbb-label\b[^"]*"[^>]*>[\s\S]*?<\/span>/gi, ""),
          ),
        ),
      );
      const nextTitle = patch.title !== undefined ? escapeHtml(patch.title) : escapeHtml(existingTitleText);
      const nextBadge =
        patch.status !== undefined ? badgeForStatus(patch.status) : existingSbb ? existingSbb[0] : "";
      updated = updated.replace(h2Re, `<h2${attrs}>${nextTitle}${nextBadge}</h2>`);
    }
  }

  if (patch.description !== undefined) {
    const safeDesc = escapeHtml(patch.description);
    const pRe = /<p(\b[^>]*)>([\s\S]*?)<\/p>/i;
    if (pRe.test(updated)) {
      updated = updated.replace(pRe, (_, attrs) => `<p${attrs}>${safeDesc}</p>`);
    } else if (/<\/h2>/i.test(updated)) {
      updated = updated.replace(/<\/h2>/i, `</h2><p>${safeDesc}</p>`);
    }
  }

  return updated;
}

/**
 * Safely update frame metadata in manifest.json (and optionally frames/<id>.html) and rebuild indexes.
 */
export function updateFrameMetadata(repoRoot, productId, artifactId, frameId, patch = {}) {
  validateProductAndArtifact(productId, artifactId, repoRoot);
  assertSafeSegment(frameId, "frameId");

  const artDir = resolveContained(repoRoot, "catalog", productId, artifactId);
  const manifestPath = resolveContained(artDir, "manifest.json");
  if (!fs.existsSync(manifestPath)) {
    throw new Error(`Missing manifest for ${productId}/${artifactId}`);
  }

  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
  const frame = (manifest.frames || []).find((f) => f.id === frameId);
  if (!frame) {
    throw new Error(`Frame "${frameId}" not found in ${productId}/${artifactId}`);
  }

  if (patch.status !== undefined) {
    if (!VALID_STATUSES.includes(patch.status)) {
      throw new Error(`Invalid status "${patch.status}". Expected one of: ${VALID_STATUSES.join(", ")}`);
    }
    frame.status = patch.status;
  }
  if (patch.title !== undefined) frame.title = String(patch.title);
  if (patch.group !== undefined) frame.group = String(patch.group);
  if (patch.description !== undefined) frame.description = String(patch.description);
  if (patch.tags !== undefined) {
    if (!Array.isArray(patch.tags)) throw new Error("tags must be an array");
    frame.tags = patch.tags.map(String);
  }
  if (patch.linkedPrs !== undefined) {
    if (!Array.isArray(patch.linkedPrs)) throw new Error("linkedPrs must be an array");
    frame.linkedPrs = patch.linkedPrs.map(String);
  }

  if (patch.syncHtml === true) {
    const framePath = resolveContained(artDir, "frames", `${frameId}.html`);
    const currentHtml = fs.readFileSync(framePath, "utf8");
    const nextHtml = syncFrameHtml(currentHtml, patch);
    fs.writeFileSync(framePath, nextHtml, "utf8");
    frame.bytes = Buffer.byteLength(nextHtml, "utf8");
  }

  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
  rebuildCatalogIndexes(repoRoot);
  return frame;
}

/**
 * Create a new frame inside an extracted artifact, update manifest and catalog indexes.
 */
export function createFrame(
  repoRoot,
  productId,
  artifactId,
  { id, title, group = "General", status = "unspecified", description = "", html } = {},
) {
  validateProductAndArtifact(productId, artifactId, repoRoot);
  if (typeof id !== "string" || !FRAME_ID_RE.test(id)) {
    throw new Error(`Invalid frame id "${id}": must match ${FRAME_ID_RE}`);
  }
  if (!VALID_STATUSES.includes(status)) {
    throw new Error(`Invalid status "${status}". Expected one of: ${VALID_STATUSES.join(", ")}`);
  }

  const artDir = resolveContained(repoRoot, "catalog", productId, artifactId);
  const manifestPath = resolveContained(artDir, "manifest.json");
  if (!fs.existsSync(manifestPath)) {
    throw new Error(`Missing manifest for ${productId}/${artifactId}`);
  }

  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
  if ((manifest.frames || []).some((f) => f.id === id)) {
    throw new Error(`Frame "${id}" already exists in ${productId}/${artifactId}`);
  }

  const framePath = resolveContained(artDir, "frames", `${id}.html`);
  if (fs.existsSync(framePath)) {
    throw new Error(`Frame file already exists: ${framePath}`);
  }

  const safeTitle = escapeHtml(title || id);
  const badge = badgeForStatus(status);
  const safeDesc = description ? `<p>${escapeHtml(description)}</p>` : "";

  let frameHtml;
  if (typeof html === "string" && html.trim().length > 0) {
    const trimmed = html.trim();
    const { sections, unbalanced } = extractSectionsWithBounds(trimmed);
    if (sections.length === 1 && sections[0].id === id && !unbalanced && sections[0].start === 0 && sections[0].end === trimmed.length) {
      frameHtml = html;
    } else {
      frameHtml = `<section id="${id}"><h2>${safeTitle}${badge}</h2>${safeDesc}${trimmed}</section>`;
    }
  } else {
    frameHtml = `<section id="${id}"><h2>${safeTitle}${badge}</h2>${safeDesc}<div class="app" data-th="light"></div></section>`;
  }

  if (!checkBalancedSections(frameHtml)) {
    throw new Error(`Generated/provided HTML for frame "${id}" has unbalanced <section> tags`);
  }

  fs.mkdirSync(path.dirname(framePath), { recursive: true });
  fs.writeFileSync(framePath, frameHtml, "utf8");

  const meta = extractFrameMetadata(frameHtml, {
    id,
    order: (manifest.frames || []).length,
    group: String(group || "General"),
  });
  if (title !== undefined) meta.title = String(title);
  if (status !== undefined) meta.status = status;
  if (description !== undefined) meta.description = String(description);

  manifest.blocks = manifest.blocks || [];
  manifest.blocks.push({ type: "frame", id });
  manifest.frames = manifest.frames || [];
  manifest.frames.push(meta);
  manifest.totalFrames = manifest.frames.length;

  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
  rebuildCatalogIndexes(repoRoot);
  return meta;
}

export function resolveArtifactProduct(artifactId) {
  return findProductForArtifact(artifactId);
}
