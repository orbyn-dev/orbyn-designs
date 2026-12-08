#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 598: Crew Settings frame (#crew-settings) & Nested-Thread Sidebar Fix.

1. Adds the 6th Crew redesign frame `#crew-settings` (`Settings · Crew (Global defaults & per-project teams)`,
   status `Planned`) right after `#crew-project-setup` in `artifacts/engineer-designs.html`
   (with matching TOC link right after `#crew-project-setup`).
2. Updates `#crew-sidebar-redesign` and the embedded sidebar rails in `#crew-home-team`,
   `#crew-thread-chief-of-staff`, `#crew-project-setup`, and `#crew-settings`:
   - Removes the separate `Bots` sub-group and standalone `Chief of Staff` row from the sidebar.
   - Every normal thread IS a Chief of Staff (16 px Bot Face + disclosure chevron when bots are delegated).
   - Delegated bots nest directly under their parent thread (22 px indent + 1 px vertical guide line,
     16 px animated Bot Face, role name, compact status pill).
   - Threads without delegated bots remain clean single rows; unconfigured projects show one quiet
     `Set up team >` prompt.

Idempotent; supports --dry-run.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

SECTION_IDS = (
    "crew-sidebar-redesign",
    "crew-home-team",
    "crew-thread-chief-of-staff",
    "crew-project-setup",
    "crew-settings",
)

FORBIDDEN_JARGON = (
    "max_depth",
    "BotDrainScheduler",
    "ProjectCrewStore",
    "sandbox-exec",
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


def rep_all_expected(src, old, new, expected_count):
    if old not in src and new in src:
        return src, 0
    actual = src.count(old)
    assert actual == expected_count, ("mismatch", old[:90], actual, expected_count)
    return src.replace(old, new), actual


def insert_after_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:90], src.count(anchor))
    return src.replace(anchor, anchor + block, 1), 1


def insert_before_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:90], src.count(anchor))
    return src.replace(anchor, block + anchor, 1), 1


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


def check_html_file(label, inp, out, check_sids):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert "/Users/" not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    for sid in check_sids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
        assert "p597-subgrp" not in sec_html, (label, sid, "legacy Bots/Threads subgroup still present")
        assert "p597-botrow" not in sec_html, (label, sid, "legacy standalone botrow still present")
        for term in FORBIDDEN_JARGON:
            assert term not in sec_html, (label, sid, "forbidden internal jargon", term)
    b_in = bal(inp)
    b_out = bal(out)
    assert b_out == b_in, (label, "HTML balance shifted", b_in, b_out)
    syms = set(re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', out))
    uses = set(re.findall(r'<use\b[^>]*\bhref="#([^"]+)"', out))
    missing = uses - syms
    assert not missing, f"{label}: missing SVG symbols: {sorted(missing)}"
    return len(all_ids), byte_len


# ---------------------------------------------------------------------------
# 1. Scoped .p598-* CSS (Settings + Nested-Thread Sidebar)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 598: Crew Settings & Nested-Thread Sidebar */"
CSS_ANCHOR = ".p597-chips{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}\n</style>"
CSS_BLOCK = (
    ".p597-chips{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}\n"
    f"{CSS_MARKER}\n"
    ".app{--p598-scope-bg:#f6f6f6;--p598-badge-bg:rgba(0,0,0,.045);--p598-badge-bd:rgba(0,0,0,.09)}\n"
    '.app[data-th="dark"]{--p598-scope-bg:#000000;--p598-badge-bg:rgba(255,255,255,.06);--p598-badge-bd:rgba(255,255,255,.14)}\n'
    '.app[data-th="dim"]{--p598-scope-bg:#101010;--p598-badge-bg:rgba(255,255,255,.05);--p598-badge-bd:rgba(255,255,255,.14)}\n'
    ".p597-face.sz-16{width:16px;height:16px}\n"
    ".p598-sproj{display:flex;align-items:center;gap:6px;height:26px;padding:0 6px;margin-top:8px;font-size:11.5px;font-weight:600;color:var(--t1);flex:none;min-width:0}\n"
    ".p598-sproj .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}\n"
    ".p598-proj-add{width:18px;height:18px;border-radius:4px;display:inline-grid;place-items:center;color:var(--t3);flex:none}\n"
    ".p598-th-row{height:27px;padding:0 6px;border-radius:6px;display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--t2);flex:none;min-width:0}\n"
    ".p598-th-row.single{padding-left:24px}\n"
    ".p598-th-row.on{background:var(--sel);color:var(--t1);font-weight:500}\n"
    ".p598-th-row .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p598-th-row .tm{font-size:11px;color:var(--t3);font-family:var(--mono);font-variant-ligatures:none;flex:none}\n"
    ".p598-chv{width:12px;height:12px;color:var(--t3);flex:none}\n"
    ".p598-nbots{position:relative;display:flex;flex-direction:column;gap:1px;padding-left:22px;margin:1px 0 3px;flex:none}\n"
    '.p598-nbots::before{content:"";position:absolute;left:12px;top:2px;bottom:2px;width:1px;background:var(--line2)}\n'
    ".p598-nbot{height:25px;padding:0 6px 0 7px;border-radius:6px;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t2);flex:none;min-width:0}\n"
    ".p598-nbot.on{background:var(--sel);color:var(--t1);font-weight:500}\n"
    ".p598-nbot .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p598-nbot-pill{font-size:10px;line-height:1;padding:3px 6px;border-radius:999px;background:var(--p597-pill-bg);border:1px solid var(--p597-pill-bd);color:var(--t1);white-space:nowrap;flex:none}\n"
    ".p598-nbot-pill.muted{color:var(--t3);background:var(--raise);border-color:var(--line)}\n"
    ".p598-nbot-pill.warn{background:var(--amber-bg);border-color:var(--amber-line);color:var(--amber-text)}\n"
    ".app.uni.has-side.p598-win{height:auto;min-height:700px}\n"
    ".p598-win .p597-side{height:auto}\n"
    ".p598-shell{display:grid;grid-template-columns:168px minmax(0,1fr);flex:1;min-height:0}\n"
    ".p598-spane{background:var(--main);padding:24px 32px;max-width:none;width:100%;display:flex;flex-direction:column;gap:16px;min-width:0}\n"
    ".p598-hd{display:flex;flex-direction:column;gap:4px;min-width:0}\n"
    ".p598-hd h3{margin:0;font-size:19px;font-weight:600;letter-spacing:-.015em;color:var(--t1)}\n"
    ".p598-hd p{margin:0;font-size:12.5px;color:var(--t3)}\n"
    ".p598-scope{display:flex;align-items:center;gap:10px;padding:9px 12px;border-radius:10px;background:var(--p598-scope-bg);border:1px solid var(--line);font-size:12.5px;color:var(--t2);flex-wrap:wrap}\n"
    ".p598-scope-pick{height:26px;font-weight:500;background:var(--main)}\n"
    ".p598-scope-badge{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 8px;border-radius:999px;background:var(--p598-badge-bg);border:1px solid var(--p598-badge-bd);font-size:11px;font-weight:500;color:var(--t1);white-space:nowrap}\n"
    ".p598-scope-note{margin-left:auto;font-size:11.5px;color:var(--t3)}\n"
    ".p598-srows{border-top:1px solid var(--line);display:flex;flex-direction:column}\n"
    ".p598-srow{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid var(--line);font-size:13px;color:var(--t1);min-width:0}\n"
    ".p598-srow b{font-weight:500;color:var(--t1);display:block}\n"
    ".p598-srow small{display:block;font-size:11.5px;color:var(--t3);margin-top:1px}\n"
    ".p598-tgl-wrap{display:inline-flex;align-items:center;gap:8px;flex:none}\n"
    ".p598-tgl-lbl{font-size:12px;font-weight:500;color:var(--t2)}\n"
    ".p598-blk{display:flex;flex-direction:column;gap:8px;min-width:0}\n"
    ".p598-blk-hd{display:flex;align-items:baseline;justify-content:space-between;gap:12px;min-width:0}\n"
    ".p598-blk-hd b{font-size:13.5px;font-weight:600;color:var(--t1)}\n"
    ".p598-blk-hd small{font-size:11.5px;color:var(--t3);margin-left:8px;font-weight:400}\n"
    ".p598-link{display:inline-flex;align-items:center;gap:4px;font-size:12px;font-weight:500;color:var(--t2);white-space:nowrap;cursor:pointer}\n"
    ".p598-rtbl{border:1px solid var(--line2);border-radius:11px;overflow:hidden;background:var(--main)}\n"
    ".p598-rhd,.p598-rrow{display:grid;grid-template-columns:minmax(150px,1.25fr) 104px 104px 86px 104px 56px;align-items:center;gap:8px;padding:8px 12px}\n"
    ".p598-rhd{background:var(--bg);border-bottom:1px solid var(--line);font-size:11px;font-weight:500;color:var(--t3);padding-block:7px}\n"
    ".p598-rrow{border-top:1px solid var(--line);font-size:12.5px;color:var(--t2)}\n"
    ".p598-rrow:nth-child(2){border-top:0}\n"
    ".p598-rwho{display:flex;align-items:center;gap:8px;min-width:0}\n"
    ".p598-rname{display:inline-flex;align-items:center;gap:6px;padding:2px 6px;border-radius:6px;border:1px solid transparent;font-weight:500;color:var(--t1);min-width:0;white-space:nowrap}\n"
    ".p598-rname:hover{background:var(--raise);border-color:var(--line)}\n"
    ".p598-muted{font-size:11.5px;color:var(--t3);white-space:nowrap}\n"
    ".p598-plist{border:1px solid var(--line2);border-radius:11px;overflow:hidden;background:var(--main)}\n"
    ".p598-prow{display:flex;align-items:center;gap:12px;padding:10px 14px;border-top:1px solid var(--line);min-width:0}\n"
    ".p598-prow:first-child{border-top:0}\n"
    ".p598-pinfo{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}\n"
    ".p598-pnm{font-family:var(--mono);font-variant-ligatures:none;font-size:12.5px;font-weight:600;color:var(--t1)}\n"
    ".p598-psub{font-size:12px;color:var(--t3)}\n"
    ".p598-amber-pill{display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:999px;background:var(--amber-bg);border:1px solid var(--amber-line);color:var(--amber-text);font-size:11px;font-weight:500;white-space:nowrap;width:fit-content}\n"
    ".p598-alink{text-decoration:none}\n"
    ".p598-advbox{border:1px solid var(--line);border-radius:11px;background:var(--bg);overflow:hidden;margin-top:2px}\n"
    ".p598-advhd{display:flex;align-items:center;gap:7px;padding:9px 14px;font-size:12px;font-weight:500;color:var(--t2);cursor:pointer;list-style:none}\n"
    ".p598-advhd::-webkit-details-marker{display:none}\n"
    ".p598-advbox[open] .p598-advhd{border-bottom:1px solid var(--line)}\n"
    ".p598-advbody{padding:0 14px;display:flex;flex-direction:column;background:var(--main)}\n"
    ".p598-advbody .p598-srow:last-child{border-bottom:0}\n"
    ".p598-turns{font-family:var(--mono);font-variant-ligatures:none}\n"
    ".p598-safety-badge{display:inline-flex;align-items:center;gap:5px;height:24px;padding:0 9px;border-radius:999px;background:var(--p598-badge-bg);border:1px solid var(--p598-badge-bd);font-size:11.5px;font-weight:500;color:var(--t2);white-space:nowrap}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 2. Bot Faces & Updated Nested-Thread Sidebar Helper
# ---------------------------------------------------------------------------

EYES_BY_ROLE = {
    "chief": '<g class="p597-eyes"><rect x="24.2" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/><rect x="35.4" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/></g>',
    "build": '<g class="p597-eyes"><rect x="23" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/><rect x="36.2" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/></g>',
    "review": '<g class="p597-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "research": '<g class="p597-eyes"><rect x="23.8" y="27.2" width="4.5" height="9.6" rx="2.25" fill="#ffffff"/><rect x="35.7" y="28.6" width="4.5" height="7.6" rx="2.25" fill="#ffffff"/></g>',
}


def bot_face(role, size_cls):
    return (
        f'<svg class="p597-face {size_cls}" viewBox="0 0 64 64" aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )


def titlebar_html():
    return (
        '<div class="tb">'
        '<div class="lights"><i></i><i></i><i></i></div>'
        '<span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
        '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
        '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</div>'
    )


def legacy_p597_sidebar_html(
    crew_active=True,
    thread_active=False,
    hover_bot=False,
    unconfigured=False,
    proj_name="orbyn-engineering",
):
    crew_cls = "p582-nav on" if crew_active else "p582-nav"
    th1_cls = "p597-th-row on" if thread_active else "p597-th-row"
    if unconfigured:
        bots_block = (
            '<div class="p597-subgrp"><span>Bots</span><span class="p597-subadd" aria-label="Add bot"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
            f'<div class="p597-setup-row">{bot_face("chief", "sz-18")}<span style="font-weight:500">Set up team</span><svg class="ic sm" style="margin-left:auto" aria-hidden="true"><use href="#i-right"/></svg></div>'
        )
        threads_block = (
            '<div class="p597-subgrp"><span>Threads</span></div>'
            '<div class="p597-th-row"><span class="nm">Calendar feed token</span><span class="tm">3h</span></div>'
            '<div class="p597-th-row"><span class="nm">Sync state model</span><span class="tm">1d</span></div>'
        )
    else:
        b_row_cls = "p597-botrow on p597-anim-working" if hover_bot else "p597-botrow p597-anim-working"
        b_right = (
            '<span class="p597-bacts"><span class="p597-bact">Session</span><span class="p597-bact">Chat</span></span>'
            if hover_bot
            else '<span class="p597-btag">Building</span>'
        )
        bots_block = (
            '<div class="p597-subgrp"><span>Bots</span><span class="p597-subadd" aria-label="Add bot"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
            f'<div class="p597-botrow p597-anim-thinking">{bot_face("chief", "sz-18")}<span class="nm">Chief of Staff</span><span class="p597-sdot chief" title="Planning"></span></div>'
            f'<div class="{b_row_cls}">{bot_face("build", "sz-18")}<span class="nm">Builder</span>{b_right}</div>'
            f'<div class="p597-botrow p597-anim-idle">{bot_face("review", "sz-18")}<span class="nm">Reviewer</span><span class="p597-sdot muted" title="Idle"></span></div>'
            f'<div class="p597-botrow p597-anim-idle">{bot_face("research", "sz-18")}<span class="nm">Researcher</span><span class="p597-sdot muted" title="Idle"></span></div>'
        )
        threads_block = (
            '<div class="p597-subgrp"><span>Threads</span></div>'
            f'<div class="{th1_cls}"><span class="nm">Fix login redirect</span><span class="p582-dot ink" title="Running"></span></div>'
            '<div class="p597-th-row"><span class="nm">Project icon picker</span><span class="tm">14m</span></div>'
        )

    return (
        '<aside class="side p597-side" aria-label="Workspace sidebar">'
        '<div class="p582-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
        f'<div class="{crew_cls}"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
        f'<div class="p597-sproj"><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg><span class="nm">{proj_name}</span></div>'
        + bots_block
        + threads_block +
        '<div class="p597-sproj" style="margin-top:6px"><svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg><span class="nm">orbyn-compute</span></div>'
        '<div class="p597-sfoot">'
        '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
        '</div>'
        '</aside>'
    )


def crew_sidebar_v2(
    crew_active=False,
    settings_active=False,
    thread_active=False,
    selected_bot=None,
    unconfigured=False,
    proj_name="orbyn-engineering",
):
    crew_cls = "p582-nav on" if crew_active else "p582-nav"
    settings_cls = "p582-nav on" if settings_active else "p582-nav"
    th1_cls = "p598-th-row on" if (thread_active and not selected_bot) else "p598-th-row"
    b1_cls = "p598-nbot p597-anim-working on" if selected_bot == "build" else "p598-nbot p597-anim-working"

    if unconfigured:
        project_body = (
            f'<div class="p598-th-row single">{bot_face("chief", "sz-16")}<span class="nm">Calendar feed token</span><span class="tm">3h</span></div>'
            f'<div class="p598-th-row single">{bot_face("chief", "sz-16")}<span class="nm">Sync state model</span><span class="tm">1d</span></div>'
            f'<div class="p597-setup-row" style="margin:4px 0 2px 6px">{bot_face("chief", "sz-16")}<span style="font-weight:500">Set up team</span><svg class="ic sm" style="margin-left:auto" aria-hidden="true"><use href="#i-right"/></svg></div>'
        )
    else:
        project_body = (
            f'<div class="{th1_cls}">'
            '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-down"/></svg>'
            f'{bot_face("chief", "sz-16")}'
            '<span class="nm">Fix login redirect</span>'
            '<span class="p582-dot ink" title="Running"></span>'
            '</div>'
            '<div class="p598-nbots">'
            f'<div class="{b1_cls}">{bot_face("build", "sz-16")}<span class="nm">Builder</span><span class="p598-nbot-pill">Building</span></div>'
            f'<div class="p598-nbot p597-anim-idle">{bot_face("review", "sz-16")}<span class="nm">Reviewer</span><span class="p598-nbot-pill muted">Queued</span></div>'
            '</div>'
            f'<div class="p598-th-row">'
            '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-right"/></svg>'
            f'{bot_face("chief", "sz-16")}'
            '<span class="nm">Project icon picker</span>'
            '<span class="tm">14m</span>'
            '</div>'
        )

    return (
        '<aside class="side p597-side" aria-label="Workspace sidebar">'
        '<div class="p582-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
        f'<div class="{crew_cls}"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
        f'<div class="p598-sproj"><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg><span class="nm">{proj_name}</span><span class="p598-proj-add" aria-label="New thread in {proj_name}"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
        + project_body +
        '<div class="p598-sproj" style="margin-top:6px"><svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg><span class="nm">orbyn-compute</span></div>'
        '<div class="p597-sfoot">'
        '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
        f'<div class="{settings_cls}"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
        '</div>'
        '</aside>'
    )


# ---------------------------------------------------------------------------
# 3. Updated #crew-sidebar-redesign Section (replaces Pass 597's Bots section)
# ---------------------------------------------------------------------------

OLD_SEC_2_SIDEBAR = (
    '<section id="crew-sidebar-redesign">'
    '<h2>Crew · Redesigned sidebar with project bots &amp; Chief of Staff threads <span class="sbb-label">Planned</span></h2>'
    '<p>224 px left rail across three states: Compute-style 32 px borderless 9 px-radius Quick jump ⌘K pill, primary '
    'New thread (Chief of Staff), calm 28 px workspace nav (Crew, Pull requests, Issues, Usage, Skills), per-project Bots '
    'sub-group with 18 px geometric Bot Faces + live status, clean Chief-of-Staff Threads sub-group (zero sub-worker spam), '
    'and pinned Engines 1 + Settings footer.</p>'
    '<div class="stage"><div class="app p582-stage p597-stage">'
    '<div class="p597-split-3">'

    '<div class="tcol">'
    '<div class="cap">1. Expanded project · live Bots + Threads</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + legacy_p597_sidebar_html(crew_active=True, thread_active=False, hover_bot=False, unconfigured=False, proj_name="orbyn-engineering") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">Live roster</b>'
    '<span class="p597-sb-note">18 px Bot Faces live under Bots (+) while normal Threads stay Chief-of-Staff only.</span>'
    '</div></div></div></div>'

    '<div class="tcol">'
    '<div class="cap">2. Hover/active Bot row · Session / Chat</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + legacy_p597_sidebar_html(crew_active=False, thread_active=False, hover_bot=True, unconfigured=False, proj_name="orbyn-engineering") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">Quick actions</b>'
    '<span class="p597-sb-note">Hovering or selecting a bot reveals Session or direct Chat without leaving the rail.</span>'
    '</div></div></div></div>'

    '<div class="tcol">'
    '<div class="cap">3. Unconfigured project · quiet Set up team</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + legacy_p597_sidebar_html(crew_active=False, thread_active=False, hover_bot=False, unconfigured=True, proj_name="orbyn-planner") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">First-run setup</b>'
    '<span class="p597-sb-note">Projects without a team show one calm Set up team prompt under Bots.</span>'
    '</div></div></div></div>'

    '</div>'
    '</div></div></section>'
)

NEW_SEC_2_SIDEBAR = (
    '<section id="crew-sidebar-redesign">'
    '<h2>Crew · Redesigned sidebar with project bots &amp; Chief of Staff threads <span class="sbb-label">Planned</span></h2>'
    '<p>224 px left rail across three states: every normal thread is a Chief of Staff (16 px Bot Face + disclosure chevron '
    'when bots are delegated), with no separate Bots section or standalone Chief of Staff row. Delegated bots nest directly '
    'under their parent thread (22 px indent + 1 px vertical guide line, 16 px animated Bot Face, role name, status pill); '
    'threads without delegated bots stay clean single rows; unconfigured projects show one quiet Set up team › prompt. '
    'The persistent per-project bot roster lives in Crew → Team and Settings → Crew.</p>'
    '<div class="stage"><div class="app p582-stage p597-stage">'
    '<div class="p597-split-3">'

    '<div class="tcol">'
    '<div class="cap">1. Expanded Chief-of-Staff thread · nested bots</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + crew_sidebar_v2(crew_active=False, thread_active=True, selected_bot=None, unconfigured=False, proj_name="orbyn-engineering") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">Threads are Chief of Staff</b>'
    '<span class="p597-sb-note">Delegated bots nest directly under their parent thread with a 1 px guide line; collapsed threads stay one compact row.</span>'
    '</div></div></div></div>'

    '<div class="tcol">'
    '<div class="cap">2. Selected nested bot · focuses session</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + crew_sidebar_v2(crew_active=False, thread_active=False, selected_bot="build", unconfigured=False, proj_name="orbyn-engineering") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">Focus a delegated bot</b>'
    '<span class="p597-sb-note">Clicking Builder highlights the nested row and focuses its live session drawer inside that thread.</span>'
    '</div></div></div></div>'

    '<div class="tcol">'
    '<div class="cap">3. Unconfigured project · quiet Set up team ›</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + crew_sidebar_v2(crew_active=False, thread_active=False, selected_bot=None, unconfigured=True, proj_name="orbyn-planner") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">Clean first-run rail</b>'
    '<span class="p597-sb-note">Threads without delegated bots stay single rows alongside one quiet Set up team › prompt.</span>'
    '</div></div></div></div>'

    '</div>'
    '</div></div></section>'
)

OLD_SIDEBAR_CREW_ACTIVE = legacy_p597_sidebar_html(crew_active=True, thread_active=False)
NEW_SIDEBAR_CREW_ACTIVE = crew_sidebar_v2(crew_active=True)

OLD_SIDEBAR_THREAD_ACTIVE = legacy_p597_sidebar_html(crew_active=False, thread_active=True)
NEW_SIDEBAR_THREAD_ACTIVE = crew_sidebar_v2(selected_bot="build")


# ---------------------------------------------------------------------------
# 4. Calm Settings Secondary Nav + Crew Settings Frame (#crew-settings)
# ---------------------------------------------------------------------------

def settings_nav_html():
    return (
        '<aside class="p596-srail" aria-label="Calm settings categories">'
        '<div class="p596-sgrp">Basics</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg>General</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-sun"/></svg>Appearance</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg>Providers</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Chat</div>'
        '<div class="p596-sgrp">Workspace</div>'
        '<div class="p596-snav on"><svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>Projects</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg>Browser</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Source control</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg>Tools and connectors</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-keyboard"/></svg>Keybindings</div>'
        '<div class="p596-snav adv"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg>Advanced</div>'
        '</aside>'
    )


def role_row_html(role, name, provider, model, effort, isolated_html, enabled=True):
    tgl_cls = "tgl on" if enabled else "tgl"
    return (
        '<div class="p598-rrow">'
        f'<div class="p598-rwho"><div class="p597-halo {role} sz-28">{bot_face(role, "sz-24")}</div>'
        f'<span class="p598-rname" title="Editable role name"><i class="p597-sdot {role}" aria-hidden="true"></i><span>{name}</span></span></div>'
        f'<span class="p597-sel">{provider}<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
        f'<span class="p597-sel">{model}<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
        f'<span class="p597-sel">{effort}<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
        f'<div>{isolated_html}</div>'
        f'<div><span class="{tgl_cls}" role="switch" aria-checked="{"true" if enabled else "false"}" aria-label="Enable {name}"></span></div>'
        '</div>'
    )


TOC_ANCHOR = '<a href="#crew-project-setup">Crew · Per-project setup &amp; Chief of Staff proposal</a>'
TOC_MARKER = '<a href="#crew-settings">'
TOC_LINK = '<a href="#crew-settings">Settings · Crew (Global defaults &amp; per-project teams)</a>'

SEC_ANCHOR = '<section id="shell-sidebar-dragging">'
SEC_MARKER = '<section id="crew-settings">'

SEC_CREW_SETTINGS = (
    '<section id="crew-settings">'
    '<h2>Settings · Crew (Global defaults &amp; per-project teams) <span class="sbb-label">Planned</span></h2>'
    '<p>Full-width fluid Crew Settings (padding: 24px 32px; max-width: none) matching Pass 596 Calm Settings UX '
    '(Basics, Workspace with Crew active, collapsed ▸ Advanced, zero Settings × close button) and Pass 597 '
    'Bot Faces: clear Global defaults vs per-project override scope bar, calm plain-English Basics rows, '
    '4-row Default team template with 24 px Bot Faces and worktree isolation toggles, scannable Per-project teams '
    'list linking to #crew-project-setup, and a quiet collapsible &lt;AdvancedGroup&gt; disclosure for concurrency, '
    'turn limits, worktree cleanup, and delegation depth.</p>'
    '<div class="stage"><div class="app uni has-side p598-win">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
    + crew_sidebar_v2(settings_active=True) +
    '<main class="p597-wmain">'
    '<div class="p598-shell">'
    + settings_nav_html() +
    '<div class="p598-spane">'

    '<div class="p585-crumbs"><span>Settings</span><span>/</span><span>Workspace</span><span>/</span><span style="color:var(--t1)">Crew</span></div>'
    '<div class="p598-hd">'
    '<h3>Crew</h3>'
    '<p>Set default team roles and behavior for new threads, or customize individual projects.</p>'
    '</div>'

    '<div class="p598-scope" role="region" aria-label="Settings scope">'
    '<span>Applying settings for</span>'
    '<span class="p597-sel p598-scope-pick" role="button" aria-haspopup="menu">All projects<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p598-scope-badge">Global defaults</span>'
    '<span class="p598-scope-note">Choose a specific project to edit a per-project override</span>'
    '</div>'

    '<div class="p598-srows">'
    '<div class="p598-srow">'
    '<div><b>Default new thread mode</b><small>Start every new thread with your project team, or chat with a single model.</small></div>'
    '<div class="p597-tseg" role="tablist" aria-label="Default new thread mode"><span class="on" role="tab" aria-selected="true">Chief of Staff (Team)</span><span role="tab" aria-selected="false">Solo</span></div>'
    '</div>'
    '<div class="p598-srow">'
    '<div><b>Auto-setup new projects</b><small>Let Chief of Staff detect installed providers and propose a team when a project isn\'t set up yet.</small></div>'
    '<span class="p598-tgl-wrap"><span class="p598-tgl-lbl">On</span><span class="tgl on" role="switch" aria-checked="true" aria-label="Auto-setup new projects"></span></span>'
    '</div>'
    '<div class="p598-srow">'
    '<div><b>Bot face animations</b><small>Always respects your system Reduced Motion setting.</small></div>'
    '<div class="p597-tseg" role="tablist" aria-label="Bot face animations"><span class="on" role="tab" aria-selected="true">Subtle</span><span role="tab" aria-selected="false">Expressive</span><span role="tab" aria-selected="false">Off</span></div>'
    '</div>'
    '</div>'

    '<div class="p598-blk">'
    '<div class="p598-blk-hd">'
    '<div><b>Default team template</b><small>Applies to projects using global defaults</small></div>'
    '<span class="p598-link" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add custom role</span>'
    '</div>'
    '<div class="p598-rtbl">'
    '<div class="p598-rhd"><span>Role</span><span>Provider</span><span>Model</span><span>Effort</span><span>Isolated worktree</span><span>Enabled</span></div>'
    + role_row_html("chief", "Chief of Staff", "Claude SDK", "Sonnet 4.6", "Medium", '<span class="p598-muted">Read-only</span>', True)
    + role_row_html("build", "Builder", "Codex", "GPT-5.4", "High", '<span class="tgl on" role="switch" aria-checked="true" aria-label="Isolated worktree for Builder"></span>', True)
    + role_row_html("review", "Reviewer", "Claude SDK", "Opus 4.6", "High", '<span class="p598-muted">Read-only</span>', True)
    + role_row_html("research", "Researcher", "OpenCode", "Gemini 2.5", "Low", '<span class="p598-muted">Read-only</span>', True) +
    '</div>'
    '</div>'

    '<div class="p598-blk">'
    '<div class="p598-blk-hd"><div><b>Per-project teams</b><small>Global defaults vs per-project overrides</small></div></div>'
    '<div class="p598-plist">'
    '<div class="p598-prow">'
    '<div class="p598-pinfo"><span class="p598-pnm">orbyn-engineering</span><span class="p598-psub">Custom team · 4 bots · Isolated</span></div>'
    '<a class="p591-ghost p598-alink" href="#crew-project-setup">Edit team</a>'
    '</div>'
    '<div class="p598-prow">'
    '<div class="p598-pinfo"><span class="p598-pnm">orbyn-compute</span><span class="p598-psub">Using global defaults · 4 bots</span></div>'
    '<span class="p591-ghost" role="button">Customize</span>'
    '</div>'
    '<div class="p598-prow">'
    '<div class="p598-pinfo"><span class="p598-pnm">orbyn-planner</span><span class="p598-amber-pill">Not set up yet</span></div>'
    '<span class="p591-btn" role="button">Set up with Chief of Staff</span>'
    '</div>'
    '</div>'
    '</div>'

    '<details open class="p598-advbox">'
    '<summary class="p598-advhd"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg><span>Advanced · Concurrency, turn limits, worktree cleanup, and delegation depth</span></summary>'
    '<div class="p598-advbody">'
    '<div class="p598-srow">'
    '<div><b>Max parallel bots</b><small>How many bots can work at the same time in one repository.</small></div>'
    '<div class="p597-step"><span>−</span><b>3</b><span>+</span></div>'
    '</div>'
    '<div class="p598-srow">'
    '<div><b>Turn limit per task</b><small>Pause and ask you before a bot runs past this limit.</small></div>'
    '<span class="p597-sel p598-turns">24 turns<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '</div>'
    '<div class="p598-srow">'
    '<div><b>Clean up bot worktrees</b><small>Remove temporary worktree folders automatically after work finishes.</small></div>'
    '<span class="p597-sel">When thread is archived<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '</div>'
    '<div class="p598-srow">'
    '<div><b>Sub-bot delegation</b><small>Workers finish their assigned slice and never spawn nested teams.</small></div>'
    '<span class="p598-safety-badge"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>1 level (Chief of Staff only)</span>'
    '</div>'
    '</div>'
    '</details>'

    '</div>'
    '</div>'
    '</main>'
    '</div>'
    '</div></div></section>'
)


def main():
    eng_in = open(ENG_PATH, encoding="utf-8").read()
    eng_out = eng_in
    changes = 0

    if CSS_MARKER not in eng_out:
        assert eng_out.count(CSS_ANCHOR) == 1, ("css anchor mismatch", eng_out.count(CSS_ANCHOR))
        eng_out = eng_out.replace(CSS_ANCHOR, CSS_BLOCK, 1)
        changes += 1

    eng_out, c = rep_all_expected(eng_out, OLD_SEC_2_SIDEBAR, NEW_SEC_2_SIDEBAR, 1)
    changes += c

    eng_out, c = rep_all_expected(eng_out, OLD_SIDEBAR_CREW_ACTIVE, NEW_SIDEBAR_CREW_ACTIVE, 2)
    changes += c

    eng_out, c = rep_all_expected(eng_out, OLD_SIDEBAR_THREAD_ACTIVE, NEW_SIDEBAR_THREAD_ACTIVE, 1)
    changes += c

    eng_out, c = insert_after_if_missing(eng_out, TOC_MARKER, TOC_ANCHOR, TOC_LINK)
    changes += c

    eng_out, c = insert_before_if_missing(eng_out, SEC_MARKER, SEC_ANCHOR, SEC_CREW_SETTINGS)
    changes += c

    cnt, byte_len = check_html_file(
        "engineer-designs.html",
        eng_in,
        eng_out,
        SECTION_IDS,
    )

    if DRY:
        print(
            f"[dry-run] pending changes: {changes}; "
            f"engineer: {cnt} sections / {byte_len:,} B"
        )
        return

    if eng_out != eng_in:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(eng_out)
    print(
        f"Applied {changes} changes; "
        f"engineer: {cnt} sections / {byte_len:,} B"
    )


if __name__ == "__main__":
    main()
