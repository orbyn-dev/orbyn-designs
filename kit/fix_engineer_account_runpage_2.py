#!/usr/bin/env python3
"""Engineer Designs: Account, sign-out and run-page decisions of record (Products Research, Engineering 2's build).

ACCOUNT
 1. devices-rename and devices-this-device-detail are Planned (design time only: the device client has no rename call).
    "Too new for some actions" stays Planned wherever it is drawn.
 2. devices-list: one item (Remove) in each row's Device menu; no Rename row.
 3. signout-other-device-removed: neutral wording (the Engine answers "removed" and "session ended" with the same 401).
 4. signout-everywhere-blocked: "Deletion is scheduled." with no date; Worker 10's wording and "To sign out every device" line.
 5. New frames: signout-syncing, signout-sync-failed, signout-failed.
RUN PAGE
 6. Save as file uses the system file dialog (remembers the last folder, nothing pre-filled); Copy PR comment never holds a
    local file path ("Run page saved on this device" when a file was saved).
 7. The "Crew run" marker is device-local (the ledger never syncs); runpage-other-device says so.
 8. The proof card stays as an example while Planned: label "Example · Planned".
COPY RULE (workers run as you)
 9. "Workers run as you, with your machine's permissions." next to the Preview label on every trust message: the run page,
    the Start a crew dialogs, Settings > Crew, the crew summary cards.
Idempotent: does nothing once signout-syncing exists.  Run from the repo root.
"""
import re
import sys

P = sys.argv[1] if len(sys.argv) > 1 else 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="signout-syncing"' in s:
    sys.exit(0)

PLANNED = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
PLANNED_H = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
LINE = 'Workers run as you, with your machine’s permissions.'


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


def block_end(h, start):
    """Index just after the element that opens at h[start] (a <div ...>), by balancing div tags."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', h[start:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


APP_H = re.compile(r'(class="app[^"]*"[^>]*style="[^"]*?height:)(\d+)(px)')


def grow(h, px):
    return APP_H.sub(lambda m: m.group(1) + str(int(m.group(2)) + px) + m.group(3), h, count=1)


def add_p(h, text):
    """Append a sentence to the frame's description paragraph (the first <p> after the <h2>)."""
    m = re.search(r'(<h2>.*?</h2><p>)(.*?)(</p>)', h, re.S)
    assert m
    return h[:m.start()] + m.group(1) + m.group(2) + ' ' + text + m.group(3) + h[m.end():]


# ====== 1. Planned: rename and this-device detail; Too new stays Planned ===========================================
PH_H3 = re.compile(r'(<div class="r"><div class="ph">.*?<h3[^>]*>[^<]*</h3>)')


def planned_page(h, note):
    h = re.sub(r'(<h2>[^<]*)(</h2>)', lambda m: m.group(1) + PLANNED_H + m.group(2), h, count=1)
    h = add_p(h, note)
    h = PH_H3.sub(lambda m: m.group(1) + '<span class="st planned" style="margin-left:10px"><i class="sd"></i>Planned</span>', h, count=1)
    return h


NOTE_REN = ('Planned: the device client has no rename call yet, so the beta has no rename. This frame is design time only; '
            'the Device menu in the list has one item, Remove.')
NOTE_THIS = ('Planned: this page needs the rename call the device client does not have yet, so the beta has no this-device '
             'page. This frame is design time only; the device list is the page that is built.')
patch('devices-rename', lambda h: planned_page(h, NOTE_REN))
patch('devices-this-device-detail', lambda h: planned_page(h, NOTE_THIS))

TOO_NEW_PILL = ' <span class="st planned" style="vertical-align:middle;margin-left:4px"><i class="sd"></i>Planned</span>'
TOO_NEW_FRAMES = [m.group(1) for m in re.finditer(r'<section id="([^"]+)">(?:(?!</section>).)*?Too new for some actions', s, re.S)]
assert len(TOO_NEW_FRAMES) == 9, TOO_NEW_FRAMES
for sid in TOO_NEW_FRAMES:
    def f(h):
        # the element inside the app: "...Too new for some actions until 14:20</small>" or in a banner sentence
        h2 = re.sub(r'(Too new for some actions until \d\d:\d\d)(</small>)', lambda m: m.group(1) + TOO_NEW_PILL + m.group(2), h)
        h2 = add_p(h2, '“Too new for some actions” is Planned: the Engine’s trust-age rule is not built yet, so the beta shows no such state.')
        return h2
    patch(sid, f)

# ====== 2. devices-list: Device menu with one item =================================================================
patch('devices-list', lambda h: rep(h, 'Each other device’s menu has Rename and Remove.',
                                     'Each other device has a Device menu button with one item, Remove; there is no Rename in the beta '
                                     '(devices-rename is Planned).'))

# ====== 3. signout-other-device-removed: neutral wording ===========================================================
def other_removed(h):
    h = rep(h, '<h2>This device was removed from the account</h2>', '<h2>Signed out: this device was removed or its sessions ended</h2>')
    m = re.search(r'<h2>.*?</h2><p>(.*?)</p>', h, re.S)
    h = h[:m.start(1)] + (
        'The Engine answers “this device was removed” and “your session ended” with the same 401, so the app cannot tell which '
        'and says so neutrally: “You were signed out. This device may have been removed, or your sessions ended.” It offers '
        'Sign in again; it can also be dismissed and Orbyn keeps working locally, signed out. Shown once.') + h[m.end(1):]
    h = rep(h, 'aria-label="This computer was removed from your account"', 'aria-label="You were signed out"')
    h = rep(h, '<h4>This computer was removed from your account</h4><p>Someone with a trusted device removed it in Account › Devices, so you’re signed out here.</p>',
            '<h4>You were signed out</h4><p>This device may have been removed, or your sessions ended.</p>')
    h = rep(h, 'Sign in again to sync your settings.', 'Sign in again to sync your settings.')
    h = rep(h, '<span class="btn">Sign in</span>', '<span class="btn">Sign in again</span>')
    return h


patch('signout-other-device-removed', other_removed)


# ====== 4. signout-everywhere-blocked: no date =====================================================================
def blocked(h):
    h = rep(h, '<b>Deletion is scheduled for Sat 14 Nov 2026.</b> Your account and its synced data are deleted then. Until then you can cancel the deletion.',
            '<b>Deletion is scheduled.</b> Your account and its synced data are deleted when the waiting time ends. Until then you can cancel the deletion.')
    h = rep(h, 'Scheduled for Sat 14 Nov 2026. Your data on this computer stays.', 'Deletion is scheduled. Your data on this computer stays.')
    h = rep(h, '<h4>Deletion is scheduled</h4><p>Orbyn can’t sign out every session right now.</p>',
            '<h4>Deletion is scheduled.</h4><p>Orbyn can’t sign out every session right now. Sign out everywhere is off while your account is waiting to be deleted. '
            'Signing out of this computer only still works.</p>')
    h = rep(h, '<div><b>Sign out everywhere is off while your account is waiting to be deleted.</b> The deletion is scheduled for Sat 14 Nov 2026. Signing out of this computer only still works.</div>',
            '<div>To sign out every device, wait until the deletion is cancelled or completed.</div>')
    h = rep(h, 'aria-label="Deletion is scheduled"', 'aria-label="Deletion is scheduled."')
    h = add_p(h, 'No date is shown: the account view carries none.')
    return h


patch('signout-everywhere-blocked', blocked)

# ====== 5. New sign-out frames ====================================================================================
base = section('signout-with-unsynced').group(0)
DLG = re.compile(r'<div class="scrim"><div class="dlg".*?</div></div></div></main>', re.S)
assert DLG.search(base)


def make(sid, title, para, dialog):
    f = base.replace('id="signout-with-unsynced"', 'id="%s"' % sid, 1)
    f = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>%s</h2><p>%s</p>' % (title, para), f, count=1, flags=re.S)
    f = DLG.sub(lambda m: dialog + '</div></main>', f, count=1)
    return f


D_SYNCING = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Syncing before signing out" style="width:480px">'
             '<h4>Signing out</h4><div class="ac-wait" role="status"><span class="spin" aria-hidden="true"></span>'
             '<span>Syncing your changes before signing out…</span></div>'
             '<div class="ac-sub">Your settings changes are going to your other devices. This takes a moment.</div>'
             '<div class="acts"><span class="ghost">Cancel</span></div></div></div>')
D_SYNC_FAILED = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Sign out with 3 changes not synced?" style="width:520px">'
                 '<h4>Sign out with 3 changes not synced?</h4><div class="ac-err" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
                 '<span>Couldn’t finish syncing. Your changes are kept on this computer and sync the next time you sign in.</span></div>'
                 '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Sign out, keep changes</span></div></div></div>')
D_FAILED = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Sign out" style="width:480px">'
            '<h4>Sign out</h4><div class="ac-err" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
            '<span>Couldn’t finish signing out. Check this computer’s account page.</span></div>'
            '<div class="acts"><span class="btn">OK</span></div></div></div>')

NEW_FRAMES = [
    ('signout-syncing', 'Account: signing out, syncing first',
     'When there are changes that haven’t synced and there is a connection, “Sync now, then sign out” shows a wait: a spinner and '
     '“Syncing your changes before signing out…”. The device client reports no progress, so there is no bar and no percentage; the '
     'spinner is a still ring with reduced motion. Cancel returns to the Account page and nothing is signed out.', D_SYNCING),
    ('signout-sync-failed', 'Account: syncing didn’t finish before signing out',
     'When nothing goes out within 15 seconds the dialog says so: “Couldn’t finish syncing. Your changes are kept on this computer '
     'and sync the next time you sign in.” Cancel stays signed in; “Sign out, keep changes” signs out and keeps the unsynced changes '
     'on this device. Nothing is discarded.', D_SYNC_FAILED),
    ('signout-failed', 'Account: signing out didn’t finish',
     'When signing out itself fails the dialog says “Couldn’t finish signing out. Check this computer’s account page.” It never says '
     '“Nothing was changed”: the account may already be signed out on this computer. A single OK closes it.', D_FAILED),
]
anchor = section('signout-with-unsynced')
ins = ''.join(make(*a) for a in NEW_FRAMES)
s = s[:anchor.end()] + ins + s[anchor.end():]
m = re.search(r'<a href="#signout-with-unsynced">.*?</a>', s)
links = ''.join('<a href="#%s">%s</a>' % (sid, t) for sid, t, _, _ in NEW_FRAMES)
s = s[:m.end()] + links + s[m.end():]

# ====== 6. Save as file / Copy PR comment: no local path, system file dialog ======================================
FILE_DIALOG = ('Save as file opens the system file dialog, which remembers the last folder; nothing is pre-filled. A path shown in a '
               'frame is an example only.')
NO_PATH = ('The PR comment never contains a local file path (it would leak the person’s username and folders); when a file was saved it '
           'says “Run page saved on this device”, with no path.')
patch('runpage-publish-menu', lambda h: add_p(h, FILE_DIALOG + ' ' + NO_PATH))
patch('runpage-publish-preview', lambda h: add_p(rep(h, 'Run page: ~/Documents/orbyn-runs/login-redirect-142.html', 'Run page saved on this device'),
                                                  FILE_DIALOG + ' ' + NO_PATH))
patch('runpage-published', lambda h: add_p(rep(
    h, 'Saved to ~/Documents/orbyn-runs/login-redirect-142.html on Sat 7 Nov 2026, 15:02.',
    'Saved on Sat 7 Nov 2026, 15:02 to the place you chose in the file dialog: <code>…/login-redirect-142.html</code> '
    '<span class="pf-chip2">Example path</span>.'), FILE_DIALOG))
patch('runpage-publish-error', lambda h: rep(
    h, 'The folder isn’t writable (~/Documents/orbyn-runs: permission denied).',
    'The folder you chose isn’t writable (permission denied).'))
patch('runpage-copied', lambda h: add_p(rep(
    h, 'The Markdown is a short summary, the check results and a path to the saved page if there is one.',
    'The Markdown is a short summary and the check results. When a file was saved it says “Run page saved on this device”, with no path.'),
    NO_PATH))
patch('runpage-static', lambda h: add_p(rep(
    h, 'file:///Users/riley/Documents/orbyn-runs/login-redirect-142.html', 'file:///…/login-redirect-142.html'),
    'The address shown is an example; it is wherever the person saved the file with the system file dialog.'))

# ====== 7. Crew run marker is device-local =========================================================================
MARKER_FRAMES = [m.group(1) for m in re.finditer(r'<section id="([^"]+)">(?:(?!</section>).)*?Crew run', s, re.S)]
assert len(MARKER_FRAMES) == 40, len(MARKER_FRAMES)
MARKER_TXT = ('The “Crew run” marker shows only on the device that ran the crew: the ledger never syncs, so there is no marker and no '
              'link on another device (runpage-other-device).')
for sid in MARKER_FRAMES:
    patch(sid, lambda h: add_p(h, MARKER_TXT))

patch('runpage-other-device', lambda h: add_p(rep(
    rep(h, 'This run is on Anh’s MacBook', 'This run happened on another device.'),
    'Orbyn made this pull request on another device. A run page is made on the device that ran the crew and stays there. Open this pull request on that device, or ask whoever ran it to save the page or copy the PR comment.',
    'A run page is made on the device that ran the crew and stays there. The ledger never syncs, so this device has no link to it. '
    'Open this pull request on the device that ran the crew, or ask whoever ran it to save the page or copy the PR comment.'),
    'The frame names no device and shows no link: the ledger that would say which device it was does not sync.'))

# ====== 8. Proof card: Example · Planned ==========================================================================
n_proof = 0
for sid in re.findall(r'<section id="(runpage[^"]*)">', s):
    def f(h):
        global n_proof
        new = h.replace('<b>Signed proof</b><span class="pf-r"><span class="st planned">Planned</span></span>',
                        '<b>Signed proof</b><span class="pf-r"><span class="st planned">Example · Planned</span></span>')
        n_proof += new.count('Example · Planned') - h.count('Example · Planned')
        return new
    m = section(sid)
    new = f(m.group(0))
    if new != m.group(0):
        s = s[:m.start()] + new + s[m.end():]
assert n_proof >= 10, n_proof

# ====== 9. Copy rule: workers run as you ===========================================================================
NOTE = ('<div class="pf-note" style="margin:8px 0 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
        '<span><span class="pf-chip2">Preview</span> ' + LINE + '</span></div>')
COPY_TXT = ('The plain line “' + LINE + '” sits next to the Preview label: Orbyn keeps the answer key out of the worker’s tools, '
            'and that is all Preview promises.')
n_run = 0
for sid in re.findall(r'<section id="(runpage[^"]*)">', s):
    m = section(sid)
    h = m.group(0)
    if sid == 'runpage-static':
        h2 = rep(h, '</div><div class="pf-sec"><div class="pf-sh"><b>Signed proof</b>', '</div>' + NOTE + '<div class="pf-sec"><div class="pf-sh"><b>Signed proof</b>')
    elif '<div class="pf-hd">' in h:
        a = h.index('<div class="pf-hd">')
        b = block_end(h, a)
        h2 = h[:b] + NOTE + h[b:]
    else:
        continue
    h2 = add_p(h2, COPY_TXT)
    n_run += 1
    s = s[:m.start()] + h2 + s[m.end():]
assert n_run >= 12, n_run

DLG_NOTE = ('<div class="ac-note"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><div><span class="pf-chip2">Preview</span> '
            + LINE + '</div></div>')
for sid in ('profile-picker-crew', 'block-start-crew'):
    patch(sid, lambda h: add_p(rep(h, '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start crew</span></div>',
                                    DLG_NOTE + '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start crew</span></div>'), COPY_TXT))

SET_NOTE = ('<div class="t3" style="font-size:12.5px;padding:10px 0 10px;line-height:1.5"><span class="pf-chip2">Preview</span> ' + LINE + '</div>')
for sid in ('profile-list', 'profile-editor', 'profile-duplicate', 'profile-none', 'profile-invalid', 'profile-in-use'):
    patch(sid, lambda h: add_p(grow(re.sub(r'(<div class="pad" style="gap:\d+px">)', lambda m: m.group(1) + SET_NOTE, h, count=1), 36), COPY_TXT))


def summary_note(h):
    a = h.index('<div class="pa-h">')
    b = block_end(h, a)
    return h[:b] + '<div class="t3" style="font-size:12px">' + LINE + '</div>' + h[b:]


for sid in ('summary-crew-expanded', 'summary-crew-running', 'summary-crew-failed', 'summary-crew-stale', 'summary-crew-narrow'):
    patch(sid, lambda h: add_p(summary_note(h), COPY_TXT))

# ====== write ======================================================================================================
total = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % total, s)
open(P, 'w', encoding='utf-8').write(s)
print('sections', total, 'runpage frames with the line', n_run, 'proof labels', n_proof)
