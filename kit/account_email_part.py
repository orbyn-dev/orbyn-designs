# ---------- Emails (inserted into account.py) ----------
def mail_frame(subject, html_body, text_body, to="sam@example.com"):
    head = (f'<div class="mhd"><b>{subject}</b><span class="t3">Orbyn &lt;no-reply@orbyn.dev&gt; · to {to}</span></div>')
    html = f'<div class="mail"><div class="mlogo"><span class="logo"></span><b>Orbyn</b></div>{html_body}<div class="mfoot">Sent by Orbyn because of an action on your account. Orbyn never asks for your password or codes by email.</div></div>'
    text = f'<pre class="mtext">{text_body}</pre>'
    return bare(f'<div class="mpair"><div><div class="lbl">HTML</div><div class="mwin">{head}{html}</div></div><div><div class="lbl">Plain text (same message, sent together)</div><div class="mwin">{head}{text}</div></div></div>')

E_CODE = mail_frame("Your Orbyn code is 482913",
 '<h1>Your code</h1><p>Use this code to finish creating your Orbyn account.</p><div class="mcode">482 913</div><p>It works for 30 minutes.</p><p class="mq">Didn’t try to create an Orbyn account? You can ignore this email. No account is created without the code.</p>',
 "Your Orbyn code is 482913\n\nUse this code to finish creating your Orbyn account:\n\n    482913\n\nIt works for 30 minutes.\n\nDidn't try to create an Orbyn account? You can ignore\nthis email. No account is created without the code.\n\n--\nSent by Orbyn because of an action on your account.\nOrbyn never asks for your password or codes by email.")

E_EXISTS = mail_frame("Someone tried to create an Orbyn account with your email",
 '<h1>You already have an Orbyn account</h1><p>Someone tried to create a new Orbyn account with sam@example.com on Saturday 7 November 2026 at 09:41 UTC.</p><p><b>If this was you,</b> sign in instead.</p><a class="mbtn">Sign in to Orbyn</a><p class="mq"><b>If it wasn’t,</b> you don’t need to do anything. Nothing on your account changed, and no one can get in with your email address alone.</p>',
 "Someone tried to create an Orbyn account with your email\n\nSomeone tried to create a new Orbyn account with\nsam@example.com on Saturday 7 November 2026 at 09:41 UTC.\n\nIf this was you, sign in instead:\nhttps://account.orbyn.dev/sign-in\n\nIf it wasn't, you don't need to do anything. Nothing on\nyour account changed, and no one can get in with your\nemail address alone.\n\n--\nSent by Orbyn because of an action on your account.\nOrbyn never asks for your password or codes by email.")

E_DELETE = mail_frame("Your Orbyn account will be deleted on 14 November",
 '<h1>Your account will be deleted</h1><p>You asked to delete your Orbyn account, sam@example.com. It will be deleted on <b>Saturday 14 November 2026 at 12:00 UTC</b>, with everything in it in every Orbyn app. Until then, everything keeps working.</p><p><b>Changed your mind?</b></p><a class="mbtn">Cancel deletion</a><p class="mq">The button works once and doesn’t need you to sign in. You can also cancel from any device where you’re signed in: Settings › Account › Cancel deletion.</p><p class="mq">If you asked for this, there’s nothing else to do. If you didn’t, cancel now and then check your devices at account.orbyn.dev.</p>',
 "Your Orbyn account will be deleted on 14 November\n\nYou asked to delete your Orbyn account, sam@example.com.\nIt will be deleted on Saturday 14 November 2026 at 12:00 UTC,\nwith everything in it in every Orbyn app. Until then,\neverything keeps working.\n\nChanged your mind? Cancel deletion:\nhttps://account.orbyn.dev/cancel-deletion#…\n\nThis link works once and doesn't need you to sign in. You\ncan also cancel from any device where you're signed in:\nSettings > Account > Cancel deletion.\n\nIf you asked for this, there's nothing else to do. If you\ndidn't, cancel now and then check your devices at\naccount.orbyn.dev.\n\n--\nSent by Orbyn because of an action on your account.\nOrbyn never asks for your password or codes by email.")

E_OPS = bare('''<div class="cmp"><h5>Server start-up errors (operators)</h5><span class="spec">printed to stderr; the server exits with status 1</span>
<pre class="mtext">error: can't read ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem): permission denied
  Check the path, and that the user running Orbyn can read the file.
  To use the system's certificates instead, unset ORBYN_SMTP_CA_FILE.

error: ORBYN_SMTP_CA_FILE (/etc/orbyn/smtp-ca.pem) has no certificates in it
  The file should hold the PEM certificate that signed your mail server's
  certificate: a block starting -----BEGIN CERTIFICATE-----.
  To use the system's certificates instead, unset ORBYN_SMTP_CA_FILE.</pre></div>''')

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

EMAIL_GROUP = ("Emails", [
 ("em-rules", "How Orbyn email works", "Every email is sent as HTML and plain text together; clients pick one. The HTML is one column, 560px wide, system fonts, no images or tracking, and reads in dark mode because it uses only text colour on the client’s background plus one filled button. Times are in UTC and say so, because the server doesn’t know the reader’s time zone. Links carry tokens after #, so opening a link never acts by itself. From: Orbyn &lt;no-reply@orbyn.dev&gt;.", bare('<p class="t2" style="margin:0">One rule per email: one purpose, the subject says it, the first line repeats it, and the only button does it.</p>')),
 ("em-code", "Verification code", "The code is in the subject so it shows on a lock screen; it only finishes a sign-up. No expired email: an expired code just fails in the app with the wrong-code message, so we don’t send mail about it.", E_CODE),
 ("em-exists", "Sign-up with an email that already has an account", "Says what happened and when, gives the way in, and reassures without alarming. No details about who tried.", E_EXISTS),
 ("em-delete", "Account will be deleted", "Matches the Delete account flow: the date and time in UTC, one Cancel deletion button that works once without signing in, the other ways to cancel, and what to do if it wasn’t them.", E_DELETE),
 ("em-ops", "Operator start-up errors", "Operators running Orbyn are users too. Each message names the variable, the path and the cause, then the fix.", E_OPS),
])
