"""Engineer Designs: where a thread's tools and connectors are shown (request from Orbyn Engineering 2, 2026-11-08).
Thread details card gets a Tools row that opens a Tools tab in the side panel (thread-tools, thread-tools-codex,
thread-tools-empty, thread-tools-loading, thread-tools-problem). Settings gets a Tools and connectors page
(s-tools-claude, s-tools-codex, s-tools-error). Status is read-only: no per-tool switches.
Idempotent: does nothing if thread-tools exists. Run from the repo root."""
import re, sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="thread-tools"' in s:
    sys.exit(0)

CSS = """
.tgtools{display:flex;flex-direction:column;padding:2px 6px 10px}
.tgtools .tgeng,.tgset .tgeng{display:flex;align-items:center;gap:8px;padding:6px 8px 2px;font-size:12px;color:var(--t3)}
.tgtools .tgeng .icb{margin-left:auto}
.tgh{display:flex;align-items:center;gap:6px;height:28px;padding:0 8px;font-size:12px;color:var(--t2);margin-top:2px}
.tgh .ic{color:var(--t3)}
.tgh .tgcnt{color:var(--t3)}
.tgh .tglk{margin-left:auto;color:var(--t2);text-decoration:underline;text-underline-offset:2px}
.tgr{display:flex;align-items:flex-start;gap:10px;padding:4px 8px;border-radius:8px;min-height:34px}
.tgr>.ic{margin-top:2px;color:var(--t3);flex:none}
.tgr .tgn{display:flex;flex-direction:column;min-width:0;flex:1;gap:1px}
.tgr .tgn b{font-weight:500;color:var(--t1);font-size:12.5px}
.tgr .tgn small{color:var(--t3);font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tgr .tgn small.tgwhy{color:var(--t2);white-space:normal}
.tgr .tgn small.tgsrc{font-family:var(--mono);font-size:11px}
.tgr .tgs{flex:none;display:flex;flex-direction:column;align-items:flex-end;gap:5px;font-size:12px;color:var(--t3)}
.tgr .tgs .tgrd{display:inline-flex;align-items:center;gap:4px}
.tgr .tgs .tgamb{color:var(--amber-text)}
.tgr .tgs .tgbad{color:var(--red)}
.tgr .tgs .spin{margin-right:4px}
.tgr.bad-row{background:var(--red-bg)}
.tgr.amb-row{background:var(--amber-bg)}
.tgnote{padding:6px 8px;font-size:11.5px;color:var(--t3)}
.tgf{padding:8px 8px 0;font-size:12px;color:var(--t2);text-decoration:underline;text-underline-offset:2px}
.tgset{display:flex;flex-direction:column}
.tgset .tgr{border-top:1px solid var(--line);border-radius:0;padding:6px 4px}
.tgsrc{font-family:var(--mono);font-size:11px}
.tgset .tgh{margin-top:12px;padding:0 4px}
.tgsk{display:block;height:11px;border-radius:6px;background:var(--raise)}
"""
i = s.index('</style>')
s = s[:i] + CSS + s[i:]

def sec(sid):
    a = s.index('<section id="%s"' % sid)
    return s[a:s.index('</section>', a) + len('</section>')]

def balanced_end(t, start):
    """index just after the </div> that closes the <div> opening at start."""
    d = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        d += 1 if m.group(0) != '</div>' else -1
        if d == 0:
            return start + m.end()
    raise ValueError

def ic(n, c='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (c, n)

# ---------- rows ----------
def status(kind, mode, reason_action=None):
    if kind == 'ready':
        return '<span class="tgrd">%s Ready</span>' % ic('check')
    if kind == 'starting':
        return '<span class="tgrd"><i class="spin" aria-label="Starting"></i>Starting…</span>'
    if kind == 'signin':
        return '<span class="tgamb">Needs sign-in</span><span class="ghost sm" role="button">Sign in</span>'
    if kind == 'failed':
        act = 'Details' if mode == 'thread' else 'Fix'
        return '<span class="tgbad">Failed</span><span class="ghost sm" role="button">%s</span>' % act
    raise ValueError(kind)

def row(name, desc, kind, icon='plug', why=None, src=None, mode='thread'):
    cls = 'tgr' + (' bad-row' if (kind == 'failed' and mode == 'thread') else '') + (' amb-row' if (kind == 'signin' and mode == 'thread') else '')
    extra = ''
    if src and mode == 'settings':
        desc = desc + ' · <span class="tgsrc">%s</span>' % src
        src = None
    if why:
        extra += '<small class="tgwhy">%s</small>' % why
    if src:
        extra += '<small class="tgsrc">%s</small>' % src
    return ('<div class="%s">%s<span class="tgn"><b>%s</b><small>%s</small>%s</span><span class="tgs">%s</span></div>'
            % (cls, ic(icon), name, desc, extra, status(kind, mode)))

def head(label, n, open_=True, link=None):
    return ('<div class="tgh" role="button" tabindex="0" aria-expanded="%s">%s<span>%s</span><span class="tgcnt">%s</span>%s</div>'
            % ('true' if open_ else 'false', ic('down' if open_ else 'right'), label, n,
               ('<span class="tglk" role="button">%s</span>' % link) if link else ''))

def gskel(label):
    return ('<div class="tgh">%s<span>%s</span></div>' % (ic('down'), label)
            + '<div class="tgr"><span class="tgsk" style="width:14px;height:14px"></span><span class="tgn"><span class="tgsk" style="width:110px"></span><span class="tgsk" style="width:210px"></span></span></div>')

# ---------- shared shell: clone a thread-details frame ----------
base = sec('thread-details-automations')
base_inner = re.sub(r'^<section id="[^"]*">', '<section id="@ID@">', base)
a0 = base_inner.index('<aside class="panel">')
a1 = base_inner.index('</aside>', a0) + len('</aside>')
PRE, POST = base_inner[:a0], base_inner[a1:]
tabs_src = base_inner[base_inner.index('<div class="ptabs btabs">'):base_inner.index('<div class="pbody">')]
tabs_src = tabs_src.replace('<span class="ptab on">', '<span class="ptab">', 1)
tools_tab = ('<span class="ptab on">%s<span class="ptl">Tools</span><span class="ptx" aria-label="Close Tools">%s</span></span>' % (ic('plug'), ic('x')))
tabs_src = re.sub(r'<span class="ptab"><svg class="ic sm" aria-hidden="true"><use href="#i-side"/></svg>.*?</span></span>', '', tabs_src, count=1, flags=re.S)
TABS = tabs_src.replace('<span class="padd"', tools_tab + '<span class="padd"', 1)
assert 'Close Tools' in TABS

def card(value, small, small_cls=''):
    return ('<div class="dwrap"><div class="dcard" role="group" aria-label="Thread details"><div class="dh" role="button" tabindex="0" aria-expanded="true">Details%s</div>'
            '<div class="drow" role="button" tabindex="0" aria-label="Branch">%s<span class="dl">Branch</span><span class="dv"><span class="row1"><span class="mono" style="font-size:11.5px">fix/login</span></span><small>~/orbyn-engineering</small></span></div>'
            '<div class="drow" role="button" tabindex="0" aria-label="Automations">%s<span class="dl">Automations</span><span class="dv"><span class="row1"><span class="t2">2 tasks</span></span><small>Next run 18:00</small></span>%s</div>'
            '<div class="drow" role="button" tabindex="0" aria-label="Tools">%s<span class="dl">Tools</span><span class="dv"><span class="row1">%s</span><small%s>%s</small></span>%s</div>'
            '<div class="drow act" role="button" tabindex="0" aria-label="Open in editor">%s<span class="dl">Open in editor</span><span class="dv"><span class="row1">⌘O</span></span></div></div></div>'
            % (ic('down'), ic('branch'), ic('clock'), ic('down'), ic('plug'), value, small_cls, small, ic('right'), ic('edit')))

def panel(body, d_value, d_small, d_cls=''):
    return '<aside class="panel">' + card(d_value, d_small, d_cls) + TABS + '<div class="pbody">' + body + '</div></aside>'

def frame(fid, title, text, pnl):
    t = PRE.replace('@ID@', fid)
    t = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>%s</h2><p>%s</p>' % (title, text), t, count=1, flags=re.S)
    return t + pnl + POST

ENG_C = '<div class="tgeng"><span class="pl" style="background:var(--sel);color:var(--t1)">C</span>Claude Code · reported when this run started<span class="icb" role="button" aria-label="Tools and connectors settings">%s</span></div>' % ic('gear')
ENG_X = ('<div class="tgeng"><span class="pl" style="background:var(--sel);color:var(--t1)">X</span>Codex · checked 14:02<span class="icb" role="button" aria-label="Check again">%s</span><span class="icb" role="button" aria-label="Tools and connectors settings" style="margin-left:0">%s</span></div>' % (ic('refresh'), ic('gear')))
FOOT = '<div class="tgf" role="button" tabindex="0">Tools and connectors settings</div>'

def orbyn_rows():
    return ''

# --- Claude Code, all ready
body_ok = ('<div class="tgtools">' + ENG_C
           + head('Built-in', 11, False)
           + head('Orbyn', 5, False)
           + head('Your MCP servers', 2)
           + row('github', '26 tools · repos, issues and pull requests', 'ready')
           + row('postgres-dev', '9 tools · read-only queries on the dev database', 'ready')
           + head('Connectors', 2)
           + row('Vercel', 'Deployments and logs', 'ready', 'link')
           + row('Google Drive', 'Search and read your Drive files', 'ready', 'link')
           + head('Plugins', 1)
           + row('orbyn-skills', '3 commands · 2 agents', 'ready', 'app')
           + head('Skills', 39, False, 'Open Skills')
           + '</div>')
NOTE_RULE = ('The row shows how many Orbyn tools, MCP servers, connectors and plugins are ready, and puts anything that is not ready on the second line, in red if something failed and amber if it only needs a sign-in. '
             'Built-in tools and skills are always there, so they are listed but not counted. The chevron on the right means the row opens the Tools tab in the side panel.')
f1 = frame('thread-tools', 'Thread details card, Tools row and the Tools tab (Claude Code)',
           'A Tools row in the thread details card answers “what does this thread actually have?”. Clicking it opens a Tools tab in the side panel, grouped by source: Built-in, Orbyn, Your MCP servers, Connectors, Plugins and Skills. '
           'Each row has the name, one line of description and a status in words: Ready, Starting…, Needs sign-in (with a Sign in button) or Failed (with the reason and Details). Groups collapse; Skills shows its count and Open Skills. '
           + NOTE_RULE + ' Claude Code reports its list when a run starts, so the tab says so. The gear button in the tab’s header opens Settings › Tools and connectors. Status is read-only: there are no per-tool switches, because the engine decides what is enabled and a switch here would promise control Orbyn cannot enforce.',
           panel(body_ok, '<span class="t2">10 ready</span>', 'Claude Code'))

# --- Claude Code with problems
body_bad = ('<div class="tgtools">' + ENG_C
            + head('Built-in', 11, False)
            + head('Orbyn', 5, False)
            + head('Your MCP servers', 2)
            + row('github', '26 tools · repos, issues and pull requests', 'ready')
            + row('postgres-dev', 'Read-only queries on the dev database', 'failed', why='Couldn’t start. Command not found.')
            + head('Connectors', 2)
            + row('Vercel', 'Deployments and logs', 'ready', 'link')
            + row('Google Drive', 'Search and read your Drive files', 'signin', 'link')
            + head('Plugins', 1, False)
            + head('Skills', 39, False, 'Open Skills')
            + '</div>')
f2 = frame('thread-tools-problem', 'Thread details card, Tools with something not ready',
           'When a server failed or a connector needs a sign-in, the card’s Tools row says so on its second line (red if anything failed, otherwise amber), and the Tools tab puts a tinted row on exactly those entries. '
           'Needs sign-in offers Sign in, which opens the provider’s own page. Failed gives a short reason in plain words and Details, which opens the full message and the command that failed. Nothing here can be switched on or off, and nothing retries by itself while the person watches: Check again lives in Settings.',
           panel(body_bad, '<span class="t2">8 ready</span>', '1 needs sign-in · 1 failed', ' style="color:var(--red)"'))

# --- Codex (data-gated: no built-in tools reported, one app starting)
body_x = ('<div class="tgtools">' + ENG_X
          + head('Orbyn', 5, False)
          + head('Your MCP servers', 1)
          + row('filesystem', '14 tools · read files in the project', 'ready')
          + head('Connectors', 3)
          + row('GitHub', 'Repositories, issues and pull requests', 'ready', 'link')
          + row('Gmail', 'Search and read mail', 'signin', 'link')
          + row('Google Calendar', 'Read your calendar', 'starting', 'link')
          + head('Plugins', 1)
          + row('orbyn-skills', '3 commands', 'ready', 'app')
          + head('Skills', 39, False, 'Open Skills')
          + '<div class="tgnote">Codex doesn’t report its built-in tools.</div>'
          + '</div>')
f3 = frame('thread-tools-codex', 'Thread details card, Tools tab (Codex)',
           'Same tab for a Codex thread, built only from what Codex reports: its MCP server status, its apps (shown as Connectors) and its plugins. Codex does not report built-in tools, so that group is left out and a quiet line under the list says so; the same rule applies to any group an engine does not report, and the note names the group. '
           'Codex is read when the tab opens and again on the refresh button, so the header says when it was checked. A Starting… row counts as neither ready nor a problem, so the card reads “5 ready · 1 starting”.',
           panel(body_x, '<span class="t2">5 ready</span>', '1 needs sign-in · 1 starting'))

# --- empty
body_e = ('<div class="tgtools"><div class="empty" style="padding:28px 12px;align-items:flex-start;justify-content:flex-start;gap:8px">'
          '<h4 style="font-size:15px">No tools reported yet</h4>'
          '<p>Claude Code reports its tools when a run starts. Send a message and they appear here.</p></div>'
          + head('Skills', 39, False, 'Open Skills') + '</div>')
f4 = frame('thread-tools-empty', 'Thread details card, Tools before the first run',
           'Before the engine has reported anything there is nothing to list, so the row says “Not reported yet” in plain grey and the tab says why and when it fills in. Orbyn’s own skills library is still shown, because Orbyn knows that without asking the engine. '
           'The same state shows for an engine that cannot report tools at all, with the line “{Engine} doesn’t report its tools.” in place of the second sentence.',
           panel(body_e, '<span class="t3">Not reported yet</span>', 'Claude Code'))

# --- loading
body_l = ('<div class="tgtools">' + ENG_C + gskel('Your MCP servers') + gskel('Connectors') + gskel('Plugins') + '</div>')
f5 = frame('thread-tools-loading', 'Thread details card, Tools loading',
           'Group names stay and the rows fill in. The skeleton appears only if the answer takes longer than 400 ms, so a quick answer never flashes it. The card’s row shows a grey bar in place of the count while it waits. If the engine does not answer, the tab shows “Couldn’t read the tools. Try again.” with a Try again button, and the card row reads “Not reported yet”.',
           panel(body_l, '<span class="tgsk" style="width:54px;height:10px"></span>', 'Claude Code'))

# ---------- Settings ----------
# nav entry in every Settings frame
s = re.sub(r'(<div class="nav(?: on)?" style="height:28px">Providers</div>)',
           r'\1<div class="nav" style="height:28px">Tools and connectors</div>', s)

prov = sec('s-providers')
r0 = prov.index('<div class="r"><div class="ph">')
r1 = balanced_end(prov, r0)
PPRE, PPOST = prov[:r0], prov[r1:]
PPRE = re.sub(r'^<section id="s-providers">', '<section id="@ID@">', PPRE)
PPRE = PPRE.replace('<div class="nav on" style="height:28px">Providers</div>', '<div class="nav" style="height:28px">Providers</div>')
PPRE = PPRE.replace('<div class="nav" style="height:28px">Tools and connectors</div>', '<div class="nav on" style="height:28px">Tools and connectors</div>')
assert 'nav on" style="height:28px">Tools and connectors' in PPRE
_s0 = prov.index('<div class="scopebar"')
SCOPE = prov[_s0:balanced_end(prov, _s0)]

def sframe(fid, title, text, tab, inner, checked):
    t = PPRE.replace('@ID@', fid)
    t = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>%s</h2><p>%s</p>' % (title, text), t, count=1, flags=re.S)
    tabs = ('<div class="tabs2" style="padding:0 0 8px;align-items:center"><span class="tab2%s">Claude Code</span><span class="tab2%s">Codex</span><span style="margin-left:auto;display:flex;align-items:center;gap:10px"><span class="t3" style="font-size:12px">%s</span><span class="ghost sm">%s Check again</span></span></div>'
            % (' on' if tab == 'c' else '', ' on' if tab == 'x' else '', checked, ic('refresh')))
    r = ('<div class="r"><div class="ph"><h3 style="font-size:18px">Tools and connectors</h3></div><div class="pad" style="gap:0px">'
         + SCOPE + tabs + inner + '</div></div>')
    return t + r + PPOST

CHECK = ('<div style="display:flex;align-items:center;gap:10px;padding-top:12px"><span class="ghost">%s Check again</span><span class="t3" style="font-size:12px">%s</span></div>' % (ic('refresh'), '%s'))
RO = '<div class="tgnote" style="padding:10px 4px 0">Orbyn shows what the engine reports and changes nothing. To turn a tool on or off, use the engine’s own settings.</div>'

set_c = ('<div class="tgset">' + '<div class="tgeng" style="padding-left:4px">Read from Claude Code when each run starts; projects can differ. Orbyn shows what the engine reports and changes nothing: to turn a tool on or off, use the engine’s own settings.</div>'
         + head('Built-in', 11, False) + head('Orbyn', 5, False)
         + head('Your MCP servers', 2)
         + row('github', '26 tools', 'ready', src='.mcp.json', mode='settings')
         + row('postgres-dev', 'Read-only queries on the dev database', 'failed', why='Couldn’t start. Command not found: pg-mcp.', src='.mcp.json', mode='settings')
         + head('Connectors', 2)
         + row('Vercel', 'Deployments and logs', 'ready', 'link', src='claude.ai connector', mode='settings')
         + row('Google Drive', 'Search and read your Drive files', 'signin', 'link', src='claude.ai connector', mode='settings')
         + head('Plugins', 1)
         + row('orbyn-skills', '3 commands · 2 agents', 'ready', 'app', src='user plugin', mode='settings')
         + head('Skills', 39, False, 'Open Skills')
         + '</div>')
g1 = sframe('s-tools-claude', 'Settings · Tools and connectors (Claude Code)',
            'What each engine has available in the chosen project, grouped like the thread’s Tools tab. Sign in opens the provider’s own page; Fix opens the file where the entry is defined (here .mcp.json). Check again re-reads the engine and shows when it last did. '
            'This page is read-only on purpose: there are no on/off switches per tool, because the engine decides what is enabled and a switch would promise control Orbyn cannot enforce. A group appears only if the engine reported it.',
            'c', set_c, 'Last checked 14:02')

set_x = ('<div class="tgset">' + '<div class="tgeng" style="padding-left:4px">Read from Codex when this page opens. Orbyn shows what Codex reports and changes nothing: to turn a tool on or off, use Codex’s own settings.</div>'
         + head('Orbyn', 5, False)
         + head('Your MCP servers', 1)
         + row('filesystem', '14 tools', 'ready', src='~/.codex/config.toml', mode='settings')
         + head('Connectors', 3)
         + row('GitHub', 'Repositories, issues and pull requests', 'ready', 'link', src='Codex app', mode='settings')
         + row('Gmail', 'Search and read mail', 'signin', 'link', src='Codex app', mode='settings')
         + row('Google Calendar', 'Read your calendar', 'starting', 'link', src='Codex app', mode='settings')
         + head('Plugins', 1)
         + row('orbyn-skills', '3 commands', 'ready', 'app', src='user plugin', mode='settings')
         + head('Skills', 39, False, 'Open Skills')
         + '<div class="tgnote" style="padding-left:4px">Codex doesn’t report its built-in tools.</div></div>')
g2 = sframe('s-tools-codex', 'Settings · Tools and connectors (Codex)',
            'The Codex tab lists only what Codex reports: MCP servers, apps (shown as Connectors) and plugins. Codex apps sign in through Codex, so Sign in opens that page. A group Codex does not report is left out with one quiet line naming it.',
            'x', set_x, 'Last checked 14:02')

set_e = ('<div class="tgset">'
         '<div class="tgr bad-row" style="border-radius:10px;border-top:0;margin-top:6px">%s<span class="tgn"><b>Couldn’t check Codex tools</b><small class="tgwhy">Codex didn’t answer. The list below is from 13:40.</small></span><span class="tgs"><span class="ghost sm" role="button">Retry</span></span></div>'
        % ic('alert')
         + '<div style="opacity:.6">'
         + head('Your MCP servers', 1) + row('filesystem', '14 tools', 'ready', src='~/.codex/config.toml', mode='settings')
         + head('Connectors', 3)
         + row('GitHub', 'Repositories, issues and pull requests', 'ready', 'link', src='Codex app', mode='settings')
         + row('Gmail', 'Search and read mail', 'ready', 'link', src='Codex app', mode='settings')
         + row('Google Calendar', 'Read your calendar', 'ready', 'link', src='Codex app', mode='settings')
         + '</div></div>')
g3 = sframe('s-tools-error', 'Settings · Tools and connectors, couldn’t check',
            'When an engine does not answer the check, the shared compact error row says which engine and keeps the last list, dimmed, with the time it is from, so nothing the person knew disappears. Retry runs the check again. Statuses in the dimmed list may be out of date and are not clickable until the check succeeds.',
            'x', set_e, 'Last checked 13:40')

# ---------- insert after the matching base sections ----------
def after(sid, new):
    global s
    a = s.index('<section id="%s"' % sid)
    b = s.index('</section>', a) + len('</section>')
    s = s[:b] + new + s[b:]

after('thread-details-automations', f1 + f2 + f3 + f4 + f5)
after('s-providers', g1 + g2 + g3)

# nav links
def nav_after(href, label_html):
    global s
    m = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(href), s)
    s = s[:m.end()] + label_html + s[m.end():]

nav_after('thread-details-automations',
          '<a href="#thread-tools">Thread details, Tools tab (Claude Code)</a>'
          '<a href="#thread-tools-problem">Thread details, Tools with something not ready</a>'
          '<a href="#thread-tools-codex">Thread details, Tools tab (Codex)</a>'
          '<a href="#thread-tools-empty">Thread details, Tools before the first run</a>'
          '<a href="#thread-tools-loading">Thread details, Tools loading</a>')
nav_after('s-providers',
          '<a href="#s-tools-claude">Settings · Tools and connectors (Claude Code)</a>'
          '<a href="#s-tools-codex">Settings · Tools and connectors (Codex)</a>'
          '<a href="#s-tools-error">Settings · Tools and connectors, couldn’t check</a>')
m = re.search(r'(\d+) screens', s)
s = s[:m.start()] + '%d screens' % (int(m.group(1)) + 8) + s[m.end():]
open(P, 'w').write(s)
