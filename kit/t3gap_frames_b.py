"""T3 gaps, part B: multi-repository projects (Planned for the multi part; clone, publish, trust and git init exist)."""
import re

P = 'Planned. '
NOTE = ('Built today: a project is one folder; the app already clones and publishes under /api/source-control, keeps a trusted flag and an is_git flag per project, and sets up Git in a folder that has none. '
        'Planned: more than one repository in one project, and a thread that works across them.')

REPOS = [
    ('orbyn-engineering', '~/Documents/Github/orbyn-engineering', 'main', 'trusted'),
    ('orbyn-planner', '~/Documents/Github/orbyn-planner', 'feat/calendar', 'trusted'),
    ('orbyn-engine', '~/Documents/Github/orbyn-engine', 'main', 'untrusted'),
    ('orbyn-notes', '~/Documents/Github/orbyn-notes', None, 'nogit'),
]


def frames(L):
    ic = L.ic
    out = []

    def add(*a):
        out.append(a)

    P_ = L.PROJ
    stage_w = P_[P_.index('<div class="stage">'):P_.rindex('</section>')]
    scope = re.search(r'<div class="scopebar".*?</div>', stage_w, re.S).group(0)
    scope = scope.replace('orbyn-engineering', 'orbyn')
    NAR = L.sec('redact-settings-narrow')
    stage_n = NAR[NAR.index('<div class="stage">'):NAR.rindex('</section>')]
    PADO = '<div class="pad" style="gap:0px">'
    TAIL = '</div></div></div></div></main></div></div></div>'

    def trust_pill(t):
        return {'trusted': '<span class="st"><i class="sd"></i>Trusted</span>', 'untrusted': '<span class="st warn"><i class="sd"></i>Not trusted</span>',
                'nogit': '<span class="st"><i class="sd"></i>Not a Git folder</span>'}[t]

    def repo_row(r, narrow=False, hover=None):
        name, path, br, tr = r
        sub = '<span class="mono t3" style="font-size:11.5px">%s</span>' % path
        branch = ('<span class="hm">%s%s</span>' % (ic('branch'), br)) if br else '<span class="t3" style="font-size:12px">No branch</span>'
        act = ''
        if tr == 'untrusted':
            act = '<span class="ghost sm">Trust…</span>'
        if tr == 'nogit':
            act = '<span class="ghost sm">Set up Git</span>'
        more = '<span class="icb" role="button" aria-label="Repository menu for %s">%s</span>' % (name, ic('more'))
        pill_inline = trust_pill(tr)
        if narrow:
            return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto;padding:8px 4px;align-items:start"><span>%s</span><span style="display:flex;flex-direction:column;gap:4px;min-width:0"><b style="font-weight:500;color:var(--t1)">%s</b>%s'
                    '<span style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">%s%s%s</span></span><span>%s</span></div>' % (ic('folder'), name, sub, branch, pill_inline, act, more))
        return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 116px 96px 28px"><span>%s</span><span style="display:flex;flex-direction:column;gap:2px;min-width:0"><span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b>%s</span>'
                '<span class="mono t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></span><span>%s</span><span>%s</span><span>%s</span></div>'
                % (ic('folder'), name, pill_inline, path, branch, act, more))

    def repos_block(rows, narrow=False, add_open=False):
        return ('<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;gap:8px">Repositories %s</div>'
                '<div class="t3" style="font-size:12.5px;padding-bottom:6px">The folders of this project. A thread can work in one or several.</div><div class="tbl">%s</div>'
                '<div style="display:flex;gap:8px;padding:10px 0;position:relative"><span class="ghost sm" role="button" aria-haspopup="menu" aria-expanded="%s">%sAdd repository%s</span></div>'
                % (L.PLANNED, ''.join(repo_row(r, narrow) for r in rows), 'true' if add_open else 'false', ic('plus'), ic('down')))

    name_row = '<div class="srow"><div class="lab2"><b>Name</b></div><span class="tin" style="width:200px">orbyn</span></div>'

    def one_project(s):
        s = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-planner(?:(?!</div>).)*</div>', '', s)
        s = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-engine<(?:(?!</div>).)*</div>', '', s)
        assert s.count('orbyn-engineering<span class="n amber">1</span>') == 1
        s = s.replace('orbyn-engineering<span class="n amber">1</span>', 'orbyn<span class="t3" style="font-size:11px;margin-left:6px;white-space:nowrap">4 repos</span><span class="n amber">1</span>', 1)
        return s.replace('aria-label="New thread in orbyn-engineering" title="New thread in orbyn-engineering"', 'aria-label="New thread in orbyn" title="New thread in orbyn"', 1)

    def wide_page(inner, extra=''):
        s = one_project(stage_w[:stage_w.index(PADO) + len(PADO)]) + scope + name_row + inner + TAIL
        s = s.replace('</main>', extra + '</main>', 1)
        s = s.replace('<div class="app uni has-side" style="height:784px">', '<div class="app uni has-side" style="height:800px">', 1)
        return s

    def narrow_page(inner, extra='', h=800):
        s = stage_n[:stage_n.index(PADO) + len(PADO)] + scope + name_row + inner + TAIL
        s = s.replace('<div class="nav on" style="height:28px">Secrets</div>', '<div class="nav" style="height:28px">Secrets</div>', 1)
        s = s.replace('<div class="nav" style="height:28px">Projects</div>', '<div class="nav on" style="height:28px">Projects</div>', 1)
        s = s.replace('<h3 style="font-size:18px">Secrets</h3>', '<h3 style="font-size:18px">Projects</h3>', 1)
        s = s.replace('</main>', extra + '</main>', 1)
        return s
    # the stage tail of the originals ends '...</div></div></div>' (stage) already inside TAIL; both builders add nothing more
    assert stage_w.count(PADO) == 1 and stage_n.count(PADO) == 1

    # -------------------------------------------------------------- Settings > Projects with repositories
    add('t3gap-repos-settings', 'Settings · Projects: several repositories', 'Planned',
        P + 'Checkouts becomes Repositories. Each repository shows its folder, its current branch and its trust state: Trusted, Not trusted (with Trust…), or Not a Git folder (with Set up Git). '
        'Add repository opens the menu in the next frame; each row’s … opens the row menu. The Planned pill is on the group because more than one repository per project does not exist yet. ' + NOTE,
        wide_page(repos_block(REPOS)))

    add_menu = ('<div class="menu" role="menu" aria-label="Add repository" style="left:289px;top:488px;width:250px"><div class="mi">%sAdd a folder…<span class="k" style="font-family:var(--sans)">on this computer</span></div>'
                '<div class="mi on">%sClone a repository…<span class="k" style="font-family:var(--sans)">Git URL</span></div></div>' % (ic('folder'), ic('download')))
    add('t3gap-repos-add-menu', 'Settings · Projects: add a repository', 'Planned',
        P + 'Add repository offers the two ways in that the Add a project dialog already has: a folder on this computer (it is added in place, nothing is copied) and a clone (a Git URL, or owner/name on GitHub). New project is not offered here. ' + NOTE,
        wide_page(repos_block(REPOS, add_open=True), add_menu))

    row_menu = ('<div class="menu" role="menu" aria-label="Repository actions" style="left:668px;top:372px;width:236px"><div class="mi">%sPublish to GitHub…</div><div class="mi">%sTrust this folder…</div>'
                '<div style="height:1px;background:var(--line);margin:3px 0"></div><div class="mi red">%sRemove from project…</div></div>' % (ic('share'), ic('shield'), ic('trash')))
    add('t3gap-repos-row-menu', 'Settings · Projects: repository menu', 'Planned',
        P + 'The … on a row: Publish to GitHub (a repository with no remote; it exists today as a project action), Trust this folder (only while it is not trusted) and Remove from project. Remove asks first and leaves the files. ' + NOTE,
        wide_page(repos_block(REPOS), row_menu))

    # -------------------------------------------------------------- dialogs
    def dlg(inner, w=500):
        return '<div class="scrim"><div class="dlg" style="width:%dpx">%s</div></div>' % (w, inner)
    add('t3gap-repos-clone', 'Add repository: clone', 'Planned',
        P + 'The clone dialog of Add a project, with one added line saying which project the clone joins. The clone runs in the background and the repository appears in the list with its progress. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Clone a repository</h4><div class="form" style="width:auto"><label>Git URL or owner/name</label><div class="field" style="color:var(--t1)"><span class="mono" style="font-size:12.5px">orbyn-dev/orbyn-docs</span></div>'
                                          '<span class="t3" style="font-size:12px">It is cloned into <span class="mono">~/Documents/Github</span> and joins the project <b style="font-weight:500;color:var(--t1)">orbyn</b>.</span></div><div class="acts"><span class="ghost">Cancel</span><span class="btn">Clone</span></div>')))
    add('t3gap-repos-publish', 'Add repository: publish', 'Planned',
        P + 'Publishing a repository that has no remote creates it on the host and pushes the current branch. The fields (owner, name, visibility) are a sample: the dialog is not built and the service’s publish request is the owner of the final list. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Publish orbyn-planner?</h4><div class="form" style="width:auto"><label>Name</label><div class="field" style="color:var(--t1)"><span class="mono" style="font-size:12.5px">orbyn-dev/orbyn-planner</span></div>'
                                          '<label>Who can see it</label><div style="display:flex;gap:8px"><span class="pill on">Private</span><span class="pill">Public</span></div></div><div class="card" style="gap:4px"><div class="kv"><span>Folder</span><b class="mono">~/Documents/Github/orbyn-planner</b></div><div class="kv"><span>Branch pushed</span><b class="mono">feat/calendar</b></div></div>'
                                          '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Publish</span></div>')))
    add('t3gap-repos-remove', 'Remove repository from project', 'Planned',
        P + 'Remove stops tracking the repository in this project. The wording matches Remove project: the files on disk stay. Threads that worked in it keep their history. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Remove orbyn-planner from orbyn?</h4><p style="margin:0" class="t2">Orbyn stops tracking it in this project. Files on disk stay, and threads keep their history.</p><div class="acts"><span class="ghost">Cancel</span><span class="btn" style="background:var(--danger-bg,#c93a33);color:#fff">Remove</span></div>', 460)))
    add('t3gap-repos-trust', 'Trust a repository in a project', 'Planned',
        P + 'Each repository is trusted on its own: trusting one does not trust the others. The dialog is the Trust this folder dialog, naming the repository and its path. In this design a thread cannot include an untrusted repository (open question). ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Trust orbyn-engine?</h4><p style="margin:0" class="t2">Agents can read files, run commands and edit code in this folder. Trust folders you know.</p><div class="card" style="gap:4px"><div class="kv"><span>Path</span><b class="mono">~/Documents/Github/orbyn-engine</b></div></div><div class="acts"><span class="ghost">Don’t trust</span><span class="btn">Trust folder</span></div>', 480)))

    # -------------------------------------------------------------- sidebar with one project of three repositories
    sd = L.side_issues(None, None, True)
    sd = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-planner(?:(?!</div>).)*</div>', '', sd)
    sd = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-engine<(?:(?!</div>).)*</div>', '', sd)
    sd = sd.replace('orbyn-engineering<span class="n amber">1</span>', 'orbyn<span class="t3" style="font-size:11px;margin-left:6px;white-space:nowrap">3 repos</span><span class="n amber">1</span>', 1)
    sd = sd.replace('aria-label="New thread in orbyn-engineering" title="New thread in orbyn-engineering"', 'aria-label="New thread in orbyn" title="New thread in orbyn"', 1)
    assert 'orbyn-planner' not in sd and '3 repos' in sd

    chk = lambda on: ('<span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;%s">%s</span>'
                      % (('background:var(--t1);color:var(--main)', ic('check2', 'ic sm', 'width:12px;height:12px')) if on else ('box-shadow:inset 0 0 0 1px var(--line2)', '')))

    def nt_row(name, br, tr, on):
        dis = tr != 'trusted'
        return ('<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid var(--line)">%s<span style="display:flex;flex-direction:column;min-width:0;flex:1"><b style="font-weight:500;color:var(--t1)">%s</b><span class="mono t3" style="font-size:11.5px">%s</span></span>'
                '<span class="sel"%s>%s%s%s</span>%s</div>'
                % (chk(on), name, '~/Documents/Github/' + name, ' style="opacity:.7"' if dis else '', ic('branch'), br, ic('down'),
                   '<span class="st warn"><i class="sd"></i>Not trusted</span>' if dis else '<span class="st"><i class="sd"></i>Trusted</span>'))
    nt = ('<div class="scrim"><div class="dlg" style="width:560px"><h4>New thread in orbyn %s</h4>'
          '<span class="t3" style="font-size:12.5px">Pick the repositories this thread works in. Each one gets its own branch for the thread.</span>'
          '<div>%s%s%s</div><div class="card" style="gap:2px"><div class="kv"><span>Engine</span><b>Claude Code · Opus 5.5</b></div><div class="kv"><span>Permission</span><b>Supervised</b></div></div>'
          '<span class="t3" style="font-size:12px">orbyn-engine is not trusted, so it cannot be included. Trust it in Settings › Projects.</span>'
          '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start in 2 repositories</span></div></div></div>'
          % (L.PLANNED, nt_row('orbyn-engineering', 'main', 'trusted', True), nt_row('orbyn-planner', 'feat/calendar', 'trusted', True), nt_row('orbyn-engine', 'main', 'untrusted', False)))
    add('t3gap-repos-new-thread', 'New thread: pick repositories', 'Planned',
        P + 'New thread in a project with several repositories asks which ones the thread works in. Each row has a tick, a branch picker and the trust state; an untrusted repository is dimmed and cannot be ticked. The button counts the ticked repositories. '
        'A project with one repository keeps today’s New thread with no dialog. The left bar shows the project with its repository count. ' + NOTE,
        L.wide(sd, '<div class="ecol"><div class="empty"></div></div>', extra=nt))

    # -------------------------------------------------------------- thread across repositories
    repo_chip = '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="%s" aria-label="Repositories">%sRepos 2</span>'
    panel = L.PANEL
    pb = panel.index('<div class="pbody">')
    fr = lambda n, c: '<div class="file"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg><span class="nm">%s</span><span class="num">+%s <span class="r">−%s</span></span></div>' % (n, c[0], c[1])
    gh = lambda name, br, c: ('<div class="grp" style="padding:10px 12px 3px;display:flex;align-items:center;gap:8px;text-transform:none">%s<b style="font-weight:500;color:var(--t1)">%s</b><span class="hm">%s%s</span><span class="num" style="margin-left:auto">+%s <span class="r">−%s</span></span></div>'
                              % (ic('folder'), name, ic('branch'), br, c[0], c[1]))
    body = ('<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:4px;min-height:0">%s%s%s%s%s</div></div></aside>'
            % (gh('orbyn-engineering', 'fix/login', (4, 3)), fr('auth/redirect.ts', (2, 1)), fr('auth/redirect.test.ts', (2, 2)), gh('orbyn-planner', 'fix/login', (3, 0)), fr('calendar/feed.ts', (3, 0))))
    panel_repos = panel[:pb] + body
    sd2 = sd
    add('t3gap-repos-thread', 'Thread across two repositories', 'Planned',
        P + 'A thread that works in two repositories shows a Repos chip in its header, and the Changes tab groups the changed files by repository, each group with its branch and its +/− counts. Everything else in the thread is unchanged. '
        'Whether the Git menu, commits and pull requests are per repository or per thread is an open question. ' + NOTE,
        L.wide(sd2, L.thread_main(repo_chip % ('false', ic('layers')) + '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Pull requests">%sPRs 2<span class="d red"></span></span>' % ic('pr'), '', panel=panel_repos), height=700))

    def rr(name, br, c, tr='trusted'):
        return ('<div class="prr" role="link" tabindex="0" aria-label="%s"><span class="tt"><b>%s</b></span><span class="wt"><span class="num">+%s <span class="r">−%s</span></span></span>'
                '<span class="mt"><span class="mono">%s</span><span class="t3">Trusted</span></span></div>' % (name, name, c[0], c[1], br))
    pop = L.pop('<div class="ph0">Working in 2 repositories</div>%s%s<div role="button" tabindex="0" aria-label="Add a repository" style="display:flex;align-items:center;gap:8px;padding:8px 14px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">%sAdd a repository to this thread…</div>'
                '<div class="ft"><span class="r">Each repository has its own branch for this thread</span></div>' % (rr('orbyn-engineering', 'fix/login', (4, 3)), rr('orbyn-planner', 'fix/login', (3, 0)), ic('plus')), 420, 'right:470px;top:38px', 'Repositories')
    add('t3gap-repos-thread-popover', 'Thread across repositories: the Repos popover', 'Planned',
        P + 'The chip opens one row per repository: its name, the thread’s branch in it, the change counts and its trust state. The footer adds another trusted repository of the project to the thread. ' + NOTE,
        L.wide(sd2, L.thread_main((repo_chip % ('true', ic('layers'))).replace('prchip"', 'prchip on"', 1), pop, panel=panel_repos), height=700))

    # -------------------------------------------------------------- narrow and phone
    add('t3gap-repos-narrow', 'Settings · Projects: repositories, narrow window', 'Planned',
        P + 'In a narrow window the category list folds away and the repository rows stack: name, folder, then branch, trust state and the row’s one action. Nothing is cut off or scrolls sideways. ' + NOTE,
        narrow_page(repos_block(REPOS, True)))

    sheetrow = lambda n, br, tr: ('<div style="display:flex;align-items:center;gap:10px;padding:10px 4px;border-top:1px solid var(--line);%s">%s<span style="display:flex;flex-direction:column;min-width:0;flex:1"><b style="font-weight:500;color:var(--t1)">%s</b><span class="hm">%s%s</span></span>%s</div>'
                                  % ('', chk(tr == 'trusted'), n, ic('branch'), br, '<span class="st warn"><i class="sd"></i>Not trusted</span>' if tr != 'trusted' else ''))
    pa = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div></div>'
                 '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div class="bsheet" style="height:340px" role="dialog" aria-label="Repositories"><div class="grab"></div><div class="sh"><b style="font-weight:500">Working in 2 repositories</b><span style="margin-left:auto"><span class="icb" role="button" aria-label="Close">%s</span></span></div>'
                 '<div class="sbody" style="padding:4px 16px 0;overflow:hidden">%s%s</div><div style="padding:12px 16px 22px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px;display:flex;gap:8px;align-items:center">%sAdd a repository…</div></div>'
                 % (repo_chip % ('true', ic('layers')), ic('x'), sheetrow('orbyn-engineering', 'fix/login', 'trusted'), sheetrow('orbyn-planner', 'fix/login', 'trusted'), ic('plus')), 'Fix login redirect', 'fix/login')
    pb2 = L.phone('<div class="sub" style="padding-top:0">Each one gets its own branch for the thread.</div><div class="list" style="padding:0 16px">%s%s%s</div><div style="padding:12px 16px 22px;display:flex;justify-content:flex-end;gap:8px"><span class="ghost">Cancel</span><span class="btn">Start in 2</span></div>'
                  % (sheetrow('orbyn-engineering', 'main', 'trusted'), sheetrow('orbyn-planner', 'feat/calendar', 'trusted'), sheetrow('orbyn-engine', 'main', 'untrusted')), 'New thread in orbyn', None)
    add('t3gap-repos-phone', 'Phone: repositories in a thread', 'Planned',
        P + 'On a phone the Repos chip opens a bottom sheet with one row per repository. The second phone is New thread: a list with ticks, the trust state, and one button that counts the ticked repositories. ' + NOTE, L.phones(pa, pb2))
    return out
