"""Shared pieces for artifacts/notes-subjects.html (Planned): the app shell, the phone shell and the sample subjects.

The app tokens, components and icons are read from artifacts/notes-designs.html at build time, so they are never copied by hand.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "artifacts", "notes-designs.html")
esc = html.escape

# Subject colours are existing tag tokens. History uses --c3 (purple): amber means "needs you" and --c4 orange reads like it.
SUBJECTS = [("bio", "Biology", 5), ("mat", "Maths", 2), ("his", "History", 0)]
TYPES = {"note": "Note", "pdf": "PDF", "link": "Link", "homework": "Homework"}
TAGS = [("key term", 2), ("exam", 2), ("lab", 0)]

EXTRA_ICONS = ('<symbol id="i-minus" viewBox="0 0 24 24"><path d="M5 12h14"/></symbol>'
               '<symbol id="i-fit" viewBox="0 0 24 24"><path d="M4 9V5a1 1 0 0 1 1-1h4M15 4h4a1 1 0 0 1 1 1v4M20 15v4a1 1 0 0 1-1 1h-4M9 20H5a1 1 0 0 1-1-1v-4"/></symbol>')

CSS = """
/* notes-subjects (Planned): the only new rules on this page. */
.s-bio{--s:var(--c2)}.s-mat{--s:var(--c1)}.s-his{--s:var(--c3)}.app .sw,.phone .sw{flex:none;background:var(--s)}.shape{width:14px;height:14px;flex:none;fill:var(--s,var(--t3))}
.pill.off{background:none;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t3)}.pill.off .sw{background:none;box-shadow:inset 0 0 0 1.5px var(--s)}
:where(.app,.phone) button{font:inherit;border:0;background:none;color:inherit;padding:0;cursor:pointer;text-align:left}
.app :focus-visible,.phone :focus-visible{outline:2px solid var(--t1);outline-offset:2px}.phone{position:relative;flex:none}
.phone .filters{flex:none;overflow-x:auto;scrollbar-width:none;padding:6px 20px 8px}
.phone .pill{height:40px;padding:0 14px;font-size:13px;flex:none}
.phone .segx{margin:0 20px 2px;align-self:flex-start}.phone .segx span{height:40px;padding:0 16px;font-size:13px}.phone .pback .icb{margin-left:auto;width:44px;height:44px}
.phone .pscroll{flex:1;min-height:0;overflow-y:auto;scrollbar-width:none;display:flex;flex-direction:column}.phone .tabbar{flex:none}
.sheetb{position:absolute;left:0;right:0;bottom:0;z-index:5;background:var(--main);border-radius:22px 22px 0 0;padding:14px 18px 22px;display:flex;flex-direction:column;gap:10px;box-shadow:0 -10px 40px rgba(0,0,0,.18),0 0 0 1px var(--line2)}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}}
"""


def icon(name, cls="sm", style=""):
    return f'<svg class="ic {cls}" aria-hidden="true"{style}><use href="#i-{name}"/></svg>'


def sw(sid):
    return f'<i class="sw s-{sid}"></i>'


def nav(label, ic="", on=False, count="", mark=""):
    cur = ' nav on" aria-current="page' if on else "nav"
    n = f'<span class="n">{count}</span>' if count != "" else ""
    return f'<div class="{cur.strip()}">{mark or icon(ic, "")}{label}{n}</div>'


def side(current, tags=False, subjects=True):
    """The library sidebar, plus the Subjects group. Subjects are rows inside the workspace, never a switcher."""
    rows = [nav("All notes", "note", current == "all", 9), nav("Inbox", "inbox", count=3), nav("Journal", "sun"),
            nav("Study", "cards", current == "study", count="7 due" if subjects else ""), nav("Clips", "clip"), nav("Graph", "graph", current == "graph")]
    rows.append(f'<div class="grp" style="display:flex;align-items:center;justify-content:space-between;padding-bottom:0">Subjects'
                f'<span class="icb" role="button" aria-label="New subject">{icon("plus")}</span></div>')
    if subjects:
        rows += [nav(name, on=current == sid, count=f"{due} due", mark=sw(sid)) for sid, name, due in SUBJECTS]
    else:
        rows += ['<div class="nav t3">No subjects yet</div>', nav("New subject", "plus")]
    if tags:
        rows.append('<div class="grp">Tags in Biology</div>')
        rows += [nav(t, "hash", count=n) for t, n in TAGS]
    return ('<aside class="side"><div class="nav" style="margin-bottom:4px"><span class="avatar" style="background:var(--c1)">S</span>'
            f'<span>sam@example.com</span></div><div class="search">{icon("search")}Search {"Biology" if tags else "notes"}<kbd>⌘K</kbd></div>'
            f'{"".join(rows)}<div style="margin-top:auto">{nav("Settings", "gear")}</div></aside>')


def app(sidebar, main, over="", height=700, extra=""):
    lights = '<div class="lights"><i></i><i></i><i></i></div>'
    chrome = "".join(f'<span class="tbi{d}" aria-label="{label}">{icon(ic, "")}</span>'
                     for ic, label, d in (("sidebar", "Hide sidebar", ""), ("left", "Back", ""), ("right", "Forward", " dim")))
    return (f'<div class="app uni has-side" style="height:{height}px"><div class="tb">{lights}{chrome}</div>'
            f'<div class="body" style="grid-template-columns:224px minmax(0,1fr)">{sidebar}<main class="sheet">{main}</main>{extra}</div>{over}</div>')


def phone(body, tab="Notes", over=""):
    tabs = "".join(f'<span class="{"on" if label == tab else ""}">{icon(ic, "")}{label}</span>'
                   for ic, label in (("note", "Notes"), ("sun", "Journal"), ("cards", "Study"), ("clip", "Clips"), ("search", "Search")))
    return (f'<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div>{body}'
            + (f'<div class="tabbar" style="grid-template-columns:repeat(5,1fr)">{tabs}</div>' if tab else "") + f'{over}</div>')


def back(label, action="search", action_label="Find an item"):
    button = f'<span class="icb" role="button" aria-label="{action_label}">{icon(action)}</span>' if action else ""
    return f'<div class="pback">{icon("left")}{label}{button}</div>'


def frame(fid, title, note, stage):
    """One gallery section, kept on one line so a changed frame is a one-line change."""
    return f'<section id="{fid}"><h2>{esc(title)}</h2><p class="note">{esc(note)}</p><div class="stage">{stage}</div></section>'


def base_parts():
    page = open(BASE, encoding="utf-8").read()
    fonts = "".join(re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*>', page[:page.index("<style>")]))
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S).replace("\n", "")
    symbols = "".join(dict((m.group(1), m.group(0)) for m in re.finditer(r'<symbol id="(i-[a-z0-9-]+)".*?</symbol>', page, re.S)).values())
    script = page[page.rindex("<script>"):page.rindex("</script>") + len("</script>")]
    return fonts, css, symbols.replace("\n", ""), script
