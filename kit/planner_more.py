"""More Orbyn Planner states: panels, tabs and list states. Writes out/planner_more.json {groups:[[name,html]], toc, count, css}.
Uses the page's own markup (window, sidebar, rows, cards) rather than kit chrome, so it matches existing screens."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ic, section

ROOT = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad"

CSS = """
/* Planner states: pieces the added screens need */
.sheet{position:relative}
.phone{position:relative}
.icb{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:8px;color:var(--t3);flex:none}
.icb.on{background:var(--sel);color:var(--t1)}
.icb.fill{background:var(--raise)}
.panel{width:380px;background:var(--main);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}
.ptabs{display:flex;gap:2px;padding:14px 14px 10px;align-items:center;flex:none}
.ptabs .end{margin-left:auto;display:flex;gap:2px}
.pbody{display:flex;flex-direction:column;min-height:0;flex:1;padding:0 6px}
.toast{position:absolute;right:18px;bottom:18px;background:var(--main);border-radius:12px;padding:10px 12px 10px 14px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;align-items:center;gap:12px;z-index:6;font-size:12.5px;color:var(--t1);min-width:300px}
.app[data-th="dark"] .toast,.app[data-th="dim"] .toast{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.toast .ta{margin-left:auto;display:flex;gap:6px}
.tgl{width:30px;height:18px;border-radius:999px;background:var(--line2);position:relative;display:inline-block;flex:none}
.tgl::after{content:"";position:absolute;left:2px;top:2px;width:14px;height:14px;border-radius:50%;background:var(--main)}
.tgl.on{background:var(--t1)}.tgl.on::after{left:14px}
.sel{display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12.5px}
.segx{display:inline-flex;background:var(--raise);border-radius:9px;padding:2px;gap:2px}
.segx span{white-space:nowrap;height:24px;padding:0 10px;border-radius:7px;display:inline-flex;align-items:center;font-size:12px;color:var(--t3)}
.segx span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}
.srow{display:flex;align-items:center;gap:16px;min-height:52px;border-top:1px solid var(--line);padding:8px 0}
.srow:last-child{border-bottom:1px solid var(--line)}
.srow .lab2{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
.srow .lab2 b{font-weight:400;color:var(--t1)}.srow .lab2 small{color:var(--t3);font-size:12px}
.phonepair{display:flex;gap:28px;justify-content:center;padding:6px 0}
.menu{position:absolute;background:var(--main);border-radius:12px;padding:5px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:1px;z-index:5;font-size:12.5px}
.app[data-th="dark"] .menu,.app[data-th="dim"] .menu{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.mi{display:flex;align-items:center;gap:9px;height:30px;padding:0 9px;border-radius:8px;color:var(--t2);white-space:nowrap}
.mi.on{background:var(--sel);color:var(--t1)}
.mi .k{margin-left:auto;font-family:var(--mono);font-size:10.5px;color:var(--t3);padding-left:18px}
.msep{height:1px;background:var(--line);margin:4px 2px}
.scrim{position:absolute;inset:0;background:rgba(0,0,0,.16);display:grid;place-items:center;z-index:4}
.app[data-th="dark"] .scrim,.app[data-th="dim"] .scrim{background:rgba(0,0,0,.5)}
.scrim.bottom{place-items:end stretch}
.dlg{background:var(--main);border-radius:16px;padding:20px 22px;display:flex;flex-direction:column;gap:12px;box-shadow:0 16px 48px rgba(0,0,0,.18),0 0 0 1px var(--line2)}
.dlg h4{margin:0;font-size:16px;font-weight:500;color:var(--t1)}
.dlg p{margin:0;color:var(--t3)}
.dlg .acts{display:flex;gap:6px;justify-content:flex-end}
.skel{height:12px;border-radius:6px;background:var(--raise);display:block}
.app .btn,.app .ghost,.app .sel{white-space:nowrap}
.btn.sm,.ghost.sm{height:26px;padding:0 10px;border-radius:8px;font-size:12px}
.btn.lg,.ghost.lg{height:40px;padding:0 16px;border-radius:12px;font-size:13.5px}
.btn.dis{opacity:.4}.ghost.dis{opacity:.45}
.pm-aside{border-left:1px solid var(--line);padding:18px 20px;display:flex;flex-direction:column;gap:8px;position:relative;min-height:0;overflow:hidden}
.pm-av{width:22px;height:22px;border-radius:50%;display:inline-grid;place-items:center;font-size:10px;font-weight:500;background:var(--sel);color:var(--t1);flex:none}
.pm-hot{background:var(--sel);border-radius:8px;padding:0 8px;margin:0 -8px}
.pm-note{font-size:12.5px;color:var(--t3)}
.pm-bar{white-space:nowrap;position:absolute;left:50%;transform:translateX(-50%);bottom:18px;z-index:6;display:flex;align-items:center;gap:6px;background:var(--btn);color:var(--btnt);border-radius:12px;padding:8px 10px 8px 16px;font-size:12.5px;box-shadow:0 10px 30px rgba(0,0,0,.18)}
.pm-bar .gb{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:rgba(127,127,127,.28);color:inherit}
.pm-drag{box-shadow:0 0 0 1px var(--line2),0 12px 28px rgba(0,0,0,.2);transform:rotate(1.5deg)}
.pm-slot{border:1.5px dashed var(--line2);border-radius:10px;height:44px;display:grid;place-items:center;color:var(--t3);font-size:12px}
.lane.pm-over{box-shadow:inset 0 0 0 1.5px var(--t3)}
.ev.busy{border-left-color:var(--t4);color:var(--t3)}
.ev.busy small{display:none}
.ev.pm-ld{border-left-color:var(--line2)}
.pm-mm{display:grid;grid-template-columns:repeat(7,1fr);gap:2px;text-align:center;font-size:12px}
.pm-mm span{height:30px;display:grid;place-items:center;border-radius:8px;color:var(--t2)}
.pm-mm .h{height:22px;color:var(--t3);font-size:11px}
.pm-mm .o{color:var(--t3)}.pm-mm .sl{background:var(--btn);color:var(--btnt)}.pm-mm .td{box-shadow:inset 0 0 0 1px var(--line2)}
.pm-day{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.pm-day span{display:flex;flex-direction:column;align-items:center;gap:2px;padding:8px 0;border-radius:12px;background:var(--raise);color:var(--t3);font-size:11.5px}
.pm-day span b{font-weight:500;font-size:16px;color:var(--t1)}.pm-day span.on{background:var(--btn);color:var(--btnt)}.pm-day span.on b{color:var(--btnt)}
.pm-day i{width:5px;height:5px;border-radius:50%;background:var(--t4);display:block}.pm-day .on i{background:var(--btnt)}
.phone .sheetp{position:absolute;left:0;right:0;bottom:0;background:var(--main);border-radius:22px 22px 0 0;padding:10px 20px 28px;display:flex;flex-direction:column;gap:8px;box-shadow:0 -10px 40px rgba(0,0,0,.18);z-index:5}
.phone .sheetp .grab{width:36px;height:4px;border-radius:2px;background:var(--line2);margin:0 auto 6px}
.phone .scrim{border-radius:0}
"""

# ---------- the page's own markup ----------
LIGHTS = '<div class="lights"><i></i><i></i><i></i></div>'
NAVS = [("Today", "home", ""), ("Tasks", "check", '<span class="n amber">2 due</span>'), ("Calendar", "cal", ""), ("Booking", "calcheck", ""),
        ("Lists", "list", ""), ("Projects", "folder", ""), ("Notifications", "bell", '<span class="n">2</span>')]


def ICN(n, cls="ic"):
    return f'<svg class="{cls}"><use href="#i-{n}"/></svg>'


def SIDE(active):
    out = f'<aside class="side"><div class="search">{ICN("search","ic sm")}Search or add<kbd>⌘K</kbd></div>'
    for l, i, n in NAVS:
        out += f'<div class="nav{" on" if l == active else ""}">{ICN(i)}{l}{n}</div>'
    out += f'<div class="nav{" on" if active == "Settings" else ""}" style="margin-top:auto">{ICN("gear")}Settings</div></aside>'
    return out


def W(crumb, active, main):
    return f'<div class="app"><div class="tb">{LIGHTS}<b>Orbyn</b><span>{crumb}</span></div><div class="body">{SIDE(active)}<main class="sheet">{main}</main></div></div>'


def PH(title, sub="", acts="", size=None):
    st = f' style="font-size:{size}px"' if size else ""
    return f'<div class="ph"><h3{st}>{title}</h3><span class="sub">{sub}</span><div class="acts">{acts}</div></div>'


def BTN(label, icon=None, k=""):
    return f'<span class="btn{" " + k if k else ""}">{ICN(icon, "ic sm") if icon else ""}{label}</span>'


def GH(label, icon=None, k=""):
    return f'<span class="ghost{" " + k if k else ""}">{ICN(icon, "ic sm") if icon else ""}{label}</span>'


def PILL(label, on=False):
    return f'<span class="pill{" on" if on else ""}">{label}</span>'


def PX(label, k="", icon=None):
    return f'<span class="pillx{" " + k if k else ""}">{ICN(icon, "ic sm") if icon else ""}{label}</span>'


def KV(k, v, st=""):
    return f'<div class="kv"{(" style=%r" % st).replace(chr(39), chr(34)) if st else ""}><span>{k}</span><b>{v}</b></div>'


def KVH(k, v):
    return f'<div class="kv pm-hot"><span>{k}</span><b>{v}</b></div>'


def BH(t, r="", st="", amber=False):
    return f'<div class="bh"{(" style=" + chr(34) + st + chr(34)) if st else ""}><b{" style=" + chr(34) + "color:var(--amber)" + chr(34) if amber else ""}>{t}</b><span>{r}</span></div>'


def CHK(done=False):
    return f'<span class="check{" done" if done else ""}"></span>'


def ROW3(t, m="", done=False, sel=False, amber=False, ico=None):
    cls = ' style="grid-template-columns:16px minmax(0,1fr) auto;background:var(--sel);border-radius:8px;padding:0 8px"' if sel else ' style="grid-template-columns:16px minmax(0,1fr) auto"'
    w = f'<span class="what t4" style="text-decoration:line-through">{t}</span>' if done else f'<span class="what">{t}</span>'
    mm = f'<span class="meta" style="color:var(--amber);font-weight:500">{m}</span>' if amber else f'<span class="meta">{m}</span>'
    return f'<div class="row"{cls}>{CHK(done)}{w}{mm}</div>'


def SW(c):
    return f'<span class="sw" style="background:var(--{c})"></span>'


def AV(t):
    return f'<span class="pm-av">{t}</span>'


def SK(w=100, h=12, st=""):
    return f'<span class="skel" style="width:{w}{"%" if isinstance(w, int) and w <= 100 else "px"};height:{h}px;{st}"></span>'


def SKW(w, h=12):
    return f'<span class="skel" style="width:{w}px;height:{h}px"></span>'


def SPIN(t):
    return f'<span style="display:inline-flex;align-items:center;gap:8px;color:var(--t3)"><span class="spin" aria-hidden="true"></span>{t}</span>'


def ERRC(title, body, acts):
    return f'<div class="card" style="gap:8px;box-shadow:inset 0 0 0 1px var(--red-bg)"><span style="display:flex;align-items:center;gap:8px"><svg class="ic sm" style="color:var(--red)"><use href="#i-alert"/></svg><b style="font-weight:500">{title}</b></span><span class="t3">{body}</span><span style="display:flex;gap:6px">{acts}</span></div>'


def MENU(st, items, w=240, head=""):
    h = f'<div class="grp" style="padding:8px 9px 4px">{head}</div>' if head else ""
    out = f'<div class="menu" style="{st};width:{w}px">{h}'
    for it in items:
        if it == "-":
            out += '<div class="msep"></div>'
            continue
        lab, on, right = (it + (False, ""))[:3] if isinstance(it, tuple) else (it, False, "")
        out += f'<div class="mi{" on" if on else ""}">{lab}{"<span class=k>" + right + "</span>" if right else ""}</div>'
    return out + "</div>"


def SCRIM(inner, bottom=False):
    return f'<div class="scrim{" bottom" if bottom else ""}">{inner}</div>'


def DLG(title, body, acts, w=420):
    return f'<div class="dlg" style="width:{w}px"><h4>{title}</h4>{body}<div class="acts">{acts}</div></div>'


def RADIO(label, sub="", on=False):
    d = f'<i style="width:7px;height:7px;border-radius:50%;background:var(--t1)"></i>' if on else ""
    s = f'<small class="t3" style="display:block;font-size:12px;margin-top:2px">{sub}</small>' if sub else ""
    return f'<div style="display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-radius:10px;border:1px solid {"var(--t1)" if on else "var(--line2)"}"><span style="width:14px;height:14px;border-radius:50%;border:1.5px solid var(--t1);display:inline-grid;place-items:center;flex:none;margin-top:2px">{d}</span><span><span style="color:var(--t1)">{label}</span>{s}</span></div>'


def FIELD(text, ph=False, st=""):
    return f'<div class="field" style="{"" if ph else "color:var(--t1);"}{st}">{text}</div>'


def FEED(items):
    return "".join(f'<div class="kv" style="height:auto;align-items:flex-start;padding:6px 0;border-top:1px solid var(--line)"><span style="display:flex;gap:10px">{a}<span><span style="color:var(--t1)">{t}</span><br><span class="t4" style="font-size:12px">{s}</span></span></span></div>' for a, t, s in items)


# ---------- task panel ----------
TLEFT = (PH("Tasks", "6 open", BTN("Add a task", "plus")) +
         '<div class="pad">' + BH("Today", "3") + "{r1}" + ROW3("Send the launch brief to Priya", "12:00", amber=True) + ROW3("Pick up dry cleaning", "Errands") +
         BH("This week", "3") + ROW3("Prepare the launch slides", "Thu 13") + ROW3("Book the dentist", "Fri 14") + ROW3("Choose kitchen tiles", "Mon 10") + "</div>")


def tleft(sel=True, gone=False):
    r1 = "" if gone else ROW3("Fix the sign-up email bug", "17:00", sel=sel, amber=True)
    h = TLEFT.replace("{r1}", r1)
    if gone:
        h = h.replace("6 open", "5 open").replace(BH("Today", "3"), BH("Today", "2"))
    return f'<div style="display:flex;flex-direction:column;min-width:0;min-height:0">{h}</div>'


def thead(title="Fix the sign-up email bug", done=False):
    return f'<div style="display:flex;align-items:center;gap:10px">{CHK(done)}<b style="font-weight:500;font-size:16px">{title}</b></div>'


def tprops(hot=None, due="Today 17:00", lst="Work", rep="Never", rem="1 hour before", pri="High", who=None):
    rows = [("Due", due), ("List", lst), ("Priority", pri), ("Repeat", rep), ("Reminder", rem)]
    if who:
        rows.insert(2, ("Assigned to", who))
    out = ""
    for k, v in rows:
        vv = f'<span style="color:var(--amber)">{v}</span>' if k == "Due" else v
        out += KVH(k, vv) if k == hot else KV(k, vv)
    return out


TFOOT = f'<div style="margin-top:auto;display:flex;gap:6px">{GH("Delete")}{BTN("Complete")}</div>'


def tw(aside, left=None, over="", crumb="Tasks", ratio=420):
    left = tleft() if left is None else left
    return W(crumb, "Tasks", f'<div style="display:grid;grid-template-columns:minmax(0,1fr) {ratio}px;flex:1;min-height:0">{left}<aside class="pm-aside">{aside}</aside></div>{over}')


def minimonth(sel=7):
    cells = ""
    for d in ["M", "T", "W", "T", "F", "S", "S"]:
        cells += f'<span class="h">{d}</span>'
    days = [(27, 1), (28, 1), (29, 1), (30, 1), (31, 1)] + [(i, 0) for i in range(1, 31)]
    for d, o in days:
        cls = "o" if o else ("sl" if d == sel else "")
        cells += f'<span class="{cls}">{d}</span>'
    return f'<div class="pm-mm">{cells}</div>'


# 1 loading
task_loading = tw(f'''<div style="display:flex;align-items:center;gap:10px">{CHK()}{SKW(220,16)}</div>
{SPIN("Loading this task")}
''' + "".join(f'<div class="kv"><span>{k}</span>{SKW(90)}</div>' for k in ["Due", "List", "Priority", "Repeat", "Reminder"]) +
                  BH("Checklist") + f'<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{CHK()}{SKW(180)}<span></span></div>' * 3, left=tleft(True))

# 2 error
task_error = tw(ERRC("Couldn’t open this task", "It may have been deleted on another device, or your connection dropped. Your other tasks are fine.", GH("Close") + BTN("Try again")), left=tleft(True))

# 3 subtasks
task_sub = tw(thead() + tprops() + BH("Subtasks", "1 of 3") + '<div class="meter"><i style="width:33%"></i></div>' +
              f'''<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{CHK(True)}<span class="what t4" style="text-decoration:line-through">Reproduce it</span><span class="meta">Sam</span></div>
<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{CHK()}<span class="what">Ship the fix</span><span class="meta" style="display:inline-flex;align-items:center;gap:6px">{AV("MC")}Today 15:00</span></div>
<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{CHK()}<span class="what">Tell support</span><span class="meta">No date</span></div>
<div class="field" style="margin-top:4px">{ICN("plus","ic sm")}<span style="margin-left:8px">Add a subtask</span></div>
<span class="pm-note">Subtasks can have their own date and person. Completing all three offers to complete this task.</span>''' + TFOOT)

# 4 attachments
task_att = tw(thead() + tprops() + BH("Attachments", "3") +
              f'''<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{ICN("doc","ic sm")}<span class="what">sign-up-email-log.pdf</span><span class="meta">240 KB</span></div>
<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{ICN("doc","ic sm")}<span class="what">welcome-email.png</span><span class="meta">1.2 MB</span></div>
<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{ICN("doc","ic sm")}<span class="what">passkey-trace.txt<div class="meter" style="margin-top:6px;max-width:220px"><i style="width:55%"></i></div></span><span class="meta">Uploading 55%</span></div>
<div class="banner err" style="margin-top:4px">{ICN("alert","ic sm").replace('class="ic sm"','class="ic sm" style="color:var(--red)"')}Couldn’t upload support-thread.pdf. It’s over the 25 MB limit.<span class="end">{GH("Dismiss","","sm")}</span></div>
<span style="padding-top:6px">{GH("Add a file","clip","sm")}</span>
<span class="pm-note">Files are encrypted on this device before they sync.</span>''' + TFOOT)

# 5 recurring
days = "".join(f'<span style="width:30px;height:30px;border-radius:50%;display:inline-grid;place-items:center;font-size:12px;{"background:var(--btn);color:var(--btnt)" if d in "F" and i == 4 else "background:var(--raise);color:var(--t2)"}">{d}</span>' for i, d in enumerate("MTWTFSS"))
task_rec = tw(thead() + tprops(hot="Repeat", rep="Every week") +
              f'''<div class="card" style="gap:10px;margin-top:4px"><span class="segx" style="align-self:flex-start"><span>Daily</span><span class="on">Weekly</span><span>Monthly</span><span>Yearly</span></span>
<div class="kv" style="height:auto"><span>Every</span><b>1 week</b></div><div style="display:flex;gap:6px">{days}</div>
<div class="kv"><span>Ends</span><b>Never</b></div><span class="pm-note">Next: Fri 14 Nov, 17:00. Completing it creates the next one.</span></div>
<div style="display:flex;gap:6px;justify-content:flex-end">{GH("Never repeat")}{BTN("Done")}</div>''' + "", )

# 6 reminder picker
task_rem = tw(thead() + tprops(hot="Reminder") + BH("Checklist", "1 of 3") +
              f'''<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{CHK(True)}<span class="what t4" style="text-decoration:line-through">Reproduce it</span><span class="meta"></span></div><div class="row" style="grid-template-columns:16px minmax(0,1fr) auto">{CHK()}<span class="what">Ship the fix</span><span class="meta"></span></div>''' +
              MENU("top:222px;right:20px", [("At the due time",), ("15 minutes before",), ("1 hour before", True, "Selected"), ("1 day before",), ("On the day at 08:00",), "-", ("Pick a time…",), ("No reminder",)], 250, "Remind me") +
              f'<div class="pm-note" style="margin-top:auto">Reminders reach you by app and email, set in Settings.</div>' + TFOOT)

# 7 comments and activity
task_com = tw(thead() + f'<div class="tabs2" style="padding:0;margin:4px 0 4px"><span class="tab2">Details</span><span class="tab2 on">Comments · 3</span><span class="tab2">Activity</span></div>' +
              FEED([(AV("MC"), "Can you also check the passkey path?", "Maya Chen · 10:12"), (AV("SR"), "Yes, doing it after lunch.", "You · 10:20"), (AV("PS"), "Support has two more reports from this morning.", "Priya Shah · 11:05")]) +
              f'<div style="margin-top:auto;display:flex;flex-direction:column;gap:8px"><div class="field" style="height:64px;align-items:flex-start;padding-top:10px">Write a comment</div><div style="display:flex;justify-content:space-between;align-items:center"><span class="pm-note">Maya and Priya are notified.</span>{BTN("Comment")}</div></div>')

# 8 assignee
task_who = tw(thead() + tprops(hot="Assigned to", who="Sam Rivera") +
              MENU("top:152px;right:20px", [f'<div class="field" style="height:30px;width:100%;border:0;background:var(--raise)">{ICN("search","ic sm")}<span style="margin-left:8px">Find a person</span></div>',
                                            (AV("SR") + " Sam Rivera (you)", True, "Assigned"), (AV("MC") + " Maya Chen",), (AV("PS") + " Priya Shah",),
                                            f'<span class="t4" style="padding:6px 9px;white-space:normal;line-height:1.4">Jordan (builder) can view this list, so can’t be assigned.</span>'], 260) +
              f'<div class="pm-note" style="margin-top:auto">Only people who can edit the list can be assigned. They’re notified when you assign them.</div>' + TFOOT)

# 9 date picker
task_date = tw(thead() + tprops(hot="Due") +
               f'''<div class="menu" style="top:78px;right:20px;width:290px;padding:12px;gap:10px"><div style="display:flex;align-items:center;justify-content:space-between;color:var(--t1)"><span class="icb">{ICN("left","ic sm")}</span><b style="font-weight:500">November 2026</b><span class="icb">{ICN("right","ic sm")}</span></div>{minimonth()}
<div style="display:flex;gap:6px"><div class="field" style="flex:1;height:32px;color:var(--t1)">17:00</div>{GH("No time","","sm")}</div>
<div style="display:flex;gap:6px;flex-wrap:wrap">{PILL("Today")}{PILL("Tomorrow")}{PILL("Next week")}{PILL("No date")}</div></div>''' + TFOOT)

# 10 move to list
task_move = tw(thead() + tprops(hot="List") +
               MENU("top:112px;right:20px", [f'<div class="field" style="height:30px;width:100%;border:0;background:var(--raise)">{ICN("search","ic sm")}<span style="margin-left:8px">Move to a list</span></div>',
                                             (ICN("inbox", "ic sm") + " Inbox",), (SW("c2") + " Groceries", False, "Shared"), (SW("c1") + " Work", True, "Current"), (SW("c3") + " Home",), (SW("c4") + " Errands",), "-", (ICN("plus", "ic sm") + " New list",)], 250) + TFOOT)

# 11 delete with undo
task_del = tw(f'<div style="flex:1;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px;text-align:center"><b style="font-weight:500;font-size:15px;color:var(--t1)">No task selected</b><span class="t3">Pick a task to see its details.</span></div>', left=tleft(gone=True),
              over=f'<div class="toast">{ICN("trash","ic sm")}<span>“Fix the sign-up email bug” deleted. Kept for 30 days.</span><div class="ta">{GH("Undo","","sm")}</div></div>')

# ---------- event panel ----------
ELEFT = (PH("Friday 7 November", "Agenda", BTN("New event", "plus")) + '<div class="pad">' + BH("Today") +
         "{r1}{r2}{r3}" + BH("Mon 10") +
         '<div class="row"><span class="time">09:00</span><span class="sw" style="background:var(--c1)"></span><span class="what">Launch stand-up</span><span class="meta">30 min</span></div><div class="row"><span class="time">18:00</span><span class="sw" style="background:var(--c4)"></span><span class="what">Swim</span><span class="meta">1h</span></div></div>')


def eleft(clash=False, sel="book"):
    s = ' style="background:var(--sel);border-radius:8px;padding:0 8px"'
    r1 = '<div class="row"><span class="time">09:00</span><span class="sw" style="background:var(--c1)"></span><span class="what">Team planning: spring launch</span><span class="meta">Room 3</span></div>'
    r2 = '<div class="row"><span class="time">13:00</span><span class="sw" style="background:var(--c2)"></span><span class="what">Lunch with Maya</span><span class="meta">1h</span></div>'
    if clash:
        r2 = '<div class="row" style="background:var(--amber-bg);border-radius:8px;padding:0 8px"><span class="time">13:30</span><span class="sw" style="background:var(--c2)"></span><span class="what">Lunch with Maya</span><span class="meta" style="color:var(--amber);font-weight:500">Overlaps</span></div>'
    r3 = f'<div class="row"{s if sel else ""}><span class="time">{"13:00" if clash else "15:00"}</span><span class="sw" style="background:var(--c3)"></span><span class="what">{"Call with the builder" if clash else "Book club"}</span><span class="meta">{"Video" if clash else "Library"}</span></div>'
    return f'<div style="display:flex;flex-direction:column;min-width:0;min-height:0">{ELEFT.replace("{r1}", r1).replace("{r2}", r2).replace("{r3}", r3)}</div>'


def ehead(title="Book club", c="c3"):
    return f'<div style="display:flex;align-items:center;gap:10px">{SW(c)}<b style="font-weight:500;font-size:16px">{title}</b></div>'


def ew(aside, left=None, over="", ratio=420):
    left = eleft() if left is None else left
    return W("Calendar", "Calendar", f'<div style="display:grid;grid-template-columns:minmax(0,1fr) {ratio}px;flex:1;min-height:0">{left}<aside class="pm-aside">{aside}</aside></div>{over}')


EFOOT = f'<div style="margin-top:auto;display:flex;gap:6px">{GH("Delete")}{GH("Duplicate")}{BTN("Save")}</div>'
EPROPS = KV("When", "Fri 7 Nov · 15:00 to 17:00") + KV("Calendar", "Personal") + KV("Where", "Library, level 2") + KV("Repeat", "Every 2 weeks") + KV("Reminder", "30 minutes before")

ev_inv = ew(ehead() + EPROPS + BH("People", "4") +
            f'''<div class="kv"><span style="display:flex;align-items:center;gap:8px">{AV("MC")}Maya Chen</span><b>Going</b></div>
<div class="kv"><span style="display:flex;align-items:center;gap:8px">{AV("PS")}Priya Shah</span><b>Maybe</b></div>
<div class="kv"><span style="display:flex;align-items:center;gap:8px">{AV("JB")}Jordan</span><b class="t3">Declined</b></div>
<div class="kv"><span style="display:flex;align-items:center;gap:8px">{AV("AL")}alex@example.com</span><b class="t3">No reply</b></div>
<div class="pm-note">1 going · 1 maybe · 1 declined · 1 no reply</div>
<div class="field" style="margin-top:2px">{ICN("plus","ic sm")}<span style="margin-left:8px">Invite by email</span></div>
<div class="kv"><span>Send updates to guests</span><b><span class="tgl on"></span></b></div>''' + EFOOT)

ev_rec = ew(ehead() + EPROPS + BH("People", "3") + KV("Maya Chen", "Going") + KV("alex@example.com", '<span class="t3">No reply</span>') + EFOOT,
            over=SCRIM(DLG("Change a repeating event", RADIO("Only this event", "Fri 7 Nov", True) + RADIO("All events in the series", "Every 2 weeks, from Fri 24 Oct") + '<p>Guests get an updated invitation either way.</p>', GH("Cancel") + BTN("Save"), 440)))

ev_clash = ew(ehead("Call with the builder", "c3") + KV("When", "Fri 7 Nov · 13:00 to 14:00") + KV("Calendar", "Work") + KV("Where", "Video call") +
              f'''<div class="ask" style="flex-direction:column;align-items:stretch;gap:8px;padding:12px 14px"><span class="lab"><span class="dot amber"></span>Needs you</span><span class="q">This overlaps “Lunch with Maya”, 13:30 to 14:30</span><span class="why">Maya is going to both.</span><div style="display:flex;gap:6px;justify-content:flex-end">{GH("Keep both","","sm")}{GH("Find another time","","sm")}{BTN("Move to 14:30","","sm")}</div></div>''' + BH("People", "1") + KV("Jordan", '<span class="t3">No reply</span>') + EFOOT, left=eleft(clash=True))

ev_vid = ew(ehead("Call with the builder") + KV("When", "Fri 7 Nov · 13:00 to 14:00") + KV("Calendar", "Work") +
            BH("Video call") + f'''<div class="card" style="gap:8px"><span style="display:flex;align-items:center;gap:8px;color:var(--t1)">{ICN("link","ic sm")}<span class="mono">meet.example.com/kx7-9fa-2lm</span></span><span class="pm-note">A link from your own meeting service. Orbyn doesn’t host video calls.</span><span style="display:flex;gap:6px">{GH("Copy link","","sm")}{GH("Remove","","sm")}{BTN("Join","","sm")}</span></div>''' +
            BH("People", "1") + KV("Jordan", '<span class="t3">Invited · link sent</span>') + EFOOT, left=eleft(clash=True, sel=False))

ev_del = ew(ehead() + EPROPS + BH("People", "3") + KV("Maya Chen", "Going") + EFOOT,
            over=SCRIM(DLG("Delete “Book club”?", RADIO("Only this event", "Fri 7 Nov", True) + RADIO("All events in the series") + '<p>Deleted events are kept for 30 days in Completed and deleted. Guests are told it’s cancelled.</p>', GH("Cancel") + BTN("Delete event"), 440)))

# ---------- lists, projects and board ----------
def lsplit(right, sel="Errands", extra=""):
    names = [("Inbox", None, "3"), ("Groceries", "c2", "6"), ("Work", "c1", "5"), ("Home", "c3", "4"), ("Errands", "c4", "2")]
    l = f'<div class="search" style="margin-bottom:4px">{ICN("search","ic sm")}Find a list</div>' + f'<div class="nav">{ICN("inbox","ic sm")}Inbox<span class="n">3</span></div><div class="grp">My lists</div>'
    for n, c, k in names[1:]:
        l += f'<div class="nav{" on" if n == sel else ""}">{SW(c)}{n}<span class="n">{k}</span></div>'
    l += f'<div class="nav" style="margin-top:8px">{ICN("plus","ic sm")}New list</div>'
    return W("Lists", "Lists", f'<div class="split"><div class="l">{l}</div><div class="r">{right}</div></div>{extra}')


def lhead(name="Errands", c="c4", sub="2 open", acts=None):
    return PH(f'{SW(c)} {name}', sub, acts or (GH("Share") + BTN("Add a task", "plus")))


lists_empty = lsplit(lhead(sub="Nothing here") + f'<div class="empty" style="align-items:center;text-align:center"><h4>No tasks in Errands</h4><p>Add the first one, or move a task here from another list.</p><div style="display:flex;gap:8px;margin-top:6px">{BTN("Add a task","plus")}</div><div class="field" style="width:380px;margin-top:6px">Add a task: Post the parcel tomorrow</div></div>')

lists_load = lsplit(lhead(sub="") + '<div style="padding:8px 28px">' + SPIN("Loading tasks") + '</div><div style="padding:0 28px" class="tbl">' +
                    "".join(f'<div class="tr" style="grid-template-columns:22px minmax(0,1fr) 110px"><span>{CHK()}</span>{SKW(w)}{SKW(60)}</div>' for w in [220, 160, 260, 190]) + '</div>')

lists_err = lsplit(lhead(sub="") + '<div style="padding:12px 28px">' + ERRC("Couldn’t load Errands", "The list is safe on your other devices. Check your connection and try again.", GH("Open another list") + BTN("Try again")) + '</div>')

lists_off = lsplit(lhead("Groceries", "c2", "Shared with Maya · offline", PX("Offline · 2 changes waiting", "", "cloudoff") + BTN("Add a task", "plus")) +
                   f'''<div style="padding:4px 28px 10px"><div class="banner">{ICN("cloudoff","ic sm")}You’re offline. Everything here is saved on this device and will sync when you’re back.</div></div><div style="padding:0 28px" class="tbl">
<div class="tr" style="grid-template-columns:22px minmax(0,1fr) 150px"><span>{CHK()}</span><span>Oat milk</span><span class="due">Today</span></div>
<div class="tr" style="grid-template-columns:22px minmax(0,1fr) 150px"><span>{CHK()}</span><span>Coffee beans</span><span class="due">Today</span></div>
<div class="tr" style="grid-template-columns:22px minmax(0,1fr) 150px"><span>{CHK()}</span><span>Lemons</span><span class="due" style="color:var(--t1)">Not synced yet</span></div>
<div class="tr" style="grid-template-columns:22px minmax(0,1fr) 150px"><span>{CHK(True)}</span><span class="t4" style="text-decoration:line-through">Bread</span><span class="due" style="color:var(--t1)">Not synced yet</span></div></div>
<div style="padding:10px 28px" class="pm-note">Sharing and inviting need a connection. Maya’s changes appear when you’re back online.</div>''', sel="Groceries")

# tasks-wide views
def taskview(sub, filt, body, extra="", ptitle="Tasks"):
    return W("Tasks", "Tasks", PH(ptitle, sub, GH("View options") + BTN("Add a task", "plus")) + f'<div class="filters">{filt}</div>' + body + extra)

list_hdr = '<div class="tr h" style="grid-template-columns:22px minmax(0,1fr) 120px 110px 70px 60px"><span></span><span>Task</span><span>List</span><span>Due</span><span>Priority</span><span>Owner</span></div>'

lists_none = taskview("0 match", PILL("List", True) + PILL("Board") + '<span style="width:12px"></span>' + PX("Priority: High ✕", "") + PX("Owner: Jordan ✕", "") + PILL("Any due date") + f'<span class="pill" style="margin-left:auto">{ICN("search","ic sm")}Search tasks</span>',
                      f'<div class="empty" style="align-items:center;text-align:center"><h4>No tasks match these filters</h4><p>Nothing is high priority and owned by Jordan. 6 tasks are hidden by the filters.</p><div style="display:flex;gap:8px;margin-top:6px">{GH("Remove Owner")}{BTN("Clear filters")}</div></div>')

def brow(t, lst, due, pri, own, on=False, amber=False):
    d = f'<span class="due amber">{due}</span>' if amber else f'<span class="due">{due}</span>'
    ck = '<span class="check done"></span>' if on else '<span class="check"></span>'
    st = ' style="background:var(--sel);border-radius:8px;"' if on else ""
    return f'<div class="tr" style="grid-template-columns:22px minmax(0,1fr) 120px 110px 70px 60px;{"background:var(--sel);border-radius:8px;" if on else ""}"><span>{ck}</span><span>{t}</span><span><span class="tag">{lst}</span></span><span>{d}</span><span>{pri}</span><span>{own}</span></div>'


lists_bulk = taskview("3 selected", PILL("List", True) + PILL("Board") + '<span style="width:12px"></span>' + PILL("Any due date") + PILL("Any priority") + PILL("Any list") + PILL("Anyone"),
                      '<div style="padding:0 28px" class="tbl">' + list_hdr +
                      brow("Review the Q2 budget", f'{SW("c1")}Work', "Overdue 1d", "High", "You", True, True) + brow("Send the launch brief to Priya", f'{SW("c1")}Work', "Today 12:00", "High", "You", True, True) +
                      brow("Book a table for the book club", f'{SW("c3")}Book club', "Today", "Medium", "Maya") + brow("Choose kitchen tiles", f'{SW("c3")}Home renovation', "Mon 10", "Medium", "You", True) +
                      brow("Prepare the launch slides", f'{SW("c1")}Work', "Thu 13", "Low", "You") + '</div>',
                      f'<div class="pm-bar"><span style="margin-right:6px">3 selected</span><span class="gb">{ICN("check","ic sm")}Complete</span><span class="gb">{ICN("list","ic sm")}Move to list</span><span class="gb">{ICN("cal","ic sm")}Set due date</span><span class="gb">{ICN("trash","ic sm")}Delete</span><span class="gb" style="background:transparent">Cancel</span></div>')

def tcard(t, m, cls="", extra=""):
    return f'<div class="tcard {cls}" {extra}><span class="tt">{t}</span><span class="m">{m}</span></div>'


board_drag = taskview("Board", PILL("List") + PILL("Board", True),
                      f'''<div class="board">
<div class="lane"><h5>To do<span>2</span></h5>{tcard("Prepare the launch slides", SW("c1")+"Work · Thu 13")}{tcard("Renew library books", SW("c4")+"Personal · Fri 14")}</div>
<div class="lane"><h5>In progress<span>2</span></h5>{tcard("Launch brief", SW("c1")+'Work · <span style="color:var(--amber);font-weight:500">Today 12:00</span>')}{tcard("Choose kitchen tiles", SW("c3")+"Home renovation · Mon 10")}</div>
<div class="lane pm-over"><h5>Blocked<span>1</span></h5>{tcard("Book a table for the book club", SW("c3")+"Book club · Maya")}<div class="pm-slot">Drop to move to Blocked</div></div>
<div class="lane"><h5>Done<span>14</span></h5>{tcard("Reply to the school", "Today", "", 'style="opacity:.6"')}</div></div>
<div style="position:absolute;left:33%;top:262px;width:230px;z-index:5"><div class="tcard pm-drag" style="background:var(--main)"><span class="tt">Fix the sign-up email bug</span><span class="m">{SW("c1")}Work · Today 17:00</span></div></div>
<div class="pm-note" style="padding:0 28px">Dragging “Fix the sign-up email bug” from In progress. The lane it will land in is outlined.</div>''')

proj_arch = W("Projects / Summer trip", "Projects",
              PH(f'{SW("c2")} Summer trip', "Archived 2 Nov · 15%", GH("Share") + BTN("Restore project")) +
              f'<div style="padding:4px 28px 0"><div class="banner">{ICN("folder","ic sm")}This project is archived. Tasks are read only and it’s hidden from Projects. Restore it to make changes.<span class="end">{GH("Restore","","sm")}</span></div></div>' +
              '<div class="tabs2" style="margin-top:12px"><span class="tab2 on">Tasks</span><span class="tab2">Board</span><span class="tab2">Calendar</span></div>' +
              '<div class="cols"><div class="blk" style="opacity:.7">' + BH("Flights", "0 of 2") + ROW3("Book the flights", "Mar 1") + ROW3("Compare baggage rules", "Mar 1") + BH("Stay", "1 of 2", "padding-top:16px") + ROW3("Shortlist three hotels", "Done", True) + ROW3("Book the hotel", "Apr 1") +
              '</div><div class="blk">' + BH("Progress") + '<div class="meter"><i style="width:15%"></i></div>' + KV("Done", "1 of 7 tasks") + KV("Archived by", "Sam Rivera") + KV("Kept", "Until you delete it") + BH("Shared with", "", "padding-top:16px") + KV("Maya Chen", "Can view") + '</div></div>')

# ---------- calendar states ----------
def calgrid(days, evs, hours=range(9, 17), allday="", now=None):
    n = len(days)
    out = f'<div class="cal" style="grid-template-columns:44px repeat({n},minmax(0,1fr));padding-right:12px"><div></div>'
    for l, d, t in days:
        out += f'<div class="dh{" today" if t else ""}">{l}{" " if t else ""}<b>{d}</b></div>'
    out += allday
    out += '<div>' + "".join(f'<div class="hr">{h}:00</div>' for h in hours) + '</div>'
    for ci in range(n):
        out += '<div class="dcol">' + '<div class="slot"></div>' * len(hours)
        for (s, dur, t, sm, cls) in evs.get(ci, []):
            top = int((s - hours[0]) * 52) + 3
            h = max(int(dur * 52) - 5, 22)
            out += f'<div class="ev {cls}" style="top:{top}px;height:{h}px">{t}<small>{sm}</small></div>'
        if now and days[ci][2]:
            out += f'<div class="now" style="top:{int((now - hours[0]) * 52)}px"></div>'
        out += '</div>'
    return out + '</div>'


WEEK = [("Mon", "3", False), ("Tue", "4", False), ("Wed", "5", False), ("Thu", "6", False), ("Fri", "7", True)]
EVS = {0: [(9, 1.0, "Launch stand-up", "9:00", "")], 1: [(11, 1.0, "Call with the builder", "11:00", "c3")], 2: [(13, 1.0, "Lunch with Maya", "13:00", "c2")], 3: [(15, 1.2, "Book club", "15:00", "c3")], 4: [(9, 2.0, "Team planning", "9:00", ""), (15, 1.2, "Book club", "15:00", "c3")]}


def calw(sub, grid, acts=None, extra=""):
    a = acts or (f'<span class="ghost">{ICN("left","ic sm")}</span><span class="ghost">Today</span><span class="ghost">{ICN("right","ic sm")}</span><span class="pill">Month</span><span class="pill on">Week</span><span class="pill">Day</span><span class="pill">Agenda</span>' + BTN("New event", "plus"))
    return W("Calendar", "Calendar", PH("November 2026", sub, a) + extra + grid)


cal_load = calw(f"Week 45", "", extra="") .replace('</div></div></main>', '</div></div></main>')
cal_load = calw("Week 45", "")  # placeholder replaced below
_ld = {i: [(9 + (i * 2) % 5, 1.2, "", "", "pm-ld")] for i in range(5)}
_ldg = calgrid(WEEK, {k: v for k, v in _ld.items()})
for _t in ['<div class="ev pm-ld" style="top:{t}px;height:{h}px"></div>']:
    pass
import re as _re
_ldg = _re.sub(r'(<div class="ev pm-ld"[^>]*>)(.*?)(</div>)', lambda m: m.group(1) + '<span class="skel" style="width:70%"></span><span class="skel" style="width:40%;margin-top:6px"></span>' + m.group(3), _ldg)
cal_load = calw(f"Week 45", _ldg, extra=f'<div style="padding:0 28px 4px">{SPIN("Loading this week’s events")}</div>')

cal_sync = calw("Week 45", calgrid(WEEK, EVS, now=10.5),
                extra=f'<div style="padding:4px 28px 0"><div class="banner err">{ICN("alert","ic sm")}Couldn’t sync School holidays, a calendar from outside Orbyn. Showing what it had at 08:12.<span class="end">{GH("Open settings","","sm")}{BTN("Try again","","sm")}</span></div></div>')

AD = f'<div class="hr" style="height:auto;padding:6px 8px 6px 0;font-size:10.5px">All day</div>' + \
     '<div style="grid-column:2 / span 3;padding:3px 4px;border-left:1px solid var(--line)"><div class="chipx" style="background:var(--raise);border-radius:6px;padding:3px 8px;box-shadow:inset 3px 0 0 var(--c3);color:var(--t1)">Home renovation: tiling · Mon 3 to Wed 5</div></div>' + \
     '<div style="padding:3px 4px;border-left:1px solid var(--line)"></div>' + \
     '<div style="padding:3px 4px;border-left:1px solid var(--line)"><div class="chipx" style="background:var(--raise);border-radius:6px;padding:3px 8px;box-shadow:inset 3px 0 0 var(--c2);color:var(--t1)">Maya’s birthday</div></div>'
cal_allday = calw("Week 45", calgrid(WEEK, {k: v for k, v in EVS.items() if k in (1, 2, 4)}, allday=AD, now=10.5),
                  extra=f'<div class="pm-note" style="padding:0 28px 4px">All-day and multi-day events sit above the hours and keep their calendar colour.</div>')

tzgrid = ''.join([])
_h = list(range(9, 18))
cal_tz = W("Calendar", "Calendar", PH("Friday 7 November", "Day", f'<span class="sel">{ICN("clock","ic sm")}Melbourne (AEDT)</span><span class="ghost">Also show Lisbon</span>' + BTN("New event", "plus")) +
           f'''<div style="display:grid;grid-template-columns:minmax(0,1fr) 260px;min-height:0;flex:1"><div class="cal" style="grid-template-columns:62px 62px minmax(0,1fr);padding-right:12px"><div class="dh" style="border:0;padding:6px 0;font-size:11px">Melbourne</div><div class="dh" style="border:0;padding:6px 0;font-size:11px">Lisbon</div><div class="dh today">Fri <b>7</b></div>
<div>{"".join(f'<div class="hr">{h}:00</div>' for h in _h)}</div><div>{"".join(f'<div class="hr" style="color:var(--t3)">{(h-11)%24:02d}:00</div>' for h in _h)}</div>
<div class="dcol">{'<div class="slot"></div>' * 9}<div class="ev" style="top:3px;height:99px">Call with Priya<small>9:00 to 11:00 · Thursday 22:00 in Lisbon</small></div><div class="ev c2" style="top:211px;height:47px">Lunch with Maya<small>13:00</small></div><div class="ev c3" style="top:315px;height:99px">Book club<small>15:00 to 17:00</small></div><div class="now" style="top:76px"></div></div></div>
<aside style="border-left:1px solid var(--line);padding:12px 14px;display:flex;flex-direction:column;gap:6px"><div class="bh" style="padding-top:0"><b>Time zones</b></div>{KV("This device","Melbourne (AEDT)")}{KV("Also shown","Lisbon (WET)")}{KV("Difference","11 hours")}<div class="pm-note">New events use Melbourne time. A guest in Lisbon sees them in Lisbon time.</div><div class="bh"><b>Travelling</b></div><div class="pm-note">When this device changes zone, Orbyn asks before moving your events.</div></aside></div>''')

cal_busy = calw("Week 45 · Maya’s calendar shown", calgrid(WEEK, {0: [(9, 1.0, "Launch stand-up", "9:00", "")], 1: [(11, 1.0, "Call with the builder", "11:00", "c3"), (13, 1.5, "Busy", "", "busy")], 2: [(9, 2.0, "Busy", "", "busy"), (13, 1.0, "Lunch with Maya", "13:00", "c2")], 3: [(15, 1.2, "Book club", "15:00", "c3"), (10, 1.0, "Busy", "", "busy")], 4: [(9, 2.0, "Team planning", "9:00", ""), (13, 1.0, "Busy", "", "busy")]}, now=10.5),
                extra=f'<div style="padding:4px 28px 0"><div class="banner">{ICN("eye","ic sm")}Maya Chen shares only when she’s busy. You see “Busy”, never titles or details.<span class="end">{GH("Calendars","","sm")}</span></div></div>')

# ---------- share ----------
def sharew(inner, over=""):
    return W("Lists", "Lists", f'<div class="empty" style="align-items:center"><div class="authcard" style="width:480px">{inner}</div></div>{over}')


S_HEAD = f'<b style="font-weight:500;font-size:16px">Share “Groceries”</b>'
S_ADD = f'<div style="display:flex;gap:6px"><div class="field" style="flex:1">Add people by email</div><span class="ghost">Can edit{ICN("down","ic sm")}</span><span class="btn">Invite</span></div>'


def srow2(n, role, right=""):
    return f'<div class="kv" style="height:40px;border-bottom:1px solid var(--line)"><span>{n}</span><b>{role}</b></div>'


share_pend = sharew(S_HEAD + S_ADD + srow2("Sam Rivera (you)", "Owner") + srow2("Maya Chen", "Can edit") +
                    f'<div class="kv" style="height:44px"><span>alex@example.com<br><span class="t4" style="font-size:12px">Invite sent 2 Nov · expires in 6 days</span></span><b style="display:flex;gap:6px">{PX("Pending","")}{GH("Resend","","sm")}{GH("Cancel invite","","sm")}</b></div>' +
                    f'<div class="banner" style="font-size:12px">Pending people can’t see anything until they accept. You can change what they can do first.</div>' +
                    f'<div style="display:flex;gap:6px;justify-content:flex-end">{GH("Copy link")}{BTN("Done")}</div>')

share_perm = sharew(S_HEAD + S_ADD + srow2("Sam Rivera (you)", "Owner") +
                    f'<div class="kv" style="height:40px;border-bottom:1px solid var(--line)"><span>Maya Chen</span><b><span class="sel">Can edit{ICN("down","ic sm")}</span></b></div>' + srow2("alex@example.com", '<span class="t3">Invited · Can view</span>') +
                    f'<div class="pm-note">Changing Maya to Can view means she can read “Groceries” but not add or complete items.</div><div style="display:flex;gap:6px;justify-content:flex-end">{GH("Copy link")}{BTN("Done")}</div>',
                    over=f'<div class="menu" style="top:318px;left:50%;margin-left:38px;width:190px">{"".join([f"<div class=mi on>Can edit<span class=k>Now</span></div>", "<div class=mi>Can view</div>", "<div class=msep></div>", "<div class=mi>Remove from list</div>"])}</div>')

share_rem = sharew(S_HEAD + S_ADD + srow2("Sam Rivera (you)", "Owner") + srow2("Maya Chen", "Can edit") + srow2("alex@example.com", "Invited · Can view"),
                   over=SCRIM(DLG("Remove Maya Chen from “Groceries”?", '<p>She loses access on all her devices. Items she added stay on the list, and she can be invited again later.</p>', GH("Cancel") + BTN("Remove"), 420)))

share_adv = sharew(S_HEAD + f'<div class="banner">{ICN("shield","ic sm")}Your account uses Advanced protection.</div>' + S_ADD + srow2("Sam Rivera (you)", "Owner") + srow2("Maya Chen", "Can edit") +
                   f'''<div class="kv" style="height:auto;padding:8px 0;align-items:flex-start"><span style="display:flex;flex-direction:column;gap:2px"><span style="color:var(--t1)">Link sharing</span><span class="t3" style="font-size:12.5px;max-width:300px">Off. With Advanced protection, a list is shared only with named people who also use Advanced protection.</span></span><b><span class="tgl"></span></b></div>
<div style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost dis">Copy link</span>{BTN("Done")}</div>''')

# ---------- notifications and search ----------
def notifw(sub, body, acts=None, over=""):
    return W("Notifications", "Notifications", PH("Notifications", sub, acts if acts is not None else GH("Mark all as read")) + f'<div class="pad">{body}</div>{over}')


notif_empty = notifw("All caught up", f'<div class="empty" style="align-items:center;text-align:center;padding-top:80px"><h4>You’re all caught up</h4><p>Reminders and changes to shared lists appear here.</p><div style="display:flex;gap:8px;margin-top:6px">{GH("Notification settings")}</div></div>', acts="")


def grow(t, n, open_=False):
    return f'<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto"><span class="dot" style="background:var(--t1)"></span><span class="what">{t}</span><span class="meta" style="display:inline-flex;align-items:center;gap:8px">{n}{ICN("down" if open_ else "right","ic sm")}</span></div>'


def sub(t, m=""):
    return f'<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto;min-height:32px;padding-left:26px"><span></span><span class="what t2">{t}</span><span class="meta">{m}</span></div>'


notif_group = notifw("5 unread", BH("Reminders", "1", "padding-top:0") +
                     f'<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto"><span class="dot amber"></span><span class="what">“Send the launch brief to Priya” is due at 12:00</span>{GH("Open task","","sm")}</div>' +
                     BH("Today") + grow("Maya changed “Groceries”", "3 changes", True) + sub("Added oat milk", "09:02") + sub("Added coffee beans", "09:02") + sub("Checked off bread", "09:15") +
                     grow("Orbyn Engineering updated Work", "2 changes") + grow("Priya commented on “Prepare the launch slides”", "1 comment") +
                     BH("Earlier") + f'<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto"><span></span><span class="what t3">Jordan accepted “Site visit” on Tue 11</span>{GH("Open event","","sm")}</div>')

notif_snooze = notifw("2 unread", BH("Reminders", "1", "padding-top:0") +
                      f'<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto;background:var(--sel);border-radius:8px;padding:0 8px"><span class="dot amber"></span><span class="what">“Send the launch brief to Priya” is due at 12:00</span><span style="display:flex;gap:6px">{GH("Snooze","clock","sm")}{GH("Open task","","sm")}</span></div>' +
                      BH("Earlier") + f'<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto"><span class="dot" style="background:var(--t1)"></span><span class="what">Maya added 3 items to “Groceries”</span><span class="ghost sm">Open list</span></div>',
                      over=MENU("top:162px;right:150px", [("10 minutes", False, "12:10"), ("1 hour", False, "13:00"), ("This evening", False, "18:00"), ("Tomorrow morning", False, "08:00"), "-", ("Pick a time…",)], 230, "Snooze until"))

# search
srch_none = W("Today", "Today", f'''<div class="empty" style="align-items:center;justify-content:flex-start;padding-top:60px"><div class="authcard" style="width:620px;padding:10px;gap:4px">
<div class="field" style="border:0;background:var(--raise);color:var(--t1)">{ICN("search","ic sm")}<span style="margin-left:8px">plumber invoice</span><span class="t4" style="margin-left:auto;font-size:11.5px">Enter to add</span></div>
<div class="grp">Add</div><div class="nav on">{ICN("check","ic sm")}Add task “plumber invoice”</div><div class="nav">{ICN("cal","ic sm")}Add event “plumber invoice”</div>
<div style="padding:22px 12px 14px;display:flex;flex-direction:column;gap:4px"><b style="font-weight:500;color:var(--t1)">No results for “plumber invoice”</b><span class="t3">Nothing in tasks, events, lists or projects matches. Search covers completed tasks and the last 30 days of deleted ones.</span></div></div></div>''')

# ---------- settings tabs ----------
TABS = ["Account", "Planning", "Notifications", "Connected apps", "Calendars", "Privacy"]
LABELS = {
    "Account": ["Name", "Email", "Passkeys", "Password", "Data protection"],
    "Planning": ["Week starts on", "Working days", "Day starts", "New tasks go to", "Default reminder"],
    "Notifications": ["Reminders", "When someone changes a shared list", "Daily summary email", "Quiet hours"],
    "Connected apps": ["Orbyn Engineering", "Lists it can use", "Change tasks it created", "Delete tasks"],
    "Calendars": ["School holidays", "Public holidays", "CalDAV address", "App password"],
    "Privacy": ["Data protection", "Access your planner on the web", "Export everything", "Delete my account"],
}


def settingsw(tab, body):
    l = f'<div class="search">{ICN("search","ic sm")}Find a setting</div>' + "".join(f'<div class="nav{" on" if t == tab else ""}">{t}</div>' for t in TABS)
    return W(f"Settings / {tab}", "Settings", f'<div class="split"><div class="l">{l}</div><div class="r"><div class="ph"><h3 style="font-size:18px">{tab}</h3></div><div class="pad">{body}</div></div></div>')


def setload(tab):
    rows = "".join(f'<div class="kv" style="height:44px;{"border-bottom:1px solid var(--line)" if i < len(LABELS[tab]) - 1 else ""}"><span>{n}</span>{SKW(110)}</div>' for i, n in enumerate(LABELS[tab]))
    return settingsw(tab, f'<div>{SPIN("Loading " + tab.lower())}</div><div class="card" style="gap:0;padding:0 14px">{rows}</div>')


def seterr(tab, msg, rows):
    r = "".join(f'<div class="kv" style="height:44px;{"border-bottom:1px solid var(--line)" if i < len(rows) - 1 else ""}"><span>{k}</span><b>{v}</b></div>' for i, (k, v) in enumerate(rows))
    return settingsw(tab, f'<div class="banner err">{ICN("alert","ic sm")}{msg}<span class="end">{GH("Discard","","sm")}{BTN("Try again","","sm")}</span></div><div class="card" style="gap:0;padding:0 14px">{r}</div>')


NS = '<span class="pillx red">Not saved</span>'
set_err = {
    "Account": seterr("Account", "Couldn’t save your name. You’re still “Sam Rivera” on your other devices.", [("Name", f"Sam R. Rivera {NS}"), ("Email", "sam@example.com"), ("Passkeys", "2 · Add a passkey"), ("Password", "Change"), ("Data protection", "Standard · Change")]),
    "Planning": seterr("Planning", "Couldn’t save Week starts on. Your other devices still start the week on Monday.", [("Week starts on", f"Sunday {NS}"), ("Working days", "Mon to Fri"), ("Day starts", "08:00"), ("New tasks go to", "Inbox"), ("Default reminder", "At the due time")]),
    "Notifications": seterr("Notifications", "Couldn’t save the daily summary. It’s still off on every device.", [("Reminders", "App and email"), ("When someone changes a shared list", "App"), ("Daily summary email", f"On {NS}"), ("Quiet hours", "22:00 to 07:00")]),
    "Connected apps": seterr("Connected apps", "Couldn’t change what Orbyn Engineering can use. It keeps its earlier access.", [("Orbyn Engineering", "Connected 3 Nov"), ("Lists it can use", f"Work, Home {NS}"), ("Change tasks it created", "Allowed"), ("Delete tasks", '<span class="t3">Not allowed</span>')]),
    "Calendars": seterr("Calendars", "Couldn’t create an app password. Nothing was created.", [("School holidays", '<span style="color:var(--red)">Couldn’t refresh · Retry</span>'), ("Public holidays", "Refreshed 1 h ago"), ("CalDAV address", '<span class="mono">dav.orbyn.dev/sam</span>'), ("App password", f"Create {NS}")]),
    "Privacy": seterr("Privacy", "Couldn’t turn on Advanced protection. Your account is still on Standard and Orbyn still holds its key copy.", [("Data protection", f"Advanced {NS}"), ("Access your planner on the web", "On"), ("Export everything", "Download"), ("Delete my account", "Delete…")]),
}

# ---------- phone ----------
def ICP(i):
    return f'<svg class="ic" style="width:20px;height:20px"><use href="#i-{i}"/></svg>'


def TAB5(on):
    cells = "".join(f'<span class="{"on" if l == on else ""}">{ICP(i)}{l}</span>' for l, i in [("Today", "home"), ("Tasks", "check"), ("Calendar", "cal"), ("Lists", "list"), ("Search", "search")])
    return f'<div class="tabbar">{cells}</div>'


def PHONE(top, body_title, sub, listhtml, tab, banner="", over=""):
    return f'<div class="app phone" style="display:flex"><div class="top"><span>9:41</span><span>●●●</span></div>{banner}<div class="ttl">{body_title}</div><div class="sub">{sub}</div><div class="list">{listhtml}</div>{TAB5(tab)}{over}</div>'


def PROW(time, kind, t, m="", amber=False):
    k = f'<span class="sw" style="background:var(--{kind})"></span>' if kind.startswith("c") else '<span class="check"></span>'
    mm = f'<span class="meta" style="color:var(--amber);font-weight:500">{m}</span>' if amber else f'<span class="meta">{m}</span>'
    return f'<div class="row"><span class="time">{time}</span>{k}<span class="what">{t}</span>{mm}</div>'


today_rows = PROW("09:00", "c1", "Team planning") + PROW("11:30", "x", "Send the launch brief", "12:00", True) + PROW("13:00", "c2", "Lunch with Maya") + PROW("15:00", "c3", "Book club") + PROW("Any", "x", "Pick up dry cleaning")

sheet = f'''<div class="scrim bottom" style="background:rgba(0,0,0,.2)"><div class="sheetp" style="position:static;border-radius:22px 22px 0 0;box-shadow:none"><div class="grab"></div>
<div style="display:flex;align-items:center;gap:10px">{CHK()}<b style="font-weight:500;font-size:17px">Fix the sign-up email bug</b><span class="icb" style="margin-left:auto">{ICN("x")}</span></div>
{KV("Due", '<span style="color:var(--amber)">Today 17:00</span>', "height:40px")}{KV("List", "Work", "height:40px")}{KV("Priority", "High", "height:40px")}{KV("Reminder", "1 hour before", "height:40px")}
{BH("Subtasks", "1 of 3")}<div class="row" style="grid-template-columns:22px minmax(0,1fr) auto;min-height:44px">{CHK(True)}<span class="what t4" style="text-decoration:line-through">Reproduce it</span><span></span></div><div class="row" style="grid-template-columns:22px minmax(0,1fr) auto;min-height:44px">{CHK()}<span class="what">Ship the fix</span><span></span></div>
<div style="display:flex;gap:8px;margin-top:6px"><span class="ghost lg" style="flex:1;justify-content:center">Delete</span><span class="btn lg" style="flex:1;justify-content:center">Complete</span></div></div></div>'''
phone_sheet = f'<div class="phones">{PHONE("", "Today", "Friday 7 November · 7 items", today_rows, "Today", over=sheet)}</div>'

wk_rows = PROW("09:00", "c1", "Team planning", "Room 3") + PROW("13:00", "c2", "Lunch with Maya") + PROW("15:00", "c3", "Book club", "Library") + PROW("Any", "x", "Pick up dry cleaning")
phone_week = f'''<div class="phones">{PHONE("", "November", "Week 45", f'<div class="pm-day"><span>Mon<b>3</b><i></i></span><span>Tue<b>4</b><i></i></span><span>Wed<b>5</b><i></i></span><span>Thu<b>6</b><i></i></span><span class="on">Fri<b>7</b><i></i></span></div><div class="bh" style="padding-top:16px"><b>Fri 7</b><span>3 events · 2 tasks</span></div>{wk_rows}', "Calendar")}
{PHONE("", "November", "Week 45 · Mon 3", f'<div class="pm-day"><span class="on">Mon<b>3</b><i></i></span><span>Tue<b>4</b><i></i></span><span>Wed<b>5</b><i></i></span><span>Thu<b>6</b><i></i></span><span>Fri<b>7</b><i></i></span></div><div class="bh" style="padding-top:16px"><b>Mon 3</b><span>1 event</span></div>' + PROW("09:00", "c1", "Launch stand-up", "30 min") + '<div style="margin-top:14px;color:var(--t3)">Nothing else planned.</div>', "Calendar")}</div>'''

phone_empty = f'''<div class="phones">{PHONE("", "Lists", "No lists yet", f'<div class="empty" style="align-items:center;text-align:center;padding:60px 12px 0;justify-content:flex-start"><h4>No lists yet</h4><p>Lists keep related tasks together, like groceries or a trip.</p><span class="btn lg" style="margin-top:8px">{ICN("plus","ic sm")}New list</span></div>', "Lists")}
{PHONE("", "Today", "Friday 7 November · nothing planned", f'<div class="empty" style="align-items:center;text-align:center;padding:60px 12px 0;justify-content:flex-start"><h4>A clear day</h4><p>No events or tasks today. Add one, or look at the week.</p><div style="display:flex;gap:8px;margin-top:8px"><span class="ghost lg">Open the week</span><span class="btn lg">{ICN("plus","ic sm")}Add a task</span></div></div>', "Today")}</div>'''

off_banner = f'<div style="margin:4px 16px 0;padding:8px 12px;border-radius:12px;background:var(--sel);display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--t1)">{ICN("cloudoff","ic sm")}Offline · 2 changes waiting to sync</div>'
phone_off = f'''<div class="phones">{PHONE("", "Groceries", "Shared with Maya · offline", "".join(f'<div class="row" style="grid-template-columns:22px minmax(0,1fr) auto">{CHK(d)}<span class="what{" t4" if d else ""}"{" style=text-decoration:line-through" if d else ""}>{t}</span><span class="meta"{" style=color:var(--t1)" if ns else ""}>{m}</span></div>' for t, m, d, ns in [("Oat milk", "Today", False, False), ("Coffee beans", "Today", False, False), ("Lemons", "Not synced", False, True), ("Bread", "Not synced", True, True)]) + f'<div class="field" style="margin-top:12px">Add an item</div><div style="margin-top:14px;display:flex;gap:8px"><span class="ghost lg dis" style="flex:1;justify-content:center">Share</span><span class="ghost lg dis" style="flex:1;justify-content:center">Invite</span></div><div class="pm-note" style="margin-top:8px">Sharing needs a connection.</div>', "Lists", off_banner)}
{PHONE("", "Calendar", "Week 45 · offline", wk_rows + '<div class="bh" style="padding-top:14px"><b>Last synced</b><span>09:38</span></div>', "Calendar", off_banner)}</div>'''

# ---------- assemble ----------
D = lambda *a: a
groups = [
    ("Task panel states", [
        D("p-task-loading", "Task panel · Loading", "The panel opens at once with the task’s own words in place of the details, then fills in.", task_loading),
        D("p-task-error", "Task panel · Error", "A task that can’t be opened says why and offers a retry. Red appears only because it failed.", task_error),
        D("p-task-subtasks", "Task panel · Subtasks", "Subtasks keep their own date and person, with a quiet progress line.", task_sub),
        D("p-task-attachments", "Task panel · Attachments", "Files with size and progress; a refused upload is the only red.", task_att),
        D("p-task-recurring", "Task panel · Repeat", "Daily, weekly, monthly or yearly, with the next date stated.", task_rec),
        D("p-task-reminder", "Task panel · Reminder picker", "Reminders as one short menu relative to the due time.", task_rem),
        D("p-task-comments", "Task panel · Comments and activity", "A thread on the task for the people it’s shared with.", task_com),
        D("p-task-assignee", "Task panel · Assignee picker", "Only people who can edit the list can be assigned.", task_who),
        D("p-task-date", "Task panel · Date picker", "A small month, a time and four shortcuts.", task_date),
        D("p-task-move", "Task panel · Move to a list", "Search your lists, with the current one marked.", task_move),
        D("p-task-delete", "Task panel · Deleted, with undo", "Deleting is immediate and reversible: a toast with Undo, and 30 days in Completed and deleted.", task_del),
    ]),
    ("Lists, projects and board states", [
        D("p-lists-empty", "Lists · Empty list", "A list with no tasks offers one action and the add field.", lists_empty),
        D("p-lists-loading", "Lists · Loading", "The list’s name and actions stay put; only the rows wait.", lists_load),
        D("p-lists-error", "Lists · Error", "What failed, that the data is safe, and a retry.", lists_err),
        D("p-lists-offline", "Lists · Offline", "Offline is ink, not alarm: unsynced items are named and sharing waits.", lists_off),
        D("p-lists-no-results", "Tasks · Filtered with no results", "Say which filters hide how many tasks and offer to clear them.", lists_none),
        D("p-lists-bulk", "Tasks · Bulk select", "Select several rows to act on them together from a single bar.", lists_bulk),
        D("p-board-drag", "Board · Drag in progress", "The lifted card follows the pointer; the lane it will land in is outlined.", board_drag),
        D("p-project-archived", "Project · Archived", "An archived project is read only, hidden from Projects, and one click from restored.", proj_arch),
    ]),
    ("Sharing states", [
        D("p-share-pending", "Share · Invite pending", "A pending invite shows when it expires and can be resent or cancelled.", share_pend),
        D("p-share-permission", "Share · Change permission", "Change what a person can do from their row.", share_perm),
        D("p-share-remove", "Share · Remove a person", "Says what they lose and what stays.", share_rem),
        D("p-share-advanced", "Share · Link sharing off", "With Advanced protection a list is shared only with named people, so link sharing is off.", share_adv),
    ]),
    ("Event panel states", [
        D("p-event-invitees", "Event panel · Invitees and replies", "Each guest’s reply in a word, with a summary line.", ev_inv),
        D("p-event-recurring", "Event panel · Edit a repeating event", "Choose between this event and the whole series before saving.", ev_rec),
        D("p-event-conflict", "Event panel · Conflict", "An overlap is the one amber on this screen, with three ways out.", ev_clash),
        D("p-event-video", "Event panel · Video link", "A meeting link the person pastes from their own meeting service. Orbyn has no video-call service.", ev_vid),
        D("p-event-delete", "Event panel · Delete", "Choose this event or the series; guests are told.", ev_del),
    ]),
    ("Calendar states", [
        D("p-cal-loading", "Calendar · Loading", "The grid and header are there at once; events fill in.", cal_load),
        D("p-cal-sync-error", "Calendar · Sync error, outside calendar", "A calendar from outside Orbyn that failed to sync keeps its last events and says when they’re from.", cal_sync),
        D("p-cal-all-day", "Calendar · All-day and multi-day", "All-day and multi-day events sit above the hours.", cal_allday),
        D("p-cal-time-zone", "Calendar · Time zones", "A second time column and the plain difference between zones.", cal_tz),
        D("p-cal-busy-only", "Calendar · Busy-only shared calendar", "A calendar shared as busy times only shows Busy and nothing else.", cal_busy),
    ]),
    ("Notifications and search states", [
        D("p-notif-empty", "Notifications · Empty", "A calm all-caught-up state.", notif_empty),
        D("p-notif-grouped", "Notifications · Grouped", "Many changes from one person become a single row that opens.", notif_group),
        D("p-notif-snooze", "Notifications · Snooze a reminder", "Snooze to a time, not a duration only.", notif_snooze),
        D("p-search-none", "Search · No results", "No results still offers to add what you typed.", srch_none),
    ]),
    ("Settings states", [
        D(f"p-set-{t.lower().replace(' ', '-')}-{k}", f"Settings · {t} · {kl}", f"{t}: " + d, f)
        for t in TABS for k, kl, d, f in [("loading", "Loading", "labels stay and values load.", setload(t)), ("error", "Save error", "a save that fails says what didn’t change, and keeps the edit visible.", set_err[t])]
    ]),
    ("Phone states", [
        D("p-phone-task", "Phone · Task as a sheet", "On a phone the task panel is a bottom sheet with 44 pt rows.", phone_sheet),
        D("p-phone-week", "Phone · Calendar week", "A day strip for the week and the day’s list below.", phone_week),
        D("p-phone-empty", "Phone · Empty states", "No lists, and a clear day.", phone_empty),
        D("p-phone-offline", "Phone · Offline", "The banner counts waiting changes; actions that need a connection are disabled and say so.", phone_off),
    ]),
]

out = {"css": CSS, "groups": [], "toc": [], "count": 0}
for g, secs in groups:
    html_ = "".join(section(*s) for s in secs)
    out["groups"].append([g, html_, [s[0] for s in secs]])
    out["toc"] += [(s[0], s[1]) for s in secs]
    out["count"] += len(secs)
json.dump(out, open(ROOT + "/out/planner_more.json", "w"))
print("ok", out["count"])
