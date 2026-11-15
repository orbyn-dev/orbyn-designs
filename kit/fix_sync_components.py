"""Components gets the shared pieces the products use: panel tab strip, panel header, tool-call rows, model picker, sidebar thread row,
tool list rows, error row, time and duration. Fragments and CSS come from Engineer Designs so the pieces cannot drift."""
import re
E = open('artifacts/engineer-designs.html', encoding='utf-8').read()
C = open('artifacts/components.html', encoding='utf-8').read()
MARK = '/* shared pieces from Engineer Designs */'
if 'id="panel-tab-strip"' in C:
    print('already'); raise SystemExit

def sec(i):
    return re.search(r'<section[^>]*\bid="%s"[^>]*>.*?</section>' % re.escape(i), E, re.S).group(0)
def balanced(s, start, tag='div'):
    depth = 0
    for m in re.finditer(r'<(/?)%s\b' % tag, s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return s[start:start + m.end() + s[start + m.end():].find('>') + 1]
    raise ValueError
def grab(i, marker, tag='div'):
    t = sec(i)
    k = t.find(marker)
    assert k >= 0, (i, marker)
    return balanced(t, k, tag)

strip = grab('panel-tabs-narrow', '<div class="tpanel" style="width:380px">')
rows = grab('tc-rows', '<div class="steps tc">')
picker = grab('model-picker', '<div class="menu mpick"')
tools = grab('thread-tools', '<div class="tgtools">')
t = sec('shell-thread-row-actions')
k = t.find('<div class="nav sub on">')
trow = ''
pos = k
for _ in range(3):
    one = balanced(t, pos)
    trow += one
    pos = t.find('<div class="nav sub', pos + len(one))
picker = picker.replace('style="width:380px;left:152px;bottom:100px"', 'style="width:380px;position:relative;left:0;bottom:0"')

# CSS rules from Engineer for the pieces' own classes
st = E.split('</style>')[0]
rules = []
for m in re.finditer(r'(?:/\*.*?\*/\s*)?([^{}@]+)\{([^{}]*)\}', st, re.S):
    rules.append((m.group(1).strip(), m.group(0).strip()))
KEYS = ['tpanel', 'tcol', 'phd2', 'btabs', '.ico', 'padd', 'tmore', 'tcr', 'tic', 'tla', 'tlb', 'tln', '.tg', '.steps', '.tc ', 'mpick', '.mps', '.mpc', '.mc', '.mpl', '.mph', '.mpr', '.mtx', 'tgtools', 'tgeng', 'tgh', 'tgcnt', 'tgr', 'tgn', 'tgs', 'tgrd', '.sub', '.ra', '.rb', '.chev', '.du', '.num', '.lb', '.menu', '.tip']
css = []
cst = C.split('</style>')[0]
for sel, full in rules:
    if any(k in sel for k in KEYS) and full not in cst and '[data-th' not in sel and 'logo' not in sel:
        css.append(full)
CSS = '\n' + MARK + '\n' + '\n'.join(css) + '\n.cmp-demo{display:flex;gap:24px;flex-wrap:wrap;align-items:flex-start;padding:20px;background:var(--page);border-radius:16px}\n.cmp-demo .app{width:auto;height:auto;border:0;background:transparent;display:block}\n.cmp-spec{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;font-size:13px;color:var(--ink2);margin:0}\n.cmp-spec b{font-weight:500;color:var(--ink)}\n'

def block(i, h, p, demo, spec):
    rows_ = ''.join('<b>%s</b><span>%s</span>' % (a, b) for a, b in spec)
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="cmp-demo"><div class="app" data-th="light">%s</div></div></div><div class="cmp-spec">%s</div></section>'
            % (i, h, p, demo, rows_))

PH = ('<div class="ptabs" style="padding:8px 8px 8px 14px;width:320px"><b style="font-weight:500;color:var(--t1)">Version history</b>'
      '<span class="end"><span class="icb" role="button" aria-label="Close panel" title="Close panel"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span></div>')
ERR = ('<div class="banner err" role="alert" style="width:420px"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
       '<span><b style="font-weight:500">Couldn’t check saved sessions</b><br><span class="t3">The agent is busy. Try again in a moment.</span></span>'
       '<span class="end"><span class="ghost sm">Retry</span></span></div>')
TD = ('<div class="tbl" style="width:520px"><div class="tr h" style="grid-template-columns:150px 1fr 150px"><span>Where</span><span>Format</span><span>Example</span></div>'
      '<div class="tr" style="grid-template-columns:150px 1fr 150px"><span>Event or task length</span><span>“1 h”, “30 min”, “1 h 30 min”</span><span class="mono">13:00 to 14:00 · 1 h</span></div>'
      '<div class="tr" style="grid-template-columns:150px 1fr 150px"><span>Relative time (Planner, Notes, Account)</span><span>“1 h ago”, “2 minutes ago”, “Yesterday”</span><span class="mono">Refreshed 1 h ago</span></div>'
      '<div class="tr" style="grid-template-columns:150px 1fr 150px"><span>Thread age (Engineering, Studio lists)</span><span>compact: 1d, 3h, 12m, now</span><span class="mono">3h</span></div>'
      '<div class="tr" style="grid-template-columns:150px 1fr 150px"><span>Run and tool time</span><span>compact with one decimal under a minute: 0.1s, 4.2s, 3m 12s</span><span class="mono">Ran 3 commands 4.2s</span></div></div>')

new = ''.join([
 block('panel-tab-strip', 'Side panel tab strip', 'The one strip every app uses for a side panel with several views: icon-only tabs in fixed 32 px slots, so icons never move when a tab is activated; the active slot is filled with an underline; the line under the strip names the tab and holds its ⋯ menu. Details is not a tab (it is the card above). Used by Engineering and Studio; single-purpose panels use the panel header instead.', strip,
       [('Slot', '32 × 32 px, 8 px radius, 2 px gap, icon 16 px'), ('Strip', '8 px side padding, 4 px top and bottom, border below'), ('Name line', '36 px, 12.5 px semibold name, actions at the right'), ('Order', 'Diff, Files, Browser, Activity, Side chat, Tools, then +'), ('Overflow', '⋯ appears only when open tabs exceed the slots that fit; the active tab stays visible'), ('Minimum width', '320 px')]),
 block('panel-header', 'Panel header (single-purpose panel)', 'A side panel that holds one thing (Linked from, Version history, a task, Highlights, a month) has a title and Close, not a tab strip. Notes and Planner side panels use it. The moment a panel holds more than one view it becomes the tab strip.', PH,
       [('Height', '44 px with 8 px padding, 14 px left'), ('Title', '12.5 px medium, ink'), ('Close', '28 px icon button at the right')]),
 block('tool-call-rows', 'Tool-call rows', 'How an agent’s work reads in a chat, in Engineering and Studio: one collapsed row per action (Ran 3 commands, Read, Edited, Created), its time at the right, a chevron to open the output. States (running, failed, timeout, denied) are drawn in Engineer Designs, tc-*.', rows,
       [('Row', '30 px, icon 16 px, verb in ink, object in muted, time right-aligned'), ('Open', 'chevron turns down; output appears under the row'), ('Time', 'compact, one decimal under a minute (4.2s)')]),
 block('model-picker', 'Model picker', 'Search, provider chips with full names, and models listed under full-name provider headings, each with a name and one line. One model is chosen; there is no multi-model send in the beta.', picker,
       [('Width', '380 px; 300 px when the window is 640 px or narrower'), ('Chips', 'scroll sideways when they do not fit'), ('Row', 'name medium, one muted line, check on the chosen model')]),
 block('thread-row', 'Sidebar thread row', 'A thread under its project: title, then status or age at the right. Snooze and Settle appear only on hover or keyboard focus, floating over the right edge with a fade; they stay on for rows selected together. On touch: swipe left, or long-press for the menu.', '<div class="side" style="width:224px;padding:8px;background:var(--bg)">' + trow + '</div>',
       [('Row', '28 px; title truncates, status or age fixed at the right'), ('Actions', 'two 24 px icon buttons: Snooze, Settle'), ('Age', 'compact: 1d, 3h, 12m')]),
 block('tool-list-rows', 'Tool and connector rows', 'Tools a thread has, grouped by source with a count: name, one line, and a status in words (Ready, Starting…, Needs sign-in, Failed with a short reason). Data-gated: a group the engine does not report is left out. No per-tool toggles.', tools,
       [('Group header', 'chevron, name, count'), ('Row', 'icon, name, one muted line, status at the right'), ('Status', 'words, never colour alone; amber for needs sign-in, red for failed')]),
 block('error-row', 'Error row', 'The compact error row used wherever a read fails inside a page: says what could not be done, why in one muted line, and offers one action. The rest of the page stays as it was.', ERR,
       [('Colour', 'red text only on the icon; wording in ink'), ('Action', 'one button, usually Retry'), ('Never', 'a raw engine message or an error code')]),
 block('time-duration', 'Time and duration', 'One rule for how time is written, so the same thing never reads two ways.', TD,
       [('Event and task lengths', '“1 h”, “30 min”: a space before the unit'), ('Thread ages and run times', 'compact (1d, 3h, 4.2s), only in Engineering and Studio'), ('Loading', 'nothing shows for the first 400 ms; then a skeleton')]),
])
C = C.replace('</style>', CSS + '</style>', 1)
i = C.find('<section id="logo-family"')
C = C[:i] + new + C[i:]
nav = ''.join('<a href="#%s">%s</a>' % (a, b) for a, b in [('panel-tab-strip', 'Side panel tab strip'), ('panel-header', 'Panel header'), ('tool-call-rows', 'Tool-call rows'), ('model-picker', 'Model picker'), ('thread-row', 'Sidebar thread row'), ('tool-list-rows', 'Tool and connector rows'), ('error-row', 'Error row'), ('time-duration', 'Time and duration')])
C = C.replace('<a href="#logo-family">', nav + '<a href="#logo-family">', 1)
open('artifacts/components.html', 'w', encoding='utf-8').write(C)
print('changed components', len(css), 'css rules')
