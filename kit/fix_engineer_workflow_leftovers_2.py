#!/usr/bin/env python3
"""Engineer page: the + menu, the provider list and picker, the Library layout and the repo env set page follow the app (Code decides, frames decide look).

Leftovers of pass 63 (audit/pass-63-workflow-leftovers.md), ruled by the lead: code decides, frames follow. Read against the app (read only, origin/main 308c7afcc):
web/src/features/panels/{PanelHost.tsx,strip/tabs.ts,strip/launcher.tsx}, web/src/features/library/{LibraryPanel,Pages}.tsx + library.css, web/src/features/settings/providers/ProviderTable.tsx,
web/src/features/thread/composer/ModelPicker.tsx.

1. The + menu lists Linked threads after Tools (tabs.ts RIGHT_TABS: always, no condition). Added to workflow-launcher, panel-launcher-menu, panel-launcher-crew, explorer-non-git, device-launcher and
   device-launcher-disabled. The prose of those frames and of panel-tabs-narrow names it.
2. Crew views draws no chevron: crewViewsItem() is a disabled row with a Planned pill and no submenu. The chevron is removed in the six menus. panel-launcher-crew draws the submenu Crew views will open
   once built, so that frame is labelled Planned. In the two device menus the row carried a Beta pill; the code says Planned.
3. provider-picker and provider-picker-narrow: no Preview pill on DeepSeek V4 (ModelPicker draws a model's label and description and a check, nothing else). The Planned pill on the search field goes: the
   field is built ("Search models"). What the code does not draw are the state words under models and the Not verified and Unmanaged pills: each engine heading that carries them gets a Planned pill.
4. provider-list and provider-list-narrow: one Claude Code row. ProviderTable draws one row per registered engine; "Claude Code . Personal" and ". Work" exist only after a person adds instances.
5. The Library is one scroll (LibraryPanel .lib, library.css .lib-body): the list, and the chosen item's page beside it from 700 px of window (2fr / 3fr), below it in a narrower window. There is no back
   arrow and no drill-in; the list stays and the chosen row is marked. Sixteen frames drew the page as its own view with a back arrow (see PAGES). They now draw the list and the page side by side in a
   panel at the 720 snap; their dialogs are byte-identical. workflow-narrow (the window was 800 px, which the app draws side by side) is 690 px wide and draws the list with the page below it in one
   scroll. workflow-repo prose said the design kept a drill-in; it no longer does.
6. workflow-env-repo (new, Beta where the code builds it): a repo env set (EnvSetPage with a repo set): names with "Name only" (no mask: the repo file has names and no values), no Edit names or Delete,
   the source line with Read-only, one action Copy to Personal. Placed after workflow-env; table of contents link; the screen count in the page note goes up by one.
Idempotent: does nothing when workflow-env-repo exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

MENUS = ['workflow-launcher', 'panel-launcher-menu', 'panel-launcher-crew', 'explorer-non-git', 'device-launcher', 'device-launcher-disabled']
PAGES = ['workflow-detail', 'workflow-insert', 'workflow-run', 'workflow-run-error', 'workflow-run-result', 'shipped-workflow-run-confirm-source', 'shipped-workflow-run-confirm-env',
         'shipped-workflow-run-confirm-env-many', 'shipped-workflow-run-confirm-cancel', 'shipped-workflow-run-confirm-unreadable', 'workflow-prompt', 'workflow-env', 'workflow-env-apply',
         'workflow-edit', 'workflow-conflict', 'workflow-readonly']
CHANGED = MENUS + ['panel-tabs-narrow', 'provider-picker', 'provider-picker-narrow', 'provider-list', 'provider-list-narrow', 'workflow-repo', 'workflow-narrow'] + PAGES
NEW = 'workflow-env-repo'


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


if re.search(r'<section id="%s">' % NEW, out):
    assert 'Linked threads<span class="k"></span>' in sec(out, 'workflow-launcher').group(0) and 'Back to the Library' not in sec(out, 'workflow-detail').group(0)
    print('already applied: nothing to do')
    sys.exit(0)
assert 'Back to the Library' in sec(out, 'workflow-detail').group(0) and 'Linked threads' not in sec(out, 'workflow-launcher').group(0), 'partly applied'


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]


def p_of(t, fn):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    return t[:m.start(2)] + fn(m.group(2)) + t[m.end(2):]


def svg(i, cls='ic xs'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


# ================================================================ 1 and 2. the + menu
TOOLS = '<use href="#i-plug"/></svg>Tools<span class="k"></span></div>'
LINKED = '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-tree"/></svg>Linked threads<span class="k"></span></div>'
CHEV = '<span class="k" style="margin-left:6px">›</span>'
BETA_CREW = '<span class="st beta" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Beta</span>' + CHEV
PLAN_CREW = '<span class="st planned" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span>'


def menu_rows(t):
    t = once(t, TOOLS, TOOLS + LINKED)
    if BETA_CREW in t:
        return once(t, BETA_CREW, PLAN_CREW)
    return once(t, CHEV, '')


for sid in MENUS:
    edit(sid, menu_rows)

edit('workflow-launcher', lambda t: p_of(t, lambda p: once(
    p, 'Choosing it opens a Library tab;', 'Linked threads comes before them, after Tools. Choosing it opens a Library tab;')))
edit('panel-launcher-menu', lambda t: p_of(t, lambda p: once(
    once(p, 'Side chat, Tools, Review and comments, Library and Open file…; Crew views remains Planned and carries a small Planned pill.',
         'Side chat, Tools, Linked threads, Review and comments, Library and Open file… (Devices comes after Review and comments when the service offers them); Crew views is Planned: a disabled row with a small Planned pill and no arrow, because it opens nothing yet.'),
    'Crew views opens the submenu on the next frame.', 'The next frame draws the submenu that Crew views will open once it is built.')))
edit('panel-launcher-crew', lambda t: p_of(once(t, '<h2>Side panel: Crew views submenu</h2>', '<h2>Side panel: Crew views submenu<span class="sbb-label">Planned</span></h2>'), lambda p: (
    'Planned, not built: in the app Crew views is a disabled row in the + menu with a Planned pill and no submenu, because nothing reads a thread’s crew yet. ' + p)))
edit('explorer-non-git', lambda t: p_of(t, lambda p: once(
    p, 'The launcher lists Changes, Browser, Activity, Side chat, Tools, Review and comments, Library and Open file…; Crew views is Planned.',
    'The launcher lists Changes, Browser, Activity, Side chat, Tools, Linked threads, Review and comments, Library and Open file…; Crew views is Planned.')))
edit('panel-tabs-narrow', lambda t: p_of(t, lambda p: once(
    p, 'Changes, Browser, Activity, Side chat, Tools, Review and comments, Library and Open file…', 'Changes, Browser, Activity, Side chat, Tools, Linked threads, Review and comments, Library and Open file…')))
for sid in ('device-launcher', 'device-launcher-disabled'):
    edit(sid, lambda t: p_of(t, lambda p: p + ' The menu also lists Linked threads after Tools, and Crew views is Planned (a disabled row, no arrow), as in the app.'))

# ================================================================ 3. the model picker
PICK_SEARCH = '<span>Search models</span><span class="st planned" style="margin-left:6px">Planned</span></div>'
PICK_PREVIEW = '<span class="st beta">Preview</span>'
PL_H = '<span class="st planned" style="margin-left:8px;height:16px;padding:0 6px;font-size:10px;vertical-align:middle"><i class="sd"></i>Planned</span>'


def picker(t):
    t = once(t, PICK_SEARCH, '<span>Search models</span></div>')
    t = once(t, PICK_PREVIEW, '')
    for engine in ('Claude Code', 'Codex', 'OpenCode', 'Cursor', 'fx'):
        t = once(t, '<div class="mph">%s</div><div class="mpr' % engine, '<div class="mph">%s%s</div><div class="mpr' % (engine, PL_H))
    return t


edit('provider-picker', lambda t: p_of(picker(t), lambda p: (
    'The picker is the model picker: a search field, an engine chip row and the models grouped by engine. Search is built. The state words under each model (Ready, Signed out, Not verified, Unmanaged) and the Not verified and Unmanaged pills '
    'are Planned, shown in the same words as Settings, and each engine heading that carries them has a Planned pill; the code names an Unmanaged engine in its chip’s label only. A signed-out engine shows one state row in place of its models, as the code does. '
    'No model row carries a Preview pill: the app draws none. Which engines are listed is not confirmed in the code. The pickers are disabled while a turn runs, so this menu is drawn on an idle thread.')))
edit('provider-picker-narrow', lambda t: p_of(picker(t), lambda p: (
    'At 640 px the picker is 320 px wide: the state words sit under the name, and the Not verified and Unmanaged labels (Planned, like the state words) stay at the right edge of their row; the long note on the last row is cut off at the bottom of the scrolling list. '
    'No model row carries a Preview pill: the app draws none. The pickers are disabled while a turn runs, so this menu is drawn on an idle thread.')))

# ================================================================ 4. one Claude Code row in the provider list
ROW = r'<div class="tr" style="grid-template-columns:28px minmax\(0,1fr\) auto auto"><span><span class="pl" style="background:var\(--sel\);color:var\(--t1\)">C</span></span><span><b style="font-weight:400;color:var\(--t1\)">Claude Code · %s</b>.*?</div>(?=<div class="tr")'
CC_PERSONAL = re.compile(ROW % 'Personal', re.S)
CC_WORK = re.compile(ROW % 'Work', re.S)


def one_claude(t):
    assert len(CC_PERSONAL.findall(t)) == 1 and len(CC_WORK.findall(t)) == 1
    t = CC_WORK.sub('', t, count=1)
    t = CC_PERSONAL.sub(lambda m: m.group(0).replace('Claude Code · Personal', 'Claude Code'), t, count=1)
    assert 'Claude Code · ' not in t
    return t


edit('provider-list', lambda t: p_of(one_claude(t), lambda p: once(
    p, 'One list for the engines Orbyn runs. In use is the per-project switch from Settings › Providers: the instances switched on for this project; the other engines sit under their own state.',
    'One list for the engines Orbyn runs, one row per engine. A provider instance (a second Claude Code with its own account, drawn as “Claude Code · Name”) has a row only after a person adds one; none exists by default, so this list shows none. '
    'In use is the per-project switch from Settings › Providers: the engines switched on for this project; the other engines sit under their own state.')))
edit('provider-list-narrow', one_claude)

# ================================================================ 5. the Library: one scroll
NOTE_REPO = 'Read from <code>.orbyn/</code> in this project’s committed files · read-only, shared through Git'
NOTE_PERSONAL = 'Only on this computer · not in the repo'


def head(tab, repo_n, pers_n):
    h = ('<div class="pe-libbar" style="flex-wrap:wrap"><span class="pe-seg" role="tablist" aria-label="Library"><span class="%s" role="tab">From repo · %d</span><span class="%s" role="tab">Personal · %d</span></span>'
         '<span class="ghost sm" role="button" style="margin-left:auto">%sNew item</span></div>') % ('on' if tab == 'repo' else '', repo_n, 'on' if tab == 'personal' else '', pers_n, svg('i-plus'))
    h += '<div class="pe-libbar"><span class="pe-search">%s<span>Search the Library</span></span></div>' % svg('i-search')
    h += '<div class="pe-where"><span>%s</span></div>' % (NOTE_REPO if tab == 'repo' else NOTE_PERSONAL)
    return h


def grp(title, n):
    return '<div class="pe-grp"><span>%s · %d</span></div>' % (title, n)


WRAP = ' style="white-space:normal;overflow:visible;text-overflow:clip;overflow-wrap:anywhere"'


def row(name, line, on=False):
    # the app wraps a row's name and line (library.css .lib-name, .lib-line: overflow-wrap anywhere), so these rows do not cut them
    return '<div class="pe-it%s" role="button" tabindex="0" aria-label="%s"><span class="pe-tx"><span class="pe-nm"%s>%s</span><span class="pe-ds"%s>%s</span></span></div>' % (' on' if on else '', name, WRAP, name, WRAP, line)


WF_DESC = {'Test one package': 'Runs the tests for one package of the repo. The package is chosen when it runs.',
           'Test one folder': 'Runs the tests in one folder of the repo. The folder is chosen when it runs.'}


def repo_list(sel, sel_line=None):
    wf = [('Test one package', 'Runs the tests for one package · 1 parameter'), ('Start dev server', 'Starts the app on a port · 2 parameters'),
          ('Reset local database', 'Recreates the dev database · no parameters')]
    pr = [('Review a diff for open redirects', 'Asks the engine to check a change · 1 parameter'), ('Write release notes', 'Summarises changes since a tag · 1 parameter')]
    env = [('staging', '5 variables'), ('local', '3 variables')]
    line = lambda n, l: (sel_line if (n == sel and sel_line) else l)
    return (grp('Workflows', 3) + ''.join(row(n, line(n, l), n == sel) for n, l in wf) + grp('Prompts', 2) + ''.join(row(n, line(n, l), n == sel) for n, l in pr)
            + grp('Env sets', 2) + ''.join(row(n, line(n, l), n == sel) for n, l in env))


def personal_list(sel, wf=None):
    """wf is (name, line) of an extra Personal workflow that the page shows (a copy made earlier); the list then has four items."""
    wfs = ([wf] if wf else []) + [('Prune merged branches', 'Deletes merged local branches · no parameters')]
    n = 3 + (1 if wf else 0)
    return n, (grp('Workflows', len(wfs)) + ''.join(row(a, b, a == sel) for a, b in wfs) + grp('Prompts', 1) + row('Standup summary', 'Summarises yesterday’s commits · 1 parameter', sel == 'Standup summary')
               + grp('Env sets', 1) + row('work-laptop', '4 variables', sel == 'work-laptop'))


SPLIT_GRID = 'display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:12px;min-width:0;align-items:start'
DETAIL = 'min-width:0;display:flex;flex-direction:column;gap:8px'
SPLIT_NOTE = (' The list and the page share one scroll, as in the app: side by side from 700 px of window (the list on the left, the page on the right; drawn here with the panel maximised), '
              'one below the other in a narrower window. There is no back arrow: the list stays and the chosen row is marked.')
BACK = '<div class="phd2" style="padding-left:6px"><span class="icb" role="button" aria-label="Back to the Library" title="Back to the Library">%s</span><b>Library</b>' % svg('i-left', 'ic sm')


def to_split(t, tab, repo_n, pers_n, list_html, keep_thread=False):
    t = once(t, BACK, '<div class="phd2" style="padding-left:14px"><b>Library</b>')
    # the panel is maximised (Restore side panel): the thread column goes, so the list and the page have the room the 700 px rule needs
    if keep_thread:
        # workflow-run-result: the run's result is in the thread's terminal, so the thread stays and the panel is at 460 px, a width other frames use
        t = once(t, '<aside class="panel">', '<aside class="panel" style="width:460px">')
    else:
        a, b = t.index('<main class="emain">'), t.index('<aside class="panel">')
        assert t[a:b].startswith('<main class="emain"><div class="ecol">') and t[a:b].count('<aside') == 0
        t = t[:a] + '<main class="emain" style="grid-template-columns:minmax(0,1fr)"><aside class="panel" style="width:auto">' + t[b + len('<aside class="panel">'):]
        t = once(t, '<span class="icb" role="button" aria-label="Maximise panel"><svg class="ic sm" aria-hidden="true"><use href="#i-max"/></svg></span>',
                 '<span class="icb" role="button" aria-label="Restore side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-restore"/></svg></span>')
    i = t.index('<div class="pe-lib">')
    e = t.index('</div></div></aside>', i)
    page = t[i + len('<div class="pe-lib">'):e]
    body = '<div class="pe-lib" style="overflow:auto">' + head(tab, repo_n, pers_n) + '<div style="%s"><div style="min-width:0">%s</div><div style="%s">%s</div></div>' % (SPLIT_GRID, list_html, DETAIL, page)
    return t[:i] + body + t[e:]


def with_note(t):
    return p_of(t, lambda p: p + SPLIT_NOTE)


RESULT_NOTE = (' The list and the page share one scroll, as in the app: side by side from 700 px of window, one below the other in a narrower window. This frame keeps the thread and its terminal, where the result is, '
               'so the panel is drawn at 460 px, a width other frames use. There is no back arrow: the list stays and the chosen row is marked.')


def repo_page(sid, sel, line):
    edit(sid, lambda t: with_note(to_split(t, 'repo', 7, 3, repo_list(sel, line))))


def personal_page(sid, wf_name, label=None, keep_thread=False):
    line = '%s%s · 1 parameter' % (label + ' · ' if label else '', WF_DESC[wf_name])
    n, lst = personal_list(wf_name, (wf_name, line))
    edit(sid, lambda t: (with_note(to_split(t, 'personal', 7, n, lst, keep_thread)) if not keep_thread else p_of(to_split(t, 'personal', 7, n, lst, True), lambda p: p + RESULT_NOTE)))


repo_page('workflow-detail', 'Test one package', WF_DESC['Test one package'] + ' · 1 parameter')
repo_page('workflow-readonly', 'Test one package', WF_DESC['Test one package'] + ' · 1 parameter')
repo_page('workflow-prompt', 'Review a diff for open redirects', 'Asks the engine to check a change for places where the next address can leave the app. · 1 parameter')
for sid in ('workflow-insert', 'workflow-run', 'workflow-edit', 'workflow-conflict', 'shipped-workflow-run-confirm-env', 'shipped-workflow-run-confirm-cancel',
            'shipped-workflow-run-confirm-unreadable'):
    personal_page(sid, 'Test one package')
for sid in ('shipped-workflow-run-confirm-source', 'shipped-workflow-run-confirm-env-many'):
    personal_page(sid, 'Test one package', 'From repo')
personal_page('workflow-run-error', 'Test one folder')
personal_page('workflow-run-result', 'Test one package', keep_thread=True)
for sid in ('workflow-env', 'workflow-env-apply'):
    edit(sid, lambda t: with_note(to_split(t, 'personal', 7, 3, personal_list('work-laptop')[1])))

edit('workflow-repo', lambda t: p_of(t, lambda p: once(
    p, 'In the app the list and the page share one scroll; the design shows the page as its own view with a way back.',
    'In the app the list and the page share one scroll: choosing a row shows its page beside the list from 700 px of window and below it in a narrower one (the frames that follow draw both).')))


def narrow(t):
    t = once(t, 'class="app uni has-side collapsed" style="width:800px;height:860px"', 'class="app uni has-side collapsed" style="width:690px;height:860px"')
    i = t.index('<div class="pe-lib">')
    e = t.index('</div></div></aside>', i)
    prune = ('<div class="pe-h3">Prune merged branches</div><div class="pe-sub">Deletes the local branches that are already merged into main.</div>'
             '<div class="pe-fld"><span>Command</span><div class="pe-box"><span class="pe-c">git</span> branch <span class="pe-op">--merged</span> main</div></div>'
             '<div class="pe-fld"><span>Parameters</span><div class="pe-sub" style="font-size:12px;color:var(--t3)">No parameters.</div></div>'
             '<div class="pe-sub" style="font-size:12px;color:var(--t3)">Only on this computer. Not in the repository.</div>'
             '<div class="pe-btns"><span class="btn">Run…</span><span class="ghost">Insert into the terminal line</span><span class="ghost">Insert into the composer</span><span class="ghost">%sCopy the command</span>'
             '<span class="ghost">%sEdit</span><span class="ghost">%sDelete</span></div>') % (svg('i-copy'), svg('i-edit'), svg('i-trash'))
    n, lst = personal_list('Prune merged branches')
    body = '<div class="pe-lib" style="overflow:auto">' + head('personal', 7, n) + lst + '<div style="border-top:1px solid var(--line);padding-top:10px;%s">%s</div>' % (DETAIL, prune)
    return t[:i] + body + t[e:]


edit('workflow-narrow', lambda t: p_of(narrow(t), lambda p: (
    'Below 700 px of window the Library has one scroll: the tabs, the search and the list, and under the list the page of the chosen row, set off by a rule. This window is 690 px wide, just under the 700 px rule (an 800 px window is side by side, as in the frames above). '
    'A row has no button in any width: the main action of an item is on its page. The note under the search is the same text at every width.')))

# ================================================================ 6. a repo env set (new frame)
VARS = ['DATABASE_URL', 'STAGING_API_URL', 'AWS_PROFILE', 'SENTRY_DSN', 'NPM_TOKEN']
NOTE = 'style="font-size:12px;color:var(--t3)"'
CODE = 'style="font:11.5px var(--mono);color:var(--t2)"'
SRC_REPO = '<div class="pe-sub" %s>From this repository’s <code %s>.orbyn/</code> <span class="st" style="height:20px">Read-only</span> Orbyn reads it and never writes it.</div>' % (NOTE, CODE)


def env_repo_page():
    rows = ''.join('<div class="pe-tr" style="display:flex;flex-wrap:wrap;gap:6px 10px"><span class="mono">%s</span><span class="t3" style="font-size:12px">Name only</span></div>' % v for v in VARS)
    return ('<div class="pe-h3">staging</div><div class="pe-sub">Variables the team sets for the shared staging environment.</div>'
            '<div class="pe-fld"><span>Variables · 5</span><div class="pe-tbl">' + rows + '</div></div>'
            '<div class="pe-sub" %s>Secrets are never in the repository or shown again. A workflow that lists this set gets them when it runs, and they are hidden in its output.</div>' % NOTE
            + SRC_REPO + '<div class="pe-btns"><span class="btn">Copy to Personal</span></div>')


def new_env_repo(base):
    t = base.replace('<section id="workflow-env">', '<section id="%s">' % NEW, 1)
    t = re.sub(r'<h2>.*?</h2>', '<h2>Library: a repo env set<span class="sbb-label">Beta</span></h2>', t, count=1, flags=re.S)
    i = t.index('<div class="pe-lib" style="overflow:auto">')
    e = t.index('</div></div></aside>', i)
    body = '<div class="pe-lib" style="overflow:auto">' + head('repo', 7, 3) + '<div style="%s"><div style="min-width:0">%s</div><div style="%s">%s</div></div>' % (SPLIT_GRID, repo_list('staging'), DETAIL, env_repo_page())
    t = t[:i] + body + t[e:]
    t = p_of(t, lambda p: (
        'Beta: the app builds this page. A repo env set’s page lists each variable by name with “Name only”: the file in <code>.orbyn/</code> holds names and no values, so there is no mask and no Add value, Replace value or Remove value here. '
        'The set is read-only: there is no Edit names and no Delete, and the source line says Orbyn reads it and never writes it. Its one action is Copy to Personal, which makes a set on this computer whose values can then be added one at a time (see the set before this one). '
        'A workflow that lists a set gets its values when it runs, and they are hidden in the output.' + SPLIT_NOTE))
    assert t.count('<div') == t.count('</div>')
    return t


m = sec(out, 'workflow-env')
out = out[:m.end()] + new_env_repo(m.group(0)) + out[m.end():]
out = once(out, '<a href="#workflow-env">Library: an env set</a>', '<a href="#workflow-env">Library: an env set</a><a href="#workflow-env-repo">Library: a repo env set</a>')
n_screens = int(re.search(r'(\d+) screens, each drawn', out).group(1))
out = once(out, '%d screens, each drawn' % n_screens, '%d screens, each drawn' % (n_screens + 1))

# ================================================================ write
assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', src)) + 1
for sid in CHANGED + [NEW]:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
for sid in MENUS:
    s = sec(out, sid).group(0)
    assert s.count('Linked threads<span class="k"></span>') == 1 and '>›<' not in s, sid
for sid in PAGES:
    assert 'Back to the Library' not in sec(out, sid).group(0), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place, 1 new' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place, 1 new' % len(CHANGED))
