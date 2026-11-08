// Pure helpers: split a design page into its <section id="…"> frames and compare two versions.

/** The top-level <section id="…"> frames of a page, in document order, as { id, html }. */
export function extractSections(src) {
  const out = [];
  const open = /<section\b[^>]*\bid="([^"]+)"[^>]*>/g;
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
      if (depth === 0) {
        end = t.index + t[0].length;
        break;
      }
    }
    if (end < 0) break;
    out.push({ id: m[1], html: src.slice(start, end) });
    open.lastIndex = end;
  }
  return out;
}

function normalise(html) {
  return html.replace(/\s+/g, " ").replace(/>\s+</g, "><").trim();
}

/**
 * What changed between two versions of one page.
 * Returns [{ id, kind: "added" | "changed" | "removed" }] in head order, with removed frames last.
 */
export function diffSections(baseSrc, headSrc) {
  const base = new Map(extractSections(baseSrc ?? "").map((s) => [s.id, normalise(s.html)]));
  const head = extractSections(headSrc ?? "");
  const seen = new Set();
  const out = [];
  for (const s of head) {
    seen.add(s.id);
    if (!base.has(s.id)) out.push({ id: s.id, kind: "added" });
    else if (base.get(s.id) !== normalise(s.html)) out.push({ id: s.id, kind: "changed" });
  }
  for (const id of base.keys()) if (!seen.has(id)) out.push({ id, kind: "removed" });
  return out;
}

/** Page-level text outside the frames (header, nav, theme bar), for pages with no frames to compare. */
export function hasSections(src) {
  return /<section\b[^>]*\bid="/.test(src ?? "");
}
