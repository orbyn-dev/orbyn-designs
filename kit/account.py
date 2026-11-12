from kit import *

URL = "account.orbyn.dev"
APPS = [("pl", "calcheck", "Orbyn Planner"), ("no", "note", "Orbyn Notes"), ("st", "film", "Orbyn Studio"), ("en", "term", "Orbyn Engineering")]

def appi(k, sm=True):
    a = {x[0]: x for x in APPS}[k]
    return f'<span class="appi{" sm" if sm else ""} ap-{k}" aria-hidden="true">{ic(a[1])}</span>'

def aside(active):
    items = [("Overview", "home"), ("Devices", "laptop"), ("Protection", "shield"), ("Recovery", "key"), ("Connected apps", "plug"), ("Plan and billing", "card"), ("Activity", "activity")]
    head = '<div style="display:flex;align-items:center;gap:10px;padding:8px 8px 12px"><span class="avatar" style="background:#3b82f6">SA</span><div style="display:flex;flex-direction:column;line-height:1.3"><b style="font-weight:500;color:var(--t1)">Sam Arden</b><small class="t3" style="font-size:11.5px">sam@example.com</small></div></div>'
    return side([dict(label=l, icon=i, on=(l == active)) for l, i in items], search="Search settings", head=head,
                bottom=nav("Sign out", "x"))

def acct(active, body, url=URL, style=""):
    return win("", body, url=url, sidebar=aside(active), style=style)

# Overview
overview = acct("Overview", ph("Account", "Sam Arden · Plus", btn("Upgrade to Pro", kind="btn accent")) + f"""
<div class="grid4" style="padding:6px 28px 0">
<div class="stat"><small>Plan</small><b>Plus</b></div><div class="stat"><small>Devices</small><b>3</b></div>
<div class="stat"><small>Protection</small><b>Standard</b></div><div class="stat"><small>Connected apps</small><b>4</b></div></div>
<div class="cols"><div class="blk">
<div class="bh"><b>Your apps</b><span>One account, signed in everywhere</span></div>
{''.join(f'<div class="srow">{appi(k)}<div class="lab2"><b>{n}</b><small>{s}</small></div>{st}</div>' for k,n,s,st in [
 ("pl","Orbyn Planner","Synced on 3 devices · 2 minutes ago",status("Synced","ok")),
 ("no","Orbyn Notes","Synced on 2 devices · just now",status("Synced","ok")),
 ("st","Orbyn Studio","Local only · Pro adds storage and sharing",status("Free","neutral",False)),
 ("en","Orbyn Engineering","This Mac · Pro adds remote access and sync",status("Free","neutral",False))])}
</div><div class="blk">
<div class="bh"><b>Needs you</b><span>1</span></div>
<div class="ask" style="flex-direction:column;align-items:stretch;gap:8px"><span class="lab"><span class="dot amber"></span>Needs you</span><span class="q">Save a recovery key</span><span class="why">If you lose every device, a recovery key is the only other way back in.</span><div style="display:flex;gap:6px">{btn("Create recovery key", kind="btn sm")}{ghost("Later", kind="ghost sm")}</div></div>
<div class="bh" style="padding-top:16px"><b>Recent activity</b></div>
{kv("Signed in on Pixel 8","Today 08:12")}{kv("Orbyn Notes granted to Orbyn Engineering","Yesterday")}{kv("Plan renewed · $4.00","1 Nov")}
</div></div>""")

devices = acct("Devices", ph("Devices", "3 trusted devices", ghost("Add a device", "plus")) + f"""
<div class="pad"><div class="tbl">
<div class="tr h" style="grid-template-columns:28px minmax(0,1fr) 180px 150px 110px"><span></span><span>Device</span><span>Apps</span><span>Last active</span><span></span></div>
{''.join(f'<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 180px 150px 110px">{ic(i, sm=False)}<span><span style="color:var(--t1)">{n}</span><br><small class="t3">{d}</small></span><span style="display:flex;gap:4px">{"".join(appi(a) for a in ap)}</span><span class="t3">{l}</span><span>{r}</span></div>' for i,n,d,ap,l,r in [
 ("laptop","MacBook Air","This device · macOS 16",["pl","no","st","en"],"Now",status("This device","neutral",False)),
 ("phone","iPhone 16","iOS 20 · Planner, Notes",["pl","no"],"8 minutes ago",ghost("Remove", kind="ghost sm")),
 ("phone","Pixel 8","Android 17 · Planner",["pl"],"Today 08:12",ghost("Remove", kind="ghost sm")),
 ("globe","Chrome on Windows","Web · approved for 1 hour",["pl"],"Expired 3 Nov",status("Expired","planned",False))])}
</div>
<div class="banner">{ic("info")}Removing a device signs it out of every Orbyn app and deletes its keys. Its unsynced changes are lost.</div></div>""")

remove_dlg = acct("Devices", ph("Devices", "3 trusted devices") + f"""<div class="scrim"><div class="dlg" style="width:420px"><h4>Remove Pixel 8?</h4><p>Pixel 8 is signed out of Orbyn Planner and its keys are deleted. It can sign in again only with a trusted device or your recovery key.</p><div class="acts">{ghost("Cancel")}{btn("Remove device", kind="danger")}</div></div></div>""")

approve = acct("Devices", f"""<div class="public" style="background:var(--main)"><div class="authcard" style="width:420px;gap:14px">
<span class="lab" style="display:inline-flex;gap:7px;align-items:center;color:var(--amber);font-weight:500;font-size:12px"><span class="dot amber"></span>Needs you</span>
<h4 style="font-size:18px;font-weight:500;margin:0;text-align:left">Approve a new sign-in</h4>
<p class="t3" style="text-align:left;margin:0">Someone is signing in to Orbyn Notes. Approve only if it’s you.</p>
{kv("Device","iPad Air · Safari")}{kv("Near","Lisbon, Portugal")}{kv("Time","Today 14:02")}
<div style="display:flex;justify-content:center;gap:10px;padding:8px 0"><span class="mono" style="font-size:22px;letter-spacing:.2em;color:var(--t1)">482 913</span></div>
<span class="t3" style="font-size:12px">Check the same code shows on the new device.</span>
<div style="display:flex;gap:8px">{ghost("This wasn’t me", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Approve", kind="btn lg", style="flex:1;justify-content:center")}</div></div></div>""")

protection = acct("Protection", ph("Data protection", "Applies to every Orbyn app") + f"""
<div class="pad" style="max-width:760px">
<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div style="flex:1"><b>Standard protection</b><small>Your data is encrypted on your devices before it’s uploaded. Right now only your trusted devices hold your keys.<br>{status("Planned","planned",False)} Standard’s recovery copy and account recovery. Until then, only your trusted devices hold the keys.</small></div>{status("On","ok")}</div>
<div class="choice"><span class="radio" style="margin-top:3px"></span><div style="flex:1"><b>Advanced protection</b><small>Only your devices hold the keys. Orbyn can’t read your data or recover it. If you switch from Standard, Orbyn deletes its copy of your keys at once; server backups made before the switch may keep a copy until the keys are rotated, which is Planned. An account that starts on Advanced never had one. Web sign-in needs approval from a trusted device each time, and share links are off.</small></div>{status("Plus and Pro","neutral",False)}</div>
<div class="bh" style="padding-top:8px"><b>What each app encrypts</b></div>
{''.join(srow(n, s, status("Encrypted","ok")) for n,s in [("Orbyn Planner","Tasks, lists, projects, events, attachments"),("Orbyn Notes","Notes, clips, cards, journal pages"),("Orbyn Studio","Projects, audio, renders in cloud storage"),("Orbyn Engineering","Memory, threads and settings that sync")])}
<div style="display:flex;gap:8px;justify-content:flex-end">{btn("Turn on Advanced protection")}</div></div>""")

adv_flow = acct("Protection", ph("Turn on Advanced protection", "Step 2 of 3") + f"""
<div class="pad" style="max-width:640px;gap:14px">
<div class="prog"><i style="width:66%"></i></div>
<h5 style="margin:6px 0 0;font-size:16px;font-weight:500;color:var(--t1)">Save your recovery key</h5>
<p class="t3" style="margin:0">With Advanced protection, this key and your trusted devices are the only ways back in. Orbyn can’t reset it.</p>
<div class="card" style="font-family:var(--mono);font-size:15px;letter-spacing:.06em;color:var(--t1);align-items:center;padding:20px">ORB4 K2P9 7TQM XW3H 9QXA LC2D</div>
<div style="display:flex;gap:8px">{ghost("Copy", "copy")}{ghost("Download as PDF", "download")}{ghost("Print")}</div>
<span class="chk"><span class="check done"></span>I saved my recovery key somewhere safe</span>
<div style="display:flex;gap:8px;justify-content:space-between">{ghost("Back")}{btn("Continue")}</div></div>""")

recovery = acct("Recovery", ph("Recovery", "Ways back in if you lose a device") + f"""
<div class="pad" style="max-width:760px">
{srow("Trusted devices", "MacBook Air, iPhone 16, Pixel 8", ghost("Manage", kind="ghost sm"))}
{srow("Recovery key", "Not created yet", status("Needs you","warn"))}
{srow("Recovery contact", "Maya Lin can confirm it’s you. She can’t see your data.", ghost("Change", kind="ghost sm"))}
{srow("Email", "sam@example.com · verified", ghost("Change", kind="ghost sm"))}
<div class="banner warn"><span class="lab" style="display:inline-flex;gap:7px;align-items:center;color:var(--amber);font-weight:500"><span class="dot amber"></span>Needs you</span>Create a recovery key before you turn on Advanced protection.<div class="end">{btn("Create recovery key", kind="btn sm")}</div></div></div>""")

recover_flow = win("", f"""<div class="public"><div class="authcard" style="width:400px">
<b style="font-weight:500;font-size:18px;color:var(--t1)">Recover your account</b>
<p class="t3" style="margin:0;text-align:left">Enter your recovery key. Every device you don’t approve again will be signed out.</p>
{field("Recovery key", "ORB4 K2P9 7TQM XW3H 9QXA LC2", state="error", hint="That key is one group short. Recovery keys have 6 groups of 4.", mono=True)}
{btn("Recover", kind="btn lg dis", style="justify-content:center")}
<span class="t3" style="font-size:12px">No key? <span class="link">Ask your recovery contact</span></span></div></div>""", url=URL + "/recover")

connected = acct("Connected apps", ph("Connected apps", "What each app and agent can see") + f"""
<div class="pad"><div class="tbl">
<div class="tr h" style="grid-template-columns:28px minmax(0,1fr) 230px 120px 90px"><span></span><span>App or agent</span><span>Can</span><span>Last used</span><span></span></div>
{''.join(f'<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 230px 120px 90px">{lead}<span><span style="color:var(--t1)">{n}</span><br><small class="t3">{d}</small></span><span class="t2" style="font-size:12px">{c}</span><span class="t3">{l}</span><span>{r}</span></div>' for lead,n,d,c,l,r in [
 (appi("en"),"Orbyn Engineering","Mac · this account","Read Planner tasks; read and add Notes","Today",ghost("Manage", kind="ghost sm")),
 ('<span class="icb fill" style="width:24px;height:24px">'+ic("agent")+'</span>',"Claude (MCP)","Through Orbyn Engineering memory","Read and save memory · asks before saving","2 hours ago",ghost("Manage", kind="ghost sm")),
 ('<span class="icb fill" style="width:24px;height:24px">'+ic("cal")+'</span>',"Google Calendar","sam@gmail.com","Read busy times only","Today",ghost("Manage", kind="ghost sm")),
 ('<span class="icb fill" style="width:24px;height:24px">'+ic("term")+'</span>',"orbyn CLI","MacBook Air","Read and add Planner tasks","3 Nov",ghost("Manage", kind="ghost sm")),
 ('<span class="icb fill" style="width:24px;height:24px">'+ic("agent")+'</span>',"Codex (MCP)","Revoked by you","—","28 Oct",status("Revoked","planned",False))])}
</div></div>""")

grant_detail = acct("Connected apps", ph("Orbyn Engineering", "Connected 2 Nov · Mac", btn("Revoke access", kind="danger")) + f"""
<div class="cols"><div class="blk">
<div class="bh"><b>What it can do</b><span>Change any time</span></div>
{srow("Read Planner tasks and projects","Titles, due dates, lists. Not attachments.",tgl(True))}
{srow("Add Planner tasks","Asks before adding more than 5 at once.",tgl(False))}
{srow("Read Notes","All notes except locked ones.",tgl(True))}
{srow("Add Notes","New notes land in “From Engineering”.",tgl(True))}
{srow("Read busy times","Only free or busy, never event details.",tgl(False))}
</div><div class="blk">
<div class="bh"><b>What it did</b><span>Last 7 days</span></div>
{''.join(f'<div class="row" style="grid-template-columns:62px minmax(0,1fr) auto"><span class="time">{t}</span><span class="what">{w}</span><span class="meta">{m}</span></div>' for t,w,m in [("10:42","Read 12 tasks in Spring launch","Planner"),("10:40","Added note “Login redirect fix”","Notes"),("Yesterday","Read note “API design”","Notes"),("5 Nov","Read 3 tasks","Planner")])}
<span class="link" style="padding-top:10px">Download the full log</span></div></div>""")

billing = acct("Plan and billing", ph("Plan and billing", "Plus · renews 1 Dec", ghost("Manage payment")) + f"""
<div class="pad">
<div class="grid4" style="gap:12px">
{''.join(f'<div class="price{" on" if on else ""}" style="background:var(--raise)"><h6>{n}</h6><div class="amt">{p}<small>{u}</small></div><span class="t3" style="font-size:12px">{d}</span>{x}</div>' for n,p,u,d,x,on in [
 ("Free","$0","","Every app on one device. Engineering and Studio run locally.",ghost("Downgrade", kind="ghost sm"),False),
 ("Plus","$4","/ month","Sync Planner and Notes on every device. Advanced protection.",status("Current plan","neutral",False),True),
 ("Pro","$12","/ month","Plus, with Engineering remote access and memory sync, and Studio storage and sharing.",btn("Upgrade", kind="btn sm accent"),False),
 ("Family","$7","/ month","Plus for up to 6 people, with shared family lists and calendar.",ghost("Switch", kind="ghost sm"),False)])}
</div>
<div class="banner">{ic("users")}Teams is planned. {status("Planned","planned")}</div>
<div class="bh"><b>Invoices</b></div>
<div class="tbl">{''.join(f'<div class="tr" style="grid-template-columns:120px minmax(0,1fr) 100px 90px"><span class="t3">{d}</span><span>{w}</span><span>{a}</span><span>{s}</span></div>' for d,w,a,s in [("1 Nov 2026","Plus · monthly","$4.00",status("Paid","ok")),("1 Oct 2026","Plus · monthly","$4.00",status("Paid","ok")),("1 Sep 2026","Plus · monthly","$4.00",status("Paid","ok"))])}</div>
</div>""")

pay_failed = acct("Plan and billing", ph("Plan and billing", "Plus · payment failed") + f"""
<div class="pad"><div class="banner warn"><span class="lab" style="display:inline-flex;gap:7px;align-items:center;color:var(--amber);font-weight:500"><span class="dot amber"></span>Needs you</span>Your card ending 4242 was declined on 1 Dec. Sync keeps working until 15 Dec. Nothing is deleted after that; devices just stop syncing.<div class="end">{btn("Update card", kind="btn sm")}</div></div>
<div class="grid3">{''.join(f'<div class="stat"><small>{k}</small><b style="font-size:16px">{v}</b></div>' for k,v in [("Plan","Plus"),("Next try","4 Dec"),("Sync ends","15 Dec")])}</div></div>""")

family = acct("Plan and billing", ph("Family", "3 of 6 people", btn("Invite", "plus")) + f"""
<div class="pad"><div class="tbl">
{''.join(f'<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 140px 90px"><span class="avatar" style="background:{c}">{i}</span><span><span style="color:var(--t1)">{n}</span><br><small class="t3">{e}</small></span><span>{s}</span><span>{a}</span></div>' for c,i,n,e,s,a in [
 ("#3b82f6","SA","Sam Arden","sam@example.com · organiser",status("Owner","neutral",False),""),
 ("#16a34a","MY","Maya Lin","maya@example.com",status("Joined","ok"),ghost("Remove", kind="ghost sm")),
 ("#a855f7","JA","Jo Arden","jo@example.com",status("Invited","info"),ghost("Resend", kind="ghost sm"))])}
</div><p class="t3" style="margin:0">Each person keeps their own private data. You manage the plan, not what they store.</p></div>""")

# Consent
def consent_card(state="ask"):
    scopes = [("Read your Planner tasks and projects","Titles, due dates, lists and projects",True),("Read your Notes","All notes except locked ones",True),("Add Notes","New notes go to “From Engineering”",False)]
    rows = "".join(f'<div class="scope2"><span class="check{" done" if on else ""}" style="margin-top:2px"></span><div><b>{t}</b><small>{s}</small></div></div>' for t,s,on in scopes)
    if state == "ask":
        foot = f'<div style="display:flex;gap:8px">{ghost("Cancel", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Allow", kind="btn lg", style="flex:1;justify-content:center")}</div>'
    elif state == "done":
        return f'<div class="consent" style="align-items:center;text-align:center">{ic("ok", sm=False, style="width:28px;height:28px")}<b style="font-weight:500;font-size:16px;color:var(--t1)">Orbyn Engineering is connected</b><span class="t3">You can close this window. Change or revoke it any time in Connected apps.</span>{ghost("Open Connected apps")}</div>'
    elif state == "unknown":
        return f'<div class="consent"><div class="pair"><span class="icb fill" style="width:40px;height:40px">{ic("agent", sm=False)}</span>{ic("right")}<span class="logo" style="width:40px;height:40px;border-radius:11px"></span></div><b style="font-weight:500;font-size:16px;color:var(--t1);text-align:center">“planner-sync-tool” wants access</b><div class="banner warn" style="font-size:12px"><span class="dot amber"></span>Orbyn hasn’t checked this app. It says it’s made by an unknown developer. Only allow it if you trust where you got it.</div>{rows}<div style="display:flex;gap:8px">{ghost("Cancel", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Allow anyway", kind="btn lg", style="flex:1;justify-content:center")}</div></div>'
    else:
        foot = f'<div class="banner err" style="font-size:12px">{ic("alert", style="color:var(--red)")}Advanced protection is on. Approve this on a trusted device to finish.</div><div style="display:flex;gap:8px">{ghost("Cancel", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Waiting for approval", kind="btn lg dis", style="flex:1;justify-content:center")}</div>'
    return f'''<div class="consent"><div class="pair">{appi("en", sm=False)}{ic("right")}<span class="logo" style="width:32px;height:32px;border-radius:9px"></span></div>
<b style="font-weight:500;font-size:16px;color:var(--t1);text-align:center">Orbyn Engineering wants to use your Orbyn account</b>
<span class="t3" style="text-align:center;font-size:12.5px">Signed in as sam@example.com · <span class="link">Not you?</span></span>
{rows}
<span class="t3" style="font-size:12px">It sees only what you tick. Every read is logged, and you can revoke it in Connected apps.</span>
{foot}</div>'''

consent = win("", f'<div class="public" style="flex-direction:row;gap:28px">{consent_card("ask")}{consent_card("done")}</div>', url=URL + "/connect?app=orbyn-engineering")
consent2 = win("", f'<div class="public" style="flex-direction:row;gap:28px">{consent_card("unknown")}{consent_card("adv")}</div>', url=URL + "/connect?app=planner-sync-tool")

# Launcher
def launcher(state="ok"):
    rows = [("pl","Orbyn Planner","1.2.0 · up to date",btn("Open", kind="btn sm")),
            ("no","Orbyn Notes","1.4.0 ready · installs on restart",ghost("Restart", kind="ghost sm")),
            ("st","Orbyn Studio","Downloading 0.9.0 · 64%",'<span style="width:70px" class="prog blue"><i style="width:64%"></i></span>'),
            ("en","Orbyn Engineering","0.12.3 · up to date",btn("Open", kind="btn sm"))]
    if state == "first":
        rows = [("pl","Orbyn Planner","Tasks, lists, projects and calendar",btn("Install", kind="btn sm")),
                ("no","Orbyn Notes","Encrypted notes linked to tasks",btn("Install", kind="btn sm")),
                ("st","Orbyn Studio","Films and posts made with your agent",status("Beta","beta")),
                ("en","Orbyn Engineering","Workspace for coding agents",btn("Install", kind="btn sm"))]
    if state == "err":
        rows[2] = ("st","Orbyn Studio","Update failed · the download was interrupted",ghost("Retry", kind="ghost sm"))
    body = "".join(f'<div class="lrow">{appi(k, sm=False)}<div class="nm2"><b>{n}</b><small>{s}</small></div>{r}</div>' for k,n,s,r in rows)
    head = f'<div style="display:flex;align-items:center;gap:10px;padding:12px 14px"><span class="logo"></span><b style="font-weight:500;color:var(--t1)">Orbyn</b><span class="t3" style="margin-left:auto;font-size:12px">sam@example.com</span><span class="icb" aria-label="Settings">{ic("gear")}</span></div>'
    search = f'<div style="padding:0 14px 10px"><div class="search" style="margin:0">{ic("search")}Open an app or search<kbd>⌥Space</kbd></div></div>'
    foot = f'<div class="lrow" style="font-size:12px;color:var(--t3)">{status("Synced","ok")}<span>3 devices</span><span style="margin-left:auto" class="link">Account</span></div>'
    return f'<div class="launch">{head}{search}{body}{foot}</div>'

def desktop(inner, w=1160):
    return f'<div class="app" style="grid-template-rows:26px minmax(0,1fr)"><div class="menubar"><span class="logo" style="width:14px;height:14px;border-radius:4px"></span><b style="font-weight:500;color:var(--t1)">Orbyn</b><span>Edit</span><span>Window</span><span style="margin-left:auto">Sat 7 Nov 9:41</span></div><div class="dsk">{inner}</div></div>'

launch1 = desktop(f'<div style="position:absolute;right:16px;top:8px">{launcher()}</div>')
launch2 = desktop(f'<div style="position:absolute;left:40px;top:40px;display:flex;gap:28px;align-items:flex-start">{launcher("first")}{launcher("err")}</div>')
launch_sign = desktop(f'''<div style="position:absolute;inset:0;display:grid;place-items:center"><div class="authcard" style="width:380px">
<div style="display:flex;gap:8px;align-items:center"><span class="logo"></span><b style="font-weight:500;color:var(--t1)">Sign in to Orbyn</b></div>
<span class="t3">One sign-in for Planner, Notes, Studio and Engineering on this Mac.</span>
{field("Email","sam@example.com")}{btn("Continue", kind="btn lg", style="justify-content:center")}
<span class="t3" style="font-size:12px">New to Orbyn? <span class="link">Create an account</span></span></div></div>''')

# Phone
ph_acct = phones(
 phone("Account", "Sam Arden · Plus", f'''{''.join(srow(n,s,r) for n,s,r in [("Devices","3 trusted",ic("right")),("Protection","Standard",ic("right")),("Recovery",'<span style="color:var(--amber)">Key not saved</span>',ic("right")),("Connected apps","4",ic("right")),("Plan","Plus · renews 1 Dec",ic("right"))])}''', tabbar=[("home","Overview",True),("laptop","Devices",False),("plug","Apps",False),("card","Plan",False)]),
 phone(None, None, f'''<div style="padding:20px 4px;display:flex;flex-direction:column;gap:14px"><span class="lab" style="display:inline-flex;gap:7px;align-items:center;color:var(--amber);font-weight:500;font-size:12px"><span class="dot amber"></span>Needs you</span><b style="font-weight:500;font-size:20px;color:var(--t1)">Approve a new sign-in</b><span class="t3">MacBook Pro · Orbyn Engineering · Lisbon · now</span><div class="card" style="align-items:center"><span class="mono" style="font-size:24px;letter-spacing:.2em;color:var(--t1)">482 913</span></div><span class="t3" style="font-size:12.5px">Check the code matches the one on the Mac.</span><div style="display:flex;gap:8px">{ghost("Not me", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Approve", kind="btn lg", style="flex:1;justify-content:center")}</div></div>'''),
 phone(None, None, f'<div style="padding:24px 0;display:flex;justify-content:center">{consent_card("ask").replace("width:440px","width:340px") if False else consent_card("ask")}</div>', cls="consentphone"),
)

states = acct("Devices", f"""<div class="grid3" style="padding:28px;gap:16px;flex:1">
<div class="card" style="justify-content:center;gap:10px"><b style="font-weight:500;font-size:15px">No connected apps</b><span class="t3">When an app or agent asks to use your account, it shows here with what it can see.</span>{ghost("Learn about grants")}</div>
<div class="card" style="justify-content:center;gap:10px"><i class="spin"></i><span class="t3">Loading devices</span><span class="skel" style="width:80%"></span><span class="skel" style="width:50%"></span></div>
<div class="card" style="justify-content:center;gap:10px">{ic("cloudoff")}<b style="font-weight:500">You’re offline</b><span class="t3">Account changes need a connection. Your apps keep working on each device.</span>{ghost("Try again")}</div>
</div>""")

css = ".consentphone .consent{width:340px;box-shadow:none;padding:16px}"

# ---------- Delete account (inserted into account.py) ----------
DEL_DATE = "Saturday 14 November"
def amber_lab(t="Needs you"):
    return f'<span style="display:inline-flex;gap:7px;align-items:center;color:var(--amber-text);font-weight:500;font-size:12px"><span class="dot amber"></span>{t}</span>'

def grace_banner(days=7, today=None, day_word="today"):
    if today:
        return (f'<div class="banner warn" role="status">{amber_lab("Deletion scheduled")}<span>Your Orbyn account and everything in it will be deleted {day_word} at 12:00 UTC, {today}.</span>'
                f'<div class="end">{btn("Cancel deletion", kind="btn sm")}</div></div>')
    return grace_banner_days(days)

def grace_banner_days(days=7, state=None):
    msg = f"Your Orbyn account and everything in it will be deleted on {DEL_DATE}, in {days} days."
    if state == "error":
        msg += '<br><span style="color:var(--red)">Couldn’t cancel deletion. Nothing changed, so it is still scheduled.</span>'
    lab = "Try again" if state == "error" else "Cancel deletion"
    b = btn('<i class="spin" style="width:11px;height:11px"></i>Cancelling…', kind="btn sm dis") if state == "busy" else btn(lab, kind="btn sm")
    return (f'<div class="banner warn" role="status">{amber_lab("Deletion scheduled")}<span>{msg}</span>'
            f'<div class="end">{b}</div></div>')

def _p_side(active):
    items = [("Today","home",None,False),("Tasks","check","2 due",True),("Calendar","cal",None,False),("Booking","calcheck",None,False),("Lists","list",None,False),("Projects","folder",None,False),("Notifications","bell","2",False)]
    return side([dict(label=l, icon=i, on=(l==active), n=n, amber=a) for l,i,n,a in items], search="Search or add", bottom=nav("Settings","gear", on=True))

def planner_settings(row, banner=""):
    body = ph("Settings · Privacy", "Sam Arden · sam@example.com") + f'''<div class="pad" style="max-width:760px">{banner}
{srow("Data protection", "Standard · confirmed on this browser", ghost("Manage", kind="ghost sm"))}
{srow("Web access", "Sign-ins on the web", ghost("Manage", kind="ghost sm"))}
{srow("Export your data", "Everything in Planner as JSON and calendar files", ghost("Export", kind="ghost sm"))}
{row}</div>'''
    return win("Settings", body, app="Orbyn Planner", sidebar=_p_side(None))

DEL_ROW = srow("Delete account", "Deletes your Orbyn account and its data in every Orbyn app, after 7 days.", ghost("Delete account…", kind="ghost sm", style="color:var(--red)"))
DEL_ROW_GRACE_BUSY = srow(f'Deletion scheduled for {DEL_DATE}', "Everything still works until then. Cancel any time.", btn('<i class="spin" style="width:11px;height:11px"></i>Cancelling…', kind="btn sm dis"))
DEL_ROW_GRACE_ERR = srow(f'Deletion scheduled for {DEL_DATE}', '<span style="color:var(--red)">Couldn’t cancel deletion. Nothing changed, so it is still scheduled.</span>', btn("Try again", kind="btn sm"))
DEL_ROW_GRACE = srow(f'Deletion scheduled for {DEL_DATE}', "Everything still works until then. Cancel any time.", btn("Cancel deletion", kind="btn sm"))

def acct_overview_with(row, banner=""):
    return acct("Overview", ph("Account", "Sam Arden · Plus") + f'<div class="pad" style="max-width:820px">{banner}{srow("Plan","Plus · renews 1 Dec",ghost("Manage", kind="ghost sm"))}{srow("Export your data","Every Orbyn app, as open files",ghost("Export", kind="ghost sm"))}{row}</div>')

LOSE = [("pl","Orbyn Planner","148 tasks, 12 lists, 3 projects, 4 calendars"),("no","Orbyn Notes","64 notes, 2 study decks, journal"),("st","Orbyn Studio","Projects stored in Orbyn. Files on your Mac stay."),("en","Orbyn Engineering","Memory and synced settings. Repositories stay.")]

def del_dialog(code="", phone_=False, mode="code", err=False, busy=False):
    """mode: code (2FA code), recovery (recovery code), stale (sign-in too old), untrusted (not a trusted device)"""
    lose = "".join(f'<div class="scope2">{appi(k)}<div><b>{n}</b><small>{d}</small></div></div>' for k,n,d in LOSE[:1]) + '<p class="t3" style="font-size:12.5px;margin:0">And anything you’ve saved in other Orbyn apps.</p>'
    w = "100%" if phone_ else "480px"
    lg = " lg" if phone_ else ""
    stack = "flex-direction:column-reverse;align-items:stretch" if phone_ else ""
    cancel = ghost("Cancel", kind="ghost" + lg, style="outline:2px solid var(--t1);outline-offset:2px")
    head = f'<h4 id="dt">Delete your Orbyn account?</h4>'
    if mode == "stale":
        return f'''<div class="dlg" role="alertdialog" style="width:{w};gap:12px">{head}<p>For your safety, deleting an account needs a sign-in from the last 10 minutes. Sign in again and you’ll come straight back here.</p><div class="acts" style="{stack}">{cancel}{btn("Sign in again", kind="btn" + lg)}</div></div>'''
    if mode == "untrusted":
        return f'''<div class="dlg" role="alertdialog" style="width:{w};gap:12px">{head}<p>You can only delete your account from a trusted device. This browser isn’t one. Use the Orbyn app on your Mac or phone, or approve this browser from a trusted device first.</p><div class="acts" style="{stack}">{cancel}{btn("Approve this browser", kind="btn" + lg)}</div></div>'''
    if mode == "check-failed":
        return f'''<div class="dlg" role="alertdialog" style="width:{w};gap:12px">{head}<p>Orbyn couldn’t check whether two-factor is on for your account, so it can’t ask for the right code. Nothing was deleted.</p><div class="acts" style="{stack}">{cancel}{btn("Try again", kind="btn" + lg)}</div></div>'''
    ready = len(code.replace(" ", "")) >= 6
    if mode == "recovery":
        fld = field("Recovery code", code, placeholder="XXXXX-XXXXX", mono=True, state="error" if err else "", hint="That recovery code isn’t right, or it has been used already." if err else "Each recovery code works once.") + '<span class="link" style="font-size:12.5px">Use your authenticator code instead</span>'
    else:
        fld = field("Two-factor code", code, placeholder="6-digit code", mono=True, state="error" if err else ("focus" if code and not ready else ""), hint="That code isn’t right. Use the current code from your authenticator app." if err else "From your authenticator app.") + '<span class="link" style="font-size:12.5px">Use a recovery code</span>'
    confirm = btn("Delete account", kind="danger" + lg, style="" if ready else "opacity:.45")
    if busy:
        confirm = btn('<i class="spin" style="width:13px;height:13px;border-color:rgba(255,255,255,.4);border-top-color:#fff"></i>Deleting…', kind="danger" + lg, style="opacity:.8")
        cancel = ghost("Cancel", kind="ghost dis" + lg)
        fld = '<div style="opacity:.55;pointer-events:none;display:flex;flex-direction:column;gap:6px">' + fld + '</div>'
    return f'''<div class="dlg" role="alertdialog" aria-labelledby="dt" style="width:{w};gap:12px">{head}
<p>Your account will be deleted on <b style="color:var(--t1);font-weight:500">{DEL_DATE}</b>, 7 days from now. Until then everything keeps working, and you can cancel from Settings or from the email we send.</p>
<div style="display:flex;flex-direction:column">{lose}</div>
<p style="font-size:12.5px">After {DEL_DATE}, it is gone from Orbyn’s servers and from every device the next time it opens. Orbyn keeps a record that the account was deleted and the day, with no email and no content. This can’t be undone. Your Plus plan stops renewing today. <span class="link">Export your data first</span></p>
{fld}
<div class="acts" style="{stack}">{cancel}{confirm}</div></div>'''

def scheduled_card():
    return f'''<div class="authcard" style="width:440px;gap:12px">{ic("clock", sm=False, style="width:22px;height:22px")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Deletion scheduled</b>
<span class="t2">Your account will be deleted on {DEL_DATE}. Everything keeps working until then.</span>
<span class="t3" style="font-size:12.5px">We emailed sam@example.com a link to cancel. It works without signing in.</span>
<span class="t3" style="font-size:12.5px">Until then you can’t add or remove devices, change protection, change two-factor or sign out everywhere.</span>
<div style="display:flex;gap:8px">{btn("Cancel deletion")}{ghost("Done")}</div></div>'''

def mail_page(state):
    title, body, acts, icon = {
     "ready": ("Cancel account deletion?", "Your Orbyn account is scheduled to be deleted. Nothing happens until you press the button. Opening this page doesn’t cancel anything.", btn("Cancel deletion"), ic("info", sm=False, style="width:24px;height:24px")),
     "loading": ("Cancelling…", "This takes a moment.", "", '<i class="spin" style="width:20px;height:20px"></i>'),
     "_old_loading": ("Checking your link", "This takes a moment.", "", '<i class="spin" style="width:20px;height:20px"></i>'),
     "success": ("Deletion cancelled", "Your Orbyn account is safe and nothing was deleted. Your devices pick this up the next time they sync.", btn("Open Orbyn"), ic("ok", sm=False, style="width:24px;height:24px")),
     "invalid": ("This link doesn’t work any more", "It may have been used already, or the deletion may have finished or been cancelled. Sign in to check.", btn("Sign in"), ic("link", sm=False, style="width:24px;height:24px")),
     "error": ("Couldn’t cancel deletion", "Orbyn didn’t answer, so nothing changed yet. Your deletion is still scheduled.", btn("Try again"), ic("alert", sm=False, style="width:24px;height:24px;color:var(--red)")),
    }[state]
    return f'<div class="authcard" role="status" style="width:400px;gap:10px;align-items:flex-start">{icon}<b style="font-weight:500;font-size:18px;color:var(--t1)">{title}</b><span class="t2">{body}</span>{acts}</div>'

def mail_win(states):
    cards = "".join(f'<div style="display:flex;flex-direction:column;gap:8px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{mail_page(s)}</div>' for s in states)
    return win("", f'<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:20px;align-content:center">{cards}</div>', url="account.orbyn.dev/cancel-deletion?t=…", style="height:760px")

def planner_today_banner_today():
    rows = "".join(f'<div class="row"><span class="time">{t}</span><span class="sw" style="background:{c}"></span><span class="what">{w}</span><span class="meta">{m}</span></div>' for t,c,w,m in [("09:00","var(--c1)","Team planning: spring launch","Event"),("11:30","var(--c2)","Send the launch brief to Priya","Work")])
    return win("Today", ph("Good morning, Sam", "Saturday 14 November") + f'<div style="padding:0 28px 6px">{grace_banner(today="in 3 hours")}</div><div class="pad">{rows}</div>', app="Orbyn Planner", sidebar=_p_side("Today"))

def planner_today_banner_tomorrow():
    rows = "".join(f'<div class="row"><span class="time">{t}</span><span class="sw" style="background:{c}"></span><span class="what">{w}</span><span class="meta">{m}</span></div>' for t,c,w,m in [("09:00","var(--c1)","Team planning: spring launch","Event"),("11:30","var(--c2)","Send the launch brief to Priya","Work")])
    return win("Today", ph("Good morning, Sam", "Friday 13 November") + f'<div style="padding:0 28px 6px">{grace_banner(today="in 23 hours", day_word="tomorrow")}</div><div class="pad">{rows}</div>', app="Orbyn Planner", sidebar=_p_side("Today"))

frozen = acct("Protection", ph("Data protection", "Applies to every Orbyn app") + f'''<div class="pad" style="max-width:760px">{grace_banner(6)}
<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div style="flex:1"><b>Standard protection</b><small>Encrypted on your devices before upload.</small></div>{status("On","ok")}</div>
<div class="choice" style="opacity:.55"><span class="radio" style="margin-top:3px"></span><div style="flex:1"><b>Advanced protection</b><small>Only your devices hold the keys.</small></div></div>
<div style="display:flex;gap:10px;align-items:center;justify-content:flex-end"><span class="t3" style="font-size:12.5px">{ic("lock")} Paused while your account is scheduled for deletion.</span>{btn("Turn on Advanced protection", kind="btn dis")}</div>
<div style="display:flex;gap:10px;align-items:center;margin-top:8px"><span class="tip">Cancel deletion to change protection</span><span class="t4" style="font-size:11.5px">tooltip on hover or focus of the disabled button</span></div></div>''')

frozen_devices = acct("Devices", ph("Devices", "3 trusted devices", btn("Add a device", "plus", kind="btn dis") + ghost("Sign out everywhere", kind="ghost dis")) + f'''<div class="pad">{grace_banner(6)}<div class="card" style="gap:6px"><b style="font-weight:500;color:var(--t1)">{ic("lock")} Adding devices is paused</b><span class="t3" style="font-size:12.5px">While your account is scheduled for deletion you can’t add or remove devices, change protection, turn two-factor on or off, or sign out everywhere. Signing out on this device still works.</span><span>{btn("Cancel deletion", kind="btn sm")}</span></div><div style="display:flex;gap:10px;align-items:center;margin-top:8px"><span class="tip">Cancel deletion to change this</span><span class="t4" style="font-size:11.5px">tooltip on hover or focus of any paused control: Add a device, Approve, Remove, two-factor and Sign out everywhere</span></div></div>''')

def planner_today_banner(after_cancel=False):
    rows = "".join(f'<div class="row"><span class="time">{t}</span><span class="sw" style="background:{c}"></span><span class="what">{w}</span><span class="meta">{m}</span></div>' for t,c,w,m in [("09:00","var(--c1)","Team planning: spring launch","Event"),("11:30","var(--c2)","Send the launch brief to Priya","Due 12:00"),("13:00","var(--c2)","Lunch with Maya","Event")])
    top = "" if after_cancel else f'<div style="padding:0 28px 6px">{grace_banner(7)}</div>'
    toast = f'<div class="toast" role="status">{ic("check2")}Deletion cancelled. Your account stays as it is.</div>' if after_cancel else ""
    return win("Today", ph("Good morning, Sam", "7 November") + top + f'<div class="pad">{rows}</div>{toast}', app="Orbyn Planner", sidebar=_p_side("Today"))

def deleted_choice(state="choose", web=False, fail=None, phone_=False, busy=None):
    dev = "this browser" if web else "this Mac"
    if fail == "export":
        lines = '<span class="t2" style="display:flex;gap:8px;align-items:center">'+ic("alert", style="color:var(--red)")+'Couldn’t export your data. Nothing was removed from this browser.</span><span class="t3" style="font-size:12.5px">The copy on this browser is the only one left.</span>'
        acts = f'<div style="display:flex;flex-direction:column;gap:8px">{btn("Try again", kind="btn lg", style="justify-content:center")}{ghost("Remove it anyway", kind="ghost lg", style="justify-content:center;color:var(--red)")}</div>'
    elif fail == "remove":
        lines = '<span class="t2" style="display:flex;gap:8px;align-items:center">'+ic("alert", style="color:var(--red)")+'Couldn’t remove this browser’s copy. Try again, or clear this site’s data in your browser settings.</span>'
        acts = f'<div style="display:flex;flex-direction:column;gap:8px">{btn("Try again", kind="btn lg", style="justify-content:center")}</div>'
    elif state == "choose":
        lines = '<span class="t2">sam@example.com was deleted on '+DEL_DATE+'. Its data on Orbyn’s servers is gone and can’t be restored.</span><span class="t3" style="font-size:12.5px">A copy is still on '+dev+', and it’s the only one left. Export it first if you want to keep anything. Nothing else opens until you choose.</span>'
        acts = f'<div style="display:flex;flex-direction:column;gap:8px">{btn("Export what’s on "+dev, "download", kind="btn lg", style="justify-content:center")}{ghost("Remove it now", kind="ghost lg", style="justify-content:center;color:var(--red)")}</div>'
    else:
        lines = '<span class="t2" style="display:flex;gap:8px;align-items:center">'+ic("check2", style="color:var(--green)")+('Downloaded orbyn-planner-2026-11-07.json · 84 kB' if web else 'Exported to Downloads · orbyn-planner-2026-11-07.json · 84 kB')+'</span><span class="t3" style="font-size:12.5px">The copy on '+dev+' is still here until you remove it.</span>'
        acts = f'<div style="display:flex;flex-direction:column;gap:8px">{btn("Remove it now", kind="btn lg", style="justify-content:center")}{ghost("Export again", "download", kind="ghost lg", style="justify-content:center")}</div>'
    if busy:
        spw = '<i class="spin" style="width:13px;height:13px;border-color:rgba(255,255,255,.4);border-top-color:#fff"></i>'
        if busy == "export":
            prim = btn(spw + "Exporting…", kind="btn lg", style="justify-content:center;opacity:.8")
            sec = ghost("Remove it now", kind="ghost lg dis", style="justify-content:center")
        else:
            prim = btn(spw + "Removing…", kind="btn lg", style="justify-content:center;opacity:.8")
            sec = ghost("Export again", "download", kind="ghost lg dis", style="justify-content:center")
        acts = '<div style="display:flex;flex-direction:column;gap:8px">' + prim + sec + '</div>'
    card = f'''<div class="authcard" style="width:{'100%' if phone_ else '440px'};gap:12px"><b style="font-weight:500;font-size:18px;color:var(--t1)">This account was deleted</b>{lines}{acts}<span class="t4" style="font-size:12px">Removing it deletes {dev}{"’s" if not web else "’s"} copy for good.</span></div>'''
    if phone_:
        return card
    return win("", f'<div class="public">{card}</div>', app="Orbyn Planner", url="app.orbyn.dev" if web else None) if web else win("", f'<div class="public">{card}</div>', app="Orbyn Planner")

def deleted_removing(web=False, phone_=False):
    dev = "this browser" if web else "this Mac"
    card = f'''<div class="authcard" style="width:420px;gap:12px"><b style="font-weight:500;font-size:18px;color:var(--t1)">This account was deleted</b>
<span class="t2">sam@example.com was deleted on {DEL_DATE}. Its data can’t be restored.</span>
<span class="t3" style="font-size:12.5px;display:flex;gap:8px;align-items:center"><i class="spin"></i>Removing its copy from {dev}</span>
<div class="prog blue"><i style="width:55%"></i></div><span class="t4" style="font-size:12px">This takes a moment. Nothing else opens until it’s done.</span></div>'''
    return win("", f'<div class="public">{card}</div>', app="Orbyn Planner", url="app.orbyn.dev") if web else win("", f'<div class="public">{card}</div>', app="Orbyn Planner")

def deleted_checking():
    card = '<div class="authcard" role="status" style="width:420px;gap:12px;align-items:flex-start"><span class="t2" style="display:flex;gap:10px;align-items:center"><i class="spin" style="width:16px;height:16px;animation:none"></i><b style="font-weight:500;color:var(--t1)">Checking your account…</b></span><span class="t3" style="font-size:12.5px">This takes a moment.</span></div>'
    return win("", f'<div class="public">{card}</div>', app="Orbyn Planner", url="app.orbyn.dev")

def deleted_open(web=False, nothing=False, phone_=False):
    if nothing:
        sub = "This browser had no copy to remove."
        first = f"sam@example.com was deleted on {DEL_DATE}. Its data on Orbyn’s servers is gone and can’t be restored."
    else:
        sub = "Orbyn removed its copy from " + ("this browser" if web else "this Mac") + "."
        first = f"sam@example.com was deleted on {DEL_DATE}, after its 7 days ended. Its data can’t be restored."
    acts = f'<div style="display:flex;gap:8px;{"flex-direction:column;align-items:stretch" if phone_ else ""}">{btn("Create a new account", kind="btn lg" if phone_ else "btn", style="justify-content:center" if phone_ else "")}{ghost("Sign in with another account", kind="ghost lg" if phone_ else "ghost", style="justify-content:center" if phone_ else "")}</div>'
    card = f'''<div class="authcard" style="width:{'100%' if phone_ else '420px'};gap:12px"><b style="font-weight:500;font-size:18px;color:var(--t1)">This account was deleted</b>
<span class="t2">{first}</span>
<span class="t3" style="font-size:12.5px">{sub}</span>
{acts}</div>'''
    if phone_:
        return card
    return win("", f'<div class="public">{card}</div>', app="Orbyn Planner", url="app.orbyn.dev") if web else win("", f'<div class="public">{card}</div>', app="Orbyn Planner")

ph_del = phones(
  phone(None, None, f'<div style="padding:8px 0;display:flex;flex-direction:column;gap:8px;height:100%">' + srow("Export your data","Planner as open files",ic("right")) + srow("Delete account", "After 7 days", f'<span style="color:var(--red);font-size:13px">Delete…</span>') + f'<div class="scrim" style="position:absolute;inset:0;align-items:end;display:grid;padding:10px">{del_dialog("482 913", phone_=True).replace("width:100%","width:100%;max-height:690px;overflow:hidden")}</div></div>', back="Settings"),
  phone("Today", "7 November", f'<div class="banner warn" style="flex-direction:column;align-items:stretch;gap:8px">{amber_lab("Deletion scheduled")}<span>Your account will be deleted on {DEL_DATE}, in 7 days.</span>{btn("Cancel deletion", kind="btn lg", style="justify-content:center")}</div>' + "".join(f'<div class="row"><span class="time">{t}</span><span class="sw" style="background:var(--c1)"></span><span class="what">{w}</span><span></span></div>' for t,w in [("09:00","Team planning"),("13:00","Lunch with Maya")]), tabbar=[("home","Today",True),("check","Tasks",False),("cal","Calendar",False),("list","Lists",False),("gear","Settings",False)]),
  phone(None, None, f'<div style="display:flex;flex-direction:column;gap:12px;padding:30px 4px"><span class="mono t4" style="font-size:11px">account.orbyn.dev/cancel-deletion</span>{mail_page("success").replace("width:400px","width:100%")}{mail_page("error").replace("width:400px","width:100%")}</div>'),
)

DEL_GROUP = ("Delete account", [
 ("del-entry", "Delete account in Settings", "account.orbyn.dev › Overview and every app’s Settings › Account end with a Delete account… row in red text. It opens the same dialog everywhere, because deletion covers every Orbyn app.", acct_overview_with(DEL_ROW)),
 ("del-entry-planner", "Delete account in Planner settings", "In Orbyn Planner the row sits in Settings › Privacy, under Export your data, because that is where Planner keeps its data controls; export comes first. It opens the same dialog.", planner_settings(DEL_ROW)),
 ("del-dialog", "Confirm deletion", "Cancel has focus when the dialog opens. It names the date, lists what the app can count (Planner’s tasks, lists, projects and calendars), adds a general line for anything saved in other Orbyn apps without naming them, and offers export. It works only on a trusted device signed in within 10 minutes; with two-factor on it asks for the current code, or a recovery code. Delete account stays disabled until a full code is entered. Escape or Cancel closes with nothing changed.", acct_overview_with(DEL_ROW) .replace('</main>', f'<div class="scrim">{del_dialog("482 9")}</div></main>', 1)),
 ("del-dialog-ready", "Confirm deletion, code entered", "The red filled button enables once a full code is entered, with white on --danger-bg. A wrong code shows under the field and keeps the dialog open.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog("482 913")}</div></main>', 1)),
 ("del-dialog-recovery", "Confirm with a recovery code", "Use a recovery code swaps the field. Each code works once; the link swaps back.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog("K7QM2-XWH9Q", mode="recovery")}</div></main>', 1)),
 ("del-dialog-stale", "Sign-in too old", "If the last sign-in is more than 10 minutes old, the dialog asks to sign in again. Sign-in returns straight to this dialog with nothing lost.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog(mode="stale")}</div></main>', 1)),
 ("del-dialog-untrusted", "Not a trusted device", "On a device that isn’t trusted, deletion can’t start here. It names where it can: the app on a trusted device, or this browser once approved. Approve this browser opens this browser’s own keys-not-saved page, which shows the 6 digits while a trusted device approves it (pv-approve-dialog is that device’s side); when it is approved the person returns here. In the Planner a pending device never reaches Settings, so the button is only on the account site.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog(mode="untrusted")}</div></main>', 1)),
 ("del-scheduled", "Deletion scheduled", "Straight after confirming: the date, the email with the cancel link, what is paused, and Cancel deletion as the main action.", acct("Overview", f'<div class="public" style="background:var(--main)">{scheduled_card()}</div>')),
 ("del-banner", "Banner during the 7 days", "On every screen of every app: amber, because keeping the account needs the person to act. It counts days and offers Cancel deletion. It can’t be dismissed. The count is UTC calendar days from today to the deletion day, so on 7 November, with deletion on Saturday 14 November, it says “in 7 days”; the next day it says “in 6 days”.", planner_today_banner()),
 ("del-banner-tomorrow", "Banner the day before", "From the start of the last UTC calendar day before deletion, the banner says “tomorrow at 12:00 UTC” with the hours left (“in 23 hours”). It follows the UTC calendar, not a 24-hour count. Two or more days out it keeps the date and days (“on Saturday 14 November, in 2 days”).", planner_today_banner_tomorrow()),
 ("del-banner-today", "Banner on the last day", "Under 24 hours: it says “today at 12:00 UTC” with the time left in hours (“in 3 hours”, then “in under an hour”). It stays amber and keeps Cancel deletion for as long as the engine allows cancelling.", planner_today_banner_today()),
 ("del-row-grace", "Settings during the 7 days", "The Delete account row becomes the scheduled date with Cancel deletion as a primary button.", planner_settings(DEL_ROW_GRACE, grace_banner(7))),
 ("del-frozen", "Paused actions: protection", "A blocked action stays visible but disabled, with one line saying why and a tooltip naming the way out.", frozen),
 ("del-frozen-devices", "Paused actions: devices", "Paused: adding or removing a device, changing protection, turning two-factor on or off, and signing out everywhere. Signing out on this one device still works.", frozen_devices),
 ("del-cancelled", "Deletion cancelled in the app", "The banner goes, and a toast confirms with the 200ms toast motion.", planner_today_banner(True)),
 ("del-mail", "Cancel from the email link", "account.orbyn.dev/cancel-deletion, opened without signing in. Opening the link cancels nothing, because mail scanners open links: the page says the account is scheduled to be deleted, with no date because the link carries only a token, and shows a Cancel deletion button; nothing happens until it is pressed. Then: busy, cancelled, and one state for every link that can’t be used, because the engine answers a used, expired, voided or wrong token the same way and the page must not reveal anything about the account. Plus an error that keeps the deletion scheduled", mail_win(["ready","loading","success","invalid","error"])),
 ("del-choose", "The account was deleted: export or remove (Mac app)", "When an app first learns its account is gone, it doesn’t remove the local copy at once, because that copy is now the only one. It offers Export what’s on this Mac (primary) and Remove it now (red text). Nothing else in the app opens until the person chooses. Removing deletes the copy for good, so there is no further confirmation.", deleted_choice("choose")),
 ("del-exported", "After exporting (Mac app)", "The export is saved and named, the copy is still on the device, and Remove it now becomes the primary button. Export again stays available.", deleted_choice("exported")),
 ("del-dialog-wrong", "Wrong two-factor code", "The field turns red and says “That code isn’t right. Use the current code from your authenticator app.” The dialog stays open, the code stays in the field and Delete account stays enabled so it can be corrected.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog("482 913", err=True)}</div></main>', 1)),
 ("del-dialog-recovery-wrong", "Wrong recovery code", "The field says “That recovery code isn’t right, or it has been used already.” Recovery codes are 10 characters, shown as XXXXX-XXXXX.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog("K7QM2-XWH9Q", mode="recovery", err=True)}</div></main>', 1)),
 ("del-dialog-busy", "Deleting…", "After Delete account is pressed, the button shows a spinner and “Deleting…”. The field and Cancel are disabled until the answer arrives. With reduced motion the spinner is a still ring.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog("482 913", busy=True)}</div></main>', 1)),
 ("del-dialog-check-failed", "Couldn’t check two-factor", "When the app can’t tell whether two-factor is on, it can’t show the right form. The dialog says so, that nothing was deleted, and offers Try again. There is no Delete account button in this state.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog(mode="check-failed")}</div></main>', 1)),
 ("del-cancel-busy", "Cancelling… (banner and settings row)", "While Cancel deletion is in flight, its button shows a spinner and “Cancelling…” and is disabled, in the banner and in the Settings row.", acct_overview_with(DEL_ROW_GRACE_BUSY, grace_banner_days(6, "busy"))),
 ("del-cancel-error", "Couldn’t cancel deletion (banner and settings row)", "If cancelling fails (network or server), the banner stays amber because the deletion is still scheduled, adds a red line saying nothing changed, and the button becomes Try again. The Settings row says the same in red.", acct_overview_with(DEL_ROW_GRACE_ERR, grace_banner_days(6, "error"))),
 ("del-removing", "Removing this device’s copy (Mac app, after Remove it now)", "When an app first learns its account is gone, it shows the deletion and removes its local copy before anything else opens. Timing: after Remove it now the button disables at once; at 400 ms it shows the spinner and “Removing…”; at 800 ms, if the removal is still running, this screen replaces the buttons (this frame); a removal that finishes sooner goes straight to the final screen and never shows this screen. It follows the same 400 ms rule as the other loading states.", deleted_removing()),
 ("del-final", "Opening an app after deletion (Mac app)", "The app says the account was deleted and when, that this device’s copy was removed, and offers a new account or another sign-in.", deleted_open()),
 ("del-choose-web", "The account was deleted: export or remove (web)", "The same screen in the web planner. Device words follow the surface: the native app says “this Mac” (or “this phone”), the web says “this browser”. If the status check can’t be reached, nothing is shown: it is treated as an ordinary signed-out state and checked again on the next 401.", deleted_choice("choose", web=True)),
 ("del-exported-web", "After exporting (web)", "A browser can’t know where a download went, so the line names the file and its size only: “Downloaded orbyn-planner-2026-11-07.json · 84 kB”. The export is a JSON file named orbyn-planner-<date>.json. The Mac app’s line is “Exported to Downloads · orbyn-planner-2026-11-07.json · 84 kB”.", deleted_choice("exported", web=True)),
 ("del-export-failed", "Export failed (web)", "If the export fails, nothing is removed. The line says so and that the copy on this browser is the only one left. Try again is primary; Remove it anyway is red text.", deleted_choice("choose", web=True, fail="export")),
 ("del-remove-failed", "Remove failed (web)", "If removing the copy fails, for example because storage refuses the delete, the line says so and points to clearing this site’s data in the browser settings. Try again is the one action.", deleted_choice("choose", web=True, fail="remove")),
 ("del-exporting-web", "Exporting… (web)", "While the export runs, Export shows a spinner and “Exporting…” and Remove it now is disabled. It is the choose screen, not a new page. With reduced motion the spinner is a still ring.", deleted_choice("choose", web=True, busy="export")),
 ("del-removing-busy-web", "Removing… on the button (web)", "After exporting, pressing Remove it now turns the button into a spinner and “Removing…” and disables Export again. This is the button, on the exported screen; del-removing-web is the separate screen that appears once the removal is under way. With reduced motion the spinner is a still ring. Timing: after Remove it now the button disables at once; at 400 ms it shows the spinner and “Removing…” (this frame); at 800 ms, if the removal is still running, the removing screen replaces the buttons; a removal that finishes sooner goes straight to the final screen and never shows that screen. It follows the same 400 ms rule as the other loading states.", deleted_choice("exported", web=True, busy="remove")),
 ("del-exporting", "Exporting… (Mac app)", "The same busy state in the Mac app, with “this Mac”. Export shows a spinner and “Exporting…” and Remove it now is disabled. With reduced motion the spinner is a still ring.", deleted_choice("choose", busy="export")),
 ("del-removing-busy", "Removing… on the button (Mac app)", "The same busy state in the Mac app, on the exported screen. del-removing is the separate screen that follows. With reduced motion the spinner is a still ring. Timing: after Remove it now the button disables at once; at 400 ms it shows the spinner and “Removing…” (this frame); at 800 ms, if the removal is still running, the removing screen replaces the buttons; a removal that finishes sooner goes straight to the final screen and never shows that screen. It follows the same 400 ms rule as the other loading states.", deleted_choice("exported", busy="remove")),
 ("del-checking-web", "Checking your account… (web)", "When a session ends with a 401 the app checks whether the account was deleted, which takes a request. The landing is held blank for 400 ms so nothing flashes. If the check has not returned by then, this neutral card with a still spinner replaces the blank, with no buttons. When the check returns, the right screen appears: the signed-out landing, or del-choose-web.", deleted_checking()),
 ("del-removing-web", "Removing this browser’s copy (web)", "Same as the Mac app, with “this browser”. This is the screen shown while the removal runs; the busy button before it is del-removing-busy-web. Timing: after Remove it now the button disables at once; at 400 ms it shows the spinner and “Removing…”; at 800 ms, if the removal is still running, this screen replaces the buttons (this frame); a removal that finishes sooner goes straight to the final screen and never shows this screen. It follows the same 400 ms rule as the other loading states.", deleted_removing(web=True)),
 ("del-final-web", "Opening the web app after deletion", "The deletion date is the UTC date, the same as the banner. Create a new account goes to the normal sign-up screen and Sign in with another account to the normal sign-in screen.", deleted_open(web=True)),
 ("del-final-nothing", "Nothing to remove (web)", "If the browser held the account in memory only, there is nothing to export or remove, so the flow goes straight to this screen and says so. The choose and removing screens are skipped.", deleted_open(web=True, nothing=True)),
 ("del-removal-phone", "The deleted-account flow on a phone", "The responsive single-column form of the same screens: choose, exported and final, with full-width buttons stacked. The failure and nothing-to-remove variants take the same layout.", phones(phone(None, None, '<div style="padding:12px 4px;display:flex;flex-direction:column">'+deleted_choice("choose", web=True, phone_=True)+'</div>'), phone(None, None, '<div style="padding:12px 4px;display:flex;flex-direction:column">'+deleted_choice("exported", web=True, phone_=True)+'</div>'), phone(None, None, '<div style="padding:12px 4px;display:flex;flex-direction:column">'+deleted_open(web=True, phone_=True)+'</div>'))),
 ("del-phone", "Delete account on a phone", "The responsive form of the desktop frames, not a separate design: the dialog becomes a bottom sheet with stacked buttons and Cancel focused, the grace banner stacks its button under the text, and the email-link page fills the width. Every state above (wrong code, Deleting…, check failed, Cancelling…, couldn’t cancel) takes the same copy and the same stacking.", ph_del),
])

# ---------- Protection confirmation and sign-up verification (inserted into account.py) ----------
def pcard(state):
    rows = {
     "verified": (status("Verified","ok"), "Standard protection", "Confirmed by your devices. Last change 3 Nov.<br><span class=\"t3\">Right now only your trusted devices hold your keys, and Orbyn holds no copy of them. Standard’s recovery copy and account recovery are Planned, and so is Advanced protection.</span>", ""),
     "provisional": (status("Confirming","info"), "Standard protection", "Confirmed on this browser. Your other devices confirm it the next time they open.", ""),
     "rollback": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The server showed an older setting than this device has already confirmed. This device keeps the setting it last confirmed until a trusted device confirms it again.", f'<span class="t2" style="font-size:12.5px;display:flex;gap:7px;align-items:center">{ic("laptop")}Open Orbyn on a trusted device to fix this.</span>{ghost("Details", kind="ghost sm")}'),
     "fork": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The server showed two different settings. This device keeps the setting it last confirmed until a trusted device confirms it again.", f'<span class="t2" style="font-size:12.5px;display:flex;gap:7px;align-items:center">{ic("laptop")}Open Orbyn on a trusted device to fix this.</span>{ghost("Details", kind="ghost sm")}'),
     "badsig": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The latest change has a signature that doesn’t check out. This device keeps the setting it last confirmed.", f'<span class="t2" style="font-size:12.5px;display:flex;gap:7px;align-items:center">{ic("laptop")}Open Orbyn on a trusted device to fix this.</span>{ghost("Details", kind="ghost sm")}'),
     "gap": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "Some changes are missing between the setting this device confirmed and the newest one. This device keeps the setting it last confirmed.", f'<span class="t2" style="font-size:12.5px;display:flex;gap:7px;align-items:center">{ic("laptop")}Open Orbyn on a trusted device to fix this.</span>{ghost("Details", kind="ghost sm")}'),
     "invalid": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "One of the changes isn’t in a form this device can read. This device keeps the setting it last confirmed.", f'<span class="t2" style="font-size:12.5px;display:flex;gap:7px;align-items:center">{ic("laptop")}Open Orbyn on a trusted device to fix this.</span>{ghost("Details", kind="ghost sm")}'),
     "nodate": (status("Can’t confirm","err"), "Standard protection, last confirmed on this browser", "The server showed an older setting than this browser has already confirmed. This browser keeps the setting it last confirmed until a trusted device confirms it again.", f'<span class="t2" style="font-size:12.5px;display:flex;gap:7px;align-items:center">{ic("laptop")}Open Orbyn on a trusted device to fix this.</span>{ghost("Details", kind="ghost sm")}'),
     "unset": (status("Not set","neutral"), "Choose your protection level", "No device has set a protection level for this account yet. Until one does, your data uses Standard protection.", f'{btn("Choose", kind="btn sm")}'),
     "unlisted": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The latest change is signed by a device this account doesn’t list. This browser keeps the setting it last confirmed.", f'{btn("Review devices", kind="btn sm")}{ghost("Details", kind="ghost sm")}'),
     "unknown": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The latest change is signed by a device this Mac doesn’t know. This device keeps the setting it last confirmed.", f'{btn("Review devices", kind="btn sm")}{ghost("Details", kind="ghost sm")}'),
    }[state]
    st, title, body, acts = rows
    adv = f'<div class="srow"><div class="lab2"><b>Advanced protection</b><small>Only your devices hold the keys.</small></div>{status("Planned","planned")}</div>'
    red = ' style="box-shadow:inset 0 0 0 1px var(--red-bg)"' if state in ("rollback","fork","unknown","badsig","gap","invalid","nodate") else ""
    return f'''<div class="card"{red} style="gap:8px;background:var(--main);box-shadow:0 0 0 1px var(--line)"><div style="display:flex;gap:10px;align-items:center">{ic("shield")}<b style="font-weight:500;color:var(--t1)">{title}</b><span style="margin-left:auto">{st}</span></div><span class="t2" style="font-size:12.5px">{body}</span>{f'<div style="display:flex;gap:6px">{acts}</div>' if acts else ""}</div>{adv}'''

def prot_page(state, extra=""):
    return acct("Protection", ph("Data protection", "Applies to every Orbyn app") + f'<div class="pad" style="max-width:760px">{extra}{pcard(state)}</div>')

def bspin(sz=12):
    return f'<i class="spin bl" style="width:{sz}px;height:{sz}px"></i>'

def pcard_loading():
    return f'''<div class="card" role="status" aria-busy="true" style="gap:10px;background:var(--main);box-shadow:0 0 0 1px var(--line)"><div style="display:flex;gap:10px;align-items:center">{ic("shield")}<b style="font-weight:500;color:var(--t1)">Protection</b></div><span class="t3" style="font-size:12.5px;display:flex;gap:8px;align-items:center">{bspin()}Checking protection…</span><span class="skel" style="width:86%"></span><span class="skel" style="width:58%"></span></div>'''

def pcard_error():
    return f'''<div class="card" role="alert" style="gap:8px;background:var(--main);box-shadow:0 0 0 1px var(--line),inset 0 0 0 1px var(--red-bg)"><div style="display:flex;gap:10px;align-items:center">{ic("alert", style="color:var(--red)")}<b style="font-weight:500;color:var(--t1)">Couldn’t check protection</b></div><span class="t2" style="font-size:12.5px">Orbyn didn’t answer. This device keeps the setting it last confirmed.</span><div style="display:flex;gap:6px">{btn("Try again", kind="btn sm")}</div></div>'''

def prot_page_raw(inner):
    return acct("Protection", ph("Data protection", "Applies to every Orbyn app") + f'<div class="pad" style="max-width:760px">{inner}</div>')


def scard(title, text, st, acts="", extra="", icon="shield"):
    return f'''<div class="card" style="gap:8px;background:var(--main);box-shadow:0 0 0 1px var(--line)"><div style="display:flex;gap:10px;align-items:center">{ic(icon)}<b style="font-weight:500;color:var(--t1)">{title}</b><span style="margin-left:auto">{st}</span></div><span class="t2" style="font-size:12.5px;line-height:1.55">{text}</span>{extra}<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">{acts}</div></div>'''

STD_TEXT = "A trusted device will give Orbyn an encrypted recovery copy of your keys. Orbyn will be able to read your data for server features. Account recovery is Planned. You can switch to Advanced any time; that deletes the copy."
STD_TEXT2 = "A trusted device will give Orbyn an encrypted copy of your keys, so you can get back in if you lose every device. Orbyn will be able to read your data for recovery and server features. You can switch to Advanced any time; that deletes the copy."
STD_TODAY = "Standard adds a recovery copy of your keys that Orbyn holds. It is Planned, and so is account recovery; until they ship, only your trusted devices hold the keys."

def std_planned_card():
    return scard("Standard protection", STD_TODAY, status("Planned","planned"), btn("Turn on Standard", kind="btn dis") + '<span class="t3" style="font-size:12.5px">Not available yet.</span>')

def std_offer(state="offer"):
    if state == "done":
        return f'''<div class="srow"><div class="lab2"><b>{ic("check2", style="color:var(--green)")} Standard protection is on</b><small>Orbyn now holds an encrypted recovery copy of your keys.</small></div>{status("On","ok")}</div>'''
    sp = bspin(13)
    acts = {
     "offer": btn("Turn on Standard") + ghost("Not now"),
     "untrusted": '<span class="t3" style="font-size:12.5px">Open Orbyn on a trusted device to turn this on.</span>',
     "busy": btn(sp + "Turning on…", kind="btn dis") + ghost("Not now", kind="ghost dis"),
     "failed": btn("Try again") + ghost("Not now"),
    }[state]
    extra = ""
    if state == "busy":
        extra = f'<span class="t3" style="font-size:12.5px;display:flex;gap:8px;align-items:center">{sp}Wrapping your keys on this device.</span>'
    text = STD_TEXT
    title = "Turn on Standard protection?"
    if state == "failed":
        extra = '<small class="err" role="alert" style="color:var(--red);font-size:12.5px">Couldn’t turn on Standard. Nothing changed. Your keys are still only on your devices.</small>'
    return scard(title, text, status("After slice 8","neutral",False), acts, extra)

def adv_confirm_dialog(new=False):
    if new:
        body = "Only your trusted devices will hold the keys. Orbyn never held a copy of your keys and will not keep one. If you lose every device and your recovery key and contacts, nobody can restore your data, Orbyn included."
    else:
        body = "Orbyn deletes its copy of your keys at once, and only your trusted devices will hold them. Server backups made before the switch may keep a copy until the keys are rotated, which is Planned. An account that starts on Advanced never had one. If you lose every device and your recovery key and contacts, nobody can restore your data, Orbyn included."
    return f'''<div class="dlg" role="alertdialog" aria-labelledby="adt" style="width:500px;gap:12px"><h4 id="adt">Turn on Advanced protection?</h4><p>{body}</p><div class="acts">{ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px")}{btn("Turn on Advanced protection")}</div></div>'''

def busy_btn(idle, busy, on, kind="btn lg"):
    sp = '<i class="spin" style="border-color:color-mix(in srgb,currentColor 30%,transparent);border-top-color:currentColor"></i>'
    ghosts = f'<span style="grid-area:1/1;visibility:hidden;display:inline-flex;gap:6px;align-items:center;white-space:nowrap">{sp}{busy}</span><span style="grid-area:1/1;visibility:hidden;white-space:nowrap">{idle}</span>'
    face = f'<span style="grid-area:1/1;display:inline-flex;gap:6px;align-items:center;justify-content:center;white-space:nowrap">{sp if on else ""}{busy if on else idle}</span>'
    dis = ' dis" aria-disabled="true" aria-busy="true' if on else ""
    return f'<span class="{kind}{dis}" style="justify-content:center"><span style="display:inline-grid;justify-items:center">{ghosts}{face}</span></span>'

def busy_sheet():
    pairs = [("Verify", "Checking…", "Verify", "btn lg"), ("Confirm", "Confirming…", "Confirm", "btn"), ("Try saving again", "Saving…", "Try saving again", "btn lg")]
    rows = "".join(f'<div class="cmp"><span class="spec">{n}</span><div style="display:flex;gap:28px;align-items:center;flex-wrap:wrap"><div style="display:flex;flex-direction:column;gap:6px;align-items:flex-start"><span class="t4" style="font-size:11.5px">Idle</span>{busy_btn(i, b, False, k)}</div><div style="display:flex;flex-direction:column;gap:6px;align-items:flex-start"><span class="t4" style="font-size:11.5px">Busy</span>{busy_btn(i, b, True, k)}</div></div></div>' for i, b, n, k in pairs)
    return bare(f'<div class="sgrid" style="grid-template-columns:minmax(0,1fr)">{rows}</div>')

def prot_states():
    cards = "".join(f'<div class="cmp"><span class="spec">{s}</span>{pcard(s)}</div>' for s in ["verified","provisional","rollback","fork","unknown","unlisted","badsig","gap","invalid","unset","nodate"])
    return bare(f'<div class="sgrid" style="grid-template-columns:repeat(2,minmax(0,1fr))">{cards}</div>')

def confirm_dialog(conflict=False, failed=False, unset=False):
    top = (f'<div class="banner info" style="font-size:12.5px">{ic("refresh", style="color:var(--blue)")}Protection was just changed on another device, so this shows the current setting. Check it and confirm again.</div>' if conflict else "")
    bold = '<b style="color:var(--t1);font-weight:500">Standard protection</b>'
    if unset:
        text = f"No device has set a protection level for this account yet. Confirming sets {bold}."
        row, label = "", "Set Standard protection"
    else:
        text = f"Your account uses {bold}: data is encrypted on your devices, and only your trusted devices hold the keys; Standard’s recovery copy is Planned. Confirming lets this Mac check every later change."
        row, label = kv("Set on", "A device in your list · 3 Nov" if not conflict else "Another device · just now"), "Confirm"
    err = '<small class="err" role="alert" style="color:var(--red);font-size:12px;text-align:right">Couldn’t confirm. Check your connection and try again.</small>' if failed else ""
    return f'''<div class="dlg" role="dialog" style="width:440px;gap:12px"><h4>Confirm your protection level</h4>{top}
<p>{text}</p>
{row}
<div class="acts">{ghost("Not now")}{btn(label)}</div>{err}</div>'''

def details_dialog():
    rows = "".join(kv(k, v) for k, v in [("Reason", "The server showed an older setting"), ("Other reasons", "Signed by a device this account doesn’t list · Signed by a device this browser doesn’t know"), ("Newest setting on the server", "Standard · change 12"), ("Signed by", "A device in your list · 3 Nov 10:02"), ("Last confirmed on this browser", "Standard · change 14 · 5 Nov")])
    return f'''<div class="dlg" role="dialog" style="width:460px;gap:10px"><h4>Protection details</h4><p>For you or Orbyn support. Nothing here is secret.</p><div style="display:flex;flex-direction:column">{rows}</div><div class="acts">{ghost("Copy details", "copy")}{btn("Done")}</div></div>'''

def details_unlisted():
    rows = "".join(kv(k, v) for k, v in [("Reason", "Signed by a device this account doesn’t list"), ("Newest setting on the server", "Standard · change 15"), ("Signed by", "A device this account doesn’t list · 6 Nov 22:14"), ("Last confirmed on this browser", "Standard · change 14 · 5 Nov")])
    return f'''<div class="dlg" role="dialog" style="width:460px;gap:10px"><h4>Protection details</h4><p>For you or Orbyn support. Nothing here is secret.</p><div style="display:flex;flex-direction:column">{rows}</div><p class="t3" style="font-size:12.5px">The device has no name because this account doesn’t list it. If you don’t recognise it, review your devices.</p><div class="acts">{ghost("Copy details", "copy")}{btn("Review devices")}</div></div>'''

def notif_list():
    rows = [("shield", "Protection was changed to Standard on another device", "Opens Data protection in your account", "09:41", True),
            ("bell", "Reminder: Send the launch brief to Priya", "Due 12:00", "09:00", False),
            ("users", "Maya shared “Weekend trip” with you", "List", "Yesterday", False)]
    body = "".join(f'<div class="row" style="grid-template-columns:28px minmax(0,1fr) auto 10px"><span>{ic(i)}</span><span class="what" style="white-space:normal"><span style="color:var(--t1)">{t}</span><br><small class="t3">{d}</small></span><span class="meta">{w}</span><span>{"<span class=dot style=background:var(--blue-solid)></span>" if u else ""}</span></div>' for i,t,d,w,u in rows)
    return win("Notifications", ph("Notifications", "1 unread", ghost("Mark all as read", "check2")) + f'<div class="pad">{body}</div>', app="Orbyn Planner", sidebar=_p_side("Notifications"))

notice = acct("Protection", f'<div class="pad" style="max-width:760px;padding-top:24px"><div class="banner" role="status">{ic("shield")}<span>Protection was changed to Standard on another device · today 09:41</span><div class="end">{ghost("Review", kind="ghost sm")}{ghost("Dismiss", kind="ghost sm")}</div></div>{pcard("verified")}</div>')

def code_boxes(v="", err=False):
    cells = "".join(f'<span class="cbox{" err" if err else ""}{" on" if i==len(v) and not err else ""}">{v[i] if i < len(v) else ""}</span>' for i in range(6))
    return f'<div class="cboxes" role="group" aria-label="6-digit code">{cells}</div>'

def su_step(n):
    names = ["Invite code", "Email and password", "Check your email", "Protection"]
    bars = "".join(f'<i style="height:3px;width:22px;border-radius:2px;display:inline-block;background:{"var(--t1)" if k < n else "var(--line2)"}"></i>' for k in range(4))
    return f'<div style="display:flex;flex-direction:column;gap:6px"><span style="display:flex;gap:4px">{bars}</span><span class="t3" style="font-size:12px">Step {n} of 4 · {names[n-1]}</span></div>'

def check_email(state):
    v, extra, resend = {
     "empty": ("", "", '<span class="t3" style="font-size:12.5px">Send a new code in 0:42</span>'),
     "typing": ("4829", "", '<span class="t3" style="font-size:12.5px">Send a new code in 0:31</span>'),
     "wrong": ("482913", '<small class="err" style="color:var(--red);font-size:12px">That code isn’t right. Use the code in the newest email.</small>', '<span class="link" style="font-size:12.5px">Send a new code</span>'),
     "resend": ("", f'<div class="banner warn" style="font-size:12.5px">{ic("clock", style="color:var(--amber-text)")}You’ve asked for several codes. Try again later, or check your spam folder.</div>', '<span class="t4" style="font-size:12.5px">Send a new code · not available right now</span>'),
    }[state]
    return f'''<div class="authcard" style="width:400px;gap:12px">{su_step(3)}<b style="font-weight:500;font-size:18px;color:var(--t1)">Check your email</b>
<span class="t2">We sent a 6-digit code to sam@example.com. It works for 30 minutes.</span>
{code_boxes(v, state=="wrong")}{extra}
{btn("Verify", kind="btn lg" + ("" if len(v)==6 and state!="wrong" else " dis"), style="justify-content:center")}
{resend}<span class="t4" style="font-size:12px">Wrong address? <span class="link">Change email</span></span></div>'''

def signup_win(states):
    cards = "".join(f'<div style="display:flex;flex-direction:column;gap:6px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{check_email(s)}</div>' for s in states)
    return win("", f'<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:18px;align-content:center">{cards}</div>', url="account.orbyn.dev/sign-up", style="height:1260px")

def keys_fail_card(again=False):
    if again:
        first = btn("Approve another device from this tab", "laptop", kind="btn lg", style="justify-content:center")
        second = ghost("Try saving again", kind="ghost lg", style="justify-content:center")
        err = '<small class="err" role="alert" style="color:var(--red);font-size:12px">Still couldn’t save. This browser may not allow it. Approve another device from this tab instead.</small>'
    else:
        first = btn("Try saving again", kind="btn lg", style="justify-content:center")
        second = ghost("Approve another device from this tab", "laptop", kind="ghost lg", style="justify-content:center")
        err = ""
    return f'''<div class="authcard" style="width:440px;gap:12px">{ic("alert", sm=False, style="width:22px;height:22px;color:var(--red)")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Your account is ready, but this browser couldn’t save its keys</b>
<span class="t2">Your keys exist only in this tab right now. Keep it open until they’re saved.</span>
<span class="t3" style="font-size:12.5px">This usually happens in a private window, or when the browser blocks or is out of site storage.</span>
<div style="display:flex;flex-direction:column;gap:8px">{first}{second}</div>{err}
<span class="t4" style="font-size:12px">Approving a device you already use gives it the keys while this tab is still open. It uses the same matching digits as Add a device.</span></div>'''

def keys_win(card, scrim=""):
    return win("", f'<div class="public">{card}</div>{scrim}', url="account.orbyn.dev/sign-up")

no_memory = win("", f'''<div class="public"><div class="authcard" style="width:440px;gap:12px">{ic("alert", sm=False, style="width:22px;height:22px;color:var(--red)")}<b style="font-weight:500;font-size:18px;color:var(--t1)">This browser can’t create an Orbyn account</b>
<span class="t2">Orbyn has to keep your encryption keys, and this browser won’t store them or hold them in memory. Nothing was created.</span>
<span class="t3" style="font-size:12.5px">This often means WebAssembly is turned off or blocked. Try another browser, or turn off any setting that blocks it.</span>
<div style="display:flex;flex-direction:column;gap:8px">{btn("See the Orbyn apps", kind="btn lg", style="justify-content:center")}<span class="t4" style="font-size:12px;text-align:center">The apps aren’t out yet. This page lists what’s being built.</span>{ghost("Copy this page’s address", "copy", kind="ghost lg", style="justify-content:center")}</div>
<span class="t4" style="font-size:12px">Your email wasn’t verified or saved, so you can start again in another browser.</span></div></div>''', url="account.orbyn.dev/sign-up")

def choose_dialog():
    devs = [("iPhone 16","Phone","Waiting 1 minute", True), ("MacBook Pro","Computer","Waiting 4 minutes", False), ("Chrome on Windows","Browser","Waiting 9 minutes", False)]
    rows = "".join(f'<div class="choice{" on" if on else ""}" style="align-items:center"><span class="radio{" on" if on else ""}"></span><div style="flex:1"><b>{n}</b><small>{k} · {w}</small></div></div>' for n,k,w,on in devs)
    return f'''<div class="scrim"><div class="dlg" role="dialog" style="width:440px;gap:12px"><h4>Which device is it?</h4><p>More than one device is waiting. Choose the one you’re holding.</p><div style="display:flex;flex-direction:column;gap:8px">{rows}</div><div class="acts">{ghost("Cancel")}{btn("Continue")}</div></div></div>'''
keys_choose = keys_win(keys_fail_card(), choose_dialog())



keys_fail = keys_win(keys_fail_card())
keys_fail_again = keys_win(keys_fail_card(True))

approve_dlg = f'''<div class="scrim"><div class="dlg" role="dialog" style="width:440px;gap:14px"><h4>Approve another device</h4>
<ol style="margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:14px">
<li style="display:flex;gap:12px;align-items:flex-start"><span class="mono t3" style="font-size:12px;width:16px;padding-top:2px">1</span><span class="t2">Open Orbyn on your other device.</span></li>
<li style="display:flex;gap:12px;align-items:flex-start"><span class="mono t3" style="font-size:12px;width:16px;padding-top:2px">2</span><div style="display:flex;flex-direction:column;gap:8px;flex:1"><span class="t2">Check the 6 digits match.</span><span class="card" style="align-items:center;padding:12px"><span class="mono" style="font-size:24px;letter-spacing:.2em;color:var(--t1)">482 913</span></span></div></li>
<li style="display:flex;gap:12px;align-items:flex-start"><span class="mono t3" style="font-size:12px;width:16px;padding-top:2px">3</span><div style="display:flex;flex-direction:column;gap:8px;flex:1"><span class="t2">Compare the key fingerprint.</span><span class="mono" style="font-size:13px;letter-spacing:.06em;color:var(--t1)">7F3A 91C2 4D0E B8A6</span></div></li></ol>
<span class="t3" style="font-size:12.5px">Only continue if both match exactly. If they don’t, press Cancel: someone else may be trying to add a device.</span><div class="acts">{ghost("Cancel")}{btn("They match")}</div></div></div>'''
keys_approve = keys_win(keys_fail_card(), approve_dlg)
_after = approve_dlg.replace('Only continue if both match exactly. If they don’t, press Cancel: someone else may be trying to add a device.', f'<span style="display:flex;gap:8px;align-items:center">{ic("check2", style="color:var(--green)")}You said the digits and fingerprint match.</span>').replace('<div class="acts">{ghost("Cancel")}{btn("They match")}</div>'.replace('{ghost("Cancel")}',ghost("Cancel")).replace('{btn("They match")}',btn("They match")), '<div style="display:flex;align-items:center;gap:8px"><span class="t3" role="status" style="display:flex;gap:8px;align-items:center;font-size:12.5px">'+bspin()+'Waiting for your other device to finish…</span><span style="margin-left:auto">'+ghost("Cancel")+'</span></div>')
keys_approve_after = keys_win(keys_fail_card(), _after)
keys_approve_timeout = keys_win(keys_fail_card(), approve_dlg.replace('Only continue if both match exactly. If they don’t, press Cancel: someone else may be trying to add a device.', f'<span style="display:flex;gap:8px;align-items:center;color:var(--red)">{ic("alert")}Your other device didn’t answer in 10 minutes. Nothing was shared.</span>').replace(ghost("They match") if False else btn("They match"), btn("Start again")))

keys_approve_cancelled = keys_win(keys_fail_card(), approve_dlg.replace('Only continue if both match exactly. If they don’t, press Cancel: someone else may be trying to add a device.', f'<span style="display:flex;gap:8px;align-items:center;color:var(--red)">{ic("alert")}Your other device cancelled. Nothing was shared.</span>').replace(btn("They match"), btn("Start again")))
keys_approve_mismatch = keys_win(keys_fail_card(), approve_dlg.replace('Only continue if both match exactly. If they don’t, press Cancel: someone else may be trying to add a device.', f'<span style="display:flex;gap:8px;align-items:center;color:var(--red)">{ic("alert")}The digits didn’t match, so nothing was shared. If you didn’t start this, someone else may be trying to add a device.</span>').replace(btn("They match"), btn("Start again")))

keys_approve_failed = keys_win(keys_fail_card(), approve_dlg.replace('Only continue if both match exactly. If they don’t, press Cancel: someone else may be trying to add a device.', f'<span style="display:flex;gap:8px;align-items:center;color:var(--red)">{ic("alert")}Couldn’t finish approving. Check your connection. Nothing was shared.</span>').replace(btn("They match"), btn("Start again")))

keys_moved = keys_win(f'''<div class="authcard" style="width:440px;gap:12px">{ic("check2", sm=False, style="width:22px;height:22px;color:var(--green)")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Your keys are on iPhone 16 now.</b>
<span class="t2">This browser still can’t keep them, so you’ll sign in again here next time.</span>
<div style="display:flex;flex-direction:column;gap:8px">{btn("Continue", kind="btn lg", style="justify-content:center")}{ghost("Sign out of this browser", kind="ghost lg", style="justify-content:center")}</div></div>''')

codes_note = bare(f'''<div style="display:flex;gap:28px;flex-wrap:wrap;align-items:flex-start"><div class="authcard" style="width:400px;gap:10px"><b style="font-weight:500;color:var(--t1)">Recovery codes</b><div class="card mono" style="font-size:12.5px;display:grid;grid-template-columns:1fr 1fr;gap:6px;color:var(--t1)"><span>K7QM2-XWH9Q</span><span>9QXAL-C2D4T</span><span>PV8RN-E3ZB3</span><span>J6MWF-H2KY7</span><span>DQS8R-NU3GL</span><span>C5T7B-X9A4E</span></div><div style="display:flex;gap:6px">{ghost("Copy","copy")}{ghost("Download","download")}</div>
<div class="toast static" role="status">{ic("check2")}<span>Copied. Paste them somewhere safe, then copy something else so they don’t stay on your clipboard.</span></div></div>
<div class="cmp" style="max-width:360px"><h5>Wording</h5><span class="t2" style="font-size:12.5px">Replaces “Copied codes stay on your clipboard…”. It says what happened, what to do next, and why, in one line. Shown as a toast for 8 seconds; it doesn’t clear the clipboard for them.</span></div></div>''')

ph_prot = phones(
  phone("Protection", None, pcard("rollback"), back="Settings"),
  phone(None, None, f'<div style="padding:20px 4px">{check_email("typing").replace("width:400px","width:100%")}</div>'),
)

PROT_CSS = """
.cboxes{display:flex;gap:8px}
.cbox{width:44px;height:52px;border-radius:10px;border:1px solid var(--line2);display:grid;place-items:center;font-family:var(--mono);font-size:20px;color:var(--t1);background:var(--main)}
.cbox.on{border-color:var(--t2);box-shadow:0 0 0 3px var(--sel)}
.cbox.err{border-color:var(--red)}
.spin.bl{border-top-color:var(--blue)}
"""

PROT_GROUP = ("Protection and verification", [
 ("pv-standard-planned", "Standard protection, Planned (today)", "Today’s state for an account whose keys live only on its trusted devices. Standard’s recovery copy and account recovery are Planned, because the key service that holds the recovery copy (key-service slices 5 and 8) is not built. The button is disabled and says so. Nothing here says Orbyn keeps a copy.", prot_page_raw(std_planned_card())),
 ("pv-standard-offer", "Turn on Standard protection? (After slice 8; not built)", "Planned. Shown only on a trusted device and only for accounts made before slice 8 (device-held keys): a neutral card at the top of Account › Protection, and the same offer as a row in Orbyn Planner Settings › Privacy › Data protection. Not now hides the card until the next sign-in. This is the stage 1 text (after slice 8; recovery still Planned). After account recovery ships (stage 2) the body reads: “A trusted device will give Orbyn an encrypted copy of your keys, so you can get back in if you lose every device. Orbyn will be able to read your data for recovery and server features. You can switch to Advanced any time; that deletes the copy.” Nothing here promises getting back in until stage 2.", prot_page_raw(std_offer("offer"))),
 ("pv-standard-offer-planner", "Standard offer in Planner Settings (After slice 8; not built)", "Planned. The same offer as a row under Settings › Privacy › Data protection in Orbyn Planner, on a trusted device.", planner_settings(srow("Turn on Standard protection?", "A trusted device gives Orbyn an encrypted recovery copy of your keys. Orbyn can then read your data for server features. Account recovery is Planned.", btn("Turn on Standard", kind="btn sm") + ghost("Not now", kind="ghost sm")))),
 ("pv-standard-offer-untrusted", "Standard offer on a device that isn’t trusted (After slice 8; not built)", "Planned. On a device that is not trusted the card has no button; it says to open Orbyn on a trusted device.", prot_page_raw(std_offer("untrusted"))),
 ("pv-standard-offer-busy", "Turning on Standard… (After slice 8; not built)", "Planned. The button shows a spinner and “Turning on…”, Not now is disabled, and a line says what is happening. With reduced motion the spinner is a still ring.", prot_page_raw(std_offer("busy"))),
 ("pv-standard-offer-done", "Standard protection is on (After slice 8; not built)", "Planned. The card becomes a status row with the green check: “Standard protection is on. Orbyn now holds an encrypted recovery copy of your keys.” (Stage 1; no recovery promise.)", prot_page_raw(std_offer("done"))),
 ("pv-standard-offer-failed", "Couldn’t turn on Standard (After slice 8; not built)", "Planned. Red text says nothing changed and the keys are still only on the person’s devices. Try again reruns it.", prot_page_raw(std_offer("failed"))),
 ("pv-advanced-confirm", "Turn on Advanced protection? Switching from Standard", "The confirm step of the Advanced flow when the account had a server copy of its keys. It states the backup limit plainly: Orbyn deletes its copy at once, but backups made before the switch may keep a copy until the keys are rotated, which is Planned. Planned, not built: recovery keys and recovery contacts come with Advanced protection and account recovery, which are Planned. Build this screen only when they exist (data-gated).", prot_page_raw(std_planned_card()).replace('</main>', f'<div class="scrim">{adv_confirm_dialog()}</div></main>', 1)),
 ("pv-advanced-confirm-new", "Turn on Advanced protection? Account never had a server copy", "For an account that starts on Advanced, or whose keys only ever lived on its devices: the same dialog without the backup sentence, because there is no copy to delete. Planned, not built: recovery keys and recovery contacts come with Advanced protection and account recovery, which are Planned. Build this screen only when they exist (data-gated).", prot_page_raw(std_planned_card()).replace('</main>', f'<div class="scrim">{adv_confirm_dialog(True)}</div></main>', 1)),
 ("pv-card", "Protection card, every state", "Account › Protection. Verified says plainly that right now only your trusted devices hold the keys and Orbyn holds no copy; Standard’s recovery copy, account recovery and Advanced protection are Planned. Verified and Confirming need nothing from the person. Bad signature, gap, invalid entry, rollback, fork and unknown device all use the same Can’t confirm card with their own reason line; when the last-confirmed date isn’t known on this browser, the title drops the date. Not set appears on a new account before any device has chosen. Can’t confirm is red with the reason in plain words and one way forward. In every Can’t confirm case this device keeps the setting it last confirmed, because it can’t repair a rollback or fork by itself; the fix is to open Orbyn on a trusted device. Advanced shows as Planned.", prot_states()),
 ("pv-card-loading", "Protection card, checking", "The card while Orbyn checks the setting. Nothing shows for the first 400ms, so a quick answer never flashes. After 400ms a blue spinner, “Checking protection…” and two static skeleton lines appear; the lines don’t shimmer.", prot_page_raw(pcard_loading())),
 ("pv-card-error", "Protection card, couldn’t check", "Red because the check failed, not because anything is wrong with the setting. It says Orbyn didn’t answer and that this device keeps the setting it last confirmed. Try again reruns the check, and shows the loading card only after 400ms.", prot_page_raw(pcard_error())),
 ("pv-verified", "Protection, verified", "The card in place on the Protection page. After slice 8 (not shown today), stage 1, recovery still Planned: “With Standard, Orbyn keeps an encrypted recovery copy of your keys, so it can read your data. Account recovery is Planned. Advanced protection removes that copy.” After account recovery ships, stage 2: “With Standard, Orbyn keeps an encrypted recovery copy of your keys, so it can read your data and help you get back in. Advanced protection removes that copy.”", prot_page("verified")),
 ("pv-rollback", "Protection, can’t confirm", "Opening Orbyn on a trusted device signs the current setting, and every device re-checks. Details shows the versions and devices involved, for support.", prot_page("rollback")),
 ("pv-details", "Protection details", "Details from any Can’t confirm card: the reason, the newest setting and who signed it, and what this device last confirmed. Copy details for support. The Reason line reads, by cause: rollback, “The server showed an older setting”; fork, “The server showed two different settings”; unknown device, “Signed by a device this one doesn’t know”; bad signature, “A signature doesn’t check out”; gap, “Some changes are missing”; invalid entry, “A change this device can’t read”.", prot_page("rollback").replace('</main>', f'<div class="scrim">{details_dialog()}</div></main>', 1)),
 ("pv-details-unlisted", "Protection details: signer not listed", "The Signed by row has no name, so it says “A device this account doesn’t list” with the date and time. A protection change carries no signer key, so there is no fingerprint row. The primary button is Review devices.", prot_page("unlisted").replace('</main>', f'<div class="scrim">{details_unlisted()}</div></main>', 1)),
 ("pv-notif-row", "Protection change in an app’s notifications", "One row in each app’s notification list: shield icon, the change and the device, the time, and an unread dot in info blue. Selecting it opens Data protection in the account.", notif_list()),
 ("pv-confirm", "Confirm your protection level", "Shown once per device after sign-in, and after a change it hasn’t confirmed yet.", acct("Protection", ph("Data protection") + '<div class="pad"></div>').replace('</main>', f'<div class="scrim">{confirm_dialog()}</div></main>', 1)),
 ("pv-confirm-unset", "Confirm: no level set yet", "For an account where no device has set a protection level. There is no Set on row, and the primary button names what it does: Set Standard protection.", acct("Protection", ph("Data protection") + '<div class="pad"></div>').replace('</main>', f'<div class="scrim">{confirm_dialog(unset=True)}</div></main>', 1)),
 ("pv-confirm-failed", "Confirm couldn’t finish", "A red line under the buttons when the request fails. The dialog stays open and the buttons are usable again. The busy label (Confirming…) shows only after 400ms.", acct("Protection", ph("Data protection") + '<div class="pad"></div>').replace('</main>', f'<div class="scrim">{confirm_dialog(failed=True)}</div></main>', 1)),
 ("pv-busy", "Busy buttons", "Verify, Confirm and Try saving again while they work. The spinner and busy label (Checking…, Confirming…, Saving…) appear only after 400ms; before that the button looks idle. A busy button is disabled and keeps the width of its idle label, so nothing shifts.", busy_sheet()),
 ("pv-confirm-conflict", "Changed on another device first", "If another device changed protection while the dialog was open, it refreshes to the current setting, says so in blue, and asks again.", acct("Protection", ph("Data protection") + '<div class="pad"></div>').replace('</main>', f'<div class="scrim">{confirm_dialog(True)}</div></main>', 1)),
 ("pv-notice", "Protection was changed on another device", "A quiet banner on the Protection page and a matching notification in each app. Review opens the change; Dismiss hides it on this device.", notice),
 ("pv-signup-code", "Check your email: 6-digit code", "Replaces the earlier link-based card. Six boxes that accept paste, Verify enabled at six digits, a 60-second resend countdown, and one wrong-code message that also covers a code that has stopped working. The amber limit appears only on resend, with no wait time because the engine gives none. Change email returns to step 2 with the same invite still accepted: the invite is spent only when the code is verified and the account is created. The pending sign-up expires after 30 minutes.", signup_win(["empty","typing","wrong","resend"])),
 ("pv-keys-fail", "Account created, keys not saved", "Red because it needs the person now. Try saving again first; if this browser can’t store keys, approve another device from this tab so the keys reach a device that can keep them.", keys_fail),
 ("pv-no-memory", "Sign-up: this browser can’t hold the account", "When storage fails and memory fails too, for example WebAssembly is off: red, says nothing was created, gives the likely cause, and offers another browser and a link to the apps page, which says they aren’t out yet. No retry button, because retrying can’t help.", no_memory),
 ("pv-approve-choose", "Approve another device: which device is it?", "When several devices are waiting, the dialog asks which one before showing digits: name, kind and how long it has waited, one choice selected, Continue to go on. With one device waiting it’s skipped.", keys_choose),
 ("pv-keys-fail-again", "Keys still not saved", "After a second failed save. A red line under the buttons says so and points to the way that can work: Approve another device from this tab is now primary, and Try saving again is secondary.", keys_fail_again),
 ("pv-approve-dialog", "Approve another device", "Opens over the keys-not-saved page. Three steps: open Orbyn on the other device, check the 6 digits match, compare the key fingerprint. They match (primary) confirms both, Cancel closes the dialog and leaves the keys in this tab. A warning says to cancel if they don’t match.", keys_approve),
 ("pv-approve-after", "Approve another device: after They match", "After pressing They match: the dialog says what the person confirmed, the buttons are replaced by a waiting line (spinner after 400ms) while the other device finishes, and only Cancel remains. When the other device completes, the dialog closes into the keys-moved card.", keys_approve_after),
 ("pv-approve-timeout", "Approve another device: no answer", "The approval expires after 10 minutes, or when the engine reports it has expired. The dialog then shows a red line saying the other device didn’t answer and nothing was shared, and the primary button becomes Start again.", keys_approve_timeout),
 ("pv-approve-cancelled", "Approve another device: the other device cancelled", "If the other device cancels while this tab waits: a red line says it cancelled and nothing was shared. The primary button is Start again, which restarts the approval from this tab.", keys_approve_cancelled),
 ("pv-approve-mismatch", "Approve another device: the digits didn’t match", "One message and one action on this tab for a mismatch, whether the person pressed Cancel or the other device reported it: nothing was shared, and a warning that someone else may be trying to add a device. The primary button is Start again, here. The other device doesn’t need to do anything first.", keys_approve_mismatch),
 ("pv-approve-failed", "Approve another device: it failed", "A network or server error during approval, not a cancel, a mismatch or a timeout: a red line says it couldn’t finish and nothing was shared, and the primary button is Start again. The same line and action apply in Account › Devices › Add a device. There, a mismatch uses the pv-approve-mismatch wording.", keys_approve_failed),
 ("pv-keys-moved", "Keys moved to another device", "The calm result once another device holds the keys. It says this browser still can’t keep them, so the person signs in again here next time.", keys_moved),
 ("pv-codes-copied", "Recovery codes copied", "The note after copying two-factor recovery codes.", codes_note),
 ("pv-phone", "Protection and sign-up on a phone", "The Can’t confirm card and the code entry at phone width.", ph_prot),
])

# ---------- Emails (inserted into account.py) ----------
def mail_frame(subject, html_body, text_body, to="sam@example.com"):
    head = (f'<div class="mhd"><b>{subject}</b><span class="t3">Orbyn &lt;hello@orbyn.dev&gt; · to {to}</span></div>')
    html = f'<div class="mail"><div class="mlogo"><span class="logo"></span><b>Orbyn</b></div>{html_body}<div class="mfoot">Sent by Orbyn because of an action on your account. You can reply to this email. Orbyn never asks for your password or codes by email.</div></div>'
    text = f'<pre class="mtext">{text_body}</pre>'
    return bare(f'<div class="mpair"><div><div class="lbl">HTML</div><div class="mwin">{head}{html}</div></div><div><div class="lbl">Plain text (same message, sent together)</div><div class="mwin">{head}{text}</div></div></div>')

E_CODE = mail_frame("Your Orbyn code is 482913",
 '<h1>Your code</h1><p>Use this code to finish creating your Orbyn account.</p><div class="mcode">482 913</div><p>It works for 30 minutes.</p><p class="mq">Didn’t try to create an Orbyn account? You can ignore this email. No account is created without the code.</p>',
 "Your Orbyn code is 482913\n\nUse this code to finish creating your Orbyn account:\n\n    482913\n\nIt works for 30 minutes.\n\nDidn't try to create an Orbyn account? You can ignore\nthis email. No account is created without the code.\n\n--\nSent by Orbyn because of an action on your account.\nYou can reply to this email. Orbyn never asks for your\npassword or codes by email.")

E_EXISTS = mail_frame("Someone tried to create an Orbyn account with your email",
 '<h1>You already have an Orbyn account</h1><p>Someone tried to create a new Orbyn account with sam@example.com on Saturday 7 November 2026 at 09:41 UTC.</p><p><b>If this was you,</b> sign in instead.</p><a class="mbtn">Sign in to Orbyn</a><p class="mq"><b>If it wasn’t,</b> you don’t need to do anything. Nothing on your account changed, and no one can get in with your email address alone.</p>',
 "Someone tried to create an Orbyn account with your email\n\nSomeone tried to create a new Orbyn account with\nsam@example.com on Saturday 7 November 2026 at 09:41 UTC.\n\nIf this was you, sign in instead:\nhttps://account.orbyn.dev/sign-in\n\nIf it wasn't, you don't need to do anything. Nothing on\nyour account changed, and no one can get in with your\nemail address alone.\n\n--\nSent by Orbyn because of an action on your account.\nYou can reply to this email. Orbyn never asks for your\npassword or codes by email.")

E_DELETE = mail_frame("Your Orbyn account will be deleted on 14 November",
 '<h1>Your account will be deleted</h1><p>You asked to delete your Orbyn account, sam@example.com. It will be deleted on <b>Saturday 14 November 2026 at 12:00 UTC</b>, with everything in it in every Orbyn app. Until then, everything keeps working.</p><p><b>Changed your mind?</b></p><a class="mbtn">Cancel deletion</a><p class="mq">The button works once and doesn’t need you to sign in. You can also cancel from any device where you’re signed in: Settings › Account › Cancel deletion.</p><p class="mq">If you asked for this, there’s nothing else to do. If you didn’t, cancel now and then check your devices at account.orbyn.dev.</p>',
 "Your Orbyn account will be deleted on 14 November\n\nYou asked to delete your Orbyn account, sam@example.com.\nIt will be deleted on Saturday 14 November 2026 at 12:00 UTC,\nwith everything in it in every Orbyn app. Until then,\neverything keeps working.\n\nChanged your mind? Cancel deletion:\nhttps://account.orbyn.dev/cancel-deletion#…\n\nThis link works once and doesn't need you to sign in. You\ncan also cancel from any device where you're signed in:\nSettings > Account > Cancel deletion.\n\nIf you asked for this, there's nothing else to do. If you\ndidn't, cancel now and then check your devices at\naccount.orbyn.dev.\n\n--\nSent by Orbyn because of an action on your account.\nYou can reply to this email. Orbyn never asks for your\npassword or codes by email.")

E_OPS = bare('''<div class="cmp"><h5>Server start-up errors (operators)</h5><span class="spec">printed to stderr; the server exits with status 1</span>
<pre class="mtext">error: can't read ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem): permission denied
  Check the path, and that the user running Orbyn can read the file.
  Orbyn always trusts the public web roots; this file only adds to them.
  To use just the public roots, unset ORBYN_SMTP_CA_FILE.

error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) has no certificates in it
  The file should hold the PEM certificate that signed your mail server's
  certificate: a block starting -----BEGIN CERTIFICATE-----.
  Orbyn always trusts the public web roots; this file only adds to them.
  To use just the public roots, unset ORBYN_SMTP_CA_FILE.</pre></div>''')

E_OPS5 = bare('''<div class="cmp"><h5>Staging only: ORBYN_MAIL=log-codes (log lines)</h5><span class="spec">tracing output, never stderr; the server starts. This mode must never be enabled on production: the codes in the log are as sensitive as the emails they replace.</span>
<pre class="mtext">Start-up (once):
warn: ORBYN_MAIL=log-codes: codes are written to this log with the address they belong to, and no email is sent. This is for staging only.

With each code (one line per message):
warn: staging only, not emailed: code 482913 for sam@example.com</pre></div>''')
E_OPS6 = bare('''<div class="cmp"><h5>Staging only: ORBYN_MAIL=log-codes (refusals)</h5><span class="spec">stderr, exit status 1. Trigger: the server starts with ORBYN_MAIL=log-codes outside a safe staging setup. The mode never runs on production: it needs ORBYN_ENV=staging, ORBYN_SIGNUP=invite, ORBYN_AUTH_SETUP (so the worker can open messages) and no production host in the account URL or the allowed origins.</span>
<pre class="mtext">error: ORBYN_MAIL=log-codes is for staging only
  Set ORBYN_ENV=staging to use it, or set ORBYN_SMTP_URL to send real email.

error: ORBYN_MAIL=log-codes needs invite-only sign-up
  Set ORBYN_SIGNUP=invite, so only people with an invite can create accounts while codes are in the log.

error: ORBYN_MAIL=log-codes can't be used with a production address (account.orbyn.dev)
  Remove api.orbyn.dev, account.orbyn.dev, engineer.orbyn.dev and orbyn.dev from the account URL and the allowed origins.
  Production never writes codes to the log.

error: ORBYN_MAIL=log-codes can't be used with a production address (orbyn.dev)
  Remove api.orbyn.dev, account.orbyn.dev, engineer.orbyn.dev and orbyn.dev from the account URL and the allowed origins.
  Production never writes codes to the log.
  (the host in brackets is the one found)

error: ORBYN_MAIL=log-codes needs ORBYN_AUTH_SETUP
  Without it the worker can’t open messages, so no codes would be logged. Set ORBYN_AUTH_SETUP, or set ORBYN_SMTP_URL to send real email.</pre></div>''')

EMAIL_CSS = """
.mpair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}
.mwin{background:var(--main);border-radius:12px;box-shadow:0 0 0 1px var(--line);overflow:hidden}
.mhd{display:flex;flex-direction:column;gap:2px;padding:12px 16px;border-bottom:1px solid var(--line);font-size:12.5px}
.mhd b{font-weight:500;color:var(--t1);font-size:14px}
.mail{padding:24px 28px;display:flex;flex-direction:column;gap:12px;font-size:14px;line-height:1.6;color:var(--t2);max-width:560px}
.mail h1{margin:0;font-size:20px;font-weight:500;color:var(--t1)}
.mail p{margin:0}.mail b{font-weight:500;color:var(--t1)}
.mail .mq{font-size:13px;color:var(--t3)}
.mlogo{display:flex;align-items:center;gap:8px;color:var(--t1)}.mlogo b{font-weight:500}
.mcode{font-family:var(--mono);font-size:30px;letter-spacing:.18em;color:var(--t1);background:var(--raise);border-radius:10px;padding:14px 18px;width:max-content}
.mbtn{display:inline-flex;align-items:center;height:40px;padding:0 18px;border-radius:10px;background:var(--btn);color:var(--btnt);font-weight:500;width:max-content;text-decoration:none}
.mfoot{border-top:1px solid var(--line);padding-top:12px;font-size:12px;color:var(--t3)}
.mtext{margin:0;padding:16px;font-family:var(--mono);font-size:12px;line-height:1.6;color:var(--t1);white-space:pre-wrap}
"""

E_DELETE_LOCAL = mail_frame("Your Orbyn account will be deleted on 14 November",
 '<h1>Your account will be deleted</h1><p>You asked to delete your Orbyn account, sam@example.com. It will be deleted on <b>Saturday 14 November 2026 at 12:00 UTC</b>, with everything in it in every Orbyn app. Until then, everything keeps working.</p><p><b>Changed your mind?</b> Open Orbyn on any device where you’re signed in and go to Settings › Account › Cancel deletion. You have until the date above.</p><p class="mq">If you asked for this, there’s nothing else to do. If you didn’t, cancel now and then check your devices in Settings › Account › Devices.</p>',
 "Your Orbyn account will be deleted on 14 November\n\nYou asked to delete your Orbyn account, sam@example.com.\nIt will be deleted on Saturday 14 November 2026 at 12:00 UTC,\nwith everything in it in every Orbyn app. Until then,\neverything keeps working.\n\nChanged your mind? Open Orbyn on any device where you're\nsigned in and go to Settings > Account > Cancel deletion.\nYou have until the date above.\n\nIf you asked for this, there's nothing else to do. If you\ndidn't, cancel now and then check your devices in\nSettings > Account > Devices.\n\n--\nSent by Orbyn because of an action on your account.\nYou can reply to this email. Orbyn never asks for your\npassword or codes by email.")

E_EXISTS_LOCAL = mail_frame("Someone tried to create an Orbyn account with your email",
 '<h1>You already have an Orbyn account</h1><p>Someone tried to create a new Orbyn account with sam@example.com on Saturday 7 November 2026 at 09:41 UTC.</p><p><b>If this was you,</b> open Orbyn and sign in with sam@example.com instead of creating a new account.</p><p class="mq"><b>If it wasn’t,</b> you don’t need to do anything. Nothing on your account changed, and no one can get in with your email address alone.</p>',
 "Someone tried to create an Orbyn account with your email\n\nSomeone tried to create a new Orbyn account with\nsam@example.com on Saturday 7 November 2026 at 09:41 UTC.\n\nIf this was you, open Orbyn and sign in with\nsam@example.com instead of creating a new account.\n\nIf it wasn't, you don't need to do anything. Nothing on\nyour account changed, and no one can get in with your\nemail address alone.\n\n--\nSent by Orbyn because of an action on your account.\nYou can reply to this email. Orbyn never asks for your\npassword or codes by email.")

E_OPS2 = bare('''<div class="cmp"><h5>More ORBYN_SMTP_CA_FILE checks</h5><span class="spec">errors stop the server with status 1; the warning is printed and the server starts</span>
<pre class="mtext">error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) isn't a PEM file
  It should hold one or more blocks starting -----BEGIN CERTIFICATE-----.
  If you have a binary (DER) certificate, convert it first:
    openssl x509 -inform der -in ca.der -out ca.pem

error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) holds a private key, not a certificate
  Take the private key out of this file; it should hold only CA certificates.
  Keep private keys out of files that other services read.

error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) holds a server certificate, not a CA (CN=mail.example.com)
  [Without a common name, show the whole subject, e.g. (O=Acme, C=US), or (no subject).]
  Use the certificate of the authority that signed your mail server,
  not the mail server's own certificate.

error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) holds a certificate revocation list, not a certificate
  It should hold only CA certificates, each starting -----BEGIN CERTIFICATE-----.
  (Same pattern for a public key, a certificate request, or a "DH PARAMETERS" section.)

error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) holds a trusted certificate, not a certificate
  This is OpenSSL's trusted-certificate format. Convert it to a plain certificate:
    openssl x509 -in ca.pem -out ca-plain.pem

error: certificate 2 in ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) is damaged
  Its text may be cut off or changed. Copy the certificate again from where you got it.

warning: a certificate in ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) expired on 2026-03-01 (CN=Example Mail CA)
  Orbyn is starting anyway, but mail servers signed only by it will fail to connect.
  Replace it with the authority's current certificate.

Each error (not the warning) also ends with:
  Orbyn always trusts the public web roots; this file only adds to them.
  To use just the public roots, unset ORBYN_SMTP_CA_FILE.</pre></div>''')

E_OPS3 = bare('''<div class="cmp"><h5>Certificate library, SMTP address and log lines</h5><span class="spec">errors stop the server with status 1; warnings start it; the log line is never printed to stderr</span>
<pre class="mtext">error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) has certificates the TLS library won't trust
  The library said: &lt;its message&gt;. This often means an unsupported key or signature type.
  Check each certificate with: openssl x509 -in /etc/orbyn/smtp-ca.pem -noout -text
  Orbyn always trusts the public web roots; this file only adds to them.
  To use just the public roots, unset ORBYN_SMTP_CA_FILE.

warning: a certificate in ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) has expired (CN=Example Mail CA)
  Orbyn can't show its expiry date. Orbyn is starting anyway, but mail servers
  signed only by it will fail to connect. Replace it with the authority's current certificate.

error: ORBYN_SMTP_URL isn't an address
  It should look like smtps://mail.example.com:465 or smtp://***:***@mail.example.com:587.

error: ORBYN_SMTP_URL has no host
  Add your mail server's name after the scheme, for example smtps://mail.example.com:465.

error: ORBYN_SMTP_URL uses the scheme "http", which isn't a mail scheme
  Use smtps:// for encryption from the start (usually port 465), or smtp:// with STARTTLS (usually port 587).

warning: a certificate in ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) has an expiry date Orbyn can't read (CN=Example Mail CA)
  Orbyn can't tell whether it is still valid. Orbyn is starting anyway.
  If mail servers signed only by it fail to connect, check its dates:
    openssl x509 -in /etc/orbyn/smtp-ca.pem -noout -dates

Subject parts: known names CN, O, OU, C, L, ST; others as oid:2.5.4.97=value; a non-text value as (binary value);
a PEM section with no readable label as: an unlabelled section.</pre></div>''')

E_OPS4 = bare('''<div class="cmp"><h5>SMTP address, TLS and companion settings</h5><span class="spec">stderr, exit status 1; passwords are never printed</span>
<pre class="mtext">error: ORBYN_SMTP_URL (smtp://mail.example.com:587) doesn't say how to encrypt
  Orbyn only sends mail over TLS. Add ?tls=required to the address:
    smtp://mail.example.com:587?tls=required
  Or use smtps://mail.example.com:465.
  (covers a missing tls= and an empty ?)

error: ORBYN_SMTP_URL asks for tls=opportunistic, which can send mail without encryption
  Orbyn only sends mail over TLS. Use tls=required, or use smtps://.
  (same message for tls=none, with that value in the first line)

error: ORBYN_SMTP_URL has more than one tls= setting (tls=required, tls=none)
  Keep one: ?tls=required

error: ORBYN_SMTP_URL has tls=required after a '#', where it has no effect
  Put it before the '#': smtp://mail.example.com:587?tls=required

error: ORBYN_SMTP_URL has "tls=required" inside another setting (other=tls=required)
  Write it as its own setting: ?tls=required

error: the mail library didn't accept ORBYN_SMTP_URL
  The library said: &lt;its message&gt;. Check the host, the port, and any special characters
  in the password (write them as %xx).

error: ORBYN_SMTP_URL is set, but ORBYN_MAIL_FROM isn't
  Orbyn needs a sender address. Set ORBYN_MAIL_FROM, for example: Orbyn &lt;hello@orbyn.dev&gt;

error: ORBYN_MAIL_FROM isn't an email address
  It should look like: Orbyn <hello@orbyn.dev>
  or just: hello@orbyn.dev

error: ORBYN_SMTP_CA_FILE is set, but ORBYN_SMTP_URL isn't
  The CA file only applies to mail sent through ORBYN_SMTP_URL.
  Set ORBYN_SMTP_URL, or unset ORBYN_SMTP_CA_FILE.

error: the worker has ORBYN_SMTP_URL but no ORBYN_AUTH_SETUP
  The worker needs ORBYN_AUTH_SETUP to open queued messages.
  Set it to the same value the server uses.

error: the worker has no ORBYN_SMTP_URL, so it can't send mail
  Set ORBYN_SMTP_URL. For development only, set ORBYN_MAIL=log to skip sending:
  the log notes each email that wasn't sent, without its contents.

Log only (never stderr), when the worker stops trying an email. Never the address or body; any address in a server message shows as &lt;address&gt;:
warn: email job 42 (verification code) gave up: the message couldn't be built (the mail library refused it: &lt;detail&gt;)
warn: email job 42 (verification code) gave up: the mail server refused it for good (550 5.1.1 &lt;address&gt;: user unknown)
warn: email job 42 (account deletion notice) gave up: it waited in the queue for 24 hours and expired
info: email job 42 (verification code) dropped: its account was deleted</pre></div>''')

W_START = bare('''<div class="cmp"><h5>Witness: first start and bootstrap flags</h5><span class="spec">stderr, exit status 1. Trigger: the witness starts with the wrong combination of saved state and bootstrap flags.</span>
<pre class="mtext">error: there is no saved state, so the witness can't start
  A first start needs --bootstrap-empty or --bootstrap-replay.

error: there is saved state already, so the bootstrap was refused
  Start without a bootstrap flag. A bootstrap would replace it.

error: give one of --bootstrap-empty and --bootstrap-replay, not both
  Remove one of them and start again.

error: --bootstrap-replay needs --pin-head
  Give the signed head the replayed log must end at.</pre></div>''')
W_REPLAY = bare('''<div class="cmp"><h5>Witness: replay does not match the pinned head</h5><span class="spec">stderr, exit status 1. Trigger: --bootstrap-replay read the entries file, and the log it built is not the head given by --pin-head, or the pinned head is not signed by a pinned log key. One message per cause.</span>
<pre class="mtext">error: the pinned head is not signed by a pinned log key
  Check that --pin-head is a head signed by one of the keys in --log-keys.

error: the replayed log is not the pinned head (its size is not the pinned head's)
  Check that the entries file and --pin-head describe the same head.

error: the replayed log is not the pinned head (its log root is not the pinned head's)
  Check that the entries file and --pin-head describe the same head.

error: the replayed log is not the pinned head (its map roots are not the pinned head's)
  Check that the entries file and --pin-head describe the same head.

error: the entries file can't be read, or an entry in it is damaged
  Check the file you gave to --bootstrap-replay, then start again.

error: an entry in the entries file does not continue its account's history
  Check the file you gave to --bootstrap-replay: it must hold the log's entries in order.

error: the saved state is from an older version of the witness, and this version can't read it (/var/lib/orbyn-witness)
  Start the previous version of orbyn-witness to keep using this state.
  Or move the state directory aside, then start again with --bootstrap-replay and --pin-head.

error: the saved state is from a newer version of the witness, and this version can't read it (/var/lib/orbyn-witness)
  Start the version that wrote it, or a newer one, to keep using this state.
  Or move the state directory aside, then start again with --bootstrap-replay and --pin-head.

error: the saved state can't be read, or is damaged (its checksum does not match)
  Restore the state directory from a backup. Don't edit it by hand.</pre></div>''')
W_CONFIG = bare('''<div class="cmp"><h5>Witness: keys and options</h5><span class="spec">stderr, exit status 1. Trigger: a key option or the key file is wrong. Key files and key values are never printed.</span>
<pre class="mtext">error: --log-keys is not a value the witness can read
  Check the value you gave and try again.
  (the same line names whichever option was given a value the witness can't read)

error: no log key is pinned
  Give at least one in --log-keys.

error: the key file can't be read (/etc/orbyn-witness/witness.key)
  It holds 64 hex digits: the 32-byte signing key.
  To make one, run keygen --out.

error: the key file can be read by other users (/etc/orbyn-witness/witness.key)
  Run chmod 600 on it, then start again.

error: the key file exists already, so it was not replaced (/etc/orbyn-witness/witness.key)
  Choose another file for --out, or move the old one first.

error: the key file could not be written (/etc/orbyn-witness/witness.key)
  Check that the directory exists and is writable, and that the disk has room.

keygen --out succeeded (stdout, exit status 0), with a made-up example key:
public key: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef</pre></div>''')
W_RUN = bare('''<div class="cmp"><h5>Witness: saving state, listening, and the log</h5><span class="spec">The first two go to stderr with exit status 1. The log lines are tracing output, never stderr.</span>
<pre class="mtext">error: the state can't be saved to the state directory (/var/lib/orbyn-witness)
  Make the directory writable by the user running the witness, or choose another.

error: the state directory can't be created (/var/lib/orbyn-witness)
  Check that its parent exists and is writable, or choose another with --state-dir.

error: the witness can't listen on 127.0.0.1:8480
  Another program may be using that port, or the address isn't one this machine has.
  Choose another with --bind.

Log lines, by level (tracing; no addresses or keys beyond what is shown):
info: the witness is listening on 127.0.0.1:8480
info: cosigned a head (size 18342)
warn: refused a request (reason: rollback)
  (reason is one of: clock_skew, fork, rollback, bad_proof, map_mismatch, bad_signature, bad_request)
warn: the newest head could not be cosigned again
error: the state could not be saved, so nothing was signed</pre></div>''')
W_HELP = bare('''<div class="cmp"><h5>Witness: --help</h5><span class="spec">stdout, exit status 0. Option names confirmed by the engine.</span>
<pre class="mtext">Cosigns the heads of a transparency log.

Usage: orbyn-witness [OPTIONS]
       orbyn-witness keygen --out &lt;FILE&gt;

Options:
  --bind &lt;ADDRESS&gt;           Address to listen on [default: 127.0.0.1:8480]
  --state-dir &lt;DIRECTORY&gt;    Where the witness keeps its saved state
  --key-file &lt;FILE&gt;          File holding the signing key (64 hex digits)
  --log-keys &lt;KEYS&gt;          Public keys (versions of the log's key) this witness accepts heads from
  --recosign-secs &lt;SECONDS&gt;  How often to cosign the newest head again [default: 600]
  --newest-per-hour &lt;COUNT&gt;  Most reads of the newest cosignature per address per hour [default: 60]
  --bootstrap-empty          First start with an empty log
  --bootstrap-replay &lt;FILE&gt;  First start by replaying the entries in FILE
  --pin-head &lt;HEX&gt;           The signed head the replayed log must end at, in hex
  -h, --help                 Print help</pre></div>''')

W_KEYGEN = bare('''<div class="cmp"><h5>Witness: keygen --help</h5><span class="spec">stdout, exit status 0</span>
<pre class="mtext">Makes a signing key and prints its public key.

Usage: orbyn-witness keygen --out &lt;FILE&gt;

Options:
  --out &lt;FILE&gt;  Where to save the new key. Won't replace an existing file.
  -h, --help    Print help

A missing or unknown option is reported in the argument parser's own standard text (for example, running without --state-dir); it is not redesigned here.

The HTTP refusals the witness sends to other programs are fixed codes with a detail (reason and detail). They are for machines, so they have no design here.</pre></div>''')

WITNESS_GROUP = ("Witness", [
 ("wit-start", "First start and bootstrap flags", "The four errors for a first start that is missing something or combines the wrong flags. Trigger: starting with no saved state and no bootstrap flag, a bootstrap while state exists, both bootstrap flags, or a replay without --pin-head.", W_START),
 ("wit-replay", "Replay and saved-state errors", "Three mismatch causes (size, log root and map roots), each compared with the one signed --pin-head, plus a pinned head that no pinned log key signed, the unreadable entries file, a broken account chain and the damaged saved state. The head hash and time are taken from the signed head, so they cannot mismatch. Trigger: a replay that does not reach the pinned head, a pin not signed by a pinned log key, an unreadable or damaged entries file, a saved state that fails its checksum, or a saved state from an older or a newer format, each of which has its own message.", W_REPLAY),
 ("wit-config", "Keys and options", "Option and key-file errors, and what keygen prints on success. Trigger: a --log-keys value the witness can't read, an empty --log-keys, a missing or bad key file, a key file other users can read, or keygen --out on a file that exists or can't be written.", W_CONFIG),
 ("wit-run", "State, address and log lines", "Three start-up errors (state can't be saved, state directory can't be created, can't listen) and the five log lines at their three levels. Trigger: the state directory is not writable, the address can't be bound, or the running witness cosigns, refuses a request, or fails to save.", W_RUN),
 ("wit-help", "Help text", "One line per option, with defaults. Option names confirmed by the engine.", W_HELP),
 ("wit-keygen", "keygen help", "The keygen subcommand, and a note that the HTTP refusal bodies need no design.", W_KEYGEN),
])

K_HELP = bare('''<div class="cmp"><h5>Key service: --help</h5><span class="spec">stdout, exit status 0</span>
<pre class="mtext">Runs the key service that holds the service keys for Standard protection in a hardware security module (HSM).

Usage: orbyn-keyservice &lt;COMMAND&gt;

Commands:
  serve         Run the key service
  migrate       Create or update the database tables
  init          Create the service identity key in the HSM
  init-log-key  Create log key 1 in the HSM and print its public key
  help          Print this message or the help of a command

Options:
  -h, --help  Print help</pre></div>''')
K_HELP_SET = bare('''<div class="cmp"><h5>Key service: settings</h5><span class="spec">stdout, exit status 0. Each setting is an environment variable; the help lists them after the commands.</span>
<pre class="mtext">Settings (environment variables). Only ORBYN_KS_IDENTITY_VERSION has a default (1). The service does not start without the others.

  ORBYN_KEYSERVICE_DATABASE_URL          Database the key service uses (never printed)
  ORBYN_KS_INTERNAL_BIND                 Internal address to listen on
  ORBYN_KS_TLS_CERT                      Path to the server certificate file
  ORBYN_KS_TLS_KEY                       Path to the server private key file
  ORBYN_KS_CLIENT_CA                     Path to the authority file that signs client certificates
  ORBYN_KS_IDENTITY_VERSION              Version of the service identity key in the HSM to use [default: 1]
  ORBYN_KEYSERVICE_MIGRATE_DATABASE_URL  Owner database connection, used only by migrate (never printed)
  ORBYN_KEYSERVICE_RUNTIME_ROLE          Database role the service runs as; not a superuser, not a member of the owner role
  ORBYN_HSM_MODULE                       Path to the HSM's PKCS#11 module
  ORBYN_HSM_SLOT                         HSM slot that holds the keys
  ORBYN_HSM_PIN                          PIN for the HSM slot (never printed)

Head publisher settings:

  ORBYN_KS_WITNESSES                     Witness URLs (https)
  ORBYN_KS_WITNESS_KEYS                  Public keys of the witnesses, 64 hex digits each
  ORBYN_KS_WITNESS_THRESHOLD             How many witnesses must cosign (more than half)
  ORBYN_KS_LOG_KEY_VERSION               Version of the log key in the HSM to sign heads with
  ORBYN_KS_HEAD_INTERVAL_SECS            How often to publish a head, 60 to 900 seconds

Public API settings:

  ORBYN_KS_PUBLIC_BIND                   Address for the public API (host:port). Without it there is no public API.
  ORBYN_KS_ALLOWED_ORIGINS               Origins the planner may call from, exact match, separated by commas. No wildcard.
  ORBYN_KS_CLIENT_IP_HEADER              Header your ingress sets with the client address, for example cf-connecting-ip.
                                         Trusted only when set.</pre></div>''')
K_INIT = bare('''<div class="cmp"><h5>Key service: init</h5><span class="spec">Success goes to stdout with exit status 0; errors go to stderr with exit status 1. Trigger: the HSM settings are wrong, or init runs twice. The PIN and database addresses are never printed. The key shown is made up.</span>
<pre class="mtext">Created the service identity key (version 1). Public key:
0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

(stdout, exit status 0)

error: the key service is already initialised
  Nothing was changed. serve uses the existing key (version 1).

error: the HSM can't be reached (ORBYN_HSM_MODULE)
  Check that the module path exists and the HSM is connected, then try again.

error: ORBYN_HSM_MODULE is missing or can't be loaded
  Give the path to the HSM's PKCS#11 module.

error: ORBYN_HSM_SLOT is not a slot the HSM has
  Check the slot number your HSM reports.

error: the HSM refused to log in (ORBYN_HSM_PIN)
  Check the PIN. It is never printed, and too many wrong tries can lock the slot.

error: the HSM returned an error (CKR_DEVICE_ERROR)
  Check the HSM's own log. If it keeps happening, restart the HSM.</pre></div>''')
K_MIGRATE = bare('''<div class="cmp"><h5>Key service: migrate</h5><span class="spec">stderr, exit status 1. Trigger: the database can't be reached, the runtime role is wrong, or a migration fails. Database addresses and credentials are never printed.</span>
<pre class="mtext">error: the database can't be reached (ORBYN_KEYSERVICE_MIGRATE_DATABASE_URL)
  Check the host, port and credentials in that setting, and that the database is running. The setting is never printed.

error: ORBYN_KEYSERVICE_RUNTIME_ROLE is not a valid role name
  Use only letters, digits and underscores.

error: the runtime role doesn't exist (orbyn_keyservice_runtime)
  Create it first, or choose another with ORBYN_KEYSERVICE_RUNTIME_ROLE.

error: the runtime role is a superuser or can create roles (orbyn_keyservice_runtime)
  The service must not run with those privileges. Choose a role without them with ORBYN_KEYSERVICE_RUNTIME_ROLE.

error: the runtime role is a member of the owner role (orbyn_keyservice_runtime)
  The service must not be able to change its own tables. Remove it from the owner role.

error: migration 0004 failed
  Migrations before 0004 are applied. Check the database log for the cause, then run migrate again.

error: migration 0004 was changed after it was applied
  Don't edit applied migrations. Restore the original file.

error: migration 0004 is recorded as applied, but its file is missing
  Use a build that includes it.

error: migration 0004 did not finish
  The database may be half-migrated. Restore it from a backup, then run migrate again.</pre></div>''')
K_SERVE = bare('''<div class="cmp"><h5>Key service: serve start-up</h5><span class="spec">stderr, exit status 1. Trigger: serve starts with a missing HSM key, an unreachable or failing HSM, an unreachable database, an unsafe database user, a bad certificate, key or client authority file, an address it can't bind (internal or public), or a client address header that is not a header name. The messages name the setting, never its value.</span>
<pre class="mtext">error: the service identity key isn't in the HSM (version 1)
  Run init first, or set ORBYN_KS_IDENTITY_VERSION to a version the HSM has.

error: the HSM can't be reached (ORBYN_HSM_MODULE)
  Check that the module path exists and the HSM is connected, then try again.

error: the HSM refused to log in (ORBYN_HSM_PIN)
  Check the PIN. It is never printed, and too many wrong tries can lock the slot.

error: ORBYN_HSM_SLOT is not a slot the HSM has
  Check the slot number your HSM reports.

error: the HSM returned an error (CKR_DEVICE_ERROR)
  Check the HSM's own log. If it keeps happening, restart the HSM.

error: the database can't be reached (ORBYN_KEYSERVICE_DATABASE_URL)
  Check the host, port and credentials in that setting, and that the database is running. The setting is never printed.

error: the database user is unsafe (ORBYN_KEYSERVICE_DATABASE_URL)
  The service runs as the user in that setting. Use a role that is not a superuser, cannot create roles, and is not a member of the owner role.

error: the server certificate can't be read, or is empty (ORBYN_KS_TLS_CERT)
  Check the path, and that the user running the service can read the file.

error: the server key can't be read, or is empty (ORBYN_KS_TLS_KEY)
  Check the path, and that the user running the service can read the file.

error: the client authority file can't be read, or is empty (ORBYN_KS_CLIENT_CA)
  Check the path, and that the user running the service can read the file.

error: the server certificate and key don't match
  Check that ORBYN_KS_TLS_CERT and ORBYN_KS_TLS_KEY are a pair.

error: the key service can't listen on 10.0.0.5:8443
  Another program may be using that port, or the address isn't one this machine has.
  Choose another with ORBYN_KS_INTERNAL_BIND.

error: ORBYN_KS_PUBLIC_BIND is not a valid address
  Use host:port, for example 127.0.0.1:8480.

error: the key service can't listen on 127.0.0.1:8480
  Another program may be using that port, or the address isn't one this machine has.
  Choose another with ORBYN_KS_PUBLIC_BIND.

error: ORBYN_KS_CLIENT_IP_HEADER is not a header name
  Use a header name such as cf-connecting-ip.
  Set it only if your ingress sets this header and removes it from outside requests.

error: the key service can't watch for the reload signal
  The operating system refused to install the signal handler. Start the service from a service manager or a normal shell, then try again.</pre></div>''')
K_RELOAD = bare('''<div class="cmp"><h5>Key service: reload on SIGHUP</h5><span class="spec">Log lines, written by tracing, never to stderr. Trigger: the service receives SIGHUP.</span>
<pre class="mtext">Log lines (tracing, never stderr), on the reload signal (SIGHUP):
info: reloaded the certificates
warn: could not reload the certificates, still using the old ones
  (the warning names the setting whose file could not be read, for example ORBYN_KS_TLS_KEY)</pre></div>''')
K_PUBLISHER = bare('''<div class="cmp"><h5>Key service: head publisher start-up</h5><span class="spec">stderr, exit status 1. Trigger: the head publisher settings are wrong. From the next engine change. The service takes no log public key: the log key lives in the HSM.</span>
<pre class="mtext">error: a witness URL is not a valid https address (ORBYN_KS_WITNESSES)
  Use an https address. Plain http is allowed only on a loopback address in development.

error: a witness key is not 64 hex digits (ORBYN_KS_WITNESS_KEYS)
  Give each witness public key as 64 hex digits.

error: the number of witness keys does not match the number of witness URLs
  Give one key for each URL, in the same order.

error: a witness key is pinned twice (ORBYN_KS_WITNESS_KEYS)
  Remove the duplicate.

error: the witness threshold must be more than half of the witnesses (ORBYN_KS_WITNESS_THRESHOLD)
  With 3 witnesses it must be at least 2.

error: the log key isn't in the HSM (ORBYN_KS_LOG_KEY_VERSION)
  Run init-log-key to create log key 1, or set ORBYN_KS_LOG_KEY_VERSION to a version the HSM has.

error: ORBYN_KS_HEAD_INTERVAL_SECS is out of range
  Use a value from 60 to 900 seconds.</pre></div>''')
K_INITLOG = bare('''<div class="cmp"><h5>Key service: init-log-key</h5><span class="spec">Success goes to stdout with exit status 0; errors go to stderr with exit status 1. Trigger: first run, or run twice. It shares the HSM errors of init (module unreachable, bad slot, PIN refused, HSM error). The key shown is made up.</span>
<pre class="mtext">Created log key 1. Public key:
0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
This is the only time the public key is printed. Save it.

(stdout, exit status 0)

error: log key 1 already exists
  Nothing was changed.

error: the HSM can't be reached (ORBYN_HSM_MODULE)
  Check that the module path exists and the HSM is connected, then try again.

error: the HSM refused to log in (ORBYN_HSM_PIN)
  Check the PIN. It is never printed, and too many wrong tries can lock the slot.</pre></div>''')
K_CONFIG = bare('''<div class="cmp"><h5>Key service: missing settings and bad commands</h5><span class="spec">stderr, exit status 1. Trigger: a required setting is not set or is not valid, or the command line is wrong. Values are never printed.</span>
<pre class="mtext">error: ORBYN_KS_INTERNAL_BIND is not set
  Set it to the address to listen on, for example 10.0.0.5:8443.

error: ORBYN_KS_INTERNAL_BIND is not a valid address
  Use host:port, for example 10.0.0.5:8443.

The general pattern for any other required setting:
error: ORBYN_KS_TLS_CERT is not set
  Set it in the environment. Run orbyn-keyservice --help to see what it does.

error: ORBYN_HSM_SLOT is not set
  Set it in the environment. Run orbyn-keyservice --help to see what it does.

error: no command given
  Run orbyn-keyservice --help to see the commands.

error: unknown command 'frobnicate'
  Run orbyn-keyservice --help to see the commands.</pre></div>''')
KS_GROUP = ("Key service", [
 ("ks-help", "Help text: commands", "The top-level help: what the key service is, and its four commands, serve, migrate, init and init-log-key.", K_HELP),
 ("ks-help-settings", "Help text: settings", "One line per environment variable, with the head publisher settings and the public API settings in their own blocks. Only the identity version has a default. The PIN and database addresses are marked as never printed.", K_HELP_SET),
 ("ks-init", "init", "What init prints on success, and its errors, including HSM login and device errors. The public key is made up.", K_INIT),
 ("ks-init-log-key", "init-log-key", "Makes log key 1 in the HSM and prints its public key once. Its help line is in ks-help.", K_INITLOG),
 ("ks-config-errors", "Missing settings and bad commands", "A required setting that is not set or not valid, no command, and an unknown command.", K_CONFIG),
 ("ks-migrate", "migrate errors", "Database and runtime-role errors, and the migration states: failed, changed after it was applied, file missing, did not finish. Each hint gives the next step.", K_MIGRATE),
 ("ks-serve", "serve start-up errors", "Everything that can stop serve before it listens, including the public API address (checked before anything is bound) and the client address header. One message per file, named by its setting.", K_SERVE),
 ("ks-reload", "Reload on SIGHUP", "A success line and a failure line, in the log, not stderr.", K_RELOAD),
 ("ks-publisher", "Head publisher start-up errors", "Errors for the head publisher settings. Plain http is allowed only on a loopback address in development; the log key is chosen by version, never given as a public key.", K_PUBLISHER),
])

EMAIL_GROUP = ("Emails", [
 ("em-rules", "How Orbyn email works", "Every email is sent as HTML and plain text together; clients pick one. The HTML is one column, 560px wide, system fonts, no images or tracking, and reads in dark mode because it uses only text colour on the client’s background plus one filled button. Times are in UTC and say so, because the server doesn’t know the reader’s time zone. Links carry tokens after #, so opening a link never acts by itself. From: the ORBYN_MAIL_FROM setting, for example Orbyn &lt;hello@orbyn.dev&gt;.", bare('<p class="t2" style="margin:0">One rule per email: one purpose, the subject says it, the first line repeats it, and the only button does it.</p>')),
 ("em-code", "Verification code", "The code is in the subject so it shows on a lock screen; it only finishes a sign-up. No expired email: an expired code just fails in the app with the wrong-code message, so we don’t send mail about it.", E_CODE),
 ("em-exists", "Sign-up with an email that already has an account", "Says what happened and when, gives the way in, and reassures without alarming. No details about who tried.", E_EXISTS),
 ("em-delete", "Account will be deleted", "Matches the Delete account flow: the date and time in UTC, one Cancel deletion button that works once without signing in, the other ways to cancel, and what to do if it wasn’t them.", E_DELETE),
 ("em-delete-local", "Account will be deleted, no account site", "When ORBYN_ACCOUNT_URL isn’t set (a self-hosted server without the account site): no button or link. It names where to cancel inside the app and points device checks to Settings › Account › Devices.", E_DELETE_LOCAL),
 ("em-exists-local", "Sign-up with an existing email, no account site", "No Sign in button: it tells them to open Orbyn and sign in with the address instead of creating a new account.", E_EXISTS_LOCAL),
 ("em-ops", "Operator start-up errors", "Operators running Orbyn are users too. Each message names the variable, the path and the cause, then the fix.", E_OPS),
 ("em-ops-smtp", "Certificate library, SMTP address and log lines", "More operator messages in the same shape: an error line plus hint lines. Credentials are never printed: both the user and the password show as ***, because some providers use an API token as the username. The log line carries the job id and reason, never the address or body.", E_OPS3),
 ("em-ops-config", "SMTP address, TLS and companion settings", "Five TLS messages, one per cause, because each has a different fix; the library refusal; and the four missing-setting errors. Same shape: an error line plus hint lines.", E_OPS4),
 ("em-ops-more", "More certificate-file checks", "Not PEM, a private key instead of a certificate, a server certificate instead of a CA, and an expired CA (a warning; the server still starts).", E_OPS2),
 ("em-ops-log-codes", "Staging only: codes in the log", "ORBYN_MAIL=log-codes writes each message's address and code to the server log so sign-up can be tested on staging. The warning says plainly that codes are being written to the log, that no email is sent, and that this is for staging only. Never enable it on production.", E_OPS5),
 ("em-ops-log-codes-refused", "Staging only: when it refuses to start", "Four refusals, one per cause, each with the setting to change: ORBYN_ENV isn't staging, ORBYN_SIGNUP isn't invite, the account URL or allowed origins name a production host (the message names the host it found), or ORBYN_AUTH_SETUP is missing so the worker could not open messages.", E_OPS6),
])

# ---------- Start over: delete an empty account by email (inserted after the Emails block) ----------
INVITE_CODE = "K7QM-2XWH-9QXA-LC2D"
INVITE_ERR = "This invite code didn’t work. Check it and try again."

def su_invite(state, w="420px"):
    val = "" if state == "default" else INVITE_CODE
    fstate = {"error": "error", "checking": "disabled", "limited": "disabled"}.get(state, "")
    hint = INVITE_ERR if state == "error" else ""
    fld = field("Invite code", val, placeholder="XXXX-XXXX-XXXX-XXXX", state=fstate, hint=hint, mono=True)
    banner = ""
    if state == "limited":
        banner = '<div class="banner warn" style="font-size:12.5px">' + ic("clock", style="color:var(--amber-text)") + 'Too many tries. Try again later.</div>'
    if state == "network":
        banner = '<div class="banner warn" style="font-size:12.5px">' + ic("alert", style="color:var(--amber-text)") + 'Couldn’t check the code. Nothing was changed.</div>'
    if state == "checking":
        action = btn('<i class="spin" style="width:13px;height:13px"></i>Checking…', kind="btn lg dis", style="justify-content:center")
    elif state == "network":
        action = btn("Try again", kind="btn lg", style="justify-content:center")
    elif state in ("default", "limited"):
        action = btn("Continue", kind="btn lg dis", style="justify-content:center")
    else:
        action = btn("Continue", kind="btn lg", style="justify-content:center")
    return f'''<div class="authcard" style="width:{w};gap:12px">{su_step(1)}<b style="font-weight:500;font-size:18px;color:var(--t1)">Orbyn is invite-only for now</b>{banner}{fld}<span class="t3" style="font-size:12px">Paste it with or without dashes.</span>{action}<span class="t3" style="font-size:12px">Already have an account? <span class="link">Sign in</span></span><span class="t3" style="font-size:12px;text-decoration:underline">Use without an account</span></div>'''

def su_email(w="420px"):
    return f'''<div class="authcard" style="width:{w};gap:12px">{su_step(2)}{status("Invite accepted", "ok")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Create your account</b>{field("Name (optional)", "", placeholder="What should we call you?")}{field("Email", "sam@example.com")}{field("Password", "••••••••••", hint="Your password never leaves this device. Orbyn checks it without ever seeing it. We email a code to confirm your address.")}<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;opacity:.9">{ghost("Continue with a passkey", "key", kind="ghost dis")}{status("Planned","neutral")}<span class="t3" style="font-size:12px">Not available yet.</span></span>{btn("Continue with a password", kind="btn lg", style="justify-content:center")}<span class="t3" style="font-size:12px">Already have an account? <span class="link">Sign in</span></span></div>'''

def su_rejected(w="400px"):
    return f'''<div class="authcard" style="width:{w};gap:12px">{su_step(3)}<b style="font-weight:500;font-size:18px;color:var(--t1)">Check your email</b><div class="banner warn" style="font-size:12.5px">{ic("alert", style="color:var(--amber-text)")}<span>{INVITE_ERR}</span><div class="end">{ghost("Back to the form", kind="ghost sm")}</div></div><span class="t2">We sent a 6-digit code to sam@example.com. It works for 30 minutes.</span>{code_boxes("482913")}{btn("Verify", kind="btn lg dis", style="justify-content:center")}</div>'''

def su_win(card):
    return win("", f'<div class="public">{card}</div>', url="account.orbyn.dev/sign-up")

def su_phone(*cards):
    return phones(*[phone(None, None, f'<div style="padding:20px 4px">{c}</div>') for c in cards])

SU_GROUP = ("Sign up: invite code", [
 ("su-invite-default", "Invite code (step 1 of 4)", "The first beta is invite-only. The invite code is its own first step, before the email is asked, so an error can never show anything about an email. Format XXXX-XXXX-XXXX-XXXX (16 characters); pasting with or without dashes, in any case, works, and the field turns it into upper case with dashes. Continue is disabled until the code is complete. There is no way to ask for a code here: how invites are given out is not decided. Sign in and Use without an account stay. The code is checked here without being spent; it is consumed when the account is created (contract confirmed). Open sign-up (no invite step) is not shown in the apps: the planner always shows the invite step, and the engine answers any well-formed code in open mode.", su_win(su_invite("default"))),
 ("su-invite-filled", "Invite code, filled", "A full code is typed or pasted; Continue is enabled.", su_win(su_invite("filled"))),
 ("su-invite-checking", "Invite code, checking", "Continue shows a spinner and “Checking…” and the field is disabled. With reduced motion the spinner is a still ring.", su_win(su_invite("checking"))),
 ("su-invite-error", "Invite code that can’t be used", "ONE state for an unknown, used, expired or revoked code: the field turns red and says “This invite code didn’t work. Check it and try again.” The server gives one answer on purpose, so a reply never shows whether a code exists, and the text stays the same even if a cause could be told apart.", su_win(su_invite("error"))),
 ("su-invite-limited", "Invite code, too many tries", "After 10 failed codes in an hour: a neutral banner “Too many tries. Try again later.” with the field and Continue disabled. No wait time is shown because the engine gives none.", su_win(su_invite("limited"))),
 ("su-invite-network", "Invite code, couldn’t check", "The check could not reach Orbyn: “Couldn’t check the code. Nothing was changed.” with Try again.", su_win(su_invite("network"))),
 ("su-invite-email", "Email and password (step 2 of 4)", "After an accepted code, the existing email and password step shows a small “Invite accepted” chip. Signing up with an email that already has an account keeps the existing non-revealing “Check your email” answer; nothing here shows whether an email has an account.", su_win(su_email())),
 ("su-invite-rejected-later", "Code rejected after step 1", "The rare case where the invite was spent by another sign-up in the meantime and the account can’t be created: the person stays on the step they are on, with a banner above it in the same words as the step 1 error, and “Back to the form” returns to step 1. Shown here on step 3, the six-box code step.", su_win(su_rejected())),
 ("su-invite-phone", "Invite code on a phone", "Default, the can’t-be-used error and too many tries, at phone width. The form is full width and Continue sits under the field.", su_phone(su_invite("default", "100%"), su_invite("error", "100%"), su_invite("limited", "100%"))),
])

INV_HELP = bare('''<div class="cmp"><h5>Invites: --help</h5><span class="spec">stdout, exit status 0</span>
<pre class="mtext">Manages invite codes for the beta.

Usage: orbyn invite &lt;COMMAND&gt;

Commands:
  create  Create invite codes
  list    List invites and their status
  revoke  Revoke an invite
  help    Print this message or the help of a command

Options:
  -h, --help  Print help

Usage: orbyn invite create [OPTIONS]

Options:
  --count &lt;N&gt;          How many invites to create (at most 100)
  --expires-days &lt;D&gt;  Days until they expire (at most 90)
  --label &lt;TEXT&gt;      A short note to find them later. Up to 100 characters; it can’t contain @
  -h, --help          Print help</pre></div>''')

INV_CREATE = bare('''<div class="cmp"><h5>Invites: create</h5><span class="spec">Success goes to stdout with exit status 0; errors go to stderr with exit status 1. Each code is shown once and is not stored in a readable form. The codes and ids are made up.</span>
<pre class="mtext">Created 1 invite. The code is shown once. Save it now.
7f3a  K7QM-2XWH-9QXA-LC2D

(one invite: no --count, or --count 1)

Created 3 invites. Each code is shown once. Save them now.
7f3a  K7QM-2XWH-9QXA-LC2D
a91c  4TPV-8RNE-ZB3J-6MWF
c4e8  H2KY-7DQS-R8NU-3GLC

(stdout, exit status 0)

error: --label can’t contain @
  Use a short note that doesn’t name a person, such as a batch name.

error: --label must be 100 characters or fewer
  Use a shorter note.</pre></div>''')

INV_LIST = bare('''<div class="cmp"><h5>Invites: list</h5><span class="spec">stdout, exit status 0. Status is Active, Used, Expired or Revoked. Codes are never listed.</span>
<pre class="mtext">id    created  expires  label    status
7f3a  3 Nov    17 Nov   batch-1  Active
a91c  3 Nov    17 Nov   batch-1  Used
5d02  1 Nov    8 Nov    friends  Expired
c4e8  2 Nov    16 Nov   batch-2  Revoked

No invites yet.   (shown instead of the table when there are none)</pre></div>''')

INV_REVOKE = bare('''<div class="cmp"><h5>Invites: revoke</h5><span class="spec">Success goes to stdout with exit status 0; the error goes to stderr with exit status 1.</span>
<pre class="mtext">Revoked invite 7f3a.

(stdout, exit status 0)

error: no invite with id 7f3a
  Run orbyn invite list to see the ids.</pre></div>''')

INV_USAGE = bare('''<div class="cmp"><h5>Invites: usage errors</h5><span class="spec">stderr, exit status 1. Trigger: the command line is wrong. These replace printing the whole help. One message per flag covers zero, a value that is not a number and a value over the limit. The two label errors are separate: length (100 characters) and the @ character.</span>
<pre class="mtext">error: no command given
  Use create, list or revoke. Run orbyn invite --help to see how.

error: unknown command 'frobnicate'
  Use create, list or revoke. Run orbyn invite --help to see how.

error: --count must be a whole number from 1 to 100
  Leave it out to create one invite.

error: --expires-days must be a whole number from 1 to 90
  Give a number of days, for example 30.

error: revoke needs an invite id
  Run orbyn invite list to see the ids, then orbyn invite revoke &lt;id&gt;.

error: unknown option '--frob'
  Run orbyn invite --help to see the options.

error: --label needs a value
  Give a short note, for example --label batch-1.

error: unexpected argument 'extra'
  Run orbyn invite --help to see how to use it.

error: --label must be 100 characters or fewer
  Use a shorter note.</pre></div>''')

INV_DB = bare('''<div class="cmp"><h5>Invites: database error</h5><span class="spec">stderr, exit status 1. Trigger: create, list or revoke cannot reach the database. The name in brackets is the setting the command read: the main engine reads only DATABASE_URL. The password is never printed, and neither is the rest of the address.</span>
<pre class="mtext">error: the database can't be reached (DATABASE_URL)
  Check the host, port and credentials in that setting, and that the database is running. The setting is never printed.</pre></div>''')

INV_GROUP = ("Invites", [
 ("inv-help", "Help text", "The invite commands: create, list and revoke, with the limits in the option lines.", INV_HELP),
 ("inv-create", "create", "Prints each new code once, in singular wording for one invite and plural for several. Two label errors, kept separate: one for a label containing @ and one for a label longer than 100 characters. For --count and --expires-days one message each covers zero, a value that is not a number, and a value over the limit (1 to 100 and 1 to 90); see inv-usage-errors.", INV_CREATE),
 ("inv-list", "list", "One row per invite: id, created, expires, label and status. Codes are never listed. An empty list says so.", INV_LIST),
 ("inv-revoke", "revoke", "Revokes an invite by id; an unknown id says so and points to list.", INV_REVOKE),
 ("inv-usage-errors", "Usage errors", "No command, an unknown command, a count or an expiry that is 0, not a number or over the limit (one message each), a revoke without an id, an unknown option, --label without a value, an extra argument and a label longer than 100 characters: each one error line and a hint, instead of the whole help.", INV_USAGE),
 ("inv-db-error", "Database error", "When the database can't be reached the operator sees one line naming the setting the command read, without the password or the address.", INV_DB),
])

def so_card(w="440px"):
    return f'''<div class="authcard" style="width:{w};gap:12px">{ic("alert", sm=False, style="width:22px;height:22px;color:var(--red)")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Your account was created, but this browser can’t keep its keys</b>
<span class="t2">sam@example.com now has an Orbyn account, but its keys couldn’t be held in this browser, so you can’t use it here.</span>
<span class="t3" style="font-size:12.5px">Nothing is stored in the account yet, so nothing is lost. You can delete this empty account and sign up again.</span>
<div style="display:flex;flex-direction:column;gap:8px">{btn("Start over", kind="btn lg", style="justify-content:center")}<span class="t4" style="font-size:12px;text-align:center">If this account can be deleted this way, we’ll email sam@example.com a link. It only works because the account is empty.</span></div>
<div style="border-top:1px solid var(--line);padding-top:10px;display:flex;gap:10px;align-items:center"><span class="t3" style="font-size:12.5px;flex:1">Something else wrong? Email <span class="mono t1">hello@orbyn.dev</span></span>{ghost("Copy address", "copy", kind="ghost sm")}</div></div>'''
so_card_win = win("", f'<div class="public">{so_card()}</div>', url="account.orbyn.dev/sign-up")

def so_check(state="sent"):
    body = {"sent": ("Check your email", "If this account can be deleted this way, we’ve sent a link to sam@example.com. It works once and expires in 24 hours.", '<span class="t3" style="font-size:12.5px">Send a new link in 0:42</span>', None),
            "limited": ("Check your email", "If this account can be deleted this way, we’ve sent a link to sam@example.com. It works once and expires in 24 hours.", '<span class="t4" style="font-size:12.5px">Send a new link · not available right now</span>', '<div class="banner warn" style="font-size:12.5px">' + ic("clock", style="color:var(--amber-text)") + 'You’ve asked for several links. Try again later, or check your spam folder.</div>')}[state]
    t, d, r, extra = body
    return f'''<div class="authcard" style="width:420px;gap:12px"><b style="font-weight:500;font-size:18px;color:var(--t1)">{t}</b><span class="t2">{d}</span>{extra or ""}{r}<span class="link" style="font-size:12.5px">Back to sign in</span></div>'''
so_check_win = win("", '<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:18px;align-content:center">' + "".join(f'<div style="display:flex;flex-direction:column;gap:6px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{so_check(s)}</div>' for s in ["sent","limited"]) + '</div>', url="account.orbyn.dev/sign-up", style="height:700px")

E_SO = mail_frame("Delete your unused Orbyn account",
 '<h1>Delete your empty Orbyn account</h1><p>You asked to delete the Orbyn account sam@example.com so you can sign up again. It has nothing stored in it.</p><a class="mbtn" style="background:var(--danger-bg);color:#fff">Delete this account</a><p class="mq">The button works once and expires in 24 hours. It doesn’t need you to sign in. It only deletes an account with nothing stored in it. If the account has anything in it, nothing is deleted.</p><p class="mq">If you didn’t ask for this, ignore this email. Nothing happens unless the button is pressed.</p>',
 "Delete your unused Orbyn account\\n\\nYou asked to delete the Orbyn account sam@example.com so\\nyou can sign up again. It has nothing stored in it.\\n\\nDelete this account:\\nhttps://account.orbyn.dev/delete-unused#…\\n\\nThis link works once and expires in 24 hours. It doesn't need\\nyou to sign in. It only deletes an account with nothing\\nstored in it. If the account has anything in it, nothing\\nis deleted.\\n\\nIf you didn't ask for this, ignore this email. Nothing\\nhappens unless the link is opened and the button pressed.\\n\\n--\\nSent by Orbyn because of an action on your account.\\nYou can reply to this email. Orbyn never asks for your\\npassword or codes by email.")

E_SO_LOCAL = mail_frame("Delete your unused Orbyn account",
 '<h1>Your empty Orbyn account</h1><p>You asked to delete the Orbyn account sam@example.com so you can sign up again. It has nothing stored in it.</p><p>This server has no account site, so there’s no link. Ask whoever runs this server to delete the empty account sam@example.com. Then sign up again.</p><p class="mq">If you didn’t ask for this, you can ignore this email.</p>',
 "Your empty Orbyn account\\n\\nYou asked to delete the Orbyn account sam@example.com so\\nyou can sign up again. It has nothing stored in it.\\n\\nThis server has no account site, so there's no link. Ask\\nwhoever runs this server to delete the empty account\\nsam@example.com. Then sign up again.\\n\\nIf you didn't ask for this, you can ignore this email.\\n\\n--\\nSent by Orbyn because of an action on your account.\\nYou can reply to this email. Orbyn never asks for your\\npassword or codes by email.")

def so_land(state):
    icon_ok = ic("ok", sm=False, style="width:24px;height:24px")
    icon_info = ic("info", sm=False, style="width:24px;height:24px")
    icon_err = ic("alert", sm=False, style="width:24px;height:24px;color:var(--red)")
    t, d, a, i = {
     "ready": ("Delete this empty account?", "This account has nothing stored in it. Deleting it lets you sign up again. Only an empty account can be deleted this way. If you signed up with an invite code, deleting this account may release the code so you can use it again.", f'<div style="display:flex;gap:8px">{ghost("Cancel")}{btn("Delete this account", kind="danger")}</div>', icon_info),
     "loading": ("Checking your link", "This takes a moment.", "", '<i class="spin" style="width:20px;height:20px"></i>'),
     "deleted-released": ("Account deleted", "Your invite code works again. You can use it to sign up once more. It keeps its original expiry.", btn("Sign up again"), icon_ok),
     "deleted-not-released": ("Account deleted", "The account was deleted. No invite code was released.", btn("Sign up again"), icon_ok),
     "expired": ("This link doesn’t work any more", "It may have been used already, or it may have expired after 24 hours. Go back to sign-up and choose Start over to get a new one.", btn("Back to sign-up"), icon_info),
     "notempty": ("This account can’t be deleted this way", "Something has been stored in it, or a device now holds its keys. Nothing was deleted. To delete it, sign in and use Settings › Account › Delete account, or email hello@orbyn.dev.", f'<div style="display:flex;gap:8px">{btn("Sign in")}{ghost("Copy address", "copy")}</div>', icon_info),
     "error": ("Couldn’t delete the account", "Orbyn didn’t answer, so nothing changed. The account still exists.", btn("Try again"), icon_err),
     "limited": ("Too many tries", "Wait a while, then try again.", "", ic("clock", sm=False, style="width:24px;height:24px")),
    }[state]
    return f'<div class="authcard" role="status" style="width:400px;gap:10px;align-items:flex-start">{i}<b style="font-weight:500;font-size:18px;color:var(--t1)">{t}</b><span class="t2">{d}</span>{a}</div>'

so_land_win = win("", '<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:20px;align-content:center">' + "".join(f'<div style="display:flex;flex-direction:column;gap:8px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{so_land(s)}</div>' for s in ["ready","loading","deleted-released","deleted-not-released","expired","notempty","error"]) + '</div>', url="account.orbyn.dev/delete-unused#…", style="height:1240px")

so_phone = phones(
  phone(None, None, f'<div style="padding:20px 4px">{so_card("100%")}</div>'),
  phone(None, None, f'<div style="padding:30px 4px;display:flex;flex-direction:column;gap:12px"><span class="mono t4" style="font-size:11px">account.orbyn.dev/delete-unused</span>{so_land("ready").replace("width:400px","width:100%")}{so_land("limited").replace("width:400px","width:100%")}</div>'),
  phone(None, None, f'<div style="padding:30px 4px;display:flex;flex-direction:column;gap:12px">{so_land("deleted-released").replace("width:400px","width:100%")}{so_land("expired").replace("width:400px","width:100%")}</div>'),
)

so_land_limited_win = win("", f'<div class="public">{so_land("limited")}</div>', url="account.orbyn.dev/delete-unused#…")

SO_GROUP = ("Start over: delete an empty account", [
 ("so-card", "Account created, browser can’t keep its keys", "Anh chose delete by email. The card gains a primary Start over, with the line that only an empty account can be deleted this way and that nothing else is removed. The hello@orbyn.dev line stays for any other stuck case.", so_card_win),
 ("so-check", "Check your email", "After Start over, the same answer whether or not anything was sent, so nobody can tell if an account exists: “If this account can be deleted this way, we’ve sent a link…”. It works once and expires in 24 hours. Resend has a 60-second countdown and an amber limit state with no wait time. The account already exists and its address is fixed, so there is no Change email: a quiet Back to sign in link replaces it. The invite comes back only when the emailed link is used. The person sees this same screen whether or not the server has an account site (the page cannot tell).", so_check_win),
 ("so-email", "The email", "Subject “Delete your unused Orbyn account”. One red button, a note that only an empty account is deleted and nothing else, and a line for anyone who didn’t ask. HTML and plain text, sent from Orbyn <hello@orbyn.dev>.", E_SO),
 ("so-email-local", "The email without an account site", "No link when ORBYN_ACCOUNT_URL is unset: it says to ask whoever runs the server to delete the empty account, then sign up again. The person sees the same Check your email screen either way (so-check).", E_SO_LOCAL),
 ("so-landing", "The link’s landing page and its states", "account.orbyn.dev/delete-unused#…: ready (a confirm step: Cancel first and a red Delete this account last, the confirm last as in every other dialog, so a mail scanner opening the link deletes nothing; it says that deleting may release an invite code, in words that are true whether or not the account had one), loading, deleted with the invite released once (“Your invite code works again. You can use it to sign up once more. It keeps its original expiry.”), deleted with nothing released (“The account was deleted. No invite code was released.”), one state for a link that doesn’t work any more (used or expired, which the engine answers the same way), can’t be deleted this way (something was stored, or a device holds keys; kept separate on purpose, because only someone holding a valid mailed token sees it), and an error that leaves the account in place. The token is in the fragment. The page asks the engine to check again that the account is still empty before it deletes. The page holds only the token, not the address, so it never shows an email address: “This account has nothing stored in it.”", so_land_win),
 ("so-landing-limited", "The link’s landing page, too many tries", "When the engine answers 429 on the delete page: a neutral state, “Too many tries. Wait a while, then try again.”, with no action. “Orbyn didn’t answer…” is for network and server errors only, never for a rate limit. A phone version is in so-phone.", so_land_limited_win),
 ("so-done-released", "Done: invite released", "The deleted account had been created with an invite code that is now released once: “Your invite code works again. You can use it to sign up once more. It keeps its original expiry.” The engine reports which done screen to show in its answer to the confirm step. A second start-over does not release the code again.", win("", f'<div class="public">{so_land("deleted-released")}</div>', url="account.orbyn.dev/delete-unused#…")),
 ("so-done-not-released", "Done: no invite released", "The account never had an invite, or it was released before: “The account was deleted. No invite code was released.” Which screen shows comes from the engine’s answer to the confirm step.", win("", f'<div class="public">{so_land("deleted-not-released")}</div>', url="account.orbyn.dev/delete-unused#…")),
 ("so-phone", "Start over on a phone", "The card, the landing page, and the deleted, expired and too-many-tries states at phone width.", so_phone),
])

groups = [
 ("account.orbyn.dev", [
  ("overview", "Overview", "Plan, devices, protection and your apps at a glance. The only amber is what needs Sam: a missing recovery key. Planned, not built: recovery keys and recovery contacts come with Advanced protection and account recovery, which are Planned. Build this screen only when they exist (data-gated).", overview),
  ("devices", "Devices", "Every trusted device across all four apps, with the apps each one runs. Removing one signs it out everywhere.", devices),
  ("remove-device", "Remove a device", "Says what happens to the device and how it can come back. Planned, not built: recovery keys and recovery contacts come with Advanced protection and account recovery, which are Planned. Build this screen only when they exist (data-gated).", remove_dlg),
  ("approve-sign-in", "Approve a new sign-in", "A new device asks a trusted one. Matching codes on both screens.", approve),
  ("protection", "Data protection", "One choice for the whole account. Standard by default; Advanced on every paid plan.", protection),
  ("advanced-flow", "Turn on Advanced protection", "Three steps: explain, save the recovery key, confirm on a trusted device. The confirm step states the backup limit; see pv-advanced-confirm. Planned, not built: recovery keys and recovery contacts come with Advanced protection and account recovery, which are Planned. Build this screen only when they exist (data-gated).", adv_flow),
  ("recovery", "Recovery", "Trusted devices, a recovery key, a recovery contact and email, each with its status. Planned, not built: recovery keys and recovery contacts come with Advanced protection and account recovery, which are Planned. Build this screen only when they exist (data-gated).", recovery),
  ("recover", "Recover with a key", "The error says exactly what is wrong with the key. Planned, not built: recovery keys and recovery contacts come with Advanced protection and account recovery, which are Planned. Build this screen only when they exist (data-gated).", recover_flow),
  ("connected", "Connected apps and grants", "Every Orbyn app, outside agent, CLI and calendar that can use the account, with what it can do.", connected),
  ("grant", "A grant in detail", "Toggles per permission and a log of what the app actually did.", grant_detail),
  ("billing", "Plan and billing", "Free, Plus, Pro and Family on one page, with the current plan marked. Teams shows as Planned.", billing),
  ("payment-failed", "Payment failed", "Says what still works, until when, and that nothing is deleted.", pay_failed),
  ("family", "Family", "The organiser manages people and the plan, never what anyone stores.", family),
  ("account-states", "Empty, loading and offline", "The account site needs a connection; the apps never do.", states),
 ]),
 DEL_GROUP,
 SU_GROUP,
 PROT_GROUP,
 EMAIL_GROUP,
 WITNESS_GROUP,
 KS_GROUP,
 INV_GROUP,
 SO_GROUP,
 ("Connected-app consent", [
  ("consent", "Consent screen", "One screen any app or agent opens to ask for access. Scopes are ticked one by one, with plain words for each.", consent),
  ("consent-edge", "Unknown app and Advanced protection", "An unchecked app gets an amber warning. With Advanced protection, a trusted device must approve before the grant exists.", consent2),
 ]),
 ("Orbyn launcher", [
  ("launcher", "Launcher in the menu bar", "One install that adds, updates and signs in every Orbyn app. Updates show as a line per app.", launch1),
  ("launcher-first", "First run and update failed", "First run offers each app; Studio shows its Beta label. A failed update says why and offers Retry.", launch2),
  ("launcher-sign-in", "Sign in once", "One sign-in on the Mac signs every Orbyn app in.", launch_sign),
 ]),
 ("Phone", [
  ("phone", "Account, approval and consent on a phone", "The account site at phone width: a list of sections, a full-screen approval, and the consent screen.", ph_acct),
 ]),
]

open("/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/account.html", "w").write(page(
 "Orbyn Account Designs",
 "The surfaces every Orbyn app shares: account.orbyn.dev (devices, protection, recovery, connected apps and billing), the connected-app consent screen and the Orbyn launcher. Same tokens and components as the Planner and Engineer designs.",
 groups,
 "Sample data, not a real account. Windows drawn at 1160 by 700, phones at 390 by 780. Prices from the Monetization Plan: Free, Plus $4, Pro $12, Family $7, Teams later. Scroll each window sideways on a narrow screen.", css + PROT_CSS + EMAIL_CSS))
print("ok")
