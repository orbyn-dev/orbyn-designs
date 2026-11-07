# ---------- Protection confirmation and sign-up verification (inserted into account.py) ----------
def pcard(state):
    rows = {
     "verified": (status("Verified","ok"), "Standard protection", "Confirmed by your devices. Last change 3 Nov on MacBook Air.", ""),
     "provisional": (status("Confirming","info"), "Standard protection", "Confirmed on this device. Your other devices confirm it the next time they open.", ""),
     "rollback": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The server showed an older setting than this device has already confirmed. This device keeps the setting it last confirmed until a trusted device signs the current one.", f'{btn("Confirm on another device", kind="btn sm")}{ghost("Details", kind="ghost sm")}'),
     "fork": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The server showed two different settings. This device keeps the setting it last confirmed until a trusted device signs one of them.", f'{btn("Confirm on another device", kind="btn sm")}{ghost("Details", kind="ghost sm")}'),
     "unknown": (status("Can’t confirm","err"), "Standard protection, last confirmed 3 Nov", "The latest change is signed by a device this Mac doesn’t know. This device keeps the setting it last confirmed.", f'{btn("Review devices", kind="btn sm")}{ghost("Confirm on another device", kind="ghost sm")}'),
    }[state]
    st, title, body, acts = rows
    adv = f'<div class="srow" style="opacity:.6"><div class="lab2"><b>Advanced protection</b><small>Only your devices hold the keys.</small></div>{status("Planned","planned")}</div>'
    red = ' style="box-shadow:inset 0 0 0 1px var(--red-bg)"' if state in ("rollback","fork","unknown") else ""
    return f'''<div class="card"{red} style="gap:8px;background:var(--main);box-shadow:0 0 0 1px var(--line)"><div style="display:flex;gap:10px;align-items:center">{ic("shield")}<b style="font-weight:500;color:var(--t1)">{title}</b><span style="margin-left:auto">{st}</span></div><span class="t2" style="font-size:12.5px">{body}</span>{f'<div style="display:flex;gap:6px">{acts}</div>' if acts else ""}</div>{adv}'''

def prot_page(state, extra=""):
    return acct("Protection", ph("Data protection", "Applies to every Orbyn app") + f'<div class="pad" style="max-width:760px">{extra}{pcard(state)}</div>')

def prot_states():
    cards = "".join(f'<div class="cmp"><span class="spec">{s}</span>{pcard(s)}</div>' for s in ["verified","provisional","rollback","fork","unknown"])
    return bare(f'<div class="sgrid" style="grid-template-columns:repeat(2,minmax(0,1fr))">{cards}</div>')

def confirm_dialog(conflict=False):
    top = (f'<div class="banner info" style="font-size:12.5px">{ic("refresh", style="color:var(--blue)")}Protection was just changed on iPhone 16, so this shows the current setting. Check it and confirm again.</div>' if conflict else "")
    return f'''<div class="dlg" role="dialog" style="width:440px;gap:12px"><h4>Confirm your protection level</h4>{top}
<p>Your account uses <b style="color:var(--t1);font-weight:500">Standard protection</b>: data is encrypted on your devices, and Orbyn keeps a recovery copy of the keys. Confirming lets this Mac check every later change.</p>
{kv("Set on", "MacBook Air · 3 Nov" if not conflict else "iPhone 16 · just now")}
<div class="acts">{ghost("Not now")}{btn("Confirm")}</div></div>'''

notice = acct("Protection", f'<div class="pad" style="max-width:760px;padding-top:24px"><div class="banner" role="status">{ic("shield")}<span>Protection was changed to Standard on <b style="font-weight:500">iPhone 16</b> · today 09:41</span><div class="end">{ghost("Review", kind="ghost sm")}{ghost("Dismiss", kind="ghost sm")}</div></div>{pcard("verified")}</div>')

def code_boxes(v="", err=False):
    cells = "".join(f'<span class="cbox{" err" if err else ""}{" on" if i==len(v) and not err else ""}">{v[i] if i < len(v) else ""}</span>' for i in range(6))
    return f'<div class="cboxes" role="group" aria-label="6-digit code">{cells}</div>'

def check_email(state):
    v, extra, resend = {
     "empty": ("", "", '<span class="t3" style="font-size:12.5px">Send a new code in 0:42</span>'),
     "typing": ("4829", "", '<span class="t3" style="font-size:12.5px">Send a new code in 0:31</span>'),
     "wrong": ("482913", '<small class="err" style="color:var(--red);font-size:12px">That code isn’t right. Use the code in the newest email.</small>', '<span class="link" style="font-size:12.5px">Send a new code</span>'),
     "limited": ("", f'<div class="banner warn" style="font-size:12.5px">{ic("clock", style="color:var(--amber-text)")}Too many tries. You can try again in 10 minutes.</div>', '<span class="t4" style="font-size:12.5px">Send a new code · available in 9:58</span>'),
    }[state]
    return f'''<div class="authcard" style="width:400px;gap:12px"><b style="font-weight:500;font-size:18px;color:var(--t1)">Check your email</b>
<span class="t2">We sent a 6-digit code to sam@example.com. It works for 10 minutes.</span>
{code_boxes(v, state=="wrong")}{extra}
{btn("Verify", kind="btn lg" + ("" if len(v)==6 and state!="wrong" else " dis"), style="justify-content:center")}
{resend}<span class="t4" style="font-size:12px">Wrong address? <span class="link">Change email</span></span></div>'''

def signup_win(states):
    cards = "".join(f'<div style="display:flex;flex-direction:column;gap:6px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{check_email(s)}</div>' for s in states)
    return win("", f'<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:18px;align-content:center">{cards}</div>', url="account.orbyn.dev/sign-up", style="height:1260px")

keys_fail = win("", f'''<div class="public"><div class="authcard" style="width:440px;gap:12px">{ic("alert", sm=False, style="width:22px;height:22px;color:var(--red)")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Your account is ready, but this browser couldn’t save its keys</b>
<span class="t2">Your keys exist only in this tab right now. If you close it before they’re saved, you’ll need your recovery key to get in.</span>
<span class="t3" style="font-size:12.5px">This usually happens in a private window, or when the browser blocks or is out of site storage.</span>
<div style="display:flex;flex-direction:column;gap:8px">{btn("Try saving again", kind="btn lg", style="justify-content:center")}{ghost("Save a recovery key now", "key", kind="ghost lg", style="justify-content:center")}</div>
<span class="t4" style="font-size:12px">Or install the Orbyn app and sign in there while this tab is open.</span></div></div>''', url="account.orbyn.dev/sign-up")

codes_note = bare(f'''<div style="display:flex;gap:28px;flex-wrap:wrap;align-items:flex-start"><div class="authcard" style="width:400px;gap:10px"><b style="font-weight:500;color:var(--t1)">Recovery codes</b><div class="card mono" style="font-size:12.5px;display:grid;grid-template-columns:1fr 1fr;gap:6px;color:var(--t1)"><span>K7QM-2XWH</span><span>9QXA-LC2D</span><span>4TPV-8RNE</span><span>ZB3J-6MWF</span><span>H2KY-7DQS</span><span>R8NU-3GLC</span></div><div style="display:flex;gap:6px">{ghost("Copy","copy")}{ghost("Download","download")}</div>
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
"""

PROT_GROUP = ("Protection and verification", [
 ("pv-card", "Protection card, every state", "Account › Protection. Verified and Confirming need nothing from the person. Can’t confirm is red with the reason in plain words and one way forward. In every Can’t confirm case this device keeps the setting it last confirmed, because it can’t repair a rollback or fork by itself; a trusted device has to sign the current setting. Advanced shows as Planned.", prot_states()),
 ("pv-verified", "Protection, verified", "The card in place on the Protection page.", prot_page("verified")),
 ("pv-rollback", "Protection, can’t confirm", "Confirm on another device sends a request to your trusted devices; the first one to approve signs the current setting and every device re-checks. Details shows the versions and devices involved, for support.", prot_page("rollback")),
 ("pv-confirm", "Confirm your protection level", "Shown once per device after sign-in, and after a change it hasn’t confirmed yet.", acct("Protection", ph("Data protection") + '<div class="pad"></div>').replace('</main>', f'<div class="scrim">{confirm_dialog()}</div></main>', 1)),
 ("pv-confirm-conflict", "Changed on another device first", "If another device changed protection while the dialog was open, it refreshes to the current setting, says so in blue, and asks again.", acct("Protection", ph("Data protection") + '<div class="pad"></div>').replace('</main>', f'<div class="scrim">{confirm_dialog(True)}</div></main>', 1)),
 ("pv-notice", "Protection was changed on another device", "A quiet banner on the Protection page and a matching notification in each app. Review opens the change; Dismiss hides it on this device.", notice),
 ("pv-signup-code", "Check your email: 6-digit code", "Replaces the earlier link-based card. Six boxes that accept paste, Verify enabled at six digits, a resend countdown, a wrong-code error and a rate-limit state.", signup_win(["empty","typing","wrong","limited"])),
 ("pv-keys-fail", "Account created, keys not saved", "Red because it needs the person now. Try saving again first; a recovery key is the safety net if the tab must close.", keys_fail),
 ("pv-codes-copied", "Recovery codes copied", "The note after copying two-factor recovery codes.", codes_note),
 ("pv-phone", "Protection and sign-up on a phone", "The Can’t confirm card and the code entry at phone width.", ph_prot),
])
