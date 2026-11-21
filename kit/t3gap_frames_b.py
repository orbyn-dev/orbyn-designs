"""T3 gaps, part B: multi-repository projects (Beta). Rulings of the lead (2026-11-21): Beta, not Planned; match T3 Code at 9168ca73d (function only, MIT): a project tracks several Git folders,
a new thread picks which of them get a worktree on the thread's branch, the publish dialog is T3's (provider, repository with visibility and advanced remote and protocol, summary), Git actions are
per repository and there is no all-repositories button; a folder that is not trusted cannot join the project until it is trusted (the existing Trust this folder prompt)."""
import re

P = 'Beta. '
NOTE = ('Beta: Engineering 4 builds the backend and Engineering 1 the interface this sprint. Fields and behaviour follow T3 Code at 9168ca73d (function only): a project tracks several Git folders, a new thread picks which of them get a worktree on the thread’s branch, '
        'and Git actions belong to one repository. Names, paths and branches in the frame are samples.')

# members of the project `orbyn`; a folder that is not trusted is not a member (see SUGGESTED)
REPOS = [
    ('orbyn-engineering', '~/Documents/Github/orbyn-engineering', 'main', 'trusted'),
    ('orbyn-planner', '~/Documents/Github/orbyn-planner', 'feat/calendar', 'trusted'),
    ('orbyn-docs', '~/Documents/Github/orbyn-docs', 'main', 'trusted'),
    ('orbyn-notes', '~/Documents/Github/orbyn-notes', None, 'nogit'),
]
# folders that are not members yet: one that is not trusted, and one a .code-workspace file names
SUGGESTED = [
    ('orbyn-engine', '~/Documents/Github/orbyn-engine', 'untrusted'),
    ('orbyn-infra', '~/Documents/Github/orbyn-infra', 'workspace'),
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

    def badge(t):
        return {'trusted': '<span class="st"><i class="sd"></i>Trusted</span>', 'untrusted': '<span class="st warn"><i class="sd"></i>Not trusted</span>',
                'nogit': '<span class="st"><i class="sd"></i>Folder</span>', 'workspace': '<span class="st planned">In workspace file</span>'}[t]

    def repo_row(r, narrow=False):
        name, path, br, tr = r
        sub = '<span class="mono t3" style="font-size:11.5px">%s</span>' % path
        branch = ('<span class="hm">%s%s</span>' % (ic('branch'), br)) if br else '<span class="t3" style="font-size:12px">Not a Git repository</span>'
        act = '<span class="ghost sm">Set up Git</span>' if tr == 'nogit' else ''
        more = '<span class="icb" role="button" aria-label="Repository menu for %s">%s</span>' % (name, ic('more'))
        if narrow:
            return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto;padding:8px 4px;align-items:start"><span>%s</span><span style="display:flex;flex-direction:column;gap:4px;min-width:0"><b style="font-weight:500;color:var(--t1)">%s</b>%s'
                    '<span style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">%s%s%s</span></span><span>%s</span></div>' % (ic('folder'), name, sub, branch, badge(tr), act, more))
        return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 132px 96px 28px"><span>%s</span><span style="display:flex;flex-direction:column;gap:2px;min-width:0"><span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b>%s</span>'
                '<span class="mono t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></span><span>%s</span><span>%s</span><span>%s</span></div>'
                % (ic('folder'), name, badge(tr), path, branch, act, more))

    def sugg_row(r, narrow=False):
        name, path, kind = r
        act = '<span class="ghost sm" role="button">%s</span>' % ('Trust and add…' if kind == 'untrusted' else 'Add')
        sub = '<span class="mono t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>' % path
        if narrow:
            return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto;padding:8px 4px;align-items:start"><span>%s</span><span style="display:flex;flex-direction:column;gap:4px;min-width:0"><b style="font-weight:500;color:var(--t3)">%s</b>%s%s</span><span>%s</span></div>'
                    % (ic('folder'), name, sub, badge(kind), act))
        return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 132px 124px"><span style="color:var(--t3)">%s</span><span style="display:flex;flex-direction:column;gap:2px;min-width:0"><b style="font-weight:500;color:var(--t3)">%s</b>%s</span><span>%s</span><span>%s</span></div>'
                % (ic('folder'), name, sub, badge(kind), act))

    def repos_block(rows, narrow=False, add_open=False):
        return ('<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;gap:8px">Repositories %s</div>'
                '<div class="t3" style="font-size:12.5px;padding-bottom:6px;max-width:640px">Repositories inside the project’s folder are part of it as soon as they are there. Add a folder to bring in one from somewhere else. A folder that is not trusted cannot join until you trust it.</div>'
                '<div class="tbl">%s</div>'
                '<div class="grp" style="padding:14px 0 4px">Not added yet</div><div class="tbl">%s</div>'
                '<div style="display:flex;gap:8px;padding:10px 0;position:relative"><span class="ghost sm" role="button" aria-haspopup="menu" aria-expanded="%s">%sAdd folder%s</span></div>'
                % (L.BETA, ''.join(repo_row(r, narrow) for r in rows), ''.join(sugg_row(r, narrow) for r in SUGGESTED), 'true' if add_open else 'false', ic('plus'), ic('down')))

    name_row = '<div class="srow"><div class="lab2"><b>Name</b></div><span class="tin" style="width:200px">orbyn</span></div>'

    def one_project(s):
        s = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-planner(?:(?!</div>).)*</div>', '', s)
        s = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-engine<(?:(?!</div>).)*</div>', '', s)
        assert s.count('orbyn-engineering<span class="n amber">1</span>') == 1
        s = s.replace('orbyn-engineering<span class="n amber">1</span>', 'orbyn<span class="t3" style="font-size:11px;margin-left:6px;white-space:nowrap">4 repos</span><span class="n amber">1</span>', 1)
        return s.replace('aria-label="New thread in orbyn-engineering" title="New thread in orbyn-engineering"', 'aria-label="New thread in orbyn" title="New thread in orbyn"', 1)

    def wide_page(inner, extra='', h=860):
        s = one_project(stage_w[:stage_w.index(PADO) + len(PADO)]) + scope + name_row + inner + TAIL
        s = s.replace('</main>', extra + '</main>', 1)
        s = s.replace('<div class="app uni has-side" style="height:784px">', '<div class="app uni has-side" style="height:%dpx">' % h, 1)
        return s

    def narrow_page(inner, extra='', h=1000):
        s = stage_n[:stage_n.index(PADO) + len(PADO)] + scope + name_row + inner + TAIL
        s = s.replace('<div class="nav on" style="height:28px">Secrets</div>', '<div class="nav" style="height:28px">Secrets</div>', 1)
        s = s.replace('<div class="nav" style="height:28px">Projects</div>', '<div class="nav on" style="height:28px">Projects</div>', 1)
        s = s.replace('<h3 style="font-size:18px">Secrets</h3>', '<h3 style="font-size:18px">Projects</h3>', 1)
        s = s.replace('</main>', extra + '</main>', 1)
        s = re.sub(r'height:\d+px', 'height:%dpx' % h, s, count=1)
        return s
    assert stage_w.count(PADO) == 1 and stage_n.count(PADO) == 1

    # -------------------------------------------------------------- Settings > Projects with repositories
    add('t3gap-repos-settings', 'Settings · Projects: several repositories', 'Beta',
        P + 'Checkouts becomes Repositories: the folders the project tracks, each with its folder, its current branch and a state (Trusted, or Folder for one that is not a Git repository, with Set up Git). Only a trusted folder is a member. '
        'Below, Not added yet lists folders that could join: one that is not trusted (Trust and add… asks first) and one a workspace file names (Add). Add folder opens the menu in the next frame; each member’s … opens its menu. ' + NOTE,
        wide_page(repos_block(REPOS)))

    add_menu = ('<div class="menu" role="menu" aria-label="Add folder" style="left:289px;top:640px;width:250px"><div class="mi">%sAdd a folder…<span class="k" style="font-family:var(--sans)">on this computer</span></div>'
                '<div class="mi on">%sClone a repository…<span class="k" style="font-family:var(--sans)">Git URL</span></div></div>' % (ic('folder'), ic('download')))
    add('t3gap-repos-add-menu', 'Settings · Projects: add a folder', 'Beta',
        P + 'Add folder offers the two ways in that the Add a project dialog already has: a folder on this computer (it is tracked in place, nothing is copied) and a clone (a Git URL, or owner/name on GitHub). New project is not offered here. '
        'Either way a folder that is not trusted is asked about before it joins (the Trust this folder prompt, see the trust frame). ' + NOTE,
        wide_page(repos_block(REPOS, add_open=True), add_menu))

    row_menu = ('<div class="menu" role="menu" aria-label="Repository actions" style="right:24px;top:338px;width:236px"><div class="mi">%sPublish to GitHub…</div>'
                '<div style="height:1px;background:var(--line);margin:3px 0"></div><div class="mi red">%sRemove from project…</div></div>' % (ic('share'), ic('trash')))
    add('t3gap-repos-row-menu', 'Settings · Projects: repository menu', 'Beta',
        P + 'The … on a member: Publish to GitHub… (only for a repository with no remote; it exists today as a project action) and Remove from project…. Remove asks first and leaves the files. Trust is not in this menu: a member is already trusted. ' + NOTE,
        wide_page(repos_block(REPOS), row_menu))

    # -------------------------------------------------------------- dialogs
    def dlg(inner, w=500):
        return '<div class="scrim"><div class="dlg" style="width:%dpx">%s</div></div>' % (w, inner)
    add('t3gap-repos-clone', 'Add repository: clone', 'Beta',
        P + 'The clone dialog of Add a project, with one added line saying which project the clone joins and that it is asked about first. The clone runs in the background; when it is done the Trust this folder prompt opens, and the repository joins the project only once it is trusted. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Clone a repository</h4><div class="form" style="width:auto"><label>Git URL or owner/name</label><div class="field" style="color:var(--t1)"><span class="mono" style="font-size:12.5px">orbyn-dev/orbyn-engine</span></div>'
                                          '<span class="t3" style="font-size:12px">It is cloned into <span class="mono">~/Documents/Github</span>. Orbyn asks you to trust it before it joins the project <b style="font-weight:500;color:var(--t1)">orbyn</b>.</span></div><div class="acts"><span class="ghost">Cancel</span><span class="btn">Clone</span></div>')))

    # T3 Code's publish dialog: three steps (Provider, Repository, Summary); the Repository step has the name, who can see it, and under Advanced the remote name and the protocol
    steps = lambda n: '<div class="stepper" aria-label="Step %d of 3">%s<span class="t3" style="font-size:12px">Step %d of 3 · %s</span></div>' % (n, ''.join('<i class="%s"></i>' % ('on' if i < n else '') for i in range(3)), n, ['Provider', 'Repository', 'Summary'][n - 1])
    card = lambda t, d, on=False, badge_='': ('<div role="radio" aria-checked="%s" style="display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:12px;%s"><span style="flex:1;display:flex;flex-direction:column;line-height:1.3"><b style="font-weight:500;color:var(--t1)">%s</b><span class="t3" style="font-size:12px">%s</span></span>%s</div>'
                                              % ('true' if on else 'false', 'box-shadow:inset 0 0 0 2px var(--t1)' if on else 'box-shadow:inset 0 0 0 1px var(--line2)', t, d, badge_))
    add('t3gap-repos-publish', 'Add repository: publish', 'Beta',
        P + 'Publish repository, step 2 of 3, as in T3 Code: the repository (owner/name) to create on the host, who can see it (Private: only invited people; Public: anyone on the web) and, under Advanced, the remote name (origin) and the protocol (SSH or HTTPS). '
        'Back returns to the provider, Publish creates the repository and pushes the current branch. The first and last steps are the next two frames. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Publish repository</h4><span class="t3" style="font-size:12.5px">Pick where to host it, then point us at a repo to push to.</span>' + steps(2) +
                                          '<div class="form" style="width:auto"><label>Repository</label><div class="field" style="color:var(--t1)"><span class="mono" style="font-size:12.5px">orbyn-dev/orbyn-planner</span></div>'
                                          '<label>Visibility</label><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">%s%s</div>'
                                          '<span style="display:flex;align-items:center;gap:4px;font-size:12px;color:var(--t2)">%sAdvanced</span>'
                                          '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px"><div class="fld"><label>Remote</label><div class="inp"><span class="v mono">origin</span></div></div>'
                                          '<div class="fld"><label>Protocol</label><div style="display:flex;gap:6px"><span class="pill on">SSH</span><span class="pill">HTTPS</span></div></div></div></div>'
                                          '<div class="card" style="gap:4px"><div class="kv"><span>Folder</span><b class="mono">~/Documents/Github/orbyn-planner</b></div><div class="kv"><span>Branch pushed</span><b class="mono">feat/calendar</b></div></div>'
                                          '<div class="acts"><span class="ghost">Back</span><span class="btn">Publish</span></div>' % (card('Private', 'Only invited people', True), card('Public', 'Anyone on the web'), ic('down')), 540)))
    add('t3gap-repos-publish-provider', 'Add repository: publish, provider', 'Beta',
        P + 'Step 1 of 3: where to host it. Each provider is a card with its name and one line; a provider that is not ready says Setup Required and cannot be picked, and Next stays dimmed until a ready one is chosen. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Publish repository</h4><span class="t3" style="font-size:12.5px">Pick where to host it, then point us at a repo to push to.</span>' + steps(1) +
                                          '<div class="form" style="width:auto"><label>Provider</label><div style="display:flex;flex-direction:column;gap:8px">%s%s%s%s</div></div>'
                                          '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Next</span></div>'
                                          % (card('GitHub', 'Uses the gh sign-in on this computer', True), card('GitLab', 'GitLab.com or your own server', False, '<span class="st warn">Setup Required</span>'),
                                             card('Azure DevOps', 'Repos in an organisation', False, '<span class="st warn">Setup Required</span>'), card('Forgejo', 'Your own Forgejo or Codeberg', False, '<span class="st warn">Setup Required</span>')), 540)))
    add('t3gap-repos-publish-done', 'Add repository: published', 'Beta',
        P + 'Step 3 of 3, the summary. The repository was created and the branch pushed: a tick, “Repository published”, “feat/calendar is now live on GitHub.”, the repository name and Open on GitHub. '
        'If the remote was only added (nothing to push yet) the title reads “Repository created” and the line says: Remote “origin” is set up. Make a commit and push it to share your code. A failure shows Publish failed with the host’s message on the second step. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Publish repository</h4>' + steps(3) +
                                          '<div style="display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;padding:4px 0"><span style="width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:var(--green-bg);color:var(--green)">' + ic('check2', 'ic') + '</span>'
                                          '<b style="font-weight:500;font-size:14px;color:var(--t1)">Repository published</b><span class="t3" style="max-width:300px">feat/calendar is now live on GitHub.</span></div>'
                                          '<div class="card" style="gap:4px"><div class="kv"><span>Repository</span><b class="mono">orbyn-dev/orbyn-planner</b></div></div>'
                                          '<span class="ghost" role="button" style="justify-content:center">Open on GitHub</span><div class="acts"><span class="btn">Done</span></div>', 540)))
    add('t3gap-repos-remove', 'Remove repository from project', 'Beta',
        P + 'Remove stops tracking the repository in this project. The wording matches Remove project: the files on disk stay. Threads that worked in it keep their history. A repository inside the project’s folder cannot be removed here: it is part of the project for as long as it is on disk. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Remove orbyn-planner from orbyn?</h4><p style="margin:0" class="t2">Orbyn stops tracking it in this project. Files on disk stay, and threads keep their history.</p><div class="acts"><span class="ghost">Cancel</span><span class="btn" style="background:var(--danger-bg,#c93a33);color:#fff">Remove</span></div>', 460)))
    add('t3gap-repos-trust', 'Add repository: trust it first', 'Beta',
        P + 'A folder that is not trusted cannot join a project with several repositories. Trust and add…, a new folder or a finished clone opens the Trust this folder prompt (the same dialog as the trust frame): Trust folder trusts it and adds it; Don’t trust leaves it in Not added yet. '
        'Each folder is trusted on its own: trusting one does not trust the others, and a thread can only work in members. ' + NOTE,
        wide_page(repos_block(REPOS), dlg('<h4>Trust orbyn-engine?</h4><p>Agents can read files, run commands and edit code in this folder. Trust folders you know.</p><div class="card" style="gap:4px"><div class="kv"><span>Path</span><b class="mono">~/Documents/Github/orbyn-engine</b></div></div><div class="acts"><span class="ghost">Don’t trust</span><span class="btn">Trust folder</span></div>', 480)))

    # -------------------------------------------------------------- sidebar with one project of four repositories
    sd = L.side_issues(None, None, True)
    sd = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-planner(?:(?!</div>).)*</div>', '', sd)
    sd = re.sub(r'<div class="nav pr">(?:(?!</div>).)*orbyn-engine<(?:(?!</div>).)*</div>', '', sd)
    sd = sd.replace('orbyn-engineering<span class="n amber">1</span>', 'orbyn<span class="t3" style="font-size:11px;margin-left:6px;white-space:nowrap">4 repos</span><span class="n amber">1</span>', 1)
    sd = sd.replace('aria-label="New thread in orbyn-engineering" title="New thread in orbyn-engineering"', 'aria-label="New thread in orbyn" title="New thread in orbyn"', 1)
    assert 'orbyn-planner' not in sd and '4 repos' in sd

    chk = lambda on: ('<span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;%s">%s</span>'
                      % (('background:var(--t1);color:var(--main)', ic('check2', 'ic sm', 'width:12px;height:12px')) if on else ('box-shadow:inset 0 0 0 1px var(--line2)', '')))

    # T3 Code's choice of repositories: only Git repositories of the project, a tick each; each ticked one gets its own worktree on the thread's branch
    def nt_row(name, on):
        return ('<div role="menuitemcheckbox" aria-checked="%s" style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid var(--line)">%s<span style="display:flex;align-items:baseline;gap:8px;min-width:0"><b style="font-weight:500;color:var(--t1)">%s</b></span></div>'
                % ('true' if on else 'false', chk(on), name))
    nt = ('<div class="scrim"><div class="dlg" style="width:540px"><h4>New thread in orbyn %s</h4>'
          '<span class="t3" style="font-size:12.5px">Each gets its own worktree on the thread’s branch.</span>'
          '<div>%s%s%s</div>'
          '<div class="fld"><label>Start from this branch where a repository has it</label><div class="inp"><span class="fph">Each repository’s default branch</span></div></div>'
          '<div style="display:flex;gap:6px"><span class="ghost sm" role="button" style="opacity:.55">Select all</span><span class="ghost sm" role="button">Select none</span></div>'
          '<div class="card" style="gap:2px"><div class="kv"><span>Engine</span><b>Claude Code · Opus 5.5</b></div><div class="kv"><span>Permission</span><b>Supervised</b></div></div>'
          '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start in 3 repositories</span></div></div></div>'
          % (L.BETA, nt_row('orbyn-engineering', True), nt_row('orbyn-planner', True), nt_row('orbyn-docs', True)))
    add('t3gap-repos-new-thread', 'New thread: pick repositories', 'Beta',
        P + 'New thread in a project with several repositories asks which of its Git repositories the thread works in: a tick each, the subtitle “Each gets its own worktree on the thread’s branch”, an optional base branch (“Each repository’s default branch” when empty) and Select all and Select none. '
        'Only members that are Git repositories are listed: a folder that is not trusted is not a member (see the trust frame) and a plain folder has no worktree. The button counts the ticked repositories, and the choice is remembered for the project. '
        'A project with one repository keeps today’s New thread with no dialog. The left bar shows the project with its repository count. ' + NOTE,
        L.wide(sd, '<div class="ecol"><div class="empty"></div></div>', extra=nt))

    # -------------------------------------------------------------- thread across repositories
    repo_chip = '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="%s" aria-label="Repositories">%sRepos 2</span>'
    prs_chip = '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Pull requests">%sPR 1<span class="d red"></span></span>' % ic('pr')
    panel = L.PANEL
    pb = panel.index('<div class="pbody">')
    fr = lambda n, c, on=False: '<div class="file%s"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg><span class="nm">%s</span><span class="num">+%s <span class="r">−%s</span></span></div>' % (' on' if on else '', n, c[0], c[1])
    # one section per repository (T3 Code's thread repository sections): chevron, name, branch, pull request, counts; every section has its own actions and its own menu
    gh = lambda name, br, c, pr, open_, actions: ('<div role="group" aria-label="Repository %s" style="display:flex;flex-direction:column"><div style="display:flex;align-items:center;gap:8px;padding:8px 12px 4px;border-top:1px solid var(--line)">%s<b style="font-weight:500;color:var(--t1)">%s</b>'
                                                  '<span class="hm">%s%s</span>%s<span class="num" style="margin-left:auto">+%s <span class="r">−%s</span></span><span class="icb" role="button" aria-haspopup="menu" aria-label="Git actions for %s">%s</span></div>%s</div>'
                                                  % (name, ic('down' if open_ else 'right'), name, ic('branch'), br, ('<span class="t3" style="font-size:12px">#%s</span>' % pr) if pr else '', c[0], c[1], name, ic('more'), actions))
    acts_eng = '<div style="display:flex;gap:6px;padding:2px 12px 6px"><span class="ghost sm" role="button">Commit…</span><span class="ghost sm" role="button">Push</span><span class="ghost sm" role="button">Pull</span></div>'
    body = ('<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:0;min-height:0">%s%s%s%s</div></div></aside>'
            % (gh('orbyn-engineering', 'fix/login', (4, 3), 142, True, acts_eng + fr('auth/redirect.ts', (2, 1), True) + fr('auth/redirect.test.ts', (2, 2))), '', gh('orbyn-planner', 'fix/login', (3, 0), None, False, ''), ''))
    panel_repos = panel[:pb] + body
    sd2 = sd
    add('t3gap-repos-thread', 'Thread across two repositories', 'Beta',
        P + 'A thread that works in several repositories shows a Repos chip in its header, and the Changes tab has one section per repository: its name, the thread’s branch in it, its pull request and its +/− counts. Each section has its own actions (Commit…, Push, Pull) and its own … menu; '
        'there is no button that acts on all repositories at once. Everything else in the thread is unchanged. ' + NOTE,
        L.wide(sd2, L.thread_main(repo_chip % ('false', ic('layers')) + prs_chip, '', panel=panel_repos), height=700))

    def rr(name, br, c, pr=None):
        return ('<div class="prr" role="link" tabindex="0" aria-label="%s" style="grid-template-columns:minmax(0,1fr) auto"><span class="tt"><b>%s</b>%s</span><span class="wt"><span class="num">+%s <span class="r">−%s</span></span><span class="icb" role="button" aria-haspopup="menu" aria-label="Git actions for %s" style="margin-left:6px">%s</span></span>'
                '<span class="mt"><span class="mono">%s</span></span></div>' % (name, name, ('<span class="n">#%s</span>' % pr) if pr else '', c[0], c[1], name, ic('more'), br))
    pop = L.pop('<div class="ph0">Working in 2 repositories</div>%s%s<div role="button" tabindex="0" aria-label="Add a repository" style="display:flex;align-items:center;gap:8px;padding:8px 14px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">%sOther repositories…</div>'
                '<div class="ft"><span class="r">Each repository has its own worktree on this thread’s branch</span></div>' % (rr('orbyn-engineering', 'fix/login', (4, 3), 142), rr('orbyn-planner', 'fix/login', (3, 0)), ic('plus')), 440, 'right:470px;top:38px', 'Repositories')
    add('t3gap-repos-thread-popover', 'Thread across repositories: the Repos popover', 'Beta',
        P + 'The chip opens one row per repository: its name, its pull request, the thread’s branch in it, the change counts and its own … menu. The footer adds another repository of the project to the thread (a worktree of it is made). There is no all-repositories action in the popover either. ' + NOTE,
        L.wide(sd2, L.thread_main((repo_chip % ('true', ic('layers'))).replace('prchip"', 'prchip on"', 1) + prs_chip, pop, panel=panel_repos), height=700))

    gmenu = ('<div class="menu" role="menu" aria-label="Git actions for orbyn-planner" style="right:20px;top:252px;width:250px">'
             '<div class="grp" style="padding:6px 9px 3px;text-transform:none">orbyn-planner · fix/login</div>'
             '<div class="mi">%sCommit…</div><div class="mi">%sPush</div><div class="mi">%sPull</div><div class="mi">%sCreate pull request…</div>'
             '<div style="height:1px;background:var(--line);margin:3px 0"></div><div class="mi red">%sRemove from this thread</div></div>' % (ic('check2'), ic('up'), ic('down'), ic('pr'), ic('x')))
    add('t3gap-repos-thread-git-menu', 'Thread across repositories: one repository’s Git menu', 'Beta',
        P + 'The … of a repository’s section opens that repository’s own Git menu, named at the top: Commit…, Push, Pull, Create pull request… (or Open pull request when it has one) and Remove from this thread. Each acts on this repository only. '
        'Remove from this thread stops the thread working there and leaves the worktree’s files for you to decide. ' + NOTE,
        L.wide(sd2, L.thread_main(repo_chip % ('false', ic('layers')) + prs_chip, gmenu, panel=panel_repos), height=700))

    # -------------------------------------------------------------- narrow and phone
    add('t3gap-repos-narrow', 'Settings · Projects: repositories, narrow window', 'Beta',
        P + 'In a narrow window the category list folds away and the repository rows stack: name, folder, then branch, state and the row’s one action. Nothing is cut off or scrolls sideways. ' + NOTE,
        narrow_page(repos_block(REPOS, True)))

    sheetrow = lambda n, br, pr=None: ('<div style="display:flex;align-items:center;gap:10px;padding:10px 4px;border-top:1px solid var(--line)"><span style="display:flex;flex-direction:column;min-width:0;flex:1"><b style="font-weight:500;color:var(--t1)">%s</b><span class="hm">%s%s</span></span>'
                                       '<span class="icb" role="button" aria-haspopup="menu" aria-label="Git actions for %s">%s</span></div>' % (n, ic('branch'), br, n, ic('more')))
    pa = L.phone('<div style="padding:0 20px 8px;display:flex;gap:8px">%s</div><div class="list" style="gap:12px;padding:0 16px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div></div>'
                 '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div class="bsheet" style="height:340px" role="dialog" aria-label="Repositories"><div class="grab"></div><div class="sh"><b style="font-weight:500">Working in 2 repositories</b><span style="margin-left:auto"><span class="icb" role="button" aria-label="Close">%s</span></span></div>'
                 '<div class="sbody" style="padding:4px 16px 0;overflow:hidden">%s%s</div><div style="padding:12px 16px 22px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px;display:flex;gap:8px;align-items:center">%sOther repositories…</div></div>'
                 % (repo_chip % ('true', ic('layers')), ic('x'), sheetrow('orbyn-engineering', 'fix/login'), sheetrow('orbyn-planner', 'fix/login'), ic('plus')), 'Fix login redirect', 'fix/login')
    nrow = lambda n, on: ('<div style="display:flex;align-items:center;gap:10px;padding:10px 4px;border-top:1px solid var(--line)">%s<b style="font-weight:500;color:var(--t1)">%s</b></div>' % (chk(on), n))
    pb2 = L.phone('<div class="sub" style="padding-top:0">Each gets its own worktree on the thread’s branch.</div><div class="list" style="padding:0 16px">%s%s%s</div><div style="padding:8px 16px;display:flex;gap:8px"><span class="ghost sm" role="button" style="opacity:.55">Select all</span><span class="ghost sm" role="button">Select none</span></div><div style="padding:12px 16px 22px;display:flex;justify-content:flex-end;gap:8px"><span class="ghost">Cancel</span><span class="btn">Start in 3</span></div>'
                  % (nrow('orbyn-engineering', True), nrow('orbyn-planner', True), nrow('orbyn-docs', True)), 'New thread in orbyn', None)
    add('t3gap-repos-phone', 'Phone: repositories in a thread', 'Beta',
        P + 'On a phone the Repos chip opens a bottom sheet with one row per repository and its own … menu. The second phone is New thread: a list with ticks, Select all and Select none, and one button that counts the ticked repositories. ' + NOTE, L.phones(pa, pb2))
    # publish steps in order: provider, repository, summary
    ids = [f[0] for f in out]
    i, j = ids.index('t3gap-repos-publish'), ids.index('t3gap-repos-publish-provider')
    out[i], out[j] = out[j], out[i]
    return out
