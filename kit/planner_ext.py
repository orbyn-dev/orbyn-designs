"""New Orbyn Planner screens: Booking, linked notes, app switching. Writes out/planner_ext.json for splicing."""
from kit import *
import json

def pside(active):
    items = [("Today","home",None,False),("Tasks","check","2 due",True),("Calendar","cal",None,False),("Booking","calcheck","1",False),("Lists","list",None,False),("Projects","folder",None,False),("Notifications","bell","2",False)]
    return side([dict(label=l, icon=i, on=(l==active), n=n, amber=a) for l,i,n,a in items], search="Search or add", bottom=nav("Settings","gear"))

def pw(crumb, body, active, panel=None):
    if panel:
        body = f'<div style="display:grid;grid-template-columns:minmax(0,1fr) 360px;flex:1;min-height:0"><div style="display:flex;flex-direction:column;min-width:0;min-height:0">{body}</div><div class="panel" style="width:auto">{panel}</div></div>'
    return win(crumb, body, sidebar=pside(active))

pages = pw("Booking", ph("Booking", "2 pages · reads only your busy times", btn("New booking page","plus")) + f'''
<div class="pad"><div class="tbl">
<div class="tr h" style="grid-template-columns:minmax(0,1fr) 240px 110px 110px 80px"><span>Page</span><span>Link</span><span>Length</span><span>Status</span><span></span></div>
{''.join(f'<div class="tr" style="grid-template-columns:minmax(0,1fr) 240px 110px 110px 80px"><span><span style="color:var(--t1)">{n}</span><br><small class="t3">{d}</small></span><span class="mono t3">{u}</span><span>{l}</span><span>{s}</span><span>{ghost("Copy link", kind="ghost sm")}</span></div>' for n,d,u,l,s in [
 ("Intro call","Weekdays 10:00–16:00 · 3 booked this week","planner.orbyn.dev/b/sam/intro","30 min",status("On","ok")),
 ("Office hours","Fridays 14:00–17:00","planner.orbyn.dev/b/sam/office","15 min",status("Paused","neutral"))])}
</div>
<div class="bh" style="padding-top:14px"><b>Requests</b><span>1</span></div>
<div class="ask"><span class="lab"><span class="dot amber"></span>Needs you</span><span class="q">Priya Shah asked for Tue 11 Nov, 10:30</span><span class="why">Intro call · “Talk about the launch timeline”</span><div class="acts">{ghost("Decline", kind="ghost sm")}{btn("Accept", kind="btn sm")}</div></div>
<div class="banner">{ic("lock")}Booking pages see only free or busy from your calendars, never titles or details.</div></div>''', "Booking")

newpage = pw("Booking", ph("New booking page", "", ghost("Cancel") + btn("Create page")) + f'''
<div class="cols"><div class="blk" style="gap:12px">
{field("Name","Intro call")}
{field("Link","planner.orbyn.dev/b/sam/intro", mono=True, hint="Anyone with the link can see your free times.")}
<div style="display:flex;gap:12px">{field("Length","30 min", w=160)}{field("Gap after","10 min", w=160)}{field("At least","4 hours notice", w=180)}</div>
<div class="fld"><label>When you’re open</label></div>
{''.join(f'<div class="srow" style="min-height:40px"><div class="lab2"><b>{d}</b></div><span class="t3">{t}</span>{tgl(on)}</div>' for d,t,on in [("Monday","10:00–16:00",True),("Tuesday","10:00–16:00",True),("Wednesday","10:00–12:00",True),("Thursday","10:00–16:00",True),("Friday","—",False)])}
</div><div class="blk"><div class="bh"><b>Check these calendars for busy times</b></div>
{''.join(srow(f'<span class="sw" style="background:{c};margin-right:8px"></span>{n}', s, tgl(on)) for c,n,s,on in [("var(--c1)","Work","Orbyn",True),("var(--c2)","Personal","Orbyn",True),("var(--c4)","sam@gmail.com","Google · busy times only",True)])}
<div class="bh" style="padding-top:14px"><b>When someone books</b></div>
{srow("Ask me first","Requests wait for you to accept.",tgl(True))}{srow("Add to calendar","Work",'<span class="sel">Work'+ic("down")+'</span>')}</div></div>''', "Booking")

def slots(sel=None, none=False):
    days = [("Mon","10"),("Tue","11"),("Wed","12"),("Thu","13")]
    times = {"Mon":["10:00","11:30","14:00"],"Tue":["10:30","13:00","15:30"],"Wed":["10:00"],"Thu":["11:00","14:30","15:00"]}
    if none:
        return '<div class="card" style="align-items:center;justify-content:center;height:220px;gap:8px"><b style="font-weight:500;color:var(--t1)">No free times this week</b><span class="t3">Sam is fully booked until Mon 17 Nov.</span>' + ghost("Next week", "right") + '</div>'
    cols = ""
    for d,n in days:
        cols += f'<div style="display:flex;flex-direction:column;gap:6px"><span class="t3" style="font-size:12px">{d} <b style="color:var(--t1);font-weight:500">{n}</b></span>' + "".join(
            f'<span class="{"btn" if (d,t)==sel else "outline"}" style="justify-content:center">{t}</span>' for t in times[d]) + '</div>'
    return f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px">{cols}</div>'

def bookpage(inner):
    return win("", f'''<div class="public" style="align-items:stretch;padding:28px 0"><div style="display:grid;grid-template-columns:300px 520px;gap:28px;margin:0 auto">
<div style="display:flex;flex-direction:column;gap:10px"><span class="avatar" style="background:#3b82f6;width:40px;height:40px;font-size:14px">SA</span><b style="font-weight:500;font-size:20px;color:var(--t1)">Intro call with Sam Arden</b><span class="t3">{ic("clock")} 30 min · video link sent after</span><span class="t3">Times in Lisbon time (WET). <span class="link">Change</span></span></div>
<div style="display:flex;flex-direction:column;gap:14px">{inner}</div></div>
<div style="margin:auto auto 0;font-size:11.5px" class="t4">Made with Orbyn Planner · <span class="link">Make your own</span></div></div>''', url="planner.orbyn.dev/b/sam/intro")

pub = bookpage(f'<div style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">10–13 November</b><span style="margin-left:auto;display:flex;gap:4px"><span class="icb fill" aria-label="Previous week">{ic("left")}</span><span class="icb fill" aria-label="Next week">{ic("right")}</span></span></div>{slots(("Tue","10:30"))}<div style="display:flex;gap:8px;justify-content:flex-end">{btn("Continue with Tue 11, 10:30")}</div>')
pub_form = bookpage(f'<b style="font-weight:500;color:var(--t1)">Tue 11 November, 10:30–11:00</b>{field("Your name","Priya Shah")}{field("Email","priya@example.com", state="focus")}<div class="fld"><label>What’s it about? (optional)</label><div class="inp tarea"><span class="v" style="white-space:normal">Talk about the launch timeline</span></div></div><div style="display:flex;gap:8px;justify-content:space-between">{ghost("Back")}{btn("Request this time")}</div><span class="t3" style="font-size:12px">Sam accepts requests by hand. You’ll get an email either way.</span>')
pub_done = bookpage(f'<div class="card" style="gap:10px;padding:20px">{ic("ok", sm=False)}<b style="font-weight:500;font-size:16px;color:var(--t1)">Request sent</b><span class="t3">Sam will accept or decline Tue 11 Nov, 10:30. We emailed priya@example.com.</span>{ghost("Add to my calendar")}</div>')
pub_none = bookpage(f'<div style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">10–13 November</b></div>{slots(none=True)}<div class="banner err">{ic("alert", style="color:var(--red)")}That time was just taken. Pick another one.</div>')

accepted = pw("Calendar", ph("Calendar","Week of 10 November") + f'''<div class="pad">{''.join(f'<div class="row" style="grid-template-columns:90px 16px minmax(0,1fr) auto"><span class="time">{t}</span><span class="sw" style="background:{c}"></span><span class="what">{w}</span><span class="meta">{m}</span></div>' for t,c,w,m in [("Tue 10:00","var(--c1)","Site visit","Event"),("Tue 10:30","var(--c1)","Intro call · Priya Shah","Booked · video link sent"),("Tue 13:00","var(--c2)","Lunch","Event")])}</div>
<div class="toast">{ic("check2")}Accepted. Priya gets the invite and a video link.<div class="ta">{ghost("Undo", kind="ghost sm")}</div></div>''', "Calendar")

task_notes = pw("Tasks", ph("Tasks","6 open") + '<div class="pad">' + "".join(f'<div class="trow"><span class="check"></span><span class="tt">{t}</span><span class="tag">{g}</span><span class="due">{d}</span><span></span></div>' for t,g,d in [("Send the launch brief to Priya","Work","Today 12:00"),("Prepare the launch slides","Work","Thu 13"),("Choose kitchen tiles","Home","Mon 10")]) + '</div>',
 "Tasks", f'''<div class="ptabs"><b style="font-weight:500;color:var(--t1);padding:0 4px">Send the launch brief to Priya</b><span class="end"><span class="icb" aria-label="Close">{ic("x")}</span></span></div><div class="pbody" style="padding:0 16px;gap:4px">
{kv("Due","Today 12:00")}{kv("List","Work")}{kv("Priority","High")}
<div class="bh" style="padding-top:14px"><b>Notes</b><span>2 linked</span></div>
<div class="noteli" style="background:var(--raise)"><b>{ic("note")} Launch brief draft</b><small>Edited 10 min ago · Orbyn Notes</small></div>
<div class="noteli" style="background:var(--raise)"><b>{ic("note")} Spring launch timeline</b><small>Edited yesterday · Orbyn Notes</small></div>
<span style="padding-top:8px">{ghost("Link a note","link", kind="ghost sm")} {ghost("New note","plus", kind="ghost sm")}</span>
<div class="banner" style="margin-top:10px;font-size:12px">{ic("lock")}Only the link is stored in Planner; the note stays in Notes, encrypted.</div></div>''')

no_notes = pw("Tasks", ph("Tasks","6 open"), "Tasks", f'''<div class="ptabs"><b style="font-weight:500;color:var(--t1);padding:0 4px">Book the dentist</b></div><div class="pbody" style="padding:0 16px;gap:8px">
<div class="bh"><b>Notes</b></div><div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">Link notes to tasks</b><span class="t3" style="font-size:12.5px">Orbyn Notes is on your account but not on this device.</span><span style="display:flex;gap:6px">{btn("Get Orbyn Notes", kind="btn sm")}{ghost("Not now", kind="ghost sm")}</span></div></div>''')

ph_book = phones(
 phone(None, None, f'<div style="display:flex;flex-direction:column;gap:12px;padding:10px 4px"><span class="avatar" style="background:#3b82f6;width:36px;height:36px">SA</span><b style="font-weight:500;font-size:20px;color:var(--t1)">Intro call with Sam</b><span class="t3">30 min · Lisbon time</span><span class="segx"><span>Mon 10</span><span class="on">Tue 11</span><span>Wed 12</span><span>Thu 13</span></span>' + "".join(f'<span class="{"btn" if t=="10:30" else "outline"}" style="justify-content:center;height:44px">{t}</span>' for t in ["10:30","13:00","15:30"]) + f'{btn("Continue", kind="btn lg", style="justify-content:center")}</div>'),
 phone("Booking", "1 request", f'<div class="ask" style="flex-direction:column;align-items:stretch;gap:8px"><span class="lab"><span class="dot amber"></span>Needs you</span><span class="q">Priya Shah · Tue 11 Nov, 10:30</span><span class="why">Intro call · “Talk about the launch timeline”</span><div style="display:flex;gap:8px">{ghost("Decline", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Accept", kind="btn lg", style="flex:1;justify-content:center")}</div></div>' + srow("Intro call","30 min · On",status("On","ok")) + srow("Office hours","15 min · Paused",status("Paused","neutral")), tabbar=[("home","Today",False),("check","Tasks",False),("cal","Calendar",True),("list","Lists",False),("gear","Settings",False)]),
)

groups = [("Booking and links to Notes", [
 ("booking", "Booking pages", "Booking lives inside Planner. Each page reads only busy times; requests wait for Sam.", pages),
 ("booking-new", "New booking page", "Name, link, length, hours and which calendars count as busy.", newpage),
 ("booking-public", "Public booking page", "What the other person sees at planner.orbyn.dev/b/sam/intro: a week of free times.", pub),
 ("booking-form", "Request a time", "Name, email and an optional note. No account needed.", pub_form),
 ("booking-sent", "Request sent", "Says what happens next and who gets an email.", pub_done),
 ("booking-none", "No times and a taken slot", "Fully booked says until when; a clash says pick another.", pub_none),
 ("booking-accepted", "Accepted into the calendar", "The booked event joins the week with the person’s name, and an undo.", accepted),
 ("task-notes", "Task panel with linked notes", "A task links to notes in Orbyn Notes. Planner stores only the link.", task_notes),
 ("task-notes-none", "Notes not on this device", "A quiet offer, never a block.", no_notes),
 ("booking-phone", "Booking on a phone", "Pick a time in one column; accept a request in one tap.", ph_book),
])]

body = "".join(f'<p class="group-h">{g}</p>' + "".join(section(*s) for s in secs) for g, secs in groups)
toc = "".join(f'<a href="#{s[0]}">{s[1]}</a>' for g, secs in groups for s in secs)
json.dump({"body": body, "toc": toc, "count": sum(len(s) for _, s in groups)},
          open("/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/planner_ext.json", "w"))
open("/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/planner_ext.html", "w").write(page("Planner additions preview", "Preview.", groups, "Preview only."))
print("ok")
