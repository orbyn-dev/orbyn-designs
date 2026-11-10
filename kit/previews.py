"""Standalone preview files for the orbyn.dev design.

Each file holds ONE app's CSS (the source page's own), only the icon symbols its
window uses, and the window markup copied unchanged from the published design.
Run:  python3 previews.py            (writes ../out/previews/*.html)
"""
import os, sys, json, re
from pvlib import get_page, native_size, OUT, FONTS, purge

GUT = 36  # native px of the label gutter above the window
OUTD = os.path.join(OUT, "previews")

# stem -> (app, section id, window index, accessible title)
STATIC = {
    "planner-today":        ("planner", "today", 0, "Orbyn Planner, Today"),
    "planner-board":        ("planner", "work-board", 0, "Orbyn Planner, board"),
    "planner-week":         ("planner", "calendar-week", 0, "Orbyn Planner, calendar week"),
    "planner-task-notes":   ("planner", "task-notes", 0, "Orbyn Planner, task panel with linked notes"),
    "planner-booking":      ("planner", "booking", 0, "Orbyn Planner, booking"),
    "planner-phone-week":   ("planner", "p-phone-week", 0, "Orbyn Planner on a phone, week"),
    "planner-phone-task":   ("planner", "p-phone-task", 0, "Orbyn Planner on a phone, task"),
    "notes-editor":         ("notes", "editor", 0, "Orbyn Notes, editor"),
    "notes-linked-task":    ("notes", "planner-task", 0, "Orbyn Notes, note linked to a Planner task"),
    "notes-study":          ("notes", "session", 0, "Orbyn Notes, Study session"),
    "notes-journal":        ("notes", "journal-today", 0, "Orbyn Notes, Journal"),
    "notes-journal-month":  ("notes", "journal-habits-any", 0, "Orbyn Notes, Journal month with six habits"),
    "notes-journal-web-lock": ("notes", "journal-web-lock", 0, "Orbyn Notes, locked Journal on the web"),
    "notes-phone":          ("notes", "phones-notes", 0, "Orbyn Notes on a phone"),
    "studio-storyboard":    ("studio", "storyboard", 0, "Orbyn Studio, storyboard"),
    "studio-editor":        ("studio", "editor", 0, "Orbyn Studio, canvas and timeline"),
    "studio-export-queue":  ("studio", "export-queue", 0, "Orbyn Studio, export queue"),
    "studio-feed-preview":  ("studio", "post-composer", 0, "Orbyn Studio, post composer with a LinkedIn feed preview"),
    "studio-phone-queue":   ("studio", "phone-queue", 0, "Orbyn Studio on a phone, export queue"),
    "eng-console":          ("eng", "shell-console", 0, "Orbyn Engineering, console thread"),
    "eng-diff":             ("eng", "panel-diff", 0, "Orbyn Engineering, side panel diff"),
    "eng-memory":           ("eng", "t-memory", 0, "Orbyn Engineering, Memory"),
    "eng-gate":             ("eng", "t-gate", 0, "Orbyn Engineering, review gate"),
    "eng-tool-calls":       ("eng", "tc-rows", 0, "Orbyn Engineering, tool calls"),
    "eng-phone":            ("eng", "tc-phone-list", 0, "Orbyn Engineering on a phone, thread"),
    "account-protection":   ("account", "protection", 0, "Orbyn Account, protection level"),
    "account-advanced-flow": ("account", "advanced-flow", 0, "Orbyn Account, turning on Advanced protection"),
}

BASE_CSS = f"""
html{{color-scheme:light dark!important}}
html,body{{margin:0!important;padding:0!important;background:transparent!important;height:100%;overflow:hidden}}
body{{pointer-events:none;user-select:none;-webkit-user-select:none}}
.pvroot{{position:absolute;left:0;top:calc(var(--s,1)*{GUT}px);transform-origin:0 0;transform:scale(var(--s,1))}}
.pvroot>.app,.pvroot>.phone{{margin:0}}
.app[data-th=light],.phone[data-th=light]{{--rule:#e2e2df}}
.app[data-th=dark],.phone[data-th=dark],.app[data-th=dim],.phone[data-th=dim]{{--rule:#242423}}
.pvl{{position:absolute;left:0;top:0;height:calc(var(--s,1)*{GUT}px);display:flex;align-items:center;--lt:rgba(0,0,0,.56);--ll:rgba(0,0,0,.12);font-family:var(--sans,system-ui,sans-serif)}}
.pvl[data-th=dark],.pvl[data-th=dim]{{--lt:rgba(255,255,255,.58);--ll:rgba(255,255,255,.16)}}
.pvl span{{display:inline-flex;align-items:center;gap:.5em;font-size:clamp(8px,calc(var(--s,1)*13px),11.5px);line-height:1;padding:.4em .8em;border-radius:999px;color:var(--lt);box-shadow:inset 0 0 0 1px var(--ll);white-space:nowrap}}
.pvl i{{width:.5em;height:.5em;border-radius:50%;background:currentColor;display:inline-block}}
"""

THEME_JS = """(function(){var r=document.documentElement,V=/^(light|dark|dim)$/;
function th(v){if(!V.test(v))return;document.querySelectorAll('.app,.phone,.pvl').forEach(function(a){a.dataset.th=v});window.__cur=v}
var st;try{st=localStorage.getItem('orbyn-th')}catch(e){}
th(st||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
addEventListener('message',function(e){var d=e.data;if(e.source===parent&&d&&d.type==='orbyn-theme')th(d.value)});
window.__th=th;})();"""


def fit_js(w):
    return (f"(function(){{var r=document.documentElement;function f(){{r.style.setProperty('--s',(innerWidth/{w}).toFixed(5))}}"
            "f();addEventListener('resize',f)})();")


def doc(title, w, h, css, sprite, body, extra_css="", extra_js="", bodycls=""):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>{FONTS}'
            f'<style>{css}</style><style>{BASE_CSS}{extra_css}</style></head>'
            f'<body{bodycls}>{sprite}{body}<script>{fit_js(w)}{THEME_JS}{extra_js}</script></body></html>')


LABEL = '<div class="pvl"><span><i></i>Early design · may change</span></div>'


def build_static(stem, spec):
    app, sid, idx, title = spec
    pg = get_page(app)
    win = pg.windows(sid)[idx]
    w, h, phone = native_size(win)
    sprite, missing = pg.sprite(win)
    if missing:
        print("  missing symbols", stem, missing)
    body = f'{LABEL}<div class="pvroot" style="width:{w}px;height:{h}px">{win}</div>'
    html = doc(title, w, h, purge(pg.css, win), sprite, body)
    return html, dict(app=app, sec=sid, idx=idx, w=w, h=h, gut=GUT, phone=phone, title=title)


def main(only=None):
    os.makedirs(OUTD, exist_ok=True)
    meta = {}
    for stem, spec in STATIC.items():
        if only and stem not in only:
            continue
        html, m = build_static(stem, spec)
        open(os.path.join(OUTD, stem + ".html"), "w", encoding="utf-8").write(html)
        meta[stem] = m
    import walkthroughs
    meta.update(walkthroughs.build_all(OUTD))
    json.dump(meta, open(os.path.join(os.path.dirname(OUTD), "previews_meta.json"), "w"), indent=1)
    tot = sum(os.path.getsize(os.path.join(OUTD, f)) for f in os.listdir(OUTD) if f.endswith(".html"))
    print(f"{len(meta)} previews, {tot/1024:.0f} KB")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
