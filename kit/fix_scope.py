"""Engineer Designs: the project scope bar and the inheritance (layers) icon go on exactly the settings the service scopes per project
(settings-project-scoped-2026-11-07). Device-only pages carry neither. Runs after the build, on the final HTML, by section id and row label.
Idempotent: icons and bars it owns are stripped first, then placed from the table below."""
import re
from eng_settings_lib import scopebar, inh

INH_OPEN = '<span style="display:inline-flex;align-items:center;gap:10px"><span class="inh"'
BAR_NOTE = " The bar under the title says which project and which device these settings apply to."

# section -> [(label, icon kind, where)] ; where: row (settings row), grp (group heading), th (table header cell)
ICONS = {
    "s-threads": [("Name new threads automatically", "default", "row")],
    "s-x-threads-settle": [("Settle idle threads", "project", "row"), ("Settle on merge", "device", "row"),
                           ("Keep threads with open pull requests", "device", "row"), ("Let agents use the browser", "project", "row"),
                           ("Continue threads after an update", "default", "row")],
    "s-x-threads-titles": [("Title instructions", "project", "row"), ("Title model", "device", "row")],
    "s-worktrees": [("Start from origin", "device", "row"), ("Submodules", "default", "row"), ("Branch naming", "project", "row"),
                    ("Branch prefix", "project", "row"), ("Branch name instructions", "default", "row"), ("Automatic worktree cleanup", "project", "row")],
    "s-x-worktrees-new": [("Start from origin", "device", "row"), ("Submodules", "default", "row"), ("Branch naming", "project", "row"),
                          ("Branch prefix", "project", "row"), ("Branch name instructions", "default", "row")],
    "s-source": [],
    "s-x-source-more": [("Writing style", "default", "row"), ("Automatically pull", "project", "row")],
    "s-projects": [("Actions", "project", "grp")],
    "s-x-projects-general": [("Default model", "project", "grp"), ("Fallback model", "project", "row")],
    "s-x-projects-remove": [("Default model", "project", "grp"), ("Fallback model", "project", "row")],
    "s-x-projects-fallback": [("Fallback model", "project", "row")],
    "s-x-projects-fallback-other": [("Fallback model", "project", "row")],
    "s-providers": [("In use", "project", "th")],
    "s-diffs": [("Merge method", "project", "row")],
    "s-x-diffs-more": [("Remove agent credits on merge", "device", "row"), ("Review guides", "default", "row"),
                       ("Guide instructions", "project", "row"), ("Guide model", "default", "row")],
}
# pages that carry the scope bar (the original frame and its s-x- frames); everything else carries none
BAR = ["s-threads", "s-x-threads-settle", "s-x-threads-titles", "s-worktrees", "s-x-worktrees-new", "s-x-worktrees-cleanup", "s-x-worktrees-delete",
       "s-source", "s-x-source-more", "s-projects", "s-x-projects-general", "s-x-projects-remove", "s-x-projects-fallback", "s-x-projects-fallback-other", "s-providers", "s-diffs", "s-x-diffs-more"]
KEEP = {"s-x-inherit", "s-x-scope"}  # legend frames draw their own bars and icons


def _end(h, i, tag):
    """index just past the element that starts at h[i] (balanced on one tag name)."""
    depth, pos = 0, i
    for m in re.finditer(r"<(/?)%s\b[^>]*?(/?)>" % tag, h[i:]):
        if m.group(2) == "/":
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return i + m.end()
    raise ValueError("unbalanced " + tag)


def _strip(h):
    while True:
        i = h.find(INH_OPEN)
        if i < 0:
            break
        j = _end(h, i, "span")
        k = _end(h, i + len('<span style="display:inline-flex;align-items:center;gap:10px">'), "span")
        h = h[:i] + h[k:j - len("</span>")] + h[j:]
    while True:
        i = h.find('<div class="scopebar"')
        if i < 0:
            break
        h = h[:i] + h[_end(h, i, "div"):]
    return h


def _row(h, label, kind):
    m = re.search(r'<div class="srow"[^>]*><div class="lab2"><b>%s</b>' % re.escape(label), h)
    if not m:
        return None
    s = m.start()
    e = _end(h, s, "div")
    l2 = h.index('<div class="lab2">', s)
    l2e = _end(h, l2, "div")
    ctl = h[l2e:e - len("</div>")]
    new = ('<span style="display:inline-flex;align-items:center;gap:10px">' + inh(kind) + ctl + "</span>") if ctl else inh(kind)
    return h[:l2e] + new + h[e - len("</div>"):]


def _grp(h, label, kind):
    pat = re.compile(r'(<div class="grp"[^>]*>)%s(</div>)' % re.escape(label))
    if not pat.search(h):
        pat = re.compile(r'(<b[^>]*>)%s(</b>)' % re.escape(label))
        if not pat.search(h):
            return None
    return pat.sub(lambda m: m.group(1) + label + ' <span style="display:inline-flex;vertical-align:middle;margin-left:6px">' + inh(kind) + "</span>" + m.group(2), h, count=1)


def _th(h, label, kind):
    pat = re.compile(r">%s<" % re.escape(label))
    ms = list(pat.finditer(h))
    if not ms:
        return None
    m = ms[-1]
    return h[:m.start()] + ">" + label + ' <span style="display:inline-flex;vertical-align:middle;margin-left:4px">' + inh(kind) + "</span><" + h[m.end():]


def fix(e):
    done = {"bars": 0, "icons": 0}
    for sid in sorted(set(ICONS) | set(BAR)):
        if sid in KEEP:
            continue
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), e, re.S)
        if not m:
            raise SystemExit("fix_scope: no section " + sid)
        h = m.group(0)
        if sid in ICONS:
            h = _strip(h)
        elif sid in BAR:
            i = h.find('<div class="scopebar"')
            while i >= 0:
                h = h[:i] + h[_end(h, i, "div"):]
                i = h.find('<div class="scopebar"')
        if sid in BAR:
            h, n = re.subn(r'(<div class="pad"[^>]*>)', lambda x: x.group(1) + scopebar(), h, count=1)
            assert n == 1, sid
            done["bars"] += 1
            h = re.sub(r"(<section id=\"%s\"><h2>[^<]*</h2><p>)(.*?)(</p>)" % re.escape(sid),
                       lambda x: x.group(1) + (x.group(2) if "bar under the title" in x.group(2) else x.group(2) + BAR_NOTE) + x.group(3), h, count=1)
        for label, kind, where in ICONS.get(sid, []):
            h2 = {"row": _row, "grp": _grp, "th": _th}[where](h, label, kind)
            assert h2 is not None, (sid, label)
            h = h2
            done["icons"] += 1
        e = e[:m.start()] + h + e[m.end():]
    return e, done
