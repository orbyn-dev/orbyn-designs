"""Final visual pass, Components slice 1K (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/components.html only. Sections: window-title-row, narrow-content, panel-tab-strip,
details-popover, changes-diff (explorer-tree untouched)."""
import re
P = 'artifacts/components.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i; no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:70])
        return
    h = h[:s] + t.replace(old, new, count) + h[e:]


# ---- CSS: the 16 px rounded .app wrapper clipped the 12 px corners of the cards it holds (Dark: corners vanish)
CSS_MARK = '/* final pass 1k */'
CSS = (CSS_MARK +
       '.tpanel>:first-child{border-top-left-radius:11px;border-top-right-radius:11px}'
       '.tpanel>:last-child{border-bottom-left-radius:11px;border-bottom-right-radius:11px}'
       '.cmp-demo .dcard{border-color:var(--line2)}'
       '.cmp-demo .app:has(>.tpanel),.cmp-demo .app:has(>.dcard){border-radius:12px;overflow:visible}')
if CSS_MARK not in h:
    k = '.tpanel{box-shadow:0 0 0 1px var(--line)}'
    assert k in h
    h = h.replace(k, k + CSS, 1)

# ---- window-title-row
# D1 four specimens were pinned to Light on every page theme; they follow the page theme now
n = h.count('data-th="light" data-fixed style="width:100%;max-width:340px;height:130px"')
if n:
    assert n == 4, n
    h = h.replace('data-th="light" data-fixed style="width:100%;max-width:340px;height:130px"',
                  'data-th="light" style="width:100%;max-width:340px;height:130px"')
# D2 wide width pills covered the page title: move them to the empty title row, right of the rail
sub('window-title-row', '<div class="sbpill" style="left:180px">180 · minimum</div>',
    '<div class="sbpill" style="left:188px;top:22px;transform:translateY(-50%)">180 · minimum</div>')
sub('window-title-row', '<div class="sbpill" style="left:420px">420 · maximum</div>',
    '<div class="sbpill" style="left:428px;top:22px;transform:translateY(-50%)">420 · maximum</div>')
# D3 Engineering's left bar
sub('window-title-row',
    'There is no title text and no band: the macOS build draws no window title.</p>',
    'There is no title text and no band: the macOS build draws no window title. In Engineering the '
    'Threads | Files switch sits in the Projects header row, under this row (see Left bar switch).</p>')

# ---- details-popover
S = 'details-popover'
sub(S,
    'Branch and path, Changes, Pull requests, Automations, Tools, Local servers, Scripts, then Open in editor. '
    'Rows that open something have a chevron; a row with nothing says so in muted words and is never hidden. '
    'It is 392 px wide (320 px in a narrow window) and closes with Esc or a click outside.',
    'Rows follow Settings › General › Rows, in this order, each shown when its setting is on: Branch and path, '
    'Changes, Pull requests, Automations, Tools, Local servers, Limits, Usage, Scripts, then Open in an outside '
    'editor (Usage is off by default, so nine rows show). Rows that open something have a chevron; a row that is '
    'on but has nothing to say reads Not reported in muted words. It is 392 px wide (320 px in a narrow window) '
    'and closes with Esc or a click outside; it has no keyboard shortcut.')
LIMITS = ('<div class="drow" role="button" tabindex="0" aria-label="Limits"><svg class="ic sm" aria-hidden="true">'
          '<use href="#i-activity"/></svg><span class="dl">Limits</span><span class="dv"><span class="row1">'
          '<span class="t3">Not reported</span></span></span></div>')
if 'aria-label="Limits"' not in h[span(S)[0]:span(S)[1]]:
    sub(S, '<div class="drow" role="button" tabindex="0" aria-label="Scripts">', LIMITS +
        '<div class="drow" role="button" tabindex="0" aria-label="Scripts">')
sub(S, '<span class="dl">Open in editor</span>', '<span class="dl">Open in an outside editor</span>')
sub(S,
    '<b>Open</b><span>chevron at the right means the row opens a list, tab or page</span></div>',
    '<b>Open</b><span>chevron at the right means the row opens a list, tab or page</span>'
    '<b>Limits</b><span>a window shows only for Codex; Claude Code and OpenCode read Not reported, never a zero</span>'
    '<b>Local servers</b><span>with more than three servers: the first three addresses, then “+N more”; '
    'each address in the list has Open, Copy and Stop, and Stop shows only for servers in the checkout</span>'
    '<b>Sheet</b><span>under 600 px the popover is a bottom sheet with a grabber; the grabber and the header '
    'drag down to dismiss, and Esc or a press outside also closes it</span></div>')

# ---- changes-diff
S = 'changes-diff'
sub(S, 'then each file with its letter, name, +/−, and Open in editor.',
    'then each file with its letter (M, A, D, R, U, and ! for a conflicted file), name, +/−, and Open in editor.')

# ---- panel-tab-strip
S = 'panel-tab-strip'
# D4 the empty state names three choices in its Start row but drew none
sub(S,
    '<span>Add a tab with +, or open a file from the left bar.</span></div></div></div></div></div>',
    '<span>Add a tab with +, or open a file from the left bar.</span><div class="x2chips">'
    '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Changes</span>'
    '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg>Browser</span>'
    '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg>Tools</span>'
    '</div></div></div></div></div>')
sub(S, '<div class="tpanel" style="width:380px;height:170px">', '<div class="tpanel" style="width:380px;height:200px">')
sub(S,
    '<b>Opened with +</b><span>Changes, Browser, Activity, Side chat, Review and comments, Tools, Crew views, Open file…</span>',
    '<b>Opened with +</b><span>Changes, Browser, Activity, Side chat, Review and comments, Tools, Crew views, Open file…. '
    'Every tab here is a single tab (Files too): choosing one that is open focuses it. Browser is one strip tab; its '
    'pages are chips with a + inside it. Only an entry with an existing shortcut shows it: Changes ⌘D, Browser ⌘⇧J '
    '(Ctrl on Windows).</span>'
    '<b>Tab menu</b><span>the ⋯ on the name line: with one tab it has Maximise panel only (the × at the end of the '
    'strip closes the panel and the tab comes back when it reopens); with several, Close tab, Close other tabs, '
    'Close all tabs and Maximise panel, and Duplicate tab for file tabs only. Close tab shows no key, because ⌘W '
    'stays the shortcut for closing the panel.</span>')

# ---- explorer-tree: text only; the conflicted letter is drawn in the Engineer explorer frames
sub('explorer-tree', '<b>Change letter</b><span>mono 10.5 px, --t2; D uses --t3</span>',
    '<b>Change letter</b><span>mono 10.5 px, --t2; D uses --t3; ! (conflicted) is bold neutral ink, never amber or red</span>')

open(P, 'w', encoding='utf-8').write(h)
print('ok')
