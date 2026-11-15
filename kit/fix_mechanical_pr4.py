#!/usr/bin/env python3
"""Engineer Designs: mechanical PR 4, eight items where THE CODE DECIDES. Compared with the real app
(orbyn-dev/orbyn-engineering origin/main 7855a3b5, read only: web/src/features/thread/composer/{ComposerBar,ComposerField,Composer}.tsx,
features/thread/{ThreadView,QuestionCard,ApprovalCard}.tsx, product/runs/stateLabels.ts, features/workspace/sidebar/{ThreadRow.tsx,groups.ts},
features/workspace/explorer/{Explorer,ExplorerRow}.tsx, features/pulls/{list/PullRows,list/PullCells,model/pullModel,pulls.css},
features/settings/sections/{GeneralSection,DesktopApp}.tsx, desktop/src-tauri/src/system.rs, docs/parity.md H33 H34 K49, crates codex
protocol.rs is_tool_approval; orbyn-code cadf7d5f apps/desktop/src/snapShot/*, features/crew/flow/flow.css .cx-fsev). Only <section>
frames change, plus one rule in the page style (.sev.high). Ids and order are unchanged. Idempotent: an edit that is already applied
is skipped. From the repository root:
  python3 kit/fix_mechanical_pr4.py

  1. Stop, not Send. ComposerBar draws Stop when busy (thread.active_run !== null) and the draft has no text, Send otherwise. Every
     composer whose picks are dimmed (a turn runs) and whose draft is empty draws the Stop square.
  2. Picker menus. The model, effort and access controls are disabled while a turn runs (disabled={busy}), so a menu cannot be open
     in a Working thread: profile-picker-composer, provider-picker and provider-picker-narrow draw an idle thread (Done header, "now"
     in the sidebar row, picks at full strength).
  3. Needs you, not Working. A pending approval or question is an active run in state awaiting_approval: the header reads
     runStateLabels.awaiting_approval = "Waiting for you" (not Working), the sidebar row is a warn dot (ThreadRow, ExplorerRow), and the
     project row counts it (Explorer needs count). The composer reads the decline text only for an approval (pendingHere comes from the
     approvals list; a question has its own list and keeps the default text). An app-access request that only wants yes or no is an
     approval (is_tool_approval); a form or a URL request is declined by the core and never reaches the person (open item).
  4. Severity is not red. The code's finding severity is ink on the selected fill (.cx-fsev, .fv-badge), no red anywhere; red is failure.
  5. Pull request rows. The reviews word "Changes" is amber only on a pull request you opened (reviewersWord: changesNeedYou) and quiet
     otherwise; the subtitle is "#n . branch . project . author" (PullRows). Every row names its author; the amber Changes rows are
     the signed-in person's own.
  6. "Review requested" is the Your review pill (yourReview), not "Requested".
  7. "New threads start in" is a two-way segmented control (Current checkout, A new worktree), not a select.
  Found while checking 3: tc-denied and device-agent-permission drew two amber thread rows with a project count of 1 (now 2); the
     narrow frames drop the elapsed time next to the longer label; the phone gate pill (t-phone) takes no amber, as in t-gate.
  8. Snap Shot: no capture code in the app (docs/parity.md H33, H34, K49 open; system.rs only reads the two macOS grants; DesktopApp.tsx
     draws Accessibility and Screen Recording). The feature elements (settings group, attachment chip, details, overlay, toasts, setup
     dialog) carry a Planned pill; the permission rows are in the code and stay as drawn.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
CHANGED = {}  # item -> section ids changed by this run


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def section_ids():
    return re.findall(r'<section id="([^"]+)"', src)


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


def block_end(sec, i):
    depth = 0
    for t in re.finditer(r'<(/?)div\b[^>]*>', sec[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return i + t.end()
    sys.exit('unbalanced div')


PLANNED = '<span class="st planned" style="margin-left:8px;vertical-align:middle">Planned</span>'
DEFAULT = 'Ask anything. @ files, $ skills, / commands'
PEND_OTHER = 'Send a message to decline and redirect the agent'
HEAD_STATUS = re.compile(r'<span class="status"[^>]*>(.*?)(?=<div class="acts")', re.S)
SPIN_ROW = '<span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span>'
DOT_ROW = '<span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span>'
SEND = re.compile(r'<span class="send"(?: role="button" aria-label="Send message")?><svg class="ic"(?: aria-hidden="true")?><use href="#i-up"/></svg></span>')
STOP = '<span class="send" role="button" aria-label="Stop"><svg class="ic" aria-hidden="true"><use href="#i-stop"/></svg></span>'

# ------------------------------------------------------------------ 2. picker menus: an idle thread
HEAD_WORK = re.compile(r'<span class="status"><i class="spin" aria-label="Working"></i>Working · ([^<]*)</span>')
DONE_HEAD = '<span class="status"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>Done · 1m 16s</span>'
IDLE_SENT = ' The pickers are disabled while a turn runs, so this menu is drawn on an idle thread.'


def idle(sec):
    sec = HEAD_WORK.sub(DONE_HEAD, sec)
    st = HEAD_STATUS.search(sec)
    if 'Working' in re.sub(r'<[^>]+>', '', st.group(1)):
        sys.exit('idle: header still Working')
    sec = sec.replace(SPIN_ROW, '<span class="nm">Fix login redirect</span><span class="n">now</span>')  # a collapsed sidebar has no row
    if IDLE_SENT.strip() not in sec:
        sec = sec.replace('</p>', IDLE_SENT + '</p>', 1)
    return sec


CHANGED[2] = set()
for sid in ('profile-picker-composer', 'provider-picker', 'provider-picker-narrow'):
    if edit(sid, idle):
        CHANGED[2].add(sid)

# ------------------------------------------------------------------ 3. Needs you, not Working
PROJECT_ROW = re.compile(r'<div class="(?:nav pr|x2r)[^"]*"[^>]*>')


def bump_project(sec, row_at):
    """The project row above the thread row, in the same left bar, counts it (n amber): add one, or draw 1."""
    side = sec.rfind('<aside', 0, row_at)
    starts = [m for m in PROJECT_ROW.finditer(sec, max(side, 0), row_at) if 'nav pr' in m.group(0) or '--d:0' in m.group(0)]
    if not starts:
        return sec
    m = starts[-1]
    end = sec.index('</div>', m.end())
    row = sec[m.start():end]
    if 'orbyn-engineering' not in row:
        return sec
    new, k = re.subn(r'<span class="n amber">(\d+)</span>', lambda x: '<span class="n amber">%d</span>' % (int(x.group(1)) + 1), row)
    if not k:
        new = row.replace('<span class="pa"', '<span class="n amber">1</span><span class="pa"', 1) if '<span class="pa"' in row else row + '<span class="n amber">1</span>'
    return sec[:m.start()] + new + sec[end:]


def waiting_thread(sec):
    """Sidebar rows and project counts of a thread that waits on the person (a frame may draw its left bar more than once)."""
    while SPIN_ROW in sec:
        at = sec.index(SPIN_ROW)
        sec = sec.replace(SPIN_ROW, DOT_ROW, 1)
        sec = bump_project(sec, at)
    return sec


NO_TIME = ('shell-sidebar-dragging', 'snapshot-narrow')  # the header has no room for the elapsed time next to the longer label


def pending_approval_frame(sec, sid=''):
    if not (HEAD_WORK.search(sec) and '>Deny<' in sec):
        return sec
    sec = HEAD_WORK.sub(lambda m: '<span class="status"><span class="dot amber"></span>Waiting for you%s</span>' % ('' if sid in NO_TIME else ' · ' + m.group(1)), sec)
    return waiting_thread(sec)


CHANGED[3] = set()
for sid in section_ids():
    if edit(sid, lambda s, sid=sid: pending_approval_frame(s, sid)):
        CHANGED[3].add(sid)

# questions: the label and the row (the agent's question is an active run awaiting the person; no approval, so the composer text stays)
Q_HEAD = '<span class="status" style="color:var(--amber-text)"><span class="dot amber"></span>Waiting on you</span>'
Q_NEW = '<span class="status" style="color:var(--amber-text)"><span class="dot amber"></span>Waiting for you</span>'
for sid in ('question', 'question-rich-markdown', 'question-rich-image', 'question-rich-remote', 'question-rich-inert', 'question-rich-narrow'):
    def q(sec, sid=sid):
        return waiting_thread(sub1(sec, Q_HEAD, Q_NEW, sid + ' head'))
    if edit(sid, q):
        CHANGED[3].add(sid)

# app access: a yes or no request is an approval (it declines through the composer); the narrow frame and tc-denied say Waiting for you
for sid in ('mcpaccess-allow', 'mcpaccess-queued', 'mcpaccess-error'):
    def m(sec, sid=sid):
        return sub1(sec, '<span class="phd">%s</span>' % DEFAULT, '<span class="phd">%s</span>' % PEND_OTHER, sid + ' placeholder')
    if edit(sid, m):
        CHANGED[3].add(sid)
def mcp_narrow(sec):
    sec = sub1(sec, '<span class="status"><i class="spin" aria-label="Waiting"></i>Waiting · 12s</span>',
               '<span class="status"><span class="dot amber"></span>Waiting for you</span>', 'narrow head')
    # the same request waits here, so the composer is the busy one: decline text, picks disabled (Stop follows below)
    sec = sec.replace('<span class="phd">%s</span>' % DEFAULT, '<span class="phd">%s</span>' % PEND_OTHER)
    return re.sub(r'<span class="pick">', '<span class="pick" style="opacity:.6">', sec)


if edit('mcpaccess-narrow', mcp_narrow):
    CHANGED[3].add('mcpaccess-narrow')
def tc_denied(sec):
    sec = sub1(sec, '<span class="status"><span class="dot amber"></span>Needs you</span>',
               '<span class="status"><span class="dot amber"></span>Waiting for you</span>', 'tc-denied head')
    return sub1(sec, 'the thread header says Needs you', 'the thread header says Waiting for you', 'tc-denied p')


if edit('tc-denied', tc_denied):
    CHANGED[3].add('tc-denied')


edit('panel-side', lambda s: sub1(s, 'it is dimmed here because the thread is working', 'it is dimmed here because a turn is running', 'panel-side p'))

# two frames already drew the thread's amber dot beside Project icon picker's, with a project count of 1: two threads need you
for sid in ('tc-denied', 'device-agent-permission'):
    def two(sec, sid=sid):
        if 'Project icon picker</span><span class="n"><span class="dot amber"></span></span>' not in sec:
            sys.exit('no second amber row in ' + sid)
        return re.sub(r'(orbyn-engineering(?:</span>)?)<span class="n amber">1</span>', r'\1<span class="n amber">2</span>', sec, count=1)
    if edit(sid, two):
        CHANGED[3].add(sid)

# ------------------------------------------------------------------ 1. Stop, not Send, on a busy composer with no text
def stop_composers(sec):
    out, pos = [], 0
    for m in re.finditer(r'<div class="ecomp[^"]*"[^>]*>', sec):
        if m.start() < pos:
            continue
        e = block_end(sec, m.start())
        block = sec[m.start():e]
        if 'class="phd"' in block and 'class="pick" style="opacity:.6"' in block and 'aria-label="Stop"' not in block:
            block = SEND.sub(STOP, block)
        out.append(sec[pos:m.start()] + block)
        pos = e
    out.append(sec[pos:])
    return ''.join(out)


CHANGED[1] = set()
for sid in section_ids():
    if edit(sid, stop_composers):
        CHANGED[1].add(sid)

# ------------------------------------------------------------------ 4. severity is not red
CSS_OLD, CSS_NEW = '.sev.high{color:var(--red)}', '.sev.high{color:var(--t1)}'
if CSS_OLD in src:
    if src.count(CSS_OLD) != 1:
        sys.exit('.sev.high rule found %d times' % src.count(CSS_OLD))
    src = src.replace(CSS_OLD, CSS_NEW)
elif CSS_NEW not in src:
    sys.exit('.sev.high rule missing')
CHANGED[4] = set()
for sid in ('t-gate', 't-audit', 't-phone', 'x-gate-selected'):  # the frames that draw .sev.high
    if 'class="sev high"' not in src[span(sid)[0]:span(sid)[1]]:
        sys.exit('no .sev.high in ' + sid)
    CHANGED[4].add(sid)
edit('t-audit', lambda s: sub1(s, '<small>High</small><b style="color:var(--red)">1</b>', '<small>High</small><b style="">1</b>', 't-audit stat'))
# the gate is not in the app: its Changes requested pill takes no amber on the phone either (as in t-gate)
edit('t-phone', lambda s: sub1(s, '<span class="st warn"><i class="sd"></i>Changes requested</span>',
                               '<span class="st"><i class="sd"></i>Changes requested</span>', 't-phone pill'))

# ------------------------------------------------------------------ 5. pull request rows: Changes amber only when it is yours, author in the subtitle
VIEWER = 'mika'  # the signed-in person's login in the drawn data; riley and sam are other people
DEFAULT_AUTHOR = {'142': 'riley', '139': VIEWER, '138': 'sam', '137': 'riley', '136': 'riley', '131': 'sam', '140': 'sam', '57': VIEWER, '3': 'sam'}
CHANGES_AMBER = '<span style="margin-left:6px;font-size:11.5px;color:var(--amber-text)">Changes</span>'
CHANGES_PULLS_OLD = '<span class="t3" style="margin-left:6px;font-size:12px">Changes</span>'
CHANGES_PULLS_NEW = '<span style="margin-left:6px;font-size:12px;color:var(--amber-text)">Changes</span>'
SUB = re.compile(r'(#(\d+) · [^<·]+? · [^<·]+?)( · [^<]*?)?(<)')


def rows_with_author(sec):
    out = []
    for part in re.split(r'(?=<div class="tr")', sec):
        if part.startswith('<div class="tr"'):
            def add(m, part=part):
                if m.group(3):
                    return m.group(0)  # an author is already drawn
                who = VIEWER if (CHANGES_AMBER in part or CHANGES_PULLS_NEW in part) else DEFAULT_AUTHOR.get(m.group(2))
                if who is None:
                    sys.exit('no author for #' + m.group(2))
                return m.group(1) + ' · ' + who + m.group(4)
            part = SUB.sub(add, part, count=1)
        out.append(part)
    return ''.join(out)


CHANGED[5] = set()
CLIP = 'style="min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis"'


def pulls_frame(sec):
    sec = sec.replace(CHANGES_PULLS_OLD, CHANGES_PULLS_NEW)
    # the row subtitle is one line with an ellipsis in the app (.pull-open small), and the longer subtitle needs the room
    sec = sec.replace('<span><b style="font-weight:500"', '<span ' + CLIP + '><b style="font-weight:500"')
    return sec.replace('minmax(0,1fr) 124px 104px 124px 36px 48px', 'minmax(0,1fr) 104px 104px 124px 36px 40px')


if edit('pulls', pulls_frame):
    CHANGED[5].add('pulls')
# the author makes the subtitle longer: the title column takes what the Checks, comments and Updated columns do not use
TEMPLATES = (('minmax(0,1fr) 180px 118px 130px 56px 50px', 'minmax(0,1fr) 132px 118px 130px 44px 44px'),
             ('minmax(0,1fr) 190px 96px 170px 56px 50px', 'minmax(0,1fr) 152px 90px 160px 38px 40px'))


def rows_and_columns(sec):
    sec = rows_with_author(sec)
    for a, b in TEMPLATES:
        sec = sec.replace(a, b)
    return sec


for sid in [s for s in section_ids() if s.startswith(('pr-list', 'pr-tb', 'pr-row', 'pulls'))]:
    if edit(sid, rows_and_columns):
        CHANGED[5].add(sid)


# ------------------------------------------------------------------ 6. Review requested
def pending_pill(sec):
    sec = sec.replace('width:84px;height:20px"><span class="pillx amber">Requested</span>',
                      'width:130px;height:20px"><span class="pillx amber">Review requested</span>')
    return sec.replace('minmax(0,1fr) 72px 64px 84px 28px 50px', 'minmax(0,1fr) 72px 64px 130px 28px 50px')


CHANGED[6] = set()
if edit('pr-row-pending', pending_pill):
    CHANGED[6].add('pr-row-pending')
if '<span class="pillx amber">Requested</span>' in src:
    sys.exit('Requested pill left')

# ------------------------------------------------------------------ 7. New threads start in: a two-way segmented control
SEL_OLD = '<div class="lab2"><b>New threads start in</b></div><span class="sel">A new worktree<svg class="ic sm"><use href="#i-down"/></svg></span>'
SEL_NEW = '<div class="lab2"><b>New threads start in</b></div><span class="segx"><span>Current checkout</span><span class="on">A new worktree</span></span>'
CHANGED[7] = set()
for sid in section_ids():
    a, b = span(sid)
    if 'New threads start in</b>' in src[a:b]:
        if edit(sid, lambda s: sub1(s, SEL_OLD, SEL_NEW, 'segmented')):
            CHANGED[7].add(sid)

# ------------------------------------------------------------------ 8. Snap Shot: the feature elements are Planned
SS_PLANNED = '<span class="st planned" style="margin-left:8px">Planned</span>'
CHANGED[8] = set()


def snap(sid, old, new):
    if edit(sid, lambda s: sub1(s, old, new, sid)):
        CHANGED[8].add(sid)


GROUP = '<div class="grp" style="padding:18px 0 4px">Snap Shot</div>'
for sid in ('snapshot-settings', 'snapshot-settings-shortcut', 'snapshot-settings-conflict'):
    snap(sid, GROUP, GROUP.replace('Snap Shot</div>', 'Snap Shot' + PLANNED + '</div>'))
snap('snapshot-settings', 'Each setting is read by the capture code; none is drawn for something that does nothing.',
     'The Snap Shot group is Planned: the app has no capture code yet, so none of its settings does anything today. The Accessibility and Screen Recording rows above it are in the app.')
CHIP = '<div class="pbtx"><b>Snap Shot · Safari</b>'
for sid in ('snapshot-draft', 'snapshot-details', 'snapshot-narrow'):  # the attachment chip in the composer
    snap(sid, CHIP, CHIP.replace('</b>', SS_PLANNED + '</b>'))
snap('snapshot-capturing', '<span class="t3" style="font-size:11.5px;margin-left:6px">Acme · Sign in</span>',
     '<span class="t3" style="font-size:11.5px;margin-left:6px">Acme · Sign in</span>'
     + SS_PLANNED.replace('margin-left:8px', 'margin-left:8px;color:var(--t1)'))  # the outlined window the overlay offers; the title bar is dimmed, so the pill takes ink
snap('snapshot-captured', '<span>Captured <b style="font-weight:500">Safari</b> · added to the draft in Fix login redirect</span>',
     '<span>Captured <b style="font-weight:500">Safari</b> · added to the draft in Fix login redirect' + SS_PLANNED + '</span>')
snap('snapshot-no-thread', '<span>Captured <b style="font-weight:500">Safari</b> · no thread is open, so it is in a new draft</span>',
     '<span>Captured <b style="font-weight:500">Safari</b> · no thread is open, so it is in a new draft' + SS_PLANNED + '</span>')
snap('snapshot-failed', '<b style="font-weight:500;color:var(--red)">Could not capture</b></span>',
     '<b style="font-weight:500;color:var(--red)">Could not capture</b>' + SS_PLANNED + '</span>')
# the Not granted pill is neutral in the app (DesktopApp.tsx set-pill); amber is only for what needs you
def denied(sec):
    sec = sub1(sec, '<span class="pillx amber">Not granted</span>', '<span class="pillx">Not granted</span>', 'denied pill')
    return sub1(sec, 'Amber here marks something the person must do.',
                'The Not granted pill is neutral, as in Settings; the primary button is the action.', 'denied p')


if edit('snapshot-setup-denied', denied):
    CHANGED[8].add('snapshot-setup-denied')
for sid in ('snapshot-setup-mac', 'snapshot-setup-denied', 'snapshot-setup-windows'):
    snap(sid, '<h3 style="margin:0;font-size:16px;font-weight:600">Set up Snap Shot</h3>',
         '<h3 style="margin:0;font-size:16px;font-weight:600">Set up Snap Shot' + SS_PLANNED + '</h3>')

# ------------------------------------------------------------------ checks
for sid in section_ids():
    a, b = span(sid)
    sec = src[a:b]
    st = HEAD_STATUS.search(sec)
    if st and 'Working' in re.sub(r'<[^>]+>', '', st.group(1)) and '>Deny<' in sec:
        sys.exit('Working header with a pending approval left in ' + sid)
open(PATH, 'w', encoding='utf-8').write(src)
print('sections changed by this run, per item:', {k: len(v) for k, v in sorted(CHANGED.items())})
