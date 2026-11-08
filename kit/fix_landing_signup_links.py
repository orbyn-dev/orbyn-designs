"""Planner Designs: landing keeps Get started + See how it works + a quiet Sign in link; sign-up step 2 ends at its button
(no sign-in link, no Use without an account; both belong to step 1 only). Idempotent. Run from the repo root."""
import sys
P = 'artifacts/planner-designs.html'
s = open(P).read()
MARK = 'Get started goes to sign-up step 1'
if MARK in s:
    sys.exit(0)

def section(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')

# landing
a, b = section('landing')
t = s[a:b]
t = t.replace('with one primary action. A planner for anyone.',
  'with one primary action. A planner for anyone. Get started goes to sign-up step 1 (the invite code). See how it works opens the planner page on orbyn.dev in the browser. Returning people use the quiet Sign in link. There is no Use without an account here: it lives on sign-up step 1.')
old = '<span class="btn">Get started</span></div></main>'
assert old in t
t = t.replace(old, '<span class="btn">Get started</span></div><span class="t3" style="font-size:12px;text-decoration:underline">Sign in</span></main>')
s = s[:a] + t + s[b:]

# sign-up (step 2)
a, b = section('sign-up')
t = s[a:b]
t = t.replace(' “Use without an account” keeps everything on this device and can be connected to an account later.',
  ' Step 2 and later end at their button: “Already have an account? Sign in” and “Use without an account” are offered on step 1 only (Use without an account keeps everything on this device and can be connected to an account later).')
for x in ('<span class="t3" style="font-size:12px">Already have an account? Sign in</span>',
          '<span class="t3" style="font-size:12px;text-decoration:underline">Use without an account</span>'):
    assert x in t
    t = t.replace(x, '')
s = s[:a] + t + s[b:]
open(P, 'w').write(s)
