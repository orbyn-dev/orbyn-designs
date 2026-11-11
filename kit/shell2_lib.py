"""Helpers for the workspace shell redesign frames (Engineer Designs). Used by fix_workspace_shell.py."""
import re

ICON = {'Changes': 'i-diff', 'Browser': 'i-globe', 'Activity': 'i-activity', 'Review': 'i-chat',
        'Tools': 'i-plug', 'Crew': 'i-users', 'Flow': 'i-flow', 'Crew map': 'i-users', 'Taskboard': 'i-table',
        'Side chat': 'i-side'}


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def balanced(t, start):
    """Return the balanced <div ...>...</div> string beginning at index start."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return t[start:start + m.end()]
    raise ValueError('unbalanced')


def pick(t, marker):
    i = t.index(marker)
    return balanced(t, i)


class Tpl:
    """Pieces taken from the panel-diff frame so the new frames share the exact title bar, sidebar and thread."""

    def __init__(self, section):
        self.tb = pick(section, '<div class="tb">')
        a = section.index('<aside class="side">')
        self.side = section[a:section.index('</aside>', a) + 8]
        self.ph = pick(section, '<div class="ph">')
        self.tl = pick(section, '<div class="tl">')
        self.ecomp = pick(section, '<div class="ecomp">')


def ph_variant(ph, details_on=False, panel_on=True):
    """Thread header: Details pressed state and Show side panel state."""
    ph = ph.replace('class="dbtn on"', 'class="dbtn"').replace('aria-pressed="true" aria-label="Details"', 'aria-pressed="false" aria-label="Details"')
    if details_on:
        ph = ph.replace('class="dbtn"', 'class="dbtn on"', 1).replace('aria-pressed="false" aria-label="Details"', 'aria-pressed="true" aria-label="Details"', 1)
    ph = ph.replace('class="icb on" role="button" aria-label="Show side panel"', 'class="icb" role="button" aria-label="Show side panel"')
    if panel_on:
        ph = ph.replace('class="icb" role="button" aria-label="Show side panel"', 'class="icb on" role="button" aria-label="Show side panel"')
    return ph


# ---------------------------------------------------------------- side panel
def tab(name, icon=None, on=False, label=None):
    icon = icon or ICON[name]
    return ('<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>'
            % (' on' if on else '', 'true' if on else 'false', label or name, label or name, svg(icon)))


def strip(tabs, active=None, more=False, plus_on=False, drag=None, restore=False):
    """tabs: list of names (or (label, icon)); active: label."""
    h = '<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">'
    for t in tabs:
        label, icon = (t if isinstance(t, tuple) else (t, None))
        cls = ' x2-drag' if drag == label else ''
        h += tab(label, icon, label == active).replace('class="ptab', 'class="ptab' + cls, 1)
    if more:
        h += ('<span class="tmore" role="button" aria-haspopup="menu" aria-label="More tabs" title="More tabs">%s</span>' % svg('i-more'))
    h += ('<span class="padd%s" role="button" aria-haspopup="menu" aria-label="Open a tab" title="Open a tab">%s</span>'
          % (' on' if plus_on else '', svg('i-plus')))
    h += ('<span class="end" style="margin-left:auto;display:flex"><span class="icb" role="button" aria-label="%s">%s</span>'
          '<span class="icb" role="button" aria-label="Close side panel">%s</span></span></div>'
          % ('Restore side panel' if restore else 'Maximise panel', svg('i-restore' if restore else 'i-max'), svg('i-x')))
    return h


def phd(name, extra=''):
    return ('<div class="phd2"><b>%s</b>%s<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span></div>'
            % (name, extra, svg('i-more')))


def panel(strip_html, body, header='', width=None, cls=''):
    st = (' style="width:%s"' % (('%dpx' % width) if isinstance(width, int) else width)) if width else ''
    return '<aside class="panel%s"%s>%s%s<div class="pbody x2-pbody">%s</div></aside>' % (cls, st, strip_html, header, body)


# ---------------------------------------------------------------- left bar (explorer)
def ex(depth, label, kind='file', open_=None, mark='', on=False, cls='', extra=''):
    """One explorer row. kind: dir | file | wt (worktree) | thr (thread)."""
    chev = ''
    if kind in ('dir', 'wt', 'proj', 'grp'):
        chev = svg('i-down' if open_ else 'i-right', 'ic xs chv2')
    icon = {'dir': 'i-folder', 'file': 'i-doc', 'wt': 'i-branch', 'thr': None, 'proj': None, 'grp': None}[kind]
    ic = svg(icon, 'ic sm') if icon else ''
    m = '<span class="xm %s">%s</span>' % (mark.lower(), mark) if mark in ('M', 'A', 'D', 'R', 'U') else ''
    if mark == '●':
        m = '<span class="xdot"></span>'
    return ('<div class="x2r%s%s" role="treeitem" style="--d:%d">%s%s<span class="nm">%s</span>%s%s</div>'
            % (' on' if on else '', (' ' + cls) if cls else '', depth, chev, ic, label, extra, m))


def nav(icon, label, n='', cls=''):
    return '<div class="nav %s">%s%s%s</div>' % (cls, svg(icon, 'ic'), label, ('<span class="n">%s</span>' % n) if n else '')


CREW_SUB = ('<div class="nav sub"><span class="nm">Login redirect fix</span><span class="n"><span class="dot amber"></span></span></div>'
            '<div class="nav sub"><span class="nm">Calendar feed token</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>')


def left_bar(tree_html, crews=True, crew_sub='', filt='', crew_on=False):
    h = '<aside class="side x2side"><div class="search">%s%s<kbd>⌘K</kbd></div>' % (svg('i-search'), 'Search or ask')
    h += nav('i-edit', 'New thread') + nav('i-pr', 'Pull requests', '2')
    if crews:
        h += nav('i-users', 'Crew', 'Preview', 'on' if crew_on else '') + crew_sub
    h += nav('i-chart', 'Usage') + nav('i-clock', 'Scheduled tasks')
    h += ('<div class="nav x2tools">%s<span class="nm">Tools</span><span class="n">6</span></div>' % svg('i-right', 'ic xs'))
    h += ('<div class="grp pg"><span>Projects</span><span class="pgi"><i role="button" aria-label="Search projects">%s</i>'
          '<i role="button" aria-label="Add project">%s</i></span></div>' % (svg('i-search'), svg('i-plus')))
    h += '<div class="x2tree" role="tree" aria-label="Projects, worktrees and files">%s</div>' % tree_html
    h += '<div class="nav" style="margin-top:auto">%s Settings</div></aside>' % svg('i-gear', 'ic')
    return h


def crew_rows(open_=True):
    if not open_:
        return ''
    return (ex(1, 'Flow', 'file') .replace('i-doc', 'i-flow') + ex(1, 'Crew map', 'file').replace('i-doc', 'i-users')
            + ex(1, 'Taskboard', 'file').replace('i-doc', 'i-table'))


FILES = [  # (depth, label, kind, open, mark)
    (0, 'auth', 'dir', True, ''), (1, 'redirect.ts', 'file', None, 'M'), (1, 'redirect.test.ts', 'file', None, 'M'),
    (1, 'session.ts', 'file', None, ''), (0, 'web', 'dir', False, ''), (0, 'docs', 'dir', False, ''),
    (0, 'AGENTS.md', 'file', None, ''), (0, 'package.json', 'file', None, ''),
]


def files_rows(base_depth=3, active='redirect.ts', rows=FILES):
    out = ''
    for d, label, kind, open_, mark in rows:
        out += ex(base_depth + d, label, kind, open_, mark, on=(label == active))
    return out


def project_tree(files_html, wt_open=True, threads=True, other=''):
    h = ex(0, 'orbyn-engineering', 'proj', True, extra='<span class="n amber">1</span>')
    if threads:
        h += ex(1, 'Threads', 'grp', True)
        h += ('<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
              '<div class="nav sub"><span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span></div>'
              '<div class="nav sub"><span class="nm">Usage cost filters</span><span class="n">1d</span></div>')
    h += ex(1, 'Worktrees', 'grp', True)
    h += ex(2, 'main', 'wt', False)
    h += ex(2, 'fix/login', 'wt', wt_open, mark='●', on=False, cls='cur')
    if wt_open:
        h += files_html
    h += ex(2, 'feat/crew-map', 'wt', False)
    h += other
    h += ex(0, 'orbyn-planner', 'proj', False)
    h += ex(0, 'orbyn-engine', 'proj', False)
    return h


# ---------------------------------------------------------------- frame shell
def frame(tpl, sid, title, desc, side, main_panel='', overlay='', ph=None, tl=None, ecomp=None, cols=224, height=None, width=None, ecol_extra='', maximised=False):
    ph = ph or ph_variant(tpl.ph, False, bool(main_panel))
    tl = tl if tl is not None else tpl.tl
    ecomp = ecomp if ecomp is not None else tpl.ecomp
    sty = ('height:%dpx;' % height if height else '') + ('width:%dpx;' % width if width else '')
    st = ' style="%s"' % sty if sty else ''
    if maximised:
        return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app uni has-side"%s>%s'
                '<div class="ebody" style="grid-template-columns:%dpx minmax(0,1fr)">%s<main class="emain" style="grid-template-columns:minmax(0,1fr)">%s%s</main></div></div></div></section>'
                % (sid, title, desc, st, tpl.tb, cols, side, main_panel, overlay))
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app uni has-side"%s>%s'
            '<div class="ebody" style="grid-template-columns:%dpx minmax(0,1fr)">%s<main class="emain"><div class="ecol">%s%s%s</div>%s%s</main></div></div></div></section>'
            % (sid, title, desc, st, tpl.tb, cols, side, ph, tl, ecomp, main_panel, overlay))


# ---------------------------------------------------------------- details card
def drow(icon, label, value, small='', chev=None, act=False, extra=''):
    return ('<div class="drow%s" role="button" tabindex="0" aria-label="%s">%s<span class="dl">%s</span><span class="dv"><span class="row1">%s</span>%s</span>%s%s</div>'
            % (' act' if act else '', label, svg(icon), label, value, ('<small>%s</small>' % small) if small else '',
               svg(chev) if chev else '', extra))


def details_card(rows=None, skeleton=False):
    if skeleton:
        body = ''.join('<div class="drow sk"><span class="skb" style="width:%dpx"></span><span class="skb r" style="width:%dpx"></span></div>' % (a, b)
                       for a, b in ((96, 120), (84, 80), (112, 140), (100, 90), (72, 110), (104, 70), (80, 96)))
    else:
        body = rows
    return ('<div class="dcard" role="group" aria-label="Thread details"><div class="dh">Details</div>%s</div>' % body)


MONO = '<span class="mono" style="font-size:11.5px">%s</span>'


def card_rows(tools=('10 ready', 'Claude Code'), servers=None, pr=True, automations=True, scripts=True):
    r = drow('i-branch', 'Branch', MONO % 'fix/login', '~/orbyn-engineering')
    r += drow('i-diff', 'Changes', '<span class="num">+4 <span class="r">−3</span></span> <span class="t3">· 2 files</span>', chev='i-right')
    if pr:
        r += drow('i-pr', 'Pull requests', '<span class="t2">#142</span><span class="pillx">Open</span>', chev='i-right')
    else:
        r += drow('i-pr', 'Pull requests', '<span class="t3">No pull request yet</span>', 'Open a pull request · Link by number')
    r += drow('i-clock', 'Automations', '<span class="t2">1 task</span>' if automations else '<span class="t3">None on this thread</span>',
              'Next run 18:00' if automations else '', chev='i-right' if automations else None)
    tv = tools[0] if tools[0].startswith('<') else ('<span class="t2">%s</span>' % tools[0] if tools[0] else '')
    r += drow('i-plug', 'Tools', tv, tools[1], chev='i-right')
    if servers is None:
        r += drow('i-globe', 'Local servers', MONO % 'localhost:5173')
    elif servers == 0:
        r += drow('i-globe', 'Local servers', '<span class="t3">None running</span>')
    else:
        r += drow('i-globe', 'Local servers', '<span class="t2">%d running</span>' % servers, 'localhost:5173 · :3000 · :8080 · +%d more' % (servers - 3), chev='i-right')
    r += drow('i-term', 'Scripts', ('<span class="t2">4 scripts</span>' if scripts else '<span class="t3">None in this project</span>'),
              'dev · typecheck · lint · build' if scripts else '')
    r += drow('i-edit', 'Open in editor', '<span class="row1">⌘O</span>', act=True)
    return r


def popover(card, right=96, top=50, width=392, label='Thread details'):
    return ('<div class="prpop" role="dialog" aria-label="%s" style="right:%dpx;top:%dpx;padding:0;background:none;box-shadow:none;width:%dpx">%s</div>'
            % (label, right, top, width, card))


def menu(items, style, label='Menu'):
    h = '<div class="menu" role="menu" aria-label="%s" style="%s">' % (label, style)
    for it in items:
        if it == '-':
            h += '<div class="msep"></div>'
        elif isinstance(it, str) and it.startswith('#'):
            h += '<div class="mh2">%s</div>' % it[1:]
        else:
            ic, lab, *k = it
            h += '<div class="mi%s" role="menuitem" tabindex="0">%s%s%s</div>' % (
                ' on' if (k and k[0] == 'on') else '', svg(ic) if ic else '<span style="width:14px"></span>', lab,
                ('<span class="k">%s</span>' % k[1]) if len(k) > 1 else '')
    return h + '</div>'


# ---------------------------------------------------------------- changes (diff)
def ch_header(scope='Working tree', plus='+4', minus='−3', pair=True, narrow=False, view_on=False, scope_on=False):
    h = '<div class="ch2"><div class="chrow">'
    h += '<span class="scope%s" role="button" aria-haspopup="menu" aria-label="Scope: %s">%s<svg class="ic xs"><use href="#i-down"/></svg></span>' % (' on' if scope_on else '', scope, scope)
    h += '<span class="num x2n">%s <span class="r">%s</span></span>' % (plus, minus)
    if pair and not narrow:
        h += ('<span class="pair" role="button" aria-haspopup="menu" aria-label="Compare main to origin/main"><span class="mono">main</span>%s<span class="mono">origin/main</span><svg class="ic xs"><use href="#i-down"/></svg></span>' % svg('i-right', 'ic xs'))
    h += '<span class="x2sp"></span>'
    h += '<span class="icb%s" role="button" aria-haspopup="menu" aria-label="View options" title="View options">%s</span>' % (' on' if view_on else '', svg('i-sliders'))
    h += '<span class="icb" role="button" aria-label="Refresh" title="Refresh">%s</span></div>' % svg('i-refresh')
    if pair and narrow:
        h += ('<div class="chrow"><span class="pair" role="button" aria-haspopup="menu" aria-label="Compare main to origin/main"><span class="mono">main</span>%s<span class="mono">origin/main</span><svg class="ic xs"><use href="#i-down"/></svg></span></div>' % svg('i-right', 'ic xs'))
    return h + '</div>'


def ln(n, kind='', code='', hov=False, sel=False, num2=''):
    sign = {'add': '+', 'del': '−'}.get(kind, '')
    gut = '<i class="plus" aria-label="Comment on line %s">+</i>' % n if hov else '<i>%s</i>' % n
    return '<div class="l %s%s%s">%s<b>%s</b><code>%s</code></div>' % (kind, ' hov' if hov else '', ' lsel' if sel else '', gut, sign, code)


def fhead(name, state='M', plus='+2', minus='−1', md=False, md_mode='source', extra=''):
    h = '<div class="fh2"><span class="xm %s">%s</span><span class="nm">%s</span>' % (state.lower(), state, name)
    if md:
        h += ('<span class="segx x2seg"><span class="%s">Rendered</span><span class="%s">Source</span></span>'
              % ('on' if md_mode == 'rendered' else '', 'on' if md_mode == 'source' else ''))
    h += '<span class="num">%s <span class="r">%s</span></span>' % (plus, minus)
    h += '<span class="icb" role="button" aria-label="Open in editor" title="Open in editor">%s</span>' % svg('i-edit')
    return h + extra + '</div>'


def file_list(files, on=0, filt='', count=None):
    h = '<div class="fl2"><div class="flf">%s<span class="%s">%s</span></div>' % (svg('i-search'), '' if filt else 't3', filt or 'Filter files')
    for i, (name, st, pm) in enumerate(files):
        h += ('<div class="fli%s"><span class="xm %s">%s</span><span class="nm">%s</span><span class="num">%s</span></div>'
              % (' on' if i == on else '', st.lower(), st, name, pm))
    return h + '</div>'


DIFF_LINES = [
    ('', 14, 'export function after(req) {'),
    ('del', 15, '  return "/home"'),
    ('add', 15, '  const next = req.query.next'),
    ('add', 16, '  return inside(next) ? next : "/"'),
    ('', 17, '}'),
]


def diff_block(hov=None, sel=(), comment=None, composer=None, lines=DIFF_LINES):
    h = '<div class="d2"><div class="hh2">@@ after(req)</div>'
    for kind, n, code in lines:
        h += ln(n, kind, code.replace('"', '&quot;'), hov=(hov == n), sel=(n in sel))
        if comment and comment[0] == n:
            h += comment[1]
        if composer and composer[0] == n:
            h += composer[1]
    return h + '</div>'
