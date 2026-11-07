from kit import *

OUT = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/notes.html"

EXTRA = """
.ws{display:grid;grid-template-columns:minmax(0,1fr) auto;flex:1;min-height:0;position:relative}
.rel{position:relative;flex:1;display:flex;flex-direction:column;min-height:0}
.nlist{padding:4px 18px 20px;display:flex;flex-direction:column;gap:2px}
.nrow{display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:1px 12px;align-items:center;padding:9px 12px;border-radius:10px}
.nrow.on{background:var(--sel)}
.nrow b{font-weight:500;color:var(--t1);font-size:13.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;grid-column:2}
.nrow .sn{grid-column:2;color:var(--t3);font-size:12.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nrow .rt{grid-row:1 / span 2;grid-column:3;display:flex;align-items:center;gap:12px;color:var(--t3);font-size:12px}
.nrow .lead{grid-row:1 / span 2;grid-column:1;color:var(--t3);display:grid;place-items:center}
.nrow.mute b{color:var(--t3)}
.ngrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;padding:6px 28px 24px}
.ncard{background:var(--raise);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:8px;min-height:150px}
.ncard.on{box-shadow:inset 0 0 0 1.5px var(--t1)}
.ncard b{font-weight:500;color:var(--t1);font-size:14px}
.ncard p{margin:0;color:var(--t3);font-size:12.5px;line-height:1.5;overflow:hidden;max-height:4.6em}
.ncard .ft{margin-top:auto;display:flex;gap:10px;align-items:center;color:var(--t4);font-size:11.5px}
mark.hl{background:var(--sel);color:var(--t1);border-radius:3px;padding:0 2px;box-shadow:inset 0 -2px 0 var(--t3)}
.sug{border-radius:12px;box-shadow:0 0 0 1px var(--line);padding:12px 14px;display:grid;grid-template-columns:22px minmax(0,1fr) auto;gap:12px;background:var(--main);align-items:start}
.sug.on{box-shadow:inset 0 0 0 1.5px var(--t1)}
.sug.skip{opacity:.55}
.sug .q{color:var(--t1);font-weight:500}
.sug .a{color:var(--t2);margin-top:2px}
.sug .acts{display:flex;gap:6px}
.vrow{display:flex;gap:10px;align-items:flex-start;padding:10px 6px;border-top:1px solid var(--line);border-radius:0}
.vrow.on{background:var(--sel);border-radius:8px}
.vrow b{font-weight:500;color:var(--t1)}
.vrow small{display:block;color:var(--t3);font-size:12px}
.habit{display:inline-flex;align-items:center;gap:9px;height:36px;padding:0 13px;border-radius:10px;background:var(--raise);color:var(--t2)}
.habit.done{color:var(--t1)}
.habit small{color:var(--t4);font-size:11.5px}
.heat.lg{grid-template-columns:repeat(7,30px);gap:5px}
.heat.lg i{width:30px;height:30px;border-radius:7px;display:grid;place-items:center;font-style:normal;font-size:11px;color:var(--t3)}
.heat.lg i.l1{color:var(--t1)}.heat.lg i.l2,.heat.lg i.l3{color:var(--btnt)}
.heat.lg i.fut{background:transparent;color:var(--t4);box-shadow:inset 0 0 0 1px var(--line)}
.heat.lg i.today{box-shadow:0 0 0 2px var(--main),0 0 0 3.5px var(--t1)}
.hdays{display:grid;grid-template-columns:repeat(7,30px);gap:5px;font-size:10.5px;color:var(--t4);text-align:center}
.kbd{background:var(--raise);padding:8px 4px 26px;display:flex;flex-direction:column;gap:9px;margin:0 -16px}
.kbd div{display:flex;gap:5px;justify-content:center}
.kbd i{display:block;width:30px;height:38px;border-radius:6px;background:var(--main);box-shadow:0 1px 0 var(--line2)}
.kbd i.w{width:48px}.kbd i.sp{width:170px}
.ktool{display:flex;gap:2px;padding:6px 10px;border-top:1px solid var(--line);background:var(--main);margin:0 -16px;align-items:center}
.ktool .icb{width:36px;height:34px}
.dgrid{display:grid;height:100%}
.dgrid>.scrim{position:relative;inset:auto}
.dgrid>.scrim+.scrim{border-left:1px solid var(--line)}
.ccell{background:var(--raise);border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:8px;min-height:158px;justify-content:center;font-size:12.5px}
.ccell b{font-weight:500;color:var(--t1);font-size:13.5px}
.ccell.err{box-shadow:inset 0 0 0 1px var(--red-bg);background:var(--red-bg)}
.lockc{margin:auto;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;max-width:300px}
.lockc b{font-weight:500;font-size:16px;color:var(--t1)}
.lockc p{margin:0;color:var(--t3)}
.art{height:11px;border-radius:5px;background:var(--raise)}
.drawer2{position:absolute;left:0;top:0;bottom:0;width:240px;background:var(--bg);z-index:5;box-shadow:0 10px 30px rgba(0,0,0,.2),0 0 0 1px var(--line2)}
.cap{font-size:11.5px;color:var(--t4)}
@media (max-width:640px){.ngrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""

# ---------- shared bits ----------
def ib(icon, label, on=False):
    return f'<span class="icb{" on" if on else ""}" role="button" aria-label="{label}">{ic(icon)}</span>'

def av(init, colour):
    return f'<span class="avatar" style="background:{colour}">{init}</span>'

TRIP = ("trip", "#3b82f6"); STUDY = ("study", "#16a34a"); LAUNCH = ("launch", "#f97316"); HOME = ("home", "#a855f7")

SAVED = f'<span class="status">{ic("check2")}Saved</span>'
SAVING = '<span class="status"><i class="spin"></i>Saving</span>'
OFFSV = f'<span class="status">{ic("cloudoff")}Saved on this device</span>'
FAILSV = f'<span class="fail">{ic("alert")}Couldn’t save</span>'

SY_OK = status("Synced", "ok")
SY_ING = status("Syncing", "info")
SY_OFF = status("Offline · 3 changes waiting", "neutral")
SY_ERR = status("Couldn’t sync", "err")
SY_LOCAL = status("Local", "neutral")

def sb(on="all", sync=SY_OK, st_extra=""):
    items = [
        dict(label="All notes", icon="note", on=on == "all", n=48),
        dict(label="Journal", icon="sun", on=on == "today"),
        dict(label="Study", icon="cards", on=on == "study", n="12 due"),
        dict(label="Clips", icon="clip", on=on == "clips", n=7),
        '<div class="grp">Tags</div>',
        dict(label="trip", sw=TRIP[1], on=on == "tags", n=6),
        dict(label="study", sw=STUDY[1], n=14),
        dict(label="launch", sw=LAUNCH[1], n=9),
        dict(label="home", sw=HOME[1], n=5),
        '<div class="grp"></div>',
        dict(label="Trash", icon="trash", on=on == "trash", n=3),
    ]
    head = f'<div class="nav" style="margin-bottom:4px">{av("SA", "#3b82f6")}<span>Sam</span><span class="n">{ib("plus","New note")}</span></div>'
    bottom = f'<div style="display:flex;flex-direction:column;gap:6px"><div style="padding:0 8px">{sync}</div>{nav("Settings", "gear", on=on == "settings")}</div>'
    return side(items, search="Search notes", bottom=bottom, head=head)

def ehdr(state=SAVED, crumb="Lisbon trip, May", extra=""):
    return (f'<div class="hdr"><span class="hm">{ic("note")}All notes<span class="t4">/</span><span style="color:var(--t1)">{crumb}</span></span>'
            f'<span style="margin-left:auto;display:flex;align-items:center;gap:6px">{state}{extra}'
            f'{ib("link","Links and backlinks")}{ib("clock","Version history")}{ib("share","Share")}{ib("more","Note menu")}</span></div>')

def chip(icon, text, sub="", muted=False):
    s = f'<span class="t4">{sub}</span>' if sub else ""
    st = ' style="color:var(--t4)"' if muted else ""
    return f'<span class="lchip"{st}>{ic(icon)}{text}{s}</span>'

TASKC = chip("calcheck", "Book hostel in Alfama", "Fri")
EVTC = chip("cal", "Dinner with Priya", "Sat 18:30")

def note_ed(extra_mid="", caret_line="", short=False):
    out = f"""<div class="ed">
<h4>Lisbon trip, May</h4>
<div class="meta"><span class="pv"><span class="sw" style="background:{TRIP[1]}"></span>trip</span><span>·</span><span>Edited today, 09:41</span></div>
<p>Three nights in Alfama with Maya. Flights are booked; the rest is below.</p>
<h5>Before we go</h5>
<div class="todo"><span class="check done"></span><span class="t3">Book flights</span></div>
<div class="todo"><span class="check"></span><span>Book a hostel in Alfama</span>{TASKC}</div>
<div class="todo"><span class="check"></span><span>Download offline maps</span></div>
<h5>Plan</h5>
<ul><li>Day 1: Alfama, then the viewpoint at Senhora do Monte</li><li>Day 2: Belém by tram, pastéis de nata</li><li>Day 3: LX Factory, then the airport at 17:10</li></ul>
<p>{EVTC}{caret_line}</p>
{extra_mid}
</div>"""
    if short:
        a = out.index("<h5>Plan</h5>"); b = out.index("</ul>") + 5
        out = out[:a] + out[b:]
    return out

def editor_win(ed, panel="", overlay="", state=SAVED, sync=SY_OK, on="all", style="", url=None, crumb="Lisbon trip, May", hx=""):
    body = f'<div class="ws"><div class="ecol" style="min-width:0">{ehdr(state, crumb, hx)}<div class="scroll">{ed}</div></div>{panel}{overlay}</div>'
    return win(crumb, body, app="Orbyn Notes", sidebar=sb(on, sync), url=url, style=style)

def panel(title, inner, w=360):
    return (f'<aside class="panel" style="width:{w}px" aria-label="{title}"><div class="ptabs"><b style="font-weight:500;color:var(--t1);padding:0 4px">{title}</b>'
            f'<span class="end">{ib("x","Close panel")}</span></div><div class="pbody" style="padding:0 14px;gap:2px">{inner}</div></aside>')

def nrow(title, snip, tag=None, date="", on=False, lead="note", extra="", cls=""):
    tg = f'<span class="pv"><span class="sw" style="background:{tag[1]}"></span>{tag[0]}</span>' if tag else ""
    return (f'<div class="nrow{" on" if on else ""} {cls}"><span class="lead">{ic(lead)}</span><b>{title}</b><span class="sn">{snip}</span>'
            f'<span class="rt">{extra}{tg}<span>{date}</span></span></div>')

NOTES = [
    ("Lisbon trip, May", "Three nights in Alfama with Maya. Flights are booked; the rest is below.", TRIP, "Today", "pin"),
    ("Biology: chapter 5", "Cell respiration: glycolysis, the Krebs cycle and the electron transport chain.", STUDY, "Yesterday", "note"),
    ("Spring launch checklist", "Announcement draft, pricing page, press list, support macros.", LAUNCH, "Mon", "pin"),
    ("Exam study plan", "Week 1: chapters 1 to 3. Week 2: past papers and the weak spots.", STUDY, "3 Nov", "note"),
    ("Meeting with Priya", "Review the onboarding flow. She sends her notes by Friday.", LAUNCH, "2 Nov", "note"),
    ("Reading list", "Three books for the flight, one for after.", HOME, "30 Oct", "note"),
    ("Pastel de nata", "Recipe from Maya: 250 ml cream, 4 yolks, a very hot oven.", HOME, "28 Oct", "note"),
]

def view_acts(sel="List"):
    seg = "".join(f'<span class="{"on" if x == sel else ""}">{x}</span>' for x in ("List", "Grid"))
    return f'<span class="segx" role="group" aria-label="View">{seg}</span><span class="sel">Edited{ic("down")}</span>{btn("New note", "plus")}'

def pills(items, on=0):
    return '<div class="filters">' + "".join(f'<span class="pill{" on" if i == on else ""}">{t}</span>' for i, t in enumerate(items)) + '</div>'

def lib_win(inner, on="all", title="All notes", sub="48 notes", acts=None, sync=SY_OK, style="", url=None, plls=None, h=None):
    body = ph(title, sub, acts if acts is not None else view_acts()) + (pills(plls) if plls else "") + inner
    return win(title, body, app="Orbyn Notes", sidebar=sb(on, sync), style=style, url=url)

def dlgrid(*dlgs, h=480):
    n = len(dlgs)
    cells = "".join(f'<div class="scrim">{d}</div>' for d in dlgs)
    return f'<div class="app" style="height:{h}px;grid-template-rows:minmax(0,1fr)"><div class="dgrid" style="grid-template-columns:repeat({n},minmax(0,1fr))">{cells}</div></div>'

def blk(title, spec, inner):
    return f'<div class="cmp"><h5>{title}</h5><div class="spec">{spec}</div><div class="r">{inner}</div></div>'

def pbody_scroll(inner):
    return f'<div class="scroll">{inner}</div>'

# ============ 1. Getting started ============
def stepbox(n, title, sub, right="", on=False, done=False):
    lead = ic("check2") if done else f'<span class="num">{n}</span>'
    return (f'<div class="choice{" on" if on else ""}"><span style="width:18px;display:grid;place-items:center;margin-top:2px;color:var(--t2)">{lead}</span>'
            f'<div style="flex:1;min-width:0"><b>{title}</b><small>{sub}</small></div><div style="display:flex;gap:6px;align-items:center">{right}</div></div>')

first_run = win("Welcome", f"""<div style="flex:1;display:flex;align-items:center;justify-content:center;background:var(--main)">
<div style="width:540px;display:flex;flex-direction:column;gap:18px">
<div><span class="cap">Step 2 of 3</span><h4 style="margin:4px 0 0;font-size:24px;font-weight:500;letter-spacing:-.02em;color:var(--t1)">Set up Orbyn Notes</h4><p class="t3" style="margin:6px 0 0">Every step is optional. You can come back to each one in Settings.</p></div>
<div class="prog" aria-label="Step 2 of 3"><i style="width:55%"></i></div>
{stepbox(1, "Signed in as Sam", "sam@example.com · one Orbyn account for all your apps", status("Done", "ok"), done=True)}
{stepbox(2, "Bring in your notes", "From Markdown files or Apple Notes. Your originals stay where they are.", ghost("Skip") + btn("Import notes"), on=True)}
{stepbox(3, "Sync your devices", "Notes stay on this device on the Free plan. Sync is part of Plus.", ghost("Skip"))}
</div></div>""", app="Orbyn Notes")

empty_lib = lib_win(f"""<div class="empty"><span class="icb fill" style="width:40px;height:40px;border-radius:12px">{ic("note", sm=False)}</span>
<h4>No notes yet</h4><p>Write your first note, or bring in what you already have. Notes are encrypted on this device.</p>
<div style="display:flex;gap:6px">{btn("New note", "plus")}{ghost("Import notes", "download")}</div></div>""",
    sub="0 notes", sync=SY_LOCAL)

imp_a = f'<div class="dlg" style="width:340px"><h4>Import notes</h4>' \
        f'<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>Markdown files</b><small>Choose files or a folder. Folders become tags.</small></div></div>' \
        f'<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>Apple Notes</b><small>Reads the Notes library on this Mac. Locked notes are skipped.</small></div></div>' \
        f'<div class="acts">{ghost("Cancel")}{btn("Choose files")}</div></div>'
imp_b = f'<div class="dlg" style="width:340px"><h4>Importing from Apple Notes</h4><div>{status("Importing", "info")}</div>' \
        f'<div class="prog blue"><i style="width:60%"></i></div><p>128 of 214 notes. Pictures and attachments are copied and encrypted on this device.</p>' \
        f'<div class="acts">{ghost("Cancel import")}{ghost("Keep working")}</div></div>'
imp_c = f'<div class="dlg" style="width:340px"><h4>Imported 212 notes</h4><div>{status("Done", "ok")}</div>' \
        f'<div>{kv("Notes", "212")}{kv("Attachments", "38")}{kv("Tags made from folders", "6")}{kv("Skipped", "2")}</div>' \
        f'<p>2 locked notes in Apple Notes were skipped. Unlock them there, then import again.</p>' \
        f'<div class="acts">{ghost("Show skipped")}{btn("Open library")}</div></div>'
import_s = dlgrid(imp_a, imp_b, imp_c, h=440)

# ============ 2. Library ============
list_rows = "".join(nrow(t, s, g, d, on=(i == 0), lead=l, extra=(chip("calcheck", "1 task") if i == 0 else "")) for i, (t, s, g, d, l) in enumerate(NOTES))
library_list = lib_win(f'<div class="nlist">{list_rows}</div>', plls=["All", "Pinned", "Linked to Planner", "Locked"])

def ncard(t, s, g, d, on=False):
    return (f'<div class="ncard{" on" if on else ""}"><b>{t}</b><p>{s}</p><div class="ft"><span class="pv"><span class="sw" style="background:{g[1]}"></span>{g[0]}</span><span>{d}</span></div></div>')
library_grid = lib_win('<div class="ngrid">' + "".join(ncard(t, s, g, d, i == 0) for i, (t, s, g, d, l) in enumerate(NOTES[:6])) + '</div>',
                       acts=view_acts("Grid"), plls=["All", "Pinned", "Linked to Planner", "Locked"])

def res(icon, title, snip, k=""):
    kk = f'<span class="k t4">{k}</span>' if k else ""
    return f'<div class="noteli"><b>{ic(icon)}&nbsp;{title}</b><small>{snip}</small></div>'

search_res = lib_win(f"""<div class="pad" style="gap:8px">
{field(value="lisbon", icon="search", state="focus")}
<div style="display:flex;gap:6px;padding:4px 0"><span class="pill on">All 6</span><span class="pill">Notes 2</span><span class="pill">Clips 2</span><span class="pill">Cards 2</span></div>
<div class="bh"><b>Notes</b><span>2</span></div>
{res("note", "<mark class='hl'>Lisbon</mark> trip, May", "Three nights in Alfama with Maya. Flights are booked…")}
{res("note", "Spring launch checklist", "…offsite plan is in <mark class='hl'>Lisbon</mark> trip, May. Announcement draft…")}
<div class="bh"><b>Clips</b><span>2</span></div>
{res("clip", "<mark class='hl'>Lisbon</mark> in three days: a slow itinerary", "wanderjournal.example · 12 min read")}
{res("clip", "Where to eat in Alfama", "tastingnotes.example · 6 min read")}
<div class="bh"><b>Cards</b><span>2</span></div>
{res("cards", "Which neighbourhood is the oldest in <mark class='hl'>Lisbon</mark>?", "Deck: Portuguese basics · Answer: Alfama")}
{res("cards", "Tram 28 runs between which two areas?", "Deck: Portuguese basics")}
</div>""", title="Search", sub="6 results for “lisbon”", acts=ghost("Clear search", "x"))

search_none = lib_win(f"""<div class="pad" style="gap:8px">{field(value="lisbon hostel prices", icon="search", state="focus")}
<div style="display:flex;gap:6px;padding:4px 0"><span class="pill on">All 0</span><span class="pill">Notes 0</span><span class="pill">Clips 0</span><span class="pill">Cards 0</span></div></div>
<div class="empty"><h4>No results for “lisbon hostel prices”</h4><p>Nothing in your notes, clips or cards. Try fewer words.</p>{ghost("Clear search")}</div>""",
    title="Search", sub="0 results", acts="")

tag_rows = "".join(
    f'<div class="tr" style="grid-template-columns:minmax(0,1fr) 90px 120px 36px"><span class="pv"><span class="sw" style="background:{c}"></span>{n}</span><span class="t3">{k} notes</span><span class="t3">{d}</span>{ib("more", "Tag menu for " + n)}</div>'
    for n, c, k, d in [("trip", TRIP[1], 6, "Edited today"), ("study", STUDY[1], 14, "Edited yesterday"), ("launch", LAUNCH[1], 9, "Edited Mon"), ("home", HOME[1], 5, "Edited 30 Oct")])
tags_menu = f'<div class="menu" style="right:76px;top:104px;width:210px"><div class="mi on">{ic("edit")}Rename</div><div class="mi">{ic("hash")}Change colour</div><div class="mi">{ic("layers")}Merge into…</div><div class="msep"></div><div class="mi red">{ic("trash")}Delete tag</div></div>'
tags_pg = win("Tags", ph("Tags", "4 tags", btn("New tag", "plus")) + f'<div class="pad"><div class="tbl"><div class="tr h" style="grid-template-columns:minmax(0,1fr) 90px 120px 36px"><span>Name</span><span>Notes</span><span>Last used</span><span></span></div>{tag_rows}</div>'
              f'<p class="t3" style="margin:6px 0 0">Deleting a tag removes it from its notes. The notes stay.</p></div>' + tags_menu,
              app="Orbyn Notes", sidebar=sb("tags"))

trash_rows = "".join(nrow(t, s, g, d, lead="trash", cls="mute", extra=f'<span class="t4">Deletes in {k} days</span>' + ghost("Restore", kind="ghost sm"))
                     for t, s, g, d, k in [("Old packing list", "Passport, charger, the blue jacket.", HOME, "Deleted 3 days ago", 27),
                                           ("Draft: launch email v1", "Subject line options and a first paragraph.", LAUNCH, "Deleted 9 days ago", 21),
                                           ("Untitled", "Empty note", None, "Deleted 20 days ago", 10)])
trash_pg = lib_win(f'<div class="pad" style="padding-bottom:0"><div class="banner">{ic("info")}Notes stay in Trash for 30 days, then they are deleted for good.</div></div><div class="nlist">{trash_rows}</div>'
                   '<div class="toast"><span>' + ic("check2") + 'Restored “Old packing list”</span><div class="ta">' + ghost("Undo", kind="ghost sm") + '</div></div>',
                   on="trash", title="Trash", sub="3 notes", acts=ghost("Empty Trash", "trash"))

# ============ 3. Editor ============
editor_main = editor_win(note_ed())

slash_items = [("calcheck", "Task from Planner", "Link"), ("cal", "Event from Planner", "Link"), ("note", "Another note", "Link")]
slash_menu = ('<div style="position:relative;height:0"><div class="slash" style="top:4px;left:0" role="listbox" aria-label="Insert">'
              '<div class="mh2">Link to</div>'
              + "".join(f'<div class="mi{" on" if i == 0 else ""}" role="option">{ic(i_)}{t}<span class="k">{k}</span></div>' for i, (i_, t, k) in enumerate(slash_items))
              + '<div class="msep"></div><div class="mh2">Also matching “/lin”</div>'
              f'<div class="mi">{ic("link")}Web link</div><div class="mi">{ic("list")}Bulleted list</div></div></div>')
slash_ed = editor_win(note_ed(extra_mid=slash_menu, caret_line="", short=True), state=SAVING, style="height:760px").replace(
    "<p><span class=\"lchip\">", "<p><span class=\"lchip\">", 1)
slash_ed = slash_ed.replace('<h5>Plan</h5>', '<h5>Plan</h5>', 1)
# the typed slash line goes in a paragraph before the menu
slash_ed = slash_ed.replace(slash_menu, '<p>/lin<span class="caret"></span></p>' + slash_menu)

picker = ('<div style="position:relative;height:0"><div class="slash" style="top:4px;left:0;width:400px" role="dialog" aria-label="Link picker">'
          f'<div class="field" style="border:0;background:var(--raise);height:34px;margin-bottom:4px">{ic("search")}<span style="margin-left:8px;color:var(--t1)">lis</span><span class="caret"></span></div>'
          f'<div class="mh2">Tasks · Planner</div><div class="mi on">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div><div class="mi">{ic("calcheck")}List places to eat<span class="k">No date</span></div>'
          f'<div class="mh2">Events · Planner</div><div class="mi">{ic("cal")}Flight to Lisbon<span class="k">Mon 5 May</span></div>'
          f'<div class="mh2">Notes</div><div class="mi">{ic("note")}Lisbon trip, May<span class="k">This note</span></div><div class="mi">{ic("note")}Packing list<span class="k">Edited 3 Nov</span></div>'
          f'<div class="msep"></div><div class="mh2">↑ ↓ to move · ⏎ to link · Esc to close</div></div></div>')
link_picker = editor_win(note_ed(extra_mid=picker, short=True).replace('<p>' + EVTC + '</p>', '<p>' + EVTC + '</p><p>Booked through the Alfama place, see <span class="t4">[[lis</span></p>', 1), state=SAVING)

backs = (f'<div class="bh"><b>Linked from</b><span>2 notes</span></div>'
         f'<div class="noteli on"><b>{ic("note")}&nbsp;Spring launch checklist</b><small>…offsite plan is in Lisbon trip, May. Announcement draft…</small></div>'
         f'<div class="noteli"><b>{ic("note")}&nbsp;Weekly plan</b><small>Mon: confirm hostel for Lisbon trip, May.</small></div>'
         f'<div class="bh"><b>Links in this note</b><span>3</span></div>'
         f'<div style="display:flex;flex-direction:column;gap:6px;padding:0 4px">{TASKC}{EVTC}{chip("note", "Packing list")}</div>'
         f'<div class="bh"><b>Linked from Planner</b><span>1 task</span></div><div class="noteli"><b>{ic("calcheck")}&nbsp;Book hostel in Alfama</b><small>Due Fri · Planner</small></div>')
backlinks = editor_win(note_ed(), panel=panel("Linked from", backs))

note_menu_html = (f'<div class="menu" style="right:16px;top:50px;width:230px"><div class="mi on">{ic("edit")}Rename<kbd>F2</kbd></div><div class="mi">{ic("copy")}Duplicate<kbd>⌘D</kbd></div><div class="mi">{ic("link")}Copy link to note</div><div class="mi">{ic("pin")}Pin to top</div>'
                  f'<div class="msep"></div><div class="mi">{ic("lock")}Lock note</div><div class="mi">{ic("share")}Share…</div><div class="mi">{ic("clock")}Version history</div><div class="mi">{ic("download")}Export{ic("right")}</div>'
                  f'<div class="msep"></div><div class="mi red">{ic("trash")}Move to Trash<kbd>⌫</kbd></div></div>'
                  f'<div class="menu" style="right:254px;top:228px;width:190px"><div class="mi on">{ic("text")}Markdown</div><div class="mi">{ic("doc")}PDF</div></div>')
note_menu = editor_win(note_ed(), overlay=note_menu_html)

hist_inner = "".join(
    f'<div class="vrow{" on" if on else ""}"><span class="num" style="margin-top:3px">{n}</span><div><b>{t}</b><small>{d}</small></div></div>'
    for n, t, d, on in [("", "Now", "This Mac · current", False), ("", "Today, 08:55", "Sam’s iPhone · added 2 to-dos", False), ("", "Yesterday, 21:10", "This Mac · removed a paragraph", True), ("", "Mon 3 Nov, 18:02", "This Mac · first draft", False)])
hist_body = (f'<div class="banner" style="margin:10px 28px 0">{ic("clock")}Viewing Yesterday, 21:10. Restoring keeps the current version in history.'
             f'<div class="end">{ghost("Back to current", kind="ghost sm")}{btn("Restore this version", kind="btn sm")}</div></div>')
hist_ed = note_ed().replace("<p>Three nights in Alfama with Maya. Flights are booked; the rest is below.</p>", "<p>Three nights in Alfama with Maya.</p>").replace(TASKC, "")
history = editor_win(hist_body + hist_ed, panel=panel("Version history", hist_inner + f'<p class="cap" style="padding:10px 6px">Versions are kept for 30 days on Free and a year on Plus.</p>'), state=SAVED)

def savecard(title, state_html, text, action="", err=False):
    return (f'<div class="ccell{" err" if err else ""}" style="justify-content:flex-start;gap:12px"><div class="cap">{title}</div>'
            f'<div style="display:flex;align-items:center;height:28px">{state_html}</div><span class="t2">{text}</span>{action}</div>')
save_states = bare(f"""<div class="sgrid" style="grid-template-columns:repeat(4,minmax(0,1fr))">
{savecard("Saved", SAVED, "Changes are encrypted and stored on this device.")}
{savecard("Saving", SAVING, "Shown only while a change is being written. Under a second, it is skipped.")}
{savecard("Offline", OFFSV, "You’re offline. 3 changes sync when you’re back.", ghost("See changes", kind="ghost sm"))}
{savecard("Couldn’t save", FAILSV, "The disk is full. Your last edit is still on screen.", ghost("Try again", kind="ghost sm"), err=True)}
</div>
<div class="banner err">{ic("alert", style="color:var(--red)")}Couldn’t save “Lisbon trip, May”. The disk is full, so the last 2 edits are only in this window. Free some space, then try again.<div class="end">{ghost("Copy text", kind="ghost sm")}{btn("Try again", kind="btn sm")}</div></div>""")

conf_a = f'<div class="side2"><b style="font-weight:500;color:var(--t1)">This Mac</b><span class="cap">Edited 09:41 · offline</span><span>Book flights</span><span style="background:var(--sel);border-radius:4px;padding:0 4px">Book a hostel in Alfama, two beds</span><span>Download offline maps</span></div>'
conf_b = f'<div class="side2 after"><b style="font-weight:500;color:var(--t1)">Sam’s iPhone</b><span class="cap">Edited 09:38 · offline</span><span>Book flights</span><span style="background:var(--sel);border-radius:4px;padding:0 4px">Book a hostel in Alfama near the tram</span><span style="background:var(--sel);border-radius:4px;padding:0 4px">Pack the blue jacket</span></div>'
conf_body = (f'<div class="banner warn" style="margin:6px 22px 0"><span class="ask" style="all:unset;display:inline-flex;align-items:center;gap:7px;color:var(--amber);font-weight:500"><span class="dot amber"></span>Needs you</span>'
             f'Two devices edited this note while offline. Choose what to keep.</div>'
             f'<div class="pad" style="padding-top:14px"><div class="diff2">{conf_a}{conf_b}</div>'
             f'<p class="t3" style="margin:0">Keep both saves the iPhone version as a copy named “Lisbon trip, May (iPhone)”. Nothing is deleted.</p>'
             f'<div style="display:flex;gap:6px">{btn("Keep both")}{ghost("Use this Mac")}{ghost("Use iPhone")}</div></div>')
conflict = editor_win(conf_body, state=f'<span class="fail" style="color:var(--amber)">{ic("alert")}Conflict</span>', sync=SY_OK)

# ============ 4. Planner linking ============
pl_side = side([dict(label="Today", icon="home"), dict(label="Inbox", icon="inbox", n=4), dict(label="Tasks", icon="list", on=True), dict(label="Calendar", icon="cal")], search="Search Planner",
               head=f'<div class="nav" style="margin-bottom:4px">{av("SA", "#3b82f6")}<span>Sam</span></div>')
trows = "".join(f'<div class="trow" style="grid-template-columns:22px minmax(0,1fr) 110px 70px"><span class="check{" done" if d else ""}"></span><span class="tt">{t}</span><span class="tag"><span class="sw" style="background:{c}"></span>{p}</span><span class="due{" amber" if a else ""}">{du}</span></div>'
                for t, p, c, du, d, a in [("Book hostel in Alfama", "Trips", "#3b82f6", "Fri", False, True), ("Send launch announcement draft", "Spring launch", "#f97316", "Mon", False, False), ("Review Priya’s onboarding notes", "Spring launch", "#f97316", "Tue", False, False), ("Book flights", "Trips", "#3b82f6", "Done", True, False)])
task_panel = (f'<aside class="panel" style="width:380px" aria-label="Task"><div class="ptabs"><b style="font-weight:500;color:var(--t1);padding:0 4px">Task</b><span class="end">{ib("x","Close panel")}</span></div>'
              f'<div class="pbody" style="padding:0 14px;gap:10px"><div style="font-size:16px;color:var(--t1);font-weight:500">Book hostel in Alfama</div>'
              f'{kv("Due", "Friday 14 Nov")}{kv("Project", "Trips")}{kv("Repeat", "None")}'
              f'<div class="bh"><b>Notes</b><span>1 linked</span></div>'
              f'<div class="card" style="gap:4px"><div style="display:flex;align-items:center;gap:8px;color:var(--t1);font-weight:500">{ic("note")}Lisbon trip, May<span style="margin-left:auto">{ib("more","Note link menu")}</span></div><span class="t3">Three nights in Alfama with Maya. Flights are booked…</span><div style="display:flex;gap:6px;margin-top:6px">{ghost("Open in Notes", "right", kind="ghost sm")}{ghost("Unlink", kind="ghost sm")}</div></div>'
              f'<div>{ghost("Link a note", "plus")}</div><p class="cap" style="margin:0">Planner shows the note title only. The text opens in Orbyn Notes.</p></div></aside>')
planner_task = win("Tasks", ph("Tasks", "4 open", btn("New task", "plus")) + '<div class="ws" style="flex:1"><div class="pad" style="padding-top:8px">' + trows + '</div>' + task_panel + '</div>',
                   app="Orbyn Planner", sidebar=pl_side)

hover = (f'<div class="menu" style="left:300px;top:226px;width:300px;padding:12px;gap:8px"><div style="display:flex;gap:8px;align-items:center;color:var(--t1);font-weight:500">{ic("calcheck")}Book hostel in Alfama</div>'
         f'<span class="t3">Task in Planner · Due Friday 14 Nov · Trips</span><div style="display:flex;gap:6px">{ghost("Open in Planner", "right", kind="ghost sm")}{ghost("Unlink", kind="ghost sm")}</div></div>')
chip_states = (f'<div class="banner" style="margin:6px 22px 12px;flex-wrap:wrap;gap:16px"><span class="cap" style="width:100%">Chip states</span>{chip("calcheck", "Book hostel in Alfama", "Fri")}'
               f'{chip("calcheck", "Book flights", "Done")}{chip("cal", "Dinner with Priya", "Sat 18:30")}{chip("calcheck", "Task unavailable", "Deleted in Planner", muted=True)}{chip("cal", "Event unavailable", "Not shared", muted=True)}</div>')
planner_note = editor_win(chip_states + note_ed(), overlay=hover)

cs_a = (f'<div class="consent"><div class="pair"><span class="appi ap-no">{ic("note", sm=False)}</span><span class="t4">…</span><span class="appi ap-pl">{ic("calcheck", sm=False)}</span></div>'
        f'<div style="text-align:center"><b style="font-size:16px;font-weight:500;color:var(--t1)">Orbyn Planner isn’t installed</b><p class="t3" style="margin:6px 0 0">Install Planner to link notes to tasks and events. Notes works without it.</p></div>'
        f'<div style="display:flex;gap:6px;justify-content:center">{ghost("Not now")}{btn("Get Orbyn Planner")}</div></div>')
cs_b = (f'<div class="consent"><div class="pair"><span class="appi ap-no">{ic("note", sm=False)}</span><span class="t4">…</span><span class="appi ap-pl">{ic("calcheck", sm=False)}</span></div>'
        f'<div style="text-align:center">{status("Needs you", "warn")}<div style="margin-top:8px"><b style="font-size:16px;font-weight:500;color:var(--t1)">Allow Notes to use Planner</b></div></div>'
        f'<div><div class="scope2"><span>{ic("eye")}</span><div><b>See task and event titles and dates</b><small>So you can search them from a note.</small></div></div>'
        f'<div class="scope2"><span>{ic("link")}</span><div><b>Add a link on a task or event</b><small>The link points to your note. Planner never reads its text.</small></div></div></div>'
        f'<div style="display:flex;gap:6px;justify-content:center">{ghost("Not now")}{btn("Allow")}</div><p class="cap" style="margin:0;text-align:center">Change this later in Settings, Connected apps.</p></div>')
connect = bare(f'<div style="display:flex;gap:28px;flex-wrap:wrap;justify-content:center;background:var(--bg);padding:28px;border-radius:12px">{cs_a}{cs_b}</div>')

# ============ 5. Clip ============
def art_lines(n=8, w=None):
    ws = w or [100, 96, 100, 88, 100, 94, 70, 100]
    return "".join(f'<span class="art" style="width:{ws[i % len(ws)]}%"></span>' for i in range(n))

def webpage(extra="", h=1):
    return (f'<div class="site2" style="position:relative"><div style="padding:22px 40px;max-width:640px;display:flex;flex-direction:column;gap:12px">'
            f'<span class="cap">wanderjournal.example</span><b style="font-size:24px;font-weight:500;letter-spacing:-.02em;color:var(--t1)">Lisbon in three days: a slow itinerary</b>'
            f'<span class="t3">By Elena Costa · 12 min read</span>{art_lines(11)}</div>{extra}</div>')

ext_btn = f'<span class="icb on" role="button" aria-label="Orbyn Notes clipper">{ic("clip")}</span>'
popup = (f'<div class="launch" style="position:absolute;right:14px;top:6px;width:360px;z-index:5" role="dialog" aria-label="Clip to Notes">'
         f'<div class="lrow" style="border-top:0"><b style="font-weight:500;color:var(--t1)">Clip to Orbyn Notes</b><span style="margin-left:auto">{ib("x","Close")}</span></div>'
         f'<div class="lrow" style="align-items:flex-start;flex-direction:column;gap:2px"><b style="font-weight:500;color:var(--t1)">Lisbon in three days: a slow itinerary</b><span class="t3 mono">wanderjournal.example</span></div>'
         f'<div class="lrow"><span class="segx" role="group" aria-label="What to save"><span class="on">Page</span><span>Selection · 38 words</span></span></div>'
         f'<div class="lrow" style="flex-direction:column;align-items:stretch;gap:10px">'
         f'<div class="fld"><label>Folder</label><div class="inp">{ic("folder")}<span class="v">Trips</span><span style="margin-left:auto">{ic("down")}</span></div></div>'
         f'<div class="fld"><label>Tags</label><div class="inp"><span class="lchip">trip{ic("x")}</span><span class="lchip">read later{ic("x")}</span><span class="ph">Add a tag</span></div></div>'
         f'<div class="chk">{tgl(True)}Read later</div></div>'
         f'<div class="lrow">{ghost("Cancel")}<span style="margin-left:auto">{btn("Save to Notes")}</span></div></div>')
clip_popup = win("Lisbon in three days", webpage(popup), url="wanderjournal.example/lisbon-in-three-days", tb_right=ext_btn, style="height:600px")

saved_toast = f'<div class="toast"><span>{ic("check2")}Saved to Trips</span><div class="ta">{ghost("Open", kind="ghost sm")}{ghost("Undo", kind="ghost sm")}</div></div>'
clip_saved = win("Lisbon in three days", webpage() + saved_toast, url="wanderjournal.example/lisbon-in-three-days", tb_right=ext_btn, style="height:380px")

clips_data = [("Lisbon in three days: a slow itinerary", "wanderjournal.example · 12 min read", "Unread", "ok", "clip"),
              ("Spaced repetition for exams", "learnbetter.example · 9 min read", "Unread", "ok", "clip"),
              ("Launch week checklist for small teams", "makerhandbook.example · 7 min read", "40% read", "info", "clip"),
              ("Where to eat in Alfama", "tastingnotes.example · 6 min read", "Read", "neutral", "clip"),
              ("A guide to pricing pages", "pricinglab.example · 11 min read", "Couldn’t fetch", "err", "alert"),
              ("Tram 28, explained", "wanderjournal.example · Saved offline", "Waiting", "neutral", "cloudoff")]
clip_rows = "".join(nrow(t, s, None, "", on=(i == 0), lead=l, extra=(status(w, k, False) if w != "Unread" else '<span class="pillx">Unread</span>') + (ghost("Try again", kind="ghost sm") if w == "Couldn’t fetch" else ""))
                    for i, (t, s, w, k, l) in enumerate(clips_data))
read_later = lib_win(f'<div class="nlist">{clip_rows}</div>', on="clips", title="Clips", sub="7 unread", acts=ghost("Get the extension", "plug") + btn("Save a link", "plus"), plls=["Unread 7", "Read later", "Archived", "Highlights"])

reader_ed = f"""<div class="ed">
<div class="meta"><span>wanderjournal.example</span><span>·</span><span>Elena Costa</span><span>·</span><span>12 min read</span><span>·</span><span>Saved 7 Nov</span></div>
<h4>Lisbon in three days: a slow itinerary</h4>
<p>Start in Alfama before the tour groups arrive. <mark class="hl">The streets are steepest here, so go down, not up, and let the tram do the climbing.</mark></p>
<p>By midday, take the 15 to Belém. The pastry queue moves faster than it looks, and <mark class="hl">the custard tarts are best eaten warm, at the counter</mark>.</p>
<p>Save the evening for a miradouro. <mark class="hl">Sunset is around 20:40 in May, so book dinner for 21:00.</mark> Plan the last day around the airport, not the sights.</p>
<p class="t3">…</p></div>"""
hl_panel = panel("Highlights", f"""<div class="bh"><b>3 highlights</b><span>Add to a note</span></div>
<div class="noteli"><b style="font-weight:400;color:var(--t2)">“The streets are steepest here, so go down, not up…”</b><small>Paragraph 1</small></div>
<div class="noteli"><b style="font-weight:400;color:var(--t2)">“the custard tarts are best eaten warm, at the counter”</b><small>Paragraph 2</small></div>
<div class="noteli on"><b style="font-weight:400;color:var(--t2)">“Sunset is around 20:40 in May, so book dinner for 21:00.”</b><small>Paragraph 3 · Note: tell Maya</small></div>
<div style="padding:10px 4px;display:flex;gap:6px">{btn("Make a note", "note", kind="btn sm")}{ghost("Copy all", kind="ghost sm")}</div>""")
reader_hdr = f'<div class="hdr"><span class="hm">{ic("clip")}Clips<span class="t4">/</span><span style="color:var(--t1)">Lisbon in three days</span></span><span style="margin-left:auto;display:flex;gap:6px;align-items:center">{ib("text","Text size")}{ib("archive","Archive")}{ib("link","Open original page")}{ib("more","Clip menu")}</span></div>'
reader = win("Clips", f'<div class="ws"><div class="ecol">{reader_hdr}<div class="scroll">{reader_ed}</div></div>{hl_panel}</div>', app="Orbyn Notes", sidebar=sb("clips"))

pop_fail = (f'<div class="launch" style="width:340px"><div class="lrow" style="border-top:0"><b style="font-weight:500;color:var(--t1)">Clip to Orbyn Notes</b></div>'
            f'<div class="lrow" style="flex-direction:column;align-items:stretch;gap:10px"><div class="banner err" style="align-items:flex-start">{ic("alert", style="color:var(--red);margin-top:2px")}<span><b style="font-weight:500;color:var(--red)">Couldn’t save this page</b><br>The site blocked reading it. Save the link instead, or try again.</span></div></div>'
            f'<div class="lrow">{ghost("Try again")}<span style="margin-left:auto">{btn("Save link")}</span></div></div>')
pop_off = (f'<div class="launch" style="width:340px"><div class="lrow" style="border-top:0"><b style="font-weight:500;color:var(--t1)">Clip to Orbyn Notes</b></div>'
           f'<div class="lrow" style="flex-direction:column;align-items:stretch;gap:10px"><div class="banner">{ic("cloudoff")}<span>You’re offline. The page is kept in this browser and fetched when you’re back.</span></div>{status("Waiting", "neutral")}</div>'
           f'<div class="lrow">{ghost("Cancel")}<span style="margin-left:auto">{btn("Save for later")}</span></div></div>')
pop_dup = (f'<div class="launch" style="width:340px"><div class="lrow" style="border-top:0"><b style="font-weight:500;color:var(--t1)">Clip to Orbyn Notes</b></div>'
           f'<div class="lrow" style="flex-direction:column;align-items:stretch;gap:8px"><b style="font-weight:500;color:var(--t1)">Already saved</b><span class="t3">You saved this page on 5 Nov, in Trips.</span></div>'
           f'<div class="lrow">{ghost("Save again")}<span style="margin-left:auto">{btn("Open clip")}</span></div></div>')
clip_failed = bare(f'<div style="display:flex;gap:24px;flex-wrap:wrap;align-items:flex-start;background:var(--bg);padding:24px;border-radius:12px">{pop_fail}{pop_off}{pop_dup}</div>')

# ============ 6. Study ============
def trow_d(n, src, cards, due, last):
    return (f'<div class="tr" style="grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) 80px 90px 110px"><span style="color:var(--t1)">{n}</span><span class="t3">{src}</span><span class="t3">{cards}</span>'
            f'<span>{status(due + " due", "info", False) if due != "0" else status("Nothing due", "neutral", False)}</span><span class="t3">{last}</span></div>')
decks = win("Study", ph("Study", "12 cards due today", ghost("New deck", "plus") + btn("Study 12 cards", "play"))
            + '<div class="pad"><div class="grid3">'
              '<div class="stat"><small>Due today</small><b>12</b></div><div class="stat"><small>Reviewed this week</small><b>86</b></div><div class="stat"><small>Remembered</small><b>91%</b></div></div>'
              '<div class="tbl" style="margin-top:8px"><div class="tr h" style="grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) 80px 90px 110px"><span>Deck</span><span>Made from</span><span>Cards</span><span>Due</span><span>Last studied</span></div>'
            + trow_d("Biology: chapter 5", "Note · Biology: chapter 5", 24, "7", "Yesterday")
            + trow_d("Exam study plan", "Note · Exam study plan", 18, "5", "Today")
            + trow_d("Portuguese basics", "Note · Pastel de nata, Lisbon", 40, "0", "5 Nov")
            + trow_d("Spring launch FAQ", "Note · Spring launch checklist", 12, "0", "2 Nov") + '</div></div>',
            app="Orbyn Notes", sidebar=sb("study"))

sug_data = [("Which molecule carries electrons from the Krebs cycle to the electron transport chain?", "NADH and FADH2", "ok"),
            ("Where does glycolysis take place?", "In the cytoplasm", "ok"),
            ("How many net ATP does glycolysis make per glucose?", "2 ATP", "ok"),
            ("What is the final electron acceptor in aerobic respiration?", "Oxygen", "pend"),
            ("Krebs cycle location", "Mitochondrial matrix", "skip"),
            ("Why does fermentation regenerate NAD+?", "So glycolysis can continue without oxygen", "pend")]
def sugcard(q, a, k, edit=False):
    if k == "ok":
        lead, acts = f'<span class="check done" aria-label="Approved"></span>', f'{status("Approved", "ok", False)}{ghost("Edit", kind="ghost sm")}'
    elif k == "skip":
        lead, acts = '<span class="check" aria-label="Skipped"></span>', f'{status("Skipped", "planned", False)}{ghost("Undo", kind="ghost sm")}'
    else:
        lead, acts = '<span class="check" aria-label="Not reviewed"></span>', f'{ghost("Skip", kind="ghost sm")}{ghost("Edit", kind="ghost sm")}{btn("Approve", kind="btn sm")}'
    return f'<div class="sug{" skip" if k == "skip" else ""}"><span style="margin-top:2px">{lead}</span><div><div class="q">{q}</div><div class="a">{a}</div></div><div class="acts">{acts}</div></div>'
make_cards = win("Make cards", ph("Make cards from “Biology: chapter 5”", "6 suggested", ghost("Cancel"))
                 + f'<div class="pad"><div class="banner">{ic("info")}Nothing is saved until you approve it. Skipped suggestions are discarded.</div>'
                 + "".join(sugcard(*s) for s in sug_data)
                 + f'<div style="display:flex;align-items:center;gap:12px;padding-top:6px"><span class="t3">3 approved · 1 skipped · 2 left to review</span><span style="margin-left:auto">{btn("Save 3 cards")}</span></div></div>',
                 app="Orbyn Notes", sidebar=sb("study"))

def study_win(inner, crumb, w=570, h=540):
    return win(crumb, inner, app="Orbyn Notes", style=f"width:{w}px;height:{h}px")
sess_top = f'<div style="display:flex;align-items:center;gap:12px;padding:16px 24px"><div class="prog" style="flex:1" aria-label="Card 4 of 12"><i style="width:33%"></i></div><span class="t3">4 of 12</span>{ib("x","End session")}</div>'
front = study_win(sess_top + f'<div style="flex:1;display:grid;place-items:center;background:var(--main)"><div class="flash2" style="width:460px"><span class="cap">Biology: chapter 5</span><div class="q">Which molecule carries electrons from the Krebs cycle to the electron transport chain?</div><span style="margin-top:14px">{btn("Show answer", kind="btn lg")}</span><span class="cap">Space</span></div></div>', "Study · Biology: chapter 5")
back = study_win(sess_top + f'<div style="flex:1;display:grid;place-items:center;background:var(--main)"><div class="flash2" style="width:480px"><span class="cap">Biology: chapter 5</span><div class="t3" style="font-size:13px">Which molecule carries electrons from the Krebs cycle to the electron transport chain?</div><div style="height:1px;background:var(--line2);width:100%"></div><div class="a" style="font-size:18px;color:var(--t1)">NADH and FADH2</div>'
                 f'<div class="rate" style="margin-top:12px"><span>Again<small>1 min</small></span><span>Hard<small>6 min</small></span><span>Good<small>3 days</small></span><span>Easy<small>8 days</small></span></div><span class="cap">Press 1, 2, 3 or 4</span></div></div>', "Study · Biology: chapter 5")
session = f'<div style="display:flex;gap:24px;flex-wrap:wrap">{front}{back}</div>'

bars = "".join(f'<div style="display:grid;grid-template-columns:60px minmax(0,1fr) 24px;gap:10px;align-items:center"><span class="t3">{l}</span><div class="meter"><i style="width:{p}%"></i></div><span class="t3">{n}</span></div>' for l, p, n in [("Again", 8, 1), ("Hard", 17, 2), ("Good", 58, 7), ("Easy", 17, 2)])
done_win = study_win(f'<div style="flex:1;display:grid;place-items:center;background:var(--main)"><div style="width:400px;display:flex;flex-direction:column;gap:14px"><div>{status("Done", "ok")}</div><b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">12 cards reviewed in 6 minutes</b>'
                     f'<div style="display:flex;flex-direction:column;gap:8px">{bars}</div><div class="card"><span class="t3">Next review</span><span style="color:var(--t1)">Tomorrow, 09:00 · 5 cards</span></div><div style="display:flex;gap:6px">{btn("Done")}{ghost("Study ahead")}</div></div></div>', "Study · Biology: chapter 5")
none_win = study_win(f'<div class="empty" style="align-items:center;text-align:center;background:var(--main)"><span class="icb fill" style="width:40px;height:40px;border-radius:12px">{ic("cards", sm=False)}</span><h4>Nothing due</h4><p>You’re caught up. The next 5 cards are due tomorrow at 09:00.</p>{ghost("Make cards from a note")}</div>', "Study")
session_end = f'<div style="display:flex;gap:24px;flex-wrap:wrap">{done_win}{none_win}</div>'

# ============ 7. Journal ============
priv = f'<span class="status">{ic("lock")}Private · locked with Touch ID</span>'
habits = "".join(f'<span class="habit{" done" if d else ""}"><span class="check{" done" if d else ""}"></span>{n}<small>{s}</small></span>' for n, d, s in [("Read 20 minutes", True, "6 days"), ("Walk 30 minutes", True, "2 days"), ("Drink water", False, "0 days"), ("No phone before 9", True, "4 days")])
j_ed = f"""<div class="ed" style="max-width:640px">
<div class="meta"><span>Saturday, 7 November</span></div>
<h4>Today</h4>
<div class="banner" style="align-items:flex-start;line-height:1.5"><span class="t3">Prompt</span><span style="color:var(--t1)">What is one thing you want to remember from this week?</span><div class="end">{ghost("New prompt", kind="ghost sm")}</div></div>
<p>Maya finally agreed on Alfama. Priya’s feedback on onboarding was kinder than I feared. Slept badly, but the walk helped.<span class="caret"></span></p>
<div class="lbl" style="margin-top:8px">Habits · 3 of 4 done</div>
<div style="display:flex;flex-wrap:wrap;gap:8px" role="group" aria-label="Habits">{habits}</div></div>"""
def heat_cells(days, filled, today):
    out = []
    for d in range(1, days + 1):
        lv = filled.get(d)
        cls = ("l" + str(lv)) if lv is not None else ("fut" if d > today else "")
        if d == today:
            cls += " today"
        out.append(f'<i class="{cls.strip()}" aria-label="{d} November">{d}</i>')
    return "".join(out)
filled = {1: 2, 2: 3, 3: 1, 4: 3, 5: 2, 6: 3, 7: 3}
heat_month = ("<div class='hdays'>" + "".join(f"<span>{d}</span>" for d in "MTWTFSS") + "</div>"
              + '<div class="heat lg" role="img" aria-label="November habits: each day shows its date; darker means more habits done">' + "<i class='fut' style='visibility:hidden'></i>" * 6 + heat_cells(30, filled, 7) + "</div>")
legend = f'<div class="cap" style="padding:10px 0;display:flex;gap:8px;align-items:center">Habits done<span class="heat" style="grid-template-columns:repeat(4,14px)"><i></i><i class="l1"></i><i class="l2"></i><i class="l3"></i></span>0, 1 to 2, 3, 4</div>'
jp = panel("November", f'<div style="padding:4px 4px">{heat_month}{legend}{kv("Days written", "7")}{kv("Best week", "Mon 3 to Sun 9")}</div>', w=300)
journal_today = win("Journal", f'<div class="ws"><div class="ecol"><div class="hdr"><span class="hm">{ic("sun")}Journal<span class="t4">/</span><span style="color:var(--t1)">Saturday, 7 November</span></span><span style="margin-left:auto;display:flex;gap:8px;align-items:center">{priv}{SAVED}{ib("more","Journal menu")}</span></div><div class="scroll">{j_ed}</div></div>{jp}</div>', app="Orbyn Notes", sidebar=sb("today"))

past = [("Fri 6 Nov", "Slow morning. Finished chapter 5 and made the cards.", "4 of 4"), ("Thu 5 Nov", "Long call with Priya about the launch date.", "3 of 4"),
        ("Wed 4 Nov", "Rain all day. Read instead of walking.", "2 of 4"), ("Tue 3 Nov", "Started the study plan. Two chapters a night.", "3 of 4")]
past_rows = "".join(nrow(d, s, None, "", lead="sun", extra=f'<span>{h} habits</span>') for d, s, h in past)
journal_hist = win("Journal", ph("November", "7 days written", ghost("Previous month", "left") + ghost("Next month", "right"))
                   + f'<div class="cols" style="grid-template-columns:auto minmax(0,1fr);gap:40px"><div>{heat_month}{legend}</div><div><div class="bh"><b>Past entries</b><span>Private</span></div><div class="nlist" style="padding:0">{past_rows}</div></div></div>',
                   app="Orbyn Notes", sidebar=sb("today"))

# ============ 8. Sharing and protection ============
share_a = (f'<div class="dlg" style="width:420px"><h4>Share “Lisbon trip, May”</h4><div>{status("Link on", "ok")} <span class="t3">Expires 14 Nov</span></div>'
           f'{field("Read-only link", "notes.orbyn.dev/s/k7Q2mV#4xT9…", mono=True, hint="The key is after the #. Orbyn never receives it.")}'
           f'<div class="fld"><label>Expires</label><div class="inp"><span class="v">In 7 days</span><span style="margin-left:auto">{ic("down")}</span></div></div>'
           f'<p>Anyone with the link can read this note. They can’t edit it or see your other notes.</p>'
           f'<div class="acts">{ghost("Stop sharing")}{ghost("Copy link", "copy")}{btn("Done")}</div></div>')
share_b = (f'<div class="dlg" style="width:420px"><h4>Links are off</h4><div>{status("Advanced protection", "beta", False)}</div>'
           f'<p>Advanced protection keeps the keys on your devices only, so Orbyn can’t make a link that opens for someone else.</p>'
           f'<p>Export a copy and send it yourself.</p><div class="acts">{ghost("Close")}{btn("Export a copy", "download")}</div></div>')
share = dlgrid(share_a, share_b, h=470)

lock_dlg = (f'<div class="dlg" style="width:360px"><h4>Lock “Lisbon trip, May”</h4><div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>Touch ID or device passcode</b><small>Same as unlocking this Mac.</small></div></div>'
            f'<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>A separate passcode</b><small>If you forget it, Orbyn can’t unlock this note.</small></div></div><div class="acts">{ghost("Cancel")}{btn("Lock note")}</div></div>')
locked_note = win("Lisbon trip, May", f'<div class="lockc"><span class="icb fill" style="width:44px;height:44px;border-radius:14px">{ic("lock", sm=False)}</span><b>This note is locked</b><p>The text is hidden until you unlock it. Links from Planner show only the title.</p>{btn("Unlock with Touch ID")}<span class="link">Use passcode</span></div>', app="Orbyn Notes", sidebar=sb("all"), style="width:640px;height:440px")
locked_j = win("Journal", f'<div class="lockc"><span class="icb fill" style="width:44px;height:44px;border-radius:14px">{ic("lock", sm=False)}</span><b>Journal is locked</b><p>It locks after 1 minute away. Your habits are locked too.</p>{btn("Unlock with Touch ID")}<span class="link">Use passcode</span></div>', app="Orbyn Notes", sidebar=sb("today"), style="width:640px;height:440px")
lock_s = f'<div style="display:flex;flex-direction:column;gap:20px">{dlgrid(lock_dlg, h=330)}<div style="display:flex;gap:24px;flex-wrap:wrap">{locked_note}{locked_j}</div></div>'

SETN = [("General", "gear"), ("Editor", "edit"), ("Sync and devices", "refresh"), ("Study", "cards"), ("Journal", "sun"), ("Connected apps", "plug"), ("Data and export", "download")]
def settings(active, content, h=540):
    items = "".join(nav(n, i, on=(n == active)) for n, i in SETN)
    sbar = f'<aside class="side"><div class="nav" style="color:var(--t1);font-weight:500;margin-bottom:6px">{ic("left")}Settings</div>{items}</aside>'
    return win(active, ph(active, "") + f'<div class="pad" style="padding-top:8px;max-width:760px">{content}</div>', app="Orbyn Notes", sidebar=sbar, side_w=210, style=f"height:{h}px")
def seg(opts, on):
    return '<span class="segx">' + "".join(f'<span class="{"on" if o == on else ""}">{o}</span>' for o in opts) + '</span>'
def sel(v, w=180):
    return f'<span class="sel" style="height:32px;border:1px solid var(--line2);background:var(--main);width:{w}px;justify-content:space-between">{v}{ic("down")}</span>'

set_general = settings("General",
    srow("Account", "sam@example.com · one Orbyn account for Notes, Planner, Studio and Engineering", ghost("Manage account")) +
    srow("Plan", "Free · notes stay on this device", ghost("See Plus")) +
    srow("Appearance", "", seg(["System", "Light", "Dark", "Dim"], "System")) +
    srow("Language", "", sel("English")) +
    srow("Open at login", "Desktop only", tgl(True)) +
    srow("Week starts on", "", sel("Monday", 140)))
set_editor = settings("Editor",
    srow("Font", "", sel("Geist")) + srow("Text size", "", seg(["Small", "Medium", "Large"], "Medium")) +
    srow("Line width", "", seg(["Narrow", "Wide"], "Narrow")) +
    srow("Turn Markdown into formatting while typing", "Type ## and a space to make a heading", tgl(True)) +
    srow("Check spelling", "", tgl(True)) +
    srow("Show “Linked from” beside notes", "Opens the backlinks panel by default", tgl(False)) +
    srow("Open task and event chips in", "", sel("Orbyn Planner")))
dev_rows = "".join(f'<div class="tr" style="grid-template-columns:minmax(0,1fr) 140px 120px 80px"><span style="color:var(--t1)">{ic(i)}&nbsp; {n}</span><span class="t3">{w}</span><span>{s}</span><span>{a}</span></div>'
                   for i, n, w, s, a in [("laptop", "This Mac", "Active now", status("Synced", "ok", False), ""), ("phone", "Sam’s iPhone", "2 minutes ago", status("Synced", "ok", False), ghost("Remove", kind="ghost sm")),
                                         ("globe", "Web · Safari", "Yesterday", status("Offline", "neutral", False), ghost("Remove", kind="ghost sm"))])
set_sync = settings("Sync and devices",
    srow("Sync", "Plus · end to end encrypted, 3 devices", SY_OK) +
    f'<div class="tbl" style="margin:10px 0"><div class="tr h" style="grid-template-columns:minmax(0,1fr) 140px 120px 80px"><span>Device</span><span>Last seen</span><span>Status</span><span></span></div>{dev_rows}</div>' +
    srow("Sync on mobile data", "", tgl(False)) +
    srow("Protection", "Standard: you can recover with your email and a trusted device", ghost("Change")))
set_study = settings("Study",
    srow("New cards per day", "", sel("10", 100)) + srow("Reviews per day", "", sel("100", 100)) +
    srow("Daily reminder", "At the time you choose", sel("09:00", 100)) +
    srow("Day starts at", "Reviews after midnight count for the day before", sel("04:00", 100)) +
    srow("Show next review on answer buttons", "", tgl(True)) +
    srow("Suggest cards when I finish a note", "You approve each card before it is saved", tgl(False)))
hab_list = "".join(srow(h, "", ghost("Edit", kind="ghost sm")) for h in ["Read 20 minutes", "Walk 30 minutes", "Drink water", "No phone before 9"])
set_journal = settings("Journal",
    srow("Lock Journal with", "", sel("Touch ID", 140)) + srow("Lock after", "", sel("1 minute", 120)) +
    srow("Show a daily prompt", "", tgl(True)) + srow("Evening reminder", "", sel("21:00", 100)) +
    f'<div class="sh" style="margin-top:14px">Habits</div>{hab_list}<div style="padding-top:8px">{ghost("Add a habit", "plus")}</div>', h=600)
set_apps = settings("Connected apps",
    srow(f'<span class="appi sm ap-pl" style="vertical-align:middle">{ic("calcheck")}</span>&nbsp; Orbyn Planner', "Can see task and event titles and dates, and add links to notes", status("Connected", "ok") + ghost("Manage")) +
    srow(f'<span class="appi sm ap-st" style="vertical-align:middle">{ic("film")}</span>&nbsp; Orbyn Studio', "Attach notes to a project", ghost("Connect")) +
    srow(f'<span class="appi sm ap-en" style="vertical-align:middle">{ic("term")}</span>&nbsp; Orbyn Engineering', "Not installed", ghost("Get the app")) +
    srow("Browser extension · Chrome", "Clip pages and selections", status("Connected", "ok")) +
    srow("Browser extension · Firefox", "Not installed", ghost("Get the extension")))
set_data = settings("Data and export",
    srow("Export all notes", "Markdown files in a folder, with attachments", ghost("Export", "download")) +
    srow("Export Journal", "Private entries stay encrypted until you pick a place", ghost("Export", "download")) +
    srow("Storage on this device", "38 MB of notes, 120 MB of clips", ghost("Free up space")) +
    srow("Last export", "1 Nov, 18:20 · 212 notes", status("Done", "ok")) +
    srow("Erase this device", "Removes notes from this device. Synced copies stay on your other devices.", '<span style="color:var(--red)">Erase…</span>'))

# ============ 9. States ============
def cell(kind, title, text, action=""):
    if kind == "loading":
        return '<div class="ccell"><span style="display:flex;gap:8px;align-items:center"><i class="spin"></i><span class="t3">' + title + '</span></span><span class="skel" style="width:90%"></span><span class="skel" style="width:60%"></span><span class="skel" style="width:75%"></span></div>'
    ico = {"empty": "", "error": ic("alert", style="color:var(--red)"), "offline": ic("cloudoff")}[kind]
    return f'<div class="ccell{" err" if kind == "error" else ""}">{ico}<b>{title}</b><span class="t3">{text}</span><span>{action}</span></div>'
def lrow_(label, cells):
    return f'<div><div class="sh">{label}</div><div class="grid4">{cells}</div></div>'
list_states = bare(
    lrow_("Notes", cell("empty", "No notes yet", "Write something, or import from Markdown.", btn("New note", "plus", kind="btn sm")) + cell("loading", "Loading notes", "") +
          cell("error", "Couldn’t load notes", "Your notes are safe on this device. Check your connection, then try again.", ghost("Try again", kind="ghost sm")) + cell("offline", "You’re offline", "Everything here still works. 3 changes sync later.", ghost("See changes", kind="ghost sm"))) +
    lrow_("Clips", cell("empty", "No clips yet", "Save a page from your browser to read it here.", ghost("Get the extension", kind="ghost sm")) + cell("loading", "Loading clips", "") +
          cell("error", "Couldn’t load clips", "Saved pages are still on this device. Try again in a moment.", ghost("Try again", kind="ghost sm")) + cell("offline", "You’re offline", "Saved clips can be read. New clips wait for a connection.", ghost("See waiting clips", kind="ghost sm"))) +
    lrow_("Study decks", cell("empty", "No decks yet", "Make cards from a note to start.", btn("Make cards", kind="btn sm")) + cell("loading", "Loading decks", "") +
          cell("error", "Couldn’t load decks", "Your cards are safe on this device. Try again.", ghost("Try again", kind="ghost sm")) + cell("offline", "You’re offline", "Reviews are saved here and sync later.", ghost("Keep studying", kind="ghost sm"))))

sync_row = lambda s, where, txt, act="": (f'<div class="tr" style="grid-template-columns:230px minmax(0,1fr) 150px"><span>{s}</span><span class="t2">{txt}<br><span class="cap">{where}</span></span><span>{act}</span></div>')
sync_states = bare(f"""<div class="tbl"><div class="tr h" style="grid-template-columns:230px minmax(0,1fr) 150px"><span>Status</span><span>What it means</span><span>Next action</span></div>
{sync_row(SY_OK, "Sidebar footer, Settings", "Up to date on all 3 devices.")}
{sync_row(SY_ING, "Sidebar footer", "Sending 4 changes. You can keep writing.")}
{sync_row(SY_OFF, "Sidebar footer, note header", "Changes are saved on this device and send when you’re back online.", ghost("See changes", kind="ghost sm"))}
{sync_row(SY_ERR, "Sidebar footer, banner", "The server refused 2 changes because the note was deleted on another device.", ghost("Review", kind="ghost sm"))}
{sync_row(SY_LOCAL, "Free plan", "Notes stay on this device. Sync is part of Plus.", btn("Upgrade to Plus", kind="btn accent sm"))}
</div>
<div class="sgrid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
<div class="banner err">{ic("alert", style="color:var(--red)")}Couldn’t sync 2 changes. “Old packing list” was deleted on Sam’s iPhone.<div class="end">{ghost("Review", kind="ghost sm")}</div></div>
<div class="banner">{ic("cloudoff")}Offline · 3 changes waiting. They send as soon as you’re back online.<div class="end">{ghost("See changes", kind="ghost sm")}</div></div></div>""")

# ============ 10. Layouts ============
def split_body(list_w=True):
    rows = "".join(nrow(t, s, g, d, on=(i == 0), lead=l) for i, (t, s, g, d, l) in enumerate(NOTES[:6]))
    left = f'<div class="l" style="padding:6px"><div class="ph" style="padding:12px 10px 6px"><h3 style="font-size:17px">All notes</h3><span class="sub">48</span><span class="acts">{ib("plus","New note")}</span></div>{rows}</div>'
    right = f'<div class="r ecol">{ehdr(SAVED)}<div class="scroll">{note_ed()}</div></div>'
    return f'<div class="split" style="grid-template-columns:300px minmax(0,1fr)">{left}{right}</div>'
desktop = win("Lisbon trip, May", split_body(), app="Orbyn Notes", sidebar=sb("all"))
web = win("Lisbon trip, May", split_body(), app="Orbyn Notes", sidebar=sb("all"), url="notes.orbyn.dev/n/lisbon-trip-may")

narrow_hdr = f'<div class="hdr">{ib("sidebar","Open sidebar")}<span class="hm" style="color:var(--t1)">Lisbon trip, May</span><span style="margin-left:auto;display:flex;gap:6px;align-items:center">{SAVED}{ib("more","Note menu")}</span></div>'
narrow_a = win("Lisbon trip", f'<div class="rel">{narrow_hdr}<div class="scroll">{note_ed()}</div></div>', url="notes.orbyn.dev/n/lisbon-trip-may", style="width:760px;height:620px")
DRAWER = sb("all").replace('<aside class="side">', '<aside class="side drawer2" aria-label="Sidebar">', 1)
narrow_b = win("Lisbon trip", f'<div class="rel">{narrow_hdr}<div class="scroll">{note_ed()}</div><div class="scrim" style="z-index:4"></div>{DRAWER}</div>', url="notes.orbyn.dev/n/lisbon-trip-may", style="width:760px;height:620px")
narrow = f'<div style="display:flex;gap:24px;flex-wrap:wrap">{narrow_a}{narrow_b}</div>'

TAB5 = [("note", "Notes", True), ("sun", "Journal", False), ("cards", "Study", False), ("clip", "Clips", False), ("search", "Search", False)]
def tab5(on):
    return [(i, l, l == on) for i, l, _ in TAB5]
fab = f'<span class="btn" style="position:absolute;right:18px;bottom:96px;height:44px;padding:0 16px;border-radius:14px">{ic("plus")}New note</span>'
ph_lib = phone("Notes", f"48 notes · Synced", f'<div class="field" style="margin-bottom:8px">{ic("search")}<span style="margin-left:8px">Search notes</span></div><div class="filters" style="padding:0 0 6px">'
               '<span class="pill on">All</span><span class="pill">Pinned</span><span class="pill">Tags</span></div>'
               + "".join(f'<div class="noteli{" on" if i == 0 else ""}"><b>{t}</b><small>{s}</small></div>' for i, (t, s, g, d, l) in enumerate(NOTES[:6])), tabbar=tab5("Notes")).replace('</div></div><div class="tabbar"', '</div></div>' + fab + '<div class="tabbar"', 1)
kbd = ('<div class="kbd" aria-hidden="true"><div>' + '<i></i>' * 10 + '</div><div>' + '<i></i>' * 9 + '</div><div><i class="w"></i>' + '<i></i>' * 7 + '<i class="w"></i></div><div><i class="w"></i><i class="sp"></i><i class="w"></i></div></div>')
ktool = f'<div class="ktool" role="toolbar" aria-label="Formatting">{ib("text","Heading")}{ib("list","List")}{ib("check","To-do")}{ib("calcheck","Link a task")}{ib("cal","Link an event")}{ib("link","Link a note")}{ib("down","Hide keyboard")}</div>'
ph_ed_body = (f'<div style="display:flex;flex-direction:column;height:100%"><div style="display:flex;flex-direction:column;gap:10px;line-height:1.6;color:var(--t2)"><b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">Lisbon trip, May</b>'
              f'<span class="meta" style="font-size:12px;color:var(--t3)">trip · Saved</span><span>Three nights in Alfama with Maya.</span><div class="todo" style="display:flex;gap:9px;align-items:center"><span class="check done"></span><span class="t3">Book flights</span></div>'
              f'<div class="todo" style="display:flex;gap:9px;align-items:center;flex-wrap:wrap"><span class="check"></span><span>Book a hostel</span>{chip("calcheck", "Book hostel in Alfama", "Fri")}</div>'
              f'<div class="todo" style="display:flex;gap:9px;align-items:center"><span class="check"></span><span>Download offline maps<span class="caret"></span></span></div></div>'
              f'<div style="margin-top:auto">{ktool}{kbd}</div></div>')
ph_ed = phone(back="Notes", body=ph_ed_body, head_acts=SAVED + ib("more", "Note menu"))
phones_a = phones(ph_lib, ph_ed)

c_study = (f'<div style="display:flex;align-items:center;gap:10px;padding-bottom:12px"><div class="prog" style="flex:1" aria-label="Card 4 of 12"><i style="width:33%"></i></div><span class="t3">4 of 12</span></div>'
           f'<div class="flash2" style="width:100%;padding:28px 20px"><span class="cap">Biology: chapter 5</span><div class="q" style="font-size:18px">Where does glycolysis take place?</div><div style="height:1px;background:var(--line2);width:100%"></div><div class="a" style="font-size:17px;color:var(--t1)">In the cytoplasm</div></div>'
           f'<div class="rate" style="margin-top:14px;grid-template-columns:repeat(2,1fr)"><span>Again<small>1 min</small></span><span>Hard<small>6 min</small></span><span>Good<small>3 days</small></span><span>Easy<small>8 days</small></span></div>')
ph_study = phone(back="Study", body=c_study, head_acts=ib("x", "End session"))
j_habits = "".join(f'<span class="habit{" done" if d else ""}" style="width:100%"><span class="check{" done" if d else ""}"></span>{n}</span>' for n, d in [("Read 20 minutes", True), ("Walk 30 minutes", True), ("Drink water", False), ("No phone before 9", True)])
ph_j = phone("Today", "Saturday, 7 November", f'<div style="display:flex;flex-direction:column;gap:12px"><span class="status">{ic("lock")}Private · locked with Face ID</span>'
             f'<div class="banner" style="flex-direction:column;align-items:flex-start;gap:4px"><span class="t3">Prompt</span><span style="color:var(--t1)">What is one thing you want to remember from this week?</span></div>'
             f'<span class="t2" style="line-height:1.6">Maya finally agreed on Alfama. Priya’s feedback was kinder than I feared.<span class="caret"></span></span><div class="lbl">Habits · 3 of 4 done</div>{j_habits}</div>', tabbar=tab5("Journal"))
off_rows = "".join(f'<div class="noteli{" on" if i == 0 else ""}"><b>{t}</b><small>{s}</small></div>' for i, (t, s, g, d, l) in enumerate(NOTES[:4]))
ph_off = phone("Notes", "Offline · 3 changes waiting", f'<div class="banner" style="margin-bottom:8px">{ic("cloudoff")}<span>You’re offline. Everything here still works and syncs later.</span></div>' + off_rows +
               f'<div class="noteli" style="color:var(--t4)"><b style="color:var(--t3)">Clips</b><small>Saved pages can be read. New ones wait for a connection.</small></div>', tabbar=tab5("Notes"))
phones_b = phones(ph_study, ph_j, ph_off)

groups = [
 ("Getting started", [
  ("first-run", "First run", "Three steps, each skippable. A signed-in account is already done; import and sync wait for a choice.", first_run),
  ("empty-library", "Empty library", "The first screen after setup with no notes. One primary action and one way to bring notes in.", empty_lib),
  ("import", "Import from Markdown or Apple Notes", "Choose a source, watch progress, then see what was skipped and why.", import_s),
 ]),
 ("Library", [
  ("library-list", "All notes, list view", "Sidebar for the places, a list of notes with tag, date and Planner links, and filters as pills.", library_list),
  ("library-grid", "All notes, grid view", "The same notes as cards. The first lines of each note stand in for a thumbnail.", library_grid),
  ("search", "Search results", "One query across notes, clips and cards, grouped, with the match marked.", search_res),
  ("search-empty", "Search with no results", "Says what was searched and offers one way out.", search_none),
  ("tags", "Tags", "Tags have a colour the person picks. Deleting a tag never deletes its notes.", tags_pg),
  ("trash", "Trash and restore", "Notes wait 30 days. Restoring is one click with an undo.", trash_pg),
 ]),
 ("Editor", [
  ("editor", "Note with Planner links", "Headings, a list, to-dos, and chips that link to a Planner task and event.", editor_main),
  ("slash-menu", "Slash menu", "Type a slash to insert. The list filters as you type.", slash_ed),
  ("link-picker", "Link picker", "Search tasks, events and notes in one list. Planner items say where they come from.", link_picker),
  ("backlinks", "Linked from", "A panel for the notes and tasks that point here.", backlinks),
  ("note-menu", "Note menu", "Rename, duplicate, copy link, pin, export and move to Trash. Trash is red text, never a red button.", note_menu),
  ("history", "Version history", "Pick an older version, read it, and restore it. The current version is kept.", history),
  ("save-states", "Saving, offline and save errors", "The note header always says where the text is. The error says why and offers one action.", save_states),
  ("conflict", "Edited on two devices", "Amber, because a person must choose. Keep both is the safe default.", conflict),
 ]),
 ("Linking with Planner", [
  ("planner-task", "Planner task with linked note", "In Planner, the task panel lists its notes by title. The text stays in Notes.", planner_task),
  ("planner-note", "Note side of a link", "Hover a chip to open the task or unlink it. Chips say when the other side is gone.", planner_note),
  ("connect-planner", "Connect Planner", "Two prompts: Planner is not installed, or it is installed and not yet allowed. The second needs the person, so it is amber.", connect),
 ]),
 ("Clip", [
  ("clip-popup", "Browser extension popup", "Save the page or a selection, choose a folder, add tags, and mark it read later.", clip_popup),
  ("clip-saved", "Saved toast", "A toast confirms and offers Open or Undo.", clip_saved),
  ("read-later", "Clips and read later", "Unread, partly read, read, failed and waiting clips in one list.", read_later),
  ("reader", "Reader view and highlights", "The article without the page around it. Highlights collect in a panel and can become a note.", reader),
  ("clip-failed", "Clip failed, offline and already saved", "Red only when it failed. Offline waits quietly. A duplicate offers Open clip.", clip_failed),
 ]),
 ("Study", [
  ("decks", "Decks", "Decks are made from notes. The count of cards due is the main number.", decks),
  ("make-cards", "Make cards from a note", "The person approves each suggested card. Nothing is saved before that.", make_cards),
  ("session", "Study session, front and back", "A question, then the answer and four ratings with the next interval on each.", session),
  ("session-end", "Session done and nothing due", "A short summary and the next review time. Nothing due says so and offers one action.", session_end),
 ]),
 ("Journal", [
  ("journal-today", "Today’s page", "A prompt, a free page, a habits row and a month at a glance. The lock status is always visible.", journal_today),
  ("journal-history", "Month and past entries", "The heatmap is also numbered, so it does not rely on shade alone.", journal_hist),
 ]),
 ("Sharing and protection", [
  ("share", "Share a read-only link", "A link carries its own key and an expiry. With Advanced protection links are off and the screen says why.", share),
  ("lock", "Lock a note and the locked Journal", "Locked content stays hidden everywhere, including in Planner.", lock_s),
  ("settings-general", "Settings: General", "Account, plan, appearance, language.", set_general),
  ("settings-editor", "Settings: Editor", "Type, width, Markdown and link behaviour.", set_editor),
  ("settings-sync", "Settings: Sync and devices", "Devices, their state and the protection level.", set_sync),
  ("settings-study", "Settings: Study", "Daily limits, reminder and suggestions.", set_study),
  ("settings-journal", "Settings: Journal", "Lock, prompt, reminder and habits.", set_journal),
  ("settings-apps", "Settings: Connected apps", "What each Orbyn app and the browser extension may do.", set_apps),
  ("settings-data", "Settings: Data and export", "Export everything, see storage, erase this device.", set_data),
 ]),
 ("States", [
  ("list-states", "Empty, loading, error and offline", "Every main list has all four. Each says what happened and offers one next action.", list_states),
  ("sync-states", "Sync states", "Synced, Syncing, Offline with the number of waiting changes, Couldn’t sync, and Local on the Free plan.", sync_states),
 ]),
 ("Layouts", [
  ("layout-desktop", "Desktop app", "Sidebar, list and note in one window.", desktop),
  ("layout-web", "Web", "The same layout at notes.orbyn.dev.", web),
  ("layout-narrow", "Narrow web, under 900px", "The sidebar collapses to a button and opens over the note.", narrow),
  ("phones-notes", "Phone: library and editor", "A large title, four places and Search in the tab bar; the editor adds a toolbar above the keyboard.", phones_a),
  ("phones-more", "Phone: study, journal and offline", "A study card with the four ratings, today’s journal page, and the library offline.", phones_b),
 ]),
]

html_out = page(
    "Orbyn Notes Designs",
    "Every screen of Orbyn Notes, page by page with its states: getting started, library, editor, linking with Planner, Clip, Study, Journal, sharing and settings, then desktop, web and phone layouts. Switch Light, Dark and Dim to check each one.",
    groups,
    "Sample data: Sam, Maya and Priya, a Lisbon trip, an exam study plan and a spring launch. Desktop and web windows are drawn at 1160px wide (narrow web at 760px), phones at 390 by 780. Amber means the person must act, red means something failed, blue means work is running; every status also carries a word.",
    extra_css=EXTRA)
open(OUT, "w").write(html_out)
print("ok", sum(len(s) for _, s in groups), "sections")
