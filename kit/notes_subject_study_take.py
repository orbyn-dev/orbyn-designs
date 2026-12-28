"""Quiz taking frames for artifacts/notes-subject-study.html: question, hint, feedback, pause, leave, score and review.

The clock is plain text that changes once a second. It has no ring, bar, colour change or other animation.
"""
from notes_subject_study_builder import box, icb, seg
from notes_subjects_graph import pairs
from notes_subjects_lib import app, back, icon, phone, side
from notes_subjects_space import btn


def window(main, over="", height=700):
    """A test fills the window: no sidebar, as in the card review."""
    lights = '<div class="lights"><i></i><i></i><i></i></div>'
    return f'<div class="app" style="height:{height}px"><div class="tb">{lights}</div><main class="sheet flat">{main}</main>{over}</div>'


def topbar(title, n, of, clock, extra="", small=False):
    tools = "" if small else (icb("eye", "Hide the timer") + (icb("pause", "Pause") if "exam" not in title.lower() else "") + icb("keyboard", "Keyboard help"))
    name = "" if small else f"<span>{title}</span>"
    timer = f'<span class="clock" role="timer" aria-label="{clock} left">{icon("clock")}{clock}</span>' if clock else ""
    pause = icb("pause", "Pause") if small and "exam" not in title.lower() else ""
    return (f'<div class="tbar">{btn("Leave", "left", "ghost sm")}{name}<div class="prog" aria-label="Question {n} of {of}"><i style="width:{100 * (n - 1) // of + 4}%"></i></div>'
            f'<span class="t3">{n} of {of}</span>{timer}{extra}{pause}{tools}</div>')


def answers(opts, marks=None, picked=None):
    marks = marks or {}
    out = []
    for n, text in enumerate(opts):
        cls, tag = marks.get(n, ("", ""))
        on = " on" if n == picked else ""
        out.append(f'<div class="ansr {cls}{on}" role="radio" tabindex="0" aria-checked="{str(n == picked).lower()}"><i>{"ABCD"[n]}</i><span>{text}</span>'
                   f'{f"<small>{tag}</small>" if tag else ""}</div>')
    return f'<div class="answers" role="radiogroup">{"".join(out)}</div>'


def numbers(total, done=(), current=1, flags=()):
    cells = "".join(f'<span class="qnum{" done" if n in done else ""}{" cur" if n == current else ""}{" flag" if n in flags else ""}" role="button" tabindex="0" '
                    f'aria-label="Question {n}{", answered" if n in done else ""}{", flagged" if n in flags else ""}">{n}</span>' for n in range(1, total + 1))
    return f'<div class="qgrid">{cells}</div>'


def rail(total, done, current, note, finish, flags=()):
    return (f'<aside class="card qrail" aria-label="Questions"><div class="bh"><h4>Questions</h4><span class="t3">{total - len(done)} not answered</span></div>'
            f'{numbers(total, done, current, flags)}<span class="t3">{note}</span>{btn(finish, "", "outline")}</aside>')


PROTEIN = ("Centrioles", "Vacuoles", "Ribosomes", "Lysosomes")


def question(hint=False, small=False):
    marks = {0: ("out", "Ruled out")} if hint else {}
    sure = '<div class="sure"><span class="t3">How sure are you?</span>' + seg("How sure are you?", ("Just guessing", "Sure"), "") + '<span class="t3">Optional. Finds lucky guesses.</span></div>'
    used = btn("Hint used", "", "ghost sm dis") if hint else btn("Hint", "", "ghost sm focusring")
    helptext = "Noted in your results. No points lost." if hint else "Rules out one wrong answer. No points lost."
    body = (f'<span class="t3">Cells · Cell structure, Paragraph 2</span><h4 class="qq">Where in a cell are proteins made?</h4>{answers(PROTEIN, marks)}{sure}'
            f'<div class="qacts">{btn("Flag", "", "ghost sm")}{used}<span class="t3">{helptext}</span></div>'
            f'<div class="nav2"><span class="t3">{"" if small else "1 to 4 to choose, N to skip"}</span>{btn("Back", "", "ghost dis")}{btn("Skip")}</div>')
    side_rail = rail(6, (), 1, "Filled means answered. Right answers are shown at the end.", "Finish test")
    return f'<div class="take"><div class="qcol">{body}</div>{side_rail}</div>'


def feedback(small=False):
    marks = {0: ("bad", "✕ Your answer"), 3: ("ok", "✓ Right answer")}
    body = ('<span class="t3">Respiration · Respiration worksheet, Box above question 2</span><h4 class="qq">What do human muscle cells make from pyruvate when oxygen runs short?</h4>'
            f'{answers(("Starch", "Ethanol", "Acetyl-CoA", "Lactate"), marks)}<div class="why" role="status"><b class="miss">Not quite</b>'
            '<p>The answer is D, Lactate. Human cells reduce pyruvate to lactate. Yeast is the organism that makes ethanol.</p>'
            f'<span class="t3">{icon("todo")}Respiration worksheet · Box above question 2</span><blockquote>During a sprint, muscle cells can run short of oxygen. '
            'They then turn pyruvate into lactate.</blockquote><span class="t3">The timer is stopped while you read this.</span></div>'
            f'<div class="nav2"><span class="t3">{"" if small else "Enter for next"}</span>{btn("Back", "", "ghost dis")}{btn("Next question", "", "btn focusring")}</div>')
    return f'<div class="take"><div class="qcol">{body}</div>{rail(5, (1,), 1, "Filled means answered.", "Finish test")}</div>'


def paused():
    return ('<div class="gmsg"><b>Paused</b><p>0 of 6 answered. 0:11 left on question 1. The question is hidden until you resume.</p>'
            f'<div class="r">{btn("Leave")}{btn("Resume", "play", "btn focusring")}</div></div>')


def start(small=False):
    facts = "".join(f'<div><span class="t3">{k}</span><b>{v}</b><span class="t3">{s}</span></div>' for k, v, s in (("Questions", "6", ""), ("Answered", "0 of 6", "kept"), ("Timer", "0:11", "left on question 1")))
    hero = f'<div class="card resume">{facts}<span class="t2">Test in progress, paused</span>{btn("Start over")}{btn("Resume", "play", "btn focusring")}</div>'
    attempts = ('<div class="bh"><h4>Attempts</h4><span class="t3">Newest first</span></div><div class="lrow"><div class="gg"><b>23 Dec, 17:40</b><span class="t3">3:51 used</span></div>'
                '<span class="t3">50%</span><span>3 of 6</span></div>')
    head = "" if small else '<div class="ph sph"><h3>Cells and energy</h3><span class="sub">Biology</span><div class="acts"><span class="st planned">Planned</span></div></div>'
    return head + f'<div class="sbody">{hero}{attempts}</div>'


TIMES = [("Right", "Where in a cell are proteins made?", "0:33", 55), ("Right", "Which structure do plant cells have that animal cells do not?", "0:33", 55),
         ("Right", "Which structure controls what enters and leaves a cell?", "0:33", 55), ("Wrong", "What is the net gain of ATP from glycolysis for each glucose molecule?", "0:54", 90),
         ("Wrong", "How many times does the Krebs cycle turn for each glucose molecule?", "0:54", 90), ("No answer", "Why does making lactate allow glycolysis to continue?", "0:54", 90)]


def meters(title, rows):
    body = "".join(f'<div class="meterrow"><span>{n}</span><span class="t3">{r} of 3</span><div class="prog"><i style="width:{100 * r // 3}%"></i></div></div>' for n, r in rows)
    return f'<div><div class="bh"><h4>{title}</h4></div>{body}</div>'


def score():
    top = ('<div class="bignum"><strong>3 of 6</strong><span class="t2">50%</span><span class="st">First attempt</span></div>'
           '<p class="t2">3:51 used, about 0:39 per question. Timer: 0:45 per question.</p><p class="t3">How it is counted: 1 point for each right answer. Wrong answers and '
           'questions with no answer get 0. Nothing is taken away. Hints and how sure you were do not change the score.</p>')
    acts = "".join(btn(t, "", "btn focusring" if n == 0 else "ghost") for n, t in enumerate(
        ("Retry the 3 you missed", "Turn misses into flashcards", "Take it again, reshuffled", "Make a harder version", "Back to Study")))
    times = "".join(f'<div class="trow2"><span>{n}</span><span class="res2 {"ok" if r == "Right" else "bad"}">{"✓" if r == "Right" else "✕"} {r}</span><span class="q">{q}</span>'
                    f'<div class="prog"><i style="width:{w}%"></i></div><span class="t3">{t}</span></div>' for n, (r, q, t, w) in enumerate(TIMES, 1))
    return (f'{top}<div class="chipsrow">{acts}</div><div class="split2">{meters("By topic", (("Cells", 3), ("Respiration", 0)))}{meters("By level", (("Easier", 3), ("Medium", 0)))}</div>'
            f'<div class="bh"><h4>Time per question</h4></div>{times}')


def review():
    pills = '<div class="chipsrow">' + "".join(f'<span class="pill{" on" if p == "Missed 3" else ""}" role="button" tabindex="0" aria-pressed="{str(p == "Missed 3").lower()}">{p}</span>'
                                               for p in ("All 6", "Missed 3", "Flagged 0", "Slow 0")) + "</div>"
    cards = "".join(
        f'<div class="qcard"><b>{n}. {q}</b><div class="yours"><span class="t3">Your answer</span><span>{mine}</span><span class="res2 bad">✕ {mark}</span>'
        f'<span class="t3">Right answer</span><span>{right}</span><span></span></div><span class="t2">{why}</span><span class="t3">{icon("doc")}{src}</span><blockquote>{quote}</blockquote>'
        f'<div class="qacts">{btn("Open in Biology", "", "ghost sm")}<span></span><span class="t3">Respiration · Medium · 0:54</span></div></div>'
        for n, q, mine, mark, right, why, src, quote in (
            (4, TIMES[3][1], "4 ATP", "Wrong", "2 ATP", "Glycolysis makes 4 ATP but spends 2 at the start, so the net gain is 2.", "Cell respiration · Paragraph 2",
             "Glycolysis uses 2 ATP to get started and makes 4 ATP, so the net gain is 2 ATP for each glucose."),
            (6, TIMES[5][1], "No answer", "0 points", "It turns NADH back into NAD⁺", "Glycolysis needs NAD⁺. Making lactate uses NADH and frees NAD⁺ to be used again.",
             "Respiration worksheet · Box above question 4", "Turning pyruvate into lactate changes NADH back into NAD⁺. Glycolysis needs this NAD⁺ to keep going.")))
    return f'<div class="bh"><h4>Review</h4></div>{pills}{cards}'


def scored(title, sub, body, height):
    head = f'<div class="ph sph">{icb("left", "Back")}<h3>{title}</h3><span class="sub">{sub}</span><div class="acts"><span class="st planned">Planned</span></div></div>'
    return app(side("study"), head + f'<div class="sbody">{body}</div>', height=height)


def mobile(top, body):
    return phone(f'{top}<div class="pscroll"><div class="sbody">{body}</div></div>', "")


CSS = """
.tbar{display:flex;align-items:center;gap:12px;padding:12px 24px;flex:none;border-bottom:1px solid var(--line)}.tbar .prog{flex:1}.tbar button{flex:none}
.clock{display:inline-flex;align-items:center;gap:6px;font-family:var(--mono);font-variant-numeric:tabular-nums}
.phone .tbar{gap:8px;padding:8px 12px}.phone .tbar button{height:40px}.phone .tbar .icb{width:40px;height:40px}
.take{display:grid;grid-template-columns:minmax(0,560px) 250px;gap:28px;justify-content:center;align-items:start;padding:32px 28px;min-height:0}
.qcol{display:flex;flex-direction:column;gap:10px}.qq{margin:0 0 4px;font-size:18px;font-weight:500;color:var(--t1)}
.phone .take{grid-template-columns:minmax(0,1fr);gap:18px;padding:0}.phone .qq{font-size:17px}
.answers{display:flex;flex-direction:column;gap:8px}.ansr{display:flex;align-items:center;gap:12px;min-height:44px;padding:8px 14px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);background:var(--main)}
.ansr i{font-style:normal;color:var(--t3)}.ansr small{margin-left:auto;font-size:12px;white-space:nowrap}.ansr.out span{text-decoration:line-through;color:var(--t3)}.ansr.out small{color:var(--t3)}
.ansr.ok{box-shadow:inset 0 0 0 1.5px var(--green);background:var(--green-bg)}.ansr.bad{box-shadow:inset 0 0 0 1.5px var(--red);background:var(--red-bg)}
.sure{display:flex;flex-wrap:wrap;align-items:center;gap:8px}.sure .segx span{color:var(--t2)}
.why{color:var(--t1);font-size:13px;display:flex;flex-direction:column;gap:6px;background:var(--raise);border-radius:12px;padding:12px 14px}.why p{margin:0}.why .ic{vertical-align:-2px;margin-right:4px}
.why blockquote{margin:0;padding-left:10px;border-left:2px solid var(--line2);color:var(--t2)}.miss{color:var(--red)}.app:not([data-th="dark"]):not([data-th="dim"]) .miss,.phone:not([data-th="dark"]):not([data-th="dim"]) .miss{color:#b02020}
.nav2{display:flex;align-items:center;gap:8px;margin-top:8px}.nav2>.t3{flex:1}.phone .nav2 button{height:44px}
.qrail{gap:10px}.qgrid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}.phone .qgrid{grid-template-columns:repeat(6,minmax(0,1fr))}
.qnum{position:relative;display:grid;place-items:center;height:36px;border-radius:8px;box-shadow:inset 0 0 0 1px var(--line2);background:var(--main)}
.qnum.done{background:var(--sel);box-shadow:none;font-weight:500}.qnum.cur{box-shadow:inset 0 0 0 2px var(--t1)}.qnum.flag::after{content:"⚑";position:absolute;top:0;right:3px;font-size:10px;color:var(--t1)}
.qrail .outline{justify-content:center}.phone .qrail .outline{height:44px}
.resume{flex-direction:row;flex-wrap:wrap;align-items:center;gap:24px;margin-bottom:20px}.resume>div{display:flex;flex-direction:column}.resume b{font-size:18px;font-weight:500}.resume>.t2{margin-left:auto}
.phone .resume{gap:14px}.phone .resume>.t2{margin-left:0;width:100%}.phone .resume button{flex:1;height:44px;justify-content:center}
.bignum{display:flex;align-items:baseline;gap:10px}.bignum strong{font-size:32px;font-weight:500}.sbody>p{margin:4px 0 8px}
.split2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;margin:8px 0}.phone .split2{grid-template-columns:minmax(0,1fr);gap:8px}
.meterrow{display:grid;grid-template-columns:1fr auto;gap:4px;padding:6px 0;border-top:1px solid var(--line)}.meterrow .prog{grid-column:1/3}
.trow2{display:grid;grid-template-columns:14px 82px minmax(0,1fr) 130px 36px;align-items:center;gap:10px;min-height:34px;border-top:1px solid var(--line);font-size:12.5px}
.phone .trow2{grid-template-columns:14px 82px minmax(0,1fr);padding:6px 0}.phone .trow2 .q{grid-column:2/4}.phone .trow2 .prog{grid-column:2/3}
.res2{white-space:nowrap}.res2.bad{color:var(--t1)}.res2.bad::first-letter{color:var(--red)}.res2.ok::first-letter{color:var(--green)}
.yours{display:grid;grid-template-columns:90px minmax(0,1fr) auto;gap:4px 10px}
"""


def frames():
    q_top = lambda small: topbar("Cells and energy", 1, 6, "0:45", small=small)
    f_top = lambda small: topbar("Respiration basics", 1, 5, "5:00", small=small)
    return pairs([
        ("quiz-question", "Quiz: a question", "Planned. One question, the answers, an optional “How sure are you?” and hint. The clock is plain text.",
         window(q_top(False) + question()), mobile(q_top(True), question(small=True))),
        ("quiz-hint", "Quiz: a hint used", "Planned. One wrong answer is ruled out, in words and struck through. No points are lost.",
         window(q_top(False) + question(True)), mobile(q_top(True), question(True, True))),
        ("quiz-feedback", "Quiz: feedback with its source", "Planned. When answers show after each question: your answer, the right one, why, and the passage. The clock stops.",
         window(f_top(False) + feedback(), height=760), mobile(f_top(True), feedback(True))),
        ("quiz-paused", "Quiz: paused", "Planned. The question is hidden until you resume.",
         window(q_top(False).replace("0:45", "0:11") + paused()), phone(q_top(True).replace("0:45", "0:11") + paused(), "")),
        ("quiz-resume", "Quiz: left and resumed", "Planned. Leaving keeps the answers and the time left. Start over is the other choice.",
         app(side("study"), start()), mobile(back("Study", "") + '<div class="ttl">Cells and energy</div>', start(True).replace('<div class="sbody">', "<div>"))),
        ("quiz-score", "Quiz: score", "Planned. The score split by topic, level and time, and how it is counted. A retry never changes the saved quiz.",
         scored("Score", "Cells and energy · Biology · 23 Dec, 17:40", score(), 800),
         mobile(back("Study", "") + '<div class="ttl">Score</div>', score())),
        ("quiz-review", "Quiz: review the misses", "Planned. Each miss with your answer, the right one, why and the source passage.",
         scored("Score", "Cells and energy · Biology · 23 Dec, 17:40", review(), 760), mobile(back("Study", "") + '<div class="ttl">Review</div>', review())),
    ])
