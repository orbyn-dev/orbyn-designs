#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 601: Sync #crew-thread-chief-of-staff to native PanelHost right-panel Bot Session tab.

Updates `#crew-thread-chief-of-staff` (plus its TOC entry) in `artifacts/engineer-designs.html`
to reflect the signed-off native `PanelHost` right-panel Bot Session tab (`feat/crew-bot-panel-tab`,
zero floating drawer or scrim):
1. `44px` browser-style `PanelHost` tab strip at the top of the right pane aligned with the
   thread topbar: active `[<BotFace 14px> Builder ×]`, inactive `[<BotFace 14px> Reviewer]`
   and `[Changes]`, plus right-side native controls `[+]` | `[···]` `[⤢]` `[×]`.
2. Flush compact sub-header below tab bar (`24px` Builder BotFace + `Builder` + `Building app`
   pill + flush-right quiet icons `Info`, `View diff`, `Stop` — no duplicate close `×`).
3. Collapsible 1-line mono metadata strip (`Codex · GPT-5.4 · Isolated worktree`) + expanded/
   queued metadata (`Context: Not reported yet`, `Queued state: Waiting to start`, zero fake `12%` bar).
4. Live scrollable `(thread, bot)` transcript + compact tool calls + bottom direct composer
   (`Message Builder…` + `↑`).
5. Removes the obsolete `"Docked 360px right slot · overlays with subtle scrim when Changes is open"`
   footer note.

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
    return src.replace(old, new), 1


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
# Shared SVG / BotFace helpers (matching Pass 597/600)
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


def crew_sidebar_v2(selected_bot="build", proj_name="orbyn-engineering"):
    b1_cls = "p598-nbot p597-anim-working on" if selected_bot == "build" else "p598-nbot p597-anim-working"
    project_body = (
        '<div class="p598-th-row">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-down"/></svg>'
        f'{bot_face("chief", "sz-16")}'
        '<span class="nm">Fix login redirect</span>'
        '<span class="p582-dot ink" title="Running"></span>'
        '</div>'
        '<div class="p598-nbots">'
        f'<div class="{b1_cls}">{bot_face("build", "sz-16")}<span class="nm">Builder</span><span class="p598-nbot-pill">Building</span></div>'
        f'<div class="p598-nbot p597-anim-idle">{bot_face("review", "sz-16")}<span class="nm">Reviewer</span><span class="p598-nbot-pill muted">Queued</span></div>'
        '</div>'
        '<div class="p598-th-row">'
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
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
        f'<div class="p598-sproj"><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg><span class="nm">{proj_name}</span><span class="p598-proj-add" aria-label="New thread in {proj_name}"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
        + project_body +
        '<div class="p598-sproj" style="margin-top:6px"><svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg><span class="nm">orbyn-compute</span></div>'
        '<div class="p597-sfoot">'
        '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
        '</div>'
        '</aside>'
    )


# ---------------------------------------------------------------------------
# 1. Scoped .p601-* CSS (Native PanelHost Bot Session Tab)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 601: Native PanelHost Bot Session Tab */"
CSS_ANCHOR = (
    ".p600-scrim-note{font-size:11px;color:var(--t3);padding:4px 14px 6px;"
    "border-top:1px solid var(--line);background:var(--bg);flex:none}\n"
    "</style>"
)
CSS_BLOCK = (
    ".p600-scrim-note{font-size:11px;color:var(--t3);padding:4px 14px 6px;"
    "border-top:1px solid var(--line);background:var(--bg);flex:none}\n"
    f"{CSS_MARKER}\n"
    ".p597-face.sz-14{width:14px;height:14px}\n"
    ".p601-panel{width:380px;background:var(--main);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}\n"
    ".p601-rtabs{height:44px;padding:8px 8px 0;background:var(--bg);border-bottom:1px solid var(--line);display:flex;align-items:flex-end;gap:2px;flex:none;min-width:0}\n"
    ".p601-rtab{height:30px;padding:0 8px;border-radius:7px 7px 0 0;display:inline-flex;align-items:center;gap:5px;font-size:12px;color:var(--t3);min-width:0;white-space:nowrap;flex:none;position:relative}\n"
    ".p601-rtab.on{height:31px;margin-bottom:-1px;padding:0 6px 0 9px;background:var(--main);color:var(--t1);font-weight:500;box-shadow:inset 1px 0 0 var(--line),inset -1px 0 0 var(--line),inset 0 1px 0 var(--line);z-index:1}\n"
    ".p601-rtab .x{width:16px;height:16px;border-radius:4px;display:inline-grid;place-items:center;color:var(--t4);flex:none}\n"
    ".p601-rtab.on .x{color:var(--t2)}\n"
    ".p601-rtab .x .ic{width:11px;height:11px}\n"
    ".p601-rctrls{margin-left:auto;display:inline-flex;align-items:center;gap:1px;padding-bottom:5px;flex-shrink:0}\n"
    ".p601-rctrls .icb{width:22px;height:22px;border-radius:6px}\n"
    ".p601-rsep{width:1px;height:14px;background:var(--line2);margin:0 3px;flex:none}\n"
    ".p601-subhd{height:44px;min-height:44px;padding:0 10px 0 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:8px;flex:none;background:var(--main)}\n"
    ".p601-dstrip{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 14px;border-bottom:1px solid var(--line);background:var(--bg);font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3);flex:none;min-width:0}\n"
    ".p601-dstrip span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 2. TOC + Upgraded #crew-thread-chief-of-staff
# ---------------------------------------------------------------------------

TOC_OLD = '<a href="#crew-thread-chief-of-staff">Crew · Chief of Staff thread &amp; Bot Session drawer</a>'
TOC_NEW = '<a href="#crew-thread-chief-of-staff">Crew · Chief of Staff thread &amp; Bot Session panel tab</a>'

SEC_MARKER = 'class="p601-panel"'

NEW_SEC_THREAD = (
    '<section id="crew-thread-chief-of-staff">'
    '<h2>Crew · Chief of Staff thread &amp; Bot Session panel tab <span class="sbb-label">Beta</span></h2>'
    '<p>Native <code>PanelHost</code> right-panel Bot Session tab (<code>feat/crew-bot-panel-tab</code>, zero floating drawer or scrim): '
    '<code>44px</code> browser-style <code>PanelHost</code> tab strip at the top of the right pane aligned with the thread topbar '
    '(active <code>[&lt;BotFace 14px&gt; Builder ×]</code>, inactive <code>[&lt;BotFace 14px&gt; Reviewer]</code> and <code>[Changes]</code>, '
    'plus right-side native controls <code>[+] | [···] [⤢] [×]</code>), flush compact sub-header below the tab bar '
    '(<code>24px</code> Builder BotFace, <code>Builder</code>, <code>Building app</code> pill, quiet <code>Info</code> / <code>View diff</code> / <code>Stop</code> '
    'icon actions with no duplicate close <code>×</code>), collapsible 1-line mono metadata strip '
    '(<code>Codex · GPT-5.4 · Isolated worktree</code>) + expanded/queued metadata '
    '(<code>Context: Not reported yet</code>, <code>Queued state: Waiting to start</code>, zero fake <code>12%</code> bar), '
    'live scrollable <code>(thread, bot)</code> transcript with direct user bubble and compact tool calls, '
    'and bottom direct composer (<code>Message Builder…</code> + flush-right <code>↑</code>).</p>'
    '<div class="stage"><div class="app uni has-side">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr) 380px">'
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

    '<aside class="p601-panel" aria-label="Right inspector panel">'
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
    '<span class="p597-fpill"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
    '</div>'
    '<div class="p600-dhd-acts">'
    '<span class="icb on" style="width:26px;height:26px" role="button" aria-label="Toggle session details" title="Info"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg></span>'
    '<span class="icb" style="width:26px;height:26px" role="button" aria-label="View diff" title="View diff"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg></span>'
    '<span class="icb" style="width:26px;height:26px;color:var(--red)" role="button" aria-label="Stop bot" title="Stop"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg></span>'
    '</div>'
    '</div>'

    '<div class="p601-dstrip" role="button" aria-expanded="true" aria-label="Session metadata">'
    '<span>Codex · GPT-5.4 · Isolated worktree</span>'
    '<svg class="ic sm" style="width:12px;height:12px;color:var(--t4);flex:none" aria-hidden="true"><use href="#i-down"/></svg>'
    '</div>'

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

    '<div class="p600-dcomp">'
    '<div class="p600-dcomp-inp">Message Builder…</div>'
    '<span class="p600-dcomp-send" role="button" aria-label="Send message to Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg></span>'
    '</div>'
    '</aside>'

    '</div>'
    '</div></div></section>'
)


def process_engineer(eng_in):
    out = eng_in
    changes = 0

    if CSS_MARKER not in out:
        out, c = rep_once(out, CSS_ANCHOR, CSS_BLOCK)
        changes += c

    out, c = rep_once(out, TOC_OLD, TOC_NEW)
    changes += c

    cur_thread_sec = extract_section(out, "crew-thread-chief-of-staff")
    if SEC_MARKER not in cur_thread_sec:
        out, c = rep_once(out, cur_thread_sec, NEW_SEC_THREAD)
        changes += c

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
    return out, changes, total_secs, byte_len


def main():
    eng_in = open(ENG_PATH, encoding="utf-8").read()
    eng_out, eng_chg, eng_cnt, eng_bytes = process_engineer(eng_in)

    if DRY:
        print(
            f"[dry-run] pending changes: {eng_chg} "
            f"(engineer: {eng_cnt} sections / {eng_bytes:,} B)"
        )
        return

    if eng_out != eng_in:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(eng_out)

    print(
        f"Applied {eng_chg} changes "
        f"(engineer: {eng_cnt} sections / {eng_bytes:,} B)"
    )


if __name__ == "__main__":
    main()
