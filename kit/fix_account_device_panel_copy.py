"""Engineer Designs: new-device approval wording, settings-not-connected frames, Limits row, panel text.
Idempotent: does nothing once acct-device-check-failed exists. Run from the repo root.

A. New-device approval: They don't match (new device only), Don't allow (trusted device), one neutral
   closed state "Denied or cancelled.", approved line without a device name, a failed check that is not final,
   "kept as a backup" removed, the first sync shows a spinner and no count, Settings not connected (page and popover).
B. Details Limits row: "Not reported" unless the engine is Codex (a window is shown only for Codex).
C. pr-list-running: duplicate sentence removed.
D. Panel text: launcher (one Browser tab, single tabs, existing shortcuts), tab menu (no key on Close tab),
   the strip end of panel-browser (Maximise and close only).
"""
import re
import sys

P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="acct-device-check-failed"' in s:
    sys.exit(0)


def sec(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def edit(sid, pairs):
    """Replace exact strings inside one section; every old string must be present exactly once."""
    global s
    m = sec(sid)
    h = m.group(0)
    for old, new in pairs:
        assert h.count(old) == 1, (sid, old[:60], h.count(old))
        h = h.replace(old, new)
    s = s[:m.start()] + h + s[m.end():]


def retitle(sid, old_h2, new_h2):
    global s
    edit(sid, [('<h2>%s</h2>' % old_h2, '<h2>%s</h2>' % new_h2)])
    old = '<a href="#%s">%s</a>' % (sid, old_h2)
    assert s.count(old) == 1, (sid, 'nav')
    s = s.replace(old, '<a href="#%s">%s</a>' % (sid, new_h2))


def add_after(anchor, sid, html, h2):
    global s
    m = sec(anchor)
    s = s[:m.end()] + html + s[m.end():]
    a = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor), s)
    s = s[:a.end()] + '<a href="#%s">%s</a>' % (sid, h2) + s[a.end():]


# ---------- A. device approval ----------
DENIED_BODY = ('A device you trust said no, or the request was cancelled. If this was you, try again, '
               'or sign in from a device you already trust.')

edit('acct-device-waiting', [
    ('the person confirms they match. A person who can’t',
     'the person confirms they match. If they differ, They don’t match on this device closes the request; Cancel stops it. '
     'A person who can’t'),
    ('<div class="ac-acts"><span class="ghost">Cancel</span></div>',
     '<div class="ac-acts"><span class="ghost">Cancel</span><span class="ghost">They don’t match</span></div>'),
])

# the new frame is cloned from the waiting frame before anything else changes
waiting = sec('acct-device-waiting').group(0)
check = waiting.replace('id="acct-device-waiting"', 'id="acct-device-check-failed"')
check = re.sub(r'<h2>.*?</h2><p>.*?</p>',
               '<h2>New device: couldn’t check the request</h2><p>A failed check, not a closed approval. The app could not '
               'reach the server to see whether a trusted device has answered, so nothing is denied, nothing is cancelled and '
               'the sign-in is not over: the request may still be waiting on your other device. The app keeps looking when the '
               'connection returns. Neutral style: no red, no spinner. Cancel stops the request.</p>', check, count=1, flags=re.S)
a = check.index('<div class="ac-card ac-wide">')
b = check.index('</div></div></div></div></div></div></main>')
check = (check[:a] + '<div class="ac-card ac-wide"><h4>Couldn’t check this request.</h4>'
         '<p>This isn’t final: the request may still be waiting on your other device.</p>'
         '<div class="ac-acts"><span class="ghost">Cancel</span></div></div>' + check[b + len('</div>'):])
add_after('acct-device-waiting', 'acct-device-check-failed', check, 'New device: couldn’t check the request')

retitle('acct-device-codes-mismatch', 'New device: the codes didn’t match', 'New device: they don’t match')
edit('acct-device-codes-mismatch', [
    ('When the person on a trusted device says the codes don’t match, the request is closed on both screens. This device is not '
     'signed in and nothing is kept. The message says what happened and what to do without blaming anyone. Red is only the failure message.',
     'The person on the new device taps They don’t match (only the new device offers it; a trusted device offers Don’t allow). '
     'The request closes on both screens, this device is not signed in and nothing is kept. Every closed request reads the same '
     'neutral “Denied or cancelled.” (see acct-device-denied): the screen does not say which, and nothing is red because nothing failed.'),
    ('<h4>The codes didn’t match</h4><div class="ac-err" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
     '<span>The code on the other device wasn’t the same as the one on this screen, so this sign-in was closed. No one is signed in.</span></div>'
     '<p>If you started this sign-in, try again and compare the codes carefully. If you didn’t, you don’t need to do anything.</p>',
     '<h4>Denied or cancelled.</h4><p>' + DENIED_BODY + '</p>'),
])

retitle('acct-device-denied', 'New device: not allowed', 'New device: denied or cancelled')
edit('acct-device-denied', [
    ('If a trusted device says no, this device is not signed in and nothing is kept. The message says what to do next without blaming '
     'anyone. Red is only the failure message.',
     'If a trusted device says no, or the request is cancelled, this device is not signed in and nothing is kept. One neutral message, '
     '“Denied or cancelled.”, covers every closed request and says what to do next without blaming anyone. It is not red: nothing failed.'),
    ('<h4>This sign-in wasn’t allowed</h4><div class="ac-err" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
     '<span>' + DENIED_BODY.split(', or the request')[0] + '. If this was you, try again, or sign in from a device you already trust.</span></div>',
     '<h4>Denied or cancelled.</h4><p>' + DENIED_BODY + '</p>'),
])

edit('acct-device-approve-prompt', [
    ('The two choices are “Codes match · Allow” and “Codes don’t match” (which closes the request, see acct-device-codes-mismatch);',
     'The two choices are “Codes match · Allow” and “Don’t allow” (which closes the request: the new device then reads “Denied or cancelled.”, '
     'see acct-device-denied; only the new device offers “They don’t match”);'),
    ('<span class="ghost">Codes don’t match</span><span class="btn">Codes match · Allow</span>',
     '<span class="ghost">Don’t allow</span><span class="btn">Codes match · Allow</span>'),
])

edit('acct-device-approved', [
    ('<p>Mac mini allowed this sign-in. Finishing up…</p>', '<p>A device you trust allowed this sign-in. Finishing up…</p>'),
])

# ---------- first sync ----------
edit('acct-connect-workspace', [
    (' Your current ones are kept as a backup.', ''),
])
m = sec('acct-connect-progress')
h = m.group(0)
prog = re.search(r'<div class="ac-prog">.*?</small></div>', h, re.S).group(0)
h = h.replace(prog, '<div class="ac-wait" role="status"><i class="spin" aria-hidden="true"></i><span>Combining settings…</span></div>')
h = h.replace('<div class="acts"><span class="ghost">Cancel</span><span class="btn">Keep working</span></div>',
              '<div class="acts"><span class="btn">Keep working</span></div>')
h = h.replace('Syncing · 11 of 24 settings', 'Syncing…')
h = h.replace('<p>The first sync shows its progress in a small dialog and can be dismissed; it keeps going in the background and the sidebar footer reads “Syncing…”. Cancel stops after the current setting and keeps the computer local-only.</p>',
              '<p>The first sync shows a small dialog with a spinner and “Combining settings…”. Orbyn does not know how far it is, so no bar or count is shown '
              '(a still ring with reduced motion). Keep working closes the dialog; the sync keeps going in the background and the sidebar footer reads “Syncing…”. '
              'There is no Cancel.</p>')
assert 'ac-prog' not in h and 'Cancel</span>' not in h.split('class="scrim"')[1] and '11 of 24' not in h
s = s[:m.start()] + h + s[m.end():]

edit('sync-first-sync', [
    ('Syncing · 11 of 24 settings', 'Syncing…'),
    ('and the Settings row counts up.', 'and the Settings row reads “Syncing…” (no count: Orbyn does not know how far it is).'),
])

# ---------- settings not connected ----------
signed = sec('acct-settings-signed-in').group(0)
nc = signed.replace('id="acct-settings-signed-in"', 'id="acct-settings-not-connected"')
nc = re.sub(r'<h2>.*?</h2><p>.*?</p>',
            '<h2>Settings › Account: signed in, settings not connected</h2><p>Signed in, but this computer’s settings were not connected '
            '(Not now in the connect dialog, or sync was never turned on here). The Settings sync row says “Not connected · this computer’s settings '
            'stay here” and offers Connect settings, which opens the same dialog as the first sync (acct-connect-workspace). The sidebar footer reads '
            '“Not connected”. Neutral: nothing failed and nothing is paused.</p>', nc, count=1, flags=re.S)
for old, new in [
    ('<small>Up to date · last synced 09:38</small></div><span class="ghost">Sync now</span><span class="ghost">Pause</span>',
     '<small>Not connected · this computer’s settings stay here</small></div><span class="btn">Connect settings</span>'),
    ('aria-label="Account and sync: Synced"', 'aria-label="Account and sync: Not connected"'),
    ('Trusted since 12 Jul 2026 · 4 months ago · Synced now', 'Trusted since 12 Jul 2026 · 4 months ago'),
    ('<span class="ac-st "><svg class="ic xs" aria-hidden="true"><use href="#i-check2"/></svg>Synced</span>',
     '<span class="ac-st ">Not connected</span>'),
]:
    assert nc.count(old) == 1, old[:50]
    nc = nc.replace(old, new)
add_after('acct-settings-signed-in', 'acct-settings-not-connected', nc, 'Settings › Account: settings not connected')

pf = sec('sync-popover-failed').group(0)
pn = pf.replace('id="sync-popover-failed"', 'id="sync-popover-not-connected"')
pn = re.sub(r'<h2>.*?</h2><p>.*?</p>',
            '<h2>Sync popover: not connected</h2><p>The footer reads “Not connected” and the popover offers Connect settings, which opens the connect '
            'dialog. This computer’s settings stay here until then. Neutral: no red, no amber.</p>', pn, count=1, flags=re.S)
for old, new in [
    ('aria-label="Account and sync: Couldn’t sync"', 'aria-label="Account and sync: Not connected"'),
    ('<span class="ac-st bad"><svg class="ic xs" aria-hidden="true"><use href="#i-alert"/></svg>Couldn’t sync</span>',
     '<span class="ac-st ">Not connected</span>'),
]:
    assert pn.count(old) == 1, old[:50]
    pn = pn.replace(old, new)
a = pn.index('<div class="ac-big">')
b = pn.index('<span class="ac-lnk"')
pn = (pn[:a] + '<div class="ac-big">Not connected</div><div class="ac-sub">This computer’s settings stay here. Connect them to your account '
      'to sync appearance, keybindings and chat and diff preferences.</div><div class="ac-acts"><span class="btn">Connect settings</span></div>' + pn[b:])
add_after('sync-popover-failed', 'sync-popover-not-connected', pn, 'Sync popover: not connected')

# ---------- B. Limits row ----------
LIM = '<span class="t2">5h 62% left <span class="t4">·</span> Weekly 88% left</span>'
n_lim = 0
for sid in re.findall(r'<section id="(thread-details[^"]*)"', s):
    h = sec(sid).group(0)
    if LIM in h:
        edit(sid, [(LIM, '<span class="t3">Not reported</span>')])
        n_lim += 1
edit('thread-details', [
    ('Shell redesign: Details is the popover',
     'Shell redesign: Limits shows a window only for Codex. For Claude Code and OpenCode, as here, the row reads “Not reported”. Details is the popover'),
])
for sid in ['thread-details-limit-near', 'thread-details-limit-reached']:
    edit(sid, [('class="pick">Opus 5.5<', 'class="pick">GPT-5.5<'),
               ('Shell redesign: Details is the popover', 'Shell redesign: a Codex thread, the only engine that reports a window. Details is the popover')])

# ---------- C. pr-list-running ----------
edit('pr-list-running', [
    (' Passing is quiet, not green. Running is blue. Review requested is hidden until the app knows the signed-in GitHub login (data-gated).',
     ' Passing is quiet, not green.'),
])

# ---------- D. panel text ----------
LAUNCH = ['panel-launcher-menu', 'panel-launcher-crew', 'device-launcher', 'device-launcher-disabled', 'workflow-launcher']
for sid in LAUNCH:
    edit(sid, [
        ('Changes<span class="k">⌘⇧G</span>', 'Changes<span class="k">⌘D</span>'),
        ('Browser<span class="k">⌘⇧B</span>', 'Browser<span class="k">⌘⇧J</span>'),
        ('Open file…<span class="k">⌘P</span>', 'Open file…<span class="k"></span>'),
    ])
edit('device-launcher', [('Device<span class="k">⌘⇧D</span>', 'Device<span class="k"></span>')])
edit('panel-launcher-menu', [
    ('Review and comments, Tools, Crew views, and Open file… (⌘P). Changes and Tools are single tabs: choosing one that is already open focuses it. '
     'Browser opens a new tab each time.',
     'Review and comments, Tools, Crew views, and Open file…. Every tab here is a single tab (Files too): choosing one that is already open focuses it. '
     'Browser is one strip tab and its pages are chips with a + inside it, so choosing Browser again brings that tab forward. Duplicate tab is for file tabs only. '
     'The shortcuts shown are the ones the app already has: Changes ⌘D and Browser ⌘⇧J (Ctrl on Windows); other entries show none.'),
])
edit('panel-tab-menu', [
    ('Close all tabs returns the panel to its empty state. Duplicate tab is available for Browser and file tabs only. '
     'With one tab open the menu shows Close tab and Maximise only (see Side panel tabs: one tab).',
     'With several tabs the menu has Close tab, Close other tabs, Close all tabs and Maximise panel; Close tab shows no key, because ⌘W stays the shortcut '
     'for closing the panel. Duplicate tab is added for file tabs only. Close all tabs returns the panel to its empty state. '
     'With one tab open the menu shows Maximise panel only (see Side panel tabs: one tab).'),
    ('Close tab<span class="k">⌘W</span>', 'Close tab<span class="k"></span>'),
])
edit('panel-browser', [
    ('<span class="icb" role="button" aria-label="Close side panel"><svg class="ic sm"><use href="#i-app"/></svg></span>', ''),
    ('Several pages open as chips with a +;', 'One Browser tab; several pages open as chips with a + inside it;'),
])

n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w', encoding='utf-8').write(s)
print('sections', n, 'limits rows', n_lim)
