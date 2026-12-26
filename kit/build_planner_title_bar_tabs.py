#!/usr/bin/env python3
"""Build artifacts/planner-title-bar-tabs.html: the Planner "Tabs and sidebar" desktop shell (v5).

The frames are captured from the built app (orbyn-planner pull request #243, head 9525438) by rendering its match kit
(web/tools/match) at a fixed date and serialising each state's DOM with the stylesheet the app actually loaded. So the frames are
the app's own markup and CSS, and an engineer can compare class for class.

Usage: python kit/build_planner_title_bar_tabs.py <frames.json>
frames.json is {"css": str, "frames": [{"id", "attrs", "html", "w", "h"}]} from the capture script; it is a scratch input and is
not committed. Each frame renders in its own iframe, so the app's global rules and ids never touch the review page or each other.
Every section carries the script that fills its own iframe, because the Design Manager shows one section with the page's styles only.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "artifacts", "planner-title-bar-tabs.html")
SHELL = os.path.join(ROOT, "artifacts", "planner-desktop-shell.html")

VERSION = "v5 · 26 December 2026 · implementation reference"

# id -> (heading, note). Order is the page order.
FRAMES = [
    ("shell-tabs-today", "Windows · Today",
     "One 44px row across the sidebar and the sheet. Left: sidebar toggle, Back, Forward, then the page tabs Today, Tasks (with the "
     "overdue and due-today count), Calendar and Projects. Centre: the Orbyn mark and \u201cOrbyn Planner\u201d; the window drags "
     "through them. Right: the page action slot (empty on Today), Search or add, Notifications, the profile, then the caption buttons. "
     "The sidebar holds New task (Ctrl+N), the month, Lists, Calendars and, at its foot, Settings. Today has no counts row."),
    ("shell-tabs-tasks", "Windows · Tasks selected",
     "The current tab is the selected fill. The Tasks count is the overdue and due-today total; its accessible name is \u201cTasks, 4 due\u201d."),
    ("shell-tabs-profile", "Profile menu · signed in",
     "Who is using the planner and the sync words, Account, the theme (System, Light, Dark, Dim, the same store as Settings), "
     "Settings (Ctrl+,) and, on Windows, Quit Planner. Healthy sync lives here, not in the row."),
    ("shell-tabs-profile-local", "Profile menu · on this device",
     "With no account: Local workspace, On this device only, and no Account row. Theme, Settings and Quit Planner stay."),
    ("shell-tabs-unread", "Notifications · unread",
     "An amber dot on the bell while something is unread; the bell is named \u201cNotifications, N unread\u201d."),
    ("shell-tabs-day", "Month · a day chosen",
     "The month marks every day an event in a shown calendar touches. Choosing a day opens it in Calendar\u2019s Day view."),
    ("shell-tabs-calendar-hidden", "Calendars · one hidden",
     "Each Calendars row shows or hides that calendar, as Calendar\u2019s own menu does; the month marks follow."),
    ("shell-tabs-rail", "Sidebar collapsed",
     "The title-row toggle saves the pinned choice. Collapsed, the sidebar keeps 48px with icon-only New task, Lists and Settings, "
     "and no hover or focus reveal. Projects\u2019 New project is the page action, drawn quiet because New task is the one filled button."),
    ("shell-tabs-offline", "900px · offline",
     "Only a sync state that needs attention shows in the row: offline, couldn\u2019t sync, couldn\u2019t save on this device or not saved. "
     "Below 1240px only the current tab keeps its words; the mark and name go at 980px. Every tab keeps its accessible name."),
    ("shell-tabs-mac", "macOS",
     "The same row with a lane on the left for the traffic lights, which the system draws (left blank here). No caption buttons, "
     "no Quit in the profile menu. Shortcuts use \u2318."),
    ("shell-tabs-web", "Browser · 1000px",
     "The same row in a browser, with no window controls. Ctrl+N and Ctrl+, belong to the browser, so the sidebar shows no key."),
    ("shell-tabs-phone", "Phone · unchanged",
     "Phone keeps its own navigation; this layout changes nothing below 768px."),
]

CONTRACT = [
    "Tabs are links with real addresses; the current one has <code>aria-current=\"page\"</code>. While a dialog holds the planner, tabs and tools are disabled; caption buttons stay available.",
    "Shortcuts: Ctrl+K (\u2318K) opens Search or add everywhere. In the desktop app Ctrl+N (\u2318N) opens New task and Ctrl+, (\u2318,) opens Settings. None act while a dialog holds the planner.",
    "Healthy sync (on this device, synced, syncing) is quiet and reads in the profile menu. The row shows the <code>SyncLine</code> pill only for offline, couldn\u2019t sync, couldn\u2019t save on this device or not saved.",
    "The Windows App menu button is gone, and its About and full-screen items with it. Quit is in the profile menu and closes the window through the same action as the caption close button.",
    "The empty row and the centred mark drag the window; a double click maximizes or restores.",
    "The sidebar starts pinned at its saved width (260px by default, 180\u2013420px). The edge rail resizes it; a double click resets to 260.",
]


# Fills one frame, follows the page's data-theme, and scales the frame to the stage. Repeated per section on purpose (see above).
FRAME_SCRIPT = """(function(s){
var root=document.documentElement,stage=s.querySelector('.stage'),f=stage.querySelector('iframe'),d=f.contentDocument;
var css=document.querySelector('style[data-app-css]').textContent;
d.open();d.write('<!doctype html><html lang="en" '+f.dataset.attrs+'><head><meta charset="utf-8"><style>'+css+'</style></head><body inert>'+stage.querySelector('template').innerHTML+'</body></html>');d.close();
function theme(){d.documentElement.dataset.theme=root.dataset.theme||'light'}
function fit(){var c=getComputedStyle(stage),w=stage.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight);if(w>0)stage.style.setProperty('--fs',Math.min(1,w/f.width))}
theme();fit();
new MutationObserver(theme).observe(root,{attributes:true,attributeFilter:['data-theme']});
new ResizeObserver(fit).observe(stage);
})(document.currentScript.parentElement)"""


def frame_section(fid, heading, note, frame, scale):
    w, h = frame["w"], frame["h"]
    doc_body = frame["html"]
    attrs = frame["attrs"]
    # The caption comes first: the catalog takes a section's first paragraph as the frame's description.
    # The frame's DOM rides in a template; FRAME_SCRIPT writes it into the iframe with the shared stylesheet.
    return (
        f'<section id="{fid}"><h2>{html.escape(heading)}</h2>'
        f'<p class="note">{html.escape(note)}</p>'
        f'<div class="stage" style="--fw:{w}px;--fh:{h}px;--fs:{scale}">'
        f'<div class="box"><iframe title="{html.escape(heading)}" tabindex="-1" width="{w}" height="{h}" data-attrs="{html.escape(attrs)}"></iframe>'
        f'<template>{doc_body}</template></div></div>'
        f'<script>{FRAME_SCRIPT}</script></section>'
    )

# Local capture details that must never reach a shared page: dev-server addresses, file URLs, drive-letter paths with either
# separator, Unix and macOS home folders, their percent-encoded forms, and artifact links.
LEAKS = re.compile(
    r"localhost|127\.0\.0\.1|\[::1\]|file:/|claude\.ai/artifact"
    r"|(?<![A-Za-z0-9])[A-Za-z]:(?:\\|/)"
    r"|/(?:Users|home)/"
    r"|%5C|%2F(?:Users|home)%2F|[A-Za-z]%3A%2F",
    re.I,
)


def check_no_local_details(page):
    text = html.unescape(page)
    found = sorted({m.group(0) for m in LEAKS.finditer(text)})
    assert not found, f"page contains local details: {found}"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    css = data["css"]
    by_id = {f["id"]: f for f in data["frames"]}
    missing = [fid for fid, _, _ in FRAMES if fid not in by_id]
    assert not missing, f"frames missing from capture: {missing}"

    shell = open(SHELL, encoding="utf-8").read()
    tokens = re.search(r"<style>(.*?)</style>", shell, re.S).group(1)
    tokens = tokens[: tokens.index(":root{--shell-header")]  # Planner tokens only, not the v3 page's own rules.

    stage_w = 1020  # Starting scale only; FRAME_SCRIPT refits. Review column (1120) less main padding (48), stage padding (48) and border (2)
    sections = "\n".join(
        frame_section(fid, head, note, by_id[fid], min(1, round(stage_w / by_id[fid]["w"], 4))) for fid, head, note in FRAMES
    )
    contract = "".join(f"<li>{c}</li>" for c in CONTRACT)
    app_css = css.replace("</", "<\\/")

    page = f"""<!doctype html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Planner title bar and tabs \u00b7 v5</title>
<style>{tokens}
:root{{--review-max:1120px}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--t1);font:var(--fs-14)/1.45 var(--sans)}}
button{{font:inherit;color:inherit;border:0;background:none;cursor:pointer}}button:focus-visible{{outline:var(--bw-2) solid var(--t1);outline-offset:var(--sp-2)}}
main.page{{max-width:var(--review-max);margin:auto;padding:var(--sp-40) var(--sp-24) var(--sp-64)}}
h1{{font-size:var(--fs-30);font-weight:500;letter-spacing:var(--ls-title);margin:0 0 var(--sp-8)}}
h2{{font-size:var(--fs-18);font-weight:500;margin:0 0 var(--sp-8)}}
p{{margin:0 0 var(--sp-8);color:var(--t2)}}code{{font:var(--fs-12) var(--mono)}}
.review{{display:flex;justify-content:space-between;gap:var(--sp-24);align-items:start;margin-bottom:var(--sp-32)}}
.eyebrow{{font-size:var(--fs-11);color:var(--t3);letter-spacing:var(--ls-code);margin-bottom:var(--sp-8)}}
.version{{font:var(--fs-11) var(--mono);font-variant-ligatures:none;color:var(--t3)}}
#th{{display:flex;gap:var(--sp-4);padding:var(--sp-4);border:var(--bw) solid var(--line2);border-radius:var(--r-8)}}
#th button{{padding:var(--sp-6) var(--sp-10);border-radius:var(--r-5);font-size:var(--fs-12)}}
#th button[aria-pressed=true]{{background:var(--btn);color:var(--btnt)}}
section{{margin-bottom:var(--sp-36)}}
.stage{{border:var(--bw) solid var(--line2);border-radius:var(--r-10);overflow:hidden;padding:var(--sp-24);background:var(--bg)}}
.box{{position:relative;width:calc(var(--fw) * var(--fs));height:calc(var(--fh) * var(--fs));box-shadow:var(--sh-pop);border-radius:var(--r-8);overflow:hidden}}
.box iframe{{position:absolute;top:0;left:0;display:block;border:0;width:var(--fw);height:var(--fh);transform:scale(var(--fs));transform-origin:0 0;pointer-events:none}}
.note{{font-size:var(--fs-12);color:var(--t3);margin:0 0 var(--sp-10);max-width:var(--sp-640)}}
details{{margin:var(--sp-24) 0;color:var(--t2)}}summary{{cursor:pointer;color:var(--t1)}}li{{margin:var(--sp-6) 0}}
@media (max-width:767px){{.review{{flex-direction:column}}main.page{{padding:var(--sp-24) var(--sp-16)}}h1{{font-size:var(--fs-24)}}}}
</style>
<style data-app-css media="not all">{app_css}</style></head><body>
<main class="page"><header class="review"><div><div class="eyebrow">ORBYN PLANNER / DESKTOP SHELL</div><h1>Pages in the title bar.</h1>
<p>The chosen \u201cTabs and sidebar\u201d layout: the pages move to the top row, the sidebar keeps New task, a month, Lists and Calendars.</p>
<div class="version">{VERSION}</div></div>
<div id="th" role="group" aria-label="Appearance"><button data-v="light" aria-pressed="true">Light</button><button data-v="dark" aria-pressed="false">Dark</button><button data-v="dim" aria-pressed="false">Dim</button></div></header>
<details open><summary>Interaction contract</summary><ul>{contract}</ul></details>
<div id="frames">
{sections}
</div>
<p class="note">Replaces the v3 header (planner-desktop-shell.html) once orbyn-planner #243 merges. The frames are the built app\u2019s own markup and stylesheet, captured at Saturday 7 November 2026 with fictional sample data. Fonts fall back to the system sans when Geist is not installed.</p></main>
<script>
document.querySelector('#th').addEventListener('click',e=>{{const b=e.target.closest('button[data-v]');if(!b)return;
  document.documentElement.dataset.theme=b.dataset.v;document.querySelectorAll('#th button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))}});
</script></body></html>
"""
    check_no_local_details(page)
    open(OUT, "w", encoding="utf-8", newline="\n").write(page)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(FRAMES)} frames, {len(page.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
