#!/usr/bin/env python3
"""Terminal split is in the beta; plan mode is removed. Pass 39b (2026-11-21), run after kit/fix_engineer_warp_beta.py.

(A) Terminal split (orbyn-engineering web #899, TerminalDrawerBody.tsx at origin/main 16fa42145; the code decides):
- the header has a Split pane button (Columns2); the tab menu starts with Split right and Split down (Columns2, Rows2), a separator, Clear output,
  Copy all output, Watch only, then End process (red, separator). A split group keeps its direction (the other split is disabled); a tab holds at
  most 4 panes (both disabled, and the header button). With more than one pane each pane has a title row (its title, a spinner while a script runs)
  and its own X (not on the main shell); a live shell asks "End this terminal?" first. A tab's X ends the shell of the tab's FIRST pane only
  (`end(first)`), not every pane, and asks the same question: drawn that way.
- x-term-split and x-term-menu lose "After the beta" and the Planned pill of Split right; the tab strip pill and the sentence
  "After the beta: terminal for commands you type" go. Rename, Move to window and Restart stay Planned (the code has none of them).
- New (6): x-term-split-down, x-term-split-menu, x-term-split-max, x-term-pane-close, x-term-tab-close, x-term-split-narrow (after x-term-menu, TOC and
  the screen count follow).
(B) Plan mode is removed (web #900, B66): section plan is kept as a removed frame (same id; its drawing is replaced by a one-paragraph notice); the
  Plan row of the access mode menu (composer-menus), the Labs "Plan mode" row (s-labs) and the sentences about Labs > Plan mode (composer-menus,
  s-labs, cursor-thread-mode-picker and -narrow) go. The engine's own plan output (tc-plan, task list steps, run page Plan) is kept.
Run: python3 kit/fix_engineer_warp_beta_b.py. Idempotent: nothing to do once x-term-pane-close exists. Counts asserted.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src0 = open(PATH, encoding='utf-8').read()
src = src0
if '<section id="x-term-pane-close">' in src:
    print('terminal split and plan removal already applied: nothing to do')
    sys.exit(0)
NEW_IDS = ['x-term-split-down', 'x-term-split-menu', 'x-term-split-max', 'x-term-pane-close', 'x-term-tab-close', 'x-term-split-narrow']
for n in NEW_IDS:
    assert '<section id="%s"' % n not in src, n
touched = set()


def span(text, sid):
    m = '<section id="%s">' % sid
    assert text.count(m) == 1, (sid, text.count(m))
    a = text.index(m)
    return a, text.index('</section>', a) + len('</section>')


def edit(sid, old, new, n=1):
    global src
    a, b = span(src, sid)
    sec = src[a:b]
    assert sec.count(old) == n, (sid, old[:70], sec.count(old))
    src = src[:a] + sec.replace(old, new) + src[b:]
    touched.add(sid)


def edre(sid, pat, repl, n=1):
    global src
    a, b = span(src, sid)
    sec = src[a:b]
    c = len(re.findall(pat, sec, re.S))
    assert c == n, (sid, pat[:70], c)
    src = src[:a] + re.sub(pat, repl, sec, flags=re.S) + src[b:]
    touched.add(sid)


def ic(name, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, name)


COLS = ('<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M12 3v18"/></svg>')
ROWS = ('<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 12h18"/></svg>')
TAB_PILL = '<span class="sbb-label" style="margin:0 0 0 6px;font-size:11px;color:var(--t2);border-color:var(--line2)">After the beta</span>'
H2_LABEL = '<span class="sbb-label">After the beta</span>'
AFTER_SENT = ' After the beta: terminal for commands you type.'
OFF = 'style="opacity:.4" aria-disabled="true"'

# ---------------------------------------------------------------- frame template (x-term-split as it is on main)
TPL = span(src, 'x-term-split')
TPL_HTML = src[TPL[0]:TPL[1]]
D0 = TPL_HTML.index('<div class="drawer"')
D1 = TPL_HTML.index('<aside class="panel">')
PRE, POST = TPL_HTML[:D0], TPL_HTML[D1 - len('</div>'):]  # POST starts with the close of the column
assert POST.startswith('</div><aside class="panel">'), POST[:40]
NT = span(src, 'input-narrow')
NT_HTML = src[NT[0]:NT[1]]
ND0 = NT_HTML.index('<div class="drawer"')
NPRE = NT_HTML[:ND0]
NPOST = '</div></main></div></div></div></section>'


def pane(title, body, spin=False, focus=False, close=True, last=False, direction='horizontal'):
    border = '' if last else ('border-right:1px solid var(--line);' if direction == 'horizontal' else 'border-bottom:1px solid var(--line);')
    ring = 'box-shadow:inset 0 0 0 1px var(--line2);' if focus else ''
    x = ('<span class="icb" role="button" aria-label="Close pane %s" style="width:18px;height:18px;margin-left:auto;margin-right:-6px">%s</span>' % (title, ic('x'))) if close else ''
    spinner = '<i class="spin" aria-label="Working"></i>' if spin else ''
    return ('<div style="%s%smin-width:0;min-height:0;overflow:hidden"><div style="padding:4px 14px 0;display:flex;align-items:center;gap:6px" class="t3">%s<span class="mono">%s</span>%s</div>'
            '<div class="term">%s</div></div>' % (border, ring, spinner, title, x, body))


def drawer(tabs, panes, direction, h, split_off=False, tab_x_focus=False):
    """tabs: [(title, on)]; panes: list of pane html"""
    head = '<div class="ptabs btabs" style="border-bottom:1px solid var(--line)">'
    for title, on in tabs:
        base = re.sub(r' \(\d+\)$', '', title)
        ring = ' style="outline:2px solid var(--t1);outline-offset:-2px;border-radius:6px"' if (tab_x_focus and on) else ''
        head += ('<span class="ptab%s">%s<span class="ptl">%s</span><span class="ptx" aria-label="Close %s"%s>%s</span></span>'
                 % (' on' if on else '', ic('term'), title, base, ring, ic('x')))
    head += '<span class="padd" role="button" aria-label="New terminal" title="New terminal">%s</span>' % ic('plus')
    head += ('<span class="end"><span class="icb" role="button" aria-label="Split pane" %s>%s</span><span class="icb" role="button" aria-label="Maximise terminal" title="Maximise terminal">%s</span>'
             '<span class="icb" role="button" aria-label="Collapse terminal" title="Collapse terminal">%s</span></span></div>' % (OFF if split_off else '', COLS, ic('max'), ic('down')))
    n = len(panes)
    grid = ('grid-template-columns:repeat(%d,minmax(0,1fr))' % n) if direction == 'horizontal' else ('grid-template-rows:repeat(%d,minmax(0,1fr))' % n)
    return '<div class="drawer" style="height:%dpx;position:relative">%s<div style="display:grid;%s;flex:1;min-height:0">%s</div></div>' % (h, head, grid, ''.join(panes))


def menu(bottom, left, right_off, down_off, planned=False):
    def item(icon, label, off=False, red=False, extra=''):
        return '<div class="mi%s" role="menuitem" %s>%s%s%s</div>' % (' red' if red else '', OFF if off else '', icon, label, extra)
    return ('<div class="menu" role="menu" aria-label="Terminal tab" style="left:%dpx;bottom:%dpx;width:250px">' % (left, bottom)
            + item(COLS, 'Split right', right_off) + item(ROWS, 'Split down', down_off) + '<div class="msep"></div>'
            + item(ic('trash'), 'Clear output') + item(ic('copy'), 'Copy all output') + item(ic('eye'), 'Watch only') + '<div class="msep"></div>'
            + item(ic('stop'), 'End process', red=True) + '</div>')


def dialog(name, focus_cancel=True):
    return ('<div class="scrim"><div class="dlg" role="dialog" aria-label="End this terminal?" style="width:440px"><h4>End this terminal?</h4>'
            '<p>%s is still running. Ending the terminal stops it.</p><div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span>'
            '<span class="danger">End</span></div></div></div>' % name)


DEV = ' VITE v6.0.3  ready\n ➜  <span class="ok">localhost:5173</span>\n<span class="p">14:02:19</span> hmr update'
TESTS = ' <span class="ok">✓</span> redirect (6)\n <span class="ok">✓</span> session (11)\n <span class="er">✗</span> e2e login (1)'
LINT = ' <span class="ok">✓</span> eslint src/\n <span class="p">0 problems</span>'
BUILD = ' vite build\n <span class="ok">✓</span> 214 modules'
DEV1 = ' VITE v6.0.3  ready\n ➜  <span class="ok">localhost:5173</span>'


def build(fid, h2, p, d_html, overlay='', narrow=False, height=None):
    if narrow:
        body = NPRE + d_html + NPOST
    else:
        body = PRE + d_html + POST
    body = re.sub(r'<section id="[^"]+">', '<section id="%s">' % fid, body, count=1)
    body = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>%s</h2><p>%s</p>' % (h2, p), body, count=1, flags=re.S)
    if overlay:
        assert body.endswith('</main></div></div></div></section>')
        body = body[:-len('</main></div></div></div></section>')] + overlay + '</main></div></div></div></section>'
    return body


NEW = []
# 1 vertical stacking
NEW.append(('x-term-split-down', build(
    'x-term-split-down', 'Terminal: split down',
    'Split down stacks the panes one above the other in the same tab. Each pane has its own title row and its own X; the focused pane has an outline. '
    'A tab keeps the direction it was first split in: after a split down, Split right is off in this tab (see x-term-split-menu). The drawer can be dragged taller '
    'and Maximise terminal gives the panes the whole panel.',
    drawer([('dev (2)', True)], [pane('dev', DEV, spin=True, direction='vertical'), pane('tests', TESTS, focus=True, last=True, direction='vertical')], 'vertical', 330))))
# 2 menu of a split tab: direction is kept
NEW.append(('x-term-split-menu', build(
    'x-term-split-menu', 'Terminal: tab menu of a split tab',
    'In a tab that is already split right, Split right adds a pane and Split down is off: a split tab keeps its direction. The rest of the menu is the same: '
    'Clear output and Copy all output act on every pane of the tab, Watch only follows the terminals without typing in them, and End process is red.',
    drawer([('dev (2)', True)], [pane('dev', DEV, spin=True), pane('tests', TESTS, focus=True, last=True)], 'horizontal', 230),
    overlay=menu(236, 8, False, True))))
# 3 four panes: both splits off
NEW.append(('x-term-split-max', build(
    'x-term-split-max', 'Terminal: four panes, no more splits',
    'A tab holds at most four panes. With four open, Split right and Split down are both off in the menu and the Split pane button in the header is off. '
    'Nothing else changes; a pane can be closed to make room.',
    drawer([('dev (4)', True)], [pane('dev', DEV1, spin=True), pane('tests', TESTS), pane('lint', LINT), pane('build', BUILD, focus=True, last=True)], 'horizontal', 230, split_off=True),
    overlay=menu(236, 8, True, True))))
# 4 pane X: confirm while a shell runs
NEW.append(('x-term-pane-close', build(
    'x-term-pane-close', 'Terminal: closing a pane that is running',
    'A pane’s own X ends that pane’s shell. While a process is still running the app asks first: End is the red button and Cancel has focus, as for a tab’s X. '
    'A pane whose shell has finished closes without asking, and the other panes stay. The main shell has no pane X.',
    drawer([('dev (2)', True)], [pane('dev', DEV, spin=True), pane('tests', TESTS, focus=True, last=True)], 'horizontal', 230),
    overlay=dialog('tests'))))
# 5 tab X
NEW.append(('x-term-tab-close', build(
    'x-term-tab-close', 'Terminal: closing a split tab',
    'A tab’s X ends the shell of the tab’s first pane and asks first while it runs, with the same question as a pane’s X. It does not end the other panes of the tab: '
    'they stay, and the tab carries on under the next pane’s title. To end every pane, close each one or use End process on each.',
    drawer([('dev (2)', True)], [pane('dev', DEV, spin=True), pane('tests', TESTS, last=True)], 'horizontal', 230, tab_x_focus=True),
    overlay=dialog('dev'))))
# 6 narrow window
NEW.append(('x-term-split-narrow', build(
    'x-term-split-narrow', 'Terminal: split panes in a narrow window',
    'In a narrow window the panes share the width of the drawer, so each is about half as wide; long lines are cut, not wrapped. The header keeps Split pane, Maximise and Collapse; '
    'the tab menu and the confirmations are the same as in the wide window.',
    drawer([('dev (2)', True)], [pane('dev', DEV, spin=True), pane('tests', TESTS, focus=True, last=True)], 'horizontal', 420), narrow=True)))

# ---------------------------------------------------------------- x-term-split and x-term-menu: beta
edit('x-term-split', H2_LABEL, '')
edit('x-term-split', TAB_PILL, '')
edit('x-term-split', ' The app has no split panes yet. Split right is Planned (see x-term-menu); this frame is the target.' + AFTER_SENT,
     ' Split right is in the tab menu and the header has a Split pane button (see x-term-menu). A tab holds up to four panes. Each pane has its own X (see x-term-pane-close).')
edit('x-term-split', 'Two shells side by side in one tab. Each has its own title, and the focused one has an outline.',
     'Two shells side by side in one tab. Each has its own title row, and the focused one has an outline.')
edit('x-term-split', '<span class="ptl">dev + tests</span><span class="ptx" aria-label="Close dev + tests">', '<span class="ptl">dev (2)</span><span class="ptx" aria-label="Close dev">')
a, b = span(src, 'x-term-split')
sec = src[a:b]
PX = lambda t: '<span class="icb" role="button" aria-label="Close pane %s" style="width:18px;height:18px;margin-left:auto;margin-right:-6px">%s</span>' % (t, ic('x'))
old1 = '<i class="spin" aria-label="Working"></i><span class="mono">npm run dev</span></div>'
old2 = '<div style="padding:4px 14px 0" class="t3"><span class="mono">npm test</span></div>'
assert sec.count(old1) == 1 and sec.count(old2) == 1
sec = sec.replace(old1, '<i class="spin" aria-label="Working"></i><span class="mono">dev</span>' + PX('dev') + '</div>').replace(old2, '<div style="padding:4px 14px 0;display:flex;align-items:center;gap:6px" class="t3"><span class="mono">tests</span>' + PX('tests') + '</div>')
src = src[:a] + sec + src[b:]
edit('x-term-split', '"Split pane"><svg class="ic sm" aria-hidden="true"><use href="#i-layers"/></svg>', '"Split pane">' + COLS)

edit('x-term-menu', H2_LABEL, '')
edit('x-term-menu', TAB_PILL, '')
edit('x-term-menu', 'Right-click a tab to rename, split, clear or end it. Ending a running process is red. Rename, Split right and Move to window are <span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span> (not built yet); Restart for an ended process is Planned too. Clear output, Copy all output and End process work today. Clear output has no key: ⌘K is the command palette.' + AFTER_SENT,
     'Right-click a tab to split, clear, watch or end it. Split right and Split down come first; they are off when the tab already holds four panes or is split the other way (see x-term-split-menu and x-term-split-max). Ending a running process is red. Rename and Move to window are <span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span> (not built yet); Restart for an ended process is Planned too. Clear output, Copy all output, Watch only and End process work today. Clear output has no key: ⌘K is the command palette.')
edre('x-term-menu', r'<div class="mi">(<svg[^>]*><use href="#i-layers"/></svg>)Split right<span class="st planned" style="vertical-align:middle;margin:0 6px"><i class="sd"></i>Planned</span></div>',
     lambda m: '<div class="mi">' + COLS + 'Split right</div><div class="mi">' + ROWS + 'Split down</div>')
edre('x-term-menu', r'(<div class="mi">(?:<svg[^>]*><use href="#i-copy"/></svg>)Copy all output</div>)',
     lambda m: m.group(1) + '<div class="mi">' + ic('eye') + 'Watch only</div>')

# ---------------------------------------------------------------- insert new sections + TOC + count
a, b = span(src, 'x-term-menu')
src = src[:b] + ''.join(h for _, h in NEW) + src[b:]
toc_old = '<a href="#x-term-menu">Terminal: tab menu</a>'
assert src.count(toc_old) == 1
src = src.replace(toc_old, toc_old + ''.join('<a href="#%s">%s</a>' % (i, re.search(r'<h2>(.*?)</h2>', h).group(1)) for i, h in NEW))
m = re.search(r'(\d+) screens, each drawn', src)
assert m
src = src.replace(m.group(0), '%d screens, each drawn' % (int(m.group(1)) + len(NEW)), 1)
touched.update(i for i, _ in NEW)

# ---------------------------------------------------------------- (B) plan mode removed
edre('composer-menus', r'<div class="mi ">(?:<svg[^>]*><use href="#i-eye"/></svg>)Plan<span class="k">proposes, no edits</span></div>', '')
edit('composer-menus', ' Plan is not an access mode: its row shows while Labs › Plan mode is on, and it cannot be the default for new threads.', '')
edre('s-labs', r'<div class="srow"><div class="lab2"><b>Plan mode</b><small>Keeps the Plan button, /plan, /default and Shift\+Tab\. Off uses Build\.</small></div><span class="tgl"></span></div>', '')
edit('s-labs', 'In the app today Labs has three switches: Multiline rows (Sidebar), Plan mode and Context window indicator (Legacy).',
     'In the app today Labs has two switches: Multiline rows (Sidebar) and Context window indicator (Legacy). Plan mode is removed (web #900).')
for k in ['cursor-thread-mode-picker', 'cursor-thread-mode-picker-narrow']:
    edit(k, ' Plan shows only while Labs › Plan mode is on, as on every thread.', '')
# the retired frame
a, b = span(src, 'plan')
PLAN_HTML = ('<section id="plan"><h2>Proposed plan<span class="sbb-label">Removed</span></h2><p>Plan mode is removed: the composer, Labs and the thread no longer have a Plan button, /plan, '
             'a Plan ready bar or Approve and start (web #900, B66). The frame keeps its id and is not built. The engine’s own plan output stays: the Plan card in tc-plan and the plan steps '
             'in the task list frames.</p><div class="stage"><div style="padding:24px 28px;border:1px dashed var(--rule);border-radius:12px;max-width:640px;color:var(--ink2);'
             'font-size:13.5px;line-height:1.6"><b>Removed.</b> What this frame drew (a Plan card, a Plan ready bar, Approve and start, Suggest changes) is retired with plan mode. '
             'Nothing replaces it in the thread.</div></div></section>')
assert src[a:b].count('<section') == 1
src = src[:a] + PLAN_HTML + src[b:]
touched.add('plan')
assert src.count('<a href="#plan">Proposed plan</a>') == 1
src = src.replace('<a href="#plan">Proposed plan</a>', '<a href="#plan">Proposed plan (removed)</a>')


class _Depth(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.d = 0
        self.low = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'div':
            self.d += 1

    def handle_endtag(self, tag):
        if tag == 'div':
            self.d -= 1
            self.low = min(self.low, self.d)


for sid in sorted(touched):
    a, b = span(src, sid)
    p = _Depth()
    p.feed(src[a:b])
    assert (p.d, p.low) == (0, 0), (sid, p.d, p.low)
    assert src[a:b].count('<section') == 1 and src[a:b].count('</section>') == 1, sid

SEC_RE = re.compile(r'<section id="([^"]+)">.*?</section>', re.S)
d0 = {m.group(1): m.group(0) for m in SEC_RE.finditer(src0)}
d1 = {m.group(1): m.group(0) for m in SEC_RE.finditer(src)}
changed = {k for k in d1 if k not in d0 or d0[k] != d1[k]}
assert changed == touched, sorted(changed ^ touched)
assert set(d0) <= set(d1)
open(PATH, 'w', encoding='utf-8').write(src)
print('terminal split and plan removal applied: %d sections changed or new (%d new)' % (len(touched), len(NEW)))
