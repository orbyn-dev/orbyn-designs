"""Engineer Designs + Components: QA leftovers (qa-shell-a/b/c).
Each step is idempotent (marker or exact-string check). Run from the repo root: python3 kit/fix_engineer_leftovers.py
Steps: A thread/PR header on the unified bar's centre line; C solid status colours per theme; D copy without 'first'/'only'."""
import re, sys
E = 'artifacts/engineer-designs.html'
C = 'artifacts/components.html'
eng = open(E).read()
comp = open(C).read()
changed = {'E': 0, 'C': 0}


def add_css(doc, key, css):
    marker = '/* %s' % key
    if marker in doc:
        return doc, False
    i = doc.index('</style>')
    return doc[:i] + css.strip('\n') + '\n' + doc[i:], True


def in_sections(doc, fn):
    """Apply fn(section_id, body)->body to every <section id=..>...</section>."""
    out, pos = [], 0
    for m in re.finditer(r'<section id="([^"]+)">(.*?)</section>', doc, re.S):
        out.append(doc[pos:m.start(2)])
        out.append(fn(m.group(1), m.group(2)))
        pos = m.end(2)
    out.append(doc[pos:])
    return ''.join(out)


# ---- A: header on the bar's centre line --------------------------------------------------------------
CSS_A = '''
/* Header on the bar (2026-11-12): thread and PR headers sit on the unified bar's centre line (22px), 44px high, 13.5px title. */
.app.uni .ph.bar{height:44px;box-sizing:border-box;padding:0 16px 0 20px;align-items:center;gap:10px;margin-bottom:16px;flex:none}
.app.uni .ph.bar h3{font-size:13.5px;line-height:1.2;font-weight:500;letter-spacing:0}
.app.uni .ph.bar h3 .skel{height:13px!important}
.app.uni .ph.bar .sub{font-size:12px}
.app.uni .ph.bar .acts{align-self:center;align-items:center;gap:4px}
.app.uni.collapsed .ebody{padding-top:0}
.app.uni.collapsed .ph.bar{padding-left:176px;position:relative;z-index:10}
'''
eng, ok = add_css(eng, 'Header on the bar (2026-11-12)', CSS_A)
changed['E'] += ok


def tag_headers(sid, body):
    if sid.startswith('s-'):
        return body
    body = body.replace('<div class="ecol"><div class="ph">', '<div class="ecol"><div class="ph bar">')
    return body.replace('<main class="sheet"><div class="ph">', '<main class="sheet"><div class="ph bar">')


eng2 = in_sections(eng, tag_headers)
changed['E'] += eng2 != eng
eng = eng2

# ---- C: solid status colours switch with the theme -----------------------------------------------------
CSS_C = '''
/* Solid status colours per theme (2026-11-12): progress bars, dots and flow strokes follow Dark and Dim. */
.app[data-th="dark"],.phone[data-th="dark"]{--amber-solid:#fbbf24;--green-solid:#34d399;--blue-solid:#60a5fa;--red-solid:#f05252}
.app[data-th="dim"],.phone[data-th="dim"]{--amber-solid:hsl(40 78% 63%);--green-solid:#6ee7b7;--blue-solid:#93c5fd;--red-solid:hsl(4 82% 67%)}
'''
for name in ('E', 'C'):
    doc = eng if name == 'E' else comp
    doc, ok = add_css(doc, 'Solid status colours per theme (2026-11-12)', CSS_C)
    changed[name] += ok
    if name == 'E':
        eng = doc
    else:
        comp = doc

# ---- D: copy without 'first' and 'only' (product copy; sample data and fixed terms stay) ------------------
COPY = [
    ('README and first commit', 'README and initial commit'),
    ('Creates a folder with a README and a first commit, so worktrees work.', 'Creates a folder with a README and an initial commit, so worktrees work.'),
    ('Only trust folders you know.', 'Trust folders you know.'),
    ('Add your first project', 'Add a project'),
    ('>Commit only<', '>Commit<'),
    ('>Push only<', '>Push<'),
    ('Log pane: not in the first beta', 'Log pane: not in this beta'),
    ('<span class="">Only</span>', '<span class="">Just drafts</span>'),
    ('>Newest first<', '>Newest<'),
    ('>Oldest first<', '>Oldest<'),
    ('What needs you first', 'What needs you at the top'),
    ('From the first message', 'From the opening message'),
    ('>Needs you first<', '>Needs you at the top<'),
    ('Desktop only. The display can still sleep.', 'Desktop app. The display can still sleep.'),
    ('macOS asks the first time a thread needs one.', 'macOS asks once, when a thread needs one.'),
    ('Runs appear here after the task first runs.', 'Runs appear here once the task has run.'),
    ('>First seen<', '>Found<'),
    ('The audit only reads. It never runs your code or changes files.', 'The audit reads your code. It never runs it or changes files.'),
    ('Only that service’s features.', 'Features of that service.'),
    ('>Remote only<', '>Remote<'),
    ('sees only the lists you pick.', 'sees the lists you pick, and nothing else.'),
]


def copy(doc):
    n = 0
    for a, b in COPY:
        if a in doc:
            doc = doc.replace(a, b)
            n += 1
    return doc, n


eng, n = copy(eng)
changed['E'] += n > 0


# ---- helpers for per-section edits -----------------------------------------------------------------------
def section_span(doc, sid):
    a = doc.find('<section id="%s">' % sid)
    if a < 0:
        raise SystemExit('missing section ' + sid)
    return a, doc.find('</section>', a)


def edit_section(doc, sid, old, new, must=True):
    """Replace old with new inside one section. Idempotent: skips when new is already there."""
    a, b = section_span(doc, sid)
    t = doc[a:b]
    if new in t and old not in t:
        return doc, False
    if old not in t:
        if must:
            raise SystemExit('pattern not found in %s: %s' % (sid, old[:80]))
        return doc, False
    return doc[:a] + t.replace(old, new) + doc[b:], True


# ---- B: popovers and menus anchored to header buttons follow the header up (16px) ---------------------
for sid in re.findall(r'<section id="((?:details-popover[^"]*|thread-details[^"]*|thread-prs[^"]*|git))">', eng):
    eng, ok = edit_section(eng, sid, 'style="right:96px;top:50px;', 'style="right:96px;top:34px;', must=False); changed['E'] += ok
    eng, ok = edit_section(eng, sid, 'style="right:12px;top:50px;', 'style="right:12px;top:34px;', must=False); changed['E'] += ok
    eng, ok = edit_section(eng, sid, 'style="right:470px;top:54px', 'style="right:470px;top:38px', must=False); changed['E'] += ok
    eng, ok = edit_section(eng, sid, 'style="right:18px;top:48px;width:340px', 'style="right:18px;top:32px;width:340px', must=False); changed['E'] += ok
# the thread menu opens under the More button; its Snooze submenu opens beside the Snooze row
for sid in ('thread-header-menu', 'thread-header-menu-snooze'):
    eng, ok = edit_section(eng, sid, 'aria-label="Thread menu" style="left:520px;top:92px;width:230px"', 'aria-label="Thread menu" style="left:520px;top:42px;width:230px"'); changed['E'] += ok
eng, ok = edit_section(eng, 'thread-header-menu-snooze', 'aria-label="Snooze until" style="left:754px;top:120px;width:230px"', 'aria-label="Snooze until" style="left:754px;top:70px;width:230px"'); changed['E'] += ok

# ---- E: x-panel-offline: Browser is the open tab, no mark on any slot, the body carries the banner ---------
def fix_offline(doc):
    a, b = section_span(doc, 'x-panel-offline')
    t = doc[a:b]
    if 'data-offline-mark' not in t and 'Offline marks only' not in t:
        return doc, False
    sc_a, sc_b = section_span(doc, 'shell-console')
    sc = doc[sc_a:sc_b]
    k = sc.index('<div class="ptabs btabs ico"')
    strip = sc[k:sc.index('<div class="phd2">', k)]
    strip = strip.replace('class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Changes"', 'class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes"')
    strip = strip.replace('class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Browser"', 'class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Browser"')
    i = t.index('<div class="ptabs btabs ico"')
    j = t.index('<div class="phd2">', i)
    t = t[:i] + strip + t[j:]
    t = t.replace('<div class="phd2"><b>Activity</b>', '<div class="phd2"><b>Browser</b>')
    pi, pj = t.index('<p>'), t.index('</p>')
    note = ('<p>“Offline” here means this device has no network; see Connection states for the other failures. No tab slot is marked: the panel body carries the banner. '
            'The Browser tab is open, so its body says “You’re offline” and that pages that need the network load when the device is back, with Retry. '
            'Changes, file tabs and Activity keep working, and so does the Terminal button in the header. Localhost pages in the Browser still open.')
    t = t[:pi] + note + t[pj:]
    return doc[:a] + t + doc[b:], True


eng, ok = fix_offline(eng); changed['E'] += ok

# ---- F: standalone panel edge and skeleton bars are visible in Dark and Dim -------------------------------
CSS_F = """
/* Edges and skeletons (2026-11-12): the standalone panel edge uses --line2; skeleton bars use --sel so they read on every surface and theme. */
.tpanel{border-color:var(--line2)}
.skel,.drow .sk{background:var(--sel)}
.app[data-th="dark"] .tpanel,.app[data-th="dim"] .tpanel{box-shadow:0 0 0 1px var(--line)}
"""
for name in ('E', 'C'):
    doc = eng if name == 'E' else comp
    doc, ok = add_css(doc, 'Edges and skeletons (2026-11-12)', CSS_F)
    changed[name] += ok
    if name == 'E': eng = doc
    else: comp = doc

# ---- G: Crew views submenu opens upward from its row, so it no longer covers the Allow button -----------
eng, ok = edit_section(eng, 'panel-launcher-crew', 'aria-label="Crew views" style="right:336px;top:236px;width:200px"', 'aria-label="Crew views" style="right:336px;top:64px;width:200px"'); changed['E'] += ok

# ---- H: Needs sign-in is a Needs-you state: t2 text with an amber dot (small amber text failed contrast in Light) ----
CSS_H = """
/* Needs sign-in (2026-11-12): t2 text with an amber dot, not small amber text. */
.tgr .tgs .tgamb{color:var(--t2)}
.tgr .tgs .tgamb::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--amber);margin-right:6px;vertical-align:1px}
"""
eng, ok = add_css(eng, 'Needs sign-in (2026-11-12)', CSS_H); changed['E'] += ok

# ---- I: snooze rows show the time they end on, not a second spelling of the label -------------------------
for old, new in (('<span class="k" style="flex:none">1 hour</span>', '<span class="k" style="flex:none">15:00</span>'),
                 ('<span class="k" style="flex:none">4 hours</span>', '<span class="k" style="flex:none">18:00</span>')):
    for sid in re.findall(r'<section id="([^"]+)">', eng):
        a, b = section_span(eng, sid)
        t = eng[a:b]
        if 'aria-label="Snooze until"' in t and old in t:
            eng = eng[:a] + t.replace(old, new) + eng[b:]; changed['E'] += 1
for sid in re.findall(r'<section id="([^"]+)">', eng):
    a, b = section_span(eng, sid)
    t = eng[a:b]
    if 'aria-label="Snooze until"' in t and '>Tomorrow morning</span><span class="k" style="flex:none">09:00</span>' in t:
        eng = eng[:a] + t.replace('>Tomorrow morning</span><span class="k" style="flex:none">09:00</span>', '>Tomorrow morning</span><span class="k" style="flex:none">Sun 09:00</span>') + eng[b:]; changed['E'] += 1
eng, ok = edit_section(eng, 'thread-header-menu-snooze', 'each with its length or time on the right', 'each with the time it ends on the right (it is 14:00 here)', must=False); changed['E'] += ok

# ---- J: the picker's scrolled-to-end cue is visible in Light as well ---------------------------------------
CSS_J = """
/* Picker scroll end (2026-11-12): a 1px inner shadow under the chips shows there is more above in every theme. */
.mpl.end{box-shadow:inset 0 10px 8px -10px var(--line2)}
.mpl.end::before{height:36px}
"""
eng, ok = add_css(eng, 'Picker scroll end (2026-11-12)', CSS_J); changed['E'] += ok

# ---- K: the three logo-blank-state cards share one ground ---------------------------------------------------
eng, ok = edit_section(eng, 'logo-blank-state', 'place-items:center;background:var(--bg)', 'place-items:center;background:var(--main)'); changed['E'] += ok
eng, ok = edit_section(eng, 'logo-blank-state', 'style="color:#3b82f6"', 'style="color:var(--c1)"', must=False); changed['E'] += ok

# ---- L: scope menu: the hint stays inside the menu ---------------------------------------------------------
eng, ok = edit_section(eng, 'changes-scope-menu', 'aria-label="Scope" style="left:566px;top:100px;width:290px"', 'aria-label="Scope" style="left:566px;top:100px;width:340px"'); changed['E'] += ok

# ---- N: the ledger sidebar has the Crew row like every other sidebar ----------------------------------------
CREW_ROW = '<div class="nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>'
for sid in ('shell-ledger', 'thread-details-ledger'):
    a, b = section_span(eng, sid)
    t = eng[a:b]
    if 'Crew<span class="n">Preview' in t:
        continue
    anchor = '<div class="nav"><svg class="ic"><use href="#i-chart"/></svg>Usage</div>'
    if anchor not in t:
        m = re.search(r'<div class="nav"><svg[^>]*>.*?</svg>Usage</div>', t)
        anchor = m.group(0)
    t = t.replace(anchor, anchor + CREW_ROW, 1)
    eng = eng[:a] + t + eng[b:]; changed['E'] += 1

# ---- O: terminal drawer tabs: 28px tabs on the strip's centre line, names not cut -----------------------------
CSS_O = """
/* Terminal tabs (2026-11-12): 28px tabs centred on the strip, room for a command name. */
.drawer .ptabs.btabs{align-items:center;padding:4px 8px}
.drawer .btabs .ptab,.drawer .btabs .ptab.on{height:28px;margin-bottom:0;border-radius:8px}
.drawer .btabs .ptab{flex:0 1 150px}
.drawer .btabs .ptab.on{flex:0 1 170px}
"""
eng, ok = add_css(eng, 'Terminal tabs (2026-11-12)', CSS_O); changed['E'] += ok

# ---- Q: avatars follow the theme (project colours and theme swatches are the person's own and stay) --------
eng, ok = edit_section(eng, 'pr-row-variants', '<span class="av2" style="background:#111">YO</span>', '<span class="av2" style="background:var(--btn);color:var(--btnt)">YO</span>', must=False); changed['E'] += ok


# ---- M: Components: hover, focus and drag states for the panel tab strip and the explorer rows ---------------
CSS_M = """
/* States (2026-11-12): hover, focus and drag for tab slots and explorer rows. */
.stt{display:flex;flex-direction:column;gap:6px;position:relative;padding-bottom:28px;flex:none}
.stt .cap{font-size:12px;color:var(--t3)}
.stgrid{display:flex;flex-wrap:wrap;gap:6px 26px;max-width:860px;padding:8px}
.stp{border:1px solid var(--line);border-radius:10px;width:180px!important;box-sizing:border-box;background:var(--main)}
.btabs.ico .ptab.hov{background:var(--raise);color:var(--t1)}
.btabs.ico .ptab.foc{box-shadow:inset 0 0 0 2px var(--t1);color:var(--t1)}
.btabs.ico .ptab.drag{background:var(--main);color:var(--t1);box-shadow:0 8px 18px rgba(0,0,0,.2),0 0 0 1px var(--line2);transform:translateY(-3px);z-index:4}
.btabs.ico .ptab.drop::after{content:"";position:absolute;left:-3px;top:6px;bottom:6px;width:2px;border-radius:2px;background:var(--t1)}
.stt .tip{position:absolute;top:52px;left:46px;background:var(--btn);color:var(--btnt);font-size:11.5px;padding:3px 7px;border-radius:6px;white-space:nowrap;z-index:5}
.x2r.drag{background:var(--main);color:var(--t1);box-shadow:0 8px 18px rgba(0,0,0,.2),0 0 0 1px var(--line2);transform:translateY(-2px);z-index:2}
.dropz{border:1.5px dashed var(--t3);border-radius:10px;padding:8px 10px;color:var(--t3);font-size:12px;width:220px;box-sizing:border-box;background:var(--main)}
"""
comp, ok = add_css(comp, 'States (2026-11-12)', CSS_M); changed['C'] += ok

ICON = lambda n: '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n


def slot(label, icon, cls=''):
    on = ' on' if 'on' in cls.split() else ''
    rest = ' '.join(c for c in cls.split() if c != 'on')
    return ('<span class="ptab%s%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>'
            % (on, (' ' + rest) if rest else '', 'true' if on else 'false', label, label, ICON(icon)))


def strip(*slots):
    return '<div class="ptabs btabs ico stp" role="tablist" aria-label="Panel tabs">' + ''.join(slots) + '</div>'


def state(cap, inner, tip=''):
    return '<div class="stt"><span class="cap">%s</span>%s%s</div>' % (cap, inner, ('<span class="tip">%s</span>' % tip) if tip else '')


STRIP_STATES = ('<div class="cmp-demo" style="margin-top:14px"><div class="app" data-th="light"><div class="stgrid">'
    + state('Rest', strip(slot('Changes', 'diff', 'on'), slot('Browser', 'globe'), slot('Activity', 'activity')))
    + state('Hover: --raise fill, name in a tooltip', strip(slot('Changes', 'diff', 'on'), slot('Browser', 'globe', 'hov'), slot('Activity', 'activity')), 'Browser')
    + state('Keyboard focus: 2 px ring in --t1 inside the slot', strip(slot('Changes', 'diff', 'on'), slot('Browser', 'globe', 'foc'), slot('Activity', 'activity')))
    + state('Dragging: the slot lifts, a 2 px line marks the drop', strip(slot('Changes', 'diff', 'on'), slot('Browser', 'globe', 'drag'), slot('Activity', 'activity', 'drop')))
    + '</div></div></div>')

STRIP_SPEC = '<b>States</b><span>rest, hover (--raise, tooltip with the name), focus (2 px ring in --t1), active (--sel with the underline), dragging (lifted with a shadow; a 2 px --t1 line shows where it lands)</span>'


def row(cls, name, depth=1, m=True):
    return ('<div class="x2r%s" role="treeitem" style="--d:%d"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span class="nm">%s</span>%s</div>'
            % ((' ' + cls) if cls else '', depth, name, '<span class="xm m">M</span>' if m else ''))


def rbox(r):
    return '<div class="x2tree" role="tree" style="width:220px;padding:6px;border:1px solid var(--line);border-radius:10px;background:var(--main)">%s</div>' % r


TREE_STATES = ('<div class="cmp-demo" style="margin-top:14px"><div class="app" data-th="light"><div class="stgrid">'
    + state('Rest', rbox(row('', 'redirect.test.ts')))
    + state('Hover: --raise', rbox(row('hov', 'redirect.test.ts')))
    + state('Selected (the open file): --sel', rbox(row('on', 'redirect.ts')))
    + state('Keyboard focus: 2 px ring in --t1', rbox(row('foc', 'redirect.test.ts')))
    + state('Dragging a file: the row lifts', rbox(row('drag', 'redirect.test.ts')))
    + state('Drop on the composer attaches the file', '<div class="dropz">Drop to attach redirect.test.ts</div>')
    + '</div></div></div>')

TREE_SPEC = '<b>States</b><span>rest, hover (--raise), selected (--sel), keyboard focus (2 px ring in --t1), dragging a file (row lifted with a shadow; dropping it on the composer attaches the file)</span>'

for sid, block, spec in (('panel-tab-strip', STRIP_STATES, STRIP_SPEC), ('explorer-tree', TREE_STATES, TREE_SPEC)):
    a, b = section_span(comp, sid)
    t = comp[a:b]
    if 'class="stgrid"' in t:
        continue
    i = t.index('<div class="cmp-spec">')
    t = t[:i] + block + t[i:]
    j = t.index('<div class="cmp-spec">') + len('<div class="cmp-spec">')
    t = t[:j] + spec + t[j:]
    comp = comp[:a] + t + comp[b:]; changed['C'] += 1

# ---- P: Components panel-tab-strip: the empty-state frame is tall enough ---------------------------------------
comp, ok = edit_section(comp, 'panel-tab-strip', 'class="tpanel" style="width:380px;height:150px"', 'class="tpanel" style="width:380px;height:170px"'); changed['C'] += ok


# ---- R: explorer rows (Anh's screenshot of explorer-error): clean error box, aligned to the child indent, dot after the label ----
CSS_R = """
/* Explorer rows (2026-11-12): the error box is a light tint with no left bar (a bar on a rounded box drew a crescent), aligned to the
   child indent (depth 3 = 47px); red only for the icon and text. The current-worktree dot sits right after its label. */
.x2tree>.x2banner.err{box-shadow:none;background:color-mix(in srgb,var(--red) 4%,transparent);color:var(--red);border-radius:8px;margin:2px 8px 4px 47px;padding:6px 8px 7px}
.x2tree>.x2banner.err .berr{display:inline-flex;align-items:center;gap:6px}
.x2tree>.x2banner.err .ic{color:var(--red)}
.x2r.cur .nm{flex:0 1 auto}
.x2r.cur .xdot{margin-left:2px}
"""
eng, ok = add_css(eng, 'Explorer rows (2026-11-12)', CSS_R); changed['E'] += ok
comp, ok = add_css(comp, 'Explorer rows (2026-11-12)', CSS_R); changed['C'] += ok
OLD_BANNER = '<div class="x2banner err" style="margin:4px 8px 4px 40px;padding:6px 8px;font-size:12px;flex-direction:column;align-items:flex-start;gap:4px"><span>Couldn’t read this folder.</span>'
NEW_BANNER = '<div class="x2banner err" role="alert" style="font-size:12px;flex-direction:column;align-items:flex-start;gap:4px"><span class="berr"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>Couldn’t read this folder.</span>'
eng, ok = edit_section(eng, 'explorer-error', OLD_BANNER, NEW_BANNER); changed['E'] += ok
for name in ('E', 'C'):
    doc = eng if name == 'E' else comp
    new = doc.replace('<span class="xdot"></span>', '<span class="xdot" role="img" aria-label="Current worktree" title="Current worktree"></span>')
    changed[name] += new != doc
    if name == 'E': eng = new
    else: comp = new


# ---- S: the git frame has a chip at the bar's right edge: the header's actions leave room for it ----------------
eng, ok = edit_section(eng, 'git', '<div class="ph bar">', '<div class="ph bar" style="padding-right:190px">'); changed['E'] += ok


# ---- T: terminal tab names fit the drawer: the dev server tab is named "dev" --------------------------------------
_old = 'npm run dev</span><span class="ptx" aria-label="Close npm run dev"'
if _old in eng:
    eng = eng.replace(_old, 'dev</span><span class="ptx" aria-label="Close dev"'); changed['E'] += 1

open(E, 'w').write(eng)
open(C, 'w').write(comp)
print('changed', changed)
