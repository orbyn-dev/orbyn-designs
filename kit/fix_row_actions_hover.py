#!/usr/bin/env python3
"""Sidebar thread row actions appear on hover/focus only, also on the open row; always on for multi-selected rows;
touch: swipe left or long-press. Redraws the open-row example and adds hover/focus, multi-select and touch examples.
Idempotent: does nothing if the marker exists. Run from the repo root."""
import re
P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'rowact-cols' in s:
    print('already applied'); raise SystemExit
ACT = ('<span class="ra"><span class="rb" role="button" aria-label="Snooze" title="Snooze"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg></span>'
       '<span class="rb" role="button" aria-label="Settle" title="Settle"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></span></span>')
SPIN = '<span class="n"><i class="spin" aria-label="Working"></i></span>'

a = s.index('<section id="shell-thread-row-actions">'); b = s.index('</section>', a)
sec = s[a:b]

# 1 open row at rest: no strip
open_with = '<div class="nav sub on"><span class="nm">Fix login redirect</span>' + SPIN + ACT + '</div>'
assert open_with in sec
sec = sec.replace(open_with, '<div class="nav sub on"><span class="nm">Fix login redirect</span>' + SPIN + '</div>', 1)

# 2 heading and text
sec = re.sub(r'<h2>.*?</h2>', '<h2>Sidebar thread rows: hover, focus and selected</h2>', sec, count=1, flags=re.S)
txt = ('Snooze and Settle appear as two small icon buttons (tooltips “Snooze” and “Settle”) floating over the right edge with a soft fade, only while the pointer is over the row or it has keyboard focus. '
       'This holds for the open (selected) row too, so its status, age or ledger reason is never permanently covered; the title keeps its full width. '
       'They stay on for rows selected together, because there the strip is the action. The context menu keeps the same two actions. '
       'On touch there is no hover: swipe the row left to reveal the strip, or long-press to open the context menu; there is no always-on strip. '
       'For the open thread, Snooze and Settle are also meant to sit in the thread header’s ⋯ menu; that menu is not drawn in these frames yet. '
       'Here the open row is at rest with its status visible, and “Usage cost filters” is under the pointer; the examples below show the other states.')
sec = re.sub(r'<p>.*?</p>', '<p>' + txt + '</p>', sec, count=1, flags=re.S)

# 3 examples
def col(cap, rows):
    return ('<div style="width:224px;flex:none"><div style="font-size:12px;color:var(--t2);padding:0 4px 8px;line-height:1.4">' + cap + '</div>'
            '<div class="stage" style="width:224px"><div class="app uni" style="width:224px;height:auto;display:block">'
            '<aside class="side" style="width:224px;height:auto;padding:6px">' + rows + '</aside></div></div></div>')
row_rest = '<div class="nav sub on"><span class="nm">Fix login redirect</span>' + SPIN + '</div>'
row_focus = '<div class="nav sub on" style="outline:2px solid var(--t2);outline-offset:-2px"><span class="nm">Fix login redirect</span>' + SPIN + ACT + '</div>'
row_a = '<div class="nav sub on"><span class="nm">Fix login redirect</span>' + SPIN + ACT + '</div>'
row_b = '<div class="nav sub on"><span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span>' + ACT + '</div>'
row_touch = '<div class="nav sub"><span class="nm">Usage cost filters</span><span class="n">1d</span>' + ACT + '</div>'
other = '<div class="nav sub"><span class="nm">Settings scoped rows</span><span class="n">2d</span></div>'
block = ('<div class="tstage rowact-cols">'
         + col('Open thread, at rest. Status stays visible; no strip.', row_rest + other)
         + col('Open thread, pointer over it or keyboard focus. The strip appears over the status.', row_focus + other)
         + col('Several rows selected. The strip stays on for each.', row_a + row_b + other)
         + col('Touch. Swipe the row left to reveal the strip; long-press opens the context menu with the same actions.', row_touch + other)
         + '</div>')
sec = sec + block
s = s[:a] + sec + s[b:]

# 4 notes on other frames
old = ' On hover and selection a thread row shows Snooze and Settle over its right edge (see Sidebar thread rows: hover and selected actions); the title keeps its width.'
new = ' On hover or keyboard focus a thread row shows Snooze and Settle over its right edge, also on the open row (see Sidebar thread rows: hover, focus and selected); the open row’s status stays visible at rest and the title keeps its width.'
assert old in s
s = s.replace(old, new, 1)
s = s.replace('<a href="#shell-thread-row-actions">Sidebar thread rows: hover and selected actions</a>', '<a href="#shell-thread-row-actions">Sidebar thread rows: hover, focus and selected</a>', 1)
old2 = 'On hover Snooze and Settle float over the right edge, as in the Console layout.'
assert old2 in s
s = s.replace(old2, 'On hover or keyboard focus (also on the open row) Snooze and Settle float over the right edge, as in the Console layout; the ledger reason is not covered at rest.', 1)
open(P, 'w', encoding='utf-8').write(s)
print('ok')
