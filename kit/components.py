from kit import *

def blk(title, spec, inner, cols=None):
    return f'<div class="cmp"><h5>{title}</h5><div class="spec">{spec}</div><div class="r">{inner}</div></div>'

# Buttons
buttons = bare(f"""
<div class="sgrid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
{blk("Primary", "th-btn-bg · 30 / 40px · radius 9 / 12 · one per view", btn("Save") + btn("New note", "plus") + btn("Continue", kind="btn lg") + btn("Saving", kind="btn dis") )}
{blk("Secondary and outline", "th-sf fill or 1px line · for every other action", ghost("Cancel") + ghost("Export", "download") + '<span class="outline">Manage</span>' + ghost("Disabled", style="opacity:.45"))}
{blk("Accent", "opt-in, at most one per screen: upgrade, publish, start render", btn("Upgrade to Plus", kind="btn accent lg") + btn("Render", "play", kind="btn accent"))}
{blk("Destructive", "red fill only inside a confirm dialog; in menus it is red text · fill uses --danger-bg (light #d42a2a, dark #dc2626, dim #c93a33), hover and pressed darken; white text >= 4.8:1", btn("Delete note", kind="danger") + btn("Hover", kind="danger hov") + btn("Pressed", kind="danger press") + '<span class="mi red" style="width:160px;box-shadow:0 0 0 1px var(--line);border-radius:8px">' + ic("trash") + 'Delete</span>')}
{blk("Icon buttons", "36px hit area (28px drawn), always with a label for screen readers", ''.join(f'<span class="icb fill" aria-label="{l}">{ic(i)}</span>' for i,l in [("more","More"),("share","Share"),("search","Search"),("x","Close")]) + '<span class="icb on" aria-label="Pinned">' + ic("pin") + '</span>')}
{blk("States", "rest, hover, pressed, focus ring 2px offset 2px, loading, disabled", btn("Rest") + btn("Hover", style="background:var(--t2)") + btn("Pressed", style="background:var(--t3)") + btn("Focus", style="outline:2px solid var(--t1);outline-offset:2px") + btn('<i class="spin" style="border-top-color:var(--btnt)"></i>Saving') + btn("Disabled", kind="btn dis"))}
{blk("Small and link", "26px for dense rows and toolbars; links are underlined ink", btn("Allow", kind="btn sm") + ghost("Deny", kind="ghost sm") + '<span class="link">View all devices</span>')}
{blk("Segmented and pills", "switch views; filters are pills, one active view is filled", '<span class="segx"><span class="on">List</span><span>Board</span><span>Calendar</span></span>' + '<span class="pill on">All</span><span class="pill">Pinned</span><span class="pill">Shared</span>')}
</div>""")

inputs = bare(f"""
<div class="sgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
{field("Name", "Spring launch")}
{field("Email", "sam@", state="focus", hint="We send a code, never a password.")}
{field("Email", "sam@example", state="error", hint="Enter a full email address, like sam@example.com.")}
{field("Recovery key", "ORB-4K2P-…-9QXA", state="disabled", mono=True, hint="Shown once. Stored only on your devices.")}
{field("Search", placeholder="Search notes", icon="search")}
{field("Subdomain", "sam", hint="sam.orbyn.dev/book", mono=True)}
</div>
<div class="sgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
<div class="fld"><label>Description</label><div class="inp tarea"><span class="ph">What this note is about</span></div></div>
<div class="cmp"><h5>Select</h5><div class="spec">44px trigger, menu below</div><div class="r"><span class="sel" style="height:40px;border:1px solid var(--line2);background:var(--main);width:220px;justify-content:space-between">Every day {ic("down")}</span></div></div>
<div class="cmp"><h5>Choice and toggles</h5><div class="spec">labels on the right, whole row is the target</div><div class="r" style="flex-direction:column;align-items:flex-start;gap:10px"><span class="chk"><span class="check done"></span>Remind me</span><span class="chk"><span class="check"></span>Include weekends</span><span class="chk"><span class="radio on"></span>Standard protection</span><span class="chk"><span class="radio"></span>Advanced protection</span><span class="chk">{tgl(True)}Sync on mobile data</span><span class="chk">{tgl()}Show in launcher</span></div></div>
</div>
<div class="sgrid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>Standard protection</b><small>Encrypted on your device. You can recover with your email and a trusted device.</small></div></div>
<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>Advanced protection</b><small>Only your devices hold the keys. If you lose them and your recovery key, Orbyn cannot help.</small></div></div>
</div>""")

menus = bare(f"""
<div style="display:flex;gap:28px;align-items:flex-start;flex-wrap:wrap">
<div class="menu" style="position:static;width:230px"><div class="mi on">{ic("edit")}Rename<kbd>⏎</kbd></div><div class="mi">{ic("copy")}Duplicate<kbd>⌘D</kbd></div><div class="mi">{ic("link")}Copy link</div><div class="mi">{ic("pin")}Pin to sidebar</div><div class="msep"></div><div class="mh2">Move to</div><div class="mi">{ic("folder")}Work</div><div class="mi">{ic("folder")}Home</div><div class="msep"></div><div class="mi red">{ic("trash")}Move to Trash<kbd>⌫</kbd></div></div>
<div class="menu" style="position:static;width:300px;padding:6px"><div class="field" style="border:0;background:var(--raise);height:34px">{ic("search")}<span style="margin-left:8px;color:var(--t1)">stu</span></div><div class="mh2">Apps</div><div class="mi on"><span class="appi sm ap-st">{ic("film")}</span>Open Orbyn Studio<span class="k">⏎</span></div><div class="mh2">Notes</div><div class="mi">{ic("note")}Study plan for the exam</div><div class="mi">{ic("note")}Studio launch checklist</div><div class="mh2">Commands</div><div class="mi">{ic("plus")}New note “stu”</div></div>
<div style="display:flex;flex-direction:column;gap:10px"><span class="tip">Pinned · ⌘⇧P</span><div class="menu" style="position:static;width:220px"><div class="mh2">Theme</div><div class="mi on">{ic("check2")}System</div><div class="mi"><span style="width:13px"></span>Light</div><div class="mi"><span style="width:13px"></span>Dark</div><div class="mi"><span style="width:13px"></span>Dim</div></div></div>
</div>""")

dialogs = f"""<div class="app" style="height:520px;grid-template-rows:minmax(0,1fr)"><div style="display:grid;grid-template-columns:1fr 1fr;height:100%">
<div class="scrim" style="position:relative;inset:auto"><div class="dlg" style="width:400px"><h4>Delete “Trip ideas”?</h4><p>It moves to Trash with its 4 linked tasks unlinked. You can restore it for 30 days.</p><div class="acts">{ghost("Cancel")}{btn("Move to Trash", kind="danger")}</div></div></div>
<div class="scrim" style="position:relative;inset:auto;border-left:1px solid var(--line)"><div class="dlg" style="width:420px"><h4>Turn on Advanced protection</h4><p>Only your devices will hold the keys. Save your recovery key before you continue.</p>{field("Type CONFIRM to continue", "CONF", state="focus")}<div class="acts">{ghost("Not now")}{btn("Turn on", kind="btn dis")}</div></div></div>
</div></div>"""

toasts = bare(f"""
<div style="display:flex;flex-direction:column;gap:12px;align-items:flex-start">
<div class="toast static">{ic("check2")}Note moved to Trash<div class="ta">{ghost("Undo", kind="ghost sm")}</div></div>
<div class="toast static"><i class="spin"></i>Exporting lyric-video.mp4 · 42%<div class="ta">{ghost("Show", kind="ghost sm")}</div></div>
<div class="toast static">{ic("cloudoff")}You’re offline. Changes are saved on this device.</div>
<div class="toast static" style="box-shadow:inset 0 0 0 1px var(--red-bg),0 0 0 1px var(--line2)">{ic("alert", style="color:var(--red)")}Couldn’t export. The disk is full.<div class="ta">{ghost("Retry", kind="ghost sm")}</div></div>
</div>
<div class="banner warn"><span class="ask" style="all:unset;display:inline-flex;align-items:center;gap:7px;color:var(--amber);font-weight:500"><span class="dot amber"></span>Needs you</span>Save your recovery key. Without it, Advanced protection can’t be undone if you lose this device.<div class="end">{ghost("Later", kind="ghost sm")}{btn("Save key", kind="btn sm")}</div></div>
<div class="banner err">{ic("alert", style="color:var(--red)")}Couldn’t sync 2 changes. The server refused them because the list was deleted on another device.<div class="end">{ghost("Review", kind="ghost sm")}</div></div>
<div class="banner info">{ic("refresh", style="color:var(--blue)")}Orbyn Notes 1.4 is ready. It installs when you quit.<div class="end">{ghost("Restart now", kind="ghost sm")}</div></div>
<div class="banner">{ic("cloudoff")}Offline · 3 changes waiting. They sync as soon as you’re back online.<div class="end">{ghost("See changes", kind="ghost sm")}</div></div>
""")

statuses = bare(f"""
<div class="sgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
{blk("App status", "orbyn.dev/apps and the launcher", status("Available","ok")+status("Beta","beta")+status("Building","info")+status("Planned","planned"))}
{blk("Sync", "one line per device; red only when the server refused", status("Synced","ok")+status("Syncing","info")+status("Offline","neutral")+status("Couldn’t sync","err"))}
{blk("Needs you", "amber means a person must act · text uses --amber-text (#9a5705 light, 5.2:1 on #f6f6f6), fills keep --amber #c2710a", status("Needs you","warn")+status("Due today","warn")+status("Approval","warn"))}
{blk("Work in progress", "blue, with a spinner where it moves", status("Queued","info")+status("Rendering","info")+status("Reviewing","info"))}
{blk("Results", "a word and an icon, never colour alone", status("Done","ok")+status("Passed","ok")+status("Failed","err")+status("Cancelled","neutral"))}
{blk("Plans and grants", "plan names are neutral; a revoked grant is muted", status("Free","neutral",False)+status("Plus","beta",False)+status("Pro","beta",False)+status("Revoked","planned",False))}
</div>
<div class="sgrid" style="grid-template-columns:repeat(4,minmax(0,1fr))">
<div class="cmp"><h5>Progress</h5><div class="prog"><i style="width:42%"></i></div><div class="prog blue"><i style="width:70%"></i></div><span class="spec">4px meters, 6px for exports</span></div>
<div class="cmp"><h5>Spinner</h5><div class="r"><i class="spin"></i><span class="t3">Loading notes</span></div><span class="spec">stops under reduced motion</span></div>
<div class="cmp"><h5>Skeleton</h5><span class="skel" style="width:80%"></span><span class="skel" style="width:55%"></span><span class="spec">only after 400ms</span></div>
<div class="cmp"><h5>Avatars</h5><div class="r"><span class="avatar" style="background:#3b82f6">SA</span><span class="avatar" style="background:#16a34a">MY</span><span class="avatar" style="background:#a855f7">PR</span><span class="t3">+2</span></div><span class="spec">the person's own colour</span></div>
<div class="cmp"><h5>Text colour</h5><div class="r"><span style="color:var(--t1)">Primary text</span><span style="color:var(--t2)">Secondary text</span><span style="color:var(--t3)">Helper text</span><span class="st planned"><i class="sd"></i>Planned</span></div><span class="spec">Text uses t1 to t3; t3 is 4.8:1 on the card in Light, 6.3:1 in Dark and 7.1:1 in Dim. t4 is for icons, borders and dividers only. Planned and “Not available yet.” use --planned-text (= t3).</span></div>
</div>""")

states = f"""<div class="app" style="height:300px;grid-template-rows:minmax(0,1fr)"><div class="grid4" style="padding:20px;gap:14px;height:100%">
<div class="card" style="justify-content:center;gap:10px"><b style="font-weight:500;font-size:15px">No notes yet</b><span class="t3">Write something, or import from Markdown.</span><span style="display:flex;gap:6px">{btn("New note","plus")}{ghost("Import")}</span></div>
<div class="card" style="justify-content:center;gap:10px"><i class="spin"></i><span class="t3">Loading notes</span><span class="skel" style="width:90%"></span><span class="skel" style="width:60%"></span></div>
<div class="card" style="justify-content:center;gap:10px;box-shadow:inset 0 0 0 1px var(--red-bg)">{ic("alert", style="color:var(--red)")}<b style="font-weight:500">Couldn’t open this note</b><span class="t3">Your note is safe on this device. Try again, or check your connection.</span>{ghost("Try again")}</div>
<div class="card" style="justify-content:center;gap:10px">{ic("cloudoff")}<b style="font-weight:500">You’re offline</b><span class="t3">Everything here still works. 2 changes will sync later.</span>{ghost("See changes")}</div>
</div></div>"""

shells = f"""<div style="display:flex;gap:24px;align-items:flex-start;flex-wrap:wrap">
{win("Notes", ph("Notes","12 notes", btn("New note","plus")) + '<div class="pad"><div class="skel" style="width:60%"></div><div class="skel" style="width:40%"></div></div>', sidebar=side([dict(label="All notes",icon="note",on=True),dict(label="Today",icon="sun"),dict(label="Study",icon="cards"),dict(label="Trash",icon="trash")], bottom=nav("Settings","gear")), style="width:760px;height:420px")}
{phone("Notes","12 notes", '<div class="noteli on"><b>Trip ideas</b><small>Lisbon in May, three nights…</small></div><div class="noteli"><b>Study plan</b><small>Chapters 4 to 6 before Friday</small></div>', tabbar=[("note","Notes",True),("sun","Today",False),("cards","Study",False),("search","Search",False)])}
</div>"""

groups = [
 ("Controls", [
  ("buttons", "Buttons", "Five kinds and every state. Primary inverts with the theme; accent is opt-in, for the one action that deserves it.", buttons),
  ("inputs", "Inputs, selects and choices", "Fields sit on a label with a hint or an error under them. Errors say how to fix it, in the field’s own words.", inputs),
  ("menus", "Menus, search and tooltips", "Floating layers are the only ones with a shadow. The launcher search finds apps, items and commands in one list.", menus),
 ]),
 ("Feedback", [
  ("dialogs", "Dialogs", "Dialogs ask one question. The safe action is on the left, the action on the right; a risky one waits for confirmation.", dialogs),
  ("toasts", "Toasts and banners", "Toasts confirm and offer undo; banners stay until resolved. Amber only when the person has to act.", toasts),
  ("status", "Status labels and progress", "One word, a dot and a tint. The same words in every app: Available, Beta, Building, Planned; Synced, Syncing, Offline, Couldn’t sync.", statuses),
  ("states", "Empty, loading, error and offline", "Every list and page has these four. Each says what happened and offers one next action.", states),
 ]),
 ("Layout", [
  ("shells", "Desktop and phone shells", "Desktop: sidebar, sheet, optional side panel. Phone: a large title and a tab bar of four or five places. Web uses the desktop shell in a browser and collapses the sidebar under 900px.", shells),
 ]),
]

open("/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/components.html","w").write(page(
 "Orbyn Components",
 "The shared components every Orbyn app uses: Planner, Notes, Studio, Engineering, the account site and orbyn.dev. Same tokens, radii and type as the Planner and Engineer designs: Geist and JetBrains Mono, monochrome ink, amber when you must act, red when something failed, blue while work runs. Switch Light, Dark and Dim to check each one.",
 groups,
 "Sample content. Drawn at 1160px wide (phones at 390 by 780). Controls: buttons 30, 40 or 48px, inputs 40 to 44px, icon buttons 36px targets. Focus is a 2px ring offset 2px. Motion is 150ms for colour, 200 to 300ms for menus and dialogs, and stops under reduced motion."))
print("ok")
