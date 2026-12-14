#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 589: Upgrade every outdated embedded <aside class="side"> sidebar template
across engineer-designs.html, engineer-designs-2.html, and crew-designs.html,
plus full Wave 2/3 parity sweep on engineer-designs-2.html.

Idempotent; supports --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
ENG2_PATH = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
CREW_PATH = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

CSS_MARKER = "/* Pass 589: Shipped sidebar rail parity */"
CSS_SHARED = (
    f"{CSS_MARKER}\n"
    ".p589-seg{display:grid;grid-template-columns:1fr 1fr;gap:2px;padding:2px;border-radius:7px;"
    "background:var(--sel);margin:8px 0 2px;flex:none}\n"
    ".p589-seg .lbt{height:22px;border-radius:5px;display:flex;align-items:center;"
    "justify-content:center;font-size:12px;font-weight:500;color:var(--t3);white-space:nowrap}\n"
    ".p589-seg .lbt.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}\n"
    ".p589-seg .lbt .ic{width:14px;height:14px}\n"
    ".side .grp.pg.p589-proj-hd{padding:8px 4px 4px 8px}\n"
    ".p589-foot{border-top:1px solid var(--line);padding-top:6px;display:flex;flex-direction:column}\n"
)
CSS_FOOT_PILL = (
    ".p585-foot-pill{height:28px;padding:0 8px;border-radius:6px;display:flex;align-items:center;"
    "gap:8px;color:var(--t2);font-size:12.5px;white-space:nowrap;flex:none}\n"
    ".p585-cnt{margin-left:auto;display:inline-flex;align-items:center;justify-content:center;"
    "min-width:18px;height:18px;padding:0 6px;border-radius:999px;background:var(--raise);"
    "border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;"
    "font-size:11px;color:var(--t2);white-space:nowrap;flex:none}\n"
)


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


def extract_section(src, sid):
    marker = f'<section id="{sid}">'
    assert src.count(marker) == 1, (sid, src.count(marker))
    start = src.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", src[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return src[start : start + m.end()]
    raise AssertionError(f"unclosed section {sid}")


def rep_exact(src, old, new):
    cnt = src.count(old)
    if cnt == 0:
        return src, 0
    return src.replace(old, new), cnt


def count_sections_changed(before, after):
    before_secs = {
        m.group(1): extract_section(before, m.group(1))
        for m in re.finditer(r'<section\b[^>]*\bid="([^"]+)"', before)
    }
    changed = 0
    for sid, old_html in before_secs.items():
        if extract_section(after, sid) != old_html:
            changed += 1
    return changed


def check_html_file(label, inp, out):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    b_in = bal(inp)
    b_all = bal(out)
    assert b_all == b_in, (label, "HTML balance shifted", b_in, b_all)
    # Verify every <use href="#..."/> symbol exists in the file
    syms = set(re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', out))
    uses = set(re.findall(r'<use\b[^>]*\bhref="#([^"]+)"', out))
    missing = uses - syms
    assert not missing, f"{label}: missing SVG symbols: {sorted(missing)}"
    return len(all_ids), byte_len


def inject_css(src, anchor, include_foot_pill):
    if CSS_MARKER in src:
        return src, 0
    assert src.count(anchor) == 1, ("CSS anchor mismatch", anchor[:80], src.count(anchor))
    extra = CSS_SHARED + (CSS_FOOT_PILL if include_foot_pill else "")
    return src.replace(anchor, extra + anchor, 1), 1


def find_balanced_div_end(s, start):
    depth = 0
    for m in re.finditer(r"<div\b[^>]*>|</div>", s[start:]):
        depth += -1 if m.group(0) == "</div>" else 1
        if depth == 0:
            return start + m.end()
    raise AssertionError(f"Unbalanced div at {start}: {s[start:start+120]}")


def upgrade_single_sidebar(aside):
    """Upgrade one <aside class="side...">...</aside> block in place.
    Returns (new_aside, changed_bool)."""
    if "Tools</div>" not in aside or 'class="p589-foot"' in aside:
        return aside, False

    # Split at <div class="grp"...>Tools</div>
    m_tools = re.search(r'<div class="grp"[^>]*>Tools</div>', aside)
    assert m_tools, f"Missing Tools header in sidebar: {aside[:200]}"
    head_part = aside[: m_tools.start()]
    tools_hdr = m_tools.group(0)
    rest = aside[m_tools.end() :]

    # Locate boundary after Tools group: either <div class="grp pg" or footer
    m_pg = re.search(r'<div class="grp pg"[^>]*>', rest)
    if m_pg:
        tools_body = rest[: m_pg.start()]
        after_tools = rest[m_pg.start() :]
    else:
        m_foot_start = re.search(r'<div[^>]*style="margin-top:auto[^"]*"', rest)
        assert m_foot_start, f"Missing footer in sidebar: {aside[-200:]}"
        tools_body = rest[: m_foot_start.start()]
        after_tools = rest[m_foot_start.start() :]

    # 1. Extract Memory from Tools if it was placed there (e.g. t-memory* frames)
    memory_row = '<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-brain"/></svg>Memory</div>'
    m_mem = re.search(
        r'<div class="nav[^"]*"><svg[^>]*><use href="#i-brain"/></svg>Memory(?:<span class="n">\d+</span>)?</div>',
        tools_body,
    )
    if m_mem:
        memory_row = m_mem.group(0)
        tools_body = tools_body[: m_mem.start()] + tools_body[m_mem.end() :]

    # 2. Primary nav updates on head_part:
    #    - Add Issues after Pull requests if missing
    #    - Scheduled tasks -> Scheduled
    #    - Append Memory after Scheduled if missing
    if ">Issues</div>" not in head_part:
        m_pr = re.search(
            r'<div class="nav[^"]*"><svg[^>]*><use href="#i-pr"/></svg>Pull requests(?:<span class="n">[^<]*</span>)?</div>',
            head_part,
        )
        assert m_pr, f"Missing Pull requests in sidebar: {head_part}"
        issues_row = '<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        head_part = head_part[: m_pr.end()] + issues_row + head_part[m_pr.end() :]

    head_part = head_part.replace(">Scheduled tasks</div>", ">Scheduled</div>")
    if ">Memory<" not in head_part:
        head_part = head_part + memory_row

    # 3. Tools group updates on tools_body:
    #    - Add Review gate above Skills if missing
    #    - Skills 39 -> 50 (keep 37 or empty in Skills-list test frames)
    tool_cls = "nav tool" if 'class="nav tool"' in tools_body else "nav"
    if ">Review gate</div>" not in tools_body:
        gate_row = f'<div class="{tool_cls}"><svg class="ic" aria-hidden="true"><use href="#i-gate"/></svg>Review gate</div>'
        tools_body = gate_row + tools_body
    tools_body = tools_body.replace('Skills<span class="n">39</span>', 'Skills<span class="n">50</span>')

    # 4. Replace old <div class="grp pg">...</div> with full-width Threads|Files + Projects row
    if m_pg:
        pg_end = find_balanced_div_end(after_tools, 0)
        pg_html = after_tools[:pg_end]
        tail_after_pg = after_tools[pg_end:]

        m_lbsw = re.search(r'<span class="lbsw( n)?"[^>]*>(.*?)</span><span class="pgi">', pg_html)
        assert m_lbsw, f"Unexpected grp.pg structure: {pg_html}"
        n_cls = m_lbsw.group(1) or ""
        inner_tabs = m_lbsw.group(2)
        kf_attr = ' class="kf"' if 'class="kf"' in pg_html else ""
        new_pg = (
            f'<div class="p589-seg{n_cls}" role="tablist" aria-label="Left bar view">{inner_tabs}</div>'
            f'<div class="grp pg p589-proj-hd"><span>Projects</span><span class="pgi">'
            f'<i role="button" aria-label="Filter projects"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg></i>'
            f'<i{kf_attr} role="button" aria-label="Add project"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></i>'
            f'</span></div>'
        )
        after_tools = new_pg + tail_after_pg

    # 5. Footer: add Engines 1 pill + top hairline above Settings / ac-foot
    m_foot = re.search(
        r'(<div style="margin-top:auto"><div class="nav[^"]*">.*?</div></div>'
        r'|<div class="nav[^"]*" style="margin-top:auto">.*?Settings</div>'
        r'|<div class="ac-foot" style="margin-top:auto">.*?</div>)</aside>$',
        after_tools,
    )
    assert m_foot, f"Unexpected sidebar footer: {after_tools[-220:]}"
    foot_raw = m_foot.group(1)
    if foot_raw.startswith('<div style="margin-top:auto">'):
        inner_foot = foot_raw[len('<div style="margin-top:auto">') : -len("</div>")]
    else:
        inner_foot = foot_raw.replace(' style="margin-top:auto"', "", 1)

    new_foot = (
        '<div class="p589-foot" style="margin-top:auto">'
        '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg>'
        '<span>Engines</span><span class="p585-cnt">1</span></div>'
        f"{inner_foot}</div></aside>"
    )
    after_tools = after_tools[: m_foot.start()] + new_foot

    new_aside = head_part + tools_hdr + tools_body + after_tools
    assert bal(new_aside) == 0, f"Unbalanced upgraded sidebar: {new_aside[:200]}"
    return new_aside, new_aside != aside


def upgrade_all_sidebars(src):
    upgraded = 0
    aside_rx = re.compile(r'<aside class="side[^"]*"[^>]*>.*?</aside>', re.S)

    def _sub(m):
        nonlocal upgraded
        new_aside, changed = upgrade_single_sidebar(m.group(0))
        if changed:
            upgraded += 1
        return new_aside

    out = aside_rx.sub(_sub, src)
    return out, upgraded


def sweep_eng2_wave23(src):
    stats = {}

    # 1. Sync Light --red token if #d42a2a is used for --red
    src, n_red = rep_exact(src, "--red:#d42a2a;", "--red:#c22020;")
    stats["light_red_token_synced"] = n_red

    # 2. "Search or ask" -> "Quick jump"
    n_qj = 0
    for old, new in [
        ('<svg class="ic sm"><use href="#i-search"/></svg>Search or ask<kbd>⌘K</kbd>',
         '<svg class="ic sm"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd>'),
        ('<svg class="ic sm"><use href="#i-search"/></svg>Search or ask<kbd>Ctrl K</kbd>',
         '<svg class="ic sm"><use href="#i-search"/></svg>Quick jump<kbd>Ctrl K</kbd>'),
        ('<svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Search or ask<kbd>⌘K</kbd>',
         '<svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd>'),
        ('<svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Search or ask<kbd>Ctrl K</kbd>',
         '<svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>Ctrl K</kbd>'),
        ('<svg class="ic sm" aria-hidden=true><use href="#i-search"/></svg>Search or ask<kbd>⌘K</kbd>',
         '<svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd>'),
    ]:
        src, n = rep_exact(src, old, new)
        n_qj += n
    stats["quick_jump_updated"] = n_qj

    # 3. Remove stale Crew Preview badges
    n_crew_pv = 0
    for old, new in [
        ('Crew<span class="n">Preview</span>', 'Crew'),
        ('Crew (Preview)', 'Crew'),
    ]:
        src, n = rep_exact(src, old, new)
        n_crew_pv += n
    stats["crew_preview_removed"] = n_crew_pv

    # 4. Remove stale Beta badge on Issue trackers
    n_it = 0
    for old, new in [
        ('Issue trackers <span class="st beta"><i class="sd"></i>Beta</span>', 'Issue trackers'),
        ('Issue trackers<span class="st beta"><i class="sd"></i>Beta</span>', 'Issue trackers'),
    ]:
        src, n = rep_exact(src, old, new)
        n_it += n
    stats["issue_trackers_beta_removed"] = n_it

    # 5. "Details popover" -> "Details tab" & "The terminal drawer" -> "The terminal tab"
    n_dp = 0
    for old, new in [
        ('Details popover', 'Details tab'),
        ('details popover', 'details tab'),
    ]:
        src, n = rep_exact(src, old, new)
        n_dp += n
    stats["details_popover_to_tab"] = n_dp

    src, n_td = rep_exact(src, 'The terminal drawer', 'The terminal tab')
    stats["terminal_drawer_to_tab"] = n_td

    # 6. Remove retired topbar Details buttons (<span class="dbtn"...>Details</span>)
    dbtn_rx = re.compile(
        r'<span class="dbtn(?:\s+on)?"[^>]*aria-label="Details"[^>]*>'
        r'<svg[^>]*><use href="#i-info"/></svg>\s*Details</span>'
    )
    src, n_dbtn = dbtn_rx.subn("", src)
    stats["topbar_details_btn_removed"] = n_dbtn

    return src, stats


def assert_postconditions(eng_out, eng2_out, crew_out):
    for label, out, expected_sidebars in [
        ("engineer-designs.html", eng_out, 1270),
        ("engineer-designs-2.html", eng2_out, 306),
        ("crew-designs.html", crew_out, 177),
    ]:
        assert CSS_MARKER in out, f"{label}: missing Pass 589 CSS"
        assert ".p585-foot-pill{" in out, f"{label}: missing .p585-foot-pill CSS"
        assert out.count('class="p589-foot"') == expected_sidebars, (
            label, out.count('class="p589-foot"'), expected_sidebars
        )
        # Ensure zero outdated template remnants inside Tools sidebars
        for m in re.finditer(r'<aside class="side[^"]*"[^>]*>.*?</aside>', out, re.S):
            s = m.group(0)
            if "Tools</div>" in s:
                assert ">Issues</div>" in s, f"{label}: sidebar missing Issues"
                assert ">Scheduled tasks</div>" not in s, f"{label}: stale Scheduled tasks"
                assert ">Memory<" in s, f"{label}: sidebar missing Memory"
                assert ">Review gate</div>" in s, f"{label}: sidebar missing Review gate"
                assert 'Skills<span class="n">39</span>' not in s, f"{label}: stale Skills 39"
                assert 'class="lbsw' not in s, f"{label}: stale inline lbsw toggle"
                assert 'class="p589-foot"' in s, f"{label}: missing p589-foot"
                assert 'class="p585-foot-pill"' in s, f"{label}: missing Engines 1 pill"

    # engineer-designs-2.html Wave 2/3 parity checks
    assert eng2_out.count("Search or ask") == 0, "stale Search or ask in eng2"
    assert 'Crew<span class="n">Preview</span>' not in eng2_out, "stale Crew Preview in eng2"
    assert len(re.findall(r'Issue trackers\s*<span class="st beta">', eng2_out)) == 0, "stale Issue trackers Beta in eng2"
    assert eng2_out.count("Details popover") == 0 and eng2_out.count("details popover") == 0, "stale Details popover in eng2"
    assert eng2_out.count("The terminal drawer") == 0, "stale The terminal drawer in eng2"
    assert "--red:#d42a2a;" not in eng2_out, "stale Light --red in eng2"
    assert len(re.findall(r'<span class="dbtn(?:\s+on)?"[^>]*aria-label="Details"', eng2_out)) == 0, "stale Details button in eng2"


def main():
    eng_in = open(ENG_PATH, encoding="utf-8").read()
    eng2_in = open(ENG2_PATH, encoding="utf-8").read()
    crew_in = open(CREW_PATH, encoding="utf-8").read()

    # 1. Inject Pass 589 CSS into each file's main <style> block
    eng_out, eng_css = inject_css(
        eng_in,
        ".p585-tag-row{display:flex;flex-wrap:wrap;gap:6px;font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2)}\n</style>",
        include_foot_pill=False,
    )
    eng2_out, eng2_css = inject_css(
        eng2_in,
        ".sc-err,.dlg p.sc-err{color:var(--red);font-size:12.5px;margin:0}\n</style>",
        include_foot_pill=True,
    )
    crew_out, crew_css = inject_css(
        crew_in,
        ".dnnote{color:var(--t3);line-height:1.4}\n</style>",
        include_foot_pill=True,
    )

    # 2. Wave 2/3 sweep on engineer-designs-2.html
    eng2_out, eng2_wave23_stats = sweep_eng2_wave23(eng2_out)

    # 3. Upgrade all outdated <aside class="side..."> blocks across all 3 files
    eng_out, eng_sidebars = upgrade_all_sidebars(eng_out)
    eng2_out, eng2_sidebars = upgrade_all_sidebars(eng2_out)
    crew_out, crew_sidebars = upgrade_all_sidebars(crew_out)

    assert_postconditions(eng_out, eng2_out, crew_out)

    eng_frames = count_sections_changed(eng_in, eng_out)
    eng2_frames = count_sections_changed(eng2_in, eng2_out)
    crew_frames = count_sections_changed(crew_in, crew_out)

    eng_total, eng_bytes = check_html_file("engineer-designs.html", eng_in, eng_out)
    eng2_total, eng2_bytes = check_html_file("engineer-designs-2.html", eng2_in, eng2_out)
    crew_total, crew_bytes = check_html_file("crew-designs.html", crew_in, crew_out)

    mode = "DRY RUN OK" if DRY else "APPLIED OK"
    if not DRY:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(eng_out)
        with open(ENG2_PATH, "w", encoding="utf-8") as f:
            f.write(eng2_out)
        with open(CREW_PATH, "w", encoding="utf-8") as f:
            f.write(crew_out)

    print(f"{mode}:")
    print(f"  engineer-designs.html:   {eng_total} sections ({eng_frames} frames changed), {eng_sidebars} sidebars upgraded, css={eng_css}, {eng_bytes} B")
    print(f"  engineer-designs-2.html: {eng2_total} sections ({eng2_frames} frames changed), {eng2_sidebars} sidebars upgraded, css={eng2_css}, {eng2_bytes} B, wave23={eng2_wave23_stats}")
    print(f"  crew-designs.html:       {crew_total} sections ({crew_frames} frames changed), {crew_sidebars} sidebars upgraded, css={crew_css}, {crew_bytes} B")


if __name__ == "__main__":
    main()
