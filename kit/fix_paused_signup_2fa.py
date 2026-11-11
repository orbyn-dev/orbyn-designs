#!/usr/bin/env python3
"""Engineer Designs: paused sync, device-client labels, one email-code failure, two-factor management Planned.

Decisions of record (Products Research):
1. PAUSED SYNC. New acct-settings-paused (Settings > Account, the person paused sync: "Paused · N changes waiting · last
   synced HH:MM" with Resume sync). New sync-paused-reason (the four reasons side by side) and one frame per reason:
   deletion scheduled (Resume sync disabled: the Engine refuses until the grace period ends), protection, a bad keybindings
   file (Open keybindings link), unknown (generic text with Try again). The sync line reads "Syncing…" while signing in
   or rate-limited (note on sync-line).
2. acct-signup-check, -check-failed and -too-many carry "Built with the device client" (proof of work arrives with it).
3. The Engine does not tell "wrong" from "expired" (every email-code failure answers alike), so acct-signup-code-expired is
   redrawn as the same single failure as acct-signup-code-wrong: "That code didn't work. Check it, or ask for a new one."
   plus a local hint after 30 minutes on the app's own clock: "Codes last 30 minutes. Ask for a new one."
4. Two-factor management is not in the beta: "Manage two-factor on orbyn.dev" becomes a Planned row and the frames say nothing
   about where to manage it. Signing in with an authenticator or recovery code stays as drawn.
Idempotent: does nothing once sync-paused-reason exists.  Run from the repo root.
"""
import re
import sys

P = sys.argv[1] if len(sys.argv) > 1 else 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="sync-paused-reason"' in s:
    sys.exit(0)


def section(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def patch(sid, fn):
    global s
    m = section(sid)
    new = fn(m.group(0))
    assert new != m.group(0), 'no change in ' + sid
    s = s[:m.start()] + new + s[m.end():]


def rep(h, old, new, count=1):
    assert old in h, old[:80]
    return h.replace(old, new, count)


def head(h, title, text):
    h = re.sub(r'<h2>.*?</h2>', '<h2>%s</h2>' % title, h, count=1, flags=re.S)
    return re.sub(r'<p>.*?</p>', '<p>%s</p>' % text, h, count=1, flags=re.S)


def clone(sid, new_id):
    return section(sid).group(0).replace('<section id="%s">' % sid, '<section id="%s">' % new_id, 1)


def insert_after(sid, html, nav_label=None, new_id=None):
    global s
    m = section(sid)
    s = s[:m.end()] + html + s[m.end():]
    if nav_label:
        n = re.search(r'<a href="#%s">.*?</a>' % re.escape(sid), s)
        assert n, 'nav ' + sid
        s = s[:n.end()] + '<a href="#%s">%s</a>' % (new_id, nav_label) + s[n.end():]


# --- 1. Paused sync ------------------------------------------------------------------------------------------------------
PAUSE_ICON = '<svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>'
ZONE = ('<div class="ac-zone"><b>Settings</b><span class="t3" style="font-size:12px">2 waiting</span>'
        '<small>Last synced 09:38</small></div>')
LINK_ACCOUNT = '<span class="ac-lnk" role="link" style="font-size:12px">Account settings</span>'
SUB_STYLE = ' style="font-size:12px;margin-top:2px"'

REASONS = [
    ('deletion', 'deletion scheduled', 'Deletion is scheduled. Sync is paused.',
     ZONE + '<div class="ac-acts"><span class="btn dis" aria-disabled="true">Resume sync</span></div>'
     '<div class="ac-sub"' + SUB_STYLE + '>Resume sync is not available while deletion is scheduled.</div>' + LINK_ACCOUNT,
     'The account is scheduled for deletion. Sync stays paused and Resume sync is turned off, because the Engine refuses to '
     'resume until the deletion period ends.'),
    ('protection', 'protection is changing', 'Sync is paused while protection changes.',
     ZONE + LINK_ACCOUNT,
     'Protection is changing, so sync waits. There is nothing to press: the status clears by itself when the change is done.'),
    ('keybindings', 'keybindings file needs fixing', 'Sync is paused until the keybindings file is fixed.',
     ZONE + '<span class="ac-lnk" role="link" style="font-size:12px;display:block;margin-bottom:6px">Open keybindings</span>'
     + LINK_ACCOUNT,
     'A keybindings file that does not parse pauses sync. Open keybindings goes to the file; once it is fixed sync resumes.'),
    ('unknown', 'unknown reason', 'Sync is paused.',
     ZONE + '<div class="ac-acts"><span class="btn">Try again</span></div>' + LINK_ACCOUNT,
     'When the app does not know why sync is paused it says so plainly and offers Try again.'),
]


def popover_inner(sub, rest):
    return ('<h5>Sync</h5><div class="ac-big">%s Paused</div><div class="ac-sub">%s</div>%s' % (PAUSE_ICON, sub, rest))


base = section('sync-paused').group(0)
POP_START = base.index('<div class="ac-pop"')
pop_style = 'style="left:10px;bottom:48px;width:304px"'
new_frames = ''
for key, label, sub, rest, why in REASONS:
    f = base.replace('<section id="sync-paused">', '<section id="sync-paused-reason-%s">' % key, 1)
    f = head(f, 'Sync: paused, %s' % label,
             'Sync is paused for a reason that is not the person’s choice, so the title stays “Paused” and the sync line reads '
             '“Paused”. The popover gives the reason in plain words. %s' % why)
    k = f.index('<div class="ac-pop"')
    f = f[:k] + '<div class="ac-pop" role="dialog" aria-label="Sync" %s>%s</div></div></div></section>' % (
        pop_style, popover_inner(sub, rest))
    new_frames += f

cards = ''
for key, label, sub, rest, why in REASONS:
    cards += ('<div style="width:304px"><div class="ac-sub" style="margin-bottom:6px">%s</div>'
              '<div class="ac-pop" style="position:static;width:304px" role="group" aria-label="Sync popover, %s">%s</div></div>'
              % (label[0].upper() + label[1:], label, popover_inner(sub, rest)))
overview = ('<section id="sync-paused-reason"><h2>Sync: paused for a reason other than the person</h2><p>When sync is paused '
            'by something other than the person the popover says why instead of a bare “Sync is paused.” The title is “Paused” '
            'and the sidebar status reads “Paused” in every case. Deletion scheduled turns Resume sync off (the Engine refuses '
            'until the deletion period ends); protection changing and a bad keybindings file show no Resume button, the second with '
            'an Open keybindings link; an unknown reason keeps the generic text with Try again. Each case has its own frame '
            '(sync-paused-reason-deletion, -protection, -keybindings, -unknown).</p><div class="stage"><div '
            'class="app" style="display:grid;grid-template-columns:repeat(2,304px);grid-template-rows:auto auto;gap:20px 24px;align-items:start;padding:24px;'
            'height:auto;width:max-content;max-width:100%%">%s</div></div></section>' % cards)
m = section('sync-paused')
s = s[:m.end()] + overview + new_frames + s[m.end():]
n = re.search(r'<a href="#sync-paused">.*?</a>', s)
assert n
links = '<a href="#sync-paused-reason">Sync: paused, other reasons</a>' + ''.join(
    '<a href="#sync-paused-reason-%s">Sync: paused, %s</a>' % (k, l) for k, l, *_ in REASONS)
s = s[:n.end()] + links + s[n.end():]

patch('sync-line', lambda h: rep(
    h, 'Phase 1 syncs personal settings only;',
    'While signing in, or when the server asks the app to slow down, it reads “Syncing…”. Phase 1 syncs personal settings only;'))

# Settings > Account with sync paused by the person
paused = clone('acct-settings-signed-in', 'acct-settings-paused')
paused = head(paused, 'Settings › Account: sync paused',
              'When the person has paused sync the Settings sync row says so with the number of changes waiting and the time of '
              'the last sync: “Paused · 2 changes waiting · last synced 09:38”, and its one action is Resume sync (Sync now and Pause '
              'are not shown). The sidebar status reads “Paused” (see sync-paused). Nothing else on the page changes. Paused for a '
              'reason that is not the person’s choice is in sync-paused-reason.')
paused = rep(paused, '<small>Up to date · last synced 09:38</small></div><span class="ghost">Sync now</span><span class="ghost">Pause</span>',
             '<small>Paused · 2 changes waiting · last synced 09:38</small></div><span class="ghost">Resume sync</span>')
paused = rep(paused, 'aria-label="Account and sync: Synced"><span class="ac-avs" aria-hidden="true">S</span><span class="ac-st ">'
             '<svg class="ic xs" aria-hidden="true"><use href="#i-check2"/></svg>Synced</span>',
             'aria-label="Account and sync: Paused"><span class="ac-avs" aria-hidden="true">S</span><span class="ac-st ">'
             '<svg class="ic xs" aria-hidden="true"><use href="#i-pause"/></svg>Paused</span>')
insert_after('acct-settings-signed-in', paused, 'Settings › Account: sync paused', 'acct-settings-paused')

# --- 2. Device-client labels ----------------------------------------------------------------------------------------------
TAG = '<span class="ac-tag" style="margin-left:8px;vertical-align:middle">Built with the device client</span>'
LABEL_TXT = (' This state is built with the device client (engine v0.2.0): the Engine already asks for proof of work and the client '
             'must handle it, but the app builds against a server without it until then.')
for sid, h4 in (('acct-signup-check', 'Checking this device'),
                ('acct-signup-check-failed', 'We couldn’t finish checking this device'),
                ('acct-signup-too-many', 'Too many attempts')):
    patch(sid, lambda h, h4=h4: rep(rep(h, '<h4>%s</h4>' % h4, '<h4>%s%s</h4>' % (h4, TAG)), '</p><div class="stage">',
                                    LABEL_TXT + '</p><div class="stage">'))

# --- 3. One email-code failure --------------------------------------------------------------------------------------------
patch('acct-signup-code-wrong', lambda h: rep(rep(
    h, 'A wrong code turns the field red and says “That code isn’t right. Use the code in the newest email.”',
    'A code that does not work turns the field red and says “That code didn’t work. Check it, or ask for a new one.” The Engine '
    'answers every email-code failure the same way (a wrong code, a dead code, a limit), so the app never says why'),
    'That code isn’t right. Use the code in the newest email.', 'That code didn’t work. Check it, or ask for a new one.'))
patch('acct-signup-email-code', lambda h: rep(
    h, 'The pending sign-up expires after 30 minutes.',
    'A code lasts 30 minutes; a failure never says why, only that the code didn’t work.'))
expired = section('acct-signup-code-expired').group(0)
expired = head(expired, 'Create account: code didn’t work, 30 minutes later',
               'This is the same single failure as acct-signup-code-wrong. The Engine does not tell a wrong code from an old one, so '
               'the app never says a code “expired”: the field stays red with what was typed and the same message. The one addition is '
               'local: 30 minutes after the app asked for the code (the app’s own clock, not the server) a quiet line under the field says '
               '“Codes last 30 minutes. Ask for a new one.” and Send a new code becomes the main action.')
OLD_ERR = ('<div class="ac-err" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
           '<span>That code has expired. Send a new code to continue.</span></div>')
OLD_FLD = ('<div class="pd-fld"><span>8-character code</span><div class="tin ac-code" aria-label="8-character code">'
           '<span class="acph">ABCD-EFGH</span></div></div><div class="ac-acts"><span class="btn dis">Verify</span></div>'
           '<div class="ac-acts"><span class="btn">Send a new code</span></div>')
NEW_FLD = ('<div class="pd-fld"><span>8-character code</span><div class="tin ac-code bad" aria-label="8-character code">'
           '<span>K7QM-R4TX</span></div><small class="pd-err">That code didn’t work. Check it, or ask for a new one.</small>'
           '<small class="ac-sub" style="margin-top:4px">Codes last 30 minutes. Ask for a new one.</small></div>'
           '<div class="ac-acts"><span class="btn">Send a new code</span><span class="ghost">Verify</span></div>')
expired = rep(expired, OLD_ERR, '')
expired = rep(expired, OLD_FLD, NEW_FLD)
m = section('acct-signup-code-expired')
s = s[:m.start()] + expired + s[m.end():]

# --- 4. Two-factor management is Planned ---------------------------------------------------------------------------------
ROW_OLD = ('<div class="srow"><div class="lab2"><b>Two-factor</b><small>On · authenticator app · 10 recovery codes, each works '
           'once. Turning it off asks for your password on orbyn.dev.</small></div><span class="ghost">Manage on orbyn.dev</span></div>')
ROW_NEW = ('<div class="srow"><div class="lab2"><b>Two-factor</b><small>On · authenticator app · 10 recovery codes, each works '
           'once.</small></div><span class="ghost dis">Manage</span><span class="st planned"><i class="sd"></i>Planned</span></div>')
NARROW_OLD = '<div class="srow"><div class="lab2"><b>Two-factor</b><small>On · manage on orbyn.dev</small></div></div>'
NARROW_NEW = ('<div class="srow"><div class="lab2"><b>Two-factor</b><small>On · authenticator app</small></div>'
              '<span class="st planned"><i class="sd"></i>Planned</span></div>')
ROW_OLD_DIS = ROW_OLD.replace('<span class="ghost">Manage', '<span class="ghost dis">Manage')  # the dimmed error and offline pages
n_row = s.count(ROW_OLD) + s.count(ROW_OLD_DIS)
n_nar = s.count(NARROW_OLD)
s = s.replace(ROW_OLD, ROW_NEW).replace(ROW_OLD_DIS, ROW_NEW).replace(NARROW_OLD, NARROW_NEW)
patch('acct-settings-signed-in', lambda h: rep(
    h, 'two-factor managed on orbyn.dev with its ten recovery codes, passkeys Planned',
    'two-factor (managing it is Planned; signing in with an authenticator or recovery code works when the account has it on), '
    'passkeys Planned'))
patch('acct-2fa-code', lambda h: rep(
    h, 'Turning two-factor on or off is done on orbyn.dev in the beta.',
    'Managing two-factor (turning it on or off) is Planned; signing in with a code works when the account has it on.'))
patch('acct-2fa-recovery', lambda h: rep(rep(rep(
    h, 'Ten are made when two-factor is set up on orbyn.dev, each works once and is shown once.',
    'Ten are made when two-factor is set up, each works once and is shown once.'),
    ' After signing in with one, Orbyn says how many are left and offers to make new ones on orbyn.dev.',
    ' After signing in with one, Orbyn says how many are left.'),
    'you saved when you set up two-factor on orbyn.dev.', 'you saved when you set up two-factor.'))
patch('acct-2fa-recovery-wrong', lambda h: rep(
    h, 'you saved when you set up two-factor on orbyn.dev.', 'you saved when you set up two-factor.'))
patch('acct-reauth', lambda h: rep(
    h, 'turning two-factor off (that happens on orbyn.dev, so the app shows this only where it links there)',
    'turning two-factor off (Planned in the app, and it asks the same way)'))

left = [i for i, body in re.findall(r'<section id="([^"]+)">(.*?)</section>', s, re.S)
        if i.startswith(('acct-', 'devices-', 'signout-', 'sync-')) and re.search(r'two-factor[^.]{0,80}orbyn\.dev|orbyn\.dev[^.]{0,80}two-factor|Manage on orbyn', re.sub(r'<[^>]+>', ' ', body), re.I)]
assert not left, left
total = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % total, s)
open(P, 'w', encoding='utf-8').write(s)
print('sections', total, 'two-factor rows', n_row, '+', n_nar)
