#!/usr/bin/env python3
"""Engineer page: a terminal wait counts as needing you, drawn as the app draws it (audit/pass-91-terminal-wait-counts.md). Run after fix_engineer_host_states_sdk_default.py.

App PR #1200 (orbyn-dev/orbyn-engineering, merged 2026-11-22, read only at origin/main 215093d89): attentionRank(thread, terminalWaiting) in
web/src/features/workspace/sidebar/groups.ts ranks a thread 0 (needs you) when a terminal of it waits, as an approval or a limit does, whatever else the thread is doing.
The callers that pass the flag (useWaitingThreadIds, app/state/waitingThreads.ts):
  - Sidebar.tsx, Threads view with project folders: the folder header's amber number (FolderHeader needs=, read out "N waiting on you").
  - Explorer.tsx (Files view): the amber number beside the project row; ExplorerRow.tsx ThreadStatus: the thread row is the "Needs you" amber dot alone (no word).
  - TitleBar.tsx useWaitingCount: "N waiting on you" with an amber dot, in the Ledger layout only; one thread counts once.
NOT passed: ledgerKey(thread) in Sidebar.tsx and ledgerGroupsOf / arrangeThreads in groups.ts call it without the flag, so the Ledger's own sections (Needs you, Failed,
Running, Done) and their order do not place a terminal wait in Needs you. Drawn as Planned. The row word Terminal exists only in the Threads view row (ThreadRow.tsx).
Wording: the count is a bare number, same for one and many (no plural); a thread counts once however many of its terminals wait or whatever else it waits for.

Changes (stage and caption unless noted):
  - Files-view frames (attention-thread, -answer, -answer-yesno, -password, -hostile, -cleared-more, -many, -notification, -notification-password): the project number
    1 -> 2 (this thread plus Project icon picker); the thread row is the amber dot alone, as ExplorerRow draws it; caption says so.
  - attention-toast, attention-toast-password: the project row gains the number 1 (the terminal wait; Project icon picker is running); the row is the dot alone.
  - attention-badge: the sidebar is drawn in the Threads view (the word Terminal lives there) with the folder number 2; caption adds the title bar and the Ledger.
  - attention-cleared: caption only (stage identical): the number is 1 once the terminal is answered.
  - shell-ledger, thread-details-ledger: caption only (stage identical): the title bar count includes a terminal wait (Beta); the Ledger sections do not yet (Planned).
Labels: every attention frame keeps its label (Beta; answer and answer-yesno stay Planned). Nothing moves from Planned to Beta; the Ledger sections stay Planned.
Untouched (asserted): attention-settings(-off), attention-many-narrow, attention-narrow, all ACP / engine-new / acp-status frames.
Idempotent: does nothing when attention-badge already carries the folder-number sentence. `--out PATH` writes to PATH and leaves the artifact alone.
Asserted: every count, bytes outside the changed sections identical, caption-only stages identical, ids / TOC / screen count stable, second run a no-op."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def stage(text, sid):
    s = sec(text, sid).group(0)
    i = s.index('<div class="stage">')
    return s[i:]


def caption(text, sid):
    s = sec(text, sid).group(0)
    return s[:s.index('<div class="stage">')]


EXPLORER_ROWS = ['attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-hostile', 'attention-cleared-more',
                 'attention-many', 'attention-notification', 'attention-notification-password']
TOAST = ['attention-toast', 'attention-toast-password']
BADGE = ['attention-badge']
CLEARED = ['attention-cleared']
LEDGER = ['shell-ledger', 'thread-details-ledger']
CHANGED = EXPLORER_ROWS + TOAST + BADGE + CLEARED + LEDGER
assert len(CHANGED) == 15 and len(set(CHANGED)) == 15
CAPTION_ONLY = CLEARED + LEDGER
STAGE_CHANGED = EXPLORER_ROWS + TOAST + BADGE
UNTOUCHED_PREFIX = ('attention-settings', 'attention-many-narrow', 'attention-narrow', 'engine-acp', 'engine-new', 'acp-status')

LEAD = 'The word Terminal beside the amber dot on the sidebar thread row tells a terminal wait apart from a run (lead ruling; the code decides).'
OLD_WORD = '<span class="n amber"><span class="dot amber" style="margin-right:6px;vertical-align:1px"></span>Terminal</span>'
DOT_ONLY = '<span class="n"><span class="dot amber"></span></span>'
PROJECT_OPEN = '<span class="nm">orbyn-engineering</span>'

MARK = 'The folder’s amber number counts this thread with Project icon picker'
if MARK in sec(out, 'attention-badge').group(0):
    for sid in EXPLORER_ROWS + TOAST:
        assert OLD_WORD not in stage(out, sid), sid
    print('already applied: nothing to do')
    sys.exit(0)

n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before
toc_before = re.findall(r'<a href="#([^"]+)"', src)
ids_before = re.findall(r'<section id="([^"]+)"', src)
untouched_before = {sid: sec(src, sid).group(0) for sid in ids_before if sid.startswith(UNTOUCHED_PREFIX)}
assert any(k.startswith('attention-settings') for k in untouched_before) and 'attention-narrow' in untouched_before


def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


# ------------------------------------------------------------------ preconditions: what the frames draw today
for sid in EXPLORER_ROWS:
    s = sec(src, sid).group(0)
    assert s.count(OLD_WORD) == 1 and s.count('<span class="n amber">1</span>') == 1, sid
    assert s.count('<span class="n"><span class="dot amber"></span></span>') == 1, sid          # Project icon picker: the other needs-you row
    assert s.count(LEAD) == 1, sid
for sid in TOAST:
    s = sec(src, sid).group(0)
    assert s.count(OLD_WORD) == 1 and 'class="n amber">1<' not in s and s.count(PROJECT_OPEN) == 1 and s.count(LEAD) == 1, sid
    assert 'aria-label="Working"' in s
s = sec(src, 'attention-badge').group(0)
assert s.count(OLD_WORD) == 1 and s.count('<span class="n amber">2</span>') == 1 and s.count(LEAD) == 1
s = sec(src, 'attention-cleared').group(0)
assert OLD_WORD not in s and s.count('<span class="n amber">1</span>') == 1 and '<span class="n">2m</span>' in s

COUNT_FILES = ('The Files view draws this thread’s row as the amber dot alone, as it draws an approval (the word Terminal is on the Threads view row, attention-badge). '
               'A terminal that waits counts as needing you: the number beside the project adds this thread to the others that wait on an approval, a question or a limit, '
               'once for the thread however many of its terminals wait, and reads 2 here (this thread and Project icon picker). It is a bare number, the same for one and for many '
               '(app PR #1200, Beta).')
COUNT_TOAST = ('The Files view draws this thread’s row as the amber dot alone, as it draws an approval (the word Terminal is on the Threads view row, attention-badge). '
               'A terminal that waits counts as needing you: the number beside the project reads 1 here, this thread; Project icon picker is running and does not count '
               '(app PR #1200, Beta).')

# ------------------------------------------------------------------ Files-view frames
for sid in EXPLORER_ROWS:
    edit(sid, OLD_WORD, DOT_ONLY)
    edit(sid, '<span class="n amber">1</span>', '<span class="n amber">2</span>')
    edit(sid, LEAD, COUNT_FILES)
edit('attention-thread',
     'the thread’s row in the sidebar shows an amber dot and the word Terminal after its title (in place of its age or run status; a thread that waits for an approval shows the approval instead)',
     'the thread’s row in the Threads view of the sidebar shows an amber dot and the word Terminal after its title (in place of its age or run status; a thread that waits for an approval shows the approval instead), '
     'and its row in the Files view, drawn here, shows the dot alone')
edit('attention-password',
     'The thread’s sidebar row has the dot and the word Terminal for it too.',
     'The thread’s row has the dot for it too (with the word Terminal in the Threads view, the dot alone in the Files view drawn here).')

# ------------------------------------------------------------------ toast frames
for sid in TOAST:
    edit(sid, OLD_WORD, DOT_ONLY)
    edit(sid, PROJECT_OPEN, PROJECT_OPEN + '<span class="n amber">1</span>')
    edit(sid, LEAD, COUNT_TOAST)

# ------------------------------------------------------------------ attention-badge: the Threads view
THREADS_VIEW_FROM = '<div class="grp pg"><span class="lbsw"'
m = sec(out, 'attention-badge')
s = m.group(0)
a = s.index(THREADS_VIEW_FROM)
b = s.index('<div class="nav" style="margin-top:auto">', a)
settings = sec(out, 'attention-settings').group(0)
sa = settings.index(THREADS_VIEW_FROM)
sb = settings.index('<div class="nav on" style="margin-top:auto">', sa)
view = settings[sa:sb]
# the attention-settings sidebar already is the Threads view: one project folder with its number and rows; adapt the rows to this frame
assert view.count('orbyn-engineering<span class="n amber">1</span>') == 1
view = view.replace('orbyn-engineering<span class="n amber">1</span>', 'orbyn-engineering<span class="n amber">2</span>')
old_row = '<div class="nav sub"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
assert view.count(old_row) == 1
view = view.replace(old_row, '<div class="nav sub on"><span class="nm">Fix login redirect</span>' + OLD_WORD + '</div>')
view = view.replace('<div class="nav sub"><span class="nm">Settings scoped rows</span><span class="n">2d</span></div>', '')
out = out[:m.start()] + s[:a] + view + s[b:] + out[m.end():]
edit('attention-badge', '<aside class="side x2side">', '<aside class="side">')
edit('attention-badge', LEAD,
     'This frame draws the Threads view: ' + MARK + ' (2), whatever else each waits for, once per thread (app PR #1200, Beta). The Files view draws the row as the dot alone (attention-thread). '
     'The title bar’s “N waiting on you” (Ledger layout only) counts a terminal wait too (shell-ledger). Planned: the Ledger’s own sections (Needs you, Failed, Running, Done) do not yet place such a thread in Needs you.')
assert 'Settings scoped rows' not in stage(out, 'attention-badge')

# ------------------------------------------------------------------ attention-cleared (caption only)
edit('attention-cleared', 'and the dot on the sidebar row and on the terminal’s tab is gone.',
     'and the dot on the sidebar row and on the terminal’s tab is gone. The number beside the project drops with it: it reads 1, Project icon picker alone (app PR #1200).')

# ------------------------------------------------------------------ Ledger frames (caption only)
LEDGER_SENTENCE = (' The count in the title bar, “N waiting on you”, includes a thread whose terminal waits for you, once per thread and the same wording for one or many (app PR #1200, Beta). '
                   'The sections do not yet: the code that sorts rows into Needs you, Failed, Running and Done does not pass the terminal wait, so such a thread stays where its run puts it (Planned).')
for sid, tail in (('shell-ledger', 'the ledger reason is not covered at rest.</p>'), ('thread-details-ledger', 'rows of the card.</p>')):
    edit(sid, tail, tail[:-4] + LEDGER_SENTENCE + '</p>')

# ------------------------------------------------------------------ assertions
assert len(re.findall(r'<section id=', out)) == n_before
assert re.findall(r'<a href="#([^"]+)"', out) == toc_before
assert re.findall(r'<section id="([^"]+)"', out) == ids_before
assert re.search(r'Sample data, not a real workspace\. (\d+) screens', out).group(1) == m_count.group(1)
for sid, text in untouched_before.items():
    assert sec(out, sid).group(0) == text, sid
for sid in CAPTION_ONLY:
    assert stage(out, sid) == stage(src, sid), sid
    assert caption(out, sid) != caption(src, sid), sid
for sid in STAGE_CHANGED:
    assert stage(out, sid) != stage(src, sid), sid
    assert OLD_WORD not in sec(out, sid).group(0) or sid == 'attention-badge', sid
assert LEAD not in ''.join(sec(out, sid).group(0) for sid in STAGE_CHANGED)
# labels unchanged
for sid in CHANGED:
    la = re.search(r'<h2>.*?</h2>', sec(src, sid).group(0), re.S).group(0)
    lb = re.search(r'<h2>.*?</h2>', sec(out, sid).group(0), re.S).group(0)
    assert la == lb, sid
# counts drawn after
for sid in EXPLORER_ROWS + BADGE:
    assert sec(out, sid).group(0).count('<span class="n amber">2</span>') == 1, sid
for sid in TOAST + CLEARED:
    assert sec(out, sid).group(0).count('<span class="n amber">1</span>') == 1, sid
# bytes outside the changed sections identical
spans = sorted((sec(src, sid).start(), sec(src, sid).end()) for sid in CHANGED)
spans_out = sorted((sec(out, sid).start(), sec(out, sid).end()) for sid in CHANGED)
rest_src = ''.join(src[e0:s1] for (_, e0), (s1, _) in zip([(0, 0)] + spans, spans + [(len(src), len(src))]))
rest_out = ''.join(out[e0:s1] for (_, e0), (s1, _) in zip([(0, 0)] + spans_out, spans_out + [(len(out), len(out))]))
assert rest_src == rest_out
print('changed sections:', len(CHANGED), '(stage+caption %d, caption only %d)' % (len(STAGE_CHANGED), len(CAPTION_ONLY)))

target = OUT or PATH
with open(target, 'w', encoding='utf-8', newline='') as f:
    f.write(out)
print('wrote', target)
