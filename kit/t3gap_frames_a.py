"""T3 gaps, part A: the Issues page, Issue detail and issue chips on threads (all Planned)."""

P = 'Planned. '
BACK = 'There is no issues backend yet (Engineering is building the tracker adapters and the issues RPC), so every number, name and label here is a sample and the field list is unconfirmed.'


def frames(L):
    ic = L.ic
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    side = L.side_issues('issues')
    head = L.page_head('Issues')
    open4 = ['g412', 'g409', 'g405', 'g398']

    # ---------------------------------------------------------------- Issues page
    add('t3gap-issues-list', 'Issues: list', 'Planned',
        P + 'One page for the issues of the project’s tracker: tracker, key, title, state, labels, assignees and last update. The row follows the Pull requests list: quiet, one line of detail, state as a word and a shape (an open ring, a closed ring with a tick), never colour alone. '
        'The tracker picker scopes the list to one tracker; the page remembers the last one. Opening a row goes to Issue detail. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · 4', 'Closed · 12', 'All')), L.issue_table(open4))))

    mixed = ['g412', 'l87', 'gl31', 'az220', 'fj18']
    add('t3gap-issues-list-all', 'Issues: all trackers', 'Planned',
        P + 'With All trackers the list merges every connected tracker and the second line names the tracker before the key (GitHub, Linear, GitLab, Azure DevOps, Forgejo). Keys keep each tracker’s own style: #412, ORB-87. Sorting by update mixes them. '
        'Whether the page can merge trackers, or shows one at a time, is an open question. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('all', ('Open · 4', 'Closed · 1', 'All'), tracker='All trackers'), L.issue_table(mixed, True))))

    menu_rows = ''.join(
        '<div class="mi" role="menuitemradio" aria-checked="%s" style="height:38px;gap:10px">%s<span style="display:flex;flex-direction:column;line-height:1.25;min-width:0"><span style="color:var(--t1)">%s</span><small class="t3" style="font-size:11.5px">%s</small></span>%s</div>'
        % ('true' if on else 'false', L.pl(m), n, sub, ic('check2') if on else '<span class="k" style="font-family:var(--sans);font-size:11.5px">%s</span>' % ('Connect' if 'Not' in sub else ''))
        for on, m, n, sub in [(False, '·', 'All trackers', '3 connected'), (True, 'GH', 'GitHub', 'orbyn-dev/orbyn-engineering · Connected'), (False, 'GL', 'GitLab', 'Not connected'),
                              (False, 'AZ', 'Azure DevOps', 'Not connected'), (False, 'FJ', 'Forgejo', 'Connected · git.orbyn.dev'), (False, 'LN', 'Linear', 'Connected · Orbyn team')])
    tmenu = '<div class="menu" role="menu" aria-label="Tracker" style="right:40px;top:132px;width:330px">%s<div style="height:1px;background:var(--line);margin:3px 0"></div><div class="mi">%sManage trackers in Settings</div></div>' % (menu_rows, ic('gear'))
    add('t3gap-issues-list-tracker-menu', 'Issues: tracker picker', 'Planned',
        P + 'The picker lists the five trackers the plan names. A connected one shows what it is connected to; one that is not connected says so and offers Connect, which opens Settings › Source control (also Planned). Choosing a tracker that is not connected opens the not-connected page instead of an empty list. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>%s' % (head, L.issue_toolbar('open'), L.issue_table(open4), tmenu)))

    fl = lambda t, on=False, n='': ('<div class="mi%s" style="gap:9px"><span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;%s">%s</span>%s<span style="margin-left:auto;font-size:12px;color:var(--t2)">%s</span></div>' %
                                    (' on' if on else '', 'background:var(--t1);color:var(--main)' if on else 'box-shadow:inset 0 0 0 1px var(--line2)', ic('check2', 'ic sm', 'width:12px;height:12px') if on else '', t, n))
    fmenu = ('<div class="menu" role="dialog" aria-label="Filters" style="right:128px;top:132px;width:280px"><div class="grp" style="padding:6px 9px 3px">State</div>%s%s<div class="grp" style="padding:8px 9px 3px">Labels</div>%s%s%s'
             '<div class="grp" style="padding:8px 9px 3px">Assignee</div><div class="mi on">Anyone</div><div class="mi">Assigned to me</div><div class="mi">Unassigned</div>'
             '<div style="height:1px;background:var(--line);margin:3px 0"></div><div style="display:flex;gap:6px;justify-content:space-between;padding:4px 4px 2px"><span class="ghost sm">Clear</span><span class="btn sm">Apply</span></div></div>'
             % (fl('Open', True), fl('Closed'), fl('bug', True, '2'), fl('a11y', False, '1'), fl('security', False, '1')))
    add('t3gap-issues-list-filters', 'Issues: filters', 'Planned',
        P + 'Filters open one small panel: state, labels, assignee. Author and other fields are not drawn: which fields a tracker can filter on is not known yet, so a tracker that cannot filter one hides that group. Clear resets to Open, anyone, every label. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>%s' % (head, L.issue_toolbar('open', filters='Filters · 2'), L.issue_table(['g412', 'g405']), fmenu)))

    chips = L.chip_row('<span class="pillx" style="height:24px;padding:0 6px 0 10px">label:bug <span class="icb" role="button" aria-label="Remove label:bug" style="width:16px;height:16px">%s</span></span><span class="t3" style="font-size:12px">1 of 14 open issues</span><span class="ghost sm" style="margin-left:auto">Clear filters</span>' % ic('x'))
    add('t3gap-issues-list-filtered', 'Issues: search and filters applied', 'Planned',
        P + 'Typing in the search box and the filter panel both end as chips under the toolbar, each removable, with a count and Clear filters at the end. Here the search “reload” and the label bug leave one issue. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s%s</div>' % (head, L.issue_toolbar('open', search='reload', filters='Filters · 1'), chips, L.issue_table(['g405']))))

    add('t3gap-issues-empty', 'Issues: none yet', 'Planned',
        P + 'A connected tracker with no open issue. The words say which tracker and where to make one; there is no create button, because Orbyn lists and links issues and does not write them. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · 0', 'Closed · 0', 'All')),
                                                          L.center('hash', 'No open issues', 'Open issues from orbyn-dev/orbyn-engineering on GitHub show up here.', '', '<span class="t3">Issues are created in the tracker itself.</span>'))))

    add('t3gap-issues-no-match', 'Issues: nothing matches', 'Planned',
        P + 'Filters or a search that match nothing say so and keep the one way out. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · 0', 'Closed · 0', 'All'), search='keyboard label:perf', filters='Filters · 1'), chips.replace('label:bug', 'label:perf').replace('1 of 14 open issues', '0 of 14 open issues'),
                                                           L.center('search', 'No issue matches', 'Nothing in GitHub matches “keyboard” with the label perf.', '<span class="ghost">Clear filters</span>'))))

    sk = lambda: ('<div class="tr" style="grid-template-columns:%s"><span><span class="skel" style="width:18px;height:18px;border-radius:6px"></span></span><span style="display:flex;flex-direction:column;gap:8px"><span class="skel" style="width:55%%;border-radius:6px"></span><span class="skel" style="width:30%%;border-radius:6px"></span></span><span><span class="skel" style="width:90px;border-radius:6px"></span></span><span><span class="skel" style="width:48px;border-radius:6px"></span></span><span></span><span><span class="skel" style="width:28px;border-radius:6px"></span></span></div>' % L.GRID)
    h = '<div class="tr h" style="grid-template-columns:%s"><span></span><span>Title and tracker</span><span>Labels</span><span>State</span><span>Assignees</span><span>Updated</span></div>' % L.GRID
    add('t3gap-issues-loading', 'Issues: loading', 'Planned',
        P + 'Header and filters stay while the tracker answers; the rows are quiet static bars under the same column header as the loaded list, and nothing shows until 400 ms have passed, as on the Pull requests list. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s<div class="pad" style="padding-top:0"><div class="tbl">%s%s%s%s%s</div></div></div>' % (head, L.issue_toolbar('open', ('Open · …', 'Closed · …', 'All')), h, sk(), sk(), sk(), sk())))

    add('t3gap-issues-error', 'Issues: tracker unreachable', 'Planned',
        P + 'The error says what failed and that nothing changed. Retry is the main action, Copy details keeps the service’s own message for a report. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · –', 'Closed · –', 'All')),
                                                          L.center('x', 'Can’t reach GitHub', 'GitHub did not answer. Your issues are not changed. Orbyn tries again when you press Retry.',
                                                                   '<span class="btn">%sRetry</span><span class="ghost">%sCopy details</span>' % (ic('refresh'), ic('copy')), '', 'var(--red)'))))

    def trk_rows(connect):
        rows = ''
        for m, n, sub, act in [('GH', 'GitHub', 'Uses your GitHub sign-in', 'Connect'), ('GL', 'GitLab', 'GitLab.com or your own server', 'Connect'), ('AZ', 'Azure DevOps', 'Work items in an organisation', 'Connect'),
                               ('FJ', 'Forgejo', 'Your own Forgejo or Codeberg', 'Connect'), ('LN', 'Linear', 'Teams and projects', 'Connect')]:
            rows += ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto"><span>%s</span><span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span><span><span class="ghost sm">%s</span></span></div>'
                     % (L.pl(m), n, sub, act))
        return '<div class="tbl" style="width:480px">%s</div>' % rows
    nc = ('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 60px"><span style="color:var(--t3)">%s</span>'
          '<b style="font-weight:500;font-size:15px;color:var(--t1)">Connect a tracker</b><span class="t3" style="max-width:460px">Orbyn needs one tracker to list issues. Pick the one this project uses. Nothing is posted or changed without you.</span>%s</div>' % (ic('plug', 'ic'), trk_rows(True)))
    add('t3gap-issues-not-connected', 'Issues: no tracker connected', 'Planned',
        P + 'Until a tracker is connected there is no list. The page offers the five trackers; Connect opens Settings › Source control for GitHub and GitLab (the app already signs in there) and a short sign-in for the others. Where each credential is kept is an open question. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s</div>' % (L.page_head('Issues', True, ''), nc)))

    pill = lambda t, on=False: '<span class="pill%s">%s</span>' % (' on' if on else '', t)
    prow = lambda k: ('<div class="prow"><b style="font-weight:500">%s</b><span class="t3" style="font-size:12px;display:block;max-width:100%%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s · %s · %s</span><span style="display:flex;gap:6px;align-items:center">%s%s<span class="t3" style="font-size:12px;margin-left:auto">%s</span></span></div>'
                      % (L.ISSUES[k]['title'], L.ISSUES[k]['tr'], L.ISSUES[k]['key'], L.ISSUES[k]['author'], L.pillstate(L.ISSUES[k]['state']), ''.join(L.label(n, c) for n, c in L.ISSUES[k]['labels'][:1]), L.ISSUES[k]['upd']))
    ph1 = L.phone('<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">%s%s%s</div><div class="list">%s</div>' % (pill('Open · 4', True), pill('Closed · 12'), pill('All'), ''.join(prow(k) for k in open4)),
                  'Issues', None, 'font-size:19px')
    ph2 = L.phone('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px"><span style="color:var(--t3)">%s</span><b style="font-weight:500;font-size:15px;color:var(--t1)">Connect a tracker</b><span class="t3">Pick the one this project uses.</span><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px"><span class="btn">GitHub</span><span class="ghost">GitLab</span><span class="ghost">Azure DevOps</span><span class="ghost">Forgejo</span><span class="ghost">Linear</span></div></div>' % ic('plug', 'ic'),
                  'Issues', None, 'font-size:19px')
    add('t3gap-issues-phone', 'Phone: Issues list', 'Planned',
        P + 'One column of rows: title, then tracker, key and author, then the state and one label with the time at the end. The tracker picker and filters move into one Filters sheet (not drawn: it is the desktop panel in a bottom sheet, as on the Pull requests phone list). The second phone shows no tracker connected. ' + BACK,
        L.phones(ph1, ph2))

    # ---------------------------------------------------------------- Issue detail
    d = L.ISSUES['g412']
    iss_sub = '#412 · GitHub · orbyn-dev/orbyn-engineering'

    def detail_head(state='open', start=True):
        return ('<div class="ph bar"><h3>%s</h3><span class="sub">%s %s</span><div class="acts"><span class="ghost">Open on GitHub</span>%s<span class="icb" role="button" aria-label="More actions">%s</span></div></div>'
                % (d['title'], iss_sub, '<span class="pillx">%s</span>' % {'open': 'Open', 'closed': 'Closed', 'np': 'Closed as not planned'}[state], '<span class="btn">%sStart a thread</span>' % ic('chat') if start else '', ic('more')))

    def comment(who, c, when, text, first=False):
        return ('<div class="card" style="gap:6px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span></div><span class="t2">%s</span></div>'
                % (L.av(who, c), 'riley' if who == 'RC' else 'sam' if who == 'SR' else 'mika', when, text))

    body_card = ('<div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">riley</b><span class="t3" style="font-size:12px">opened 2 days ago</span></div>'
                 '<span class="t2">After sign-in the app opens <span class="code">/home</span> even when <span class="code">next</span> names another page. Steps: open <span class="code">/settings</span> signed out, sign in, and watch the address.</span>'
                 '<span class="t2">Expected: the page that asked for sign-in.</span></div>' % L.av('RC', 1))
    comments = comment('SR', 2, '1 day ago', 'Reproduced. The redirect reads <span class="code">next</span> but never uses it.') + comment('MK', 2, '4 hours ago', 'The picker has the same problem when it is opened from a link.')

    def linked_card(rows, empty=False):
        if empty:
            inner = '<span class="t3" style="font-size:12.5px">No thread works on this issue yet.</span>'
        else:
            inner = rows
        return ('<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b><span>%s</span></div>%s'
                '<span class="btn" style="align-self:flex-start;margin-top:4px">%sStart a thread from this issue</span></div>' % (L.PLANNED, inner, ic('chat')))

    def lt(title, eng, branch, state, when=''):
        return ('<div style="display:flex;flex-direction:column;gap:2px;padding:6px 0;border-top:1px solid var(--line)"><span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b><span style="margin-left:auto">%s</span></span>'
                '<span class="t3" style="font-size:12px">%s · <span class="mono">%s</span></span></div>'
                % (title, {'running': '<span class="res blue"><i class="spin" aria-label="Working"></i>Running</span>', 'done': '<span class="t3" style="font-size:12px">%s</span>' % when, 'needs': '<span class="res amber">Needs you</span>'}[state], eng, branch))

    def facts(state='open'):
        return ('<div class="card" style="gap:2px"><div class="kv"><span>State</span><b>%s</b></div><div class="kv"><span>Tracker</span><b>GitHub</b></div><div class="kv"><span>Author</span><b>riley</b></div>'
                '<div class="kv"><span>Assignees</span><b>%s</b></div><div class="kv"><span>Labels</span><b style="display:flex;gap:4px">%s%s</b></div><div class="kv"><span>Updated</span><b>4 min ago</b></div></div>'
                % ({'open': 'Open', 'closed': 'Closed', 'np': 'Closed as not planned'}[state], L.avs([('RC', 1)]), L.label('bug', 4), L.label('auth', 1)))

    def detail(state='open', rows=None, empty=False, start=True, comments_html=None):
        left = '<div class="blk" style="gap:12px">%s%s</div>' % (body_card, comments_html if comments_html is not None else comments)
        right = '<div class="blk" style="gap:10px">%s%s</div>' % (facts(state), linked_card(rows, empty))
        return '<div class="ecol">%s<div class="cols">%s%s</div></div>' % (detail_head(state, start), left, right)
    two = lt('Fix login redirect', 'Claude Code', 'fix/login', 'running') + lt('Try cookie-based redirect', 'Codex', 'fix/login-cookie', 'done', '1d')
    pr_side = L.side_pr().replace('<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>', '<div class="nav"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>').replace(
        '<div class="nav"><svg class="ic"><use href="#i-hash"/></svg>Issues', '<div class="nav on"><svg class="ic"><use href="#i-hash"/></svg>Issues')
    add('t3gap-issue-detail', 'Issue: detail', 'Planned',
        P + 'Title, state, tracker, author, labels, assignees and the body and comments as written in the tracker (read only here). Start a thread opens the dialog that starts a thread from this issue. Linked threads is Planned too: a thread started from an issue links back to it, and the card lists those threads. ' + BACK,
        L.wide(pr_side, detail('open', two)))
    add('t3gap-issue-detail-closed', 'Issue: closed', 'Planned',
        P + 'A closed issue keeps its page. The state says how it closed when the tracker says so (Closed, or Closed as not planned). Start a thread stays, because an old issue can still be worth reopening in a thread; the linked threads that finished show their time. ' + BACK,
        L.wide(pr_side, detail('np', lt('Fix login redirect', 'Claude Code', 'fix/login', 'done', '3d'))))
    add('t3gap-issue-detail-no-thread', 'Issue: no linked thread', 'Planned',
        P + 'Nothing is linked yet, so the card says so and the one action is Start a thread from this issue. ' + BACK,
        L.wide(pr_side, detail('open', None, True)))
    skd = '<div class="ecol"><div class="ph bar"><h3><span class="skel" style="width:360px;height:22px;border-radius:6px"></span></h3><span class="sub"><span class="skel" style="width:200px;border-radius:6px"></span></span></div><div class="cols"><div class="blk" style="gap:12px"><div class="card" style="gap:10px"><span class="skel" style="width:80%;border-radius:6px"></span><span class="skel" style="width:95%;border-radius:6px"></span><span class="skel" style="width:60%;border-radius:6px"></span></div><div class="card" style="gap:10px"><span class="skel" style="width:70%;border-radius:6px"></span><span class="skel" style="width:40%;border-radius:6px"></span></div></div><div class="blk"><div class="card" style="gap:12px"><span class="skel" style="width:50%;border-radius:6px"></span><span class="skel" style="width:70%;border-radius:6px"></span><span class="skel" style="width:60%;border-radius:6px"></span></div></div></div></div>'
    add('t3gap-issue-detail-loading', 'Issue: loading', 'Planned',
        P + 'Quiet static bars in the shape of the page while the tracker answers; nothing shows for the first 400 ms. ' + BACK, L.wide(pr_side, skd))
    err = ('<div class="ecol"><div class="ph bar"><h3>#412</h3><span class="sub">GitHub · orbyn-dev/orbyn-engineering</span></div>%s</div>'
           % L.center('x', 'Can’t load this issue', 'GitHub did not send it. Nothing is changed. Retry asks again; the issue may also have been deleted or moved.', '<span class="btn">%sRetry</span><span class="ghost">Back to Issues</span>' % ic('refresh'), '', 'var(--red)'))
    add('t3gap-issue-detail-error', 'Issue: can’t load', 'Planned', P + 'The issue page fails as the pull request page does: what failed, that nothing changed, one retry. ' + BACK, L.wide(pr_side, err))

    dlg = ('<div class="scrim"><div class="dlg" style="width:520px"><h4>Start a thread from #412</h4>'
           '<div class="card" style="gap:2px"><div class="kv"><span>Issue</span><b>#412 Login sends people back to /home</b></div></div>'
           '<div class="form" style="width:auto"><label>First message</label><div class="field" style="height:auto;min-height:64px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5">Work on issue #412: Login sends people back to /home. Read the issue, find the cause, and fix it.</div>'
           '<span class="t3" style="font-size:12px">Filled from the issue. Change it before you start.</span></div>'
           '<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="sel">%sorbyn-engineering%s</span><span class="sel">Claude Code · Opus 5.5%s</span><span class="sel">%sSupervised%s</span><span class="sel">%sNew branch%s</span></div>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start thread</span></div></div></div>' % (ic('folder'), ic('down'), ic('down'), ic('shield'), ic('down'), ic('branch'), ic('down')))
    add('t3gap-issue-start-thread', 'Issue: start a thread from this issue', 'Planned',
        P + 'The dialog fills the first message from the issue (number, title) and asks for the same four choices as a new thread: project, engine and model, permission and branch. Starting links the thread to the issue and opens the thread. The issue link on the thread is the chip drawn in the Issue chips frames. ' + BACK,
        L.wide(pr_side, detail('open', two), extra=dlg))

    ib = lambda inner, extra='': ('<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">%s</div>%s' % (inner, extra))
    card = lambda x: x
    ph_a = L.phone('<div class="list" style="gap:10px;padding-top:6px"><div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">riley</b><span class="t3" style="font-size:12px">2 days ago</span></div><span class="t2">After sign-in the app opens <span class="code">/home</span> even when <span class="code">next</span> names another page.</span></div>'
                   '<div class="card" style="gap:2px"><div class="kv"><span>Tracker</span><b>GitHub</b></div><div class="kv"><span>Author</span><b>riley</b></div><div class="kv"><span>Assignee</span><b>%s</b></div><div class="kv"><span>Labels</span><b style="display:flex;gap:4px">%s</b></div></div>'
                   '<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b><span>%s</span></div><span class="t3" style="font-size:12.5px">No thread works on this issue yet.</span><span class="btn" style="align-self:flex-start">%sStart a thread</span></div></div>'
                   % (L.av('RC', 1), L.avs([('RC', 1)]), L.label('bug', 4), L.PLANNED, ic('chat')),
                   'Login sends people back to /home', '#412 · GitHub <span class="pillx" style="margin-left:6px">Open</span>')
    ph_b = L.phone('<div class="list" style="gap:10px;padding-top:6px"><div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b><span>%s</span></div>%s%s<span class="btn" style="align-self:flex-start;margin-top:4px">%sStart a thread from this issue</span></div></div>'
                   % (L.PLANNED, lt('Fix login redirect', 'Claude Code', 'fix/login', 'running'), lt('Try cookie-based redirect', 'Codex', 'fix/login-cookie', 'done', '1d'), ic('chat')),
                   'Login sends people back to /home', '#412 · GitHub <span class="pillx" style="margin-left:6px">Open</span>')
    add('t3gap-issue-detail-phone', 'Phone: Issue detail', 'Planned',
        P + 'One column: the body, the facts, then Linked threads with its one action. The second phone shows the same page scrolled to two linked threads. ' + BACK, L.phones(ph_a, ph_b))

    # ---------------------------------------------------------------- issue chips on threads
    one_chip = L.issue_chip('open', '#412', True)
    pop1 = L.pop('<div class="ph0">1 linked issue</div>%s%s<div class="ft"><span class="ghost sm">%sRefresh</span><span class="r">Updated 2 min ago</span></div>' % (L.issue_prr('g412'), L.link_row(), ic('refresh')), 420, 'right:470px;top:38px')
    tags = {'Fix login redirect': '<span role="img" aria-label="Linked issue #412, open" title="Linked issue #412" style="flex:none;display:inline-flex;margin:0 6px;color:var(--t3)">%s</span>' % ic('rec', 'ic sm', 'width:12px;height:12px')}
    side_t = L.side_issues(None, tags, True)
    add('t3gap-issue-chip-one', 'Issue chip: one linked issue', 'Planned',
        P + 'A thread that was started from, or linked to, an issue shows a chip in its header, left of the pull request chip. The chip says the key and its shape says the state (open ring, closed ring with a tick). It opens a popover that lists the issue with its state, tracker and labels; clicking a row opens Issue detail. '
        'The left bar row of the thread shows a small marker too (see the thread list frame). ' + BACK,
        L.wide(side_t, L.thread_main(one_chip + '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Pull requests">%sPR 1<span class="d red"></span></span>' % ic('pr'), pop1), height=700))

    many = L.issue_chip('open', 'Issues 3', True, many=True)
    pop3 = L.pop('<div class="ph0">3 linked issues</div>%s%s%s%s<div class="ft"><span class="ghost sm">%sRefresh</span><span class="r">Updated 2 min ago</span></div>'
                 % (L.issue_prr('g412'), L.issue_prr('l87', True, True), L.issue_prr('g391'), L.link_row(), ic('refresh')), 420, 'right:470px;top:38px')
    add('t3gap-issue-chip-multiple', 'Issue chip: several issues, unlink on hover', 'Planned',
        P + 'With more than one issue the chip reads “Issues 3” and the popover lists each one, in the order they were linked. Rows from different trackers sit together (GitHub, Linear). A closed issue stays linked and is marked Closed. '
        'Unlink is a text button that shows on a row’s hover or focus, as on the pull request popover; it removes the link from this thread only and leaves the issue untouched. ' + BACK,
        L.wide(side_t, L.thread_main(many + '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Pull requests">%sPR 1<span class="d red"></span></span>' % ic('pr'), pop3), height=700))

    linkp = L.pop('<div class="ph0">Link an issue</div><div style="padding:6px 10px 10px;display:flex;flex-direction:column;gap:6px"><div class="field" style="height:32px;border-radius:10px;padding:0 10px;gap:6px">%s<span style="color:var(--t1)">picker</span></div>'
                  '<div class="prr" style="background:var(--sel)"><span class="tt"><span class="n">#409</span><b>Project icon picker is not reachable by keyboard</b></span><span class="mt"><span class="pillx">Open</span> <span class="t3">GitHub</span></span></div>'
                  '<div class="prr"><span class="tt"><span class="n">ORB-91</span><b>Icon picker search is slow</b></span><span class="mt"><span class="pillx">Open</span> <span class="t3">Linear</span></span></div>'
                  '<span class="t3" style="font-size:12px">Search by number or words. Or paste an issue link.</span><div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm">Cancel</span><span class="btn sm">Link</span></div></div>' % ic('search'),
                  420, 'right:470px;top:38px', 'Link an issue')
    add('t3gap-issue-chip-link', 'Issue chip: link an issue', 'Planned',
        P + 'Link an issue… in the popover opens a search over the connected trackers. A number, words or a pasted issue link all work. The list shows the key, title, state and tracker; Link adds the chosen row to this thread. ' + BACK,
        L.wide(side_t, L.thread_main(one_chip, linkp), height=700))
    linke = L.pop('<div class="ph0">Link an issue</div><div style="padding:8px 14px 12px;display:flex;flex-direction:column;gap:8px"><span class="t3" style="font-size:12px">Issue number or link</span><div class="field" style="height:32px;border-radius:10px;padding:0 10px;gap:6px;box-shadow:0 0 0 1px var(--red)"><span class="t3">#</span><span class="mono" style="color:var(--t1)">9999</span></div>'
                  '<span style="color:var(--red);font-size:12px">No issue #9999 in orbyn-dev/orbyn-engineering on GitHub.</span><div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm">Cancel</span><span class="btn sm">Link</span></div></div>', 300, 'right:470px;top:38px', 'Link an issue')
    add('t3gap-issue-chip-link-error', 'Issue chip: link by number, not found', 'Planned',
        P + 'A number the tracker does not have says so under the field, names the repository and tracker, and links nothing. ' + BACK, L.wide(side_t, L.thread_main(one_chip, linke), height=700))

    # sidebar excerpt: thread list rows with issue tags, every state
    tag = lambda t, sta: ('<span role="img" aria-label="Linked issue %s, %s" title="Linked issue %s" style="flex:none;display:inline-flex;align-items:center;gap:3px;font-size:11px;color:var(--t3);margin:0 6px">%s%s</span>' % (t, 'open' if sta == 'open' else 'closed', t, ic('rec' if sta == 'open' else 'ok', 'ic sm', 'width:12px;height:12px'), '' if t.startswith('#') else t))
    tags2 = {'Fix login redirect': tag('#412', 'open'), 'Project icon picker': tag('#409', 'open'), 'Usage cost filters': tag('3', 'open'), 'Settings scoped rows': tag('#391', 'closed')}
    side_l = L.side_issues(None, tags2, True)
    add('t3gap-issue-chip-list', 'Issue chip: thread list', 'Planned',
        P + 'In the left bar a thread that has a linked issue shows a small marker before the time: an open ring, or a closed ring with a tick. The key is in its tooltip and accessible name, not in the row, so the title keeps its room. A thread with several issues shows the ring and the count (Usage cost filters: 3). '
        'A thread with no issue shows nothing extra. The marker never replaces the time or the working, needs-you and failed marks. ' + BACK,
        L.wide(side_l, L.thread_main(L.issue_chip('open', '#412'), ''), height=700))

    ph_c = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s<span class="prchip" role="button" aria-label="Pull requests">%sPR 1<span class="d red"></span></span></div><div class="list" style="gap:12px;padding:0 16px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div><div class="say">The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.</div></div>'
                   % (L.issue_chip('open', '#412'), ic('pr')), 'Fix login redirect', 'fix/login')
    ph_d = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div></div>'
                   '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div class="bsheet" style="height:470px" role="dialog" aria-label="Linked issues"><div class="grab"></div><div class="sh"><b style="font-weight:500">3 linked issues</b><span style="margin-left:auto"><span class="icb" role="button" aria-label="Close">%s</span></span></div>'
                   '<div class="sbody" style="padding:8px 8px 0;overflow:hidden">%s%s%s</div><div style="display:flex;align-items:center;gap:8px;padding:12px 18px 22px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">%sLink an issue…</div></div>'
                   % (L.issue_chip('open', 'Issues 3', True, many=True), ic('x'), L.issue_prr('g412'), L.issue_prr('l87'), L.issue_prr('g391'), ic('plus')), 'Fix login redirect', 'fix/login')
    add('t3gap-issue-chip-phone', 'Phone: issue chip', 'Planned',
        P + 'On a phone the chip sits under the title beside the pull request chip. It opens the same list as a bottom sheet; to unlink, press and hold a row and choose Unlink. ' + BACK, L.phones(ph_c, ph_d))
    return out
