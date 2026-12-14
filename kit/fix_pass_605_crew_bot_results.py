#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 605: Crew Thread Bot Result Timeline Cards (#crew-thread-bot-results & narrow 640px).

Adds two Planned frames to `artifacts/engineer-designs.html` (+ matching TOC links right after
`#crew-thread-chief-of-staff` and before `#crew-project-setup`) for
`orbyn-dev/orbyn-engineering#3166`:
1. `#crew-thread-bot-results` (desktop):
   - Chief of Staff thread transcript showing structured `crew.bot_result` timeline cards for all
     3 terminal states:
     * Done: 24px BotFace, bot name, worktree pill, mono task id, green Done pill, `Open session`
       click-through button, concise summary, and collapsible `Full summary` disclosure.
     * Failed: 24px BotFace (error halo), bot name, mono task id, red Failed pill, `Open session`,
       and error message surface.
     * Stopped: 24px BotFace, bot name, mono task id, muted Stopped pill, `Open session`, and
       quiet stopped note.
   - Followed directly by Chief of Staff's synthesized reply confirming that the auto-wake
     `<crew-bot-results trust="data">` prompt is folded and never rendered as a raw user bubble.
2. `#crew-thread-bot-results-narrow` (640px narrow window):
   - Same 3 cards and Chief of Staff reply with stacked header action row, flush body alignment,
     and contained wrapping with zero horizontal overflow or crushed pills.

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


def rep_once(src, old, new):
    if old not in src and new in src:
        return src, 0
    assert src.count(old) == 1, ("mismatch", old[:120], src.count(old))
    return src.replace(old, new, 1), 1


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
# 1. Shared BotFace / chrome helpers (matching Pass 597 / 601 / 604)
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


def titlebar_html(collapsed=False):
    label = "Show sidebar" if collapsed else "Hide sidebar"
    return (
        '<div class="tb">'
        '<div class="lights"><i></i><i></i><i></i></div>'
        f'<span class="tbi" aria-label="{label}"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
        '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
        '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</div>'
    )


def sidebar_html():
    return (
        '<aside class="side p597-side" aria-label="Workspace sidebar">'
        '<div class="p582-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>&#8984;K</kbd></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
        '<div class="p598-sproj"><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
        '<span class="nm">orbyn-engineering</span>'
        '<span class="p598-proj-add" aria-label="New thread in orbyn-engineering"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
        '</div>'
        '<div class="p598-th-row">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-down"/></svg>'
        f'{bot_face("chief", "sz-16")}'
        '<span class="nm">Fix login redirect</span>'
        '<span class="tm">now</span>'
        '</div>'
        '<div class="p598-nbots">'
        f'<div class="p598-nbot p597-anim-idle">{bot_face("build", "sz-16")}<span class="nm">Builder</span><span class="p598-nbot-pill muted">Done</span></div>'
        f'<div class="p598-nbot p597-anim-idle">{bot_face("review", "sz-16")}<span class="nm">Reviewer</span><span class="p598-nbot-pill p605-nbot-err">Failed</span></div>'
        f'<div class="p598-nbot p597-anim-idle">{bot_face("research", "sz-16")}<span class="nm">Researcher</span><span class="p598-nbot-pill muted">Stopped</span></div>'
        '</div>'
        '<div class="p598-th-row">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-right"/></svg>'
        f'{bot_face("chief", "sz-16")}'
        '<span class="nm">Project icon picker</span>'
        '<span class="tm">14m</span>'
        '</div>'
        '<div class="p598-sproj" style="margin-top:6px"><svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg><span class="nm">orbyn-compute</span></div>'
        '<div class="p597-sfoot">'
        '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
        '</div>'
        '</aside>'
    )


# ---------------------------------------------------------------------------
# 2. Scoped .p605-* CSS (Light / Dark / Dim parity + 640px narrow rules)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 605: Crew Thread Bot Result Timeline Cards */"
CSS_ANCHOR = (
    ".p604-eng-act{height:24px;padding:0 9px;border-radius:6px;background:var(--raise);"
    "border:1px solid var(--line);font-size:11.5px;font-weight:500;color:var(--t1);"
    "display:inline-flex;align-items:center;flex:none}\n"
    "</style>"
)
CSS_BLOCK = (
    ".p604-eng-act{height:24px;padding:0 9px;border-radius:6px;background:var(--raise);"
    "border:1px solid var(--line);font-size:11.5px;font-weight:500;color:var(--t1);"
    "display:inline-flex;align-items:center;flex:none}\n"
    f"{CSS_MARKER}\n"
    ".app.uni.has-side.p605-win{height:auto;min-height:760px}\n"
    ".app.uni.has-side.collapsed.p605-narrow{width:640px;height:auto;min-height:0}\n"
    ".p605-narrow .p582-bar{padding-left:176px}\n"
    ".p605-narrow .p597-tscroll{padding:14px 16px 10px}\n"
    ".p605-tscroll{display:flex;flex-direction:column;gap:10px;padding:16px 24px 12px;flex:1;min-height:0;min-width:0}\n"
    ".p605-nbot-err{background:var(--red-bg)!important;color:var(--red)!important;border-color:var(--p600-danger-bd)!important}\n"
    ".p605-rstack{display:flex;flex-direction:column;gap:8px;min-width:0}\n"
    ".p605-rcard{border:1px solid var(--line2);border-radius:10px;background:var(--bg);display:flex;flex-direction:column;min-width:0;overflow:hidden}\n"
    ".p605-rcard.is-err{border-color:var(--p600-danger-bd)}\n"
    ".p605-rhd{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:9px 12px;min-width:0}\n"
    ".p605-rwho{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0;flex:1 1 auto}\n"
    ".p605-rname{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p605-rtask{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3);white-space:nowrap}\n"
    ".p605-wt{display:inline-flex;align-items:center;height:19px;padding:0 7px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}\n"
    ".p605-racts{margin-left:auto;display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap;flex-shrink:0}\n"
    ".p605-ok{background:var(--green-bg);border-color:color-mix(in srgb,var(--green) 32%,transparent);color:var(--green);box-shadow:none}\n"
    ".p605-static{animation:none!important}\n"
    ".p605-open{display:inline-flex;align-items:center;gap:3px;height:24px;padding:0 8px;border-radius:6px;border:1px solid var(--line2);background:var(--main);font-size:11.5px;font-weight:500;color:var(--t2);white-space:nowrap;cursor:pointer;transition:background-color 140ms ease,color 140ms ease,border-color 140ms ease}\n"
    ".p605-open:hover{background:var(--sel);color:var(--t1)}\n"
    ".p605-open:focus-visible{outline:2px solid var(--t1);outline-offset:2px}\n"
    ".p605-open .ic{width:12px;height:12px}\n"
    ".p605-rbody{padding:0 12px 10px 48px;display:flex;flex-direction:column;gap:7px;min-width:0;font-size:12.5px;line-height:1.48;color:var(--t2);overflow-wrap:anywhere}\n"
    ".p605-rbody code{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t1);background:var(--raise);padding:1px 5px;border-radius:5px}\n"
    ".p605-rlead{margin:0;color:var(--t2)}\n"
    ".p605-rdisc{border:1px solid var(--line);border-radius:8px;background:var(--main);min-width:0;overflow:hidden}\n"
    ".p605-rdisc summary{list-style:none;display:flex;align-items:center;gap:6px;padding:6px 10px;font-size:11.5px;font-weight:500;color:var(--t2);cursor:pointer;user-select:none}\n"
    ".p605-rdisc summary::-webkit-details-marker{display:none}\n"
    ".p605-rdisc summary:hover{background:var(--raise);color:var(--t1)}\n"
    ".p605-rdisc summary:focus-visible{outline:2px solid var(--t1);outline-offset:-2px}\n"
    ".p605-rdisc summary .p605-chv{width:12px;height:12px;color:var(--t3);flex:none;transition:transform 140ms ease}\n"
    ".p605-rdisc[open] summary .p605-chv{transform:rotate(90deg)}\n"
    ".p605-rdisc-meta{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap}\n"
    ".p605-rdisc-body{padding:8px 10px;border-top:1px solid var(--line);display:flex;flex-direction:column;gap:5px;font-size:12px;color:var(--t2);line-height:1.45;overflow-wrap:anywhere}\n"
    ".p605-rdisc-list{margin:0;padding-left:16px;display:flex;flex-direction:column;gap:3px}\n"
    ".p605-rerr{padding:8px 10px;border-radius:8px;background:var(--red-bg);border:1px solid var(--p600-danger-bd);color:var(--red);font-size:12px;line-height:1.45;overflow-wrap:anywhere}\n"
    ".p605-rerr code{color:var(--red);background:color-mix(in srgb,var(--red) 12%,transparent)}\n"
    ".p605-rstop{margin:0;color:var(--t3);font-size:12.5px}\n"
    ".p605-fold-note{display:flex;align-items:center;gap:6px;padding:4px 0 2px;font-size:11.5px;color:var(--t3)}\n"
    ".p605-fold-note i{flex:1;height:1px;background:var(--line)}\n"
    ".p605-narrow .p605-rhd{row-gap:6px}\n"
    ".p605-narrow .p605-racts{margin-left:0;width:100%;justify-content:space-between}\n"
    ".p605-narrow .p605-rbody{padding:0 12px 10px 12px}\n"
    "@media (max-width:639px){"
    ".p605-rhd{row-gap:6px}"
    ".p605-racts{margin-left:0;width:100%;justify-content:space-between}"
    ".p605-rbody{padding:0 12px 10px 12px}"
    "}\n"
    "@media (prefers-reduced-motion:reduce){"
    ".p605-open,.p605-rdisc summary .p605-chv{transition:none}"
    "}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 3. Card & Transcript Builders (strictly ASCII + HTML entities)
# ---------------------------------------------------------------------------

def build_done_card():
    return (
        '<article class="p605-rcard" aria-label="Builder result: Done">'
        '<div class="p605-rhd">'
        '<div class="p605-rwho">'
        f'<div class="p597-halo build sz-28">{bot_face("build", "sz-24")}</div>'
        '<b class="p605-rname">Builder</b>'
        '<span class="p605-wt">wt/fix-login</span>'
        '<span class="p605-rtask">task-01a9f2</span>'
        '</div>'
        '<div class="p605-racts">'
        '<span class="p597-fpill p605-ok">'
        '<svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg>Done'
        '</span>'
        '<span class="p605-open" role="button" tabindex="0">Open session'
        '<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg>'
        '</span>'
        '</div>'
        '</div>'
        '<div class="p605-rbody">'
        '<p class="p605-rlead">Updated <code>auth/redirect.ts</code> to preserve same-origin <code>next</code> paths and reject external hosts.</p>'
        '<details class="p605-rdisc" open>'
        '<summary>'
        '<svg class="ic xs p605-chv" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Full summary</span>'
        '<span class="p605-rdisc-meta">2 files &middot; 14 checks passed</span>'
        '</summary>'
        '<div class="p605-rdisc-body">'
        '<ul class="p605-rdisc-list">'
        '<li><code>auth/redirect.ts</code>: validate leading slash and strip control characters before redirect.</li>'
        '<li><code>auth/redirect.test.ts</code>: added unit coverage for nested routes, query strings, and external URLs.</li>'
        '</ul>'
        '</div>'
        '</details>'
        '</div>'
        '</article>'
    )


def build_failed_card():
    return (
        '<article class="p605-rcard is-err" aria-label="Reviewer result: Failed">'
        '<div class="p605-rhd">'
        '<div class="p605-rwho">'
        f'<div class="p597-halo err sz-28">{bot_face("review", "sz-24")}</div>'
        '<b class="p605-rname">Reviewer</b>'
        '<span class="p605-rtask">task-01a9f3</span>'
        '</div>'
        '<div class="p605-racts">'
        '<span class="p597-fpill err">'
        '<i class="p597-sdot red p605-static" aria-hidden="true"></i>Failed'
        '</span>'
        '<span class="p605-open" role="button" tabindex="0">Open session'
        '<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg>'
        '</span>'
        '</div>'
        '</div>'
        '<div class="p605-rbody">'
        '<div class="p605-rerr" role="alert">'
        'Verification failed: 1 of 15 redirect tests failed in <code>auth/redirect.test.ts</code> '
        '(protocol-relative <code>//example.invalid</code> was accepted by the leading-slash check).'
        '</div>'
        '</div>'
        '</article>'
    )


def build_stopped_card():
    return (
        '<article class="p605-rcard is-stopped" aria-label="Researcher result: Stopped">'
        '<div class="p605-rhd">'
        '<div class="p605-rwho">'
        f'<div class="p597-halo research sz-28">{bot_face("research", "sz-24")}</div>'
        '<b class="p605-rname">Researcher</b>'
        '<span class="p605-rtask">task-01a9f4</span>'
        '</div>'
        '<div class="p605-racts">'
        '<span class="p597-fpill idle">'
        '<i class="p597-sdot muted p605-static" aria-hidden="true"></i>Stopped'
        '</span>'
        '<span class="p605-open" role="button" tabindex="0">Open session'
        '<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg>'
        '</span>'
        '</div>'
        '</div>'
        '<div class="p605-rbody">'
        '<p class="p605-rstop">Stopped before finishing OAuth callback audit. No files were modified.</p>'
        '</div>'
        '</article>'
    )


def build_thread_topbar(narrow=False):
    strip = (
        '<div class="p597-strip" role="group" aria-label="Active bots">'
        f'<div class="p597-sbot" title="Chief of Staff &middot; Ready"><span class="p597-sbadge" aria-hidden="true"></span><div class="p597-halo chief sz-34">{bot_face("chief", "sz-28")}</div></div>'
        f'<div class="p597-sbot" title="Builder &middot; Done"><span class="p597-sbadge idle" aria-hidden="true"></span><div class="p597-halo build sz-34">{bot_face("build", "sz-28")}</div></div>'
        f'<div class="p597-sbot" title="Reviewer &middot; Failed"><span class="p597-sbadge" style="background:var(--red)" aria-hidden="true"></span><div class="p597-halo err sz-34">{bot_face("review", "sz-28")}</div></div>'
        f'<div class="p597-sbot" title="Researcher &middot; Stopped"><span class="p597-sbadge idle" aria-hidden="true"></span><div class="p597-halo research sz-34">{bot_face("research", "sz-28")}</div></div>'
        '</div>'
    )
    branch = "" if narrow else '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>main</span>'
    acts = (
        '<div class="p582-acts" style="margin-left:0">'
        + ("" if narrow else '<span class="p582-git"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>') +
        '<span class="icb" aria-label="Toggle panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
        '<span class="icb" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
        '</div>'
    )
    return (
        '<div class="p582-bar">'
        '<h3>Fix login redirect</h3>'
        + branch + strip + acts +
        '</div>'
    )


def build_transcript_body(narrow=False):
    pad_cls = "p597-tscroll" if narrow else "p605-tscroll"
    return (
        f'<div class="{pad_cls}">'
        '<div class="you">Fix the login redirect, audit OAuth callbacks, and run the redirect test suite.</div>'
        '<div class="p597-msg">'
        f'<div class="p597-halo chief sz-28">{bot_face("chief", "sz-24")}</div>'
        '<div class="p597-msg-body">'
        '<div class="p597-msg-hd"><b>Chief of Staff</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px">Lead</span></div>'
        '<div class="p597-msg-txt">Delegated Builder in <code>wt/fix-login</code>, Reviewer for redirect checks, and Researcher for OAuth callbacks. I will synthesize once they finish.</div>'
        '</div>'
        '</div>'
        '<div class="p605-rstack" role="region" aria-label="Delegated bot results">'
        + build_done_card()
        + build_failed_card()
        + build_stopped_card() +
        '</div>'
        '<div class="p605-fold-note" aria-hidden="true"><i></i><span>Chief of Staff resumed with 3 bot results</span><i></i></div>'
        '<div class="p597-msg">'
        f'<div class="p597-halo chief sz-28">{bot_face("chief", "sz-24")}</div>'
        '<div class="p597-msg-body">'
        '<div class="p597-msg-hd"><b>Chief of Staff</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px">Lead</span></div>'
        '<div class="p597-msg-txt">Builder&#39;s fix in <code>wt/fix-login</code> passes 14 of 15 checks, but Reviewer flagged protocol-relative <code>//example.invalid</code> URLs. Researcher was stopped before completing the OAuth audit. Ready to send Builder a targeted fix turn?</div>'
        '</div>'
        '</div>'
        '</div>'
    )


def build_composer(narrow=False):
    picks = (
        '<span class="pick">Sonnet 4.6<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
        if narrow else
        '<span class="pick">Sonnet 4.6<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
        '<span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg>Medium</span>'
        '<span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Full access</span>'
    )
    return (
        '<div class="p597-comp-wrap">'
        '<div class="p597-comp">'
        '<div class="p597-comp-tx">Ask anything, or @ a bot&hellip;</div>'
        '<div class="p597-comp-bar">'
        '<span class="icb" aria-label="Attach"><svg class="ic sm" aria-hidden="true"><use href="#i-clip"/></svg></span>'
        '<div class="p597-tseg" role="tablist" aria-label="Reply scope">'
        '<span class="on" role="tab" aria-selected="true">Team</span>'
        '<span role="tab" aria-selected="false">Solo</span>'
        '</div>'
        + picks +
        '<span class="send" style="margin-left:auto" aria-label="Send"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
        '</div>'
        '</div>'
        '</div>'
    )


# ---------------------------------------------------------------------------
# 4. TOC & Section HTML
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#crew-project-setup">Crew · Per-project setup &amp; Chief of Staff proposal</a>'
TOC_MARKER = '<a href="#crew-thread-bot-results">'
TOC_LINKS = (
    '<a href="#crew-thread-bot-results">Crew &middot; Bot result timeline cards (Done, Failed, Stopped)</a>'
    '<a href="#crew-thread-bot-results-narrow">Crew &middot; Bot result timeline cards, narrow window (640 px)</a>'
)

SEC_ANCHOR = '<section id="crew-project-setup">'
SEC_MARKER = '<section id="crew-thread-bot-results">'

SEC_BOT_RESULTS = (
    '<section id="crew-thread-bot-results">'
    '<h2>Crew &middot; Bot result timeline cards (Done, Failed, Stopped) <span class="sbb-label">Planned</span></h2>'
    '<p>Structured <code>crew.bot_result</code> timeline cards for <code>orbyn-dev/orbyn-engineering#3166</code> '
    'across all 3 terminal states in a Chief of Staff thread: <b>Done</b> (24px BotFace, bot name, worktree pill, '
    'mono task id, green <code>Done</code> pill, <code>Open session</code> PanelHost tab button, concise summary, '
    'and collapsible <code>Full summary</code> disclosure), <b>Failed</b> (error halo, red <code>Failed</code> pill, '
    'error surface, and <code>Open session</code>), and <b>Stopped</b> (muted <code>Stopped</code> pill, quiet note, '
    'and <code>Open session</code>). Chief of Staff&#39;s synthesized reply follows directly below; the internal '
    '<code>&lt;crew-bot-results trust=&quot;data&quot;&gt;</code> auto-wake prompt is folded and never shown as a raw '
    'user bubble or minimap turn. Light, Dark, and Dim adaptive tokens only; static terminal dots obey reduced-motion '
    'and never pulse on red.</p>'
    '<div class="stage"><div class="app uni has-side p605-win">'
    + titlebar_html(collapsed=False) +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
    + sidebar_html() +
    '<div class="p597-tcol p600-tcol">'
    + build_thread_topbar(narrow=False)
    + build_transcript_body(narrow=False)
    + build_composer(narrow=False) +
    '</div>'
    '</div>'
    '</div></div>'
    '</section>'
)

SEC_BOT_RESULTS_NARROW = (
    '<section id="crew-thread-bot-results-narrow">'
    '<h2>Crew &middot; Bot result timeline cards, narrow window (640 px) <span class="sbb-label">Planned</span></h2>'
    '<p>Narrow-window (<code>640px</code>) layout for <code>crew.bot_result</code> timeline cards '
    '(<code>orbyn-dev/orbyn-engineering#3166</code>): below <code>640px</code>, each card header wraps '
    'cleanly into an identity row (24px BotFace, bot name, worktree pill, task id) and a full-width action row '
    '(status pill left, <code>Open session</code> right), while the body aligns flush at <code>12px</code> '
    'horizontal padding with <code>overflow-wrap: anywhere</code> so long summaries, file paths, and error '
    'messages never crush pills or cause horizontal overflow.</p>'
    '<div class="stage"><div class="app uni has-side collapsed p605-narrow">'
    + titlebar_html(collapsed=True) +
    '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">'
    '<div class="p597-tcol p600-tcol">'
    + build_thread_topbar(narrow=True)
    + build_transcript_body(narrow=True)
    + build_composer(narrow=True) +
    '</div>'
    '</div>'
    '</div></div>'
    '</section>'
)


def main():
    with open(ENG_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out = src
    changes = 0

    out, c = rep_once(out, CSS_ANCHOR, CSS_BLOCK)
    changes += c

    out, c = insert_before_if_missing(out, TOC_MARKER, TOC_ANCHOR, TOC_LINKS)
    changes += c

    out, c = insert_before_if_missing(
        out,
        SEC_MARKER,
        SEC_ANCHOR,
        SEC_BOT_RESULTS + SEC_BOT_RESULTS_NARROW,
    )
    changes += c

    sec_count, byte_len = check_html_file(
        "engineer-designs.html",
        out,
        ["crew-thread-bot-results", "crew-thread-bot-results-narrow"],
        require_zero_bal=True,
    )
    print(
        f"engineer-designs.html: changes={changes}, sections={sec_count}, "
        f"bytes={byte_len:,} (< {MAX_BYTES:,}), dry_run={DRY}"
    )

    if not DRY and changes > 0:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(out)
        print("Wrote artifacts/engineer-designs.html")


if __name__ == "__main__":
    main()
