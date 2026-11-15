"""Library & editor contract frames for Notes Designs (briefs/notes-library-editor.md).

Adds library-filters, library-new-note, library-tags-edit, library-trash-more,
library-link-edges, library-note-states, library-narrow, library-phone and
library-phone-states after connect-planner, with their contents links and CSS.
Idempotent: re-running replaces the sections it owns. Other sections are not touched.

Run:  python3 kit/notes_library_gaps.py   (edits artifacts/notes-designs.html in place)
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "artifacts", "notes-designs.html")
s = open(PATH, encoding="utf-8").read()

OWN = ["library-filters", "library-new-note", "library-tags-edit", "library-trash-more",
       "library-link-edges", "library-note-states", "library-narrow", "library-phone",
       "library-phone-states"]


def section(sid):
    k = s.find(f'<section id="{sid}"')
    return k, s.find("</section>", k) + len("</section>")


for sid in OWN:  # idempotent: drop earlier runs
    k, e = section(sid)
    if k >= 0:
        s = s[:k] + s[e:]

k, e = section("editor")
SIDE = re.search(r'<aside class="side">.*?</aside>', s[k:e], re.S).group(0)
ED = re.search(r'<div class="ed">.*?</div>\n*</div></div></div>', s[k:e], re.S)
k, e = section("phones-notes")
TABBAR = re.search(r'<div class="tabbar".*?</div>', s[k:e], re.S).group(0)
KBD = re.search(r'<div class="kbd".*?</div></div>', s[k:e], re.S).group(0)
KTOOL = re.search(r'<div class="ktool".*?</div>', s[k:e], re.S).group(0)
assert SIDE and TABBAR and KBD and KTOOL


def ic(name, sm=True):
    return f'<svg class="ic{" sm" if sm else ""}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def icb(name, label, cls=""):
    return f'<span class="icb{(" " + cls) if cls else ""}" role="button" aria-label="{label}">{ic(name)}</span>'


def sw(c):
    return f'<span class="sw" style="background:{c}"></span>'


C = {"trip": "#3b82f6", "study": "#16a34a", "launch": "#f97316", "home": "#a855f7"}


def tag(t):
    return f'<span class="pv">{sw(C[t])}{t}</span>'


def side(on="All notes", trash=3, count=48):
    x = SIDE.replace('<div class="nav on">', '<div class="nav">')
    if on == "All notes":
        x = x.replace(f'{ic("note")}All notes', f'{ic("note")}All notes', 1)
        x = re.sub(r'<div class="nav">(<svg[^>]*><use href="#i-note"/></svg>All notes)', r'<div class="nav on">\1', x, 1)
    elif on == "Trash":
        x = re.sub(r'<div class="nav">(<svg[^>]*><use href="#i-trash"/></svg>Trash)', r'<div class="nav on">\1', x, 1)
    elif on == "Tags":
        pass
    else:  # a tag
        x = x.replace(f'<div class="nav">{sw(C[on])}{on}', f'<div class="nav on">{sw(C[on])}{on}', 1)
    x = re.sub(r'(Trash<span class="n">)\d+', rf'\g<1>{trash}', x)
    x = re.sub(r'(All notes<span class="n">)\d+', rf'\g<1>{count}', x)
    return x


MAC_TB = ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
          f'<span class="tbi" aria-label="Hide sidebar">{ic("sidebar", False)}</span>'
          f'<span class="tbi" aria-label="Back">{ic("left", False)}</span>'
          f'<span class="tbi dim" aria-label="Forward">{ic("right", False)}</span></div>')


def mac(main, sd=None, h=None):
    hs = f' style="height:{h}px"' if h else ""
    return (f'<div class="app  uni has-side"{hs}>{MAC_TB}'
            f'<div class="body" style="grid-template-columns:224px minmax(0,1fr)">{sd or side()}<main class="sheet">{main}</main></div></div>')


def web_tb(url):
    return ('<div class="tb web"><div class="lights"><i></i><i></i><i></i></div>'
            f'<span class="urlb mono" style="max-width:520px;margin:0 auto">{ic("lock")}<span class="mono">{url}</span></span></div>')


def narrow(url, main, h=620):
    return (f'<div class="app " style="width:760px;height:{h}px">{web_tb(url)}'
            f'<div class="body" style="grid-template-columns:minmax(0,1fr)"><main class="sheet flat"><div class="rel">{main}</div></main></div></div>')


def sec(sid, h2, p, body):
    return f'<section id="{sid}"><h2>{h2}</h2><p>{p}</p><div class="stage">{body}</div></section>'


def stack(*wins):
    return f'<div style="display:flex;flex-direction:column;gap:28px">{"".join(wins)}</div>'


# ---------------------------------------------------------------- shared pieces
NOTES = [  # title, snippet, tag, date, pinned, planner
    ("Lisbon trip, May", "Three nights in Alfama with Maya. Flights are booked; the rest is below.", "trip", "Today", True, "1 task"),
    ("Biology: chapter 5", "Cell respiration: glycolysis, the Krebs cycle and the electron transport chain.", "study", "Yesterday", False, ""),
    ("Spring launch checklist", "Announcement draft, pricing page, press list, support macros.", "launch", "Mon", True, ""),
    ("Exam study plan", "Week 1: chapters 1 to 3. Week 2: past papers and the weak spots.", "study", "3 Nov", True, ""),
    ("Meeting with Priya", "Review the onboarding flow. She sends her notes by Friday.", "launch", "2 Nov", False, "1 event"),
    ("Reading list", "Three books for the flight, one for after.", "home", "30 Oct", True, ""),
    ("Pastel de nata", "Recipe from Maya: 250 ml cream, 4 yolks, a very hot oven.", "home", "28 Oct", False, ""),
]
TRIP = [
    ("Lisbon trip, May", "Three nights in Alfama with Maya. Flights are booked; the rest is below.", "trip", "Today", True, "1 task"),
    ("Packing list", "Passport, charger, the blue jacket, adapters.", "trip", "3 Nov", False, ""),
    ("Passport and insurance", None, "trip", "1 Nov", False, ""),
    ("Porto day trip", "Train from Santa Apolónia at 08:39, back by 21:00.", "trip", "27 Oct", False, "1 event"),
    ("Restaurants to try", "Taberna da Rua das Flores, A Cevicheria, Prado.", "trip", "20 Oct", False, ""),
    ("Hostel shortlist", "Three in Alfama under 90 a night, two near the tram.", "trip", "18 Oct", False, ""),
]


def nrow(t, sn, tg, date, pinned=False, planner="", on=False, locked=False, show_tag=True):
    lead = ic("lock") if locked else ic("pin") if pinned else ic("note")
    snip = '<span class="sn t4">Locked. Unlock to read.</span>' if locked else f'<span class="sn">{sn}</span>'
    rt = ""
    if planner and not locked:
        rt += f'<span class="lchip">{ic("calcheck" if "task" in planner else "cal")}{planner}</span>'
    if show_tag:
        rt += tag(tg)
    rt += f"<span>{date}</span>"
    return f'<div class="nrow{" on" if on else ""} "><span class="lead">{lead}</span><b>{t}</b>{snip}<span class="rt">{rt}</span></div>'


def ph(h3, sub, acts):
    return f'<div class="ph"><h3>{h3}</h3><span class="sub">{sub}</span><div class="acts">{acts}</div></div>'


VIEWSEG = '<span class="segx" role="group" aria-label="View"><span class="on">List</span><span class="">Grid</span></span>'
NEWBTN = f'<span class="btn">{ic("plus")}New note</span>'


def pills(on="All"):
    return '<div class="filters">' + "".join(
        f'<span class="pill{" on" if p == on else ""}">{p}</span>' for p in ["All", "Pinned", "Linked to Planner", "Locked"]) + "</div>"


HDR_ICONS = (f'{icb("link", "Links and backlinks")}{icb("clock", "Version history")}'
             f'{icb("share", "Share")}{icb("more", "Note menu")}')


def hdr(crumb_icon, crumb, title, status):
    return (f'<div class="hdr"><span class="hm">{crumb_icon}{crumb}<span class="t4">/</span><span style="color:var(--t1)">{title}</span></span>'
            f'<span style="margin-left:auto;display:flex;align-items:center;gap:6px">{status}{HDR_ICONS}</span></div>')


SAVED = f'<span class="status">{ic("check2")}Saved</span>'
OFFLINE = f'<span class="status">{ic("cloudoff")}Saved on this device</span>'
EDBODY = ED.group(0)[: ED.group(0).rfind("</div></div></div>")] if ED else ""


def editor(head, body=None, extra=""):
    return (f'<div class="ws"><div class="ecol" style="min-width:0">{head}<div class="scroll">{body or EDBODY}</div>'
            f'</div>{extra}</div>')


# ---------------------------------------------------------------- library-filters
sort_menu = (f'<div class="menu" style="right:132px;top:92px;width:200px" role="menu" aria-label="Sort">'
             f'<div class="mh2">Sort by</div><div class="mi on">{ic("clock")}Edited<span class="k">{ic("check")}</span></div>'
             f'<div class="mi">{ic("plus")}Created</div><div class="mi">{ic("text")}Title</div>'
             f'<div class="msep"></div><div class="mi">{ic("pin")}Pinned first<span class="k">{ic("check")}</span></div></div>')
pinned_rows = "".join(nrow(*n[:5], planner=n[5], on=(i == 0)) for i, n in enumerate([n for n in NOTES if n[4]]))
win_pinned = mac(ph("All notes", "4 pinned", VIEWSEG + f'<span class="sel">Edited{ic("down")}</span>' + NEWBTN)
                 + pills("Pinned") + f'<div class="nlist">{pinned_rows}</div>' + sort_menu)

trip_rows = "".join(nrow(t, sn, tg, d, pinned=p, planner=pl, on=(i == 0), locked=sn is None, show_tag=False)
                    for i, (t, sn, tg, d, p, pl) in enumerate(TRIP))
win_tag = mac(ph(f'<span style="display:inline-flex;align-items:center;gap:8px">{sw(C["trip"])}trip</span>', "6 notes tagged trip",
                 f'<span class="ghost">{ic("x")}Clear tag</span>' + f'<span class="sel">Edited{ic("down")}</span>' + NEWBTN)
              + pills("All") + f'<div class="nlist">{trip_rows}</div>', sd=side("trip"))

win_crumb = mac(editor(hdr(sw(C["trip"]), "trip", "Lisbon trip, May", SAVED)), sd=side("trip"))

FRAMES = []
FRAMES.append(sec("library-filters", "All notes: pinned, a tag, sort and a locked note",
                  "Pinned is a filter, not a place, so the sidebar stays as it is. A tag in the sidebar filters by that one tag; "
                  "the note opened from it says so in the breadcrumb. A locked note shows its title only.",
                  stack(win_pinned, win_tag, win_crumb)))

# ---------------------------------------------------------------- library-new-note
new_body = ('<div class="ed">'
            '<h4 style="color:var(--t4)">Untitled<span class="caret"></span></h4>'
            f'<div class="meta"><span class="ghost sm">{ic("hash")}Add tag</span><span>·</span><span>Created now</span></div>'
            '<p class="t4">Write here. Type / to insert, or [[ to link a task, event or note.</p></div>')
new_list = ('<div style="width:280px;flex:none;border-right:1px solid var(--line);display:flex;flex-direction:column">'
            + ph("All notes", "49 notes", "") + '<div class="nlist">'
            + nrow("Untitled", "Empty note", "trip", "Now", on=True, show_tag=False)
            + "".join(nrow(*n[:4], pinned=n[4], show_tag=False) for n in NOTES[:5]) + "</div></div>")
win_new = mac(f'<div style="display:flex;flex:1;min-height:0">{new_list}'
              f'<div style="flex:1;min-width:0;display:flex;flex-direction:column">{editor(hdr(ic("note"), "All notes", "Untitled", SAVED), new_body)}</div></div>',
              sd=side(count=49))
FRAMES.append(sec("library-new-note", "New note",
                  "New note, ⌘N or the plus in the sidebar opens an empty note with the cursor in the title. "
                  "It is saved from the first letter; an empty note left alone is removed, not sent to Trash.",
                  win_new))

# ---------------------------------------------------------------- library-tags-edit
k, e = section("tags")
TAGS_MAIN = re.search(r'<main class="sheet">(.*)</main>', s[k:e], re.S).group(1)
TAGS_MAIN = re.sub(r'<div class="menu".*?</div></div>(?=$)', "", TAGS_MAIN, flags=re.S)
SWATCHES = ["#3b82f6", "#16a34a", "#f97316", "#a855f7", "#ef4444", "#eab308", "#14b8a6", "#64748b"]
swrow = ('<div style="display:flex;gap:8px" role="radiogroup" aria-label="Colour">'
         + "".join(f'<span role="radio" aria-checked="{"true" if i == 5 else "false"}" aria-label="Colour {i + 1}" '
                   f'style="width:22px;height:22px;border-radius:50%;background:{c};'
                   f'{"box-shadow:0 0 0 2px var(--main),0 0 0 3.5px var(--t1)" if i == 5 else ""}"></span>'
                   for i, c in enumerate(SWATCHES)) + "</div>")
dlg_new = ('<div class="dlg" style="width:360px"><h4>New tag</h4>'
           f'<div class="field" style="height:36px"><span style="color:var(--t1)">work</span><span class="caret"></span></div>'
           f'<div class="cap">Colour</div>{swrow}'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Create tag</span></div></div>')
win_tagnew = mac(TAGS_MAIN + f'<div class="scrim">{dlg_new}</div>', sd=side("Tags"))
dlg_merge = ('<div class="dlg"><h4>Merge “trip” into…</h4>'
             '<p class="t3" style="margin:0">Its 6 notes get the tag you pick. “trip” goes away; no note is deleted.</p>'
             + "".join(f'<div class="choice{" on" if t == "home" else ""}"><span class="radio{" on" if t == "home" else ""}" style="margin-top:3px"></span>'
                       f'<div><b>{tag(t)}</b><small>{n} notes</small></div></div>' for t, n in [("study", 14), ("launch", 9), ("home", 5)])
             + '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Merge into home</span></div></div>')
dlg_del = ('<div class="dlg"><h4>Delete the tag “trip”?</h4>'
           '<p class="t3" style="margin:0">It comes off 6 notes. The notes and their text stay, in All notes.</p>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Delete tag</span></div></div>')
dlg_ren = ('<div class="dlg"><h4>Rename “trip”</h4>'
           '<div class="field" style="height:36px"><span style="color:var(--t1)">travel</span><span class="caret"></span></div>'
           '<p class="t3" style="margin:0">6 notes follow the new name.</p>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Rename</span></div></div>')
sheet_dlgs = ('<div class="app sheetonly "><div class="sheetpad"><div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;align-items:start">'
              + dlg_ren + dlg_merge + dlg_del + "</div></div></div>")
FRAMES.append(sec("library-tags-edit", "Tags: new, rename, merge and delete",
                  "Every tag action is one small dialog with the count it touches. Delete is a plain button: "
                  "it never removes a note, so it is not red.",
                  stack(win_tagnew, sheet_dlgs)))

# ---------------------------------------------------------------- library-trash-more
k, e = section("trash")
TRASH_MAIN = re.search(r'<main class="sheet">(.*)</main>', s[k:e], re.S).group(1)
TRASH_NOTOAST = re.sub(r'<div class="toast">.*$', "", TRASH_MAIN, flags=re.S)
row_menu = (f'<div class="menu" style="right:150px;top:150px;width:200px" role="menu" aria-label="Old packing list">'
            f'<div class="mi on">{ic("refresh")}Restore</div><div class="mi">{ic("eye")}Open read-only</div>'
            f'<div class="msep"></div><div class="mi red">{ic("trash")}Delete forever</div></div>')
win_rowmenu = mac(TRASH_NOTOAST + row_menu, sd=side("Trash"), h=560)
dlg_empty = ('<div class="dlg" style="width:380px"><h4>Empty Trash?</h4>'
             '<p class="t3" style="margin:0">3 notes are deleted for good, here and on your other devices. This can’t be undone.</p>'
             '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Delete 3 notes</span></div></div>')
win_confirm = mac(TRASH_NOTOAST + f'<div class="scrim">{dlg_empty}</div>', sd=side("Trash"), h=560)
win_tempty = mac(ph("Trash", "0 notes", "") +
                 f'<div class="empty"><span class="icb fill" style="width:40px;height:40px;border-radius:12px">{ic("trash")}</span>'
                 '<h4>Trash is empty</h4><p>Notes you delete wait here for 30 days, then they are deleted for good.</p></div>',
                 sd=side("Trash", trash=0), h=560)
list_after = "".join(nrow(*n[:5], planner=n[5]) for n in NOTES[1:])
toast = (f'<div class="toast"><span>{ic("trash")}Moved “Lisbon trip, May” to Trash</span>'
         '<div class="ta"><span class="ghost sm">Undo</span></div></div>')
win_moved = mac(ph("All notes", "47 notes", VIEWSEG + f'<span class="sel">Edited{ic("down")}</span>' + NEWBTN)
                + pills() + f'<div class="nlist">{list_after}</div>' + toast, sd=side(trash=4, count=47), h=560)
FRAMES.append(sec("library-trash-more", "Trash: delete forever, empty, and Undo",
                  "Move to Trash closes the note and offers Undo. Deleting for good is only in Trash: one note from its menu, or all of them "
                  "after a confirm that names the count. The words are red; the button is not.",
                  stack(win_moved, win_rowmenu, win_confirm, win_tempty)))

# ---------------------------------------------------------------- library-link-edges
LINK_ED = ('<div class="ed"><h4>Lisbon trip, May</h4>'
           f'<div class="meta">{tag("trip")}<span>·</span><span>Edited today, 09:41</span></div>'
           '<p>Three nights in Alfama with Maya. Flights are booked; the rest is below.</p><h5>Before we go</h5>'
           '<div class="todo"><span class="check done"></span><span class="t3">Book flights</span></div>'
           '<div class="todo"><span class="check"></span><span>Download offline maps</span></div>'
           '<p>Ask about late check-in, see <span class="t4">[[{q}</span></p>'
           '<div style="position:relative;height:0"><div class="slash" style="top:4px;left:0;width:420px" role="dialog" aria-label="Link picker">'
           f'<div class="field" style="border:0;background:var(--raise);height:34px;margin-bottom:4px">{ic("search")}'
           '<span style="margin-left:8px;color:var(--t1)">{q}</span><span class="caret"></span></div>{rows}</div></div></div>')
KEYS = '<div class="msep"></div><div class="mh2">↑ ↓ to move · ⏎ to link · Esc to close</div>'
rows_none = ('<div class="mh2" style="padding:10px 10px 6px;color:var(--t2)">No tasks, events or notes match “late check-in”.</div>'
             f'<div class="mi" style="opacity:.55" aria-disabled="true">{ic("plus")}Create task “late check-in”<span class="k">Planned</span></div>'
             '<div class="msep"></div><div class="mh2">Try fewer words, or Esc to keep it as text.</div>')
rows_conn = (f'<div class="mh2">Notes</div><div class="mi on">{ic("note")}Hostel shortlist<span class="k">Edited 18 Oct</span></div>'
             f'<div class="mi">{ic("note")}Lisbon trip, May<span class="k">This note</span></div>'
             f'<div class="msep"></div><div class="mh2">Tasks and events</div>'
             f'<div class="mi">{ic("plug")}Connect Planner to link tasks and events<span class="k">Connect</span></div>' + KEYS)
rows_off = (f'<div class="mh2">Tasks · Planner · from your last sync, 08:55</div>'
            f'<div class="mi on">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div>'
            f'<div class="mh2">Notes</div><div class="mi">{ic("note")}Hostel shortlist<span class="k">Edited 18 Oct</span></div>'
            f'<div class="msep"></div><div class="mh2" style="display:flex;gap:6px;align-items:center">{ic("cloudoff")}You’re offline. New Planner items show when you’re back.</div>')


def link_win(q, rows, status=SAVED):
    body = LINK_ED.replace("{q}", q).replace("{rows}", rows)
    return mac(editor(hdr(ic("note"), "All notes", "Lisbon trip, May", status), body), h=660)


FRAMES.append(sec("library-link-edges", "Link picker: no match, Planner not connected, offline",
                  "The picker never dead-ends. No match says so and keeps the text. Without Planner, notes still link and one row offers to connect. "
                  "Offline, Planner items come from the last sync and say when that was. Creating a task from here is planned, not built.",
                  stack(link_win("late check-in", rows_none), link_win("hostel", rows_conn),
                        link_win("hostel", rows_off, OFFLINE))))

# ---------------------------------------------------------------- library-note-states
skel = ('<div class="ed" aria-busy="true" aria-label="Opening note"><span class="skel" style="width:46%;height:22px;margin:4px 0 14px"></span>'
        '<span class="skel" style="width:22%;margin-bottom:22px"></span>'
        + "".join(f'<span class="skel" style="width:{w}%;margin-bottom:12px"></span>' for w in (92, 84, 88, 40))
        + '<span class="skel" style="width:30%;height:16px;margin:18px 0 12px"></span>'
        + "".join(f'<span class="skel" style="width:{w}%;margin-bottom:12px"></span>' for w in (70, 64, 58)) + "</div>")
win_loading = mac(editor(hdr(ic("note"), "All notes", "Lisbon trip, May", ""), skel), h=600)
err_body = ('<div class="lockc" style="margin-top:110px">'
            f'<span class="icb fill" style="width:44px;height:44px;border-radius:14px;color:var(--red)">{ic("alert", False)}</span>'
            '<b>Couldn’t open “Lisbon trip, May”</b><p>The note is safe on this device. It couldn’t be read just now; '
            'your other notes still open.</p><span class="btn">Try again</span></div>')
win_err = mac(editor(hdr(ic("note"), "All notes", "Lisbon trip, May", f'<span class="fail">{ic("alert")}Couldn’t open</span>'), err_body), h=600)
gone = ('<div class="banner" style="margin:6px 22px 0">' + ic("info") +
        '“Lisbon trip, May” was moved to Trash on Sam’s iPhone. You’re reading the last version.'
        '<div class="end"><span class="ghost sm">Close</span><span class="btn sm">Restore</span></div></div>'
        f'<div style="opacity:.6">{EDBODY}</div>')
win_gone = mac(editor(hdr(ic("note"), "All notes", "Lisbon trip, May", f'<span class="status">{ic("trash")}In Trash</span>'), gone), h=640)
FRAMES.append(sec("library-note-states", "One note: opening, couldn’t open, deleted elsewhere",
                  "The skeleton shows only after 400 ms. An error stays inside the note and the list keeps working. "
                  "A note trashed on another device stays readable with Restore one click away.",
                  stack(win_loading, win_err, win_gone)))

# ---------------------------------------------------------------- library-narrow
URL = "notes.orbyn.dev/notes"
nar_list = narrow(URL,
                  f'<div class="hdr">{icb("sidebar", "Open sidebar")}<span class="hm" style="color:var(--t1)">All notes</span>'
                  f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center"><span class="sel">Edited{ic("down")}</span>{NEWBTN}</span></div>'
                  '<div class="filters lscroll">' + "".join(f'<span class="pill{" on" if p == "All" else ""}">{p}</span>'
                                                          for p in ["All", "Pinned", "Linked to Planner", "Locked"])
                  + f'<span class="pill">{sw(C["trip"])}trip</span><span class="pill">{sw(C["study"])}study</span></div>'
                  + '<div class="nlist">' + "".join(nrow(*n[:5], planner=n[5], show_tag=False) for n in NOTES) + "</div>")
nar_note = narrow("notes.orbyn.dev/n/lisbon-trip-may",
                  f'<div class="hdr"><span class="hm">{ic("left")}All notes</span>'
                  f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center">{SAVED}{icb("link", "Linked from")}{icb("more", "Note menu")}</span></div>'
                  f'<div class="scroll">{EDBODY}</div>')
lsheet_back = (f'<div class="lscrim"></div><div class="lsheet" role="dialog" aria-label="Linked from"><div class="grab"></div>'
               f'<div style="display:flex;align-items:center"><b style="font-weight:500;font-size:16px;flex:1">Linked from</b>{icb("x", "Close")}</div>'
               '<div class="mh2">2 notes</div>'
               f'<div class="mi">{ic("note")}Spring launch checklist<span class="k">Edited Mon</span></div>'
               f'<div class="mi">{ic("note")}Weekly plan<span class="k">Edited 3 Nov</span></div>'
               '<div class="mh2">Planner · 1 task</div>'
               f'<div class="mi">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div>'
               '<div class="mh2">Links in this note · 3</div>'
               f'<div class="mi">{ic("calcheck")}Book hostel in Alfama<span class="k">Fri</span></div>'
               f'<div class="mi">{ic("cal")}Dinner with Priya<span class="k">Sat 18:30</span></div></div>')
nar_sheet = narrow("notes.orbyn.dev/n/lisbon-trip-may",
                   f'<div class="hdr"><span class="hm">{ic("left")}All notes</span>'
                   f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center">{SAVED}{icb("link", "Linked from")}{icb("more", "Note menu")}</span></div>'
                   f'<div class="scroll">{EDBODY}</div>' + lsheet_back)
FRAMES.append(sec("library-narrow", "Narrow web, under 900px: list, note and links",
                  "Below 900px the list and the note are two pages. The list is the home page, filters and tags scroll in one row, "
                  "and the note’s back link names the list it came from. Linked from opens as a bottom sheet.",
                  f'<div style="display:flex;gap:24px;flex-wrap:wrap">{nar_list}{nar_note}{nar_sheet}</div>'))

# ---------------------------------------------------------------- library-phone
TOP = '<div class="top"><span>9:41</span><span>●●●</span></div>'


def phone(inner, tab=True):
    return f'<div class="phone app lrel">{TOP}{inner}{TABBAR if tab else ""}</div>'


def ptitle(ttl, sub, more=True):
    m = f'<span style="padding:0 14px 10px 0">{icb("more", "Notes menu")}</span>' if more else ""
    return (f'<div style="display:flex;align-items:flex-end"><div style="flex:1;min-width:0"><div class="ttl">{ttl}</div>'
            f'<div class="sub">{sub}</div></div>{m}</div>')


SEARCH = f'<div class="field" style="margin-bottom:8px">{ic("search")}<span style="margin-left:8px">Search notes</span></div>'


def chips(on="All", tagname=None):
    t = (f'<span class="pill on">{sw(C[tagname])}{tagname}{ic("x")}</span>' if tagname
         else f'<span class="pill{" on" if on == "Tags" else ""}">Tags{ic("down")}</span>')
    return ('<div class="filters" style="padding:0 0 6px">'
            f'<span class="pill{" on" if on == "All" and not tagname else ""}">All</span>'
            f'<span class="pill{" on" if on == "Pinned" else ""}">Pinned</span>{t}</div>')


def noteli(t, sn, pinned=False, on=False, locked=False):
    lead = f'{ic("lock")} ' if locked else (f'{ic("pin")} ' if pinned else "")
    small = '<small class="t4">Locked</small>' if locked else f"<small>{sn}</small>"
    return f'<div class="noteli{" on" if on else ""}"><b>{lead}{t}</b>{small}</div>'


NEWN = (f'<span class="btn" style="position:absolute;right:18px;bottom:96px;height:44px;padding:0 16px;border-radius:14px">'
        f'{ic("plus")}New note</span>')
p_pinned = phone(ptitle("Notes", "4 pinned · Synced") + '<div class="list pbody2">' + SEARCH + chips("Pinned")
                 + "".join(noteli(n[0], n[1], pinned=True) for n in NOTES if n[4]) + "</div>" + NEWN)
TAGSHEET = ('<div class="lscrim"></div><div class="lsheet" role="dialog" aria-label="Tags"><div class="grab"></div>'
            '<b style="font-weight:500;font-size:17px">Tags</b>'
            + "".join(f'<div class="mi" style="height:44px">{sw(C[t])}{t}<span class="k">{n}</span></div>'
                      for t, n in [("trip", 6), ("study", 14), ("launch", 9), ("home", 5)])
            + f'<div class="msep"></div><div class="mi" style="height:44px">{ic("edit")}Manage tags</div></div>')
p_tags = phone(ptitle("Notes", "48 notes · Synced") + '<div class="list pbody2">' + SEARCH + chips("Tags")
               + "".join(noteli(n[0], n[1], pinned=n[4]) for n in NOTES[:5]) + "</div>" + TAGSHEET)
p_trip = phone(ptitle("Notes", "6 notes tagged trip") + '<div class="list pbody2">' + SEARCH + chips(tagname="trip")
               + "".join(noteli(t, sn, pinned=p, locked=sn is None) for t, sn, tg, d, p, pl in TRIP) + "</div>" + NEWN)
swipe = ('<div class="lswipe"><div class="noteli" style="flex:1;min-width:0;transform:translateX(0)"><b>Biology: chapter 5</b>'
         '<small>Cell respiration: glycolysis, the Krebs cycle…</small></div>'
         f'<span class="lsact">{ic("pin")}Pin</span><span class="lsact red">{ic("trash")}Trash</span></div>')
p_swipe = phone(ptitle("Notes", "48 notes · Synced") + '<div class="list pbody2">' + SEARCH + chips()
                + noteli(*NOTES[0][:2], pinned=True) + swipe + "".join(noteli(n[0], n[1], pinned=n[4]) for n in NOTES[2:6])
                + '<p class="cap" style="margin:8px 4px 0">Swipe left for Pin and Trash. Swipe right to pin at once.</p></div>')
PEDIT = ('<div style="display:flex;flex-direction:column;gap:10px;line-height:1.6;color:var(--t2)">'
         '<b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">Lisbon trip, May</b>'
         '<span class="meta" style="font-size:12px;color:var(--t3)">trip · {meta}</span><span>Three nights in Alfama with Maya.</span>'
         '<div class="todo" style="display:flex;gap:9px;align-items:center"><span class="check done"></span><span class="t3">Book flights</span></div>'
         f'<div class="todo" style="display:flex;gap:9px;align-items:center;flex-wrap:wrap"><span class="check"></span><span>Book a hostel</span>'
         f'<span class="lchip">{ic("calcheck")}Book hostel in Alfama<span class="t4">Fri</span></span></div>{{tail}}</div>')
PBACK = (f'<div class="pback">{ic("left")}Notes<span style="margin-left:auto;display:flex;gap:6px">'
         f'{{status}}{icb("link", "Linked from")}{icb("more", "Note menu")}</span></div>')
PSAVED = f'<span class="status">{ic("check2")}Saved</span>'
NOTEMENU = ('<div class="lscrim"></div><div class="lsheet" role="dialog" aria-label="Note menu"><div class="grab"></div>'
            '<b style="font-weight:500;font-size:17px">Lisbon trip, May</b>'
            + "".join(f'<div class="mi" style="height:42px">{ic(i)}{t}</div>' for i, t in
                      [("edit", "Rename"), ("copy", "Duplicate"), ("link", "Copy link to note"), ("pin", "Unpin"),
                       ("hash", "Tags"), ("lock", "Lock note"), ("share", "Share…"), ("clock", "Version history"), ("download", "Export")])
            + f'<div class="msep"></div><div class="mi red" style="height:42px">{ic("trash")}Move to Trash</div></div>')
p_menu = phone(PBACK.replace("{status}", PSAVED) + '<div class="list pbody2">' + PEDIT.replace("{meta}", "Saved").replace("{tail}", "") + "</div>" + NOTEMENU, tab=False)
picker = ('<div class="slash" style="position:static;width:auto;margin:0 0 6px" role="dialog" aria-label="Link picker">'
          f'<div class="mh2">Tasks · Planner</div><div class="mi on">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div>'
          f'<div class="mh2">Events · Planner</div><div class="mi">{ic("cal")}Flight to Lisbon<span class="k">Mon 5 May</span></div>'
          f'<div class="mh2">Notes</div><div class="mi">{ic("note")}Hostel shortlist<span class="k">18 Oct</span></div></div>')
p_link = phone(PBACK.replace("{status}", f'<span class="status"><i class="spin"></i>Saving</span>')
               + '<div class="list pbody2"><div style="display:flex;flex-direction:column;height:100%">'
               + PEDIT.replace("{meta}", "Saved").replace("{tail}", '<span>Check-in after 22:00, see <span class="t4">[[host</span><span class="caret"></span></span>')
               + f'<div style="margin-top:auto">{picker}{KTOOL}{KBD}</div></div></div>', tab=False)
BACKSHEET = ('<div class="lscrim"></div><div class="lsheet" role="dialog" aria-label="Linked from"><div class="grab"></div>'
             '<b style="font-weight:500;font-size:17px">Linked from</b><div class="mh2">2 notes</div>'
             f'<div class="mi" style="height:42px">{ic("note")}Spring launch checklist</div>'
             f'<div class="mi" style="height:42px">{ic("note")}Weekly plan</div><div class="mh2">Planner · 1 task</div>'
             f'<div class="mi" style="height:42px">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div>'
             '<div class="mh2">Links in this note · 3</div>'
             f'<div class="mi" style="height:42px">{ic("cal")}Dinner with Priya<span class="k">Sat 18:30</span></div></div>')
p_back = phone(PBACK.replace("{status}", PSAVED) + '<div class="list pbody2">' + PEDIT.replace("{meta}", "Saved").replace("{tail}", "") + "</div>" + BACKSHEET, tab=False)
OVER = ('<div class="menu" style="right:14px;top:96px;width:200px" role="menu" aria-label="Notes menu">'
        f'<div class="mi">{ic("grid")}Show as grid</div><div class="mi">{ic("clock")}Sort: Edited</div>'
        f'<div class="mi">{ic("download")}Import notes</div><div class="msep"></div>'
        f'<div class="mi on">{ic("trash")}Trash<span class="k">3</span></div></div>')
p_over = phone(ptitle("Notes", "48 notes · Synced") + '<div class="list pbody2">' + SEARCH + chips()
               + "".join(noteli(n[0], n[1], pinned=n[4]) for n in NOTES[:6]) + "</div>" + OVER)
TROWS = [("Old packing list", "Deletes in 27 days"), ("Draft: launch email v1", "Deletes in 21 days"), ("Untitled", "Deletes in 10 days")]
p_trash = phone(f'<div class="pback">{ic("left")}Notes<span style="margin-left:auto"><span class="ghost sm">Empty</span></span></div>'
                + ptitle("Trash", "3 notes", more=False) + '<div class="list pbody2">'
                + f'<div class="banner" style="margin-bottom:8px">{ic("info")}Notes stay here 30 days, then they are deleted for good.</div>'
                + "".join(f'<div class="noteli" style="flex-direction:row;align-items:center;gap:10px"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px">'
                          f'<b>{t}</b><small>{d}</small></div><span class="ghost sm">Restore</span></div>' for t, d in TROWS)
                + '</div><div class="toast" style="left:16px;right:16px;bottom:96px"><span>' + ic("check2")
                + 'Restored “Old packing list”</span><div class="ta"><span class="ghost sm">Undo</span></div></div>')
FRAMES.append(sec("library-phone", "Phone: pinned, tags, swipe, note menu, links and Trash",
                  "The Notes tab keeps All, Pinned and Tags as chips; Tags opens a sheet and a picked tag becomes the chip. "
                  "Rows swipe to Pin or Trash. In a note, the menu and Linked from are sheets and [[ opens the picker above the keyboard. "
                  "Trash lives in the Notes menu because the tab bar is full.",
                  f'<div class="phones">{p_pinned}{p_tags}{p_trip}{p_swipe}{p_menu}{p_link}{p_back}{p_over}{p_trash}</div>'))

# ---------------------------------------------------------------- library-phone-states
CENTER = '<div class="list pbody2"><div class="lockc" style="margin:auto">{x}</div></div>'


def center(icon, title, p, acts, color=""):
    st = f";color:{color}" if color else ""
    return CENTER.replace("{x}", f'<span class="icb fill" style="width:44px;height:44px;border-radius:14px{st}">{ic(icon, False)}</span>'
                          f'<b>{title}</b><p>{p}</p>{acts}')


STEPS = ('<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:10px">'
         '<p class="t3" style="margin:0 0 4px">Every step is optional. You can come back to each one in Settings.</p>'
         f'<div class="card" style="gap:4px"><b style="font-weight:500;display:flex;gap:8px;align-items:center">{ic("check2")}Signed in as Sam</b>'
         '<small class="t3">One Orbyn account for all your apps</small></div>'
         '<div class="card" style="gap:6px"><b style="font-weight:500">Bring in your notes</b><small class="t3">From Markdown files. Your originals stay where they are.</small>'
         '<span style="display:flex;gap:6px"><span class="ghost sm">Skip</span><span class="btn sm">Import notes</span></span></div>'
         '<div class="card" style="gap:6px"><b style="font-weight:500">Sync your devices</b><small class="t3">Notes stay on this phone on the Free plan. Sync is part of Plus.</small>'
         '<span style="display:flex;gap:6px"><span class="ghost sm">Skip</span></span></div></div></div>')
s_first = phone(ptitle("Welcome", "Step 2 of 3", more=False) + STEPS, tab=False)
s_empty = phone(ptitle("Notes", "0 notes · Local", more=False)
                + center("note", "No notes yet", "Write your first note, or bring in what you already have. Notes are encrypted on this phone.",
                         f'<span class="btn">{ic("plus")}New note</span><span class="ghost sm">{ic("download")}Import notes</span>'))
s_load = phone(ptitle("Notes", "Opening your notes…", more=False) + '<div class="list pbody2" aria-busy="true">' + SEARCH
               + "".join(f'<div class="noteli"><span class="skel" style="width:{a}%"></span><span class="skel" style="width:{b}%;height:10px"></span></div>'
                         for a, b in [(60, 90), (45, 80), (70, 85), (50, 75), (62, 88)]) + "</div>")
s_err = phone(ptitle("Notes", "48 notes", more=False)
              + center("alert", "Couldn’t load notes", "Your notes are safe on this phone. Try again in a moment.",
                       '<span class="btn">Try again</span>', "var(--red)"))
s_lock = phone(PBACK.replace("{status}", "") + center("lock", "This note is locked",
                                                      "The text is hidden until you unlock it. Planner shows only the title.",
                                                      '<span class="btn">Unlock with Face ID</span><span class="link">Use passcode</span>'), tab=False)
s_conf = phone(PBACK.replace("{status}", f'<span class="fail" style="color:var(--amber-text)">{ic("alert")}Conflict</span>')
               + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:10px">'
               '<div class="banner warn" style="flex-direction:column;align-items:flex-start;gap:4px">'
               '<span style="display:inline-flex;align-items:center;gap:7px;color:var(--amber-text);font-weight:500"><span class="dot amber"></span>Needs you</span>'
               'This note was edited on this phone and on your Mac while offline.</div>'
               '<div class="card" style="gap:4px"><b style="font-weight:500">This iPhone</b><small class="t3">Edited 09:38</small><span>Book a hostel in Alfama near the tram</span><span>Pack the blue jacket</span></div>'
               '<div class="card" style="gap:4px"><b style="font-weight:500">Sam’s Mac</b><small class="t3">Edited 09:41</small><span>Book a hostel in Alfama, two beds</span></div>'
               '<p class="t3" style="margin:0">Keep both saves the Mac version as a copy. Nothing is deleted.</p>'
               '<span class="btn" style="justify-content:center">Keep both</span><span class="ghost" style="justify-content:center">Use this iPhone</span>'
               '<span class="ghost" style="justify-content:center">Use Mac</span></div></div>', tab=False)
s_save = phone(PBACK.replace("{status}", f'<span class="fail">{ic("alert")}Couldn’t save</span>')
               + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
               f'<div class="banner err" style="flex-direction:column;align-items:flex-start;gap:8px"><span>{ic("alert")} Couldn’t save. This phone is out of space, so the last 2 edits are only on screen.</span>'
               '<span style="display:flex;gap:6px"><span class="ghost sm">Copy text</span><span class="btn sm">Try again</span></span></div>'
               + PEDIT.replace("{meta}", "Not saved").replace("{tail}", "") + "</div></div>", tab=False)
FRAMES.append(sec("library-phone-states", "Phone: first run, empty, loading, errors, locked and conflict",
                  "The same states as the desktop, one column each. Every one says what happened and offers one next action.",
                  f'<div class="phones">{s_first}{s_empty}{s_load}{s_err}{s_lock}{s_conf}{s_save}</div>'))

# ---------------------------------------------------------------- insert after connect-planner
k, e = section("connect-planner")
s = s[:e] + "".join(FRAMES) + s[e:]

# ---------------------------------------------------------------- CSS
CSS = """/* library-gaps */
.phone.lrel{position:relative}
.rel>.lscrim,.phone>.lscrim{position:absolute;inset:0;background:rgba(0,0,0,.28);z-index:4}
.app[data-th="dark"] .lscrim,.app[data-th="dim"] .lscrim{background:rgba(0,0,0,.55)}
.lsheet{position:absolute;left:0;right:0;bottom:0;z-index:5;background:var(--main);border-radius:22px 22px 0 0;padding:8px 16px 30px;display:flex;flex-direction:column;gap:2px;box-shadow:0 -10px 40px rgba(0,0,0,.18),0 0 0 1px var(--line2)}
.rel>.lsheet{left:50%;width:520px;margin-left:-260px;padding-bottom:20px}
.lsheet .grab{width:36px;height:5px;border-radius:3px;background:var(--line2);margin:0 auto 8px}
.lsheet .mi .k{max-width:56%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.filters.lscroll{flex-wrap:nowrap;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent)}
.filters .pill .sw{margin-right:6px}
.filters .pill .ic{margin-left:4px}
.lswipe{display:flex;align-items:stretch;border-radius:10px;overflow:hidden;background:var(--raise)}
.lswipe>.noteli{background:var(--main);border-radius:0}
.lsact{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;width:66px;font-size:12px;color:var(--t1);background:var(--sel)}
.lsact.red{color:var(--red);background:var(--red-bg)}
"""
s = re.sub(r"/\* library-gaps \*/.*?(?=</style>)", "", s, count=1, flags=re.S)
i = s.find("</style>")
s = s[:i] + CSS + s[i:]

# ---------------------------------------------------------------- contents links
s = re.sub(r'<a href="#(?:%s)">[^<]*</a>' % "|".join(OWN), "", s)
LINKS = "".join(f'<a href="#{sid}">{re.search(r"<h2>(.*?)</h2>", f).group(1)}</a>' for sid, f in zip(OWN, FRAMES))
anchor = '<a href="#connect-planner">Connect Planner</a>'
assert anchor in s
s = s.replace(anchor, anchor + LINKS, 1)

open(PATH, "w", encoding="utf-8").write(s)
print("ok", len(s))
