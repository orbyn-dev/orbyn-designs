import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, writeFileSync, mkdtempSync, mkdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";

const root = new URL("../../", import.meta.url);
const sample = "First run · Your week — ⌘K · couldn’t sync";

function assertUtf8Page(bytes) {
  const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  assert.match(bytes.subarray(0, 1024).toString("utf8"), /<meta\s+charset=["']utf-8["']\s*\/?\s*>/i,
    "standalone HTML must declare UTF-8 within its first 1024 bytes");
  return text;
}

test("Planner gallery declares UTF-8 before its Unicode content", () => {
  const page = assertUtf8Page(readFileSync(new URL("artifacts/planner-designs.html", root)));
  assert.ok(page.includes("First run ·"));
  assert.ok(page.includes("⌘K"));
});

test("Planner generator preserves Unicode and declares UTF-8 in both outputs", () => {
  const fixture = mkdtempSync(join(tmpdir(), "planner-encoding-"));
  try {
    for (const dir of ["out", "pub", "kit"]) mkdirSync(join(fixture, dir));
    const base = `<title>Planner</title><style>/* Layout */</style><div class="wrap">
<nav class="toc" aria-label="Screens"></nav><p class="lede">Example</p>
<section id="first-run"><h2>${sample}</h2></section>
<p class="group-h">Calendar</p><p class="group-h">Notifications</p>
<p class="group-h">Settings</p><p class="group-h">Public pages</p>
  <p class="note">Sample data</p></div>`;
    writeFileSync(join(fixture, "out/planner_orig.html"), base, "utf8");
    writeFileSync(join(fixture, "out/planner_ext.json"), JSON.stringify({ body: "" }));
    const groups = ["Task panel states", "Lists, projects and board states", "Sharing states",
      "Event panel states", "Calendar states", "Notifications and search states", "Settings states", "Phone states"];
    writeFileSync(join(fixture, "out/planner_more.json"), JSON.stringify({ css: "", groups: groups.map((name) => [name, ""]) }));
    writeFileSync(join(fixture, "kit/extra.css"), "");
    writeFileSync(join(fixture, "kit/icons-extra.svg"), "<svg></svg>");
    writeFileSync(join(fixture, "kit/icons.svg"), ["lock", "clock", "link"].map((id) => `<symbol id="i-${id}"></symbol>`).join(""));
    // Override only the generator's historical scratchpad root; execute its real transformations and writes.
    const source = readFileSync(new URL("kit/build_planner.py", root), "utf8")
      .replace(/^ROOT = .*$/m, `ROOT = ${JSON.stringify(fixture.replaceAll("\\", "/"))}`);
    const script = join(fixture, "build_planner.py");
    writeFileSync(script, source, "utf8");
    // Disable UTF-8 mode and reject implicit file encodings, including on UTF-8-default CI hosts.
    const run = spawnSync(process.platform === "win32" ? "python" : "python3",
      ["-X", "utf8=0", "-X", "warn_default_encoding", "-W", "error::EncodingWarning", script],
      { encoding: "utf8", timeout: 10000 });
    assert.equal(run.status, 0, run.stderr || String(run.error));
    for (const output of ["pub/orbyn-planner-designs.html", "out/planner_full.html"]) {
      assert.ok(assertUtf8Page(readFileSync(join(fixture, output))).includes(sample), output);
    }
  } finally {
    rmSync(fixture, { recursive: true, force: true });
  }
});
