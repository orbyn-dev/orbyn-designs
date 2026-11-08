// Builds the pull request comment from the render manifest.

export const MARKER = "<!-- design-preview -->";

const THEMES = ["light", "dark", "dim"];
const LABEL = { light: "Light", dark: "Dark", dim: "Dim" };

function img(url, alt, width) {
  return `<img src="${url}" alt="${alt}" width="${width}">`;
}

/**
 * @param {object} p
 * @param {{page:string,id:string,kind:string,images:Record<string,string>}[]} p.units rendered frames; images keyed "before-light", "after-dark"…
 * @param {{page:string,id:string,kind:string}[]} p.skipped changed frames beyond the cap
 * @param {(rel:string)=>string} p.url turns a relative image path into a URL
 * @param {string} p.runUrl the workflow run, which holds the full pages
 * @param {string} p.sha head commit
 * @param {boolean} p.selftest true when nothing changed and sample frames were rendered
 * @param {string[]} p.noFrames changed pages that have no frames to compare
 */
export function buildComment(p) {
  const lines = [MARKER, "## Design preview", ""];
  const counts = { added: 0, changed: 0, removed: 0 };
  for (const u of [...p.units, ...p.skipped]) counts[u.kind] += 1;
  if (p.selftest) {
    lines.push("**Self-test:** this pull request changes no design frames, so two sample frames are rendered to prove the preview works.", "");
  } else {
    lines.push(
      `Frames in this pull request: **${counts.changed} changed**, **${counts.added} new**, **${counts.removed} removed**. Commit \`${p.sha.slice(0, 7)}\`.`,
      "",
      "Open each frame's \"After\" first, then \"Before\" if you want to compare. Dark and Dim are folded under each frame. Every image is the frame exactly as the page draws it.",
      "",
    );
  }
  if (p.units.length) {
    lines.push("| Page | Frame | Change |", "| --- | --- | --- |");
    for (const u of p.units) lines.push(`| ${u.page} | \`${u.id}\` | ${u.kind} |`);
    for (const u of p.skipped) lines.push(`| ${u.page} | \`${u.id}\` | ${u.kind}, not rendered (over the limit) |`);
    lines.push("");
  }
  for (const u of p.units) {
    lines.push(`### ${u.page} · \`${u.id}\` (${u.kind})`, "");
    const after = u.images["after-light"];
    const before = u.images["before-light"];
    if (u.kind !== "removed" && after) {
      lines.push(`**After, Light**`, "", img(p.url(after), `${u.id} after, Light`, 820), "");
    }
    if (before) {
      lines.push(
        `<details><summary>${u.kind === "removed" ? "Removed frame, Light" : "Before, Light"}</summary>`,
        "",
        img(p.url(before), `${u.id} before, Light`, 820),
        "",
        "</details>",
        "",
      );
    }
    const extra = [];
    for (const t of THEMES.filter((x) => x !== "light")) {
      const a = u.images[`after-${t}`];
      const b = u.images[`before-${t}`];
      if (!a && !b) continue;
      extra.push(`**${LABEL[t]}**`, "");
      if (a) extra.push(`After`, "", img(p.url(a), `${u.id} after, ${LABEL[t]}`, 820), "");
      if (b) extra.push(`Before`, "", img(p.url(b), `${u.id} before, ${LABEL[t]}`, 820), "");
    }
    if (extra.length) lines.push("<details><summary>Dark and Dim</summary>", "", ...extra, "</details>", "");
  }
  if (p.noFrames.length) {
    lines.push(
      "### Pages without frames",
      "",
      "These changed files have no `<section id>` frames to compare. Open them from the download below: " + p.noFrames.map((f) => `\`${f}\``).join(", "),
      "",
    );
  }
  lines.push(
    "---",
    `Full pages (every changed HTML file and every screenshot): [download from this workflow run](${p.runUrl}). Unzip and open the page in a browser to click through the real thing.`,
    "",
  );
  return lines.join("\n");
}
