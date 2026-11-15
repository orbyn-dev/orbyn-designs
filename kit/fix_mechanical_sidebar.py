#!/usr/bin/env python3
"""Engineer Designs: three mechanical Products Research rulings, compared with the real app code (orbyn-engineering,
read only: web/src/features/workspace/sidebar/SidebarChrome.tsx navRows, composer/ComposerField.tsx,
thread/trail/PlanRow.tsx). Only <section> frames change; ids and order are unchanged. Idempotent: an edit that is
already applied is skipped. From the repository root:
  python3 kit/fix_mechanical_sidebar.py

  1. Sidebar rows. The code's nav is New thread, Pull requests, Usage, Scheduled tasks, then the Tools label with the
     Skills row. Memory, Review gate, Diagrams, Security audit and Inspect are removed from the drawn sidebar in every
     frame that is not about that feature (the rows close up: the list is a flex column). In its own feature frames
     (t-memory*, t-gate*, x-gate-*, t-diagrams*, t-audit*, t-inspect*) a feature keeps its own row only, and the
     frame carries ONE "After the beta" label (in the frame heading, like the 137 other frames that carry it). t-phone
     (Memory and review on a phone) has no sidebar and gets the same one label. Crew (Preview) stays as drawn.
  2. Composer placeholder: "Ask anything. @ files, $ skills, / commands" (ComposerField.tsx, the default).
  3. Updated plan row: label, count and chevron on a closed row (no "Not verified" pill, no duration); the opened
     list uses the code's own markup (PlanRow.tsx).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def rep(sid, old, new, n=1):
    """Replace old by new (n times) in section sid; skip when already applied; stop when neither is there."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if new and new in sec:
        return  # already applied (checked first: new may contain old)
    if old in sec:
        if sec.count(old) != n:
            sys.exit('%s: %r found %d times, expected %d' % (sid, old[:70], sec.count(old), n))
        src = src[:a] + sec.replace(old, new) + src[b:]
    elif new == '':
        return
    else:
        sys.exit('%s: %r not found' % (sid, old[:70]))


def ids():
    return re.findall(r'<section id="([^"]+)"', src)


# ------------------------------------------------------------------ 1. sidebar rows
FEATURE = [  # (id prefix, the one row the frames of that feature keep)
    ('t-memory', 'Memory'), ('t-gate', 'Review gate'), ('x-gate-', 'Review gate'),
    ('t-diagrams', 'Diagrams'), ('t-audit', 'Security audit'), ('t-inspect', 'Inspect'),
]
LABELS = ('Memory', 'Review gate', 'Diagrams', 'Security audit', 'Inspect')
ROW = re.compile(r'<div class="nav(?: tool| on)?">(?:<svg class="ic"[^>]*><use href="#i-[a-z]+"/></svg>)'
                 r'(Memory|Review gate|Diagrams|Security audit|Inspect)(?:<span class="n">[^<]*</span>)?</div>')
LABEL = '<span class="sbb-label">After the beta</span>'


def keep_of(sid):
    for prefix, label in FEATURE:
        if sid.startswith(prefix):
            return label
    return None


for sid in ids():
    a, b = span(sid)
    sec = src[a:b]
    keep = keep_of(sid)
    new = ROW.sub(lambda m: m.group(0) if m.group(1) == keep else '', sec)
    if new != sec:
        src = src[:a] + new + src[b:]
    if keep is not None or sid == 't-phone':
        a, b = span(sid)
        sec = src[a:b]
        h = re.match(r'<section id="[^"]+"><h2>(.*?)</h2>', sec)
        if h is None:
            sys.exit('no h2 in ' + sid)
        if 'After the beta' not in h.group(1):
            i = sec.index('</h2>')
            src = src[:a] + sec[:i] + LABEL + sec[i:] + src[b:]

# the two Left bar pair frames describe "the builder tools" below the nav rows: only Skills is left there
for sid in ('explorer-threads-files-pair', 'explorer-switch-narrow'):
    rep(sid, 'Scheduled tasks above, the builder tools below them.', 'Scheduled tasks above, the Skills row below them.')
    rep(sid, 'The builder tools stay expanded in both views, and the tree scrolls below them.',
        'The Skills row stays in both views, and the tree scrolls below it.')

# ------------------------------------------------------------------ 2. composer placeholder
PH_OLD = 'Ask anything, @ to add files, / for commands'
PH_NEW = 'Ask anything. @ files, $ skills, / commands'
for sid in ids():
    a, b = span(sid)
    if PH_OLD in src[a:b]:
        src = src[:a] + src[a:b].replace(PH_OLD, PH_NEW) + src[b:]

# ------------------------------------------------------------------ 3. Updated plan row
LIST_IC = '<svg class="ic sm" aria-hidden="true"><use href="#i-list"/></svg>'
CHEV = '<svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg>'
CHECK = '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>'


def tcr(count, opened):
    return ('<div class="tcr%s" role="button" tabindex="0" aria-expanded="%s" aria-label="Updated plan · %s">'
            '<span class="tic">%s</span><span class="lb"><span class="tla">Updated plan</span><span class="tln">· %s'
            '</span></span><span class="du"></span><span class="chev">%s</span></div>'
            % (' is-open' if opened else '', 'true' if opened else 'false', count, LIST_IC, count, CHEV))


def steps(states, texts):
    out = ''
    for st, t in zip(states, texts):
        if st == 'done':
            out += '<div class="t1r tdone"><span class="bx">%s</span>%s</div>' % (CHECK, t)
        elif st == 'now':
            out += '<div class="t1r tnow"><span class="bx"><i class="spin" aria-label="Working"></i></span>%s</div>' % t
        else:
            out += '<div class="t1r"><span class="bx"></span>%s</div>' % t
    return out


def body(states, texts, head_extra=''):
    return ('<div class="cb"><div class="cm"><span class="pr">%s</span><span class="cx">Plan</span>%s</div>'
            '<div class="td">%s</div><div class="cf"><span class="tfm">%d steps</span></div></div>'
            % (LIST_IC, head_extra, steps(states, texts), len(texts)))


def plan_row(opened, count, states, texts, head_extra=''):
    return ('<div class="steps tc"><div class="tg">%s%s</div></div>'
            % (tcr(count, opened), body(states, texts, head_extra) if opened else ''))


T5 = ['Read the redirect handler', 'Write a failing test for /home', 'Change the handler to use next',
      'Run the auth tests', 'Update the login docs']
def redraw(sid, row_html):
    """Replace the pa-sum card of sid by the code's plan row."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if '<div class="pa-sum">' not in sec:
        return  # already applied (a pa-sum card with a style attribute is the failure card, not the plan row)
    # the card: from <div class="pa-sum"> to its matching close
    i = sec.index('<div class="pa-sum">')
    depth = 0
    for t in re.finditer(r'<(/?)div\b[^>]*>', sec[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            j = i + t.end()
            break
    card = sec[i:j]
    if 'Updated plan' not in card:
        sys.exit(sid + ': pa-sum card is not the plan row')
    src = src[:a] + sec[:i] + row_html + sec[j:] + src[b:]


redraw('tasklist-row', plan_row(False, '2 of 5 done', [], T5))
redraw('tasklist-expanded', plan_row(True, '5 of 5 done', ['done'] * 5, T5))
redraw('tasklist-failed', plan_row(True, '2 of 5 done', ['done', 'done', 'now', 'todo', 'todo'], T5))
redraw('tasklist-subagent', plan_row(
    True, '1 of 2 done', ['done', 'now'], ['Read the diff', 'Check the new test'],
    '<span style="margin-left:auto;display:flex;align-items:center;gap:6px"><span class="st "><i class="sd"></i>'
    'Subagent: explorer</span><span class="st planned">Planned</span></span>'))

rep('tasklist-row', 'one row, “Updated plan · 2 of 5 done”, closed until it is opened, then each task with its state.',
    'one row, “Updated plan · 2 of 5 done”, with its icon and a chevron, closed until it is opened (the opened list is '
    'drawn in the next frames). The row has no verification pill.')
rep('tasklist-expanded', 'it is drawn open here.', 'it is drawn open here (it starts closed).')
rep('tasklist-failed', 'The row is not changed to match what the agent said it did.',
    'The row is not changed to match what the agent said it did. It is drawn open here (it starts closed).')
rep('tasklist-subagent', 'so those tasks are listed at the top level with a note: Not verified.',
    'so those tasks are listed at the top level (not observed yet). The row is drawn open here (it starts closed).')

# the same row in tc-rows and tc-plan: the code draws no duration on it (PlanRow: an empty du)
for sid in ('tc-rows', 'tc-plan'):
    rep(sid, 'aria-label="Updated plan · 2 of 5 done 0.0s"', 'aria-label="Updated plan · 2 of 5 done"')
    a, b = span(sid)
    sec = src[a:b]
    old = '<span class="tla">Updated plan</span><span class="tln">· 2 of 5 done</span></span><span class="du">0.0s</span>'
    new = '<span class="tla">Updated plan</span><span class="tln">· 2 of 5 done</span></span><span class="du"></span>'
    if old in sec:
        src = src[:a] + sec.replace(old, new) + src[b:]
rep('tc-plan', '<span class="tfm">5 steps <span class="t4">·</span> updated 14:01</span>', '<span class="tfm">5 steps</span>')
rep('tc-plan', 'A plan update lists the steps.', 'A plan update lists the steps (drawn open here; the row starts closed).')

# ------------------------------------------------------------------ checks
for sid in ids():
    a, b = span(sid)
    sec = src[a:b]
    keep = keep_of(sid)
    for m in ROW.finditer(sec):
        if m.group(1) != keep:
            sys.exit('row %s left in %s' % (m.group(1), sid))
    if PH_OLD in sec:
        sys.exit('old placeholder left in ' + sid)
    if 'Updated plan' in sec and 'Not verified</span></span></div><div class="pc-task' in sec:
        sys.exit('plan pill left in ' + sid)
    if keep is not None or sid == 't-phone':
        if sec[:sec.index('</h2>')].count('After the beta') != 1:
            sys.exit('feature label count in ' + sid)
open(PATH, 'w', encoding='utf-8').write(src)
