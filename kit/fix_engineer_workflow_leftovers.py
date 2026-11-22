#!/usr/bin/env python3
"""Engineer page: the Library list, prompt, env set, edit form and launcher frames, and the OpenCode row, follow the app (Code decides, frames decide look).

Leftovers of pass 61 (audit/pass-61-library-updateall.md). Read against the app (read only): web/src/features/library/{LibraryPanel,Pages,ItemForm,ValueForm,UseDialog}.tsx,
model.ts, library.css, web/src/features/panels/{PanelHost.tsx,strip/tabs.ts,strip/launcher.tsx}, web/src/features/settings/providers/ProviderTable.tsx.

1. The list (workflow-repo, workflow-personal, workflow-many, and workflow-empty-repo, workflow-empty-personal, workflow-narrow, which draw the same list). The app's row (LibraryPanel `row`) is a name and
   one line, with no icon and no button: a workflow is "<description or No description> · N parameters", an env set "N variables" (plus " · Planned"), and a Personal row starts with its source label
   (Imported, From repo, Shared) when it did not start here. There is no Run, Insert or Apply on a row; every action is on the item's page. Above the list: the tabs "From repo · N" and "Personal · N" with a
   "New item" button, the search field, the count line "N of M items match “q”" with Clear search (below the search, not inside it), and the note ("Read from .orbyn/ in this project’s committed files ·
   read-only, shared through Git", or "Only on this computer · not in the repo"). Env set rows no longer count secrets (a repo set lists names only; a Personal set has values or not).
2. workflow-prompt: a repo prompt page (PromptPage): description, Prompt, Parameters (Name, Type, Default, Required), the hint "A prompt is text...", the source line, and one action, Copy to Personal. No
   file path, no "Changed since the last commit" (planned, not built), no Insert and no More menu on a repo prompt.
3. workflow-env, workflow-env-apply: an env set page (EnvSetPage) of a Personal set: a name, a description, "Variables · N", each variable with its name and either the fixed mask or "No value on this computer"
   and the buttons Replace value, Remove value or Add value, a note that secrets are never in the repository, the source line, and the actions Edit names and Delete. The page has no Plain/Secret kinds, no values
   shown, no Reveal here, no Apply to a terminal and no Copy to Personal on a Personal set (a repo set shows each name with "Name only" and has Copy to Personal). Applying a set to a shell is listed as Planned in
   LibraryPanel.tsx, so workflow-env-apply is kept with a Planned label and a Planned pill on its button; its dialog follows what that plan says without plain or secret kinds.
4. workflow-edit, workflow-edit-error, workflow-conflict: the form is a dialog (ItemForm), not a page. Editing an existing item has no Kind; a new item has it. Fields: Name, Description (hint Optional.), Command
   or Prompt (hint Write a parameter as {{name}}.), Parameters (one row per parameter: name, label, type, choices, default, Required and Remove parameter N, then Add parameter), Environment sets (up to 4) for a workflow
   when Personal has sets, the line "Saved to Personal, only on this computer. Orbyn writes nothing into your repository.", and the footer Cancel and Save (Save mine after a conflict). The conflict banner has
   Reload only: Compare is Planned in the code. Save mine opens one more confirm, "Replace the saved version?". The conflict is "another window saved the item", not a file on disk, so workflow-conflict is retitled.
5. workflow-launcher: the + menu lists Library only when the service reports a library, after Review and comments (and Devices when offered) and before the Planned Crew views.
6. provider-list, provider-list-narrow: the OpenCode row has no Preview pill (ProviderTable draws Ready, Update, Signed out, Not verified, Unmanaged and Limited support; no Preview).
Idempotent: does nothing when workflow-edit already has "Remove parameter 1". `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

CHANGED = ['workflow-launcher', 'workflow-repo', 'workflow-personal', 'workflow-empty-repo', 'workflow-empty-personal', 'workflow-many', 'workflow-narrow', 'workflow-prompt', 'workflow-env',
           'workflow-env-apply', 'workflow-edit', 'workflow-edit-error', 'workflow-conflict', 'provider-list', 'provider-list-narrow']


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


if 'Remove parameter 1' in sec(out, 'workflow-edit').group(0):
    assert 'Remove parameter 1' in sec(out, 'workflow-conflict').group(0) and 'class="pe-ico"' not in sec(out, 'workflow-repo').group(0)
    print('already applied: nothing to do')
    sys.exit(0)
assert 'class="pe-ico"' in sec(out, 'workflow-repo').group(0), 'partly applied'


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


TAIL = '</main></div></div></div></section>'
PL_END = '</div></div></aside>'


def swap_lib(t, new, extra=''):
    """Replace everything from the Library body to the end of the section: the body, the panel's closing tags, an optional scrim, then the frame's closing tags."""
    assert t.endswith(TAIL) and t.count('<div class="pe-lib">') == 1
    i = t.index('<div class="pe-lib">')
    assert t[:i].count('<div class="scrim">') == 0 and t[i:].count('</aside>') == 1
    return t[:i] + new + PL_END + extra + TAIL


NOTE = 'style="font-size:12px;color:var(--t3)"'
CODE = 'style="font:11.5px var(--mono);color:var(--t2)"'
PILL = lambda text: '<span class="st" style="height:20px">%s</span>' % text
PLANNED = '<span class="st planned" style="height:20px"><i class="sd"></i>Planned</span>'
SRC_PERSONAL = '<div class="pe-sub" %s>Only on this computer. Not in the repository.</div>' % NOTE
SRC_REPO = '<div class="pe-sub" %s>From this repository’s <code %s>.orbyn/</code> %s Orbyn reads it and never writes it.</div>' % (NOTE, CODE, PILL('Read-only'))
BTN_COPY = '<div class="pe-btns"><span class="btn">Copy to Personal</span></div>'

# ================================================================ 1. the list
NOTE_REPO = 'Read from <code>.orbyn/</code> in this project’s committed files · read-only, shared through Git'
NOTE_PERSONAL = 'Only on this computer · not in the repo'


def head(tab, repo_n, pers_n, query=None, shown=None, total=None, note=True):
    h = ('<div class="pe-libbar" style="flex-wrap:wrap"><span class="pe-seg" role="tablist" aria-label="Library"><span class="%s" role="tab">From repo · %d</span><span class="%s" role="tab">Personal · %d</span></span>'
         '<span class="ghost sm" role="button" style="margin-left:auto">%sNew item</span></div>') % ('on' if tab == 'repo' else '', repo_n, 'on' if tab == 'personal' else '', pers_n, svg('i-plus'))
    if query is None:
        h += '<div class="pe-libbar"><span class="pe-search">%s<span>Search the Library</span></span></div>' % svg('i-search')
    else:
        h += '<div class="pe-libbar"><span class="pe-search on">%s<span>%s</span><span class="pd-caret"></span></span></div>' % (svg('i-search'), query)
        h += '<div class="pe-where" role="status"><span>%d of %d items match “%s” <u>Clear search</u></span></div>' % (shown, total, query)
    if note:
        h += '<div class="pe-where"><span>%s</span></div>' % (NOTE_REPO if tab == 'repo' else NOTE_PERSONAL)
    return h


def grp(title, n):
    return '<div class="pe-grp"><span>%s · %d</span></div>' % (title, n)


def row(name, line, on=False):
    return '<div class="pe-it%s" role="button" tabindex="0" aria-label="%s"><span class="pe-tx"><span class="pe-nm">%s</span><span class="pe-ds">%s</span></span></div>' % (' on' if on else '', name, name, line)


REPO_WF = [('Test one package', 'Runs the tests for one package · 1 parameter'), ('Start dev server', 'Starts the app on a port · 2 parameters'),
           ('Reset local database', 'Recreates the dev database · no parameters')]
REPO_PR = [('Review a diff for open redirects', 'Asks the engine to check a change · 1 parameter'), ('Write release notes', 'Summarises changes since a tag · 1 parameter')]
REPO_ENV = [('staging', '5 variables'), ('local', '3 variables')]


def repo_list(sel=None):
    return (grp('Workflows', 3) + ''.join(row(n, l, n == sel) for n, l in REPO_WF) + grp('Prompts', 2) + ''.join(row(n, l, n == sel) for n, l in REPO_PR)
            + grp('Env sets', 2) + ''.join(row(n, l, n == sel) for n, l in REPO_ENV))


PERSONAL_LIST = (grp('Workflows', 1) + row('Prune merged branches', 'Deletes merged local branches · no parameters')
                 + grp('Prompts', 1) + row('Standup summary', 'Summarises yesterday’s commits · 1 parameter')
                 + grp('Env sets', 1) + row('work-laptop', '4 variables'))
MANY = [('Workflows', 5, [('Test one package', 'Runs the tests for one package · 1 parameter'), ('Test everything', 'Runs every package’s tests · no parameters'),
                          ('Test with coverage', 'Runs the tests and writes a report · 1 parameter'), ('Test the changed files', 'Runs tests for files changed since main · no parameters'),
                          ('Browser tests', 'Runs the browser tests against a running app · 1 parameter')]),
        ('Prompts', 2, [('Write tests for this file', 'Asks the engine for tests · 1 parameter'), ('Explain this failing test', 'Asks the engine why a test fails · 1 parameter')]),
        ('Env sets', 2, [('test', '4 variables'), ('test-ci', '6 variables')])]


def empty(title, hint, button):
    return ('<div class="x2empty" style="flex:none;justify-content:flex-start;padding:20px 10px;align-items:flex-start;text-align:left"><b style="color:var(--t1);font-weight:600;font-size:13.5px">%s</b><span>%s</span><span class="ghost">%s</span></div>'
            % (title, hint, button))


def list_frame(t, body):
    return swap_lib(t, '<div class="pe-lib">' + body)


edit('workflow-repo', lambda t: p_of(list_frame(t, head('repo', 7, 3) + repo_list('Test one package')), lambda p: (
    'The From repo tab lists what the team already keeps in <code>.orbyn/</code> in this repository: workflows (saved commands), prompts (saved text for the engine) and env sets (named variables), grouped by kind under '
    'a heading with its count. A row is a name and one line: the description and the parameter count (“no parameters” when there are none), or an env set’s variable count. A row has no icon and no button: '
    'selecting it opens its page, and every action is on the page (a repo item has one, Copy to Personal). Above the list are the two tabs with their totals, New item, the search field and a note that says the files are read '
    'from <code>.orbyn/</code> in this project’s committed files, read-only and shared through Git. Orbyn only reads these files: it never writes, creates or commits anything in the repository. What the person saves goes to Personal, '
    'on this computer. In the app the list and the page share one scroll; the design shows the page as its own view with a way back.')))

edit('workflow-personal', lambda t: p_of(list_frame(t, head('personal', 7, 3) + PERSONAL_LIST), lambda p: (
    'The Personal tab holds the person’s own items. They live on this computer, are not in a repository and are not synced to the account in the beta. The same kinds and the same pages as From repo, with more actions on the page (Run…, '
    'Insert, Edit, Delete). A row’s line starts with where an item came from when it did not start here (Imported, From repo or Shared); an item made here has no label. An env set’s line is its variable count, and “Planned” '
    'follows it on a computer with no keychain yet. The note says where the items are, so it is clear what a teammate can see. Personal is the only place Orbyn saves to: it writes nothing into a repository.')))


def many(t):
    body = head('repo', 23, 3, query='test', shown=9, total=23)
    for title, n, rows in MANY:
        body += grp(title, n) + ''.join(row(a, b, a == 'Test one package') for a, b in rows)
    return list_frame(t, body)


edit('workflow-many', lambda t: p_of(many(t), lambda p: (
    'With many items the list is searched as the person types. The search matches the name and description of every kind, the text of a command or prompt, and the variable names of an env set. Under the search a line says how many of the total match '
    'and offers Clear search, which brings back the full list; Esc in the field clears it too. The headings count what is shown, and the tabs keep their own totals. The search covers the open tab: the other tab keeps its own count.')))

edit('workflow-empty-repo', lambda t: p_of(list_frame(t, head('repo', 0, 3) + empty('No team items in this repo', 'Orbyn shows the workflows, prompts and env sets your team already keeps in <code>.orbyn/</code>. It only reads them and never creates or changes anything in the repo. Save your own in Personal.', 'New personal item')), lambda p: (
    'An empty From repo tab says the repository has no team items and that Orbyn only reads there: it never creates <code>.orbyn/</code>. The tabs, New item, the search field and the note stay above it. It offers New personal item, which saves on this computer.')))
edit('workflow-empty-personal', lambda t: p_of(list_frame(t, head('personal', 7, 0) + empty('Nothing saved on this computer', 'Save a command you repeat, a prompt you reuse or a set of variables. They are not in the repo and stay on this computer.', 'New item')), lambda p: (
    'An empty Personal tab says the items stay on this computer. The tabs, New item, the search field and the note stay above it, and it keeps the same New item action.')))


def narrow(t):
    return swap_lib(t, '<div class="pe-lib">' + head('repo', 7, 3) + repo_list('Test one package'))


edit('workflow-narrow', lambda t: p_of(narrow(t), lambda p: (
    'In a narrow window the Library covers the page like the other panels, with the same tabs, search and list. A row has no button in any width: the main action of an item is on its page, and the list and the page '
    'stack in one scroll below 700 px. The note under the search is the same text at every width.')))

# ================================================================ 2. prompt page (a repo prompt)
PRM = ('<div class="pe-lib"><div class="pe-h3">Review a diff for open redirects</div><div class="pe-sub">Asks the engine to check a change for places where the next address can leave the app.</div>'
       '<div class="pe-fld"><span>Prompt</span><div class="pe-box sans">Review the diff of <span class="pe-par">{{diff}}</span> for open redirects: places where a <code>next</code> or <code>redirect</code> value can send a person to another site. '
       'List each place with the file and line, and say how it could be abused.</div></div>'
       '<div class="pe-fld"><span>Parameters</span><div class="pe-tbl"><div class="pe-tr h" style="grid-template-columns:1fr 1.3fr 0.8fr 0.9fr"><span>Name</span><span>Type</span><span>Default</span><span>Required</span></div>'
       '<div class="pe-tr" style="grid-template-columns:1fr 1.3fr 0.8fr 0.9fr"><span><span class="pe-par">diff</span></span><span>Choice: this branch, working tree</span><span>this branch</span><span>Yes</span></div></div></div>'
       '<div class="pe-sub" %s>A prompt is text. Orbyn does not run it as a command; it goes to the engine when you send it.</div>' % NOTE + SRC_REPO + BTN_COPY)
edit('workflow-prompt', lambda t: p_of(swap_lib(t, PRM), lambda p: (
    'A prompt’s page shows its name and description, the text with its parameters marked as <code>{{name}}</code>, a table of the parameters (name, type, default, whether required), a line saying a prompt is text that goes to the engine '
    'when sent, and where it comes from. This one is a repo prompt, so it is read-only and its one action is Copy to Personal, which makes a copy that can be edited. A prompt in Personal says “Only on this computer. Not in the repository.” and its main '
    'action is Insert into the composer, not Run, with Copy the text, Edit and Delete. The page does not say whether the file differs from the last commit: that is planned, not built.')))

# ================================================================ 3. env set page (a Personal set)
MASK = '••••••••'
VARS = [('AWS_PROFILE', True), ('GITHUB_TOKEN', True), ('NPM_TOKEN', False), ('DATABASE_URL', True)]


def var_row(name, present):
    mid = '<span class="pe-mask" aria-label="A value is set">%s</span>' % MASK if present else '<span class="t3" style="font-size:12px">No value on this computer</span>'
    acts = ('<span class="ghost sm">Replace value</span><span class="ghost sm">Remove value</span>') if present else '<span class="ghost sm">Add value</span>'
    return '<div class="pe-tr" style="display:flex;flex-wrap:wrap;gap:6px 10px"><span class="mono">%s</span>%s<span style="margin-left:auto;display:flex;gap:4px">%s</span></div>' % (name, mid, acts)


def env_page(apply_pill):
    apply_btn = '<span class="btn">%sApply to a terminal…</span>%s' % (svg('i-term'), PLANNED) if apply_pill else ''
    return ('<div class="pe-lib"><div class="pe-h3">work-laptop</div><div class="pe-sub">Variables for my work laptop.</div>'
            '<div class="pe-fld"><span>Variables · 4</span><div class="pe-tbl">' + ''.join(var_row(n, p) for n, p in VARS) + '</div></div>'
            '<div class="pe-sub" %s>Secrets are never in the repository or shown again. A workflow that lists this set gets them when it runs, and they are hidden in its output.</div>' % NOTE
            + SRC_PERSONAL + '<div class="pe-btns">' + apply_btn + '<span class="ghost">%sEdit names</span><span class="ghost">%sDelete</span></div>' % (svg('i-edit'), svg('i-trash')))


edit('workflow-env', lambda t: p_of(swap_lib(t, env_page(False)), lambda p: (
    'An env set’s page lists its variables by name. For a set in Personal each variable says whether a value is kept on this computer: a set value is shown as the same fixed grey mask as in terminal blocks (never its length, never its text), and a variable with no value says so '
    'and offers Add value; Replace value and Remove value act on one variable. Add value opens a one-field form that keeps the value in this computer’s keychain and never shows it again. Edit names changes the names; Delete removes the set and every value kept for it. '
    'A set from the repo is read-only: its page lists each name with “Name only” and has one action, Copy to Personal, because the file holds names and no values. A workflow that lists a set gets its values when it runs (its Environment line), and they are hidden in the output. '
    'The page has no plain or secret kinds, no Reveal here and no Apply to a terminal: those are planned, not built.')))


def apply_frame(t):
    t = swap_lib(t, env_page(True))
    t = t.replace('<h2>Library: apply an env set</h2>', '<h2>Library: apply an env set<span class="sbb-label">Planned</span></h2>')
    assert t.count('sbb-label">Planned') == 1
    dlg = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Apply “work-laptop” to a terminal" style="width:440px"><h4>Apply “work-laptop” to a terminal</h4><div style="display:flex;flex-direction:column;gap:12px">'
           '<div class="pe-fld"><span>Terminal</span><span class="pe-tin" style="justify-content:space-between;width:100%%">This thread’s terminal%s</span></div>'
           '<div class="pe-fld"><span>Variables</span><span class="pe-sub" style="font-size:12.5px">3 of 4 will be set: AWS_PROFILE, GITHUB_TOKEN and DATABASE_URL</span></div>'
           '<div class="pe-banner">%s<span>Applies to the commands run in that terminal until it closes. Values are not written to disk, and they stay hidden in blocks.</span></div>'
           '<div class="pe-banner">%s<span><b>1 variable has no value here:</b> <span class="mono" style="font:11.5px var(--mono)">NPM_TOKEN</span>. It will not be set.</span></div></div>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Apply</span></div></div></div>') % (svg('i-down'), svg('i-info'), svg('i-alert'))
    return t[:t.rindex(TAIL)] + dlg + TAIL


edit('workflow-env-apply', lambda t: p_of(apply_frame(t), lambda p: (
    'Planned, not built: the app lists applying a set to a shell as planned (LibraryPanel.tsx), so today the page has Edit names and Delete and no Apply button. The idea is that Apply asks for the terminal and says what will happen: the variables are set for the commands '
    'Orbyn runs in that terminal until it closes, no file is written, and values stay hidden in blocks. A variable that has no value on this computer is listed and left out, so a command does not run with a variable that is silently empty. '
    'An env set is already applied when a workflow that lists it runs (its Environment line); this dialog would apply one to a shell you type in.')))

# ================================================================ 4. the create and edit form (a dialog)
FLD = lambda label, inner, hint='', err='': ('<div class="pe-fld"><span>%s</span>%s%s%s</div>' % (label, inner, ('<small>%s</small>' % hint) if hint else '', ('<small class="pe-err">%s</small>' % err) if err else ''))
TIN = lambda text, cls='': '<span class="pe-tin %s"><span class="pe-tx1">%s</span></span>' % (cls, text)
TIN_PH = '<span class="pe-tin"><span class="pe-tx1">&nbsp;</span></span>'
CMD = '<span class="pe-c">npm</span> test <span class="pe-op">--</span> <span class="pe-par">{{package}}</span>'
CMD_BAD = '<span class="pe-c">npm</span> test <span class="pe-op">--</span> <span class="pe-par bad">{{pkg}}</span>'
CHK = lambda text, on: '<span class="chk"><span class="cbx%s">%s</span>%s</span>' % (' on' if on else '', svg('i-check2', 'ic sm') if on else '', text)
KIND = '<div class="pe-fld"><span>Kind</span><span class="pe-seg"><span class="on">Workflow</span><span class="">Prompt</span><span class="">Env set</span></span></div>'
PARAM = ('<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 0;border-top:1px solid var(--line)">'
         '<span class="pe-tin" style="flex:1 1 100px"><span class="pe-tx1">package</span></span><span class="pe-tin" style="flex:1 1 100px"><span class="pe-tx1">Package</span></span>'
         '<span class="pe-tin" style="flex:1 1 100px;justify-content:space-between"><span class="pe-tx1">Choice</span>%s</span><span class="pe-tin" style="flex:1 1 140px"><span class="pe-tx1">auth, web, docs</span></span>'
         '<span class="pe-tin" style="flex:1 1 90px"><span class="pe-tx1">auth</span></span>%s<span class="ghost sm">Remove parameter 1</span></div>') % (svg('i-down'), CHK('Required', True))
PARAMS = '<div class="pe-fld"><span>Parameters</span>' + PARAM + '<div><span class="ghost sm">Add parameter</span></div></div>'
ENVSETS = '<div class="pe-fld"><span>Environment sets (up to 4), applied when it runs</span><div style="display:flex;flex-direction:column;gap:6px">' + CHK('work-laptop', False) + '</div></div>'
SAVED = '<div class="pe-fld"><small>Saved to Personal, only on this computer. Orbyn writes nothing into your repository.</small></div>'
BANNER = ('<div class="pe-banner" role="alert">%s<span><b>This item changed</b> since you opened it, for example in another Orbyn window. Your edits are kept here.</span><span class="pe-r"><span class="ghost sm">Reload</span></span></div>') % svg('i-alert')


def dialog(title, inner, save, dis=False):
    return ('<div class="scrim"><div class="dlg" role="dialog" aria-label="%s" style="width:600px"><h4>%s</h4><div style="display:flex;flex-direction:column;gap:12px">%s</div>'
            '<div class="acts"><span class="ghost">Cancel</span><span class="btn%s">%s</span></div></div></div>') % (title, title, inner, ' dis' if dis else '', save)


FORM_EDIT = (FLD('Name', TIN('Test one package')) + FLD('Description', TIN('Runs the tests for one package'), 'Optional.') + FLD('Command', TIN(CMD, 'mono multi'), 'Write a parameter as {{name}}.')
             + PARAMS + ENVSETS + SAVED)
FORM_ERROR = (KIND + FLD('Name', TIN('Test one package', 'bad'), '', '“Test one package” is already used in Personal. Choose another name.') + FLD('Description', TIN_PH, 'Optional.')
              + FLD('Command', TIN(CMD_BAD, 'mono bad multi'), 'Write a parameter as {{name}}.', 'The text uses {{pkg}}, which is not a parameter. Add it or remove it.') + PARAMS + ENVSETS + SAVED)


def item_page_behind():
    run = sec(out, 'workflow-run').group(0)
    m = re.search(r'<div class="pe-lib">.*?(?=</div></div></aside>)', run, re.S)
    assert m and 'Run…' in m.group(0)
    return m.group(0)


def edit_frame(t, title, inner, save, dis=False):
    return swap_lib(t, item_page_behind(), dialog(title, inner, save, dis))


def err_frame(t):
    # the page behind is the Personal list (New item opens a new form), so the chrome is the list frames', not an item page's
    personal = sec(out, 'workflow-personal').group(0)
    behind = re.search(r'<div class="pe-lib">.*?(?=</div></div></aside>)', personal, re.S).group(0)
    assert 'Prune merged branches' in behind
    stage = '<div class="stage">'
    chrome = personal[personal.index(stage):personal.index('<div class="pe-lib">')]
    head_of = t[:t.index(stage)]
    return head_of + chrome + behind + PL_END + dialog('New workflow', FORM_ERROR, 'Save', True) + TAIL


edit('workflow-edit', lambda t: p_of(edit_frame(t, 'Edit workflow', FORM_EDIT, 'Save'), lambda p: (
    'One form creates and edits all three kinds. It opens as a dialog over the Library, titled Edit workflow or New workflow. A new item has a Kind choice (Workflow, Prompt, Env set); an item being edited does not. The fields are Name, Description (optional), '
    'the command or prompt written with <code>{{parameters}}</code>, a row for each parameter (name, label, type, choices for a Choice, default, Required, and Remove parameter) with Add parameter below, and, for a workflow, the env sets to apply when it runs (up to four; '
    'shown when Personal has any). It always saves to Personal, on this computer, and says so; Orbyn writes nothing into a repository. An item from the repo is edited by copying it to Personal first. '
    'An env set’s form has the variable names, one per line, and no values: values are added one at a time on the set’s page.')))

edit('workflow-edit-error', lambda t: p_of(err_frame(t), lambda p: (
    'Problems are marked on the field they belong to, in words that say what to change: a name already used in Personal, a parameter written in the text but not declared. Save stays off until each one is fixed, and the person’s text is kept as typed. '
    'This one is a new workflow, so it shows Kind. If the service refuses a name that another window just took, the same field says so.')))


def conflict(t):
    t = t.replace('<h2>Library: the file changed on disk</h2>', '<h2>Library: the item changed in another window</h2>')
    assert t.count('another window</h2>') == 1
    return edit_frame(t, 'Edit workflow', BANNER + FORM_EDIT, 'Save mine')


edit('workflow-conflict', lambda t: p_of(conflict(t), lambda p: (
    'If the item is saved from another Orbyn window while the form is open, a note says so and keeps what the person typed. Reload discards the edits and shows the saved version; Save mine replaces the saved version after one more confirmation, '
    '“Replace the saved version?”, whose message is “Your edits replace what was saved from the other window.” Compare is planned and is not drawn.')))
out = once(out, '<a href="#workflow-conflict">Library: the file changed on disk</a>', '<a href="#workflow-conflict">Library: the item changed in another window</a>')

# ================================================================ 5. the + menu
edit('workflow-launcher', lambda t: p_of(t, lambda p: once(
    p, 'The Library is one more destination in the + menu, between Tools and Crew views: it holds saved workflows, prompts and env sets. Choosing it opens a Library tab; it is a single tab, so choosing it again focuses the one that is open.',
    'The Library is one more destination in the + menu, after Review and comments (and Devices, when the service offers them) and before Crew views, which is Planned: it holds saved workflows, prompts and env sets. The menu lists it only when the service reports a library. '
    'Choosing it opens a Library tab; it is a single tab, so choosing it again shows the one that is open.')))

# ================================================================ 6. OpenCode has no Preview pill
PREV = '<span class="st ok"><i class="sd"></i>Ready</span><span class="st beta">Preview</span></span><span><span class="ghost sm">Open</span>'
READY = '<span class="st ok"><i class="sd"></i>Ready</span></span><span><span class="ghost sm">Open</span>'
for sid in ('provider-list', 'provider-list-narrow'):
    edit(sid, lambda t: once(t, PREV, READY))
edit('provider-list', lambda t: p_of(t, lambda p: once(p, 'Open shows only on Claude Code, Codex and OpenCode: the other engines have no detail page in the beta.',
                                                        'Open shows only on Claude Code, Codex and OpenCode: the other engines have no detail page in the beta. No engine row carries a Preview pill: the app draws none.')))

# ================================================================ write
assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', src))
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
for sid in ['workflow-repo', 'workflow-personal', 'workflow-many', 'workflow-narrow', 'workflow-empty-repo', 'workflow-empty-personal']:
    assert 'pe-ico' not in sec(out, sid).group(0) and 'secret' not in sec(out, sid).group(0), sid
for sid in ['workflow-env', 'workflow-env-apply']:
    assert 'Plain (in the repo)' not in sec(out, sid).group(0) and 'Reveal here</span>' not in sec(out, sid).group(0), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place' % len(CHANGED))
