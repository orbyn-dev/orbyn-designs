"""Part E: the Library of workflows, prompts and env sets (workflow-*, W9). build(B, s) -> list of (id, nav label, html)."""
from parity_e_lib import *  # noqa: F401,F403
from parity_d_settings import tgl  # noqa: E402

KI = {'wf': 'i-bolt', 'pr': 'i-chat', 'env': 'i-key'}
WT = 'fix/login'


def par(name, bad=False):
    return '<span class="pe-par%s">{{%s}}</span>' % (' bad' if bad else '', name)


def libtabs(on='Repo', n=('7', '3'), extra=''):
    return ('<div class="pe-libbar"><span class="pe-seg" role="tablist" aria-label="Where saved items live"><span class="%s" role="tab">Repo · %s</span><span class="%s" role="tab">Personal · %s</span></span>%s</div>'
            % ('on' if on == 'Repo' else '', n[0], 'on' if on == 'Personal' else '', n[1], extra))


def lib_search(text='', n=''):
    t = ('<span class="pe-search on">%s<span>%s</span>%s%s</span>' % (ic('i-search', 'ic xs'), esc(text), caret(), ('<span class="t3" style="margin-left:auto;font-size:11.5px">%s</span>' % n) if n else '')) if text else \
        '<span class="pe-search">%s<span>Search the Library</span></span>' % ic('i-search', 'ic xs')
    return '<div class="pe-libbar">%s%s</div>' % (t, '<span class="icb" role="button" aria-label="New item" title="New">%s</span>' % ic('i-plus'))


def where(kind='repo', wt=WT, ro=False):
    if kind == 'repo':
        return '<div class="pe-where">%s<span><code>.orbyn/</code> in orbyn-engineering on %s · shared through Git</span></div>' % (ic('i-git', 'ic xs'), wt)
    return '<div class="pe-where">%s<span>Only on this computer · not in the repo</span></div>' % ic('i-laptop', 'ic xs')


def item(kind, name, desc, right='', on=False, hov=''):
    rt = ('<span class="pe-rt">%s</span>' % right) if right else ''
    if hov:
        rt = '<span class="pe-rt"><span class="btn" style="height:24px;padding:0 10px;font-size:12px">%s</span></span>' % hov
    return ('<div class="pe-it%s" role="button" tabindex="0" aria-label="%s"><span class="pe-ico">%s</span><span class="pe-tx"><span class="pe-nm">%s</span><span class="pe-ds">%s</span></span>%s</div>'
            % (' on' if on else '', esc(name), ic(KI[kind], 'ic xs'), esc(name), desc, rt))


def grp(t, n='', right=''):
    return '<div class="pe-grp"><span>%s%s</span>%s</div>' % (t, (' · ' + n) if n else '', ('<span class="pe-r">%s</span>' % right) if right else '')


def lib_head(title, back=False, extra=''):
    b = '<span class="icb" role="button" aria-label="Back to the Library" title="Back to the Library">%s</span>' % ic('i-left') if back else ''
    return ('<div class="phd2" style="padding-left:%dpx">%s<b>%s</b>%s<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span></div>'
            % (6 if back else 14, b, title, extra, ic('i-more')))


def lib_panel(body, head=None, kind='lib', tabs=None, narrow=False):
    st = strip(tabs or [('Library', 'i-book'), ('Changes', 'i-diff'), ('Browser', 'i-globe')], 'Library')
    return panel(st, '<div class="pe-lib">%s</div>' % body, head or lib_head('Library'))


def tbl(cols, rows, header=True):
    g = 'grid-template-columns:%s' % cols
    h = ''
    if header:
        h = '<div class="pe-tr h" style="%s">%s</div>' % (g, ''.join('<span>%s</span>' % c for c in rows[0]))
        rows = rows[1:]
    return '<div class="pe-tbl">%s%s</div>' % (h, ''.join('<div class="pe-tr" style="%s">%s</div>' % (g, ''.join('<span>%s</span>' % c for c in r)) for r in rows))


def fld(label, ctl, small='', err=''):
    return '<div class="pe-fld"><span>%s</span>%s%s%s</div>' % (label, ctl, ('<small>%s</small>' % small) if small else '', ('<small class="pe-err">%s</small>' % err) if err else '')


def tin(t, mono=False, bad=False, ph=False, multi=False, w=None):
    return '<span class="pe-tin%s%s%s%s"%s><span class="pe-tx1">%s</span></span>' % (' mono' if mono else '', ' bad' if bad else '', ' ph' if ph else '', ' multi' if multi else '', (' style="width:%s"' % w) if w else '', t)


def sel(t, w='100%'):
    return '<span class="pe-tin" style="justify-content:space-between;width:%s">%s%s</span>' % (w, t, ic('i-down', 'ic xs'))


def seg(opts, on):
    return '<span class="pe-seg">%s</span>' % ''.join('<span class="%s">%s</span>' % ('on' if o == on else '', o) for o in opts)


def ghostb(t, icon=None, dis=False):
    return '<span class="ghost%s">%s%s</span>' % (' dis' if dis else '', ic(icon, 'ic xs') if icon else '', t)


def banner(icon, html, acts=''):
    return '<div class="pe-banner">%s<span>%s</span>%s</div>' % (ic(icon, 'ic xs'), html, ('<span class="pe-r">%s</span>' % acts) if acts else '')


WF_CMD = '<span class="pe-c">npm</span> test <span class="pe-op">--</span> %s' % par('package')
OUT_OK = ' <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n\n Tests  <span class="ok">17 passed</span> (17)'


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    F, SIDE, CHG = make_F(B)

    # ----------------------------------------------------------------- launcher
    lm = menu([('i-diff', 'Changes', '', '⌘⇧G'), ('i-globe', 'Browser', '', '⌘⇧B'), ('i-activity', 'Activity', '', ''), ('i-side', 'Side chat', '', ''), ('i-chat', 'Review and comments', '', ''),
               ('i-plug', 'Tools', '', ''), ('i-book', 'Library', 'on', ''), ('i-users', 'Crew views', '', '›'), '-', ('i-doc', 'Open file…', '', '⌘P')],
              'left:604px;top:38px;width:230px', 'Open a tab')
    add('workflow-launcher', 'Library: opened from the + menu', F(
        'workflow-launcher', 'Library: opened from the + menu',
        'The Library is one more destination in the + menu, between Tools and Crew views: it holds saved workflows, prompts and env sets. Choosing it opens a Library tab; it is a single tab, so choosing it again focuses the one that is open. '
        'It is not in the left bar and not in the thread header: the + menu is the one place to open a panel destination. This is W9.',
        '', overlay=lm, panel_html=CHG))

    # ----------------------------------------------------------------- lists
    repo_list = (libtabs('Repo', ('7', '3')) + lib_search() + where('repo')
                 + grp('Workflows', '3') + item('wf', 'Test one package', 'Runs the tests for one package · 1 parameter', on=True, hov='Run')
                 + item('wf', 'Start dev server', 'Starts the app on a port · 2 parameters')
                 + item('wf', 'Reset local database', 'Drops and recreates the dev database')
                 + grp('Prompts', '2') + item('pr', 'Review a diff for open redirects', 'Asks the engine to check a change · 1 parameter')
                 + item('pr', 'Write release notes', 'Summarises changes since a tag · 1 parameter')
                 + grp('Env sets', '2') + item('env', 'staging', '5 variables · 2 are secrets') + item('env', 'local', '3 variables'))
    add('workflow-repo', 'Library: the repo’s items', F(
        'workflow-repo', 'Library: the repo’s items',
        'The Repo tab lists what the team keeps in <code>.orbyn/</code> in this repository: workflows (saved commands), prompts (saved text for the engine) and env sets (named variables), grouped by kind. A note under the tabs says where the files live and that Git shares them. '
        'Pointing at an item shows its main action at the right: Run for a workflow, Insert for a prompt, Apply for an env set. Selecting an item opens its page. Orbyn writes and reads these files; committing them is up to the person.',
        '', panel_html=lib_panel(repo_list)))

    pers_list = (libtabs('Personal', ('7', '3')) + lib_search() + where('personal')
                 + grp('Workflows', '1') + item('wf', 'Prune merged branches', 'Deletes local branches that are already merged · no parameters')
                 + grp('Prompts', '1') + item('pr', 'Standup summary', 'Summarises yesterday’s commits · 1 parameter')
                 + grp('Env sets', '1') + item('env', 'work-laptop', '2 variables · 1 is a secret'))
    add('workflow-personal', 'Library: the personal items', F(
        'workflow-personal', 'Library: personal items',
        'The Personal tab holds the person’s own items. They live only on this computer, are not in any repository and are not synced to the account in the beta. The same kinds, the same pages and the same actions; the note says where they are so it is never unclear what a teammate can see.',
        '', panel_html=lib_panel(pers_list)))

    empty_r = (libtabs('Repo', ('0', '3')) + where('repo')
               + '<div class="x2empty" style="padding:28px 16px">%s<b style="color:var(--t1);font-weight:600;font-size:13.5px">No shared items yet</b>'
                 '<span>Workflows, prompts and env sets saved here live in <code>.orbyn/</code> and travel with the repo’s Git history, so the whole team has them.</span>'
                 '<span class="btn">%sNew item</span></div>' % (ic('i-book', 'ic big'), ic('i-plus', 'ic xs')))
    add('workflow-empty-repo', 'Library: nothing in the repo yet', F(
        'workflow-empty-repo', 'Library: nothing in the repo yet',
        'An empty Repo tab says what goes here and where the files will be written, and offers New item. It does not create <code>.orbyn/</code> until the first item is saved.',
        '', panel_html=lib_panel(empty_r)))
    empty_p = (libtabs('Personal', ('7', '0')) + where('personal')
               + '<div class="x2empty" style="padding:28px 16px">%s<b style="color:var(--t1);font-weight:600;font-size:13.5px">Nothing saved on this computer</b>'
                 '<span>Save a command you repeat, a prompt you reuse or a set of variables. Only you see them, and they stay on this computer.</span>'
                 '<span class="btn">%sNew item</span></div>' % (ic('i-laptop', 'ic big'), ic('i-plus', 'ic xs')))
    add('workflow-empty-personal', 'Library: nothing saved personally', F(
        'workflow-empty-personal', 'Library: nothing saved personally',
        'An empty Personal tab says the items stay on this computer. It keeps the same New item action.', '', panel_html=lib_panel(empty_p)))

    many = (libtabs('Repo', ('23', '3')) + lib_search('test', '9 of 23')
            + grp('Workflows', '5') + item('wf', 'Test one package', 'Runs the tests for one package · 1 parameter', on=True) + item('wf', 'Test everything', 'Runs every package’s tests · no parameters')
            + item('wf', 'Test with coverage', 'Runs the tests and writes a report · 1 parameter') + item('wf', 'Test the changed files', 'Runs tests for files changed since main · no parameters')
            + item('wf', 'End-to-end tests', 'Runs the browser tests against a running app · 1 parameter')
            + grp('Prompts', '2') + item('pr', 'Write tests for this file', 'Asks the engine for tests · 1 parameter') + item('pr', 'Explain this failing test', 'Asks the engine why a test fails · 1 parameter')
            + grp('Env sets', '2') + item('env', 'test', '4 variables') + item('env', 'test-ci', '6 variables · 2 are secrets')
            + '<div class="pd-more" style="margin-top:auto;border-radius:8px;border-top:0">%s<span>9 of 23 items match “test”</span><span class="ghost sm" style="margin-left:auto">Clear search</span></div>' % ic('i-info', 'ic xs'))
    add('workflow-many', 'Library: a long list, filtered', F(
        'workflow-many', 'Library: a long list, filtered',
        'With many items the list is searched as the person types: the search matches names, descriptions and the text of commands and prompts, and the count says how many of the total match. Clear search brings back the full list. '
        'The search covers the open tab only; the other tab keeps its own count. Esc clears the search.',
        '', panel_html=lib_panel(many)))

    # ----------------------------------------------------------------- detail
    def wf_body(name, desc, cmd, rows, file, last, params_hdr=('Name', 'Type', 'Default', 'Required')):
        return ('<div class="pe-h3">%s</div><div class="pe-sub">%s</div>'
                '<div class="pe-fld"><span>Command</span><div class="pe-box">%s</div></div>'
                '<div class="pe-fld"><span>Parameters</span>%s</div>'
                '<div class="pe-fld"><span>Where it runs</span><span class="pe-sub" style="font-size:12.5px">The terminal tab you choose when you run it, in this worktree (<code>fix/login</code>).</span></div>'
                '<div class="pe-fld"><span>File</span><div class="pe-path"><code>%s</code><span class="st" style="height:20px">Committed</span></div></div>'
                '<div class="pe-fld"><span>Last run</span><span class="pe-sub" style="font-size:12.5px">%s</span></div>'
                '<div class="pe-btns"><span class="btn">%sRun…</span><span class="ghost">Insert%s</span><span class="ghost">%sEdit</span>%s</div>'
                % (name, desc, cmd, tbl('1fr 1.3fr 0.8fr 0.9fr', [params_hdr] + rows), file, last, ic('i-play', 'ic xs'), ic('i-down', 'ic xs'), ic('i-edit', 'ic xs'), icb('i-more', 'More')))

    det_body = wf_body('Test one package', 'Runs the tests for one package of the repo. The package is chosen when it runs.', WF_CMD,
                       [('<span class="pe-par">package</span>', 'Choice: auth, web, docs', 'auth', 'Yes')], '.orbyn/workflows/test-one-package.yml',
                       '<code style="font:11.5px var(--mono)">npm test -- auth</code> · exit 0 · 1.8 s · 12 min ago')
    dev_body = wf_body('Start dev server', 'Starts the app on a port, with the variables of one environment.', '<span class="pe-vr">PORT</span>=%s npm run dev' % par('port'),
                       [('<span class="pe-par">port</span>', 'Number: 1024 to 65535', '5173', 'Yes'), ('<span class="pe-par">environment</span>', 'Choice: local, staging', 'local', 'No')],
                       '.orbyn/workflows/start-dev-server.yml', '<code style="font:11.5px var(--mono)">PORT=5173 npm run dev</code> · stopped · yesterday')
    add('workflow-detail', 'Library: a workflow', F(
        'workflow-detail', 'Library: a workflow',
        'A workflow’s page shows the command with its parameters marked as <code>{{name}}</code>, a table of the parameters (name, type, default, whether required), where it runs, the file it is saved in and whether that file is committed, and the last run. '
        'Run… opens the form (next frames). Insert puts the command in the composer or the terminal line without running it. Edit opens the editor. More has Duplicate, Move to Personal and Delete.',
        '', panel_html=lib_panel(det_body, lib_head('Library', True))))

    ins = menu([('i-chat', 'Insert into the composer', '', ''), ('i-term', 'Insert into the terminal line', '', ''), '-', ('i-copy', 'Copy the command', '', '')],
               'left:649px;top:520px;width:238px', 'Insert')
    det_ins = det_body.replace('<span class="ghost">Insert', '<span class="ghost" style="background:var(--sel)">Insert', 1)
    add('workflow-insert', 'Library: Insert', F(
        'workflow-insert', 'Library: Insert into the composer or the terminal',
        'Insert puts the command where the person is about to type, with the parameters filled from the form or, if none was filled, left as <code>{{name}}</code> chips to fill in place. It never runs anything: into the terminal it lands in the input line and waits for ↵. '
        'Into the composer it lands as text the person can send to the engine. Copy the command copies the resolved text.',
        '', overlay=ins, panel_html=lib_panel(det_ins, lib_head('Library', True))))

    # ---- run form
    prev_ok = '<div class="pe-fld"><span>Command that will run</span><div class="pe-box">%s</div></div>' % sh('npm test -- auth')
    form = (fld('Package', sel('auth'), 'One of auth, web, docs.') + fld('Watch', '<span style="display:flex;align-items:center;gap:8px">%s<span class="t2" style="font-size:12.5px">Keep running and re-run on changes</span></span>' % tgl(False))
            + fld('Run in', sel('zsh · this thread’s terminal')) + prev_ok)
    run_dlg = dlg('Run “Test one package”', '<div style="display:flex;flex-direction:column;gap:12px">%s</div>' % form,
                  '<span class="ghost">Cancel</span><span class="btn">%sRun</span>' % ic('i-play', 'ic xs'), w=420,
                  sub='Fill in the parameters, then run it in a terminal.')
    add('workflow-run', 'Library: run with parameters', F(
        'workflow-run', 'Library: run with parameters',
        'Run… opens one form: a field for each parameter (a choice becomes a menu, a yes/no a switch, a number or text a field), the terminal to run it in, and a preview of the exact command that will run, with every parameter filled in. '
        'The command is only the text shown: Run sends it to the chosen terminal as one line, so a failed run is an ordinary failed block.',
        '', overlay=run_dlg, panel_html=lib_panel(det_body, lib_head('Library', True))))

    run_cmd = '<span class="pe-c">PORT</span>=%s npm run dev' % par('port', True)
    err_form = (fld('Port', tin('80', bad=True), 'The port the dev server listens on.', 'Port must be between 1024 and 65535.') + fld('Environment', sel('staging'), '')
                + fld('Run in', sel('zsh · this thread’s terminal'))
                + '<div class="pe-fld"><span>Command that will run</span><div class="pe-box"><span class="pe-vr">PORT</span>=<span class="pe-par bad">80</span> npm run dev</div><small class="pe-err">The command can’t be built until the port is valid.</small></div>')
    err_dlg = dlg('Run “Start dev server”', '<div style="display:flex;flex-direction:column;gap:12px">%s</div>' % err_form,
                  '<span class="ghost">Cancel</span><span class="ghost dis">%sRun</span>' % ic('i-play', 'ic xs'), w=420, sub='Fill in the parameters, then run it in a terminal.')
    add('workflow-run-error', 'Library: a parameter is not valid', F(
        'workflow-run-error', 'Library: a parameter is not valid',
        'A parameter that breaks its rule (here a number outside the allowed range) is outlined, the message under it says what is allowed, the preview marks the unresolved part and says why it cannot be built, and Run stays off until it is fixed. '
        'A required parameter left empty uses the same pattern with “Choose a package.” The form never runs a command with a half-built line.',
        '', overlay=err_dlg, panel_html=lib_panel(dev_body, lib_head('Library', True))))

    res_block = block('npm test -- auth', OUT_OK, 'exit 0 · 1.8 s', 'ok',
                      footer='<div class="pd-bf"><span class="t3">%sRun from the Library · Test one package</span><span class="ghost sm" style="margin-left:auto">%sRun again</span></div>' % (ic('i-bolt', 'ic xs'), ic('i-refresh', 'ic xs')))
    add('workflow-run-result', 'Library: the run’s result', F(
        'workflow-run-result', 'Library: the run’s result',
        'A workflow run is an ordinary terminal block: command, exit code and time, the output, and Run again. A line under the output says it came from the Library and which item, so the run can be traced. '
        'The Library page keeps showing the last run. Output that holds a secret is masked as in any block.',
        drawer(blks(block('git status', '', 'exit 0 · 0.1 s', 'ok', collapsed=True), res_block) + '<div class="pd-prompt"><span class="p">%s</span>%s</div>' % (esc(PROMPT), caret()), h=470),
        panel_html=lib_panel(det_body.replace('12 min ago', 'just now').replace('1.8 s · just now', '1.8 s · just now'), lib_head('Library', True))))

    # ---- prompt
    pr_body = ('<div class="pe-h3">Review a diff for open redirects</div><div class="pe-sub">Asks the engine to check a change for places where the next address can leave the app.</div>'
               '<div class="pe-fld"><span>Prompt</span><div class="pe-box sans">Review the diff of %s for open redirects: places where a <code>next</code> or <code>redirect</code> value can send a person to another site. List each place with the file and line, and say how it could be abused.</div></div>'
               '<div class="pe-fld"><span>Parameters</span>%s</div>'
               '<div class="pe-banner">%s<span>A prompt is text. Orbyn never runs it as a command; it goes to the engine only when you send it.</span></div>'
               '<div class="pe-fld"><span>File</span><div class="pe-path"><code>.orbyn/prompts/review-open-redirects.md</code><span class="st" style="height:20px">Changed since the last commit</span></div></div>'
               '<div class="pe-btns"><span class="btn">%sInsert into the composer</span><span class="ghost">%sEdit</span>%s</div>'
               % (par('diff'), tbl('1fr 1.3fr 0.9fr', [('Name', 'Type', 'Default'), ('<span class="pe-par">diff</span>', 'Choice: this branch, working tree', 'this branch')]),
                  ic('i-info', 'ic xs'), ic('i-chat', 'ic xs'), ic('i-edit', 'ic xs'), icb('i-more', 'More')))
    add('workflow-prompt', 'Library: a prompt', F(
        'workflow-prompt', 'Library: a prompt',
        'A prompt’s page shows the text with its parameters, the parameter table and the file. Its main action is Insert into the composer, never Run: a note says a prompt is text and goes to the engine only when sent. '
        'A repo file that has been edited but not committed says so, so a teammate knows the shared copy is different.',
        '', panel_html=lib_panel(pr_body, lib_head('Library', True))))

    # ---- env sets
    M = lambda n: '<span class="pe-mask" aria-label="Hidden value">%s</span>' % ('•' * n)
    env_tbl = tbl('1.2fr 1.5fr', [('Variable', 'Value'),
                                   ('<span class="mono">API_URL</span>', '<span class="mono">https://staging.example.test</span>'),
                                   ('<span class="mono">LOG_LEVEL</span>', '<span class="mono">debug</span>'),
                                   ('<span class="mono">STRIPE_KEY</span><small>Secret · value on this computer</small>', M(16)),
                                   ('<span class="mono">DATABASE_URL</span><small>Secret · value on this computer</small>', M(20)),
                                   ('<span class="mono">DEPLOY_TOKEN</span><small>Secret</small>', '<span class="t3" style="font-size:12px">No value on this computer · <u>Add value</u></span>')])
    env_body = ('<div class="pe-h3">staging</div><div class="pe-sub">Variables for the staging environment. The repo file holds the names and the plain values; a secret’s value is kept on this computer only.</div>'
                '<div class="pe-fld"><span>Variables · 5</span>%s</div>'
                '<div class="pe-banner">%s<span><b>Secrets are not in the repo.</b> <code>.orbyn/env/staging.yml</code> lists <code>STRIPE_KEY</code> by name; each person adds the value once on their computer.</span></div>'
                '<div class="pe-btns"><span class="btn">%sApply to a terminal…</span><span class="ghost">%sReveal here</span><span class="ghost">%sEdit</span></div>'
                % (env_tbl, ic('i-shield', 'ic xs'), ic('i-term', 'ic xs'), ic('i-eye', 'ic xs'), ic('i-edit', 'ic xs')))
    add('workflow-env', 'Library: an env set', F(
        'workflow-env', 'Library: an env set',
        'An env set’s page lists its variables. Plain values are shown; a variable marked secret is masked with the same grey mask as in terminal blocks, and says its value lives on this computer. A secret that has no value here yet says so and offers Add value. '
        'The repo file never contains a secret’s value: only its name, so committing an env set cannot leak it. Reveal here shows the values on this screen only, hides them again after two minutes or when the tab closes, and sends them nowhere.',
        '', panel_html=lib_panel(env_body, lib_head('Library', True))))

    ap_body = ('<div style="display:flex;flex-direction:column;gap:12px">%s%s<div class="pe-banner">%s<span>Applies to commands you run in this terminal until it closes. Values are not written to disk, and secrets stay hidden in blocks.</span></div>'
               '<div class="pe-banner">%s<span><b>1 variable has no value here:</b> <span class="mono" style="font:11.5px var(--mono)">DEPLOY_TOKEN</span>. It will not be set.</span></div></div>'
               % (fld('Terminal', sel('zsh · fix/login')), fld('Variables', '<span class="pe-sub" style="font-size:12.5px">4 of 5 will be set: API_URL, LOG_LEVEL, STRIPE_KEY, DATABASE_URL</span>'), ic('i-info', 'ic xs'), ic('i-alert', 'ic xs')))
    ap_dlg = dlg('Apply “staging” to a terminal', ap_body, '<span class="ghost">Cancel</span><span class="btn">Apply</span>', w=440)
    add('workflow-env-apply', 'Library: apply an env set', F(
        'workflow-env-apply', 'Library: apply an env set',
        'Apply asks for the terminal and says what will happen: the variables are set for commands run in that terminal until it closes, nothing is written to disk and secrets stay hidden in blocks. A variable that has no value on this computer is listed and left out, so a command never runs with a variable that is silently empty.',
        '', overlay=ap_dlg, panel_html=lib_panel(env_body, lib_head('Library', True))))

    # ---- edit
    params = tbl('1fr 1.4fr 0.8fr 0.5fr 28px', [('Name', 'Type and choices', 'Default', 'Req.', ''),
                                                 ('<span class="pe-par">package</span>', 'Choice · auth, web, docs', 'auth', 'Yes', icb('i-x', 'Remove parameter'))])
    edit_core = ('<div class="pe-h3">Edit workflow</div>'
                 + fld('Kind', seg(['Workflow', 'Prompt', 'Env set'], 'Workflow'))
                 + fld('Name', tin('Test one package')) + fld('Description', tin('Runs the tests for one package'))
                 + fld('Command', tin(WF_CMD, mono=True, multi=True), 'Write a parameter as {{name}}.')
                 + fld('Parameters', params + '<div style="padding-top:6px"><span class="ghost sm">%sAdd parameter</span></div>' % ic('i-plus', 'ic xs'))
                 + fld('Save to', seg(['Repo (.orbyn/)', 'Personal'], 'Repo (.orbyn/)'), 'Saving to the repo writes a file; committing it is up to you.'))
    edit_btns = '<div class="pe-btns"><span class="btn">Save</span><span class="ghost">Cancel</span></div>'
    add('workflow-edit', 'Library: create or edit', F(
        'workflow-edit', 'Library: create or edit',
        'One form creates and edits all three kinds: pick the kind, name it, describe it, write the command or prompt with <code>{{parameters}}</code>, declare each parameter (type, choices, default, required) and choose where to save it: the repo or this computer. '
        'Saving to the repo writes the file in <code>.orbyn/</code> and says so; Orbyn does not commit it.',
        '', panel_html=lib_panel(edit_core + edit_btns, lib_head('Library', True))))

    edit_err = ('<div class="pe-h3">Edit workflow</div>'
                + fld('Name', tin('Test one package', bad=True), '', 'A workflow named “Test one package” already exists in the repo.')
                + fld('Command', tin('<span class="pe-c">npm</span> test <span class="pe-op">--</span> %s' % par('pkg', True), mono=True, bad=True, multi=True), '', 'The command uses {{pkg}}, which is not a parameter. Add it or change it to {{package}}.')
                + fld('Parameters', params))
    add('workflow-edit-error', 'Library: the form has errors', F(
        'workflow-edit-error', 'Library: the form has errors',
        'Problems are marked on the field they belong to, in words that say what to change: a name that is already used in that place, a parameter written in the command but not declared. Save stays off until each one is fixed, and the person’s text is kept as typed.',
        '', panel_html=lib_panel(edit_err + '<div class="pe-btns"><span class="ghost dis">Save</span><span class="ghost">Cancel</span></div>', lib_head('Library', True))))

    conf = banner('i-alert', '<b>This file changed on disk</b> since you opened it, for example after a <span class="mono" style="font:11.5px var(--mono)">git pull</span>. Your edits are kept here.',
                  '<span class="ghost sm">Reload from disk</span><span class="ghost sm">Compare</span>')
    add('workflow-conflict', 'Library: the file changed on disk', F(
        'workflow-conflict', 'Library: the file changed on disk',
        'If the item’s file changes on disk while it is open in the editor (a pull, another editor), a note says so and keeps what the person typed. Reload from disk discards the edits and shows the new file; Compare shows the two side by side; Save writes the person’s version over the file after one more confirmation. '
        'Nothing is overwritten without a choice.',
        '', panel_html=lib_panel(edit_core.replace('<div class="pe-h3">Edit workflow</div>', '<div class="pe-h3">Edit workflow</div>' + conf) + '<div class="pe-btns"><span class="ghost">Save mine</span><span class="ghost">Cancel</span></div>', lib_head('Library', True))))

    ro = ('<div class="pe-banner">%s<span><b>Read-only · not this thread’s worktree.</b> This is <code>feat/crew-map</code>. Insert and Copy work; Run and Edit are off.</span>'
          '<span class="pe-r"><span class="ghost sm">Start a thread here</span></span></div>' % ic('i-lock', 'ic xs'))
    ro_body = det_body.replace('<div class="pe-h3">Test one package</div>', '<div class="pe-h3">Test one package</div>' + ro)
    ro_body = ro_body.replace('class="btn">', 'class="ghost dis">', 1).replace('<span class="ghost">%sEdit</span>' % ic('i-edit', 'ic xs'), '<span class="ghost dis">%sEdit</span>' % ic('i-edit', 'ic xs'))
    add('workflow-readonly', 'Library: another worktree', F(
        'workflow-readonly', 'Library: another worktree’s items',
        'The Library can show another worktree’s <code>.orbyn/</code> items, for example to copy one. They are read-only unless the thread runs in that worktree, the same rule as the file editor: the banner says so and offers “Start a thread here”. '
        'Run and Edit are off; Insert and Copy still work. The terminal belongs to this thread’s worktree, which is why Run is off.',
        '', panel_html=lib_panel(ro_body, lib_head('Library', True, '<span class="t3" style="margin-left:8px;font-size:12px">feat/crew-map</span>'))))

    add('workflow-narrow', 'Library: narrow window', F(
        'workflow-narrow', 'Library: narrow window',
        'In a narrow window the Library covers the page like the other panels, with the same tabs and list. The main action of an item moves into its page, and the “Where” note shortens to the path.',
        '', narrow=True, panel_html=lib_panel(
            libtabs('Repo', ('7', '3')) + lib_search() + grp('Workflows', '3') + item('wf', 'Test one package', 'Runs the tests for one package', on=True) + item('wf', 'Start dev server', 'Starts the app on a port')
            + item('wf', 'Reset local database', 'Drops and recreates the dev database') + grp('Prompts', '2') + item('pr', 'Review a diff for open redirects', 'Checks a change') + item('pr', 'Write release notes', 'Since a tag')
            + grp('Env sets', '2') + item('env', 'staging', '5 variables · 2 secrets') + item('env', 'local', '3 variables'))))
    return out
