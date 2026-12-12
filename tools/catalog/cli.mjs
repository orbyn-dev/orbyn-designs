#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  extractAll,
  buildArtifacts,
  verifyAll,
} from "./lib.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const defaultRepoRoot = path.resolve(__dirname, "../..");

function parseArgs(argv) {
  const positionals = [];
  const flags = {};
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg.startsWith("--")) {
      const eq = arg.indexOf("=");
      if (eq >= 0) {
        flags[arg.slice(2, eq)] = arg.slice(eq + 1);
      } else {
        const key = arg.slice(2);
        const next = argv[i + 1];
        if (next !== undefined && !next.startsWith("--")) {
          flags[key] = next;
          i += 1;
        } else {
          flags[key] = true;
        }
      }
    } else {
      positionals.push(arg);
    }
  }
  return { positionals, flags };
}

function usage() {
  console.log(`Usage:
  node tools/catalog/cli.mjs extract
  node tools/catalog/cli.mjs build [artifact]
  node tools/catalog/cli.mjs verify
  node tools/catalog/cli.mjs query [--product P] [--artifact A] [--status S] [--group G] [--q TEXT] [--limit N] [--json]`);
}

function cmdExtract(repoRoot) {
  const { extracted, productsPayload, searchIndex } = extractAll(repoRoot);
  console.log(
    `Extracted ${productsPayload.totalArtifacts} artifacts across ${productsPayload.totalProducts} products (${searchIndex.length} frames total).`,
  );
  for (const item of extracted) {
    console.log(
      `  ${item.product}/${item.artifact}: ${item.frames} frames (${item.bytes.toLocaleString("en-US")} B)`,
    );
  }
  console.log("Status breakdown:", JSON.stringify(productsPayload.statusBreakdown));
}

function cmdBuild(repoRoot, artifactId) {
  const built = buildArtifacts(repoRoot, artifactId);
  console.log(`Built ${built.length} artifact(s):`);
  for (const item of built) {
    console.log(
      `  ${item.file}: ${item.frames} frames (${item.bytes.toLocaleString("en-US")} B)`,
    );
  }
}

function cmdVerify(repoRoot) {
  const report = verifyAll(repoRoot);
  for (const a of report.artifacts) {
    const status = a.ok ? "OK" : "FAIL";
    console.log(
      `[${status}] ${a.product}/${a.artifact}: ${a.frames} frames, ${a.bytes} B, sha256=${a.sha256.slice(0, 12)} identical=${a.identical} uniqueIds=${a.uniqueIds} balanced=${a.balancedSections}`,
    );
  }
  if (report.ok) {
    console.log(`${report.passed}/${report.total} artifacts 100% SHA-256 identical.`);
  } else {
    console.error(`Verification failed: ${report.passed}/${report.total} passed, ${report.failed} failed.`);
    process.exitCode = 1;
  }
}

function cmdQuery(repoRoot, flags) {
  const indexPath = path.join(repoRoot, "catalog", "search-index.json");
  if (!fs.existsSync(indexPath)) {
    throw new Error("catalog/search-index.json not found. Run `node tools/catalog/cli.mjs extract` first.");
  }
  const index = JSON.parse(fs.readFileSync(indexPath, "utf8"));

  const productFilter = typeof flags.product === "string" ? flags.product.trim() : "";
  const artifactFilter = typeof flags.artifact === "string" ? flags.artifact.trim() : "";
  const statusFilter = typeof flags.status === "string" ? flags.status.trim() : "";
  const groupFilter = typeof flags.group === "string" ? flags.group.trim().toLowerCase() : "";
  const qFilter = typeof flags.q === "string" ? flags.q.trim().toLowerCase() : "";
  const limit = flags.limit !== undefined ? Number(flags.limit) : null;
  if (limit !== null && (!Number.isFinite(limit) || limit < 0)) {
    throw new Error(`Invalid --limit value: ${flags.limit}`);
  }

  let matched = index.filter((item) => {
    if (productFilter && item.product !== productFilter) return false;
    if (artifactFilter && item.artifact !== artifactFilter) return false;
    if (statusFilter && item.status !== statusFilter) return false;
    if (groupFilter && !String(item.group || "").toLowerCase().includes(groupFilter)) return false;
    if (qFilter) {
      const haystack = [
        item.product,
        item.artifact,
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
  if (limit !== null) matched = matched.slice(0, limit);

  if (flags.json) {
    console.log(JSON.stringify({ total, showing: matched.length, results: matched }, null, 2));
    return;
  }

  console.log(`Found ${total} frame(s) (showing ${matched.length}):`);
  for (const r of matched) {
    const extras = [];
    if (r.linkedPrs?.length) extras.push(`PRs: ${r.linkedPrs.join(", ")}`);
    if (r.passes?.length) extras.push(r.passes.join(", "));
    const extraStr = extras.length ? ` [${extras.join(" | ")}]` : "";
    console.log(`  [${r.status}] ${r.product}/${r.artifact}#${r.id} — ${r.title} (${r.group})${extraStr}`);
  }
}

try {
  const { positionals, flags } = parseArgs(process.argv.slice(2));
  const [cmd, arg1] = positionals;
  const repoRoot = typeof flags.repo === "string" ? path.resolve(flags.repo) : defaultRepoRoot;

  if (!cmd || flags.help || cmd === "help") {
    usage();
  } else if (cmd === "extract") {
    cmdExtract(repoRoot);
  } else if (cmd === "build") {
    cmdBuild(repoRoot, arg1);
  } else if (cmd === "verify") {
    cmdVerify(repoRoot);
  } else if (cmd === "query") {
    cmdQuery(repoRoot, flags);
  } else {
    console.error(`Unknown command: ${cmd}`);
    usage();
    process.exitCode = 1;
  }
} catch (err) {
  console.error(err?.message || err);
  process.exitCode = 1;
}
