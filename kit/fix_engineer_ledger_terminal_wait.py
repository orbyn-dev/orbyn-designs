#!/usr/bin/env python3
"""Engineer page: the Ledger sections place a terminal wait in Needs you, drawn as the app does (audit/pass-94-ledger-terminal-wait.md). Run after fix_engineer_terminal_wait_counts.py.

App PR #1206 (orbyn-dev/orbyn-engineering, merged 2026-11-22, read only at origin/main c6803dd72): ledgerKey(thread, terminalWaiting), ledgerGroupsOf(active, waiting) and
arrangeThreads(..., needsYouFirst, waiting) in web/src/features/workspace/sidebar/groups.ts, and Sidebar.tsx (group, sort, drag-fit, keyboard order via drawnOrder) pass the set
of threads whose terminal waits (useWaitingThreadIds). Such a thread ranks 0 (needs you) whatever else it does, so it sits in the Ledger's Needs you, sorted with the others by
the saved order. A test covers sort and grouping. The row is drawn by ThreadRow: in the Ledger a row shows its reason in lower case in the amber warn tone; for a terminal wait the
reason is "terminal" (the Threads view row says the word Terminal with a dot instead).

Changes:
  - shell-ledger, thread-details-ledger (picture and caption): Needs you gains a third row, a thread with "terminal" in amber; the section count 2 -> 3 and the title bar
    "2 waiting on you" -> "3 waiting on you". The caption drops the pass-91 Planned sentence and says the sections place it (Beta).
  - attention-badge (caption only, stage identical): drops the Planned sentence about the Ledger sections; says they place it (shell-ledger, Beta).
  - Files (Explorer) attention frames, 12 (attention-thread, -answer, -answer-yesno, -password, -hostile, -cleared, -cleared-more, -many, -notification, -notification-password,
    -toast, -toast-password): caption only, one sentence says a terminal wait shows as the dot only in the Files view, the same as an approval, accepted for the beta.
Labels: none of the Ledger frames has a label of its own and every drawn piece is built, so nothing is relabelled; every attention frame keeps its label
(attention-answer and attention-answer-yesno stay Planned: Answer here, Yes and No are not built).
Untouched (asserted): attention-settings(-off), attention-many-narrow, attention-narrow, all ACP / engine-new / acp-status frames, the windows-* frames.
Idempotent: does nothing when shell-ledger already carries the #1206 sentence. `--out PATH` writes to PATH and leaves the artifact alone.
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
    return s[s.index('<div class="stage">'):]


def caption(text, sid):
    s = sec(text, sid).group(0)
    return s[:s.index('<div class="stage">')]


LEDGER = ['shell-ledger', 'thread-details-ledger']
BADGE = ['attention-badge']
FILES = ['attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-hostile', 'attention-cleared', 'attention-cleared-more',
         'attention-many', 'attention-notification', 'attention-notification-password', 'attention-toast', 'attention-toast-password']
CHANGED = LEDGER + BADGE + FILES
assert len(CHANGED) == 15 and len(set(CHANGED)) == 15
CAPTION_ONLY = BADGE + FILES
UNTOUCHED_PREFIX = ('attention-settings', 'attention-many-narrow', 'attention-narrow', 'engine-acp', 'engine-new', 'acp-status', 'windows-')

MARK = 'app PR #1206'
if MARK in sec(out, 'shell-ledger').group(0):
    for sid in CHANGED:
        assert MARK in sec(out, sid).group(0) or sid in FILES, sid
    print('already applied: nothing to do')
    sys.exit(0)

n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before
toc_before = re.findall(r'<a href="#([^"]+)"', src)
ids_before = re.findall(r'<section id="([^"]+)"', src)
untouched_before = {sid: sec(src, sid).group(0) for sid in ids_before if sid.startswith(UNTOUCHED_PREFIX)}
assert any(k.startswith('attention-settings') for k in untouched_before) and 'attention-narrow' in untouched_before and 'windows-integrated-toolbar' in untouched_before


def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


# ------------------------------------------------------------------ Ledger frames: the picture and the caption
OLD_SENTENCE = (' The count in the title bar, “N waiting on you”, includes a thread whose terminal waits for you, once per thread and the same wording for one or many (app PR #1200, Beta). '
                'The sections do not yet: the code that sorts rows into Needs you, Failed, Running and Done does not pass the terminal wait, so such a thread stays where its run puts it (Planned).')
NEW_SENTENCE = (' A thread whose terminal waits for you sits in Needs you, with the reason “terminal” in amber beside its title, as an approval, a question or a limit sit there with theirs '
                '(here Rebuild search index, third in Needs you); whatever else the thread is doing, it is not in Running or Done. It is sorted with the others in Needs you by the saved order, '
                'a drag keeps it inside Needs you, and the keyboard order follows the drawn order (app PR #1206, Beta). The count in the title bar, “N waiting on you”, counts it too, '
                'once per thread and the same wording for one or many (app PR #1200, Beta); it reads 3 here.')
ROW_FIX = '<div class="nav sub" style="padding-left:10px"><span class="nm">Fix login redirect</span><span class="n amber">question</span></div>'
ROW_NEW = '<div class="nav sub" style="padding-left:10px"><span class="nm">Rebuild search index</span><span class="n amber">terminal</span></div>'
HEAD_OLD = '<span style="color:var(--amber-text)">Needs you</span><span>2</span></div>'
HEAD_NEW = '<span style="color:var(--amber-text)">Needs you</span><span>3</span></div>'
TB_OLD = '<span class="dot amber"></span>2 waiting on you</span>'
TB_NEW = '<span class="dot amber"></span>3 waiting on you</span>'
for sid in LEDGER:
    s = sec(src, sid).group(0)
    assert s.count(OLD_SENTENCE) == 1 and s.count(ROW_FIX) == 1 and s.count(HEAD_OLD) == 1 and s.count(TB_OLD) == 1, sid
    assert 'Rebuild search index' not in s and 'terminal</span>' not in stage(src, sid), sid
    edit(sid, OLD_SENTENCE, NEW_SENTENCE)
    edit(sid, ROW_FIX, ROW_FIX + ROW_NEW)
    edit(sid, HEAD_OLD, HEAD_NEW)
    edit(sid, TB_OLD, TB_NEW)

# ------------------------------------------------------------------ attention-badge (caption only)
OLD_BADGE = ' Planned: the Ledger’s own sections (Needs you, Failed, Running, Done) do not yet place such a thread in Needs you.'
NEW_BADGE = ' The Ledger’s own sections place such a thread in Needs you (shell-ledger; app PR #1206, Beta).'
edit('attention-badge', OLD_BADGE, NEW_BADGE)

# ------------------------------------------------------------------ Files (Explorer) frames (caption only)
FILES_SENTENCE = ' In the Files view a terminal wait shows as the dot only, the same as an approval; that is accepted for the beta.'
for sid in FILES:
    m = sec(out, sid)
    s = m.group(0)
    i = s.index('</p>')
    assert i < s.index('<div class="stage">') and s.count(FILES_SENTENCE) == 0, sid
    out = out[:m.start()] + s[:i] + FILES_SENTENCE + s[i:] + out[m.end():]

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
for sid in LEDGER:
    assert stage(out, sid) != stage(src, sid), sid
    assert 'does not pass' not in sec(out, sid).group(0) and 'Planned' not in caption(out, sid), sid
assert 'Planned: the Ledger' not in sec(out, 'attention-badge').group(0)
for sid in CHANGED:   # labels unchanged
    la = re.search(r'<h2>.*?</h2>', sec(src, sid).group(0), re.S).group(0)
    lb = re.search(r'<h2>.*?</h2>', sec(out, sid).group(0), re.S).group(0)
    assert la == lb, sid
# the Ledger picture after
for sid in LEDGER:
    st = stage(out, sid)
    assert st.count('class="n amber">terminal</span>') == 1 and st.count('3 waiting on you') == 1 and st.count('Needs you</span><span>3</span>') == 1, sid
    assert len(re.findall(r'class="n amber"', st)) == 3, sid
# bytes outside the changed sections identical
spans = sorted((sec(src, sid).start(), sec(src, sid).end()) for sid in CHANGED)
spans_out = sorted((sec(out, sid).start(), sec(out, sid).end()) for sid in CHANGED)
rest_src = ''.join(src[e0:s1] for (_, e0), (s1, _) in zip([(0, 0)] + spans, spans + [(len(src), len(src))]))
rest_out = ''.join(out[e0:s1] for (_, e0), (s1, _) in zip([(0, 0)] + spans_out, spans_out + [(len(out), len(out))]))
assert rest_src == rest_out
print('changed sections:', len(CHANGED), '(stage+caption %d, caption only %d)' % (len(LEDGER), len(CAPTION_ONLY)))

target = OUT or PATH
with open(target, 'w', encoding='utf-8', newline='') as f:
    f.write(out)
print('wrote', target)
