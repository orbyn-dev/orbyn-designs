"""T3 gaps, part C: linked threads on a pull request and the thread family (real data), side chat replacement (Planned), and the Welcome page (Planned)."""
import re

REAL = ('Real data: GET /api/projects/{id}/pulls/{number}/linked-threads returns the threads linked to the pull request, and GET .../breakdown returns counts by change kind (files, added, modified, deleted, renamed) and lines added and deleted. '
        'Samples below are not real people or pull requests.')
FAM = ('Real data: GET /api/threads/{id}/family returns the whole family as one tree; the one stored edge is the parent thread, and relation names how a thread was made: fork, side or subagent. '
       'The screen is new: the app does not draw the family yet. Samples below are not real threads.')


def frames(L):
    ic = L.ic
    out = []

    def add(*a):
        out.append(a)

    # ================================================================ PR detail: linked threads and breakdown
    side_pr = L.side_pr()

    def pr_head():
        return ('<div class="ph bar"><h3>Return to the page people came from</h3><span class="sub">#142 · orbyn-engineering <span class="pillx">Open</span></span><div class="acts"><span class="ghost">Open on GitHub</span>'
                '<span class="icb" role="button" aria-label="More actions">%s</span></div></div>'
                '<div class="tabs2"><span class="tab2 on">Summary</span><span class="tab2">Guide</span><span class="tab2">Conversation · 3</span><span class="tab2">Files changed · 4</span><span class="tab2">Checks · 4</span></div>' % ic('more'))

    def seg(n, w, shade):
        return '<span style="flex:%d;height:8px;background:%s;border-radius:3px"></span>' % (w, shade) if w else ''

    def breakdown(state='ok'):
        title = '<div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Change breakdown</b><span>%s</span></div>'
        if state == 'error':
            return ('<div class="card" style="gap:6px">%s<span class="t3" style="font-size:12.5px">Can’t load the breakdown. GitHub did not send the file list.</span><span class="ghost sm" style="align-self:flex-start">%sRetry</span></div>'
                    % (title % '', ic('refresh')))
        sw = {'Added': 'var(--t1)', 'Modified': 'var(--t2)', 'Deleted': 'var(--line2)', 'Renamed': 'var(--t3)'}
        cell = lambda n, lab: ('<div style="display:flex;flex-direction:column;gap:2px"><b style="font-weight:500;font-size:16px;color:var(--t1)">%s</b>'
                               '<span class="t3" style="font-size:12px;display:inline-flex;align-items:center;gap:6px"><i style="width:8px;height:8px;border-radius:2px;background:%s;display:inline-block"></i>%s</span></div>' % (n, sw[lab], lab))
        return ('<div class="card" style="gap:10px">%s<div style="display:flex;gap:3px">%s%s%s%s</div>'
                '<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px">%s%s%s%s</div>'
                '<div class="kv" style="height:auto"><span>4 files</span><b><span class="num">+24 <span class="r" style="color:var(--t3)">−9</span></span> lines</b></div></div>'
                % (title % '', seg(1, 1, 'var(--t1)'), seg(2, 2, 'var(--t2)'), seg(0, 0, ''), seg(1, 1, 'var(--t3)'),
                   cell(1, 'Added'), cell(2, 'Modified'), cell(0, 'Deleted'), cell(1, 'Renamed')))

    def lt_row(title, meta, state, when=''):
        st = {'running': '<span class="res blue"><i class="spin" aria-label="Working"></i>Running</span>', 'done': '<span class="t3" style="font-size:12px">%s</span>' % when,
              'needs': '<span class="res amber">Needs you</span>', 'failed': '<span class="res red">%sFailed</span>' % ic('x')}[state]
        return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;gap:2px;padding:7px 0;border-top:1px solid var(--line)"><span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b><span style="margin-left:auto">%s</span></span>'
                '<span class="t3" style="font-size:12px">%s</span></div>' % (title, st, meta))
    three = (lt_row('Fix login redirect', 'Claude Code · <span class="mono">fix/login</span>', 'running') + lt_row('Redirect tests', 'Codex · <span class="mono">fix/login</span>', 'done', '2h') +
             lt_row('Try cookie-based redirect', 'Claude Code · <span class="mono">fix/login-cookie</span>', 'failed'))

    def linked_card(inner, n=''):
        return '<div class="card" style="gap:2px"><div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">Linked threads%s</b></div>%s</div>' % (n, inner)
    status = ('<div class="card" style="gap:2px"><div class="kv"><span>Status</span><b>Open</b></div><div class="kv"><span>Branch</span><b><span class="mono">fix/login → main</span></b></div>'
              '<div class="kv"><span>Review</span><b>Requested from @sam</b></div><div class="kv"><span>Conflicts</span><b>None</b></div></div>')
    summ = '<div class="card"><b style="font-weight:500">Summary</b><span class="t2">Login now returns people to the page they came from when <span class="code">next</span> points inside the app, and to <span class="code">/</span> otherwise.</span></div>'

    def pr_page(lcard, bcard):
        return '<div class="ecol">%s<div class="cols"><div class="blk" style="gap:12px">%s%s</div><div class="blk" style="gap:10px">%s%s</div></div></div>' % (pr_head(), summ, bcard, status, lcard)
    add('t3gap-linked-pr-detail', 'Pull request: linked threads and change breakdown', 'Real data',
        'The Summary tab gains two cards. Change breakdown counts the files by kind (added, modified, deleted, renamed) and the lines added and deleted, as a bar with the numbers under it, never colour alone. '
        'Linked threads replaces the single Thread row: every thread the service links to this pull request, each with its engine, branch and state; a row opens the thread. ' + REAL,
        L.wide(side_pr, pr_page(linked_card(three, ' · 3'), breakdown())))
    add('t3gap-linked-pr-detail-none', 'Pull request: no linked thread', 'Real data',
        'A pull request that no thread is linked to says so in the card; the breakdown is unaffected. ' + REAL,
        L.wide(side_pr, pr_page(linked_card('<span class="t3" style="font-size:12.5px;padding-top:2px">No thread is linked to this pull request.</span>'), breakdown())))
    sk = '<div style="display:flex;flex-direction:column;gap:6px;padding:7px 0;border-top:1px solid var(--line)"><span class="skel" style="width:55%;border-radius:6px"></span><span class="skel" style="width:35%;border-radius:6px"></span></div>'
    add('t3gap-linked-pr-detail-loading', 'Pull request: linked threads loading', 'Real data',
        'The card keeps its title and shows quiet static bars while the service answers, after the usual 400 ms. ' + REAL,
        L.wide(side_pr, pr_page(linked_card(sk + sk), breakdown())))
    err = '<span class="t3" style="font-size:12.5px">Can’t load the linked threads. Nothing is changed.</span><span class="ghost sm" style="align-self:flex-start;margin-top:4px">%sRetry</span>' % ic('refresh')
    add('t3gap-linked-pr-detail-error', 'Pull request: linked threads and breakdown can’t load', 'Real data',
        'Each card fails on its own: it says what failed, that nothing changed, and offers Retry. The rest of the page stays. ' + REAL,
        L.wide(side_pr, pr_page(linked_card(err), breakdown('error'))))

    def pr_phone_inner(cards):
        return ('<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden"><span class="pill on">Summary</span><span class="pill">Conversation</span><span class="pill">Files</span><span class="pill">Checks</span></div><div class="list" style="gap:10px">%s</div>' % cards)
    ph1 = L.phone(pr_phone_inner(breakdown() + linked_card(three, ' · 3')), 'Return to the page people came from', '#142 · orbyn-engineering')
    ph2 = L.phone(pr_phone_inner(breakdown() + linked_card('<span class="t3" style="font-size:12.5px;padding-top:2px">No thread is linked to this pull request.</span>')), 'Return to the page people came from', '#142 · orbyn-engineering')
    add('t3gap-linked-pr-phone', 'Phone: pull request linked threads', 'Real data',
        'The same two cards in one column below the tabs. The second phone shows a pull request with no linked thread. ' + REAL, L.phones(ph1, ph2))

    # ================================================================ thread family
    sd = L.side_issues(None, None, True)

    def rel(kind):
        return {'fork': ('Fork', 'fork'), 'side': ('Side chat', 'side'), 'subagent': ('Subagent', 'agent')}[kind]

    def relpill(kind):
        t, i = rel(kind)
        return '<span class="pillx" style="height:20px;gap:5px">%s%s</span>' % (ic(i, 'ic sm', 'width:12px;height:12px'), t)

    def stt(state, when=''):
        return {'running': '<span class="res blue"><i class="spin" aria-label="Working"></i>Running</span>', 'done': '<span class="t3" style="font-size:12px">%s</span>' % when,
                'needs': '<span class="res amber">Needs you</span>'}[state]

    def fam_row(title, kind, engine, state, when, depth, current=False, last=False):
        guide = ''
        if depth:
            guide = '<span style="width:%dpx;flex:none;display:inline-block"></span><span aria-hidden="true" style="flex:none;width:10px;height:10px;margin:0 2px 5px 0;border-left:1px solid var(--t3);border-bottom:1px solid var(--t3);border-radius:0 0 0 4px"></span>' % ((depth - 1) * 18)
        tag = relpill(kind) if kind else '<span class="pillx" style="height:20px">Root</span>'
        cur = '<span class="t3" style="font-size:11.5px">This thread</span>' if current else ''
        return ('<div class="prr" role="link" tabindex="0"%s style="grid-template-columns:minmax(0,1fr) auto%s"><span class="tt">%s%s<b>%s</b>%s</span><span class="wt">%s</span><span class="mt"><span style="padding-left:%dpx">%s</span></span></div>'
                % (' aria-current="true"' if current else '', ';background:var(--sel)' if current else '', guide, tag, title, cur, stt(state, when), 0, engine))
    def tree_html(cur):
        return (fam_row('Fix login redirect', None, 'Claude Code', 'running', '', 0, cur == 0) + fam_row('Try cookie-based redirect', 'fork', 'Claude Code', 'done', '1d', 1, cur == 1) +
                fam_row('Run the e2e shard', 'subagent', 'Claude Code', 'done', '1d', 2, cur == 2) + fam_row('Where is inside() used?', 'side', 'Claude Code', 'done', '3h', 1, cur == 3) +
                fam_row('Check callers of after()', 'subagent', 'Codex', 'done', '3h', 1, cur == 4))
    tree = tree_html(0)
    fam_chip = '<span class="prchip%s" role="button" aria-haspopup="dialog" aria-expanded="%s" aria-label="Linked threads">%sLinked 4</span>'

    def hdr(sub_extra, chip='', title='Fix login redirect'):
        return L.thread_head(chip, sub_extra, title)
    link = lambda t: '<span style="color:var(--t1);text-decoration:underline;text-underline-offset:2px" role="link" tabindex="0">%s</span>' % t
    rels = ''
    for cap, extra, title in [
        ('A fork: made from another thread to try a different approach.', '<span class="hm">%sFork of %s</span>' % (ic('fork'), link('Fix login redirect')), 'Try cookie-based redirect'),
        ('A side chat: made to ask something on the side. Planned: it is made as a linked thread, so it reads the same way.', '<span class="hm">%sSide chat of %s</span>' % (ic('side'), link('Fix login redirect')), 'Where is inside() used?'),
        ('A subagent: started by another thread to do one job.', '<span class="hm">%sSubagent of %s</span>' % (ic('agent'), link('Fix login redirect')), 'Check callers of after()'),
        ('The thread they come from: no “of” line, a chip with the number of threads below and beside it.', '', 'Fix login redirect')]:
        chip = (fam_chip % ('', 'false', ic('tree'))) if extra == '' else (fam_chip.replace('Linked 4', 'Linked 4') % ('', 'false', ic('tree')))
        rels += '<div style="border-bottom:1px solid var(--line);padding-bottom:8px"><div class="t3" style="padding:10px 28px 0;font-size:12px">%s</div>%s</div>' % (cap, hdr(extra, chip, title).replace('<div class="ph bar">', '<div class="ph bar" style="padding-top:10px">', 1))
    add('t3gap-family-header', 'Linked threads: the link in the thread header', 'Real data',
        'A thread made from another thread says so in its header: one quiet line after the branch, the relation (Fork, Side chat, Subagent) and the parent’s title as a link. Every thread in a family also gets a Linked chip with the number of other threads in its family. '
        'Four headers are stacked here; each is one frame in the app. ' + FAM,
        L.wide(sd, '<div class="ecol" style="overflow:hidden">%s</div>' % rels))

    pop = L.pop('<div class="ph0">Linked threads · 5 in this family</div>%s<div role="button" tabindex="0" aria-label="Start a linked thread" style="display:flex;align-items:center;gap:8px;padding:8px 14px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">%sStart a linked thread… %s</div>'
                % (tree, ic('plus'), L.PLANNED), 460, 'right:470px;top:38px', 'Linked threads')
    add('t3gap-family-tree', 'Linked threads: the family tree', 'Real data',
        'The chip opens the family as one tree, root first and every parent before its children, as the service returns it. Each row names the relation, the title, the engine and the state; the open thread is marked and shaded. Archived, settled and snoozed members stay in the tree, as the service keeps them. '
        'A row opens that thread. Start a linked thread is Planned (see the panel frame). ' + FAM,
        L.wide(sd, L.thread_main(fam_chip % (' on', 'true', ic('tree')), pop, '', None), height=700))

    def panel_tab(body_inner, title_b='Linked threads'):
        p = L.PANEL
        p = p.replace('aria-label="Side chat" title="Side chat"', 'aria-label="Linked threads" title="Linked threads"', 1)
        p = p.replace('<use href="#i-side"/>', '<use href="#i-tree"/>', 1)
        p = p.replace('<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes"', '<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes"', 1)
        # make the Linked threads tab the active one and Changes inactive
        p = p.replace('<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Changes"', '<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes"', 1)
        p = p.replace('<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Linked threads"', '<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Linked threads"', 1)
        p = p.replace('<div class="phd2"><b>Changes</b>', '<div class="phd2"><b>%s</b>' % title_b, 1)
        i = p.index('<div class="pbody">')
        return p[:i] + '<div class="pbody">%s</div></aside>' % body_inner
    new_row = ('<div role="button" tabindex="0" aria-label="Start a linked thread" style="display:flex;align-items:center;gap:8px;padding:10px 14px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">%sStart a linked thread… %s</div>'
               % (ic('plus'), L.PLANNED))
    panel_rows = '<div style="display:flex;flex-direction:column;padding:6px 6px 0">%s</div>%s' % (tree.replace('grid-template-columns:minmax(0,1fr) auto', 'grid-template-columns:minmax(0,1fr) auto'), new_row)
    add('t3gap-family-panel', 'Linked threads replace the side chat', 'Planned',
        'Planned. The panel’s Side chat tab goes away and a Linked threads tab takes its place: the same tree as the chip, always visible beside the thread. Start a linked thread there asks for the relation (Fork, or a side question) and makes the thread; '
        'the old side chat, which is a fork with side set, is no longer started on its own. The existing side chat frames stay as built until then and carry a Planned note. ' + FAM,
        L.wide(sd, L.thread_main(fam_chip % ('', 'false', ic('tree')), '', '', panel_tab(panel_rows)), height=700))

    empty = ('<div style="display:flex;flex-direction:column;gap:6px;padding:20px 18px;align-items:flex-start"><span style="color:var(--t3)">%s</span><b style="font-weight:500;color:var(--t1)">No linked threads</b>'
             '<span class="t3" style="font-size:12.5px">Fork this thread to try another approach, or start a linked thread to ask something on the side.</span><span class="btn sm" style="margin-top:4px">%sStart a linked thread</span> %s</div>' % (ic('tree', 'ic'), ic('plus'), L.PLANNED))
    add('t3gap-family-empty', 'Linked threads: none yet', 'Planned',
        'Planned. A thread with no relatives has no chip and no “of” line. The panel tab says so and offers the one action. ' + FAM,
        L.wide(sd, L.thread_main('', '', '', panel_tab(empty)), height=700))
    skr = '<div style="display:flex;flex-direction:column;gap:6px;padding:10px 12px"><span class="skel" style="width:60%;border-radius:6px"></span><span class="skel" style="width:35%;border-radius:6px"></span></div>'
    add('t3gap-family-loading', 'Linked threads: loading', 'Planned', 'Planned. Quiet static bars in the tab while the family loads; the header chip shows no count until it is there. ' + FAM,
        L.wide(sd, L.thread_main(fam_chip.replace('Linked 4', 'Linked') % ('', 'false', ic('tree')), '', '', panel_tab(skr + skr + skr)), height=700))
    errp = ('<div style="display:flex;flex-direction:column;gap:6px;padding:20px 18px;align-items:flex-start"><span style="color:var(--red)">%s</span><b style="font-weight:500;color:var(--t1)">Can’t load linked threads</b>'
            '<span class="t3" style="font-size:12.5px">The thread is fine. Nothing is changed. Retry asks again.</span><span class="ghost sm" style="margin-top:4px">%sRetry</span></div>' % (ic('x', 'ic'), ic('refresh')))
    add('t3gap-family-error', 'Linked threads: can’t load', 'Planned', 'Planned. If the family cannot be fetched the tab says so, keeps the thread usable and offers Retry. ' + FAM,
        L.wide(sd, L.thread_main('', '', '', panel_tab(errp)), height=700))

    pa = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">What else calls after()?</div><div class="say">Two callers, both in <code>auth/</code>.</div></div>'
                 % (fam_chip % ('', 'false', ic('tree'))), 'Where is inside() used?', '<span class="hm">%sSide chat of %s</span>' % (ic('side'), link('Fix login redirect')))
    pb = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">What else calls after()?</div></div>'
                 '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div class="bsheet" style="height:520px" role="dialog" aria-label="Linked threads"><div class="grab"></div><div class="sh"><b style="font-weight:500">Linked threads · 5</b><span style="margin-left:auto"><span class="icb" role="button" aria-label="Close">%s</span></span></div>'
                 '<div class="sbody" style="padding:4px 8px 0;overflow:hidden">%s</div></div>' % (fam_chip % (' on', 'true', ic('tree')), ic('x'), tree_html(3)), 'Where is inside() used?', '<span class="hm">%sSide chat of Fix login redirect</span>' % ic('side'))
    add('t3gap-family-phone', 'Phone: linked threads', 'Real data',
        'On a phone the relation line sits under the title and the chip opens the family as a bottom sheet with rows tall enough for a thumb. ' + FAM, L.phones(pa, pb))

    # ================================================================ Welcome page (Planned)
    def action(icon, title, text, on=False):
        return ('<div class="stat" role="button" tabindex="0" style="display:flex;flex-direction:column;gap:6px%s"><span style="color:var(--t2)">%s</span><b style="font-size:14px;font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span></div>'
                % (';box-shadow:inset 0 0 0 2px var(--t1)' if on else '', ic(icon, 'ic'), title, text))

    def band(title, inner, note=''):
        return '<div style="display:flex;flex-direction:column;gap:6px"><div class="grp" style="padding:8px 0 2px;display:flex;align-items:center;gap:8px">%s%s</div>%s</div>' % (title, note, inner)

    def eng(m, name, sub, pill, act=''):
        return ('<div class="pc-row"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span><span><b>%s</b><small>%s</small></span><span style="display:flex;gap:8px;align-items:center">%s%s</span></div>' % (m, name, sub, pill, act))
    engines = (eng('C', 'Claude Code', '2.1.318 · signed in', '<span class="st ok"><i class="sd"></i>Ready</span>', '<span class="ghost sm">Use for new threads</span>') +
               eng('X', 'Codex', 'Not signed in', '<span class="st warn"><i class="sd"></i>Needs sign-in</span>', '<span class="ghost sm">Sign in</span>') +
               eng('O', 'OpenCode', '1.4.0 · runs over ACP', '<span class="st ok"><i class="sd"></i>Ready</span>'))
    recents_rows = [('orbyn-engineering', '~/Documents/Github/orbyn-engineering', '2h ago', '4 threads', 1), ('orbyn-planner', '~/Documents/Github/orbyn-planner', 'yesterday', '2 threads', 2), ('orbyn-engine', '~/Documents/Github/orbyn-engine', '3 days ago', '1 thread', 3)]
    recents = '<div class="tbl">%s</div>' % ''.join(
        '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 84px 64px;gap:10px" role="link" tabindex="0"><span><span class="sw" style="background:var(--c%d);width:10px;height:10px"></span></span><span style="display:flex;flex-direction:column;min-width:0"><b style="font-weight:500;color:var(--t1)">%s</b><span class="mono t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></span><span class="t3" style="font-size:12px">%s</span><span class="t3" style="font-size:12px">%s</span></div>'
        % (c, n, p, w, t) for n, p, w, t, c in recents_rows)

    def welcome_main(rec=True, eng_html=engines, banner='', tmenu=False, narrow=False):
        cards = ('<div class="grid3" style="gap:10px%s">%s%s%s</div>' % (';grid-template-columns:minmax(0,1fr)' if narrow else '',
                                                                       action('folder', 'Open a project', 'A folder on this computer'), action('download', 'Clone a repository', 'Git URL, or owner/name on GitHub'),
                                                                       action('plug', 'Connect a tracker', 'GitHub, GitLab, Azure DevOps, Forgejo, Linear', tmenu)))
        recent = band('Recent projects', recents if rec else '<span class="t3" style="font-size:12.5px;padding:4px 0">Projects you open or clone show up here.</span>')
        return ('<div class="ecol"><div class="doc" style="max-width:760px;gap:14px%s"><div><h4 style="font-size:22px;margin:0">Welcome to Orbyn Engineering %s</h4><p class="t3" style="margin:6px 0 0;font-size:13px">Open a project, connect a tracker and pick the engine your threads start with.</p></div>%s%s%s%s</div></div>'
                % (';padding-top:60px' if narrow else '', L.PLANNED, banner, cards, band('Engine for new threads', '<div class="tbl">%s</div>' % eng_html), recent))
    WNOTE = ('The first-run Welcome wizard (steps 1 to 3) stays as built. This page is the T3 Welcome equivalent: what a person sees first, with the five things they came to do. Nothing on it is built yet; the engine rows reuse the Providers statuses. '
             'Whether it replaces the empty home, the wizard’s last step or is a separate page is an open question.')
    add('t3gap-welcome-page', 'Welcome page', 'Planned', 'Planned. ' + WNOTE, L.wide(L.side_issues(None, None, False), welcome_main()))
    add('t3gap-welcome-page-first-run', 'Welcome page: first run, no projects', 'Planned',
        'Planned. On a new computer there is nothing to recall: the left bar has no projects and the Recent projects band says where they will appear. The three actions stay the same. ' + WNOTE,
        L.wide(L.ASIDE_NP, welcome_main(False)))
    nban = '<div class="banner warn"><span>%s</span><span>No engine is ready. Sign in to one below, or install Claude Code, Codex or OpenCode.</span><div class="end"><span class="ghost sm">Check again</span></div></div>' % ic('alert')
    noeng = (eng('C', 'Claude Code', 'Not installed', '<span class="st"><i class="sd"></i>Not found</span>', '<span class="ghost sm">How to install</span>') +
             eng('X', 'Codex', 'Not signed in', '<span class="st warn"><i class="sd"></i>Needs sign-in</span>', '<span class="ghost sm">Sign in</span>') +
             eng('O', 'OpenCode', 'Not installed', '<span class="st"><i class="sd"></i>Not found</span>', '<span class="ghost sm">How to install</span>'))
    add('t3gap-welcome-page-no-engine', 'Welcome page: no engine ready', 'Planned',
        'Planned. When no engine is ready a banner says so above the actions and every engine row has its one next step (Sign in, How to install), the same words as Providers. Opening a project still works; a thread cannot start. ' + WNOTE,
        L.wide(L.side_issues(None, None, False), welcome_main(True, noeng, nban)))
    tm = ('<div class="menu" role="menu" aria-label="Connect a tracker" style="left:592px;top:216px;width:290px">%s</div>'
          % ''.join('<div class="mi" style="height:34px">%s%s<span class="k" style="font-family:var(--sans)">Connect</span></div>' % (L.pl(m), n) for m, n in [('GH', 'GitHub'), ('GL', 'GitLab'), ('AZ', 'Azure DevOps'), ('FJ', 'Forgejo'), ('LN', 'Linear')]))
    wm = welcome_main(True, engines, '', True)
    add('t3gap-welcome-page-trackers', 'Welcome page: connect a tracker', 'Planned',
        'Planned. Connect a tracker opens the five trackers the plan names; each row goes to its sign-in (GitHub and GitLab use Settings › Source control, the others a short sign-in). Connecting one turns the Issues row in the left bar on. ' + WNOTE,
        L.wide(L.side_issues(None, None, False), wm.replace('</div></div>', '</div></div>', 1), extra=tm))
    add('t3gap-welcome-page-narrow', 'Welcome page, narrow window', 'Planned',
        'Planned. In a 640 px window the left bar is folded and the three actions stack; engine and project rows keep one line and truncate the path. ' + WNOTE,
        L.narrow(welcome_main(True, engines, '', False, True), 640, 900))
    return out
