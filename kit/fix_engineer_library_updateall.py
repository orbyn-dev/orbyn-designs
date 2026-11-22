#!/usr/bin/env python3
"""Engineer page: the Library item page and the Update all dialog follow the app (Code decides, frames decide look).

1. Library item page. The 11 frames that drew the page of one workflow (workflow-detail, -insert, -run, -run-error, -run-result, shipped-workflow-run-confirm-source, -env, -env-many, -cancel,
   -unreadable, workflow-readonly) showed "Where it runs", "Last run", a repo file path and an Insert menu. The app's WorkflowPage (web/src/features/library/Pages.tsx, LibraryPanel.tsx) draws: name (+ a
   source pill), description, Command, Parameters table, an "Environment: ... Applied by the run; values stay hidden." line when sets are listed, a source line, a "came from outside this device" note for an
   imported item, then the actions. A repo item has one action, Copy to Personal, and the line "Run needs a copy in Personal first: a run starts a library item, not a file." A personal item has Run...,
   Insert into the terminal line, Insert into the composer, Copy the command, Edit, Delete (no menu). The last run of a workflow is listed as Planned, not drawn (LibraryPanel.tsx doc comment), so it is removed.
   Behind a run dialog the page is therefore a Personal item. workflow-insert loses its menu and draws the Use dialog (UseDialog.tsx: title Use "name", main button named for the mode).
   workflow-readonly (another worktree's items) is listed as Planned in the code: it gets the Planned label, a repo item's one action, and the banner no longer promises Insert or Copy.
2. updateall-confirm, updateall-narrow: the list behind the dialog follows ProviderTable (Goose "via ACP" and Ready with no Open, Cursor Ready + Not verified, fx with its newer version) and the dialog lists what
   wantsUpdate() takes (Providers.tsx: not an instance, has an update command, no compatibility warning, newer): Claude Code and Codex, in list order, with "fx has no installer Orbyn recognises." as the skipped line
   (UpdateAll.tsx skippedNoInstaller). Frame ids are unchanged; no frame is added or removed.
Idempotent: does nothing when updateall-confirm names fx as skipped and no frame has "Where it runs". `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

LIB = ['workflow-detail', 'workflow-insert', 'workflow-run', 'workflow-run-error', 'workflow-run-result', 'shipped-workflow-run-confirm-source', 'shipped-workflow-run-confirm-env',
       'shipped-workflow-run-confirm-env-many', 'shipped-workflow-run-confirm-cancel', 'shipped-workflow-run-confirm-unreadable', 'workflow-readonly']
UPD = ['updateall-confirm', 'updateall-narrow']


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


done_lib = [('Where it runs' not in sec(out, s).group(0)) for s in LIB]
done_upd = ['fx has no installer Orbyn recognises' in sec(out, 'updateall-confirm').group(0), 'fx has no installer Orbyn recognises' in sec(out, 'updateall-narrow').group(0)]
if all(done_lib) and all(done_upd):
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(done_lib) and not any(done_upd), 'partly applied'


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


# ================================================================ 1. the Library item page
NOTE = 'style="font-size:12px;color:var(--t3)"'
CODE = 'style="font:11.5px var(--mono);color:var(--t2)"'
PILL = lambda text: '<span class="st" style="height:20px">%s</span>' % text
SRC_PERSONAL = '<div class="pe-sub" %s>Only on this computer. Not in the repository.</div>' % NOTE
SRC_REPO = '<div class="pe-sub" %s>From this repository’s <code %s>.orbyn/</code> %s Orbyn reads it and never writes it.</div>' % (NOTE, CODE, PILL('Read-only'))
ACK = '<div class="pe-sub" %s role="note">This command came from outside this device. Its next run asks you to confirm first.</div>' % NOTE
RUN_FIRST = '<div class="pe-sub" %s>Run needs a copy in Personal first: a run starts a library item, not a file.</div>' % NOTE
BTNS_PERSONAL = ('<div class="pe-btns"><span class="btn">Run…</span><span class="ghost">Insert into the terminal line</span><span class="ghost">Insert into the composer</span>'
                 '<span class="ghost">%s Copy the command</span><span class="ghost">%s Edit</span><span class="ghost">%s Delete</span></div>') % (svg('i-copy'), svg('i-edit'), svg('i-trash'))
BTNS_REPO = '<div class="pe-btns"><span class="btn">Copy to Personal</span></div>'


def env_line(names):
    return '<div class="pe-sub" %s>Environment: %s. Applied by the run; values stay hidden.</div>' % (NOTE, ', '.join(names))


def tail_of(t):
    """The part of the page from 'Where it runs' to the end of the button row: what the app does not draw."""
    a = t.index('<div class="pe-fld"><span>Where it runs</span>')
    b = t.index('</div></div></aside>', a)
    assert t.count('<div class="pe-fld"><span>Where it runs</span>') == 1 and t.count('</div></div></aside>') == 1
    return a, b


def page(t, tail, pill=None):
    a, b = tail_of(t)
    t = t[:a] + tail + t[b:]
    if pill:
        t = once(t, '<div class="pe-h3">Test one package</div>', '<div class="pe-h3" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">Test one package %s</div>' % PILL(pill))
    return t


PERSONAL = SRC_PERSONAL + BTNS_PERSONAL
FROM_REPO_COPY = SRC_PERSONAL + ACK + BTNS_PERSONAL
REPO = SRC_REPO + BTNS_REPO + RUN_FIRST
ENV8 = ['staging', 'aws-dev', 'db-readonly', 'stripe-test', 'sentry', 'ci-cache', 'feature-flags', 'release-notes']

ENV_NOTE = ' The page behind is a Personal item: Run… is on a Personal item’s page, and a repo item has only Copy to Personal.'

# workflow-detail: a repo item
edit('workflow-detail', lambda t: p_of(page(t, REPO), lambda p: (
    'A workflow’s page shows its name and description, the command with its parameters marked as <code>{{name}}</code>, a table of the parameters (name, type, default, whether required) and where it comes from. '
    'This one comes from the repo, so it is read-only: the line says it is read from this repository’s <code>.orbyn/</code> and that Orbyn never writes it. Its one action is Copy to Personal, which makes a copy on this computer '
    'that can be edited and run; a line under it says Run needs a copy in Personal first. The page has no “where it runs” line and no last run (the last run of a workflow is planned, not built), and a repo item has no Insert. '
    'A workflow in Personal says “Only on this computer. Not in the repository.” and has Run…, Insert into the terminal line, Insert into the composer, Copy the command, Edit and Delete (workflow-run).')))

# workflow-insert: a Personal item and the Use dialog
INSERT_WHY = (
    'Insert into the composer and Insert into the terminal line are two buttons on a Personal workflow’s page, beside Run…; there is no menu. Each opens the form Run opens, titled <b>Use “name”</b>: a field for each parameter, '
    'the exact command the service built, and a main button named for the mode (here Insert into the composer). Into the composer the text is added to the draft, after what is already there, and the form says '
    '“Added to your message. You can still edit it; nothing is sent.” Into the terminal line it is typed with no Enter (the form says so) and a command of more than one line is refused for that mode. '
    'Copy the command copies the text. Nothing runs.')


def insert_page(t):
    t = page(t, PERSONAL)
    m = re.search(r'<div class="menu" role="menu" aria-label="Insert".*?</div></div>(?=</main>)', t, re.S)
    assert m and m.group(0).count('role="menuitem"') == 3
    run = sec(out, 'workflow-run').group(0)
    d = re.search(r'<div class="scrim"><div class="dlg" role="dialog" aria-label="Run “Test one package”".*?</div></div>(?=</main>)', run, re.S)
    assert d
    dlg = d.group(0)
    dlg = once(dlg, 'aria-label="Run “Test one package”"', 'aria-label="Use “Test one package”"')
    dlg = once(dlg, '<h4>Run “Test one package”</h4>', '<h4>Use “Test one package”</h4>')
    dlg = re.sub(r'<p class="sc-hint">.*?</p>', '', dlg, count=1, flags=re.S)
    dlg = once(dlg, '<span class="btn">' + svg('i-play') + 'Run</span>', '<span class="btn">Insert into the composer</span>')
    return t[:m.start()] + dlg + t[m.end():]


edit('workflow-insert', lambda t: p_of(insert_page(t), lambda p: INSERT_WHY))

# the run dialog frames: a Personal item behind the dialog
edit('workflow-run', lambda t: p_of(page(t, PERSONAL), lambda p: p + ENV_NOTE))
edit('workflow-run-error', lambda t: p_of(page(t, PERSONAL), lambda p: p + ENV_NOTE))
edit('workflow-run-result', lambda t: p_of(page(t, PERSONAL), lambda p: once(p, 'The Library page keeps showing the last run.', 'The Library page does not show the last run: that is planned, not built.')))
edit('shipped-workflow-run-confirm-source', lambda t: p_of(page(t, FROM_REPO_COPY, pill='From repo'), lambda p: p + ' The page behind is the Personal copy of a repo command: a From repo pill and the note that its next run asks for confirmation.'))
edit('shipped-workflow-run-confirm-env', lambda t: p_of(page(t, env_line(['staging']) + PERSONAL), lambda p: p + ' The page behind lists the set by name under Environment; its values stay hidden.'))
edit('shipped-workflow-run-confirm-env-many', lambda t: p_of(page(t, env_line(ENV8) + FROM_REPO_COPY, pill='From repo'), lambda p: p + ' The page behind is the Personal copy of a repo command with its eight sets listed by name.'))
edit('shipped-workflow-run-confirm-cancel', lambda t: p_of(page(t, PERSONAL), lambda p: p + ENV_NOTE))
edit('shipped-workflow-run-confirm-unreadable', lambda t: p_of(page(t, PERSONAL), lambda p: p + ENV_NOTE))


def readonly(t):
    t = page(t, REPO)
    t = once(t, '<h2>Library: another worktree’s items</h2>', '<h2>Library: another worktree’s items<span class="sbb-label">Planned</span></h2>')
    t = once(t, 'Insert, Copy and Copy to Personal work; Run is off.', 'Copy to Personal works; Run is not offered here.')
    return p_of(t, lambda p: (
        'Planned, not built: the app lists another worktree’s items as not drawn (LibraryPanel.tsx). The idea is to show another worktree’s <code>.orbyn/</code> items, for example to copy one to Personal. '
        'Like the repo’s own items they are read-only, and the page is a repo item’s page: Copy to Personal is its one action. The banner says whose they are and offers “Start a thread here”, which is the way to run them in that worktree.'))


edit('workflow-readonly', readonly)

# ================================================================ 2. Update all
ROW = '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span><span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span>%s</span></div>'
OPEN = '<span class="ghost sm">Open</span>'
READY = '<span class="st ok"><i class="sd"></i>Ready</span>'
NOTV = '<span class="st "><i class="sd"></i>Not verified</span>'
UNMG = '<span class="st "><i class="sd"></i>Unmanaged</span>'
upd = lambda v: '<span class="st info"><i class="sd"></i>Update %s</span>' % v


def row(mark, name, sub, pills, act=''):
    return ROW % (mark, name, sub, pills, act)


def old_row(t, mark, name):
    pat = (r'<div class="tr" style="grid-template-columns:28px minmax\(0,1fr\) auto auto"><span><span class="pl" style="background:var\(--sel\);color:var\(--t1\)">%s</span></span>'
           r'<span><b style="font-weight:400;color:var\(--t1\)">%s</b>.*?<span class="ghost sm">Open</span></span></div>') % (re.escape(mark), re.escape(name))
    ms = list(re.finditer(pat, t, re.S))
    assert len(ms) == 1 and ms[0].group(0).count('<div class="tr"') == 1, (name, len(ms))
    return ms[0]


def swap_row(t, mark, name, new):
    m = old_row(t, mark, name)
    return t[:m.start()] + new + t[m.end():]


FX_NOTE = 'Its Auto mode is described as writing without asking.'
OLD_LOG = ('<div class="pa-log"><span><b>Codex</b> 0.166.0 → 0.167.0</span><span>npm install -g @openai/codex@latest</span><span style="margin-top:6px"><b>Claude Code</b> 2.1.318 → 2.1.319</span>'
           '<span>brew upgrade claude-code</span></div><p style="font-size:12px">Skipped: Goose has no installer Orbyn recognises.</p>')
NEW_LOG = ('<div class="pa-log"><span><b>Claude Code</b> 2.1.318 → 2.1.319</span><span>brew upgrade claude-code</span><span style="margin-top:6px"><b>Codex</b> 0.166.0 → 0.167.0</span>'
           '<span>npm install -g @openai/codex@latest</span></div><p style="font-size:12px">Skipped: fx has no installer Orbyn recognises.</p>')


def updateall(t, more):
    t = swap_row(t, 'C', 'Claude Code · Personal', row('C', 'Claude Code', '2.1.318 · 2.1.319 is available', upd('2.1.319'), OPEN))
    t = swap_row(t, 'G', 'Goose', row('G', 'Goose', 'via ACP', READY))
    t = swap_row(t, 'Cu', 'Cursor', row('Cu', 'Cursor', 'Not verified on a real install.', READY + NOTV))
    t = swap_row(t, 'fx', 'fx', row('fx', 'fx', FX_NOTE, upd('0.9.2') + UNMG + NOTV))
    t = once(t, OLD_LOG, NEW_LOG)
    return p_of(t, lambda p: p + more)


edit('updateall-confirm', lambda t: updateall(t, (
    ' The dialog lists only the engines the service updates: not an instance, with an installer, newer, and no compatibility warning (Claude Code and Codex here), in list order. '
    'An engine that is newer but has no installer is named under Skipped: fx. The rows behind read as the Providers list does (Goose “via ACP” and Ready, Cursor Ready and Not verified, fx with its newer version and Unmanaged).')))
edit('updateall-narrow', lambda t: updateall(t, ' The rows behind and the dialog list are those of updateall-confirm.'))

# ================================================================ write
assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', src))
for sid in LIB:
    assert 'Where it runs' not in sec(out, sid).group(0) and 'Last run' not in sec(out, sid).group(0), sid
    assert sec(out, sid).group(0).count('<div') == sec(out, sid).group(0).count('</div>'), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place' % (OUT, len(LIB) + len(UPD)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place (%d Library, %d Update all)' % (len(LIB) + len(UPD), len(LIB), len(UPD)))
