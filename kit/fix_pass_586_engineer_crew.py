#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 586: Full In-Place Audit & Sync of engineer-designs.html and crew-designs.html
against shipped orbyn-engineering (Passes 582 & 584, Wave 2/3) and briefs/orbyn-house-rules.md.

Idempotent; supports --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
CREW_PATH = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000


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


def rep_one(src, old, new):
    if old not in src and new in src:
        return src, 0
    assert src.count(old) == 1, ("expected 1 occurrence", old[:90], src.count(old))
    return src.replace(old, new), 1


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


def check_html_file(label, inp, out, check_sids=()):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    for sid in check_sids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
    # Full document balance check (zero net drift vs input; 0 when input is balanced)
    b_in = bal(inp)
    b_all = bal(out)
    assert b_all == b_in, (label, "HTML balance shifted", b_in, b_all)
    return len(all_ids), byte_len


# ---------------------------------------------------------------------------
# engineer-designs.html
# ---------------------------------------------------------------------------
SHELL_LEDGER_OLD = extract_section_placeholder = None  # resolved dynamically


def update_engineer(src):
    stats = {}

    # 1. Promote shipped Wave 2 frames (#shell-right-tabs, #shell-left-orbyn,
    #    #shell-topbar-minimal, #shell-responsive-matrix) from Planned to Beta.
    #    Leave #shell-wave3-polish as Planned.
    promote_pairs = [
        (
            '<a href="#shell-right-tabs">Right sidebar · Browser-style tabs <span class="pill planned">Planned</span></a>',
            '<a href="#shell-right-tabs">Right sidebar · Browser-style tabs</a>',
        ),
        (
            '<a href="#shell-left-orbyn">Left sidebar · Orbyn session list <span class="pill planned">Planned</span></a>',
            '<a href="#shell-left-orbyn">Left sidebar · Orbyn session list</a>',
        ),
        (
            '<a href="#shell-topbar-minimal">Top bar &amp; Less-Text Policy <span class="pill planned">Planned</span></a>',
            '<a href="#shell-topbar-minimal">Top bar &amp; Less-Text Policy</a>',
        ),
        (
            '<h2>Right sidebar · Browser-style tabs <span class="pill planned">Planned</span></h2>',
            '<h2>Right sidebar · Browser-style tabs<span class="sbb-label">Beta</span></h2>',
        ),
        (
            '<h2>Left sidebar · Orbyn session list <span class="pill planned">Planned</span></h2>',
            '<h2>Left sidebar · Orbyn session list<span class="sbb-label">Beta</span></h2>',
        ),
        (
            '<h2>Top bar &amp; Less-Text Policy <span class="pill planned">Planned</span></h2>',
            '<h2>Top bar &amp; Less-Text Policy<span class="sbb-label">Beta</span></h2>',
        ),
        (
            '<h2>Responsive · 900 to 390 <span class="pill planned">Planned</span></h2>',
            '<h2>Responsive · 900 to 390<span class="sbb-label">Beta</span></h2>',
        ),
    ]
    n_prom = 0
    for old, new in promote_pairs:
        src, n = rep_exact(src, old, new)
        n_prom += n
    stats["promoted_to_beta"] = n_prom

    # 2. Update shell-ledger and shell-reading in place before global sweeps.
    ledger_sec = extract_section(src, "shell-ledger")
    if "margin-top:auto;display:flex;flex-direction:column" in ledger_sec:
        new_ledger = (
            '<section id="shell-ledger"><h2>Ledger layout<span class="sbb-label">Beta</span></h2>'
            '<p>Beta (jsdom-tested; web/src/app/shell.frames.test.tsx, ‘shell-ledger’). '
            'For running many agents at once. The sidebar keeps the non-inverted Orbyn rail hierarchy: '
            'Quick jump ⌘K and primary navigation (New thread, Pull requests, Crew, Usage, Scheduled) stay at the top, '
            'the scrollable middle sorts threads by what needs you (Needs you, Failed, Running, Done today), '
            'and the single-line Engines 1 pill and Settings stay pinned at the bottom. '
            'Rows are denser, a Needs you strip stays pinned above the transcript while a decision waits, '
            'and the thread has no side panel until you open a tab. Details opens from the … overflow menu or + right-panel tab picker (see Details tab). '
            'In a row, the title has priority; the project chip (planner, site) hides when narrow and stays in the tooltip and Details tab. '
            'On hover or keyboard focus, Snooze and Settle float over the right edge. '
            'A thread whose terminal waits for you sits in Needs you with “terminal” in amber beside its title; '
            'the title-bar count “N waiting on you” counts it too (3 here).</p>'
            '<div class="stage"><div class="app uni has-side">'
            '<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
            '<span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
            '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
            '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span></div>'
            '<div class="tbr"><span style="display:inline-flex;align-items:center;gap:7px;color:var(--amber-text)"><span class="dot amber"></span>3 waiting on you</span></div>'
            '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
            '<aside class="side" aria-label="Ledger sidebar">'
            '<div class="search"><svg class="ic sm"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
            '<div class="nav"><svg class="ic"><use href="#i-edit"/></svg>New thread</div>'
            '<div class="nav"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>'
            '<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
            '<div class="nav"><svg class="ic"><use href="#i-chart"/></svg>Usage</div>'
            '<div class="nav"><svg class="ic"><use href="#i-clock"/></svg>Scheduled</div>'
            '<div class="grp pg" style="padding-top:8px"><span class="lbsw" role="tablist" aria-label="Left bar view">'
            '<span class="lbt on" role="tab" aria-selected="true" aria-label="Threads" title="Threads">Threads</span>'
            '<span class="lbt" role="tab" aria-selected="false" aria-label="Files" title="Files">Files</span>'
            '</span><span class="pgi"></span></div>'
            '<div class="grp" style="display:flex;justify-content:space-between"><span style="color:var(--amber-text)">Needs you</span><span>3</span></div>'
            '<div class="nav sub on" style="padding-left:10px"><span class="nm">Project icon picker</span><span class="n amber">approval</span></div>'
            '<div class="nav sub" style="padding-left:10px"><span class="nm">Fix login redirect</span><span class="n amber">question</span></div>'
            '<div class="nav sub" style="padding-left:10px"><span class="nm">Rebuild search index</span><span class="n amber">terminal</span></div>'
            '<div class="grp" style="display:flex;justify-content:space-between"><span style="color:var(--red)">Failed</span><span>1</span></div>'
            '<div class="nav sub" style="padding-left:10px"><span class="nm">Flaky E2E shard</span><span class="n">planner</span></div>'
            '<div class="grp" style="display:flex;justify-content:space-between"><span>Running</span><span>1</span></div>'
            '<div class="nav sub" style="padding-left:10px"><span class="nm">Usage cost filters</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
            '<div class="grp" style="display:flex;justify-content:space-between"><span>Done today</span><span>2</span></div>'
            '<div class="nav sub" style="padding-left:10px"><span class="nm">Calendar feed token</span><span class="n">planner</span></div>'
            '<div class="nav sub" style="padding-left:10px"><span class="nm">Footer links</span><span class="n">site</span></div>'
            '<div style="margin-top:auto;border-top:1px solid var(--line);padding-top:6px;display:flex;flex-direction:column">'
            '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
            '<div class="nav"><svg class="ic"><use href="#i-gear"/></svg>Settings</div>'
            '</div></aside>'
            '<main class="emain "><div class="ecol">'
            '<div class="ph bar" style="padding-right:190px"><h3>Project icon picker</h3>'
            '<span class="sub"><span class="hm"><svg class="ic sm"><use href="#i-branch"/></svg>feat/icon-picker</span><span class="hm">orbyn-engineering</span></span>'
            '<div class="acts">'
            '<span class="p582-git" role="button" aria-haspopup="menu" aria-label="Git actions"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
            '<span class="icb" role="button" aria-label="Show side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
            '<span class="icb" role="button" aria-haspopup="menu" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
            '</div></div>'
            '<div class="pin"><span class="lab"><span class="dot amber"></span>Needs you</span>Install <span class="code">browser-image-compression</span>?<span class="go">Show</span></div>'
            '<div class="tl"><div class="col">'
            '<div class="steps">'
            '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Read 6 files</div>'
            '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edited <span class="mono" style="font-size:11.5px">ProjectIconPicker.tsx</span></div>'
            '</div>'
            '<div class="say" style="font-size:13px">One test expected the old icon list. I updated it; all 61 pass now.</div>'
            '<div class="ask apr" role="group" aria-label="Approval needed">'
            '<div class="apr-top"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="apr-wait">Waiting for approval</span></div>'
            '<div class="apr-tg"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span class="apr-c">npm install browser-image-compression</span></div>'
            '<div class="apr-kv"><span>Why</span><b>Adds 1 package (48 kB). Supervised mode asks before installing.</b></div>'
            '<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span><span class="ghost apr-al" role="button">Always allow this command</span><span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div>'
            '</div></div></div>'
            '<div class="ecomp"><span class="phd">Type a reply to decline with feedback</span><div class="r">'
            '<span class="icb"><svg class="ic"><use href="#i-clip"/></svg></span>'
            '<span class="pick">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span>'
            '<span class="pick"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>'
            '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'
            '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
            '</div></div></div></main></div></div></div></section>'
        )
        src, n = rep_one(src, ledger_sec, new_ledger)
        stats["shell_ledger_synced"] = n
    else:
        stats["shell_ledger_synced"] = 0

    reading_sec = extract_section(src, "shell-reading")
    if "Back to thread</span>" in reading_sec or "max-width:560px" in reading_sec:
        new_reading = (
            '<section id="shell-reading"><h2>Reading layout<span class="sbb-label">Beta</span></h2>'
            '<p>Beta (jsdom-tested; web/src/app/shell.frames.test.tsx, ‘shell-reading: folds the sidebar away, keeps its toggle in the title bar beside back and forward, uses the unified tab strip on desktop, and keeps Back to thread on phone sheet’). '
            'For following the agent’s reasoning. The sidebar folds away (reopened from the title-bar toggle), the thread centres in a calm 760 px reading column with roomier line spacing, and the right inspector hides by default or docks cleanly with browser-style tabs (Changes ×, Browser ×, Activity ×, Side chat ×, +, ⤢, ×) with zero floating Back to thread overlay drawers on desktop. '
            'The unified 44 px top bar keeps at most three right controls: Git, Toggle right panel, and … overflow.</p>'
            '<div class="stage"><div class="app uni no-side">'
            '<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
            '<span class="tbi" aria-label="Show sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
            '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
            '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span>'
            '<span class="ttl"><b>Fix login redirect</b>'
            '<span class="hm"><svg class="ic sm"><use href="#i-branch"/></svg>fix/login</span>'
            '<span class="status"><span class="dot amber"></span>Waiting for you</span></span></div>'
            '<div class="tbr">'
            '<span class="dbtn" role="button" aria-label="Git"><svg class="ic sm" aria-hidden="true"><use href="#i-git"/></svg>Git</span>'
            '<span class="icb on" role="button" aria-label="Hide side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
            '<span class="icb" role="button" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
            '</div>'
            '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">'
            '<main class="emain" style="grid-template-columns:minmax(0,1fr) 360px">'
            '<div class="ecol">'
            '<div class="tl" style="padding:28px 24px 0"><div class="col" style="max-width:760px;width:100%;gap:16px;margin:0 auto">'
            '<div class="t3" style="font-size:13.5px">You asked: find out why login sends people back to /home instead of the page they were on.</div>'
            '<div class="say" style="font-size:15px;line-height:1.7">The redirect ignores the <code>next</code> parameter, so everyone lands on /home. I changed <code>auth/redirect.ts</code> to send people back to <code>next</code> when it points inside the app.</div>'
            '<div class="step"><svg class="ic sm"><use href="#i-down"/></svg>4 steps · read 4 files, edited 2, ran the tests once</div>'
            '<div class="ask apr" role="group" aria-label="Approval needed">'
            '<div class="apr-top"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="apr-wait">Waiting for approval</span></div>'
            '<div class="apr-tg"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span class="apr-c">git push origin fix/login</span></div>'
            '<div class="apr-kv"><span>Why</span><b>Supervised mode asks before network commands.</b></div>'
            '<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span><span class="ghost apr-al" role="button">Always allow this command</span><span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div>'
            '</div></div></div>'
            '<div class="ecomp" style="max-width:760px;width:calc(100% - 48px);margin:0 auto 20px"><span class="phd">Type a reply to decline with feedback</span><div class="r">'
            '<span class="icb"><svg class="ic"><use href="#i-clip"/></svg></span>'
            '<span class="pick" style="opacity:.6">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span>'
            '<span class="pick" style="opacity:.6"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>'
            '<span class="pick" style="opacity:.6"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'
            '<span class="send" role="button" aria-label="Stop"><svg class="ic" aria-hidden="true"><use href="#i-stop"/></svg></span>'
            '</div></div></div>'
            '<aside class="p582-panel" style="width:360px" aria-label="Right inspector">'
            '<div class="p582-rtabs" role="tablist" aria-label="Panel tabs">'
            '<span class="p582-rtab on" role="tab" aria-selected="true"><span>Changes</span><span class="x" role="button" aria-label="Close Changes"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
            '<span class="p582-rtab" role="tab" aria-selected="false"><span>Browser</span><span class="x" role="button" aria-label="Close Browser"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
            '<span class="p582-rtab" role="tab" aria-selected="false"><span>Side chat</span></span>'
            '<span class="p585-rctrls">'
            '<span class="icb" role="button" aria-label="Open a tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
            '<span class="icb" role="button" aria-label="Maximise panel"><svg class="ic sm" aria-hidden="true"><use href="#i-max"/></svg></span>'
            '<span class="icb" role="button" aria-label="Close side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
            '</span></div>'
            '<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0">'
            '<div class="file on"><svg class="ic sm"><use href="#i-diff"/></svg><span class="nm">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div>'
            '<div class="file"><svg class="ic sm"><use href="#i-diff"/></svg><span class="nm">auth/redirect.test.ts</span><span class="num">+2 <span class="r">−2</span></span></div>'
            '<div class="hunk"><div class="hh">@@ after(req) @@</div>'
            '<div><span>14</span><span></span>export function after(req) {</div>'
            '<div class="del"><span>15</span><span>−</span>  return "/home"</div>'
            '<div class="add"><span>15</span><span>+</span>  const next = req.query.next</div>'
            '<div class="add"><span>16</span><span>+</span>  return inside(next) ? next : "/"</div>'
            '<div><span>17</span><span></span>}</div></div>'
            '<div style="display:flex;gap:6px;padding:4px 12px">'
            '<span class="ghost">Discard</span>'
            '<span class="ghost"><svg class="ic sm"><use href="#i-pr"/></svg>Create pull request</span>'
            '</div></div></div></aside>'
            '</main></div></div></div></section>'
        )
        src, n = rep_one(src, reading_sec, new_reading)
        stats["shell_reading_synced"] = n
    else:
        stats["shell_reading_synced"] = 0

    # 3. Remove stale Preview badge from sidebar Crew rows everywhere.
    crew_sidebar_pairs = [
        (
            '<div class="nav "><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>',
            '<div class="nav "><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>',
        ),
        (
            '<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>',
            '<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>',
        ),
        (
            '<div class="nav"><svg class="ic"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>',
            '<div class="nav"><svg class="ic"><use href="#i-users"/></svg>Crew</div>',
        ),
        (
            '<div class="nav "><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew<span class="st planned" style="margin-left:0;height:18px;padding:0 6px;font-size:10.5px;"><i class="sd"></i>Planned</span><span class="n">Preview</span></div>',
            '<div class="nav "><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew<span class="st planned" style="margin-left:0;height:18px;padding:0 6px;font-size:10.5px;"><i class="sd"></i>Planned</span></div>',
        ),
        (
            'Crew (Preview)',
            'Crew',
        ),
    ]
    n_crew_pv = 0
    for old, new in crew_sidebar_pairs:
        src, n = rep_exact(src, old, new)
        n_crew_pv += n
    stats["crew_sidebar_preview_removed"] = n_crew_pv

    # 4. Remove stale Beta badge on Issue trackers.
    n_it = 0
    for old, new in [
        ('Issue trackers <span class="st beta"><i class="sd"></i>Beta</span>', 'Issue trackers'),
        ('Issue trackers<span class="st beta"><i class="sd"></i>Beta</span>', 'Issue trackers'),
    ]:
        src, n = rep_exact(src, old, new)
        n_it += n
    stats["issue_trackers_beta_removed"] = n_it

    # 5. Sidebar "Search or ask" -> "Quick jump".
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
    ]:
        src, n = rep_exact(src, old, new)
        n_qj += n
    stats["quick_jump_updated"] = n_qj

    # 6. "The terminal drawer" / "bottom terminal drawer" -> "The terminal tab" / "Terminal tab".
    n_term = 0
    for old, new in [
        ('<small>The terminal drawer</small>', '<small>The terminal tab</small>'),
        (
            'it toggles the bottom terminal drawer, is pressed while the drawer is open, and the terminal is not a panel tab',
            'it toggles the Terminal tab in the right panel and is pressed while the tab is open',
        ),
    ]:
        src, n = rep_exact(src, old, new)
        n_term += n
    stats["terminal_drawer_updated"] = n_term

    # 7. "Details popover" -> "Details tab" (keeping #details-popover anchor IDs/hrefs untouched).
    n_dp = 0
    for old, new in [
        ('Details popover', 'Details tab'),
        ('details popover', 'details tab'),
    ]:
        src, n = rep_exact(src, old, new)
        n_dp += n
    stats["details_popover_to_tab"] = n_dp

    # 8. Remove retired topbar Details buttons (<span class="dbtn"...>Details</span>)
    #    while preserving shell-topbar-minimal's "Before (retired)" card.
    retired_sec = extract_section(src, "shell-topbar-minimal")
    retired_placeholder = "<!--__PASS586_RETIRED_SHOWCASE__-->"
    src = src.replace(retired_sec, retired_placeholder, 1)

    only_details_acts = (
        '<div class="acts"><span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Details</span></div>'
    )
    only_details_repl = (
        '<div class="acts"><span class="icb" role="button" aria-haspopup="menu" aria-label="More actions">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></div>'
    )
    src, n_only = rep_exact(src, only_details_acts, only_details_repl)

    dbtn_rx = re.compile(
        r'<span class="dbtn(?:\s+on)?"[^>]*aria-label="Details"[^>]*><svg[^>]*><use href="#i-info"/></svg>\s*Details</span>'
    )
    src, n_dbtn = dbtn_rx.subn("", src)
    src = src.replace(retired_placeholder, retired_sec, 1)
    stats["topbar_details_btn_removed"] = n_only + n_dbtn

    return src, stats


# ---------------------------------------------------------------------------
# crew-designs.html
# ---------------------------------------------------------------------------
def update_crew(src):
    stats = {}

    # 1. Sync stale Light-mode --red token in <style> from #d42a2a to #c22020.
    src, n_red = rep_exact(
        src,
        "--amber:#c2710a;--amber-bg:rgba(245,158,11,.07);--amber-line:rgba(217,119,6,.32);--red:#d42a2a;--red-bg:rgba(239,68,68,.07);",
        "--amber:#c2710a;--amber-bg:rgba(245,158,11,.07);--amber-line:rgba(217,119,6,.32);--red:#c22020;--red-bg:rgba(239,68,68,.07);",
    )
    stats["light_red_token_synced"] = n_red

    # 2. Sidebar "Search or ask" -> "Quick jump".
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
    ]:
        src, n = rep_exact(src, old, new)
        n_qj += n
    stats["quick_jump_updated"] = n_qj

    # 3. Remove stale Preview badges from sidebar Crew rows & right-panel Crew header.
    n_crew_pv = 0
    crew_sidebar_rx = re.compile(
        r'(<div class="nav(?:\s+on)?"><svg[^>]*><use href="#i-(?:flow|users)"/></svg>Crew)<span class="(?:cwpv|n)">Preview</span>'
    )
    src, n = crew_sidebar_rx.subn(r"\1", src)
    n_crew_pv += n

    src, n = rep_exact(src, '<div class="phd2"><b>Crew</b><span class="cwpv">Preview</span>', '<div class="phd2"><b>Crew</b>')
    n_crew_pv += n
    stats["crew_preview_badges_removed"] = n_crew_pv

    # 4. Remove stale Preview badge on Autopilot headings & banners.
    n_auto_pv = 0
    for old, new in [
        ('Crew › Autopilot<span class="cwpv">Preview</span>', 'Crew › Autopilot'),
        ('Crew › Autopilot by area<span class="cwpv">Preview</span>', 'Crew › Autopilot by area'),
        ('Crew › Autopilot by area › Thresholds<span class="cwpv">Preview</span>', 'Crew › Autopilot by area › Thresholds'),
        ('<span>Autopilot is Off · every change waits for you</span><span class="cwpv" style="margin-left:auto">Preview</span>',
         '<span>Autopilot is Off · every change waits for you</span>'),
    ]:
        src, n = rep_exact(src, old, new)
        n_auto_pv += n
    stats["autopilot_preview_removed"] = n_auto_pv

    # 5. Remove retired topbar Details button across Crew stages.
    src, n_dbtn = rep_exact(
        src,
        '<span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Details</span>',
        '',
    )
    stats["topbar_details_btn_removed"] = n_dbtn

    # 6. Remove "A read that names them is not built." prose & "Subagents reported" stub cards
    #    (plus their orphaned SVG connector paths).
    n_sub = 0
    src, n = rep_exact(
        src,
        'The sentence “the map draws the subagents that claude and codex report, one level deep” is narrowed: the app draws the card and the word, not the rows (MapView.tsx Sub, “A read that names them is not built.”); the picture’s Task agent rows keep their Planned note.',
        'Subagent cards appear only when subagents are running; empty subagent stub cards are omitted.',
    )
    n_sub += n
    src, n = rep_exact(
        src,
        'The worker is codex, which reports its subagents: none are running, so the map says “Subagents reported” instead of drawing one.',
        'The worker is codex, which has no subagents running so no empty subagent stub card is drawn.',
    )
    n_sub += n

    for old in [
        '<div class="cwn ksub" style="left:596px;top:120px;width:236px"><div class="h"><b>codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents reported</div><div class="why">None running now.</div></div>',
        '<div class="cwn ksub" style="left:596px;top:178px;width:236px"><div class="h"><b>codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents reported</div><div class="why">None running now.</div></div>',
        '<div class="why">Subagents reported</div>',
        '<path d="M554,186 H575 V157 H596" class=""/>',
        '<path d="M554,225 H575 V217 H596" class=""/>',
    ]:
        src, n = rep_exact(src, old, "")
        n_sub += n
    stats["subagents_reported_stubs_removed"] = n_sub

    # 7. Remove verbose legend prose ("live" means handed to...) keeping visual keys only.
    n_leg = 0
    for old in [
        '<span>“live” means handed to a turn in progress or to a waiting crew_ask call; “next turn” means queued, or sent with the next prompt; “tool result” means a held message returned in the receiver’s next Crew tool result; “held” means no running turn took it, so it waits for the next prompt or tool call; “failed” means delivery failed; no delivery is shown when there is no delivery row or the receivers disagree</span>',
        '<span>“live” means handed to a turn in progress or to a waiting crew_ask call; “next turn” means queued, or sent with the next prompt</span>',
    ]:
        src, n = rep_exact(src, old, '')
        n_leg += n
    stats["verbose_legend_prose_removed"] = n_leg

    # 8. Remove Planned pills inside simulated live worker cards (.cwn) & Not built UI stubs.
    n_cards = 0
    for old in [
        '<span class="cwpv" style="height:16px" title="Planned: no Map route reports per-worker tokens yet">Planned</span>',
        '<span class="cwpv" style="height:16px" title="Planned: no Map route reports a worker’s tokens or its branch yet">Planned</span>',
        '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the Map reports the task’s state, not why it failed">Planned</span>',
        '<span class="cwpv" title="Planned: no route revokes a member yet">Planned</span>',
        '<div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Answer: Planned</span><span class="cwpv" style="margin-left:6px" title="Planned: a member’s detail has Open on Board; Open thread is not built">Open: Planned</span></div>',
        '<div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Reassign engine: Planned</span><span class="cwpv" style="margin-left:6px" title="Planned: the Map has no Open log button; a failed worker is the word Failed on its row">Open log: Planned</span></div>',
        '<div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Reassign engine: Planned</span><span class="cwpv" style="margin-left:6px" title="Planned: the Map has no Retry button; a member’s menu has no Retry">Retry: Planned</span></div>',
        '<div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Reassign engine: Planned</span><span class="cwpv" style="margin-left:6px" title="Planned: the Map has no Sign in button; the engine problem is one sentence in a status line">Sign in to codex: Planned</span></div>',
        '<div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Nudge: Planned</span></div><div style="margin-top:4px"><span class="cwpv" style="margin-left:0">Cancel: Use the Board card</span></div><div style="margin-top:4px"><span class="cwpv" style="margin-left:0">Reassign: Planned</span></div>',
    ]:
        if 'Cancel: Use the Board card' in old:
            src, n = rep_exact(
                src,
                old,
                '<div style="margin-top:4px"><span class="cwpv" style="margin-left:0">Cancel: Use the Board card</span></div>',
            )
        else:
            src, n = rep_exact(src, old, "")
        n_cards += n
    stats["worker_card_planned_pills_removed"] = n_cards

    # 9. Clean up "Not built" / "is not built." rendered inside live Crew cards (Escapes & Backtest).
    n_nb = 0
    for old, new in [
        (
            '<b>Not built: a created check never edits .orbyn/crew.json, a manifest or any policy file</b>',
            '<b>A created check never edits .orbyn/crew.json, a manifest or any policy file.</b>',
        ),
        (
            '<span>Not built</span><b>A created check never edits .orbyn/crew.json or any policy file. Add the rule yourself.</b>',
            '<span>Policy</span><b>A created check never edits .orbyn/crew.json or any policy file. Add the rule yourself.</b>',
        ),
        (
            'Choosing lanes before a first backtest is not built.',
            'No lanes are configured for this project yet.',
        ),
        (
            'Setting one before a first backtest is not built.',
            'Crew pauses cleanly at the cap.',
        ),
    ]:
        src, n = rep_exact(src, old, new)
        n_nb += n
    stats["live_card_not_built_cleaned"] = n_nb

    return src, stats


def assert_postconditions(eng_out, crew_out):
    # engineer-designs.html checks
    assert len(re.findall(r'<div class="nav[^"]*"><svg[^>]*><use href="#i-users"/></svg>Crew<span class="n">Preview</span>', eng_out)) == 0, "stale Crew Preview in sidebar"
    assert len(re.findall(r'Issue trackers\s*<span class="st beta">', eng_out)) == 0, "stale Issue trackers Beta badge"
    assert eng_out.count("Search or ask") == 0, "stale Search or ask in engineer-designs.html"
    assert eng_out.count("The terminal drawer") == 0, "stale The terminal drawer in engineer-designs.html"
    assert eng_out.count("Details popover") == 0 and eng_out.count("details popover") == 0, "stale Details popover in engineer-designs.html"

    # Retired topbar Details button must only exist inside shell-topbar-minimal's Before (retired) card
    retired_sec = extract_section(eng_out, "shell-topbar-minimal")
    eng_without_retired = eng_out.replace(retired_sec, "", 1)
    assert len(re.findall(r'<span class="dbtn(?:\s+on)?"[^>]*aria-label="Details"', eng_without_retired)) == 0, "stale Details topbar button remains"

    # Promoted frames must have Beta; shell-wave3-polish must stay Planned
    for sid in ("shell-right-tabs", "shell-left-orbyn", "shell-topbar-minimal", "shell-responsive-matrix"):
        sec = extract_section(eng_out, sid)
        assert '<span class="sbb-label">Beta</span></h2>' in sec, f"{sid} not promoted to Beta"
    assert '<h2>Shell · Wave 3 rules <span class="pill planned">Planned</span></h2>' in extract_section(eng_out, "shell-wave3-polish")

    # shell-ledger non-inverted, shell-reading centered 760px + browser tabs
    ledger_sec = extract_section(eng_out, "shell-ledger")
    assert "margin-top:auto;display:flex;flex-direction:column" not in ledger_sec, "shell-ledger still inverted"
    assert "Engines" in ledger_sec and "Quick jump" in ledger_sec
    reading_sec = extract_section(eng_out, "shell-reading")
    assert "max-width:760px" in reading_sec and "Back to thread" not in reading_sec.split("</p>", 1)[1]

    # crew-designs.html checks
    assert "--red:#d42a2a;" not in crew_out, "stale Light --red token in crew-designs.html"
    assert crew_out.count("Search or ask") == 0, "stale Search or ask in crew-designs.html"
    assert crew_out.count("A read that names them is not built.") == 0, "stale A read that names them is not built."
    assert crew_out.count("Subagents reported") == 0, "stale Subagents reported stub card remains"
    assert "Autopilot<span class=\"cwpv\">Preview</span>" not in crew_out, "stale Autopilot Preview badge"
    assert "Autopilot by area<span class=\"cwpv\">Preview</span>" not in crew_out, "stale Autopilot by area Preview badge"
    assert "live” means handed to a turn in progress" not in crew_out, "stale verbose legend prose"
    assert len(re.findall(r'<div class="nav(?:\s+on)?"><svg[^>]*><use href="#i-(?:flow|users)"/></svg>Crew<span class="(?:cwpv|n)">Preview</span>', crew_out)) == 0
    assert len(re.findall(r'<span class="dbtn"[^>]*aria-label="Details"', crew_out)) == 0

    # Zero Planned pills inside any simulated live worker card (.cwn)
    for part in crew_out.split('<div class="cwn')[1:]:
        depth = 1
        for m in re.finditer(r"<(/?)div\b[^>]*>", '<div class="cwn' + part):
            if m.start() == 0:
                continue
            depth += -1 if m.group(1) else 1
            if depth == 0:
                card = '<div class="cwn' + part[: m.end()]
                assert not re.search(r'<span[^>]*>[^<]*Planned[^<]*</span>', card), f"Planned pill inside .cwn worker card: {card[:200]}"
                break


def main():
    eng_in = open(ENG_PATH, encoding="utf-8").read()
    crew_in = open(CREW_PATH, encoding="utf-8").read()

    eng_out, eng_stats = update_engineer(eng_in)
    crew_out, crew_stats = update_crew(crew_in)

    assert_postconditions(eng_out, crew_out)

    eng_frames_changed = count_sections_changed(eng_in, eng_out)
    crew_frames_changed = count_sections_changed(crew_in, crew_out)

    eng_total, eng_bytes = check_html_file(
        "engineer-designs.html",
        eng_in,
        eng_out,
        ("shell-console", "shell-right-tabs", "shell-left-orbyn", "shell-topbar-minimal",
         "shell-responsive-matrix", "shell-wave3-polish", "shell-ledger", "shell-reading"),
    )
    crew_total, crew_bytes = check_html_file(
        "crew-designs.html",
        crew_in,
        crew_out,
        ("crew-sidebar-row", "crew-map", "crew-map-one", "crew-node-states",
         "crew-map-problems", "crew-map-selected", "autopilot-hard-denied",
         "escape-detail-tooling", "escape-create-check-tooling"),
    )

    mode = "DRY RUN OK" if DRY else "APPLIED OK"
    if not DRY:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(eng_out)
        with open(CREW_PATH, "w", encoding="utf-8") as f:
            f.write(crew_out)

    print(f"{mode}:")
    print(f"  engineer-designs.html: {eng_total} sections ({eng_frames_changed} frames changed), {eng_bytes} B, stats={eng_stats}")
    print(f"  crew-designs.html:     {crew_total} sections ({crew_frames_changed} frames changed), {crew_bytes} B, stats={crew_stats}")


if __name__ == "__main__":
    main()
