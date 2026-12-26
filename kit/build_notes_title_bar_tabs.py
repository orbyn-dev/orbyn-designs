#!/usr/bin/env python3
"""Build artifacts/notes-title-bar-tabs.html: the Orbyn Notes desktop shell with the areas in the title bar (v4).

The frames are captured from the built app (orbyn-notes 02e716c: main 408a7de, the merge of pull request #243, plus the narrow-window fix in
pull request #246) by running it as the desktop
app with fictional sample data at a fixed date and serialising each state's DOM with every stylesheet the app loaded. So the frames
are the app's own markup and CSS, and an engineer can compare class for class. v4 updates one rule in that stylesheet,
`.desktop-new-note`, to the merged pull request #252 (1c2beff); later app changes are not in these frames.

Usage: python kit/build_notes_title_bar_tabs.py <frames.json>
frames.json is {"css": str, "frames": [{"id", "attrs", "html", "w", "h"}]} from the capture script; it is a scratch input and is
not committed. Each frame renders in its own iframe, so the app's global rules and ids never touch the review page or each other.
Every section carries the script that fills its own iframe, because the Design Manager shows one section with the page's styles only.
The review page itself uses the Orbyn house tokens from planner-desktop-shell.html.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "artifacts", "notes-title-bar-tabs.html")
SHELL = os.path.join(ROOT, "artifacts", "planner-desktop-shell.html")

VERSION = "v4 \u00b7 25 December 2026 \u00b7 as built in orbyn-notes #243, #246 and #252"

# id -> (heading, note). Order is the page order.
FRAMES = [
    ("notes-tabs-library", "Windows \u00b7 All notes",
     "One 44px row across the sidebar and the sheet. Left: sidebar toggle, Back, Forward, then the area tabs Notes, Journal, Study "
     "(with the due count) and Clips. Centre: the Orbyn Notes mark and name. Right: Search, the profile, then the caption buttons. "
     "The sidebar holds only the library: New note (Ctrl+N), All notes, Pinned, Linked, All tags, and at its foot Trash and Settings. "
     "Markdown import moved to Settings."),
    ("notes-tabs-note", "Windows \u00b7 a note open",
     "The note list narrows beside the editor; the editor toolbar sits under the title row, starting at the sidebar edge."),
    ("notes-tabs-profile", "Profile menu \u00b7 signed in",
     "The account and its sync words, Theme (System, Light, Dark, Dim), Quick note, Settings, Sign out and Quit Notes. "
     "The menu replaces the old account row and Menu button."),
    ("notes-tabs-profile-local", "Profile menu \u00b7 local workspace",
     "With no account: Local workspace, On this device only, and Sign in, which opens the existing \u201cClose local workspace?\u201d step."),
    ("notes-tabs-study", "Study selected",
     "The current tab is the selected fill. Study\u2019s count is the cards due now, 99+ above 99; its accessible name is "
     "\u201cStudy, 5 cards due\u201d. The sidebar stays put with no row selected, so nothing jumps and New note stays in reach."),
    ("notes-tabs-journal", "Journal selected",
     "Each area opens in the sheet; here Journal asks for its passphrase on first use."),
    ("notes-tabs-settings", "Settings",
     "Settings opens from the profile menu (Ctrl+,) and replaces the sheet and sidebar; no tab is current. Back returns to the area."),
    ("notes-tabs-rail", "Sidebar hidden",
     "The title-row toggle hides the sidebar to a 56px rail with icon-only New note, the library rows, Trash and Settings. "
     "Hovering or focusing the rail opens it over the sheet."),
    ("notes-tabs-900", "900px window",
     "Below 1110px only the current tab keeps its words and the profile drops its label; every tab keeps its accessible name. "
     "The logo and name stay until the window is narrower than 761px."),
    ("notes-tabs-640", "640px window",
     "Below 761px the logo and name go; the tabs, Search, the profile and the caption buttons stay in the one row. The sidebar "
     "stays beside the note list at every desktop width; only the phone layout stacks. Needs orbyn-notes #246."),
    ("notes-tabs-web", "Browser \u00b7 1000px",
     "The browser keeps its sidebar layout, with no title bar: the account row, search and all four areas in the sidebar. "
     "It gets the new icons only."),
    ("notes-tabs-phone", "Phone \u00b7 unchanged",
     "Phone keeps its own header and drawer; this layout changes nothing on phones."),
]

CONTRACT = [
    "The area tabs are buttons with names; the current one has <code>aria-current=\"page\"</code>. The Notes tab opens All notes.",
    "Ctrl+N (\u2318N on a Mac) makes a new note and Ctrl+, opens Settings in the desktop app; the keys shown follow the platform. In the browser Ctrl+N belongs to the browser.",
    "The title row drags the window; a double click maximizes or restores. Caption buttons stay on the right on Windows.",
    "The Menu button and the sidebar account row are gone; their items live in the profile menu.",
    "Study\u2019s due count updates on focus and after reviews; it shows 99+ above 99 and is never amber.",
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
    tokens = tokens[: tokens.index(":root{--shell-header")]  # House tokens only, not the v3 page's own rules.

    stage_w = 1020  # Starting scale only; FRAME_SCRIPT refits. Review column (1120) less main padding (48), stage padding (48) and border (2)
    sections = "\n".join(
        frame_section(fid, head, note, by_id[fid], min(1, round(stage_w / by_id[fid]["w"], 4))) for fid, head, note in FRAMES
    )
    contract = "".join(f"<li>{c}</li>" for c in CONTRACT)
    app_css = css.replace("</", "<\\/")

    page = f"""<!doctype html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Notes title bar and tabs \u00b7 v4</title>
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
<main class="page"><header class="review"><div><div class="eyebrow">ORBYN NOTES / DESKTOP SHELL</div><h1>Areas in the title bar.</h1>
<p>The chosen layout C: Notes, Journal, Study and Clips move to the top row with the logo in the centre, the sidebar keeps the notes library, and a profile menu takes the account and Menu items.</p>
<div class="version">{VERSION}</div></div>
<div id="th" role="group" aria-label="Appearance"><button data-v="light" aria-pressed="true">Light</button><button data-v="dark" aria-pressed="false">Dark</button><button data-v="dim" aria-pressed="false">Dim</button></div></header>
<details open><summary>Interaction contract</summary><ul>{contract}</ul></details>
<div id="frames">
{sections}
</div>
<p class="note">The desktop frames are the shipped app\u2019s own markup and stylesheet (orbyn-notes #243), captured at Saturday 7 November 2026 with fictional sample data. The New note button rule is from #252. Fonts fall back to the system sans when Geist is not installed. The shell frames in notes-designs.html still show the earlier sidebar.</p></main>
<script>
document.querySelector('#th').addEventListener('click',e=>{{const b=e.target.closest('button[data-v]');if(!b)return;
  document.documentElement.dataset.theme=b.dataset.v;document.querySelectorAll('#th button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))}});
</script></body></html>
"""
    for bad in ("localhost", "/Users/", "H:/", "H:\\\\", "C:/Users", "claude.ai/artifact"):
        assert bad not in page, f"page contains {bad!r}"
    open(OUT, "w", encoding="utf-8", newline="\n").write(page)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(FRAMES)} frames, {len(page.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
