"""T3 gaps, part A: the Issues page, Issue detail, issue chips on threads and the tracker token states (all Beta).

Rulings of the lead (2026-11-21): Issues are Beta (Eng 4 builds the backend, Eng 1 the interface this sprint); where T3 Code has it at 9168ca73d, match its behaviour and fields in our look
(read from orbyn-references/t3code, MIT, function only): trackers are merged in one list (a section per tracker, a tracker filter when there is more than one), filters are the common ones
(state, label, assignee, search), a state can be "Closed as not planned" where the tracker says so (GitHub) and plain Closed otherwise, an issue is linked to an existing thread from the issue
(a thread picker; agents can link too), a linked issue opens beside the thread and is unlinked there. GitHub signs in through the existing gh login; Azure DevOps, Forgejo, GitLab and Linear use an
API token kept in the keychain through the flow of the enginehost-keychain frames. Starting a new thread from an issue is not in T3 but is built, so it is Beta too.
"""

P = 'Beta. '
BACK = ('Beta: Engineering 4 builds the backend and Engineering 1 the interface this sprint. Fields and behaviour follow T3 Code at 9168ca73d (function only); every name, number and label in the frame is a sample.')

TRACKERS = [('GH', 'GitHub', 'Uses the gh sign-in on this computer'), ('GL', 'GitLab', 'API token, kept in your keychain'), ('AZ', 'Azure DevOps', 'Address and API token, kept in your keychain'),
            ('FJ', 'Forgejo', 'Address and API token, kept in your keychain'), ('LN', 'Linear', 'API token, kept in your keychain')]


def frames(L):
    ic = L.ic
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    side = L.side_issues('issues')
    head = L.page_head('Issues')
    # ---------------------------------------------------------------- Issues page
    gh4, ln2 = ['g412', 'g409', 'g405', 'g398'], ['l87', 'l91']
    add('t3gap-issues-list', 'Issues: list', 'Beta',
        P + 'One page for the issues of every connected tracker, merged into one list: a section per tracker (its name, host and project count) and, inside it, the rows newest first. A row has the state as a shape (an open ring) and a word, the key and title, the author, labels, assignees, the comment count and the last update. '
        'The tracker filter is shown because there is more than one tracker; with one it goes away. Opening a row opens Issue detail. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('open'), L.issue_groups([('GitHub', gh4), ('Linear', ln2)]))))

    every = [('GitHub', ['g412', 'g391', 'g388'], dict(more=True)),
             ('GitLab', [], dict(note='<p class="t3" style="margin:0;padding:0 4px 4px;font-size:13px">GitLab didn’t accept the saved token. <span style="color:var(--t1);text-decoration:underline;text-underline-offset:2px" role="link" tabindex="0">Replace it in Settings</span> to read these issues.</p>')),
             ('Azure DevOps', ['az220']), ('Forgejo', ['fj18']), ('Linear', ['l87', 'l70'])]
    add('t3gap-issues-list-all', 'Issues: five trackers in one list', 'Beta',
        P + 'Every connected tracker has its own section in the one list, and a section that cannot be read says why in its place (here GitLab: the saved token was rejected) while the others still load. Keys keep each tracker’s style: #412, ORB-87. '
        'Closed issues show two ways: Closed as not planned has its own glyph (a ring with a slash) and wording where the tracker reports it, which GitHub does (#388); every other closed issue is plain Closed with a tick (Linear ORB-70, Forgejo #18). '
        'A section that has more shows Load more. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('all', ('Open · 9', 'Closed · 18', 'All')), L.issue_groups(every)), height=960))

    mrows = ''.join(
        '<div class="mi" role="menuitemradio" aria-checked="%s" style="height:38px;gap:10px">%s<span style="display:flex;flex-direction:column;line-height:1.25;min-width:0"><span style="color:var(--t1)">%s</span><small class="t3" style="font-size:11.5px">%s</small></span>%s</div>'
        % ('true' if on else 'false', L.pl(m), n, sub, ic('check2') if on else ('<span class="k" style="font-family:var(--sans);font-size:11.5px">%s</span>' % r if r else ''))
        for on, m, n, sub, r in [(False, '·', 'All trackers', '5 trackers in the list', ''), (True, 'GH', 'GitHub', 'github.com · 1 project', ''), (False, 'GL', 'GitLab', 'gitlab.com · token rejected', 'Unavailable'),
                                 (False, 'AZ', 'Azure DevOps', 'dev.azure.com · 1 project', ''), (False, 'FJ', 'Forgejo', 'git.orbyn.dev · 1 project', ''), (False, 'LN', 'Linear', 'linear.app · 1 project', '')])
    tmenu = ('<div class="menu" role="menu" aria-label="Filter by tracker" style="right:40px;top:132px;width:330px">%s<div style="height:1px;background:var(--line);margin:3px 0"></div><div class="mi">%sManage trackers in Settings</div></div>' % (mrows, ic('gear')))
    add('t3gap-issues-list-tracker-menu', 'Issues: filter by tracker', 'Beta',
        P + 'The list is merged by default. Filter by tracker narrows it to one tracker; it only shows when the list spans more than one. A tracker that cannot be read (here GitLab) says Unavailable. Settings › Source control is where a tracker is connected or its token replaced. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>%s' % (head, L.issue_toolbar('open', tracker='GitHub'), L.issue_groups([('GitHub', gh4)]), tmenu)))

    def fl(t, on=False, n='', person=None):
        lead = '<span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;%s">%s</span>' % (
            'background:var(--t1);color:var(--main)' if on else 'box-shadow:inset 0 0 0 1px var(--line2)', ic('check2', 'ic sm', 'width:12px;height:12px') if on else '')
        who = L.av(person[0], person[1]) if person else ''
        return '<div class="mi%s" style="gap:9px">%s%s%s<span style="margin-left:auto;font-size:12px;color:var(--t2)">%s</span></div>' % (' on' if on else '', lead, who, t, n)
    fmenu = ('<div class="menu" role="dialog" aria-label="Filters" style="right:128px;top:132px;width:280px"><div class="grp" style="padding:6px 9px 3px">State</div>%s%s<div class="grp" style="padding:8px 9px 3px">Labels</div>%s%s%s'
             '<div class="grp" style="padding:8px 9px 3px">Assignee</div>%s%s%s'
             '<div style="height:1px;background:var(--line);margin:3px 0"></div><div style="display:flex;padding:4px 4px 2px"><span class="ghost sm">Clear filters</span></div></div>'
             % (fl('Open', True), fl('Closed'), fl('bug', True, '2'), fl('a11y', False, '1'), fl('security', False, '1'), fl('Anyone', True), fl('riley', False, '', ('RC', 1)), fl('sam', False, '', ('SR', 2))))
    add('t3gap-issues-list-filters', 'Issues: filters', 'Beta',
        P + 'Filters are the ones every tracker has: state, label and assignee, with the search box beside them. There is no filter that only one tracker can honour. Each choice applies at once, and Clear filters goes back to Open, every label, anyone. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>%s' % (head, L.issue_toolbar('open', filters='Filters · 2'), L.issue_groups([('GitHub', ['g412', 'g405']), ('Linear', ['l87'])]), fmenu)))

    chips = L.chip_row('<span class="pillx" style="height:24px;padding:0 6px 0 10px">label:bug <span class="icb" role="button" aria-label="Remove label:bug" style="width:16px;height:16px">%s</span></span><span class="t3" style="font-size:12px">1 issue</span><span class="ghost sm" style="margin-left:auto">Clear filters</span>' % ic('x'))
    add('t3gap-issues-list-filtered', 'Issues: search and filters applied', 'Beta',
        P + 'The search box and the filter panel both end as chips under the toolbar, each removable, with a count and Clear filters at the end. Here the search “reload” and the label bug leave one issue. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · 1', 'Closed · 0', 'All'), search='reload', filters='Filters · 1'), chips, L.issue_groups([('GitHub', ['g405']), ('Linear', [], dict(note='<p class="t3" style="margin:0;padding:0 4px;font-size:13px">No issues under these filters.</p>'))]))))

    def sect_text(tracker, text):
        return L.tracker_head(tracker) + '<p class="t3" style="margin:0;padding:0 4px;font-size:13px">%s</p>' % text
    no_issues = '<div class="pad" style="padding-top:0">%s%s</div>' % (sect_text('GitHub', 'No issues yet.'), sect_text('Linear', 'No issues yet.'))
    add('t3gap-issues-empty', 'Issues: none yet', 'Beta',
        P + 'Connected trackers with nothing to list: each section says so in one line. The page has no create button: issues are made in the tracker itself (agents can file one there), and Orbyn lists and links them. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · 0', 'Closed · 0', 'All')), no_issues)))

    nm = '<div class="pad" style="padding-top:0">%s%s</div>' % (sect_text('GitHub', 'Nothing matches that.'), sect_text('Linear', 'Nothing matches that.'))
    add('t3gap-issues-no-match', 'Issues: nothing matches', 'Beta',
        P + 'A search that matches nothing says so under each tracker, and Clear filters stays one click away. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · 0', 'Closed · 0', 'All'), search='keyboard label:perf', filters='Filters · 1'), chips.replace('label:bug', 'label:perf').replace('1 issue', '0 issues'), nm)))

    sk = lambda: ('<div class="tr" style="grid-template-columns:%s"><span><span class="skel" style="width:18px;height:18px;border-radius:6px"></span></span><span style="display:flex;flex-direction:column;gap:8px"><span class="skel" style="width:55%%;border-radius:6px"></span><span class="skel" style="width:30%%;border-radius:6px"></span></span><span><span class="skel" style="width:90px;border-radius:6px"></span></span><span><span class="skel" style="width:48px;border-radius:6px"></span></span><span></span><span></span><span><span class="skel" style="width:28px;border-radius:6px"></span></span></div>' % L.GRID)
    add('t3gap-issues-loading', 'Issues: loading', 'Beta',
        P + 'Header and filters stay while the trackers answer; the rows are quiet static bars under the same column header as the loaded list, and nothing shows until 400 ms have passed, as on the Pull requests list. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s<div class="pad" style="padding-top:0"><div class="tbl">%s%s%s%s%s</div></div></div>' % (head, L.issue_toolbar('open', ('Open · …', 'Closed · …', 'All')), L.issue_head_row(), sk(), sk(), sk(), sk())))

    add('t3gap-issues-error', 'Issues: trackers unreachable', 'Beta',
        P + 'When nothing loads the page says what failed and that nothing changed. Retry is the main action, Copy details keeps the service’s own message for a report. When only one tracker fails, the others still list and that tracker’s section carries the message (see the five-trackers frame). ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('open', ('Open · –', 'Closed · –', 'All')),
                                                          L.center('x', 'Can’t reach your trackers', 'GitHub and Linear did not answer. Your issues are not changed. Orbyn tries again when you press Retry.',
                                                                   '<span class="btn">%sRetry</span><span class="ghost">%sCopy details</span>' % (ic('refresh'), ic('copy')), '', 'var(--red)'))))

    def trk_rows():
        rows = ''
        for m, n, sub in TRACKERS:
            if n == 'GitHub':
                act = '<span class="ghost sm" role="button">Check again</span>'
                sub = 'Sign in with gh in a terminal. Orbyn uses that sign-in; it stores nothing.'
            else:
                act = '<span class="ghost sm" role="button">Add token…</span>'
            rows += ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto"><span>%s</span><span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span><span>%s</span></div>'
                     % (L.pl(m), n, sub, act))
        return '<div class="tbl" style="width:560px">%s</div>' % rows
    nc = ('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 60px"><span style="color:var(--t3)">%s</span>'
          '<b style="font-weight:500;font-size:15px;color:var(--t1)">Connect a tracker</b><span class="t3" style="max-width:520px">Orbyn needs one tracker to list issues. GitHub uses the gh sign-in already on this computer. Azure DevOps, Forgejo, GitLab and Linear each need an API token, which Orbyn keeps in your keychain. Nothing is posted or changed without you.</span>%s</div>' % (ic('plug', 'ic'), trk_rows()))
    add('t3gap-issues-not-connected', 'Issues: no tracker connected', 'Beta',
        P + 'Until a tracker is connected there is no list. GitHub needs no step of its own: it uses the sign-in gh already has, and Check again reads it. The other four take an API token: Add token… opens the dialog of the token frames (enter, saved, rejected), the same keychain flow as an engine’s API key. There is no sign-in through a browser (no OAuth) in the beta. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s</div>' % (L.page_head('Issues', True, ''), nc)))

    pill = lambda t, on=False: '<span class="pill%s">%s</span>' % (' on' if on else '', t)

    def prow(k):
        d = L.ISSUES[k]
        return ('<div class="prow"><b style="font-weight:500"><span class="t3" style="font-weight:400;margin-right:6px">%s</span>%s</b><span class="t3" style="font-size:12px;display:block;max-width:100%%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s · opened by %s</span>'
                '<span style="display:flex;gap:6px;align-items:center">%s%s%s<span class="t3" style="font-size:12px;margin-left:auto">%s</span></span></div>'
                % (d['key'], d['title'], d['tr'], d['author'], L.pillstate(d['state']), ''.join(L.label(n, c) for n, c in d['labels'][:1]), L.cmt(d['cm']), d['upd']))
    ph1 = L.phone('<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">%s%s%s</div><div class="list">%s</div>' % (pill('Open · 6', True), pill('Closed · 14'), pill('All'), ''.join(prow(k) for k in ['g412', 'g409', 'l87', 'g405'])),
                  'Issues', None, 'font-size:19px')
    ph2 = L.phone('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px"><span style="color:var(--t3)">%s</span><b style="font-weight:500;font-size:15px;color:var(--t1)">Connect a tracker</b><span class="t3">GitHub uses your gh sign-in. The others use an API token.</span><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px"><span class="btn">GitHub</span><span class="ghost">GitLab</span><span class="ghost">Azure DevOps</span><span class="ghost">Forgejo</span><span class="ghost">Linear</span></div></div>' % ic('plug', 'ic'),
                  'Issues', None, 'font-size:19px')
    add('t3gap-issues-phone', 'Phone: Issues list', 'Beta',
        P + 'One merged column of rows: key and title, then tracker and author, then the state, one label, the comment count and the time. The tracker filter, other filters and sort move into one Filters sheet (not drawn: the desktop panel in a bottom sheet, as on the Pull requests phone list). The second phone shows no tracker connected. ' + BACK,
        L.phones(ph1, ph2))

    # ---------------------------------------------------------------- Issue detail
    d = L.ISSUES['g412']
    scope = 'orbyn-dev/orbyn-engineering'

    def detail_head(state='open', planned_start=False, count=2):
        start = '<span class="btn">%sStart a thread</span>' % ic('chat') if planned_start else ''
        return ('<div class="ph bar"><h3>%s</h3><span class="sub">#412 · %s</span><div class="acts"><span class="ghost">Open on GitHub</span>'
                '<span class="ghost sm" role="button" aria-label="Linked from %d threads">%s%d</span><span class="icb" role="button" aria-label="Link to thread">%s</span><span class="icb" role="button" aria-label="Refresh issue">%s</span>%s</div></div>'
                % (d['title'], scope, count, ic('chat'), count, ic('link'), ic('refresh'), start))

    def comment(who, c, when, text):
        return ('<div class="card" style="gap:6px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span></div><span class="t2">%s</span></div>'
                % (L.av(who, c), 'riley' if who == 'RC' else 'sam' if who == 'SR' else 'mika', when, text))

    def event(text, when):
        return '<div class="t3" style="font-size:12.5px;display:flex;gap:8px;align-items:center;padding:0 4px">%s<span>%s</span><span style="margin-left:auto;font-size:12px">%s</span></div>' % (ic('rec', 'ic sm', 'width:8px;height:8px'), text, when)

    body_card = ('<div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">riley</b><span class="t3" style="font-size:12px">opened 2 days ago</span><span style="margin-left:auto;display:inline-flex;align-items:center;gap:6px"><span class="icb" role="button" aria-label="Edit description">%s</span>%s</span></div>'
                 '<span class="t2">After sign-in the app opens <span class="code">/home</span> even when <span class="code">next</span> names another page. Steps: open <span class="code">/settings</span> signed out, sign in, and watch the address.</span>'
                 '<span class="t2">Expected: the page that asked for sign-in.</span></div>' % (L.av('RC', 1), ic('edit'), L.PLANNED))
    prs = ('<div class="card" style="gap:2px"><div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">Linked pull requests</b></div>'
           '<div role="link" tabindex="0" style="display:flex;align-items:center;gap:8px;padding:5px 0;border-top:1px solid var(--line)">%s<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--t1)">Return to the page people came from</span><span class="t3" style="font-size:12px">Closes this issue</span><span class="t3" style="font-size:12px;font-variant-numeric:tabular-nums">#142</span></div></div>' % ic('pr'))
    composer = ('<div class="card" style="gap:8px"><div class="field" style="height:auto;min-height:56px;align-items:flex-start;padding:10px 12px;color:var(--t3)">Write a comment</div>'
                '<div style="display:flex;justify-content:flex-end"><span class="btn sm" style="opacity:.55">Comment</span></div></div>')

    def activity(items, older=False, total=4):
        return ('<div class="card" style="gap:8px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Activity · %d</b></div>%s%s</div>'
                % (total, ('<div><span class="ghost sm" role="button">Load older comments</span></div>' if older else ''), items))

    def facts(state='open', opened='2 days ago', menu=False):
        lead = L.state_ic(state, '' if state == 'open' else 'color:var(--t3)')
        if menu:  # the Planned design: a button that opens the menu of the state-menu frame
            stbtn = ('<span style="display:inline-flex;align-items:center;gap:8px"><span class="sel" aria-haspopup="menu" aria-label="Issue state, %s">%s%s%s</span>%s</span>' % (L.STATE_WORD[state], lead, '&nbsp;' + L.STATE_WORD[state], ic('down'), L.PLANNED))
        else:  # the beta: the state is text, with a Planned note, and nothing is sent
            stbtn = '<span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, %s">%s%s%s</span>' % (L.STATE_WORD[state], lead, L.STATE_WORD[state], L.PLANNED)
        return ('<div class="card" style="gap:2px"><div class="kv"><span>State</span><b>%s</b></div><div class="kv"><span>Repository</span><b>%s</b></div><div class="kv"><span>Tracker</span><b>GitHub · github.com</b></div><div class="kv"><span>Author</span><b>riley</b></div>'
                '<div class="kv"><span>Labels</span><b style="display:flex;gap:4px;align-items:center">%s%s<span class="icb" role="button" aria-label="Change labels" style="width:20px;height:20px">%s</span>%s</b></div>'
                '<div class="kv"><span>Assignees</span><b style="display:flex;gap:4px;align-items:center">%s<span class="icb" role="button" aria-label="Change assignees" style="width:20px;height:20px">%s</span>%s</b></div>'
                '<div class="kv"><span>Opened</span><b>%s</b></div><div class="kv"><span>Updated</span><b>4 min ago</b></div></div>'
                % (stbtn, scope, L.label('bug', 4), L.label('auth', 1), ic('plus'), L.PLANNED, L.avs([('RC', 1)]), ic('plus'), L.PLANNED, opened))

    def lt(title, eng, branch, state, when=''):
        return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;gap:2px;padding:6px 0;border-top:1px solid var(--line)"><span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b><span style="margin-left:auto">%s</span></span>'
                '<span class="t3" style="font-size:12px">%s · <span class="mono">%s</span></span></div>'
                % (title, {'running': '<span class="res blue"><i class="spin" aria-label="Working"></i>Running</span>', 'done': '<span class="t3" style="font-size:12px">%s</span>' % when, 'needs': '<span class="res amber">Needs you</span>'}[state], eng, branch))

    def linked_card(rows=None, empty=False, n=0):
        inner = '<span class="t3" style="font-size:12.5px">No thread is linked to this issue.</span>' if empty else rows
        title = 'Linked threads' if empty else 'Linked from %d thread%s' % (n, '' if n == 1 else 's')
        return ('<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">%s</b></div>%s'
                '<span class="ghost sm" role="button" style="align-self:flex-start;margin-top:4px">%sLink to a thread…</span></div>' % (title, inner, ic('link')))

    base_act = event('riley labeled <b style="font-weight:500;color:var(--t2)">bug</b>', '2 days ago') + event('sam assigned riley', '1 day ago')
    base_comments = comment('SR', 2, '1 day ago', 'Reproduced. The redirect reads <span class="code">next</span> but never uses it.') + comment('MK', 2, '4 hours ago', 'The picker has the same problem when it is opened from a link.')

    def detail(state='open', rows=None, empty=False, n=2, planned_start=False, acts=None, older=False, opened='2 days ago', total=4, menu=False):
        left = '<div class="blk" style="gap:12px">%s%s%s%s</div>' % (body_card, prs, activity(acts if acts is not None else base_act + base_comments, older, total), composer)
        right = '<div class="blk" style="gap:10px">%s%s</div>' % (facts(state, opened, menu), linked_card(rows, empty, n))
        return '<div class="ecol">%s<div class="cols">%s%s</div></div>' % (detail_head(state, planned_start, n), left, right)
    two = lt('Fix login redirect', 'Claude Code', 'fix/login', 'running') + lt('Try cookie-based redirect', 'Codex', 'fix/login-cookie', 'done', '1d')
    pr_side = L.side_pr().replace('<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>', '<div class="nav"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>').replace(
        '<div class="nav"><svg class="ic"><use href="#i-hash"/></svg>Issues', '<div class="nav on"><svg class="ic"><use href="#i-hash"/></svg>Issues')
    add('t3gap-issue-detail', 'Issue: detail', 'Beta',
        P + 'The key opens the issue in the tracker; the page shows its repository, author, labels, assignees, description, linked pull requests (with “Closes this issue”) and the activity: comments with the events the tracker reports (labeled, assigned, closed), oldest first, and a box to comment. '
        'The state is shown as text with a Planned pill: changing an issue’s state is not in the beta, so nothing is sent (the state menu frame shows what it will be). The pencil and plus buttons beside labels, assignees and the description follow T3 Code and are Planned: the beta page is read only (the app code has no edit for them). The thread count and the link button give the linked threads (see the other frames). ' + BACK,
        L.wide(pr_side, detail('open', two), height=800))
    add('t3gap-issue-detail-closed', 'Issue: closed as not planned', 'Beta',
        P + 'Closed as not planned is its own state, with its own glyph, where the tracker reports it (GitHub does). The header meta line adds “closed 3 hours ago”, and the activity says who closed it and how. Every other tracker’s closed issue reads plain Closed (see the state menu frame). ' + BACK,
        L.wide(pr_side, detail('np', lt('Fix login redirect', 'Claude Code', 'fix/login', 'done', '3d'), n=1, acts=base_act + event('sam closed this as not planned', '3 hours ago') + base_comments, total=5, opened='2 days ago · closed 3 hours ago'), height=800))
    add('t3gap-issue-detail-no-thread', 'Issue: no linked thread', 'Beta',
        P + 'Nothing is linked yet: the card says so and offers Link to a thread…, which opens the picker. ' + BACK,
        L.wide(pr_side, detail('open', None, True, 0), height=800))
    skd = '<div class="ecol"><div class="ph bar"><h3><span class="skel" style="width:360px;height:22px;border-radius:6px"></span></h3><span class="sub"><span class="skel" style="width:200px;border-radius:6px"></span></span></div><div class="cols"><div class="blk" style="gap:12px"><div class="card" style="gap:10px"><span class="skel" style="width:80%;border-radius:6px"></span><span class="skel" style="width:95%;border-radius:6px"></span><span class="skel" style="width:60%;border-radius:6px"></span></div><div class="card" style="gap:10px"><span class="skel" style="width:70%;border-radius:6px"></span><span class="skel" style="width:40%;border-radius:6px"></span></div></div><div class="blk"><div class="card" style="gap:12px"><span class="skel" style="width:50%;border-radius:6px"></span><span class="skel" style="width:70%;border-radius:6px"></span><span class="skel" style="width:60%;border-radius:6px"></span></div></div></div></div>'
    add('t3gap-issue-detail-loading', 'Issue: loading', 'Beta',
        P + 'The row the page was opened from stays on screen as the title; quiet static bars in the shape of the page fill the rest while the tracker answers, and nothing shows for the first 400 ms. ' + BACK, L.wide(pr_side, skd))
    err = ('<div class="ecol"><div class="ph bar"><h3>#412</h3><span class="sub">GitHub · %s</span></div>%s</div>'
           % (scope, L.center('x', 'Could not load this issue', 'GitHub did not send it. Nothing is changed. Retry asks again; the issue may also have been deleted or moved.', '<span class="btn">%sRetry</span><span class="ghost">Back to Issues</span>' % ic('refresh'), '', 'var(--red)')))
    add('t3gap-issue-detail-error', 'Issue: can’t load', 'Beta', P + 'The issue page fails as the pull request page does: what failed, that nothing changed, one retry. When the page loaded once and a refresh fails, a banner “Could not refresh this issue” sits above the title and the last copy stays. ' + BACK, L.wide(pr_side, err))

    def smenu_row(state, on):
        lead = L.state_ic(state, '' if state == 'open' else 'color:var(--t3)')
        return '<div class="mi%s" role="menuitem" style="gap:9px">%s%s%s</div>' % (' on' if on else '', lead, L.STATE_WORD[state], ic('check2') if on else '')
    smenu = '<div class="menu" role="menu" aria-label="Issue state" style="right:36px;top:112px;width:230px">%s%s%s</div>' % (smenu_row('open', False), smenu_row('closed', True), smenu_row('np', False))
    add('t3gap-issue-detail-state-menu', 'Issue: change the state', 'Planned',
        'Planned: changing an issue’s state is not in the beta (the service has no route for it, and the page draws the state as text with a Planned pill and sends nothing). This is what it will be. The state button lists the states this issue can be moved to, in the tracker’s own words and order, and marks the current one. On GitHub they are Open, Closed and Closed as not planned; a tracker with a workflow lists its own names (In review, Done), and one that cannot change state shows the state as text. Here the issue is plain Closed. ' + BACK.replace('Beta: ', 'Planned: '),
        L.wide(pr_side, detail('closed', two, n=2, opened='2 days ago · closed 3 hours ago', acts=base_act + event('sam closed this', '3 hours ago') + base_comments, total=5, menu=True), height=800, extra=smenu))

    dlg = ('<div class="scrim"><div class="dlg" style="width:520px"><h4>Start a thread from #412</h4>'
           '<div class="card" style="gap:2px"><div class="kv"><span>Issue</span><b>#412 Login sends people back to /home</b></div></div>'
           '<div class="form" style="width:auto"><label>First message</label><div class="field" style="height:auto;min-height:64px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5">Work on issue #412: Login sends people back to /home. Read the issue, find the cause, and fix it.</div>'
           '<span class="t3" style="font-size:12px">Filled from the issue. Change it before you start.</span></div>'
           '<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="sel">%sorbyn-engineering%s</span><span class="sel">Claude Code · Opus 5.5%s</span><span class="sel">%sSupervised%s</span><span class="sel">%sNew branch%s</span></div>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start thread</span></div></div></div>' % (ic('folder'), ic('down'), ic('down'), ic('shield'), ic('down'), ic('branch'), ic('down')))
    add('t3gap-issue-start-thread', 'Issue: start a thread from this issue', 'Beta',
        'T3 Code at 9168ca73d has no such dialog (there an issue is linked to a thread that already exists, or an agent links the issue it works on); ours is built, so it is Beta like the rest of the group. '
        'It adds a Start a thread button beside the link button, asks for the same four choices as a new thread (project, engine and model, permission, branch) and links the new thread to the issue. ' + BACK,
        L.wide(pr_side, detail('open', two, planned_start=True), height=800, extra=dlg))

    ib = lambda inner, extra='': ('<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">%s</div>%s' % (inner, extra))
    ph_a = L.phone('<div class="list" style="gap:10px;padding-top:6px"><div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">riley</b><span class="t3" style="font-size:12px">2 days ago</span></div><span class="t2">After sign-in the app opens <span class="code">/home</span> even when <span class="code">next</span> names another page.</span></div>'
                   '<div class="card" style="gap:2px"><div class="kv"><span>Repository</span><b>orbyn-engineering</b></div><div class="kv"><span>Labels</span><b style="display:flex;gap:4px">%s</b></div><div class="kv"><span>Assignees</span><b>%s</b></div></div>'
                   '<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div><span class="t3" style="font-size:12.5px">No thread is linked to this issue.</span><span class="ghost sm" role="button" style="align-self:flex-start">%sLink to a thread…</span></div></div>'
                   % (L.av('RC', 1), L.label('bug', 4), L.avs([('RC', 1)]), ic('link')),
                   'Login sends people back to /home', '#412 · GitHub <span class="pillx" style="margin-left:6px">Open</span>')
    ph_b = L.phone('<div class="list" style="gap:10px;padding-top:6px"><div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked from 2 threads</b></div>%s%s<span class="ghost sm" role="button" style="align-self:flex-start;margin-top:4px">%sLink to a thread…</span></div></div>'
                   % (lt('Fix login redirect', 'Claude Code', 'fix/login', 'running'), lt('Try cookie-based redirect', 'Codex', 'fix/login-cookie', 'done', '1d'), ic('link')),
                   'Login sends people back to /home', '#412 · GitHub <span class="pillx" style="margin-left:6px">Open</span>')
    add('t3gap-issue-detail-phone', 'Phone: Issue detail', 'Beta',
        P + 'One column: the description, the facts, then Linked threads with its one action. The second phone shows the same page scrolled to two linked threads. ' + BACK, L.phones(ph_a, ph_b))

    # ---------------------------------------------------------------- issue chips on threads
    one_chip = L.issue_chip('open', '#412', True)
    prchip = '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Pull requests">%sPR 1<span class="d red"></span></span>' % ic('pr')
    foot = '<div class="ft"><span class="ghost sm">%sRefresh</span><span class="r">Updated 2 min ago</span></div>' % ic('refresh')
    pop1 = L.pop('<div class="ph0">1 linked issue</div>%s%s' % (L.issue_prr('g412'), foot), 440, 'right:470px;top:38px')
    tags = {'Fix login redirect': '<span role="img" aria-label="Linked issue #412, open" title="Linked issue #412" style="flex:none;display:inline-flex;margin:0 6px;color:var(--t3)">%s</span>' % ic('rec', 'ic sm', 'width:12px;height:12px')}
    side_t = L.side_issues(None, tags, True)
    add('t3gap-issue-chip-one', 'Issue chip: one linked issue', 'Beta',
        P + 'A thread that has a linked issue shows a chip in its header, left of the pull request chip. The chip says the key and its shape says the state (open ring, closed ring with a tick, slashed ring for not planned). It opens a popover with one row per issue: state, key and title, author, tracker and repository, comment count and time. '
        'A row opens the issue beside the thread (see the issue beside a thread frame). The left bar row of the thread shows a small marker too (see the thread list frame). ' + BACK,
        L.wide(side_t, L.thread_main(one_chip + prchip, pop1), height=700))

    many = L.issue_chip('open', 'Issues 4', True, many=True)
    pop4 = L.pop('<div class="ph0">4 linked issues</div>%s%s%s%s%s' % (L.issue_prr('g412'), L.issue_prr('l87', True), L.issue_prr('g391'), L.issue_prr('g388'), foot), 440, 'right:470px;top:38px')
    add('t3gap-issue-chip-multiple', 'Issue chip: several issues', 'Beta',
        P + 'With more than one issue the chip reads “Issues 4” and the popover lists each one. Rows from different trackers sit together (GitHub, Linear). A closed issue stays linked and shows its closed glyph: a tick for Closed (#391), a slashed ring for Closed as not planned (#388). '
        'Unlinking is done on the issue itself, not in this list (see the issue beside a thread frame). ' + BACK,
        L.wide(side_t, L.thread_main(many + prchip, pop4), height=700))

    # the picker is T3 Code's ThreadLinkPicker: search over the unarchived threads, a linked one is ticked and cannot be picked again
    trow = lambda t, pj, linked=False, sel=False: ('<div class="prr" style="grid-template-columns:minmax(0,1fr) auto%s"><span class="tt">%s<b>%s</b></span><span class="wt">%s</span><span class="mt"><span class="t3">%s</span></span></div>'
                                                   % (';background:var(--sel)' if sel else '', ic('chat'), t, ('%s<span class="t3" style="font-size:12px;margin-left:4px">Linked</span>' % ic('check2')) if linked else '', pj))
    pdlg = ('<div class="scrim"><div class="dlg" style="width:460px;padding:12px 8px 8px"><h4 style="padding:0 12px">Link issue to a thread</h4>'
            '<div style="padding:4px 12px"><div class="field" style="height:34px;border-radius:10px;padding:0 10px;gap:6px">%s<span class="fph">Search threads or projects...</span></div></div>'
            '<div>%s%s%s%s</div></div></div>'
            % (ic('search'), trow('Fix login redirect', 'orbyn-engineering', True), trow('Try cookie-based redirect', 'orbyn-engineering', True), trow('Project icon picker', 'orbyn-engineering', False, True), trow('Calendar feed token', 'orbyn-planner')))
    add('t3gap-issue-chip-link', 'Issue: link to a thread', 'Beta',
        P + 'The link button on the issue opens a search over the unarchived threads by title or project, newest first. A thread the issue is already linked to is ticked and says Linked; choosing another links the issue to it and the thread gets the chip. '
        'When the issue is opened beside a thread, the same button links it to that thread without the picker and, once linked, unlinks it. (The id keeps its old name; the thread-side search for an issue to link is not in T3 Code and is dropped.) ' + BACK,
        L.wide(pr_side, detail('open', two), height=800, extra=pdlg))
    toast = ('<div role="status" style="position:absolute;right:18px;bottom:18px;width:340px;background:var(--main);border-radius:12px;padding:12px 14px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:2px;z-index:6">'
             '<b style="font-weight:500;color:var(--t1)">Could not link the issue</b><span class="t3" style="font-size:12.5px">The server refused it.</span></div>')
    add('t3gap-issue-chip-link-error', 'Issue: could not link', 'Beta',
        P + 'If linking or unlinking fails, a notice says which and why in one line (“The server refused it.”) and nothing changes: the picker closes only when it worked. ' + BACK,
        L.wide(pr_side, detail('open', two), height=800, extra=toast))

    # sidebar excerpt: thread list rows with issue tags, every state
    tag = lambda t, sta: ('<span role="img" aria-label="Linked issue %s, %s" title="Linked issue %s" style="flex:none;display:inline-flex;align-items:center;gap:3px;font-size:11px;color:var(--t3);margin:0 6px">%s%s</span>'
                          % (t, {'open': 'open', 'closed': 'closed', 'np': 'closed as not planned'}[sta], t, L.state_ic(sta, ''), '' if t.startswith('#') else t))
    tags2 = {'Fix login redirect': tag('#412', 'open'), 'Project icon picker': tag('#409', 'open'), 'Usage cost filters': tag('3', 'open'), 'Settings scoped rows': tag('#391', 'closed'), 'Calendar feed token': tag('#388', 'np')}
    side_l = L.side_issues(None, tags2, True)
    add('t3gap-issue-chip-list', 'Issue chip: thread list', 'Beta',
        P + 'In the left bar a thread that has a linked issue shows a small marker before the time: an open ring, a closed ring with a tick, or a slashed ring for not planned. The key is in its tooltip and accessible name, not in the row, so the title keeps its room. A thread with several issues shows the ring and the count (Usage cost filters: 3). '
        'A thread with no issue shows nothing extra. The marker never replaces the time or the working, needs-you and failed marks. ' + BACK,
        L.wide(side_l, L.thread_main(L.issue_chip('open', '#412'), ''), height=700))

    # an issue opened beside its thread, T3 Code's issue surface in the right panel
    pnl = L.PANEL
    on_tab = '<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Changes" title="Changes">'
    assert pnl.count(on_tab) == 1
    pnl = pnl.replace(on_tab, '<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes" title="Changes">', 1)
    padd = '<span class="padd" aria-label="Open a tab">'
    assert pnl.count(padd) == 1
    pnl = pnl.replace(padd, '<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Issue #412" title="Issue #412">%s</span>%s' % (ic('hash'), padd), 1)
    pnl = pnl.replace('<div class="phd2"><b>Changes</b>', '<div class="phd2"><b>Issue #412</b>', 1)
    pi = pnl.index('<div class="pbody">')
    pbody = ('<div class="pbody"><div style="display:flex;flex-direction:column;gap:10px;padding:10px 12px">'
             '<div style="display:flex;align-items:center;gap:8px;font-size:12.5px"><span class="t3" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span><span style="color:var(--t1);text-decoration:underline;text-underline-offset:2px">#412</span><span style="flex:1"></span>'
             '<span class="sel" aria-haspopup="menu">%s&nbsp;Open%s</span><span class="icb on" role="button" aria-pressed="true" aria-label="Unlink from this thread" title="Unlink from this thread">%s</span><span class="icb" role="button" aria-label="Refresh issue">%s</span></div>'
             '<b style="font-weight:500;font-size:14px;color:var(--t1)">Login sends people back to /home</b>'
             '<span class="t3" style="font-size:12px">riley · opened 2 days ago</span>'
             '<div class="kv"><span>Labels</span><b style="display:flex;gap:4px">%s%s</b></div><div class="kv"><span>Assignees</span><b>%s</b></div>'
             '<span class="t2" style="font-size:12.5px">After sign-in the app opens <span class="code">/home</span> even when <span class="code">next</span> names another page.</span>'
             '<div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Activity · 4</b></div>%s</div></div></aside>'
             % (scope, ic('rec', 'ic sm'), ic('down'), ic('link'), ic('refresh'), L.label('bug', 4), L.label('auth', 1), L.avs([('RC', 1)]),
                comment('SR', 2, '1 day ago', 'Reproduced.')))
    pnl = pnl[:pi] + pbody
    add('t3gap-issue-in-panel', 'Issue: opened beside its thread', 'Beta',
        P + 'Choosing a row of the chip’s popover opens the issue in the side panel as its own tab, beside the thread, with the same content as the page in a narrow column. Its link button is pressed because this issue is linked to this thread: pressing it unlinks it (the tooltip says Unlink from this thread). '
        'Opening an issue that is not linked from here shows the same button as Link to this thread. ' + BACK,
        L.wide(side_t, L.thread_main(one_chip + prchip, '', '', pnl), height=700))

    ph_c = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s<span class="prchip" role="button" aria-label="Pull requests">%sPR 1<span class="d red"></span></span></div><div class="list" style="gap:12px;padding:0 16px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div><div class="say">The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.</div></div>'
                   % (L.issue_chip('open', '#412'), ic('pr')), 'Fix login redirect', 'fix/login')
    sheet_rows = ''.join('<div style="margin:0">%s</div>' % L.issue_prr(k) for k in ['g412', 'l87', 'g391', 'g388'])
    ph_d = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div></div>'
                   '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div class="bsheet" style="height:500px" role="dialog" aria-label="Linked issues"><div class="grab"></div><div class="sh"><b style="font-weight:500">4 linked issues</b><span style="margin-left:auto"><span class="icb" role="button" aria-label="Close">%s</span></span></div>'
                   '<div class="sbody" style="padding:8px 8px 0;overflow:hidden">%s</div></div>'
                   % (L.issue_chip('open', 'Issues 4', True, many=True), ic('x'), sheet_rows), 'Fix login redirect', 'fix/login')
    add('t3gap-issue-chip-phone', 'Phone: issue chip', 'Beta',
        P + 'On a phone the chip sits under the title beside the pull request chip. It opens the same list as a bottom sheet; a row opens the issue as a page, where it is unlinked. ' + BACK, L.phones(ph_c, ph_d))

    # ---------------------------------------------------------------- tracker sign-in: an API token in the keychain (the flow of enginehost-keychain-*), GitHub uses gh
    def chipx(kind, text):
        return '<span class="st %s"><i class="sd"></i>%s</span>' % (kind, text)

    def ghost(t, sm=True):
        return '<span class="ghost%s" role="button">%s</span>' % (' sm' if sm else '', t)

    def hrow(m, name, small, chips, action=''):
        return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span>' + L.pl(m) + '</span><span><b style="font-weight:500;color:var(--t1)">' + name + '</b><br><small class="t3" style="font-size:12px">' + small +
                '</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">' + chips + '</span><span style="display:flex;gap:6px">' + action + '</span></div>')

    def tracker_settings(gitlab, banner='', scrim=None, az=None, fj=None):
        rows = (hrow('GH', 'GitHub', 'Uses the gh sign-in on this computer · sam-arden', chipx('ok', 'Signed in')) + gitlab +
                (az or hrow('AZ', 'Azure DevOps', 'Address and API token, kept in your keychain', chipx('', 'Not connected'), ghost('Add token…'))) +
                (fj or hrow('FJ', 'Forgejo', 'Address and API token, kept in your keychain', chipx('', 'Not connected'), ghost('Add token…'))) +
                hrow('LN', 'Linear', 'API token, kept in your keychain', chipx('', 'Not connected'), ghost('Add token…')))
        inner = ('<div class="ph"><h3 style="font-size:18px">Source control</h3><span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">' + ic('x', 'ic') + '</span></span></div>'
                 '<div class="pad" style="gap:0">' + banner + '<div style="display:flex;align-items:center;gap:8px;padding:6px 0 8px"><b style="font-weight:500;flex:1;color:var(--t1)">Issue trackers ' + L.BETA + '</b></div>'
                 '<div class="t3" style="font-size:12.5px;padding-bottom:6px">GitHub uses your gh sign-in. Tokens you add for other trackers are kept in your keychain and never shown again.</div>'
                 '<div class="tbl">' + rows + '</div></div>')
        return L.settings_body('s-source', inner, scrim)

    def kfield(label, value_html, hint):
        return '<div class="fld"><label>%s</label><div class="inp">%s</div><small class="hint">%s</small></div>' % (label, value_html, hint)

    def kdlg(h, p, body, acts, width=440):
        return '<div class="scrim"><div class="dlg" style="width:%dpx"><h4>%s</h4><p>%s</p>%s<div class="acts">%s</div></div></div>' % (width, h, p, body, acts)
    mask = '<span class="v mono">••••••••••••••••••••</span>'
    HK = 'Address and API token, kept in your keychain'
    gl_none = hrow('GL', 'GitLab', 'API token, kept in your keychain', chipx('', 'Not connected'), ghost('Add token…'))
    gl_saved = hrow('GL', 'GitLab', 'Saved in your keychain · gitlab.com', chipx('ok', 'Saved'), ghost('Replace…') + ghost('Remove…'))
    az_saved = hrow('AZ', 'Azure DevOps', 'Saved in your keychain · dev.azure.com/orbyn', chipx('ok', 'Saved'), ghost('Replace…') + ghost('Remove…'))
    fj_saved = hrow('FJ', 'Forgejo', 'Saved in your keychain · git.orbyn.dev', chipx('ok', 'Saved'), ghost('Replace…') + ghost('Remove…'))
    gl_rej = hrow('GL', 'GitLab', 'Saved in your keychain · gitlab.com. GitLab rejected the token.', chipx('err', 'Rejected'), ghost('Replace…') + ghost('Remove…'))
    fj_down = hrow('FJ', 'Forgejo', 'Saved in your keychain · git.orbyn.dev. No answer from that address.', chipx('warn', 'Can’t reach'), ghost('Retry') + ghost('Replace…'))
    tok = kfield('API token', mask, 'Hidden while you type. Never written to a file or a log.')
    acts_save = '<span class="ghost" role="button">Cancel</span><span class="btn" role="button">Save token</span>'
    TOKP = 'Paste the token. Orbyn saves it in your keychain and does not show it again.'
    add('t3gap-tracker-token-enter', 'Source control: enter a tracker’s API token', 'Beta',
        P + 'Add token… on Azure DevOps, Forgejo, GitLab or Linear (GitLab here) opens the dialog of the engine key flow, with the word key changed to token: a token field, hidden as it is typed and pasted, and two buttons. GitLab also asks for its address, already filled with gitlab.com: change it for a self-hosted server. '
        'Save token saves the token to the keychain and closes the dialog. There is no Show button: after saving, the token is not shown anywhere again. GitHub has no such step, it reads the gh sign-in. The first-time question (Let Orbyn keep it in your keychain?) is the one of enginehost-keychain-ask, with the tracker’s name. ' + BACK,
        tracker_settings(gl_none, scrim=kdlg('GitLab API token', TOKP, kfield('GitLab address', '<span class="v mono">gitlab.com</span>', 'Leave gitlab.com, or enter your own server, for example gitlab.example.com.') + tok, acts_save, 480)))
    add('t3gap-tracker-token-enter-forgejo', 'Source control: enter a Forgejo address and token', 'Beta',
        P + 'Forgejo has no single host, so its dialog asks for the address first (your own server or Codeberg) and then the token. Both are required. Only the address is shown again later, never the token. ' + BACK,
        tracker_settings(gl_none, scrim=kdlg('Forgejo address and token', TOKP, kfield('Forgejo address', '<span class="v mono">git.orbyn.dev</span>', 'Your own Forgejo server, or codeberg.org.') + tok, acts_save, 480)))
    add('t3gap-tracker-token-enter-azure', 'Source control: enter an Azure DevOps organisation and token', 'Beta',
        P + 'Azure DevOps belongs to an organisation, so its dialog asks for the organisation URL (dev.azure.com/name) and then the token. Only the URL is shown again later, never the token. ' + BACK,
        tracker_settings(gl_none, scrim=kdlg('Azure DevOps organisation and token', TOKP, kfield('Organisation URL', '<span class="v mono">dev.azure.com/orbyn</span>', 'The address of your organisation, as dev.azure.com/name.') + tok, acts_save, 480)))
    add('t3gap-tracker-token-saved', 'Source control: a tracker’s token is saved', 'Beta',
        P + 'After saving, the row says “Saved in your keychain” and the address it was saved for (GitLab: gitlab.com or your server, Forgejo: its address, Azure DevOps: the organisation URL). It does not show the token, a part of it or when it was last used. Two quiet actions: Replace… (the same dialog with its own sentence, as in enginehost-keychain-replace) and Remove… (asks first, as in enginehost-keychain-revoke). '
        'The issues list reads the tracker as soon as it is saved. ' + BACK,
        tracker_settings(gl_saved, az=az_saved, fj=fj_saved))
    add('t3gap-tracker-token-rejected', 'Source control: the tracker rejected the token', 'Beta',
        P + 'The tracker answered that the token is no good. The banner says what happened and what to do, in two actions: Replace… and Remove…. The address stays as it was saved and the token is never shown. The Issues list shows the same state in that tracker’s section while the other trackers still list. ' + BACK,
        tracker_settings(gl_rej, '<div class="banner err" style="margin:6px 0">%s<div>GitLab didn’t accept the saved token. Replace it or remove it.</div><div class="end"></div></div>' % ic('alert')))
    add('t3gap-tracker-host-unreachable', 'Source control: the saved address does not answer', 'Beta',
        P + 'When the address of a Forgejo, self-hosted GitLab or Azure DevOps tracker does not answer (a typo, a server that is down, no network to it), the row says Can’t reach instead of Rejected, because the token may be fine. The banner names the address. Retry asks again; Replace… edits the address or the token. The Issues list shows that tracker as Unavailable while the others still list. ' + BACK,
        tracker_settings(gl_saved, '<div class="banner warn" style="margin:6px 0">%s<div>Orbyn could not reach git.orbyn.dev. Check the address, or try again.</div><div class="end"></div></div>' % ic('alert'), fj=fj_down))

    # ---------------------------------------------------------------- linked issues in the thread's Details card, and linking an issue from a thread with none
    import re as _re
    DET = L.sec('thread-details')
    DETN = L.sec('details-popover-narrow')
    PRROW = _re.compile(r'<div class="drow" role="button" tabindex="0" aria-label="Pull requests">.*?</div>', _re.S)
    assert len(PRROW.findall(DET)) == 1 and len(PRROW.findall(DETN)) == 1

    def drow_issue(k, first=False):
        d = L.ISSUES[k]
        return ('<div class="drow" role="button" tabindex="0" aria-label="Issue %s, %s"><span role="img" aria-label="%s">%s</span><span class="dl">%s</span><span class="dv" style="min-width:0"><span class="row1" style="flex-wrap:wrap;justify-content:flex-end;row-gap:4px"><span class="t2" style="white-space:nowrap">%s · %s</span><span class="pillx">%s</span></span><small>%s</small></span>'
                '<span class="ghost sm" role="button" aria-label="Unlink %s" style="margin-left:8px">Unlink</span></div>'
                % (d['key'], L.STATE_WORD[d['state']], L.STATE_WORD[d['state']], L.state_ic(d['state'], '' if d['state'] == 'open' else 'color:var(--t3)'), 'Issues' if first else '', d['tr'], d['key'], L.STATE_WORD[d['state']], d['title'], d['key']))
    LINK = '<div class="drow act" role="button" tabindex="0" aria-label="Link an issue">%s<span class="dl">Link an issue…</span><span class="dv"><span class="row1"></span></span></div>' % ic('link', 'ic')
    NONE = '<div class="drow" aria-label="Issues">%s<span class="dl">Issues</span><span class="dv"><span class="row1"><span class="t3">None linked</span></span></span></div>' % ic('hash', 'ic')

    def details_with(sec_html, rows, sid, title, label, desc):
        st = sec_html[sec_html.index('<div class="stage">'):sec_html.rindex('</section>')]
        st = PRROW.sub(lambda m: m.group(0) + rows, st, count=1)
        return (sid, title, label, desc, st)
    DNOTE = ' The Details popover is the existing one; the Issues rows sit under Pull requests. ' + BACK
    out.append(details_with(DET, drow_issue('g412', True), 't3gap-thread-details-issue-one', 'Details: one linked issue', 'Beta',
        P + 'A thread with a linked issue lists it in Details: the state as a shape and a word, the key, the title and the tracker, and Unlink on the row (it removes the link from this thread only and leaves the issue untouched). Pressing the row opens the issue beside the thread.' + DNOTE))
    out.append(details_with(DET, drow_issue('g412', True) + drow_issue('l87') + drow_issue('g391') + drow_issue('g388') + LINK, 't3gap-thread-details-issues-several', 'Details: several linked issues', 'Beta',
        P + 'Several issues are listed one row each, from different trackers (GitHub, Linear). A closed issue stays linked and shows its closed glyph: a tick for Closed (#391), a slashed ring for Closed as not planned (#388, GitHub only). Link an issue… under the rows links one more.' + DNOTE))
    out.append(details_with(DET, NONE + LINK, 't3gap-thread-details-issue-none', 'Details: no linked issue', 'Beta',
        P + 'A thread with no issue says None linked and offers Link an issue…, which opens the issue picker (next frames). Nothing else in Details changes.' + DNOTE))
    out.append(details_with(DETN, drow_issue('g412', True) + drow_issue('l87') + drow_issue('g388') + LINK, 't3gap-thread-details-issues-narrow', 'Details: linked issues, narrow window', 'Beta',
        P + 'In the narrow 320 px popover the same rows keep their shape; a long title truncates with an ellipsis and shows in full in a tooltip, and Unlink stays on the row.' + DNOTE))

    side_t2 = L.side_issues(None, {}, True)

    def picker(inner, acts, w=520, title='Link an issue'):
        return '<div class="scrim"><div class="dlg" style="width:%dpx"><h4>%s</h4>%s<div class="acts">%s</div></div></div>' % (w, title, inner, acts)
    srch = lambda t='': ('<div class="field" style="height:34px;border-radius:10px;padding:0 10px;gap:6px">%s<span class="%s">%s</span></div>' % (ic('search'), 'v' if t else 'fph', t or 'Search by number or words'))

    def cand(k, sel=False):
        d = L.ISSUES[k]
        mono, host, scope = L.TRK[d['tr']]
        return ('<div class="prr" style="grid-template-columns:minmax(0,1fr) auto%s"><span class="tt"><span role="img" aria-label="%s">%s</span><span class="n">%s</span><b>%s</b></span><span class="wt">%s</span><span class="mt"><span>%s</span><span class="t3">%s</span></span></div>'
                % (';background:var(--sel)' if sel else '', L.STATE_WORD[d['state']], L.state_ic(d['state']), d['key'], d['title'], L.cmt(d['cm']), d['tr'], scope))
    PNOTE = ' Entry: Link an issue… in Details. The picker searches the connected trackers and links the chosen issue to this thread. ' + BACK

    def thread_back(extra, panel=None):
        return L.wide(side_t2, L.thread_main('', '', '', panel or None), height=700, extra=extra)
    add('t3gap-thread-link-issue-picker', 'Thread: link an issue', 'Beta',
        P + 'Link an issue… opens a search over the issues of every connected tracker, merged as on the Issues page (a number, words or a pasted issue link). Each result shows its state glyph, key, title, comment count, tracker and repository; an issue this thread already has is not offered. '
        'Link adds the chosen issue: the thread gets the chip and a row in Details.' + PNOTE,
        thread_back(picker(srch('icon') + '<div style="padding-top:4px">%s%s%s</div>' % (cand('g409', True), cand('l91'), cand('g391')), '<span class="ghost">Cancel</span><span class="btn">Link</span>')))
    skp = '<div style="display:flex;flex-direction:column;gap:6px;padding:10px 12px"><span class="skel" style="width:60%;border-radius:6px"></span><span class="skel" style="width:35%;border-radius:6px"></span></div>'
    add('t3gap-thread-link-issue-loading', 'Thread: link an issue, loading', 'Beta',
        P + 'The search box is usable at once; the results are quiet static bars while the trackers answer, after the usual 400 ms. Link stays dimmed until a row is chosen.' + PNOTE,
        thread_back(picker(srch('icon') + skp + skp + skp, '<span class="ghost">Cancel</span><span class="btn" style="opacity:.55">Link</span>')))
    add('t3gap-thread-link-issue-no-tracker', 'Thread: link an issue, no tracker connected', 'Beta',
        P + 'With no tracker connected there is nothing to search: the dialog says so and the one action is Open Settings, at Source control. GitHub needs only the gh sign-in; the others an API token in the keychain (see the tracker token frames).' + PNOTE,
        thread_back(picker('<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start;padding:6px 0">%s<b style="font-weight:500;color:var(--t1)">Connect a tracker</b><span class="t3">Orbyn needs one tracker to find issues. GitHub uses your gh sign-in; Azure DevOps, Forgejo, GitLab and Linear use an API token.</span></div>' % ic('plug', 'ic'),
                           '<span class="ghost">Cancel</span><span class="btn">Open Settings</span>')))
    add('t3gap-thread-link-issue-error', 'Thread: link an issue, can’t read', 'Beta',
        P + 'If the trackers cannot be read the dialog says what failed and that nothing changed, with Retry. When only one tracker fails, the others still list and a red line under the search names it (for example GitLab: the saved token was rejected, Replace it in Settings).' + PNOTE,
        thread_back(picker(srch('icon') + '<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start;padding:10px 0"><span style="color:var(--red)">%s</span><b style="font-weight:500;color:var(--t1)">Can’t read your trackers</b><span class="t3">GitHub and Linear did not answer. Nothing is changed. Retry asks again.</span></div>' % ic('x', 'ic'),
                           '<span class="ghost">Cancel</span><span class="btn" style="opacity:.55">Link</span><span class="ghost">%sRetry</span>' % ic('refresh'))))
    NARROW_LINK = picker(srch('icon') + '<div style="padding-top:4px">%s%s</div>' % (cand('g409', True), cand('l91')), '<span class="ghost">Cancel</span><span class="btn">Link</span>', 460)
    add('t3gap-thread-link-issue-narrow', 'Thread: link an issue, narrow window', 'Beta',
        P + 'In a 640 px window the dialog narrows to 460 px; rows keep their glyph, key and title on one line and the tracker and repository under it.' + PNOTE,
        L.narrow(L.thread_main('', '', '', ' '), 640, 700, extra=NARROW_LINK))
    return out
