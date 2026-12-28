"""Quiz builder frames for artifacts/notes-subject-study.html: choose a source, ask before AI reads, check the questions, finish."""
from notes_subject_study_home import pick
from notes_subjects_graph import pairs
from notes_subjects_lib import app, back, frame, icon, phone, side
from notes_subjects_space import btn, dialog

MATS = [("note", "Cell respiration", "Note · 27 Dec · Respiration", "3 questions"), ("note", "Cell structure", "Note · 14 Dec · Cells", "6 questions"),
        ("doc", "Chapter 5 - Respiration.pdf", "PDF · 19 Dec · Respiration, Cells", "5 questions"),
        ("link", "Krebs cycle explained", "Link · 17 Dec · Respiration", "2 questions"), ("todo", "Respiration worksheet", "Homework · 18 Dec · Respiration", "3 questions")]
DUE = [("Where in the cell does glycolysis take place?", "Cytoplasm · Cell respiration"),
       ("What is the final electron acceptor in aerobic respiration?", "Oxygen · Chapter 5 - Respiration"),
       ("What do human muscle cells make from pyruvate when oxygen runs short?", "Lactate · Respiration worksheet")]


def icb(ic, label):
    return f'<span class="icb" role="button" tabindex="0" aria-label="{label}">{icon(ic)}</span>'


def box(on):
    return f'<span class="check{" done" if on else ""}" role="checkbox" tabindex="0" aria-checked="{str(on).lower()}"></span>'


def seg(label, names, on, cls="segx"):
    spans = "".join(f'<span class="{("on" if n == on else "") if cls == "segx" else ("pill on" if n == on else "pill")}" role="button" tabindex="0" '
                    f'aria-pressed="{str(n == on).lower()}">{n}</span>' for n in names)
    return f'<span class="{cls}" role="group" aria-label="{label}">{spans}</span>'


def steps(on):
    return '<div class="steps3" aria-label="Steps">' + "<i></i>".join(
        f'<span{" class=on aria-current=step" if s == on else ""}>{s}</span>' for s in ("Source", "Questions", "Finish")) + "</div>"


def head(title, on, sub="", subject=True):
    extra = pick("bio") if subject else f'<span class="sub">{sub}</span>'
    return (f'<div class="ph sph">{icb("left", "Back")}<h3>{title}</h3>{extra}<div class="acts"><span class="st planned">Planned</span></div></div>{steps(on)}')


def desk(title, on, body, dock="", over="", sub="", subject=True, chat="", height=700):
    foot = f'<div class="dock2">{dock}</div>' if dock else ""
    main = f'<div class="bmain">{head(title, on, sub, subject)}<div class="sbody">{body}</div>{foot}</div>'
    if chat:
        main = f'<div class="bwrap">{main}<aside class="panel chatp" aria-label="Change with chat">{chat}</aside></div>'
    return app(side("study"), main, over, height)


def mobile(title, body, dock="", over=""):
    foot = f'<div class="dock2">{dock}</div>' if dock else ""
    return phone(back("Study", "") + f'<div class="ttl">{title}</div><div class="pscroll"><div class="sbody">{body}</div></div>{foot}', "", over)


def summary(label, big, sub, mix=True):
    bars = ('<div class="mix" aria-hidden="true"><i style="flex:8"></i><i style="flex:7"></i><i style="flex:4"></i></div><span class="t3">8 easy · 7 medium · 4 hard</span>'
            if mix else "")
    level = (f'<div class="fld"><label>Level</label>{seg("Level", ("Easy", "Mixed", "Hard"), "Mixed")}<small class="hint">Easy and medium. You can change this later.</small></div>'
             f'<div class="fld"><label>How many</label><span class="stepper">{icb("minus", "Fewer")}<b>{5 if big != "Up to 2" else 2}</b>{icb("plus", "More")}</span></div>') if mix else ""
    return f'<div class="card summ"><b>Selected</b><span class="t3">{label}</span><strong>{big}</strong><span class="t3">{sub}</span>{bars}{level}</div>'


def pickrow(on, ic, name, meta, right):
    mark = icon(ic, "") if ic else ""
    return f'<div class="lrow">{box(on)}{mark}<div class="gg"><b>{name}</b><span class="t3">{meta}</span></div><span class="t3">{right}</span></div>'


def source(how, side_card, rows):
    tabs = seg("What should it cover?", ("Topics", "Notes", "By date", "Flashcards"), how)
    return f'<div class="bsrc"><div><h4>What should it cover?</h4>{tabs}{rows}</div>{side_card}</div>'


def topics():
    rows = (pickrow(True, "", "Cells", "2 materials", "7 questions") + pickrow(True, "", "Respiration", "4 materials", "12 questions")
            + pickrow(False, "", "Genetics", "Nothing covers this yet", "No questions yet"))
    return source("Topics", summary("Cells, Respiration", "Up to 15", "questions at this level"), f'<h5>Topics in Biology</h5>{rows}')


def notes():
    rows = "".join(pickrow(False, i, n, m, r) for i, n, m, r in MATS)
    return source("Notes", summary("No materials", "0", "questions possible", False), f'<h5>Notes and materials in Biology</h5>{rows}')


def by_date():
    dots = "".join(f'<i style="left:{x}%"></i>' for x in (4, 22, 30, 41, 55, 93))
    line = (f'{seg("Range", ("Last 7 days", "Last 14 days", "Last 30 days"), "Last 7 days", "chipsrow")}<div class="timeline" aria-label="22 to 28 Dec selected">'
            f'<span class="range"></span>{dots}</div><div class="tlabels"><span>13 Dec</span><span>18 Dec</span><span>23 Dec</span><span>Today</span></div>'
            '<p class="t3">Drag across the days, or move either end. Each dot is a note or material.</p>'
            '<div class="dates"><div class="fld"><label>From</label><div class="inp">22/12/2026</div></div><div class="fld"><label>To</label><div class="inp">28/12/2026</div></div></div>')
    rows = '<h5>1 material from 22 to 28 Dec</h5>' + pickrow(True, "note", "Cell respiration", "Note · 27 Dec · Respiration", "3 questions")
    return source("By date", summary("22 to 28 Dec · 1 material", "Up to 2", "questions at this level"), line + rows)


def from_cards():
    example = ('<h5>How a card becomes a question</h5><p class="t3">The front becomes the question. The back becomes the right answer.</p><div class="c2q">'
               '<div class="card"><span class="t3">Flashcard · due</span><b>Where in the cell does glycolysis take place?</b><span class="ans">Cytoplasm</span></div>'
               f'{icon("right")}<div class="card"><span class="t3">Multiple choice question</span><b>Where in the cell does glycolysis take place?</b>'
               '<span class="opt2 ok">Cytoplasm<small>From the back of your card</small></span>' + '<span class="opt2 t3">Wrong answer, added by AI</span>' * 3 + "</div></div>")
    rows = "<h5>Cards to use</h5>" + "".join(pickrow(True, "", q, m, "Due") for q, m in DUE)
    pills = seg("Which cards", ("Due now (5)", "All cards (7)"), "Due now (5)", "chipsrow")
    return source("Flashcards", summary("5 flashcards", "5 questions", "One from each card.", False), pills + example + rows)


def make_dock(note="Nothing is read until you allow it.", label="Make 5 questions", warn=False, off=False):
    return f'<span class="{"warn" if warn else "t3"}" role="status">{note}</span>{btn(label, "", "btn lg dis" if off else "btn lg focusring")}'


def ask(small_screen):
    items = "".join(f'<li>{n} <span class="t3">{k}</span></li>' for n, k in (("Cell respiration", "Note"), ("Cell structure", "Note"),
                                                                             ("Chapter 5 - Respiration.pdf", "PDF"), ("Krebs cycle explained", "Link"), ("Respiration worksheet", "Homework")))
    where = "".join(f'<div class="choice" role="radio" tabindex="0" aria-checked="false"><span class="radio"></span><div><b>{a}</b><small>{b}</small></div></div>' for a, b in (
        ("On this device", "The text stays here. Slower, and needs a model download first."),
        ("Your own agent", "The text and your chat messages are sent to your agent’s provider, who can read them. Orbyn can’t see them and doesn’t pay for it.")))
    body = (f'<div class="askb"><p>{icon("eye")}It will read the text of</p><ul>{items}</ul><small class="t3">Only for questions on Cells and Respiration. Nothing else in Biology, '
            'and no other subject. For the link, only the saved copy. For homework, the worksheet, not your answers.</small></div>'
            f'<b>Where should it be read?</b>{where}<p>{icon("lock")}It only writes questions. It can’t change your notes or cards. You can edit or remove any question.</p>'
            '<small class="t3">This covers this quiz only. You will be asked again next time.</small>')
    return dialog("Let AI read 5 materials?", body, btn("Not now") + btn("Allow and make 5 questions", "", "btn dis"), small_screen, 480)


def making(failed=False):
    names = [("Read " + m[1]) for m in MATS] + ["Write 5 questions", "Match each one to its source"]
    rows = "".join(f'<li>{"<span class=spin></span>" if n == 0 else "<span class=radio></span>"}{t}</li>' for n, t in enumerate(names))
    if failed:
        return (f'<div class="banner err" role="alert">{icon("alert")}<span><b>The model on this device stopped.</b> Nothing was added. Your choices are still here.</span>'
                f'<div class="end">{btn("Change source")}{btn("Try again", "", "btn focusring")}</div></div>')
    return ('<div class="making"><p class="t2">Reading on this device. Nothing leaves it. Nothing is saved until you finish.</p>'
            f'<div class="prog" role="progressbar" aria-label="Progress" aria-valuenow="0"><i style="width:8%"></i></div><ul>{rows}</ul>{btn("Cancel", "", "ghost focusring")}</div>')


def options(opts, right):
    return '<div class="opts4">' + "".join(
        f'<span class="opt2{" ok" if n == right else ""}"><i>{"ABCD"[n]}</i>{o}{"<small>" + icon("check2") + "Answer</small>" if n == right else ""}</span>'
        for n, o in enumerate(opts)) + "</div>"


Q1 = ("Where in the cell does glycolysis take place?", ("Mitochondrial matrix", "Inner mitochondrial membrane", "Cytoplasm", "Nucleus"), 2)
Q2 = ("Where in a cell are proteins made?", ("Lysosomes", "Ribosomes", "Vacuoles", "Centrioles"), 1)
HARD = ("A cell makes large amounts of protein to send outside. Which set of parts would you expect to be well developed?",
        ("Cell wall and vacuole", "Smooth ER and centrioles", "Nucleus only", "Rough ER, Golgi apparatus and mitochondria"), 3)


def qcard(n, topic, question, src, quote=""):
    text, opts, right = question
    passage = f'<blockquote>{quote}</blockquote>' if quote else ""
    return (f'<div class="qcard"><div class="qtop"><b>{n}</b><span class="lchip">Easy{icon("down")}</span><span class="t3">{topic} · You have this flashcard</span></div>'
            f'<b>{text}</b>{options(opts, right)}<span class="t3">{icon("doc")}{src}</span>{passage}'
            f'<div class="qacts">{btn("Why, and the source text", "", "bare")}<span></span>{btn("Remove", "", "ghost sm")}{btn("Swap", "", "ghost sm")}{btn("Edit", "", "ghost sm")}</div></div>')


def checking():
    tools = f'<div class="chipsrow">{btn("Shuffle")}{btn("Set levels")}{btn("Undo", "undo", "ghost dis")}</div>'
    return (tools + '<div class="banner">AI can be wrong. Edit, swap or remove anything that looks off.</div>'
            + qcard(1, "Respiration", Q1, "Cell respiration · Paragraph 1",
                    "Glycolysis happens in the cytoplasm. It splits one glucose molecule into two molecules of pyruvate and does not need oxygen.")
            + qcard(2, "Cells", Q2, "Cell structure · Paragraph 2"))


def proposed():
    old = f'<div class="was"><span class="t3">Now · Easy · Cells</span><span>{Q2[0]}</span><span class="t3">Answer: Ribosomes</span></div>'
    new = (f'<div class="new"><span><b>Proposed</b> <span class="t3">Easy → Hard · Cells</span></span><b>{HARD[0]}</b>{options(HARD[1], HARD[2])}'
           f'<span class="t3">{icon("doc")}Cell structure · Paragraphs 2 and 3</span></div>')
    return (f'<div class="banner prop2"><span><b>1 proposed change.</b> Nothing has changed yet.</span><div class="end">{btn("Discard", "", "ghost sm")}</div></div>'
            f'<div class="qcard"><div class="qtop"><b>2</b><span class="use">{box(True)}Use this change</span></div>{old}{new}'
            '<span class="t3">The new question has no flashcard. Your card stays as it is.</span></div>')


def chat(changed):
    top = '<div class="chath"><b>Change with chat</b><span class="t3">Runs on this device. Reads only this quiz’s source.</span></div>'
    if changed:
        log = ('<div class="chatlog"><span class="you">make question 2 harder</span><p>I found 1 harder question to replace question 2.</p>'
               f'<div class="chipsrow">{btn("See changes", "", "ghost sm")}{btn("Discard", "", "ghost sm")}{btn("Apply", "", "btn sm focusring")}</div></div>')
        chips = ""
    else:
        log = '<div class="chatlog"><p>Tell me what to change. I’ll show it on the questions first, and you decide.</p></div>'
        chips = '<div class="chipsrow">' + "".join(f'<span class="pill" role="button" tabindex="0">{c}</span>' for c in
                                                   ("Make these harder", "Less recall, more why", "Mix 2 easy, 2 hard", "More about the Krebs cycle")) + "</div>"
    return f'{top}{log}{chips}<div class="field askf" role="textbox" tabindex="0"><span>Ask for a change</span>{btn("Send", "", "ghost sm")}</div>'


def finish():
    name = '<div class="fld focus"><label>Quiz name</label><div class="inp">Cells and Respiration quiz<span class="caret"></span></div></div>'
    timer = (f'<div class="fld"><label>Timer</label>{seg("Timer", ("Off", "Whole quiz", "Per question"), "Per question")}{seg("Seconds", ("15 s", "30 s", "45 s", "1 min"), "45 s")}'
             '<small class="hint">Up to 3:45 in all. When a question’s time ends it closes and the next one opens.</small></div>')
    shown = f'<div class="fld"><label>Show the right answer</label>{seg("Show the right answer", ("After each question", "At the end"), "After each question")}</div>'
    shuffle = ('<div class="fld"><label>On every attempt</label>' + "".join(f'<div class="lrow">{box(True)}<div class="gg"><span>{t}</span></div></div>'
                                                                           for t in ("Shuffle questions", "Shuffle answers")) + "</div>")
    return f'<div class="fin">{name}{timer}{shown}{shuffle}</div>'


CSS = """
.bwrap{flex:1;min-height:0;display:flex}.bmain{flex:1;min-width:0;min-height:0;display:flex;flex-direction:column}
.steps3{display:flex;align-items:center;gap:10px;padding:0 28px 6px;font-size:12px;color:var(--t3)}.steps3 i{width:18px;height:1px;background:var(--line2)}.steps3 .on{color:var(--t1);font-weight:500}
.dock2{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 28px;border-top:1px solid var(--line);flex:none;background:var(--main)}
.dock2 .warn{color:var(--amber-text)}.phone .dock2{flex-direction:column;align-items:stretch;gap:8px;padding:10px 16px 16px;text-align:center}.phone .dock2 button{height:44px;justify-content:center}
.bsrc{display:grid;grid-template-columns:minmax(0,1fr) 230px;gap:24px;align-items:start}.phone .bsrc{grid-template-columns:minmax(0,1fr)}
.bsrc h4,.making ul,.askb ul{margin:0}.bsrc h4{font-size:13px;font-weight:500;margin-bottom:8px}.bsrc h5{margin:16px 0 4px;font-size:12px;font-weight:500}.bsrc p{margin:4px 0 8px}
.sbody .lrow>.check,.sbody .lrow>.ic{flex:none}
.summ{gap:4px;padding:16px}.summ strong{font-size:24px;font-weight:500;margin-top:6px}.summ .fld{margin-top:10px}.summ .segx{align-self:flex-start}
.mix{display:flex;gap:2px;height:4px}.mix i{background:var(--t1);border-radius:2px}.mix i:first-child{opacity:.3}.mix i:nth-child(2){opacity:.6}
.stepper{display:flex;align-items:center;gap:12px}
.timeline{position:relative;height:30px;margin-top:10px;background:var(--raise);border-radius:8px}.timeline i{position:absolute;top:12px;width:6px;height:6px;border-radius:50%;background:var(--t2)}
.timeline .range{position:absolute;top:0;bottom:0;left:60%;right:0;background:var(--sel);box-shadow:inset 0 0 0 1.5px var(--t1);border-radius:8px}
.tlabels{display:flex;justify-content:space-between;font-size:11px;color:var(--t3);padding-top:4px}.dates{display:flex;gap:10px}.dates .fld{width:150px}
.c2q{display:grid;grid-template-columns:minmax(0,1fr) 16px minmax(0,1fr);gap:8px;align-items:center}.phone .c2q{grid-template-columns:minmax(0,1fr)}.phone .c2q>.ic{justify-self:center;transform:rotate(90deg)}
.c2q .ans{color:var(--green)}
.opt2{display:flex;align-items:center;gap:8px;min-height:32px;padding:4px 10px;border-radius:8px;box-shadow:inset 0 0 0 1px var(--line2)}.opt2 i{font-style:normal;color:var(--t3)}
.opt2 small{margin-left:auto;display:inline-flex;align-items:center;gap:4px;font-size:11.5px;color:var(--t1);white-space:nowrap}.opt2 small .ic{color:var(--green)}.opt2.ok{box-shadow:inset 0 0 0 1.5px var(--green);background:var(--green-bg)}
.opts4{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.phone .opts4{grid-template-columns:minmax(0,1fr)}
.askb p{margin:0}.askb ul{padding-left:22px;line-height:1.7}.dlg p .ic,.sheetb p .ic{margin-right:6px;vertical-align:-2px}
.dlg .btn.dis,.sheetb .btn.dis{opacity:.4}.phone .sheetb.dlgs{max-height:92%;overflow-y:auto;gap:10px}
.making{display:flex;flex-direction:column;gap:14px;max-width:560px}.making p{margin:0}.making ul{list-style:none;padding:0;display:flex;flex-direction:column;gap:10px}.making li{display:flex;align-items:center;gap:10px}
.making .ghost{align-self:flex-start}.phone .making .ghost{align-self:stretch;height:44px;justify-content:center}.banner .end button{flex:none}.phone .banner{flex-wrap:wrap}
.qcard{display:flex;flex-direction:column;gap:8px;border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-top:10px}.qtop{display:flex;align-items:center;gap:10px}
.qcard .ic{vertical-align:-2px;margin-right:4px}.qcard blockquote{margin:0;padding-left:10px;border-left:2px solid var(--line2);color:var(--t2);font-size:12.5px}
.qacts{display:flex;flex-wrap:wrap;align-items:center;gap:6px}.qacts>span{flex:1}.phone .qacts button{height:40px}
.was,.new{display:flex;flex-direction:column;gap:6px;border-radius:10px;padding:10px 12px;background:var(--raise)}.new{background:var(--blue-bg);box-shadow:inset 0 0 0 1px var(--blue)}
.use{margin-left:auto;display:inline-flex;align-items:center;gap:8px}.prop2{margin-bottom:4px}
.panel.chatp{width:290px;padding:16px 14px;gap:12px}.chath{display:flex;flex-direction:column;gap:2px}.chatlog{flex:1;display:flex;flex-direction:column;gap:10px}.chatlog p{margin:0;color:var(--t2)}
.chatlog .you{align-self:flex-end}.field.askf{gap:8px;justify-content:space-between;height:40px;flex:none;padding-right:6px}.chatp .chipsrow{margin:0}
.sbody~.toast,.app .bmain~.toast,.app>.toast{bottom:76px}.phone>.toast{bottom:204px}.phone .sheetb.chatsheet{z-index:7}.sheetb.chatsheet .chatlog{min-height:120px}
.fin{display:flex;flex-direction:column;gap:16px;max-width:460px}.fin .segx{align-self:flex-start}.fin .fld .lrow{min-height:38px}
.phone .fin .segx{max-width:100%;flex-wrap:wrap}.phone .sbody .chipsrow .ghost{height:40px}
"""


def frames():
    def plain(fid, title, note, build, dock, mdock=None, height=700):
        return (fid, title, note, desk("New quiz", "Source", build, dock, height=height), mobile("New quiz", build, mdock or dock))

    cancelled = '<div class="toast" role="status">Cancelled. Nothing was added.</div>'
    bare_dock = btn("Change with chat") + btn("Continue with 5 questions", "", "btn lg")
    saved_dock = '<span class="t3">Nothing is saved until you finish.</span>' + btn("Continue with 5 questions", "", "btn lg")
    apply_dock = '<span class="t3" role="status">Your questions stay as they are until you apply.</span>' + btn("Apply 1 change", "", "btn lg")
    out = pairs([
        plain("quiz-source-topics", "New quiz: by topic", "Planned. Only this subject’s topics. The count says what the material supports.", topics(), make_dock()),
        plain("quiz-source-notes", "New quiz: chosen notes", "Planned. Notes, PDFs, links and homework of this subject. With none chosen there is nothing to make.",
              notes(), make_dock("Choose at least one material.", "Make questions", off=True)),
        plain("quiz-source-date", "New quiz: by date", "Planned. A date range on a timeline, with From and To for keyboard and screen reader users.",
              by_date(), make_dock(label="Make 2 questions"), height=760),
        plain("quiz-source-cards", "New quiz: from flashcards", "Planned. A card’s back is the right answer; AI adds the wrong ones. Cards are never changed.",
              from_cards(), make_dock("AI adds the wrong answers. You can change them.", "Turn 5 cards into questions"), height=920),
        ("quiz-ask", "Ask before AI reads", "Planned. Says what will be read and where. On this device or your own agent, never Orbyn’s servers. "
         "Neither is picked for you, and the button waits for a choice.", desk("New quiz", "Source", topics(), make_dock(), ask(False)),
         mobile("New quiz", topics(), make_dock(), ask(True))),
        ("quiz-making", "Making questions", "Planned. Each material is listed as it is read. Cancel is always there.",
         desk("Making questions", "Source", making(), sub="Biology", subject=False), mobile("Making questions", making())),
        ("quiz-cancelled", "Making questions: cancelled", "Planned. Back to the source with the choices kept. With your own agent the message adds that "
         "text already sent stays with its provider.", desk("New quiz", "Source", topics(), make_dock(), cancelled),
         mobile("New quiz", topics(), make_dock(), cancelled)),
        ("quiz-failed", "Making questions: failed", "Planned. Red, because it failed. Nothing was added.",
         desk("Making questions", "Source", making(True), sub="Biology", subject=False), mobile("Making questions", making(True))),
        plain("quiz-not-enough", "New quiz: not enough material", "Planned. Amber, because the person must choose more or ask for fewer.", by_date(),
              make_dock("Not enough here for 10. It supports 2.", "Make 2 questions", warn=True), height=760),
        ("quiz-check", "Check the questions", "Planned. Every question shows the passage it came from and can be edited, swapped or removed. Nothing is saved yet.",
         desk("Your questions", "Questions", checking(), saved_dock, sub="5 questions · 3 easy, 2 medium", subject=False, chat=chat(False), height=860),
         mobile("Your questions", checking(), bare_dock)),
        ("quiz-chat", "Change with chat: before and after", "Planned. The change is shown beside what is there now. Apply or discard; nothing changes until then.",
         desk("Your questions", "Questions", proposed(), apply_dock, sub="5 questions · 3 easy, 2 medium", subject=False, chat=chat(True), height=760),
         mobile("Your questions", proposed(), apply_dock)),
        ("quiz-finish", "Name and set up", "Planned. A name, the timer, when answers show and shuffling. Then save for later or start.",
         desk("Name and set up", "Finish", finish(), btn("Save for later") + btn("Save and start now", "", "btn lg focusring"), sub="5 questions · Biology",
              subject=False, height=760),
         mobile("Name and set up", finish(), btn("Save for later") + btn("Save and start now", "", "btn lg focusring"))),
    ])
    sheet = f'<div class="scrim"></div><div class="sheetb chatsheet" role="dialog" aria-label="Change with chat">{chat(True)}</div>'
    out.insert(-2, frame("quiz-chat-sheet-phone", "Phone: change with chat", "Planned. The chat opens as a sheet; See changes closes it on the before and after.",
                         mobile("Your questions", proposed(), apply_dock, sheet)))
    return out
