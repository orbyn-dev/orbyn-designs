#!/usr/bin/env python3
"""Build artifacts/planner-today-focus.html: Today with Focus now, projects in focus and named week rows.

Tokens, shared controls and icons are read from artifacts/planner-native-feel.html, so the two pages cannot drift.
Run from anywhere: python3 kit/build_planner_today_focus.py
"""
from datetime import date, timedelta
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "artifacts/planner-native-feel.html").read_text(encoding="utf-8")
OUT = ROOT / "artifacts/planner-today-focus.html"
TODAY = date(2026, 11, 7)

css = SRC[SRC.index("<style>") + 7 : SRC.index("/* ===== Shell: 44 px")]
# Sidebar rows live in the shell block, which this page otherwise replaces with the tabbed window.
css += "\n".join(line for line in SRC.splitlines() if line.startswith((".app .nav-item", ".app .grp"))) + "\n"
sprite = re.search(r'<svg class="sprite".*?</symbol>\s*(?:</defs>)?\s*</svg>', SRC, re.S).group(0)
script = SRC[SRC.rindex("<script>") : SRC.rindex("</script>") + 9].replace("orbyn-nf-th", "orbyn-tf-th")

FLAG = '<symbol id="i-flag" viewBox="0 0 24 24"><path d="M6 21V4M6 5h11l-2.5 4L17 13H6"/></symbol>'
sprite = sprite.replace("</symbol>", "</symbol>" + FLAG, 1)


def ic(name, size=""):
    if f'id="i-{name}"' not in sprite:
        raise SystemExit(f"no icon {name}")
    return f'<svg class="ic {size}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def short(d):
    return f"{d.day} {d:%b}"


def btn(label, kind="", icon="", extra=""):
    return f'<button type="button" class="btn {kind}" {extra}>{ic(icon, "sm") if icon else ""}{label}</button>'


# ---- Projects -------------------------------------------------------------------------------------------------

def project(name, colour, start, goal, done, total, now=None, nxt=None, blocked=None, status=None):
    """`done` lists (day, tasks finished by then). Status is worked out by the approved rules unless every open task is blocked."""
    finished = done[-1][1] if done else 0
    pace = None
    if goal and goal > start:
        pace = min(100.0, (TODAY - start).days / (goal - start).days * 100)
    if status is None and total:
        if finished == total:
            status = "Done"
        elif goal and goal < TODAY:
            status = "Late"
        elif pace is None:
            status = ""
        else:
            status = "Behind" if pace - finished / total * 100 > 10 else "On track"
    return dict(name=name, colour=colour, start=start, goal=goal, done=done, total=total, finished=finished, pace=pace,
                now=now, next=nxt, blocked=blocked, status=status or "")


def goal_label(goal):
    if goal is None:
        return "no goal"
    n = (goal - TODAY).days
    if 2 <= n <= 6:
        return f"goal {goal:%A}"
    return {0: "goal today", 1: "goal tomorrow", -1: "goal yesterday"}.get(n, f"goal {short(goal)}")


def chart(p, read=None):
    end = max(p["goal"] or TODAY, TODAY)
    span = max((end - p["start"]).days, 1)
    x = lambda d: (d - p["start"]).days / span * 100
    pct = lambda n: n / p["total"] * 100
    pts, last = [(0.0, 0.0)], 0.0
    for day, n in p["done"]:
        pts += [(x(day), last), (x(day), pct(n))]
        last = pct(n)
    pts.append((x(TODAY), last))
    line = " ".join(f"{a:.2f},{100 - b:.2f}" for a, b in pts)
    area = f"{line} {x(TODAY):.2f},100 0,100"
    pace = f'<path class="pace" d="M0 100L{x(p["goal"]):.2f} 0"/>' if p["pace"] is not None else ""
    now_x = x(TODAY)
    shown = round(pct(p["finished"]))
    text = f"{shown}% done." + (f" Pace needed today: {round(p['pace'])}%." if p["pace"] is not None else "")
    at_day, at_n = read or (TODAY, p["finished"])
    value = f"{at_day:%a} {short(at_day)}: {round(pct(at_n))}%, {at_n} of {p['total']} tasks"
    tip = ""
    if read:
        rx, ry = x(at_day), pct(at_n)
        tip = f'<i class="cross" style="left:{rx:.2f}%"></i><i class="pt" style="left:{rx:.2f}%;bottom:{ry:.2f}%"></i>'
    right = short(end) if p["goal"] and p["goal"] > TODAY else "Today"
    mid = f'<span style="left:{now_x:.2f}%">Today</span>' if right != "Today" and 30 < now_x < 72 else ""
    return f"""<div class="chart{' is-focus' if read else ''}" role="slider" tabindex="0" aria-label="{escape(p['name'])} progress by day" aria-valuemin="0" aria-valuemax="{(TODAY - p['start']).days}" aria-valuenow="{(at_day - p['start']).days}" aria-valuetext="{value}">
  <div class="plot"><i class="grid" style="bottom:100%"></i><i class="grid" style="bottom:50%"></i>
  <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon class="area" points="{area}"/>{pace}<polyline class="line" points="{line}"/></svg>
  {tip}<i class="pt" style="left:{now_x:.2f}%;bottom:{pct(p['finished']):.2f}%"></i></div>
  <div class="xl" aria-hidden="true"><span>{short(p['start'])}</span>{mid}<span>{right}</span></div><span class="sr">{text}</span></div>"""


def kv(label, value, empty):
    body = f'<button type="button" class="link">{escape(value)}</button>' if value else f'<span class="none">{empty}</span>'
    return f"<dt>{label}</dt><dd>{body}</dd>"


def card(p, read=None):
    head = (f'<div class="pc-head"><i class="sw" style="background:var(--list-{p["colour"]})"></i>'
            f'<button type="button" class="link name">{escape(p["name"])}</button>')
    if not p["total"]:
        return (f'<article class="pc">{head}</div><div class="pc-empty"><span>No tasks yet</span>'
                f'{btn("Add task", "sec sm", "plus")}</div></article>')
    warn = " warn" if p["status"] in ("Behind", "Late", "Blocked") else ""
    state = f'<span class="st{warn}">{p["status"]}</span>' if p["status"] else ""
    rows = ""
    if p["status"] != "Done":
        rows = kv("Now", p["now"], "Nothing in progress") + kv("Next", p["next"], "Nothing open")
        if p["blocked"]:
            rows += kv("Blocked", p["blocked"], "")
        rows = f"<dl>{rows}</dl>"
    pct, detail = round(p["finished"] / p["total"] * 100), f'{p["finished"]} of {p["total"]} tasks · {goal_label(p["goal"])}'
    if read:
        pct, detail = round(read[1] / p["total"] * 100), f'{read[1]} of {p["total"]} tasks · {read[0]:%a} {short(read[0])}'
    return (f'<article class="pc">{head}{state}</div><div class="pc-sum"><b>{pct}%</b>'
            f'<span>{detail}</span></div>{chart(p, read)}{rows}</article>')


LEGEND = ('<span class="legend" aria-hidden="true"><i class="k solid"></i>Done<i class="k dash"></i>Pace to goal</span>')


def projects(cards, legend=True):
    return (f'<section class="blk projects" aria-label="Projects in focus"><div class="blk-head"><b>Projects in focus</b>'
            f'{LEGEND if legend else ""}<span class="grow"></span>{btn("Choose", "sec sm")}</div><div class="pcs">{"".join(cards)}</div></section>')


D = lambda m, d: date(2026, m, d)
launch = project("Spring launch", 1, D(10, 10), D(11, 13), [(D(10, 14), 1), (D(10, 20), 3), (D(10, 27), 4), (D(11, 2), 6)], 10,
                 "Fix the sign-up email bug", "Review the Q2 budget")
garden = project("Garden", 2, D(10, 17), D(12, 5), [(D(10, 19), 1), (D(10, 25), 2), (D(10, 31), 4), (D(11, 5), 5)], 11,
                 None, "Order tulip bulbs")
taxes = project("Taxes", 4, D(10, 31), D(11, 30), [(D(11, 4), 1)], 5, "Sort receipts", "Book the accountant", "Bank statement")

# ---- Focus, today, week ---------------------------------------------------------------------------------------

def check(label, on=False):
    return f'<span class="check{" on" if on else ""}" role="checkbox" aria-checked="{str(on).lower()}" aria-label="Complete {escape(label)}" tabindex="0"></span>'


def focus_row(title, why, meta, on=False, late=False):
    return (f'<li class="frow{" on" if on else ""}"{" aria-current=true" if on else ""}>{check(title)}<button type="button" class="ft"><span>{escape(title)}</span>'
            f'<small class="{"warn" if late else ""}">{why}</small></button><span class="meta{" warn" if late else ""}">{meta}</span></li>')


FOCUS = [focus_row("Review the Q2 budget", "Late in Spring launch", "1 day late", True, True),
         focus_row("Fix the sign-up email bug", "In progress", "17:00"),
         focus_row("Sort receipts", "In progress", "")]


def focus(rows):
    return f'<section class="blk" aria-label="Focus now"><div class="blk-head"><b>Focus now</b></div><ul class="rows">{"".join(rows)}</ul></section>'


FOCUS_EMPTY = ('<section class="blk" aria-label="Focus now"><div class="blk-head"><b>Focus now</b></div>'
               f'<div class="empty"><span>Nothing to focus on</span>{btn("Add a task", "sec sm", "plus")}</div></section>')

CURRENT = f"""<section class="current" aria-label="Current task">
  <button type="button" class="link proj"><i class="sw" style="background:var(--list-1)"></i>Spring launch · 60%<span>goal Friday</span></button>
  <h3>Review the Q2 budget</h3><span class="warn small">1 day late</span>
  <div class="blk-head"><b>Checklist</b><span class="meta">1 of 3</span></div>
  <label class="step">{check("Compare with last quarter")}Compare with last quarter</label>
  <label class="step">{check("Send notes to Priya")}Send notes to Priya</label>
  <label class="step dn">{check("Export the sheet", True)}Export the sheet</label>
  <div class="acts">{btn("Open task", "sec sm")}{btn("Complete", "sec sm")}</div></section>"""


def row(time, title, meta="", event=0, done=False, late=False):
    mark = f'<i class="sw" style="background:var(--ev-{event})"></i>' if event else check(title, done)
    return (f'<li class="trow{" done" if done else ""}"><span class="time{" warn" if late else ""}">{time}</span>{mark}'
            f'<button type="button" class="link what">{escape(title)}</button><span class="meta{" warn" if late else ""}">{meta}</span></li>')


DAY = [row("09:00", "Team planning: spring launch", "Room 3", 1), row("12:00", "Send the launch brief to Priya", "Work"),
       row("13:00", "Lunch with Maya", "1 h", 2), row("15:00", "Book club", "Library", 3),
       row("Any", "Pick up dry cleaning", "Errands"), row("Any", "Reply to the school about the trip", "Done", done=True)]
OLD = [row("26 Sep", "Renew the library card", "42 days late", late=True), row("5 Oct", "Photos for the album", "33 days late", late=True)]


def overdue(total, note, normal=(), old=2, opened=False):
    fold = (f'<button type="button" class="fold" aria-expanded="{str(opened).lower()}">{ic("chevron-down" if opened else "chevron-right", "sm")}'
            f'<span>{old} older than 30 days</span><span class="meta">{"Hide" if opened else "Review"}</span></button>')
    rows = f'<ul class="rows old">{"".join(OLD)}</ul>' if opened else ""
    first = f'<ul class="rows">{"".join(normal)}</ul>' if normal else ""
    return f'<div class="blk-head over"><b class="warn">Overdue</b><span class="meta">{total}{note}</span></div>{first}{fold}{rows}'


def day():
    return (f'<section class="blk" aria-label="Today"><div class="blk-head"><b>Today</b><span class="meta">6 left · 1 in Focus now</span></div>'
            f'<ul class="rows">{"".join(DAY)}</ul>{overdue(3, " · 1 in Focus now")}</section>')


def wk(d, label, extra="", time="", goal=False):
    if not label:
        return f'<li><button type="button" class="wk"><span>{d}</span><span class="none">Nothing planned</span></button></li>'
    return (f'<li><button type="button" class="wk"><span>{d}</span><span class="wl">{ic("flag", "xs") if goal else ""}<span class="wt">{escape(label)}</span>'
            f'{f"<time>{time}</time>" if time else ""}</span><span class="meta">{extra}</span></button></li>')


WEEK = [wk("Sun 8", ""), wk("Mon 9", "Order tulip bulbs", "+1"), wk("Tue 10", "Dentist", "", "14:00"), wk("Wed 11", "Press call", "+2", "09:30"),
        wk("Thu 12", ""), wk("Fri 13", "Spring launch goal", "+1", goal=True)]


def week(rows=WEEK):
    return f'<section class="blk week" aria-label="Next 7 days"><div class="blk-head"><b>Next 7 days</b></div><ul class="wks">{"".join(rows)}</ul></section>'


# ---- Shell ----------------------------------------------------------------------------------------------------

def titlebar(narrow=False):
    tabs = "".join(f'<span class="tab{" on" if i == 0 else ""}"{" aria-current=page" if i == 0 else ""}>{ic(n, "")}{"" if narrow and i else f"<span>{t}</span>"}{"<b>4</b>" if t == "Tasks" else ""}</span>'
                   for i, (t, n) in enumerate([("Today", "home"), ("Tasks", "check"), ("Calendar", "cal"), ("Projects", "folder")]))
    brand = "" if narrow else '<span class="brand">Orbyn Planner</span>'
    return (f'<header class="tb"><button type="button" class="icon-btn" aria-label="Toggle sidebar">{ic("sidebar")}</button>'
            f'<nav aria-label="Primary">{tabs}</nav>{brand}<span class="grow"></span>'
            f'<button type="button" class="icon-btn" aria-label="Search or add">{ic("search")}</button><button type="button" class="icon-btn" aria-label="Notifications">{ic("bell")}</button>'
            f'<span class="who">Local{ic("chevron-down", "xs")}</span><span class="cap" aria-hidden="true"><i class="mn"></i><i class="mx"></i><i class="cl"></i></span></header>')


def sidebar():
    first = D(10, 26)
    marked = {7, 9, 10, 11, 13}
    days = "".join(f'<span class="{"q " if d.month != 11 else ""}{"t " if d == TODAY else ""}{"m" if d.month == 11 and d.day in marked else ""}">{d.day}</span>'
                   for d in (first + timedelta(n) for n in range(42)))
    nav = lambda n, t, c="": f'<span class="nav-item">{n}<span class="lbl">{t}</span><span class="count">{c}</span></span>'
    dot = lambda k: f'<i class="dot" style="background:var(--list-{k})"></i>'
    return (f'<aside class="sb"><button type="button" class="btn new">{ic("plus", "sm")}New task<kbd>Ctrl+N</kbd></button>'
            f'<b class="mh">November 2026</b><div class="mg" aria-hidden="true">{"".join(f"<em>{c}</em>" for c in "MTWTFSS")}{days}</div>'
            f'<div class="grp">Lists</div>{nav(ic("inbox"), "Inbox", 3)}{nav(dot(1), "Work", 5)}{nav(dot(2), "Errands", 2)}{nav(ic("list"), "All lists")}'
            f'<div class="grp">Calendars</div>{nav(dot(1), "Work")}{nav(dot(2), "Personal")}</aside>')


HEAD = '<div class="page-head"><h1>Good morning</h1><span class="page-sub">Saturday 7 November · 3 events, 4 tasks</span></div>'
top = lambda f=None, c=CURRENT: f'<div class="two top">{f or focus(FOCUS)}{c}</div>'
bottom = lambda: f'<div class="two">{day()}{week()}</div>'
cards3 = [card(launch), card(garden), card(taxes)]


def shell(w, body, cls="", side=True, overlay="", height=""):
    style = f"width:{w}px;" + (f"height:{height}px;" if height else "")
    return (f'<div class="app tf {cls}" data-th="light" style="{style}">{titlebar(not side)}<div class="bd">{sidebar() if side else ""}'
            f'<main class="sheet"><div class="content">{body}</div></main></div>{overlay}</div>')


def piece(w, body, cls=""):
    return f'<div class="app tf piece {cls}" data-th="light" style="width:{w}px">{body}</div>'


def phone():
    tabs = "".join(f'<span class="{"on" if i == 0 else ""}">{ic(n)}{t}</span>' for i, (t, n) in
                   enumerate([("Today", "home"), ("Tasks", "check"), ("Calendar", "cal"), ("Projects", "folder")]))
    current = re.sub(r'<div class="blk-head">.*?(?=<div class="acts">)', '<label class="step">' + check("Compare with last quarter") + "Compare with last quarter</label>", CURRENT, flags=re.S)
    current = current.replace(btn("Open task", "sec sm"), btn("Expand", "sec sm", "chevron-down"))
    fold = f'<button type="button" class="fold wkf" aria-expanded="false"><span>Next 7 days</span><span class="meta">8 items</span>{ic("chevron-right", "sm")}</button>'
    head = f'<div class="page-head ph"><div><h1>Today</h1><span class="page-sub">Sat 7 Nov · 7 items</span></div>{btn("New task", "", "plus")}</div>'
    return (f'<div class="app tf phone" data-th="light" style="width:390px"><main class="sheet"><div class="content">{head}{focus(FOCUS)}{current}{day()}'
            f'{projects(cards3)}{fold}</div></main><nav class="ptabs" aria-label="Primary">{tabs}</nav></div>')


def dialog(chosen):
    items = [("Spring launch", 1, "goal Friday"), ("Garden", 2, "goal 5 Dec"), ("Taxes", 4, "goal 30 Nov"), ("Kitchen repaint", 3, "goal 28 Nov"), ("Reading list", 4, "no goal")]
    full = len(chosen) == 3
    rows = "".join(
        f'<label class="opt{" off" if full and i not in chosen else ""}"><span class="check{" on" if i in chosen else ""}" role="checkbox" aria-checked="{str(i in chosen).lower()}"'
        f'{" aria-disabled=true" if full and i not in chosen else ""} aria-label="{n}" tabindex="0"></span><i class="sw" style="background:var(--list-{c})"></i><span class="grow">{n}</span><span class="meta">{g}</span></label>'
        for i, (n, c, g) in enumerate(items))
    return (f'<div class="scrim"><div class="dlg" role="dialog" aria-label="Projects in focus"><div class="dh"><h2>Projects in focus</h2><span class="meta">{len(chosen)} of 3</span></div>'
            f'<p>Choose up to 3</p>{rows}<div class="acts end">{btn("Cancel", "ghost")}{btn("Save")}</div></div></div>')


def loading():
    sk = lambda w, h=10: f'<i class="sk" style="width:{w};height:{h}px"></i>'
    rows = "".join(f'<li class="frow">{sk("16px", 16)}<span class="grow">{sk(w)}</span></li>' for w in ("46%", "38%", "52%"))
    pc = f'<article class="pc" aria-hidden="true">{sk("44%")}{sk("62%", 8)}{sk("100%", 72)}{sk("70%", 8)}{sk("56%", 8)}</article>'
    f = f'<section class="blk" aria-busy="true" aria-label="Focus now"><div class="blk-head"><b>Focus now</b></div><ul class="rows">{rows}</ul></section>'
    c = f'<section class="current" aria-busy="true" aria-label="Current task">{sk("38%", 8)}{sk("60%", 14)}{sk("24%", 8)}{sk("80%")}{sk("72%")}</section>'
    plain = (f'<section class="blk" aria-label="Today"><div class="blk-head"><b>Today</b><span class="meta">6 left</span></div><ul class="rows">'
             f'{"".join(DAY[:4])}{row("17:00", "Fix the sign-up email bug", "Work")}{"".join(DAY[4:])}</ul>'
             f'{overdue(3, "", [row("Fri", "Review the Q2 budget", "1 day late", late=True)])}</section>')
    wait = projects([pc] * 3, False).replace(btn("Choose", "sec sm"), btn("Choose", "sec sm", extra="disabled"))
    return HEAD + top(f, c) + wait.replace('class="blk projects"', 'class="blk projects" aria-busy="true"') + f'<div class="two">{plain}{week()}</div>'


late = project("Website move", 3, D(10, 5), D(11, 4), [(D(10, 12), 2), (D(10, 25), 5)], 8, "Point the domain", "Check old links")
stuck = project("Kitchen repaint", 3, D(10, 20), D(11, 28), [(D(10, 24), 2)], 5, None, None, "3 tasks", "Blocked")
over = project("Photo book", 2, D(10, 12), D(11, 20), [(D(10, 16), 2), (D(10, 28), 5), (D(11, 6), 7)], 7)
open_ended = project("Reading list", 4, D(10, 3), None, [(D(10, 11), 1), (D(10, 30), 3)], 9, "The Overstory", "Order two more")
bare = project("Winter trip", 1, TODAY, D(12, 20), [], 0)

FRAMES = [
    ("tf-today", "Today, wide", "1440 px", "Focus now and the current task first, then projects, then the day and the week. A task in Focus now is not repeated below; the heading says how many moved up.",
     shell(1440, HEAD + top() + projects(cards3) + bottom())),
    ("tf-today-medium", "Today, medium", "1000 px", "The same order in two columns. Project cards wrap when they no longer fit.", shell(1000, HEAD + top() + projects(cards3) + bottom(), "medium")),
    ("tf-today-narrow", "Today, narrow", "600 px", "One column: Focus now, current task, Today, projects, week. The sidebar is closed.",
     shell(600, HEAD.replace("Saturday 7 November", "Sat 7 Nov") + focus(FOCUS) + CURRENT + day() + projects(cards3) + week(), "narrow", side=False)),
    ("tf-today-phone", "Today, phone", "390 px", "The same order as narrow. The current task starts collapsed to its next step, and the week stays folded.", phone()),
    ("tf-project-states", "Project card states", "component", "Behind, On track, Late, Blocked, Done, no goal and no tasks. Amber means it needs attention; the word always says why.",
     piece(1144, f'<div class="pcs four">{"".join(card(p) for p in (launch, garden, late, stuck, over, open_ended, bare))}</div>')),
    ("tf-chart-read", "Reading the chart", "component", "Hover, or focus the chart and press the arrow keys, to read any day. The number line shows that day, then goes back to today.", piece(380, card(launch, (D(10, 27), 4)))),
    ("tf-choose", "Choose projects", "dialog", "Two chosen. Cards follow the order they were ticked.", shell(1000, HEAD + top() + projects(cards3[:2]), "medium", overlay=dialog([0, 1]), height=640)),
    ("tf-choose-full", "Choose projects, 3 chosen", "dialog", "The rest cannot be ticked until one is cleared.", shell(1000, HEAD + top() + projects(cards3), "medium", overlay=dialog([0, 1, 2]), height=640)),
    ("tf-projects-empty", "No projects chosen, and no projects", "component", "First: the person saved an empty choice. Second: Planner has no active projects.",
     piece(1144, "".join(f'<section class="blk projects"><div class="blk-head"><b>Projects in focus</b></div><div class="empty"><span>{t}</span>{b}</div></section>'
                         for t, b in (("No projects chosen", btn("Choose", "sec sm")), ("No projects", btn("New project", "sec sm", "plus")))))),
    ("tf-focus-states", "Focus now with one task, and with none", "component", "With nothing to suggest there is no current task card.",
     piece(1144, f'<div class="two">{focus(FOCUS[:1])}{FOCUS_EMPTY}</div>')),
    ("tf-overdue", "Old overdue tasks", "component", "Tasks more than 30 days late fold into one line. Review opens them in place.",
     piece(1144, f'<div class="two even"><section class="blk">{overdue(3, "", [row("Fri", "Review the Q2 budget", "1 day late", late=True)])}</section>'
                 f'<section class="blk">{overdue(3, "", [row("Fri", "Review the Q2 budget", "1 day late", late=True)], opened=True)}</section></div>')),
    ("tf-week", "The week, with a daily event", "component", "Project goals come first. An event that repeats every day is named only when nothing else is on.",
     piece(420, week([wk("Sun 8", "Stand-up", "", "09:15"), wk("Mon 9", "Order tulip bulbs", "+1"), wk("Tue 10", "Dentist", "+1", "14:00"), wk("Wed 11", "Press call with the regional papers", "+3", "09:30"),
                      wk("Thu 12", "Stand-up", "", "09:15"), wk("Fri 13", "Spring launch goal", "+2", goal=True)]))),
    ("tf-loading", "Loading", "1440 px", "The day arrives first and lists every task. Focus now and projects wait for the full task set, and show no numbers until then.", shell(1440, loading())),
]

CSS = """
/* ===== Today focus: page parts on top of the native-feel tokens and controls ===== */
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.app.tf{display:flex;flex-direction:column;height:auto;font-size:14px;line-height:20px}
.app.tf.piece{padding:24px;gap:24px}
.app.tf ul,.app.tf dl,.app.tf dd,.app.tf h1,.app.tf h2,.app.tf h3,.app.tf p{margin:0;padding:0;list-style:none}
.app.tf button{text-align:left}
.app.tf .btn{text-align:center}
.app.tf .warn{color:var(--warn-text)}
.app.tf .small,.app.tf .meta{font-size:12.5px;line-height:18px}
.app.tf .meta{color:var(--t3);white-space:nowrap;font-variant-numeric:tabular-nums}
.app.tf .meta.warn{color:var(--warn-text)}
.app.tf .none{color:var(--t3)}
.app.tf .link{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;border-radius:4px}
.app.tf .link:hover{text-decoration:underline;text-underline-offset:3px;text-decoration-color:var(--t4)}
.tf .tb{display:flex;align-items:center;gap:6px;height:44px;flex:none;padding:0 0 0 8px;background:var(--sidebar);border-bottom:1px solid var(--line);position:relative}
.tf .tb nav{display:flex;gap:4px;margin-left:12px}
.tf .tab{display:flex;align-items:center;gap:7px;height:30px;padding:0 11px;border-radius:8px;color:var(--t3);font-weight:500;font-size:13.5px}
.tf .tab.on{background:var(--selected);color:var(--t1)}
.tf .tab b{font-weight:500;color:var(--warn-text)}
.tf .brand{position:absolute;left:50%;transform:translateX(-50%);font-weight:600}
.medium .brand{display:none}
.tf .who{display:flex;align-items:center;gap:4px;color:var(--t2);font-size:13px;padding:0 6px}
.tf .cap{display:flex}
.tf .cap i{position:relative;width:38px;height:44px}
.tf .cap i::before{content:"";position:absolute;left:14px;top:17px;width:10px;height:10px}
.tf .cap .mn::before{height:5px;border-bottom:1px solid var(--t2)}
.tf .cap .mx::before{border:1px solid var(--t2)}
.tf .cap .cl::before{background:linear-gradient(45deg,transparent 46%,var(--t2) 46% 54%,transparent 54%),linear-gradient(-45deg,transparent 46%,var(--t2) 46% 54%,transparent 54%)}
.tf .bd{display:flex;flex:1;min-height:0}
.tf .sb{width:248px;flex:none;background:var(--sidebar);border-right:1px solid var(--line);padding:10px;display:flex;flex-direction:column;gap:2px}
.tf .sb .new{justify-content:flex-start;border-radius:9px;gap:8px;padding:0 10px}
.tf .sb .new kbd{margin-left:auto;background:none;border:0;color:inherit;opacity:.72}
.tf .mh{font-weight:500;padding:12px 6px 6px}
.tf .mg{display:grid;grid-template-columns:repeat(7,1fr);text-align:center;font-size:12px;line-height:26px;font-variant-numeric:tabular-nums}
.tf .mg em{font-style:normal;color:var(--t3);font-size:11px}
.tf .mg span{position:relative;border-radius:7px}
.tf .mg .q{color:var(--t3)}
.tf .mg .t{background:var(--primary);color:var(--on-accent);font-weight:500}
.tf .mg .m::after{content:"";position:absolute;left:50%;bottom:2px;width:3px;height:3px;margin-left:-1.5px;border-radius:50%;background:currentColor}
.tf .sheet{flex:1;min-width:0;background:var(--main)}
.tf .content{padding:22px 24px 28px;display:flex;flex-direction:column;gap:26px}
.tf .page-head{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.tf .page-head h1{font-size:22px;line-height:28px;font-weight:500;letter-spacing:-.01em}
.tf .page-sub{color:var(--t3);font-size:13px}
.tf .blk{min-width:0}
.tf .blk-head{display:flex;align-items:center;gap:12px;min-height:28px}
.tf .blk-head b{font-weight:500}
.tf .blk-head>.meta:last-child{margin-left:auto}
.tf .blk-head.over{margin-top:14px}
.tf .two{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:32px;align-items:start}
.tf .two.even{grid-template-columns:repeat(2,minmax(0,1fr))}
.tf .frow{display:flex;align-items:center;gap:12px;min-height:56px;padding:0 10px;margin:0 -10px;border-radius:9px}
.tf .frow.on{background:var(--selected)}
.tf .ft{flex:1;min-width:0;min-height:44px;display:flex;flex-direction:column;justify-content:center;border-radius:6px}
.tf .ft span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tf .frow.on .ft span{font-weight:500}
.tf .ft small{font-size:12.5px;line-height:17px;color:var(--t3)}
.tf .ft small.warn{color:var(--warn-text)}
.tf .current{border:1px solid var(--line-strong);border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:6px;min-width:0}
.tf .current h3{font-size:16px;line-height:22px;font-weight:500}
.tf .proj{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--t2)}
.tf .proj span{margin-left:auto;color:var(--t3)}
.tf .step{display:flex;align-items:center;gap:10px;min-height:28px}
.tf .step.dn{color:var(--t3);text-decoration:line-through}
.tf .acts{display:flex;gap:8px;margin-top:8px}
.tf .acts.end{justify-content:flex-end;margin-top:14px}
.tf .legend{display:flex;align-items:center;gap:6px;color:var(--t3);font-size:12px}
.tf .k{width:16px;border-top:2px solid var(--t1);margin-left:8px}
.tf .k.dash{border-top:1.5px dashed var(--t3)}
.tf .pcs{display:grid;grid-template-columns:repeat(auto-fit,minmax(212px,1fr));gap:14px;margin-top:8px}
.tf .pcs.four{grid-template-columns:repeat(4,minmax(0,1fr));margin:0}
.tf .pc{border:1px solid var(--line-strong);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:8px;min-width:0}
.tf .pc-head{display:flex;align-items:center;gap:8px}
.tf .pc-head .sw{flex:none}
.tf .pc .name{font-weight:500}
.tf .st{margin-left:auto;flex:none;font-size:12.5px;color:var(--t2)}
.tf .pc-sum{display:flex;align-items:baseline;gap:8px;color:var(--t3);font-size:12.5px;flex-wrap:wrap}
.tf .pc-sum b{font-size:20px;line-height:26px;font-weight:500;color:var(--t1);font-variant-numeric:tabular-nums}
.tf .pc-empty,.tf .empty{display:flex;align-items:center;gap:14px;color:var(--t3)}
.tf .pc-empty{flex:1;flex-direction:column;justify-content:center;min-height:150px}
.tf .empty{min-height:56px}
.tf .chart{border-radius:6px;position:relative}
.app.tf .chart.is-focus{outline-offset:4px;margin-bottom:6px}
.tf .plot{position:relative;height:72px;margin:6px 5px 0 0;border-bottom:1px solid var(--line-strong)}
.tf .plot svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.tf .plot .grid{position:absolute;left:0;right:0;border-top:1px solid var(--line)}
.tf .line,.tf .pace{fill:none;vector-effect:non-scaling-stroke}
.tf .line{stroke:var(--t1);stroke-width:2;stroke-linejoin:round}
.tf .pace{stroke:var(--t3);stroke-width:1.5;stroke-dasharray:5 4}
.tf .area{fill:var(--chip)}
.tf .pt{position:absolute;width:8px;height:8px;margin:0 0 -4px -4px;border-radius:50%;background:var(--primary);box-shadow:0 0 0 2px var(--main)}
.tf .cross{position:absolute;top:0;bottom:0;border-left:1px solid var(--t3)}
.tf .xl{position:relative;display:flex;justify-content:space-between;color:var(--t3);font-size:11.5px;line-height:18px;margin-top:3px}
.tf .xl span[style]{position:absolute;transform:translateX(-50%)}
.tf .pc dl{display:grid;grid-template-columns:52px minmax(0,1fr);gap:4px 8px;font-size:13px;line-height:19px}
.tf .pc dt{color:var(--t3)}
.tf .pc dd{min-width:0;display:flex}
.tf .rows .trow{display:grid;grid-template-columns:44px 16px minmax(0,1fr) auto;gap:10px;align-items:center;min-height:44px;border-bottom:1px solid var(--line)}
.tf .time{white-space:nowrap;color:var(--t3);font-size:12.5px;font-variant-numeric:tabular-nums}
.tf .time.warn{color:var(--warn-text)}
.tf .trow.done .what{color:var(--t3);text-decoration:line-through}
.tf .fold{display:flex;align-items:center;gap:10px;width:100%;min-height:44px;color:var(--t2);border-radius:6px}
.tf .fold .meta{margin-left:auto;color:var(--t1)}
.tf .wk{display:flex;align-items:center;gap:12px;width:100%;min-height:36px;border-radius:6px}
.tf .wk>span:first-child{width:46px;flex:none;color:var(--t3);font-size:12.5px}
.tf .wk .wl{display:flex;align-items:center;gap:7px;min-width:0;flex:1}
.tf .wt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tf .wl time{color:var(--t3);font-size:12.5px}
[aria-busy="true"].current{min-height:284px;gap:14px}
[aria-busy="true"] .pc{min-height:263px;gap:12px}
.tf .sk{display:block;border-radius:5px;background:var(--selected)}
.tf .scrim{position:absolute;inset:0;background:rgb(0 0 0 / 28%);display:grid;place-items:center;z-index:9}
.app.tf[style*="height:640px"] .bd{overflow:hidden}
.tf .dlg{width:380px;padding:18px;border-radius:14px;background:var(--main);border:1px solid var(--line-strong);box-shadow:var(--shadow-sheet)}
.tf .dh{display:flex;align-items:center;justify-content:space-between}
.tf .dlg h2{font-size:16px;line-height:22px;font-weight:500}
.tf .dlg p{color:var(--t3);font-size:13px;margin-bottom:8px}
.tf .opt{display:flex;align-items:center;gap:10px;min-height:40px}
.tf .opt.off{color:var(--t3)}
.tf .opt.off .check,.tf .opt.off .sw{opacity:.45}
.narrow .content{gap:24px}
.narrow .pcs,.phone .pcs{grid-template-columns:minmax(0,1fr)}
.phone{border-radius:36px}
.phone .content{padding:26px 16px 20px;gap:24px}
.tf .ph{align-items:center;flex-wrap:nowrap;justify-content:space-between}
.tf .ph>div{display:flex;flex-direction:column}
.phone .btn{min-height:44px}
.phone .step{min-height:44px}
.phone .frow .check,.phone .trow .check,.phone .step .check{outline:0}
.phone .proj,.phone .pc .name,.phone .pc .link{min-height:44px;display:flex;align-items:center}
.phone .pc dl{align-items:center;gap:0 8px}
.phone .pc dd{min-height:44px;align-items:center}
.phone .projects .blk-head{flex-wrap:wrap;gap:0 12px}
.phone .legend{order:9;width:100%}
.phone .legend .k:first-child{margin-left:0}
.wkf{border-top:1px solid var(--line)}
.ptabs{display:flex;border-top:1px solid var(--line);padding:6px 8px 14px}
.ptabs span{flex:1;display:flex;flex-direction:column;align-items:center;gap:3px;min-height:44px;justify-content:center;color:var(--t3);font-size:11.5px}
.ptabs .on{color:var(--t1)}
@media (forced-colors:active){.tf .line{stroke:CanvasText}.tf .pace{stroke:GrayText}.tf .pt{background:CanvasText}}
"""

index = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t, *_ in FRAMES)
frames = "\n".join(f"""<section class="frame" id="{i}">
<div class="frame-head"><h2>{t}</h2><span class="fid">{i} · {size}</span></div>
<p class="note">{note}</p>
<div class="stage">{html}</div>
</section>""" for i, t, size, note, html in FRAMES)

OUT.write_text(f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Orbyn Planner · Today focus</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap">
<style>{css}{CSS}.wrap{{max-width:1444px}}
</style>
</head>
<body>
{sprite}
<div class="wrap">
<header class="masthead"><div><p class="eyebrow">Orbyn Planner · v1, approved 25 Dec 2026</p><h1>Today focus</h1>
<p class="lede">What to do now, how three chosen projects are going, and what the week holds. Sample data; not built yet.</p></div>
<div class="theme"><span>Theme</span><div class="seg" id="th" role="group" aria-label="Theme"><button type="button" data-v="light">Light</button><button type="button" data-v="dark">Dark</button><button type="button" data-v="dim">Dim</button></div></div></header>
<nav aria-label="Frames"><ul class="index">{index}</ul></nav>
<main class="frames">
{frames}
</main>
</div>
{script}
</body>
</html>
""", encoding="utf-8", newline="\n")
print(f"{OUT.relative_to(ROOT)}: {len(FRAMES)} frames, {OUT.stat().st_size // 1024} KB")
