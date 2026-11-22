#!/usr/bin/env python3
"""Engineer page: per-repository pull request screens for multi-repository threads, redrawn from the merged app code (#1095, #1096).

Read against the app (read only, repo/orbyn-engineering): web/src/features/repos/{RepoGitMenu.tsx,RepoPullDialogs.tsx,ReposChip.tsx,ActionDialog.tsx,repos.css,api.ts,contract.ts,model.ts},
web/src/features/panels/diff/ChangedFiles.tsx, web/src/features/pulls/detail/MergeDialog.tsx, web/src/features/thread/PullChip.tsx, web/src/features/pulls/model/pullStore.ts, web/src/api/pulls.ts,
web/src/ui/Menu.tsx, docs/multi-repo.md ("As built: pull requests and removal"), commits af27d553f (#1095), 50930cf3f (#1096), 932ab01ab (remove button on the first line).

What the code says:
- The repository's Git menu (on its group in Changes) names the repository's own pull request (ThreadRepo.pull_request: the open one with the highest number, else the latest) as a row that cannot be chosen, with its state
  (Open, Merged or Closed). While it is open the menu offers Review... and Merge... in place of Create pull request...; a merged or closed one is named and Create pull request... returns. The primary and the other
  repositories have the same menu: only the requests differ (repo_id is left out for the primary). Not trusted: Commit, Push, Review, Merge and Create are off with a tooltip.
- The merge and review dialogs of this menu call the pull request routes directly: a failure (a 404 or 409 too) is shown in the dialog, unlike Commit, Push and Create pull request, whose 404 and 409 are answered by a toast or the trust prompt.
- RepoMergeDialog has no Remove agent credits switch and sends no remove_agent_credits (credits follow the account setting). The live switch is in the project's MergeDialog (the primary repository's pull request page).
- The header PR chip and its list (PullChip, pullStore) read the thread's links without repo_id: the primary repository only. Watch is per thread and number, primary only; a non-primary watch is not built (docs/multi-repo.md "Not done").
- The Repos popover: the remove button is on the row's first line (after the counts), on every row but the primary's; the task folder line is absent until the folder is read; the chip shows only with two or more repositories.

14 frames added (multirepo-pr-*); three captions corrected (t3gap-repos-thread-popover, t3gap-repos-merge-error, t3gap-repos-git-menu-untrusted) and one shared rule (.sc-row: remove button on the first line).
Idempotent: does nothing when multirepo-pr-menu-open exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

MENUS = ['multirepo-pr-menu-open', 'multirepo-pr-menu-merged', 'multirepo-pr-menu-closed', 'multirepo-pr-menu-untrusted-open']
DIALOGS = ['multirepo-pr-review-planner', 'multirepo-pr-merge-planner']
TOASTS = ['multirepo-pr-toast-push-failed', 'multirepo-pr-toast-not-found', 'multirepo-pr-toast-not-trusted', 'multirepo-pr-toast-trusted']
POPS = ['multirepo-pr-popover-three', 'multirepo-pr-popover-no-task', 'multirepo-pr-popover-add-menu']
PLANNED = ['multirepo-pr-watch-planned']
NEW = MENUS + DIALOGS + TOASTS + POPS + PLANNED
assert len(NEW) == 14

if 'id="multirepo-pr-menu-open"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def balanced_div(t, start):
    assert t.startswith('<div', start)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def app_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">') + len('<div class="stage">')
    e = balanced_div(s, a)
    assert s[e:] == '</div></section>', sid
    return s[a:e]


def split_el(app, marker):
    assert app.count(marker) == 1, (marker, app.count(marker))
    i = app.index(marker)
    j = balanced_div(app, i)
    return app[:i], app[i:j], app[j:]


n_before = len(re.findall(r'<section id=', src))


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def frame(sid, title, label, caption, body):
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p><div class="stage">%s</div></section>' % (sid, title, label, caption, body)


# ---------------------------------------------------------------- base pages (taken from existing frames, so every shell piece stays the same)
MENU_PAGE = app_of('t3gap-repos-git-menu-pr')
M_PRE, _M_OLD, M_POST = split_el(MENU_PAGE, '<div class="menu')
TOAST_PAGE = app_of('t3gap-repos-merge-done')
T_PRE, _T_OLD, T_POST = split_el(TOAST_PAGE, '<div class="toast')
assert T_PRE == M_PRE and T_POST == M_POST
DLG_PAGE = app_of('t3gap-repos-review-dialog')
D_PRE, _D_OLD, D_POST = split_el(DLG_PAGE, '<div class="scrim">')
assert D_PRE == M_PRE and D_POST == M_POST
POP_PAGE = app_of('t3gap-repos-thread-popover')
P_PRE, POP_OLD, P_POST = split_el(POP_PAGE, '<div class="prpop')
WATCH_PAGE = app_of('thread-prs-watch')
_W_PRE, WATCH_OLD, _W_POST = split_el(WATCH_PAGE, '<div class="prpop')

SAMPLE = 'Names, numbers, branches and messages in the frame are samples.'
BUILT = 'Built in app #1095 and #1096 (RepoGitMenu).'
CHIP = ('The header’s PR chip counts only the primary repository’s links (PR 1 is #142 in orbyn-engineering): a pull request of another repository is named in its Git menu and nowhere else in the thread today. '
        'There is no pull request page for it either (the pulls page is keyed by project); watching it is Planned (multirepo-pr-watch-planned). ')


# ---------------------------------------------------------------- the Git menu of a non-primary repository
def mi(icon, label, off=False, extra=''):
    return '<div class="mi" role="menuitem"%s%s>%s%s%s</div>' % (' aria-disabled="true"' if off else '', ' style="opacity:.45"' if off else '', svg(icon), label, extra)


def pr_row(number, state):
    return ('<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.78">%sPull request #%d<span style="margin-left:auto;color:var(--t3);font-size:12px">%s</span></div>' % (svg('i-pr'), number, state))


def git_menu(items, top=328):
    return ('<div class="menu" role="menu" aria-label="Git menu for orbyn-planner" style="right:20px;top:%dpx;width:260px"><div class="grp" style="padding:6px 9px 3px;text-transform:none">orbyn-planner · fix/login</div>%s</div>'
            % (top, ''.join(items)))


def menu_open(trusted=True):
    off = not trusted
    return [mi('i-check2', 'Commit…', off), mi('i-up', 'Push', off), pr_row(31, 'Open'), mi('i-eye', 'Review…', off), mi('i-git', 'Merge…', off)]


def menu_after(state):
    return [mi('i-check2', 'Commit…'), mi('i-up', 'Push'), pr_row(31 if state == 'Merged' else 29, state), mi('i-pr', 'Create pull request…')]


new_html = {}
new_html['multirepo-pr-menu-open'] = frame(
    'multirepo-pr-menu-open', 'Thread across repositories: another repository’s open pull request', 'Beta',
    'Beta. The Git menu of orbyn-planner, which is not the project’s own repository, with an open pull request. The menu is the same as the primary’s; only its requests differ (every one carries the repository’s id, which is left out for the primary). '
    'It names the pull request in a row that cannot be chosen, “Pull request #31” with its state, Open, and offers Review… and Merge… in place of Create pull request…. Commit… and Push stay. Each item acts on this repository’s pull request only. '
    + CHIP + BUILT + ' ' + SAMPLE,
    M_PRE + git_menu(menu_open()) + M_POST)
new_html['multirepo-pr-menu-merged'] = frame(
    'multirepo-pr-menu-merged', 'Thread across repositories: another repository’s merged pull request', 'Beta',
    'Beta. When the repository has no open pull request, the menu names its latest one. Here #31 was merged: the row reads Merged, Review… and Merge… are gone and Create pull request… returns, so another can be opened from the thread’s branch. '
    'The same holds for the primary repository. ' + BUILT + ' ' + SAMPLE,
    M_PRE + git_menu(menu_after('Merged')) + M_POST)
new_html['multirepo-pr-menu-closed'] = frame(
    'multirepo-pr-menu-closed', 'Thread across repositories: another repository’s closed pull request', 'Beta',
    'Beta. A pull request closed without merging is named the same way, with the state Closed, and Create pull request… returns. The menu shows no checks, no title and no link: the row’s tooltip is the pull request’s title, and it opens nothing. ' + BUILT + ' ' + SAMPLE,
    M_PRE + git_menu(menu_after('Closed')) + M_POST)
new_html['multirepo-pr-menu-untrusted-open'] = frame(
    'multirepo-pr-menu-untrusted-open', 'Thread across repositories: a pull request in a repository that is not trusted', 'Beta',
    'Beta. A repository that is not trusted keeps its pull request row, but Commit…, Push, Review… and Merge… are off, with the tooltip “This repository is not trusted. Trust it in the project’s settings first.”, and nothing is sent. '
    'The pull request row is off in every state. ' + BUILT + ' ' + SAMPLE,
    M_PRE + git_menu(menu_open(False)) + M_POST)


# ---------------------------------------------------------------- the dialogs for orbyn-planner's pull request
def sel(label, value):
    return ('<div class="form" style="width:auto"><label>%s</label><div class="field" style="height:36px;display:flex;align-items:center;justify-content:space-between;padding:0 12px;color:var(--t1)"><span>%s</span>%s</div></div>'
            % (label, value, svg('i-down')))


def dlg(title, body, confirm):
    return ('<div class="scrim"><div class="dlg" style="width:480px" role="dialog" aria-label="%s"><h4>%s</h4>%s<div class="acts"><span class="ghost" role="button">Cancel</span><span class="btn" role="button">%s</span></div></div></div>'
            % (title, title, body, confirm))


CBX_ON = '<span style="display:inline-flex"><span class="cbx on">%s</span></span>' % svg('i-check2')
review_body = (sel('Review', 'Request changes') +
               '<div class="form" style="width:auto"><label>Note</label><div class="field" style="height:auto;min-height:72px;display:flex;align-items:flex-start;padding:8px 12px;color:var(--t1)"><span>The feed needs a time zone before it ships.</span></div></div>'
               '<span class="t3" style="font-size:12.5px">Reviews pull request #31 in orbyn-planner only.</span>')
new_html['multirepo-pr-review-planner'] = frame(
    'multirepo-pr-review-planner', 'Review pull request: another repository, ready to send', 'Beta',
    'Beta. Review… on orbyn-planner’s pull request #31, with Request changes chosen and a note: Submit review is on. A comment or requested changes needs a note; Approve does not (t3gap-repos-review-dialog shows it off). '
    'One press is one write to the thread’s review route with this repository’s id, and it sends no inline comments. When it succeeds the dialog closes, the forge is asked again for this repository’s links and the Changes list reads again. '
    'A failure, a 404 or 409 included, is shown in red under the line in the service’s own words and the dialog stays open (t3gap-repos-review-error). ' + BUILT + ' ' + SAMPLE,
    D_PRE + dlg('Review pull request #31 in orbyn-planner', review_body, 'Submit review') + D_POST)
merge_body = (sel('Merge method', 'Rebase and merge') +
              '<div class="chk" style="min-height:30px">%s<span style="color:var(--t1);font-size:13px">Delete the branch</span></div>' % CBX_ON +
              '<span class="t3" style="font-size:12.5px">Merges now, in orbyn-planner only. Credit lines follow your account setting.</span>')
new_html['multirepo-pr-merge-planner'] = frame(
    'multirepo-pr-merge-planner', 'Merge pull request: another repository, rebase and delete the branch', 'Beta',
    'Beta. Merge… on orbyn-planner’s pull request #31 with Rebase and merge and Delete the branch chosen. The merge is sent now (never as auto-merge) to the thread’s merge route with this repository’s id. '
    'This dialog has no Remove agent credits switch and sends no per-merge choice, so credit lines follow the account setting, as its last line says. The live switch is in the project’s own merge dialog, the primary repository’s pull request page '
    '(pr-detail-merge-dialog-credits-readonly, -readonly-on and shipped-merge-credits-*); no page exists for another repository’s pull request. Busy and failure states are as in t3gap-repos-merge-busy and -error. ' + BUILT + ' ' + SAMPLE,
    D_PRE + dlg('Merge pull request #31 in orbyn-planner', merge_body, 'Merge') + D_POST)


# ---------------------------------------------------------------- notices
def toast(text):
    return '<div class="toast" role="status"><span>%s</span><span class="ta"><span class="ghost sm">Dismiss</span></span></div>' % text


new_html['multirepo-pr-toast-push-failed'] = frame(
    'multirepo-pr-toast-push-failed', 'Thread across repositories: a push that failed', 'Beta',
    'Beta. Push is the one item that writes at once, with no dialog, and one click is one write. If the service refuses it a notice says “Couldn’t push orbyn-planner.” followed by the service’s own words; the second sentence here is a sample. '
    'A success shows no notice: the Changes list reads again. Commit and Create pull request fail inside their own dialog instead. ' + BUILT + ' ' + SAMPLE,
    T_PRE + toast('Couldn’t push orbyn-planner. The remote refused the push: the branch is protected.') + T_POST)
new_html['multirepo-pr-toast-not-found'] = frame(
    'multirepo-pr-toast-not-found', 'Thread across repositories: the repository is no longer in the thread', 'Beta',
    'Beta. If the service answers a Commit, Push or Create pull request with 404 (for example the repository was removed from the thread in another window), its dialog closes and a notice says “orbyn-planner isn’t one of this thread’s repositories.” '
    'Review and Merge do not take this path: their dialogs stay open with the service’s message. ' + BUILT + ' ' + SAMPLE,
    T_PRE + toast('orbyn-planner isn’t one of this thread’s repositories.') + T_POST)
new_html['multirepo-pr-toast-not-trusted'] = frame(
    'multirepo-pr-toast-not-trusted', 'Thread across repositories: not trusted, no way to prompt', 'Beta',
    'Beta. If the service answers Commit, Push or Create pull request with 409 repo_untrusted, the app asks the project for its repository list and opens the Trust this folder prompt (t3gap-repos-trust). '
    'When the list cannot be read or holds no row for the repository, the dialog closes and this notice says to trust it in the project’s settings first. ' + BUILT + ' ' + SAMPLE,
    T_PRE + toast('orbyn-planner is not trusted. Trust it in the project’s settings first.') + T_POST)
new_html['multirepo-pr-toast-trusted'] = frame(
    'multirepo-pr-toast-trusted', 'Thread across repositories: trusted from the prompt', 'Beta',
    'Beta. After Trust folder in that prompt, the notice says “Trusted orbyn-planner. Run the action again.” The action that was refused is not repeated: the person chooses it again from the Git menu. ' + BUILT + ' ' + SAMPLE,
    T_PRE + toast('Trusted orbyn-planner. Run the action again.') + T_POST)


# ---------------------------------------------------------------- the Repos popover
def x_btn(name):
    return '<span class="icb" role="button" tabindex="0" aria-label="Remove %s from this thread" title="Remove %s from this thread">%s</span>' % (name, name, svg('i-x'))


def row(name, plus, minus, trusted=True, remove=True):
    return ('<li class="sc-row"><span class="sc-name">%s</span><span class="sc-counts"><span aria-label="added">+%d <span class="r">−%d</span></span></span><code class="sc-br">fix/login</code>'
            '<span class="pillx%s">%s</span>%s</li>' % (name, plus, minus, '' if trusted else ' amber', 'Trusted' if trusted else 'Not trusted', x_btn(name) if remove else ''))


m = re.search(r'<ul class="sc-rows">.*?</ul>', POP_OLD, re.S)
assert m
OLD_ROWS = m.group(0)
assert OLD_ROWS.count('<li class="sc-row">') == 2 and OLD_ROWS.count('class="icb"') == 1
TASK = re.search(r'<div class="sc-task".*?</div>', POP_OLD, re.S).group(0)
assert TASK.count('<div') == 1 and 'Task folder' in TASK
HEAD2 = '<div class="sc-head">Working in 2 repositories</div>'
assert POP_OLD.count(HEAD2) == 1 and POP_OLD.count('2 of 8 repositories') == 1


def popover_with(rows_html, head, task):
    p = POP_OLD.replace(OLD_ROWS, '<ul class="sc-rows">%s</ul>' % rows_html, 1).replace(HEAD2, '<div class="sc-head">%s</div>' % head, 1)
    p = p.replace(TASK, task, 1)
    return p


# three repositories: one more group in Changes, the total follows
DOCS_GROUP = ('<div role="group" aria-label="orbyn-docs changes"><div style="display:flex;align-items:center;gap:8px;padding:8px 8px 3px;min-width:0"><b style="font-weight:500;color:var(--t1);font-size:12.5px;flex:none">orbyn-docs</b>'
              '<span class="mono t3" style="font-size:11.5px">fix/login</span><span class="num" style="margin-left:auto">+1 <span class="r">−0</span></span><span class="icb" role="button" aria-haspopup="menu" aria-label="Git actions for orbyn-docs" '
              'title="Git actions for orbyn-docs">%s</span></div><div class="fli"><span class="xm m">M</span><span class="nm">README.md</span><span class="num">+1 −0</span></div></div>' % svg('i-more'))
SEAM = '<span class="num">+3 −0</span></div></div></div><div class="fh2">'
TOTAL = '<span class="num x2n">+7 <span class="r">−3</span></span>'
assert P_PRE.count(TOTAL) == 1 and P_PRE.count(SEAM) == 1
POP3_PRE = P_PRE.replace(TOTAL, '<span class="num x2n">+8 <span class="r">−3</span></span>', 1).replace(SEAM, '<span class="num">+3 −0</span></div></div>' + DOCS_GROUP + '</div><div class="fh2">', 1)
assert POP3_PRE.count('orbyn-docs changes') == 1 and POP3_PRE.count('Repos 2') == 1
POP3_PRE = POP3_PRE.replace('Repos 2', 'Repos 3', 1)
POP3_TASK = TASK.replace('threads/th_8f21', 'threads/th_8f21', 1).replace('2 of 8 repositories', '3 of 8 repositories', 1)
assert POP3_TASK != TASK
rows3 = row('orbyn-engineering', 4, 3, remove=False) + row('orbyn-planner', 3, 0) + row('orbyn-docs', 1, 0, trusted=False)
new_html['multirepo-pr-popover-three'] = frame(
    'multirepo-pr-popover-three', 'Thread across repositories: the Repos popover with three repositories', 'Beta',
    'Beta. One row per repository. The name and the lines it changed are on the first line, with the Remove button (×) after them on every row but the project’s own, which has none; the thread’s branch and the trust state are on the second line (the button moved to the first line in app commit 932ab01ab). '
    'A repository that is not trusted says Not trusted and keeps its × (orbyn-docs here); its Git menu runs nothing (multirepo-pr-menu-untrusted-open). The chip reads Repos 3 and the Changes list has a group for each repository. '
    'Remove asks first (shipped-repos-remove-confirm). ' + SAMPLE,
    POP3_PRE + popover_with(rows3, 'Working in 3 repositories', POP3_TASK) + P_POST)
new_html['multirepo-pr-popover-no-task'] = frame(
    'multirepo-pr-popover-no-task', 'Thread across repositories: the Repos popover before the task folder is read', 'Beta',
    'Beta. The task folder line is drawn only once the folder has been read. While it is being read, or when the service has no folder route for the thread, the line is simply absent, and so is its “n of 8 repositories” count; the rows and the Add line are unchanged. '
    'There is no empty, loading or error popover: the Repos chip shows only when the thread’s list has two or more repositories, so while that list loads, or after a failed read, there is no chip. ' + SAMPLE,
    P_PRE + popover_with(row('orbyn-engineering', 4, 3, remove=False) + row('orbyn-planner', 3, 0), 'Working in 2 repositories', '') + P_POST)
ADD_MENU = ('<div class="menu" role="menu" aria-label="Repositories" style="left:85px;top:ADDTOPpx;width:200px;z-index:41">'
            '<div class="mi" role="menuitem">orbyn-docs</div><div class="mi" role="menuitem">orbyn-site</div></div>')
POP_ADD = popover_with(row('orbyn-engineering', 4, 3, remove=False) + row('orbyn-planner', 3, 0), 'Working in 2 repositories', TASK)
new_html['multirepo-pr-popover-add-menu'] = frame(
    'multirepo-pr-popover-add-menu', 'Thread across repositories: adding a repository', 'Beta',
    'Beta. Add a repository to this thread… opens a menu above the button, listing by name the project’s trusted repositories that are not in the thread yet (a folder that is not trusted, or a clone still running, never appears). '
    'Choosing one is one write: the thread gets a worktree for it on the thread’s branch, the folder and the list are read again and the Remove button appears on the new row. A refusal shows a notice, “Couldn’t add it.” and the service’s words. '
    'The button is off, with a tooltip, when no such repository is left or the thread already has 8. ' + SAMPLE,
    P_PRE + POP_ADD + '<!--ADD-->' + P_POST)

# ---------------------------------------------------------------- Planned: watching another repository's pull request
WROWS = [WATCH_OLD[m.start():balanced_div(WATCH_OLD, m.start())] for m in re.finditer(r'<div class="prr"', WATCH_OLD)]
assert len(WROWS) == 3, len(WROWS)
r142 = [r for r in WROWS if 'aria-label="#142 ' in r][0]
r57 = [r for r in WROWS if 'aria-label="#57 ' in r][0]
assert 'tgl on' in r142
r31 = r57.replace('#57 Footer links', '#31 Add the feed time zone').replace('<span class="n">#57</span><b>Footer links</b>', '<span class="n">#31</span><b>Add the feed time zone</b>')
r31 = r31.replace('<span class="t3">Draft</span> <span class="cks">No checks</span><span class="mono">orbyn-engine · fix/footer</span>',
                  '<span class="pillx">Open</span> <span class="t2">Ready to merge</span> <span class="cks ok">%s4 of 4 checks passed</span><span class="mono">orbyn-planner · fix/login</span>' % svg('i-check'))
assert 'orbyn-planner · fix/login' in r31 and '#31' in r31 and 'orbyn-engine ' not in r31
r142 = r142.replace('orbyn-engineering · fix/login', 'orbyn-engineering · fix/login')
head = re.search(r'<div class="ph0">[^<]*</div>', WATCH_OLD).group(0)
tail_i = WATCH_OLD.index('<div role="button" tabindex="0" aria-label="Link a pull request"')
WATCH_NEW = WATCH_OLD[:WATCH_OLD.index(head)] + '<div class="ph0">2 linked pull requests</div>' + r142 + r31 + WATCH_OLD[tail_i:]
CHIP_OLD = 'PR 1<span class="d red"></span>'
assert M_PRE.count(CHIP_OLD) == 1
new_html['multirepo-pr-watch-planned'] = frame(
    'multirepo-pr-watch-planned', 'Thread across repositories: watching another repository’s pull request', 'Planned',
    'Planned design: nothing on this frame is built for another repository. Today the header’s PR chip and its list read the primary repository’s links only, and Watch is kept per thread and number for the primary: the service watches only that repository '
    '(docs/multi-repo.md, “Not done”), so a pull request of orbyn-planner is not listed here and has no Watch switch. The idea: the list also holds the pull requests of the thread’s other repositories, each named by its repository, with the same Watch switch '
    'and the same notices; the chip counts them (PR 2). The rows are the built ones (PullChip). ' + SAMPLE,
    M_PRE.replace(CHIP_OLD, 'PR 2<span class="d red"></span>', 1) + WATCH_NEW + M_POST)


# ---------------------------------------------------------------- existing sections: three captions and the shared popover row rule
EDITS = [
    ('.sc-row{display:grid;grid-template-columns:minmax(0,1fr) auto;', '.sc-row{display:grid;grid-template-columns:minmax(0,1fr) auto auto;'),
    ('.sc-row .pillx{grid-row:2;justify-self:start}', '.sc-row .pillx{grid-row:2;justify-self:start}\n.sc-row>.icb{grid-row:1;grid-column:3}'),
    (' In the app today the × sits on its own third line at the left of the row, under the branch (the row is a two-column grid and the button is the fifth cell).',
     ' The × sits on the row’s first line, after the line counts; the branch and the trust state are on the second line (app commit 932ab01ab). More states: multirepo-pr-popover-three, -no-task and -add-menu.'),
    ('A 404 closes the dialog and says the repository is not one of the thread’s repositories, and a 409 repo_untrusted closes it and opens the Trust this folder prompt.',
     'Every failure is shown this way, a 404 or a 409 too: unlike Commit, Push and Create pull request (multirepo-pr-toast-not-found, -not-trusted), the merge and review dialogs call the pull request route directly and have no separate answer for a repository that is no longer the thread’s or is not trusted.'),
    ('If the service finds a repository untrusted when an action runs (409), the shared Trust this folder prompt opens instead.',
     'If the service finds a repository untrusted when Commit, Push or Create pull request runs (409), the shared Trust this folder prompt opens instead (multirepo-pr-toast-not-trusted when it cannot). Review and Merge are off while the app knows the repository is not trusted; a refusal the service gives anyway is shown in their dialog.'),
]
for old, new in EDITS:
    out = once(out, old, new)

# ---------------------------------------------------------------- place
# the add-menu sits above its button (offset measured in the browser)
ADD_TOP = 216
k = 'multirepo-pr-popover-add-menu'
assert new_html[k].count('<!--ADD-->') == 1
new_html[k] = new_html[k].replace('<!--ADD-->', ADD_MENU.replace('ADDTOP', str(ADD_TOP)), 1)
FIRST_AFTER = 't3gap-repos-git-phone'


def place(after_sid, sids):
    global out
    mm = sec(out, after_sid)
    out = out[:mm.end()] + ''.join('\n' + new_html[s] for s in sids) + out[mm.end():]


place(FIRST_AFTER, NEW)

TOC = {
    'multirepo-pr-menu-open': 'Repository menu: another repository’s open pull request',
    'multirepo-pr-menu-merged': 'Repository menu: merged pull request',
    'multirepo-pr-menu-closed': 'Repository menu: closed pull request',
    'multirepo-pr-menu-untrusted-open': 'Repository menu: not trusted, with a pull request',
    'multirepo-pr-review-planner': 'Review pull request: another repository',
    'multirepo-pr-merge-planner': 'Merge pull request: another repository',
    'multirepo-pr-toast-push-failed': 'Repository notice: a push that failed',
    'multirepo-pr-toast-not-found': 'Repository notice: no longer in the thread',
    'multirepo-pr-toast-not-trusted': 'Repository notice: not trusted',
    'multirepo-pr-toast-trusted': 'Repository notice: trusted',
    'multirepo-pr-popover-three': 'Repos popover: three repositories',
    'multirepo-pr-popover-no-task': 'Repos popover: before the task folder is read',
    'multirepo-pr-popover-add-menu': 'Repos popover: adding a repository',
    'multirepo-pr-watch-planned': 'Watching another repository’s pull request (Planned)',
}
assert set(TOC) == set(NEW)
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])
anchor = '<a href="#%s">Phone: merge and review a pull request</a>' % FIRST_AFTER
out = once(out, anchor, anchor + ''.join(link(s) for s in NEW))
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ checks and write
assert '<!--ADD-->' not in out
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out, sid
    want = 'Planned' if sid == 'multirepo-pr-watch-planned' else 'Beta'
    assert ('sbb-label">%s</span>' % want) in s, sid
    assert sid.startswith('multirepo-pr-')
# bytes outside the new sections, the TOC links, the count and the five edits are identical
check = out
for sid in NEW:
    check = check.replace('\n' + new_html[sid], '', 1).replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
for old, new in EDITS:
    assert check.count(new) == 1, new[:60]
    check = check.replace(new, old, 1)
assert check == src, 'bytes outside the new frames and the listed edits changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added, %d edits' % (OUT, len(NEW), len(EDITS)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added, %d edits' % (len(NEW), len(EDITS)))
