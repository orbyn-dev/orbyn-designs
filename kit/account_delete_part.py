# ---------- Delete account (inserted into account.py) ----------
DEL_DATE = "Saturday 14 November"
def amber_lab(t="Needs you"):
    return f'<span style="display:inline-flex;gap:7px;align-items:center;color:var(--amber-text);font-weight:500;font-size:12px"><span class="dot amber"></span>{t}</span>'

def grace_banner(days=7):
    return (f'<div class="banner warn" role="status">{amber_lab("Deletion scheduled")}<span>Your Orbyn account and everything in it will be deleted on {DEL_DATE}, in {days} days.</span>'
            f'<div class="end">{btn("Cancel deletion", kind="btn sm")}</div></div>')

def _p_side(active):
    items = [("Today","home",None,False),("Tasks","check","2 due",True),("Calendar","cal",None,False),("Booking","calcheck",None,False),("Lists","list",None,False),("Projects","folder",None,False),("Notifications","bell","2",False)]
    return side([dict(label=l, icon=i, on=(l==active), n=n, amber=a) for l,i,n,a in items], search="Search or add", bottom=nav("Settings","gear", on=True))

def planner_settings(row, banner=""):
    body = ph("Settings · Account", "Sam Arden · sam@example.com") + f'''<div class="pad" style="max-width:760px">{banner}
{srow("Name", "Sam Arden", ghost("Edit", kind="ghost sm"))}
{srow("Email", "sam@example.com · verified", ghost("Change", kind="ghost sm"))}
{srow("Devices", "3 trusted devices", ghost("Manage", kind="ghost sm"))}
{srow("Export your data", "Everything in Planner as JSON and calendar files", ghost("Export", kind="ghost sm"))}
{row}</div>'''
    return win("Settings", body, app="Orbyn Planner", sidebar=_p_side(None))

DEL_ROW = srow("Delete account", "Deletes your Orbyn account and its data in every Orbyn app, after 7 days.", ghost("Delete account…", kind="ghost sm", style="color:var(--red)"))
DEL_ROW_GRACE = srow(f'Deletion scheduled for {DEL_DATE}', "Everything still works until then. Cancel any time.", btn("Cancel deletion", kind="btn sm"))

def acct_overview_with(row, banner=""):
    return acct("Overview", ph("Account", "Sam Arden · Plus") + f'<div class="pad" style="max-width:820px">{banner}{srow("Plan","Plus · renews 1 Dec",ghost("Manage", kind="ghost sm"))}{srow("Export your data","Every Orbyn app, as open files",ghost("Export", kind="ghost sm"))}{row}</div>')

LOSE = [("pl","Orbyn Planner","148 tasks, 12 lists, 3 projects, 4 calendars"),("no","Orbyn Notes","64 notes, 2 study decks, journal"),("st","Orbyn Studio","Projects stored in Orbyn. Files on your Mac stay."),("en","Orbyn Engineering","Memory and synced settings. Repositories stay.")]

def del_dialog(typed="", phone_=False):
    match = typed == "sam@example.com"
    lose = "".join(f'<div class="scope2">{appi(k)}<div><b>{n}</b><small>{d}</small></div></div>' for k,n,d in LOSE)
    fld = field("Type your email to confirm", typed, placeholder="sam@example.com", state="focus" if typed and not match else "")
    confirm = btn("Delete account", kind="danger" + (" lg" if phone_ else "") + ("" if match else ""), style=("" if match else "opacity:.45"))
    cancel = ghost("Cancel", kind="ghost" + (" lg" if phone_ else ""), style="outline:2px solid var(--t1);outline-offset:2px")
    return f'''<div class="dlg" role="alertdialog" aria-labelledby="dt" style="width:{"100%" if phone_ else "480px"};gap:12px"><h4 id="dt">Delete your Orbyn account?</h4>
<p>Your account will be deleted on <b style="color:var(--t1);font-weight:500">{DEL_DATE}</b>, 7 days from now. Until then everything keeps working, and you can cancel from Settings or from the email we send.</p>
<div style="display:flex;flex-direction:column">{lose}</div>
<p style="font-size:12.5px">After {DEL_DATE}, it is gone from Orbyn’s servers and from every device the next time it opens. This can’t be undone. Your Plus plan stops renewing today. <span class="link">Export your data first</span></p>
{fld}
<div class="acts" style="{"flex-direction:column-reverse;align-items:stretch" if phone_ else ""}">{cancel}{confirm}</div></div>'''

def scheduled_card():
    return f'''<div class="authcard" style="width:440px;gap:12px">{ic("clock", sm=False, style="width:22px;height:22px")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Deletion scheduled</b>
<span class="t2">Your account will be deleted on {DEL_DATE}. Everything keeps working until then.</span>
<span class="t3" style="font-size:12.5px">We emailed sam@example.com a link to cancel. It works without signing in.</span>
<span class="t3" style="font-size:12.5px">Until then you can’t change protection, add devices or invite people.</span>
<div style="display:flex;gap:8px">{btn("Cancel deletion")}{ghost("Done")}</div></div>'''

def mail_page(state):
    title, body, acts, icon = {
     "loading": ("Checking your link", "This takes a moment.", "", '<i class="spin" style="width:20px;height:20px"></i>'),
     "success": ("Deletion cancelled", "Your Orbyn account is safe and nothing was deleted. Your devices pick this up the next time they sync.", btn("Open Orbyn"), ic("ok", sm=False, style="width:24px;height:24px")),
     "already": ("Already cancelled", "This deletion was cancelled earlier. Your account is safe.", btn("Open Orbyn"), ic("ok", sm=False, style="width:24px;height:24px")),
     "invalid": ("This link doesn’t work", "It may be mistyped or from an older email. Sign in to cancel deletion from Settings · Account.", btn("Sign in"), ic("link", sm=False, style="width:24px;height:24px")),
     "deleted": ("This account was deleted", f"The 7 days ended on {DEL_DATE}, so the account and its data were deleted and can’t be restored.", ghost("Create a new account"), ic("info", sm=False, style="width:24px;height:24px")),
     "error": ("Couldn’t cancel deletion", "Orbyn didn’t answer, so nothing changed yet. Your deletion is still scheduled.", btn("Try again"), ic("alert", sm=False, style="width:24px;height:24px;color:var(--red)")),
    }[state]
    return f'<div class="authcard" role="status" style="width:400px;gap:10px;align-items:flex-start">{icon}<b style="font-weight:500;font-size:18px;color:var(--t1)">{title}</b><span class="t2">{body}</span>{acts}</div>'

def mail_win(states):
    cards = "".join(f'<div style="display:flex;flex-direction:column;gap:8px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{mail_page(s)}</div>' for s in states)
    return win("", f'<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:20px;align-content:center">{cards}</div>', url="account.orbyn.dev/cancel-deletion?t=…", style="height:760px")

frozen = acct("Protection", ph("Data protection", "Applies to every Orbyn app") + f'''<div class="pad" style="max-width:760px">{grace_banner(6)}
<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div style="flex:1"><b>Standard protection</b><small>Encrypted on your devices before upload.</small></div>{status("On","ok")}</div>
<div class="choice" style="opacity:.55"><span class="radio" style="margin-top:3px"></span><div style="flex:1"><b>Advanced protection</b><small>Only your devices hold the keys.</small></div></div>
<div style="display:flex;gap:10px;align-items:center;justify-content:flex-end"><span class="t3" style="font-size:12.5px">{ic("lock")} Paused while your account is scheduled for deletion.</span>{btn("Turn on Advanced protection", kind="btn dis")}</div>
<div style="display:flex;gap:10px;align-items:center;margin-top:8px"><span class="tip">Cancel deletion to change protection</span><span class="t4" style="font-size:11.5px">tooltip on hover or focus of the disabled button</span></div></div>''')

frozen_devices = acct("Devices", ph("Devices", "3 trusted devices", btn("Add a device", "plus", kind="btn dis")) + f'''<div class="pad">{grace_banner(6)}<div class="card" style="gap:6px"><b style="font-weight:500;color:var(--t1)">{ic("lock")} Adding devices is paused</b><span class="t3" style="font-size:12.5px">While your account is scheduled for deletion you can’t add devices, change protection or invite people. Removing a device still works.</span><span>{btn("Cancel deletion", kind="btn sm")}</span></div></div>''')

def planner_today_banner(after_cancel=False):
    rows = "".join(f'<div class="row"><span class="time">{t}</span><span class="sw" style="background:{c}"></span><span class="what">{w}</span><span class="meta">{m}</span></div>' for t,c,w,m in [("09:00","var(--c1)","Team planning: spring launch","Event"),("11:30","var(--c2)","Send the launch brief to Priya","Due 12:00"),("13:00","var(--c2)","Lunch with Maya","Event")])
    top = "" if after_cancel else f'<div style="padding:0 28px 6px">{grace_banner(6)}</div>'
    toast = f'<div class="toast" role="status">{ic("check2")}Deletion cancelled. Your account stays as it is.</div>' if after_cancel else ""
    return win("Today", ph("Good morning, Sam", "Friday 7 November") + top + f'<div class="pad">{rows}</div>{toast}', app="Orbyn Planner", sidebar=_p_side("Today"))

def deleted_open():
    return win("", f'''<div class="public"><div class="authcard" style="width:420px;gap:12px"><b style="font-weight:500;font-size:18px;color:var(--t1)">This account was deleted</b>
<span class="t2">sam@example.com was deleted on {DEL_DATE}, after its 7 days ended. Its data can’t be restored.</span>
<span class="t3" style="font-size:12.5px">Orbyn removed its copy from this Mac.</span>
<div style="display:flex;gap:8px">{btn("Create a new account")}{ghost("Sign in with another account")}</div></div></div>''', app="Orbyn Planner")

ph_del = phones(
  phone(None, None, f'<div style="padding:8px 0;display:flex;flex-direction:column;gap:8px;height:100%">' + srow("Export your data","Planner as open files",ic("right")) + srow("Delete account", "After 7 days", f'<span style="color:var(--red);font-size:13px">Delete…</span>') + f'<div class="scrim" style="position:absolute;inset:0;align-items:end;display:grid;padding:10px">{del_dialog("sam@example.com", phone_=True).replace("width:100%","width:100%;max-height:690px;overflow:hidden")}</div></div>', back="Settings"),
  phone("Today", "Friday 7 November", f'<div class="banner warn" style="flex-direction:column;align-items:stretch;gap:8px">{amber_lab("Deletion scheduled")}<span>Your account will be deleted on {DEL_DATE}, in 6 days.</span>{btn("Cancel deletion", kind="btn lg", style="justify-content:center")}</div>' + "".join(f'<div class="row"><span class="time">{t}</span><span class="sw" style="background:var(--c1)"></span><span class="what">{w}</span><span></span></div>' for t,w in [("09:00","Team planning"),("13:00","Lunch with Maya")]), tabbar=[("home","Today",True),("check","Tasks",False),("cal","Calendar",False),("list","Lists",False),("gear","Settings",False)]),
  phone(None, None, f'<div style="display:flex;flex-direction:column;gap:12px;padding:30px 4px"><span class="mono t4" style="font-size:11px">account.orbyn.dev/cancel-deletion</span>{mail_page("success").replace("width:400px","width:100%")}{mail_page("error").replace("width:400px","width:100%")}</div>'),
)

DEL_GROUP = ("Delete account", [
 ("del-entry", "Delete account in Settings", "account.orbyn.dev › Overview and every app’s Settings › Account end with a Delete account… row in red text. It opens the same dialog everywhere, because deletion covers every Orbyn app.", acct_overview_with(DEL_ROW)),
 ("del-entry-planner", "Delete account in Planner settings", "The same row in Orbyn Planner, under Export your data so export comes first.", planner_settings(DEL_ROW)),
 ("del-dialog", "Confirm deletion", "Cancel has focus when the dialog opens. It names the date, lists what each app loses, offers export, and asks for the account email typed out. Delete account stays disabled until it matches. Escape or Cancel closes with nothing changed.", acct_overview_with(DEL_ROW) .replace('</main>', f'<div class="scrim">{del_dialog("sam@exam")}</div></main>', 1)),
 ("del-dialog-ready", "Confirm deletion, email matches", "The red filled button enables once the email matches, with white on --danger-bg.", acct_overview_with(DEL_ROW).replace('</main>', f'<div class="scrim">{del_dialog("sam@example.com")}</div></main>', 1)),
 ("del-scheduled", "Deletion scheduled", "Straight after confirming: the date, the email with the cancel link, what is paused, and Cancel deletion as the main action.", acct("Overview", f'<div class="public" style="background:var(--main)">{scheduled_card()}</div>')),
 ("del-banner", "Banner during the 7 days", "On every screen of every app: amber, because keeping the account needs the person to act. It counts days and offers Cancel deletion. It can’t be dismissed.", planner_today_banner()),
 ("del-row-grace", "Settings during the 7 days", "The Delete account row becomes the scheduled date with Cancel deletion as a primary button.", planner_settings(DEL_ROW_GRACE, grace_banner(6))),
 ("del-frozen", "Paused actions: protection", "A blocked action stays visible but disabled, with one line saying why and a tooltip naming the way out.", frozen),
 ("del-frozen-devices", "Paused actions: devices", "Adding devices, changing protection and inviting people are paused. Removing a device still works.", frozen_devices),
 ("del-cancelled", "Deletion cancelled in the app", "The banner goes, and a toast confirms with the 200ms toast motion.", planner_today_banner(True)),
 ("del-mail", "Cancel from the email link", "account.orbyn.dev/cancel-deletion, opened without signing in: loading, cancelled, already cancelled, link that doesn’t work, account already deleted, and an error that keeps the deletion scheduled.", mail_win(["loading","success","already","invalid","deleted","error"])),
 ("del-final", "Opening an app after deletion", "The app says the account was deleted and when, that this device’s copy was removed, and offers a new account or another sign-in.", deleted_open()),
 ("del-phone", "Delete account on a phone", "The dialog as a bottom sheet with stacked buttons and Cancel focused, the grace banner on Today, and the email-link page.", ph_del),
])
