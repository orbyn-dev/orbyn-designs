#!/usr/bin/env python3
"""Claims sweep (B), first part: the account, sync, devices, sign-out and update frames are TARGET DESIGN.

True today: the beta ships with the account gate OFF in every distributed build (no sign-in, no sync, the Engine client
is debug/test-only, the Engine snapshot is in memory only), and the unsigned build has no update channel (issue
orbyn-dev/orbyn-engineering#537). The frames stay (ids stable, Engineering builds the gate items from them in
development builds) but must not read as shipped:

  * each target frame gets a small muted label "After the beta" next to its heading and one muted closing sentence in
    its description ("Target design: ..."); nothing else in those frames changes;
  * a few beta-facing frames carried live update, sync or remote-access state: they now say what is true.

Frame ids are unchanged. Idempotent: every edit checks for its new text first and fails loudly if neither text is found.
Run from the repository root:  python3 kit/fix_claims_sweep_b1.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
IDS = os.path.join(HERE, 'claims_sweep_b1_ids.json')

src = open(PATH, encoding='utf-8').read()
ids = json.load(open(IDS))

ACCOUNT = 'Target design: the account is off in this beta build.'
UPDATE = 'Target design: the unsigned beta build has no update channel.'

CSS_ANCHOR = 'section>p{margin:0;color:var(--ink2);max-width:76ch}\n'
CSS = ('.sbb-label{display:inline-block;margin-left:10px;padding:1px 9px;border:1px solid var(--rule);border-radius:999px;'
       'font-size:11.5px;font-weight:400;letter-spacing:0;color:var(--ink2);vertical-align:middle;white-space:nowrap}\n'
       '.sbb-note{color:var(--ink2)}\n')


def span(sid):
    a = src.index('<section id="%s"' % sid)
    b = src.index('</section>', a) + len('</section>')
    return a, b


def edit(sid, old, new, count=1):
    """Replace `old` with `new` inside section sid; a no-op when the new text is already there."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if old not in sec:
        if new and new in sec:
            return
        if new == '':
            return
        sys.exit('MISSING in %s: %r' % (sid, old[:100]))
    if sec.count(old) != count:
        sys.exit('COUNT %d != %d in %s: %r' % (sec.count(old), count, sid, old[:100]))
    src = src[:a] + sec.replace(old, new) + src[b:]


def label(sid, sentence):
    """Add the 'After the beta' label to the heading and the closing sentence to the description."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if 'sbb-label' in sec:
        return
    h_end = sec.index('</h2>')
    p_end = sec.index('</p>', h_end)
    if sec[h_end:h_end + len('</h2><p>')] != '</h2><p>':
        sys.exit('no description paragraph after the heading in %s' % sid)
    note = (' <span class="sbb-note">' + sentence + '</span>') if sentence else ''
    sec = (sec[:h_end] + '<span class="sbb-label">After the beta</span>' + sec[h_end:p_end] + note + sec[p_end:])
    src = src[:a] + sec + src[b:]


# ---- CSS (one block, page level) ---------------------------------------------------------------------------------------
if '.sbb-label' not in src:
    if CSS_ANCHOR not in src:
        sys.exit('CSS anchor missing')
    src = src.replace(CSS_ANCHOR, CSS_ANCHOR + CSS, 1)

# ---- beta-facing frames that carried live update, sync or remote-access state ---------------------------------------
UPD_TEXT_OLD = '<span class="t3" style="font-size:12px">Update 0.43.0 downloaded · what’s new</span>'
UPD_TEXT_NEW = '<span class="t3" style="font-size:12px">This build has no update channel.</span>'
UPD_BTNS = '<span style="margin-left:auto;display:flex;gap:6px"><span class="ghost">Later</span><span class="btn">Restart to update</span></span>'
UPD_ROW = '<div class="srow"><div class="lab2"><b>Check for updates automatically</b></div><span class="tgl on"></span></div>'

for sid in ('s-about', 'logo-settings-about'):
    edit(sid, UPD_TEXT_OLD, UPD_TEXT_NEW)
    edit(sid, UPD_BTNS, '')
    edit(sid, UPD_ROW, '')
edit('s-about', '<h2>Settings · About and updates</h2>', '<h2>Settings · About</h2>')
edit('s-about',
     'Version, updates, a way to start triage, licences, third-party notices and the orbyn.dev link. '
     'An update downloads in the background and asks only to restart. ',
     'Version, a way to start triage, licences, third-party notices and the orbyn.dev link. '
     'This beta build has no update channel, so it offers no update and no update setting. ')

# Brand frame about the update card and pill: the specimen stays, labelled.
label('logo-cards', UPDATE)

# Maintenance: app updates.
edit('s-x-maint-updates',
     'This is the same setting as About’s “Check for updates automatically”; it is shown here and About links to it.',
     'In a build with an update channel this is the same setting as About’s “Check for updates automatically”.')
label('s-x-maint-updates', UPDATE)
label('s-x-maint-updates-states', UPDATE)

# Offline taxonomy: sync does not exist in the beta; remote access needs an account.
edit('conn-defs', 'Agent replies, GitHub, outside web pages, sync.', 'Agent replies, GitHub and outside web pages.')
edit('conn-defs', 'Threads, agents, files, terminal, sync. Messages are not queued.',
     'Threads, agents, files and terminal. Messages are not queued.')
edit('conn-defs', 'With remote access, the Mac that runs your threads is asleep or offline.',
     'With remote access (after the beta: it needs an account), the Mac that runs your threads is asleep or offline.')
edit('conn-defs', 'Reading the last synced threads on this device.', 'Reading the threads already loaded on this device.')
edit('conn-remote', 'Threads read from sync; a reply queues for that Mac.',
     'Threads show what was last loaded; a reply queues for that Mac.')
label('conn-remote', None)   # its description already says it: "After the beta: remote access needs an account ..."

# Theme and icon are local.
edit('s-x-appearance-env',
     'Anyone who opens this computer’s threads from another device sees this theme and icon.',
     'Anyone who opens this computer’s threads sees this theme and icon.')


# ---- description defects found while looking at the headings -----------------------------------------------------------
# The Updates descriptions repeated two sentences twice.
DUP = ('Update everything is the only update action in this dialog; updating one item at a time stays in Providers (agent CLIs) '
       'and Projects (the Skills library). The app row has a “What’s new” disclosure that opens its release notes, and the '
       'Skills library row lists the incoming changes; agent CLI rows and rows that are up to date have none. ')
for sid in ('update', 'update-current'):
    edit(sid, DUP + DUP, DUP)

# The beta ships with the account gate off: it is not one of the builds where Account is shown.
for sid in ('acct-settings-signed-out', 'acct-settings-signed-in', 'settings-account-gate-off'):
    edit(sid, '(development builds against the local stack, and the beta once the sign-in conditions hold)',
         '(development builds against the local stack; the beta ships with accounts off)')

# Missing full stop in a description (found on the heading strip).
edit('acct-signup-code-wrong', 'so the app never says why The field keeps what was typed', 'so the app never says why. The field keeps what was typed')

# ---- the target group (first part) ----------------------------------------------------------------------------------
for sid in ids['first']:
    label(sid, UPDATE if sid.startswith('update') else ACCOUNT)

open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d target frames labelled, %d beta-facing frames corrected' % (len(ids['first']), len(ids['beta'])))
