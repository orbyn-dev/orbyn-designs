#!/usr/bin/env python3
"""Engineer Designs: account gate Off and What syncs (decisions of record, Products Research).

1. ACCOUNT GATE OFF. With the account sign-in gate off (every release for now) Settings > Account is hidden entirely:
   no Account item in the Settings nav, the sidebar footer keeps the plain Settings row with no sync status, nothing
   disabled is drawn. The signed-out page (acct-settings-signed-out) shows only when the gate is on (which includes
   development builds against the local stack; the beta turns the gate on once the eight sign-in conditions hold).
   Frame text on acct-settings-signed-out and acct-settings-signed-in, and one new frame: settings-account-gate-off.
   The Settings nav in every other frame still shows Account because the designs show the gate-on state.
2. WHAT SYNCS. Execution profiles are removed from every What syncs list (Phase 1 syncs only appearance, keybindings,
   and chat and diff preferences). Under the cost rule a profile sets a permission mode, tier and Autopilot mode, so
   another device never applies one automatically: profiles stay on each device. The sync conflict frames use a synced
   setting (Diff view) instead of a profile, the sample-for-later popover has no Profiles row, and the signed-in page
   says in plain words that profiles stay on each device.
Idempotent: does nothing once settings-account-gate-off exists.  Run from the repo root.
"""
import re
import sys

P = sys.argv[1] if len(sys.argv) > 1 else 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="settings-account-gate-off"' in s:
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


# --- 2. What syncs -------------------------------------------------------------------------------------------------
n1 = s.count(', execution profiles.')
n2 = s.count('<li>Execution profiles</li>')
s = s.replace(', execution profiles.', '.')
s = s.replace('<li>Execution profiles</li>', '')

CONFLICT_OLD = ('<b>Default profile</b><small>Crew</small></span><span><b>Careful</b>'
                '<small>Kept the newer change · 14:20</small></span><span>Fast<small>13:55</small></span>')
CONFLICT_NEW = ('<b>Diff view</b><small>Diffs &amp; pull requests</small></span><span><b>Split</b>'
                '<small>Kept the newer change · 14:20</small></span><span>Unified<small>13:55</small></span>')
for sid in ('sync-conflict', 'sync-conflict-resolved'):
    patch(sid, lambda h: h.replace(CONFLICT_OLD, CONFLICT_NEW))

PROFILES_ROW = re.compile(r'<div class="ac-zone later"><b>Profiles</b>.*?</div>')
patch('sync-popover-sample-later', lambda h: PROFILES_ROW.sub('', h, count=1).replace(
    'Profiles, workflows, prompts and trust data are not synced yet and never appear as rows in a real state.',
    'Workflows, prompts and trust data are not synced yet and never appear as rows in a real state. '
    'Execution profiles stay on each device and never sync, so they are not a row here either.'))

STAYS_ROW = ('<div class="srow"><div class="lab2"><b>Execution profiles</b><small>Stay on each device: a profile sets a '
             'permission mode, tier and Autopilot mode, so another device never applies one automatically.</small></div>'
             '<span class="t3" style="font-size:12px">This device only</span></div>')
WHAT_ROW = re.compile(r'(<div class="srow"><div class="lab2"><b>What syncs</b>.*?Settings only</span></div>)', re.S)
APP_H = re.compile(r'(class="app[^"]*"[^>]*style="[^"]*?height:)(\d+)(px)')


def add_row(h):
    h = WHAT_ROW.sub(lambda m: m.group(1) + STAYS_ROW, h, count=1)
    # the page grows by one row (56 px), so its window does too: nothing is cut off at the bottom
    return APP_H.sub(lambda m: m.group(1) + str(int(m.group(2)) + 56) + m.group(3), h, count=1)


ROW_FRAMES = [m.group(1) for m in re.finditer(r'<section id="([^"]+)">(?:(?!</section>).)*?<b>What syncs</b>[^<]*<small>[^<]*</small></div><span class="t3"[^>]*>Settings only</span></div>', s, re.S)]
assert len(ROW_FRAMES) == 21, len(ROW_FRAMES)
for sid in ROW_FRAMES:
    patch(sid, add_row)

# --- 1. Account gate off: frame text ------------------------------------------------------------------------------------
GATE_TXT = (' Account is shown only when the account sign-in gate is on (development builds against the local stack, and the '
            'beta once the sign-in conditions hold). While accounts are switched off in a build, Settings › Account is hidden '
            'entirely and the sidebar footer keeps the plain Settings row (see settings-account-gate-off).')
PROFILE_TXT = (' Execution profiles stay on each device: a profile sets a permission mode, tier and Autopilot mode, so another '
               'device never applies one automatically.')
patch('acct-settings-signed-out', lambda h: h.replace('</p>', GATE_TXT + '</p>', 1))
patch('acct-settings-signed-in', lambda h: h.replace('</p>', GATE_TXT + PROFILE_TXT + '</p>', 1))

# --- 1. Account gate off: the new frame (a Settings page without the Account item) ---------------------------------------
gen = section('s-general').group(0)
NAV_ACCOUNT = '<div class="nav" style="height:28px">Account</div>'
assert gen.count(NAV_ACCOUNT) == 1
frame = gen.replace(NAV_ACCOUNT, '')
frame = frame.replace('id="s-general"', 'id="settings-account-gate-off"', 1)
frame = re.sub(r'<h2>.*?</h2>', '<h2>Settings · Account hidden (accounts off)</h2>', frame, count=1, flags=re.S)
frame = re.sub(
    r'<p>.*?</p>',
    '<p>Account is hidden while accounts are switched off in this build: the Settings list has no Account item, the sidebar '
    'footer keeps the plain Settings row with no avatar or sync status, and nothing disabled-looking is drawn. The Settings list '
    'in every other frame shows Account because those frames draw the account gate on (development builds against the local '
    'stack, and the beta once the sign-in conditions hold). Shown here on General; every other Settings page looks the same '
    'without the Account item.</p>', frame, count=1, flags=re.S)
anchor = section('acct-settings-signed-out')
s = s[:anchor.end()] + frame + s[anchor.end():]
m = re.search(r'<a href="#acct-settings-signed-out">.*?</a>', s)
s = s[:m.end()] + '<a href="#settings-account-gate-off">Settings · Account hidden (accounts off)</a>' + s[m.end():]

total = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % total, s)
open(P, 'w', encoding='utf-8').write(s)
print('sections', total, 'removed what-syncs mentions', n1, '+', n2)
