#!/usr/bin/env python3
"""QA follow-up for PR #159 on planner-designs.html (idempotent).
1) Booking host name: a field on the booking page itself (Planned), shown to guests, per booking page, not an account name.
2) Defects found in the by-eye pass are added below as small, named patches."""
import re, sys
P = "artifacts/planner-designs.html"
src = open(P, encoding="utf-8").read()
orig = src
NOTE = " The host name is a field on this booking page (Planned), shown to guests; it belongs to the booking page, not to an account."
def sec(i):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), src, re.S)
    return m
def patch_sec(i, fn):
    global src
    m = sec(i)
    if not m: print("MISSING", i); return
    new = fn(m.group(0))
    if new != m.group(0):
        src = src[:m.start()] + new + src[m.end():]
# 1a) note on every booking frame that shows the host name
for i in ["booking-public", "booking-form", "booking-sent", "booking-none", "booking-accepted", "booking-phone"]:
    def f(s):
        if "belongs to the booking page" in s: return s
        return s.replace("so the beta app hides it.</p>", "so the beta app hides it." + NOTE + "</p>", 1)
    patch_sec(i, f)
# 1b) booking: requests wait for you (no account name)
patch_sec("booking", lambda s: s.replace("requests wait for Sam.", "requests wait for you."))
# 1c) booking-new: Host name field under Name
def hostfield(s):
    if "Host name" in s: return s
    s = s.replace('<span class="v">Intro call</span></div></div>\n<div class="fld "><label>Link</label>',
                  '<span class="v">Intro call</span></div></div>\n<div class="fld "><label>Host name <span class="st planned" style="margin-left:6px"><i class="sd"></i>Planned</span></label><div class="inp"><span class="v">Sam Arden</span></div><small class="hint">Shown to guests on this booking page. It belongs to this page, not to your account.</small></div>\n<div class="fld "><label>Link</label>', 1)
    s = s.replace("Name, link, length, hours and which calendars count as busy.", "Name, host name, link, length, hours and which calendars count as busy.", 1)
    return s
patch_sec("booking-new", hostfield)

# ---------------------------------------------------------------------------
# Strict by-eye pass on the frames changed by PR #159 (each item = one defect seen in Light/Dark/Dim)
def sub_all(old, new, count=0):
    """replace in the whole page (idempotent because `new` no longer contains `old`)"""
    global src
    if old in src:
        src = src.replace(old, new) if not count else src.replace(old, new, count)
def regex_all(pat, rep):
    global src
    src = re.sub(pat, rep, src)

sub_all('<label>Host name <span class="st planned"><i class="sd"></i>Planned</span></label>', '<label>Host name <span class="st planned" style="margin-left:6px"><i class="sd"></i>Planned</span></label>')
# D1 busy buttons: the spinner was invisible / missing and the label sat at 40% opacity.
if "/*qa159-busy*/" not in src:
    sub_all(".btn.dis{opacity:.4}", ".btn.dis{opacity:.4}\n/*qa159-busy*/.btn.dis.busy,.btn.busy{opacity:.9}.btn.busy .spin{border-color:color-mix(in srgb,currentColor 28%,transparent);border-top-color:currentColor}.skel{background:var(--sel)}.pill-in-sb{transform:translate(-100%,-50%)!important}", 1)
sub_all('/*qa159-busy*/.btn.busy{opacity:.9}', '/*qa159-busy*/.btn.dis.busy,.btn.busy{opacity:.9}')
regex_all(r'class="btn( lg| sm)? dis"([^>]*)>(<i class="spin"[^>]*></i>(?:&nbsp;)?)(Checking|Changing)', r'class="btn\1 dis busy"\2>\3\4')
# no spinner drawn in these checking buttons: add one
sub_all('<span class="btn lg dis" style="justify-content:center">Checking this device…</span>', '<span class="btn lg dis busy" style="justify-content:center"><i class="spin"></i>&nbsp;Checking this device…</span>')
sub_all('<span class="btn dis">Changing…</span>', '<span class="btn dis busy"><i class="spin"></i>&nbsp;Changing…</span>')

# D2 settings row: label and button both said "Sign out everywhere"
sub_all('<div class="kv" style="height:44px"><span>Sign out everywhere</span><b><span class="ghost sm">Sign out everywhere</span></b></div>',
        '<div class="kv" style="height:56px"><span>Sessions<small class="t3" style="display:block;font-size:11.5px;margin-top:2px">Ends every session, including this one.</small></span><b><span class="ghost sm">Sign out everywhere</span></b></div>')
# D3 blocked while deletion is scheduled: the underlying button is off
def blocked(s):
    return s.replace('<b><span class="ghost sm">Sign out everywhere</span></b>', '<b><span class="ghost sm dis">Sign out everywhere</span></b>')
patch_sec("p-signout-everywhere-blocked", blocked)

# D4 width pill covered the "17:00" label: keep the pill inside the sidebar, right edge on the rail
def pill(s):
    s = re.sub(r'<div class="sbpill" style="left:(\d+)px">', lambda m: '<div class="sbpill pill-in-sb" style="left:%dpx">' % (int(m.group(1)) - 8), s)
    return s
for i in ["p-sidebar-dragging", "p-sidebar-min", "p-sidebar-max"]:
    patch_sec(i, pill)

# D6 week-empty: header counts follow the three events and four tasks drawn
def weekempty(s):
    s = s.replace("5 events, 4 tasks", "3 events, 4 tasks")
    return s.replace('<div class="stat"><small>Today</small><b>8</b></div>', '<div class="stat"><small>Today</small><b>6</b></div>', 1)
patch_sec("p-today-week-empty", weekempty)

# D7 "Until 06:00" wrapped in the time column
for i in ["p-today-overnight", "p-today-overnight-long"]:
    patch_sec(i, lambda s: s.replace('<span class="time">Until 06:00</span>', '<span class="time">to 06:00</span>').replace("shows “Until 06:00”", "shows “to 06:00”"))
# D9 overnight-long: stat cards agree with the list (four rows, nothing overdue)
def ovl(s):
    s = s.replace('<div class="stat"><small>Today</small><b>8</b></div>', '<div class="stat"><small>Today</small><b>4</b></div>', 1)
    return s.replace('<div class="stat"><small>Overdue</small><b style="color:var(--amber-text)">1</b></div>', '<div class="stat"><small>Overdue</small><b>0</b></div>', 1)
patch_sec("p-today-overnight-long", ovl)

# D10 assignee menu: footnote touched the menu edge
patch_sec("p-task-assignee", lambda s: s.replace('style="padding:6px 9px;white-space:normal;line-height:1.4">Jordan', 'style="padding:6px 9px 12px;white-space:normal;line-height:1.4">Jordan'))
# D11 archived project: one Restore action (header) instead of two
patch_sec("p-project-archived", lambda s: s.replace('<span class="end"><span class="ghost sm">Restore</span></span>', ''))
# D12 permission menu covered the explanation: move the note below the open menu
patch_sec("p-share-permission", lambda s: s.replace('<div class="pm-note">Changing Maya', '<div class="pm-note" style="margin-top:34px">Changing Maya'))

# D15 "Sign in" read as plain text: underline it like "Use without an account"
sub_all('<span class="t3" style="font-size:12px">Already have an account? Sign in</span>',
        '<span class="t3" style="font-size:12px">Already have an account? <span style="text-decoration:underline;text-underline-offset:2px;color:var(--t2)">Sign in</span></span>')
# D16 amber is for Needs you only: throttle = neutral, a failed check = error tint
def neutral(s):
    return s.replace('<div class="banner warn" style="font-size:12.5px"><svg class="ic sm"><use href="#i-clock"/></svg>Too many tries', '<div class="banner" style="font-size:12.5px"><svg class="ic sm"><use href="#i-clock"/></svg>Too many tries')
for i in ["p-signup-invite-limited", "p-signup-invite-phone"]:
    patch_sec(i, neutral)
patch_sec("p-signup-invite-network", lambda s: s.replace('<div class="banner warn" style="font-size:12.5px"><svg class="ic sm"><use href="#i-alert"/></svg>Couldn’t check the code', '<div class="banner err" style="font-size:12.5px"><svg class="ic sm"><use href="#i-alert"/></svg>Couldn’t check the code'))
patch_sec("p-signup-check-too-many", lambda s: s.replace('<div class="banner warn" style="font-size:12.5px"><svg class="ic sm"><use href="#i-alert"/></svg>Too many attempts', '<div class="banner" style="font-size:12.5px"><svg class="ic sm"><use href="#i-clock"/></svg>Too many attempts'))
patch_sec("p-reauth-throttled", lambda s: s.replace('<div class="banner err" role="alert" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>Too many attempts', '<div class="banner" role="alert" style="font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Too many attempts'))

# D17 resend frame drew the email/password form; draw the code step with the link checking
def resend():
    global src
    v = sec("verify")
    r = sec("p-signup-check-resend")
    if not v or not r: return
    vs = v.group(0); rs = r.group(0)
    if "Checking this device" in rs[rs.find('<div class="stage">'):] and "Step 3 of 4" in rs: return
    stage = vs[vs.find('<div class="stage">'):]
    stage = stage.replace('<span class="t3" style="font-size:12.5px">Send a new code in 1:00</span>',
        '<span class="t3" style="font-size:12.5px;display:inline-flex;gap:6px;align-items:center"><i class="spin"></i>Checking this device…</span><span class="t3" style="font-size:12px">This takes a moment.</span>')
    head = rs[:rs.find('<div class="stage">')]
    new = head + stage
    src = src[:r.start()] + new + src[r.end():]
resend()

# D18 recovery push: Planned pill sat in the middle of the sentence
patch_sec("p-recovery-push", lambda s: s.replace('Open Orbyn on a device you trust to cancel it. <span class="st planned"><i class="sd"></i>Planned</span></span>', 'Open Orbyn on a device you trust to cancel it.</span><br><span class="st planned" style="margin-top:6px"><i class="sd"></i>Planned</span>'))

# Contrast: avatar initials (white on --c1 blue was 3.68 light, 2.54 dark/dim) and light amber text (4.48)
if "/*qa159-contrast*/" not in src:
    sub_all(".app{--amber-text:#9a5705}", ".app{--amber-text:#8f5104}\n/*qa159-contrast*/.avatar[style*=\"var(--c1)\"]{background:#2563eb!important}.app[data-th=\"dark\"] .avatar[style*=\"var(--c1)\"],.app[data-th=\"dim\"] .avatar[style*=\"var(--c1)\"],.phone[data-th=\"dark\"] .avatar[style*=\"var(--c1)\"],.phone[data-th=\"dim\"] .avatar[style*=\"var(--c1)\"]{background:#60a5fa!important;color:#0b1220}", 1)
if "--check" in sys.argv:
    print("changed" if src != orig else "no change")
else:
    if src != orig:
        open(P, "w", encoding="utf-8").write(src); print("updated")
    else: print("no change")
