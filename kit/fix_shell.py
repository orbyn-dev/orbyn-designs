"""Engineer Designs: shell decisions for Orbyn Engineering 2 (2026-11-07). Runs after the build, on the final HTML.
1. Sidebar project controls: search, filter and add beside "Projects"; a project shows its chosen icon (default: the 8 px swatch);
   a collapse chevron shows at the left of a project row on hover and keyboard focus. New frame shell-project-controls.
2. One neutral "Updates available" pill above Settings (frame update); the Update everything dialog lists the Skills library.
3. A hidden sidebar is reopened from the title bar toggle, which stays in every layout (reading layout fixed).
4. Quit copy follows the Quit confirmation mode. New frame quit-twice.
5. Update dialog: a Skills library row (new frame update-current shows it up to date).
6. Add a project: New project, Clone a repository, Browse. New frames add-project-new and add-project-clone.
7. The reading layout's overlay drawer carries the same Maximise panel button as the docked panel.
Idempotent: every step checks for its own marker first."""
import re

CSS = """
.side .grp.pg{display:flex;align-items:center;justify-content:space-between;padding:14px 4px 5px 8px}
.side .grp.pg .pgi{display:flex;gap:2px}
.side .grp.pg .pgi i{width:22px;height:22px;border-radius:6px;display:inline-flex;align-items:center;justify-content:center;color:var(--t3);font-style:normal}
.side .grp.pg .pgi i .ic{width:14px;height:14px}
.side .grp.pg .pgi i.kf{outline:2px solid var(--t1);outline-offset:1px}
.side .nav.pr{position:relative}
.side .nav .chv{position:absolute;left:-4px;top:50%;margin-top:-6px;width:12px;height:12px;opacity:0;color:var(--t3)}
.side .nav.hov{background:var(--raise)}
.side .nav.hov .chv,.side .nav.pr:hover .chv,.side .nav.pr:focus-visible .chv{opacity:1}
.side .nav .pi{width:14px;height:14px;flex:none}
"""


def _ic(n, cls="ic sm", st=""):
    s = (' style="%s"' % st) if st else ""
    return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (cls, s, n)


def _note(e, sid, text, replace=None):
    m = re.search(r'(<section id="%s"><h2>[^<]*</h2><p>)([^<]*)(</p>)' % re.escape(sid), e)
    assert m, sid
    body = m.group(2)
    if replace:
        assert replace[0] in body, (sid, replace[0])
        body = body.replace(replace[0], replace[1])
    else:
        if text in body:
            return e
        body = body + " " + text
    return e[:m.start()] + m.group(1) + body + m.group(3) + e[m.end():]


def _sec(e, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), e, re.S)
    assert m, sid
    return m


def _after(e, sid, html):
    m = _sec(e, sid)
    return e[:m.end()] + html + e[m.end():]


def _toc(e, after_id, new_id, title):
    a = '<a href="#%s">' % after_id
    k = e.index(a); k = e.index("</a>", k) + 4
    return e[:k] + '<a href="#%s">%s</a>' % (new_id, title) + e[k:]


def _clone(e, src, new, title, desc):
    h = _sec(e, src).group(0)
    h = h.replace('<section id="%s">' % src, '<section id="%s">' % new, 1)
    h = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (title, desc), h, count=1)
    return h


ICONS = {"orbyn-engineering": ("term", "#3b82f6"), "orbyn-engine": ("cpu", "#a855f7")}


def fix(e):
    info = {}
    # 1. sidebar project controls ----------------------------------------------------------------
    if ".side .grp.pg" not in e:
        j = e.rfind("</style>"); e = e[:j] + CSS + e[j:]
    hdr = ('<div class="grp pg"><span>Projects</span><span class="pgi">'
           '<i role="button" aria-label="Search projects">%s</i><i role="button" aria-label="Filter projects">%s</i>'
           '<i role="button" aria-label="Add project">%s</i></span></div>') % (_ic("search"), _ic("sliders"), _ic("plus"))
    info["project_headers"] = e.count('<div class="grp">Projects</div>')
    e = e.replace('<div class="grp">Projects</div>', hdr)

    def row(m):
        on, col, name = m.group(1) or "", m.group(2), m.group(3)
        if name in ICONS:
            ico = '<svg class="ic pi" aria-hidden="true" style="color:%s"><use href="#i-%s"/></svg>' % (col, ICONS[name][0])
            lead = ico
        else:
            lead = '<span class="sw" style="background:%s"></span>' % col
        return '<div class="nav pr%s">%s%s%s' % (on, _ic("down", "ic sm chv"), lead, name)
    e, info["project_rows"] = re.subn(r'<div class="nav( on)?"><span class="sw" style="background:(#[0-9a-fA-F]{6})"></span>(orbyn-[a-z]+)', row, e)
    e = _note(e, "shell-console", "Next to “Projects” sit three icon buttons: search, filter and add. A project shows the icon its owner chose "
              "(orbyn-engineering and orbyn-engine here); a project with no chosen icon shows its 8 px colour swatch (orbyn-planner). "
              "A collapse chevron appears at the left of a project row on hover and on keyboard focus.")

    # 3. title bar toggle in layouts where the sidebar is hidden ---------------------------------
    tg = ('<span class="tbi" aria-label="Show sidebar">%s</span><span class="tbi" aria-label="Back">%s</span>'
          '<span class="tbi dim" aria-label="Forward">%s</span>') % (_ic("sidebar", "ic"), _ic("left", "ic"), _ic("right", "ic"))
    pat = '<div class="app uni no-side"><div class="tb"><div class="lights"><i></i><i></i><i></i></div><span class="tt">'
    info["no_side_bars"] = e.count(pat)
    e = e.replace(pat, '<div class="app uni no-side"><div class="tb"><div class="lights"><i></i><i></i><i></i></div>' + tg + '<span class="tt">')
    e = _note(e, "shell-reading", "The sidebar toggle stays in the title bar in every layout, beside back and forward, so a hidden sidebar can always be "
              "reopened. The floating drawer carries the same Maximise panel button as the docked panel.")

    # 7. Maximise on drawers whose close button has no label ------------------------------------
    pat = '<span class="end" style="margin-left:auto;display:flex"><span class="icb">'
    mx = '<span class="icb" role="button" aria-label="Maximise panel">%s</span>' % _ic("max")
    info["drawer_maximise"] = e.count(pat)
    e = e.replace(pat, '<span class="end" style="margin-left:auto;display:flex">' + mx + '<span class="icb" role="button" aria-label="Close side panel">')

    # 4. quit copy follows the mode --------------------------------------------------------------
    old = '<b style="font-weight:500">Hold to quit</b><span class="t3" style="font-size:12px">2 agents are working. Or press ⌘Q again.</span>'
    if old in e:
        e = e.replace(old, '<b style="font-weight:500">Hold to quit</b><span class="t3" style="font-size:12px">2 agents are working. Keep holding ⌘Q.</span>')
        e = _note(e, "quit", "", replace=("With agents working, quitting takes a held ⌘Q (or pressing it twice), so a stray keypress never stops them.",
                  "With agents working, quitting follows the Quit confirmation setting (Settings › General). Hold ⌘Q, drawn here, shows this dialog with a meter that fills while ⌘Q is held. "
                  "Press ⌘Q twice shows the next frame after the first press. Quit at once shows no dialog and quits immediately. The Quit menu item always quits."))
        q = _sec(e, "quit").group(0)
        q2 = q.replace('<section id="quit">', '<section id="quit-twice">', 1)
        q2 = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', '<h2>Quit while agents run, press twice</h2><p>In Press ⌘Q twice mode the first ⌘Q shows this dialog and a second press quits. '
                    'Nothing fills, because nothing is held. In Hold ⌘Q mode a second press does nothing, which is why the other frame says to keep holding.</p>', q2, count=1)
        q2 = q2.replace('<b style="font-weight:500">Hold to quit</b><span class="t3" style="font-size:12px">2 agents are working. Keep holding ⌘Q.</span>',
                        '<b style="font-weight:500">Press ⌘Q again to quit</b><span class="t3" style="font-size:12px">2 agents are working and will stop.</span>')
        q2 = q2.replace('<div class="meter" style="width:100%"><i style="width:45%"></i></div>', '')
        e = _after(e, "quit", q2)
        e = _toc(e, "quit", "quit-twice", "Quit while agents run, press twice")

    # 2 + 5. update pill and dialog -------------------------------------------------------------
    if "Skills library" not in _sec(e, "update").group(0):
        u = _sec(e, "update").group(0)
        row_sl = ('<div class="tr" style="grid-template-columns:minmax(0,1fr) 120px"><span><b style="font-weight:500">Skills library</b><br>'
                  '<span class="t3" style="font-size:12px">%s</span></span><span><span class="t3">Library</span></span></div>')
        anchor = '<span><span class="t3">CLI</span></span></div></div><div class="acts"><span class="ghost">Not now</span>'
        assert anchor in u
        u2 = u.replace(anchor, '<span><span class="t3">CLI</span></span></div>' + row_sl % "0.14 → 0.15" + '</div><div class="acts"><span class="ghost">Not now</span>', 1)
        assert "Updates available · 3" in u2
        u2 = u2.replace("Updates available · 3", "Updates available · 4")
        e = e.replace(u, u2)
        e = _note(e, "update", "It is one neutral pill, not amber, because an update never needs the person. A provider’s own update is a row in this dialog, "
                  "not a second pill. The Skills library is a row like the others, with the version change under its name and “Library” on the right.")
        cur = _clone(e, "update", "update-current", "Updates, skills library up to date",
                     "When the Skills library is already current its row reads “0.15 · Up to date” in place of the version change. The pill counts only what has an update.")
        cur = cur.replace(row_sl % "0.14 → 0.15", row_sl % "0.15 · Up to date").replace("Updates available · 4", "Updates available · 3")
        e = _after(e, "update", cur)
        e = _toc(e, "update", "update-current", "Updates, skills library up to date")
    e = _note(e, "s-x-maint-updates-states", "In the sidebar, an update that is ready adds the neutral Updates available pill above Settings (see Updates).")

    # 6. add a project ----------------------------------------------------------------------------
    ap = _sec(e, "add-project").group(0)
    if "Clone a repository" not in ap:
        m = re.search(r'<div class="mi">(<svg[^>]*><use[^>]*/></svg>)Clone from GitHub<span class="k">orbyn-dev/…</span></div>', ap)
        assert m, "clone row"
        dl = m.group(1)
        rows = ('<div class="mi">%sNew project<span class="k">Empty folder</span></div>'
                '<div class="mi">%sClone a repository<span class="k">Git URL or owner/name</span></div>') % (_ic("plus", "ic"), dl)
        ap2 = ap.replace(m.group(0), rows, 1)
        e = e.replace(ap, ap2)
        e = _note(e, "add-project", "", replace=("Cloning from GitHub shows its progress in the sidebar until it finishes.",
                  "New project makes an empty folder in your base directory. Clone a repository takes any Git URL, or an owner/name on GitHub, and shows its progress in the sidebar until it finishes."))
        base = _sec(e, "add-project").group(0)
        mi = base.index('<div class="menu"')
        tail_marker = '</div></div></section>'
        assert base.endswith(tail_marker)
        head = base[:mi]
        # head ends inside .ecol after <div class="empty"></div>; close ecol, main, ebody, then scrim before app/stage close
        def dlg(h4, body, ok):
            return ('<div class="scrim"><div class="dlg" style="width:500px"><h4>%s</h4><div class="form" style="width:auto">%s</div>'
                    '<div class="acts"><span class="ghost">Cancel</span><span class="btn">%s</span></div></div></div>') % (h4, body, ok)
        new_body = ('<label>Name</label><div class="field" style="color:var(--t1)">orbyn-notes</div>'
                    '<span class="t3" style="font-size:12px">Created in <span class="mono">~/Documents/Github</span>, your base directory. <span class="link">Change</span></span>')
        clone_body = ('<label>Git URL or owner/name</label><div class="field" style="color:var(--t1)"><span class="mono" style="font-size:12.5px">orbyn-dev/orbyn-notes</span></div>'
                      '<span class="t3" style="font-size:12px">Any Git URL works, or an owner/name on GitHub. It is cloned into <span class="mono">~/Documents/Github</span>; '
                      'progress shows in the sidebar until it finishes.</span>')
        for sid, title, h4, body, ok, d in [
            ("add-project-new", "Add a project: New project", "New project", new_body, "Create project",
             "Name the folder and it is created empty in the base directory from Settings › General. Nothing else is added to it."),
            ("add-project-clone", "Add a project: Clone a repository", "Clone a repository", clone_body, "Clone",
             "Paste any Git URL or type owner/name for GitHub. The clone runs in the background and the project appears in the sidebar with its progress.")]:
            h = head.replace('<section id="add-project">', '<section id="%s">' % sid, 1)
            h = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', '<h2>%s</h2><p>%s</p>' % (title, d), h, count=1)
            h = h + '</div></main></div>' + dlg(h4, body, ok) + tail_marker
            e = _after(e, "add-project" if sid == "add-project-new" else "add-project-new", h)
        e = _toc(e, "add-project", "add-project-new", "Add a project: New project")
        e = _toc(e, "add-project-new", "add-project-clone", "Add a project: Clone a repository")

    # no projects yet: the two other ways in are New project and Clone a repository
    m = re.search(r'<span class="ghost">(<svg[^>]*><use[^>]*/></svg>)Clone from GitHub</span>', e)
    if m:
        e = e.replace(m.group(0), '<span class="ghost">%sNew project</span><span class="ghost">%sClone a repository</span>' % (_ic("plus", "ic"), m.group(1)), 1)
        e = _note(e, "no-projects", "", replace=("plus the two other ways in.", "plus the two other ways in: New project (an empty folder) and Clone a repository (any Git URL, or owner/name on GitHub)."))

    # 1b. dedicated frame ------------------------------------------------------------------------
    if 'id="shell-project-controls"' not in e:
        h = _clone(e, "shell-console", "shell-project-controls", "Sidebar project controls",
                   "Search, filter and add sit beside “Projects”. The first project shows the hover state: its collapse chevron appears at the left. "
                   "The add button shows its keyboard-focus ring. A project with no chosen icon (orbyn-planner) keeps its colour swatch.")
        h = h.replace('<div class="nav pr"><svg class="ic sm chv"', '<div class="nav pr hov"><svg class="ic sm chv"', 1)
        h = h.replace('<i role="button" aria-label="Add project">', '<i class="kf" role="button" aria-label="Add project">', 1)
        e = _after(e, "shell-reading", h)
        e = _toc(e, "shell-reading", "shell-project-controls", "Sidebar project controls")
    return e, info
