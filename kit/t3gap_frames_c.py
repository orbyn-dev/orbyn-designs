"""T3 gaps, part C: linked threads on a pull request and the thread family (Real data; the link-a-thread frames Beta), and the Welcome page (Beta).

Rulings of the lead (2026-11-21): a linked thread is a side relation, a link, not a fork (a fork stays its own thing); T3 Code at 9168ca73d still has the standalone side chat (docs/user/thread-sidebar.md, SideThreadPane.tsx,
sideThread.ts; "linked" there means a thread on a linked environment, which is another idea), so the side chat is kept as it is and nothing here replaces it. Welcome is Beta and takes the place of the empty home when
there are no projects: it is not a wizard step and not a page of its own."""
import re

REAL = ('Real data: GET /api/projects/{id}/pulls/{number}/linked-threads returns the threads linked to the pull request, and GET .../breakdown returns counts by change kind (files, added, modified, deleted, renamed) and lines added and deleted. '
        'Samples below are not real people or pull requests.')
FAM = ('Real data: GET /api/threads/{id}/family returns the whole family as one tree; the one stored edge is the parent thread, and relation names how a thread was made: fork, side or subagent. The app calls the side relation a linked thread: a link between two threads that each stay their own, not a copy (a fork is a copy). '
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
        return {'fork': ('Fork', 'fork'), 'side': ('Linked', 'link'), 'subagent': ('Subagent', 'agent')}[kind]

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
        ('A fork: a copy made from another thread to try a different approach. It carries on from the point it was made at.', '<span class="hm">%sFork of %s</span>' % (ic('fork'), link('Fix login redirect')), 'Try cookie-based redirect'),
        ('A linked thread: joined to another thread by a side relation. It stays its own thread and is only linked, not copied. A side chat is made this way.', '<span class="hm">%sLinked to %s</span>' % (ic('link'), link('Fix login redirect')), 'Where is inside() used?'),
        ('A subagent: started by another thread to do one job.', '<span class="hm">%sSubagent of %s</span>' % (ic('agent'), link('Fix login redirect')), 'Check callers of after()'),
        ('The thread they come from: no “of” line, a chip with the number of threads below and beside it.', '', 'Fix login redirect')]:
        chip = fam_chip % ('', 'false', ic('tree'))
        rels += '<div style="border-bottom:1px solid var(--line);padding-bottom:8px"><div class="t3" style="padding:10px 28px 0;font-size:12px">%s</div>%s</div>' % (cap, hdr(extra, chip, title).replace('<div class="ph bar">', '<div class="ph bar" style="padding-top:10px">', 1))
    add('t3gap-family-header', 'Linked threads: the link in the thread header', 'Real data',
        'A thread made from another thread says so in its header: one quiet line after the branch, the relation (Fork of, Linked to, Subagent of) and the parent’s title as a link. A fork and a linked thread read differently on purpose: a fork is a copy, a linked thread is a link. '
        'Every thread in a family also gets a Linked chip with the number of other threads in its family. Four headers are stacked here; each is one frame in the app. The side chat in the side panel is unchanged (T3 Code still has it). ' + FAM,
        L.wide(sd, '<div class="ecol" style="overflow:hidden">%s</div>' % rels))

    foot_link = ('<div role="button" tabindex="0" aria-label="Link a thread" style="display:flex;align-items:center;gap:8px;padding:8px 14px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">%sLink a thread… %s</div>' % (ic('link'), L.BETA))
    pop = L.pop('<div class="ph0">Linked threads · 5 in this family</div>%s%s' % (tree, foot_link), 460, 'right:470px;top:38px', 'Linked threads')
    add('t3gap-family-tree', 'Linked threads: the family tree', 'Real data',
        'The chip opens the family as one tree, root first and every parent before its children, as the service returns it. Each row names the relation (Fork, Linked, Subagent), the title, the engine and the state; the open thread is marked and shaded. Archived, settled and snoozed members stay in the tree, as the service keeps them. '
        'A row opens that thread. Link a thread… is Beta (see the next frame). ' + FAM,
        L.wide(sd, L.thread_main(fam_chip % (' on', 'true', ic('tree')), pop, '', None), height=700))

    trow = lambda t, pj, sel=False: ('<div class="prr" style="grid-template-columns:minmax(0,1fr) auto%s"><span class="tt">%s<b>%s</b></span><span class="mt"><span class="t3">%s</span></span></div>' % (';background:var(--sel)' if sel else '', ic('chat'), t, pj))
    linkpick = L.pop('<div class="ph0">Link a thread</div><div style="padding:6px 10px 10px;display:flex;flex-direction:column;gap:6px"><div class="field" style="height:32px;border-radius:10px;padding:0 10px;gap:6px">%s<span class="fph">Search threads or projects...</span></div>%s%s%s'
                     '<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm">Cancel</span><span class="btn sm">Link</span></div></div>'
                     % (ic('search'), trow('Project icon picker', 'orbyn-engineering', True), trow('Calendar feed token', 'orbyn-planner'), trow('Usage cost filters', 'orbyn-engineering')), 460, 'right:470px;top:38px', 'Link a thread')
    add('t3gap-family-panel', 'Linked threads: link a thread', 'Beta',
        'Link a thread… in the chip’s popover opens a search over the unarchived threads by title or project; Link joins the chosen thread to this one with the side relation and both show the Linked chip. It makes no copy and starts no work, which is what separates it from Fork. '
        'It is a link, not a new place: the side chat stays as it is in the side panel, and the family is read in this one popover, so there is no second Linked threads tab. ' + FAM,
        L.wide(sd, L.thread_main(fam_chip % (' on', 'true', ic('tree')), linkpick, '', None), height=700))

    empty = ('<div style="display:flex;flex-direction:column;gap:6px;padding:16px 18px;align-items:flex-start"><span style="color:var(--t3)">%s</span><b style="font-weight:500;color:var(--t1)">No linked threads</b>'
             '<span class="t3" style="font-size:12.5px">Fork this thread to try another approach, or link another thread to it.</span><span class="ghost sm" role="button" style="margin-top:4px">%sLink a thread… %s</span></div>' % (ic('tree', 'ic'), ic('link'), L.BETA))
    add('t3gap-family-empty', 'Linked threads: none yet', 'Beta',
        'A thread with no relatives has no count on its chip: it reads just Linked. The popover says so and offers the one action, Link a thread…. ' + FAM,
        L.wide(sd, L.thread_main(fam_chip.replace('Linked 4', 'Linked') % (' on', 'true', ic('tree')), L.pop(empty, 400, 'right:470px;top:38px', 'Linked threads'), '', None), height=700))
    skr = '<div style="display:flex;flex-direction:column;gap:6px;padding:10px 14px"><span class="skel" style="width:60%;border-radius:6px"></span><span class="skel" style="width:35%;border-radius:6px"></span></div>'
    add('t3gap-family-loading', 'Linked threads: loading', 'Beta', 'Quiet static bars in the popover while the family loads; the chip shows no count until it is there. ' + FAM,
        L.wide(sd, L.thread_main(fam_chip.replace('Linked 4', 'Linked') % (' on', 'true', ic('tree')), L.pop('<div class="ph0">Linked threads</div>' + skr + skr + skr, 460, 'right:470px;top:38px', 'Linked threads'), '', None), height=700))
    errp = ('<div style="display:flex;flex-direction:column;gap:6px;padding:16px 18px;align-items:flex-start"><span style="color:var(--red)">%s</span><b style="font-weight:500;color:var(--t1)">Can’t load linked threads</b>'
            '<span class="t3" style="font-size:12.5px">The thread is fine. Nothing is changed. Retry asks again.</span><span class="ghost sm" style="margin-top:4px">%sRetry</span></div>' % (ic('x', 'ic'), ic('refresh')))
    add('t3gap-family-error', 'Linked threads: can’t load', 'Beta', 'If the family cannot be fetched the popover says so, keeps the thread usable and offers Retry. ' + FAM,
        L.wide(sd, L.thread_main(fam_chip.replace('Linked 4', 'Linked') % (' on', 'true', ic('tree')), L.pop(errp, 400, 'right:470px;top:38px', 'Linked threads'), '', None), height=700))

    pa = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">What else calls after()?</div><div class="say">Two callers, both in <code>auth/</code>.</div></div>'
                 % (fam_chip % ('', 'false', ic('tree'))), 'Where is inside() used?', '<span class="hm">%sLinked to %s</span>' % (ic('link'), link('Fix login redirect')))
    pb = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">What else calls after()?</div></div>'
                 '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div class="bsheet" style="height:520px" role="dialog" aria-label="Linked threads"><div class="grab"></div><div class="sh"><b style="font-weight:500">Linked threads · 5</b><span style="margin-left:auto"><span class="icb" role="button" aria-label="Close">%s</span></span></div>'
                 '<div class="sbody" style="padding:4px 8px 0;overflow:hidden">%s</div></div>' % (fam_chip % (' on', 'true', ic('tree')), ic('x'), tree_html(3)), 'Where is inside() used?', '<span class="hm">%sLinked to Fix login redirect</span>' % ic('link'))
    add('t3gap-family-phone', 'Phone: linked threads', 'Real data',
        'On a phone the relation line sits under the title and the chip opens the family as a bottom sheet with rows tall enough for a thumb. ' + FAM, L.phones(pa, pb))

    # ================================================================ Welcome (Beta): it takes the place of the empty home when there is no project; same window and left bar as the empty home
    def band(title, inner, note=''):
        return '<div style="display:flex;flex-direction:column;gap:6px"><div class="grp" style="padding:8px 0 2px;display:flex;align-items:center;gap:8px">%s%s</div>%s</div>' % (title, note, inner)

    def eng(m, name, sub, pill, act=''):
        return ('<div class="pc-row"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span><span><b>%s</b><small>%s</small></span><span style="display:flex;gap:8px;align-items:center">%s%s</span></div>' % (m, name, sub, pill, act))
    CHK = '<span class="ghost sm" role="button">Check again</span>'
    engines = (eng('C', 'Claude Code', '2.1.318 · signed in', '<span class="st ok"><i class="sd"></i>Ready</span>') +
               eng('X', 'Codex', '0.166.0 · needs sign-in. Run codex login in a terminal.', '<span class="st "><i class="sd"></i>Needs sign-in</span>', CHK) +
               eng('O', 'OpenCode', '2.2.5 · found. Add a model in its own config.', '<span class="st "><i class="sd"></i>Needs a model</span>', CHK))
    noeng = (eng('C', 'Claude Code', 'Not installed. Orbyn installs nothing itself.', '<span class="st "><i class="sd"></i>Not found</span>', '<span class="ghost sm" role="button">Open instructions</span>') +
             eng('X', 'Codex', '0.166.0 · needs sign-in. Run codex login in a terminal.', '<span class="st "><i class="sd"></i>Needs sign-in</span>', CHK) +
             eng('O', 'OpenCode', 'Not installed. Orbyn installs nothing itself.', '<span class="st "><i class="sd"></i>Not found</span>', '<span class="ghost sm" role="button">Open instructions</span>'))

    def chipx(kind, text):
        return '<span class="st %s"><i class="sd"></i>%s</span>' % (kind, text)

    def trow2(m, name, small, chips, act=''):
        return ('<div class="pc-row"><span>%s</span><span><b>%s</b><small>%s</small></span><span style="display:flex;gap:8px;align-items:center">%s%s</span></div>' % (L.pl(m), name, small, chips, act))
    ADD = '<span class="ghost sm" role="button">Add token…</span>'
    KEEP = 'API token, kept in your keychain'
    KEEPH = 'Address and API token, kept in your keychain'
    trk_none = (trow2('GH', 'GitHub', 'Not signed in. Sign in with gh in a terminal.', chipx('', 'Not connected'), CHK) + trow2('GL', 'GitLab', KEEP, chipx('', 'Not connected'), ADD) +
                trow2('AZ', 'Azure DevOps', KEEPH, chipx('', 'Not connected'), ADD) + trow2('FJ', 'Forgejo', KEEPH, chipx('', 'Not connected'), ADD) + trow2('LN', 'Linear', KEEP, chipx('', 'Not connected'), ADD))
    trk_one = (trow2('GH', 'GitHub', 'Uses the gh sign-in on this computer · sam-arden', chipx('ok', 'Signed in')) + trow2('GL', 'GitLab', KEEP, chipx('', 'Not connected'), ADD) +
               trow2('AZ', 'Azure DevOps', KEEPH, chipx('', 'Not connected'), ADD) + trow2('FJ', 'Forgejo', KEEPH, chipx('', 'Not connected'), ADD) + trow2('LN', 'Linear', KEEP, chipx('', 'Not connected'), ADD))
    trk_states = (trow2('GH', 'GitHub', 'Uses the gh sign-in on this computer · sam-arden', chipx('ok', 'Signed in')) +
                  trow2('GL', 'GitLab', 'Saved in your keychain · gitlab.com', chipx('ok', 'Saved'), '<span class="ghost sm" role="button">Replace…</span>') +
                  trow2('AZ', 'Azure DevOps', 'Saved in your keychain. Azure DevOps rejected it.', chipx('err', 'Rejected'), '<span class="ghost sm" role="button">Replace…</span>') +
                  trow2('FJ', 'Forgejo', KEEPH, chipx('', 'Not connected'), ADD) + trow2('LN', 'Linear', 'Saved in your keychain · Orbyn team', chipx('ok', 'Saved'), '<span class="ghost sm" role="button">Replace…</span>'))
    def rproj(initial, name, path, when, n):
        return ('<div class="pc-row" role="link" tabindex="0"><span>%s</span><span><b>%s</b><small class="mono">%s</small></span><span class="t3" style="font-size:12px;white-space:nowrap">%s · %s</span></div>' % (L.pl(initial), name, path, when, n))
    hist = ('<div class="tbl">%s</div>' % (rproj('O', 'orbyn-engineering', '~/Documents/Github/orbyn-engineering', '4 min ago', '12 threads') + rproj('P', 'orbyn-planner', '~/Documents/Github/orbyn-planner', '2 d ago', '5 threads') +
                                          rproj('E', 'orbyn-engine', '~/Documents/Github/orbyn-engine', '1 w ago', '1 thread')))
    hist_none = '<p class="t3" style="margin:0;font-size:12.5px;padding:6px 0">Projects you open or clone show up here.</p>'

    ASIDE_P = L.ASIDE_T.replace('<div class="nav sub on">', '<div class="nav sub">', 1)

    def welcome_main(history=hist, eng_html=engines, trk=trk_one, banner='', narrow=False, trk_banner=''):
        buttons = '<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="ghost" role="button">New project</span><span class="ghost" role="button">Clone a repository</span><span class="btn" role="button">Add a folder</span></div>'
        return ('<div class="ecol"><div class="doc" style="max-width:760px;gap:14px%s"><div><h4 style="font-size:22px;margin:0">Welcome to Orbyn Engineering %s</h4><p class="t3" style="margin:6px 0 0;font-size:13px">Open a project and pick the engine your threads start with.</p></div>%s%s%s%s%s</div></div>'
                % (';padding-top:60px' if narrow else '', L.BETA, banner,
                   band('Agents', '<div class="tbl">%s</div>' % eng_html), band('Projects', buttons + '<div class="grp" style="padding:12px 0 0;font-size:12px">Recent projects</div>' + history),
                   band('Issue trackers', trk_banner + '<div class="tbl">%s</div>' % trk, L.BETA), '<p class="t3" style="margin:0;font-size:12px">Issues appear in the left bar once a tracker is connected. The app’s Welcome page has no Issue trackers section yet; this one is ours.</p>'))
    WNOTE = ('Beta: Engineering 4 builds the backend and Engineering 1 the interface this sprint. The page follows the app (WelcomePage.tsx, app PR #950): the first run opens the welcome steps; once they are finished or skipped an empty home shows Welcome in place of the old empty home; '
             'with projects the home stays the draft view and Welcome stays in the command palette (see pb-k59-palette). Agents, then Projects (New project, Clone a repository, Add a folder, Recent projects). The Issue trackers section is ours and is not in the app’s page yet: '
             'GitHub uses the gh sign-in, the others an API token in the keychain (see the tracker token frames). The earlier three-step wizard frames (welcome, welcome-agents and the others) are not changed by this group.')
    add('t3gap-welcome-page', 'Welcome page', 'Beta', 'Beta. Welcome in a window with projects, opened from the command palette: Agents with what each still needs, Projects with the same three buttons as the empty home and Recent projects, and Issue trackers. ' + WNOTE,
        L.wide(ASIDE_P, welcome_main(), height=1010))
    add('t3gap-welcome-page-first-run', 'Welcome page: the empty home after the steps', 'Beta',
        'Beta. The first run opens the welcome steps, not this page. Once they are finished or skipped and there is no project, an empty home shows Welcome: Recent projects says “Projects you open or clone show up here.”, the three buttons stay, and no tracker is connected (GitHub offers Check again after the person signs in with gh). ' + WNOTE,
        L.wide(L.ASIDE_NP, welcome_main(hist_none, engines, trk_none), height=960))
    nban = '<div class="banner warn"><span>%s</span><span>No agent is ready. Sign in to one below, or install Claude Code or OpenCode.</span><div class="end"><span class="ghost sm">Check again</span></div></div>' % ic('alert')
    add('t3gap-welcome-page-no-engine', 'Welcome page: no agent ready', 'Beta',
        'Beta. When no agent is ready a banner says so above the sections and every agent row has its one next step, in the words of the Providers and wizard frames. Adding a project still works; a thread cannot start until an agent is ready. ' + WNOTE,
        L.wide(L.ASIDE_NP, welcome_main(hist_none, noeng, trk_one, nban), height=1020))
    add('t3gap-welcome-page-trackers', 'Welcome page: trackers connected', 'Beta',
        'Beta. The Issue trackers section with the states a row can be in: Signed in (GitHub, from the gh sign-in), Saved (an API token in the keychain, with Replace…), Rejected (the tracker did not accept it) and Not connected with Add token…, which opens the token dialog of the token frames (enter, saved, rejected). '
        'There is no sign-in through a browser (no OAuth) in the beta. Connecting one tracker turns the Issues row in the left bar on. ' + WNOTE,
        L.wide(ASIDE_P, welcome_main(hist, engines, trk_states, '', False, '<div class="banner err" style="margin:2px 0">%s<div>Azure DevOps didn’t accept the saved token. Replace it or remove it in Settings › Source control.</div><div class="end"></div></div>' % ic('alert')), height=1070))
    add('t3gap-welcome-page-narrow', 'Welcome page, narrow window', 'Beta',
        'Beta. In a 640 px window the left bar is folded and the sections stack; rows keep their text and the buttons wrap. ' + WNOTE,
        L.narrow(welcome_main(hist, engines, trk_one, '', True), 640, 1240))
    return out
