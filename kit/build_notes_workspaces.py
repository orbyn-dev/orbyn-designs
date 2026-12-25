#!/usr/bin/env python3
"""Build artifacts/notes-workspaces.html: the Planned workspace switcher in the Orbyn Notes profile menu (v3).

Each frame starts from a captured app frame in artifacts/notes-title-bar-tabs.html and replaces only the profile button and
menu, or the Settings words and dialogs that name workspaces. The shell around it stays the app's own markup and stylesheet.
New rules are in WS_CSS; everything else in the frames is the shipped app's.

Usage: python kit/build_notes_workspaces.py
Run it again after notes-title-bar-tabs.html changes.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "artifacts", "notes-title-bar-tabs.html")
OUT = os.path.join(ROOT, "artifacts", "notes-workspaces.html")
VERSION = "v3 \u00b7 25 December 2026 \u00b7 Planned, not built"

WS_CSS = """
/* Notes workspaces (Planned): the only new rules on this page. */
.desktop-titlebar .ws-trigger { font-size: 13px; }
.ws-trigger .ws-current { max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ws-tile { display: inline-flex; flex: none; align-items: center; justify-content: center; width: 22px; height: 22px; border-radius: 6px; background: var(--sel); color: var(--t1); font-size: 11.5px; font-weight: 500; }
.desktop-titlebar .desktop-profile-menu { max-height: calc(100dvh - 65px); overflow-y: auto; }
.ws-head { display: flex; justify-content: space-between; gap: 8px; padding: 6px 9px 4px; color: var(--t3); font-size: 11.5px; }
.ws-list { display: flex; flex-direction: column; gap: 1px; max-height: 197px; overflow-y: auto; scrollbar-width: thin; flex-shrink: 0; }
.ws-row { display: flex; align-items: center; border-radius: 8px; flex-shrink: 0; }
.ws-row:hover { background: var(--raise); }
.desktop-titlebar .desktop-profile-menu .ws-row .ws-open { flex: 1; min-width: 0; width: auto; padding: 0 9px 0 6px; background: transparent; color: var(--t1); }
.desktop-titlebar .desktop-profile-menu .ws-row .ws-tile { flex: none; width: 22px; margin: 0; }
.desktop-titlebar .desktop-profile-menu .ws-row .ws-name { flex: 1; min-width: 0; margin: 0; overflow: hidden; text-overflow: ellipsis; text-align: left; }
.desktop-titlebar .desktop-profile-menu .ws-row .ws-rename { flex: none; width: 32px; padding: 0; justify-content: center; color: var(--t3); }
.desktop-titlebar .desktop-profile-menu .ws-row .ws-state { flex: none; margin: 0; color: var(--t3); font-size: 11.5px; }
.ws-list[aria-busy="true"] .ws-row:not(.is-opening) { opacity: .7; }
.ws-form { display: flex; flex-direction: column; gap: 6px; padding: 6px 4px 4px; }
.ws-form label { padding: 0 5px; color: var(--t2); font-size: 11.5px; }
.desktop-titlebar .ws-form input { box-sizing: border-box; width: 100%; height: 32px; min-height: 32px; padding: 0 9px; border: 1px solid var(--line2); border-radius: 8px; background: var(--main); color: var(--t1); font-size: 13px; user-select: text; }
.ws-form input.is-focus { outline: 2px solid var(--t1); outline-offset: -1px; }
.ws-form input[aria-invalid="true"] { border-color: var(--red); }
.ws-message { margin: 0; padding: 2px 5px; color: var(--red); font-size: 12px; line-height: 1.4; white-space: normal; }
.ws-message.blocked { color: var(--amber-text); }
.ws-list + .ws-message { padding: 6px 9px; }
.ws-actions { display: flex; justify-content: flex-end; gap: 6px; }
.desktop-titlebar .desktop-profile-menu .ws-actions button { width: auto; height: 28px; min-height: 28px; padding: 0 11px; border-radius: 7px; justify-content: center; font-size: 12.5px; }
.desktop-titlebar .desktop-profile-menu .ws-actions .ws-save { background: var(--btn); color: var(--btnt); }
@media (max-width: 1109px) { .ws-trigger .ws-current { max-width: 110px; } }
@media (max-width: 760px) { .ws-trigger .ws-current { max-width: 72px; } }
.ws-scrim { position: absolute; inset: 0; z-index: 40; display: grid; place-items: center; background: rgba(0,0,0,.16); }
[data-theme="dark"] .ws-scrim, [data-theme="dim"] .ws-scrim { background: rgba(0,0,0,.5); }
.ws-scrim dialog { position: static; margin: 0; font-size: 13px; } /* The app opens these inside its 13px workspace. */
.ws-scrim dialog h2 { overflow-wrap: anywhere; }
@media (forced-colors: active) { .ws-tile { outline: 1px solid; } }
"""

THREE = ["Website redesign", "Mobile app", "Client research"]
MANY = ["My notes", "Website redesign", "Mobile app", "Client research and interviews for spring", "Study group",
        "Reading list", "Garden plans", "Recipes", "House move"]


def svg(icon, paths, size):
    return (f'<svg aria-hidden="true" focusable="false" data-icon="{icon}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0;">{paths}</svg>')


DOWN = svg("down", '<path d="M7 10l5 5 5-5"></path>', 13)
PLUS = svg("plus", '<path d="M12 5v14M5 12h14"></path>', 16)
CHECK = svg("check2", '<path d="M5.5 12.5l4 4 9-9"></path>', 15)
PENCIL = svg("edit", '<path d="M4 20h4L19 9l-4-4L4 16z"></path>', 15)


def tile(name):
    return f'<span class="ws-tile" aria-hidden="true">{html.escape(name[0].upper())}</span>'


def form(label, value, save, error=""):
    described = ' aria-invalid="true" aria-describedby="ws-error"' if error else ""
    message = f'<p id="ws-error" class="ws-message" role="alert">{html.escape(error)}</p>' if error else ""
    return (f'<form class="ws-form"><label for="ws-field">{label}</label>'
            f'<input id="ws-field" class="is-focus" type="text" autocomplete="off" value="{html.escape(value)}"{described}>{message}'
            f'<div class="ws-actions"><button type="button">Cancel</button><button type="submit" class="ws-save">{save}</button></div></form>')


def switcher(names, current, opening=None, message="", blocked=False, create=None, rename=None):
    rows = []
    for i, name in enumerate(names):
        if i == current and rename is not None:
            rows.append(rename)
            continue
        state = CHECK if i == current and opening is None else '<span class="ws-state">Opening\u2026</span>' if i == opening else ""
        pencil = (f'<button role="menuitem" class="ws-rename" aria-label="Rename {html.escape(name)}">{PENCIL}</button>'
                  if i == current and opening is None else "")
        rows.append(
            f'<div class="ws-row{" is-opening" if i == opening else ""}" role="none"><button role="menuitemradio" class="ws-open" '
            f'aria-checked="{str(i == current).lower()}" title="{html.escape(name)}">{tile(name)}<span class="ws-name">{html.escape(name)}</span>{state}</button>{pencil}</div>')
    note = f'<p class="ws-message{" blocked" if blocked else ""}" role="alert">{html.escape(message)}</p>' if message else ""
    add = create or f'<button role="menuitem">{PLUS}New workspace</button>'
    busy = ' aria-busy="true"' if opening is not None else ""
    return ('<div class="ws-head"><span id="ws-label">Workspaces</span><span>On this device only</span></div>'
            f'<div class="ws-list" role="group" aria-labelledby="ws-label"{busy}>{"".join(rows)}</div>{note}{add}<div class="profile-divider"></div>')


def with_switcher(frame, names, current, menu=None):
    """Swap the profile button's contents and put the workspace group at the top of its menu."""
    name = names[current]
    trigger = (f'<button class="desktop-chrome desktop-profile-button ws-trigger" aria-label="{html.escape(name)}, workspace and profile menu" '
               f'aria-haspopup="menu" aria-expanded="{str(menu is not None).lower()}" title="{html.escape(name)}">{tile(name)}'
               f'<span class="ws-current">{html.escape(name)}</span>{DOWN}</button>')
    frame, n = re.subn(r'<button class="desktop-chrome desktop-profile-button".*?</button>', lambda _: trigger, frame, count=1, flags=re.S)
    assert n == 1, "profile button not found"
    opening = re.search(r'<div class="action-menu desktop-profile-menu"[^>]*>', frame)
    if menu is None:
        if opening:
            end = frame.index('<div class="desktop-caption-controls">')
            frame = frame[: opening.start()] + "</div></div>" + frame[end:]
        return frame
    assert opening, "profile menu not found"
    # The first entry says who is using Notes; "Local workspace" would now name the wrong thing.
    frame = frame.replace('<strong title="Local workspace">Local workspace</strong>', "<strong>No account</strong>")
    return frame[: opening.end()] + menu + frame[opening.end():]


CLOSE_DIALOG = ('<div class="ws-scrim"><dialog open aria-labelledby="ws-close"><h2 id="ws-close">Close your local workspaces?</h2>'
                "<p>All your local workspaces stay on this device. They are not backed up or synced. Export a copy to keep them.</p>"
                '<button>Cancel</button><button class="primary">Close workspaces</button></dialog></div>')



def settings_words(frame):
    """The General page's first row, reworded for more than one local workspace."""
    for old, new in (("<b>Local workspace</b>", "<b>Local workspaces</b>"),
                     ("<button>Close workspace</button>", "<button>Close workspaces</button>")):
        assert frame.count(old) == 1, f"expected one {old!r}"
        frame = frame.replace(old, new)
    return frame


def closed_screen(frame):
    """The shell with no library open: no areas, search or profile, and the account card in place of Notes."""
    head, caption = frame.index('<header class="desktop-titlebar"'), frame.index('<div class="desktop-caption-controls">')
    end = frame.index("</header>", caption) + len("</header>")
    header = frame[head:end]
    header = re.sub(r'<nav class="desktop-areas".*?</nav>', "", header, count=1, flags=re.S)
    header = re.sub(r'<div class="desktop-profile-controls">.*(?=<div class="desktop-caption-controls">)',
                    '<div class="desktop-profile-controls"></div>', header, count=1, flags=re.S)
    header = re.sub(r'(<button class="desktop-chrome[^"]*"[^>]*?)(?: disabled="")?>', r'\1 disabled="">', header)
    assert "desktop-areas" not in header and "desktop-profile-button" not in header
    return ('<div id="root"><div class="desktop-shell" data-layout="single-pane" data-sidebar-visible="false" data-settings-open="false">'
            + header + '<div class="desktop-editor-toolbar"></div><div class="desktop-content"><main class="account-page"><section class="account-card">'
            "<h1>Local workspaces are closed</h1><p>Your saved local notes are still on this device.</p>"
            '<button class="primary">Open local workspaces</button><button>Back</button></section></main></div></div></div>')


def data_page(frame):
    """Settings on Data and export, as the app builds it, with the reworded erase row."""
    general = '<button data-settings-section="general" title="General" aria-label="General" aria-current="page">'
    data = '<button data-settings-section="data" title="Data and export" aria-label="Data and export">'
    assert frame.count(general) == 1 and frame.count(data) == 1
    frame = frame.replace(general, general.replace(' aria-current="page"', "")).replace(data, data[:-1] + ' aria-current="page">')
    # The indicator moves down six rows.
    old = "width: 207px; height: 29px; transform: translate(0px, 0px);"
    assert frame.count(old) == 1
    frame = frame.replace(old, f"width: 207px; height: 29px; transform: translate(0px, {DATA_ROW}px);")
    pane = ('data-section="data" data-phase="stable"><header class="settings-heading"><h3>Data and export</h3></header><div class="settings-content">'
            '<div class="settings-row"><div><b>Import Markdown</b></div><button>Import Markdown</button></div>'
            '<div class="settings-row"><div><b>Export all notes</b><small>Local only. Clearing this app\u2019s data removes your notes. Export a copy first.</small></div>'
            "<button>Export all notes</button></div>"
            '<div class="settings-row"><div><b>Export Journal</b><small>Open Journal, then choose Export Journal from its menu.</small></div>'
            "<button>Open Journal to export</button></div>"
            '<div class="settings-row"><div><b>Erase this workspace</b></div><button class="danger">Erase this workspace</button></div>'
            "</div></div></div></div></section>")
    frame, n = re.subn(r'data-section="general" data-phase="stable">.*?</section>', lambda _: pane, frame, count=1, flags=re.S)
    assert n == 1, "General page not found"
    return frame


def erase_dialog(frame, name, others, account, typed=False):
    """The app's own erase dialog. Only the title, first two paragraphs and the red button's words are new."""
    stays = "Your other workspaces and all workspace names stay on this device." if others else "The workspace name stays on this device."
    value, disabled = (' value="ERASE"', "") if typed else ("", ' disabled=""')
    dialog = (f'<div class="ws-scrim"><dialog open aria-labelledby="ws-erase"><h2 id="ws-erase">Erase everything in \u201c{html.escape(name)}\u201d?</h2>'
              "<p>This permanently removes this workspace\u2019s notes and Trash, tags, pins and version history, Study decks, cards and reviews, "
              "saved Clips, and protected Journal entries, habits and recovery drafts from this device. There is no synced copy. This can\u2019t be undone."
              + (" Your account stays signed in." if account else "") + f"</p><p>{stays}</p>"
              "<p>Notes Markdown export does not include Study, Journal, Clips, tag colors, pins or version history. Export Journal, Study and Clips "
              "separately before erasing. Their exports do not provide automatic restoration.</p>"
              '<div class="stack"><button>Export all notes</button><button>Open Journal to export</button><button>Open Study to export decks</button>'
              f'<button>Open Clips to export</button><label>Type ERASE to confirm<input{value}></label>'
              f'<button class="danger"{disabled}>Erase this workspace</button><button>Cancel</button></div></dialog></div>')
    return frame.replace('<div class="desktop-shell"', dialog + '<div class="desktop-shell"', 1)


DATA_ROW = 180
LOCAL, ACCOUNT, NARROW, SETTINGS = "notes-tabs-profile-local", "notes-tabs-profile", "notes-tabs-640", "notes-tabs-settings"
# id, heading, note, base frame, width, height, builder
FRAMES = [
    ("notes-ws-menu", "Workspaces in the profile menu",
     "The profile button shows the open workspace: its first letter and name. The menu opens with every workspace, a check on the "
     "open one and a pencil to rename it, then New workspace. The rest of the menu is unchanged, below a divider.",
     LOCAL, 1280, 800, lambda f: with_switcher(f, THREE, 0, switcher(THREE, 0))),
    ("notes-ws-account", "Signed in",
     "The same list for an account. Workspaces belong to that account on this device: signing out hides them, and local workspaces "
     "never appear here. \u201cOn this device only\u201d stays until workspaces sync.",
     ACCOUNT, 1280, 800, lambda f: with_switcher(f, ["My notes", "Thesis"], 1, switcher(["My notes", "Thesis"], 1))),
    ("notes-ws-closed", "Menu closed",
     "The name replaces \u201cLocal\u201d or \u201cAccount\u201d. It is the only sign of which workspace is open, so it never disappears.",
     LOCAL, 1280, 480, lambda f: with_switcher(f, THREE, 0)),
    ("notes-ws-first", "Only one workspace",
     "Everyone starts here. Existing notes become \u201cMy notes\u201d, which can be renamed.",
     LOCAL, 1000, 640, lambda f: with_switcher(f, ["My notes"], 0, switcher(["My notes"], 0))),
    ("notes-ws-long", "Many workspaces and a long name",
     "Six rows show; the list scrolls inside the menu and opens with the current row in view. Long names end in an ellipsis and "
     "show in full on hover.",
     LOCAL, 1000, 640, lambda f: with_switcher(f, MANY, 3, switcher(MANY, 3))),
    ("notes-ws-create", "New workspace",
     "The field takes the place of the New workspace row and has focus. Enter creates the workspace and opens it. Escape or Cancel "
     "goes back to the row.",
     LOCAL, 1000, 680, lambda f: with_switcher(f, THREE, 0, switcher(THREE, 0, create=form("Workspace name", "", "Create")))),
    ("notes-ws-name-error", "New workspace \u00b7 name problem",
     "The message sits under the field and what was typed stays. The other messages are \u201cEnter a workspace name.\u201d, \u201cUse 40 "
     "characters or fewer.\u201d and \u201cYou can have up to 50 workspaces.\u201d",
     LOCAL, 1000, 700, lambda f: with_switcher(f, THREE, 0, switcher(THREE, 0, create=form(
         "Workspace name", "mobile app", "Create", "That name is already used.")))),
    ("notes-ws-rename", "Rename",
     "The field opens in the current row with the name selected. Saving keeps the menu open and returns focus to the pencil.",
     LOCAL, 1000, 680, lambda f: with_switcher(f, THREE, 0, switcher(THREE, 0, rename=form("Rename workspace", "Website redesign", "Save")))),
    ("notes-ws-switching", "Switching",
     "\u201cOpening\u2026\u201d appears only after 400ms, so a normal switch shows nothing. The old workspace stays on screen until the new one "
     "is ready. Then the menu closes and All notes opens.",
     LOCAL, 1000, 640, lambda f: with_switcher(f, THREE, 0, switcher(THREE, 0, opening=1))),
    ("notes-ws-failed", "Couldn\u2019t switch",
     "Nothing changes and the menu stays open to try again.",
     LOCAL, 1000, 640, lambda f: with_switcher(f, THREE, 0, switcher(
         THREE, 0, message="Couldn\u2019t open Mobile app. You\u2019re still in Website redesign."))),
    ("notes-ws-blocked", "Unsaved changes",
     "Amber, because the person must act. The words are the app\u2019s own. An open Quick note uses the same place: \u201cClose Quick note "
     "before changing workspace.\u201d",
     LOCAL, 1000, 640, lambda f: with_switcher(f, THREE, 0, switcher(
         THREE, 0, message="Finish or discard your unsaved changes before leaving.", blocked=True))),
    ("notes-ws-640", "640px window",
     "The name shortens before anything else in the row gives way.",
     NARROW, 640, 480, lambda f: with_switcher(f, THREE, 0)),
    ("notes-ws-close", "Closing local use",
     "The existing Sign in step, reworded: it closes every local workspace, not one. The buttons were \u201cCancel\u201d and "
     "\u201cClose workspace\u201d.",
     LOCAL, 1000, 520, lambda f: with_switcher(f, THREE, 0).replace('<div class="desktop-shell"', CLOSE_DIALOG + '<div class="desktop-shell"', 1)),
    ("notes-ws-settings", "Settings \u00b7 local use",
     "The first row now says \u201cLocal workspaces\u201d and \u201cClose workspaces\u201d, because the button closes all of them. It opens the "
     "close step above. The line under it and the signed-in row do not change.",
     SETTINGS, 1000, 560, lambda f: settings_words(with_switcher(f, THREE, 0))),
    ("notes-ws-closed-screen", "Local workspaces closed",
     "Shown when local use is locked while Notes is open. The heading said \u201cLocal workspace is closed\u201d and the button \u201cOpen "
     "local workspace\u201d. Closing from the menu or Settings goes to the sign-in page instead.",
     LOCAL, 1000, 560, closed_screen),
    ("notes-ws-erase-row", "Settings \u00b7 erase",
     "The row and button said \u201cErase this app\u2019s data\u201d, but only the open workspace is erased. Desktop only; the browser keeps "
     "\u201cErase this browser\u201d.",
     SETTINGS, 1000, 560, lambda f: data_page(with_switcher(f, THREE, 0))),
    ("notes-ws-erase", "Erase one workspace",
     "The title names the open workspace. New: the first two paragraphs and the red button. With only one workspace the second paragraph is "
     "\u201cThe workspace name stays on this device.\u201d The rest is the app\u2019s own dialog.",
     SETTINGS, 1000, 860, lambda f: erase_dialog(data_page(with_switcher(f, THREE, 0)), THREE[0], True, False)),
    ("notes-ws-erase-account", "Erase one workspace \u00b7 signed in",
     "The same, with \u201cYour account stays signed in.\u201d kept for accounts only. Typing ERASE turns the red button on.",
     SETTINGS, 1000, 860, lambda f: erase_dialog(data_page(with_switcher(f, ["My notes", "Thesis"], 1)), "Thesis", True, True, True)),
]

CONTRACT = [
    "Each workspace is separate: its own notes, journal, study cards, clips, tags, search and trash. Nothing from one shows in another, even while switching.",
    "Workspace rows are <code>menuitemradio</code> in a group named Workspaces. Arrow keys, Home and End move through rows, the pencil and the items below. In a name field those keys edit text.",
    "The menu opens with focus on the current workspace. After a switch, focus returns to the profile button and \u201cSwitched to Mobile app\u201d is announced.",
    "Escape closes a name field first, then the menu.",
    "The menu uses its existing open and close motion. Switching adds none, and reduced motion changes nothing here.",
    "Theme, sidebar width and editor choices apply to every workspace.",
    "The menu never grows past the window; when it is taller, the whole menu scrolls.",
    "Desktop app only. The browser and phone keep one library. There is no delete yet: erasing in Settings empties the open workspace and leaves it in the list. No button erases every workspace at once.",
    "If the list of workspaces can\u2019t be read, the erase title is \u201cErase everything in this workspace?\u201d",
]


def one(pattern, text):
    found = re.findall(pattern, text, re.S)
    assert len(found) == 1, f"expected one match for {pattern!r}, found {len(found)}"
    return found[0]


def main():
    page = open(BASE, encoding="utf-8").read()

    def base_frame(fid):
        section = page[page.index(f'<section id="{fid}">'):]
        section = section[: section.index("</script></section>") + len("</script>")]
        return one(r'data-attrs="([^"]*)"', section), one(r"<template>(.*?)</template>", section), section[section.rindex("<script>"):]

    sections = []
    for fid, heading, note, base, w, h, build in FRAMES:
        attrs, body, script = base_frame(base)
        scale = min(1, round(1020 / w, 4))
        sections.append(
            f'<section id="{fid}"><h2>{html.escape(heading)}</h2><p class="note">{html.escape(note)}</p><div class="stage" style="--fw:{w}px;--fh:{h}px;--fs:{scale}">'
            f'<div class="box"><iframe title="{html.escape(heading)}" tabindex="-1" width="{w}" height="{h}" data-attrs="{attrs}"></iframe>'
            f'<template>{build(body)}</template></div></div>{script}</section>')

    def swap(pattern, new):
        nonlocal page
        one(pattern, page)
        page = re.sub(pattern, lambda _: new, page, count=1, flags=re.S)

    swap(r"<title>.*?</title>", "<title>Notes workspaces \u00b7 v3</title>")
    swap(r"<h1>.*?</h1>\n<p>.*?</p>", "<h1>Workspaces in the profile menu.</h1>\n<p>Planned. Keep each project in its own workspace and "
         "switch from the title bar. This is the chosen option C: the switcher joins the profile menu, so the title bar gains no new button.</p>")
    swap(r'<div class="version">.*?</div>', f'<div class="version">{VERSION}</div>')
    swap(r"<summary>Interaction contract</summary><ul>.*?</ul>",
         "<summary>Interaction contract</summary><ul>" + "".join(f"<li>{c}</li>" for c in CONTRACT) + "</ul>")
    swap(r'<div id="frames">\n.*?\n</div>\n<p class="note">.*?</p></main>', '<div id="frames">\n' + "\n".join(sections) + "\n</div>\n"
         '<p class="note">The shell is the app\u2019s own markup and stylesheet, taken from notes-title-bar-tabs.html with fictional sample '
         "data. Only the profile button, its workspace group, the close and erase dialogs' words, two Settings rows and the closed screen's words are new. Fonts fall back to the system sans when Geist is "
         "not installed.</p></main>")
    end = page.index("</style></head>", page.index("<style data-app-css"))
    page = page[:end] + WS_CSS + page[end:]
    for bad in ("localhost", "/Users/", "H:/", "H:\\", "claude.ai/artifact"):
        assert bad not in page, f"page contains {bad!r}"
    open(OUT, "w", encoding="utf-8", newline="\n").write(page)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(FRAMES)} frames, {len(page.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
