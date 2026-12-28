"""Study home frames for artifacts/notes-subject-study.html: Today, Cards, Quizzes, History and the exam plan."""
import re

from notes_subjects_graph import pairs
from notes_subjects_lib import app, icon, phone, side, sw
from notes_subjects_space import btn

NAMES = {"bio": "Biology", "mat": "Maths"}
CELLS, BASICS = ("Cells and energy", "6 questions · 45 s a question"), ("Respiration basics", "5 questions · 5:00 timer")
WARM = ("Mixed warm-up", "5 questions across Respiration and Cells, from questions you already have.", "Start")


def pick(sid=""):
    mark = sw(sid) if sid else icon("cards")
    return f'<span class="lchip pick" role="combobox" tabindex="0" aria-label="Subject">{mark}{NAMES.get(sid, "All subjects")}{icon("down")}</span>'


def shell(tab, body, sid="bio", actions=None, over="", height=700, fresh=False):
    """Desktop Study window: title, subject, actions and the four tabs."""
    acts = btn("Make a quiz", "plus", "ghost" if tab in ("Today", "Cards") else "btn") if actions is None else actions
    tabs = "".join(f'<span class="tab2{" on" if t == tab else ""}" role="tab" tabindex="0" aria-selected="{str(t == tab).lower()}">{t}</span>'
                   for t in ("Today", "Cards", "Quizzes", "History"))
    head = (f'<div class="ph sph"><h3>Study</h3>{pick(sid)}<div class="acts"><span class="st planned">Planned</span>{acts}</div></div>'
            f'<div class="tabs2" role="tablist" aria-label="Study">{tabs}</div>')
    bar = side("study")
    if fresh:  # nothing to study yet, so the sidebar counts nothing
        bar = re.sub(r'<span class="n">[0-9]+ due</span>', "", bar)
    return app(bar, head + f'<div class="sbody">{body}</div>', over, height)


def mobile(tab, body, sid="bio", actions=None, over=""):
    acts = btn("Make a quiz", "plus") if actions is None else actions
    tabs = "".join(f'<span class="tab2{" on" if t == tab else ""}" role="tab" tabindex="0" aria-selected="{str(t == tab).lower()}">{t}</span>'
                   for t in ("Today", "Cards", "Quizzes", "History"))
    head = (f'<div class="shead"><div class="ttl">Study</div>{pick(sid)}</div><div class="pacts">{acts}</div>'
            f'<div class="tabs2" role="tablist" aria-label="Study">{tabs}</div>')
    return phone(head + f'<div class="pscroll"><div class="sbody">{body}</div></div>', "Study", over)


def line(title, sub, action="", extra="", focus=False):
    button = btn(action, "", "ghost sm" + (" focusring" if focus else "")) if action else ""
    return f'<div class="lrow"><div class="gg"><b>{title}</b><span class="t3">{sub}</span>{extra}</div>{button}</div>'


def sec(title, rows, end=""):
    return f'<div class="bh"><h4>{title}</h4><span class="t3">{end}</span></div>{rows}'


def today(sid="bio"):
    every = not sid
    dot = f"{sw('bio')} Biology · " if every else ""
    due, split = ("7", "Biology 5 · Maths 2") if every else ("5", "Respiration 3 · Cells 2")
    quiz_me = "" if every else btn("Quiz me on these", "", "outline")
    hero = (f'<div class="hero"><b>{due} cards due today</b><span class="t3">{split}</span><div>{btn(f"Study {due} cards", "", "btn focusring")}{quiz_me}</div></div>')
    suggested = sec("Suggested", line("Retry 3 questions from Cells and energy", f"{dot}You missed 3 of 6 on 23 Dec and haven’t tried since.", "Retry")
                    + line("You keep missing this: What do human muscle cells make from pyruvate when oxygen runs short?",
                           f"{dot}Missed 2 of 2 times, last on 26 Dec. Read the passage before trying again.", "Read it")
                    + line(WARM[0], dot + WARM[1], WARM[2]))
    exams = [line("Biology · 12 Feb 2027" if every else "12 Feb 2027", "In 46 days", "Plan")]
    if every:
        exams.append(line("Maths · 19 Feb 2027", "In 53 days", "Plan"))
    exams.append(line("Mock exam", "Timed. Answers come at the end.", "Set up"))
    saved = [("Algebra warm-up", f"{sw('mat')} Maths · 3 questions · No timer")] if every else []
    saved += [(t, dot + s) for t, s in (CELLS, BASICS)]
    right = sec("Exams", "".join(exams)) + '<div class="gap"></div>' + sec("Saved quizzes", "".join(line(t, s, "Start") for t, s in saved))
    return f'<div class="ov stov"><div>{hero}{suggested}</div><div class="up">{right}</div></div>'


CARDS = [("Where in the cell does glycolysis take place?", "Respiration · Cell respiration", "Today"),
         ("What is the final electron acceptor in aerobic respiration?", "Respiration · Chapter 5 - Respiration.pdf", "Today"),
         ("What do human muscle cells make from pyruvate when oxygen runs short?", "Respiration · Respiration worksheet", "Today"),
         ("Where in a cell are proteins made?", "Cells · Cell structure", "Today"),
         ("Which structure controls what enters and leaves a cell?", "Cells · Cell structure", "Today"),
         ("Where does the Krebs cycle take place in animal cells?", "Respiration · Krebs cycle explained", "1 Jan 2027"),
         ("Which structure do plant cells have that animal cells do not?", "Cells · Cell structure", "2 Jan 2027")]


def cards():
    steps = [("1. Cards from notes", "7 cards", btn("Make cards", "", "outline")), ("2. Review", "5 due", btn("Study 5", "", "btn sm")),
             ("3. Quiz", "5 due cards", btn("Quiz me on these", "", "outline") + btn("Use all 7", "", "bare")),
             ("4. Misses come back", "3 misses without a card", btn("Look at them", "", "outline"))]
    flow = "".join(f'<div class="stat"><small>{a}</small><b>{b}</b>{c}</div>' for a, b, c in steps)
    note = ('<p class="prop"><span class="st">Proposal</span> Miss a quiz question that has a card, and the card is due today. Right answers move nothing, '
            'and only your own grades change the spacing. <span class="link" role="button" tabindex="0">Change</span></p>')
    pills = "".join(f'<span class="pill{" on" if n == 0 else ""}" role="button" tabindex="0" aria-pressed="{str(n == 0).lower()}">{p}</span>'
                    for n, p in enumerate(("All 7", "Due 5", "New 0", "From quizzes 1"))) + f'<span class="lchip">All topics and decks{icon("down")}</span>'
    missed = '<span class="st info">Missed in Respiration basics, 26 Dec</span>'
    more = f'<span class="icb" role="button" tabindex="0" aria-label="More for this card">{icon("more", "")}</span>'
    rows = "".join(f'<div class="lrow"><div class="gg"><b>{q}</b><span class="t3">Basic · {m}</span>{missed if n == 2 else ""}</div><span class="t3">{d}</span>{more}</div>'
                   for n, (q, m, d) in enumerate(CARDS))
    days = "".join(f'<span><i style="height:{h}px"></i>{v or ""}<small>{d}</small></span>' for d, h, v in
                   (("Today", 60, 5), ("Tue", 2, 0), ("Wed", 2, 0), ("Thu", 2, 0), ("Fri", 14, 1), ("Sat", 14, 1), ("Sun", 2, 0)))
    return f'<div class="flow4">{flow}</div>{note}<div class="chipsrow">{pills}</div>{rows}{sec("Next 7 days", f"<div class=week>{days}</div>")}'


def quizzes():
    search = f'<div class="field">{icon("search")}<span>Search saved quizzes</span></div>'
    bar = f'<div class="chipsrow">{search}<span class="lchip">All topics{icon("down")}</span><span class="t3">2 quizzes</span></div>'
    more = f'<span class="icb" role="button" tabindex="0" aria-label="More">{icon("more", "")}</span>'
    rows = "".join(f'<div class="lrow"><div class="gg"><b>{t}</b><span class="t3">{m}</span><span class="t2">{last}</span></div>{btn("Start", "", "ghost sm")}{more}</div>'
                   for t, m, last in ((CELLS[0], CELLS[1] + " · Cells and Respiration", "Last score 3 of 6, 23 Dec"),
                                      (BASICS[0], BASICS[1] + " · Respiration", "Last score 4 of 5, 26 Dec")))
    return bar + rows


def chart(w=520):
    pts = [(58, 60, "20 Dec"), (w // 2, 50, "23 Dec"), (w - 40, 80, "26 Dec")]
    y = lambda v: 100 - v + 14
    grid = "".join(f'<line class="g-l" x1="34" y1="{y(v)}" x2="{w - 20}" y2="{y(v)}"/><text class="g-t" x="28" y="{y(v) + 4}" text-anchor="end">{v}%</text>' for v in (0, 50, 100))
    grid = grid.replace('x1="34"', 'x1="42"').replace('x="28"', 'x="36"')
    marks = "".join(f'<circle class="dotm" cx="{x}" cy="{y(v)}" r="4"/><text class="g-t hi" x="{x}" y="{y(v) - 10}" text-anchor="middle">{v}%</text>'
                    f'<text class="g-t" x="{x}" y="132" text-anchor="middle">{d}</text>' for x, v, d in pts)
    path = " ".join(f"{x},{y(v)}" for x, v, _ in pts)
    return (f'<svg class="chart" viewBox="0 0 {w} 138" role="img" aria-label="Biology score over three attempts: 60%, 50%, 80%">{grid}'
            f'<polyline class="trend" points="{path}"/>{marks}</svg>')


def history(w=520):
    bar = "".join(f'<span class="lchip">{t}{icon("down")}</span>' for t in ("All topics", "Quizzes and exams", "All dates"))
    results = "".join(f'<div class="lrow"><div class="gg"><b>{t}</b><span class="t3">{m}</span></div><span>{score} <span class="t3">{pct}</span></span>{btn("Review", "", "ghost sm")}</div>'
                      for t, m, score, pct in (("Respiration basics", "26 Dec, 18:00 · 2:56 used", "4 of 5", "80%"),
                                               ("Cells and energy", "23 Dec, 17:40 · 3:51 used · 1 not answered", "3 of 6", "50%"),
                                               ("Respiration basics", "20 Dec, 16:10 · 3:34 used", "3 of 5", "60%")))
    left = (sec("Results", results, "3 attempts") + '<div class="gap"></div>' + sec("Score over time", "")
            + f'<p class="t2">{sw("bio")} Biology: share right in 3 full attempts</p>{chart(w)}<p class="t3">These are different quizzes, so a lower score can mean harder questions.</p>')
    weak = line("Respiration", "7 of 13 right (54%), from 3 attempts", "Make a quiz",
                '<div class="prog" aria-label="54% right"><i style="width:54%"></i></div><span class="link" role="button" tabindex="0">See the 6 misses</span>')
    right = sec("Topics to work on", weak, "Under 70% right") + '<div class="gap"></div>' + sec("Flashcards this week", '<p class="none">No card reviews yet.</p>')
    return f'<div class="chipsrow">{bar}</div><div class="ov stov"><div>{left}</div><div class="up">{right}</div></div>'


def plan():
    head = (f'<div class="planh"><span class="icb" role="button" tabindex="0" aria-label="Back to Today">{icon("left")}</span><h4>Plan for Biology</h4>'
            '<span class="t3">Exam 12 Feb 2027, in 46 days</span></div><p class="t2">Topics you miss more come up more often. The last week mixes everything. '
            'The plan follows your results, and nothing is marked late.</p>')
    per = "".join(f'<span class="{"on" if n == 2 else ""}" role="button" tabindex="0" aria-pressed="{str(n == 2).lower()}">{n}</span>' for n in (1, 2, 3, 4))
    weeks = [("28 Dec to 3 Jan", "Respiration", "2 quizzes · 54% right so far · 7 cards due"),
             ("4 Jan to 10 Jan", "Cells", "2 quizzes · 100% right so far · Respiration worksheet due 8 Jan 2027"),
             ("11 Jan to 17 Jan", "Respiration", "2 quizzes"), ("18 Jan to 24 Jan", "Respiration", "2 quizzes"), ("25 Jan to 31 Jan", "Cells", "2 quizzes"),
             ("1 Feb to 7 Feb", "Respiration", "2 quizzes"), ("8 Feb to 11 Feb", "Mixed practice", "2 quizzes")]
    rows = "".join(f'<div class="lrow wk"><span class="t3">{d}</span><div class="gg"><b>{t}</b><span class="t3">{m}</span></div>{btn("Make a quiz", "", "btn sm") if n == 0 else ""}</div>'
                   for n, (d, t, m) in enumerate(weeks))
    return (f'<div class="plan">{head}<div class="fld"><label>Quizzes a week</label><span class="segx" role="group" aria-label="Quizzes a week">{per}</span></div>{rows}'
            '<p class="t3">Genetics has no material, so it isn’t in the plan. <span class="link" role="button" tabindex="0">Add some</span></p></div>')


def nothing():
    hero = ('<div class="hero"><b>Nothing to study yet</b><span class="t3">You have 14 materials in 3 subjects. Make a quiz or some cards from them. '
            f'You check every question before it is saved.</span><div>{btn("Make a quiz", "", "btn focusring")}{btn("Make cards", "", "outline")}{btn("Import cards", "", "outline")}</div></div>')
    exams = sec("Exams", line("Biology · 12 Feb 2027", "In 46 days", "Plan") + line("Maths · 19 Feb 2027", "In 53 days", "Plan")
                + line("Mock exam", "Save at least 3 questions first.", "Make a quiz"))
    return f'<div class="ov stov"><div>{hero}</div><div class="up">{exams}</div></div>'


CSS = """
.ph.sph .acts{align-items:center}
.pick{height:30px;gap:8px;font-size:12.5px}.pick .sw{width:8px;height:8px}
.sbody{padding:16px 28px 28px;min-height:0;flex:1;overflow-y:auto;scrollbar-width:none}
.sbody .ov{padding:0}.phone .sbody{padding:14px 16px 22px;overflow:visible;flex:none}.phone .stov .up{order:0}
.phone .shead{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:0 16px 6px;flex:none}.phone .shead .ttl{padding:8px 4px}
.phone .shead .pick{height:40px}
.hero{display:flex;flex-direction:column;gap:6px;background:var(--raise);border-radius:12px;padding:18px 20px;margin-bottom:22px}
.hero>b{font-size:18px;font-weight:500}.hero>div{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}.phone .hero .btn,.phone .hero .outline{height:44px}
.sbody .lrow .gg{gap:1px}.sbody .lrow b{font-weight:500}.sbody .lrow .st,.sbody .lrow .link{align-self:flex-start}.sbody .lrow .prog{margin:6px 0;max-width:220px}
.phone .sbody .lrow .ghost,.phone .sbody .lrow .btn{height:44px}
.gap{height:22px}
.flow4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.flow4 .stat{display:flex;flex-direction:column;align-items:flex-start;gap:6px}.flow4 .stat b{margin:0;font-size:15px}
.phone .flow4{grid-template-columns:repeat(2,minmax(0,1fr))}
.prop{color:var(--t3);font-size:12px;margin:10px 0 18px}
.chipsrow{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:10px}.chipsrow .field{height:30px;gap:8px;width:220px;font-size:12.5px}
.week{display:flex;align-items:flex-end;gap:8px;height:100px}.week span{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;font-size:11.5px;color:var(--t3)}
.week i{width:100%;background:var(--t1);border-radius:4px 4px 0 0}
.chart{display:block;width:100%;max-width:520px}.chart .g-t{stroke:none}.trend{fill:none;stroke:var(--t1);stroke-width:1.5}.dotm{fill:var(--t1)}
.planh{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.planh h4{margin:0;font-size:16px;font-weight:500}
.plan{display:flex;flex-direction:column;gap:12px;max-width:640px}.plan p{margin:0}.plan .segx{align-self:flex-start}
.sbody .lrow.wk>span{width:110px;flex:none;font-size:12px}
"""


def frames():
    return pairs([
        ("study-today", "Study: today, one subject", "Planned. Cards due, a suggested next step with its reason, saved quizzes and the exam date. "
         "Choosing another subject changes everything on the page.", shell("Today", today()), mobile("Today", today())),
        ("study-today-all", "Study: today, all subjects", "Planned. Every row says which subject it belongs to.",
         shell("Today", today(""), "", height=760), mobile("Today", today(""), "")),
        ("study-cards", "Study: cards", "Planned. Cards go from notes to review to a quiz and back. Grades stay Again, Hard, Good and Easy, as in Study today. "
         "Whether a missed quiz question brings its card back today is still a proposal.",
         shell("Cards", cards(), actions=btn("Add card", "plus"), height=920), mobile("Cards", cards(), actions=btn("Add card", "plus"))),
        ("study-quizzes", "Study: saved quizzes", "Planned. Quizzes saved for this subject, with the last score.",
         shell("Quizzes", quizzes(), actions=btn("New mock exam") + btn("Make a quiz", "plus", "btn")),
         mobile("Quizzes", quizzes(), actions=btn("New mock exam") + btn("Make a quiz", "plus", "btn"))),
        ("study-history", "Study: history", "Planned. Past scores by date and topic. A topic under 70% right after three or more answers needs work.",
         shell("History", history(), height=760), mobile("History", history(330))),
        ("study-plan", "Study: exam plan", "Planned. Topics spread over the weeks before the exam. Nothing is marked late.",
         shell("Today", plan(), height=760), mobile("Today", plan())),
        ("study-empty", "Study: nothing yet", "Planned. Materials exist but no cards or quizzes do.",
         shell("Today", nothing(), "", fresh=True), mobile("Today", nothing(), "")),
    ])
