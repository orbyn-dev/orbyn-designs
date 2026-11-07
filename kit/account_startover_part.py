# ---------- Start over: delete an empty account by email (inserted after the Emails block) ----------
def so_card(w="440px"):
    return f\'\'\'<div class="authcard" style="width:{w};gap:12px">{ic("alert", sm=False, style="width:22px;height:22px;color:var(--red)")}<b style="font-weight:500;font-size:18px;color:var(--t1)">Your account was created, but this browser can’t keep its keys</b>
<span class="t2">sam@example.com now has an Orbyn account, but its keys couldn’t be held in this browser, so you can’t use it here.</span>
<span class="t3" style="font-size:12.5px">Nothing is stored in the account yet, so nothing is lost. You can delete this empty account and sign up again.</span>
<div style="display:flex;flex-direction:column;gap:8px">{btn("Start over", kind="btn lg", style="justify-content:center")}<span class="t4" style="font-size:12px;text-align:center">We’ll email sam@example.com a link that deletes this account. It only works because the account is empty.</span></div>
<div style="border-top:1px solid var(--line);padding-top:10px;display:flex;gap:10px;align-items:center"><span class="t3" style="font-size:12.5px;flex:1">Something else wrong? Email <span class="mono t1">hello@orbyn.dev</span></span>{ghost("Copy address", "copy", kind="ghost sm")}</div></div>\'\'\'
so_card_win = win("", f'<div class="public">{so_card()}</div>', url="account.orbyn.dev/sign-up")

def so_check(state="sent"):
    body = {"sent": ("Check your email", "We sent a link to sam@example.com. It deletes this empty account, works once, and expires in 1 hour.", '<span class="t3" style="font-size:12.5px">Send a new link in 0:42</span>', None),
            "limited": ("Check your email", "We sent a link to sam@example.com. It deletes this empty account, works once, and expires in 1 hour.", '<span class="t4" style="font-size:12.5px">Send a new link · not available right now</span>', '<div class="banner warn" style="font-size:12.5px">' + ic("clock", style="color:var(--amber-text)") + 'You’ve asked for several links. Try again later, or check your spam folder.</div>'),
            "local": ("Ask whoever runs this server", "This server has no account site, so it can’t send a link. Ask whoever runs it to delete the empty account sam@example.com. Then sign up again.", "", None)}[state]
    t, d, r, extra = body
    return f\'\'\'<div class="authcard" style="width:420px;gap:12px"><b style="font-weight:500;font-size:18px;color:var(--t1)">{t}</b><span class="t2">{d}</span>{extra or ""}{r}<span class="t4" style="font-size:12px">Wrong address? <span class="link">Change email</span></span></div>\'\'\'
so_check_win = win("", '<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:18px;align-content:center">' + "".join(f'<div style="display:flex;flex-direction:column;gap:6px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{so_check(s)}</div>' for s in ["sent","limited","local"]) + '</div>', url="account.orbyn.dev/sign-up", style="height:700px")

E_SO = mail_frame("Delete your unused Orbyn account",
 '<h1>Delete your empty Orbyn account</h1><p>You asked to delete the Orbyn account sam@example.com so you can sign up again. It has nothing stored in it.</p><a class="mbtn" style="background:var(--danger-bg);color:#fff">Delete this account</a><p class="mq">The button works once and expires in 1 hour. It doesn’t need you to sign in. It only deletes an account with nothing stored in it. If the account has anything in it, nothing is deleted.</p><p class="mq">If you didn’t ask for this, ignore this email. Nothing happens unless the button is pressed.</p>',
 "Delete your unused Orbyn account\\n\\nYou asked to delete the Orbyn account sam@example.com so\\nyou can sign up again. It has nothing stored in it.\\n\\nDelete this account:\\nhttps://account.orbyn.dev/delete-unused#…\\n\\nThis link works once and expires in 1 hour. It doesn't need\\nyou to sign in. It only deletes an account with nothing\\nstored in it. If the account has anything in it, nothing\\nis deleted.\\n\\nIf you didn't ask for this, ignore this email. Nothing\\nhappens unless the link is opened and the button pressed.\\n\\n--\\nSent by Orbyn because of an action on your account.\\nYou can reply to this email. Orbyn never asks for your\\npassword or codes by email.")

E_SO_LOCAL = mail_frame("Delete your unused Orbyn account",
 '<h1>Your empty Orbyn account</h1><p>You asked to delete the Orbyn account sam@example.com so you can sign up again. It has nothing stored in it.</p><p>This server has no account site, so there’s no link. Ask whoever runs this server to delete the empty account sam@example.com. Then sign up again.</p><p class="mq">If you didn’t ask for this, you can ignore this email.</p>',
 "Your empty Orbyn account\\n\\nYou asked to delete the Orbyn account sam@example.com so\\nyou can sign up again. It has nothing stored in it.\\n\\nThis server has no account site, so there's no link. Ask\\nwhoever runs this server to delete the empty account\\nsam@example.com. Then sign up again.\\n\\nIf you didn't ask for this, you can ignore this email.\\n\\n--\\nSent by Orbyn because of an action on your account.\\nYou can reply to this email. Orbyn never asks for your\\npassword or codes by email.")

def so_land(state):
    icon_ok = ic("ok", sm=False, style="width:24px;height:24px")
    icon_info = ic("info", sm=False, style="width:24px;height:24px")
    icon_err = ic("alert", sm=False, style="width:24px;height:24px;color:var(--red)")
    t, d, a, i = {
     "ready": ("Delete this empty account?", "sam@example.com has nothing stored in it. Deleting it lets you sign up again. Only an empty account can be deleted this way.", f'<div style="display:flex;gap:8px">{ghost("Cancel")}{btn("Delete this account", kind="danger")}</div>', icon_info),
     "loading": ("Checking your link", "This takes a moment.", "", '<i class="spin" style="width:20px;height:20px"></i>'),
     "deleted": ("Account deleted", "sam@example.com was deleted. You can sign up again with this email.", btn("Sign up again"), icon_ok),
     "used": ("This link was already used", "The account it pointed to is gone, so you can sign up again.", btn("Sign up again"), icon_ok),
     "expired": ("This link has expired", "Links work for 1 hour. Go back to sign-up and choose Start over to get a new one.", btn("Back to sign-up"), icon_info),
     "notempty": ("This account isn’t empty, so it can’t be deleted this way", "Nothing was deleted. Sign in to use it, or email hello@orbyn.dev and we’ll sort it out.", f'<div style="display:flex;gap:8px">{btn("Sign in")}{ghost("Copy address", "copy")}</div>', icon_info),
     "error": ("Couldn’t delete the account", "Orbyn didn’t answer, so nothing changed. The account still exists.", btn("Try again"), icon_err),
    }[state]
    return f'<div class="authcard" role="status" style="width:400px;gap:10px;align-items:flex-start">{i}<b style="font-weight:500;font-size:18px;color:var(--t1)">{t}</b><span class="t2">{d}</span>{a}</div>'

so_land_win = win("", '<div class="public" style="flex-direction:row;flex-wrap:wrap;gap:20px;align-content:center">' + "".join(f'<div style="display:flex;flex-direction:column;gap:8px;align-items:center"><span class="mono t4" style="font-size:11px">{s}</span>{so_land(s)}</div>' for s in ["ready","loading","deleted","used","expired","notempty","error"]) + '</div>', url="account.orbyn.dev/delete-unused#…", style="height:1040px")

so_phone = phones(
  phone(None, None, f'<div style="padding:20px 4px">{so_card("100%")}</div>'),
  phone(None, None, f'<div style="padding:30px 4px;display:flex;flex-direction:column;gap:12px"><span class="mono t4" style="font-size:11px">account.orbyn.dev/delete-unused</span>{so_land("ready").replace("width:400px","width:100%")}</div>'),
  phone(None, None, f'<div style="padding:30px 4px;display:flex;flex-direction:column;gap:12px">{so_land("deleted").replace("width:400px","width:100%")}{so_land("expired").replace("width:400px","width:100%")}</div>'),
)

SO_GROUP = ("Start over: delete an empty account", [
 ("so-card", "Account created, browser can’t keep its keys", "Anh chose delete by email. The card gains a primary Start over, with the line that only an empty account can be deleted this way and that nothing else is removed. The hello@orbyn.dev line stays for any other stuck case.", so_card_win),
 ("so-check", "Check your email", "After Start over: a link was sent, works once, expires in 1 hour (confirm the real time). Resend has a 60-second countdown, and an amber limit state with no wait time. Without an account site there’s no link to send, so it says to ask whoever runs the server.", so_check_win),
 ("so-email", "The email", "Subject “Delete your unused Orbyn account”. One red button, a note that only an empty account is deleted and nothing else, and a line for anyone who didn’t ask. HTML and plain text, sent from Orbyn <hello@orbyn.dev>.", E_SO),
 ("so-email-local", "The email without an account site", "No link when ORBYN_ACCOUNT_URL is unset: it says to ask whoever runs the server to delete the empty account, then sign up again.", E_SO_LOCAL),
 ("so-landing", "The link’s landing page and its states", "account.orbyn.dev/delete-unused#…: ready (with Cancel and a red Delete this account), loading, deleted, already used, expired, not empty (nothing was deleted), and an error that leaves the account in place. The token is in the fragment, so opening the page deletes nothing.", so_land_win),
 ("so-phone", "Start over on a phone", "The card, the landing page, and the deleted and expired states at phone width.", so_phone),
])
