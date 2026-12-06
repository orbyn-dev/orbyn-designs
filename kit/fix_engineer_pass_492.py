#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 492: add 3 Planned frames to artifacts/engineer-designs-2.html for
#2905 (narrow 640 px Repos popover) and #2929 (Scan dialog & NewThreadDialog
Branch name field):
  1. t3gap-repos-thread-popover-narrow (#2905)
  2. t3gap-repos-scan-dialog (#2929)
  3. t3gap-repos-new-thread-branch (#2929)
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

PIN_2905 = "Pass 492 (#2905)."
PIN_2929 = "Pass 492 (#2929)."
NEW_IDS = [
    "t3gap-repos-thread-popover-narrow",
    "t3gap-repos-scan-dialog",
    "t3gap-repos-new-thread-branch",
]


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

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


def ic(name, cls="ic sm", extra=""):
    attr = f" {extra}" if extra else ""
    return f'<svg class="{cls}" aria-hidden="true"{attr}><use href="#{name}"/></svg>'


def frame(fid, title, caption, body_html):
    return (
        f'<section id="{fid}">'
        f'<h2>{title}<span class="sbb-label">Planned</span></h2>'
        f"<p>{caption}</p>"
        f"{body_html}"
        f"</section>"
    )


def project_sidebar(settings_active=False, thread_working=False):
    term_pi = ic("i-term", "ic pi", 'style="color:var(--c1)"')
    first_thread_state = '<i class="spin" aria-label="Working"></i>' if thread_working else "now"
    first_thread_cls = "nav sub" if settings_active else "nav sub on"
    settings_cls = "nav on" if settings_active else "nav"
    return (
        '<aside class="side">'
        f'<div class="search">{ic("i-search")}Search or ask<kbd>⌘K</kbd></div>'
        f'<div class="nav">{ic("i-edit", "ic")}New thread</div>'
        f'<div class="nav">{ic("i-pr", "ic")}Pull requests</div>'
        f'<div class="nav">{ic("i-hash", "ic")}Issues</div>'
        f'<div class="nav">{ic("i-users", "ic")}Crew<span class="n">Preview</span></div>'
        f'<div class="nav">{ic("i-chart", "ic")}Usage</div>'
        f'<div class="nav">{ic("i-clock", "ic")}Scheduled tasks</div>'
        '<div class="grp" style="padding:10px 8px 3px">Tools</div>'
        f'<div class="nav tool">{ic("i-book", "ic")}Skills<span class="n">39</span></div>'
        '<div class="grp pg">'
        '<span class="lbsw" role="tablist" aria-label="Left bar view">'
        '<span class="lbt on" role="tab" aria-selected="true" aria-label="Threads" title="Threads">Threads</span>'
        '<span class="lbt" role="tab" aria-selected="false" aria-label="Files" title="Files">Files</span>'
        "</span>"
        '<span class="pgi">'
        f'<i role="button" aria-label="Search projects">{ic("i-search")}</i>'
        f'<i role="button" aria-label="Filter projects">{ic("i-sliders")}</i>'
        f'<i role="button" aria-label="Add project">{ic("i-plus")}</i>'
        "</span></div>"
        '<div class="nav pr">'
        f'{ic("i-down", "ic sm chv")}'
        f"{term_pi}"
        'orbyn<span class="t3" style="font-size:11px;margin-left:6px;white-space:nowrap">4 repos</span>'
        '<span class="n amber">1</span>'
        f'<span class="pa" role="button" aria-label="New thread in orbyn" title="New thread in orbyn">{ic("i-plus")}</span>'
        "</div>"
        f'<div class="{first_thread_cls}"><span class="nm">Fix login redirect</span><span class="n">{first_thread_state}</span></div>'
        '<div class="nav sub"><span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span></div>'
        '<div class="nav sub"><span class="nm">Usage cost filters</span><span class="n">1d</span></div>'
        '<div class="nav sub"><span class="nm">Settings scoped rows</span><span class="n">2d</span></div>'
        '<div class="nav sub"><span class="nm">Calendar feed token</span><span class="n">3h</span></div>'
        '<div class="nav sub"><span class="nm">Flaky E2E shard</span><span class="n" style="color:var(--red)">failed</span></div>'
        f'<div class="{settings_cls}" style="margin-top:auto">{ic("i-gear", "ic")}Settings</div>'
        "</aside>"
    )


def settings_projects_backdrop():
    rows = [
        ("orbyn-engineering", "~/Documents/Github/orbyn-engineering", "main", "Trusted", "", False),
        ("orbyn-planner", "~/Documents/Github/orbyn-planner", "feat/calendar", "Trusted", "", False),
        ("orbyn-docs", "~/Documents/Github/orbyn-docs", "main", "Trusted", "", False),
        ("orbyn-notes", "~/Documents/Github/orbyn-notes", "", "Folder", '<span class="ghost sm">Set up Git</span>', True),
    ]
    tbl_rows = []
    for name, path, branch, state, action, non_git in rows:
        mid = (
            '<span class="t3" style="font-size:12px">Not a Git repository</span>'
            if non_git
            else f'<span class="hm">{ic("i-branch")}<span>{branch}</span></span>'
        )
        tbl_rows.append(
            '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 132px 96px 28px">'
            f'<span>{ic("i-folder")}</span>'
            '<span style="display:flex;flex-direction:column;gap:2px;min-width:0">'
            f'<span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">{name}</b><span class="st"><i class="sd"></i>{state}</span></span>'
            f'<span class="mono t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{path}</span>'
            "</span>"
            f"<span>{mid}</span>"
            f"<span>{action}</span>"
            f'<span><span class="icb" role="button" aria-label="Repository menu for {name}">{ic("i-more")}</span></span>'
            "</div>"
        )
    return (
        '<div class="split">'
        '<div class="l">'
        f'<div class="search">{ic("i-search")}Find a setting</div>'
        '<div style="height:8px"></div>'
        '<div class="nav" style="height:28px">General</div>'
        '<div class="nav" style="height:28px">Appearance</div>'
        '<div class="nav" style="height:28px">Chat</div>'
        '<div class="nav" style="height:28px">Diffs &amp; pull requests</div>'
        '<div class="nav" style="height:28px">Keybindings</div>'
        '<div class="grp" style="padding:12px 8px 4px">Agents</div>'
        '<div class="nav" style="height:28px">Providers</div>'
        '<div class="nav" style="height:28px">Tools and connectors</div>'
        '<div class="nav" style="height:28px">Threads</div>'
        '<div class="nav" style="height:28px">Scheduled tasks</div>'
        '<div class="nav" style="height:28px">Crew</div>'
        '<div class="nav" style="height:28px">Secrets</div>'
        '<div class="grp" style="padding:12px 8px 4px">Code</div>'
        '<div class="nav on" style="height:28px">Projects</div>'
        '<div class="nav" style="height:28px">Source control</div>'
        '<div class="nav" style="height:28px">Worktrees</div>'
        '<div class="nav" style="height:28px">Maintenance</div>'
        '<div class="nav" style="height:28px">Labs</div>'
        '<div class="nav" style="height:28px">About</div>'
        '<div class="nav" style="height:28px">Archive</div>'
        "</div>"
        '<div class="r">'
        f'<div class="ph"><h3 style="font-size:18px">Projects</h3><span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">{ic("i-x", "ic")}</span></span></div>'
        '<div class="pad" style="gap:0px">'
        '<div class="scopebar" style="position:relative;z-index:2">'
        f'Applying settings for <span style="position:relative;display:inline-block"><span class="sel">orbyn{ic("i-down")}</span></span>'
        f' on <span style="position:relative;display:inline-block"><span class="sel">This Mac{ic("i-down")}</span></span>'
        "</div>"
        '<div class="srow"><div class="lab2"><b>Name</b></div><span class="tin" style="width:200px">orbyn</span></div>'
        '<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;gap:8px">Repositories <span class="st beta"><i class="sd"></i>Beta</span></div>'
        '<div class="t3" style="font-size:12.5px;padding-bottom:6px;max-width:640px">'
        "Repositories inside the project’s folder are part of it as soon as they are there. Add a folder to bring in one from somewhere else. A folder that is not trusted cannot join until you trust it."
        "</div>"
        f'<div class="tbl">{"".join(tbl_rows)}</div>'
        '<div style="display:flex;gap:8px;padding:10px 0">'
        f'<span class="ghost sm" role="button">{ic("i-plus")}Add folder{ic("i-down")}</span>'
        "</div></div></div></div>"
    )


def checkbox_checked(disabled=False):
    op = "opacity:.45;" if disabled else ""
    chk = ic("i-check2", "ic sm", 'style="width:12px;height:12px"')
    return (
        f'<span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;background:var(--t1);color:var(--main);{op}">'
        f"{chk}"
        "</span>"
    )


def checkbox_unchecked(disabled=False):
    bg = "var(--raise)" if disabled else "var(--main)"
    return f'<span style="display:inline-block;width:16px;height:16px;border-radius:5px;flex:none;border:1.5px solid var(--line2);background:{bg}"></span>'


def build_frame_1():
    """t3gap-repos-thread-popover-narrow (#2905)"""
    caption = (
        "Planned (#2905): compact <code>min(320px, calc(100vw - 24px))</code> (<code>320 px</code>) popover "
        "anchored under the <code>Repos 2</code> chip at <code>640 px</code> (matching <code>details-popover-narrow</code>; "
        "switches to the <code>t3gap-repos-phone</code> bottom sheet below <code>600 px</code>). Shows the task folder line, "
        "2 repository rows with single-line ellipsis on long names, paths and branches (full text in the tooltip), "
        "line-change counts, trust state, <code>×</code> Remove on the secondary repository, and "
        "<code>Add a repository to this thread…</code> with zero horizontal overflow. "
        "Names, paths and branches in the frame are samples. "
        f"{PIN_2905}"
    )

    popover = (
        '<div class="prpop" role="dialog" aria-label="Repositories" '
        'style="width:min(320px, calc(100vw - 24px));max-width:320px;right:240px;top:38px;padding:0">'
        '<div class="sc-pop" style="min-width:0">'
        '<div class="sc-head">Working in 2 repositories</div>'
        '<div class="sc-task" aria-label="Task folder">'
        '<span class="sc-l">Task folder</span>'
        '<code class="sc-path" title="~/Library/Application Support/Orbyn/threads/th_8f21/worktrees/platform-core">'
        "~/Library/Application Support/Orbyn/threads/th_8f21/worktrees/platform-core</code>"
        f'<span class="icb" role="button" tabindex="0" aria-label="Copy task folder path" title="Copy task folder path">{ic("i-copy")}</span>'
        '<span class="sc-hint" style="display:flex;align-items:center;gap:4px;min-width:0">'
        '<span style="flex:none">One branch for every repository:</span>'
        '<code style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" '
        'title="fix/login-redirect-preserve-query-params">fix/login-redirect-preserve-query-params</code></span>'
        '<span class="sc-hint">2 of 8 repositories</span>'
        "</div>"
        '<ul class="sc-rows">'
        '<li class="sc-row">'
        '<span class="sc-name" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0" '
        'title="orbyn-engineering-platform-services-core">orbyn-engineering-platform-services-core</span>'
        '<span class="sc-counts"><span aria-label="added">+4 <span class="r">−3</span></span></span>'
        '<code class="sc-br" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%;min-width:0" '
        'title="fix/login-redirect-preserve-query-params">fix/login-redirect-preserve-query-params</code>'
        '<span class="pillx">Trusted</span>'
        "</li>"
        '<li class="sc-row">'
        '<span class="sc-name" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0" '
        'title="orbyn-planner-calendar-sync">orbyn-planner-calendar-sync</span>'
        '<span class="sc-counts"><span aria-label="added">+3 <span class="r">−0</span></span></span>'
        '<code class="sc-br" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%;min-width:0" '
        'title="fix/login-redirect-preserve-query-params">fix/login-redirect-preserve-query-params</code>'
        '<span class="pillx">Trusted</span>'
        f'<span class="icb" role="button" tabindex="0" aria-label="Remove orbyn-planner-calendar-sync from this thread" title="Remove orbyn-planner-calendar-sync from this thread">{ic("i-x")}</span>'
        "</li>"
        "</ul>"
        f'<div class="sc-add" role="button" tabindex="0" aria-haspopup="menu">{ic("i-plus")}Add a repository to this thread…</div>'
        '<p class="sc-hint">Each repository has its own branch for this thread</p>'
        "</div></div>"
    )

    body = (
        '<div class="stage">'
        '<div class="app uni has-side collapsed" style="width:640px;height:700px">'
        '<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
        f'<span class="tbi" aria-label="Show sidebar">{ic("i-sidebar", "ic")}</span>'
        f'<span class="tbi" aria-label="Back">{ic("i-left", "ic")}</span>'
        f'<span class="tbi dim" aria-label="Forward">{ic("i-right", "ic")}</span>'
        "</div>"
        '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">'
        '<main class="emain ">'
        '<div class="ecol">'
        '<div class="ph bar">'
        '<h3 style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Fix login redirect</h3>'
        f'<span class="sub" style="min-width:0"><span class="hm" style="min-width:0"><span style="flex:none;display:inline-flex">{ic("i-branch")}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">fix/login</span></span></span>'
        '<div class="acts">'
        f'<span class="prchip on" role="button" aria-haspopup="dialog" aria-expanded="true" aria-label="Repositories">{ic("i-layers")}Repos 2</span>'
        f'<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Pull requests">{ic("i-pr")}PR 1<span class="d red"></span></span>'
        f'<span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details">{ic("i-info")}Details</span>'
        f'<span class="icb" role="button" aria-label="Terminal">{ic("i-term")}</span>'
        f'<span class="icb" role="button" aria-label="Show side panel">{ic("i-panel")}</span>'
        "</div></div>"
        '<div class="tl"><div class="col">'
        '<div class="you">Find out why login sends people back to /home instead of the page they were on.</div>'
        '<div class="steps">'
        f'<div class="step">{ic("i-eye")}Read 4 files</div>'
        f'<div class="step">{ic("i-edit")}Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div>'
        "</div>"
        '<div class="say">The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.</div>'
        "</div></div>"
        '<div class="ecomp">'
        '<span class="phd">Ask anything. @ files, $ skills, / commands</span>'
        '<div class="r">'
        f'<span class="icb" role="button" aria-label="Attach files">{ic("i-clip", "ic")}</span>'
        f'<span class="pick">Opus 5.5{ic("i-down")}</span>'
        f'<span class="pick">{ic("i-sparkle")}High</span>'
        f'<span class="pick">{ic("i-shield")}Supervised</span>'
        f'<span class="send" role="button" aria-label="Send message">{ic("i-up", "ic")}</span>'
        "</div></div>"
        "</div>"
        f"{popover}"
        "</main></div></div></div>"
    )
    return frame(
        "t3gap-repos-thread-popover-narrow",
        "Thread across repositories: the Repos popover in a narrow window (640 px)",
        caption,
        body,
    )


def scan_row(checkbox_html, name, path, badges_html, note_html="", muted=False):
    name_color = "var(--t3)" if muted else "var(--t1)"
    note_block = f'<span style="font-size:11.5px;color:var(--amber-text)">{note_html}</span>' if note_html else ""
    return (
        '<div style="display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:4px 10px;align-items:start;padding:8px 0;border-top:1px solid var(--line)">'
        f'<div style="padding-top:2px">{checkbox_html}</div>'
        '<div style="display:flex;flex-direction:column;gap:2px;min-width:0">'
        f'<b style="font-weight:500;color:{name_color};overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{name}</b>'
        f'<span class="mono t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{path}</span>'
        f"{note_block}"
        "</div>"
        f'<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;justify-content:flex-end">{badges_html}</div>'
        "</div>"
    )


def build_frame_2():
    """t3gap-repos-scan-dialog (#2929)"""
    caption = (
        "Planned (#2929): the <code>POST /api/projects/{id}/repos/scan</code> dialog per <code>docs/multi-repo.md</code> "
        "— path input (folder or <code>.code-workspace</code> file), <code>Scan</code> action, scanned "
        "<code>child</code> / <code>code_workspace</code> rows showing Git vs plain folder (<code>is_git</code>), "
        "already <code>in_project</code> marked and disabled, <code>refused</code> (<code>outside</code> / "
        "<code>missing</code> / <code>not_directory</code>) inline note, <code>truncated</code> (<code>64</code> cap) notice, "
        "empty-scan note (plain message, not an error), and <code>Add N repositories</code> primary action. "
        "Names, paths and workspace entries in the frame are samples. "
        f"{PIN_2929}"
    )

    rows_html = "".join([
        scan_row(
            checkbox_checked(disabled=True),
            "orbyn-engineering",
            "~/Documents/Github/orbyn-engineering",
            '<span class="st ok"><i class="sd"></i>Git</span><span class="st">Child</span><span class="st">In project</span>',
            muted=True,
        ),
        scan_row(
            checkbox_checked(),
            "orbyn-engine",
            "~/Documents/Github/orbyn-engine",
            '<span class="st ok"><i class="sd"></i>Git</span><span class="st info">Workspace</span>',
        ),
        scan_row(
            checkbox_checked(),
            "orbyn-notes",
            "~/Documents/Github/orbyn-notes",
            '<span class="st">Plain folder</span><span class="st">Child</span>',
        ),
        scan_row(
            checkbox_unchecked(disabled=True),
            "../shared-secrets",
            "~/Documents/shared-secrets",
            '<span class="st warn"><i class="sd"></i>Refused · outside</span><span class="st info">Workspace</span>',
            note_html="Resolves outside the workspace file’s folder; pick it with Add folder.",
            muted=True,
        ),
        scan_row(
            checkbox_unchecked(disabled=True),
            "orbyn-legacy",
            "~/Documents/Github/orbyn-legacy",
            '<span class="st warn"><i class="sd"></i>Refused · missing</span><span class="st info">Workspace</span>',
            note_html="Folder does not exist on disk.",
            muted=True,
        ),
        scan_row(
            checkbox_unchecked(disabled=True),
            "README.md",
            "~/Documents/Github/README.md",
            '<span class="st warn"><i class="sd"></i>Refused · not_directory</span><span class="st info">Workspace</span>',
            note_html="Path points to a file, not a folder.",
            muted=True,
        ),
    ])

    main_dialog = (
        '<div class="dlg" role="dialog" aria-label="Scan a folder for repositories" style="width:600px">'
        '<h4>Scan a folder for repositories <span class="st planned"><i class="sd"></i>Planned</span></h4>'
        '<span class="t3" style="font-size:12.5px">Scan a folder or <code>.code-workspace</code> file for repositories to add to <b style="font-weight:500;color:var(--t1)">orbyn</b>. Nothing is added or trusted until you confirm.</span>'
        '<div class="fld">'
        "<label>Folder or .code-workspace file</label>"
        '<div style="display:flex;gap:8px;align-items:center">'
        '<div class="inp" style="flex:1;min-width:0">'
        '<span class="mono" style="font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">~/Documents/Github/orbyn.code-workspace</span>'
        "</div>"
        '<span class="ghost" role="button">Scan</span>'
        "</div>"
        '<span class="t3" style="font-size:11.5px">Workspace file: <span class="mono">orbyn.code-workspace</span> · Scanned folders start untrusted.</span>'
        "</div>"
        '<div class="banner warn" style="padding:8px 12px;font-size:12px">'
        f'<span style="color:var(--amber-text);display:inline-flex;flex:none">{ic("i-alert")}</span>'
        "<span>Showing the first 64 folders found (truncated at 64). Narrow the path if a repository is missing.</span>"
        "</div>"
        f'<div style="display:flex;flex-direction:column;border-bottom:1px solid var(--line)">{rows_html}</div>'
        '<div class="acts" style="align-items:center">'
        '<span class="t3" style="font-size:12px;margin-right:auto">2 selected · asks to trust after adding</span>'
        '<span class="ghost" role="button">Cancel</span>'
        '<span class="btn" role="button">Add 2 repositories</span>'
        "</div>"
        "</div>"
    )

    stage_1 = (
        '<div class="stage">'
        '<div class="app uni has-side" style="height:880px">'
        '<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
        f'<span class="tbi" aria-label="Hide sidebar">{ic("i-sidebar", "ic")}</span>'
        f'<span class="tbi" aria-label="Back">{ic("i-left", "ic")}</span>'
        f'<span class="tbi dim" aria-label="Forward">{ic("i-right", "ic")}</span>'
        "</div>"
        '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
        f"{project_sidebar(settings_active=True, thread_working=True)}"
        '<main class="emain ">'
        f'<div class="ecol">{settings_projects_backdrop()}</div>'
        f'<div class="scrim">{main_dialog}</div>'
        "</main></div></div></div>"
    )

    empty_dialog = (
        '<div class="dlg" role="dialog" aria-label="Scan a folder for repositories (empty scan)" style="width:600px">'
        '<h4>Scan a folder for repositories <span class="st planned"><i class="sd"></i>Planned</span></h4>'
        '<div class="fld">'
        "<label>Folder or .code-workspace file</label>"
        '<div style="display:flex;gap:8px;align-items:center">'
        '<div class="inp" style="flex:1;min-width:0">'
        '<span class="mono" style="font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">~/Documents/Github/empty-sandbox</span>'
        "</div>"
        '<span class="ghost" role="button">Scan</span>'
        "</div></div>"
        '<div style="padding:12px 14px;border-radius:10px;background:var(--raise);border:1px solid var(--line);color:var(--t2);font-size:12.5px">'
        'No folders found in <span class="mono">~/Documents/Github/empty-sandbox</span>. Pick another folder or <code>.code-workspace</code> file to scan again.'
        "</div>"
        '<div class="acts">'
        '<span class="ghost" role="button">Cancel</span>'
        '<span class="btn" role="button" aria-disabled="true" style="opacity:.45">Add 0 repositories</span>'
        "</div></div>"
    )

    stage_2 = (
        '<div class="stage" style="margin-top:4px">'
        '<div class="app tstage" style="box-sizing:border-box;width:1160px;border-radius:16px">'
        '<div class="tcol">'
        '<div class="cap">Empty scan · <code>folders: []</code> (plain message, not an error)</div>'
        f"{empty_dialog}"
        "</div></div></div>"
    )

    return frame(
        "t3gap-repos-scan-dialog",
        "Settings · Projects: scan a folder for repositories",
        caption,
        stage_1 + stage_2,
    )


def new_thread_dialog(error_state=False):
    repo_items = []
    for name in ["orbyn-engineering", "orbyn-planner", "orbyn-docs"]:
        repo_items.append(
            '<div role="menuitemcheckbox" aria-checked="true" '
            'style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid var(--line)">'
            f'{checkbox_checked()}'
            f'<span style="display:flex;align-items:baseline;gap:8px;min-width:0"><b style="font-weight:500;color:var(--t1)">{name}</b></span>'
            "</div>"
        )

    if error_state:
        branch_field = (
            '<div class="fld">'
            '<label>Branch name <span class="t3">(optional)</span></label>'
            '<div class="inp" style="border-color:var(--red)"><span class="mono" style="font-size:12.5px">fix/login</span></div>'
            '<span class="t3" style="font-size:11.5px">Same branch name is cut across every chosen repository</span>'
            '<p class="sc-err" role="alert">Branch “fix/login” is already used in orbyn-planner (409 invalid). Choose another name or leave blank; nothing was created.</p>'
            "</div>"
        )
    else:
        branch_field = (
            '<div class="fld">'
            '<label>Branch name <span class="t3">(optional)</span></label>'
            '<div class="inp"><span class="fph">Leave blank to generate one name</span></div>'
            '<span class="t3" style="font-size:11.5px">Same branch name is cut across every chosen repository</span>'
            "</div>"
        )

    return (
        '<div class="dlg" role="dialog" aria-label="New thread in orbyn" style="width:540px">'
        '<h4>New thread in orbyn <span class="st planned"><i class="sd"></i>Planned</span></h4>'
        '<span class="t3" style="font-size:12.5px">Each gets its own worktree on the thread’s branch.</span>'
        f'<div>{"".join(repo_items)}</div>'
        '<div style="display:flex;gap:6px"><span class="ghost sm" role="button" style="opacity:.55">Select all</span><span class="ghost sm" role="button">Select none</span></div>'
        f"{branch_field}"
        '<div class="fld"><label>Start from this branch where a repository has it</label><div class="inp"><span class="fph">Each repository’s default branch</span></div></div>'
        '<div class="card" style="gap:2px"><div class="kv"><span>Engine</span><b>Claude Code · Opus 5.5</b></div><div class="kv"><span>Permission</span><b>Supervised</b></div></div>'
        '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start in 3 repositories</span></div>'
        "</div>"
    )


def build_frame_3():
    """t3gap-repos-new-thread-branch (#2929)"""
    caption = (
        "Planned (#2929): multi-repo <code>NewThreadDialog</code> (<code>t3gap-repos-new-thread</code>) with the optional "
        "<code>Branch name</code> field (<code>StartThreadInput.branch_name</code>, placeholder "
        "“Leave blank to generate one name”, helper “Same branch name is cut across every chosen repository”, "
        "and an inline <code>409 invalid</code> error state when already used in a chosen repository), "
        "repository checklist with <code>Select all</code> / <code>Select none</code>, and optional base branch. "
        "Names, paths and branches in the frame are samples. "
        f"{PIN_2929}"
    )

    stage_1 = (
        '<div class="stage">'
        '<div class="app uni has-side" style="height:760px">'
        '<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
        f'<span class="tbi" aria-label="Hide sidebar">{ic("i-sidebar", "ic")}</span>'
        f'<span class="tbi" aria-label="Back">{ic("i-left", "ic")}</span>'
        f'<span class="tbi dim" aria-label="Forward">{ic("i-right", "ic")}</span>'
        "</div>"
        '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
        f"{project_sidebar(settings_active=False, thread_working=False)}"
        '<main class="emain ">'
        '<div class="ecol"><div class="empty"></div></div>'
        f'<div class="scrim">{new_thread_dialog(error_state=False)}</div>'
        "</main></div></div></div>"
    )

    stage_2 = (
        '<div class="stage" style="margin-top:4px">'
        '<div class="app tstage" style="box-sizing:border-box;width:1160px;border-radius:16px">'
        '<div class="tcol">'
        '<div class="cap">Inline <code>409 invalid</code> error · branch name already used in a chosen repository</div>'
        f"{new_thread_dialog(error_state=True)}"
        "</div></div></div>"
    )

    return frame(
        "t3gap-repos-new-thread-branch",
        "New thread: pick repositories and branch name",
        caption,
        stage_1 + stage_2,
    )


TOC_LINKS = [
    ("t3gap-repos-thread-popover-narrow", "Repos popover in a narrow window (640 px)"),
    ("t3gap-repos-scan-dialog", "Settings · Projects: scan a folder for repositories"),
    ("t3gap-repos-new-thread-branch", "New thread: pick repositories and branch name"),
]


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN_2905 in t2 and PIN_2929 in t2 and all(f'<section id="{fid}">' in t2 for fid in NEW_IDS):
        print("Pass 492: already applied (0 changes)")
        sys.exit(0)

    frames = [build_frame_1(), build_frame_2(), build_frame_3()]
    for fid, html in zip(NEW_IDS, frames):
        assert bal(html) == 0, f"unbalanced HTML in {fid}"
        assert f'<section id="{fid}">' not in t2, f"{fid} already exists"

    # Append sections after the last </section>
    last_sec = t2.rfind("</section>")
    assert last_sec > 0, "could not find closing </section>"
    insert_at = last_sec + len("</section>")
    t2 = t2[:insert_at] + "".join(frames) + t2[insert_at:]

    # Append TOC links inside <nav class="toc" aria-label="Screens">...</nav>
    toc_start = t2.index('<nav class="toc" aria-label="Screens">')
    toc_end = t2.index("</nav>", toc_start)
    toc_add = "".join(f'<a href="#{fid}">{label}</a>' for fid, label in TOC_LINKS)
    t2 = t2[:toc_end] + toc_add + t2[toc_end:]

    assert t2.count(PIN_2905) == 1, ("PIN_2905 count", t2.count(PIN_2905))
    assert t2.count(PIN_2929) == 2, ("PIN_2929 count", t2.count(PIN_2929))

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate section ids"
    assert bal(t2) == 0, ("document tag imbalance", bal(t2))

    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print(f"Pass 492 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
