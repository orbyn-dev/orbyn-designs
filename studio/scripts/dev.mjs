import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "../..");
const studioDir = path.resolve(__dirname, "..");

const apiPort = String(process.env.ORBYN_DESIGN_PORT ?? 4175);
const children = [];
let shuttingDown = false;

function shutdown(exitCode = 0) {
  if (shuttingDown) return;
  shuttingDown = true;
  for (const child of children) {
    if (!child.killed) {
      child.kill("SIGTERM");
    }
  }
  setTimeout(() => process.exit(exitCode), 150).unref();
}

const serverProc = spawn(process.execPath, [path.join(studioDir, "server", "index.mjs")], {
  cwd: repoRoot,
  env: { ...process.env, ORBYN_DESIGN_PORT: apiPort },
  stdio: "inherit",
});
children.push(serverProc);

const viteBin = path.join(studioDir, "node_modules", ".bin", "vite");
const viteProc = spawn(viteBin, ["--host", "127.0.0.1"], {
  cwd: studioDir,
  env: { ...process.env, ORBYN_DESIGN_PORT: apiPort },
  stdio: "inherit",
});
children.push(viteProc);

for (const child of children) {
  child.on("exit", (code) => {
    if (!shuttingDown) {
      shutdown(code ?? 0);
    }
  });
}

process.on("SIGINT", () => shutdown(0));
process.on("SIGTERM", () => shutdown(0));
