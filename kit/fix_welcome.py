"""Engineer Designs: shell decisions, round two, for Orbyn Engineering 2 (2026-11-07). Runs after fix_shell, on the final HTML.
1. New project makes a folder with a README and a first commit (so worktrees work); no checkbox.
2. The reading layout's overlay drawer keeps both a 'Back to thread' text button and Maximise in its header.
3. Welcome: step indicator on all three steps; new frames welcome-add-project and welcome-access.
4. Connect an agent: 'Check again' returns while an agent is missing; new frame connect-agent-ready (nothing missing, no Check again).
5. Project rows: a small plus ('New thread in <project>') shows on hover and keyboard focus.
Idempotent: every step checks for its own marker first."""
import re

CSS = """
.stepper{display:flex;gap:6px;align-items:center}
.stepper i{width:22px;height:3px;border-radius:2px;background:var(--line2);display:inline-block}
.stepper i.on{background:var(--t1)}
.stepper span{margin-left:6px}
.side .nav.pr .pa{position:absolute;right:6px;top:50%;margin-top:-11px;width:22px;height:22px;border-radius:6px;display:inline-flex;align-items:center;justify-content:center;color:var(--t3);opacity:0}
.side .nav.pr:has(.n) .pa{right:30px}
.side .nav.pr .pa .ic{width:14px;height:14px}
.side .nav.pr.hov .pa,.side .nav.pr.foc .pa,.side .nav.pr:hover .pa,.side .nav.pr:focus-visible .pa{opacity:1}
.side .nav.pr.foc .pa{outline:2px solid var(--t1);outline-offset:1px}
.side .nav.pr.foc .chv{opacity:1}
"""


def _ic(n, cls="ic sm", st=""):
    s = (' style="%s"' % st) if st else ""
    return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (cls, s, n)


def _sec(e, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), e, re.S)
    assert m, sid
    return m


def _sub(e, sid, old, new):
    m = _sec(e, sid)
    s = m.group(0)
    if new in s:
        return e
    assert old in s, (sid, old)
    return e[:m.start()] + s.replace(old, new, 1) + e[m.end():]


def _p_append(e, sid, text):
    m = _sec(e, sid)
    s = m.group(0)
    if text in s:
        return e
    s2 = re.sub(r'(<h2>[^<]*</h2><p>)([^<]*)(</p>)', lambda k: k.group(1) + k.group(2) + " " + text + k.group(3), s, count=1)
    return e[:m.start()] + s2 + e[m.end():]


def _after(e, sid, html):
    m = _sec(e, sid)
    return e[:m.end()] + html + e[m.end():]


def _toc(e, after_id, new_id, title):
    if 'href="#%s"' % new_id in e:
        return e
    a = '<a href="#%s">' % after_id
    k = e.index(a); k = e.index("</a>", k) + 4
    return e[:k] + '<a href="#%s">%s</a>' % (new_id, title) + e[k:]


def stepper(n):
    dots = "".join('<i class="on"></i>' if i <= n else "<i></i>" for i in (1, 2, 3))
    return '<div class="stepper" aria-label="Step %d of 3">%s<span class="t3" style="font-size:12px">Step %d of 3</span></div>' % (n, dots, n)


def fix(e):
    info = {}
    # css --------------------------------------------------------------------------------------
    if ".stepper{" not in e:
        j = e.rfind("</style>"); e = e[:j] + CSS + e[j:]

    # 5. project row plus ----------------------------------------------------------------------
    def row(m):
        full = m.group(0)
        if 'class="pa"' in full:
            return full
        nm = re.search(r"orbyn-[a-z]+", full).group(0)
        pa = '<span class="pa" role="button" aria-label="New thread in %s" title="New thread in %s">%s</span>' % (nm, nm, _ic("plus"))
        return full[:-len("</div>")] + pa + "</div>"
    e, info["project_plus"] = re.subn(r'<div class="nav pr[^"]*">(?:(?!</div>).)*?orbyn-[a-z]+(?:(?!</div>).)*?</div>', row, e, flags=re.S)
    if 'nav pr foc' not in e:
        m = _sec(e, "shell-project-controls")
        s = m.group(0)
        k = s.find('<div class="nav pr">')
        assert k > 0
        s = s[:k] + '<div class="nav pr foc">' + s[k + len('<div class="nav pr">'):]
        e = e[:m.start()] + s + e[m.end():]
    e = _p_append(e, "shell-project-controls",
                  "A small plus at the right of a project row starts a new thread in that project; its tooltip reads “New thread in <project>”. "
                  "It shows on hover and on keyboard focus, like the chevron: orbyn-engineering shows hover (chevron at the left, plus at the right) "
                  "and orbyn-planner shows keyboard focus (the plus with its focus ring).")

    # 2. reading drawer: a header row with Back to thread at the left and Maximise, Close at the right ---------------
    # (the 360 px drawer's tab row is already full, so the row sits above the tabs)
    old_end = '<span class="end" style="margin-left:auto;display:flex">'
    v1 = ('<span class="end" style="margin-left:auto;display:flex;align-items:center;gap:4px">'
          '<span class="ghost sm" role="button">Back to thread</span><span class="icb" role="button" aria-label="Maximise panel">')
    for sid in ("shell-reading", "thread-details-reading"):
        m = _sec(e, sid)
        sec = m.group(0)
        if 'class="dhd"' in sec:
            continue
        sec = sec.replace(v1, old_end + '<span class="icb" role="button" aria-label="Maximise panel">', 1)
        mm = re.search(r'<span class="end" style="margin-left:auto;display:flex">((?:(?!</div>).)*?)</span></div><div class="pbody">', sec, re.S)
        assert mm, sid
        hd = ('<div class="dhd" style="display:flex;align-items:center;justify-content:space-between;padding:6px 8px;border-bottom:1px solid var(--line)">'
              '<span class="ghost sm" role="button">Back to thread</span><span class="end" style="display:flex;gap:2px">' + mm.group(1) + '</span></div>')
        sec = sec[:mm.start()] + '</div><div class="pbody">' + sec[mm.end():]
        k = sec.index('<div class="ptabs btabs">')
        sec = sec[:k] + hd + sec[k:]
        e = e[:m.start()] + sec + e[m.end():]
    # the details-card reading drawer had no spare height for the new header row: drop the two context lines of its hunk
    _m = _sec(e, "thread-details-reading")
    _s = _m.group(0)
    _s = _s.replace('<div><span>14</span><span></span>export function after(req) {</div>\n', '', 1)
    _s = _s.replace('\n<div><span>17</span><span></span>}</div></div>', '</div>', 1)
    e = e[:_m.start()] + _s + e[_m.end():]
    e = _p_append(e, "shell-reading", "The drawer has its own header row: Back to thread at the left, Maximise and Close at the right. Back to thread closes the drawer and returns to the single column; Maximise fills the window.")
    e = _p_append(e, "thread-details-reading", "The drawer header keeps Back to thread beside Maximise.")

    # 1. New project: a README and a first commit --------------------------------------------------
    e = _sub(e, "add-project", "New project makes an empty folder in your base directory.",
             "New project makes a folder in your base directory with a README and a first commit, so worktrees work.")
    e = _sub(e, "add-project", '<span class="k">Empty folder</span>', '<span class="k">README and first commit</span>')
    e = _sub(e, "add-project-new", "Name the folder and it is created empty in the base directory from Settings › General. Nothing else is added to it.",
             "Name the folder and it is created in the base directory from Settings › General, with a README and a first commit so worktrees work.")
    e = _sub(e, "add-project-new", 'your base directory. <span class="link">Change</span></span>',
             'your base directory. <span class="link">Change</span></span><span class="t3" style="font-size:12px">Creates a folder with a README and a first commit, so worktrees work.</span>')
    e = _sub(e, "no-projects", "New project (an empty folder)", "New project (a folder with a README and a first commit)")
    for m in re.finditer(r'<section id="([^"]+)">(?:(?!</section>).)*?[Ee]mpty folder', e, re.S):
        info.setdefault("empty_folder_left", []).append(m.group(1))

    # 3/4. Welcome steps and Connect an agent ---------------------------------------------------
    e = _sub(e, "welcome", "Supervised, Auto or Full access", "Supervised, Auto-accept edits, Auto or Full access")
    ca = _sec(e, "connect-agent").group(0)
    if 'id="connect-agent-ready"' not in e:
        ca2 = ca
        ca2 = ca2.replace('<div class="doc" style="max-width:720px;gap:14px"><h4 style="font-size:22px">Connect an agent</h4>',
                          '<div class="doc" style="max-width:720px;gap:14px">' + stepper(1) + '<h4 style="font-size:22px">Connect an agent</h4>', 1)
        foot_old = '<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost">Back</span><span class="btn">Continue</span></div>'
        assert foot_old in ca2
        foot_new = ('<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">%s Check again</span>'
                    '<div style="display:flex;gap:8px"><span class="ghost">Back</span><span class="btn">Continue</span></div></div>') % _ic("refresh")
        ca2 = ca2.replace(foot_old, foot_new, 1)
        ca2 = ca2.replace("ACP agents are added in Settings · Providers.</p>",
                          "ACP agents are added in Settings · Providers. Check again looks for agents again after you install one or sign in; it shows only while an agent is missing.</p>", 1)
        e = e.replace(ca, ca2, 1)
        # ready variant -------------------------------------------------------------------------
        rows = re.findall(r'<div class="tr" style="grid-template-columns:28px minmax\(0,1fr\) 230px 90px">.*?</div>(?=<div class="tr"|</div><div style="display:flex;justify-content:space-between)', ca2, re.S)
        assert len(rows) == 4, len(rows)
        r1 = rows[0]
        r2 = r1.replace(">C<", ">X<", 1).replace("Claude Code", "Codex").replace("2.1.318", "0.98")
        r3 = r1.replace(">C<", ">G<", 1).replace("Claude Code", "Gemini CLI").replace("2.1.318", "0.31")
        rd = ca2.replace(rows[1], r2, 1).replace(rows[2], r3, 1)
        rd = rd.replace('<section id="connect-agent">', '<section id="connect-agent-ready">', 1)
        rd = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>',
                    '<h2>Connect an agent: everything found</h2><p>When every agent is installed and ready there is nothing to look again for, so Check again is not shown. Continue is the only forward step.</p>', rd, count=1)
        foot_ready = '<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost">Back</span><span class="btn">Continue</span></div>'
        rd = rd.replace(foot_new, foot_ready, 1)
        e = _after(e, "connect-agent", rd)
        # step 2 --------------------------------------------------------------------------------
        ap = _sec(e, "add-project").group(0)
        menu = re.search(r'<div class="menu" style="left:50%;top:70px;transform:translateX\(-50%\);width:560px;padding:8px">(.*?)</div></div></main>', ap, re.S).group(1)
        ebody = ('<div class="doc" style="max-width:720px;gap:14px">' + stepper(2) +
                 '<h4 style="font-size:22px">Add a project</h4><p class="t3" style="font-size:13px">A folder on this computer, or clone one. Type a path to add any folder in place; nothing is copied or installed into it. You can add more later from the sidebar.</p>'
                 '<div class="menu" style="position:relative;left:auto;top:auto;transform:none;width:auto;padding:8px">' + menu + '</div>'
                 '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">Back</span>'
                 '<div style="display:flex;gap:8px"><span class="ghost">Skip for now</span><span class="btn">Continue</span></div></div></div>')
        wa = re.sub(r'<main class="emain ">.*?</main>', lambda m: '<main class="emain "><div class="ecol">' + ebody + '</div></main>', ca, count=1, flags=re.S)
        wa = wa.replace('<section id="connect-agent">', '<section id="welcome-add-project">', 1)
        wa = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>',
                    '<h2>Welcome: Add a project</h2><p>Step 2 of 3. The same path field and folder list as Add a project, with New project and Clone a repository below. Skip for now leaves the app with no project; Continue is enabled once a folder is chosen.</p>', wa, count=1)
        e = _after(e, "connect-agent-ready", wa)
        # step 3 --------------------------------------------------------------------------------
        modes = [("Supervised", "Ask before commands and file changes."), ("Auto-accept edits", "Auto-approve edits, ask before other actions."), ("Auto", "Supported engines approve routine actions; others still ask."), ("Full access", "Allow commands and edits without prompts.")]
        ch = "".join('<div class="choice%s"><span class="radio%s" style="margin-top:3px"></span><div><b>%s</b><small>%s</small></div></div>'
                     % (" on" if i == 0 else "", " on" if i == 0 else "", n, d) for i, (n, d) in enumerate(modes))
        ebody3 = ('<div class="doc" style="max-width:720px;gap:14px">' + stepper(3) +
                  '<h4 style="font-size:22px">Choose how agents ask</h4><p class="t3" style="font-size:13px">This sets the access mode new threads start in. You can change it for any thread, and later in Settings · Chat.</p>'
                  '<div style="display:flex;flex-direction:column;gap:8px">' + ch + '</div>'
                  '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">Back</span><span class="btn">Continue</span></div></div>')
        w3 = re.sub(r'<main class="emain ">.*?</main>', lambda m: '<main class="emain "><div class="ecol">' + ebody3 + '</div></main>', ca, count=1, flags=re.S)
        w3 = w3.replace('<section id="connect-agent">', '<section id="welcome-access">', 1)
        w3 = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>',
                    '<h2>Welcome: Choose how agents ask</h2><p>Step 3 of 3. The access modes are the ones the composer menu offers, each with its short description. Supervised is selected by default and matches the composer.</p>', w3, count=1)
        e = _after(e, "welcome-add-project", w3)
        e = _toc(e, "connect-agent", "connect-agent-ready", "Connect an agent: everything found")
        e = _toc(e, "connect-agent-ready", "welcome-add-project", "Welcome: Add a project")
        e = _toc(e, "welcome-add-project", "welcome-access", "Welcome: Choose how agents ask")
    # 6. Welcome step 2: Continue is disabled until a project is added; Skip for now goes on with no project -------------
    if 'id="welcome-add-project-added"' not in e:
        foot_old = ('</div><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">Back</span>'
                    '<div style="display:flex;gap:8px"><span class="ghost">Skip for now</span><span class="btn">Continue</span></div></div>')
        quiet = '<span class="t3" style="font-size:12px">You can import past agent sessions later in Settings › Providers.</span>'
        foot_new = ('</div>' + quiet + '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">Back</span>'
                    '<div style="display:flex;gap:8px"><span class="ghost">Skip for now</span><span class="btn dis" aria-disabled="true">Continue</span></div></div>')
        e = _sub(e, "welcome-add-project", foot_old, foot_new)
        old_p = "Skip for now leaves the app with no project; Continue is enabled once a folder is chosen."
        new_p = ("Nothing is added yet, so Continue is disabled. Skip for now goes to step 3 and the app then starts with no project (the no-projects screen). "
                 "Continue is enabled once a project has been added: see the next frame. A quiet line points to Settings › Providers for importing past agent sessions; it is text, not a control.")
        e = _sub(e, "welcome-add-project", old_p, new_p)
        base = _sec(e, "welcome-add-project").group(0)
        added = base.replace('<section id="welcome-add-project">', '<section id="welcome-add-project-added">', 1)
        added = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>',
                       '<h2>Welcome: Add a project, one added</h2><p>Step 2 of 3 once a project has been added. It is listed with a check and Continue is enabled. Skip for now is no longer shown, because there is nothing to skip. Continue goes to step 3 with this project open.</p>',
                       added, count=1)
        row = ('<div class="mh2">Added</div><div class="mi">' + _ic("check", st="color:var(--green)") +
               '<span class="mono">~/Documents/Github/orbyn-engine</span><span class="k">Git · main</span></div><div class="msep"></div>')
        mk = '<div class="mh2">Folders</div>'
        assert mk in added
        k = added.index(mk)
        added = added[:k] + row + added[k:]
        foot_added = ('<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">Back</span>'
                      '<div style="display:flex;gap:8px"><span class="btn">Continue</span></div></div>')
        fa = ('<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">Back</span>'
              '<div style="display:flex;gap:8px"><span class="ghost">Skip for now</span><span class="btn dis" aria-disabled="true">Continue</span></div></div>')
        assert fa in added
        added = added.replace(fa, foot_added, 1)
        e = _after(e, "welcome-add-project", added)
        e = _toc(e, "welcome-add-project", "welcome-add-project-added", "Welcome: Add a project, one added")
    count = e.count("<section id=")
    e = re.sub(r"\b\d+ screens, each drawn", "%d screens, each drawn" % count, e)
    info["sections"] = count
    return e, info
