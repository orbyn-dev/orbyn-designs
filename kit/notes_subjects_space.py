"""One subject's pages for artifacts/notes-subjects.html: overview, materials, a PDF beside notes, homework and moving an item."""
from notes_subjects_graph import pairs
from notes_subjects_lib import app, back, icon, phone, side, sw

KINDS = {"note": "note", "pdf": "doc", "link": "link", "homework": "todo"}
NOTE = ("note", "Cell respiration", "Cells break glucose down in stages and store the energy as ATP. Most of it happens inside the…", ("key term", "exam"), 1)
STRUCTURE = ("note", "Cell structure", "A cell is a small, busy room. Each part has one main job.", ("key term",), 2)
PDF = ("pdf", "Chapter 5 - Respiration.pdf", "3.1 MB · Has notes", ("exam",), 1)
LINK = ("link", "Krebs cycle explained", "learnbio.example · Link only", (), 0)
WORK = ("homework", "Respiration worksheet", "Due 8 Jan 2027 · In 11 days", (), 1)
DONE = ("homework", "Label a cell diagram", "Done", (), 0)


def check(done):
    cls = "check done" if done else "check"
    return f'<span class="{cls}" role="checkbox" tabindex="0" aria-checked="{str(done).lower()}" aria-label="Done"></span>'


def btn(label, ic="", cls="ghost"):
    return f'<button class="{cls}">{icon(ic) if ic else ""}{label}</button>'


def tabs(on):
    items = "".join(f'<span class="tab2{" on" if t == on else ""}" role="tab" tabindex="0" aria-selected="{str(t == on).lower()}">{t}</span>'
                    for t in ("Overview", "Materials"))
    return f'<div class="tabs2" role="tablist" aria-label="Biology">{items}</div>'


def title():
    return f'<span class="subj" role="button" tabindex="0" aria-label="Biology, switch subject">{sw("bio")}<h3>Biology</h3>{icon("down")}</span>'


def desk(on, body, over="", due=("5 due", "2 due"), height=700):
    acts = btn("Graph", "graph") + btn("Practise", "cards") + btn("Add", "plus", "btn")
    head = f'<div class="ph sph">{title()}<span class="st planned">Planned</span><div class="acts">{acts}</div></div>{tabs(on)}'
    bar = side("bio", tags=True).replace("5 due", due[0]).replace("2 due", due[1])
    return app(bar, head + body, over, height)


def small(on, body, over=""):
    acts = btn("Graph", "graph") + btn("Practise", "cards") + btn("Add", "plus", "btn")
    head = back("Notes", "search", "Search Biology") + f'<div class="sph">{title()}</div><div class="pacts">{acts}</div>{tabs(on)}'
    return phone(head + f'<div class="pscroll">{body}</div>', over=over)


def fact(label, big, sub="", action="", lead=""):
    extra = f'<span class="t3">{sub}</span>' if sub else ""
    return f'<div class="fact">{lead}<div class="gg"><span class="t3">{label}</span><b>{big}</b>{extra}</div>{action}</div>'


def topic_row(name, meta, action):
    return f'<div class="lrow"><div class="gg"><button>{name}</button><span class="t3">{meta}</span></div>{btn(action, "", "bare")}</div>'


def overview():
    last = ('<div class="bh"><h4>Continue last note</h4></div><button class="cont"><b>Cell respiration</b>'
            '<span>Cells break glucose down in stages and store the energy as ATP. Most of it happens inside the mitochondria.</span>'
            '<small>Respiration · Edited yesterday</small></button>')
    topics = (f'<div class="bh"><h4>Topics</h4>{btn("New topic", "plus", "bare")}</div>' + topic_row("Cells", "1 item · 2 due", "Practise")
              + topic_row("Respiration", "4 items · 3 due", "Practise") + topic_row("Genetics", "Nothing yet", "Add"))
    coming = ('<div class="bh"><h4>Coming up</h4></div>' + fact("Exam", "12 Feb 2027", "In 46 days", btn("Change", "", "bare"))
              + fact("Cards due", "5", action=btn("Practise", "", "bare"))
              + fact("Homework due next", "Respiration worksheet", "8 Jan 2027 · In 11 days", lead=check(False))
              + f'<p class="scope">{icon("lock")}Biology doesn’t link to your other subjects.</p>')
    return f'<div class="ov"><div>{last}{topics}</div><div class="up">{coming}</div></div>'


def row(item, focus=False):
    kind, name, extra, tags, due = item
    meta = "".join(f"<span>#{t}</span>" for t in tags) + (f"<span>{due} due</span>" if due else "")
    lead = check(item == DONE) if kind == "homework" else icon(KINDS[kind], "")
    cls = "item" + (" done" if item == DONE else "")
    return (f'<div class="{cls}">{lead}<button class="open{" focusring" if focus else ""}"><b>{name}</b><small>{extra}</small><span class="mt">{meta}</span></button>'
            f'<span class="icb" role="button" tabindex="0" aria-label="More for {name}">{icon("more", "")}</span></div>')


def topic(name, rows):
    add = f'<span class="icb" role="button" tabindex="0" aria-label="Add to {name}">{icon("plus")}</span>'
    practise = btn("Practise", "", "bare") if rows else ""
    body = "".join(rows) or '<p class="none">Nothing here yet.</p>'
    return f'<div class="topic"><div class="bh"><h4>{name}<span class="t3">{len(rows) or ""}</span></h4><div>{practise}{add}</div></div>{body}</div>'


def filters(on, counts):
    names = ("All", "Notes", "PDFs", "Links", "Homework")
    pills = "".join(f'<span class="pill{" on" if n == on else ""}" role="button" tabindex="0" aria-pressed="{str(n == on).lower()}">{n} {c}</span>'
                    for n, c in zip(names, counts))
    return f'<div class="filters" role="group" aria-label="Filter materials">{pills}{btn("New topic", "plus", "bare")}</div>'


def materials(moved=False, focus=True):
    respiration = [] if moved else [row(NOTE, focus)]
    respiration += [row(PDF), row(LINK), row(WORK)]
    counts = (4, 1, 1, 1, 1) if moved else (5, 2, 1, 1, 1)
    return (filters("All", counts) + '<div class="mats">' + topic("Cells", [row(STRUCTURE)]) + topic("Respiration", respiration)
            + topic("Genetics", []) + "</div>")


def homework_list():
    return filters("Homework", (6, 2, 1, 1, 2)) + '<div class="mats">' + topic("Cells", [row(DONE)]) + topic("Respiration", [row(WORK, True)]) + "</div>"


def empty():
    options = "".join(btn(label, ic) for ic, label in (("note", "Write a note"), ("doc", "Add a PDF"), ("link", "Save a link"), ("todo", "Add homework")))
    return ('<div class="sempty"><h4>Nothing in Biology yet</h4><p class="t3">Add your first material. It stays in Biology.</p>'
            f'<div class="opts">{options}</div></div>')


def crumbs(name, what, small_screen=False):
    saved = f'<span class="status">{icon("check2")}Saved</span>'
    more = f'<span class="icb" role="button" tabindex="0" aria-label="More for {name}">{icon("more", "")}</span>'
    practise = btn("Practise" + ("" if small_screen else what), "cards")
    where = (f'<button class="bare focusring">{icon("left")}Biology</button>' if small_screen else
             f'<button class="bare">{icon("left")}Biology</button><span>/</span><button class="bare">Respiration</button><span>/</span><b>{name}</b>')
    return f'<div class="chrome"><nav aria-label="Location">{where}</nav>{saved}{practise}{more}</div>'


def tool(*extra):
    names = (("undo", "Undo"), ("heading", "Heading"), ("bold", "Bold"), ("italic", "Italic"), ("list", "List"), ("listnum", "Numbered list"),
             ("todo", "To-do"), ("quote", "Quote"))
    icons = "".join(f'<span class="icb" role="button" tabindex="0" aria-label="{label}">{icon(i)}</span>' for i, label in names)
    return f'<div class="tool" role="toolbar" aria-label="Formatting">{icons}{btn("Link", "link", "bare")}{"".join(extra)}</div>'


def pdf_view(small_screen=False):
    chip = f'<span class="lchip">{icon("folder")}Respiration</span>'
    view = "".join(f'<span class="{"on" if v == "Both" else ""}" role="button" tabindex="0" aria-pressed="{str(v == "Both").lower()}">{v}</span>'
                   for v in ("Both", "PDF", "Notes"))
    pager = (f'<div class="pbar"><span class="icb" role="button" aria-label="Previous page">{icon("left")}</span><span>Page 1 of 3</span>'
             f'<span class="icb" role="button" aria-label="Next page">{icon("right")}</span>{btn("Quote in notes", "quote", "bare sp")}</div>')
    paper = ('<div class="paper"><h5>5.1 Why cells need energy in small steps</h5><p>Burning glucose in a flame gives out all its energy in one go, mostly as heat. '
             'A cell could not use that. Instead it takes glucose apart through a chain of small reactions, and saves part of the energy at each step.</p>'
             '<p>The energy is saved in a molecule called ATP. Think of ATP as small change: easy to carry, and accepted everywhere in the cell.</p>'
             '<div class="fig"><b>glucose + oxygen</b> → <b>carbon dioxide + water</b> + <b>ATP</b></div>'
             '<p>This process is called aerobic respiration, because it uses oxygen.</p></div>')
    page = lambda n: f'<span class="lchip">{icon("doc")}Page {n}</span>'
    notes = (f'<div class="prose"><h5>Reading notes</h5><p>{page(1)} Energy is released in small steps, not all at once.</p>'
             f'<p>{page(2)} Compare the three places with <span class="lchip">{icon("note")}Cell respiration</span>.<span class="caret"></span></p></div>')
    foot = (f'<div class="pfoot"><button>{icon("left")}Previous: Cell respiration</button><button>Next: Krebs cycle explained{icon("right")}</button></div>')
    return (crumbs("Chapter 5 - Respiration.pdf", " this PDF", small_screen)
            + f'<div class="pbar">{chip}<span class="segx sp" role="group" aria-label="Show">{view}</span></div>'
            f'<div class="pdf"><div class="pview" aria-label="PDF">{pager}<div class="pages">{paper}</div></div>'
            f'<div class="pnotes" aria-label="Notes on this PDF">{tool(btn("Page link", "doc", "bare"))}{notes}{foot}</div></div>')


def pdf_frames():
    return (app(side("bio", tags=True), pdf_view()),
            phone(f'<div class="pdfp">{pdf_view(True)}</div>'))


def dialog(head, body, actions, small_screen=False, width=480):
    inner = (f'<div class="dh"><h4>{head}</h4><span class="icb" role="button" tabindex="0" aria-label="Close">{icon("x")}</span></div>{body}'
             f'<div class="acts">{actions}</div>')
    if small_screen:
        return f'<div class="scrim"></div><div class="sheetb dlgs" role="dialog" aria-label="{head}">{inner}</div>'
    return f'<div class="scrim"><div class="dlg" role="dialog" aria-label="{head}" style="width:{width}px">{inner}</div></div>'


def failed(head, text, again, small_screen):
    kinds = "".join(f'<span class="{"on" if k == "PDF" else ""}" role="button" tabindex="0" aria-pressed="{str(k == "PDF").lower()}">{k}</span>'
                    for k in ("PDF", "Link", "Homework"))
    body = f'<span class="segx types" role="group" aria-label="Type">{kinds}</span><div class="box bad" role="alert"><b>{head}</b><span>{text}</span></div>'
    return dialog("Add to Biology", body, btn("Close") + btn(again, "", "btn focusring"), small_screen)


def failed_frames(head, text, again):
    return (desk("Materials", materials(focus=False), failed(head, text, again, False)),
            small("Materials", materials(focus=False), failed(head, text, again, True)))


def field(label, value, chevron=True):
    return f'<div class="fld"><label>{label}</label><div class="inp" role="combobox" tabindex="0">{value}{icon("down", "sm sp") if chevron else ""}</div></div>'


def meta_chips():
    return f'<div class="meta"><span class="lchip">{icon("folder")}Respiration</span><span class="lchip">{icon("plus")}Tag</span></div>'


def homework_view(small_screen=False):
    status = ('<div class="fld"><label>Status</label><span class="segx" role="group" aria-label="Status"><span class="on" role="button" tabindex="0" aria-pressed="true">To do</span>'
              '<span role="button" tabindex="0" aria-pressed="false">Done</span></span></div>')
    attached = "".join(f'<div class="lrow">{icon(i, "")}<div class="gg"><button>{n}</button></div><span class="icb" role="button" tabindex="0" aria-label="Remove {n}">{icon("x")}</span></div>'
                       for i, n in (("doc", "Chapter 5 - Respiration.pdf"), ("note", "Cell respiration")))
    return (crumbs("Respiration worksheet", "", small_screen) + '<div class="hwp"><h4 class="big">Respiration worksheet</h4>'
            f'<div class="hw">{status}{field("Due date", "08/01/2027", False)}<span class="t3">In 11 days</span></div>{meta_chips()}'
            f'<div class="bh"><h4>Materials for this homework</h4>{btn("Attach", "plus", "bare")}</div>{attached}'
            '<div class="bh"><h4>Notes</h4></div><p class="t2">Questions 1 to 8. Show the word equation in question 3.</p></div>')


def move_dialog(small_screen):
    impact = "".join(f'<div>{icon(i)}<span>{text}</span></div>' for i, text in (
        ("link", "<b>4 links will be removed.</b> “Krebs cycle explained”, “Cell structure”, “Chapter 5 - Respiration.pdf” stay in Biology. The words stay as plain text."),
        ("todo", "<b>It will be detached from 1 homework item:</b> “Respiration worksheet”."),
        ("cards", "<b>1 card will move with it</b>, 1 due now. Its review dates stay the same."),
        ("hash", "<b>Tags</b> #key term, #exam will become Maths tags.")))
    body = (f'<p>“Cell respiration” will leave Biology.</p>{field("Subject", sw("mat") + "Maths")}{field("Topic", "No topic")}<div class="box impact">{impact}</div>')
    return dialog("Move to another subject", body, btn("Cancel") + btn("Move to Maths", "", "btn"), small_screen)


def move_frames():
    return (desk("Materials", materials(focus=False), move_dialog(False), height=760),
            small("Materials", materials(focus=False), move_dialog(True)))


def moved_frames():
    toast = (f'<div class="toast" role="status">Moved to Maths.<span class="ta">{btn("Undo", "", "ghost sm focusring")}'
             f'<span class="icb" role="button" tabindex="0" aria-label="Dismiss">{icon("x")}</span></span></div>')
    body = materials(moved=True, focus=False)
    desktop = desk("Materials", body, toast, due=("4 due", "3 due"))
    for tag in ("key term", "exam"):
        desktop = desktop.replace(f'{tag}<span class="n">2</span>', f'{tag}<span class="n">1</span>')
    return desktop, small("Materials", body, toast)


def search(small_screen):
    hits = "".join(f'<div class="nav{" on" if n == 0 else ""}" role="option" aria-selected="{str(n == 0).lower()}">{icon(i, "")}<span>{name}<small>{sub}</small></span></div>'
                   for n, (i, name, sub) in enumerate((("link", "Krebs cycle explained", "Link · Respiration"), ("note", "Cell respiration", "Note · Respiration"))))
    body = (f'<div class="field focus" role="combobox" tabindex="0">cycle<span class="caret"></span></div><p class="scope">{icon("lock")}Searching Biology only. '
            f'To search another subject, switch to it first.</p><div class="sres" role="listbox">{hits}</div>')
    return dialog("Search Biology", body, "", small_screen)


CSS = """
.bare{display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 8px;border-radius:8px;color:var(--t2);font-size:12.5px;white-space:nowrap}
.sph{align-items:center;gap:10px}.subj{display:inline-flex;align-items:center;gap:9px}.sph .subj h3{font-size:22px;margin:0;font-weight:500}.sph .sw{width:10px;height:10px}
.ph.sph{padding:20px 28px 10px}
.tabs2 .tab2{font-size:12.5px}.phone .tabs2{padding:0 16px 8px;flex:none}.phone .tab2{height:40px}
.phone .sph{padding:4px 20px 8px}.pacts{display:flex;gap:6px;padding:0 16px 8px;flex:none}.pacts button{flex:1;justify-content:center;height:44px}
.bh{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:32px;margin-bottom:2px}
.bh h4{margin:0;font-size:13.5px;font-weight:500;color:var(--t1)}.bh h4 .t3{margin-left:6px;font-size:12px;font-weight:400}
.ov{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(250px,1fr);gap:36px;padding:18px 28px 28px}
.app .cont,.phone .cont{display:flex;flex-direction:column;gap:6px;width:100%;background:var(--raise);border-radius:12px;padding:16px 18px;margin-bottom:22px}
.cont b{font-size:18px;font-weight:500}.cont span{color:var(--t2);line-height:1.6}.cont small{color:var(--t3);font-size:12px}
.lrow,.fact{display:flex;align-items:center;gap:12px;min-height:46px;border-top:1px solid var(--line)}.app .lrow,.phone .lrow{padding:6px 0}
.lrow:last-child,.fact:last-of-type{border-bottom:1px solid var(--line)}.lrow .gg,.fact .gg{flex:1;min-width:0;display:flex;flex-direction:column}
.fact{align-items:flex-start;padding:11px 0}.fact b{font-size:18px;font-weight:500}.fact .check{margin-top:2px;flex:none}
.scope{display:flex;gap:8px;align-items:center;color:var(--t3);font-size:12.5px;margin:14px 0 0}
.phone .ov{grid-template-columns:minmax(0,1fr);gap:22px;padding:14px 16px}.phone .ov .up{order:-1}
.app .filters:has(>.bare){flex-wrap:wrap;padding:14px 28px 4px;align-items:center}.app .filters .bare{margin-left:auto}
.phone .filters .bare{flex:none;height:40px}.mats{padding:6px 28px 24px;min-height:0;overflow-y:auto;scrollbar-width:none}.phone .mats{padding:6px 16px 20px;overflow:visible}
.topic{margin-top:10px}.topic .bh div{display:flex;gap:2px}
.item{display:flex;align-items:center;gap:10px;min-height:48px;border-top:1px solid var(--line)}.item>.check{flex:none;margin:0 1px}.item>.ic{color:var(--t3);margin:0 1px}
.app .item .open,.phone .item .open{flex:1;min-width:0;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 12px;padding:6px 8px;border-radius:8px}
.item .open b{font-weight:500;font-size:13.5px}.item small{grid-column:1;color:var(--t3);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.item .mt{grid-column:2;grid-row:1/3;align-self:center;display:flex;gap:12px;color:var(--t3);font-size:12px}
.item .open.focusring{outline-offset:-2px}
.item.done b{color:var(--t3);text-decoration:line-through}
.phone .item .open{grid-template-columns:minmax(0,1fr)}.phone .item .mt{grid-column:1;grid-row:auto}.phone .item small{white-space:normal}
.none{margin:0;color:var(--t3);border-top:1px solid var(--line);min-height:44px;display:flex;align-items:center}
.sempty{margin:auto;text-align:center;max-width:520px;padding:24px}.sempty h4{margin:0 0 4px;font-size:18px;font-weight:500}.sempty p{margin:0}
.sempty .opts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:18px}.app .sempty .opts button,.phone .sempty .opts button{height:52px;border-radius:12px}
.chrome{display:flex;align-items:center;gap:8px;min-height:50px;padding:8px 14px 8px 16px;border-bottom:1px solid var(--line);flex:none}
.chrome nav{flex:1;min-width:0;display:flex;align-items:center;gap:4px;color:var(--t3)}.chrome nav b{font-weight:400;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pbar{display:flex;align-items:center;gap:6px;min-height:42px;padding:4px 14px;border-bottom:1px solid var(--line);flex:none;font-size:12px;color:var(--t2)}.sp{margin-left:auto}
.pdf{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);flex:1;min-height:0}
.pview{display:flex;flex-direction:column;min-height:0;background:var(--raise)}.pages{flex:1;min-height:0;overflow-y:auto;scrollbar-width:none;padding:18px}
.app,.phone{--paper:#fff}.app[data-th="dark"],.app[data-th="dim"],.phone[data-th="dark"],.phone[data-th="dim"]{--paper:#e8e8e5}
.paper{background:var(--paper);color:#1c1c1c;padding:30px 34px;box-shadow:0 1px 4px rgba(0,0,0,.14);font:13.5px/1.65 Georgia,"Times New Roman",serif}
.paper h5{margin:0 0 10px;font-size:17px}.paper p{margin:0 0 11px}.paper .fig{border:1px solid #8886;padding:10px;margin:10px 0;font:12px var(--sans);text-align:center}.paper .fig b{font-weight:500}
.pnotes{display:flex;flex-direction:column;min-width:0;min-height:0;border-left:1px solid var(--line)}
.tool{display:flex;flex-wrap:wrap;gap:2px;padding:5px 12px;border-bottom:1px solid var(--line);flex:none}
.prose{flex:1;min-height:0;overflow-y:auto;scrollbar-width:none;padding:18px 22px;color:var(--t2);font-size:14px;line-height:1.9}.prose h5{margin:0 0 6px;font-size:17px;font-weight:500;color:var(--t1)}.prose p{margin:0 0 10px}
.pfoot{display:flex;justify-content:space-between;gap:8px;padding:8px 14px;border-top:1px solid var(--line);flex:none;font-size:12px}.pfoot button{display:inline-flex;align-items:center;gap:6px}
.phone .pdfp{flex:1;min-height:0;display:flex;flex-direction:column;background:var(--main)}.phone .chrome{padding:6px 8px}
.phone .pdf{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1.1fr) minmax(0,1fr)}.phone .pnotes{border-left:0;border-top:1px solid var(--line2)}
.phone .pages{padding:10px}.phone .paper{padding:20px}.phone .tool{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.phone .tool>*{flex:none}
.phone .tool .icb{width:40px;height:40px}.phone .pfoot button{min-height:40px;font-size:11.5px}
.dlg .dh,.sheetb .dh{display:flex;align-items:center;justify-content:space-between}
.dlg .box,.sheetb .box{background:var(--raise);border-radius:12px;padding:12px 14px}.box.bad{display:flex;flex-direction:column;gap:4px;color:var(--red)}
.dlg .box.bad,.sheetb .box.bad{background:var(--red-bg)}.app:not([data-th="dark"]):not([data-th="dim"]) .box.bad,.phone:not([data-th="dark"]):not([data-th="dim"]) .box.bad{color:#b02020}
.box.bad b{font-weight:500}.types{align-self:flex-start}
.impact{display:flex;flex-direction:column;gap:10px}.impact div{display:flex;gap:10px}.impact .ic{margin-top:3px;color:var(--t3)}.impact b{font-weight:500}
.dlg p,.sheetb p{margin:0}.fld .inp .sw{margin-right:2px}
.hwp{padding:28px 40px;max-width:700px;width:100%;margin:0 auto;display:flex;flex-direction:column;gap:8px;min-height:0;overflow-y:auto;scrollbar-width:none}
.hwp .big{margin:0;font-size:26px;font-weight:500;letter-spacing:-.02em}.hwp p{margin:0}
.hw{display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px;margin:8px 0}.hw .fld{width:170px}.hw>.t3{padding-bottom:10px}.hw .segx{align-self:flex-start;padding:4px}
.meta{display:flex;gap:6px;margin-bottom:12px}.phone .hwp{padding:18px 16px;overflow:visible}
.sres{display:flex;flex-direction:column;gap:2px}.sres .nav{height:auto;min-height:44px}.sres small{display:block;color:var(--t3);font-size:11.5px}
.phone .toast{left:16px;right:16px;bottom:90px;min-width:0}
.phone .sheetb .segx,.phone .hw .segx{margin:0}.phone .pbar .segx{margin:0 0 0 auto}
.dlg .acts:empty,.sheetb .acts:empty{display:none}
"""


def frames():
    return pairs([
        ("subject-overview", "Subject: overview", "Planned. The last note, the topics and what is coming up. A subject is a page inside the "
         "workspace: the sidebar rows are not a switcher for workspaces.", desk("Overview", overview()), small("Overview", overview())),
        ("subject-materials", "Subject: materials by topic", "Planned. Notes, PDFs, links and homework grouped by topic, with a filter for each type. "
         "Tags belong to this subject only.", desk("Materials", materials(), height=740), small("Materials", materials())),
        ("subject-empty", "Subject: nothing yet", "Planned. Four ways to add the first material.", desk("Overview", empty()), small("Overview", empty())),
        ("subject-pdf", "Subject: a PDF beside its notes", "Planned. Read and write together. Page links jump back to the page; Show picks "
         "both, the PDF or the notes. On phone the notes sit under the PDF.", *pdf_frames()),
        ("subject-pdf-unreadable", "Subject: a PDF that cannot be read", "Planned. Nothing is added and the person can pick another file.",
         *failed_frames("Couldn’t read Scan_0231.pdf", "The file is damaged or has a password. Nothing was added.", "Choose another file")),
        ("subject-storage-full", "Subject: storage full", "Planned. Red, because adding failed. Nothing is added and existing materials are untouched.",
         *failed_frames("Not enough space for Chapter 6 - Genetics.pdf", "Nothing was added. Free up space on this device, then try again.", "Try again")),
        ("subject-homework", "Subject: homework due and done", "Planned. A due date while it is to do; done work is ticked and struck through.",
         desk("Materials", homework_list()), small("Materials", homework_list())),
        ("subject-homework-item", "Subject: one homework", "Planned. Status, due date, the materials it needs and notes.",
         app(side("bio", tags=True), homework_view()), phone(f'<div class="pdfp">{homework_view(True)}</div>')),
        ("subject-move", "Subject: move an item", "Planned. Before anything moves, the dialog says which links, homework, cards and tags change.",
         *move_frames()),
        ("subject-move-undo", "Subject: moved, with undo", "Planned. Undo puts the item, its links and its cards back.", *moved_frames()),
        ("subject-search", "Subject: search", "Planned. ⌘K and the search button only return this subject’s items.",
         desk("Overview", overview(), search(False)), small("Overview", overview(), search(True))),
    ])
