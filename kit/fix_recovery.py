"""Adds the password-change notice email, the 'device too new' password error, and the
Planned account-recovery screens and notices.
Planner Designs: p-set-account-password-too-new, p-recovery-*, p-recovery-banner, p-recovery-push.
Account Designs: em-password-changed, em-recovery-started, em-recovery-reminder,
em-recovery-finished, em-recovery-cancelled-email.
Idempotent: does nothing if p-recovery-start is already present."""
import re,sys,html

PL='artifacts/planner-designs.html'
AC='artifacts/account-designs.html'
s=open(PL).read()
if 'id="p-recovery-start"' in s: sys.exit(0)
ac=open(AC).read()

CHIP='<span class="st planned"><i class="sd"></i>Planned</span>'
NOTE='<span class="t3" style="font-size:12.5px">Account recovery is Planned. Until it ships, signing in needs your password.</span>'

def section_of(src,sid):
    a=src.index('<section id="%s"'%sid); b=src.index('</section>',a)+10
    return src[a:b]
def retitle(x,old,new,title,p):
    x=x.replace('id="%s"'%old,'id="%s"'%new,1)
    return re.sub(r'<h2>.*?</h2><p>.*?</p>','<h2>'+title+'</h2><p>'+p+'</p>',x,1,flags=re.S)
def nav_after(src,sid,items):
    m=re.search(r'<a href="#%s">[^<]*</a>'%sid,src)
    assert m,sid
    links=''.join('<a href="#%s">%s</a>'%(re.search(r'id="([^"]+)"',x).group(1),re.search(r'<h2>(.*?)</h2>',x).group(1)) for x in items)
    return src[:m.end()]+links+src[m.end():]
def insert_after(src,sid,items):
    a=src.index('<section id="%s"'%sid); b=src.index('</section>',a)+10
    return src[:b]+''.join(items)+src[b:]

# ---------- Planner: password change blocked on a brand-new device ----------
err=section_of(s,'p-set-account-password-error')
tn=retitle(err,'p-set-account-password-error','p-set-account-password-too-new',
 'Settings · Account · Password · Device too new',
 'A device that was trusted less than an hour ago can’t change the password. The form is filled in and Change password is off; the message says how long is left and counts down live (minutes, then “in under a minute”). The account’s very first device is exempt, because there is no older device to wait for. The other-device notice and the owner email still follow every change.')
tn=tn.replace('Couldn’t change your password. Nothing changed. Check your connection and try again.',
 'This device was only just added. You can change your password from it in 38 minutes.',1)
tn=tn.replace('<div style="display:flex;gap:8px"><span class="btn">Change password</span>','<div style="display:flex;gap:8px"><span class="btn dis">Change password</span>',1)
assert 'only just added' in tn

# ---------- Planner: recovery screens ----------
def auth(i,title,p,inner,url='orbyn.app / Recover',w=420):
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app uni no-side"><div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
     '<span class="tt"><b>Orbyn</b> · %s</span></div><main class="sheet public" style="border-radius:0;border:0"><div class="authcard" style="width:%dpx">%s</div></main></div></div></section>')%(i,title,p,url,w,inner)
H=lambda t:'<span style="display:flex;align-items:center;gap:10px"><b style="font-weight:500;font-size:18px">'+t+'</b> '+CHIP+'</span>'
BACK='<span class="ghost sm" style="align-self:flex-start"><svg class="ic sm"><use href="#i-left"/></svg>Back to sign in</span>'
def F(label,val,err=False):
    st='color:var(--t1)'+(';border-color:var(--red)' if err else '')
    return '<label>%s</label><div class="field" style="%s">%s</div>'%(label,st,val)
def banner(kind,msg):
    return '<div class="banner %s" style="font-size:12.5px"><svg class="ic sm"><use href="#i-alert"/></svg>%s</div>'%(kind,msg)
CPH='<div class="cfield on" role="group" aria-label="8-character code"><span class="cph">ABCD-EFGH</span></div>'
frames=[]
start_form=(BACK+H('Recover your account')+'<span class="t2" style="font-size:12.5px">Enter your email and choose the password you will use afterwards. We’ll email you a code. Then there is a 72-hour wait before you can finish.</span>'
  '<div class="form" style="width:auto">'+F('Email','sam@example.com')+F('New password','•••••••••••••')+'</div>')
frames.append(auth('p-recovery-start','Recover your account · Start',
 'Planned. Reached from “Can’t sign in?” once recovery ships. Recovery by email and password never finishes at once: a code to the email proves the address, then a 72-hour wait keeps the account safe from someone who only has the mailbox. The password chosen here is the one entered again at the end. While you wait, the account keeps working.',
 start_form+'<span class="btn lg" style="justify-content:center">Send code</span><span class="t3" style="font-size:12px">While you wait, your account keeps working. You can cancel from a device you trust.</span>'+NOTE))
frames.append(auth('p-recovery-code','Recover your account · Check your email',
 'Planned. The same 8-character code as sign-up: one field, the hyphen added after four characters, capitals shown, case ignored, no 0, O, 1 or I. It works for 30 minutes and allows 5 tries.',
 BACK+H('Check your inbox')+'<span class="t3">Enter the 8-character code we emailed to sam@example.com. It works for 30 minutes. You have 5 tries.</span>'+CPH+
 '<span class="btn lg dis" style="justify-content:center">Verify</span><span class="link" style="font-size:12.5px">Send a new code</span>'+NOTE))
frames.append(auth('p-recovery-code-wrong','Recover your account · Wrong code',
 'Planned. A wrong code turns the field red and says how many tries are left. On the last one it says “Last try.” After the fifth wrong code the code is cancelled and the person starts again from Send code.',
 BACK+H('Check your inbox')+'<span class="t3">Enter the 8-character code we emailed to sam@example.com. It works for 30 minutes. You have 5 tries.</span>'
 '<div class="cfield err" role="group" aria-label="8-character code" style="color:var(--t1)">K7QM-R4TX</div><span style="font-size:12.5px;color:var(--red)">That code isn’t right. 4 tries left.</span>'
 '<span class="btn lg" style="justify-content:center">Verify</span><span class="link" style="font-size:12.5px">Send a new code</span>'+NOTE))
frames.append(auth('p-recovery-waiting','Recover your account · Waiting',
 'Planned. The 72-hour wait, with the date and time it opens. The device that started the recovery can cancel it. Other devices can cancel only after they have been trusted for an hour. Until it opens, nothing changes: the current password and every signed-in device keep working.',
 H('Recovery is waiting')+'<div class="nav" style="height:auto;min-height:44px;padding:10px;background:var(--raise);flex-direction:column;align-items:flex-start;gap:2px"><b style="font-weight:500;color:var(--t1)">Opens Tue 10 Nov 2026, 14:32</b><span class="t3" style="font-size:12px">72 hours after it was started</span></div>'
 '<span class="t2" style="font-size:12.5px">Until then your account works as it does today, and signed-in devices stay signed in. Come back here when it opens to set your new password.</span>'
 '<span class="ghost" style="justify-content:center">Cancel recovery</span><span class="t3" style="font-size:12px">This device started the recovery, so it can cancel it. Other devices can cancel once they have been trusted for more than an hour.</span>'+NOTE))
frames.append(auth('p-recovery-finish','Recover your account · Finish',
 'Planned. After the wait: the password chosen at the start is entered once to finish. Other devices then ask for the new password the next time they open.',
 H('Finish recovery')+'<span class="t2" style="font-size:12.5px">The wait is over. Enter the password you chose to finish.</span><div class="form" style="width:auto">'+F('Password','•••••••••••••')+'</div>'
 '<span class="btn lg" style="justify-content:center">Finish recovery</span><span class="t3" style="font-size:12px">Your other devices will ask you to sign in again.</span>'+NOTE))
frames.append(auth('p-recovery-cancelled','Recover your account · Cancelled',
 'Planned. Shown after Cancel recovery. Nothing changed. A short email says so (em-recovery-cancelled-email).',
 H('Recovery cancelled')+'<span class="t2" style="font-size:12.5px">Nothing changed. Your password and your devices are as they were. We emailed you to say so.</span><span class="btn lg" style="justify-content:center">Back to sign in</span>'+NOTE))
frames.append(auth('p-recovery-in-progress','Recover your account · Already waiting',
 'Planned. Starting again while a recovery is waiting is refused (recovery_in_progress). It says so and when it opens; it does not start a second one.',
 BACK+H('Recover your account')+banner('warn','A recovery is already waiting for this account.')+
 '<span class="t2" style="font-size:12.5px">It opens Tue 10 Nov 2026, 14:32. To start again, cancel it from a device you trust.</span><div class="form" style="width:auto">'+F('Email','sam@example.com')+'</div><span class="btn lg dis" style="justify-content:center">Send code</span>'+NOTE))
frames.append(auth('p-recovery-too-many','Recover your account · Too many attempts',
 'Planned. After 3 starts in 30 days. The message gives the date it opens again; the fields stay filled in and Send code stays off until then.',
 BACK+H('Recover your account')+banner('err','Too many recovery attempts. Try again after Mon 30 Nov 2026.')+
 '<div class="form" style="width:auto">'+F('Email','sam@example.com')+'</div><span class="btn lg dis" style="justify-content:center">Send code</span>'+NOTE))

# cancel refused: Settings > Account on a device trusted under an hour
cr=retitle(err,'p-set-account-password-error','p-recovery-cancel-refused',
 'Settings · Account · Recovery · Cancel refused',
 'Planned. A device trusted for less than an hour can’t cancel a recovery, except the device that started it. It says why and who can: a device trusted for longer, or the starting one. The recovery keeps waiting.')
a=cr.index('<div class="kv" style="height:44px"><span>Password</span>'); b=cr.index('<div class="kv" style="height:44px;"><span>Data protection')
rows=('<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Password</span><b>Changed 3 Nov</b></div>'
 '<div class="kv" style="height:44px"><span>Recovery '+CHIP+'</span><b>Opens Tue 10 Nov · Cancel recovery</b></div>'
 '<div style="padding:6px 0 14px;border-bottom:1px solid var(--line)">'+banner('err','This device was only just added, so it can’t cancel a recovery. Use a device you’ve trusted for longer, or the one that started it.')+'</div>')
cr=cr[:a]+rows+cr[b:]
frames.append(cr)

# banner and push on Today
today=section_of(s,'p-today-no-name')
def tod(i,title,p):
    x=retitle(today,'p-today-no-name',i,title,p)
    x=x.replace('<h3>Good morning</h3>','<h3>Good morning, Sam</h3>',1).replace('<span class="pillx">On this device</span>','<span class="pillx">Synced · 2 devices</span>',1)
    return x
bn=tod('p-recovery-banner','Today · Someone started a recovery',
 'Planned. A banner across the top of the app, on every signed-in device, when a recovery of the account is started. It says when it opens and offers Cancel recovery; a device trusted for under an hour gets the refusal instead (p-recovery-cancel-refused). It stays until the recovery finishes or is cancelled.')
bn=bn.replace('<main class="sheet"><div class="ph">',
 '<main class="sheet"><div style="padding:12px 28px 0"><div class="banner warn"><svg class="ic sm"><use href="#i-alert"/></svg><span>Someone started a recovery of this account. It opens Tue 10 Nov. '+CHIP+'</span><span style="margin-left:auto;display:flex;gap:8px"><span class="ghost sm">Cancel recovery</span></span></div></div><div class="ph">',1)
assert 'Someone started a recovery of this account' in bn
pu=tod('p-recovery-push','Today · Recovery notification',
 'Planned. The notification a signed-in device shows when a recovery is started: what happened and when it opens, with no buttons that act. Opening it goes to Settings › Account. Sent only to devices that already allow notifications.')
tt=('<div class="toast" style="max-width:380px;align-items:flex-start"><svg class="ic sm"><use href="#i-shield"/></svg><span><b style="font-weight:500">Someone started a recovery of your account</b><br>'
    '<span class="t3">It opens Tue 10 Nov, 14:32. Open Orbyn on a device you trust to cancel it. '+CHIP+'</span></span><div class="ta"><span class="ghost sm">Open</span></div></div>')
pu=pu.replace('</main></div></div></div></section>',tt+'</main></div></div></div></section>',1)
assert 'Open Orbyn on a device you trust to cancel it' in pu

REC=frames[:8]
# order: start, code, code-wrong, waiting, finish, cancelled, in-progress, too-many, cancel-refused, banner, push
REC_ALL=frames+[bn,pu]
s=nav_after(s,'p-set-account-error',[tn]); s=insert_after(s,'p-set-account-error',[tn])
s=nav_after(s,'recovery',REC_ALL); s=insert_after(s,'recovery',REC_ALL)
n=len(re.findall(r'<section id=',s))
s=s.replace('188 screens','%d screens'%n)
open(PL,'w').write(s)

# ---------- Account: emails ----------
def mail(i,title,desc,subject,h1,paras,mq,plain,planned):
    chip=' '+CHIP if planned else ''
    h=html.escape(subject)
    body=''.join('<p>%s</p>'%p for p in paras)+''.join('<p class="mq">%s</p>'%q for q in mq)
    foot='Sent by Orbyn because of an action on your account. You can reply to this email. Orbyn never asks for your password or codes by email.'
    hdr='<div class="mhd"><b>%s</b><span class="t3">Orbyn &lt;hello@orbyn.dev&gt; · to sam@example.com</span></div>'%h
    pt=html.escape(plain)
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app sheetonly "><div class="sheetpad"><div class="mpair"><div><div class="lbl">HTML%s</div>'
     '<div class="mwin">%s<div class="mail"><div class="mlogo"><span class="logo"></span><b>Orbyn</b></div><h1>%s</h1>%s<div class="mfoot">%s</div></div></div></div>'
     '<div><div class="lbl">Plain text (same message, sent together)%s</div><div class="mwin">%s<pre class="mtext">%s</pre></div></div></div></div></div></div></section>')%(i,title,desc,chip,hdr,h1,body,foot,chip,hdr,pt)
FOOT_T="\n--\nSent by Orbyn because of an action on your account.\nYou can reply to this email. Orbyn never asks for your\npassword or codes by email."
emails=[]
emails.append(mail('em-password-changed','Password was changed',
 'Sent to the account email after every password change, with no button and no link, so there is nothing to click and nothing to copy. It says what happened, when and from which device, and what to do if it wasn’t them. A change blocked on a brand-new device sends nothing.',
 'Your Orbyn password was changed','Your password was changed',
 ['The password for your Orbyn account, sam@example.com, was changed on <b>Saturday 7 November 2026 at 14:32 UTC</b> from the device “Sam’s MacBook”. Your other devices will ask for the new password.'],
 ['If this was you, there’s nothing else to do. If it wasn’t, open Orbyn on a device you trust, cancel any recovery that is waiting, and then change your password again.'],
 "Your Orbyn password was changed\n\nThe password for your Orbyn account, sam@example.com, was\nchanged on Saturday 7 November 2026 at 14:32 UTC from the\ndevice \"Sam's MacBook\". Your other devices will ask for the\nnew password.\n\nIf this was you, there's nothing else to do. If it wasn't,\nopen Orbyn on a device you trust, cancel any recovery that\nis waiting, and then change your password again."+FOOT_T,False))
emails.append(mail('em-recovery-started','Recovery was started',
 'Planned. Sent at the start of an account recovery, to the account email. No button: cancelling needs a trusted device, so the email says where. It gives the time the new password can be set.',
 'Someone started a recovery of your Orbyn account','A recovery was started',
 ['Someone asked to recover your Orbyn account, sam@example.com, on <b>Saturday 7 November 2026 at 14:32 UTC</b> from the device “Chrome on Windows”. Nothing has changed yet. A new password can be set from <b>Tuesday 10 November 2026 at 14:32 UTC</b>.'],
 ['If this was you, there’s nothing to do but wait. If it wasn’t, open Orbyn on a device you trust and choose Settings › Account › Cancel recovery. A device added less than an hour ago can’t cancel it.'],
 "Someone started a recovery of your Orbyn account\n\nSomeone asked to recover your Orbyn account,\nsam@example.com, on Saturday 7 November 2026 at 14:32 UTC\nfrom the device \"Chrome on Windows\". Nothing has changed\nyet. A new password can be set from Tuesday 10 November\n2026 at 14:32 UTC.\n\nIf this was you, there's nothing to do but wait. If it\nwasn't, open Orbyn on a device you trust and choose\nSettings > Account > Cancel recovery. A device added less\nthan an hour ago can't cancel it."+FOOT_T,True))
emails.append(mail('em-recovery-reminder','Recovery opens tomorrow',
 'Planned. Sent 24 hours before the wait ends, as a second chance to cancel. Same shape as the first email.',
 'Your Orbyn account recovery opens tomorrow','A recovery opens in 24 hours',
 ['The recovery of your Orbyn account, sam@example.com, opens on <b>Tuesday 10 November 2026 at 14:32 UTC</b>. After that, whoever started it can set a new password.'],
 ['If this was you, there’s nothing to do. If it wasn’t, open Orbyn on a device you trust and choose Settings › Account › Cancel recovery before then.'],
 "Your Orbyn account recovery opens tomorrow\n\nThe recovery of your Orbyn account, sam@example.com, opens\non Tuesday 10 November 2026 at 14:32 UTC. After that,\nwhoever started it can set a new password.\n\nIf this was you, there's nothing to do. If it wasn't, open\nOrbyn on a device you trust and choose Settings > Account >\nCancel recovery before then."+FOOT_T,True))
emails.append(mail('em-recovery-finished','Recovery finished',
 'Planned. Sent when the recovery finishes and a new password is set. It says what changed and gives the one step if it wasn’t them: reply to this email.',
 'Your Orbyn account was recovered','Your account was recovered',
 ['The recovery of your Orbyn account, sam@example.com, finished on <b>Tuesday 10 November 2026 at 14:35 UTC</b>. A new password is set, and your other devices will ask you to sign in again.'],
 ['If this was you, there’s nothing else to do. If it wasn’t, reply to this email right away.'],
 "Your Orbyn account was recovered\n\nThe recovery of your Orbyn account, sam@example.com,\nfinished on Tuesday 10 November 2026 at 14:35 UTC. A new\npassword is set, and your other devices will ask you to\nsign in again.\n\nIf this was you, there's nothing else to do. If it wasn't,\nreply to this email right away."+FOOT_T,True))
emails.append(mail('em-recovery-cancelled-email','Recovery was cancelled',
 'Planned. Sent when a waiting recovery is cancelled from a trusted device. Nothing changed, and it says so.',
 'The recovery of your Orbyn account was cancelled','A recovery was cancelled',
 ['The recovery of your Orbyn account, sam@example.com, was cancelled on <b>Sunday 8 November 2026 at 09:12 UTC</b> from the device “Sam’s MacBook”. Nothing changed. Your password and your devices are as they were.'],
 ['If you didn’t cancel it, open Orbyn on a device you trust and check your devices.'],
 "The recovery of your Orbyn account was cancelled\n\nThe recovery of your Orbyn account, sam@example.com, was\ncancelled on Sunday 8 November 2026 at 09:12 UTC from the\ndevice \"Sam's MacBook\". Nothing changed. Your password and\nyour devices are as they were.\n\nIf you didn't cancel it, open Orbyn on a device you trust\nand check your devices."+FOOT_T,True))
ac=nav_after(ac,'em-exists-local',emails); ac=insert_after(ac,'em-exists-local',emails)
open(AC,'w').write(ac)
print('planner sections',n,'emails',len(emails))
