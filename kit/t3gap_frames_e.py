"""T3 gaps, part E: the Git menu of one repository of a thread, with the Merge pull request and Review pull request dialogs that Engineering 1 built (app PR #947), and the
Changes list grouped by repository. All Beta. Wording is the app's own (web/src/features/repos/RepoGitMenu.tsx): the menu is headed "<repository> · <branch>" and lists Commit…, Push,
then Open pull request, Merge pull request… and Review pull request… when the repository has a pull request, or Create pull request… when it has none (Merge and Review are not there
then). Merge asks for a Method (Merge commit, Squash and merge, Rebase and merge) and sends auto, delete_branch and strip_credits as false for now; Review asks for a Decision
(Comment, Approve, Request changes) and a Comment, required unless the decision is Approve, and sends no line comments. A failure keeps the dialog open and says why; Cancel and the
confirm button are off while the write runs."""
P = 'Beta. '
NOTE = ('Beta: Engineering 4 builds the backend and Engineering 1 the interface. Wording follows the app (RepoGitMenu); names, paths, numbers and messages in the frame are samples.')


def frames(L):
    ic = L.ic
    rt = L.rt
    sd = rt['sd']
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    panel = L.repo_changes_panel(rt['groups'], None, (0, 0))
    chips = rt['repo_chip'] % ('false', ic('layers')) + rt['prs_chip']

    def scene(extra='', pop='', pnl=None, h=700):
        return L.wide(sd, L.thread_main(chips, pop, panel=pnl or panel), height=h, extra=extra)

    # ------------------------------------------------------------------ menus
    def menu(name, branch, items, top):
        rows = ''.join('<div class="mi"%s>%s%s</div>' % (' style="opacity:.45" aria-disabled="true"' if off else '', ic(i), t) for i, t, off in items)
        return ('<div class="menu" role="menu" aria-label="Git menu for %s" style="right:20px;top:%dpx;width:260px"><div class="grp" style="padding:6px 9px 3px;text-transform:none">%s · %s</div>%s</div>'
                % (name, top, name, branch, rows))
    ENG_TOP, PLN_TOP = 232, 328
    pr_items = [('check2', 'Commit…', False), ('up', 'Push', False), ('pr', 'Open pull request', False), ('git', 'Merge pull request…', False), ('eye', 'Review pull request…', False)]
    add('t3gap-repos-git-menu-pr', 'Thread across repositories: a repository with a pull request', 'Beta',
        P + 'When a repository has a pull request its Git menu adds Merge pull request… and Review pull request… after Open pull request (which opens it on the host). Each item acts on this repository’s pull request only. '
        'The menu of a repository without one has neither (see the previous frame: it offers Create pull request… instead). ' + NOTE,
        scene(pop=menu('orbyn-engineering', 'fix/login', pr_items, ENG_TOP)))
    off_items = [('check2', 'Commit…', True), ('up', 'Push', True), ('pr', 'Create pull request…', True)]
    add('t3gap-repos-git-menu-untrusted', 'Thread across repositories: a repository that is not trusted', 'Beta',
        P + 'A repository that is not trusted runs nothing: its Git items are off, with the tooltip “This repository is not trusted. Trust it in the project’s settings first.”, and nothing is sent. If the service finds a repository untrusted when an action runs (409), the shared Trust this folder prompt opens instead. ' + NOTE,
        scene(pop=menu('orbyn-planner', 'fix/login', off_items, PLN_TOP)))

    # ------------------------------------------------------------------ dialogs
    def select(v):
        return '<div class="field" style="height:36px;display:flex;align-items:center;justify-content:space-between;padding:0 12px;color:var(--t1)"><span>%s</span>%s</div>' % (v, ic('down'))

    def textf(v=''):
        return '<div class="field" style="height:36px;display:flex;align-items:center;padding:0 12px;color:var(--t1)">%s</div>' % v

    def dlg(title, fields, hint, confirm, busy=False, error=None, off=False, w=500):
        form = ''.join('<div class="form" style="width:auto"><label>%s</label>%s</div>' % (l, f) for l, f in fields)
        cancel = '<span class="ghost" role="button"%s>Cancel</span>' % (' aria-disabled="true" style="opacity:.45"' if busy else '')
        if busy:
            ok = '<span class="btn" role="button" aria-busy="true" style="opacity:.8"><i class="spin" aria-label="Working" style="margin-right:6px;border-color:color-mix(in srgb,var(--btnt) 35%%,transparent);border-top-color:var(--btnt)"></i>%s</span>' % confirm
        else:
            ok = '<span class="btn" role="button"%s>%s</span>' % (' aria-disabled="true" style="opacity:.55"' if off else '', confirm)
        err = ('<p role="alert" class="field-error" style="color:var(--red);font-size:12.5px;margin:0">%s</p>' % error) if error else ''
        return ('<div class="scrim"><div class="dlg" style="width:%dpx" role="dialog" aria-label="%s"><h4>%s</h4>%s<span class="t3" style="font-size:12.5px">%s</span>%s<div class="acts">%s%s</div></div></div>'
                % (w, title, title, form, hint, err, cancel, ok))

    M_TITLE = 'Merge the pull request for orbyn-engineering'
    M_HINT = 'Merges pull request #142 of orbyn-engineering only.'
    R_TITLE = 'Review the pull request for orbyn-engineering'
    R_HINT = 'Reviews pull request #142 of orbyn-engineering only.'
    mf = [('Method', select('Merge commit'))]
    add('t3gap-repos-merge-dialog', 'Merge pull request: dialog', 'Beta',
        P + 'Merge pull request… asks for one choice, the Method: Merge commit (the default), Squash and merge or Rebase and merge. The line under it says which pull request and which repository: it merges #142 of orbyn-engineering only. Nothing runs when the dialog opens; one press of Merge is one write. '
        'The merge is sent without auto-merge, without deleting the branch and without stripping credits for now. ' + NOTE,
        scene(extra=dlg(M_TITLE, mf, M_HINT, 'Merge')))
    add('t3gap-repos-merge-busy', 'Merge pull request: merging', 'Beta',
        P + 'While the merge runs, Merge shows it is busy and Cancel and Escape are off, so the dialog cannot be closed or sent twice. ' + NOTE,
        scene(extra=dlg(M_TITLE, [('Method', select('Squash and merge'))], M_HINT, 'Merge', busy=True)))
    add('t3gap-repos-merge-error', 'Merge pull request: it failed', 'Beta',
        P + 'A failure keeps the dialog open and says why in the service’s own words, in red under the line; nothing changed, and Merge can be pressed again. A 404 says the repository is not one of the thread’s repositories, and a 409 repo_untrusted closes the dialog and opens the Trust this folder prompt. ' + NOTE,
        scene(extra=dlg(M_TITLE, [('Method', select('Squash and merge'))], M_HINT, 'Merge', error='Pull request #142 can’t be merged: it has conflicts with main.')))
    toast = lambda text: '<div class="toast" role="status"><span>%s</span><span class="ta"><span class="ghost sm">Dismiss</span></span></div>' % text
    add('t3gap-repos-merge-done', 'Merge pull request: merged (proposed notice)', 'Beta',
        P + 'When the service answers, the dialog closes and the Changes list reads again. The app shows no message for a success; the notice drawn here is a proposal for Engineering 1 to take or leave (see the open questions of the pull request). ' + NOTE,
        scene(extra=toast('Merged pull request #142 of orbyn-engineering.')))
    rf0 = [('Decision', select('Comment')), ('Comment', textf())]
    add('t3gap-repos-review-dialog', 'Review pull request: dialog', 'Beta',
        P + 'Review pull request… asks for a Decision (Comment, Approve or Request changes) and a Comment. The comment is required unless the decision is Approve, so Send review is off while it is empty. The review is sent with no line comments for now. ' + NOTE,
        scene(extra=dlg(R_TITLE, rf0, R_HINT, 'Send review', off=True)))
    rf1 = [('Decision', select('Request changes')), ('Comment', textf('The redirect should keep the query string.'))]
    add('t3gap-repos-review-busy', 'Review pull request: sending', 'Beta',
        P + 'While the review is sent, Send review is busy and Cancel is off. ' + NOTE,
        scene(extra=dlg(R_TITLE, rf1, R_HINT, 'Send review', busy=True)))
    add('t3gap-repos-review-error', 'Review pull request: it failed', 'Beta',
        P + 'A failed review keeps the dialog open with the service’s message under the line and the text kept, so Send review can be pressed again. ' + NOTE,
        scene(extra=dlg(R_TITLE, rf1, R_HINT, 'Send review', error='GitHub did not accept the review: the pull request was closed.')))
    add('t3gap-repos-review-done', 'Review pull request: sent (proposed notice)', 'Beta',
        P + 'The dialog closes and the Changes list reads again. As with Merge the app shows no message for a success; the notice here is a proposal. ' + NOTE,
        scene(extra=toast('Sent your review of pull request #142 of orbyn-engineering.')))

    # ------------------------------------------------------------------ phone
    def sheet(title, fields, hint, confirm, error=None, off=False, busy=False):
        form = ''.join('<div class="form" style="width:auto"><label>%s</label>%s</div>' % (l, f) for l, f in fields)
        err = ('<p role="alert" style="color:var(--red);font-size:12.5px;margin:0">%s</p>' % error) if error else ''
        ok = ('<span class="btn" aria-busy="true"><i class="spin" aria-label="Working" style="margin-right:6px;border-color:color-mix(in srgb,var(--btnt) 35%%,transparent);border-top-color:var(--btnt)"></i>%s</span>' % confirm) if busy else '<span class="btn"%s>%s</span>' % (' aria-disabled="true" style="opacity:.55"' if off else '', confirm)
        return ('<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div class="bsheet" style="height:380px" role="dialog" aria-label="%s"><div class="grab"></div><div class="sh"><b style="font-weight:500">%s</b></div>'
                '<div class="sbody" style="padding:4px 16px 0;overflow:hidden;display:flex;flex-direction:column;gap:12px">%s<span class="t3" style="font-size:12.5px">%s</span>%s</div>'
                '<div style="padding:12px 16px 22px;border-top:1px solid var(--line);display:flex;justify-content:flex-end;gap:8px"><span class="ghost">Cancel</span>%s</div></div>' % (title, title, form, hint, err, ok))
    base = '<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div></div>' % chips
    pa = L.phone(base + sheet(M_TITLE, mf, M_HINT, 'Merge'), 'Fix login redirect', 'fix/login')
    pb = L.phone(base + sheet(R_TITLE, rf1, R_HINT, 'Send review', error='GitHub did not accept the review: the pull request was closed.'), 'Fix login redirect', 'fix/login')
    add('t3gap-repos-git-phone', 'Phone: merge and review a pull request', 'Beta',
        P + 'On a phone the two dialogs are bottom sheets with the same fields, line and buttons. The first phone is Merge pull request; the second is Review pull request after a failed send. ' + NOTE,
        L.phones(pa, pb))

    # ------------------------------------------------------------------ Changes list grouped by repository
    g3 = [dict(name='orbyn-engineering', branch='fix/login', files=[('M', 'auth/redirect.ts', 2, 1), ('M', 'auth/redirect.test.ts', 2, 2)]),
          dict(name='orbyn-planner', branch='fix/login', files=[('M', 'calendar/feed.ts', 3, 0), ('A', 'calendar/feed.test.ts', 12, 0)])]
    add('t3gap-repos-changes-groups', 'Changes: grouped by repository', 'Beta',
        P + 'In a thread across repositories the Changes list has one group per repository, in the thread’s own order. A group’s label is the repository’s name, the thread’s branch in it, its +/− counts and its own … Git menu; the files under it have paths relative to the repository. '
        'Files no repository claims come last under Other files, with no branch and no menu. A repository with no changed file has no group. The scope row above carries the total for all groups. ' + NOTE,
        scene(pnl=L.repo_changes_panel(g3, [('M', 'notes/todo.md', 1, 0)], (1, 0))))
    s2 = [dict(name='orbyn-engineering', branch='fix/login', files=[('M', 'README.md', 2, 1), ('M', 'auth/redirect.ts', 2, 1)]),
          dict(name='orbyn-planner', branch='fix/login', files=[('M', 'README.md', 3, 0), ('M', 'calendar/feed.ts', 3, 0)])]
    add('t3gap-repos-changes-samename', 'Changes: two files with the same name', 'Beta',
        P + 'Two repositories can each change a README.md. Each sits in its own group, so the list tells them apart by its group, and only the one picked is marked. The file header above the diff names the repository in a small label before the path, so the diff always says whose README.md it shows. '
        'In the app today a file is picked by its path alone, so both rows would read as picked; the beta needs the pick to carry the repository too (see the open questions of the pull request). ' + NOTE,
        scene(pnl=L.repo_changes_panel(s2, None, (1, 0), 'orbyn-planner')))
    return out
