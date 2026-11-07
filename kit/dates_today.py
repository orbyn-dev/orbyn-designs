import re
ROOT = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad"
P = open(ROOT + "/out/planner_before_dates.html").read()
WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# ---------- 1. dates ----------
k = P.index('<div class="wrap">')
head, body = P[:k], P[k:]
body = body.replace("Fri 24 Oct", "@@SAT24@@")
body = body.replace("Next: Fri 14 Nov, 17:00", "@@NEXTSAT@@")
body = body.replace("Friday 7 November", "Saturday 7 November").replace("Thursday 22:00 in Lisbon", "Friday 22:00 in Lisbon")
body = body.replace("10–13 November", "9–12 November").replace("Week of 10 November", "Week of 9 November")
rx = re.compile(r'\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun)(\s?)(<b[^>]*>)?(\d{1,2})(</b>)?(?![\d:])')
def mp(m):
    wd, sp, o, n, c = m.group(1), m.group(2), m.group(3) or "", int(m.group(4)), m.group(5) or ""
    if o and not c:
        return m.group(0)
    if n <= 8:
        wd = WD[(WD.index(wd) + 1) % 7]
    else:
        n -= 1
    return f"{wd}{sp}{o}{n}{c}"
body = rx.sub(mp, body)
body = body.replace("@@SAT24@@", "Sat 24 Oct").replace("@@NEXTSAT@@", "Next: Sat 14 Nov, 17:00")
# repeat chips: weekly on Saturday
m = re.search(r'(<div style="display:flex;gap:6px">)((?:<span style="width:30px;height:30px[^>]*>[A-Z]</span>){7})(</div>)', body)
chips = re.findall(r'<span style="width:30px.*?</span>', m.group(2))
on = "background:var(--btn);color:var(--btnt)"; off = "background:var(--raise);color:var(--t2)"
chips = [c.replace(on, off) for c in chips]; chips[5] = chips[5].replace(off, on)
body = body[:m.start(2)] + "".join(chips) + body[m.end(2):]
# month grid
def chip(c, t): return f'<span class="chipx"><span class="sw" style="background:var(--{c})"></span>{t}</span>'
ev = {3: [("c1", "Work")], 4: [("c3", "Call with the builder")], 5: [("c1", "Work"), ("c2", "Lunch")], 6: [("c3", "Book club")], 7: [("c1", "Work"), ("c3", "Book club")], 11: [("c4", "Swim")], 12: [("c1", "Lab report due")], 16: [("c1", "Exam")]}
cells = "".join(f'<div class="mh">{d}</div>' for d in WD)
cells += "".join(f'<div class="md out"><span class="n">{d}</span></div>' for d in range(26, 32))
for d in range(1, 31):
    cells += f'<div class="md{" today" if d == 7 else ""}"><span class="n">{d}</span>{"".join(chip(*e) for e in ev.get(d, []))}</div>'
a = body.index('<div class="month">'); b = body.index("</main>", a)
body = body[:a] + f'<div class="month">{cells}</div>' + body[b:]
P = head + body

# ---------- helpers ----------
def sect(sid):
    m = re.search(r'<section id="%s">.*?</section>' % sid, P, re.S); return m
def ICN(n, c="ic"): return f'<svg class="{c}"><use href="#i-{n}"/></svg>'
def evrow(t, c, title, meta): return f'<div class="row"><span class="time">{t}</span><span class="sw" style="background:var(--{c})"></span><span class="what">{title}</span><span class="meta">{meta}</span></div>'
def tkrow(t, title, meta, amber=False, done=False):
    ts = ' style="color:var(--amber-text)"' if amber else ""
    w = f'<span class="what t4" style="text-decoration:line-through">{title}</span>' if done else f'<span class="what">{title}</span>'
    return f'<div class="row"><span class="time"{ts}>{t}</span><span class="check{" done" if done else ""}"></span>{w}<span class="meta">{meta}</span></div>'
def bh(t, r="", st="", amber=False): return f'<div class="bh"{(" style=" + chr(34) + st + chr(34)) if st else ""}><b{(" style=" + chr(34) + "color:var(--amber-text)" + chr(34)) if amber else ""}>{t}</b><span>{r}</span></div>'
def stats(a, b_, c, d): return f'<div class="grid4" style="padding:4px 28px 0"><div class="stat"><small>Today</small><b>{a}</b></div><div class="stat"><small>Overdue</small><b{(" style=" + chr(34) + "color:var(--amber-text)" + chr(34)) if b_ else ""}>{b_}</b></div><div class="stat"><small>Coming up</small><b>{c}</b></div><div class="stat"><small>Done today</small><b>{d}</b></div></div>'
SK = lambda w, h=12: f'<span class="skel" style="width:{w}px;height:{h}px"></span>'
def kv(a, b_): return f'<div class="kv"><span>{a}</span><b>{b_}</b></div>'
WEEK = (bh("This week", "") + kv("Sun 8", "Birthday candles") + kv("Mon 9", "3 tasks · 1 event") + kv("Tue 10", "2 tasks · 1 event") + kv("Wed 11", "Send the deposit") + kv("Thu 12", "Prepare the launch slides") + kv("Fri 13", "Dentist 15:00"))
PROG = bh("Progress", "", "padding-top:16px") + kv("Spring launch", "70% · goal today") + '<div class="meter"><i style="width:70%"></i></div>'
WEEKC = f'<div class="blk">{WEEK}{PROG}</div>'
OVER = bh("Overdue", "1", "padding-top:16px", True) + f'<div class="row"><span class="time" style="color:var(--amber-text)">Fri</span><span class="check"></span><span class="what">Review the Q2 budget</span><span class="meta" style="color:var(--amber-text);font-weight:500">1 day late</span></div>'
def ph(sub, acts): return f'<div class="ph"><h3>Good morning, Sam</h3><span class="sub">{sub}</span><div class="acts">{acts}</div></div>'
NEWT = f'<span class="btn">{ICN("plus","ic sm")}New task</span>'
SYNCED = '<span class="pillx">Synced · 3 devices</span>'
BASE = [evrow("09:00", "c1", "Team planning: spring launch", "Event · Room 3"), tkrow("12:00", "Send the launch brief to Priya", "Work"), evrow("13:00", "c2", "Lunch with Maya", "Event"), evrow("15:00", "c3", "Book club", "Event · Library"), tkrow("17:00", "Fix the sign-up email bug", "Work")]
def main(sub, acts, st, rows, extra_pre="", dry="Errands", left_extra="", cols_style="", left_style=""):
    r = "".join(rows) + tkrow("Any", "Pick up dry cleaning", dry) + tkrow("Any", "Reply to the school about the trip", "Done", done=True)
    return (ph(sub, acts) + extra_pre + st + f'<div class="cols"{cols_style}><div class="blk"{left_style}>' + bh("Today", "Sat 7 Nov") + r + left_extra + OVER + "</div>" + WEEKC + "</div>")
TODAY = main("Saturday 7 November · 3 events, 4 tasks", SYNCED + NEWT, stats(6, 1, 11, 1), BASE)

# ---------- 2. replace #today and #sync-waiting ----------
def set_main(sid, new, desc=None):
    global P
    m = sect(sid); s = m.group(0)
    a = s.index('<main class="sheet">') + len('<main class="sheet">'); b = s.index("</main>", a)
    s = s[:a] + new + s[b:]
    if desc is not None: s = re.sub(r'(<section id="[^"]+"><h2>.*?</h2><p>).*?(</p>)', lambda mm: mm.group(1) + desc + mm.group(2), s, count=1, flags=re.S)
    P = P[:m.start()] + s + P[m.end():]
old_sync = sect("sync-waiting").group(0)
pop = re.search(r'<div style="position:relative;height:0;z-index:3">.*?</div></div>', old_sync, re.S).group(0)
set_main("today", TODAY, "What’s on today, in order: events and tasks for the day, what’s overdue, and the week at a glance. Just your plan, nothing suggested. A quiet line says whether this device is synced. "
         "The header counts everything scheduled or due today, done included; the Today number counts what is still open and not overdue. A time column shows an event’s start or a task’s due time, and turns amber when a task is due within the hour or overdue. "
         "Progress shows up to three projects with a goal date in the next 30 days, nearest first, and is hidden when there are none. "
         "The greeting is “Good morning, Sam”, or “Good morning” with no name. Morning is 05:00–11:59, afternoon 12:00–17:59 and evening 18:00–04:59, local time.")
OFF = '<span class="pillx" style="background:var(--sel);color:var(--t1)"><svg class="ic sm" style="width:12px;height:12px"><use href="#i-x"/></svg>Offline · 1 change waiting</span>'
set_main("sync-waiting", main("Saturday 7 November · offline", OFF + NEWT, stats(6, 1, 11, 1), BASE, extra_pre=pop, dry='Errands · <span style="color:var(--t1)">not synced yet</span>'))

# ---------- 3. new sections ----------
shell = sect("today").group(0)
def new_sec(sid, title, desc, inner):
    s = re.sub(r'<h2>.*?</h2><p>.*?</p>', f'<h2>{title}</h2><p>{desc}</p>', shell, count=1, flags=re.S).replace('<section id="today">', f'<section id="{sid}">', 1)
    a = s.index('<main class="sheet">') + len('<main class="sheet">'); b = s.index("</main>", a)
    return s[:a] + inner + s[b:]
ERR = lambda: ''
empty = (ph("Saturday 7 November · nothing planned", SYNCED + NEWT) + stats(0, 0, 11, 0) + '<div class="cols"><div class="blk">' + bh("Today", "Sat 7 Nov") +
         f'<div class="empty" style="align-items:flex-start;padding:30px 0"><h4>Nothing planned today</h4><p>No events or tasks. Add one, or look at the week.</p><span class="btn" style="margin-top:6px">{ICN("plus","ic sm")}Add a task</span></div></div>' + WEEKC + "</div>")
sk_rows = "".join(f'<div class="row"><span class="time">{SK(34)}</span><span class="sw" style="background:var(--line2)"></span><span class="what">{SK(w)}</span><span class="meta">{SK(60)}</span></div>' for w in (220, 170, 250, 140, 200, 180))
sk_stats = '<div class="grid4" style="padding:4px 28px 0">' + "".join(f'<div class="stat"><small>{l}</small><b>{SK(28,20)}</b></div>' for l in ("Today", "Overdue", "Coming up", "Done today")) + "</div>"
loading = (f'<div class="ph"><h3>Good morning, Sam</h3><span class="sub">{SK(180)}</span><div class="acts"><span style="display:inline-flex;align-items:center;gap:8px;color:var(--t3)"><span class="spin" aria-hidden="true"></span>Loading today</span>{NEWT}</div></div>' + sk_stats +
           '<div class="cols"><div class="blk">' + bh("Today", "") + sk_rows + '</div><div class="blk">' + bh("This week", "") + "".join(f'<div class="kv"><span>{SK(50)}</span>{SK(110)}</div>' for _ in range(5)) + "</div></div>")
error = (ph("Saturday 7 November", NEWT) + f'<div style="padding:12px 28px"><div class="card" style="gap:8px;max-width:520px;box-shadow:inset 0 0 0 1px var(--red-bg)"><span style="display:flex;align-items:center;gap:8px"><svg class="ic sm" style="color:var(--red)"><use href="#i-alert"/></svg><b style="font-weight:500">Couldn’t load today</b></span><span class="t3">Your plan is safe on this device. Check your connection and try again.</span><span style="display:flex;gap:6px"><span class="btn">Try again</span></span></div></div>')
syncing = main("Saturday 7 November · 3 events, 4 tasks", '<span class="st info"><i class="sd"></i>Syncing</span>' + NEWT, stats(6, 1, 11, 1), BASE)
failed = main("Saturday 7 November · 3 events, 4 tasks", '<span class="st err"><i class="sd"></i>Couldn’t sync</span><span class="ghost">Retry</span>' + NEWT, stats(6, 1, 11, 1), BASE)
allday = main("Saturday 7 November · 5 events, 4 tasks", SYNCED + NEWT, stats(8, 1, 11, 1), BASE,
              left_extra="").replace(bh("Today", "Sat 7 Nov"), bh("Today", "Sat 7 Nov") + bh("All day", "2", "padding-top:2px") + evrow("All day", "c2", "Maya’s birthday", "Family") + evrow("All day", "c3", "Home renovation: tiling · day 2 of 3", "Home") + bh("Timed", "", "padding-top:10px"), 1)
long_rows = [evrow("07:30", "c4", "Swim", "Event · Pool"), evrow("09:00", "c1", "Team planning: spring launch", "Event · Room 3"), tkrow("10:00", "Order the tile samples", "Home renovation"), evrow("11:00", "c3", "Call with the builder", "Event · Video"),
             tkrow("12:00", "Send the launch brief to Priya", "Work"), tkrow("12:30", "Book a table for the book club", "Book club"), evrow("13:00", "c2", "Lunch with Maya", "Event"), tkrow("14:00", "Reply to Priya about the timeline", "Work"),
             evrow("15:00", "c3", "Book club", "Event · Library"), tkrow("16:00", "Collect the parcel", "Errands"), tkrow("17:00", "Fix the sign-up email bug", "Work"), evrow("18:30", "c2", "Spanish lesson", "Event")]
longl = main("Saturday 7 November · 6 events, 9 tasks", SYNCED + NEWT, stats(14, 1, 11, 1), long_rows, cols_style=' style="flex:1;min-height:0;overflow:hidden"', left_style=' class="blk pm-scroll" style="overflow:auto;min-height:0;padding-right:10px"').replace('<div class="blk" class="blk pm-scroll"', '<div class="blk pm-scroll"', 1)
longl = longl.replace("Water the plants", "Water the plants")
longl = longl.replace(tkrow("Any", "Pick up dry cleaning", "Errands"), tkrow("Any", "Pick up dry cleaning", "Errands") + tkrow("Any", "Water the plants", "Home"))
sections = [
    ("p-today-empty", "Today · Nothing planned", "With no events or tasks, Today says so and offers one action; the week column stays.", empty),
    ("p-today-loading", "Today · Loading", "While Today loads it keeps its layout; a static skeleton appears if it takes longer than 400 ms.", loading),
    ("p-today-error", "Today · Error", "If Today can’t load, it says the data is safe on this device and offers Try again.", error),
    ("p-today-syncing", "Today · Syncing", "The sync pill turns blue and reads Syncing while changes upload.", syncing),
    ("p-today-sync-failed", "Today · Couldn’t sync", "A refused change turns the sync pill red, with a Retry beside it.", failed),
    ("p-today-all-day", "Today · All-day events", "All-day events sit in their own All day group at the top of the list, above timed items.", allday),
    ("p-today-long", "Today · A long day", "With 14 or more items the list scrolls inside the page while the week column stays in view.", longl),
]
block = "".join(new_sec(*s) for s in sections)
m = sect("sync-waiting"); P = P[:m.end()] + block + P[m.end():]

# ---------- 4. phones ----------
def prow(t, kind, title, meta="", amber=False, done=False, ts=""):
    k = f'<span class="sw" style="background:var(--{kind})"></span>' if kind.startswith("c") else f'<span class="check{" done" if done else ""}"></span>'
    tc = ' style="color:var(--amber-text)"' if amber else ""
    w = f'<span class="what t4" style="text-decoration:line-through">{title}</span>' if done else f'<span class="what">{title}</span>'
    return f'<div class="row"{" style=" + chr(34) + "opacity:.55" + chr(34) if done else ""}><span class="time"{tc}>{t}</span>{k}{w}<span class="meta">{meta}</span></div>'
def phone_today(offline):
    rows = prow("09:00", "c1", "Team planning", "") + prow("12:00", "x", "Send the launch brief", "Work") + prow("13:00", "c2", "Lunch with Maya", "") + prow("15:00", "c3", "Book club", "") + prow("17:00", "x", "Fix the sign-up email bug", "Work") + prow("Any", "x", "Pick up dry cleaning", "not synced yet" if offline else "Errands") + prow("Any", "x", "Reply to the school", "Done", done=True)
    rows += bh("Overdue", "1", "padding-top:14px", True) + f'<div class="row"><span class="time" style="color:var(--amber-text)">Fri</span><span class="check"></span><span class="what">Review the Q2 budget</span><span class="meta"></span></div>'
    rows += f'<div class="row" style="grid-template-columns:minmax(0,1fr) auto;margin-top:6px"><span class="what">This week</span><span class="meta" style="display:inline-flex;align-items:center;gap:6px">11 items{ICN("right","ic sm")}</span></div>'
    banner = '<div style="margin:4px 16px 0;padding:8px 12px;border-radius:12px;background:var(--sel);display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--t1)"><svg class="ic sm" style="width:12px;height:12px"><use href="#i-x"/></svg>Offline · 1 change waiting</div>' if offline else ""
    tabs = "".join(f'<span class="{"on" if l == "Today" else ""}"><svg class="ic" style="width:20px;height:20px"><use href="#i-{i}"/></svg>{l}</span>' for l, i in [("Today", "home"), ("Tasks", "check"), ("Calendar", "cal"), ("Lists", "list"), ("Search", "search")])
    return f'<div class="app phone" style="display:flex"><div class="top"><span>9:41</span><span>●●●</span></div>{banner}<div class="ttl">Today</div><div class="sub">Saturday 7 November · 7 items</div><div class="list">{rows}</div><div class="tabbar">{tabs}</div></div>'
m = sect("phone"); s = m.group(0)
frames = re.search(r'(<div class="phones">)(<div class="app phone".*)(</div></div></section>)$', s, re.S)
phs = re.split(r'(?=<div class="app phone")', frames.group(2))
phs = [p for p in phs if p.strip()]
assert len(phs) == 3, len(phs)
s = s[:frames.start(2)] + phone_today(False) + phs[1] + phone_today(True) + frames.group(3)
s = s.replace("Offline, a banner says how many changes are waiting, and each one is marked until it syncs.", "Offline, a banner says how many changes are waiting, and each one is marked until it syncs. Done rows are faded, and This week is a collapsed row at the end.")
P = P[:m.start()] + s + P[m.end():]
# other Today phone frames: brief row
P = re.sub(r'<div class="row"><span class="time">11:30</span><span class="check"></span><span class="what">Send the launch brief</span><span class="meta" style="color:var\(--amber-text\);font-weight:500">12:00</span></div>',
           '<div class="row"><span class="time">12:00</span><span class="check"></span><span class="what">Send the launch brief</span><span class="meta">Work</span></div>', P)
P = P.replace('PROW_PLACEHOLDER', '')

# ---------- 5. toc, count ----------
secs = re.findall(r'<section id="([^"]+)"><h2>(.*?)</h2>', P)
toc = "".join(f'<a href="#{a}">{b}</a>' for a, b in secs)
P = re.sub(r'(<nav class="toc" aria-label="Screens">).*?(</nav>)', lambda mm: mm.group(1) + toc + mm.group(2), P, count=1, flags=re.S)
P = re.sub(r'(<p class="note">Sample data, not your planner\. )\d+ screens', lambda mm: f"{mm.group(1)}{len(secs)} screens", P)
open(ROOT + "/pub/orbyn-planner-designs.html", "w").write(P)
open(ROOT + "/out/planner_full.html", "w").write('<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + P)
print("sections", len(secs))
