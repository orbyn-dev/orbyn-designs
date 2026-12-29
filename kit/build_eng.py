"""Build Orbyn Engineering and its focused galleries from one set of frames."""
from html import escape
from pathlib import Path
import json
import re
from engineering.quality import quality_frames
from engineering.point_chat import point_chat_frames
from engineering.voice_agent import voice_agent_frames
from engineering.motion import MOTION_CSS, bot_motion_frames
from engineering.crew_session import crew_session_frames
from engineering.readiness import readiness_frames
from engineering.simplification import simplification_frames
from engineering.receipts import receipts_frames
from engineering.decisions import decision_callout_frames
from engineering.navigation import navigation_frames
from engineering.crew_records import crew_records_frames
from engineering.nextgen import nextgen_frames
from engineering.providers import provider_frames
from engineering.usage import usage_frames
from engineering.triage import triage
from engineering.wave4283 import wave4283_frames
from engineering.wave4423 import wave4423_frames
from engineering.wave4433 import wave4433_frames
from engineering.wave4587 import wave4587_frames
from engineering.wave4608 import wave4608_frames
from engineering.wave4641 import wave4641_frames
from engineering.wave4668 import WAVE4668_IDS, wave4668_frames

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "kit/engineering"
ART = ROOT / "artifacts"
BRIEF = ROOT / "briefs/engineering-design-match"
TOKENS = json.loads((ROOT / "tokens/orbyn-native-feel-tokens.json").read_text())
LOGO = (ROOT / "assets/engineering-logo/symbol-24.svg").read_text().strip()
FRAMES = {}
GROUPS = {}
SPACER = '<span class="grow"></span>'
PROJECT = "Atlas"
ROLES = {
    "chief": ("Chief of Staff", "Coordinates assignments", "M32 10Q35 10 39 14L51 26Q57 32 51 38L38 51Q32 57 26 51L13 38Q7 32 13 26L26 13Q29 10 32 10Z"),
    "builder": ("Builder", "Implements changes", "M21 12H28L30 15H34L36 12H43L53 22V42L43 52H21L11 42V22Z"),
    "designer": ("Designer", "Checks interaction and layout", "M32 11C46 11 53 18 53 32S46 53 32 53S11 46 11 32S18 11 32 11Z"),
    "reviewer": ("Reviewer", "Reviews the diff", "M12 20Q12 12 21 12H43Q52 12 52 20V32Q52 47 32 55Q12 47 12 32Z"),
    "qa": ("QA", "Verifies the change", "M32 10L52 21V43L32 54L12 43V21Z"),
    "researcher": ("Researcher", "Finds supporting evidence", "M22 49C5 49 5 26 17 25C17 7 42 6 45 23C61 22 61 49 44 49Z"),
}
ICONS = {
    "new": "M13 4H5Q3 4 3 6V19Q3 21 5 21H18Q20 21 20 19V12M10 14L11 10L19 2L22 5L14 13Z",
    "chat": "M3 5H21V17H10L5 21V17H3Z",
    "files": "M7 7H16L20 11V21H7ZM4 17H3V3H13V5",
    "folder": "M2 6Q2 4 4 4H9L11 7H20Q22 7 22 9V18Q22 20 20 20H4Q2 20 2 18Z",
    "search": "M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21",
    "work": "M3 7H21V20H3ZM8 7V4H16V7M3 12H21M11 12V14H13V12",
    "inbox": "M3 12L6 4H18L21 12V20H3ZM3 12H8L10 15H14L16 12H21",
    "branch": "M6 6V16M18 8Q18 15 9 15M9 19A3 3 0 1 1 3 19A3 3 0 1 1 9 19M21 5A3 3 0 1 1 15 5A3 3 0 1 1 21 5",
    "settings": "M3 7H8M13 7H21M3 17H13M18 17H21M13 7A2.5 2.5 0 1 1 8 7A2.5 2.5 0 1 1 13 7M18 17A2.5 2.5 0 1 1 13 17A2.5 2.5 0 1 1 18 17",
    "send": "M12 19V5M5 12L12 5L19 12",
    "side": "M3 4H21V20H3ZM9 4V20",
    "focus": "M3 9V3H9M15 3H21V9M21 15V21H15M9 21H3V15",
    "account": "M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M15 9A3 3 0 1 1 9 9A3 3 0 1 1 15 9M6 18Q12 11 18 18",
    "plus": "M4 12H20M12 4V20",
    "paperclip": "M21 11L12 20C8 24 3 19 7 15L16 6C19 3 22 7 19 10L11 18C9 20 7 18 9 16L17 8",
    "shield": "M12 2L21 6V12Q20 19 12 22Q4 19 3 12V6ZM8 12L11 15L16 10",
    "back": "M20 12H4M10 6L4 12L10 18",
    "refresh": "M21 4V10H15M21 10A9 9 0 1 0 20 16",
}


def icon(name):
    return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def link(label, target, cls="", glyph=""):
    visual = icon(glyph) if glyph else ""
    return f'<a class="{cls}" href="#{target}">{visual}{label}</a>'


def glyph(name, label, target, cls=""):
    return f'<a class="{cls}" href="#{target}" aria-label="{label}" title="{label}">{icon(name)}</a>'


def face(role, motion="", size=24, *, smile=False, halo=False, failed=False):
    name, _, path = ROLES[role]
    assert not motion or size >= 28 or motion in {"waiting", "done", "working"}
    visor = '<rect x="18" y="23" width="28" height="16" rx="8" fill="#06241955"/>' if role == "reviewer" else ""
    crown = '<circle cx="32" cy="5" r="3"/>' if role == "chief" else ""
    ink = "#202020" if role in ("qa", "chief") else "#fff"
    halo_svg = (f'<circle class="halo" cx="32" cy="30" r="26" fill="var(--{role})" fill-opacity=".22"/>'
                if halo else "")
    mouth = (f'<path class="mouth" d="M25 41Q32 47 39 41" fill="none" stroke="{ink}" '
             'stroke-width="2.8" stroke-linecap="round"/>') if smile else ""
    if failed:
        eyes = (f'<g class="eyes" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round">'
                '<path d="M22 28L28 36M28 28L22 36"/><path d="M36 28L42 36M42 28L36 36"/></g>')
    else:
        eyes = (f'<g class="eyes" fill="{ink}">'
                '<rect x="23" y="27" width="5" height="10" rx="2.5"/><rect x="36" y="27" width="5" height="10" rx="2.5"/></g>')
    return (f'<svg class="face {motion}" width="{size}" height="{size}" viewBox="5 2 54 56" fill="var(--{role})" role="img" aria-label="{name}">'
            f'{halo_svg}{crown}<path d="{path}"/>{visor}{eyes}{mouth}</svg>')


def person(role, action, motion=""):
    expression = "waiting" if "Needs permission" in action else "done" if "Finished" in action else "working" if action.startswith(("Editing", "Reading", "Comparing")) else ""
    return (f'<div class="person">{face(role, motion or expression, 28 if motion else 24)}'
            f'<div><b>{ROLES[role][0]}</b><small>{action}</small></div></div>')


def line(name, value, action="", target="", prefix=""):
    control = link(action, target) if action else ""
    return f'<div class="line">{prefix}<div><b>{name}</b><small>{value}</small></div>{control}</div>'


def controls(*buttons):
    return '<div class="controls">' + "".join(link(*args) for args in buttons) + '</div>'


def box(title, message, *actions):
    return f'<div class="box"><b>{title}</b><p>{message}</p>{controls(*actions) if actions else ""}</div>'


def field(label, value):
    return f'<label>{label}<input class="field" value="{escape(value)}"></label>'


def add(group, key, title, note, body, *, narrow=False, code=False, plain=False, windows=False, drawer=False):
    assert key not in FRAMES, key
    GROUPS.setdefault(group, []).append(key)
    chrome = ('<span class="lights" aria-hidden="true"><i></i><i></i><i></i></span>' if not windows else "")
    if not plain:
        chrome += (f'<button data-drawer aria-expanded="{"true" if drawer else "false"}" aria-label="Toggle sidebar">{icon("side")}</button>'
                   + link(PROJECT, "switch-project", "wide") + '<div class="tabs">'
                   + link("Chat", "chat-live", "" if code else "active") + link("Code", "code-editor", "active" if code else "") + '</div>')
    if not plain and not code:
        if group in {"Chat", "Run states", "Panels", "Work", "Crew"} and key not in {"chat-focus", "chat-collapsed"}:
            chrome += glyph("side", "Collapse sidebar", "chat-collapsed", "wide collapse")
        chrome += glyph("back", "Back", "chat-history", "previous") + glyph("back", "Forward", "chat-live", "next wide")
        chrome += glyph("search", "Search chats", "search-chats", "search-shortcut")
        if key == "chat-focus":
            chrome += link("Exit Focus", "chat-history", "exit-focus")
    if windows:
        chrome += '<span aria-label="Window controls">—　　 □　　 ×</span>'
    checkout = ' data-checkout="atlas-main"' if key in {"chat-live", "code-editor"} else ""
    app = f'<div class="app{" narrow" if narrow else ""}{" drawer-open" if drawer else ""}" data-th="light"{checkout}><div class="title">{chrome}</div><div class="body">{body}</div></div>'
    FRAMES[key] = title, note, app


def chat_nav(current, *, destination="", selected="", extra="", count="2", project_count=True, full_work=True):
    project = link("Atlas", "project-settings", "", "folder")
    if current:
        badge = link("1 decision", "inbox-project", "project-count") if project_count else ""
        project = '<div class="row">' + project + SPACER + badge + '</div>'
        project += (link("Remember notifications", "chat-live", "nested" if destination else "nested active")
                    + link("Prepare the beta", "chat-complete", "nested"))
    else:
        project = ('<div class="row">' + project + SPACER
                   + '<a href="#chat-empty" data-project-chat aria-label="New chat in Atlas" title="New chat in Atlas">＋</a></div>')
    inbox = destination.startswith("inbox")
    work = '<details open>' if destination and not inbox else '<details>'
    return ('<aside>' + link("New chat", "chat-empty", "", "new") + link("Search chats" + SPACER + "⌘K", "search-chats", "", "search")
            + link("Inbox" + SPACER + f'<span data-count>{count}</span>', "inbox", "active" if inbox else "", "inbox")
            + work + '<summary>' + icon("work") + 'Work</summary>' + work_links(selected or destination, full_work) + extra + '</details>'
            + ('<div class="over">Pinned</div>' + link("Checkout states", "chat-history") + '<div class="over">Recent</div>' + link("Review notes", "chat-complete") if current else "")
            + link("Projects　⌄", "project-picker", "over") + project
            + SPACER + link("Archived chats", "archive", "", "files") + link("Updates" + SPACER + "<small>1</small>", "updates", "", "refresh")
            + link("Account", "account", "", "account") + link("Settings", "preferences", "", "settings") + '</aside>')


def work_links(active, full=True):
    items = [("Crew", "crew-team"), ("Reviews", "work-reviews"), ("Issues", "work-issues"), ("Scheduled", "work-scheduled")]
    if full:
        items += [("Plugins", "plugins-hub"), ("Usage", "work-usage"), ("Skills", "work-skills"),
                  ("Memory", "work-memory"), ("Security review", "work-security-review")]
    return "".join(link(name, target, "active" if target == active else "") for name, target in items)


def composer(key, live, draft=""):
    tseg = '<span class="crew-tseg" role="tablist" aria-label="Reply scope"><button type="button" role="tab" aria-selected="true" title="Chief of Staff with Project Crew delegation">Team</button><button type="button" role="tab" aria-selected="false" title="Direct chat with Chief of Staff only">Solo</button></span>'
    mic = '<button type="button" class="voice-composer-btn" aria-label="Talk to Chief of Staff" aria-pressed="false" title="Talk to Chief of Staff (Option+Space)"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg></button>'
    attach = key in {"chat-attachments", "chat-recovery"}
    content = '<div class="sub">settings.ts　 ×</div>' if attach else ""
    configuration = link("Sonnet 4.6 · Medium", "chief-settings", "chief-config")
    if key in {"chat-chief-loading", "chat-chief-unavailable"}:
        actions = '<button disabled aria-label="Send">Send</button>'
        if key == "chat-chief-loading":
            configuration = '<span role="status">Loading configuration…</span>'
        else:
            configuration = '<span role="status">Configuration unavailable</span>' + link("Retry", "chat-chief-loading")
    elif key == "crew-run-limit-paused":
        actions = link("Continue U2", "chat-live", "primary") + link("Stop", "crew-cancelled")
    elif key == "crew-run-policy-finite-fallback":
        actions = link("Continue U2", "chat-live", "primary") + link("Stop", "crew-cancelled") + link("Review changes", "work-diff")
    elif key == "crew-run-stop-confirm":
        actions = link("Stop", "crew-run-stop-confirm", "active")
    elif live:
        actions = link("Stop", "crew-stop", "active") + (link("Queue", "chat-queued", "primary") if draft else "")
    elif key == "chat-recovery":
        actions = link("Reconnect", "chat-restored", "primary")
    else:
        actions = glyph("send", "Send", "chat-solo" if key == "chat-empty" else "chat-live", "round primary")
    return (f'<div class="composer {"docking" if key == "chat-solo" else ""}">'
            + (line("Check dark mode too", "Queued", "Edit", "chat-live") if key == "chat-queued" else "")
            + '<div class="chief-contact">' + face("chief", "", 28) + '<b>Chief of Staff</b>' + tseg + SPACER
            + configuration + glyph("settings", "Chief of Staff settings", "chief-settings") + '</div>'
            + f'<div class="composer-box">{content}<textarea aria-label="Message Chief of Staff" rows="2" placeholder="Ask Chief of Staff…">{draft}</textarea>'
            + '<div class="tools">' + glyph("plus", "Attach context", "chat-attachments")
            + SPACER
            + mic + actions + '</div></div>'
            + '<div class="foot">' + icon("shield") + 'Ask before changes' + SPACER + '<span class="compact-hide">Local workspace</span></div></div>')


def run(key):
    state = {
        "chat-approval": ("2 working · 1 needs you", "builder", "type"),
        "crew-waiting": ("2 need you", "reviewer", ""),
        "crew-handoff": ("Passing changes to Reviewer", "chief", ""),
        "crew-quota": ("Builder paused", "builder", ""),
        "crew-stop": ("Stop failed · 1 still working", "builder", "type"),
        "chat-recovery": ("Connection lost · Status unknown", "builder", ""),
        "chat-restored": ("Reconnected · 1 working", "reviewer", "inspect"),
        "chat-solo": ("Reading settings.ts", "researcher", "scan"),
        "chat-complete": ("Finished · 2 files changed", "builder", "settle"),
        "crew-verified": ("Verified · 3 checks passed", "qa", "settle"),
        "crew-cancelled": ("Stopped · Changes kept", "builder", ""),
        "chat-queued": ("Checking defaults · 1 working", "reviewer", "inspect"),
    }
    count, role, motion = state.get(key, ("Updating settings · 2 working", "builder", "type"))
    handoff = key == "crew-handoff"
    end = key in {"chat-complete", "crew-verified", "crew-cancelled"}
    waiting = key == "crew-waiting"
    if handoff:
        rows = person("builder", "Sent two files for review", "send") + person("reviewer", "Received the changes", "receive")
    elif end:
        rows = line("settings.ts · settings.test.ts", "2 files changed", "Review diff", "work-diff")
    elif waiting:
        rows = person("reviewer", "Needs permission to read the fixture") + person("qa", "Needs permission to run tests")
    elif key == "crew-quota":
        rows = line("Editing settings.ts", "Saved before the limit was reached")
    elif key == "chat-recovery":
        rows = person("builder", "Last seen editing settings.ts")
    elif key == "chat-solo":
        rows = line("Read settings.ts", "Local project · 1 file")
    elif role == "reviewer":
        rows = person("reviewer", "Comparing local and team settings") + link("Ask Chief of Staff", "chat-chief-context")
    else:
        rows = person("builder", "Editing settings.ts")
        if key != "crew-stop":
            rows += person("researcher", "Reading the previous migration")
        if key == "chat-approval":
            rows += person("qa", "Needs permission to run tests")
    expand = ' open' if key in {"crew-handoff", "crew-verified"} else ""
    return (f'<details class="run"{expand}><summary>{face(role, motion or ("waiting" if waiting else ""), 28)}<span role="status">{count}</span></summary>'
            f'<div class="participants">{rows}' + controls(("Plan", "chat-plan"), ("Evidence", "crew-activity"), ("Compare", "crew-futures-entry")) + '</div></details>')


def thread_tools():
    items = [
        ("repo", "Workflows", "Check preferences", "Run the settings tests · no parameters"),
        ("repo", "Prompts", "Review defaults", "Compare saved choices · 1 parameter"),
        ("repo", "Env sets", "Preview", "2 variables"),
        ("personal", "Workflows", "Check formatting", "Inspect modified files · no parameters"),
        ("personal", "Prompts", "Summarize changes", "Prepare review notes · no parameters"),
        ("personal", "Env sets", "Local preview", "1 variable · Names only"),
    ]
    groups = "".join(
        f'<div data-origin="{scope}"{" hidden" if scope == "personal" else ""}>'
        f'<div class="over" data-kind="{kind}">{kind} · 1</div>{line(name, note)}</div>'
        for scope, kind, name, note in items)
    return (
        '<div class="thread-activity thread-tools" role="region" aria-label="Tools" hidden>'
        '<div class="bar"><strong>Tools</strong>' + SPACER + '<button data-close-tools aria-label="Close Tools">×</button></div>'
        '<button data-library>Library</button><div data-report>'
        + line("Local · checked 11:42", "4 ready") + line("Skills", "8", "Open Skills", "skills")
        + line("Project tools · Atlas", "Local", "Memory", "memory") + '</div>'
        '<div role="region" aria-label="Library" data-shelf hidden>'
        '<div class="tabs" role="group" aria-label="Library source">'
        '<button data-scope="repo" aria-pressed="true">From repo · 3</button>'
        '<button data-scope="personal" aria-pressed="false">Personal · 3</button></div>'
        '<div class="controls"><button data-export>Export</button><button data-import>Import</button>'
        '<button data-new>New item</button></div>'
        '<input class="field" type="search" placeholder="Search the Library" aria-label="Search the Library">'
        '<small data-origin="repo">Atlas · Read from <code>.orbyn/</code> in this project’s committed files · read-only, shared through Git</small>'
        '<small data-origin="personal" hidden>Only on this computer · not in the repo</small>'
        '<p role="status"></p>' + groups +
        '<dialog aria-label="Import library"><h3>Import library</h3>'
        '<p>From <b>atlas.json</b> · 2 KB. Into Personal, on this computer. Nothing is written into a repository.</p>'
        '<p>Checked by the service. Nothing is written until you choose Import.</p>'
        '<table><thead><tr><th>Kind</th><th>Created</th><th>Renamed</th><th>Refused</th></tr></thead>'
        '<tbody><tr><td>Prompts</td><td>1</td><td>0</td><td>0</td></tr></tbody></table>'
        '<form method="dialog" class="controls"><button>Cancel</button><button class="primary" value="import">Import 1 item</button></form></dialog>'
        '<dialog aria-label="New item"><h3>New item</h3><form method="dialog">'
        '<label>Kind<select class="field"><option>Workflow</option><option>Prompt</option><option>Env set</option></select></label>'
        '<label>Name<input class="field" placeholder="Name" required></label>'
        '<div class="controls"><button formnovalidate>Cancel</button><button value="save" class="primary">Save</button></div></form></dialog>'
        '</div></div>'
    )


def side_actions():
    return (
        '<div class="row side-actions" role="group" aria-label="Side chat actions">'
        '<button disabled title="Available when the thread is idle">Bring back</button>'
        '<button data-delete-side>Delete</button><button aria-label="Close Side chat" data-close-side>×</button></div>'
        '<dialog aria-label="Delete this side chat?"><h3>Delete this side chat?</h3>'
        '<p>Its messages are removed. The thread is not changed.</p>'
        '<form method="dialog" class="controls"><button>Cancel</button><button class="bad" value="delete">Delete</button></form></dialog>'
    )


def thread_activity():
    return (
        '<div class="thread-activity" aria-label="Activity" role="region" hidden>'
        '<div class="bar"><strong>Activity</strong>' + SPACER
        + '<button data-close-activity aria-label="Close Activity">×</button></div>'
        '<div class="tabs" role="group" aria-label="Activity section">'
        '<button data-view="events">Events</button><button data-view="details">Details</button>'
        '<button data-view="linked">Linked threads</button></div>'
        '<div data-content="events">' + line("Read settings.ts", "11:35 · Read succeeded")
        + line("Read types.ts", "11:34 · Read succeeded") + '</div>'
        '<div data-content="details"><h3>Thread details</h3>'
        + line("Branch", "main") + line("Changes", "2 files", "Diff", "work-diff")
        + '<details open><summary>Pull requests · 1</summary>'
        + line("#84　 Keep preferences", "Open · Atlas", "View", "work-reviews") + '</details>'
        '<details><summary>Automations</summary>'
        + line("Morning checks", "Weekdays at 09:00", "Edit", "work-schedule-edit")
        + link("Manage scheduled tasks", "work-scheduled") + '</details></div>'
        '<div data-content="linked"><div data-empty-family hidden><h3>No linked threads</h3>'
        '<p>Related work will appear here when Chief of Staff delegates a task.</p></div>'
        '<div data-side-link><button>Side chat · Remember notifications</button></div></div>'
        '<div data-content="side"><h3>Side chat</h3>' + side_actions()
        + line("Remember notifications", "Parent thread") + link("Ask Chief of Staff", "chat-side-context") + '</div></div>'
        '<div class="workarea standalone-side" hidden><div class="bar"><strong>Side chat</strong><small>Read only</small></div>' + side_actions()
        + '<div class="scroll"><div class="measure copy"><p class="user">What happens to existing profiles?</p>'
        '<p>They keep their saved choices.</p>' + link("Ask Chief of Staff", "chat-side-context") + '</div></div></div>'
    )


def chat(key):
    empty = key in {"chat-empty", "chat-chief-loading", "chat-chief-unavailable"}
    title = "New chat" if empty else "Remember notifications"
    bar = f'<div class="bar"><span class="sub wide">Atlas　 /</span><strong>{title}</strong>{SPACER}' + link("main", "code-git", "wide", "branch") + '</div>'
    if key == "chat-live":
        bar = bar.removesuffix("</div>") + (
            link("Crew", "panel-crew") + '<button data-tools>Tools</button><details class="thread-menu"><summary aria-label="Thread menu" title="Thread menu">•••</summary>'
            '<button data-thread-details>Details</button></details></div>')
    if empty:
        return chat_nav(False) + f'<div class="workarea">{bar}<div class="empty">{LOGO}<h1>What are we working on?</h1>{composer(key, False)}</div></div>'
    content = '<p class="user">Keep my notification choices when the team changes its defaults.</p>'
    end = key in {"chat-complete", "crew-verified", "crew-cancelled"}
    live = not end and key not in {"crew-quota", "chat-history", "chat-attachments", "chat-recovery"}
    if key == "chat-history":
        content += ('<p>The app stores your preference alongside the team default. The next sync replaces both values, even when you changed yours explicitly.</p>'
                    '<h3>Keep an explicit choice</h3><p>Read the local value first. <mark>Only use the team default when there’s no saved choice.</mark> That preserves a deliberate “Off” setting.</p>'
                    + code_lines(['const enabled = local ?? team.default', 'return { ...settings, enabled }'])
                    + '<p>Existing profiles can keep their current format. New profiles inherit the default until someone changes it.</p>'
                    + controls(("Copy selection", "chat-history"), ("Jump to latest ↓", "chat-live", "primary")))
    else:
        source = '<a class="source-jump" href="#code-editor" data-line="7" data-column="25">settings.ts:7</a>' if key == "chat-live" else "settings.ts"
        content += f'<p class="reply">I found the reset in <code>{source}</code>. I’ll keep explicit choices and use team defaults only for new profiles.</p>' + run(key)
    if key in {"chat-approval", "crew-waiting"}:
        content += (box("Allow the test run?" if not key == "crew-waiting" else "Read the fixture? · 1 of 2",
                        "QA wants to run <code>npm test</code> in Atlas. Project scripts can write files." if key == "chat-approval" else "Reviewer wants to read fixtures/settings.json in Atlas.",
                        ("Deny", "crew-cancelled"), ("Allow once", "chat-restored" if key == "chat-approval" else "chat-approval", "primary")))
    if key == "crew-quota":
        content += box("Sonnet 4.6 · Usage limit reached", "Try again at 10:40 or choose another model.", ("Change model", "chief-settings"), ("Usage", "preferences-account"))
    if key == "crew-stop":
        content += box("Couldn’t stop Builder", "The project service didn’t respond. Your draft is saved.", ("Retry stop", "crew-cancelled", "primary"), ("Review all runs", "crew-activity"))
    if key == "chat-recovery":
        content += box("Your message may have been sent", "Reconnect to check the run before sending again.")
    if end:
        content += '<p>' + {"chat-complete":"Your preferences now survive a team update. Tests haven’t run yet.", "crew-verified":"All three tests passed, including the case where a saved choice is off.", "crew-cancelled":"<b>Stop label:</b> Stopped · Stopped by you (live; after reload a bare Stopped is not distinguishable without a closed cause). Stop ended the active run; recorded changes, checks and receipts are kept. Builder stopped before verification. The local edits are still in your checkout. Nothing is marked verified."}[key] + '</p>'
        if key == "crew-cancelled":
            content += '<p><b>Policy:</b> Continuous · no turn limit · <b>Last activity</b> 10:43 · <b>Context</b> 51% · <b>Cumulative usage</b> 5,800,000 tokens</p>'
        content += controls(("Review changes", "work-diff"), ("View checks", "crew-verified"))
    draft = "Check dark mode too" if key in {"chat-live", "chat-approval", "narrow-chat", "chat-recovery", "chat-attachments", "crew-stop"} else ""
    return (chat_nav(True) + f'<div class="workarea">{bar}<div class="scroll"><div class="measure copy">{content}</div></div>'
            + composer(key, live, draft) + '</div>' + (thread_activity() + thread_tools() if key == "chat-live" else ""))


def code_lines(lines, editable=False):
    rendered = []
    for i, text in enumerate(lines, 1):
        cls = "added" if text.startswith("+") else "removed" if text.startswith("-") else ""
        syntax = re.sub(r"\b(import|from|export|function|const|return|boolean|type|true|false|undefined)\b", r"<i>\1</i>", escape(text))
        number = "" if editable else f"<em>{i}</em>"
        rendered.append(f'<span class="{cls}">{number}{syntax}</span>')
    if editable:
        return ('<pre role="textbox" aria-label="settings.ts" aria-multiline="true" spellcheck="false" '
                'contenteditable="plaintext-only">' + "".join(rendered) + '</pre>')
    return '<pre>' + "".join(rendered) + '</pre>'


CODE = [
    "import type { Preferences } from './types'", " ",
    "export function resolveSettings(", "  local: Preferences,", "  team: Preferences,", ") {",
    "  const enabled = local.enabled ?? team.enabled", " ", "  return { ...team, ...local, enabled }", "}",
]
DIFF = ["  const choice = local.enabled", "- const enabled = team.enabled", "+ const enabled = choice ?? team.enabled", "  return { ...local, enabled }"]


def code(key):
    selected_tool = key if key in {"code-git", "code-search", "code-empty", "code-stale"} else "code-editor"
    rail = '<div class="code-rail">' + "".join(glyph(g, label, target, "active" if selected_tool == target else "") for g, label, target in [
        ("files", "Explorer", "code-editor"), ("search", "Search files", "code-search"), ("branch", "Source Control", "code-git")]) + '</div>'
    if key == "code-empty":
        return rail + center("Open a folder", "Choose a workspace to start editing.", ("Open folder", "trust", "primary"), ("Clone repository", "clone"))
    if key == "code-stale":
        return (rail + '<div class="workarea"><div class="bar">'
                + link(PROJECT, "switch-project", "", "folder") + SPACER
                + glyph("refresh", "Refresh checkout", "code-editor") + '</div>'
                '<div class="center"><h1>Checkout unavailable</h1>'
                '<p>Code needs a service that provides checkout revisions. Refresh the checkout. '
                'If this continues, update the Orbyn service.</p>'
                '<p>Editing paused. Unsaved changes stay in this window.</p>'
                + controls(("Choose folder", "switch-project")) + '</div></div>')
    pane = ('<b class="over">EXPLORER</b>' + link("⌄　ATLAS", "code-editor") + link("⌄　src", "code-editor", "nested")
            + link("settings.ts　　　 M", "code-editor", "nested file active") + link("types.ts", "code-split", "nested file")
            + link("›　tests", "code-search", "nested") + link("package.json", "code-search", "nested") + link("README.md", "code-split", "nested"))
    if key == "code-editor":
        pane = (
            '<select aria-label="Checkout"><option>Atlas · main</option><option disabled>Atlas docs · docs · Missing</option>'
            '<option disabled>Atlas beta · beta · Locked</option></select>'
            '<b class="over">EXPLORER</b><div role="group" aria-label="Checkout files" class="checkout-files">'
            '<a href="#code-editor" data-folder="" aria-expanded="true">Checkout root</a>'
            '<a href="#code-editor" class="nested" data-folder="src/" aria-expanded="true">⌄　src</a>'
            '<a href="#code-editor" class="nested file active" draggable="true" data-path="src/settings.ts" data-dirty>settings.ts　　　 M</a>'
            '<a href="#code-split" class="nested file" draggable="true" data-path="src/types.ts" data-movable>types.ts</a>'
            '<a href="#code-search" class="nested" data-folder="tests/" aria-expanded="false">›　tests</a>'
            '<a href="#code-search" class="nested" data-path="package.json">package.json</a>'
            '<a href="#code-split" class="nested" data-path="README.md">README.md</a>'
            '<a href="#code-conflict" class="nested" data-path="preferences.ts" data-change="conflicted">'
            'preferences.ts<b aria-label="Conflicted" title="Conflicted">!</b></a>'
            '<button class="nested" disabled data-change="deleted"><s>obsolete.ts</s><b aria-label="Deleted" title="Deleted">D</b></button>'
            '<button class="nested" data-samples aria-expanded="false">›　fixtures</button>'
            '<div class="sample-folder" hidden><input class="field" aria-label="Filter this folder" placeholder="Filter this folder">'
            '<div data-entries></div><button data-more>Show 800 more</button><p data-total class="sub" aria-live="polite"></p></div></div>'
            '<div popover class="file-actions" role="group" aria-label="File actions">'
            '<button data-outside>Open in an outside editor</button><button data-add-chat>Add to Chat</button></div>'
            '<button data-move>Rename or move</button><p role="status" class="sub"></p>'
            '<dialog aria-label="Rename or move"><h3>Rename or move</h3><form method="dialog">'
            '<label>Path from checkout root<input autofocus required class="field"></label>'
            '<div class="controls"><button formnovalidate>Cancel</button>'
            '<button value="move" class="primary">Rename or move</button></div></form></dialog>')
    if key == "code-search":
        pane = ('<b class="over">SEARCH</b>' + field("Find", "team.enabled") + field("Replace", "choice ?? team.enabled") + '<p class="sub">2 results in 1 file</p>'
                + link("⌄　settings.ts", "code-editor") + link("7　 team.enabled", "code-editor", "nested active") + link("9　 team.enabled", "code-editor", "nested") + link("Preview replacement", "code-git"))
    if key in {"code-git", "code-conflict"}:
        pane = ('<b class="over">SOURCE CONTROL</b><p class="over">Staged changes　1</p>'
                + link("settings.ts　　 M" + SPACER + "−", "code-git", "active")
                + '<p class="over">Changes　1</p>' + link("types.ts　　　 M" + SPACER + "＋", "code-editor"))
    editor = ('<div class="tabs filetabs"><div class="row" role="tablist" aria-label="Open files">'
              '<a href="#code-dirty" class="active" role="tab" aria-selected="true">settings.ts　 ●</a>'
              '<a href="#code-split" role="tab" aria-selected="false" tabindex="-1">types.ts　 ×</a></div>' + link("＋", "code-search") + SPACER + link("Split", "code-split") + '</div>'
              + '<div class="crumb">Atlas　›　src　›　settings.ts　›　resolveSettings</div>')
    if key in {"code-dirty", "code-conflict", "code-readonly"}:
        title, copy, choice = {
            "code-dirty": ("Save settings.ts before closing?", "The source file has unsaved edits.", "Save"),
            "code-conflict": ("settings.ts changed on disk", "Compare the file on disk with your unsaved changes before saving.", "Compare files"),
            "code-readonly": ("Read-only checkout", "Your account can view these files. Saving and terminal access are unavailable.", "Check access"),
        }[key]
        buttons = [("Discard", "code-editor", "bad")] if key == "code-dirty" else []
        editor += box(title, copy, *buttons, ("Cancel", "code-editor"), (choice, "code-split" if key == "code-conflict" else "code-editor", "primary"))
    editor += code_lines(DIFF if key in {"code-git", "code-conflict", "code-search"} else CODE, editable=key == "code-editor")
    split = ('<div class="secondary"><div class="tabs filetabs">' + link("types.ts　 ×", "code-editor", "active") + '</div>'
             + code_lines(["export type Preferences = {", "  enabled?: boolean", "}"]) + '</div>') if key == "code-split" else ""
    term = ""
    if key == "code-disconnected":
        term = ('<div class="terminal"><div class="row terminal-head">'
                '<div class="tabs"><b>Terminal</b>' + link("zsh　 ×", "code-editor") + '</div>'
                '<div class="row terminal-status"><span>Disconnected</span>'
                + link("Reconnect", "code-terminal", "primary") + '</div></div>'
                '<p>The last command may still be running.</p></div>')
    if key == "code-terminal":
        term = ('<div class="terminal"><div class="row terminal-head">'
                '<div class="tabs"><b>Terminal</b>' + link("zsh　 ×", "code-editor") + '</div>'
                '<div class="row terminal-status"><div class="selection-slot"><span>Connected</span>'
                '<button data-selection disabled>Add selection</button></div>'
                '<button aria-label="Terminal menu" popovertarget="term-options">•••</button>'
                '<div id="term-options" role="menu" class="file-actions" popover>'
                '<button role="menuitemcheckbox" aria-checked="false">Watch only</button></div></div></div>'
                + '<pre>atlas % npm test\n✓ keeps a personal setting\n✓ inherits when unset\n✓ preserves an explicit false\n\natlas % ▌</pre></div>')
    modal = ""
    if key in {"code-quit", "code-quit-failed"}:
        failed = key == "code-quit-failed"
        pending = line("src/settings.ts", "Atlas · main") if not failed else ""
        pending += line("docs/preferences.md", "Atlas docs · draft")
        if failed:
            pending += '<p role="alert" class="bad">Couldn’t save docs/preferences.md. Changed on disk. Compare it in Code before saving.</p>'
        actions = controls(("Discard", "warm", "bad"), ("Cancel", "code-conflict" if failed else "code-editor"), ("Save all", "code-quit-failed", "primary"))
        modal = ('<div class="quit-shade"><div class="quit-dialog" role="dialog" aria-label="Save changes before quitting?">'
                 '<h3>Save changes before quitting?</h3><p>Quitting will close all Code workspaces. Discarding will lose the edits listed below.</p>'
                 + pending + actions + '</div></div>')
    return (rail + f'<aside class="tree">{pane}</aside><div class="workarea"><div class="editor"><div>{editor}</div>{split}</div>{term}'
            + '<div class="status row">' + icon("branch") + ' main*' + SPACER + link("Terminal", "code-terminal")
            + '<span class="wide">Ln 7, Col 25　　 Spaces 2　　 UTF-8</span> TypeScript</div></div>' + modal)


def center(title, text, *actions):
    return f'<div class="center">{LOGO}<h1>{title}</h1><p>{text}</p>{controls(*actions)}</div>'

PREFERENCES = [
    ("preferences", "General", [("Appearance", "System"), ("Motion", "Follow system"), ("Language", "English"), ("Launch at login", "Off")]),
    ("preferences-chat", "Chat & Code", [("Reading width", "760 px"), ("Text size", "16 px"), ("Editor font", "JetBrains Mono"), ("Save on focus change", "Off")]),
    ("preferences-projects", "Projects", [("Default checkout", "Local"), ("Open last project", "On"), ("Project access", "Ask each time")]),
    ("preferences-crew", "Crew & automation", [("Chat contact", "Chief of Staff"), ("Background work", "Ask first"), ("Run limit", "3 at once")]),
    ("preferences-access", "Connections & access", [("Local provider", "Connected"), ("Remote devices", "1 paired"), ("Project permissions", "Ask before changes")]),
    ("preferences-account", "Account & usage", [("Current account", "Personal"), ("Usage", "68% remaining"), ("Diagnostics", "Off")]),
]


def disk_guard():
    title = "Free disk space Crew needs"
    return (
        '<h2>Maintenance</h2><div class="sub">All projects</div><h3>Storage</h3>'
        f'<strong>{title}</strong><p>Crew pauses new runs and worktrees below this amount of free space on this device. '
        'Enter 1 to 500 whole GB.</p>'
        f'<form class="row disk-floor" aria-label="{title}"><input class="field" type="number" aria-label="{title}" '
        'min="1" max="500" step="1" required value="5" aria-invalid="false"> GB '
        '<button class="primary" disabled>Save</button><output></output></form>'
    )


def browser_toolbar():
    sizes = [("Phone", 393, 852), ("Large phone", 430, 932), ("Tablet", 820, 1180),
             ("Laptop", 1280, 800), ("Desktop", 1920, 1080)]
    presets = "".join(f'<option value="{w},{h}">{label}, {w} by {h}</option>' for label, w, h in sizes)
    return (
        '<h2>Browser</h2><div class="device-toolbar row" role="toolbar" aria-label="Device toolbar">'
        '<select aria-label="Device"><option value="fit">Fit panel</option>' + presets.replace('<option ', '<option selected ', 1)
        + '<option value="custom" hidden>Custom</option></select><div class="row">'
        '<input aria-label="Width" inputmode="numeric" value="393"> × <input aria-label="Height" inputmode="numeric" value="852">'
        '<button aria-label="Lock aspect ratio" title="Lock aspect ratio" aria-pressed="false">'
        '<svg class="ico" viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="11" rx="2"/>'
        '<path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg></button>'
        '<button aria-label="Rotate" title="Rotate">↻</button></div></div>'
    )


def device_notifications():
    triggers = [
        ("Questions", "Chief of Staff has a question about delegated work."),
        ("Approvals", "A command or tool needs your approval."),
        ("Blocked merges", "A merge is waiting for your decision."),
        ("Failing watch", "A watch failed or could not run."),
        ("Daily digest", "A summary at your scheduled digest time."),
    ]
    rows = "".join(
        f'<li><div><b>{label}</b><small>{description}</small></div>'
        f'<input type="checkbox" role="switch" aria-label="{label}" checked></li>'
        for label, description in triggers)
    return (
        '<div class="device-alerts" role="region" aria-label="Device notifications">'
        '<div><b>Device notifications</b><small>Choose which Crew updates to receive on this device across all projects.</small></div>'
        '<label><span>On</span><input type="checkbox" role="switch" aria-label="Device notifications" checked></label>'
        '<p role="status"><span>Notifications are blocked by your computer. Allow Orbyn in System Settings › Notifications on macOS '
        'or Settings › System › Notifications on Windows.</span>'
        '<span hidden>Crew notifications are off. Items still appear in Inbox.</span></p>'
        f'<ul aria-label="Notification triggers">{rows}</ul></div>'
    )


def panel(key, title, content, nav="work", selected="", **nav_options):
    side = link("Return to workspace", "chat-live", "", "back")
    if nav in {"providers", "usage"}:
        side += '<input class="field" type="search" aria-label="Search settings" placeholder="Search settings">'
        if nav == "providers":
            side += ('<div class="over">Settings</div>' + link("Connections & access", "preferences-access")
                     + link("Account & usage", "usage-overview") + '<div class="over">Providers</div>'
                     + "".join(link(label, target, "active" if target == key else "") for target, label in [
                         ("providers-index", "All providers"), ("provider-codex", "Codex"), ("provider-claude", "Claude Code"),
                         ("provider-pi", "Pi"), ("provider-deepseek", "DeepSeek Harness"), ("provider-antigravity", "Antigravity"),
                         ("provider-opencode", "OpenCode"), ("provider-unknown", "Custom adapter")]))
        else:
            active = "usage-overview"
            if key.startswith("usage-limits"):
                active = "usage-limits"
            elif key == "usage-billing" or key.startswith("usage-org-billing"):
                active = "usage-billing"
            elif key == "usage-coverage":
                active = "usage-coverage"
            side += ('<div class="over">Account &amp; usage</div>'
                     + "".join(link(label, target, "active" if target == active else "") for target, label in [
                         ("usage-overview", "Usage"), ("usage-limits", "Limits"), ("usage-billing", "Account billing"), ("usage-coverage", "Coverage")])
                     + '<div class="over">Settings</div>' + link("Account & usage", "preferences-account")
                     + link("Connections & access", "preferences-access"))
        return f'<aside>{side}</aside><div class="workarea"><div class="scroll"><div class="measure form page-wide"><h1>{title}</h1>{content}</div></div></div>'
    if nav == "settings":
        side += '<input class="field" type="search" aria-label="Search settings" placeholder="Search settings">'
        side += "".join(link(label, target, "active" if target == key else "") for target, label, _ in PREFERENCES)
    elif nav == "maintenance":
        side += '<input class="field" type="search" aria-label="Search settings" placeholder="Search settings">'
        side += "".join(link(label, target, "active" if target == key else "") for target, label, _ in PREFERENCES)
        side += link("Maintenance", "update-unavailable", "active" if key in {"update-unavailable", "update-unavailable-narrow"} else "")
    elif nav == "project":
        side += '<div class="over">Atlas</div>' + "".join(link(label, target, "active" if target == key else "") for target, label in [
            ("project-settings", "Project settings"), ("skills", "Skills"), ("memory", "Memory"), ("account", "Account"), ("preview-devices", "Devices")])
    elif nav == "session":
        side += '<div class="over">Remember notifications</div>' + "".join(link(label, target, "active" if target == key else "") for target, label in [
            ("chat-plan", "Plan"), ("work-diff", "Changes"), ("crew-activity", "Evidence"), ("crew-futures-entry", "Compare approaches"), ("crew-futures-history", "Decisions")])
    else:
        side = ""
        if selected == "work-scheduled":
            side = '<div class="over">Open</div>' + link("Morning checks", "work-scheduled", "active") + link("New schedule", "work-schedule-edit")
    sidebar = chat_nav(True, destination=key, selected=selected, extra=side, **nav_options) if nav == "work" else f'<aside>{side}</aside>'
    if selected in {"work-reviews", "work-issues"}:
        return sidebar + triage(key, selected, title, content, link)
    if selected == "crew-team":
        activity = (key == "crew-activity" or key == "crew-return-briefing"
                    or key.startswith(("crew-reality-", "crew-routine-", "crew-feature-", "crew-control-")))
        content = ('<nav class="row">' + link("Team", "crew-team", "" if activity else "active")
                   + link("Activity", "crew-activity", "active" if activity else "") + '</nav>' + content)
    return f'{sidebar}<div class="workarea"><div class="scroll"><div class="measure form"><h1>{title}</h1>{content}</div></div></div>'


def run_state_frames():
    bar = f'<div class="bar"><span class="sub wide">Atlas　 /</span><strong>Remember notifications</strong>{SPACER}' + link("main", "code-git", "wide", "branch") + '</div>'
    def state_thread(key, summary, state_html, *, motion="", live=False, dialog="", narrow=False):
        content = state_html
        body = (chat_nav(True) + f'<div class="workarea">{bar}<div class="scroll"><div class="measure copy">{content}</div></div>'
                + composer(key, live, "") + '</div>' + dialog)
        return body

    limit_grid = ('<div class="run-state-grid">'
                  '<div><small>Current step</small><b>Add the focus trap to the settings dialog</b></div>'
                  '<div><small>Last durable progress</small><b>12 of 20 audit rows written · recorded 11:56</b></div>'
                  '<div><small>Turns</small><b>20 of 20</b><small>effective window (turns_used + step_count − 1); pauses at step 21</small></div>'
                  '<div><small>Cumulative usage</small><b>5,800,000 tokens</b><small>worker session · never parent total</small></div>'
                  '<div><small>Context</small><b>51%</b></div>'
                  '<div><small>Last activity</small><b>10:43</b></div>'
                  '</div>')
    projection_note = '<p class="provider-sub" data-projection="policy-turn-budget-stop-label">Design-ahead read projection: policy, effective turn window and structured stop label are derived for display from the project profile and run fields; SessionWorker/CrewGoal do not persist them today. No new ledger or table; read-only projection.</p>' 
    limit_paused = ('<div class="run-state-card" data-run-state="turn-limit-paused" data-execution-policy="finite" role="status" aria-label="Task paused at turn budget">'
                    '<div class="run-state-head"><span class="pill wait">Paused</span><span class="pill wait">Stopped · turn budget</span><span class="chip">Finite · 20 turns</span></div>'
                    '<p class="run-state-lead"><b>Builder reached the 20-turn budget for this task.</b></p>'
                    + limit_grid +
                    '<p class="run-state-note"><b>No silent re-run. The goal stays Active.</b> The saved turn limit (20 turns) is preserved. Continue U2 resets this task’s turn window (turns_used) and gives another 20-turn window explicitly. If it hits the budget again, it pauses for you.</p>'
                    + projection_note +
                    '<div class="controls"><a href="#work-diff">Review changes</a></div>'
                    '</div>')
    add("Run states", "crew-run-limit-paused", "Paused at the turn budget",
        "task paused at the turn budget, goal stays Active. Paused + Stopped · turn budget; Builder reached the 20-turn budget for this task; policy Finite · 20 turns (design-ahead read projection); current step, last durable progress, Turns 20 of 20 effective window (turns_used + step_count − 1; pauses at step 21), cumulative usage 5,800,000 tokens, context 51%, last activity 10:43; actions Continue U2 (resets task_turns_used; explicit new 20-turn window; if it hits the budget again it pauses), Stop, Review changes; no silent re-run; saved turn limit preserved; projection note visible. Light/Dark/Dim; narrow run-state rows wrap.",
        state_thread("crew-run-limit-paused", "Paused · Stopped · turn budget", limit_paused, motion="waiting"))

    fallback_state = ('<div class="callout alert" role="alert" data-policy-fallback="finite" data-saved-policy-version="2">'
                      '<b>Running as Finite fallback</b>'
                      '<p>This build doesn’t recognize this project’s saved execution policy (version 2). The saved policy is kept. Update Orbyn to use it. <a href="#update-unavailable">Open app updates</a> Saved policy version 2 is preserved; no control here rewrites it to Finite.</p>'
                      '</div>'
                      '<div class="run-state-card" data-run-state="turn-limit-paused-fallback" data-execution-policy="finite-fallback" role="status" aria-label="Task paused at turn budget while running as Finite fallback">'
                      '<div class="run-state-head"><span class="pill wait">Paused</span><span class="pill wait">Stopped · turn budget</span><span class="chip">Finite fallback · 20 turns</span></div>'
                      '<p class="run-state-lead"><b>Paused at the 20-turn budget while running as Finite fallback.</b></p>'
                      + limit_grid +
                      '<p class="run-state-note"><b>Stop and Continue stay usable.</b> Continue U2 resets this task’s turn window (turns_used) and starts another 20-turn window explicitly; the goal stays Active; no automatic replacement attempt is started; the saved policy stays version 2.</p>'
                      + projection_note +
                      '</div>')
    add("Run states", "crew-run-policy-finite-fallback", "Running as Finite fallback",
        "saved policy unsupported (rollback/future version). Running as Finite fallback; This build doesn’t recognize this project’s saved execution policy (version 2). The saved policy is kept. Update Orbyn to use it.; Paused + Stopped · turn budget; Paused at the 20-turn budget while running as Finite fallback; Turns 20 of 20 effective window (pauses at step 21); controls Stop and Continue remain usable; Continue resets task_turns_used; goal stays Active; Open app updates; no control rewrites the saved policy; saved policy version 2 stays stored; no automatic replacement attempt; policy/turn-budget/stop-label read projection noted. Light/Dark/Dim.",
        state_thread("crew-run-policy-finite-fallback", "Paused · Stopped · turn budget", fallback_state, motion="waiting"))

    running_state = ('<div class="run-state-card" data-run-state="running-continuous" data-execution-policy="continuous" role="status" aria-label="Continuous run running">'
                     '<div class="run-state-head"><span class="pill blue">Running · Continuous</span><span class="chip">No turn limit</span><span class="chip">Stop always available</span></div>'
                     '<p class="run-state-lead"><b>Builder is past the 20-turn finite window and still making progress.</b></p>'
                     '<div class="run-state-grid">'
                     '<div><small>Current step</small><b>Add the focus trap to the settings dialog</b></div>'
                     '<div><small>Last durable progress</small><b>12 of 20 audit rows written · recorded 11:56</b></div>'
                     '<div><small>Turns</small><b>24</b></div>'
                     '<div><small>Cumulative usage</small><b>5,800,000 tokens</b><small>worker session · never parent total</small></div>'
                     '<div><small>Context</small><b>51%</b></div>'
                     '<div><small>Last activity</small><b>10:43</b></div>'
                     '</div>'
                     '<p class="run-state-note">No stop reason is recorded while running. Stop ends the active run; recorded changes, checks and receipts are kept.</p>'
                     '<div class="controls"><button type="button">Stop</button><a href="#work-diff">Review changes</a></div>'
                     '</div>')
    stop_dialog = ('<div class="dialog-backdrop"><div class="provider-dialog run-stop-dialog" role="dialog" aria-modal="true" aria-label="Stop this task?">'
                   '<div class="provider-dialog-head"><h3>Stop this task?</h3></div>'
                   '<p>Stop ends the active run; recorded changes, checks and receipts are kept. Queued messages, if any, stay editable.</p>'
                   '<p class="provider-sub">Keep working is the focused/default action. Stop is always available; Escape or Cancel returns without stopping, and nothing is cancelled before you confirm. Read projection: policy, effective turn window and stop labels are design-ahead (project profile + run fields), not persisted on SessionWorker/CrewGoal today; no new ledger/table.</p>'
                   '<div class="provider-dialog-foot"><button type="button" class="primary">Keep working</button><button type="button" class="danger">Stop task</button></div>'
                   '</div></div>')
    stop_note = "human stop confirmation over a running Continuous task. Stop this task?; body Stop ends the active run; recorded changes, checks and receipts are kept. Queued messages, if any, stay editable.; Keep working focused/default (primary) and Stop task (danger); Stop always available; Escape/Cancel returns without stopping; nothing is cancelled before confirm; no stop reason while running; focused/default order and close return; Stop ends the active run; read projection note visible. Light/Dark/Dim; narrow variant at 420 px."
    add("Run states", "crew-run-stop-confirm", "Stop this task?",
        stop_note,
        state_thread("crew-run-stop-confirm", "Running · Continuous", running_state, motion="type", dialog=stop_dialog))
    add("Run states", "crew-run-stop-confirm-narrow", "Stop this task? · narrow",
        "Narrow 420 px stop confirmation: dialog stacks within the 420 px sheet; Keep working and Stop task remain reachable in order; copy wraps without sideways scroll; focus trap and Escape/Cancel semantics unchanged; Light/Dark/Dim.",
        state_thread("crew-run-stop-confirm", "Running · Continuous", running_state, motion="type", dialog=stop_dialog), narrow=True)


def screens():
    for key, title, note in [
        ("chat-empty", "New chat", "Show the new chat plus on an empty project without hover. Start with the composer ready. Every new chat starts a Chief of Staff session."),
        ("chat-chief-loading", "Loading Chief of Staff", "The draft remains editable. Wait for the configured model and effort before sending."),
        ("chat-chief-unavailable", "Chief of Staff settings unavailable", "Keep the draft, offer Retry and Settings, and never substitute another model."),
        ("chat-live", "Live run", "Open settings.ts:7 to focus Code at the linked location. A later click, typing or focus change takes priority. Expand the run for assignments. Typing reveals Queue alongside Stop. Thread menu → Details shows pull requests and Automations. Manage scheduled tasks opens Scheduled directly. Activity → Linked threads opens a read-only side record. Ask Chief of Staff attaches it to the parent draft. In a standalone chat, Bring back, Delete and Close sit below the header. Bring back needs a used chat and an idle parent. Tools → Library opens saved items when available. Back to Tools restores the engine report. Menus inside a modal stay above its content and keep focus in that dialog. Import and export use sample data only."),
        ("chat-solo", "First message", "Dock the composer in 200 ms. Reveal the first reply once, then stream without animating individual words."),
        ("chat-queued", "Queued follow-up", "Editing a queued message must preserve the live run and the other drafts."),
        ("chat-attachments", "Attachments", "Review a local file and the draft before sending."),
        ("chat-approval", "Mixed approvals", "Keep one decision in context. Only the two running assignments count as working."),
        ("chat-history", "Reading earlier messages", "Preserve selection and scroll position. Only Jump to latest resumes following the live edge."),
        ("chat-recovery", "Interrupted send", "Keep the draft and attachments. A connection failure leaves delivery uncertain."),
        ("chat-restored", "Connection restored", "Read current state before offering a retry. Never replay a sent message."),
        ("chat-complete", "Finished", "Show changed files and distinguish completion from verification."),
        ("narrow-chat", "Narrow conversation", "Open the sidebar on demand. Queue and Stop stay reachable."),
        ("windows", "Windows title bar", "Reserve space for system caption controls. Keep the mode switch in the title bar."),
        ("crew-handoff", "Handoff", "Builder glances toward Reviewer, who acknowledges once. Replay demonstrates a new transfer."),
        ("crew-waiting", "Waiting for you", "No worker is running. Resolve the first of two scoped decisions."),
        ("crew-quota", "Model limit reached", "Keep one still face and no active typing. Name the model and show the next safe action."),
        ("crew-stop", "Stop failed", "State the remaining work and keep the failed stop visible until resolved."),
        ("crew-cancelled", "Stopped · Changes kept", "Stopped · Stopped by you (live; after reload a bare Stopped is not distinguishable without a closed cause); Stop ended the active run; recorded changes, checks and receipts are kept; Continuous policy; Review changes and View checks stay available; nothing is marked verified."),
        ("crew-verified", "Verified", "Present actual successful checks separately from the result."),
    ]:
        add("Run states" if key.startswith("crew-") else "Chat", key, title, note, chat(key), narrow=key=="narrow-chat", windows=key=="windows")
    run_state_frames()


    crew_tabs = ["Background", "Merge queue", "Dashboard", "Capacity", "Coverage"]
    samples = ["Builder · Checking settings.ts", "One change ready for review", "3 checks passed", "2 of 3 slots available", "All active roles are assigned"]
    crew_panel = ('<div class="thread-activity crew-panel"><div class="bar">' + link("Open in Crew", "crew-team") + SPACER + glyph("back", "Close Crew", "chat-live")
                  + '</div><div class="row" role="tablist" aria-label="Crew views">'
                  + ''.join(f'<button role="tab" id="crew-tab-{i}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}" aria-controls="crew-view">{label}</button>' for i, label in enumerate(crew_tabs))
                  + '</div><div id="crew-view" role="tabpanel" aria-labelledby="crew-tab-0">'
                  + ''.join(f'<p{"" if i == 0 else " hidden"}>{sample}</p>' for i, sample in enumerate(samples)) + '</div></div>')
    add("Panels", "panel-crew", "Crew panel", "The Crew shortcut opens one panel. Switch sections with arrow keys or Home and End.",
        chat("chat-history").replace('</strong>', '</strong>' + link("Crew", "chat-live", "active"), 1) + crew_panel)
    add("Chat", "chat-focus", "Focus view", "Toggle Focus view or use ⌘⌥F / Ctrl+Alt+F. Hide both optional panes. Exit restores the previous view and width.",
        chat("chat-history").removeprefix(chat_nav(True)))
    for key, narrow in [("chat-chief-context", False), ("chat-chief-narrow", True)]:
        add("Chat", key, "Ask Chief of Staff", "Restore the parent session and draft. Remove the review context independently. No message is sent on navigation.",
            chat("chat-history").replace('<div class="composer-box">', '<div class="composer-box"><div class="worker-context">' + face("reviewer")
                + '<span>Reviewer · settings.ts · Atlas</span><button aria-label="Remove review context">×</button></div>')
                .replace('placeholder="Ask Chief of Staff…"></textarea>', 'placeholder="Ask Chief of Staff…">Check dark mode too</textarea>'), narrow=narrow)
    add("Chat", "chat-side-context", "Ask about a previous side chat", "Open a read-only side record through Details. The question belongs in its parent chat.",
        chat("chat-history").replace('<div class="composer-box">', '<div class="composer-box"><div class="worker-context"><span>Side chat · Remember notifications</span><button aria-label="Remove side chat context">×</button></div>'))
    picker = (field("Search projects", "") + line("No project", "Chat without folder access", "Select", "chat-unscoped") + line("Atlas", "Local · main", "Select", "chat-live")
              + line("Atlas docs", "Local · draft", "Select", "chat-history") + '<div class="over">Atlas</div>'
              + controls(("Skills", "skills"), ("Memory", "memory")))
    add("Chat", "project-picker", "Project picker", "Select a project for Skills or Memory. Shift adds another project to the conversation filter. In a nested picker, selecting a value or pressing Escape returns focus to its field and keeps the parent open.",
        chat("chat-history") + '<div class="project-popup">' + picker + '</div>')
    for key, title, note in [
        ("code-empty", "No folder", "Open or clone a folder without creating a conversation."),
        ("code-editor", "Editor", "Opening a file in Explorer puts the caret in the editor, ready to type. Use arrows, Home and End to navigate. Expand fixtures for 200 rows at a time, up to 1,000 of 1,206 shown. Filter to reach the rest. A + after the total marks a lower bound. Drag types.ts to tests or Checkout root, or use Rename or move. Refuse outside drags and moves with unsaved edits. Right-click a file for Open in an outside editor or Add to Chat. Both actions need an open chat on this checkout. Dropping on Chat also adds a removable path without sending unsaved text or the draft. The status bar and checkout picker follow external branch changes."),
        ("code-search", "Search and replace", "Inspect matches and the replacement diff before writing."),
        ("code-git", "Source Control", "Review the selected diff and stage or unstage a file. Keep pending edits in the tree."),
        ("code-terminal", "Terminal", "Open the checkout shell on demand. In the narrow terminal drawer, Add selection shares the Connected slot so the output stays in place. Watch only shows a checkmark in the Terminal menu."),
        ("code-split", "Split editors", "The second group opens on request. Collapse the split before clipping code."),
        ("code-conflict", "File conflict", "Compare disk and local versions before overwriting either. Explorer highlights conflicts with ! and strikes through deleted files marked D."),
        ("code-stale", "Checkout recovery", "Show the update guidance only when the selected folder exists and the service returns no checkout revisions. Label missing and locked checkouts in the picker and disable entries without a revision. Keep unsaved edits when a folder moves. Offer Open replacement folder only after verifying the new checkout."),
        ("code-dirty", "Close dirty file", "Keep the tab open until the user chooses how to handle unsaved changes."),
        ("code-quit", "Quit with edits", "Save all checks each revision. Discard needs an explicit choice. Cancel is focused by default."),
        ("code-quit-failed", "Quit blocked", "Leave the window open and list only unsaved files. Resolve disk conflicts in Code before retrying."),
        ("code-readonly", "Read-only root", "Explain the missing permission and keep file content available."),
        ("code-disconnected", "Disconnected shell", "Reconnect without repeating the last command. In a terminal drawer up to 600 px wide, wrap the status and Reconnect below the tabs so both stay reachable."),
        ("narrow-code", "Narrow editor", "Keep code usable with the tree closed. Toggle the tree with the sidebar control."),
    ]:
        add("Code", key, title, note, code(key), code=True, narrow=key=="narrow-code")

    for key, title, desc, actions in [
        ("first-run", "Open a project", "Choose a folder or clone a repository to get started.", [("Open folder","trust","primary"),("Clone repository","clone"),("Connect provider","sign-in")]),
        ("trust", "Trust Atlas?", "Opening ~/Projects/Atlas allows project tools to run scripts and change files. Only trust code you know.", [("Cancel","first-run"),("Read only","code-readonly"),("Trust folder","chat-empty","primary")]),
        ("sign-in", "Connect your provider", "Sign in through your browser to use this provider. Your project stays open.", [("Cancel","first-run"),("Continue in browser","warm","primary")]),
        ("launch-slow", "Restoring your workspace", "Waiting for the local service to respond…", [("View diagnostics","launch-error")]),
        ("launch-error", "The service didn’t start", "The local service closed before Atlas could open. Your files are unchanged.", [("Open another folder","first-run"),("Restart service","restart","primary")]),
        ("restart", "Restart the local service?", "Active commands may stop. Your unsent drafts will be kept.", [("Cancel","launch-error"),("Restart","warm","primary")]),
        ("missing-project", "Atlas has moved", "The previous folder is unavailable. Locate the project to restore its tabs.", [("Choose another project","switch-project"),("Locate folder","trust","primary")]),
        ("unknown-link", "This link is unavailable", "The project may have moved, or you may no longer have access.", [("Choose a project","switch-project","primary")]),
        ("narrow-start", "Open a project", "Choose how to open your workspace.", [("Open folder","trust","primary"),("Clone repository","clone")]),
    ]:
        add("Startup", key, title, desc, center(title, desc, *actions), plain=True, narrow=key=="narrow-start")
    add("Startup", "launch", "Cold launch", "Skip the mark on a fast launch. After 400 ms, fade it in for 140 ms. Show the actual stage after two seconds.",
        f'<div class="boot" style="margin:auto">{LOGO}</div>', plain=True)
    add("Startup", "warm", "Warm return", "Restore the previous workspace directly, without replaying a splash.", chat("chat-history").replace('class="reply"', 'class="history"'))
    add("Startup", "clone", "Clone repository", "Confirm the destination before cloning. Resolve trust separately.",
        center("Clone repository", field("Repository", "https://example.org/atlas.git") + field("Local folder", "~/Projects/Atlas"), ("Cancel","first-run"),("Clone","trust","primary")), plain=True)
    add("Startup", "switch-project", "Switch projects", "Preserve the active checkout and branch context across switches.",
        center("Open project", field("Find a project","") + line("Atlas", "~/Projects/Atlas · main · Local", "Resume", "warm") + line("Atlas docs", "Remote · docs", "Connect", "sign-in"), ("Open folder","trust"),("Clone","clone")), plain=True)

    def view(group, key, title, note, content, nav="work", selected="", narrow=False):
        add(group, key, title, note, panel(key, title, content, nav, selected), narrow=narrow)

    def crew(key, title, note, content):
        view("Crew", key, title, note, content, "work", "crew-team")

    crew("crew-team", "Project Crew", "Show configured roles and actual availability. Open Activity for project events.",
         '<p>Atlas · 3 available</p>' + "".join(line(ROLES[r][0], ROLES[r][1], "Edit", "crew-setup", face(r)) for r in ["chief","builder","reviewer"])
         + controls(("All roles","crew-bots"),("New chat with Chief of Staff","chat-empty","primary")))
    view("Settings", "chief-settings", "Chief of Staff", "New sessions inherit the saved model and effort together. Preserve the draft while loading.",
         person("chief", "Your contact for every new chat")
         + line("Model", "Sonnet 4.6") + line("Effort", "Medium") + line("Permissions", "Ask before changes")
         + controls(("Back to draft", "chat-empty"), ("New chat", "chat-empty", "primary")), "settings")
    crew("crew-worker-record", "Reviewer · settings.ts", "Delegated work is read-only. Ask Chief of Staff returns to the parent draft with this review attached.",
         person("reviewer", "Checked two changes · Finished") + line("Delegated by Chief of Staff", "Atlas · main · Remember notifications", "Parent chat", "chat-live")
         + box("Explicit preferences", "The saved value takes precedence. The false case still needs a test.",
               ("Evidence", "work-diff"), ("Ask Chief of Staff", "chat-chief-context", "primary")))
    crew("crew-bots", "Bot identities", "Each role has its own silhouette. The selected worker can animate at 28 px or larger. Compact identities stay still.",
         "".join(line(name, duty, "View", "crew-setup", face(r, "scan" if r=="researcher" else "", 32)) for r,(name,duty,_) in ROLES.items()))
    crew("crew-setup", "Set up your team", "Chief of Staff coordinates the available roles. A missing worker does not block a new chat.",
         person("chief","Coordinates work · Local") + person("builder","Edits project files · Local") + person("reviewer","Provider connection required")
         + box("Reviewer needs a connection","Chief of Staff can continue without Reviewer.",("Return to chat","chat-live"),("Connect provider","sign-in","primary")))
    crew("crew-activity", "Project activity", "keep failed calls separate from the run outcome, and show precise run/proof state in place. In trusted local projects, load the briefing or a record only when expanded under All. Clear the briefing on collapse or loss of trust. Show loading, empty and retry states in place. Discard old records when the project changes. Adds turn-budget paused, Finite-fallback and stopped rows plus proof freshness/incomplete rows; policy/turn-budget/stop-label rows are design-ahead read projections; existing Continuity/provider pause, loading, empty and retry unchanged. Includes an Always-On record row linking to crew-always-on (#3863).",
         '<details><summary>While you were away</summary>' + line("Project briefing", "Two updates", "Inspect", "crew-return-briefing") + '</details>'
         + line("11:41　 Proof · settings.ts", "3 checks passed · current head a41c9e2 · Fresh · 1 reviewer lane", "Open proof", "crew-proof-detail", face("qa"))
         + line("11:40　 Proof · docs", "Stale · docs check covers a41a0; current head e7d03bb", "Open proof", "crew-proof-stale", face("qa"))
         + line("11:39　 Incomplete local report", "Builder interrupted before checks finished; saved on this device", "Open report", "crew-proof-incomplete", face("builder"))
         + '<section aria-label="Crew records">'
         + '<details><summary>Continuity</summary>' + line("Builder", "Paused after a provider disconnect", "Inspect", "crew-continuity-fallback") + '</details>'
         + '</section>'
         + line("11:36　 Builder paused at the turn limit", "Paused · Stopped · turn budget · Finite · 20 turns · Goal stays Active · No automatic re-run", "Inspect", "crew-run-limit-paused", face("builder"))
         + line("11:35　 Builder running as Finite fallback", "Saved policy version 2 not supported · Saved policy kept", "Inspect", "crew-run-policy-finite-fallback", face("builder"))
         + line("11:34　 Builder stopped", "Stopped · Stopped by you · Stop ended the active run · recorded changes, checks and receipts kept", "Inspect", "crew-cancelled", face("builder"))
         + line("11:33　 Goal activity", "Goal active · Builder paused at turn budget · Continue resets task window · Stop goal", "Open goal", "crew-goal-activity-stopped", face("chief"))
         + '<section aria-label="Crew records">'
         + '<details><summary>Workspace access</summary>' + line("Builder", "Read access", "Inspect", "crew-workspaces-takeover") + '</details>'
         + '<details><summary>Always-On</summary>' + line("Design drift", "1 open observation · 1 runner lease", "Inspect", "crew-always-on") + '</details>'
         + '<details><summary>Compare evidence</summary>' + line("Notifications", "No winner", "Inspect", "crew-reality-compare") + '</details>'
         + '<details><summary>Feature health</summary>' + line("Notification preferences", "At risk", "Inspect", "crew-feature-health") + '</details></section>'
         + line("11:42　 Reviewer checked settings.ts", "Finished · two changes", "Inspect", "crew-worker-record",face("reviewer"))
         + line("11:38　 Builder updated preferences", "Finished · unverified", "Open run", "chat-complete",face("builder"))
         + '<details><summary>11:35　 Read 2 files</summary>' + line("settings.ts","11:35 · Read succeeded") + line("types.ts","11:34 · Read succeeded") + '</details>'
         + line("11:31　 Test command failed","Exit 1 · Missing fixture", "Inspect","crew-feature-health",face("qa")))
    view("Work", "work-reviews", "Keep notification preferences", "Inspect the change, checks and unresolved comments. Below 900 px, stack supporting details under the change with a divider and 16 px gutters.",
         '<div class="review-layout"><div><p>#84 · settings → main　 ·　 2 files changed</p><p>Keep an explicit choice when team defaults change.</p></div><div>'
         + line("3 checks passed","Latest revision · 4 minutes ago","Evidence","crew-verified")
         + line("1 unresolved comment","What happens when the stored value is false?","View diff","work-diff",face("reviewer")) + '</div></div>', selected="work-reviews")
    view("Work","work-diff","Review changes","Inspect the file at reading width and keep feedback beside the relevant lines.",
         '<b>src/settings.ts</b>' + code_lines(DIFF) + person("reviewer", "Is an explicit false preserved?") + link("Ask Chief of Staff", "chat-chief-context") + controls(("Open file","code-editor"),("Back to review","work-reviews")), selected="work-reviews")
    view("Work","work-review-failed","Checks unavailable","Retain the selected change while its status is unknown.",box("Couldn’t load checks","The remote connection timed out.",("Retry","work-reviews","primary")), selected="work-reviews")
    view("Work","work-issues","Reset on restart","At 1160 px and up, show the first matching issue beside the queue. Preserve filter and scroll on selection.",
         '<p>#29 · Open</p><p>After a restart, my notification setting returns to the team default.</p>' + line("Steps to reproduce", "Turn off notifications. Reopen Atlas.") + controls(("Comment","work-issue-comment"),), selected="work-issues")
    view("Work","work-issue-comment","Add a comment","Keep the draft if posting fails.",field("Comment on #29","I see this on a new profile.") + controls(("Cancel","work-issues"),("Post comment","work-issues","primary")), selected="work-issues")
    for queue, noun, title, text in [
        ("work-reviews", "Reviews", "Retry sync", "Retry after the service reconnects. Keep the user’s last change."),
        ("work-issues", "Issues", "Missing icon", "The notification icon disappears when I switch themes."),
    ]:
        view("Work", queue + "-next", title, "Replace the selected record in place. Ignore late responses from earlier selections.", '<p>' + text + '</p>', selected=queue)
        view("Work", queue + "-loading", noun + " · Loading", "Remove old content and actions immediately when selecting another row.", "", selected=queue)
        view("Work", queue + "-list", noun + " · List", "Below 1160 px, keep one pane open. Back restores the query and scroll.", "", selected=queue, narrow=True)
        view("Work", queue + "-narrow", noun + " · Detail", "Return to the same selection with Back.", '<p>' + ("Keep explicit choices when defaults change." if queue == "work-reviews" else "My setting resets after a restart.") + '</p>', selected=queue, narrow=True)
    view("Work", "updates", "Updates", "Keep unread updates separate from approval counts.", line("Desktop update", "One update available", "Review", "update-failed"))
    view("Work","work-scheduled","Morning checks","Show the checkout, cadence and authority before allowing edits.",
         line("Next run","Monday · 09:00 Australia/Melbourne") + line("Scope","Atlas · main · Read only") + line("Task","Report failing checks to Inbox") + controls(("Edit schedule","work-schedule-edit","primary"),), selected="work-scheduled")
    view("Work","work-schedule-edit","Edit schedule","Confirm the local time zone and permissions for unattended work.",
         field("Task","Report failing checks to Inbox") + field("Schedule","Weekdays at 09:00") + field("Time zone","Australia/Melbourne") + line("Access","Read only · Atlas") + controls(("Cancel","work-scheduled"),("Save schedule","work-scheduled","primary")), selected="work-scheduled")
    view("Work","archive","Archived chats","Archive belongs to Chat. Restore a session without changing the current project.",line("Prepare the beta","Atlas · Last week","Restore","chat-history"),"session")
    view("Chat","chat-plan","Remember notifications","Keep plan edits local until saved. Show prerequisites before handing work to Crew.",
         line("1　 Read existing preferences","Complete") + line("2　 Update settings.ts","In progress · Builder") + line("3　 Verify the migration","Waiting for step 2") + controls(("Compare approaches","crew-futures-entry"),("Return to run","chat-live","primary")),"session")

    for key, label, rows in PREFERENCES:
        content = "".join(line(name, value, "Change", "preferences-unsaved") for name, value in rows)
        note = "Search across six groups. Preserve edits and focus on return."
        if key == "preferences":
            content += ('<h2>Theme editor</h2><button data-inspect>Inspect</button><p role="status"></p>'
                        '<template>' + chat_nav(True) + '<div class="workarea"><div class="measure copy">'
                        '<p class="user">Keep my notification choices when the team changes its defaults.</p></div></div>'
                        '<div class="inspect-tip row" role="region" aria-label="Pick a colour">'
                        'Click a part of the app to find its colour.<button>Cancel</button></div></template>')
            note = "Inspect reveals the workspace behind Settings, including docked navigation. Escape or Cancel returns without changing colours."
        if key == "preferences-account":
            content += disk_guard()
            note = "Maintenance → Storage appears for All projects only. The default is 5 GB. Save accepts changed whole numbers from 1 to 500."
        if key == "preferences-access":
            sections = [
                ("Providers", rows[:1]), ("Connections", rows[1:]),
                ("Tools and connectors", [("Project tools", "Ask before use")]),
                ("Browser", [("Browser profile", "Default")]), ("Secrets", [("Saved secrets", "None")]),
            ]
            buttons = "".join(f'<button data-access="{i}" aria-pressed="{str(i == 0).lower()}">{name}</button>'
                              for i, (name, _) in enumerate(sections))
            content = '<div class="tabs access" role="group" aria-label="Connections &amp; access">' + buttons + '</div>'
            for i, (_, entries) in enumerate(sections):
                content += f'<div data-access-pane="{i}"{"" if i == 0 else " hidden"}>'
                if i == 0:
                    content += ('<table class="providers"><thead><tr><th>Provider</th><th>Version</th><th>Status</th></tr></thead>'
                                '<tbody><tr><td>Local provider</td><td>1.12.0</td><td>Connected</td></tr></tbody></table>')
                else:
                    content += "".join(line(name, value, "Change", "preferences-unsaved") for name, value in entries)
                content += "</div>"
            note = "Connections & access opens Providers. Select Connections to manage connected services. At 1440 px and above the provider table gets up to 920 px to keep Version visible."
        if key == "preferences-crew":
            content += device_notifications()
            content += ('<h2>Lessons</h2><div class="controls lesson-filters"><button aria-pressed="true">All lessons</button>'
                        '<button aria-pressed="false">Hidden (over 50) · 0</button>'
                        '<button class="primary" data-add-lesson>Add a lesson</button></div>'
                        '<p data-lessons-empty>Nothing learned yet</p><div data-lesson-draft hidden>'
                        '<label>Lesson<textarea class="field" maxlength="300" rows="3"></textarea></label><button>Cancel</button></div>')
            note = ("Device notifications apply across projects. Turning them off keeps the five trigger choices. "
                    "Only General requests permission. Recheck system access on return. Keep one Add a lesson action in the filter row when the list is empty.")
        view("Settings", key, label, note, content, "settings")
    view("Settings","preferences-unsaved","Save your changes?","Keep the current section open after a failed save or cancellation.",
         line("Reading width","760 px → 800 px") + controls(("Keep editing","preferences-chat"),("Discard","preferences"),("Save changes","preferences-chat","primary")),"settings")
    view("Settings","project-settings","Atlas","Manage the active checkout separately from account defaults.",
         line("Checkout","~/Projects/Atlas · main","Switch","switch-project") + line("Project guidance","2 active skills","Manage","skills") + line("Memory","Saved on this device","Review","memory"),"project")
    view("Settings","account","Account and usage","Show actual capacity and an actionable connection error near model selection.",
         line("Personal","68% remaining · resets Monday") + line("Local provider","Connected") + line("Remote provider","Session expired","Reconnect","sign-in"),"project")
    for key,title,value in [("skills","Skills","Check keyboard access."),("memory","Memory","Keep explicit notification choices.")]:
        view("Specialists",key,title,"Keep project scope, source and save destination visible while editing.",
             line("Atlas · Project only","Updated today · Local file") + field("Instruction",value) + controls(("Cancel","project-settings"),("Save to Atlas","project-settings","primary")),"project")
    view("Specialists","preview-devices","Devices","Browser sizing is separate from device access. The device selector shares a 380 px toolbar with the dimensions, lock and Rotate. On narrower panels the selector wraps above them.",
         line("Atlas · Phone","Connected · View only","Open preview","preview") + line("Desktop","Disconnected","Reconnect","sign-in") + browser_toolbar(),"project")
    view("Specialists","preview","Phone preview","Show a read-only snapshot until the device grants control.",
         '<p class="sub">Atlas · Phone · Snapshot · View only</p><div class="box" style="max-width:320px;margin:24px auto;min-height:260px"><h3>Notifications</h3>'
         + line("Product updates","Off") + line("Team mentions","On") + '</div>' + controls(("Devices","preview-devices"),("Request control","crew-workspaces-takeover","primary")),"project")
    for key,title in [("launcher","Search chats"),("tray","Orbyn Engineering")]:
        add("Specialists",key,title,"Resume a specific session, open a file or review a pending request without losing context.",
            center(title, (field("Search chats","settings") if key=="launcher" else "")
                   + line("settings.ts","Atlas · src","Open file","code-editor") + line("Remember notifications","Atlas · main","Resume","chat-live") + line("1 decision","QA · Atlas","Review","inbox"),("New chat","chat-empty","primary")), plain=True,narrow=key=="tray")

    for key,title,content in [
        ("crew-continuity-fallback","Continuity",line("Current policy","Strict (NoSilentModelSwap)") + line("Authorized fallback","None · PauseForOwner") + box("Provider disconnected","Persisted hold reset requires a decision.",("Abandon","crew-cancelled"),("Resume","chat-restored","primary")) + controls(("Inspect checkpoint","crew-checkpoint-inspect"))),
        ("crew-workspaces-takeover","Workspace access",line("Read","Granted","Revoke","trust") + line("Write","Ask first") + line("Deploy preview","Denied") + box("SecretGuard active","Control lasts until you release this device.",("Take control","preview"),("Release control","preview-devices")) + controls(("Create grant","crew-workspace-grant-create"))),
        ("crew-reality-compare","Compare evidence",line("Base revision · Fixture","e421c7 · notifications") + line("Hard gates","Migration · Offline · Accessibility · Security") + line("p95 latency · Peak memory","42 ms · Not measured") + box("No winner · Inconclusive","The second run is missing memory evidence.",("Compare again","crew-futures-review")) + controls(("Start comparison","crew-reality-start"),)),
        ("crew-return-briefing","While you were away",line("Verified outcomes","3 checks passed · current head a41c9e2 · Fresh","Evidence","crew-proof-detail") + line("Stale receipt","1 docs check covers a41a0; current head e7d03bb","Open proof","crew-proof-stale") + line("Incomplete local report","Builder interrupted before checks finished; saved on this device","Open report","crew-proof-incomplete") + line("Unresolved blockers","1 permission request · 1 turn-budget paused · 1 Finite fallback","Review","inbox") + line("Challenged decisions","1 rule needs review","Compare","crew-futures-entry") + line("Paused checkpoints","Routine chain paused · Builder restart interrupted · turn-budget paused has an explicit Continue","Inspect","crew-goal-activity-stopped") + line("Discovered regressions","None observed") + controls(("Routine approval","crew-routine-approval"),("New routine","crew-routine-create"),("Link next step","crew-routine-link"))),
        ("crew-feature-health","Feature health",line("Verified","Preferences survive restart") + line("At risk","New format not checked") + line("Invalidated","Previous fixture changed") + line("Restored","Smoke test passed · Evidence preserved") + controls(("Pause watcher","crew-feature-health-paused"),("Register feature","crew-feature-health-controls"),("Propose bounded repair","inbox-repair-proposal"),("View bound decision","crew-feature-bound-decision"))),
    ]:
        note = "Open the supporting record from Activity and return to the same run."
        if key == "crew-continuity-fallback":
            note = "Continuity record destination (#3976). Open the supporting record from Activity and return to the same run; Inspect checkpoint opens crew-checkpoint-inspect for the expanded checkpoint details (#3863). Light/Dark/Dim."
        elif key == "crew-workspaces-takeover":
            note = "Workspace access record destination (#3976). Open the supporting record from Activity and return to the same run; Create grant opens crew-workspace-grant-create for the create-expiring-grant form and grants table (#3863). Light/Dark/Dim."
        crew(key,title,note,content)
    provider_frames(add=add, panel=panel, link=link, glyph=glyph, face=face, line=line, box=box,
                    controls=controls, code_lines=code_lines, field=field, icon=icon)
    usage_frames(add=add, panel=panel, link=link, glyph=glyph, face=face, line=line, box=box,
                 controls=controls, chat=chat, icon=icon, chat_nav=chat_nav)
    navigation_frames(add=add, link=link, glyph=glyph, face=face, line=line, box=box, controls=controls,
                      icon=icon, chat_nav=chat_nav, field=field)
    crew_session_frames(add=add, link=link, glyph=glyph, face=face, line=line, box=box, controls=controls,
                        chat=chat, chat_nav=chat_nav, icon=icon, person=person, panel=panel)
    bot_motion_frames(add=add, link=link, face=face, controls=controls)
    readiness_frames(add=add, link=link, glyph=glyph, face=face, line=line, box=box, controls=controls,
                     chat=chat, chat_nav=chat_nav, icon=icon)
    simplification_frames(add=add, link=link, glyph=glyph, face=face, line=line, controls=controls, icon=icon)
    receipts_frames(add=add, link=link, glyph=glyph, face=face, line=line, controls=controls, icon=icon)
    crew_records_frames(add=add, panel=panel)
    nextgen_frames(add=add, panel=panel, chat_nav=chat_nav, link=link, face=face, line=line, box=box,
                   controls=controls, field=field, icon=icon, glyph=glyph)
    futures(view)
    decision_callout_frames(add=add, face=face, glyph=glyph, icon=icon)
    wave4283_frames(add=add, panel=panel, chat_nav=chat_nav, link=link, glyph=glyph,
                    face=face, line=line, controls=controls, field=field, icon=icon)
    wave4423_frames(add=add, panel=panel, link=link, glyph=glyph,
                    face=face, line=line, icon=icon)
    wave4433_frames(add=add, chat_nav=chat_nav, link=link,
                    face=face, icon=icon)
    wave4587_frames(add=add, link=link,
                    icon=icon, logo=LOGO)
    wave4608_frames(add=add, face=face)
    wave4641_frames(add=add)
    wave4668_frames(add=add, face=face)
    point_chat_frames(add, link, icon)
    voice_agent_frames(add, link, face, icon)


def futures(view):
    warning = box("An earlier decision may be affected", "The restart check passed on the previous revision. The new format has not been checked.",
                  ("View original decision","crew-futures-recorded"),("Revise rule","crew-futures-setup"))
    selector = ('<div aria-label="Explore consequences"><label>Example<select class="field"><option>Notification preferences</option><option>Offline startup</option></select></label>'
                '<label>Experiment<select class="field"><option>Change the team default</option><option>Restart the app</option></select></label></div>')
    local = '<p class="sub">Replays and decisions stay on this device.</p>'
    preview = controls(("Compare approaches","crew-futures-combine"),("Preview experiment","crew-futures-preview","primary")) + local
    rule = line("Project rule","Keep explicit choices · Supersedes v1") + line("Example","Notifications set to Off")
    compare = line("Use local choices first","Keeps an explicit Off") + line("Apply team defaults","Overwrites the saved choice")
    for key,title,body in [
        ("entry","Explore consequences",selector + preview + warning),
        ("setup","Revise a project rule",field("Rule","Keep explicit preferences") + selector + preview),
        ("preview","Preview experiment",compare + controls(("Stress test","crew-futures-stress"),("Rehearse","crew-futures-rehearse","primary"))),
        ("paradox","Conflicting evidence",warning + controls(("Compare checks","crew-reality-compare"),)),
        ("recorded","Recorded decision",rule + controls(("Decision history","crew-futures-history"),)),
        ("history","Decision history",rule + line("Conflicting project rules","Unknown · Awaiting review","Inspect","crew-futures-conflict") + preview + '<details><summary>Delete permanently</summary>' + box("This cannot be undone","Only this local replay and its decision will be removed.",("Cancel","crew-futures-history"),("Delete permanently","crew-futures-entry")) + '</details>' ),

        ("skills","Skill evidence",line("Accessibility","Verified read · Check: Verified") + line("Migration","Unobserved · Check: Unknown") + line("Offline startup","Unavailable")),
        ("rehearse","Rehearse the change",line("Restart with a saved preference","Pass · Off remains Off") + line("First launch","Pass · Uses team default") + controls(("Review evidence","crew-futures-review","primary"),)),
        ("combine","Compare approaches",compare + preview + controls(("Resolve conflict","crew-futures-conflict"),)),
        ("conflict","Conflicting project rules",compare + controls(("Revise rule","crew-futures-setup"),("Keep current rule","crew-futures-recorded"))),
        ("stress","Stress test",line("Restart offline","Passed") + line("Missing fixture","Unknown") + controls(("Inspect evidence","crew-futures-paradox"),)),
        ("review","Review an experiment",rule + controls(("Inspect skills","crew-futures-skills"),("Record decision","crew-futures-recorded","primary"))),
        ("narrow","Narrow decision",warning + rule),
    ]:
        view("Futures", "crew-futures-" + key, title, "Compare consequences from the current plan. A preview never edits project files.", body, "session", narrow=key=="narrow")


def styles(include_wave4641=False, include_wave4668=False, include_settings_find=False, include_point_chat=False):
    css = ((SOURCE / "gallery.css").read_text() + (SOURCE / "quality.css").read_text() + (SOURCE / "crew.css").read_text()
           + (SOURCE / "readiness.css").read_text() + (SOURCE / "simplification.css").read_text()
           + (SOURCE / "receipts.css").read_text() + (SOURCE / "org_billing.css").read_text()
           + (SOURCE / "navigation.css").read_text() + (SOURCE / "decisions.css").read_text()
           + (SOURCE / "crew_records.css").read_text() + (SOURCE / "nextgen.css").read_text()
           + (SOURCE / "wave4283.css").read_text() + (SOURCE / "wave4423.css").read_text()
           + (SOURCE / "wave4433.css").read_text() + (SOURCE / "wave4587.css").read_text()
           + ((SOURCE / "settings-find.css").read_text() if include_settings_find else "")
           + ((SOURCE / "point_chat.css").read_text() if include_point_chat else "")
           + ((SOURCE / "voice_agent.css").read_text() if include_point_chat else "")
           + (SOURCE / "wave4608.css").read_text()
           + ((SOURCE / "wave4641.css").read_text() if include_wave4641 else "")
           + ((SOURCE / "wave4668.css").read_text() if include_wave4668 else "") + MOTION_CSS)
    layout = TOKENS["layout"]
    motion = TOKENS["motion"]["engineering"]
    values = {name:str(layout[key]) + "px" for name,key in [
        ("reading","readingWidth"),("size","readingFontSize"),("sidebar","sidebarWidth"),("rail","codeRailWidth"),("pane","codePaneWidth")]}
    values["leading"] = layout["readingLineHeight"]
    for name,key in [("delay","startDelay"),("launch","launchFade"),("response","response"),("transfer","handoff"),("settle","settle"),("dock","dock"),("boundary","boundary")]:
        values[name] = str(motion[key+"Ms"]) + "ms"
    for name in ("coding","thinking","reviewing"):
        values[name] = str(TOKENS["motion"]["botFaces"][name]["durationMs"]) + "ms"
    for name,spec in TOKENS["motion"]["botReactions"].items():
        values["react-" + name] = str(spec["durationMs"]) + "ms"
    for name,theme in TOKENS["themes"].items():
        pills = theme["statusPills"]
        values.update(side=theme["bg"], main=theme["main"], ink=theme["text"]["primary"], sub=theme["text"]["secondary"],
                      sel=theme["sel"], line=theme["line"], border=theme["actionBorder"], bubble=theme["userBubble"],
                      button=theme["primaryButton"]["bg"], composer=theme["shadows"]["composer"], blue=pills["working"]["text"],
                      wait=pills["waiting"]["text"], bad=pills["failed"]["text"], good=pills["done"]["text"],
                      addition=pills["done"]["bg"], removal=pills["failed"]["bg"], designer="#db5e99", qa="#eab308")
        values["raise"] = theme["raise"]
        values["button-ink"] = theme["primaryButton"]["text"]
        values.update({r:v["accent"] for r,v in theme["roles"].items()})
        css += f'\n.app[data-th="{name}"]' + "{" + "".join(f"--{k}:{v};" for k,v in values.items()) + "}\n"
    return css


def build(filename, name, subset=None, caption_pass=None):
    toc = []
    options = []
    sections = []
    for group,keys in GROUPS.items():
        keys = [k for k in keys if subset is None or k in subset]
        if not keys:
            continue
        toc.append(f'<b>{group}</b>')
        sections.append(f'<p class="group-h">{group}</p>')
        for key in keys:
            title,note,body = FRAMES[key]
            title = escape(title)
            toc.append(f'<a href="#{key}">{title}</a>')
            options.append(f'<option value="{key}">{group} · {title}</option>')
            sections.append(f'<section id="{key}"><h2>{title}</h2><p>{caption_pass or "Pass 644"} · {escape(note)}</p>{body}</section>')
    newline = "\n"
    chat_styles = "".join((SOURCE / css).read_text() for css in ("prompt-history.css", "worker-failure.css", "transcripts.css", "turn-routing.css", "proof-visit.css", "run-report.css", "approval-status.css", "browser-drop.css")) if subset is None else ""
    has_settings_find = subset is None or any(k.startswith("settings-find-") for k in subset)
    has_w4641 = subset is None or any(k.startswith("overhaul-") for k in subset)
    has_w4668 = subset is None or any(k in WAVE4668_IDS for k in subset)
    html = f'''<!doctype html>
<html lang="en" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name}</title><style>{styles(include_wave4641=has_w4641, include_wave4668=has_w4668, include_settings_find=has_settings_find, include_point_chat=subset is None)}{chat_styles}{(SOURCE / "harness-keys.css").read_text() if subset is None or "harness-keys" in subset else ""}</style></head>
<body data-subset="{"yes" if subset is not None else ""}">
<header class="gallery">{LOGO}<b>{name}</b>{SPACER}
<select aria-label="Frame" id="frame">{"".join(options)}</select>
<select aria-label="Theme" id="theme"><option value="light">Light</option><option value="dark">Dark</option><option value="dim">Dim</option></select>
<label><input id="reduce" type="checkbox">Reduce motion</label><button id="replay">Replay</button></header>
<nav class="toc">{"".join(toc)}</nav>
<main>{newline.join(sections)}</main>
<script>{(SOURCE / "gallery.js").read_text()}</script><script>{(SOURCE / "quality.js").read_text()}</script>{'<script>' + (SOURCE / "prompt-history.js").read_text() + (SOURCE / "transcripts.js").read_text() + '</script>' if subset is None else ''}</body></html>
'''
    (ART / (filename + ".html")).write_text(html)


def main():
    screens()
    quality_frames(add, chat, chat_nav, panel, link, glyph, face, line, box, controls, code_lines, icon)
    build("engineer-designs", "Orbyn Engineering")
    build("engineer-designs-2", "Work and preferences", GROUPS["Work"] + GROUPS["Settings"] + GROUPS["Specialists"] + GROUPS["Desktop quality"] + GROUPS["Providers"] + GROUPS["Usage"])
    build("engineering-phase-0", "Startup and recovery", GROUPS["Startup"])
    build("crew-designs", "Project Crew", GROUPS["Crew"] + GROUPS["Crew session"] + GROUPS["Bot motion"] + GROUPS["Futures"] + GROUPS["Run states"] + ["chat-approval", "chat-chief-context", "chat-chief-narrow", "crew-setup-narrow", "crew-evidence-missing"] + [key for key in FRAMES if key.startswith("inbox")])
    build("crew-motion", "Engineering motion", ["launch","chat-solo","chat-live","chat-approval","chat-restored","chat-complete","crew-bots"] + GROUPS["Bot motion"] + GROUPS["Run states"] + GROUPS["Panels"], caption_pass="Pass 642")
    ids = [key for keys in GROUPS.values() for key in keys]
    (BRIEF / "ids.txt").write_text("\n".join(ids) + "\n")
    brief = (SOURCE / "brief.md").read_text()
    for group, keys in GROUPS.items():
        brief += f'\n## {group} · Pass 644\n\n| Frame | View | Interaction |\n|---|---|---|\n'
        for key in keys:
            title,note,_ = FRAMES[key]
            brief += f'| `{key}` | [{title}](../../artifacts/engineer-designs.html#{key}) | {note} |\n'
    (BRIEF / "BRIEF.md").write_text(brief)
    print(f"Built {len(ids)} Engineering frames and four focused views.")


if __name__ == "__main__":
    main()
