"""Flashcard answer and mock exam frames for artifacts/notes-subject-study.html.

An exam has one clock. It is plain text that changes once a second: no ring, shrinking bar, colour change or pulse.
"""
from notes_subject_study_builder import box, icb, seg
from notes_subject_study_home import mobile, quizzes, shell
from notes_subject_study_take import answers, rail, scored, topbar, window
from notes_subject_study_take import mobile as page
from notes_subjects_graph import pairs
from notes_subjects_lib import app, back, icon, phone, side, sw
from notes_subjects_space import btn, dialog

GAS = ("Oxygen", "Carbon dioxide", "Hydrogen", "Nitrogen")
WHERE = ("Nucleus", "Cytoplasm", "Mitochondrial matrix", "Inner mitochondrial membrane")


def card(small=False):
    """The review card and its four grades, as in Orbyn Notes Designs (st-review-back)."""
    grades = "".join(f'<span role="button" tabindex="0">{g}<small>{d}</small>{"" if small else f"<i class=kb>{n}</i>"}</span>'
                     for n, (g, d) in enumerate((("Again", "10 min"), ("Hard", "2 d"), ("Good", "4 d"), ("Easy", "9 d")), 1))
    top = ('<div class="tbar"><div class="prog" aria-label="Card 2 of 5"><i style="width:40%"></i></div><span class="t3">2 of 5</span><span class="st planned">Planned</span>'
           f'{icb("x", "End session")}</div>')
    body = (f'<div class="fcard"><div class="flash2"><span class="cap">{sw("bio")} Biology · Respiration</span><div class="t3">Where in the cell does glycolysis take place?</div>'
            f'<hr><div class="fa">Cytoplasm</div><div class="rate">{grades}</div><span class="cap">{"" if small else "Press 1, 2, 3 or 4. "}The date under each button is the next review.</span></div></div>')
    return top + body


def setup(small_screen):
    subject = f'<div class="fld"><label>Subject</label><div class="inp" role="combobox" tabindex="0">{sw("bio")}Biology{icon("down", "sm sp")}</div></div>'
    topics = '<div class="fld"><label>Topics</label>' + "".join(
        f'<div class="lrow">{box(True)}<div class="gg"><span>{t}</span></div><span class="t3">{n} questions</span></div>' for t, n in (("Respiration", 8), ("Cells", 3))) + "</div>"
    count = f'<div class="fld"><label>Questions</label>{seg("Questions", ("5", "10", "All 11"), "10")}</div>'
    body = (f'<p class="t2">One clock, no hints, and answers only after you submit.</p>{subject}{topics}{count}'
            '<div class="fld"><label>Minutes</label><div class="inp">15</div></div><small class="t3">Uses questions you have already saved, so AI reads nothing new. '
            'Questions from earlier mock exams come last.</small>')
    return dialog("New mock exam", body, btn("Cancel") + btn("Create exam", "", "btn focusring"), small_screen, 440)


def start(small=False):
    facts = "".join(f'<div><span class="t3">{k}</span><b>{v}</b><span class="t3">{s}</span></div>' for k, v, s in (("Questions", "10", ""), ("Last score", "None yet", ""), ("Timer", "15:00", "whole exam")))
    hero = f'<div class="card resume">{facts}<span></span>{btn("Start exam", "play", "btn focusring")}</div>'
    rules = ('<p class="t2">Exam rules: one clock, no hints, and answers only after you submit. If you leave, the clock pauses and your answers are kept.</p>'
             f'<div class="fld"><label>Time limit</label>{seg("Time limit", ("2 min", "5 min", "10 min", "15 min"), "15 min")}'
             '<small class="hint">About 1:30 for each question. When it ends, the exam is scored with the answers you have.</small></div>'
             '<div class="bh"><h4>Attempts</h4></div><p class="none">No attempts yet. Your first score will show here.</p>')
    head = "" if small else '<div class="ph sph"><h3>Mock exam 1</h3><span class="sub">Biology</span><div class="acts"><span class="st planned">Planned</span></div></div>'
    return head + f'<div class="sbody">{hero}{rules}</div>'


def question(flagged=False, small=False):
    n, text, opts = (2, "Where in the cell does glycolysis take place?", WHERE) if flagged else (1, "Which gas is released by the link reaction and the Krebs cycle?", GAS)
    done, flags = ((1,), (1,)) if flagged else ((), ())
    flag = f'<button class="ghost sm{" focusring" if not flagged else ""}" aria-pressed="false">Flag for later</button>'
    body = (f'<span class="t3">Question {n}</span><h4 class="qq">{text}</h4>{answers(opts)}<div class="qacts">{flag}</div>'
            f'<div class="nav2"><span class="t3">{"" if small else "1 to 4 to choose, N to skip"}</span>{btn("Back", "", "ghost" if flagged else "ghost dis")}{btn("Skip")}</div>')
    side_rail = rail(10, done, n, "Filled means answered. A flag marks one to come back to. Right answers are shown after you submit.", "Submit exam", flags)
    return f'<div class="take"><div class="qcol">{body}</div>{side_rail}</div>'


def submit(small_screen):
    body = ('<p><b>9 questions not answered</b> (2, 3, 4, 5, 6, 7, 8, 9, 10). They count as wrong.</p><p>Flagged: 1.</p>'
            '<p class="t3">You can’t change answers after this. The timer is still running.</p>')
    return dialog("Submit your exam?", body, btn("Keep going") + btn("Go to question 2") + btn("Submit exam", "", "btn focusring"), small_screen, 440)


def score(time_up=False):
    banner = (f'<div class="banner" role="status">{icon("clock")}<span><b>Time ran out.</b> The exam was scored with the answers you had. 4 questions had no answer.</span></div>'
              if time_up else "")
    right, pct, used, cells, resp = ("4 of 10", "40%", "15:00", 2, 2) if time_up else ("7 of 10", "70%", "12:40", 3, 4)
    top = (f'{banner}<div class="bignum"><strong>{right}</strong><span class="t2">{pct}</span><span class="st">First attempt</span></div>'
           f'<p class="t2">{used} used. Timer: 15:00 for the whole exam.</p><p class="t3">How it is counted: 1 point for each right answer. Wrong answers and questions '
           'with no answer get 0. Nothing is taken away.</p>')
    acts = "".join(btn(t, "", "btn focusring" if i == 0 else "ghost") for i, t in enumerate(
        (f"Retry the {10 - cells - resp} you missed", "Turn misses into flashcards", "New mock exam", "Take it again, reshuffled", "Back to Study")))
    totals = "".join(f'<div class="meterrow"><span>{t}</span><span class="t3">{r} of {of}</span><div class="prog"><i style="width:{100 * r // of}%"></i></div></div>'
                     for t, r, of in (("Cells", cells, 3), ("Respiration", resp, 7)))
    split = f'<div class="bh"><h4>By topic</h4></div>{totals}'
    return f'{top}<div class="chipsrow">{acts}</div>{split}<p class="t3">Saved in Study history.</p>'


CSS = """
.fcard{flex:1;display:grid;place-items:center;padding:16px}.fcard .flash2{width:560px;max-width:100%}.fcard hr{width:100%;border:0;border-top:1px solid var(--line2);margin:0}
.fcard .cap{color:var(--t3);font-size:12px}.fa{font-size:18px}.fcard .rate{margin-top:12px}.fcard .sw{display:inline-block;width:8px;height:8px;border-radius:3px}
.phone .fcard{padding:12px}.phone .fcard .flash2{width:100%;padding:24px 16px}.phone .rate span{padding:10px 4px;min-height:56px}
.dlg .fld .lrow,.sheetb .fld .lrow{min-height:36px}.dlg .segx,.sheetb.dlgs .segx{align-self:flex-start;margin:0}
.sbody>.banner .ic,.sbody>.banner{flex:none}.sbody>.banner{margin-bottom:12px}
"""


def frames():
    top = lambda small, n=1, clock="15:00": topbar("Mock exam 1", n, 10, clock, small=small)
    score_top = back("Study", "") + '<div class="ttl">Exam score</div>'
    sub = "Mock exam 1 · Biology · Today"
    return pairs([
        ("card-answer", "Flashcards: answer and grades", "Planned. Review is unchanged: the answer, then Again, Hard, Good or Easy. See Orbyn Notes Designs, st-review-back.",
         window(card()), phone(card(True), "")),
        ("exam-setup", "New mock exam", "Planned. Topics, number of questions and minutes, from this subject’s saved questions only.",
         shell("Quizzes", quizzes(), actions=btn("New mock exam") + btn("Make a quiz", "plus", "btn"), over=setup(False), height=760),
         mobile("Quizzes", quizzes(), actions=btn("New mock exam"), over=setup(True))),
        ("exam-start", "Mock exam: before it starts", "Planned. The rules and the time limit.", app(side("study"), start()),
         page(back("Study", "") + '<div class="ttl">Mock exam 1</div>', start(True).replace('<div class="sbody">', "<div>"))),
        ("exam-question", "Mock exam: taking it", "Planned. One clock and the question list. No hint, source or answer before submitting. There is no pause button.",
         window(top(False) + question()), page(top(True), question(small=True))),
        ("exam-flagged", "Mock exam: a flagged question", "Planned. Flag, skip and come back. The flag shows on the number.",
         window(top(False, 2) + question(True)), page(top(True, 2), question(True, True))),
        ("exam-submit", "Mock exam: submit with blanks", "Planned. Says how many are blank and which, before anything is final.",
         window(top(False, 2, "14:59") + question(True), submit(False)), phone(top(True, 2, "14:59") + f'<div class="pscroll"><div class="sbody">{question(True, True)}</div></div>', "", submit(True))),
        ("exam-time-up", "Mock exam: time ran out", "Planned. The exam is scored with the answers given. Nothing flashes or counts down first.",
         scored("Exam score", sub, score(True), 700), page(score_top, score(True))),
        ("exam-score", "Mock exam: score", "Planned. The score joins Study history. Going over misses never changes the saved exam.",
         scored("Exam score", sub, score(), 700), page(score_top, score())),
    ])
