#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 600: Reset app data (#settings-reset-app-data), Interactive BotSessionDrawer (#crew-thread-chief-of-staff), and Legacy 9-tab Crew Pruning.

1. Adds `#settings-reset-app-data` (`Settings · Maintenance — Reset app data`, status `Beta`)
   right after `#crew-settings` in `artifacts/engineer-designs.html` (+ matching TOC link).
2. Upgrades `#crew-thread-chief-of-staff` in `artifacts/engineer-designs.html` to reflect the
   signed-off interactive `BotSessionDrawer` (`feat/crew-interactive-bot-session` + `#3078`):
   - Far-right `360px` docked drawer slot (zero overlap between Chat and `Changes`; subtle scrim when `Changes` is open)
   - Compact `48px` header (`24px` Builder BotFace + `Builder` + `Building app` pill + `Info`, `View diff`, `Stop`, `×`)
   - Collapsible 1-line mono metadata strip (`Codex · GPT-5.4 · Isolated worktree`) + expanded/queued note
     (`Context: Not reported yet` / `Waiting to start`, zero fake progress bar)
   - Live scrollable `(thread, bot)` transcript + compact live tool calls + bottom direct composer (`Message Builder…` + `↑`)
3. Aggressively retires obsolete legacy 9-tab Crew frames (`Approvals | Trust | Background | Inbox | Review | Flow | Board | Map | Lanes`,
   11-column Flow spreadsheet, Board, Map, Lanes, Trust, Background) in `artifacts/engineer-designs.html` and
   `artifacts/crew-designs.html` (including matching TOC links, empty group headings, and adding `#crew-redesign-summary`
   to `artifacts/crew-designs.html` pointing to the 6 Beta Crew frames in `engineer-designs.html`).

Idempotent; supports --dry-run.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
CREW_PATH = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

TOC_RE = re.compile(r'(<nav\b[^>]*class="toc"[^>]*>)(.*?)(</nav>)', re.DOTALL)

# Obsolete legacy 9-tab Crew frames in engineer-designs.html (superseded by #crew-sidebar-redesign / #crew-home-team)
ENG_LEGACY_PRUNE_IDS = (
    "explorer-crew",
    "panel-launcher-crew",
    "comment-crew-menu",
)

# Valid non-legacy sections kept in crew-designs.html
CREW_KEEP_PREFIXES = (
    "proof-",
    "pagecheck-",
    "picker-",
    "classes-",
    "lessons-",
    "kc9-",
    "kc10-",
)
CREW_KEEP_EXACT = {
    "crew-redesign-summary",
    "tag-suggest",
    "tag-suggest-model",
    "tag-suggest-role",
    "tag-suggest-empty",
    "tag-suggest-unmapped",
    "tag-chip",
    "tag-chip-model",
    "tag-chip-role",
    "tag-multi",
    "tag-multi-sequenced",
    "tag-failed-notinstalled",
    "tag-failed-signedout",
    "tag-failed-offline",
    "tag-failed-reasons",
    "tag-narrow",
    "kc2-close-lead-confirm",
    "kc2-close-lead-confirm-many",
    "kc2-close-lead-confirm-none",
    "kc2-close-lead-progress",
    "kc2-close-lead-result",
    "kc2-close-lead-result-failed",
    "kc2-close-lead-confirm-narrow",
    "kc2-archive-lead-confirm",
}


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
    assert src.count(old) == 1, ("mismatch", old[:100], src.count(old))
    return src.replace(old, new), 1


def insert_after_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:100], src.count(anchor))
    return src.replace(anchor, anchor + block, 1), 1


def insert_before_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:100], src.count(anchor))
    return src.replace(anchor, block + anchor, 1), 1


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


def remove_toc_links(src, pruned_ids):
    if not pruned_ids:
        return src, 0
    toc_m = TOC_RE.search(src)
    if not toc_m:
        return src, 0
    toc_open, toc_body, toc_close = toc_m.groups()
    new_toc_body = toc_body
    removed = 0
    for m in list(re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>.*?</a>', toc_body, re.DOTALL)):
        if m.group(1) in pruned_ids:
            new_toc_body, n = rep_once(new_toc_body, m.group(0), "")
            removed += n
    if new_toc_body != toc_body:
        src, _ = rep_once(src, toc_open + toc_body + toc_close, toc_open + new_toc_body + toc_close)
    return src, removed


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
# Shared SVG / BotFace helpers (matching Pass 597/598)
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


def crew_sidebar_v2(
    crew_active=False,
    settings_active=False,
    thread_active=False,
    selected_bot=None,
    proj_name="orbyn-engineering",
):
    crew_cls = "p582-nav on" if crew_active else "p582-nav"
    settings_cls = "p582-nav on" if settings_active else "p582-nav"
    th1_cls = "p598-th-row on" if (thread_active and not selected_bot) else "p598-th-row"
    b1_cls = "p598-nbot p597-anim-working on" if selected_bot == "build" else "p598-nbot p597-anim-working"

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
# 1. Scoped .p600-* CSS (Reset app data + Interactive BotSessionDrawer)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 600: Reset App Data & Interactive BotSessionDrawer */"
CSS_ANCHOR = ".p598-safety-badge{display:inline-flex;align-items:center;gap:5px;height:24px;padding:0 9px;border-radius:999px;background:var(--p598-badge-bg);border:1px solid var(--p598-badge-bd);font-size:11.5px;font-weight:500;color:var(--t2);white-space:nowrap}\n</style>"
CSS_BLOCK = (
    ".p598-safety-badge{display:inline-flex;align-items:center;gap:5px;height:24px;padding:0 9px;border-radius:999px;background:var(--p598-badge-bg);border:1px solid var(--p598-badge-bd);font-size:11.5px;font-weight:500;color:var(--t2);white-space:nowrap}\n"
    f"{CSS_MARKER}\n"
    ".app{--p600-elev:#ffffff;--p600-danger-bd:rgba(194,32,32,.30);--p600-danger-soft:rgba(239,68,68,.065);--p600-scrim:rgba(0,0,0,.15)}\n"
    '.app[data-th="dark"]{--p600-elev:#141414;--p600-danger-bd:rgba(240,82,82,.38);--p600-danger-soft:rgba(239,68,68,.10);--p600-scrim:rgba(0,0,0,.52)}\n'
    '.app[data-th="dim"]{--p600-elev:#1c1c1c;--p600-danger-bd:rgba(232,102,94,.38);--p600-danger-soft:hsla(4,72%,54%,.13);--p600-scrim:rgba(0,0,0,.46)}\n'
    ".app.uni.has-side.p598-win.p600-reset-win{position:relative;height:auto;min-height:770px}\n"
    ".p600-reset-main{position:relative}\n"
    ".p600-adv-sub{padding-left:18px;font-size:11.5px;height:23px}\n"
    ".p600-dz-title{font-size:12px;font-weight:600;color:var(--t2);margin-bottom:6px}\n"
    ".p600-dz-card{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:15px 18px;border:1px solid var(--p600-danger-bd);border-radius:12px;background:var(--main)}\n"
    ".p600-dz-copy{display:flex;flex-direction:column;gap:3px;min-width:0;flex:1}\n"
    ".p600-dz-copy b{font-size:13px;font-weight:500;color:var(--t1)}\n"
    ".p600-dz-copy small{font-size:12px;color:var(--t3);line-height:1.45}\n"
    ".p600-dz-btn{display:inline-flex;align-items:center;justify-content:center;height:28px;padding:0 11px;border-radius:8px;border:1px solid var(--p600-danger-bd);background:transparent;color:var(--red);font-size:12px;font-weight:500;white-space:nowrap;flex:none}\n"
    ".p600-scrim{position:absolute;inset:0;z-index:20;background:var(--p600-scrim);backdrop-filter:blur(1.5px);display:flex;align-items:flex-start;justify-content:center;padding:36px 16px 16px}\n"
    ".p600-dlg{width:min(480px,calc(100% - 32px));background:var(--p600-elev);border:1px solid var(--line2);border-radius:14px;box-shadow:var(--p597-pop-sh);overflow:hidden;display:flex;flex-direction:column}\n"
    ".p600-dlg-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px 12px}\n"
    ".p600-dlg-ttl{display:inline-flex;align-items:center;gap:8px;font-size:15px;font-weight:600;color:var(--t1)}\n"
    ".p600-dlg-body{padding:0 18px 16px;display:flex;flex-direction:column;gap:10px}\n"
    ".p600-box{display:flex;flex-direction:column;gap:6px;padding:11px 14px;border-radius:10px;border:1px solid var(--line);background:var(--bg);font-size:12px;color:var(--t2)}\n"
    ".p600-box.is-danger{border-color:var(--p600-danger-bd);background:var(--p600-danger-soft)}\n"
    ".p600-box-hd{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;color:var(--t1)}\n"
    ".p600-box.is-danger .p600-box-hd{color:var(--red)}\n"
    ".p600-box ul{margin:0;padding-left:18px;display:flex;flex-direction:column;gap:3px;color:var(--t2);font-size:12px}\n"
    ".p600-confirm{display:flex;flex-direction:column;gap:6px;margin-top:2px}\n"
    ".p600-confirm-lbl{font-size:12.5px;font-weight:500;color:var(--t1)}\n"
    ".p600-confirm-inp{height:34px;padding:0 11px;border-radius:8px;border:1px solid var(--line2);background:var(--bg);color:var(--t1);font-family:var(--mono);font-variant-ligatures:none;font-size:12.5px;display:flex;align-items:center;letter-spacing:.02em}\n"
    ".p600-dlg-foot{padding:12px 18px;border-top:1px solid var(--line);background:var(--bg);display:flex;align-items:center;justify-content:flex-end;gap:8px}\n"
    "/* Interactive 360px BotSessionDrawer */\n"
    ".p600-tcol .p582-bar{padding:0 12px;gap:6px}\n"
    ".p600-tcol .p582-bar h3{font-size:13.5px}\n"
    ".p600-tcol .p597-strip{gap:4px;margin-right:2px}\n"
    ".p600-tcol .p597-comp-bar{flex-wrap:wrap;gap:5px}\n"
    ".p600-drawer{width:360px;background:var(--main);border-left:1px solid var(--line2);display:flex;flex-direction:column;min-width:0;min-height:0;box-shadow:-10px 0 28px rgba(0,0,0,.08);z-index:4}\n"
    ".p600-dhd{height:48px;min-height:48px;padding:0 10px 0 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:8px;flex:none}\n"
    ".p600-dhd-main{display:flex;align-items:center;gap:8px;min-width:0;flex:1}\n"
    ".p600-dhd-main b{font-size:13.5px;font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p600-dhd-acts{display:inline-flex;align-items:center;gap:2px;flex:none}\n"
    ".p600-dstrip{display:flex;align-items:center;gap:6px;padding:6px 14px;border-bottom:1px solid var(--line);background:var(--bg);font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:none}\n"
    ".p600-ddetails{padding:9px 14px;border-bottom:1px solid var(--line);background:var(--main);display:flex;flex-direction:column;gap:6px;flex:none}\n"
    ".p600-dmeta{background:var(--bg);border:1px solid var(--line);border-radius:9px;padding:8px 11px;display:flex;flex-direction:column;gap:5px}\n"
    ".p600-drow{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11.5px;color:var(--t3)}\n"
    ".p600-drow b{font-weight:500;color:var(--t1)}\n"
    ".p600-dbody{padding:12px 14px;display:flex;flex-direction:column;gap:9px;flex:1;min-height:0;overflow-y:auto}\n"
    ".p600-chat-user{align-self:flex-end;max-width:90%;padding:8px 11px;border-radius:10px;background:var(--raise);border:1px solid var(--line);display:flex;flex-direction:column;gap:2px}\n"
    ".p600-chat-bot{display:flex;flex-direction:column;gap:2px}\n"
    ".p600-chat-role{font-size:10.5px;font-weight:600;color:var(--t3)}\n"
    ".p600-chat-txt{font-size:12.5px;line-height:1.45;color:var(--t1)}\n"
    ".p600-chat-txt code{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;background:var(--raise);padding:1px 4px;border-radius:4px}\n"
    ".p600-tc{display:flex;align-items:center;gap:8px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);font-size:12px;color:var(--t2);min-width:0}\n"
    ".p600-tc code{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}\n"
    ".p600-dcomp{border-top:1px solid var(--line);padding:10px 12px;display:flex;align-items:center;gap:8px;flex:none;background:var(--main)}\n"
    ".p600-dcomp-inp{flex:1;min-width:0;height:36px;padding:0 11px;border-radius:10px;border:1px solid var(--line2);background:var(--bg);color:var(--t3);font-size:12.5px;display:flex;align-items:center}\n"
    ".p600-dcomp-send{width:32px;height:32px;border-radius:999px;background:var(--btn);color:var(--btnt);display:inline-grid;place-items:center;flex:none}\n"
    ".p600-scrim-note{font-size:11px;color:var(--t3);padding:4px 14px 6px;border-top:1px solid var(--line);background:var(--bg);flex:none}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 2. Task 1: #settings-reset-app-data right after #crew-settings
# ---------------------------------------------------------------------------

RESET_TOC_ANCHOR = '<a href="#crew-settings">Settings · Crew (Global defaults &amp; per-project teams)</a>'
RESET_TOC_MARKER = '<a href="#settings-reset-app-data">'
RESET_TOC_LINK = '<a href="#settings-reset-app-data">Settings · Maintenance — Reset app data</a>'

RESET_SEC_ANCHOR = '<section id="shell-sidebar-dragging">'
RESET_SEC_MARKER = '<section id="settings-reset-app-data">'


def settings_nav_maintenance_html():
    return (
        '<aside class="p596-srail" aria-label="Calm settings categories">'
        '<div class="p596-sgrp">Basics</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg>General</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-user"/></svg>Account</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-sun"/></svg>Appearance</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg>Providers</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Chat</div>'
        '<div class="p596-sgrp">Workspace</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>Projects</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg>Browser</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Source control</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg>Tools and connectors</div>'
        '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-keyboard"/></svg>Keybindings</div>'
        '<div class="p596-snav adv" style="color:var(--t1)"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>Advanced</div>'
        '<div class="p596-snav p600-adv-sub">Connections</div>'
        '<div class="p596-snav p600-adv-sub">Diffs &amp; pull requests</div>'
        '<div class="p596-snav p600-adv-sub">Threads</div>'
        '<div class="p596-snav p600-adv-sub">Scheduled tasks</div>'
        '<div class="p596-snav p600-adv-sub">Secrets</div>'
        '<div class="p596-snav p600-adv-sub">Worktrees</div>'
        '<div class="p596-snav p600-adv-sub on">Maintenance</div>'
        '<div class="p596-snav p600-adv-sub">Labs</div>'
        '<div class="p596-snav p600-adv-sub">About</div>'
        '<div class="p596-snav p600-adv-sub">Archive</div>'
        '</aside>'
    )


SEC_RESET_APP_DATA = (
    '<section id="settings-reset-app-data">'
    '<h2>Settings · Maintenance — Reset app data <span class="sbb-label">Beta</span></h2>'
    '<p>Mirrors <code>feat/app-full-reset</code> inside Calm Settings → Advanced → Maintenance (<code>Advanced</code> '
    'expanded with <code>Maintenance</code> active, zero Settings <code>×</code>): a calm <code>Danger zone</code> card '
    'at the bottom of Maintenance paired with an elevated <code>14px</code> confirmation dialog overlaid cleanly over a '
    'subtle scrim showing what is erased, what is never touched, and the mono <code>RESET</code> confirmation field.</p>'
    '<div class="stage"><div class="app uni has-side p598-win p600-reset-win">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
    + crew_sidebar_v2(settings_active=True) +
    '<main class="p597-wmain p600-reset-main">'
    '<div class="p598-shell">'
    + settings_nav_maintenance_html() +
    '<div class="p598-spane">'

    '<div class="p585-crumbs"><span>Settings</span><span>/</span><span>Advanced</span><span>/</span><span style="color:var(--t1)">Maintenance</span></div>'
    '<div class="p598-hd">'
    '<h3>Maintenance</h3>'
    '<p>Diagnostics, storage cleanup, app updates, and local reset controls.</p>'
    '</div>'

    '<div class="p598-srows">'
    '<div class="p598-srow">'
    '<div><b>Version</b><small>v0.14.2 · up to date</small></div>'
    '<span class="p591-ghost">Check for updates</span>'
    '</div>'
    '<div class="p598-srow">'
    '<div><b>Background checks</b><small>Look for updates while the app runs</small></div>'
    '<span class="tgl on" role="switch" aria-checked="true" aria-label="Background checks"></span>'
    '</div>'
    '</div>'

    '<div style="margin-top:auto;padding-top:340px">'
    '<div class="p600-dz-title">Danger zone</div>'
    '<div class="p600-dz-card">'
    '<div class="p600-dz-copy">'
    '<b>Reset app data</b>'
    '<small>Erase local threads, Crew teams, saved settings, and cached app data on this computer. Your Git repositories and files on disk are never touched.</small>'
    '</div>'
    '<span class="p600-dz-btn" role="button">Reset app data…</span>'
    '</div>'
    '</div>'

    '</div>'
    '</div>'

    '<div class="p600-scrim">'
    '<div class="p600-dlg" role="dialog" aria-modal="true" aria-label="Reset all Orbyn app data?">'
    '<div class="p600-dlg-hd">'
    '<span class="p600-dlg-ttl"><svg class="ic" style="color:var(--red)" aria-hidden="true"><use href="#i-alert"/></svg><span>Reset all Orbyn app data?</span></span>'
    '<span class="icb" aria-label="Close"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '</div>'
    '<div class="p600-dlg-body">'

    '<div class="p600-box is-danger">'
    '<strong class="p600-box-hd">Erased from this computer</strong>'
    '<ul>'
    '<li>Local threads and chat history</li>'
    '<li>Crew teams, bot sessions, and task history</li>'
    '<li>Saved settings and cached app data</li>'
    '</ul>'
    '</div>'

    '<div class="p600-box">'
    '<strong class="p600-box-hd"><svg class="ic sm" style="color:var(--c2)" aria-hidden="true"><use href="#i-check"/></svg><span>Never touched</span></strong>'
    '<ul>'
    '<li>Your Git repositories, branches, and files on disk</li>'
    '<li>Installed AI providers and system sign-ins</li>'
    '</ul>'
    '</div>'

    '<div class="p600-confirm">'
    '<span class="p600-confirm-lbl">Type RESET to confirm</span>'
    '<div class="p600-confirm-inp" aria-label="Type RESET to confirm">RESET</div>'
    '</div>'

    '</div>'
    '<div class="p600-dlg-foot">'
    '<span class="p591-ghost" style="height:30px;padding:0 12px;font-size:12.5px">Cancel</span>'
    '<span class="danger">Reset app data</span>'
    '</div>'
    '</div>'
    '</div>'

    '</main>'
    '</div>'
    '</div></div></section>'
)


# ---------------------------------------------------------------------------
# 3. Task 2: Upgraded #crew-thread-chief-of-staff (Interactive BotSessionDrawer)
# ---------------------------------------------------------------------------

NEW_SEC_4_THREAD = (
    '<section id="crew-thread-chief-of-staff">'
    '<h2>Crew · Chief of Staff thread &amp; Bot Session drawer <span class="sbb-label">Beta</span></h2>'
    '<p>Interactive <code>BotSessionDrawer</code> (<code>feat/crew-interactive-bot-session</code> + <code>#3078</code>): '
    'far-right <code>360px</code> docked drawer slot (zero overlap between Chat and <code>Changes</code>; overlays with a subtle scrim '
    'when <code>Changes</code> is open), compact <code>48px</code> header (<code>24px</code> Builder BotFace, <code>Builder</code>, '
    '<code>Building app</code> pill, quiet <code>Info</code> / <code>View diff</code> / <code>Stop</code> / <code>×</code> icon actions), '
    'collapsible 1-line mono metadata strip (<code>Codex · GPT-5.4 · Isolated worktree</code> + expanded/queued note '
    '<code>Context: Not reported yet</code> / <code>Waiting to start</code> with zero fake progress bar), live scrollable '
    '<code>(thread, bot)</code> transcript with direct user bubble and compact live tool calls, and a bottom direct composer '
    '(<code>Message Builder…</code> + flush-right <code>↑</code>).</p>'
    '<div class="stage"><div class="app uni has-side">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr) 360px">'
    + crew_sidebar_v2(selected_bot="build") +

    '<div class="p597-tcol p600-tcol">'
    '<div class="p582-bar">'
    '<h3>Fix login redirect</h3>'
    '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>main</span>'
    '<div class="p597-strip" role="group" aria-label="Active bots">'
    '<div class="p597-sbot" title="Chief of Staff · Planning"><span class="p597-sbadge" aria-hidden="true"></span><div class="p597-halo chief sz-34 p597-anim-thinking">' + bot_face("chief", "sz-28") + '</div></div>'
    '<div class="p597-sbot on" title="Builder · Building app"><span class="p597-sbadge build" aria-hidden="true"></span><div class="p597-halo build sz-34 p597-anim-working">' + bot_face("build", "sz-28") + '</div></div>'
    '<div class="p597-sbot" title="Reviewer · Queued"><span class="p597-sbadge review" aria-hidden="true"></span><div class="p597-halo review sz-34 p597-anim-idle">' + bot_face("review", "sz-28") + '</div></div>'
    '<div class="p597-sbot" title="Researcher · Idle"><span class="p597-sbadge research" aria-hidden="true"></span><div class="p597-halo research sz-34 p597-anim-idle">' + bot_face("research", "sz-28") + '</div></div>'
    '</div>'
    '<div class="p582-acts" style="margin-left:0">'
    '<span class="p582-git"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="icb on" aria-label="Toggle panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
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
    '<span class="p597-fpill" style="margin-left:auto"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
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
    '<div class="p597-msg-hd"><b>Builder</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span></div>'
    '<div class="p597-msg-txt">Added internal path validation for <code>next</code> and updated 2 redirect tests. Running suite now.</div>'
    '</div>'
    '</div>'
    '</div>'

    '<div class="p597-comp-wrap">'
    '<div class="p597-mpop" role="listbox" aria-label="Mention bot">'
    '<div class="p597-mitem on">' + bot_face("build", "sz-20") + '<b>@Builder</b><small>wt/fix-login</small></div>'
    '<div class="p597-mitem">' + bot_face("review", "sz-20") + '<b>@Reviewer</b><small>Queued</small></div>'
    '<div class="p597-mitem">' + bot_face("research", "sz-20") + '<b>@Researcher</b><small>Idle</small></div>'
    '<div class="p597-mitem"><svg class="ic sm" style="width:20px;color:var(--t3)" aria-hidden="true"><use href="#i-users"/></svg><b>@everyone</b><small>All bots</small></div>'
    '</div>'
    '<div class="p597-comp">'
    '<div class="p597-comp-tx">Ask anything, or @ a bot… <span class="p597-at">@B</span></div>'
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

    '<aside class="p600-drawer" aria-label="Builder bot session drawer">'
    '<div class="p600-dhd">'
    '<div class="p600-dhd-main">'
    '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
    '<b>Builder</b>'
    '<span class="p597-fpill"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
    '</div>'
    '<div class="p600-dhd-acts">'
    '<span class="icb on" style="width:26px;height:26px" aria-label="Toggle session details" title="Info"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg></span>'
    '<span class="icb" style="width:26px;height:26px" aria-label="View diff" title="View diff"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg></span>'
    '<span class="icb" style="width:26px;height:26px;color:var(--red)" aria-label="Stop bot" title="Stop"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg></span>'
    '<span class="icb" style="width:26px;height:26px" aria-label="Close drawer" title="Close"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '</div>'
    '</div>'

    '<div class="p600-dstrip" aria-label="Session summary">Codex · GPT-5.4 · Isolated worktree</div>'

    '<div class="p600-ddetails">'
    '<div class="p600-dmeta">'
    '<div class="p600-drow"><span>Model</span><b>Codex · GPT-5.4</b></div>'
    '<div class="p600-drow"><span>Worktree</span><b class="mono">Isolated worktree</b></div>'
    '<div class="p600-drow"><span>Context</span><b>Not reported yet</b></div>'
    '<div class="p600-drow"><span>Queued state</span><span>Waiting to start</span></div>'
    '</div>'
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

    '<div class="p600-scrim-note">Docked 360px right slot · overlays with subtle scrim when Changes is open</div>'

    '<div class="p600-dcomp">'
    '<div class="p600-dcomp-inp">Message Builder…</div>'
    '<span class="p600-dcomp-send" aria-label="Send message to Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg></span>'
    '</div>'
    '</aside>'

    '</div>'
    '</div></div></section>'
)


# ---------------------------------------------------------------------------
# 4. Task 3: Summary Section for artifacts/crew-designs.html
# ---------------------------------------------------------------------------

CREW_SUMMARY_MARKER = '<section id="crew-redesign-summary">'
CREW_SUMMARY_TOC_MARKER = '<a href="#crew-redesign-summary">'
CREW_SUMMARY_TOC_LINK = '<a href="#crew-redesign-summary">Crew · 3-tab redesign &amp; Chief of Staff (Beta)</a>'

CREW_LEDE_OLD = (
    '<p class="lede">Orbyn Crew, in Preview: a lead thread on any engine hands tasks to other engines, the engines talk to each other, and code decides pass or fail. '
    'These are the screens that let a person see who is working on what, why, and whether it is proven, without reading a transcript. '
    'Parts 1 to 5 draw where Crew lives, the Flow view with its reviewer lanes and findings, the Crew map and the Taskboard, member levels, joining a crew, leases, conversation lanes, the Route card and the Needs you inbox, the task report, contract facts, disagreement, trying another engine, proof on the PR, the Auto picker, and Autopilot (the approval log, the merge queue, the Review queue, watch on main, the digest, trust scores and background crews) and assigning work by hand with @ tags, in every state; a Motion page follows. '
    'It reuses the Engineering chat, tool-call rows, side-panel tabs, unified title bar and the shared tokens, so nothing here is a second chat.</p>'
)
CREW_LEDE_NEW = (
    '<p class="lede">Orbyn Crew, in Beta: the legacy 9-tab Crew maze (Flow, Board, Map, Lanes, Trust, Background, Approvals, Review) is retired in favor of the 3-tab Crew home (<code>Team</code>, <code>Activity</code>, <code>Inbox</code>), Chief of Staff threads, and Orbyn Bot Faces in '
    '<a href="engineer-designs.html#crew-bot-faces">Orbyn Engineer Designs</a>. '
    'This page retains only active supporting Crew frames (PR proof, Auto picker, <code>@</code> tagging, Path classes, Lessons, Lead settle, and Device notifications).</p>'
)

CREW_SUMMARY_SECTION = (
    '<p class="group-h">0. Crew 3-tab redesign (Beta)</p>\n'
    '<section id="crew-redesign-summary">'
    '<h2>Crew · 3-tab redesign &amp; Chief of Staff <span class="sbb-label">Beta</span></h2>'
    '<p>The legacy 9-tab Crew workspace (<code>Approvals | Trust | Background | Inbox | Review | Flow | Board | Map | Lanes</code> and the 11-column Flow spreadsheet) has been retired. '
    'Canonical Crew Beta specs live in <code>engineer-designs.html</code>:</p>'
    '<div class="stage"><div class="app" style="display:block;height:auto;padding:24px 28px">'
    '<div style="display:flex;flex-direction:column;gap:14px">'
    '<div style="display:flex;align-items:center;justify-content:space-between;gap:12px">'
    '<b style="font-size:15px;color:var(--t1)">Canonical Crew Beta frames in Engineer Designs</b>'
    '<span class="st beta">3 tabs: Team · Activity · Inbox</span>'
    '</div>'
    '<div class="grid3">'
    '<div class="card"><b style="color:var(--t1)">1. Orbyn Bot Faces</b><span class="t3" style="font-size:12px">Chief of Staff, Builder, Reviewer, Researcher shapes + GPU motion states</span><a class="link mono" href="engineer-designs.html#crew-bot-faces">#crew-bot-faces</a></div>'
    '<div class="card"><b style="color:var(--t1)">2. Nested-Thread Sidebar</b><span class="t3" style="font-size:12px">Every thread is a Chief of Staff with nested 16 px delegated bot rows</span><a class="link mono" href="engineer-designs.html#crew-sidebar-redesign">#crew-sidebar-redesign</a></div>'
    '<div class="card"><b style="color:var(--t1)">3. 3-Tab Crew Home</b><span class="t3" style="font-size:12px">Fluid Team grid, Activity delegation feed, and unified Inbox queue</span><a class="link mono" href="engineer-designs.html#crew-home-team">#crew-home-team</a></div>'
    '<div class="card"><b style="color:var(--t1)">4. Interactive BotSessionDrawer</b><span class="t3" style="font-size:12px">360 px far-right docked drawer with live transcript and direct composer</span><a class="link mono" href="engineer-designs.html#crew-thread-chief-of-staff">#crew-thread-chief-of-staff</a></div>'
    '<div class="card"><b style="color:var(--t1)">5. Per-Project Setup</b><span class="t3" style="font-size:12px">Chief of Staff auto-detected provider proposal and role mapping</span><a class="link mono" href="engineer-designs.html#crew-project-setup">#crew-project-setup</a></div>'
    '<div class="card"><b style="color:var(--t1)">6. Settings · Crew</b><span class="t3" style="font-size:12px">Global defaults vs per-project overrides in Calm Settings</span><a class="link mono" href="engineer-designs.html#crew-settings">#crew-settings</a></div>'
    '</div>'
    '</div>'
    '</div></div>'
    '</section>'
)


def process_engineer(eng_in):
    out = eng_in
    changes = 0
    pruned_eng = 0

    # CSS
    if CSS_MARKER not in out:
        out, c = rep_once(out, CSS_ANCHOR, CSS_BLOCK)
        changes += c

    # Task 1: #settings-reset-app-data + TOC link
    out, c = insert_after_if_missing(out, RESET_TOC_MARKER, RESET_TOC_ANCHOR, RESET_TOC_LINK)
    changes += c
    out, c = insert_before_if_missing(out, RESET_SEC_MARKER, RESET_SEC_ANCHOR, SEC_RESET_APP_DATA)
    changes += c

    # Task 2: Upgrade #crew-thread-chief-of-staff
    cur_thread_sec = extract_section(out, "crew-thread-chief-of-staff")
    if 'class="p600-drawer"' not in cur_thread_sec:
        out, c = rep_once(out, cur_thread_sec, NEW_SEC_4_THREAD)
        changes += c

    # Task 3: Prune obsolete legacy 9-tab Crew sections from engineer-designs.html
    existing_ids = set(re.findall(r'<section\b[^>]*\bid="([^"]+)"', out))
    to_prune = [sid for sid in ENG_LEGACY_PRUNE_IDS if sid in existing_ids]
    for sid in to_prune:
        sec_html = extract_section(out, sid)
        out, c = rep_once(out, sec_html, "")
        changes += c
        pruned_eng += 1
    out, toc_rm = remove_toc_links(out, set(to_prune))
    changes += toc_rm

    total_secs, byte_len = check_html_file(
        "engineer-designs.html",
        out,
        (
            "crew-bot-faces",
            "crew-sidebar-redesign",
            "crew-home-team",
            "crew-thread-chief-of-staff",
            "crew-project-setup",
            "crew-settings",
            "settings-reset-app-data",
        ),
        require_zero_bal=True,
    )
    return out, changes, pruned_eng, total_secs, byte_len


def should_keep_crew_section(sid):
    return sid.startswith(CREW_KEEP_PREFIXES) or sid in CREW_KEEP_EXACT


CREW_MONO_OLD = ".mono{font-family:var(--mono);font-size:11.5px}"
CREW_MONO_NEW = ".mono{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px}"
CREW_SBB_ANCHOR = ".dnnote{color:var(--t3);line-height:1.4}\n</style>"
CREW_SBB_MARKER = ".sbb-label{"
CREW_SBB_BLOCK = (
    ".dnnote{color:var(--t3);line-height:1.4}\n"
    ".sbb-label{display:inline-block;margin-left:10px;padding:1px 9px;border:1px solid var(--rule);"
    "border-radius:999px;font-size:11.5px;font-weight:400;letter-spacing:0;color:var(--ink2);"
    "vertical-align:middle;white-space:nowrap}\n"
    "</style>"
)


def process_crew(crew_in):
    out = crew_in
    changes = 0

    # Ensure .mono disables ligatures and .sbb-label pill styles exist in crew-designs.html
    out, c = rep_once(out, CREW_MONO_OLD, CREW_MONO_NEW)
    changes += c
    if CREW_SBB_MARKER not in out:
        out, c = rep_once(out, CREW_SBB_ANCHOR, CREW_SBB_BLOCK)
        changes += c

    # Update lede if still legacy
    if CREW_LEDE_OLD in out:
        out, c = rep_once(out, CREW_LEDE_OLD, CREW_LEDE_NEW)
        changes += c

    # Prune all obsolete legacy 9-tab Crew sections
    secs = extract_top_sections(out)
    pruned_ids = set()
    for sid, html in secs:
        if not should_keep_crew_section(sid):
            out, c = rep_once(out, html, "")
            changes += c
            pruned_ids.add(sid)

    # Prune matching TOC links
    out, toc_rm = remove_toc_links(out, pruned_ids)
    changes += toc_rm

    # Insert #crew-redesign-summary + TOC link if missing
    if CREW_SUMMARY_TOC_MARKER not in out:
        toc_m = TOC_RE.search(out)
        assert toc_m, "crew-designs.html: missing TOC"
        out = out[: toc_m.start(2)] + CREW_SUMMARY_TOC_LINK + toc_m.group(2) + out[toc_m.end(2) :]
        changes += 1

    if CREW_SUMMARY_MARKER not in out:
        first_group_anchor = '<p class="group-h">0. Decisions</p>'
        if first_group_anchor in out:
            out, c = rep_once(out, first_group_anchor, CREW_SUMMARY_SECTION + "\n  ")
            changes += c
        else:
            first_sec_m = re.search(r'<section\b[^>]*\bid="', out)
            assert first_sec_m, "crew-designs.html: missing <section>"
            out = out[: first_sec_m.start()] + CREW_SUMMARY_SECTION + "\n  " + out[first_sec_m.start() :]
            changes += 1

    # Remove empty <p class="group-h">...</p> blocks that have no following <section> before next group-h or </div class="wrap">
    # Also rename "24. Blast-radius guard and data classes" -> "24. Path classes"
    old_g24 = '<p class="group-h">24. Blast-radius guard and data classes</p>'
    new_g24 = '<p class="group-h">24. Path classes</p>'
    if old_g24 in out:
        out, c = rep_once(out, old_g24, new_g24)
        changes += c

    empty_group_re = re.compile(
        r'<p class="group-h"[^>]*>(?:(?!</p>).)*</p>\s*(?=<p class="group-h"|<p class="note"|</div>)',
        re.DOTALL,
    )
    cleaned = empty_group_re.sub("", out)
    if cleaned != out:
        out = cleaned
        changes += 1

    # Collapse excess blank lines left by removed sections
    collapsed = re.sub(r"\n{3,}", "\n\n", out)
    if collapsed != out:
        out = collapsed
        changes += 1

    # Update footer screen count if still 670
    old_note = "670 screens, each drawn at 1160 by 700"
    if old_note in out:
        kept_cnt = len(re.findall(r'<section\b[^>]*\bid="([^"]+)"', out))
        out, c = rep_once(out, old_note, f"{kept_cnt} screens, each drawn at 1160 by 700")
        changes += c

    total_secs, byte_len = check_html_file(
        "crew-designs.html",
        out,
        ("crew-redesign-summary", "proof-pr", "kc10-notify-question"),
        require_zero_bal=True,
    )
    assert total_secs >= 1, "crew-designs.html must retain >= 1 section"
    return out, changes, len(pruned_ids), total_secs, byte_len


def main():
    eng_in = open(ENG_PATH, encoding="utf-8").read()
    crew_in = open(CREW_PATH, encoding="utf-8").read()

    eng_out, eng_chg, eng_pruned, eng_cnt, eng_bytes = process_engineer(eng_in)
    crew_out, crew_chg, crew_pruned, crew_cnt, crew_bytes = process_crew(crew_in)
    total_changes = eng_chg + crew_chg

    if DRY:
        print(
            f"[dry-run] pending changes: {total_changes} "
            f"(engineer={eng_chg}, crew={crew_chg}); "
            f"engineer: {eng_cnt} sections (pruned={eng_pruned}) / {eng_bytes:,} B; "
            f"crew: {crew_cnt} sections (pruned={crew_pruned}) / {crew_bytes:,} B"
        )
        return

    if eng_out != eng_in:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(eng_out)
    if crew_out != crew_in:
        with open(CREW_PATH, "w", encoding="utf-8") as f:
            f.write(crew_out)

    print(
        f"Applied {total_changes} changes (engineer={eng_chg}, crew={crew_chg}); "
        f"engineer: {eng_cnt} sections (pruned={eng_pruned}) / {eng_bytes:,} B; "
        f"crew: {crew_cnt} sections (pruned={crew_pruned}) / {crew_bytes:,} B"
    )


if __name__ == "__main__":
    main()
