"""A new note with its subject and sources, for artifacts/notes-subjects.html."""
from notes_subjects_graph import pairs
from notes_subjects_lib import app, frame, icon, phone, side, sw
from notes_subjects_space import btn, dialog

SOURCES = [("doc", "Chapter 5 - Respiration.pdf", "PDF"), ("link", "Krebs cycle explained", "Link"), ("note", "Cell respiration", "Note"),
           ("note", "Cell structure", "Note"), ("todo", "Respiration worksheet", "Homework")]
TITLE = "How cells release energy"


def button(ic, label):
    return f'<span class="icb" role="button" tabindex="0" aria-label="{label}" title="{label}">{icon(ic)}</span>'


def rows(items, added=0, focus=False):
    out = "".join(f'<button class="prow{" focusring" if focus and n == 0 else ""}">{icon(i)}<b>{name}</b><span>{"Added" if n < added else kind}</span></button>'
                  for n, (i, name, kind) in enumerate(items))
    return f'<h5>In Biology</h5>{out}'


def picker(results, typed=""):
    value = f'{typed}<span class="caret"></span>' if typed else '<span class="t3">Search or paste a link</span>'
    return (f'<div class="field{" focus" if typed else ""}" role="searchbox" tabindex="0" aria-label="Search Biology or paste a link">{icon("search")}{value}</div>'
            f'{btn("Upload a PDF", "plus")}<div>{results}</div>')


def attached(items):
    return "".join(f'<div class="srow2">{icon(i)}<div><b>{name}</b><small>{meta}</small></div>{button("link", f"Link {name} in the text")}'
                   f'{button("x", f"Remove {name}")}</div>' for i, name, meta in items)


def panel_body(items=(), typed="", results=None, focus=False):
    head = f'Sources<span class="t3">{len(items) or ""}</span>'
    above = f'<div>{attached(items)}</div>' if items else '<p class="t3">Add the PDFs and links this note is about.</p>'
    left = [s for s in SOURCES if s[1] not in [i[1] for i in items]]
    return f'<div class="srh"><h4>{head}</h4>{button("x", "Hide sources")}</div>{above}{picker(results if results is not None else rows(left, focus=focus), typed)}'


def editor(filled, subject="bio", off=False):
    name = {"bio": "Biology", "mat": "Maths"}[subject]
    topic = "Respiration" if filled else "No topic"
    picks = (f'<div class="meta"><span class="lchip" role="combobox" tabindex="0" aria-label="Subject">{sw(subject)}{name}{icon("down")}</span>'
             f'<span class="lchip" role="combobox" tabindex="0" aria-label="Topic">{topic}{icon("down")}</span></div>')
    if not filled:
        return f'<h4 class="t3">Title</h4>{picks}<p class="t3"><span class="caret"></span>Write here. Type [[ to link a source.</p>'
    ref = lambda i, label: label if off else f'<span class="lchip">{icon(i)}{label}</span>'
    return (f'<h4>{TITLE}</h4>{picks}<p>Cells break glucose down in stages, so the energy comes out in small steps.</p>'
            f'<p>The best diagram is in {ref("link", "Krebs cycle explained")} and the full version is in {ref("doc", "Chapter 5 - Respiration.pdf")}.</p>')


FULL = [("doc", "Chapter 5 - Respiration.pdf", "PDF · 3.1 MB"), ("link", "Krebs cycle explained", "Link")]


def bar(filled, count, saved):
    name = TITLE if filled else "New note"
    state = "Saved on this device" if saved else "Not saved yet"
    sources = btn(f"Sources {count}" if count else "Sources", "clip")
    return (f'<div class="hdr nbar"><span class="hm">{sw("bio")}Biology<span>/</span><b>{name}</b></span>'
            f'<span class="status" role="status">{state}</span>{sources}</div>')


def desk(filled=False, panel=None, over="", items=None, toast="", reading=False):
    items = (FULL if filled else []) if items is None else items
    body = panel if panel is not None else panel_body(items)
    main = (bar(filled, len(items), filled) + f'<div class="nwork"><div class="ed">{editor(filled)}</div>'
            f'<aside class="panel spanel{" read" if reading else ""}" aria-label="Sources">{body}</aside></div>{over}')
    return app(side("bio"), main, toast)


def small(filled=False, sheet="", items=None, toast="", over=""):
    items = (FULL if filled else []) if items is None else items
    saved = "Saved" if filled else "Not saved yet"
    head = (f'<div class="pback">{icon("left")}Biology<span class="status" role="status">{saved}</span>'
            f'{btn("Sources " + str(len(items)) if items else "Sources", "clip")}</div>')
    sheet_html = f'<div class="scrim"></div><div class="sheetb spanel" role="dialog" aria-label="Sources">{sheet}</div>' if sheet else ""
    return phone(f'{head}<div class="ed">{editor(filled)}</div>', tab=None, over=sheet_html + over + toast)


def reading():
    paras = ("Respiration is split across the cell. Glycolysis runs in the cytoplasm, and the Krebs cycle runs in the matrix of the mitochondrion.",
             "The electron transport chain sits on the folded inner membrane. More folds mean more room to make ATP.",
             "Oxygen collects the used electrons at the end of the chain and forms water.")
    body = "".join(f'<div class="para"><p>{p}</p>{btn("Quote in note", "", "ghost sm" + (" focusring" if n == 0 else ""))}</div>' for n, p in enumerate(paras))
    return (f'<div class="srh">{button("left", "Back to sources")}<h4>Chapter 5 - Respiration.pdf</h4></div>'
            f'<div class="page2"><h5>Three stages, three places</h5>{body}</div>')


def link_picker(small_screen):
    body = picker(rows(SOURCES, 2, focus=True), "")
    return dialog("Link in text", f'<div class="spanel inner">{body}</div>', "", small_screen, width=460)


def confirm(small_screen):
    return dialog("Move to Maths?", "<p>2 sources stay in Biology and will be removed from this note. Your text moves.</p>",
                  btn("Cancel") + btn("Move note", "", "btn focusring"), small_screen, width=460)


CSS = """
.nbar{padding:10px 16px 8px 22px}.nbar .hm{min-width:0;margin-right:auto}.nbar .hm b{font-weight:400;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nwork{flex:1;min-height:0;display:flex}.nwork>.ed{flex:1;min-width:0;max-width:none;padding:24px 40px}
.ed h4.t3{color:var(--t3)}.ed .meta .lchip{height:28px;border-radius:999px;padding:0 11px;color:var(--t2)}.ed .lchip .sw{width:8px;height:8px}
.panel.spanel{width:320px;padding:4px 16px 20px;gap:10px;overflow-y:auto;scrollbar-width:none}.panel.spanel.read{width:440px}
.spanel p{margin:0}.srh{display:flex;align-items:center;gap:8px;min-height:40px;flex:none}.srh h4{margin:0;font-size:13px;font-weight:500}.srh h4 .t3{margin-left:6px;font-weight:400}
.srh h4+.icb{margin-left:auto}
.spanel .field{gap:8px;flex:none}.spanel .ghost,.sheetb .spanel .ghost{justify-content:center;flex:none}
.spanel h5{margin:4px 0 2px;font-size:12px;font-weight:400;color:var(--t3)}
.app .prow,.phone .prow{display:flex;align-items:center;gap:10px;width:100%;min-height:40px;padding:4px 6px;border-radius:8px}
.prow small{display:block;color:var(--t3);font-weight:400}.prow b{flex:1;min-width:0;font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.prow span{color:var(--t3);font-size:12px}
.srow2{display:flex;align-items:center;gap:8px;min-height:46px;border-top:1px solid var(--line)}.srow2:last-child{border-bottom:1px solid var(--line)}
.srow2>div{flex:1;min-width:0}.srow2 b,.srow2 small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:500}.srow2 small{font-weight:400;color:var(--t3);font-size:12px}
.page2{color:var(--t2);line-height:1.65}.page2 h5{margin:6px 0 8px;font-size:16px;color:var(--t1);font-weight:500}.para{margin-bottom:12px}
.drop{position:absolute;inset:8px;border:1.5px dashed var(--t2);border-radius:12px;background:color-mix(in srgb,var(--main) 90%,transparent);display:grid;place-items:center;font-size:16px;font-weight:500;z-index:6}
.spanel.inner{display:flex;flex-direction:column;gap:10px}
.sheet:has(>.drop){position:relative}.phone .sheetb.spanel{z-index:7}
.phone .pback .status{margin-left:auto}.phone .pback .ghost{height:44px;border-radius:12px}.phone .pback{height:52px;flex:none}
.phone .ed{flex:1;min-height:0;background:var(--main);padding:18px 20px}.phone .ed h4{font-size:24px}.phone .ed .meta .lchip{height:40px;font-size:13px}
.phone .sheetb.spanel{max-height:78%;overflow-y:auto;scrollbar-width:none;gap:8px}.phone .sheetb .prow{min-height:48px}
.phone .spanel .field,.phone .spanel .ghost{height:44px}.phone .spanel .icb{width:44px;height:44px}
"""


def frames():
    blank_phone = small()
    link_results = (f'<button class="prow focusring">{icon("link")}<b>Save this link<small>learnbio.example/atp</small></b><span></span></button>')
    added = FULL + [("doc", "Chapter 6 - Genetics.pdf", "PDF · 5.4 MB")]
    toast = f'<div class="toast" role="status">Removed from this note. Still in Biology.<span class="ta">{btn("Undo", "", "ghost sm focusring")}</span></div>'
    kept = FULL[:1]
    out = pairs([
        ("note-new", "New note in a subject", "Planned. Started from Biology, so the subject is filled in. Sources lists only Biology’s items. "
         "Nothing is saved until there is a title, text or a source.", desk(panel=panel_body(focus=True)), blank_phone),
        ("note-sources", "New note: with sources", "Planned. Attached sources sit at the top with Link in text and Remove. Links in the text are chips.",
         desk(True), small(True, sheet=panel_body(FULL))),
        ("note-link-picker", "New note: link a source with [[", "Planned. Typing [[ opens the picker for this subject only. "
         "Choosing an item adds the chip and lists it as a source.", desk(True, over=link_picker(False)), small(True, over=link_picker(True))),
        ("note-attach-link", "New note: attach a link", "Planned. A pasted address offers Save this link. Only the link is saved.",
         desk(panel=panel_body(typed="https://learnbio.example/atp", results=link_results)),
         small(sheet=panel_body(typed="learnbio.example/atp", results=link_results))),
        ("note-attach-pdf", "New note: attach a PDF", "Planned. Upload a PDF without leaving the note; it joins the subject and this note.",
         desk(True, items=added), small(True, items=added, sheet=panel_body(added))),
        ("note-source-open", "New note: read a source", "Planned. A source opens in the panel. Quote in note adds the paragraph with its source.",
         desk(True, panel=reading(), reading=True), small(True, sheet=reading())),
        ("note-source-removed", "New note: source removed", "Planned. It leaves the note, not the subject. Undo puts it back.",
         desk(True, items=kept, toast=toast), small(True, items=kept, toast=toast)),
        ("note-change-subject", "New note: change subject", "Planned. Links never cross subjects, so sources stay behind. The dialog says how many.",
         desk(True, over=confirm(False)), small(True, over=confirm(True))),
    ])
    out.insert(10, frame("note-drop", "New note: drop a PDF", "Planned. Desktop and web. Dragging files over the note shows where to drop them.",
                         desk(over='<div class="drop">Drop PDFs to add them</div>')))
    out.insert(2, frame("note-new-sources-phone", "Phone: new note, sources open", "Planned. Sources opens as a bottom sheet with the same list.",
                        small(sheet=panel_body())))
    return out
