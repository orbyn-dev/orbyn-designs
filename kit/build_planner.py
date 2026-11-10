import re, json, html
ROOT = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad"
P = open(ROOT + "/out/planner_orig.html", encoding="utf-8").read()
nbefore = len(re.findall(r'<section id="', P))
ext = json.load(open(ROOT + "/out/planner_ext.json", encoding="utf-8"))
more = json.load(open(ROOT + "/out/planner_more.json", encoding="utf-8"))
extra_css = open(ROOT + "/kit/extra.css", encoding="utf-8").read()
extra_icons = open(ROOT + "/kit/icons-extra.svg", encoding="utf-8").read()
base_icons = open(ROOT + "/kit/icons.svg", encoding="utf-8").read()

# a. css onto the main style block
i = P.index("/* Layout")
j = P.index("</style>", i)
P = P[:j] + "\n/* Booking, linked notes and shared pieces */\n" + extra_css + "\n" + more["css"] + P[j:]

# b. icons: extra sprite plus the three base symbols the new screens use
need = ""
for n in ("lock", "clock", "link"):
    need += re.search(r'<symbol id="i-%s".*?</symbol>' % n, base_icons, re.S).group(0) + "\n"
sprite = extra_icons.replace("</svg>", need + "</svg>")
k = P.index('<div class="wrap">')
P = P[:k] + sprite + "\n" + P[k:]

# 4. Booking in every existing sidebar, after Calendar
cal_re = re.compile(r'(<div class="nav(?: on)?"><svg class="ic"><use href="#i-cal"/></svg>Calendar</div>)')
P, n_side = cal_re.subn(lambda m: m.group(1) + '<div class="nav"><svg class="ic"><use href="#i-calcheck"/></svg>Booking</div>', P)

# insertion points (group headers)
def before(marker, block):
    global P
    assert P.count(marker) == 1, marker
    P = P.replace(marker, block + marker)

G = {g[0]: g[1] for g in more["groups"]}
def grp(name):
    return f'<p class="group-h">{name}</p>' + G[name]

before('<p class="group-h">Calendar</p>', grp("Task panel states") + grp("Lists, projects and board states") + grp("Sharing states"))
before('<p class="group-h">Notifications</p>', grp("Event panel states") + grp("Calendar states") + ext["body"])
before('<p class="group-h">Settings</p>', grp("Notifications and search states"))
before('<p class="group-h">Public pages</p>', grp("Settings states"))
before('  <p class="note">Sample data', grp("Phone states"))

# toc from every section in document order
secs = re.findall(r'<section id="([^"]+)"><h2>(.*?)</h2>', P)
toc = "".join(f'<a href="#{a}">{b}</a>' for a, b in secs)
P = re.sub(r'(<nav class="toc" aria-label="Screens">).*?(</nav>)', lambda m: m.group(1) + toc + m.group(2), P, count=1, flags=re.S)

after = len(secs)
# lede + note
old_l = re.search(r'<p class="lede">.*?</p>', P, re.S).group(0)
new_l = ('<p class="lede">Every screen of the rebuilt web app on sample data, in the same house style, three colours and component language as Orbyn Engineering. '
         'A simple planner for everyone, from a shopping list to a product launch: tasks, lists, projects, calendar, booking pages and sharing. '
         'Tasks can link to notes in Orbyn Notes; there is no assistant and no documents in this version. '
         'It works like iCloud across devices: each phone, computer and browser keeps the whole planner, works offline and updates at once, with Standard or Advanced protection. '
         'Other Orbyn apps, starting with Orbyn Engineering, connect through Connected apps. '
         'Beyond the main screens, every panel, tab and list has its loading, empty, error, offline and in-progress states drawn too. Sample data is made up.</p>')
P = P.replace(old_l, new_l)
old_n = re.search(r'<p class="note">Sample data.*?</p>', P, re.S).group(0)
new_n = (f'<p class="note">Sample data, not your planner. {after} screens, each drawn at 1160 by 700 (phones at 390 by 780) in the Orbyn Engineering house-style tokens (Geist, JetBrains Mono; Light, Dark and Dim). '
         'They cover Booking and linked notes, then the states of every panel, tab and list: loading, empty, error, offline, selected, dragging and archived. '
         'Amber means the person must act and red means something failed. Calendar, list and project colours are content the person chose and stay in colour. There is no 3D calendar view. On a narrow screen, scroll each window sideways.</p>')
P = P.replace(old_n, new_n)
P = '<meta charset="utf-8">\n' + P
open(ROOT + "/pub/orbyn-planner-designs.html", "w", encoding="utf-8").write(P)
open(ROOT + "/out/planner_full.html", "w", encoding="utf-8").write('<meta name="viewport" content="width=device-width,initial-scale=1">' + P)
print("sections", nbefore, "->", after, "sidebars", n_side, "bytes", len(P))
