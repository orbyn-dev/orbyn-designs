#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 590: Full Chrome, Token, Copy & Component Sync Across the Remaining 6 Galleries:
- artifacts/components.html
- artifacts/motion-designs.html
- artifacts/crew-motion.html
- artifacts/orbyn-dev-designs.html
- artifacts/studio-designs.html
- artifacts/planner-desktop-shell.html

Idempotent; supports --dry-run.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

TARGETS = [
    "artifacts/components.html",
    "artifacts/motion-designs.html",
    "artifacts/crew-motion.html",
    "artifacts/orbyn-dev-designs.html",
    "artifacts/studio-designs.html",
    "artifacts/planner-desktop-shell.html",
]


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


def extract_sections(src):
    out = []
    for m in re.finditer(r'<section\b[^>]*\bid="([^"]+)"[^>]*>', src):
        start = m.start()
        depth = 0
        for t in re.finditer(r"<(/?)section\b[^>]*>", src[start:]):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                out.append((m.group(1), start, start + t.end(), src[start : start + t.end()]))
                break
        else:
            raise AssertionError(f"unclosed section {m.group(1)}")
    return out


def count_sections_changed(before, after):
    before_secs = {sid: html for sid, _, _, html in extract_sections(before)}
    after_secs = {sid: html for sid, _, _, html in extract_sections(after)}
    changed = 0
    for sid, old_html in before_secs.items():
        if after_secs.get(sid) != old_html:
            changed += 1
    for sid in after_secs:
        if sid not in before_secs:
            changed += 1
    return changed


def check_html_file(label, orig, out):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    orig_secs = {sid: html for sid, _, _, html in extract_sections(orig)}
    secs = extract_sections(out)
    all_ids = [sid for sid, _, _, _ in secs]
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    for sid, _, _, sec_html in secs:
        b = bal(sec_html)
        b_orig = bal(orig_secs[sid]) if sid in orig_secs else 0
        assert b == b_orig, (label, sid, "HTML balance changed", b_orig, b)
    b_in = bal(orig)
    b_all = bal(out)
    assert b_all == b_in, (label, "HTML balance shifted", b_in, b_all)
    return len(all_ids), byte_len


def rep_all_exact(src, old, new, expected_count, counts, key):
    """Idempotent exact-count string replacement."""
    n = src.count(old)
    if n == 0:
        assert new in src, f"Missing both old and new for {key}: {old[:80]!r}"
        counts[key] = 0
        return src
    assert n == expected_count, f"{key}: expected {expected_count} occurrences, found {n}"
    counts[key] = n
    return src.replace(old, new)


def rep_any_exact(src, old, new, counts, key):
    """Idempotent exact string replacement when count may be 0 (already applied or absent)."""
    n = src.count(old)
    counts[key] = counts.get(key, 0) + n
    if n == 0:
        return src
    return src.replace(old, new)


def insert_before_once(src, anchor, insertion, counts, key):
    """Idempotent single insertion before an exact anchor string."""
    if insertion in src:
        counts[key] = 0
        return src
    n = src.count(anchor)
    assert n == 1, f"{key}: expected 1 anchor, found {n}"
    counts[key] = 1
    return src.replace(anchor, insertion + anchor)


def add_mono_ligatures_none(src, counts, key="css.mono_ligatures_none"):
    """Add font-variant-ligatures:none to var(--mono) CSS rules in <style> where missing."""
    style_end = src.index("</style>")
    style = src[:style_end]
    rx = re.compile(r"((?:font-family\s*:|font\s*:[^;}]*?)\s*var\(--mono\))(?!\s*;?\s*font-variant-ligatures)")
    new_style, n = rx.subn(r"\1;font-variant-ligatures:none", style)
    counts[key] = n
    return new_style + src[style_end:]


def sync_shared_gallery_chrome(src, counts, has_light_red_d42a2a=True):
    """Shared <style> chrome, nav, light --red, and mono ligatures sync for standard galleries."""
    out = rep_all_exact(
        src,
        "display:grid;grid-template-rows:40px minmax(0,1fr);",
        "display:grid;grid-template-rows:44px minmax(0,1fr);",
        1, counts, "css.topbar_44px",
    )
    out = rep_all_exact(
        out,
        ".side .nav{height:29px}",
        ".side .nav{height:28px;border-radius:6px}",
        1, counts, "css.nav_28px",
    )
    if has_light_red_d42a2a:
        out = rep_all_exact(
            out,
            "--red:#d42a2a;--red-bg:rgba(239,68,68,.07);",
            "--red:#c22020;--red-bg:rgba(239,68,68,.07);",
            1, counts, "css.light_red_c22020",
        )
    else:
        assert "--red:#c22020;--red-bg:rgba(239,68,68,.07);" in out
        counts["css.light_red_c22020"] = 0
    out = add_mono_ligatures_none(out, counts)
    return out


# ---------------------------------------------------------------------------
# 1. components.html
# ---------------------------------------------------------------------------
COMPUTE_SYMBOLS = (
    '<symbol id="m-compute" viewBox="0 0 512 512">'
    '<circle cx="256" cy="256" r="124.5" fill="none" stroke="currentColor" stroke-width="29"/>'
    '<circle cx="224" cy="224" r="21" fill="currentColor"/>'
    '<circle cx="288" cy="224" r="21" fill="currentColor"/>'
    '<circle cx="224" cy="288" r="21" fill="currentColor"/>'
    '<circle cx="288" cy="288" r="21" fill="currentColor"/>'
    '<circle cx="344.03" cy="344.03" r="31" fill="var(--logo-accent,#16a34a)"/></symbol>'
    '<symbol id="m-compute-16" viewBox="0 0 16 16">'
    '<circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2"/>'
    '<circle cx="6.46" cy="6.46" r="1.13" fill="currentColor"/>'
    '<circle cx="9.54" cy="6.46" r="1.13" fill="currentColor"/>'
    '<circle cx="6.46" cy="9.54" r="1.13" fill="currentColor"/>'
    '<circle cx="9.54" cy="9.54" r="1.13" fill="currentColor"/>'
    '<circle cx="12.24" cy="12.24" r="2.4" fill="var(--logo-accent,#16a34a)"/></symbol>'
    '<symbol id="m-compute-20" viewBox="0 0 20 20">'
    '<circle cx="10" cy="10" r="8" fill="none" stroke="currentColor" stroke-width="2"/>'
    '<circle cx="7.94" cy="7.94" r="1.51" fill="currentColor"/>'
    '<circle cx="12.06" cy="7.94" r="1.51" fill="currentColor"/>'
    '<circle cx="7.94" cy="12.06" r="1.51" fill="currentColor"/>'
    '<circle cx="12.06" cy="12.06" r="1.51" fill="currentColor"/>'
    '<circle cx="15.66" cy="15.66" r="2.8" fill="var(--logo-accent,#16a34a)"/></symbol>'
    '<symbol id="m-compute-24" viewBox="0 0 24 24">'
    '<circle cx="12" cy="12" r="9.75" fill="none" stroke="currentColor" stroke-width="2.5"/>'
    '<circle cx="9.49" cy="9.49" r="1.84" fill="currentColor"/>'
    '<circle cx="14.51" cy="9.49" r="1.84" fill="currentColor"/>'
    '<circle cx="9.49" cy="14.51" r="1.84" fill="currentColor"/>'
    '<circle cx="14.51" cy="14.51" r="1.84" fill="currentColor"/>'
    '<circle cx="18.89" cy="18.89" r="3.3" fill="var(--logo-accent,#16a34a)"/></symbol>'
    '<symbol id="m-compute-tray" viewBox="-1 -1 18 18"><defs>'
    '<mask id="knock-compute-tray" maskUnits="userSpaceOnUse" x="-292" y="-292" width="600" height="600">'
    '<rect x="-292" y="-292" width="600" height="600" fill="#fff"/>'
    '<circle cx="12.24" cy="12.24" r="3.3" fill="#000"/></mask></defs>'
    '<g mask="url(#knock-compute-tray)">'
    '<circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2"/>'
    '<circle cx="6.46" cy="6.46" r="1.13" fill="currentColor"/>'
    '<circle cx="9.54" cy="6.46" r="1.13" fill="currentColor"/>'
    '<circle cx="6.46" cy="9.54" r="1.13" fill="currentColor"/>'
    '<circle cx="9.54" cy="9.54" r="1.13" fill="currentColor"/></g>'
    '<circle cx="12.24" cy="12.24" r="2.4" fill="currentColor"/></symbol>'
)

COMPUTE_TILE_LIGHT = (
    '<div class="bcol" style="align-items:center"><span><span class="mkt" '
    'style="background:#f4f3ee;color:#1a1a1a;border:1px solid rgba(0,0,0,.08);'
    'width:120px;height:120px;border-radius:26px;--logo-accent:var(--c2)">'
    '<svg xmlns="http://www.w3.org/2000/svg" width="84" height="84" viewBox="0 0 512 512" aria-hidden="true">'
    '<circle cx="256" cy="256" r="124.5" fill="none" stroke="#1a1a1a" stroke-width="29"/>'
    '<circle cx="224" cy="224" r="21" fill="#1a1a1a"/>'
    '<circle cx="288" cy="224" r="21" fill="#1a1a1a"/>'
    '<circle cx="224" cy="288" r="21" fill="#1a1a1a"/>'
    '<circle cx="288" cy="288" r="21" fill="#1a1a1a"/>'
    '<circle cx="344.03" cy="344.03" r="31" fill="#16a34a"/></svg>\n'
    '</span></span><b class="bh3" style="color:inherit">Orbyn Compute</b></div>'
)

COMPUTE_TILE_DARK = (
    '<div class="bcol" style="align-items:center"><span><span class="mkt" '
    'style="background:#101010;color:#f4f3ee;border:1px solid rgba(255,255,255,.1);'
    'width:120px;height:120px;border-radius:26px;--logo-accent:var(--c2)">'
    '<svg xmlns="http://www.w3.org/2000/svg" width="84" height="84" viewBox="0 0 512 512" aria-hidden="true">'
    '<circle cx="256" cy="256" r="124.5" fill="none" stroke="#f4f3ee" stroke-width="29"/>'
    '<circle cx="224" cy="224" r="21" fill="#f4f3ee"/>'
    '<circle cx="288" cy="224" r="21" fill="#f4f3ee"/>'
    '<circle cx="224" cy="288" r="21" fill="#f4f3ee"/>'
    '<circle cx="288" cy="288" r="21" fill="#f4f3ee"/>'
    '<circle cx="344.03" cy="344.03" r="31" fill="#4ade80"/></svg>\n'
    '</span></span><b class="bh3" style="color:inherit">Orbyn Compute</b></div>'
)

COMPUTE_SMALL_SIZES = (
    '<div class="bcol" style="align-items:center;gap:8px">'
    '<span style="display:flex;gap:10px;align-items:flex-end">'
    '<svg class="mk" width="24" height="24" aria-hidden="true" style="--logo-accent:var(--c2)"><use href="#m-compute-24"/></svg>'
    '<svg class="mk" width="20" height="20" aria-hidden="true" style="--logo-accent:var(--c2)"><use href="#m-compute-20"/></svg>'
    '<svg class="mk" width="16" height="16" aria-hidden="true" style="--logo-accent:var(--c2)"><use href="#m-compute-16"/></svg>'
    '</span><span class="bcap">Compute</span></div>'
)


def update_components(src):
    counts = {}
    out = sync_shared_gallery_chrome(src, counts, has_light_red_d42a2a=False)

    # 1. Empty side-panel state -> Less-Text "No tabs open"
    out = rep_all_exact(
        out,
        '<h4>Nothing open</h4><span>Add a tab with +, or open a file from the left bar.</span>',
        '<h4>No tabs open</h4>',
        1, counts, "empty.panel_no_tabs_open",
    )

    # 2. Add Compute SVG symbols before m-orbyn
    out = insert_before_once(
        out,
        '<symbol id="m-orbyn" viewBox="0 0 512 512">',
        COMPUTE_SYMBOLS,
        counts, "logo_family.compute_symbols",
    )

    # 3. Update #logo-family description, Light/Dark tiles, 24/20/16 strip, table & rules
    out = rep_all_exact(
        out,
        '<p>All six Orbyn marks together: Planner, Engineering, Notes (with Study), Studio, Account and the umbrella mark used by orbyn.dev. Files: assets/&lt;product&gt;-logo/ for each, and assets/family-sheet.svg and .png with all six in light and dark; assets/README.md lists every file.</p>',
        '<p>All seven Orbyn marks together: Planner, Engineering, Notes (with Study), Studio, Account, Compute and the umbrella mark used by orbyn.dev. Files: assets/&lt;product&gt;-logo/ for each, and assets/family-sheet.svg and .png with all seven in light and dark; assets/README.md lists every file.</p>',
        1, counts, "logo_family.lede",
    )

    orbyn_tile_light = (
        '<div class="bcol" style="align-items:center"><span><span class="mkt" '
        'style="background:#f4f3ee;color:#1a1a1a;border:1px solid rgba(0,0,0,.08);'
        'width:120px;height:120px;border-radius:26px;--logo-accent:currentColor">'
        '<svg xmlns="http://www.w3.org/2000/svg" width="84" height="84" viewBox="0 0 512 512" aria-hidden="true">'
        '<circle cx="256" cy="256" r="124.5" fill="none" stroke="#1a1a1a" stroke-width="29"/></svg>\n'
        '</span></span><b class="bh3" style="color:inherit">Orbyn</b></div>'
    )
    out = insert_before_once(
        out,
        orbyn_tile_light,
        COMPUTE_TILE_LIGHT,
        counts, "logo_family.compute_tile_light",
    )

    orbyn_tile_dark = (
        '<div class="bcol" style="align-items:center"><span><span class="mkt" '
        'style="background:#101010;color:#f4f3ee;border:1px solid rgba(255,255,255,.1);'
        'width:120px;height:120px;border-radius:26px;--logo-accent:currentColor">'
        '<svg xmlns="http://www.w3.org/2000/svg" width="84" height="84" viewBox="0 0 512 512" aria-hidden="true">'
        '<circle cx="256" cy="256" r="124.5" fill="none" stroke="#f4f3ee" stroke-width="29"/></svg>\n'
        '</span></span><b class="bh3" style="color:inherit">Orbyn</b></div>'
    )
    out = insert_before_once(
        out,
        orbyn_tile_dark,
        COMPUTE_TILE_DARK,
        counts, "logo_family.compute_tile_dark",
    )

    orbyn_small = (
        '<div class="bcol" style="align-items:center;gap:8px">'
        '<span style="display:flex;gap:10px;align-items:flex-end">'
        '<svg class="mk" width="24" height="24" aria-hidden="true" style="--logo-accent:currentColor"><use href="#m-orbyn-24"/></svg>'
        '<svg class="mk" width="20" height="20" aria-hidden="true" style="--logo-accent:currentColor"><use href="#m-orbyn-20"/></svg>'
        '<svg class="mk" width="16" height="16" aria-hidden="true" style="--logo-accent:currentColor"><use href="#m-orbyn-16"/></svg>'
        '</span><span class="bcap">Orbyn</span></div>'
    )
    out = insert_before_once(
        out,
        orbyn_small,
        COMPUTE_SMALL_SIZES,
        counts, "logo_family.compute_small_sizes",
    )

    orbyn_row = '<span>Orbyn</span><span>none</span><span>none</span><span>none (the ring alone)</span>'
    compute_row = '<span>Orbyn Compute</span><span>4:30</span><span>c2</span><span>2×2 compute cores</span>'
    out = insert_before_once(
        out,
        orbyn_row,
        compute_row,
        counts, "logo_family.compute_table_row",
    )

    out = rep_all_exact(
        out,
        'left to right in the order Planner, Engineering, Notes, Studio, Account.',
        'left to right in the order Planner, Engineering, Notes, Studio, Account, Compute.',
        1, counts, "logo_family.pairing_rule",
    )
    out = rep_all_exact(
        out,
        '(the ring has eight, 45° apart; four are taken) and their own glyph and accent: blue for Engineering, purple for Studio, orange for Account.',
        '(the ring has eight, 45° apart; five are taken) and their own glyph and accent: blue for Engineering, green for Compute, purple for Studio, orange for Account.',
        1, counts, "logo_family.accent_rule",
    )

    # Guard sweeps for any stale copy
    out = rep_any_exact(out, 'Search or ask', 'Quick jump', counts, "copy.search_or_ask")
    out = rep_any_exact(out, 'Scheduled tasks', 'Scheduled', counts, "copy.scheduled_tasks")
    return out, counts


# ---------------------------------------------------------------------------
# 2. motion-designs.html
# ---------------------------------------------------------------------------
def update_motion(src):
    counts = {}
    out = sync_shared_gallery_chrome(src, counts, has_light_red_d42a2a=True)
    out = rep_any_exact(out, 'Search or ask', 'Quick jump', counts, "copy.search_or_ask")
    out = rep_any_exact(out, 'Scheduled tasks', 'Scheduled', counts, "copy.scheduled_tasks")
    return out, counts


# ---------------------------------------------------------------------------
# 3. crew-motion.html
# ---------------------------------------------------------------------------
def update_crew_motion(src):
    counts = {}
    out = sync_shared_gallery_chrome(src, counts, has_light_red_d42a2a=False)
    out = rep_any_exact(out, 'Search or ask', 'Quick jump', counts, "copy.search_or_ask")
    out = rep_any_exact(out, 'Scheduled tasks', 'Scheduled', counts, "copy.scheduled_tasks")
    return out, counts


# ---------------------------------------------------------------------------
# 4. orbyn-dev-designs.html
# ---------------------------------------------------------------------------
def update_orbyn_dev(src):
    counts = {}
    out = sync_shared_gallery_chrome(src, counts, has_light_red_d42a2a=True)
    out = rep_all_exact(
        out,
        'All six marks are together in Components › logo-family.',
        'All seven marks are together in Components › logo-family.',
        1, counts, "copy.logo_family_count",
    )
    out = rep_any_exact(out, 'Search or ask', 'Quick jump', counts, "copy.search_or_ask")
    return out, counts


# ---------------------------------------------------------------------------
# 5. studio-designs.html
# ---------------------------------------------------------------------------
def update_studio(src):
    counts = {}
    out = sync_shared_gallery_chrome(src, counts, has_light_red_d42a2a=True)
    out = rep_all_exact(
        out,
        '<div class="search"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Search or ask<kbd>&#8984;K</kbd></div>',
        '<div class="search"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>&#8984;K</kbd></div>',
        34, counts, "copy.quick_jump_34_sidebars",
    )
    out = rep_all_exact(
        out,
        'All six marks are together in Components › logo-family.',
        'All seven marks are together in Components › logo-family.',
        1, counts, "copy.logo_family_count",
    )
    return out, counts


# ---------------------------------------------------------------------------
# 6. planner-desktop-shell.html
# ---------------------------------------------------------------------------
def update_planner_shell(src):
    counts = {}
    out = rep_all_exact(
        src,
        "--red: #d42a2a; --red-bg: rgba(239,68,68,.07);",
        "--red: #c22020; --red-bg: rgba(239,68,68,.07);",
        1, counts, "css.light_red_c22020",
    )
    out = rep_all_exact(
        out,
        ":root{--shell-header:42px;",
        ":root{--shell-header:44px;",
        1, counts, "css.shell_header_44px",
    )
    out = rep_all_exact(
        out,
        ".sidebar button,.sidebar a{display:flex;align-items:center;gap:var(--sp-12);height:var(--sp-36);padding:0 var(--sp-10);border-radius:var(--r-6);",
        ".sidebar button,.sidebar a{display:flex;align-items:center;gap:var(--sp-12);height:var(--sp-28);padding:0 var(--sp-10);border-radius:var(--r-6);",
        1, counts, "css.sidebar_row_28px",
    )
    out = add_mono_ligatures_none(out, counts)
    return out, counts


HANDLERS = {
    "artifacts/components.html": update_components,
    "artifacts/motion-designs.html": update_motion,
    "artifacts/crew-motion.html": update_crew_motion,
    "artifacts/orbyn-dev-designs.html": update_orbyn_dev,
    "artifacts/studio-designs.html": update_studio,
    "artifacts/planner-desktop-shell.html": update_planner_shell,
}


def main():
    for rel in TARGETS:
        path = os.path.join(ROOT, rel)
        with open(path, "r", encoding="utf-8") as f:
            orig = f.read()
        updated, counts = HANDLERS[rel](orig)
        n_secs, n_bytes = check_html_file(rel, orig, updated)
        frames_changed = count_sections_changed(orig, updated)
        if not DRY and updated != orig:
            with open(path, "w", encoding="utf-8") as f:
                f.write(updated)
        mode = "DRY-RUN" if DRY else ("UPDATED" if updated != orig else "UNCHANGED")
        print(f"[{mode}] {rel}: {n_secs} sections, {frames_changed} frames changed, {n_bytes} B")
        for k, v in counts.items():
            print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
