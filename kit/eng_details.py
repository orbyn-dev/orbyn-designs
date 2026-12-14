"""Builds out/eng_details.json: the thread details card (the card the Settings > General > Rows menu controls), in every state.

Assumptions are stated in each frame note and in the PR body for Orbyn Engineering 2 to correct.
"""
import json
import re
from eng_more_lib import *
from eng_settings_lib import rows_menu, DETAIL_ROWS, DETAIL_DEFAULT

CSS = EXTRA + """
.dwrap{position:relative;z-index:30;padding:12px 12px 0}
.dcard{border:1px solid var(--line);border-radius:12px;background:var(--main);display:flex;flex-direction:column;padding:2px 0 4px}
.dcard .dh{display:flex;align-items:center;gap:8px;height:32px;padding:0 12px;font-size:12px;color:var(--t3)}
.dcard .dh .ic{margin-left:auto;color:var(--t3)}
.drow{display:flex;align-items:center;gap:10px;min-height:32px;padding:4px 12px;font-size:12.5px;color:var(--t2);border-radius:8px;margin:0 4px}
.drow>.ic{flex:none;color:var(--t3)}
.drow .dl{flex:none}
.drow .dv{margin-left:auto;display:flex;flex-direction:column;align-items:flex-end;min-width:0;color:var(--t1);text-align:right}
.drow .dv small{font-size:11px;color:var(--t3);max-width:190px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.drow .dv .row1{display:flex;align-items:center;gap:8px}
.drow.act{color:var(--t1)}
.drow.act .dv{color:var(--t3);font-family:var(--mono);font-size:11.5px}
.drow.is-foc{outline:2px solid var(--t1);outline-offset:-2px}
.drow .t3,.drow .t4{color:var(--t3)}
.drow .sk{display:block;height:10px;border-radius:5px;background:var(--raise)}
.drow .amb{color:var(--amber-text)}
.dbar{width:64px;height:4px;border-radius:2px;background:var(--raise);overflow:hidden;display:block;flex:none}
.dbar i{display:block;height:100%;background:var(--t2)}
.dbar.amber i{background:var(--amber)}
.dcard.collapsed{padding-bottom:0}
.dctx{position:absolute;left:44px;top:96px;z-index:31}
"""

T = []
def add(id, title, desc, stage):
    T.append((id, title, desc, stage))

def DROW(icon, label, val="", sub="", foc=False, act=False, extra="", chev=False):
    v = ""
    if val or sub:
        v = '<span class="dv"><span class="row1">%s</span>%s</span>' % (val, ("<small>%s</small>" % sub) if sub else "")
    return '<div class="drow%s%s" role="button" tabindex="0" aria-label="%s">%s<span class="dl">%s</span>%s%s</div>' % (
        " is-foc" if foc else "", " act" if act else "", label, ic(icon), label, v, extra)

PILL_OPEN = '<span class="pillx">Open</span>'
def BAR(p, amber=False):
    return '<span class="dbar%s" role="img" aria-label="%s%% used"><i style="width:%s%%"></i></span>' % (" amber" if amber else "", p, p)
M = lambda t: '<span class="mono" style="font-size:11.5px">%s</span>' % t

R = {
    "Branch": lambda **k: DROW("branch", "Branch", M("fix/login"), "~/orbyn-engineering", **k),
    "Changes": lambda **k: DROW("diff", "Changes", num(4, 3) + ' <span class="t3">· 2 files</span>', **k),
    "Pull requests": lambda **k: DROW("pr", "Pull requests", '<span class="t2">#142</span>' + PILL_OPEN, **k),
    "Automations": lambda **k: DROW("clock", "Automations", '<span class="t2">1 task</span>', "Next run 18:00", **k),
    "Local servers": lambda **k: DROW("globe", "Local servers", M("localhost:5173"), **k),
    "Limits": lambda **k: DROW("activity", "Limits", '<span class="t2">5h 62% left <span class="t4">·</span> Weekly 88% left</span>', **k),
    "Usage": lambda **k: DROW("chart", "Usage", '<span class="t2">38k tokens</span>', "This thread", **k),
    "Scripts": lambda **k: DROW("term", "Scripts", '<span class="t2">4 scripts</span>', "dev · typecheck · lint · build", **k),
    "Open in editor": lambda **k: DROW("edit", "Open in editor", "⌘O", act=True, **k),
}

def CARD(on=None, over=None, collapsed=False, foc=None, menu=False):
    on = DETAIL_DEFAULT if on is None else on
    over = over or {}
    head = '<div class="dh" role="button" tabindex="0" aria-expanded="%s">Details%s</div>' % ("false" if collapsed else "true", ic("right" if collapsed else "down"))
    body = "" if collapsed else "".join(over.get(r) or R[r](foc=(foc == r)) for r in DETAIL_ROWS if r in on)
    card = '<div class="dcard%s" role="group" aria-label="Thread details">%s%s</div>' % (" collapsed" if collapsed else "", head, body)
    m = ('<div class="dctx">%s</div>' % rows_menu(on, style="position:static;")) if menu else ""
    return '<div class="dwrap">%s%s</div>' % (card, m)

def THR(status):
    return COL(HDR(status=status) + TL(YOU(Q1), BASE_STEPS, SAY("The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.")) + COMP())

def DONE():
    return ic("check") + "Done · 1m 16s"

def CONSOLE(card, thread_status=None, slim=False):
    _body = FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + ("" if slim else HUNK())
    panel = PANEL("Diff", PB(_body),
                  tabs=["Diff", "Files", "Browser", "Activity", "Side chat"], pre=card)
    return APP(THR(thread_status or DONE()), panel)

N_OPEN = ("Console layout: the card sits at the top of the side panel, above its tabs. "
          "Build note: where the card sits in each layout is a design assumption for Engineering 2 to confirm; "
          "the values shown (branch, counts, ports, percentages) are samples.")

add("thread-details", "Thread details card",
    "The card for the open thread: one row for each setting turned on in Settings › General › Rows, in the app’s order. Eight of nine rows are on by default. Open in editor is an action row with its shortcut. " + N_OPEN,
    CONSOLE(CARD()))

add("thread-details-usage", "Thread details card, Usage turned on",
    "Usage is off by default. Turning it on in the Rows menu adds its row between Limits and Scripts and the button in Settings reads 9 of 9 on. The row shows this thread’s token use, a sample value here.",
    CONSOLE(CARD(on=DETAIL_ROWS)))

add("thread-details-menu", "Thread details card, right-click menu",
    "Right-clicking the card opens the same checkable Rows menu as the button in Settings. Each item toggles at once and the menu stays open, so several rows can be changed in one visit. Escape or a click outside closes it and returns focus to the card.",
    CONSOLE(CARD(menu=True)))

add("thread-details-collapsed", "Thread details card, collapsed",
    "The header collapses the card to one line and the chevron points right. The choice is remembered per window. Build note: collapsing is assumed from the card having a header; remove it if the app has no collapse.",
    CONSOLE(CARD(collapsed=True)))

CSS += """
.dauto{margin:0 8px 4px 40px;display:flex;flex-direction:column;gap:4px}
.dauto .tk{text-align:left;display:flex;align-items:center;gap:8px;min-height:32px;padding:4px 8px;border-radius:8px;background:var(--raise);font-size:12px;color:var(--t1)}
.dauto .tk b{font-weight:500;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dauto .tk small{color:var(--t3);font-size:11px}
.dauto .tk .end{margin-left:auto;display:flex;gap:2px;flex:none}
"""
def TASK(name, sched, nxt, paused=False):
    ctl = B("play" if paused else "pause", "Resume" if paused else "Pause") + B("play", "Run now") + B("edit", "Edit")
    if paused:
        ctl = B("play", "Resume") + B("edit", "Edit")
    return ('<div class="tk"><span style="display:flex;flex-direction:column;align-items:flex-start;min-width:0;flex:1"><b>%s</b><small>%s · %s</small></span>'
            '<span class="end">%s</span></div>') % (name, sched, nxt, ctl)

AUTO_ROW = (DROW("clock", "Automations", '<span class="t2">2 tasks</span>', "Next run 18:00", extra=ic("down"))
            + '<div class="dauto">' + TASK("Nightly typecheck", "Every day at 18:00", "Next run 18:00")
            + TASK("Weekly dependency check", "Mondays at 09:00", "Paused", paused=True) + '</div>')
add("thread-details-automations", "Thread details card, Automations open",
    "The row lists only the scheduled tasks bound to this thread, with the same controls as Settings › Scheduled tasks: Pause or Resume, Run now and Edit. An enabled task shows its next run time, refreshed every 30 seconds; a paused task says Paused and offers Resume. With none, the row says “No automations on this thread” (see the empty card). The card is shown with three rows turned on so the open list has room.",
    CONSOLE(CARD(on=["Branch", "Automations", "Open in editor"], over={"Automations": AUTO_ROW}), slim=True))

EMPTY = {
    "Changes": DROW("diff", "Changes", '<span class="t3">No changes</span>'),
    "Pull requests": DROW("pr", "Pull requests", '<span class="t3">Not opened</span>'),
    "Automations": DROW("clock", "Automations", '<span class="t3">No automations on this thread</span>'),
    "Local servers": DROW("globe", "Local servers", '<span class="t3">None running</span>'),
    "Scripts": DROW("term", "Scripts", '<span class="t3">None in this project</span>'),
}
add("thread-details-empty", "Thread details card, nothing yet",
    "A new thread with no changes, no pull request, no tasks, no running servers and no scripts. Each row says so in quiet text instead of disappearing, so the card keeps its shape. Branch, Limits and Open in editor still show.",
    CONSOLE(CARD(over=EMPTY), thread_status=ic("clock") + "Ready"))

NEAR = DROW("activity", "Limits", '<span class="amb">5h 18% left</span> <span class="t4">·</span> <span class="t2">Weekly 88% left</span>')
add("thread-details-limit-near", "Thread details card, a limit near the cap",
    "The row shows exactly what the app shows, “<window> N% left” for each limit window, on a fixed check interval. A window turns amber with --amber-text at 20% left or less; the other window stays quiet. Build note: the amber state is new behaviour, built together with the card.",
    CONSOLE(CARD(over={"Limits": NEAR})))

REACHED = DROW("activity", "Limits", '<span class="amb">5h 0% left</span> <span class="t4">·</span> <span class="t2">Weekly 88% left</span>')
add("thread-details-limit-reached", "Thread details card, a limit reached",
    "At 0% left the window reads “5h 0% left” and stays amber, not red, because the next step is the person’s call (wait or switch model) and nothing has failed. The thread’s limit banner carries the action; the card only repeats the state.",
    CONSOLE(CARD(over={"Limits": REACHED}),
            thread_status='<span class="dot amber"></span>Usage limit reached'))

SK = lambda w: '<span class="dv"><span class="sk" style="width:%spx"></span></span>' % w
LOAD = {
    "Pull requests": '<div class="drow" aria-busy="true">%s<span class="dl">Pull requests</span>%s</div>' % (ic("pr"), SK(70)),
    "Local servers": '<div class="drow" aria-busy="true">%s<span class="dl">Local servers</span>%s</div>' % (ic("globe"), SK(96)),
}
add("thread-details-loading", "Thread details card, loading",
    "Rows that wait for data (Pull requests, Local servers) show nothing for the first 400ms, then a still grey bar in the value position. The other rows are already filled. No shimmer; with reduced motion nothing changes.",
    CONSOLE(CARD(over=LOAD)))

ERR = DROW("pr", "Pull requests", '<span class="t3">GitHub unreachable</span>', extra='<span class="ghost sm" role="button" style="margin-left:8px">Try again</span>')
add("thread-details-error", "Thread details card, GitHub unreachable",
    "If the pull request can’t be loaded because GitHub doesn’t answer, the row says so and offers Try again. The rest of the card is unaffected. The wording matches the Pull requests page.",
    CONSOLE(CARD(over={"Pull requests": ERR})))

OFF = DROW("pr", "Pull requests", '<span class="t3">Offline</span>')
add("thread-details-offline", "Thread details card, offline",
    "With no network the Pull requests row says Offline and has no button, because trying again can’t help yet. It recovers by itself when the connection returns. “Offline” here means this device has no network.",
    CONSOLE(CARD(over={"Pull requests": OFF})))

add("thread-details-focus", "Thread details card, keyboard focus on a row",
    "Rows are buttons in the tab order. The focused row gets a 2px ring in --t1 inside its own edges. Enter opens what the row names (Changes opens the Diff tab, Pull requests opens the pull request, Local servers opens the address, Open in editor opens the editor). That each row opens something is an assumption from the row names.",
    CONSOLE(CARD(foc="Pull requests")))

# ---- other layouts, built from the published layout frames ----
def layout_stage(sid):
    m = re.search(r'<section id="%s">.*?<div class="stage">(.*?)</div></section>' % sid, PUB, re.S)
    return m.group(1)

LED = layout_stage("shell-ledger")
aside = re.search(r'<aside class="panel" style="width:300px;padding:18px 20px;gap:2px">.*?</aside>', LED, re.S)
assert aside
rail = ('<aside class="panel" style="width:300px;padding:0"><div class="grp" style="padding:16px 20px 0">Waiting on you</div>'
        '<div class="kv" style="height:30px;padding:0 20px"><span>Run 3</span><b style="color:var(--amber-text)">1 approval</b></div>'
        + CARD() + '<div style="margin-top:auto;display:flex;gap:6px;padding:0 20px 18px"><span class="ghost">' + ic("diff") + 'Open diff</span><span class="ghost">' + ic("term") + 'Terminal</span></div></aside>')
LED2 = LED.replace(aside.group(0), rail)
add("thread-details-ledger", "Thread details card, Ledger layout",
    "In Ledger the card is the details rail: it replaces the rail’s older key-value list (Waiting, Changes, Tests, Branch, Worktree, Pull request, Model, Context) and keeps the Waiting on you line above it, with Open diff and Terminal below. Build note: the older rows are retired in favour of the app’s nine rows; Tests, Model and Context are not rows of the card.",
    LED2)

RD = layout_stage("shell-reading")
k = RD.index('<div class="ptabs btabs">')
RD2 = RD[:k] + CARD() + RD[k:]
add("thread-details-reading", "Thread details card, Reading layout",
    "In Reading the card sits at the top of the floating side panel, above its tabs, like Console. With the drawer closed the card is not shown; open it from the title bar’s panel button.",
    RD2)

ids = [s[0] for s in T]
assert len(ids) == len(set(ids)), "duplicate ids"
_src_ids = set(re.findall(r'<section id="([^"]*)"', open(ROOT + "/pub/orbyn-engineer-designs.src.html").read()))
assert not (set(ids) & _src_ids), set(ids) & _src_ids
body = '<p class="group-h">Thread details card</p>' + "".join(section(*s) for s in T)
toc = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for s in T)
json.dump({"body": body, "toc": toc, "count": len(ids), "css": CSS, "ids": ids}, open(ROOT + "/out/eng_details.json", "w"))
print("ok", len(ids))
for s in T:
    print(s[0], "|", s[1])
