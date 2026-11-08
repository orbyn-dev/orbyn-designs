"""Recovery restores keys, not the password (engine contract orbyn-engine#104).
Planner: p-recovery-start asks for email + current password (+ authenticator code when two-factor is on);
p-recovery-finish asks for no password; new p-recovery-setting-up; too-many and in-progress wording.
Account: em-recovery-* no longer mention a new password.
Idempotent: does nothing if p-recovery-setting-up is already present."""
import re,sys
PL='artifacts/planner-designs.html'; AC='artifacts/account-designs.html'
s=open(PL).read()
if 'id="p-recovery-setting-up"' in s: sys.exit(0)
ac=open(AC).read()

def rep(src,old,new):
    pat=r'\s+'.join(re.escape(w) for w in old.split())
    out,n=re.subn(pat,lambda m:new,src)
    assert n>=1,old
    return out
def sec(src,sid):
    a=src.index('<section id="%s"'%sid); b=src.index('</section>',a)+10
    return a,b
def sec_rep(src,sid,old,new):
    a,b=sec(src,sid); return src[:a]+rep(src[a:b],old,new)+src[b:]

# ---- start
s=sec_rep(s,'p-recovery-start','The password chosen here is the one entered again at the end.',
 'Recovery restores your keys, not your password: you sign in on this device with your current password, and that signed-in session, still pending, starts the recovery. With two-factor on, the authenticator code is asked too.')
s=sec_rep(s,'p-recovery-start','Enter your email and choose the password you will use afterwards. We’ll email you a code. Then there is a 72-hour wait before you can finish.',
 'Sign in on this device with your email and current password. We’ll then email you a code to prove the address. After that there is a 72-hour wait before recovery finishes.')
s=sec_rep(s,'p-recovery-start','<label>New password</label><div class="field" style="color:var(--t1)">•••••••••••••</div>',
 '<label>Password</label><div class="field" style="color:var(--t1)">•••••••••••••</div><label>Authenticator code <span class="t3">(only if two-factor is on)</span></label><div class="field" style="color:var(--t1)">482 915</div>')
# ---- finish
s=sec_rep(s,'p-recovery-finish','After the wait: the password chosen at the start is entered once to finish. Other devices then ask for the new password the next time they open.',
 'After the wait, the same signed-in session confirms; no password is asked again. Recovery restores your keys, not your password. Devices removed by the recovery are signed out and ask you to sign in again the next time they open. Finishing leads to a short “Setting up your keys…” state (p-recovery-setting-up) before the planner opens.')
s=sec_rep(s,'p-recovery-finish','The wait is over. Enter the password you chose to finish.','The wait is over. Confirm to finish recovering your account on this device.')
s=sec_rep(s,'p-recovery-finish','<div class="form" style="width:auto"><label>Password</label><div class="field" style="color:var(--t1)">•••••••••••••</div></div>','')
# ---- waiting
s=sec_rep(s,'p-recovery-waiting','Come back here when it opens to set your new password.','Come back here when it opens to finish.')
# ---- too many / in progress
s=sec_rep(s,'p-recovery-too-many','After 3 starts in 30 days.','After 3 email-confirmed starts in 30 days. The limit counts every one, even if a trusted device cancelled them.')
s=sec_rep(s,'p-recovery-too-many','</div><div class="form" style="width:auto"><label>Email</label>','</div><span class="t2" style="font-size:12.5px">The limit counts 3 email-confirmed starts in 30 days, even if a trusted device cancelled them.</span><div class="form" style="width:auto"><label>Email</label>')
s=sec_rep(s,'p-recovery-in-progress','it does not start a second one.','it does not start a second one or replace the waiting one.')
s=sec_rep(s,'p-recovery-in-progress','To start again, cancel it from a device you trust.','A new start isn’t allowed while one is waiting, and it can’t replace it. To start again, cancel it from a device you trust.')

# ---- new frame: setting up keys (clone of finish)
a,b=sec(s,'p-recovery-finish'); fin=s[a:b]
su=fin.replace('id="p-recovery-finish"','id="p-recovery-setting-up"',1)
su=re.sub(r'<h2>.*?</h2><p>.*?</p>','<h2>Recover your account · Setting up your keys</h2><p>Planned. Shown right after Finish recovery, while this device creates new keys for every part of the account and uploads them. It takes a moment; nothing is asked, and the planner opens when it ends. If it fails, the person can try again; the account is unchanged until it succeeds.</p>',su,1,flags=re.S)
su=rep(su,'Finish recovery</b>','Setting up your keys…</b>')
su=rep(su,'The wait is over. Confirm to finish recovering your account on this device.','This takes a moment. Keep this window open.')
su=re.sub(r'<span class="btn lg"[^>]*>Finish recovery</span>','<span style="display:block;height:4px;border-radius:2px;background:var(--line,var(--t4))"><span style="display:block;height:4px;width:55%;border-radius:2px;background:var(--accent,var(--c1))"></span></span>',su,1)
su=rep(su,'Your other devices will ask you to sign in again.','Your other devices will ask you to sign in again when they next open.')
s=s[:b]+su+s[b:]
m=re.search(r'<a href="#p-recovery-finish">[^<]*</a>',s); assert m
s=s[:m.end()]+'<a href="#p-recovery-setting-up">Recover your account · Setting up your keys</a>'+s[m.end():]

# ---- Account emails
ac=rep(ac,'It gives the time the new password can be set.','It gives the time the recovery can be finished.')
ac=rep(ac,'A new password can be set from','The recovery can be finished from')
ac=rep(ac,'whoever started it can set a new password.','whoever started it can finish it.')
ac=rep(ac,'Sent when the recovery finishes and a new password is set.','Sent when the recovery finishes.')
ac=rep(ac,'A new password is set, and your other devices will ask you to sign in again.','Your keys are restored on that device and your password has not changed. Your other devices will ask you to sign in again.')
s=s.replace('Sample data, not your planner. 200 screens','Sample data, not your planner. 201 screens',1)
open(PL,'w').write(s); open(AC,'w').write(ac)
