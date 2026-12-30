"""Desktop note list for Notes Designs: Colour tags, date headers and list search.

Redraws the 300px list in layout-desktop and adds library-list-search after
library-filters, with its contents link, CSS and the sort icon.
Idempotent: re-running replaces only what it owns.

Run:  python3 kit/notes_list_colour_tags.py   (edits artifacts/notes-designs.html in place)
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "artifacts", "notes-designs.html")
SID = "library-list-search"
TITLE = "Desktop note list: search and states"
s = open(PATH, encoding="utf-8").read()


def section(sid):
    k = s.find(f'<section id="{sid}"')
    return k, s.find("</section>", k) + len("</section>")


def ic(name):
    return f'<svg class="ic sm" aria-hidden="true"><use href="#i-{name}"/></svg>'


def icb(name, label, cls="", attrs=""):
    return f'<span class="icb{" " + cls if cls else ""}" role="button" aria-label="{label}"{attrs}>{ic(name)}</span>'


C = {"trip": "c1", "study": "c2", "home": "c3", "launch": "c4"}  # any other tag has no colour
COUNTS = [("study", 14), ("launch", 9), ("trip", 6), ("home", 5)]


def tint(t):
    return f' style="--tag:var(--{C[t]})"' if t in C else ""


def hl(text, q):
    i = text.lower().find(q.lower()) if q else -1
    return text if i < 0 else f'{text[:i]}<mark class="hl">{text[i:i + len(q)]}</mark>{text[i + len(q):]}'


LOCK = ic("lock").replace('aria-hidden="true"', 'role="img" aria-label="Locked"')


def note(title, date, text="", tags=(), cls="", q="", tq="", locked=False, pin=False):
    order = sorted(tags, key=lambda t: not (tq and tq in t))  # matching tags first
    pills = "".join(f'<span class="nlt" role="button" aria-label="Show notes tagged {t}"{tint(t)}>#{hl(t, tq)}</span>' for t in order[:2])
    if len(tags) > 2:
        pills += f'<span class="nlm">+{len(tags) - 2}</span>'
    return (f'<div class="nln{" " + cls if cls else ""}"{tint(tags[0]) if tags else ""}{" aria-current=page" if "on" in cls.split() else ""}>'
            f'<span class="nl1">{LOCK if locked else ""}<b>{hl(title, q)}</b>'
            + (icb("pin", f"Pin {title}") if pin else f"<time>{date}</time>") + "</span>"
            + (f'<span class="nls">{text}</span>' if text else "")
            + (f'<span class="nlts">{pills}</span>' if pills else "") + "</div>")


def group(label, *notes, count=None):
    return f'<div class="nlg"><h4>{label}</h4><span>{count or len(notes)}</span></div>' + "".join(notes)


def head(count, field=None, tips=(), sort="Edited"):
    out = ('<div class="nlh"><div class="nlb"><h3>All notes</h3>'
           f'<span class="sub">{count}</span>'
           + icb("search", "Search this list", "on" if field is not None else "", f' aria-expanded="{"false" if field is None else "true"}"')
           + icb("sort", f"Sort notes, {sort}") + "</div>")
    if field is not None:
        out += f'<div class="nlf" role="searchbox" aria-label="Search by title or #tag">{ic("search")}<span class="v">{field}</span><i class="caret"></i></div>'
    if tips:
        out += '<div class="nltips">' + "".join(f'<span role="button">#{t}<span>{n}</span></span>' for t, n in tips) + "</div>"
    return out + "</div>"


LISBON = ("Lisbon trip, May", "Today", "Three nights in Alfama with Maya. Flights are booked; the rest is below.", ["trip"])
LAUNCH = ("Spring launch checklist", "Mon", "Announcement draft, pricing page, press list, support macros.", ["launch"])
BIOLOGY = ("Biology: chapter 5", "Yesterday", "Cell respiration: glycolysis, the Krebs cycle and the electron transport chain.", ["study"])
EXAM = ("Exam study plan", "3 Nov", "Week 1: chapters 1 to 3. Week 2: past papers and the weak spots.", ["study"])
PRIYA = ("Meeting with Priya", "2 Nov", "Review the onboarding flow. She sends her notes by Friday.", ["launch"])
READING = ("Reading list", "30 Oct", "Three books for the flight, one for after.", ["home"])
PASTEL = ("Pastel de nata", "28 Oct", "Recipe from Maya: 250 ml cream, 4 yolks, a very hot oven.", ["home"])
PACKING = ("Packing list", "3 Nov", "Passport, charger, the blue jacket, adapters.", ["trip"])
PASSPORT = ("Passport and insurance", "1 Nov", "", ["trip"])
PORTO = ("Porto day trip", "27 Oct", "Train from Santa Apolónia at 08:39, back by 21:00.", ["trip"])

PINNED = [note(*LISBON, cls="on"), note(*LAUNCH), note(*EXAM), note(*READING)]  # the 4 pinned in library-filters

# ---------------------------------------------------------------- layout-desktop
LIST = ('<div class="l nl">' + head("48") + '<div class="nlist2">'
        + group("Pinned", *PINNED)
        + group("Yesterday", note(*BIOLOGY))
        + group("November", note(*PRIYA))
        + group("October", note(*PASTEL)) + "</div></div>")
k, e = section("layout-desktop")
sec = s[k:e]
new, n = re.subn(r'<div class="l(?: nl)?"[^>]*>.*?(?=<div class="r ecol">)', lambda m: LIST, sec, count=1, flags=re.S)
assert n == 1, "layout-desktop list not found"
s = s[:k] + new + s[e:]

# ---------------------------------------------------------------- library-list-search
def pane(title, body):
    return f'<div><h3>{title}</h3><div class="app nlw"><div class="nl">{body}</div></div></div>'


def rows(*groups):
    return f'<div class="nlist2">{"".join(groups)}</div>'


PANES = [
    pane("Search by title or tag", head("4 of 48", "list") + rows(
        group("Pinned", note(*LAUNCH, q="list"), note(*READING, q="list")),
        group("November", note(*PACKING, q="list")),
        group("October", note("Hostel shortlist", "18 Oct", "Three in Alfama under 90 a night, two near the tram.", ["trip"], q="list")))),
    pane("Search by hashtag", head("6 of 48", "#tr", [("trip", 6)]) + rows(
        group("Pinned", note(*LISBON, cls="on", tq="tr")),
        group("November", note(*PACKING, tq="tr"), note(*PASSPORT, tq="tr", locked=True)),
        group("October", note(*PORTO, tq="tr"), count=3))),
    pane("Every tag", head("34 of 48", "#", COUNTS) + rows(
        group("Pinned", *PINNED),
        group("Yesterday", note(*BIOLOGY)))),
    pane("No match", head("0 of 48", "kyoto") +
         f'<div class="nl0"><h4>No matching notes</h4><span class="ghost">Clear search</span></div>'),
    pane("Sorted by title", head("48", sort="Title") + rows(
        group("Pinned", PINNED[2], PINNED[0], PINNED[3], PINNED[1]),
        group("Notes", note(*BIOLOGY), count=44))),
    pane("Row examples: hover, focus, no text, more tags", rows(
        group("Today", note("Coffee places", "Today", "Four near the office with good light.", ["home"], cls="hov", pin=True)),
        group("Yesterday", note("Team offsite", "Yesterday", "Two days in Sintra, twelve people.", ["trip", "launch", "home"], cls="foc", pin=True)),
        group("Previous 7 days", note("Untitled", "Fri"), note("Wifi and door codes", "Thu", "For the flat in Alfama.", ["admin"])))),
]
FRAME = (f'<section id="{SID}"><h2>{TITLE}</h2>'
         "<p>The list beside an open note. Search finds titles and tags, not note text; a # finds tags only. "
         "The bar takes the colour of the note’s first tag, and a tag without a colour stays grey. "
         "The header stays in place while the list scrolls. The last pane shows example rows, not the sample library.</p>"
         f'<div class="stage"><div class="gpns nlset">{"".join(PANES)}</div></div></section>')
k, e = section(SID)
if k >= 0:
    s = s[:k] + s[e:]
k, e = section("library-filters")
s = s[:e] + FRAME + s[e:]

# ---------------------------------------------------------------- sort icon, CSS, contents link
if 'id="i-sort"' not in s:
    a = '<symbol id="i-heading"'
    assert a in s
    s = s.replace(a, '<symbol id="i-sort" viewBox="0 0 24 24"><path d="M4 16l4 4 4-4M8 20V4M20 8l-4-4-4 4M16 4v16"/></symbol>' + a, 1)

CSS = """/* list-colour-tags */
.app.nlw{width:300px;height:580px;grid-template-rows:minmax(0,1fr);border-radius:12px}
.nlset{gap:28px 24px}
.split>.l.nl,.nl{--tag0:var(--t4);display:flex;flex-direction:column;gap:0;min-width:0;min-height:0;padding:0;background:var(--bg);overflow:hidden}
.nlh{flex:none;padding:10px 12px;background:var(--bg);border-bottom:1px solid var(--line)}
.nlb{display:flex;align-items:center;gap:4px;min-height:32px}
.nlb h3,.app .nlb h3{margin:0;font-size:17px;font-weight:500;letter-spacing:-.015em;color:var(--t1)}
.nlb .sub{margin:0 auto 0 6px;color:var(--t3);font-size:12px}
.nlb .icb{color:var(--t2)}.nlb .icb.on{color:var(--t1)}
.nlf{display:flex;align-items:center;gap:8px;height:34px;margin-top:8px;padding:0 10px;border-radius:9px;background:var(--main);border:1px solid var(--t2);box-shadow:0 0 0 3px var(--sel);color:var(--t3)}
.nlf .v{color:var(--t1)}.nlf .caret{height:15px;margin-left:-6px}
.nltips{display:flex;flex-wrap:wrap;gap:5px;margin-top:10px}
.nltips>span{padding:3px 8px;border-radius:7px;background:var(--raise);color:var(--t2);font-size:12px}
.nltips>span>span{margin-left:5px;color:var(--t3)}
.nlist2{flex:1;min-height:0;overflow:hidden;padding:0 7px}
.nlg{display:flex;align-items:center;gap:8px;padding:16px 10px 6px}
.nlg h4{margin:0;font-size:13px;font-weight:600;color:var(--t1)}
.nlg span{color:var(--t3);font-size:12px}
.nlg::after{content:"";flex:1;height:1px;background:var(--line2)}
.nln{position:relative;display:flex;flex-direction:column;gap:1px;margin-bottom:2px;padding:9px 10px 9px 14px;border:1px solid transparent;border-radius:10px}
.nln::before{content:"";position:absolute;left:5px;top:12px;bottom:12px;width:3px;border-radius:3px;background:var(--tag,var(--tag0))}
.nln.hov{background:var(--raise)}
.nln.on{background:var(--main);border-color:var(--line2);box-shadow:0 2px 8px rgba(0,0,0,.14)}
.nln.foc{outline:2px solid var(--t1);outline-offset:-2px}
.nl1{display:flex;align-items:center;gap:8px;min-height:20px;color:var(--t3)}
.nl1 b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:13.5px;font-weight:500;color:var(--t1)}
.nl1 time{flex:none;font-size:12px}
.nl1 .icb{margin:-4px -4px -4px 0;color:var(--t2)}
.nls{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--t3);font-size:12.5px}
.nlts{display:flex;align-items:center;gap:5px;margin-top:6px;min-width:0}
.nlt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;height:24px;padding:0 9px;border-radius:12px;background:color-mix(in srgb,var(--tag) 16%,transparent);color:var(--t1);font-size:12px;line-height:24px}
.nlt:not([style]){background:var(--sel)}
.nlm{color:var(--t3);font-size:12px}
.nl0{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding-bottom:40px}
.nl0 h4{margin:0;font-size:14px;font-weight:500;color:var(--t1)}
.nl mark.hl{padding:0}
/* end list-colour-tags */
"""
s = re.sub(r"/\* list-colour-tags \*/.*?/\* end list-colour-tags \*/\n", "", s, count=1, flags=re.S)
i = s.rfind("</style>", 0, s.find("<section"))  # the page styles, not a frame's own block
assert i > 0
s = s[:i] + CSS + s[i:]

s = s.replace(f'<a href="#{SID}">{TITLE}</a>', "")
m = re.search(r'<a href="#library-filters">[^<]*</a>', s)
assert m
s = s[:m.end()] + f'<a href="#{SID}">{TITLE}</a>' + s[m.end():]

open(PATH, "w", encoding="utf-8").write(s)
print("ok", len(s))
