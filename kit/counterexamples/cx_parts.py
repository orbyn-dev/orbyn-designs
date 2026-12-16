"""Shared markup for the Orbyn Counterexamples design gallery.

The shell, faces and icons come from the Engineering Pass 617 generator so the
Counterexamples frames stay native to the current product. Only the surfaces
that are new to Counterexamples are built here.
"""
from html import escape
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kit"))
import build_eng as be  # noqa: E402  (shared Engineering shell, faces, tokens)

ICONS = dict(be.ICONS)
ICONS.update({
    "pulse": "M2 12H6L9 4L14 20L17 12H22",
    "play": "M8 5L19 12L8 19Z",
    "chevron-left": "M15 5L8 12L15 19",
    "chevron-right": "M9 5L16 12L9 19",
    "arrow-right": "M4 12H20M14 6L20 12L14 18",
    "check": "M12 21A9 9 0 1 1 12 3A9 9 0 1 1 12 21M8 12L11 15L16 9",
    "alert": "M12 3L22 20H2ZM12 9V14M12 17V17.5",
    "clock": "M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M12 7V12L15 14",
})

VERSION = "v1"
DATE = "16 Dec 2026"

RULE = ("When the detail header names #42, any visible body and enabled action must belong to #42. "
        "Loading with no mismatched content passes.")

USER = '<p class="user">When I switch pull requests, I sometimes see the old review flash.</p>'


def esc(value):
    return escape(str(value), quote=True)


def ic(name):
    return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def face(role, motion="", size=24):
    return be.face(role, motion, size)


def a(label, target, cls="", glyph=None):
    icon = ic(glyph) if glyph else ""
    cls_attr = f' class="{cls}"' if cls else ""
    return f'<a{cls_attr} href="#{str(target).lstrip("#")}">{icon}{label}</a>'


def btn(label, cls="", glyph=None, aria=None, title=None, attrs="", disabled=False):
    icon = ic(glyph) if glyph else ""
    parts = ['type="button"']
    if cls:
        parts.append(f'class="{cls}"')
    if aria:
        parts.append(f'aria-label="{esc(aria)}"')
    if title:
        parts.append(f'title="{esc(title)}"')
    if disabled:
        parts.append("disabled")
    if attrs:
        parts.append(attrs.strip())
    return f'<button {" ".join(parts)}>{icon}{label}</button>'


# ---------------------------------------------------------------------------
# App shell: the same sidebar, title bar, conversation bar and composer as
# Engineering Pass 617. Navigation inside the mock is inert; only the
# Counterexamples controls and cross-frame links act.
# ---------------------------------------------------------------------------

def chat_nav(count=0, decision=0, decision_target="#cx-pair"):
    count_html = f'<span data-count>{count}</span>' if count else ""
    badge = f'<a class="project-count" href="{decision_target}">1 decision</a>' if decision else ""
    return (
        "<aside>"
        + btn("New chat", "", glyph="new")
        + btn('Search chats<span class="grow"></span>⌘K', "", glyph="search")
        + btn("Inbox" + count_html, "", glyph="inbox")
        + "<details><summary>" + ic("work") + "Work</summary>"
        + btn("Crew") + btn("Reviews") + btn("Issues") + btn("Scheduled") + "</details>"
        + '<div class="over">Pinned</div>'
        + btn("Review flash", "active", attrs='aria-current="page"')
        + '<div class="over">Recent</div>'
        + btn("Remember notifications") + btn("Prepare the beta")
        + '<div class="over">Projects　⌄</div>'
        + '<div class="row">' + btn("Atlas", "", glyph="folder") + '<span class="grow"></span>' + badge + "</div>"
        + btn("Review flash", "nested active", attrs='aria-current="page"')
        + btn("Remember notifications", "nested")
        + '<span class="grow"></span>'
        + btn("Archived chats", "", glyph="files")
        + btn('Updates<span class="grow"></span><small>1</small>', "", glyph="refresh")
        + btn("Account", "", glyph="account")
        + btn("Settings", "", glyph="settings")
        + "</aside>"
    )


def chrome():
    return (
        '<span class="lights" aria-hidden="true"><i></i><i></i><i></i></span>'
        + btn("", "", glyph="side", aria="Toggle sidebar", attrs='data-drawer aria-expanded="false"')
        + btn("Atlas", "wide")
        + '<div class="tabs">' + btn("Chat", "active", attrs='aria-current="page"') + btn("Code") + "</div>"
        + btn("", "wide collapse", glyph="side", aria="Collapse sidebar")
        + btn("", "previous", glyph="back", aria="Back")
        + btn("", "next wide", glyph="back", aria="Forward")
        + btn("", "search-shortcut", glyph="search", aria="Search chats")
    )


def bar():
    return (
        '<div class="bar"><span class="sub wide">Atlas　/</span><strong>Review flash</strong><span class="grow"></span>'
        + btn("main", "cx-branch wide", glyph="branch")
        + btn("Crew", "wide")
        + "</div>"
    )


def composer(draft=""):
    return (
        '<div class="composer">'
        + '<div class="chief-contact">' + face("chief", "", 28) + '<b>Chief of Staff</b><span class="grow"></span>'
        + '<span class="chief-config">Sonnet 4.6 · Medium</span>'
        + btn("", "cx-gear", glyph="settings", aria="Chief of Staff settings", title="Chief of Staff settings") + "</div>"
        + '<div class="composer-box">'
        + f'<textarea aria-label="Message Chief of Staff" rows="2" placeholder="Ask Chief of Staff…">{esc(draft)}</textarea>'
        + '<div class="tools">' + btn("", "cx-tool", glyph="plus", aria="Attach context", title="Attach context")
        + '<span class="grow"></span>' + btn("", "round primary", glyph="send", aria="Send", title="Send") + "</div></div>"
        + '<div class="foot">' + ic("shield") + 'Ask before changes<span class="grow"></span><span class="compact-hide">Local workspace</span></div>'
        + "</div>"
    )


def app(content, *, narrow=False, count=0, decision=0, decision_target="#cx-pair", draft="", attrs=""):
    cls = "app cx-app" + (" narrow" if narrow else "")
    return (
        f'<div class="{cls}" data-th="light"{attrs}>'
        + f'<div class="title">{chrome()}</div>'
        + f'<div class="body">{chat_nav(count, decision, decision_target)}'
        + f'<div class="workarea">{bar()}<div class="scroll"><div class="measure copy">{content}</div></div>{composer(draft)}</div></div></div>'
    )


# ---------------------------------------------------------------------------
# Miniature Reviews screen. It is an image with a label; the readout and text
# explanation always carry the same facts.
# ---------------------------------------------------------------------------

SCREEN_LABELS = {
    "show41": "Reviews. Row #41 is selected. The detail shows #41 Keep draft edits, with Approve and Request changes enabled.",
    "load42": "Reviews. Row #42 is selected. The detail is loading #42 and shows no review, body or actions.",
    "loadA": "Reviews. Row #42 is selected. The detail is loading #42 and shows no review, body or actions.",
    "show42": "Reviews. Row #42 is selected. The detail shows #42 Remember notifications, with Approve and Request changes enabled.",
    "mismatch": "Reviews. Row #42 is selected and the header says #42 Remember notifications, but the body shows #41 Keep draft edits and the enabled Approve action belongs to #41.",
    "loadB": "Reviews. Row #42 is selected. The detail keeps #41 Keep draft edits visible, labelled Showing #41 and loading #42. Approve and Request changes are off.",
}

SELECTED = {"show41": "41", "load42": "42", "show42": "42", "mismatch": "42", "loadA": "42", "loadB": "42"}
ITEMS = [("41", "Keep draft edits"), ("42", "Remember notifications"), ("43", "Offline drafts")]


def mock_actions(enabled=True):
    off = "" if enabled else " off"
    return (
        '<div class="cx-detail-actions">'
        + f'<span class="cx-mock-btn{off}">Approve</span>'
        + f'<span class="cx-mock-btn{off}">Request changes</span>'
        + "</div>"
    )


def screen(state, *, layout="wide", frame=None, hidden=False):
    selected = SELECTED[state]
    rows = "".join(
        f'<div class="cx-item{" selected" if num == selected else ""}"><span class="cx-num">#{num}</span><span class="cx-item-title">{title}</span></div>'
        for num, title in ITEMS
    )
    if state == "show41":
        detail = (
            '<div class="cx-detail-head"><span class="cx-num">#41</span> Keep draft edits</div>'
            '<p class="cx-body">Draft edits stay on this device.</p>'
            + mock_actions(True)
        )
    elif state in ("load42", "loadA"):
        detail = ('<div class="cx-loading">Loading #42…</div>'
                  '<div class="cx-skel"></div><div class="cx-skel short"></div>')
    elif state == "show42":
        detail = (
            '<div class="cx-detail-head"><span class="cx-num">#42</span> Remember notifications</div>'
            '<p class="cx-body">Keep notification choices when the team changes its defaults.</p>'
            + mock_actions(True)
        )
    elif state == "mismatch":
        detail = (
            '<div class="cx-detail-head"><span class="cx-num">#42</span> Remember notifications'
            '<span class="cx-flag-pill">body from #41</span></div>'
            '<p class="cx-body"><span class="cx-owner">#41</span>Keep draft edits — Draft edits stay on this device.</p>'
            + mock_actions(True)
        )
    elif state == "loadB":
        detail = (
            '<div class="cx-showing"><span class="cx-pill preview">Showing #41</span><span class="cx-meta">Loading #42…</span></div>'
            '<div class="cx-detail-head"><span class="cx-num">#41</span> Keep draft edits</div>'
            '<p class="cx-body">Draft edits stay on this device.</p>'
            + mock_actions(False)
        )
    else:
        raise ValueError(state)
    frame_attrs = ""
    if frame is not None:
        frame_attrs = f' data-cx-screen data-frame="{frame}"' + (" hidden" if hidden else "")
    return (
        f'<div class="cx-screen" data-state="{state}" data-layout="{layout}" role="img" aria-label="{esc(SCREEN_LABELS[state])}"{frame_attrs}>'
        + '<div class="cx-list"><div class="cx-list-head"><span>Reviews</span><span>3 open</span></div>' + rows + "</div>"
        + '<div class="cx-detail">' + detail + "</div></div>"
    )


# ---------------------------------------------------------------------------
# Replay data. Times are playback frames; each frame is held for 0.5 s.
# ---------------------------------------------------------------------------

FINDING_FRAMES = [
    {"time": "0.0 s", "tick": "0.0", "tone": "done", "label": "Match", "state": "show41",
     "text": "You select #41. The row, header, body and actions all show #41."},
    {"time": "0.5 s", "tick": "0.5", "tone": "preview", "label": "Loading", "state": "load42",
     "text": "You select #42. Row #42 is selected and the panel waits for #42; nothing from #41 is shown."},
    {"time": "1.0 s", "tick": "1.0", "tone": "done", "label": "Match", "state": "show42",
     "text": "#42’s reply arrives first. Row, header, body and enabled actions all show #42."},
    {"time": "1.5 s", "tick": "1.5", "tone": "failed", "label": "Mismatch", "state": "mismatch", "fail": True,
     "text": "#41’s reply arrives last. The header stays on #42, but the body and enabled Approve action belong to #41. One sampled frame."},
    {"time": "2.0 s", "tick": "2.0", "tone": "done", "label": "Match", "state": "show42",
     "text": "The next sample restores #42. The mismatch is gone."},
    {"time": "2.5 s", "tick": "2.5", "tone": "preview", "label": "End", "state": "show42",
     "text": "The final screen shows #42. A check of only the final screen would pass."},
]

FINDING_TEXT = [
    ("0.0 s", "You select #41. Row #41 and every part of the panel show #41.", False),
    ("0.5 s", "You select #42. Row #42 is selected and the panel shows “Loading #42” with no body or actions.", False),
    ("1.0 s", "#42’s reply arrives first. Row, header, body and enabled actions all show #42.", False),
    ("1.5 s", "#41’s reply arrives last. The header stays on #42, but the body and enabled Approve action switch to #41. That is the mismatch. It lasts one sampled frame; the replay holds it so it can be read.", True),
    ("2.0 s", "The next sample restores #42. The mismatch is gone.", False),
    ("2.5 s", "End. The final screen shows #42, so a check of only the final screen would pass.", False),
]

PAIR_FRAMES = [
    {"time": "0.0 s", "tick": "0.0", "tone": "done", "label": "Both valid", "a": "show41", "b": "show41",
     "text": "Row #41 is selected. Both fixes show #41."},
    {"time": "0.5 s", "tick": "0.5", "tone": "done", "label": "Both valid", "a": "loadA", "b": "loadB",
     "text": "You select #42. Fix 1 clears the panel. Fix 2 keeps #41 visible, labelled “Showing #41”, with its actions off."},
    {"time": "1.0 s", "tick": "1.0", "tone": "done", "label": "Both valid", "a": "loadA", "b": "loadB",
     "text": "Still loading #42. Fix 1 shows a blank panel. Fix 2 shows #41 with its own label. Neither shows mismatched content."},
    {"time": "1.5 s", "tick": "1.5", "tone": "done", "label": "Both valid", "a": "show42", "b": "show42",
     "text": "#42’s reply arrives. Both show #42 and turn its actions on."},
    {"time": "2.0 s", "tick": "2.0", "tone": "done", "label": "Both valid", "a": "show42", "b": "show42",
     "text": "Both end in the same state: #42 is selected and shown. They differ only while #42 loads."},
]


def _frame_payload(frames):
    payload = []
    for f in frames:
        html = f'<b>{esc(f["time"])}</b> {esc(f["text"])}'
        seconds = f["time"].replace(" s", " seconds")
        payload.append({"tone": f["tone"], "label": f["label"], "html": html,
                        "valuetext": f'{seconds}: {f["text"]}'})
    # Keep the JSON safe inside a script element.
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


def readout(frame, *, live=True):
    live_attrs = ' role="status" aria-live="polite" aria-atomic="true" data-cx-readout' if live else ""
    return (
        f'<div class="cx-readout"{live_attrs}>'
        + f'<span class="cx-pill {frame["tone"]}" data-cx-pill>{esc(frame["label"])}</span>'
        + f'<p data-cx-text><b>{esc(frame["time"])}</b> {esc(frame["text"])}</p></div>'
    )


def controls(frames, initial, *, play_label, range_label, reduced=False, focus=False):
    tick_html = "".join(
        f'<span class="cx-tick{" cx-tick-fail" if f.get("fail") else ""}{" on" if i == initial else ""}" data-cx-tick="{i}">{esc(f["tick"])}</span>'
        for i, f in enumerate(frames)
    )
    f0 = frames[initial]
    valuetext = f'{f0["time"].replace(" s", " seconds")}: {f0["text"]}'
    focus_class = " cx-focus-ring" if focus else ""
    return (
        '<div class="cx-controls">'
        + f'<button type="button" class="cx-btn cx-play" data-cx-play>{ic("play")}{esc(play_label)}</button>'
        + '<span class="cx-reduce-note">Motion off · step through frames</span>'
        + f'<button type="button" class="cx-stepbtn" data-cx-prev aria-label="Step back" title="Step back">{ic("chevron-left")}<span class="cx-step-label">Step back</span></button>'
        + f'<div class="cx-track"><input type="range" class="cx-range{focus_class}" data-cx-range min="0" max="{len(frames) - 1}" step="1" value="{initial}" aria-label="{esc(range_label)}" aria-valuetext="{esc(valuetext)}"><div class="cx-ticks" aria-hidden="true">{tick_html}</div></div>'
        + f'<button type="button" class="cx-stepbtn" data-cx-next aria-label="Step forward" title="Step forward"><span class="cx-step-label">Step forward</span>{ic("chevron-right")}</button>'
        + "</div>"
    )


def finding_replay(*, initial=3, layout="wide", reduced=False):
    screens = "".join(
        screen(f["state"], layout=layout, frame=i, hidden=(i != initial))
        for i, f in enumerate(FINDING_FRAMES)
    )
    reduce_attr = "true" if reduced else "false"
    return (
        f'<div class="cx-replay" data-cx-replay="finding" data-start="{initial}" data-reduce="{reduce_attr}" role="group" aria-label="Replay of Change A and Change B together">'
        + f'<div class="cx-stage">{screens}</div>'
        + readout(FINDING_FRAMES[initial])
        + controls(FINDING_FRAMES, initial, play_label="Play 3 s replay", range_label="Replay frame", reduced=reduced)
        + f'<script type="application/json" class="cx-data">{_frame_payload(FINDING_FRAMES)}</script></div>'
    )


def pair_replay(*, initial=2, reduced=False, focus=False):
    a_screens = "".join(screen(f["a"], layout="stack", frame=i, hidden=(i != initial)) for i, f in enumerate(PAIR_FRAMES))
    b_screens = "".join(screen(f["b"], layout="stack", frame=i, hidden=(i != initial)) for i, f in enumerate(PAIR_FRAMES))
    reduce_attr = "true" if reduced else "false"
    return (
        f'<div class="cx-replay" data-cx-replay="pair" data-start="{initial}" data-reduce="{reduce_attr}" role="group" aria-label="Replay of both fixes on one timeline">'
        + '<div class="cx-panes">'
        + '<section class="cx-pane" aria-label="Fix 1, blank while loading">'
        + '<div class="cx-pane-head"><span class="cx-letter">1</span><div><b>Blank while loading</b><small>Fix 1</small></div><span class="cx-pill done">Valid</span></div>'
        + a_screens + "</section>"
        + '<section class="cx-pane" aria-label="Fix 2, keep the previous review labelled">'
        + '<div class="cx-pane-head"><span class="cx-letter">2</span><div><b>Keep #41, labelled</b><small>Fix 2</small></div><span class="cx-pill done">Valid</span></div>'
        + b_screens + "</section>"
        + "</div>"
        + readout(PAIR_FRAMES[initial])
        + controls(PAIR_FRAMES, initial, play_label="Play both", range_label="Replay both fixes", reduced=reduced, focus=focus)
        + f'<script type="application/json" class="cx-data">{_frame_payload(PAIR_FRAMES)}</script></div>'
    )


# ---------------------------------------------------------------------------
# Decision controls and the text equivalents.
# ---------------------------------------------------------------------------

def explain_block():
    return (
        '<div class="cx-explain">'
        + "<h4>The difference in words</h4>"
        + '<p class="cx-sub">A still-frame reading of the replay. Playing the timeline is not required.</p>'
        + "<dl>"
        + "<div><dt>Before you switch</dt><dd>Both show #41.</dd></div>"
        + "<div><dt>While #42 loads</dt><dd>Fix 1 clears the panel and shows “Loading #42”. Fix 2 keeps #41 visible, labelled “Showing #41”, with Approve and Request changes off.</dd></div>"
        + "<div><dt>When #42 arrives</dt><dd>Both show #42 and turn its actions on.</dd></div>"
        + "<div><dt>Both fixes</dt><dd>No frame shows #41’s content under #42’s header. The only difference is what stays on screen while #42 loads.</dd></div>"
        + "</dl></div>"
    )


def choices_block(*, disabled=False):
    off = " disabled" if disabled else ""
    return (
        '<div class="cx-choices">'
        + '<section class="cx-choice" aria-label="Fix 1, blank while loading">'
        + '<div class="cx-choice-head"><span class="cx-letter">1</span><b>Blank while loading</b><span class="cx-pill done">Valid</span></div>'
        + "<p>When you switch, the panel waits for #42. Nothing from #41 stays visible.</p>"
        + f'<button type="button" class="cx-btn" data-cx-choice="blank" aria-pressed="false"{off}>Choose blank panel</button>'
        + "</section>"
        + '<section class="cx-choice" aria-label="Fix 2, keep the previous review labelled">'
        + '<div class="cx-choice-head"><span class="cx-letter">2</span><b>Keep #41, labelled</b><span class="cx-pill done">Valid</span></div>'
        + "<p>The previous review stays visible with its own label. Approve and Request changes stay off until #42 arrives.</p>"
        + f'<button type="button" class="cx-btn" data-cx-choice="labelled" aria-pressed="false"{off}>Choose labelled previous review</button>'
        + "</section>"
        + "</div>"
    )


def decisions_block(*, stale=False):
    off = " disabled" if stale else ""
    if stale:
        fine = ('Choosing a behavior needs a current replay. Decide later leaves the question open; '
                'Dismiss closes it and records no rule. <a href="#cx-outcomes">What each answer saves</a>')
    else:
        fine = ('Choose one to save a rule bots run on later changes. Accept both keeps either valid. '
                'Decide later leaves the question open. Dismiss records no rule. <a href="#cx-outcomes">What each answer saves</a>')
    return (
        '<div class="cx-decisions">'
        + f'<button type="button" class="cx-btn" data-cx-choice="both" aria-pressed="false"{off}>Accept both</button>'
        + '<button type="button" class="cx-linkbtn" data-cx-choice="later">Decide later</button>'
        + '<button type="button" class="cx-linkbtn" data-cx-choice="dismiss">Dismiss</button>'
        + f'<p class="cx-fine">{fine}</p></div>'
    )


def saved_block():
    return '<div class="cx-saved" data-cx-saved role="status" aria-live="polite" aria-atomic="true" hidden></div>'


def pair_card(*, reduced=False, focus=False):
    return (
        '<article class="cx-card cx-pair" data-cx-decisions aria-label="Question: while #42 loads, should the previous review stay visible with its own label?">'
        + '<div class="cx-head"><span class="cx-kind">' + ic("chat") + 'Question</span><span class="cx-pill waiting">Needs you</span>'
        + '<span class="cx-meta">Both fixes pass</span><span class="grow"></span><span class="cx-meta">Atlas · main @ e421c7</span></div>'
        + '<h3 class="cx-title">While #42 loads, should the previous review stay visible with its own label?</h3>'
        + '<p class="cx-lede">Both fixes show #42 correctly once it arrives. They only differ while it loads. Play both on one timeline.</p>'
        + pair_replay(initial=2, reduced=reduced, focus=focus)
        + explain_block()
        + choices_block()
        + decisions_block()
        + saved_block()
        + '<div class="cx-evidence"><span>Atlas · main @ e421c7</span><span>both fixes passed</span><span>3 repeats each</span><span>reviews.switch-identity.v1</span><span>runner 0.4.2</span></div>'
        + "</article>"
    )


def stale_card():
    return (
        '<article class="cx-card cx-pair" data-cx-decisions aria-label="Question needs replay: the revision changed after the paired replay">'
        + '<div class="cx-head"><span class="cx-kind">' + ic("chat") + 'Question</span><span class="cx-pill waiting">Needs replay</span>'
        + '<span class="cx-meta">Atlas main moved</span><span class="grow"></span><span class="cx-meta">Recorded on e421c7</span></div>'
        + '<h3 class="cx-title">Replay both fixes on the new revision before you choose</h3>'
        + '<p class="cx-lede">The paired replay was recorded on e421c7. Atlas main is now 7c2a91, so the old replay no longer shows how either fix behaves on this code.</p>'
        + '<div class="cx-revs"><span class="cx-rev">Recorded on <code>e421c7</code></span>' + ic("arrow-right") + '<span class="cx-rev">Now <code>7c2a91</code></span><small>Fixture and runner unchanged</small></div>'
        + '<div class="cx-previous"><div class="cx-head"><span class="cx-pill preview">Previous replay</span><span class="cx-meta">e421c7 · not current</span></div>'
        + "<p>On e421c7, Fix 1 showed a blank panel while #42 loaded and Fix 2 kept #41 visible and labelled. Both passed.</p></div>"
        + choices_block(disabled=True)
        + decisions_block(stale=True)
        + saved_block()
        + '<div class="cx-actions">' + a("Replay both fixes", "cx-pair", "cx-btn cx-btn-primary")
        + btn("Open old replay", "cx-linkbtn", title="Opens the replay recorded on e421c7") + "</div>"
        + '<div class="cx-evidence"><span>Revision changed · e421c7 → 7c2a91</span><span>fixture and runner unchanged</span><span>no choice recorded</span></div>'
        + "</article>"
    )


def provision(role, title, detail, target="cx-repair", link_label="Repair"):
    return (
        '<div class="cx-provision">' + face(role, "", 24)
        + f'<div><b>{esc(title)}</b><small>{esc(detail)}</small></div>'
        + a(link_label, target, "cx-linkbtn") + "</div>"
    )


def facts(rows):
    return '<div class="cx-facts">' + "".join(f'<div class="cx-fact"><b>{esc(k)}</b><span>{v}</span></div>' for k, v in rows) + "</div>"


def rule(text=RULE):
    return f'<p class="cx-rule"><b>Check</b> {text}</p>'


def evidence(*parts):
    return '<div class="cx-evidence">' + "".join(f"<span>{p}</span>" for p in parts) + "</div>"


def notes_block(title, content):
    return f'<div class="cx-notes"><h3>{title}</h3>{content}</div>'


def outcome_app(*, kind, pill, tone, meta, title, body, quote, link=None):
    head = (
        '<div class="cx-head"><span class="cx-kind">' + ic("pulse") + f'{esc(kind)}</span>'
        + f'<span class="cx-pill {tone}">{esc(pill)}</span><span class="grow"></span><span class="cx-meta">{esc(meta)}</span></div>'
    )
    link_html = a(link[1], link[0], "cx-outcome-link", glyph="arrow-right") if link else ""
    return (
        '<div class="app cx-outcome-app" data-th="light">' + head
        + f'<b class="cx-outcome-title">{esc(title)}</b>'
        + f"<p>{body}</p>"
        + f'<p class="cx-quote">“{esc(quote)}”</p>'
        + link_html + "</div>"
    )


def outcome_cards():
    cards = [
        outcome_app(kind="Choose one", pill="Rule saved", tone="done", meta="Fix 2 chosen",
                    title="One behavior becomes the check",
                    body="Your choice becomes a rule bots run on later changes. If you choose Fix 2, a blank panel now fails.",
                    quote="Saved. I added the check to Atlas and will run it on changes to review loading.",
                    link=("cx-decided", "See the saved rule")),
        outcome_app(kind="Accept both", pill="Both valid", tone="done", meta="No rule picks one",
                    title="Either behavior stays valid",
                    body="No loading rule is saved. Both fixes stay valid and future changes may use either. The identity check still runs.",
                    quote="Both are fine. Either way is valid for this case."),
        outcome_app(kind="Decide later", pill="Still open", tone="waiting", meta="Question stays open",
                    title="No rule yet; the question waits",
                    body="Nothing is saved and the repair keeps going. The question stays in this chat and Inbox until you answer or the evidence changes.",
                    quote="No rush. I’ll ask again when you come back or when a new change hits the same difference."),
        outcome_app(kind="Dismiss", pill="Dismissed", tone="preview", meta="Question closed",
                    title="No rule and no question",
                    body="Nothing is saved and I won’t raise this difference again. The finding and the repair stay open.",
                    quote="Dismissed. I recorded no rule. The finding and repair are still open."),
    ]
    return '<div class="cx-outcomes">' + "".join(cards) + "</div>"


def section(fid, title, note, body, *, narrow=False):
    cls = ' class="cx-section-narrow"' if narrow else ""
    return f'<section id="{fid}"{cls}><h2>{esc(title)}</h2><p>{VERSION} · {esc(note)}</p>{body}</section>'


def header(logo):
    th = "".join(
        f'<button type="button" data-v="{v}" aria-pressed="{"true" if v == "light" else "false"}">{v.title()}</button>'
        for v in ("light", "dark", "dim")
    )
    return (
        '<header class="gallery cx-gallery">' + logo + "<b>Orbyn Counterexamples</b>"
        + f'<span class="cx-version">{VERSION}</span><span class="cx-date">{DATE}</span><span class="grow"></span>'
        + '<div class="cx-seg"><span>Theme</span><div id="th" role="group" aria-label="Theme">' + th + "</div></div>"
        + '<label class="cx-reduce-toggle"><input id="reduce" type="checkbox"> Reduce motion</label></header>'
    )


def toc(nav_groups):
    out = '<nav class="toc" aria-label="Frames">'
    for group, pairs in nav_groups:
        out += f"<b>{esc(group)}</b>"
        for fid, short in pairs:
            out += f'<a href="#{fid}">{esc(short)}</a>'
    return out + "</nav>"
