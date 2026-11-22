#!/usr/bin/env python3
"""Engineer page: follow-up to the shipped-coverage pass, read against app origin/main (Code decides).

1. provider-list, -list-more, -list-narrow, provider-extras: an ACP engine never reads Signed out (the code sets that only for AuthState::LoggedOut, which an ACP engine never has).
   Goose (not in the known list) reads its line "via ACP" and Ready; the known ACP rows (Cursor, fx, Kimi Code, DeepSeek, Command Code, Cline, Kilo Code, Hermes Agent) get the Ready
   pill the status cell writes before the labels, as the merged engine-acp-list-ready frame has it (Ready, then Not verified). provider_list.rs, ProviderTable.tsx Status().
2. workflow-run: the run form has no "Run in" and no "Watch" field and no per-field hint; it is a field per parameter (menu for a choice, text field otherwise), the exact command, and one
   hint line (web/src/features/library/UseDialog.tsx). workflow-run-error is rebuilt on a path parameter, because the only checks in the code are required, a choice outside its list, a path
   outside the project and a too long value (model.ts valueProblems). The five shipped-workflow-run-confirm-* frames lose the per-field hint line they inherited.
3. Code Mode is built (docs/code-mode.md, As built; web/src/features/codemode): 23 codemode-* frames go from Planned to Beta. Stay Planned: codemode-worker-tools, -worker-tools-narrow,
   -worker-search, -worker-refused (the worker allow list is not built; the lead keeps them out), codemode-tools-listed (ToolsList.tsx still draws Planned beside the three tools),
   codemode-runs-list (the app puts the list under the Tools tab, the frame draws a panel tab, and its text says the routes do not exist), codemode-paused-completed ("waited 52s":
   waited_ms is null in the service). The setting frames lose the Planned pill beside the group (CodeModeSetting.tsx: it goes once the service answered the read); one new frame,
   codemode-setting-not-offered, keeps it for the 404 case.
Idempotent: does nothing when codemode-setting-not-offered is present. `--out PATH` writes to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
if '<section id="codemode-setting-not-offered">' in src:
    print('already applied: nothing to do')
    sys.exit(0)
out = src
n0 = int(re.search(r'(\d+) screens, each drawn', out).group(1))

BETA = '<span class="sbb-label">Beta</span>'
READY = '<span class="st ok"><i class="sd"></i>Ready</span>'
PLAY = '<svg class="ic xs" aria-hidden="true"><use href="#i-play"/></svg>'
DOWN = '<svg class="ic xs" aria-hidden="true"><use href="#i-down"/></svg>'


def sec(text, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S)
    assert m, sid
    return m


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:80], text.count(old))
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


# ---------------------------------------------------------------- 1. ACP rows in the provider list
STATUS = '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">'


def row_ready(t, name):
    head = re.compile(r'(<b style="font-weight:400;color:var\(--t1\)">%s</b><br><small[^>]*>[^<]*</small></span>)' % re.escape(name))
    m = head.search(t)
    assert m and len(head.findall(t)) == 1, name
    at = t.index(STATUS, m.end() - 1)
    assert at - m.end() < 8, (name, t[m.end():at])
    k = at + len(STATUS)
    assert not t[k:].startswith(READY), name
    return t[:k] + READY + t[k:]


def goose(t):
    old = '<small class="t3" style="font-size:12px">1.4.0 · over ACP</small></span>' + STATUS + '<span class="st "><i class="sd"></i>Signed out</span></span>'
    new = '<small class="t3" style="font-size:12px">via ACP</small></span>' + STATUS + READY + '</span>'
    return once(t, old, new)


ACP_NOTE = (' An ACP engine never reads Signed out here: the list sets that only for an engine whose sign-in state is signed out, and an ACP engine has none (its sign-in is its own, '
            'asked when a run fails with kind auth). It reads Ready, and Not verified beside it when it was only tried with a test agent. Goose is an ACP engine the registry lists '
            'without a known entry, so its line is “via ACP” and it carries Ready alone.')
NOTES = {'provider-list-more': ' Kimi Code is an ACP engine, so it reads Ready (it starts) beside Not verified; no ACP row reads Signed out.',
         'provider-extras': ' The six engines above ZCode are ACP engines, so each reads Ready (it starts) beside Not verified; none reads Signed out.'}
for sid, names, g in [('provider-list', ['Cursor', 'fx'], True), ('provider-list-more', ['Kimi Code'], False),
                      ('provider-list-narrow', ['Cursor', 'fx'], True),
                      ('provider-extras', ['Kimi Code', 'DeepSeek', 'Command Code', 'Cline', 'Kilo Code', 'Hermes Agent'], False)]:
    def f(t, names=names, g=g):
        for n in names:
            t = row_ready(t, n)
        if g:
            t = goose(t)
        return p_of(t, lambda p: p + (ACP_NOTE if g else NOTES[sid]))
    edit(sid, f)

# ---------------------------------------------------------------- 2. the Library run form
RUN_HINT = 'It starts in a terminal for this thread’s checkout, like typing it there. Any environment sets it lists are applied by the run, and their values stay hidden.'


def dlg(title, field, cmd, run_on=True, width=420):
    return ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Run “%s”" style="width:%dpx"><h4>Run “%s”</h4><p>Fill in the parameters.</p>%s%s'
            '<p class="sc-hint">%s</p><div class="acts"><span class="ghost">Cancel</span><span class="%s">%sRun</span></div></div></div>'
            % (title, width, title, field, cmd, RUN_HINT, 'btn' if run_on else 'ghost dis', PLAY))


PKG_FIELD = '<div class="pe-fld"><span>Package</span><span class="pe-tin" style="justify-content:space-between;width:100%%">auth%s</span></div>' % DOWN
CMD_OK = '<div class="pe-fld"><span>Command that will run</span><div class="pe-box"><span class="pe-c">npm</span> test -- auth</div></div>'
TAIL = '</main></div></div></div></section>'

WF_DESC = ('Run… opens one form: a field for each parameter (a choice is a menu, a required one starting on its first option; text and a path are a text field) and, under them, the exact command the '
           'service will run, with every value quoted for the shell by the service. Run is off until every required parameter has a valid value and the service has built the command. '
           'Run starts the command in a terminal for this thread’s checkout, like typing it there; any environment sets the item lists are applied by the run and their values stay hidden. '
           'There is no “Run in” choice and no “Watch” switch: the terminal is the thread’s. A failed run is an ordinary failed block.')


def wf_run(t):
    a = t.index('<div class="scrim">')
    assert t.endswith(TAIL)
    t = t[:a] + dlg('Test one package', PKG_FIELD, CMD_OK) + TAIL[:-len('</section>')] + '</section>'
    return p_of(t, lambda p: WF_DESC)


edit('workflow-run', wf_run)

# the error frame: same page, a path parameter outside the project
ERR_DESC = ('A parameter that breaks its rule is outlined and the message under it says what is allowed; the command box says it cannot be built until every parameter is valid, and Run stays off. '
            'The rules in the app are these four: a required parameter left empty (“Enter Folder.”, “Choose Package.” for a choice), a choice outside its list, a path outside the project '
            '(no leading slash and no “..”, drawn here) and a value that is too long. The form does not run a command with a half-built line.')


def wf_error(base):
    t = base
    a = t.index('<div class="scrim">')
    panel, rest = t[:a], t[a:]
    panel = once(panel, '<section id="workflow-run">', '<section id="workflow-run-error">')
    panel = re.sub(r'<h2>.*?</h2>', '<h2>Library: a parameter is not valid</h2>', panel, count=1, flags=re.S)
    for old, new in [('Test one package</div>', 'Test one folder</div>'),
                     ('Runs the tests for one package of the repo. The package is chosen when it runs.', 'Runs the tests in one folder of the repo. The folder is chosen when it runs.'),
                     ('{{package}}', '{{folder}}'),
                     ('<span class="pe-par">package</span></span><span>Choice: auth, web, docs</span><span>auth</span>', '<span class="pe-par">folder</span></span><span>Path</span><span>–</span>'),
                     ('test-one-package.yml', 'test-one-folder.yml'),
                     ('npm test -- auth</code> · exit 0 · 1.8 s · 12 min ago', 'npm test -- auth/</code> · exit 0 · 1.8 s · 12 min ago')]:
        panel = once(panel, old, new)
    field = '<div class="pe-fld"><span>Folder</span><span class="pe-tin bad"><span class="pe-tx1">/auth</span></span><small class="pe-err">Use a path inside the project: no leading slash and no “..”.</small></div>'
    cmd = '<div class="pe-fld"><span>Command that will run</span><small>The text can’t be built until every parameter is valid.</small></div>'
    t = panel + dlg('Test one folder', field, cmd, run_on=False) + TAIL[:-len('</section>')] + '</section>'
    return p_of(t, lambda p: ERR_DESC)


m = sec(out, 'workflow-run')
base = m.group(0)
edit('workflow-run-error', lambda t: wf_error(base))

for sid in ['shipped-workflow-run-confirm-source', 'shipped-workflow-run-confirm-env', 'shipped-workflow-run-confirm-env-many',
            'shipped-workflow-run-confirm-cancel', 'shipped-workflow-run-confirm-unreadable']:
    edit(sid, lambda t: once(t, '<small>One of auth, web, docs.</small>', ''))

# ---------------------------------------------------------------- 3. Code Mode: Planned -> Beta
PILL = re.compile(r'<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>')
PLAN_WHY = ' Planned: Code Mode is not built yet; this frame follows docs/code-mode.md.'
BETA_WHY = ' Beta: built. The app draws this from the service’s run record and routes (docs/code-mode.md, As built; web/src/features/codemode).'
SETTING_WHY = (' Beta: built. The switch is read once when the page opens and written once per click (PUT /api/engines/{id}/code-mode, a Person write). The Planned pill beside the group goes once the service '
               'has answered the read; when it answers 404 the pill stays and the switch cannot be pressed (see codemode-setting-not-offered).')
GROUP_PILL = '<span class="st planned" style="margin-left:6px">Planned</span>'

RELABEL = ['codemode-approval-answered', 'codemode-search', 'codemode-describe', 'codemode-run-running', 'codemode-run-completed', 'codemode-run-error-syntax',
           'codemode-run-error-runtime', 'codemode-run-error-limit', 'codemode-run-error-denied', 'codemode-run-long-script', 'codemode-run-long-logs',
           'codemode-run-long-result', 'codemode-run-narrow', 'codemode-run-error-narrow', 'codemode-paused-resumed', 'codemode-paused-denied-caught',
           'codemode-paused-expired', 'codemode-paused-lost', 'codemode-paused-lost-changed', 'codemode-paused-lost-inflight', 'codemode-simple-task']
SETTINGS = ['codemode-setting-off', 'codemode-setting-on', 'codemode-setting-codex', 'codemode-setting-narrow']

# the not-offered frame is taken from the setting-off frame before it is relabelled
off_src = sec(out, 'codemode-setting-off').group(0)


def to_beta(t, why, group_pill=False):
    t = PILL.sub(BETA, t, count=1)
    assert 'st planned' not in t.split('<div class="stage">')[0], t[:80]
    t = p_of(t, lambda p: once(p, PLAN_WHY, why))
    if group_pill:
        t = once(t, GROUP_PILL, '')
    assert 'Planned' not in re.sub(r'<h2>.*?</p>', '', t, count=1, flags=re.S) or not group_pill, t[:60]
    return t


for sid in RELABEL:
    edit(sid, lambda t: to_beta(t, BETA_WHY))
for sid in SETTINGS:
    edit(sid, lambda t: to_beta(t, SETTING_WHY, group_pill=True))

NOT_OFFERED = off_src
NOT_OFFERED = once(NOT_OFFERED, '<section id="codemode-setting-off">', '<section id="codemode-setting-not-offered">')
NOT_OFFERED = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda mm: (
    '<h2>Settings · Providers: Code Mode, not offered<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span></h2>'
    '<p>When the service runs without Code Mode (ORBYN_CODE_MODE unset) both routes answer 404 and the app reads that as “not offered”: the switch is off and cannot be pressed, the Planned pill '
    'stays beside the group, and nothing shows an error. This is how the setting reads until the service flag is on. Planned: Code Mode is built but not on by default in the service.</p>'), NOT_OFFERED, count=1, flags=re.S)
NOT_OFFERED = once(NOT_OFFERED, '<span class="tgl" role="switch" aria-checked="false"></span>', '<span class="tgl" role="switch" aria-checked="false" aria-disabled="true" style="opacity:.45"></span>')
assert NOT_OFFERED.count('<div') == NOT_OFFERED.count('</div>')
pm = sec(out, 'codemode-setting-narrow')
out = out[:pm.end()] + NOT_OFFERED + out[pm.end():]
tp = re.compile(r'(<a href="#codemode-setting-narrow">[^<]*</a>)')
assert len(tp.findall(out)) == 1
out = tp.sub(lambda mm: mm.group(1) + '<a href="#codemode-setting-not-offered">Settings · Providers: Code Mode, not offered</a>', out, count=1)
out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + 1), 1)
assert len(re.findall(r'<section id="codemode-setting-not-offered">', out)) == 1

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: 1 new, %d -> %d screens' % (OUT, n0, n0 + 1))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: 1 new, %d -> %d screens' % (n0, n0 + 1))
