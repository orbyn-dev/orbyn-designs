#!/usr/bin/env python3
"""Engineer, pass 227: Maintenance's recent requests and pause/resume, now on page 2.

Page 1 (artifacts/engineer-designs.html) is at the artifact size cap, so the five new
frames go to artifacts/engineer-designs-2.html. Page 1 changes by one TOC link only.

Page 2, created by kit/page2.py and carrying the platform skeleton:
  group "Settings · Maintenance (continued)"
  s-x-maint-requests         the Processes group, then Recent requests (open, 7 rows)
  s-x-maint-requests-empty   the same group with "No requests yet."
  s-x-maint-requests-error   the same group with the unreadable line and Try again
  s-x-maint-process-paused   Pause/Resume before Stop, localhost:5173 paused, Last action
  s-x-maint-pause-failed     running rows and the failure toast

The pictures are read from page 1: s-x-maint-diagnostics, s-x-maint-diag-states,
s-x-maint-stop-confirm and s-x-maint-diag-copied. Page 1's sections are not edited.

Idempotent via the pin "Pass 227 (app origin/main 7bc0331ec)" in page 2, and the page-1
link is separately idempotent. All counts asserted; page 1 changes only by that one link.
--out-page1 PATH / --out-page2 PATH are for a dry run only.
"""
import os
import re
import sys

import page2

PIN = 'Pass 227 (app origin/main 7bc0331ec)'
PAGE1_LINK = '<a href="engineer-designs-2.html">More screens: page 2</a>'
GROUP = 'Settings · Maintenance (continued)'
SENT = 'Wording was sent to Eng 4 (orbyn-engineering session) on 30 Nov 2026.'
SAMPLE = 'Sample data: names, routes, times and durations are examples. Pass 227 note.'
END = SAMPLE


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if arg('--out-page1'):
    page2.PAGE1 = os.path.abspath(arg('--out-page1'))
if arg('--out-page2'):
    page2.PAGE2 = os.path.abspath(arg('--out-page2'))


def sub1(s, old, new, what=''):
    assert s.count(old) == 1, (what or old[:120], s.count(old))
    return s.replace(old, new)


def add_page1_link(html):
    """Put the page-2 link first in PAGE1's nav; no-op when it is already there."""
    if PAGE1_LINK in html:
        assert html.count(PAGE1_LINK) == 1, html.count(PAGE1_LINK)
        nav = re.search(r'<nav class="toc"[^>]*>.*?</nav>', html, re.S).group(0)
        assert nav.startswith('<nav class="toc" aria-label="Screens">' + PAGE1_LINK), 'page-1 link is not first'
        return html, False
    nav_at = html.index('<nav class="toc"')
    at = html.index('>', nav_at) + 1
    out = html[:at] + PAGE1_LINK + html[at:]
    assert out.count(PAGE1_LINK) == 1
    assert out.replace(PAGE1_LINK, '', 1) == html, 'page 1 changed beyond the one link'
    nav = re.search(r'<nav class="toc"[^>]*>.*?</nav>', out, re.S).group(0)
    assert nav.startswith('<nav class="toc" aria-label="Screens">' + PAGE1_LINK), 'page-1 link is not first'
    return out, True


# ------------------------------------------------------------------------------------------------ sources on page 1
page1_before = open(page2.PAGE1, encoding='utf-8').read()
page1_after, page1_changed = add_page1_link(page1_before)
P1 = page2.read_sections(page1_before)

for sid in ('s-x-maint-diagnostics', 's-x-maint-diag-states', 's-x-maint-stop-confirm', 's-x-maint-diag-copied'):
    assert sid in P1, sid

BASE = P1['s-x-maint-diagnostics']
STAGE = BASE[BASE.index('<div class="stage">'):BASE.rindex('</section>')]
assert BASE.count('<div class="stage">') == 1 and BASE.count('class="app uni has-side"') == 1
assert STAGE.startswith('<div class="stage">') and STAGE.endswith('</div>')
assert STAGE.count(' id="') == 0

DIAG_STATES = P1['s-x-maint-diag-states']
STOP_CONFIRM = P1['s-x-maint-stop-confirm']
DIAG_COPIED = P1['s-x-maint-diag-copied']
assert 'class="banner err"' in DIAG_STATES
STOP = '<span style="color:var(--red)">Stop</span>'
assert STOP_CONFIRM.count(STOP) == 2, STOP_CONFIRM.count(STOP)
COPY_TOAST = re.search(r'<div class="toast static" role="status" style="margin-top:14px">.*?</div>',
                       DIAG_COPIED, re.S)
assert COPY_TOAST, 'diag-copied toast'
COPY_TOAST = COPY_TOAST.group(0)
assert COPY_TOAST.count('Report copied') == 1 and COPY_TOAST.count('#i-copy') == 1


def fail_toast(text):
    t = sub1(COPY_TOAST, '<svg class="ic sm"><use href="#i-copy"/></svg>',
             '<span class="fail"><svg class="ic sm"><use href="#i-x"/></svg></span>', 'toast icon')
    t = sub1(t, 'Report copied', text, 'toast text')
    assert t.count('toast static') == 1 and t.count('role="status"') == 1
    assert t.count('class="fail"') == 1 and t.count('#i-x') == 1
    return t


# The exact Processes block of the page-1 diagnostics frame.
GRP_PROCESSES = '<div class="grp" style="padding:14px 0 4px">Processes</div>'
ROW_CODEX = ('<div class="srow"><div class="lab2"><b>Codex</b><small>Running 1 h 12 min</small></div>'
             + STOP + '</div>')
ROW_LOCALHOST = ('<div class="srow"><div class="lab2"><b>localhost:5173</b><small>Running 38 min</small></div>'
                 + STOP + '</div>')
PROCESSES = GRP_PROCESSES + ROW_CODEX + ROW_LOCALHOST
assert STAGE.count(PROCESSES) == 1, STAGE.count(PROCESSES)

PAUSE = '<span class="ghost sm">Pause</span>'
RESUME = '<span class="ghost sm">Resume</span>'

# ------------------------------------------------------------------------------------------------ Recent requests
REQ_GRID = 'grid-template-columns:minmax(0,1fr) 76px 150px 86px'
REQ_ROWS = [
    ('POST /api/threads/:id/messages', '182 ms', '09:41:12', 'Succeeded'),
    ('GET /api/threads', '64 ms', '09:40:58', 'Succeeded'),
    ('GET /api/projects/:id/files', '2,340 ms', '09:40:31', 'Succeeded'),
    ('POST /api/threads/:id/messages', '240 ms', '09:39:07', 'Failed'),
    ('GET /api/threads/:id', '78 ms', '09:38:44', 'Succeeded'),
    ('POST /api/threads', '1,204 ms', '09:36:02', 'Interrupted'),
    ('GET /api/projects/:id/files', '312 ms', 'Yesterday 22:03:40', 'Succeeded'),
]
assert len(REQ_ROWS) == 7
assert [r[3] for r in REQ_ROWS].count('Failed') == 1
assert [r[3] for r in REQ_ROWS].count('Interrupted') == 1
# The brief's split names four Succeeded, one Failed and one Interrupted (six outcomes)
# but asks for seven rows. The seven-row picture is kept; the extra slow row is a success.
assert [r[3] for r in REQ_ROWS].count('Succeeded') == 5
assert [r[1] for r in REQ_ROWS].count('2,340 ms') == 1
assert [r[2] for r in REQ_ROWS].count('Yesterday 22:03:40') == 1


def req_row(route, duration, ended, outcome):
    assert outcome in ('Succeeded', 'Failed', 'Interrupted')
    if outcome == 'Failed':
        out = '<span class="fail">Failed</span>'
    else:
        out = '<span class="t3">%s</span>' % outcome
    return ('<div class="tr" style="%s"><span>%s</span><span class="t3">%s</span>'
            '<span class="t3">%s</span>%s</div>' % (REQ_GRID, route, duration, ended, out))


REQ_LIST = ''.join(req_row(*r) for r in REQ_ROWS)
assert REQ_LIST.count('<div class="tr"') == 7
assert REQ_LIST.count('<span class="t3">Succeeded</span>') == 5
assert REQ_LIST.count('<span class="fail">Failed</span>') == 1
assert REQ_LIST.count('<span class="t3">Interrupted</span>') == 1
assert 'ghost' not in REQ_LIST and 'pillx' not in REQ_LIST and '<button' not in REQ_LIST
assert '2,340 ms' in REQ_LIST and 'Yesterday 22:03:40' in REQ_LIST

REQ_HEAD = ('<div class="srow"><div class="lab2"><b>Recent requests</b><small>100 most recent</small></div>'
            '<span class="ghost sm">Hide</span></div>')
REQ_HEAD_NO_COUNT = ('<div class="srow"><div class="lab2"><b>Recent requests</b></div>'
                     '<span class="ghost sm">Hide</span></div>')
REQ_TABLE = '<div class="tbl" style="margin-top:6px">' + REQ_LIST + '</div>'
REQUESTS = REQ_HEAD + REQ_TABLE
REQUESTS_EMPTY = REQ_HEAD_NO_COUNT + '<div class="t3" style="font-size:12px;padding:6px 0">No requests yet.</div>'
REQUESTS_ERROR = REQ_HEAD_NO_COUNT + (
    '<div class="banner err" role="alert" style="margin:8px 0 0">'
    '<span class="fail"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '<div style="color:var(--red)">Couldn’t read recent requests.</div>'
    '<div class="end"><span class="ghost sm">Try again</span></div></div>')
assert REQUESTS.count('<div class="tr"') == 7
assert REQUESTS_EMPTY.count('No requests yet.') == 1
assert REQUESTS_EMPTY.count('100 most recent') == 0 and REQUESTS_EMPTY.count('class="tbl"') == 0
assert REQUESTS_ERROR.count('Couldn’t read recent requests.') == 1
assert REQUESTS_ERROR.count('100 most recent') == 0
assert REQUESTS_ERROR.count('Try again') == 1 and REQUESTS_ERROR.count('banner err') == 1
assert 'class="tbl"' not in REQUESTS_ERROR

# ------------------------------------------------------------------------------------------------ Pause and Resume
LAST_ACTION = ('<div class="srow"><div class="lab2"><b>Last action</b></div>'
               '<span class="t3" style="font-size:12px">Paused localhost:5173.</span></div>')
TOAST_FAILED = fail_toast('Couldn’t pause it. That process has ended.')

ROW_CODEX_PAUSE = sub1(ROW_CODEX, STOP, PAUSE + STOP)
ROW_LOCALHOST_PAUSE = sub1(ROW_LOCALHOST, STOP, PAUSE + STOP)
ROW_LOCALHOST_PAUSED = sub1(ROW_LOCALHOST_PAUSE, '>Running 38 min<', '>Paused 6 min<')
ROW_LOCALHOST_PAUSED = sub1(ROW_LOCALHOST_PAUSED, PAUSE, RESUME)
assert ROW_CODEX_PAUSE.index('Pause</span>') < ROW_CODEX_PAUSE.index('Stop</span>')
assert ROW_LOCALHOST_PAUSE.index('Pause</span>') < ROW_LOCALHOST_PAUSE.index('Stop</span>')
assert ROW_LOCALHOST_PAUSED.index('Resume</span>') < ROW_LOCALHOST_PAUSED.index('Stop</span>')
assert ROW_LOCALHOST_PAUSED.count('Paused 6 min') == 1
assert LAST_ACTION.count('Paused localhost:5173.') == 1
assert TOAST_FAILED.count('Couldn’t pause it. That process has ended.') == 1

PAUSED = GRP_PROCESSES + ROW_CODEX_PAUSE + ROW_LOCALHOST_PAUSED + LAST_ACTION
PAUSE_FAILED = GRP_PROCESSES + ROW_CODEX_PAUSE + ROW_LOCALHOST_PAUSE + TOAST_FAILED
assert PAUSED.count(PAUSE) == 1 and PAUSED.count(RESUME) == 1 and PAUSED.count(STOP) == 2
assert PAUSED.count('Last action') == 1
assert PAUSE_FAILED.count(PAUSE) == 2 and PAUSE_FAILED.count(RESUME) == 0 and PAUSE_FAILED.count(STOP) == 2
assert PAUSE_FAILED.count('Last action') == 0
assert PAUSE_FAILED.count(TOAST_FAILED) == 1

# ------------------------------------------------------------------------------------------------ the five sections
NEW = {}      # id -> (title, caption, stage)
AFTER = {}    # id -> page-1 sibling it would follow; page 2 appends when it is absent


def caption(text):
    text = text.strip()
    assert not any(c in text for c in '<>—'), text
    cap = 'Planned. ' + text + ' ' + SENT + ' ' + PIN + '. ' + SAMPLE
    assert cap.startswith('Planned. ')
    assert cap.endswith(END) and cap.count(PIN) == 1
    assert '<' not in cap and '>' not in cap and '—' not in cap
    return cap


def add_frame(sid, title, text, stage, after):
    assert sid not in NEW
    cap = caption(text)
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    NEW[sid] = (title, cap, stage)
    AFTER[sid] = after


STAGE_REQUESTS = sub1(STAGE, PROCESSES, PROCESSES + REQUESTS, 'requests block')
STAGE_REQUESTS = sub1(STAGE_REQUESTS, 'class="app uni has-side" style="height:784px"',
                      'class="app uni has-side" style="height:1088px"', 'requests height')
assert STAGE_REQUESTS.count('Recent requests') == 1 and STAGE_REQUESTS.count('100 most recent') == 1
assert STAGE_REQUESTS.count('<div class="tr"') == 9
add_frame('s-x-maint-requests', 'Settings · Maintenance: recent requests',
          'Recent requests: the service’s own last requests, newest first, capped at about 100. Each row is the route label, '
          'how long it took in milliseconds, when it ended and how it ended: Succeeded, Failed or Interrupted. Interrupted is not red '
          'because the person or the client stopped it. The group is closed by default and opens with Show, like Recent problems. '
          'Read from the service; nothing is stored in the app.',
          STAGE_REQUESTS, 's-x-maint-diag-states')

STAGE_EMPTY = sub1(STAGE, PROCESSES, PROCESSES + REQUESTS_EMPTY, 'empty requests block')
assert STAGE_EMPTY.count('No requests yet.') == 1 and STAGE_EMPTY.count('100 most recent') == 0
add_frame('s-x-maint-requests-empty', 'Settings · Maintenance: no recent requests',
          'Recent requests with none: the group is open and says “No requests yet.” in the muted text used for quiet states, '
          'with no list and no count line. The group is closed by default and opens with Show, like Recent problems. '
          'Read from the service; nothing is stored in the app.',
          STAGE_EMPTY, 's-x-maint-requests')

STAGE_ERROR = sub1(STAGE, PROCESSES, PROCESSES + REQUESTS_ERROR, 'error requests block')
assert STAGE_ERROR.count('Couldn’t read recent requests.') == 1 and STAGE_ERROR.count('Try again') == 1
assert STAGE_ERROR.count('100 most recent') == 0
add_frame('s-x-maint-requests-error', 'Settings · Maintenance: recent requests couldn’t be read',
          'If the list can’t be read, only this group says so, with Try again; the rest of Diagnostics is unaffected.',
          STAGE_ERROR, 's-x-maint-requests-empty')

STAGE_PAUSED = sub1(STAGE, PROCESSES, PAUSED, 'paused processes block')
assert STAGE_PAUSED.count('Pause</span>') == 1 and STAGE_PAUSED.count('Resume</span>') == 1
assert STAGE_PAUSED.count('Paused 6 min') == 1 and STAGE_PAUSED.count('Last action') == 1
add_frame('s-x-maint-process-paused', 'Settings · Maintenance: pause and resume a process',
          'A process this service started can be paused and resumed (macOS and Linux). Pause is a ghost button before Stop; '
          'a paused row says Paused and the time, and its button reads Resume. Neither asks first: each is undone by the other. '
          'Stop keeps its confirmation. On Windows no Pause or Resume button is drawn, not even a disabled one; if the service is '
          'ever asked there it answers “Pausing a process isn’t supported on Windows.” or “Resuming a process isn’t supported on Windows.”',
          STAGE_PAUSED, 's-x-maint-stop-confirm')

STAGE_FAILED = sub1(STAGE, PROCESSES, PAUSE_FAILED, 'pause failed processes block')
assert STAGE_FAILED.count('Pause</span>') == 2 and STAGE_FAILED.count('Resume</span>') == 0
assert STAGE_FAILED.count('Paused 6 min') == 0 and STAGE_FAILED.count('Last action') == 0
assert STAGE_FAILED.count(TOAST_FAILED) == 1
add_frame('s-x-maint-pause-failed', 'Settings · Maintenance: pause or resume failed',
          'When the process has ended the toast says “Couldn’t pause it. That process has ended.” When the process id now belongs '
          'to another process, it says “Couldn’t pause it. That isn’t the same process any more.” Resume says “Couldn’t resume it.” '
          'with the same two reasons. The list is read again after a failure so the row goes or changes.',
          STAGE_FAILED, 's-x-maint-process-paused')

assert len(NEW) == 5, len(NEW)


def section(sid):
    title, cap, stage = NEW[sid]
    return ('<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p>%s</section>'
            % (sid, title, cap, stage))


NEW_SECTIONS = {sid: section(sid) for sid in NEW}
for sid, sec in NEW_SECTIONS.items():
    assert sec.count(' id="') == 1, sid
    assert re.findall(r'sbb-label">([^<]*)</span>', sec) == ['Planned'], sid
    assert sec.count(PIN) == 1, sid
    cap = sec[sec.index('<p>') + 3:sec.index('</p>')]
    assert cap.startswith('Planned. ') and cap.endswith(END), sid
    assert '<' not in cap and '>' not in cap and '—' not in cap, sid

# ------------------------------------------------------------------------------------------------ page 2
page1_ids = set(page2.read_sections(page1_before))
for sid in NEW:
    assert sid not in page1_ids, sid

# The page-2 file on main was built before it carried the platform skeleton.
# Upgrade it first; the insertions below stay inside the skeleton.
page2_before = page2.upgrade_page2_skeleton()
page2_after = page2.add_group(GROUP, page2_before)
for sid in NEW:
    page2_after = page2.insert_section(page2_after, NEW_SECTIONS[sid], AFTER[sid], NEW[sid][0])

P2 = page2.read_sections(page2_after)
assert list(P2) == list(NEW), (list(P2), list(NEW))
assert len(P2) == 5, len(P2)
for sid, sec in NEW_SECTIONS.items():
    assert P2[sid] == sec, sid
assert P2['s-x-maint-requests'].count('100 most recent') == 1
assert P2['s-x-maint-requests-empty'].count('100 most recent') == 0
assert P2['s-x-maint-requests-error'].count('100 most recent') == 0
assert page2_after.count('<p class="group-h">%s</p>' % GROUP) == 1
assert page2_after.count(PIN) == 5, page2_after.count(PIN)
assert page2_after.count('<script') == page1_before.count('<script')
assert '#th' in page2_after and '.app,.phone' in page2_after

# page 2 head and footer are page 1's, with the page-2 title, intro, nav and note.
assert page2_after.count('<title>Orbyn Engineer Designs 2</title>') == 1
assert page2_after.count('<h1>Orbyn Engineer Designs 2</h1>') == 1
assert page2_after.count('<p class="lede">%s</p>' % page2.INTRO2) == 1
assert page2_after.count('<p class="note">%s</p>' % page2.NOTE2) == 1
nav = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
assert nav.count(page2.PAGE1_LINK) == 1 and nav.startswith('<nav class="toc" aria-label="Screens">' + page2.PAGE1_LINK)
pos = nav.index(page2.PAGE1_LINK)
for sid in NEW:
    link = '<a href="#%s">%s</a>' % (sid, NEW[sid][0])
    assert nav.count(link) == 1, sid
    at = nav.index(link)
    assert at > pos, sid
    pos = at

# Page 1: only the one link.
assert page1_after.count(PAGE1_LINK) == 1
if page1_changed:
    assert page1_after.replace(PAGE1_LINK, '', 1) == page1_before, 'page 1 changed beyond the one link'
else:
    assert page1_after == page1_before, 'page 1 changed on a re-run'
assert set(page2.read_sections(page1_after)) == set(page2.read_sections(page1_before))
assert len(page2.read_sections(page1_after)) == len(page2.read_sections(page1_before))

# ------------------------------------------------------------------------------------------------ write
if page1_changed:
    open(page2.PAGE1, 'w', encoding='utf-8').write(page1_after)
if page2_after != page2_before:
    page2.write_page2(page2_after)
    print('page 2 updated')
else:
    print('page 2 already applied: nothing to do')

its = [sid for sid in NEW if sid in page1_ids]
print('page 1 link:', 'added' if page1_changed else 'already present')
print('page 1 sections:', len(page2.read_sections(page1_after)))
print('page 2 sections:', len(P2), list(P2))
print('five ids in page 1:', len(its), its)
print('page 1 bytes:', os.path.getsize(page2.PAGE1))
print('page 2 bytes:', os.path.getsize(page2.PAGE2))
body = page2_after[page2_after.index('</header>') + len('</header>'):]
print('page 2 body after </header> (first 300 chars):')
print(body[:300])
