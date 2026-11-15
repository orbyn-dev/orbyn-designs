"""Journal contract frames for Notes Designs (briefs/notes-journal.md).

Adds journal-day, journal-links, journal-passcode-set, journal-habits-edge,
journal-narrow, journal-phone, journal-menu, journal-narrow-more, journal-phone-more and
journal-locked-link after journal-states, adds desktop loading and error windows to journal-states, moves journal-today and
journal-history to the one-bar-per-day month, and adds "Forgot passcode?" to the
web lock. Idempotent: re-running replaces the sections it owns.

Run:  python3 kit/notes_journal_gaps.py   (edits artifacts/notes-designs.html in place)
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "artifacts", "notes-designs.html")
s = open(PATH, encoding="utf-8").read()

OWN = ["journal-day", "journal-links", "journal-passcode-set", "journal-habits-edge", "journal-narrow", "journal-phone",
       "journal-menu", "journal-narrow-more", "journal-phone-more", "journal-locked-link"]


def section(sid):
    k = s.find(f'<section id="{sid}"')
    return k, s.find("</section>", k) + len("</section>")


for sid in OWN:  # idempotent: drop earlier runs
    k, e = section(sid)
    if k >= 0:
        s = s[:k] + s[e:]

SIDE = re.search(r'<aside class="side">.*?</aside>', s[section("journal-today")[0]:], re.S).group(0)
k, e = section("planner-task")
PLANNER = s[k:e]
k, e = section("phones-more")
TABBAR = re.search(r'<div class="tabbar".*?</div>', s[k:e], re.S).group(0)


def ic(name, sm=True):
    return f'<svg class="ic{" sm" if sm else ""}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def icb(name, label, dim=False):
    st = ' style="opacity:.4"' if dim else ""
    return f'<span class="icb" role="button" aria-label="{label}"{st}>{ic(name)}</span>'


MAC_TB = ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
          f'<span class="tbi" aria-label="Hide sidebar">{ic("sidebar", False)}</span>'
          f'<span class="tbi" aria-label="Back">{ic("left", False)}</span>'
          f'<span class="tbi dim" aria-label="Forward">{ic("right", False)}</span></div>')


def web_tb(url):
    return ('<div class="tb web"><div class="lights"><i></i><i></i><i></i></div>'
            f'<span class="urlb mono" style="max-width:520px;margin:0 auto">{ic("lock")}<span class="mono">{url}</span></span></div>')


def mac(main, h=700, style=""):
    return (f'<div class="app  uni has-side" style="height:{h}px{style}">{MAC_TB}'
            f'<div class="body" style="grid-template-columns:224px minmax(0,1fr)">{SIDE}<main class="sheet">{main}</main></div></div>')


def web(url, main, h=700, side=True, w=None):
    cols = "224px minmax(0,1fr)" if side else "minmax(0,1fr)"
    ws = f"width:{w}px;" if w else ""
    sheet = '<main class="sheet">' if side else '<main class="sheet flat">'
    return (f'<div class="app " style="{ws}height:{h}px">{web_tb(url)}'
            f'<div class="body" style="grid-template-columns:{cols}">{SIDE if side else ""}{sheet}{main}</main></div></div>')


DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def month(name, offset, days, data, today=None, sel=None, tips=None, ph=False, nohabits=None):
    """One bar per day. data: day -> (done, total). offset: blank cells before the 1st (Mon first)."""
    tips = tips or {}
    cell = 42 if ph else 30
    bw = cell - 10
    out = ["<i class='fut' style='visibility:hidden'></i>"] * offset
    for d in range(1, days + 1):
        dw = DOW[(offset + d - 1) % 7]
        col = (offset + d - 1) % 7
        side = " l" if col < 2 else (" r" if col > 4 else "")
        tip = f'<span class="htip{side}">{tips[d]}</span>' if d in tips else ""
        cls = []
        if d == today:
            cls.append("today")
        if d == sel:
            cls.append("sel")
        if nohabits is not None and d not in data:
            if today and d > today:
                out.append(f'<i class="fut" aria-label="{d} {name}: opens on the day">{d}{tip}</i>')
                continue
            w = d in nohabits
            c = " ".join(["b", "nh"] + (["w"] if w else []) + cls)
            lab = f'{dw} {d} {name}: {"written" if w else "not written"}'
            out.append(f'<i class="{c}" aria-label="{lab}" tabindex="-1"><em>{d}</em>{tip}</i>')
            continue
        if d not in data:
            out.append(f'<i class="fut" aria-label="{d} {name}: opens on the day">{d}{tip}</i>')
            continue
        done, tot = data[d]
        pct = round(100 * done / tot)
        c = " ".join(["b"] + cls)
        out.append(f'<i class="{c}" aria-label="{dw} {d} {name}: {done} of {tot} habits done" tabindex="-1">'
                   f'<em>{d}</em><u></u><s style="width:calc(({pct} / 100) * {bw}px)"></s>{tip}</i>')
    hd = "".join(f"<span>{x}</span>" for x in "MTWTFSS")
    p = " jp" if ph else ""
    return (f"<div class='hdays{p}'>{hd}</div>"
            f'<div class="heatb{p}" role="group" aria-label="{name}, one cell per day">{"".join(out)}</div>')


BAR_CAP = '<div class="cap" style="padding:10px 0;max-width:250px">Each day fills by the share of habits done. Point at a day or focus it to see the count.</div>'

# Sample data, 4 habits, today Sat 7 November 2026 (1 Nov is a Sunday: 6 blanks).
NOV = {1: (2, 4), 2: (3, 4), 3: (1, 4), 4: (2, 4), 5: (2, 4), 6: (3, 4), 7: (3, 4)}


def habits(items, wrap=True, full=False):
    st = ' style="width:100%"' if full else ""
    h = "".join(f'<span class="habit{" done" if d else ""}"{st}><span class="check{" done" if d else ""}"></span>{n}{f"<small>{sm}</small>" if sm else ""}</span>'
                for n, d, sm in items)
    if full:
        return h
    return f'<div style="display:flex;flex-wrap:wrap;gap:8px" role="group" aria-label="Habits">{h}</div>'


def stepper(next_dim=False):
    return (f'<span class="dstep">{icb("left", "Previous day")}{icb("right", "Next day", next_dim)}</span>'
            '<span class="ghost sm">Today</span>')


def hdr(crumb, right, step=""):
    return (f'<div class="hdr"><span class="hm" style="white-space:nowrap">{ic("sun")}Journal<span class="t4">/</span><span style="color:var(--t1)">{crumb}</span></span>{step}'
            f'<span style="margin-left:auto;display:flex;gap:8px;align-items:center">{right}</span></div>')


LOCKED_TID = f'<span class="status" title="Locked with Touch ID">{ic("lock")}Private</span>'
SAVED = f'<span class="status">{ic("check2")}Saved</span>'
MENU = icb("more", "Journal menu")


def month_panel(body, name="November"):
    return (f'<aside class="panel" style="width:300px" aria-label="{name}"><div class="ptabs"><b style="font-weight:500;color:var(--t1);padding:0 4px">{name}</b>'
            f'<span class="end">{icb("x", "Close panel")}</span></div><div class="pbody" style="padding:0 14px;gap:2px"><div style="padding:4px 4px">{body}</div></div></aside>')


def sec(sid, h2, p, stage):
    return f'<section id="{sid}"><h2>{h2}</h2><p>{p}</p><div class="stage">{stage}</div></section>'


# ---------------------------------------------------------------- journal-day
day_a = mac(
    '<div class="ws"><div class="ecol">'
    + hdr("Wednesday, 4 November", LOCKED_TID + SAVED + MENU, stepper())
    + '<div class="scroll"><div class="ed" style="max-width:640px">'
      '<div class="meta"><span>Wednesday, 4 November</span><span>·</span><span>3 days ago</span></div>'
      '<h4>Wednesday, 4 November</h4>'
      '<div class="banner" style="align-items:flex-start;line-height:1.5"><span class="t3">Prompt</span><span style="color:var(--t1)">What made today feel slow?</span></div>'
      '<p>Rain all day. Read instead of walking. Made twelve cards for chapter 5 and went to bed early, which I never regret.<span class="caret"></span></p>'
      '<div class="lbl" style="margin-top:8px">Habits · 2 of 4 done</div>'
    + habits([("Read 20 minutes", 1, ""), ("Walk 30 minutes", 0, ""), ("Drink water", 1, ""), ("No phone before 9", 0, "")])
    + '<p class="cap" style="margin:6px 0 0">Any past day can be written or changed. ⌥ ← and ⌥ → move a day.</p>'
      '</div></div></div>'
    + month_panel(month("November", 6, 30, NOV, today=7, sel=4) + BAR_CAP
                  + '<div class="kv"><span>Days written</span><b>7</b></div><div class="kv"><span>Open</span><b>Wed 4 Nov</b></div>')
    + "</div>")

day_b = mac(
    '<div class="ws"><div class="ecol">'
    + hdr("Sunday, 1 November", LOCKED_TID + MENU, stepper())
    + '<div class="scroll"><div class="ed" style="max-width:640px">'
      '<div class="meta"><span>Sunday, 1 November</span><span>·</span><span>6 days ago</span></div>'
      '<h4>Sunday, 1 November</h4>'
      f'<div class="banner" style="padding:14px 16px">{ic("edit")}<span>Nothing written on Sunday 1 November.</span><div class="end"><span class="btn sm">Write this day</span></div></div>'
      '<div class="lbl" style="margin-top:8px">Habits · 2 of 4 done</div>'
    + habits([("Read 20 minutes", 1, ""), ("Walk 30 minutes", 1, ""), ("Drink water", 0, ""), ("No phone before 9", 0, "")])
    + '</div></div></div>'
    + month_panel(month("November", 6, 30, NOV, today=7, sel=1, tips={11: "Wed 11 · opens on the day"})
                  + '<div class="cap" style="padding:10px 0;max-width:250px">Future days can’t be written yet. They open on the day.</div>')
    + "</div>", h=560)

FRAMES = [sec("journal-day", "Past days and moving between days",
              "Previous and next day sit beside the date, Today jumps back, and the month marks the open day. Any past day can be read, written or changed; an empty one offers Write this day. Future days open on the day.",
              f'<div style="display:flex;flex-direction:column;gap:20px">{day_a}{day_b}</div>')]

# ---------------------------------------------------------------- journal-links
links_a = mac(
    '<div class="ws"><div class="ecol" style="min-width:0">'
    + hdr("Saturday, 7 November", LOCKED_TID + f'<span class="status"><i class="spin"></i>Saving</span>' + MENU, stepper(True))
    + '<div class="scroll"><div class="ed" style="max-width:640px">'
      '<div class="meta"><span>Saturday, 7 November</span></div><h4>Today</h4>'
      '<div class="banner" style="align-items:flex-start;line-height:1.5"><span class="t3">Prompt</span><span style="color:var(--t1)">What is one thing you want to remember from this week?</span><div class="end"><span class="ghost sm">New prompt</span></div></div>'
      f'<p>Maya finally agreed on Alfama. Booked <span class="lchip">{ic("cal")}Dinner with Priya<span class="t4">Sat 18:30</span></span> to celebrate.</p>'
      '<p>Still need the hostel before Friday, <span class="t4">[[hos</span></p>'
      '<div style="position:relative;height:0"><div class="slash" style="top:4px;left:0;width:420px" role="dialog" aria-label="Link picker">'
      f'<div class="field" style="border:0;background:var(--raise);height:34px;margin-bottom:4px">{ic("search")}<span style="margin-left:8px;color:var(--t1)">hos</span><span class="caret"></span></div>'
      f'<div class="mh2">Tasks · Planner</div><div class="mi on">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div>'
      f'<div class="mi">{ic("calcheck")}Ask the hostel about late check-in<span class="k">No date</span></div>'
      f'<div class="mh2">Events · Planner</div><div class="mi">{ic("cal")}Hostel check-in, Alfama<span class="k">Mon 5 May</span></div>'
      f'<div class="mh2">Notes</div><div class="mi">{ic("note")}Lisbon trip, May<span class="k">Edited 3 Nov</span></div>'
      f'<div class="msep"></div><div class="mh2" style="display:flex;gap:6px;align-items:center">{ic("lock")}The task shows “Private Journal page”, never these words.</div>'
      '<div class="mh2">↑ ↓ to move · ⏎ to link · Esc to close</div></div></div>'
      '</div></div></div></div>')

JCARD = ('<div class="card" style="gap:4px"><div style="display:flex;align-items:center;gap:8px;color:var(--t1);font-weight:500">'
         f'{ic("lock")}Private Journal page<span style="margin-left:auto">{icb("more", "Journal link menu")}</span></div>'
         '<span class="t3">{when}</span>{acts}</div>')
JACTS = (f'<div style="display:flex;gap:6px;margin-top:6px"><span class="ghost sm">{ic("right")}Open in Notes</span><span class="ghost sm">Unlink</span></div>')
links_b = PLANNER[PLANNER.find('<div class="app'):PLANNER.rfind("</div></section>")]
links_b = links_b.replace('<div class="bh"><b>Notes</b><span>1 linked</span></div>', '<div class="bh"><b>Notes</b><span>2 linked</span></div>')
links_b = links_b.replace('<div><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Link a note</span></div>',
                          JCARD.format(when="Journal · Sat 7 Nov. The words stay in Notes.", acts=JACTS)
                          + '<div><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Link a note</span></div>')
links_b = links_b.replace("Planner shows the note title only. The text opens in Orbyn Notes.",
                          "Planner shows a note’s title only. A Journal page has no title here: it shows as “Private Journal page”.")
assert links_b.count("Private Journal page") >= 2, "planner-task markup changed"

links_c = ('<div class="app sheetonly "><div class="sheetpad"><div><div class="sh">The same link in Planner, by Journal state</div>'
           '<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;max-width:760px">'
           '<div class="ccell" style="min-height:0;justify-content:flex-start"><b>Journal unlocked</b>'
           + JCARD.format(when="Journal · Sat 7 Nov. The words stay in Notes.", acts=JACTS) + '</div>'
           '<div class="ccell" style="min-height:0;justify-content:flex-start"><b>Journal locked</b>'
           + JCARD.format(when="Unlock your Journal in Notes to see the date.",
                          acts=f'<div style="display:flex;gap:6px;margin-top:6px"><span class="ghost sm">{ic("lock")}Unlock in Notes</span></div>')
           + '</div></div></div></div></div>')

FRAMES.append(sec("journal-links", "Links from a Journal page",
                  "Type [[ to link a note, a Planner task or an event, the same picker as any note. The other side shows “Private Journal page” and never the words; while the Journal is locked it hides the date too.",
                  f'<div style="display:flex;flex-direction:column;gap:20px">{links_a}{links_b}{links_c}</div>'))

# ---------------------------------------------------------------- journal-passcode-set
LOCKI = f'<span class="icb fill" style="width:44px;height:44px;border-radius:14px">{ic("lock", False)}</span>'
pass_a = web("notes.orbyn.dev/journal",
             '<div class="lockc" style="width:100%;max-width:340px">' + LOCKI + '<b>Set a Journal passcode</b>'
             '<p>Your Journal is private. On the web it opens with a passcode only you know. Orbyn never sees it.</p>'
             '<div class="fld" style="width:100%;text-align:left"><label>Journal passcode</label><div class="inp"><span class="v">••••••••</span></div><small class="hint">At least 6 characters.</small></div>'
             '<div class="fld focus" style="width:100%;text-align:left"><label>Type it again</label><div class="inp"><span class="v">•••••</span><span class="caret"></span></div></div>'
             f'<div class="banner warn" style="text-align:left;align-items:flex-start;width:100%;box-sizing:border-box">{ic("alert")}<span>If you forget it, Orbyn can’t unlock your Journal. Your Mac or phone still can.</span></div>'
             '<span class="btn" style="width:100%;justify-content:center">Set passcode</span><span class="link">Back to notes</span></div>', h=680)
pass_b = web("notes.orbyn.dev/journal",
             '<div class="lockc" style="width:100%;max-width:340px">' + LOCKI + '<b>Set a Journal passcode</b>'
             '<div class="fld" style="width:100%;text-align:left"><label>Journal passcode</label><div class="inp"><span class="v">••••••••</span></div></div>'
             '<div class="fld error" style="width:100%;text-align:left"><label>Type it again</label><div class="inp"><span class="v">•••••••</span></div><small class="err">These don’t match. Type it again.</small></div>'
             '<span class="btn" style="width:100%;justify-content:center">Set passcode</span></div>', h=540)
STEPS = "".join(f'<div style="display:flex;gap:10px;align-items:baseline"><span class="t3 mono" style="font-size:11.5px">{n}</span><span>{t}</span></div>'
                for n, t in [(1, "Open Orbyn Notes on your Mac or phone."), (2, "Unlock the Journal with Touch ID or Face ID."), (3, "Go to Settings › Journal › Change passcode.")])
pass_c = web("notes.orbyn.dev/journal",
             '<div class="lockc" style="width:100%;max-width:360px">' + LOCKI + '<b>Forgot your Journal passcode?</b>'
             '<p>Orbyn can’t reset it, because only you hold it. A device that still unlocks your Journal can set a new one.</p>'
             f'<div class="card" style="text-align:left;width:100%;box-sizing:border-box;gap:8px;color:var(--t1)">{STEPS}</div>'
             '<p class="cap" style="text-align:center">No other device? Your pages stay locked and safe. Nobody, including Orbyn, can open them.</p>'
             '<span class="ghost" style="width:100%;justify-content:center">Back to unlock</span></div>', h=560)
FRAMES.append(sec("journal-passcode-set", "Web: set the Journal passcode, and forgetting it",
                  "The first time the Journal opens on the web it asks for a passcode, typed twice, before anything is shown. The lock cover’s Forgot passcode? link explains the way back: a Mac or phone that still unlocks the Journal sets a new one.",
                  f'<div style="display:flex;flex-direction:column;gap:20px">{pass_a}{pass_b}{pass_c}</div>'))

# ---------------------------------------------------------------- journal-habits-edge
OCT = {d: ((d * 7) % 5, 4) if d < 12 else ((d * 3) % 6 if (d * 3) % 6 <= 5 else 5, 5) for d in range(1, 32)}
OCT[11] = (3, 4)
OCT[12] = (3, 5)
he_a = ('<div class="ccell" style="min-height:0;justify-content:flex-start;gap:10px"><b>November · 6 days written</b>'
        + month("November", 6, 30, {}, today=7, nohabits={1, 2, 3, 4, 5, 7})
        + '<span class="t3">With no habits, the month marks the days you wrote.</span>'
        f'<span><span class="ghost sm">{ic("plus")}Add a habit</span></span></div>')
he_b = ('<div class="ccell" style="min-height:0;justify-content:flex-start;gap:10px"><b>October · 4 habits, 5 from Mon 12</b>'
        '<div style="height:14px"></div>'
        + month("October", 3, 31, OCT, tips={12: "Mon 12 · 3 of 5 · Stretch added"})
        + '<span class="t3">A new habit counts from the day it was added, so earlier days aren’t marked down.</span></div>')
he_c = ('<div class="ccell" style="min-height:0;justify-content:flex-start;gap:10px"><b>Thursday 22 October</b>'
        '<div class="lbl">Habits · 3 of 5 done</div>'
        + habits([("Read 20 minutes", 1, ""), ("Walk 30 minutes", 1, ""), ("Stretch", 0, ""), ("No phone before 9", 1, "")])
        + '<span class="habit" style="opacity:.6;align-self:flex-start"><span class="check"></span>Drink water<small>Archived</small></span>'
          '<span class="t3">Archiving a habit takes it off today’s page. Past days keep it and their counts don’t change. Settings › Journal brings it back.</span></div>')
he = ('<div class="app sheetonly " style="height:432px"><div class="sheetpad"><div><div class="sh">Habit edge cases on the month and on a past day</div>'
      f'<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">{he_a}{he_b}{he_c}</div></div></div></div>')
FRAMES.append(sec("journal-habits-edge", "Habits: none, added mid-month, archived",
                  "The month uses one bar per day for every habit count. With no habits it marks the days written; a habit added mid-month counts only from that day; an archived habit stays on the days it was tracked.",
                  he))

# ---------------------------------------------------------------- journal-narrow
WEEK = (f'<div class="heatb" role="group" aria-label="This week, one cell per day" style="grid-template-columns:repeat(7,30px)">'
        + "".join(f'<i class="b{" today" if d == 7 else ""}" aria-label="{DOW[(d + 5) % 7]} {d} November: {NOV[d][0]} of 4 habits done" tabindex="-1"><em>{d}</em><u></u><s style="width:calc(({round(100 * NOV[d][0] / 4)} / 100) * 20px)"></s></i>'
                  for d in range(2, 8))
        + '<i class="fut" aria-label="8 November: opens on the day">8</i></div>')
nar_a = web("notes.orbyn.dev/journal", '<div class="rel"><div class="hdr">' + icb("sidebar", "Open sidebar")
            + f'<span class="hm" style="color:var(--t1)">Sat 7 Nov</span><span class="dstep">{icb("left", "Previous day")}{icb("right", "Next day", True)}</span>'
            + f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center"><span class="status">{ic("lock")}Private</span>{SAVED}<span class="ghost sm">{ic("cal")}Month</span>{MENU}</span></div>'
            '<div class="scroll"><div class="ed"><div class="meta"><span>Saturday, 7 November</span></div><h4>Today</h4>'
            '<div class="banner" style="align-items:flex-start;line-height:1.5"><span class="t3">Prompt</span><span style="color:var(--t1)">What is one thing you want to remember from this week?</span><div class="end"><span class="ghost sm">New prompt</span></div></div>'
            '<p>Maya finally agreed on Alfama. Priya’s feedback on onboarding was kinder than I feared. Slept badly, but the walk helped.<span class="caret"></span></p>'
            '<div class="lbl" style="margin-top:8px">Habits · 3 of 4 done</div>'
            + habits([("Read 20 minutes", 1, "6 days"), ("Walk 30 minutes", 1, "2 days"), ("Drink water", 0, "0 days"), ("No phone before 9", 1, "4 days")])
            + f'<div class="lbl" style="margin-top:14px">This week</div><div class="hdays">{"".join(f"<span>{x}</span>" for x in "MTWTFSS")}</div>{WEEK}'
            '</div></div></div>', h=620, side=False, w=760)
PAST = "".join(f'<div class="nrow "><span class="lead">{ic("sun")}</span><b>{d}</b><span class="sn">{t}</span><span class="rt"><span>{h}</span><span></span></span></div>'
               for d, t, h in [("Fri 6 Nov", "Slow morning. Finished chapter 5 and made the cards.", "3 of 4"),
                               ("Thu 5 Nov", "Long call with Priya about the launch date.", "2 of 4"),
                               ("Wed 4 Nov", "Rain all day. Read instead of walking.", "2 of 4")])
nar_b = web("notes.orbyn.dev/journal/2026-11", '<div class="rel"><div class="hdr">' + icb("sidebar", "Open sidebar")
            + '<span class="hm" style="color:var(--t1)">November</span><span class="t3">7 days written</span>'
            + f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center">{icb("left", "Previous month")}{icb("right", "Next month")}<span class="ghost sm">Today</span></span></div>'
            '<div class="scroll"><div style="padding:6px 22px 0">' + month("November", 6, 30, NOV, today=7) + BAR_CAP
            + f'<div class="bh" style="margin-top:6px"><b>Past entries</b><span>Private</span></div><div class="nlist" style="padding:0">{PAST}</div></div></div></div>',
            h=620, side=False, w=760)
FRAMES.append(sec("journal-narrow", "Narrow web, under 900px",
                  "The sidebar folds to a button and the month panel goes: today’s page ends with this week’s bars, and Month opens the full month with past entries under it.",
                  f'<div style="display:flex;gap:24px;flex-wrap:wrap">{nar_a}{nar_b}</div>'))

# ---------------------------------------------------------------- journal-phone
TOP = '<div class="top"><span>9:41</span><span>●●●</span></div>'


def phone(inner, rel=False):
    return f'<div class="phone app {"jrel" if rel else ""}">{TOP}{inner}{TABBAR}</div>'


def ptitle(ttl, sub, controls=""):
    return (f'<div style="display:flex;align-items:flex-end"><div style="flex:1;min-width:0"><div class="ttl">{ttl}</div><div class="sub">{sub}</div></div>'
            f'<div class="jph">{controls}</div></div>')


TODAY_CTRL = icb("left", "Previous day") + icb("cal", "Month")
PROMPT_P = ('<div class="banner" style="flex-direction:column;align-items:flex-start;gap:4px"><span class="t3">Prompt</span>'
            '<span style="color:var(--t1)">What is one thing you want to remember from this week?</span></div>')
H4 = [("Read 20 minutes", 1, ""), ("Walk 30 minutes", 1, ""), ("Drink water", 0, ""), ("No phone before 9", 1, "")]

ph_lock = phone(ptitle("Journal", "Private") + '<div class="list pbody2"><div class="lockc" style="margin:auto">' + LOCKI
                + '<b>Journal is locked</b><p>It locks after 1 minute away. Your habits are locked too.</p>'
                  '<span class="btn">Unlock with Face ID</span><span class="link">Use passcode</span></div></div>')
ph_month = phone(ptitle("Today", "Saturday, 7 November", TODAY_CTRL)
                 + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
                 + f'<span class="status">{ic("lock")}Private · locked with Face ID</span>{PROMPT_P}'
                   '<span class="t2" style="line-height:1.6">Maya finally agreed on Alfama. Priya’s feedback was kinder than I feared.</span></div></div>'
                   '<div class="pscrim"></div><div class="psheet" role="dialog" aria-label="November"><div class="grab"></div>'
                 + f'<div style="display:flex;align-items:center;gap:4px"><b style="font-weight:500;font-size:17px;flex:1">November</b>{icb("left", "Previous month")}{icb("right", "Next month")}</div>'
                 + month("November", 6, 30, NOV, today=7, ph=True, tips={4: "Wed 4 · 2 of 4 habits"})
                 + '<div class="cap">Tap a day to open it. Each day fills by the share of habits done.</div>'
                   '<div class="kv"><span>Days written</span><b>7</b></div></div>', rel=True)
ph_past = phone(f'<div class="pback">{ic("left")}Today<span style="margin-left:auto;display:flex;gap:6px">{icb("left", "Previous day")}{icb("right", "Next day")}{icb("cal", "Month")}</span></div>'
                + ptitle("Wednesday", "4 November · 3 days ago")
                + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
                + f'<span class="status">{ic("lock")}Private · locked with Face ID</span>'
                  '<div class="banner" style="flex-direction:column;align-items:flex-start;gap:4px"><span class="t3">Prompt</span><span style="color:var(--t1)">What made today feel slow?</span></div>'
                  '<span class="t2" style="line-height:1.6">Rain all day. Read instead of walking. Made twelve cards for chapter 5.<span class="caret"></span></span>'
                  '<div class="lbl">Habits · 2 of 4 done</div>'
                + habits([("Read 20 minutes", 1, ""), ("Walk 30 minutes", 0, ""), ("Drink water", 1, ""), ("No phone before 9", 0, "")], full=True)
                + '</div></div>')
ph_first = phone(ptitle("Today", "Saturday, 7 November")
                 + '<div class="list pbody2"><div class="lockc" style="margin:auto">'
                 + f'<span class="icb fill" style="width:44px;height:44px;border-radius:14px">{ic("sun", False)}</span>'
                   '<b>Start your Journal</b><p>One page a day, with a prompt and your habits. Only you can read it.</p>'
                   f'<span class="btn">Write today’s page</span><span class="ghost sm">{ic("plus")}Add habits</span></div></div>')
ph_off = phone(ptitle("Today", "Saturday, 7 November", TODAY_CTRL)
               + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
               + f'<div class="banner">{ic("cloudoff")}<span>You’re offline. Writing still works; today’s page syncs later.</span></div>'
               + f'<span class="status">{ic("check2")}Saved on this phone</span>{PROMPT_P}'
                 '<span class="t2" style="line-height:1.6">Maya finally agreed on Alfama. Writing this on the train with no signal.<span class="caret"></span></span>'
                 '<div class="lbl">Habits · 3 of 4 done</div>' + habits(H4, full=True) + '</div></div>')
FRAMES.append(sec("journal-phone", "Phone: lock, month, past days, first visit and offline",
                  "The Journal tab opens on today. Face ID unlocks it; the calendar button opens the month as a sheet, and a tapped day opens as a page with previous and next. Writing works offline.",
                  f'<div class="phones">{ph_lock}{ph_month}{ph_past}{ph_first}{ph_off}</div>'))

# ---------------------------------------------------------------- journal-menu
MENU_OPEN = ('<div class="menu" style="right:16px;top:44px;width:250px" role="menu" aria-label="Journal menu">'
             f'<div class="mi">{ic("sun")}Go to today<kbd>⌘T</kbd></div>'
             f'<div class="mi">{ic("left")}Previous day<kbd>⌥←</kbd></div>'
             f'<div class="mi">{ic("right")}Next day<kbd>⌥→</kbd></div>'
             f'<div class="mi">{ic("cal")}Show month<kbd>⌘⇧M</kbd></div>'
             '<div class="msep"></div>'
             f'<div class="mi on">{ic("lock")}Lock Journal now<kbd>⌃⌘L</kbd></div>'
             '<div class="msep"></div>'
             f'<div class="mi">{ic("gear")}Journal settings</div></div>')
menu_a = mac(
    '<div class="ws" style="position:relative"><div class="ecol">'
    + hdr("Saturday, 7 November", LOCKED_TID + SAVED + MENU, stepper(True))
    + '<div class="scroll"><div class="ed" style="max-width:640px">'
      '<div class="meta"><span>Saturday, 7 November</span></div><h4>Today</h4>'
      '<div class="banner" style="align-items:flex-start;line-height:1.5"><span class="t3">Prompt</span><span style="color:var(--t1)">What is one thing you want to remember from this week?</span><div class="end"><span class="ghost sm">New prompt</span></div></div>'
      '<p>Maya finally agreed on Alfama. Priya’s feedback on onboarding was kinder than I feared. Slept badly, but the walk helped.<span class="caret"></span></p>'
      '<div class="lbl" style="margin-top:8px">Habits · 3 of 4 done</div>'
    + habits([("Read 20 minutes", 1, "6 days"), ("Walk 30 minutes", 1, "2 days"), ("Drink water", 0, "0 days"), ("No phone before 9", 1, "4 days")])
    + '</div></div></div>' + MENU_OPEN + '</div>', h=560)
FRAMES.append(sec("journal-menu", "Journal menu: Lock now and moving around",
                  "The Journal menu holds the day moves with their shortcuts, Show month (which brings back the month panel when it is closed), Lock Journal now and Journal settings. There is no separate date picker: the month is how you jump to a date.",
                  menu_a))


# ---------------------------------------------------------------- journal-narrow-more
def nhdr(crumb, step, right):
    return ('<div class="hdr">' + icb("sidebar", "Open sidebar")
            + f'<span class="hm" style="color:var(--t1);white-space:nowrap">{crumb}</span>{step}'
            + f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center">{right}</span></div>')


NSTEP = f'<span class="dstep">{icb("left", "Previous day")}{icb("right", "Next day")}</span><span class="ghost sm">Today</span>'
NRIGHT = f'<span class="status">{ic("lock")}Private</span>{SAVED}<span class="ghost sm">{ic("cal")}Month</span>{MENU}'
nm_a = web("notes.orbyn.dev/journal/2026-11-04", '<div class="rel">' + nhdr("Wed 4 Nov", NSTEP, NRIGHT)
           + '<div class="scroll"><div class="ed"><div class="meta"><span>Wednesday, 4 November</span><span>·</span><span>3 days ago</span></div><h4>Wednesday, 4 November</h4>'
             '<div class="banner" style="align-items:flex-start;line-height:1.5"><span class="t3">Prompt</span><span style="color:var(--t1)">What made today feel slow?</span></div>'
             '<p>Rain all day. Read instead of walking. Made twelve cards for chapter 5 and went to bed early.<span class="caret"></span></p>'
             '<div class="lbl" style="margin-top:8px">Habits · 2 of 4 done</div>'
           + habits([("Read 20 minutes", 1, ""), ("Walk 30 minutes", 0, ""), ("Drink water", 1, ""), ("No phone before 9", 0, "")])
           + '</div></div></div>', h=560, side=False, w=760)
nm_b = web("notes.orbyn.dev/journal/2026-11-01", '<div class="rel">' + nhdr("Sun 1 Nov", NSTEP, f'<span class="status">{ic("lock")}Private</span><span class="ghost sm">{ic("cal")}Month</span>{MENU}')
           + '<div class="scroll"><div class="ed"><div class="meta"><span>Sunday, 1 November</span><span>·</span><span>6 days ago</span></div><h4>Sunday, 1 November</h4>'
           + f'<div class="banner" style="padding:14px 16px">{ic("edit")}<span>Nothing written on Sunday 1 November.</span><div class="end"><span class="btn sm">Write this day</span></div></div>'
             '<div class="lbl" style="margin-top:8px">Habits · 2 of 4 done</div>'
           + habits([("Read 20 minutes", 1, ""), ("Walk 30 minutes", 1, ""), ("Drink water", 0, ""), ("No phone before 9", 0, "")])
           + '</div></div></div>', h=560, side=False, w=760)
nm_c = web("notes.orbyn.dev/journal", '<div class="rel">' + nhdr("Sat 7 Nov", f'<span class="dstep">{icb("left", "Previous day")}{icb("right", "Next day", True)}</span>',
                                                               f'<span class="status">{ic("lock")}Private</span><span class="status"><i class="spin"></i>Saving</span>{MENU}')
           + '<div class="scroll"><div class="ed"><div class="meta"><span>Saturday, 7 November</span></div><h4>Today</h4>'
             '<p>Still need the hostel before Friday, <span class="t4">[[hos</span></p>'
             '<div style="position:relative;height:0"><div class="slash" style="top:4px;left:0;right:0;width:auto" role="dialog" aria-label="Link picker">'
           + f'<div class="field" style="border:0;background:var(--raise);height:34px;margin-bottom:4px">{ic("search")}<span style="margin-left:8px;color:var(--t1)">hos</span><span class="caret"></span></div>'
           + f'<div class="mh2">Tasks · Planner</div><div class="mi on">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div>'
           + f'<div class="mh2">Events · Planner</div><div class="mi">{ic("cal")}Hostel check-in, Alfama<span class="k">Mon 5 May</span></div>'
           + f'<div class="mh2">Notes</div><div class="mi">{ic("note")}Lisbon trip, May<span class="k">Edited 3 Nov</span></div>'
           + f'<div class="msep"></div><div class="mh2" style="display:flex;gap:6px;align-items:center">{ic("lock")}The task shows “Private Journal page”, never these words.</div></div></div>'
             '</div></div></div>', h=560, side=False, w=760)
nm_d = web("notes.orbyn.dev/journal", '<div class="rel">' + nhdr("Journal", "", "")
           + '<div class="lockc" style="width:100%;max-width:320px">' + LOCKI + '<b>Journal is locked</b><p>It locks after 1 minute away. Your habits are locked too.</p>'
             '<div class="fld focus" style="width:100%;text-align:left"><label>Journal passcode</label><div class="inp"><span class="v">••••</span><span class="caret"></span></div><small class="hint">If you forget it, Orbyn can’t unlock your Journal.</small></div>'
             '<span class="btn" style="width:100%;justify-content:center">Unlock</span><span class="link">Forgot passcode?</span></div></div>', h=560, side=False, w=760)
nm_e = web("notes.orbyn.dev/journal", '<div class="rel">' + nhdr("Journal", "", "")
           + '<div class="lockc" style="width:100%;max-width:340px">' + LOCKI + '<b>Set a Journal passcode</b>'
             '<p>On the web your Journal opens with a passcode only you know. Orbyn never sees it.</p>'
             '<div class="fld" style="width:100%;text-align:left"><label>Journal passcode</label><div class="inp"><span class="v">••••••••</span></div><small class="hint">At least 6 characters.</small></div>'
             '<div class="fld" style="width:100%;text-align:left"><label>Type it again</label><div class="inp"><span class="v">••••••••</span></div></div>'
           + f'<div class="banner warn" style="text-align:left;align-items:flex-start;width:100%;box-sizing:border-box">{ic("alert")}<span>If you forget it, Orbyn can’t unlock your Journal. Your Mac or phone still can.</span></div>'
             '<span class="btn" style="width:100%;justify-content:center">Set passcode</span></div></div>', h=620, side=False, w=760)
FRAMES.append(sec("journal-narrow-more", "Narrow web: past days, links and the lock",
                  "Under 900px the header keeps previous, next and Today beside a short date, and Month opens the month. The link picker takes the page width. The lock cover and passcode setup are the desktop ones without the sidebar.",
                  f'<div style="display:flex;gap:24px;flex-wrap:wrap">{nm_a}{nm_b}{nm_c}{nm_d}{nm_e}</div>'))

# ---------------------------------------------------------------- journal-phone-more
PSTEP = f'<span style="margin-left:auto;display:flex;gap:6px">{icb("left", "Previous day")}{icb("right", "Next day")}{icb("cal", "Month")}</span>'
pm_empty = phone(f'<div class="pback">{ic("left")}Today{PSTEP}</div>' + ptitle("Sunday", "1 November · 6 days ago")
                 + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
                 + f'<span class="status">{ic("lock")}Private · locked with Face ID</span>'
                 + f'<div class="banner" style="flex-direction:column;align-items:flex-start;gap:10px;padding:14px 16px"><span style="display:flex;gap:8px;align-items:center">{ic("edit")}Nothing written on this day.</span><span class="btn sm">Write this day</span></div>'
                   '<div class="lbl">Habits · 2 of 4 done</div>'
                 + habits([("Read 20 minutes", 1, ""), ("Walk 30 minutes", 1, ""), ("Drink water", 0, ""), ("No phone before 9", 0, "")], full=True)
                 + '</div></div>')
pm_link = phone(ptitle("Today", "Saturday, 7 November", TODAY_CTRL)
                + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
                + f'<span class="status">{ic("lock")}Private · locked with Face ID</span>{PROMPT_P}'
                  '<span class="t2" style="line-height:1.6">Still need the hostel before Friday, <span class="t4">[[hos</span><span class="caret"></span></span></div></div>'
                  '<div class="pscrim"></div><div class="psheet" role="dialog" aria-label="Link picker"><div class="grab"></div>'
                + f'<div class="field" style="border:0;background:var(--raise);height:38px;border-radius:10px;display:flex;align-items:center;padding:0 12px">{ic("search")}<span style="margin-left:8px;color:var(--t1)">hos</span><span class="caret"></span></div>'
                + f'<div class="mh2">Tasks · Planner</div><div class="mi on" style="height:40px">{ic("calcheck")}Book hostel in Alfama<span class="k">Due Fri</span></div>'
                + f'<div class="mi" style="height:40px">{ic("calcheck")}Ask about late check-in<span class="k">No date</span></div>'
                + f'<div class="mh2">Events · Planner</div><div class="mi" style="height:40px">{ic("cal")}Hostel check-in, Alfama<span class="k">5 May</span></div>'
                + f'<div class="mh2">Notes</div><div class="mi" style="height:40px">{ic("note")}Lisbon trip, May<span class="k">3 Nov</span></div>'
                + f'<div class="cap" style="display:flex;gap:6px;align-items:center">{ic("lock")}The task shows “Private Journal page”, never these words.</div></div>', rel=True)
pm_pass = phone(ptitle("Journal", "Private") + '<div class="list pbody2"><div class="lockc" style="margin:40px auto auto">' + LOCKI
                + '<b>Journal is locked</b><span class="btn">Unlock with Face ID</span></div></div>'
                  '<div class="pscrim"></div><div class="psheet" role="dialog" aria-label="Journal passcode"><div class="grab"></div>'
                  '<b style="font-weight:500;font-size:17px">Enter your Journal passcode</b>'
                  '<div class="fld focus" style="width:100%"><label>Journal passcode</label><div class="inp"><span class="v">••••</span><span class="caret"></span></div><small class="hint">The same passcode you use on the web.</small></div>'
                  '<span class="btn" style="justify-content:center">Unlock</span>'
                  '<span class="cap">Forgot it? Unlock with Face ID, then change it in Settings › Journal.</span></div>', rel=True)
pm_nohab = phone(ptitle("Today", "Saturday, 7 November", TODAY_CTRL)
                 + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
                 + f'<span class="status">{ic("lock")}Private · locked with Face ID</span>{PROMPT_P}'
                   '<span class="t2" style="line-height:1.6">First page. Not sure what to track yet, so just writing.<span class="caret"></span></span>'
                   '<div class="lbl">Habits</div>'
                 + f'<div class="card" style="gap:8px"><span class="t3">No habits yet. Add one and it shows here and on the month.</span><span><span class="ghost sm">{ic("plus")}Add a habit</span></span></div>'
                 + '</div></div>')
pm_load = phone(ptitle("Today", "Saturday, 7 November")
                + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:14px">'
                  '<span style="display:flex;gap:8px;align-items:center"><i class="spin"></i><span class="t3">Loading your Journal</span></span>'
                  '<span class="skel" style="width:100%;height:58px;border-radius:14px"></span>'
                  '<span class="skel" style="width:92%"></span><span class="skel" style="width:70%"></span><span class="skel" style="width:80%"></span>'
                  '<span class="skel" style="width:40%;margin-top:6px"></span>'
                + "".join('<span class="skel" style="width:100%;height:36px;border-radius:10px"></span>' for _ in range(4))
                + '</div></div>')
pm_err = phone(ptitle("Today", "Saturday, 7 November")
               + '<div class="list pbody2"><div class="lockc" style="margin:auto">'
               + f'<span class="icb fill" style="width:44px;height:44px;border-radius:14px;color:var(--red)">{ic("alert", False)}</span>'
                 '<b>Your Journal didn’t open</b><p>Nothing was lost. Try again.</p><span class="btn">Try again</span></div></div>')
pm_streak = phone(ptitle("Today", "Saturday, 7 November", TODAY_CTRL)
                  + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
                  + f'<span class="status">{ic("lock")}Private · locked with Face ID</span>{PROMPT_P}'
                    '<span class="t2" style="line-height:1.6">Maya finally agreed on Alfama. Priya’s feedback was kinder than I feared.</span>'
                    '<div class="lbl">Habits · 3 of 4 done</div>'
                  + habits([("Read 20 minutes", 1, "6 days"), ("Walk 30 minutes", 1, "2 days"), ("Drink water", 0, "0 days"), ("No phone before 9", 1, "4 days")], full=True)
                  + '</div></div>')
FRAMES.append(sec("journal-phone-more", "Phone: missed days, links, passcode, habits and states",
                  "Same layout as the phone Journal above. An empty past day offers Write this day; [[ opens the link picker as a sheet; Use passcode asks for the Journal passcode in a sheet; habit rows carry their streak; with no habits the row invites one; loading and error fill the page.",
                  f'<div class="phones">{pm_empty}{pm_link}{pm_pass}{pm_nohab}{pm_load}{pm_err}{pm_streak}</div>'))

# ---------------------------------------------------------------- journal-locked-link
FROM_PL = (f'<div class="banner" style="padding:10px 14px">{ic("calcheck")}<span>Opened from Planner · <b style="font-weight:500">Book hostel in Alfama</b></span>'
           f'<div class="end"><span class="ghost sm">{ic("left")}Back to Planner</span></div></div>')
ll_a = mac('<div class="lockc">' + LOCKI + '<b>Journal is locked</b>'
           '<p>A Planner task links to a Journal page. Unlock to open Saturday, 7 November.</p>'
           '<span class="btn">Unlock with Touch ID</span><span class="link">Use passcode</span></div>', h=520)
ll_b = mac('<div class="ws"><div class="ecol">'
           + hdr("Saturday, 7 November", LOCKED_TID + SAVED + MENU, stepper(True))
           + '<div class="scroll"><div class="ed" style="max-width:640px">' + FROM_PL
           + '<div class="meta"><span>Saturday, 7 November</span></div><h4>Today</h4>'
             f'<p>Maya finally agreed on Alfama. Still need the hostel before Friday, <span class="lchip">{ic("calcheck")}Book hostel in Alfama<span class="t4">Fri</span></span></p>'
             '<div class="lbl" style="margin-top:8px">Habits · 3 of 4 done</div>'
           + habits([("Read 20 minutes", 1, "6 days"), ("Walk 30 minutes", 1, "2 days"), ("Drink water", 0, "0 days"), ("No phone before 9", 1, "4 days")])
           + '</div></div></div></div>', h=520)
ll_pa = phone(ptitle("Journal", "Private") + '<div class="list pbody2"><div class="lockc" style="margin:auto">' + LOCKI
              + '<b>Journal is locked</b><p>A Planner task links to a Journal page. Unlock to open Saturday, 7 November.</p>'
                '<span class="btn">Unlock with Face ID</span><span class="link">Use passcode</span></div></div>')
ll_pb = phone(f'<div class="pback">{ic("left")}Planner<span style="margin-left:auto;display:flex;gap:6px">{icb("cal", "Month")}</span></div>'
              + ptitle("Saturday", "7 November · today")
              + '<div class="list pbody2"><div style="display:flex;flex-direction:column;gap:12px">'
              + f'<span class="status">{ic("lock")}Private · locked with Face ID</span>'
              + f'<div class="banner">{ic("calcheck")}<span>Opened from <b style="font-weight:500">Book hostel in Alfama</b></span></div>'
                f'<span class="t2" style="line-height:1.6">Maya finally agreed on Alfama. Still need the hostel before Friday, <span class="lchip">{ic("calcheck")}Book hostel<span class="t4">Fri</span></span></span>'
                '<div class="lbl">Habits · 3 of 4 done</div>' + habits(H4, full=True) + '</div></div>')
FRAMES.append(sec("journal-locked-link", "Opening a Journal page from Planner while locked",
                  "Open in Notes on a “Private Journal page” link lands on the lock cover, which says which day is waiting. After unlocking, that day opens with a line saying where it came from and a way back to Planner.",
                  f'<div style="display:flex;flex-direction:column;gap:20px">{ll_a}{ll_b}<div class="phones">{ll_pa}{ll_pb}</div></div>'))

# ---------------------------------------------------------------- journal-states: full desktop windows
st_load = mac('<div class="ws"><div class="ecol">' + hdr("Saturday, 7 November", '<span class="status"><i class="spin"></i>Loading</span>')
              + '<div class="scroll"><div class="ed" style="max-width:640px;display:flex;flex-direction:column;gap:14px">'
                '<span class="skel" style="width:30%"></span><span class="skel" style="width:45%;height:26px"></span>'
                '<span class="skel" style="width:100%;height:44px;border-radius:14px"></span>'
                '<span class="skel" style="width:92%"></span><span class="skel" style="width:76%"></span><span class="skel" style="width:84%"></span>'
                '<span style="display:flex;gap:8px">' + "".join(f'<span class="skel" style="width:{w}px;height:36px;border-radius:10px"></span>' for w in (150, 150, 120, 160))
              + '</span></div></div></div>'
              + month_panel('<div style="display:flex;flex-direction:column;gap:5px">' + "".join('<span class="skel" style="width:240px;height:30px;border-radius:7px"></span>' for _ in range(5)) + '</div>')
              + '</div>', h=520)
st_err = mac('<div class="lockc">'
             f'<span class="icb fill" style="width:44px;height:44px;border-radius:14px;color:var(--red)">{ic("alert", False)}</span>'
             '<b>Your Journal didn’t open</b><p>Nothing was lost. Your pages are safe on this device. Try again.</p><span class="btn">Try again</span></div>', h=520)
STATES_ADD = ('<!--jx-states--><div class="stage"><div style="display:flex;flex-direction:column;gap:20px">' + st_load + st_err
              + '</div></div><!--/jx-states-->')

# ---------------------------------------------------------------- insert after journal-states
k, e = section("journal-states")
s = s[:e] + "".join(FRAMES) + s[e:]


# ---------------------------------------------------------------- journal-states: add windows (idempotent)
k, e = section("journal-states")
seg = re.sub(r"<!--jx-states-->.*?<!--/jx-states-->", "", s[k:e], flags=re.S)
seg = seg.replace("</section>", STATES_ADD + "</section>")
seg = seg.replace("Writing works offline because the Journal lives on this device.</p>",
                  "Writing works offline because the Journal lives on this device. Below, loading and error as desktop windows; narrow web uses them without the sidebar, and the phone has its own in Phone: missed days, links, passcode, habits and states.</p>")
s = s[:k] + seg + s[e:]

# ---------------------------------------------------------------- one bar per day in today and history
for sid in ("journal-today", "journal-history"):
    k, e = section(sid)
    seg = s[k:e]
    seg2 = re.sub(r"<div class='hdays'>.*?</div><div class=\"heat lg\".*?</div>"
                  r'<div class="cap" style="padding:10px 0;display:flex;gap:8px;align-items:center">Habits done<span class="heat".*?</span>0, 1 to 2, 3, 4</div>',
                  lambda m: month("November", 6, 30, NOV, today=7) + BAR_CAP, seg, flags=re.S)
    if seg2 == seg and "heat lg" in seg:
        raise SystemExit(f"{sid}: heatmap markup not found")
    seg2 = seg2.replace("The heatmap is also numbered, so it does not rely on shade alone.",
                        "One bar per day, filled by the share of habits done; the date and the count never rely on shade alone.")
    s = s[:k] + seg2 + s[e:]

k, e = section("journal-habits-any")
s = s[:k] + s[k:e].replace("Owner to decide if this replaces the numbered heatmap for everyone.",
                           "This is now the month for every habit count.") + s[e:]

# ---------------------------------------------------------------- web lock: Forgot passcode?
k, e = section("journal-web-lock")
seg = s[k:e]
if "Forgot passcode?" not in seg:
    seg = seg.replace('<span class="btn" style="width:100%;justify-content:center">Unlock</span>',
                      '<span class="btn" style="width:100%;justify-content:center">Unlock</span><span class="link">Forgot passcode?</span>')
s = s[:k] + seg + s[e:]

# ---------------------------------------------------------------- CSS
CSS = """/* journal-gaps */
.heatb i.sel{box-shadow:0 0 0 2px var(--main),0 0 0 3.5px var(--t1)}
.heatb i.nh em{top:8px}
.heatb i.nh.w::after{content:"";position:absolute;left:50%;bottom:5px;width:4px;height:4px;margin-left:-2px;border-radius:50%;background:var(--t1)}
.hdays.jp,.heatb.jp{grid-template-columns:repeat(7,42px);gap:6px;align-items:start}
.heatb.jp i{width:42px;height:42px;border-radius:10px}
.heatb.jp i.fut{font-size:12px}
.heatb.jp i.b em{top:7px;font-size:12px}
.heatb.jp i.b u,.heatb.jp i.b s{bottom:9px}
.heatb.jp i.b u{width:32px}
.heatb.jp .htip{bottom:48px}
.heatb .htip.l{left:0;transform:none}
.heatb .htip.r{left:auto;right:0;transform:none}
.dstep{display:inline-flex;align-items:center;gap:2px}
.jph{display:flex;align-items:center;gap:2px;padding:0 14px 10px 0}
.phone.jrel{position:relative}
.phone .habit small{margin-left:auto}
.pscrim{position:absolute;inset:0;background:rgba(0,0,0,.28);z-index:3}
.app[data-th="dark"] .pscrim,.app[data-th="dim"] .pscrim{background:rgba(0,0,0,.55)}
.psheet{position:absolute;left:0;right:0;bottom:0;z-index:4;background:var(--main);border-radius:22px 22px 0 0;padding:8px 20px 30px;display:flex;flex-direction:column;gap:10px;box-shadow:0 -10px 40px rgba(0,0,0,.18),0 0 0 1px var(--line2)}
.psheet .grab{width:36px;height:5px;border-radius:3px;background:var(--line2);margin:0 auto 4px}
"""
s = re.sub(r"/\* journal-gaps \*/.*?(?=</style>)", "", s, count=1, flags=re.S)
i = s.find("</style>")
s = s[:i] + CSS + s[i:]

# ---------------------------------------------------------------- contents chips
assert len(OWN) == len(FRAMES)
s = re.sub(r'<a href="#(?:%s)">[^<]*</a>' % "|".join(OWN), "", s)
CHIPS = "".join(f'<a href="#{sid}">{re.search(r"<h2>(.*?)</h2>", f).group(1)}</a>' for sid, f in zip(OWN, FRAMES))
anchor = '<a href="#journal-states">Journal: first visit, loading, error and offline</a>'
assert anchor in s
s = s.replace(anchor, anchor + CHIPS, 1)

open(PATH, "w", encoding="utf-8").write(s)
print("ok", len(s))
