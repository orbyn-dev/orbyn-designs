#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 592: Prune all dead Removed, Rejected, and Moved-to-page-2 tombstone frames.

- artifacts/engineer-designs.html:
  1. Remove all 276 empty `Moved to <a ...>page 2</a>` stub `<section id="...">...</section>` blocks (len < 500 B).
  2. Remove the 2 `<span class="sbb-label">Removed</span>` tombstone sections (`#editor-tab-menu`, `#plan`).
  3. Remove the 1 `<span class="sbb-label">Rejected</span>` tombstone section (`#redact-revealed`).
  4. Remove the corresponding `<a href="#<id>">...</a>` entries from `<nav class="toc">`.
  5. Clean/check any remaining `<a href="#<pruned-id>">` links in prose so 0 broken internal anchors remain.
- All other `artifacts/*.html` files:
  Check for any `<span class="sbb-label">Removed</span>` or `<span class="sbb-label">Rejected</span>`
  tombstone sections (and prune them + TOC links if found).

Idempotent; supports --dry-run."""
import glob
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(ROOT, "artifacts")
ENG_PATH = os.path.join(ARTIFACTS_DIR, "engineer-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

MOVED_MAX_LEN = 500
MOVED_RE = re.compile(r'Moved to\s*<a\b[^>]*href="engineer-designs-2\.html#[^"]+"[^>]*>page 2</a>')
TOMBSTONE_RE = re.compile(
    r'<h2\b[^>]*>.*?<span class="sbb-label">(Removed|Rejected)</span>.*?</h2>',
    re.DOTALL,
)
TOC_RE = re.compile(r'(<nav\b[^>]*class="toc"[^>]*>)(.*?)(</nav>)', re.DOTALL)


class Bal(HTMLParser):
    V = {
        "area", "base", "br", "col", "embed", "hr", "img",
        "input", "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def rep_once(src, old, new):
    if old not in src and new in src:
        return src, 0
    assert src.count(old) == 1, ("mismatch", old[:90], src.count(old))
    return src.replace(old, new), 1


def extract_top_sections(src):
    out = []
    open_re = re.compile(r'<section\b[^>]*\bid="([^"]+)"[^>]*>')
    tag_re = re.compile(r'<(/?)section\b[^>]*>')
    pos = 0
    while True:
        m = open_re.search(src, pos)
        if not m:
            break
        start = m.start()
        depth = 0
        end = -1
        for t in tag_re.finditer(src, start):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                end = t.end()
                break
        if end < 0:
            raise AssertionError(f"unclosed section {m.group(1)}")
        out.append((m.group(1), src[start:end]))
        pos = end
    return out


def check_html_file(label, inp, out, require_zero_bal=False):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    b_in = bal(inp)
    b_out = bal(out)
    assert b_out == b_in, (label, "HTML balance shifted", b_in, b_out)
    if require_zero_bal:
        assert b_out == 0, (label, "HTML balance non-zero", b_out)

    all_dom_ids = set(re.findall(r'\bid="([^"]+)"', out))
    toc_m = TOC_RE.search(out)
    broken_toc = []
    if toc_m:
        toc_body = toc_m.group(2)
        for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', toc_body):
            if m.group(1) not in all_dom_ids:
                broken_toc.append(m.group(1))
    assert not broken_toc, f"{label}: broken TOC links: {broken_toc}"

    out_no_toc = out[:toc_m.start()] + out[toc_m.end():] if toc_m else out
    broken_prose = []
    for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', out_no_toc):
        if m.group(1) not in all_dom_ids:
            broken_prose.append(m.group(1))
    assert not broken_prose, f"{label}: broken internal anchors in prose: {broken_prose}"

    return len(all_ids), byte_len


def prune_file(path, include_moved):
    label = os.path.basename(path)
    src = open(path, encoding="utf-8").read()
    out = src

    secs = extract_top_sections(src)
    moved_secs = []
    removed_secs = []
    rejected_secs = []

    for sid, html in secs:
        if include_moved and len(html) < MOVED_MAX_LEN and MOVED_RE.search(html):
            moved_secs.append((sid, html))
            continue
        tm = TOMBSTONE_RE.search(html)
        if tm:
            if tm.group(1) == "Removed":
                removed_secs.append((sid, html))
            else:
                rejected_secs.append((sid, html))

    to_prune = moved_secs + removed_secs + rejected_secs
    pruned_ids = {sid for sid, _ in to_prune}
    changes = 0

    for sid, html in to_prune:
        out, n = rep_once(out, html, "")
        changes += n

    if pruned_ids:
        toc_m = TOC_RE.search(out)
        if toc_m:
            toc_open, toc_body, toc_close = toc_m.groups()
            new_toc_body = toc_body
            for m in list(re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>.*?</a>', toc_body, re.DOTALL)):
                if m.group(1) in pruned_ids:
                    new_toc_body, n = rep_once(new_toc_body, m.group(0), "")
                    changes += n
            if new_toc_body != toc_body:
                out, _ = rep_once(out, toc_open + toc_body + toc_close, toc_open + new_toc_body + toc_close)

        # Clean any remaining <a href="#<pruned-id>">text</a> prose links if present
        toc_m2 = TOC_RE.search(out)
        body_no_toc = out[:toc_m2.start()] + out[toc_m2.end():] if toc_m2 else out
        for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>(.*?)</a>', body_no_toc, re.DOTALL):
            if m.group(1) in pruned_ids:
                out, n = rep_once(out, m.group(0), m.group(2))
                changes += n

    total_sections, byte_len = check_html_file(
        label,
        src,
        out,
        require_zero_bal=(path == ENG_PATH),
    )

    return {
        "path": path,
        "label": label,
        "out": out,
        "changes": changes,
        "moved": len(moved_secs),
        "removed": len(removed_secs),
        "rejected": len(rejected_secs),
        "total_sections": total_sections,
        "byte_len": byte_len,
    }


def main():
    files = sorted(glob.glob(os.path.join(ARTIFACTS_DIR, "*.html")))
    results = []
    for path in files:
        res = prune_file(path, include_moved=(path == ENG_PATH))
        results.append(res)
        if not DRY and res["changes"] > 0:
            with open(path, "w", encoding="utf-8") as f:
                f.write(res["out"])

    eng = next(r for r in results if r["path"] == ENG_PATH)
    other_changes = sum(r["changes"] for r in results if r["path"] != ENG_PATH)
    total_changes = sum(r["changes"] for r in results)

    mode = "DRY RUN OK" if DRY else "APPLIED OK"
    print(
        f"{mode}: {total_changes} changes "
        f"(engineer-designs.html: moved={eng['moved']}, removed={eng['removed']}, "
        f"rejected={eng['rejected']}, sections_after={eng['total_sections']}, "
        f"bytes={eng['byte_len']}, 0 duplicates, 0 broken TOC/prose anchors, balanced HTML; "
        f"other_artifacts_checked={len(results) - 1}, other_changes={other_changes})."
    )


if __name__ == "__main__":
    main()
