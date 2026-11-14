#!/usr/bin/env python3
"""Engineer Designs: where THE CODE DECIDES, the account and update frames. Compared with the real app
(orbyn-dev/orbyn-engineering origin/main a69873b5, read only: web/src/features/account/{SignInCard,Card,account.css,ConnectDialogs,
SignedInPage,SignedInSection,DeviceRows,AccountSection}.tsx, features/settings/providers/UpdateAll.tsx,
features/settings/sections/{AboutSection,parts}.tsx, features/workspace/app-chrome/QuitConfirmation.tsx, product/runs/stateLabels.ts).
Sign-in is off in every build, so the account frames stay target design (After the beta). Rule: what the code lacks gets a small
Planned label on that element; where the code has something the frame lacks, the frame draws the code. Only <section> frames change.
Ids and order are unchanged. Idempotent: an edit that is already applied is skipped. From the repository root:
  python3 kit/fix_account_code_differences.py

  1. "Forgot your password?" has no counterpart in SignInCard (links: New here? and Create an account): Planned on the link, 8 frames.
  2. ConnectDone draws only "<b>N settings synced.</b>" and Done. The second sentence and Review changes stay, each Planned.
  3. SignedInPage has Sync, Devices (Manage devices, DevicesNote) and Account (Sign out, Sign out everywhere): no Security group and no
     Delete account row. Planned on the Security heading and on the Delete account row (the Password, Two-factor and Passkeys rows
     already carry their own). The narrow frame lacked the rows the code draws there: What syncs, Execution profiles, Pause,
     Manage devices and the Account group.
  4. UpdateAllFacts: "Skipped: <name> has no installer Orbyn recognises." The OpenCode sentence is not in the code.
  5. AboutSection draws AutomaticUpdateChecks (Toggle "Check for updates automatically", on unless the setting is false) and no
     "no update channel" line; Third-party notices is not in the code (Planned).
  6. SignInCard shows the throttled notice as <Failure> (.ac-err, color: var(--color-danger)): red, as the network notice.
  7. Header status of a thread waiting on an approval is runStateLabels.awaiting_approval = "Waiting for you" (attention-*).
  8. details-popover-narrow: the thread waits on an approval (decline text) but its header drew only the spinner and its pickers
     were at full strength. Header Waiting for you, pickers dimmed, Stop (as mcpaccess-narrow). signout-other-device-removed is
     already dimmed; x-side-* and x-chat-compacting are not Working headers.
  9. QuitConfirmation counts threads with active_run, and a thread waiting on an approval is an active run: "N agents are working."
     is the code's sentence and both quit frames already say it. No change.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
CHANGED = {}  # item -> section ids changed by this run
N_SECTIONS = src.count('<section id="')


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        return True
    return False


def sub1(sec, old, new, what='', n=1):
    """Replace old by new (n times). Skipped when already applied."""
    if old not in sec:
        if new in sec:
            return sec
        sys.exit('%r not found (%s)' % (old[:90], what))
    if new in sec and old in new:
        return sec
    if sec.count(old) != n:
        sys.exit('expected %d x %r, found %d (%s)' % (n, old[:90], sec.count(old), what))
    return sec.replace(old, new)


def run(item, ids, fn):
    CHANGED[item] = set()
    for sid in ids:
        if edit(sid, fn):
            CHANGED[item].add(sid)


PL = '<span class="st planned"><i class="sd"></i>Planned</span>'
ALL = re.findall(r'<section id="([^"]+)"', src)
SEC = {sid: src[span(sid)[0]:span(sid)[1]] for sid in ALL}

# ------------------------------------------------------------------ 1. Forgot your password?
FORGOT = '<span class="ac-lnk" role="link" tabindex="0">Forgot your password?</span>'
ids1 = [s for s in ALL if (s.startswith('acct-signin') or s == 'acct-password-other-device') and FORGOT in SEC[s]]
if len(ids1) != 8:
    sys.exit('item 1: expected 8 frames, found %d' % len(ids1))
FORGOT_NEW = '<span style="display:inline-flex;align-items:center;white-space:nowrap">' + FORGOT + PL + '</span>'  # the pill wraps with its link
run(1, ids1, lambda sec: sub1(sec, FORGOT, FORGOT_NEW, 'forgot'))

# ------------------------------------------------------------------ 2. acct-connect-done: the code's sentence, the rest Planned


def connect_done(sec):
    sec = sub1(
        sec,
        '<div><b>24 settings synced.</b> 2 were different on both sides; the newer change was kept. Nothing was deleted.</div>',
        '<div><b>24 settings synced.</b><div style="margin-top:4px">2 were different on both sides; the newer change was kept. '
        'Nothing was deleted.' + PL + '</div></div>', 'connect note')
    sec = sub1(sec, '<div class="acts"><span class="ghost">Review changes</span><span class="btn">Done</span></div>',
               '<div class="acts"><span class="ghost">Review changes</span>' + PL + '<span class="btn">Done</span></div>', 'connect acts')
    return sub1(
        sec,
        'The first sync of a local-only workspace ends with a summary: how many settings were synced, how many were combined, and that '
        'nothing was deleted. Review changes opens the list of settings where this computer and the account differed. ',
        'The first sync of a local-only workspace ends with “N settings synced.” and Done: that is all the dialog says today, because '
        'the service reports only how many settings were joined. The second sentence (how many were different, and that nothing was '
        'deleted) and Review changes, which opens the list of settings where this computer and the account differed, are Planned. ',
        'connect p')


run(2, ['acct-connect-done'], connect_done)

# ------------------------------------------------------------------ 3. Security group and Delete account row: Planned
SEC_HEAD = '<div class="grp" style="padding:18px 0 4px">Security</div>'
DEL_ROW = re.compile(r'(<b>Delete account</b><small>[^<]*</small></div><span[^>]*>[^<]*</span>)(' + re.escape(PL) + r')?(</div>)')
SEC_HEAD_DONE = SEC_HEAD.replace('Security</div>', 'Security' + PL + '</div>')
ids3 = [s for s in ALL if SEC_HEAD in SEC[s] or SEC_HEAD_DONE in SEC[s]]
if len(ids3) != 29:
    sys.exit('item 3: expected 29 frames, found %d' % len(ids3))
NO_DELETE = [s for s in ids3 if not DEL_ROW.search(SEC[s])]
if NO_DELETE != ['acct-settings-loading', 'acct-settings-narrow', 'acct-reauth-narrow']:
    sys.exit('item 3: frames with a Security heading and no Delete account row: %r' % NO_DELETE)
if [s for s in ALL if '<b>Delete account</b>' in SEC[s] and s not in ids3]:
    sys.exit('item 3: a Delete account row without the Security heading')

# What the code draws in the narrow frame and the frame lacked (SignedInPage): Pause, What syncs, Execution profiles, Manage devices,
# the Account group.
NARROW_SYNC = ('<div class="srow"><div class="lab2"><b>Settings sync</b><small>Up to date · 09:38</small></div>'
               '<span class="ghost">Sync now</span></div>')
NARROW_SYNC_NEW = ('<div class="srow"><div class="lab2"><b>Settings sync</b><small>Up to date · 09:38</small></div>'
                   '<span class="ghost">Sync now</span><span class="ghost">Pause</span></div>'
                   '<div class="srow"><div class="lab2"><b>What syncs</b><small>Appearance, keybindings, chat and diff preferences. '
                   'Never threads, code, files or secrets.</small></div><span class="t3" style="font-size:12px">Settings only</span></div>'
                   '<div class="srow"><div class="lab2"><b>Execution profiles</b><small>Stay on each device: a profile sets a permission '
                   'mode, tier and Autopilot mode, so another device never applies one automatically.</small></div>'
                   '<span class="t3" style="font-size:12px">This device only</span></div>')
NARROW_NOTE = '<div style="padding:8px 0"><div class="ac-note "><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>'
NARROW_MANAGE = '<div style="padding:10px 0 4px;display:flex;gap:8px;align-items:center"><span class="ghost">Manage devices</span></div>'
NARROW_ACCOUNT = ('<div class="grp" style="padding:18px 0 4px">Account</div>'
                  '<div class="srow"><div class="lab2"><b>Sign out</b><small>Signs out on this computer only.</small></div>'
                  '<span class="ghost">Sign out</span></div>'
                  '<div class="srow"><div class="lab2"><b>Sign out everywhere</b><small>Ends every session of your account, this one too. '
                  'Asks for your password.</small></div><span class="ghost">Sign out everywhere…</span></div>')


def security(sid):
    def fn(sec):
        sec = sub1(sec, SEC_HEAD, SEC_HEAD.replace('Security</div>', 'Security' + PL + '</div>'), 'security heading')
        if DEL_ROW.search(sec):
            if len(DEL_ROW.findall(sec)) != 1:
                sys.exit('delete row found more than once in ' + sid)
            sec = DEL_ROW.sub(lambda m: m.group(1) + PL + m.group(3), sec)
        if sid == 'acct-settings-narrow':
            sec = sub1(sec, 'style="width:640px;height:900px"', 'style="width:640px;height:1040px"', 'narrow height')  # the rows the code draws need the room
            sec = sub1(sec, NARROW_SYNC, NARROW_SYNC_NEW, 'narrow sync rows')
            sec = sub1(sec, NARROW_NOTE, NARROW_MANAGE + NARROW_NOTE, 'narrow manage')
            # the Account group follows the note (the note's wrapper closes after its text)
            end = 'Remove a device you no longer trust.</div></div></div>'
            if NARROW_ACCOUNT not in sec:
                sec = sub1(sec, end, end + NARROW_ACCOUNT, 'narrow account group')
        return sec
    return fn


CHANGED[3] = set()
for sid in ids3:
    if edit(sid, security(sid)):
        CHANGED[3].add(sid)

# ------------------------------------------------------------------ 4. Update all: the code's Skipped sentence
OLD_SKIP = 'Skipped: OpenCode is used by other apps too, so update it where you installed it. Goose has no installer Orbyn recognises.'
NEW_SKIP = 'Skipped: Goose has no installer Orbyn recognises.'
run(4, ['updateall-confirm', 'updateall-narrow'], lambda sec: sub1(sec, OLD_SKIP, NEW_SKIP, 'skipped'))

# ------------------------------------------------------------------ 5. About: the automatic-checks row


def about(sec):
    sec = sub1(sec, '<br><span class="t3" style="font-size:12px">This build has no update channel.</span></div>', '</div>', 'no update line')
    sec = sub1(sec, '<div class="srow"><div class="lab2"><b>Triage a problem</b>',
               '<div class="srow"><div class="lab2"><b>Check for updates automatically</b></div><span class="tgl on"></span></div>'
               '<div class="srow"><div class="lab2"><b>Triage a problem</b>', 'update row')
    sec = sub1(sec, '<div class="lab2"><b>Third-party notices</b><small>Terminal completions use open command specs (MIT).</small></div>'
               '<span class="ghost">View</span>',
               '<div class="lab2"><b>Third-party notices</b>' + PL + '<small>Terminal completions use open command specs (MIT).</small></div>'
               '<span class="ghost">View</span>', 'notices')
    return sub1(
        sec,
        'Version, a way to start triage, licences, third-party notices and the orbyn.dev link. This beta build has no update channel, so '
        'it offers no update and no update setting. ',
        'Version, the Check for updates automatically switch (on unless you turn it off; nothing is applied without a click), a way to '
        'start triage, licences, third-party notices (Planned: the app has no such row) and the orbyn.dev link. ', 'about p')


run(5, ['s-about'], about)

# ------------------------------------------------------------------ 6. the throttled notice is a Failure: red, as the network notice
OLD_THR = ('<div class="ac-note" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
           '<div>Too many attempts. Try again in 12 minutes.</div></div>')
NEW_THR = ('<div class="ac-err" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
           '<span>Too many attempts. Try again in 12 minutes.</span></div>')
run(6, ['acct-signin-throttled'], lambda sec: sub1(sec, OLD_THR, NEW_THR, 'throttled'))

# ------------------------------------------------------------------ 7. header word of a thread waiting on an approval
ids7 = [s for s in ALL if s.startswith('attention-') and ('Needs you · 38 s' in SEC[s] or 'Waiting for you · 38 s' in SEC[s])]
if len(ids7) != 8:
    sys.exit('item 7: expected 8 frames, found %d' % len(ids7))
run(7, ids7, lambda sec: sub1(
    sec, '<span class="status"><span class="pe-dot"></span>Needs you · 38 s</span>',
    '<span class="status"><span class="pe-dot"></span>Waiting for you · 38 s</span>', 'header word'))

# ------------------------------------------------------------------ 8. details-popover-narrow: waiting on an approval, picks dimmed, Stop
SEND = '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
STOP = '<span class="send" role="button" aria-label="Stop"><svg class="ic" aria-hidden="true"><use href="#i-stop"/></svg></span>'


def narrow_details(sec):
    sec = sub1(sec, '<span class="status"><i class="spin" aria-label="Working · 42s"></i></span>',
               '<span class="status"><span class="dot amber"></span>Waiting for you</span>', 'status')
    # the left bar (files view) draws the thread row and the project count like the app: amber, two threads waiting
    sec = sub1(sec, '<span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span>',
               '<span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span>', 'row')
    sec = sub1(sec, '<span class="nm">orbyn-engineering</span><span class="n amber">1</span>',
               '<span class="nm">orbyn-engineering</span><span class="n amber">2</span>', 'project count')
    a = sec.index('class="ecomp"')
    b = sec.index(SEND, a) + len(SEND) if SEND in sec[a:] else sec.index(STOP, a) + len(STOP)
    comp = sec[a:b]
    comp = comp.replace('<span class="pick">', '<span class="pick" style="opacity:.6">').replace(SEND, STOP)
    return sec[:a] + comp + sec[b:]


run(8, ['details-popover-narrow'], narrow_details)

# ------------------------------------------------------------------ checks
if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
a, b = span('details-popover-narrow')
if 'aria-label="Working' in src[a:b]:
    sys.exit('Working header left in details-popover-narrow')
open(PATH, 'w', encoding='utf-8').write(src)
print('sections changed by this run, per item:', {k: len(v) for k, v in sorted(CHANGED.items())})
