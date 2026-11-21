#!/usr/bin/env python3
"""Terminal for commands you type is in the beta; a split tab's X ends every pane (Engineer Designs), pass 41d (2026-11-21), run after kit/fix_engineer_warp_beta_c.py.

Lead's answers (2026-11-21):
- The terminal for commands you type is live in the app (web #899 built the split on it). The 8 frames that carry "After the beta: terminal for commands you type"
  (terminal, x-term-tabs, x-term-end-confirm, x-term-failed, x-term-search, x-term-ended, x-term-maximised, x-term-empty) lose the title pill, the sentence and the
  "New terminal" pill on the tab strip. x-term-running and workflow-run-result lose the "New terminal" pill only. Everything those frames draw exists in
  TerminalDrawerBody.tsx (tabs, End this terminal?, search in output, Maximise, Exited with code, Ended, No terminals open, Send to the agent), checked at origin/main 6b3b0987f.
  Kept Planned: x-term-agent and tc-terminal (read-only agent tab, Take over, Open in terminal: the app has none), and the Planned items in x-term-menu.
  Not touched: the same "New terminal" pill in block-* (15), redact-* (3) and the Planned frames; they are a separate decision.
- review-comments-mixed: the Open group header said 2 over three rows (a mistake on main); it says 3.
- comment-thread: the sentence "The app has no Review tab." goes (W7's tab is in the beta); entries that open the tab (the + menus) were done in the first kit. entry-crew-review-escapes* and "Back to Review" are not touched (Crew's Review view is a different screen).
- A tab's X ends every pane of the tab with one confirmation when any shell is still running (the ruling). The code ends only the first pane today
  (`end(first)`); Engineering is changing it. x-term-tab-close is redrawn to the ruling: "End this tab?", the count of terminals, End all.
Idempotent: nothing to do once x-term-tab-close says "End this tab?". Counts asserted; every touched section is div-balance checked.
"""
import os, re, sys
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
if '<h4>End this tab?</h4>' in src:
    print('terminal beta and tab X ruling already applied: nothing to do'); sys.exit(0)

H2_LABEL = '<span class="sbb-label">After the beta</span>'
TAB_PILL = '<span class="sbb-label" style="margin:0 0 0 6px;font-size:11px;color:var(--t2);border-color:var(--line2)">After the beta</span>'
SENT = ' After the beta: terminal for commands you type.'
FULL = ['terminal', 'x-term-tabs', 'x-term-end-confirm', 'x-term-failed', 'x-term-search', 'x-term-ended', 'x-term-maximised', 'x-term-empty']
PILL_ONLY = ['x-term-running', 'workflow-run-result']
touched = set()


def span(sid):
    m = '<section id="%s">' % sid
    assert src.count(m) == 1, sid
    a = src.index(m)
    return a, src.index('</section>', a) + len('</section>')


def edit(sid, old, new):
    global src
    a, b = span(sid)
    sec = src[a:b]
    assert sec.count(old) == 1, (sid, old[:60], sec.count(old))
    src = src[:a] + sec.replace(old, new, 1) + src[b:]
    touched.add(sid)


for sid in FULL:
    edit(sid, H2_LABEL, '')
    edit(sid, SENT, '')
    edit(sid, TAB_PILL, '')
for sid in PILL_ONLY:
    edit(sid, TAB_PILL, '')

# W7: the thread's Review and comments tab is in the beta, so "no Review tab" goes
edit('comment-thread', ' The app has no Review tab.', ' Review and comments, a tab of the thread, lists every comment of the thread in one place (see review-comments-drafts).')

# review-comments-mixed listed three open comments under "Open · 2" on main; the count is 3
edit('review-comments-mixed', 'Open · 2', 'Open · 3')

# tab X: every pane, one confirmation
edit('x-term-tab-close', 'Terminal: closing a split tab', 'Terminal: closing a split tab')
a, b = span('x-term-tab-close')
sec = src[a:b]
m = re.search(r'<p>A tab’s X ends the shell of the tab’s first pane.*?</p>', sec, re.S)
assert m
P = ('<p>A tab’s X ends every pane of the tab. If any shell in it is still running, the app asks once for the whole tab: “End this tab?”, with the number of terminals and the one '
     'that is running. End is the red button and Cancel has focus. A tab whose shells have all finished closes without asking. A pane’s own X ends only that pane (see x-term-pane-close). '
     '<span class="sbb-note">Target design: the app’s tab X ends only the first pane today; Engineering is changing it to this.</span></p>')
sec = sec[:m.start()] + P + sec[m.end():]
old_d = '<div class="dlg" role="dialog" aria-label="End this terminal?" style="width:440px"><h4>End this terminal?</h4><p>dev is still running. Ending the terminal stops it.</p>'
new_d = ('<div class="dlg" role="dialog" aria-label="End this tab?" style="width:440px"><h4>End this tab?</h4>'
         '<p>This tab has 2 terminals and dev is still running. Ending the tab ends both of them and stops dev.</p>')
assert sec.count(old_d) == 1
sec = sec.replace(old_d, new_d)
old_b = '<span class="danger">End</span>'
assert sec.count(old_b) == 1
sec = sec.replace(old_b, '<span class="danger">End all</span>')
src = src[:a] + sec + src[b:]
touched.add('x-term-tab-close')


class D(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=False); s.d = 0; s.low = 0
    def handle_starttag(s, tag, at):
        if tag == 'div': s.d += 1
    def handle_endtag(s, tag):
        if tag == 'div': s.d -= 1; s.low = min(s.low, s.d)
for sid in touched:
    a, b = span(sid); p = D(); p.feed(src[a:b]); assert (p.d, p.low) == (0, 0), sid
assert len(touched) == 13
open(PATH, 'w', encoding='utf-8').write(src)
print('terminal beta and tab X ruling applied to', len(touched), 'frames')
