#!/usr/bin/env python3
"""Run failure Resend and Background stopped notice: 8 new Engineer frames (2026-11-18).

Compared with the real app (read only, orbyn-engineering origin/main):
- web/src/features/thread/items.tsx  Notice(): a failed run is `.notice-error` (OctagonAlert, "Run failed", the run's message, the error code as a Pill); only
  workspace_preparation_failed / _unavailable carry an action (PreparationRetryButton, a quiet small Button "Retry"). A cancelled run is the `.stop-mark` line.
- web/src/features/thread/ThreadBanners.tsx  ThreadErrorBanner(): the red line above the composer shows the failure with Retry (sends the last prompt) and a dismiss.
- crates/orbyn-core/src/conversation/runs/turn.rs  NO_REPLY = "No reply: the engine finished without answering. Send your message again."
- crates/orbyn-core/src/conversation/runs/execute.rs  EngineOutcome::SessionLost fails the run with "The engine lost this conversation."
- crates/orbyn-core/src/agents/driver/claude/events.rs and codex/turn.rs  background.stopped {taskId, taskType, description|null}; the app does not show it
  (crates/orbyn-core/src/agents/README.md says so). WorkflowControls.tsx already has its own "Stopped" state for local_workflow.
Not in the app today (so Planned in the frames): Resend on a failed run, and the "Stopped when the run ended" section with one row per stopped task.

New sections, inserted after x-chat-error (and one TOC link each), cloned from x-chat-error's chrome and from changes-empty's panel. No other byte of
artifacts/engineer-designs.html changes. Idempotent: a second run regenerates the same text and changes nothing.

Run: python3 kit/fix_engineer_run_failure_frames.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

N_SECTIONS_BEFORE = 894      # count of '<section id=' before the 8 new frames
NEW_IDS = ['thread-run-no-reply', 'thread-run-no-reply-narrow', 'thread-run-session-lost', 'thread-run-session-lost-narrow',
           'thread-background-stopped', 'thread-background-stopped-narrow', 'thread-background-stopped-many', 'thread-background-stopped-many-narrow']


def section(sid, text=None):
    marker = '<section id="%s"' % sid
    if text is None:
        text = src
    if text.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, text.count(marker)))
    a = text.index(marker)
    return a, text.index('</section>', a) + len('</section>')


# ---------------------------------------------------------------- base pieces, cloned from the page itself
a, b = section('x-chat-error')
BASE = src[a:b]
OPEN_COL = '<div class="tl"><div class="col" style="gap:16px">'
BANNER = '</div></div><div style="display:flex;align-items:center;gap:10px;padding:10px 14px'
assert BASE.count(OPEN_COL) == 1 and BASE.count(BANNER) == 1 and BASE.count('<div class="ecomp">') == 1
stage_at = BASE.index('<div class="stage">')
CHROME_HEAD = BASE[stage_at:BASE.index(OPEN_COL) + len(OPEN_COL)]      # stage, app, title bar, sidebar, thread header, open column
TAIL = BASE[BASE.index('<div class="ecomp">'):]                          # composer, side panel (Changes with the diff), closings
DIFF_PANEL = TAIL[TAIL.index('<aside class="panel">'):TAIL.index('</aside>') + len('</aside>')]  # TAIL has only the panel's aside
COMPOSER = TAIL[:TAIL.index('</div></div></div><aside class="panel">') + len('</div></div></div>')]
assert COMPOSER.startswith('<div class="ecomp">') and COMPOSER.endswith('</div></div></div>')
CLOSINGS = TAIL[TAIL.index('</aside>') + len('</aside>'):]
assert CLOSINGS == '</main></div></div></div></section>', CLOSINGS

a, b = section('changes-empty')
CE = src[a:b]
_p = CE.index('<aside class="panel">')
EMPTY_PANEL = CE[_p:CE.index('</aside>', _p) + len('</aside>')]
assert 'No changes in Working tree.' in EMPTY_PANEL

FAILED_BADGE = '<span class="n" style="color:var(--red)">failed</span></div><div class="nav sub"><span class="nm">Project icon picker</span>'
assert CHROME_HEAD.count(FAILED_BADGE) == 1

PLANNED = '<span class="st planned"><i class="sd"></i>Planned</span>'
YOU = '<div class="you">%s</div>'
SAY = '<div class="say">%s</div>'
STEPS = ('<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Read 4 files</div>'
         '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edited <span class="t2">auth/redirect.ts</span>'
         '<span class="num">+2 <span class="r">−1</span></span></div></div>')
Q1 = 'Find out why login sends people back to /home instead of the page they were on.'


def failed_run(message):
    """The existing red failed-run notice; Resend is the only new part, with its Planned pill."""
    return ('<div role="alert" style="display:flex;gap:8px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;overflow-wrap:anywhere">'
            '<svg class="ic" aria-hidden="true" style="flex:none;margin-top:2px;color:var(--red)"><use href="#i-alert"/></svg>'
            '<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0"><b style="color:var(--red);font-weight:500">Run failed</b>'
            '<span>%s</span><span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:2px">'
            '<span class="ghost sm" role="button" tabindex="0" aria-label="Resend"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Resend</span>%s</span>'
            '</div></div>' % (message, PLANNED))


TYPE_ICON = {'Subagent': 'i-users', 'Shell': 'i-term', 'Background task': 'i-clock'}


def stopped_block(rows):
    """Section line (the stop-mark pattern of tc-cancelled) and one row per stopped task: '<Type> · <description>'."""
    line = ('<div style="display:flex;align-items:center;gap:10px;color:var(--t3);font-size:12px;margin-top:4px">'
            '<span style="flex:1;height:1px;background:var(--line)"></span><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg>'
            'Stopped when the run ended%s<span style="flex:1;height:1px;background:var(--line)"></span></div>' % PLANNED.replace('<span class="st', '<span style="margin-left:2px" class="st'))
    out = [line, '<div class="steps" aria-label="Stopped when the run ended">']
    for typ, desc in rows:
        text = '<span class="t2">%s</span>%s' % (typ, (' · ' + desc) if desc else '')
        out.append('<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg>'
                   '<span style="min-width:0;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></div>' % (TYPE_ICON[typ], text))
    out.append('</div>')
    return ''.join(out)


LONG = 'Review every caller of after() in the auth module for open redirects and report any that pass the next parameter through unchecked'
ROWS_ONE = [('Shell', 'pnpm dev --port 5173'), ('Subagent', LONG)]
ROWS_MANY = [('Subagent', 'Review callers of after()'), ('Subagent', 'Check the login tests for stale redirects'), ('Shell', 'pnpm dev --port 5173'),
             ('Shell', 'pnpm typecheck --watch'), ('Background task', '')]

STOP_STEPS = ('<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>Ran <span class="t2 mono" style="font-size:11.5px">pnpm dev --port 5173</span></div>'
              '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Read 4 files</div>'
              '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edited <span class="t2">auth/redirect.ts</span>'
              '<span class="num">+2 <span class="r">−1</span></span></div></div>')

BUILT_FAIL = 'Built: the red failed-run notice and the red line above the composer (Retry and a dismiss). '
PLANNED_RESEND = ('Planned: Resend on the failed run (it sends the person’s last message again as a new run, and is disabled while it sends). '
                  'A run that failed while preparing keeps only its Retry button and gets no Resend.')


def frame(sid, title, desc, body, panel, narrow, active_failed):
    head = CHROME_HEAD
    if not active_failed:
        head = head.replace(FAILED_BADGE, '<span class="n">1m</span></div><div class="nav sub"><span class="nm">Project icon picker</span>')
    if narrow:
        # the narrow-window layout of workflow-narrow: sidebar folded, 800 px window, side panel at its 320 px minimum
        a1 = head.index('<aside class="side">')
        a2 = head.index('</aside>', a1) + len('</aside>')
        head = head[:a1] + head[a2:]
        for old, new in (('<div class="app uni has-side">', '<div class="app uni has-side collapsed" style="width:800px">'),
                         ('aria-label="Hide sidebar"', 'aria-label="Show sidebar"'),
                         ('<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">'),
                         ('<span class="sub"><span class="hm"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>fix/login</span></span>', '')):
            assert head.count(old) == 1, old
            head = head.replace(old, new)
        panel = panel.replace('<aside class="panel">', '<aside class="panel" style="width:320px;padding-top:44px">')
        # the 320 px panel cannot hold the longest diff line (it touches the hunk's edge), so the narrow frames show the shorter form of the same change
        if 'return inside(next) ? next : &quot;/&quot;' in panel:
            panel = panel.replace('return inside(next) ? next : &quot;/&quot;', 'return safe(next)')
    return ('<section id="%s"><h2>%s</h2><p>%s</p>%s%s</div></div>%s%s%s' % (sid, title, desc, head, body, COMPOSER, panel, CLOSINGS))


def pair(sid, title, desc, body, panel, active_failed, narrow_note):
    return [(sid, title, frame(sid, title, desc, body, panel, False, active_failed)),
            (sid + '-narrow', title + ', narrow panel', frame(sid + '-narrow', title + ', narrow panel', desc + narrow_note, body, panel, True, active_failed))]


NARROW = ' Narrow panel: an 800 px window, sidebar folded, side panel at its 320 px minimum, so the thread column is about 420 px.'
NARROW_NOREPLY = NARROW + ' The message wraps and Resend stays under it.'
NARROW_LOST = NARROW + ' The notice keeps one line.'
NARROW_STOP = NARROW + ' The section line and each row keep one line; a long description ends in an ellipsis.'
NARROW_MANY = NARROW + ' The section line and each row keep one line.'

NEW = []
NEW += pair(
    'thread-run-no-reply', 'Run failed: no reply',
    'The engine ended the run without answering, so the run fails with the core’s message, word for word: “No reply: the engine finished without answering. '
    'Send your message again.” ' + BUILT_FAIL + PLANNED_RESEND + ' The red line above the composer is drawn in “Error with retry” and not repeated here.',
    YOU % Q1 + failed_run('No reply: the engine finished without answering. Send your message again.'), EMPTY_PANEL, True, NARROW_NOREPLY)
NEW += pair(
    'thread-run-session-lost', 'Run failed: conversation lost',
    'The engine no longer has this conversation, so the run fails with “The engine lost this conversation.” Nothing ran, so sending the message again is safe. '
    + BUILT_FAIL + PLANNED_RESEND + ' Earlier turns stay in the transcript and the earlier edit stays in Changes.',
    YOU % Q1 + STEPS + SAY % 'The redirect ignored the <code>next</code> parameter, so I changed it to use <code>next</code> when it points inside the app.'
    + YOU % 'Now run the redirect tests.' + failed_run('The engine lost this conversation.'), DIFF_PANEL, True, NARROW_LOST)
NEW += pair(
    'thread-background-stopped', 'Background work stopped',
    'When a run ends while a subagent, a shell or another background task still runs, the engine stops it and logs background.stopped (task id, type, a description that can be '
    'empty). Built: that event, in the run’s event log only. Planned: the “Stopped when the run ended” line and its rows; the app does not show them yet, so the line carries a Planned pill. '
    'One row per task, “Type · description”: Subagent (local_agent), Shell (local_bash) or Background task (anything else). A long description is one line with an ellipsis (second row). '
    'A workflow (local_workflow) keeps its own Stopped state and gets no row. Information only: nothing to press.',
    YOU % 'Start the dev server, then fix the redirect.' + STOP_STEPS
    + SAY % 'The redirect now uses <code>next</code> when it points inside the app. I left the dev server and a review running.' + stopped_block(ROWS_ONE),
    DIFF_PANEL, False, NARROW_MANY)
NEW += pair(
    'thread-background-stopped-many', 'Background work stopped, several tasks',
    'The same section with five rows, one per task in the order the engine reports them, with no grouping and no count. A task with no description shows its type alone (last row). '
    'Built and Planned as in “Background work stopped”: the event is built, the line and rows are Planned.',
    YOU % 'Review the redirect, check the tests, and keep the dev server and type checker running.' + STOP_STEPS
    + SAY % 'The redirect is fixed. The review and the other work were still running when I finished.' + stopped_block(ROWS_MANY),
    DIFF_PANEL, False, NARROW_STOP)

TOC_ANCHOR = '<a href="#x-chat-error">Error with retry</a>'
assert src.count(TOC_ANCHOR) == 1
TOC_NEW = ''.join('<a href="#%s">%s</a>' % (sid, title) for sid, title, _ in NEW)

# ---------------------------------------------------------------- apply (replace in place when already there, else insert after x-chat-error)
import re

COUNT_RE = re.compile(r'\b\d+ screens, each drawn')
before = src
present = [sid for sid, _, _ in NEW if '<section id="%s"' % sid in src]
if present and len(present) != 8:
    sys.exit('partial state: %s' % present)


def drop_new(text):
    """The text without the new sections and their TOC links, and with the footer count blanked: what must stay byte-identical."""
    for sid in NEW_IDS:
        if '<section id="%s"' % sid in text:
            a, b = section(sid, text)
            text = text[:a] + text[b:]
        text = re.sub(r'<a href="#%s">[^<]*</a>' % re.escape(sid), '', text)
    return COUNT_RE.sub('N screens, each drawn', text)


if present:
    for sid, _, text in NEW:
        a, b = section(sid)
        src = src[:a] + text + src[b:]
    for sid in NEW_IDS:
        src = re.sub(r'<a href="#%s">[^<]*</a>' % re.escape(sid), '', src)
else:
    a, b = section('x-chat-error')
    src = src[:b] + ''.join(t for _, _, t in NEW) + src[b:]
src = src.replace(TOC_ANCHOR, TOC_ANCHOR + TOC_NEW, 1)
# the footer's screen count follows the number of sections (kit/build_eng.py and fix_account_sync.py do the same); it was 877 against 894 sections
n_sections = src.count('<section id=')
assert len(COUNT_RE.findall(src)) == 1
src = COUNT_RE.sub('%d screens, each drawn' % n_sections, src)

assert n_sections == N_SECTIONS_BEFORE + 8, n_sections
for sid in NEW_IDS:
    assert src.count('<section id="%s"' % sid) == 1 and src.count('href="#%s"' % sid) == 1, sid
assert drop_new(src) == drop_new(before), 'bytes outside the new sections changed'
if src != before:
    open(PATH, 'w', encoding='utf-8').write(src)
    print('wrote %d new sections, %d TOC links, footer count %d' % (len(NEW), len(NEW), n_sections))
else:
    print('no change')
