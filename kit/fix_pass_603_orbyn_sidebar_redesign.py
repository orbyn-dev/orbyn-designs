#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 603: Orbyn-native left sidebar redesign (#orbyn-sidebar-redesign) in artifacts/engineer-designs.html.

Adds a Planned frame `#orbyn-sidebar-redesign` (`Shell · Orbyn-native left sidebar redesign`)
right before `#crew-bot-faces` (plus matching TOC link) in `artifacts/engineer-designs.html`:
1. 232 px calm rail following `briefs/orbyn-house-rules.md`:
   - Top Action Row (single row, gap: 6px): 32 px borderless `Quick jump ⌘K` pill + 32x32 solid `+` (`New thread ⌘N`) button.
   - Primary Nav: `Crew` (live count pill `2`), `Pull requests`, `Issues`, and collapsible `▸ Workspace`
     (`Skills 50`, `Scheduled`, `Memory`, `Usage` — collapsed by default so Projects & Threads get ~65-70% height).
   - Projects & Chief-of-Staff Threads: quiet `Projects` header with `All | Active` micro-filter pill,
     quiet `Files` toggle icon, and `+` (`Add project`); threads stay nested under their project
     (zero orphaned `Failed 1` / `Running 1` status buckets).
   - Single-row 44 px bottom rail (`border-top: 1px solid var(--line)`): `Settings` left, `● Engines 2` pill right.
2. Top strip: 3 side-by-side 232 px sidebar state cards:
   - 1. Default calm rail (`Workspace` collapsed · 68% Projects)
   - 2. `Workspace` expanded (`Skills`, `Scheduled`, `Memory`, `Usage`)
   - 3. `Active` filter + inline `Files` toggle
3. Bottom full-app context card: 1200 px Orbyn Engineering window showing the 232 px left sidebar beside
   the Chief-of-Staff thread (`Fix login redirect`) + native `PanelHost` `[Builder x]` tab.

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


def insert_before_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:120], src.count(anchor))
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


def check_html_file(label, out, check_sids, require_zero_bal=True):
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
        if sid == "orbyn-sidebar-redesign":
            assert all(ord(ch) < 128 for ch in sec_html), (label, sid, "non-ASCII char in HTML")
    if require_zero_bal:
        b_out = bal(out)
        assert b_out == 0, (label, "HTML balance non-zero", b_out)
    syms = set(re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', out))
    uses = set(re.findall(r'<use\b[^>]*\bhref="#([^"]+)"', out))
    missing = uses - syms
    assert not missing, f"{label}: missing SVG symbols: {sorted(missing)}"

    all_dom_ids = set(re.findall(r'\bid="([^"]+)"', out))
    toc_m = TOC_RE.search(out)
    if toc_m:
        toc_body = toc_m.group(2)
        broken_toc = [
            m.group(1)
            for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', toc_body)
            if m.group(1) not in all_dom_ids
        ]
        assert not broken_toc, f"{label}: broken TOC links: {broken_toc[:20]}"
    out_no_toc = out[: toc_m.start()] + out[toc_m.end() :] if toc_m else out
    broken_prose = [
        m.group(1)
        for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', out_no_toc)
        if m.group(1) not in all_dom_ids
    ]
    assert not broken_prose, f"{label}: broken internal anchors in prose: {broken_prose[:20]}"
    return len(all_ids), byte_len


# ---------------------------------------------------------------------------
# Shared SVG / BotFace helpers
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


def chief_failed_face():
    return (
        '<span class="p603-chief-fail" title="Chief of Staff &middot; Failed">'
        + bot_face("chief", "sz-16")
        + '<i class="p603-fail-badge" aria-hidden="true"></i>'
        '</span>'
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


# ---------------------------------------------------------------------------
# 1. Scoped .p603-* CSS (Light / Dark / Dim parity)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 603: Orbyn-native left sidebar redesign */"
CSS_ANCHOR = ".p602-sibl-row.is-hover{background:var(--raise)}\n</style>"
CSS_BLOCK = (
    ".p602-sibl-row.is-hover{background:var(--raise)}\n"
    f"{CSS_MARKER}\n"
    ".app{--p603-seg-bg:rgba(0,0,0,.045);--p603-seg-on:#ffffff;--p603-seg-sh:0 1px 2px rgba(0,0,0,.06),0 0 0 1px rgba(0,0,0,.06)}\n"
    '.app[data-th="dark"]{--p603-seg-bg:rgba(255,255,255,.06);--p603-seg-on:#1f1f1f;--p603-seg-sh:0 0 0 1px rgba(255,255,255,.12)}\n'
    '.app[data-th="dim"]{--p603-seg-bg:rgba(255,255,255,.05);--p603-seg-on:#262626;--p603-seg-sh:0 0 0 1px rgba(255,255,255,.12)}\n'
    ".p603-stage{width:1200px;box-sizing:border-box;padding:20px;gap:16px;background:var(--bg)}\n"
    ".p603-split-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;align-items:stretch}\n"
    ".p603-sb-card{background:var(--main);border:1px solid var(--line2);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;min-width:0}\n"
    ".p603-sb-frame{display:grid;grid-template-columns:232px minmax(0,1fr);height:604px;min-height:0}\n"
    ".p603-sb-edge{background:var(--main);padding:14px 12px;display:flex;flex-direction:column;gap:8px;min-width:0}\n"
    ".p603-sb-edge b{font-size:12.5px;font-weight:600;color:var(--t1);line-height:1.3}\n"
    ".p603-sb-note{font-size:11.5px;color:var(--t3);line-height:1.45}\n"
    ".p603-side{width:232px;background:var(--bg);padding:12px 10px 0;display:flex;flex-direction:column;gap:1px;min-height:0;overflow:hidden;border-right:1px solid var(--line)}\n"
    ".app.uni.has-side .side.p603-side{padding-top:48px}\n"
    ".p603-toprow{display:flex;align-items:center;gap:6px;margin-bottom:8px;flex:none}\n"
    ".p603-qjump{flex:1;min-width:0;height:32px;border:0;border-radius:9px;background:var(--raise);padding:0 10px;display:flex;align-items:center;gap:7px;color:var(--t3);font-size:13px;white-space:nowrap}\n"
    ".p603-qjump kbd{margin-left:auto;border:0;background:transparent;padding:0;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t4)}\n"
    ".p603-new-btn{width:32px;height:32px;flex:none;border-radius:9px;background:var(--t1);color:var(--main);display:inline-grid;place-items:center}\n"
    ".p603-new-btn .ic{width:15px;height:15px;stroke-width:2}\n"
    ".p603-nav{height:28px;padding:0 8px;border-radius:6px;display:flex;align-items:center;gap:9px;color:var(--t2);font-size:13px;flex:none;white-space:nowrap}\n"
    ".p603-nav.on{background:var(--sel);color:var(--t1);font-weight:500}\n"
    ".p603-nav-pill{margin-left:auto;min-width:18px;height:17px;padding:0 5px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;font-weight:500;color:var(--t2);display:inline-flex;align-items:center;justify-content:center;flex:none}\n"
    ".p603-ws-btn{height:28px;padding:0 8px;border-radius:6px;display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12.5px;font-weight:500;flex:none;white-space:nowrap}\n"
    ".p603-ws-btn.open{color:var(--t2)}\n"
    ".p603-ws-list{display:flex;flex-direction:column;gap:1px;padding-left:14px;margin-bottom:2px;flex:none}\n"
    ".p603-ws-row{height:26px;padding:0 8px;border-radius:6px;display:flex;align-items:center;gap:8px;color:var(--t2);font-size:12.5px;flex:none;white-space:nowrap}\n"
    ".p603-ws-cnt{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3)}\n"
    ".p603-proj-hd{display:flex;align-items:center;gap:4px;height:26px;padding:0 2px 0 8px;margin-top:10px;margin-bottom:2px;flex:none}\n"
    ".p603-proj-lbl{font-size:11px;font-weight:600;color:var(--t3);letter-spacing:.01em}\n"
    ".p603-proj-ctrls{margin-left:auto;display:inline-flex;align-items:center;gap:3px;flex:none}\n"
    ".p603-seg{display:inline-flex;padding:2px;border-radius:6px;background:var(--p603-seg-bg);gap:1px;flex:none}\n"
    ".p603-seg span{height:17px;padding:0 6px;border-radius:4px;display:inline-flex;align-items:center;font-size:10.5px;font-weight:500;color:var(--t3);white-space:nowrap}\n"
    ".p603-seg span.on{background:var(--p603-seg-on);color:var(--t1);box-shadow:var(--p603-seg-sh)}\n"
    ".p603-hd-ic{width:20px;height:20px;border-radius:5px;display:inline-grid;place-items:center;color:var(--t3);flex:none}\n"
    ".p603-hd-ic.on{background:var(--sel);color:var(--t1)}\n"
    ".p603-hd-ic .ic{width:12.5px;height:12.5px}\n"
    ".p603-scroll{flex:1;min-height:0;display:flex;flex-direction:column;gap:1px;overflow:hidden}\n"
    ".p603-sproj{display:flex;align-items:center;gap:6px;height:26px;padding:0 4px 0 6px;margin-top:4px;font-size:11.5px;font-weight:600;color:var(--t1);flex:none;min-width:0}\n"
    ".p603-sproj:first-child{margin-top:0}\n"
    ".p603-sproj .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}\n"
    ".p603-pdot{width:6px;height:6px;border-radius:50%;flex:none}\n"
    ".p603-pcnt{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;font-weight:400;color:var(--t3);padding-right:4px;flex:none}\n"
    ".p603-padd{width:18px;height:18px;border-radius:4px;display:inline-grid;place-items:center;color:var(--t3);flex:none}\n"
    ".p603-chief-fail{position:relative;display:inline-grid;place-items:center;width:16px;height:16px;flex:none}\n"
    ".p603-fail-badge{position:absolute;right:-2px;bottom:-1px;width:6px;height:6px;border-radius:50%;background:var(--red);border:1.5px solid var(--bg)}\n"
    ".p603-foot{margin:auto -10px 0;padding:0 10px;height:44px;min-height:44px;border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:6px;flex:none;background:var(--bg)}\n"
    ".p603-foot-set{height:28px;padding:0 7px;border-radius:6px;display:inline-flex;align-items:center;gap:7px;font-size:12.5px;font-weight:500;color:var(--t2);white-space:nowrap;min-width:0}\n"
    ".p603-eng-pill{height:24px;padding:0 8px;border-radius:999px;background:var(--raise);border:1px solid var(--line);display:inline-flex;align-items:center;gap:5px;font-size:11.5px;font-weight:500;color:var(--t2);white-space:nowrap;flex:none}\n"
    ".p603-eng-dot{width:6px;height:6px;border-radius:50%;background:var(--c2);flex:none}\n"
    ".p603-eng-cnt{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;font-weight:600;color:var(--t1)}\n"
    ".p603-files-mini{margin-top:auto;border:1px solid var(--line);border-radius:9px;background:var(--bg);padding:8px 9px;display:flex;flex-direction:column;gap:3px;min-width:0}\n"
    ".p603-files-mhd{display:flex;align-items:center;gap:5px;font-size:10.5px;font-weight:600;color:var(--t2);padding-bottom:3px;border-bottom:1px solid var(--line);margin-bottom:2px}\n"
    ".p603-files-mrow{display:flex;align-items:center;gap:5px;font-size:11px;color:var(--t2);height:20px;min-width:0}\n"
    ".p603-files-mrow span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;flex:1}\n"
    ".p603-files-mrow b{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;font-weight:500;color:var(--amber-text);flex:none}\n"
    ".app.uni.has-side.p603-win{width:1200px;height:680px;box-sizing:border-box;background:var(--bg);border:1px solid var(--line2);border-radius:16px;overflow:hidden}\n"
    ".p603-tcol .p582-bar{padding:0 10px 0 16px;gap:8px}\n"
    ".p603-tcol .p582-bar h3{font-size:13.5px;flex:0 1 auto;min-width:0}\n"
    ".p603-tcol .p597-strip{gap:4px;margin-right:0}\n"
    ".p603-tcol .p597-sbot{padding:1px}\n"
    ".p603-rpanel{width:372px;background:var(--main);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 2. Orbyn-native 232 px Sidebar Builder
# ---------------------------------------------------------------------------

def orbyn_sidebar_html(
    workspace_open=False,
    active_only=False,
    files_active=False,
    selected_thread=True,
    selected_bot=None,
):
    ws_btn_cls = "p603-ws-btn open" if workspace_open else "p603-ws-btn"
    ws_chv = "i-down" if workspace_open else "i-right"
    ws_drawer = ""
    if workspace_open:
        ws_drawer = (
            '<div class="p603-ws-list">'
            '<div class="p603-ws-row"><svg class="ic sm" aria-hidden="true"><use href="#i-book"/></svg><span>Skills</span><span class="p603-ws-cnt">50</span></div>'
            '<div class="p603-ws-row"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg><span>Scheduled</span></div>'
            '<div class="p603-ws-row"><svg class="ic sm" aria-hidden="true"><use href="#i-brain"/></svg><span>Memory</span></div>'
            '<div class="p603-ws-row"><svg class="ic sm" aria-hidden="true"><use href="#i-chart"/></svg><span>Usage</span></div>'
            '</div>'
        )

    seg_all_cls = "" if active_only else "on"
    seg_act_cls = "on" if active_only else ""
    files_cls = "p603-hd-ic on" if files_active else "p603-hd-ic"

    th1_cls = "p598-th-row on" if (selected_thread and not selected_bot) else "p598-th-row"
    b1_cls = "p598-nbot p597-anim-working on" if selected_bot == "build" else "p598-nbot p597-anim-working"

    fix_login_block = (
        f'<div class="{th1_cls}">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-down"/></svg>'
        + bot_face("chief", "sz-16") +
        '<span class="nm">Fix login redirect</span>'
        '<span class="p582-dot ink" title="Running"></span>'
        '</div>'
        '<div class="p598-nbots">'
        f'<div class="{b1_cls}">{bot_face("build", "sz-16")}<span class="nm">Builder</span><span class="p598-nbot-pill">Building</span></div>'
        f'<div class="p598-nbot p597-anim-idle">{bot_face("review", "sz-16")}<span class="nm">Reviewer</span><span class="p598-nbot-pill muted">Queued</span></div>'
        '</div>'
    )

    failed_row = (
        '<div class="p598-th-row single">'
        + chief_failed_face() +
        '<span class="nm">Project security audit</span>'
        '<span class="p582-dot red" title="Failed" aria-label="Failed"></span>'
        '</div>'
    )

    idle_row = (
        '<div class="p598-th-row">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-right"/></svg>'
        + bot_face("chief", "sz-16") +
        '<span class="nm">Project icon picker</span>'
        '<span class="tm">14m</span>'
        '</div>'
    )

    if active_only:
        projects_body = (
            '<div class="p603-sproj">'
            '<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
            '<span class="p603-pdot" style="background:var(--c1)" aria-hidden="true"></span>'
            '<span class="nm">orbyn-engineering</span>'
            '<span class="p603-padd" aria-label="New thread in orbyn-engineering"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
            '</div>'
            + fix_login_block
            + failed_row +
            '<div class="p603-sproj">'
            '<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
            '<span class="p603-pdot" style="background:var(--c3)" aria-hidden="true"></span>'
            '<span class="nm">orbyn-planner</span>'
            '<span class="p603-pcnt">1</span>'
            '</div>'
            '<div class="p598-th-row single">'
            + bot_face("chief", "sz-16") +
            '<span class="nm">Calendar feed token</span>'
            '<span class="p582-dot amber" title="Needs you" aria-label="Needs you"></span>'
            '</div>'
        )
    elif workspace_open:
        projects_body = (
            '<div class="p603-sproj">'
            '<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
            '<span class="p603-pdot" style="background:var(--c1)" aria-hidden="true"></span>'
            '<span class="nm">orbyn-engineering</span>'
            '<span class="p603-padd" aria-label="New thread in orbyn-engineering"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
            '</div>'
            + fix_login_block
            + failed_row
            + idle_row +
            '<div class="p603-sproj">'
            '<svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg>'
            '<span class="p603-pdot" style="background:var(--c2)" aria-hidden="true"></span>'
            '<span class="nm">orbyn-compute</span>'
            '<span class="p603-pcnt">1</span>'
            '</div>'
        )
    else:
        projects_body = (
            '<div class="p603-sproj">'
            '<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
            '<span class="p603-pdot" style="background:var(--c1)" aria-hidden="true"></span>'
            '<span class="nm">orbyn-engineering</span>'
            '<span class="p603-padd" aria-label="New thread in orbyn-engineering"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
            '</div>'
            + fix_login_block
            + failed_row
            + idle_row +
            '<div class="p603-sproj">'
            '<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
            '<span class="p603-pdot" style="background:var(--c2)" aria-hidden="true"></span>'
            '<span class="nm">orbyn-compute</span>'
            '<span class="p603-padd" aria-label="New thread in orbyn-compute"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
            '</div>'
            '<div class="p598-th-row single">'
            + bot_face("chief", "sz-16") +
            '<span class="nm">Scion cache layers</span>'
            '<span class="tm">1h</span>'
            '</div>'
            '<div class="p603-sproj">'
            '<svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg>'
            '<span class="p603-pdot" style="background:var(--c3)" aria-hidden="true"></span>'
            '<span class="nm">orbyn-planner</span>'
            '<span class="p603-pcnt">3</span>'
            '</div>'
        )

    return (
        '<aside class="side p603-side" aria-label="Orbyn-native left sidebar">'
        '<div class="p603-toprow">'
        '<div class="p603-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span>Quick jump</span><kbd>&#8984;K</kbd></div>'
        '<span class="p603-new-btn" role="button" aria-label="New thread" title="New thread (&#8984;N)"><svg class="ic" aria-hidden="true"><use href="#i-plus"/></svg></span>'
        '</div>'
        '<div class="p603-nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg><span>Crew</span><span class="p603-nav-pill" title="2 items need you">2</span></div>'
        '<div class="p603-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg><span>Pull requests</span></div>'
        '<div class="p603-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg><span>Issues</span></div>'
        f'<div class="{ws_btn_cls}" role="button" aria-expanded="{"true" if workspace_open else "false"}">'
        f'<svg class="ic sm" aria-hidden="true"><use href="#{ws_chv}"/></svg><span>Workspace</span>'
        '</div>'
        + ws_drawer +
        '<div class="p603-proj-hd">'
        '<span class="p603-proj-lbl">Projects</span>'
        '<div class="p603-proj-ctrls">'
        '<div class="p603-seg" role="tablist" aria-label="Thread filter">'
        f'<span class="{seg_all_cls}" role="tab" aria-selected="{"false" if active_only else "true"}">All</span>'
        f'<span class="{seg_act_cls}" role="tab" aria-selected="{"true" if active_only else "false"}">Active</span>'
        '</div>'
        f'<span class="{files_cls}" role="button" aria-label="Toggle project files" title="Files"><svg class="ic sm" aria-hidden="true"><use href="#i-files"/></svg></span>'
        '<span class="p603-hd-ic" role="button" aria-label="Add project" title="Add project"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
        '</div>'
        '</div>'
        '<div class="p603-scroll">'
        + projects_body +
        '</div>'
        '<div class="p603-foot">'
        '<div class="p603-foot-set" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg><span>Settings</span></div>'
        '<div class="p603-eng-pill" role="button" title="Settings &rarr; Providers"><i class="p603-eng-dot" aria-hidden="true"></i><span>Engines</span><span class="p603-eng-cnt">2</span></div>'
        '</div>'
        '</aside>'
    )


# ---------------------------------------------------------------------------
# 3. TOC & Section HTML (strictly ASCII + HTML entities)
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#crew-bot-faces">Crew · Orbyn Bot Face avatar system</a>'
TOC_MARKER = '<a href="#orbyn-sidebar-redesign">'
TOC_LINK = '<a href="#orbyn-sidebar-redesign">Shell &middot; Orbyn-native left sidebar redesign</a>'

SEC_ANCHOR = '<section id="crew-bot-faces">'
SEC_MARKER = '<section id="orbyn-sidebar-redesign">'

CARD_1 = (
    '<div class="tcol">'
    '<div class="cap">1. Default calm rail (Workspace collapsed &middot; 68% Projects)</div>'
    '<div class="p603-sb-card"><div class="p603-sb-frame">'
    + orbyn_sidebar_html(workspace_open=False, active_only=False, files_active=False, selected_thread=True) +
    '<div class="p603-sb-edge">'
    '<b>68% Projects &amp; threads</b>'
    '<span class="p603-sb-note">Single-row <code>Quick jump &#8984;K</code> + solid <code>+</code> button frees an entire row.</span>'
    '<span class="p603-sb-note">Threads and inline failed/running dots stay anchored inside their project &mdash; never orphaned into status buckets.</span>'
    '<span class="p603-sb-note" style="margin-top:auto">Single <code>44px</code> footer keeps <code>Settings</code> and <code>&#9679; Engines 2</code> on one calm baseline.</span>'
    '</div>'
    '</div></div></div>'
)

CARD_2 = (
    '<div class="tcol">'
    '<div class="cap">2. Workspace expanded (Skills, Scheduled, Memory, Usage)</div>'
    '<div class="p603-sb-card"><div class="p603-sb-frame">'
    + orbyn_sidebar_html(workspace_open=True, active_only=False, files_active=False, selected_thread=True) +
    '<div class="p603-sb-edge">'
    '<b>Quiet secondary nav</b>'
    '<span class="p603-sb-note"><code>Skills 50</code>, <code>Scheduled</code>, <code>Memory</code>, and <code>Usage</code> tuck cleanly inside <code>&#9662; Workspace</code>.</span>'
    '<span class="p603-sb-note">Collapsed by default so primary workflows (<code>Crew</code>, <code>Pull requests</code>, <code>Issues</code>) and Projects take priority.</span>'
    '</div>'
    '</div></div></div>'
)

CARD_3 = (
    '<div class="tcol">'
    '<div class="cap">3. Active filter + inline Files toggle</div>'
    '<div class="p603-sb-card"><div class="p603-sb-frame">'
    + orbyn_sidebar_html(workspace_open=False, active_only=True, files_active=False, selected_thread=True) +
    '<div class="p603-sb-edge">'
    '<b>Repo-anchored Active filter</b>'
    '<span class="p603-sb-note"><code>Active</code> narrows to running, failed, or waiting threads directly beneath their Project header.</span>'
    '<div class="p603-files-mini">'
    '<div class="p603-files-mhd"><svg class="ic sm" style="width:11px;height:11px" aria-hidden="true"><use href="#i-files"/></svg><span>Inline Files mode</span></div>'
    '<div class="p603-files-mrow"><svg class="ic sm t3" style="width:11px;height:11px" aria-hidden="true"><use href="#i-down"/></svg><span>orbyn-engineering</span></div>'
    '<div class="p603-files-mrow" style="padding-left:10px"><svg class="ic sm t3" style="width:11px;height:11px" aria-hidden="true"><use href="#i-doc"/></svg><span>auth/redirect.ts</span><b>M</b></div>'
    '<div class="p603-files-mrow" style="padding-left:10px"><svg class="ic sm t3" style="width:11px;height:11px" aria-hidden="true"><use href="#i-folder"/></svg><span>web/sidebar</span></div>'
    '<span class="p603-sb-note" style="font-size:10.5px;margin-top:2px">Files icon opens repo files inline without a bulky mid-rail bar.</span>'
    '</div>'
    '</div>'
    '</div></div></div>'
)

FULL_CONTEXT_WIN = (
    '<div class="stage">'
    '<div class="app uni has-side p603-win">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:232px minmax(0,1fr) 372px">'
    + orbyn_sidebar_html(workspace_open=False, active_only=False, files_active=False, selected_thread=False, selected_bot="build") +

    '<div class="p597-tcol p600-tcol p603-tcol">'
    '<div class="p582-bar">'
    '<h3>Fix login redirect</h3>'
    '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>fix/login</span>'
    '<div class="p597-strip" role="group" aria-label="Active bots">'
    '<div class="p597-sbot" title="Chief of Staff &middot; Planning"><span class="p597-sbadge" aria-hidden="true"></span><div class="p597-halo chief sz-34 p597-anim-thinking">' + bot_face("chief", "sz-28") + '</div></div>'
    '<div class="p597-sbot on" title="Builder &middot; Building"><span class="p597-sbadge build" aria-hidden="true"></span><div class="p597-halo build sz-34 p597-anim-working">' + bot_face("build", "sz-28") + '</div></div>'
    '<div class="p597-sbot" title="Reviewer &middot; Queued"><span class="p597-sbadge review" aria-hidden="true"></span><div class="p597-halo review sz-34 p597-anim-idle">' + bot_face("review", "sz-28") + '</div></div>'
    '<div class="p597-sbot" title="Researcher &middot; Idle"><span class="p597-sbadge research" aria-hidden="true"></span><div class="p597-halo research sz-34 p597-anim-idle">' + bot_face("research", "sz-28") + '</div></div>'
    '</div>'
    '<div class="p582-acts" style="margin-left:0">'
    '<span class="p582-git"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="icb on" aria-label="Toggle right panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '<span class="icb" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '</div>'
    '</div>'

    '<div class="p597-tscroll">'
    '<div class="you">Fix the login redirect so users return to the page they came from, then verify edge cases.</div>'

    '<div class="p597-msg">'
    '<div class="p597-halo chief sz-28">' + bot_face("chief", "sz-24") + '</div>'
    '<div class="p597-msg-body">'
    '<div class="p597-msg-hd"><b>Chief of Staff</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px">Lead</span></div>'
    '<div class="p597-msg-txt">I assigned Builder to update <code>auth/redirect.ts</code> in an isolated worktree and queued Reviewer for the diff check.</div>'
    '</div>'
    '</div>'

    '<div class="p597-delcard">'
    '<div class="p597-delrow">'
    '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
    '<b>Builder</b><span>auth/redirect.ts</span>'
    '<span class="p596-pill">wt/fix-login</span>'
    '<span class="p597-fpill" style="margin-left:auto"><i class="p597-sdot build" aria-hidden="true"></i>Building</span>'
    '</div>'
    '<div class="p597-delrow">'
    '<div class="p597-halo review sz-28">' + bot_face("review", "sz-24") + '</div>'
    '<b>Reviewer</b><span>Diff review gate</span>'
    '<span class="p597-fpill idle" style="margin-left:auto"><i class="p597-sdot muted" aria-hidden="true"></i>Queued</span>'
    '</div>'
    '</div>'

    '<div class="p597-msg">'
    '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
    '<div class="p597-msg-body">'
    '<div class="p597-msg-hd"><b>Builder</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px"><i class="p597-sdot build" aria-hidden="true"></i>Building</span></div>'
    '<div class="p597-msg-txt">Validated internal <code>next</code> targets and updated 2 redirect tests. Running the suite now.</div>'
    '</div>'
    '</div>'
    '</div>'

    '<div class="p597-comp-wrap">'
    '<div class="p597-comp">'
    '<div class="p597-comp-tx">Ask anything, or @ a bot&hellip;</div>'
    '<div class="p597-comp-bar">'
    '<span class="icb" aria-label="Attach"><svg class="ic sm" aria-hidden="true"><use href="#i-clip"/></svg></span>'
    '<div class="p597-tseg" role="tablist" aria-label="Reply scope"><span class="on" role="tab" aria-selected="true">Team</span><span role="tab" aria-selected="false">Solo</span></div>'
    '<span class="pick">Sonnet 4.6<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg>Medium</span>'
    '<span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Full access</span>'
    '<span class="send" style="margin-left:auto" aria-label="Send"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
    '</div>'
    '</div>'
    '</div>'
    '</div>'

    '<aside class="p603-rpanel" aria-label="Right inspector panel">'
    '<div class="p601-rtabs" role="tablist" aria-label="Panel tabs">'
    '<span class="p601-rtab on" role="tab" tabindex="0" aria-selected="true">'
    + bot_face("build", "sz-14") +
    '<span>Builder</span>'
    '<span class="x" role="button" aria-label="Close Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '</span>'
    '<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false">'
    + bot_face("review", "sz-14") +
    '<span>Reviewer</span>'
    '</span>'
    '<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false">'
    '<span>Changes</span>'
    '</span>'
    '<span class="p601-rctrls">'
    '<span class="icb" role="button" aria-label="Open tab" title="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
    '<span class="p601-rsep" aria-hidden="true"></span>'
    '<span class="icb" role="button" aria-label="Panel menu" title="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '<span class="icb" role="button" aria-label="Expand panel" title="Maximize panel"><svg class="ic sm" aria-hidden="true"><use href="#i-max"/></svg></span>'
    '<span class="icb" role="button" aria-label="Close panel" title="Close panel"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '</span>'
    '</div>'

    '<div class="p601-subhd">'
    '<div class="p600-dhd-main">'
    '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
    '<b>Builder</b>'
    '<span class="p597-fpill"><i class="p597-sdot build" aria-hidden="true"></i>Building</span>'
    '</div>'
    '<div class="p600-dhd-acts">'
    '<span class="icb on" style="width:26px;height:26px" role="button" aria-label="Toggle session details" title="Info"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg></span>'
    '<span class="icb" style="width:26px;height:26px" role="button" aria-label="View diff" title="View diff"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg></span>'
    '<span class="icb" style="width:26px;height:26px;color:var(--red)" role="button" aria-label="Stop bot" title="Stop"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg></span>'
    '</div>'
    '</div>'

    '<div class="p601-dstrip" role="button" aria-expanded="false" aria-label="Session metadata">'
    '<span>Codex &middot; GPT-5.4 &middot; Isolated worktree</span>'
    '<svg class="ic sm" style="width:12px;height:12px;color:var(--t4);flex:none" aria-hidden="true"><use href="#i-right"/></svg>'
    '</div>'

    '<div class="p600-dbody" role="log" aria-label="Builder session transcript">'
    '<div class="p600-chat-user">'
    '<span class="p600-chat-role">You</span>'
    '<div class="p600-chat-txt">Check redirect edge cases and run unit tests</div>'
    '</div>'
    '<div class="p600-chat-bot">'
    '<span class="p600-chat-role">Builder</span>'
    '<div class="p600-chat-txt">Checking <code>//evil.com</code> and relative <code>./</code> paths in <code>auth/redirect.ts</code>.</div>'
    '</div>'
    '<div class="p600-tc"><svg class="ic sm t3" aria-hidden="true"><use href="#i-eye"/></svg><code>Read auth/redirect.ts</code></div>'
    '<div class="p600-tc"><svg class="ic sm t3" aria-hidden="true"><use href="#i-edit"/></svg><code>Edit auth/redirect.ts (+12 -4)</code></div>'
    '<div class="p600-tc"><span class="p597-spin-sm" aria-hidden="true"></span><code>Run npm test -- redirect</code></div>'
    '</div>'

    '<div class="p600-dcomp">'
    '<div class="p600-dcomp-inp">Message Builder&hellip;</div>'
    '<span class="p600-dcomp-send" role="button" aria-label="Send message to Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg></span>'
    '</div>'
    '</aside>'

    '</div>'
    '</div>'
    '</div>'
)

SEC_ORBYN_SIDEBAR = (
    '<section id="orbyn-sidebar-redesign">'
    '<h2>Shell &middot; Orbyn-native left sidebar redesign <span class="sbb-label">Planned</span></h2>'
    '<p>Orbyn-native <code>232 px</code> left rail following <code>orbyn-house-rules</code> across Light, Dark, and Dim: '
    'single-row <code>32 px</code> <code>Quick jump &#8984;K</code> pill + solid <code>32&times;32</code> <code>+</code> (<code>New thread &#8984;N</code>), '
    'max 3 primary nav items (<code>Crew 2</code>, <code>Pull requests</code>, <code>Issues</code>) plus a collapsed-by-default '
    '<code>&#9656; Workspace</code> disclosure (<code>Skills 50</code>, <code>Scheduled</code>, <code>Memory</code>, <code>Usage</code>) '
    'so <strong>Projects &amp; Chief-of-Staff Threads get ~65&ndash;70% of rail height</strong>, quiet Projects header '
    '(<code>All | Active</code> micro-pill, inline <code>Files</code> icon, <code>+</code>), threads kept cleanly inside their project '
    'with zero orphaned status buckets, and a single <code>44 px</code> footer (<code>Settings</code> left, <code>&#9679; Engines 2</code> right).</p>'
    '<div class="stage"><div class="app p582-stage p603-stage">'
    '<div class="p603-split-3">'
    + CARD_1
    + CARD_2
    + CARD_3 +
    '</div>'
    '</div></div>'
    + FULL_CONTEXT_WIN +
    '</section>'
)


def apply_pass(src):
    changes = 0
    if CSS_MARKER in src:
        assert src.count(CSS_MARKER) == 1, ("duplicate marker", CSS_MARKER)
    else:
        assert src.count(CSS_ANCHOR) == 1, ("anchor mismatch", CSS_ANCHOR[:120], src.count(CSS_ANCHOR))
        src = src.replace(CSS_ANCHOR, CSS_BLOCK, 1)
        changes += 1

    toc_m = TOC_RE.search(src)
    assert toc_m, 'missing <nav class="toc">'
    toc_open, toc_body, toc_close = toc_m.groups()
    new_toc_body, c = insert_before_if_missing(toc_body, TOC_MARKER, TOC_ANCHOR, TOC_LINK)
    if c:
        src = src[: toc_m.start()] + toc_open + new_toc_body + toc_close + src[toc_m.end() :]
        changes += c

    src, c = insert_before_if_missing(src, SEC_MARKER, SEC_ANCHOR, SEC_ORBYN_SIDEBAR)
    changes += c
    return src, changes


def main():
    with open(ENG_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out, changes = apply_pass(src)
    total_sids, byte_len = check_html_file(
        "engineer-designs.html",
        out,
        check_sids=["orbyn-sidebar-redesign", "crew-bot-faces", "crew-sidebar-redesign"],
        require_zero_bal=True,
    )

    if DRY:
        print(
            f"[dry-run] pending changes: {changes}; "
            f"sections: {total_sids}; bytes: {byte_len}"
        )
        return

    if changes:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(out)
    print(
        f"[apply] changes: {changes}; "
        f"sections: {total_sids}; bytes: {byte_len}"
    )


if __name__ == "__main__":
    main()
