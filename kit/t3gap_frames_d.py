"""T3 gaps, part D: Issues fields that the app's contract types (web/src/features/issues/contract.ts and docs/issues.md at orbyn-engineering f6b5067ee) but the first
frames did not draw: paging through more results, a closed issue's closed date, and the linked items on an issue (pull requests and threads). All Beta.

What the code carries, and nothing more:
- Paging: `IssueList.next_cursors` maps "<tracker> <scope>" to an opaque cursor; sending `cursors` reads one more page of just those scopes (up to 100 issues each), same filters.
  Forward only: there is no previous page and no page number. `counts` are the tracker's open and closed totals. A tracker that fails goes in `failed` with the service's message.
- Closed date: `IssueSummary.closed_at` (optional) and `state.close_reason` ("completed" | "not_planned" | null).
- Linked items: `linked_pull_requests` is `{repository, number, title, url, state: open|closed|merged, is_draft, closes_issue}` and `[]` when the tracker reports none; there is no
  CI or checks field. `linked_threads` is thread ids; the thread's title, run state, age, engine and branch come from the app's own thread list.
"""
P = 'Beta. '
BACK = ('Beta: Engineering 4 builds the backend and Engineering 1 the interface. Fields follow the Issues contract of the app (docs/issues.md); every name, number and label in the frame is a sample.')

NEW_ISSUES = {
    'g377': dict(tr='GitHub', key='#377', title='Dark mode flashes white on first paint', state='open', labels=[('bug', 4)], who=[('MK', 2)], upd='3d', author='mika', cm=1),
    'g372': dict(tr='GitHub', key='#372', title='Worktree cleanup keeps stale branches', state='open', labels=[('bug', 4), ('git', 3)], who=[], upd='4d', author='sam', cm=2),
    'g366': dict(tr='GitHub', key='#366', title='Crew card truncates long names', state='open', labels=[('design', 2)], who=[('RC', 1)], upd='6d', author='riley', cm=0),
    'g351': dict(tr='GitHub', key='#351', title='Terminal bell is silent', state='open', labels=[('a11y', 3)], who=[], upd='8d', author='mika', cm=1),
}
CLOSED_WHEN = {'g391': '5 days ago', 'g388': '9 days ago', 'l70': '1 week ago', 'fj18': '1 week ago'}


def frames(L):
    ic = L.ic
    L.ISSUES.update(NEW_ISSUES)
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    side = L.side_issues('issues')
    head = L.page_head('Issues')
    scope = 'orbyn-dev/orbyn-engineering'

    # ------------------------------------------------------------------ paging
    def sec(tracker, keys, foot='', closed=False):
        rows = ''
        for k in keys:
            r = L.issue_row(k)
            if closed:
                a = L.ISSUES[k]['author']
                old = 'opened by %s</span>' % a
                assert r.count(old) == 1, k
                r = r.replace(old, 'opened by %s · closed %s</span>' % (a, CLOSED_WHEN[k]))
            rows += r
        return L.tracker_head(tracker) + ('<div class="tbl">%s</div>' % rows) + foot

    def groups(secs):
        return '<div class="pad" style="padding-top:0"><div class="tbl">%s</div>%s</div>' % (L.issue_head_row(), secs)

    # the app's LoadMoreRow: one row after the last issue of the whole list (not one per tracker), a button that says Load more; busy while the next page is read
    more = '<div style="padding:10px 4px 4px"><span class="ghost sm" role="button">Load more</span></div>'
    busy = '<div style="padding:10px 4px 4px"><span class="ghost sm" role="button" aria-busy="true" style="opacity:.8"><i class="spin" aria-label="Working" style="margin-right:6px"></i>Load more</span></div>'
    failed = ('<div style="padding:10px 4px 4px;display:flex;align-items:center;gap:10px;flex-wrap:wrap"><span class="ghost sm" role="button">Load more</span>'
              '<span role="alert" style="display:inline-flex;align-items:center;gap:8px;font-size:13px;color:var(--t2)"><span style="color:var(--red);display:inline-flex">%s</span>Couldn’t load more. GitHub did not answer.</span></div>' % ic('x', 'ic sm', 'color:var(--red)'))
    tb = L.issue_toolbar('open', ('Open · 142', 'Closed · 311', 'All'))
    gh_first = ['g412', 'g409', 'g405', 'g398']
    gh_all = gh_first + ['g377', 'g372', 'g366', 'g351']
    ln = ['l87', 'l91']

    def page(secs, h=820, foot=''):
        return L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, tb, groups(secs + foot)), height=h)

    add('t3gap-issues-paging-more', 'Issues: more results, Load more', 'Beta',
        P + 'A tracker lists up to 100 issues per project at a time. When any tracker has more, one Load more row follows the last issue of the whole list (the service sends one cursor per tracker and project; Load more sends them all once, with the same filters). '
        'The next page is added under the rows already there, so the list never jumps back to the top. Paging goes forward only: there is no previous page and no page number, and no row once nothing is left. The totals on the Open and Closed tabs are the trackers’ own counts. ' + BACK,
        page(sec('GitHub', gh_first) + sec('Linear', ln), 820, more))
    add('t3gap-issues-paging-loading', 'Issues: loading the next page', 'Beta',
        P + 'While the next page is read the Load more button is busy and a second press does nothing; the rows stay and the list keeps its place. The latest request wins if the filters change meanwhile. ' + BACK,
        page(sec('GitHub', gh_first) + sec('Linear', ln), 820, busy))
    add('t3gap-issues-paging-last', 'Issues: the last page', 'Beta',
        P + 'The service sends no cursor once every tracker is read, so after the last page is added the list simply ends: no Load more row, no empty page. ' + BACK,
        page(sec('GitHub', gh_all) + sec('Linear', ln), 960))
    add('t3gap-issues-paging-error', 'Issues: could not load the next page', 'Beta',
        P + 'When the next page fails, the rows already loaded stay and a line next to the Load more button says what failed in the service’s own words (the app says it in a toast; this line keeps it in place). Nothing changed. Pressing Load more again asks for the same page, so the button is the retry. ' + BACK,
        page(sec('GitHub', gh_first) + sec('Linear', ln), 820, failed))

    def prow(k, closed=False):
        d = L.ISSUES[k]
        second = '%s · opened by %s' % (d['tr'], d['author']) + (' · closed %s' % CLOSED_WHEN[k] if closed else '')
        return ('<div class="prow"><b style="font-weight:500"><span class="t3" style="font-weight:400;margin-right:6px">%s</span>%s</b><span class="t3" style="font-size:12px;display:block;max-width:100%%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s</span>'
                '<span style="display:flex;gap:6px;align-items:center">%s%s%s<span class="t3" style="font-size:12px;margin-left:auto">%s</span></span></div>'
                % (d['key'], d['title'], second, L.pillstate(d['state']), ''.join(L.label(n, c) for n, c in d['labels'][:1]), L.cmt(d['cm']), d['upd']))
    pill = lambda t, on=False: '<span class="pill%s">%s</span>' % (' on' if on else '', t)
    tabs = '<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">%s%s%s</div>' % (pill('Open · 142', True), pill('Closed · 311'), pill('All'))
    pm = ['g412', 'g409', 'l87', 'g405']
    pa = L.phone(tabs + '<div class="list">%s<div style="padding:4px 0 12px"><span class="ghost sm" role="button" style="align-self:flex-start">Load more</span></div></div>' % ''.join(prow(k) for k in pm), 'Issues', None, 'font-size:19px')
    pb = L.phone(tabs + '<div class="list">%s<div style="padding:4px 0 12px;display:flex;flex-direction:column;gap:8px"><span class="ghost sm" role="button" style="align-self:flex-start">Load more</span>'
                 '<span role="alert" style="display:flex;gap:8px;align-items:center;font-size:13px;color:var(--t2)"><span style="color:var(--red);display:inline-flex">%s</span>Couldn’t load more. GitHub did not answer.</span></div></div>'
                 % (''.join(prow(k) for k in pm), ic('x', 'ic sm', 'color:var(--red)')), 'Issues', None, 'font-size:19px')
    add('t3gap-issues-paging-phone', 'Phone: more results', 'Beta',
        P + 'The merged phone list ends with one Load more for what is left (the phone list has no sections). The second phone shows the same place after a failed page: the rows kept, the Load more button (pressing it again is the retry) and a line saying what failed. ' + BACK,
        L.phones(pa, pb))

    # ------------------------------------------------------------------ pieces shared by the detail frames
    def comment(who, c, when, text):
        return ('<div class="card" style="gap:6px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span></div><span class="t2">%s</span></div>'
                % (L.av(who, c), 'riley' if who == 'RC' else 'sam' if who == 'SR' else 'mika', when, text))

    def event(text, when):
        return '<div class="t3" style="font-size:12.5px;display:flex;gap:8px;align-items:center;padding:0 4px">%s<span>%s</span><span style="margin-left:auto;font-size:12px">%s</span></div>' % (ic('rec', 'ic sm', 'width:8px;height:8px'), text, when)

    def body_card(author, ini, c, text):
        return ('<div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px">%s<b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">opened 2 weeks ago</span></div><span class="t2">%s</span></div>' % (L.av(ini, c), author, text))

    def facts(k, opened, closed=None):
        d = L.ISSUES[k]
        st = d['state']
        stbtn = '<span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, %s">%s%s%s</span>' % (L.STATE_WORD[st], L.state_ic(st, '' if st == 'open' else 'color:var(--t3)'), L.STATE_WORD[st], L.PLANNED)
        who = L.avs(d['who']) if d['who'] else '<span class="t3">None</span>'
        cl = ('<div class="kv"><span>Closed</span><b>%s</b></div>' % closed) if closed else ''
        return ('<div class="card" style="gap:2px"><div class="kv"><span>State</span><b>%s</b></div><div class="kv"><span>Repository</span><b>%s</b></div><div class="kv"><span>Tracker</span><b>%s · github.com</b></div><div class="kv"><span>Author</span><b>%s</b></div>'
                '<div class="kv"><span>Labels</span><b style="display:flex;gap:4px;align-items:center">%s</b></div><div class="kv"><span>Assignees</span><b style="display:flex;gap:4px;align-items:center">%s</b></div>'
                '<div class="kv"><span>Opened</span><b>%s</b></div>%s<div class="kv"><span>Updated</span><b>%s</b></div></div>'
                % (stbtn, scope, d['tr'], d['author'], ''.join(L.label(n, c) for n, c in d['labels']), who, opened, cl, closed or '4 min ago'))

    def dhead(k, count):
        d = L.ISSUES[k]
        return ('<div class="ph bar"><h3>%s</h3><span class="sub">%s · %s</span><div class="acts"><span class="ghost">Open on GitHub</span>'
                '<span class="ghost sm" role="button" aria-label="%s">%s%s</span><span class="icb" role="button" aria-label="Link to thread">%s</span><span class="icb" role="button" aria-label="Refresh issue">%s</span></div></div>'
                % (d['title'], d['key'], scope, 'Linked threads' if count is None else 'Linked from %d threads' % count, ic('chat'), '' if count is None else count, ic('link'), ic('refresh')))

    def prs_card(rows, empty=False):
        n = rows.count('role="link"')
        title = 'Linked pull requests' if empty else 'Linked pull requests · %d' % n
        inner = '<span class="t3" style="font-size:12.5px;padding:2px 0 4px">No pull request is linked to this issue.</span>' if empty else rows
        return '<div class="card" style="gap:2px"><div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">%s</b></div>%s</div>' % (title, inner)

    def pr_row(title, state, repo, num, closes=True, draft=False):
        muted = state in ('merged', 'closed')
        word = 'Draft' if draft else {'open': '', 'merged': 'Merged', 'closed': 'Closed'}[state]
        pill = ('<span class="pillx" style="height:18px;font-size:11px;flex:none">%s</span>' % word) if word else ''
        sub = repo + (' · <span style="color:var(--t2)">Closes this issue</span>' if closes else '')
        return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;gap:2px;padding:6px 0;border-top:1px solid var(--line)"><span style="display:flex;align-items:center;gap:8px;min-width:0">%s'
                '<b style="font-weight:500;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;%s">%s</b>%s<span class="t3" style="margin-left:auto;font-size:12px;font-variant-numeric:tabular-nums;flex:none">#%d</span></span>'
                '<span class="t3" style="font-size:12px;padding-left:24px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></div>'
                % (ic('pr', 'ic sm', 'color:var(--t3);flex:none' if muted or draft else 'flex:none'), 'color:var(--t3)' if muted else 'color:var(--t1)', title, pill, num, sub))

    def lt(title, eng, branch, state, when=''):
        res = '<span class="res blue"><i class="spin" aria-label="Working"></i>Running</span>' if state == 'running' else '<span class="t3" style="font-size:12px">%s</span>' % when
        return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;gap:2px;padding:6px 0;border-top:1px solid var(--line)"><span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b><span style="margin-left:auto">%s</span></span>'
                '<span class="t3" style="font-size:12px">%s · <span class="mono">%s</span></span></div>' % (title, res, eng, branch))

    def threads_card(rows='', n=0, empty=False, err=False):
        if err:
            inner = ('<div role="alert" style="display:flex;flex-direction:column;gap:8px;padding:2px 0"><span style="display:flex;gap:8px;align-items:center;font-size:12.5px;color:var(--t2)"><span style="color:var(--red);display:inline-flex">%s</span>Couldn’t read the linked threads. Nothing changed.</span>'
                     '<span class="ghost sm" role="button" style="align-self:flex-start">%sRetry</span></div>' % (ic('x', 'ic sm', 'color:var(--red)'), ic('refresh')))
            return '<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>%s</div>' % inner
        title = 'Linked threads' if empty else 'Linked from %d thread%s' % (n, '' if n == 1 else 's')
        inner = '<span class="t3" style="font-size:12.5px">No thread is linked to this issue yet.</span>' if empty else rows
        return ('<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">%s</b></div>%s'
                '<span class="ghost sm" role="button" style="align-self:flex-start;margin-top:4px">%sLink to a thread…</span></div>' % (title, inner, ic('link')))

    def detail(k, left, right, count, h=None):
        return '<div class="ecol">%s<div class="cols"><div class="blk" style="gap:12px">%s</div><div class="blk" style="gap:10px">%s</div></div></div>' % (dhead(k, count), left, right)

    pr_side = L.side_pr().replace('<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>', '<div class="nav"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>').replace(
        '<div class="nav"><svg class="ic"><use href="#i-hash"/></svg>Issues', '<div class="nav on"><svg class="ic"><use href="#i-hash"/></svg>Issues')

    # ------------------------------------------------------------------ closed date
    add('t3gap-issue-closed-date', 'Issues: closed date in the list', 'Beta',
        P + 'On the Closed tab a closed issue’s line under the title adds when it was closed, from the tracker’s `closed_at`: “opened by sam · closed 9 days ago”. The state column says how it ended: Closed, or Closed as not planned where the tracker says so (GitHub, #388). '
        'A tracker that does not give a closed date shows the line without it. The Updated column is unchanged. ' + BACK,
        L.wide(side, '<div class="ecol">%s%s%s</div>' % (head, L.issue_toolbar('closed', ('Open · 142', 'Closed · 311', 'All')),
                                                         groups(sec('GitHub', ['g391', 'g388'], closed=True) + sec('Linear', ['l70'], closed=True) + sec('Forgejo', ['fj18'], closed=True))), height=800))

    body391 = body_card('mika', 'MK', 2, 'Rows in Settings move up and down when the scope picker changes between <span class="code">This Mac</span> and a project. Expected: the rows keep their place.')
    c391 = comment('SR', 2, '6 days ago', 'Fixed in the scope picker. Closing.')
    add('t3gap-issue-closed-date-detail', 'Issue: closed date', 'Beta',
        P + 'A closed issue gets a Closed row in the facts, under Opened, with the date from `closed_at` (“5 days ago”). The activity ends with the tracker’s own closed event. The row is not drawn when the tracker gives no closed date. ' + BACK,
        L.wide(pr_side, detail('g391', body391 + prs_card(pr_row('Keep Settings rows in place on scope change', 'merged', 'orbyn-engineering', 150)) + '<div class="card" style="gap:8px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Activity · 3</b></div>%s%s</div>' % (event('mika labeled <b style="font-weight:500;color:var(--t2)">bug</b>', '2 weeks ago'), event('sam closed this', '5 days ago')) + c391,
                                                      facts('g391', '2 weeks ago', '5 days ago') + threads_card(lt('Settings scoped rows', 'Claude Code', 'fix/scope-rows', 'done', '5d'), 1), 1), height=800))
    body388 = body_card('sam', 'SR', 2, 'Windows on ARM needs its own build target and a signed installer.')
    add('t3gap-issue-closed-date-not-planned', 'Issue: closed as not planned, with its date', 'Beta',
        P + 'Closed as not planned shows the same Closed row with its date, and the state button keeps its own glyph and words. Where the tracker gives no reason the state reads plain Closed. ' + BACK,
        L.wide(pr_side, detail('g388', body388 + prs_card('', True) + '<div class="card" style="gap:8px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Activity · 1</b></div>%s</div>' % event('sam closed this as not planned', '9 days ago'),
                                                      facts('g388', '3 weeks ago', '9 days ago') + threads_card(empty=True), 0), height=800))
    pd1 = L.phone('<div class="list" style="gap:10px;padding-top:6px"><div class="card" style="gap:2px"><div class="kv"><span>State</span><b>%s Closed</b></div><div class="kv"><span>Opened</span><b>2 weeks ago</b></div><div class="kv"><span>Closed</span><b>5 days ago</b></div></div></div>' % ic('ok', 'ic sm', 'color:var(--t3)'),
                  'Settings rows jump when a scope changes', '#391 · GitHub <span class="pillx" style="margin-left:6px">Closed</span>')
    pd2 = L.phone('<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">%s%s%s</div><div class="list">%s%s</div>' % (pill('Open · 142'), pill('Closed · 311', True), pill('All'), prow('g391', True), prow('g388', True)), 'Issues', None, 'font-size:19px')
    add('t3gap-issue-closed-date-phone', 'Phone: closed date', 'Beta',
        P + 'On the phone the issue page shows the Closed row in its facts (first phone), and the list line carries the closed date too (second phone, Closed tab). ' + BACK,
        L.phones(pd1, pd2))

    # ------------------------------------------------------------------ linked items
    body412 = body_card('riley', 'RC', 1, 'After sign-in the app opens <span class="code">/home</span> even when <span class="code">next</span> names another page. Steps: open <span class="code">/settings</span> signed out, sign in, and watch the address.')
    c412 = comment('SR', 2, '1 day ago', 'Reproduced. The redirect reads <span class="code">next</span> but never uses it.')
    prs_two = pr_row('Return to the page people came from', 'open', 'orbyn-engineering', 142) + pr_row('Keep the next parameter when signing in', 'merged', 'orbyn-engineering', 131, False)
    th_two = lt('Fix login redirect', 'Claude Code', 'fix/login', 'running') + lt('Try cookie-based redirect', 'Codex', 'fix/login-cookie', 'done', '1d')
    add('t3gap-issue-linked-items', 'Issue: linked pull requests and threads', 'Beta',
        P + 'Two lists of what the issue is linked to. Linked pull requests are what the tracker itself reports: each row has the state (a quiet icon and Merged, Closed or Draft; an open pull request has no label), the title, the number, its repository and “Closes this issue” when the tracker says the pull request closes it. '
        'There is no CI or checks status, because the contract carries none. Linked threads are the threads that link this issue: title, Running or the time since the last change, engine and branch. Opening a row opens the pull request or the thread. ' + BACK,
        L.wide(pr_side, detail('g412', body412 + prs_card(prs_two) + c412, facts('g412', '2 days ago') + threads_card(th_two, 2), 2), height=800))
    prs_many = (pr_row('Return to the page people came from', 'open', 'orbyn-engineering', 142) + pr_row('Draft: read next in the router', 'open', 'orbyn-engineering', 150, True, True)
                + pr_row('Keep the next parameter when signing in', 'merged', 'orbyn-engineering', 131, False) + pr_row('Try cookies for the return page', 'closed', 'orbyn-engineering', 127, False)
                + pr_row('Docs: how sign-in returns people', 'open', 'orbyn-docs', 58, False))
    th_many = (lt('Fix login redirect', 'Claude Code', 'fix/login', 'running') + lt('Try cookie-based redirect', 'Codex', 'fix/login-cookie', 'done', '1d') + lt('Check callers of after()', 'Codex', 'fix/login', 'done', '3h')
               + lt('Where is inside() used?', 'Claude Code', 'fix/login', 'done', '3h') + lt('Add a test for next', 'Claude Code', 'fix/login-test', 'done', '2d') + lt('Write the migration note', 'OpenCode', 'docs/login', 'done', '4d'))
    add('t3gap-issue-linked-many', 'Issue: many linked pull requests and threads', 'Beta',
        P + 'With many links each list keeps its order (the tracker’s order for pull requests, the oldest link first for threads) and the page scrolls; nothing is cut off. A pull request in another repository names it; a draft is quiet and labelled Draft; one that does not close the issue has no “Closes this issue”. ' + BACK,
        L.wide(pr_side, detail('g412', body412 + prs_card(prs_many) + c412, facts('g412', '2 days ago') + threads_card(th_many, 6), 6), height=1000))
    add('t3gap-issue-linked-empty', 'Issue: nothing linked', 'Beta',
        P + 'Neither a pull request nor a thread is linked. Linked pull requests says so; a tracker that reports no pull requests looks the same, because the service sends an empty list for it. Linked threads offers Link to a thread… ' + BACK,
        L.wide(pr_side, detail('g412', body412 + prs_card('', True) + c412, facts('g412', '2 days ago') + threads_card(empty=True), 0), height=800))
    add('t3gap-issue-linked-error', 'Issue: can’t read the linked threads', 'Beta',
        P + 'The issue and its pull requests arrive together, so they fail together (see Issue: can’t load). The thread links are a separate read; when only that fails, the pull requests and facts still show, and the Linked threads card says what failed, that nothing changed, and offers Retry. ' + BACK,
        L.wide(pr_side, detail('g412', body412 + prs_card(prs_two) + c412, facts('g412', '2 days ago') + threads_card(err=True), None), height=800))
    la = L.phone('<div class="list" style="gap:10px;padding-top:6px"><div class="card" style="gap:2px"><div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">Linked pull requests · 2</b></div>%s</div>'
                 '<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked from 2 threads</b></div>%s<span class="ghost sm" role="button" style="align-self:flex-start;margin-top:4px">%sLink to a thread…</span></div></div>'
                 % (prs_two, th_two, ic('link')), 'Login sends people back to /home', '#412 · GitHub <span class="pillx" style="margin-left:6px">Open</span>')
    lb = L.phone('<div class="list" style="gap:10px;padding-top:6px"><div class="card" style="gap:2px"><div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">Linked pull requests</b></div><span class="t3" style="font-size:12.5px;padding:2px 0 4px">No pull request is linked to this issue.</span></div>'
                 '<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div><div role="alert" style="display:flex;flex-direction:column;gap:8px"><span style="display:flex;gap:8px;align-items:center;font-size:12.5px;color:var(--t2)"><span style="color:var(--red);display:inline-flex">%s</span>Couldn’t read the linked threads. Nothing changed.</span>'
                 '<span class="ghost sm" role="button" style="align-self:flex-start">%sRetry</span></div></div></div>' % (ic('x', 'ic sm', 'color:var(--red)'), ic('refresh')), 'Login sends people back to /home', '#412 · GitHub <span class="pillx" style="margin-left:6px">Open</span>')
    add('t3gap-issue-linked-phone', 'Phone: linked pull requests and threads', 'Beta',
        P + 'One column: Linked pull requests, then Linked threads, each its own card. The second phone shows nothing linked for pull requests and the thread links that could not be read, with Retry. ' + BACK,
        L.phones(la, lb))
    return out
