"""Engineer Designs + Components: final visual pass, slice 1A (explorer-*, panel-*, details-popover*, comment-*, tools-*, s-tools-*, changes-binary).
Every step is idempotent (marker or exact-string check). Run from the repo root: python3 kit/fix_final_pass_1a.py
Fixes: red error rows drew a crescent (inset bar on a rounded box); lifted tab chip invisible in Dark and Dim; one maximise icon too many in the
single-tab header; two identical truncated names at the narrow explorer; read-only frames duplicated and showed another file's code;
stale lists dimmed under 3:1; selected deleted line under 4.5:1; the agent-cursor label covering a field."""
import re
import sys

sys.path.insert(0, 'kit')
from shell2_lib import ex, svg  # noqa: E402

E = 'artifacts/engineer-designs.html'
C = 'artifacts/components.html'
eng = open(E).read()
comp = open(C).read()
CHANGED = []


def span(doc, sid):
    m = re.search(r'<section id="%s"[^>]*>.*?</section>' % re.escape(sid), doc, re.S)
    assert m, sid
    return m


def add_css(doc, key, css):
    marker = '/* %s' % key
    if marker in doc:
        return doc, False
    i = doc.index('</style>')
    return doc[:i] + css.strip('\n') + '\n' + doc[i:], True


def edit(sid, old, new):
    global eng
    m = span(eng, sid)
    t = m.group(0)
    if new in t and old not in t:
        return
    assert old in t, (sid, old[:90])
    eng = eng[:m.start()] + t.replace(old, new, 1) + eng[m.end():]
    if sid not in CHANGED:
        CHANGED.append(sid)


def sec_replace(sid, fn):
    global eng
    m = span(eng, sid)
    t = m.group(0)
    t2 = fn(t)
    if t2 == t:
        return
    eng = eng[:m.start()] + t2 + eng[m.end():]
    if sid not in CHANGED:
        CHANGED.append(sid)


# ===================================================================== CSS
CSS = '''
/* Final pass 1A (2026-11-13): error rows without a crescent, the lifted tab chip visible in every theme, a selected deleted line that stays readable. */
.x2banner.err{background:var(--red-bg);color:var(--t1);box-shadow:none;border:1px solid color-mix(in srgb,var(--red) 30%,transparent)}
.x2-drag{background:var(--main,#fff);border:1px solid color-mix(in srgb,var(--t1) 24%,transparent);box-shadow:0 6px 16px rgba(0,0,0,.22)}
.l.del.lsel{color:color-mix(in srgb,var(--red) 78%,var(--t1))}
'''
eng, ok = add_css(eng, 'Final pass 1A', CSS)
comp, ok2 = add_css(comp, 'Final pass 1A', CSS)
if ok or ok2:
    CHANGED.append('(css) error rows, lifted tab chip, selected deleted line')

# ===================================================================== explorer-narrow: names keep their ending
edit('explorer-narrow', '<span class="nm">redirect.ts</span><span class="xm m">M</span></div><div class="x2r" role="treeitem" style="--d:4"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span class="nm">redirect.test.ts</span>',
     '<span class="nm">re…ect.ts</span><span class="xm m">M</span></div><div class="x2r" role="treeitem" style="--d:4"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span class="nm">re…test.ts</span>')
sec_replace('explorer-narrow', lambda t: t.replace(
    'At the 180 px minimum names truncate with an ellipsis and the change letters stay at the right edge; the row’s tooltip shows the full name.',
    'At the 180 px minimum file names shorten in the middle (“re…ect.ts”, “re…test.ts”) so the ending that tells two files apart stays visible, and the change letters stay at the right edge; folder and thread names shorten at the end. The row’s tooltip shows the full name.'))

# ===================================================================== explorer-other-project: the file's own code
APP_CODE = [(12, 'import { Today } from "./views/Today"'), (13, ''), (14, 'export function App() {'),
            (15, '  const view = useRoute()'), (16, '  return &lt;Screen view={view} /&gt;'), (17, '}')]


def app_code_block(marks=()):
    return '<div class="x2code">' + ''.join(
        '<div class="l%s"><i>%d</i><code>%s</code></div>' % (' chg' if n in marks else '', n, c) for n, c in APP_CODE) + '</div>'


# the code block is the last child of the panel body: swap it by balanced search
def swap_code(t, block):
    i = t.find('<div class="x2code">')
    assert i >= 0
    d = 0
    for m in re.finditer(r'<div\b|</div>', t[i:]):
        d += 1 if m.group(0) == '<div' else -1
        if d == 0:
            return t[:i] + block + t[i + m.end():]
    raise ValueError


for sid in ('explorer-other-project',):
    sec_replace(sid, lambda t: t if '&lt;Screen view' in t else swap_code(t, app_code_block()))

# ===================================================================== explorer-readonly-worktree: another worktree of the SAME project
MAIN_CODE = [(12, 'import { inside } from "./paths"'), (13, ''), (14, 'export function after(req) {'), (15, '  return "/home"'), (16, '}')]


def readonly_wt(t):
    if 'orbyn-engineering · main' in t:
        return t
    # tree: this project, its main worktree unfolded and read-only, the thread's own worktree folded
    tree = (ex(0, 'orbyn-engineering', 'proj', True, extra='<span class="n amber">1</span>')
            + ex(1, 'Worktrees', 'grp', True)
            + ex(2, 'main', 'wt', True, extra='<span class="n t3" style="font-size:11px">Read-only</span>')
            + ex(3, 'auth', 'dir', True) + ex(4, 'redirect.ts', 'file', None, '', on=True) + ex(4, 'redirect.test.ts', 'file') + ex(4, 'session.ts', 'file')
            + ex(2, 'fix/login', 'wt', False, mark='●', cls='cur')
            + ex(2, 'feat/crew-map', 'wt', False)
            + ex(0, 'orbyn-planner', 'proj', False) + ex(0, 'orbyn-engine', 'proj', False))
    i = t.find('<div class="x2tree"')
    d = 0
    for m in re.finditer(r'<div\b|</div>', t[i:]):
        d += 1 if m.group(0) == '<div' else -1
        if d == 0:
            j = i + m.end()
            break
    opening = t[i:t.find('>', i) + 1]
    t = t[:i] + opening + tree + '</div>' + t[j:]
    # panel header line names this project and worktree; the code is main's own version of the file
    t = t.replace('<b>App.tsx</b><span class="t3" style="margin-left:8px">orbyn-planner · main</span>', '<b>redirect.ts</b><span class="t3" style="margin-left:8px">orbyn-engineering · main</span>')
    t = t.replace('aria-label="App.tsx" title="App.tsx"', 'aria-label="redirect.ts" title="redirect.ts"')
    t = t.replace('<b style="color:var(--t1);font-weight:500">App.tsx</b>', '<b style="color:var(--t1);font-weight:500">redirect.ts</b>')
    t = t.replace('<span>src</span>', '<span>auth</span>')
    block = '<div class="x2code">' + ''.join('<div class="l"><i>%d</i><code>%s</code></div>' % (n, c) for n, c in MAIN_CODE) + '</div>'
    t = swap_code(t, block)
    t = re.sub(r'<h2>.*?</h2>', '<h2>Left bar: another worktree is read-only</h2>', t, count=1)
    t = re.sub(r'<p>.*?</p>', '<p>Another worktree of the same project, here main while the thread runs in fix/login. Its files can be browsed and opened but never edited: the tab carries the banner “Read-only · not this thread’s worktree” with Start a thread here, which opens a new thread in that worktree, and the worktree row says Read-only. The file shows that worktree’s own version of the code (compare with Changes in this thread). Another project is shown on the previous frame.</p>', t, count=1)
    return t


sec_replace('explorer-readonly-worktree', readonly_wt)

# ===================================================================== panel-tabs-single: one maximise icon
sec_replace('panel-tabs-single', lambda t: re.sub(
    r'(<div class="phd2"><b>Changes</b>)<span class="pha">.*?</span></span>(</div>)', r'\1\2', t, count=1, flags=re.S))

# ===================================================================== panel-browser: the cursor label no longer covers the email field
edit('panel-browser', '<span class="pillx" style="position:absolute;left:220px;top:218px">Agent is typing</span>',
     '<span class="pillx" style="position:absolute;left:216px;top:170px">Agent is typing</span>')

# ===================================================================== stale lists: readable, the banner says how old they are
edit('tools-error', '<div style="margin:12px 12px 0;opacity:.55">', '<div style="margin:12px 12px 0">')
sec_replace('s-tools-error', lambda t: t.replace('<div style="opacity:.6">', '<div>'))

# ---- END ----
open(E, 'w').write(eng)
open(C, 'w').write(comp)
print('changed:', len(CHANGED))
for x in CHANGED:
    print(' ', x)
