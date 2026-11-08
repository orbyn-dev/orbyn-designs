"""Adds Settings > Account > Password frames and Sign up > device-check frames to planner-designs.html.
Idempotent: does nothing if p-set-account-password is already present."""
import re,sys
P='artifacts/planner-designs.html'
s=open(P).read()
if 'id="p-set-account-password"' in s: sys.exit(0)

def field(label,val,err=None,dis=False,mono=False):
    st='color:var(--t1)'
    if err: st+=';border-color:var(--red)'
    if dis: st+=';background:var(--raise);color:var(--t3)'
    e=f'<span style="font-size:12px;color:var(--red)">{err}</span>' if err else ''
    return f'<label>{label}</label><div class="field" style="{st}">{val}</div>{e}'

DOTS='••••••••••'
def sec(i,t,p,body):
    return f'<section id="{i}"><h2>{t}</h2><p>{p}</p>{body}</section>'

# ---- A: settings frames, cloned from p-set-account-error ----
a=s.index('<section id="p-set-account-error"'); b=s.index('</section>',a)+10
tpl=s[a:b]
pre=tpl[:tpl.index('<div class="pad">')]
post=tpl[tpl.index('<div class="kv" style="height:44px;"><span>Data protection'):]
post=post[post.index('</div></div></div></div></div></main>'):] if False else post
KV='<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>{}</span><b>{}</b></div>'
top=(KV.format('Name','Sam Rivera')+KV.format('Email','sam@example.com')+
 KV.format('Passkeys <span class="st planned"><i class="sd"></i>Planned</span>','<span class="pln-note">Not available yet.</span>'))
tail='<div class="kv" style="height:44px;"><span>Data protection</span><b>Standard · Change</b></div></div></div></div></div></main></div></div></div>'
def frame(pw_row,form='',banner='',note=''):
    return (pre+'<div class="pad">'+banner+'<div class="card" style="gap:0;padding:0 14px">'+top+pw_row+
            (form and '')+tail)
def settings(i,t,p,pw_row,form='',banner=''):
    # form sits inside the card, under the Password row
    card=('<div class="card" style="gap:0;padding:0 14px">'+top+pw_row+form+
          '<div class="kv" style="height:44px;"><span>Data protection</span><b>Standard · Change</b></div></div>')
    h=(pre+'<div class="pad">'+banner+card+'</div></div></div></main></div></div></div>')
    return sec(i,t,p,h[h.index('<div class="stage">'):] if False else '<div class="stage">'+h.split('<div class="stage">',1)[1]) if False else sec(i,t,p,'<div class="stage">'+h.split('<div class="stage">',1)[1])
ROW=KV.format('Password','Changed 3 Nov · <span class="t2">Change</span>')
ROWOPEN='<div class="kv" style="height:44px"><span>Password</span><b>Changed 3 Nov</b></div>'
ROWDONE='<div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Password</span><b>Changed just now</b></div>'
def form(cur,new,con,btn='Change password',dis=False,msg=''):
    return ('<div style="display:flex;flex-direction:column;gap:8px;padding:6px 0 14px;border-bottom:1px solid var(--line)"><div class="form" style="width:auto">'
      +field('Current password',cur[0],cur[1],dis)+field('New password',new[0],new[1],dis)+field('Confirm new password',con[0],con[1],dis)+'</div>'
      +msg+'<div style="display:flex;gap:8px"><span class="btn'+(' dis' if dis else '')+'">'+btn+'</span><span class="ghost'+(' dis' if dis else '')+'">Cancel</span></div></div>')
E=(DOTS,None)
NEWOK=('•••••••••••••••••',None)
frames=[]
base='Settings · Account · Password'
frames.append(settings('p-set-account-password',base+' · Change',
 'The Password row shows when it was last changed. Change opens a form in place: current, new and confirm. The button stays Change password; nothing is checked until it is pressed. A silent re-register at sign-in, after the account setup is updated, shows no copy at all.',
 ROW.replace('Changed 3 Nov · <span class="t2">Change</span>','Changed 3 Nov'),
 form(E,E,E)))
frames.append(settings('p-set-account-password-checking',base+' · Changing',
 'Checking takes a moment. The fields lock and the button reads “Changing…”. After 400 ms with no answer this is all that shows; before that the form does not change.',
 ROWOPEN,form(E,NEWOK,NEWOK,'Changing…',True)))
frames.append(settings('p-set-account-password-wrong',base+' · Wrong current password',
 'The message sits under the Current password field. The new and confirm values are kept; only the current one is cleared for another try.',
 ROWOPEN,form(('',"That isn’t your current password."),NEWOK,NEWOK)))
frames.append(settings('p-set-account-password-weak',base+' · Too short',
 'Shown under the New password field when it is under 12 characters. Nothing is sent; the other fields are kept.',
 ROWOPEN,form(E,('•••••••',"Too short. Use at least 12 characters."),('•••••••',None))))
frames.append(settings('p-set-account-password-mismatch',base+' · Passwords don’t match',
 'Shown under Confirm new password. Nothing is sent; the fields are kept.',
 ROWOPEN,form(E,NEWOK,('•••••••••••••••',"The two passwords don’t match."))))
err=('<div class="banner err" style="font-size:12.5px"><svg class="ic sm"><use href="#i-alert"/></svg>Couldn’t change your password. Nothing changed. Check your connection and try again.</div>')
frames.append(settings('p-set-account-password-error',base+' · Couldn’t change',
 'The change did not reach Orbyn. The message sits above the buttons and the form stays filled in, so Change password can be pressed again. Your current password still works.',
 ROWOPEN,form(E,NEWOK,NEWOK,msg=err)))
frames.append(settings('p-set-account-password-done',base+' · Changed',
 'The form closes and the row reads “Changed just now”. A quiet note says what happens next: this device stays signed in, other devices ask for the new password the next time they open.',
 ROWDONE,
 '<div class="t3" style="font-size:12px;line-height:1.5;padding:2px 0 12px;border-bottom:1px solid var(--line)">You’re still signed in here. Your other devices will ask you to sign in again.</div>'))

# ---- other device: clone of the sign-in section ----
c=s.index('<section id="sign-in"'); d=s.index('</section>',c)+10
si=s[c:d]
si=si.replace('id="sign-in"','id="p-set-account-password-other-device"',1)
si=re.sub(r'<h2>.*?</h2><p>.*?</p>','<h2>Sign in · after the password was changed elsewhere</h2><p>What another signed-in device shows the next time it opens: the sign-in card with one quiet line above the fields. The email is filled in; the person enters the new password. No error colour, because nothing went wrong.</p>',si,1,flags=re.S)
si=si.replace('<b style="font-weight:500;font-size:18px">Sign in</b>','<b style="font-weight:500;font-size:18px">Sign in</b><span class="t3" style="font-size:12.5px;line-height:1.5">Your password was changed on another device. Sign in with the new one.</span>',1)
frames.append(si)

# ---- B: sign-up check frames, cloned from step 2 ----
e=s.index('<section id="p-signup-invite-email"'); f=s.index('</section>',e)+10
st=s[e:f]
def su(i,t,p,btn,extra='',banner='',dis=False,email_err=False):
    x=st.replace('id="p-signup-invite-email"','id="'+i+'"',1)
    x=re.sub(r'<h2>.*?</h2><p>.*?</p>','<h2>'+t+'</h2><p>'+p+'</p>',x,1,flags=re.S)
    x=x.replace('<div class="form" style="width:auto"><label>Name (optional)</label>',banner+'<div class="form" style="width:auto"><label>Name (optional)</label>',1)
    x=x.replace('<span class="btn lg" style="justify-content:center">Continue with a password</span>',
      '<span class="btn lg'+(' dis' if dis else '')+'" style="justify-content:center">'+btn+'</span>'+extra,1)
    return x
sec3=lambda m:'<span class="t3" style="font-size:12px">'+m+'</span>'
frames.append(su('p-signup-check-start','Sign up · Checking this device',
 'After Continue with a password, Orbyn checks the device before it sends the code. It takes under a second, sometimes a few. The button reads “Checking this device…” and is disabled; the helper line appears only if it takes longer than 400 ms. No technical terms.',
 'Checking this device…',sec3('This takes a moment.'),dis=True))
frames.append(su('p-signup-check-resend','Sign up · Checking this device · New code',
 'The same check runs when someone asks for a new code on the code step. The link reads “Checking this device…” and is disabled; the helper line shows after 400 ms.',
 'Checking this device…',sec3('This takes a moment.'),dis=True))
frames.append(su('p-signup-check-failed','Sign up · Couldn’t check this device',
 'The check could not finish. It says so plainly and offers Try again; nothing was sent and the form stays filled in.',
 'Try again','',
 '<div class="banner err" style="font-size:12.5px"><svg class="ic sm"><use href="#i-alert"/></svg>We couldn’t finish checking this device. Try again.</div>'))
frames.append(su('p-signup-check-too-many','Sign up · Too many attempts',
 'After too many tries in an hour. The message gives a retry time that counts down live: minutes, then “in under a minute”. The button stays disabled until then; the email stays in the field.',
 'Try again','',
 '<div class="banner warn" style="font-size:12.5px"><svg class="ic sm"><use href="#i-alert"/></svg>Too many attempts. Try again in 42 minutes.</div>',dis=True))

# ---- insertion: settings frames after p-set-account-error; other-device after sign-in; signup after invite-network ----
def insert_after(s,sid,items):
    a=s.index('<section id="%s"'%sid); b=s.index('</section>',a)+10
    return s[:b]+''.join(items)+s[b:]
def nav_after(s,sid,items):
    m=re.search(r'<a href="#%s">[^<]*</a>'%sid,s)
    links=''.join('<a href="#%s">%s</a>'%(re.search(r'id="([^"]+)"',x).group(1),re.search(r'<h2>(.*?)</h2>',x).group(1)) for x in items)
    return s[:m.end()]+links+s[m.end():]
A=frames[:7]; OD=frames[7:8]; SU=frames[8:]
# dedupe: frames[6] and [7] order: 7 settings frames (0-6), then sign-in clone
s=nav_after(s,'p-set-account-error',A); s=insert_after(s,'p-set-account-error',A)
if re.search(r'<a href="#sign-in">',s): s=nav_after(s,'sign-in',OD)
s=insert_after(s,'sign-in',OD)
s=nav_after(s,'p-signup-invite-network',SU); s=insert_after(s,'p-signup-invite-network',SU)
n=len(re.findall(r'<section id=',s))
s=s.replace('176 screens','%d screens'%n)
open(P,'w').write(s)
print('sections',n)
