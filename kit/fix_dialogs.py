"""Engineer Designs: footerless dialogs and the Update everything disclosures, for Orbyn Engineering 2 (Phase 1 review, 2026-11-07).
1. A dialog with no footer actions shows a close X at the top right; dialogs with footer buttons stay as drawn. New frames:
   dialog-switch-branch, dialog-base-directory, dialog-sent-files. The rule is added to the 'toasts' note.
2. Update everything stays the only update action in its dialog. Each row that has an update gets a 'What's new' disclosure;
   new frames update-notes (the app's release notes open) and update-notes-library (the incoming library changes open).
Runs last, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

CSS = """
.tr .wn,.wn{display:flex;flex-direction:row;align-items:center;gap:2px;font-size:12px;color:var(--t3);margin-top:2px}
.wn .ic{width:12px;height:12px}
.wnb ul{margin:0;padding-left:18px;font-size:12.5px;color:var(--t3);display:flex;flex-direction:column;gap:4px}
.wnb b{font-weight:500;color:var(--t2);font-size:12px}
.dlg .dhdx{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
"""


def _ic(n, cls="ic sm", st=""):
    s = (' style="%s"' % st) if st else ""
    return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (cls, s, n)


def _sec(e, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), e, re.S)
    assert m, sid
    return m


def _p_append(e, sid, text):
    m = _sec(e, sid)
    s = m.group(0)
    if text in s:
        return e
    s2 = re.sub(r'(<h2>[^<]*</h2><p>)([^<]*)(</p>)', lambda k: k.group(1) + k.group(2) + " " + text + k.group(3), s, count=1)
    return e[:m.start()] + s2 + e[m.end():]


def _toc(e, after_id, new_id, title):
    if 'href="#%s"' % new_id in e:
        return e
    a = '<a href="#%s">' % after_id
    k = e.index(a)
    k = e.index("</a>", k) + 4
    return e[:k] + '<a href="#%s">%s</a>' % (new_id, title) + e[k:]


NOTES = {
    "Orbyn Engineering": ["Fixes login redirects after a restart.", "The sidebar remembers which projects are collapsed.", "Quieter tool-call rows while a turn runs."],
    "Claude Code": ["Faster start-up when a thread opens.", "Fixes a stalled turn after a dropped connection."],
    "Gemini CLI": ["Adds model selection for new threads.", "Fixes sign-in when the token has expired."],
}
LIB = [("a1b2c3d", "Tighten the review gate checklist"), ("e4f5a6b", "Add a reduced-motion check to motion-match"), ("c7d8e9f", "Fix a typo in the worktree skill")]


DISCLOSURE_ROWS = ("Orbyn Engineering", "Skills library")
CLI_NOTE = ("Agent CLI rows have no release notes: the update status carries versions only (data-gated). "
            "They would get the chevron if the service ever supplies notes.")


def _rows(dlg):
    return list(re.finditer(r'<div class="tr" style="grid-template-columns:minmax\(0,1fr\) 120px"><span><b style="font-weight:500">([^<]+)</b><br><span class="t3" style="font-size:12px">([^<]*)</span></span>.*?</span></div>', dlg, re.S))


def _with_disclosure(sec, open_name=None):
    """Add a 'What's new' disclosure to every dialog row that has an update (version text has an arrow)."""
    out, last = [], 0
    for m in _rows(sec):
        name, ver = m.group(1), m.group(2)
        row = m.group(0)
        if "→" not in ver or 'class="wn"' in row or name not in DISCLOSURE_ROWS:
            continue
        opened = (name == open_name)
        wn = '<br><span class="wn">%s What’s new</span>' % _ic("down" if opened else "right")
        row = row.replace(ver + "</span></span>", ver + "</span>" + wn + "</span>", 1)
        extra = ""
        if opened:
            if name == "Skills library":
                lis = "".join('<li><span class="mono">%s</span> %s</li>' % (h, t) for h, t in LIB)
                extra = ('<div class="tr wnb" style="grid-template-columns:minmax(0,1fr);border-top:0;min-height:0;padding:0 4px 10px">'
                         '<div style="display:flex;flex-direction:column;gap:6px"><b>3 new changes</b><ul>%s</ul></div></div>' % lis)
            else:
                lis = "".join("<li>%s</li>" % t for t in NOTES[name])
                extra = ('<div class="tr wnb" style="grid-template-columns:minmax(0,1fr);border-top:0;min-height:0;padding:0 4px 10px">'
                         '<div style="display:flex;flex-direction:column;gap:6px"><b>Release notes</b><ul>%s</ul></div></div>' % lis)
        out.append((m.start(), m.end(), row + extra))
    for a, b, r in reversed(out):
        sec = sec[:a] + r + sec[b:]
    return sec


def _clone_update(e, new_id, h2, p, dlg_html, keep_pill=False):
    base = _sec(e, "update").group(0)
    s = base.replace('<section id="update">', '<section id="%s">' % new_id, 1)
    s = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', lambda k: "<h2>%s</h2><p>%s</p>" % (h2, p), s, count=1)
    if not keep_pill:
        s = re.sub(r'<div style="[^"]*z-index:3"><span class="pillx"(?:(?!</div>).)*</div>', "", s, count=1, flags=re.S)
    i = s.index('<div class="scrim">')
    return s[:i] + '<div class="scrim">' + dlg_html + "</div></div></div></section>"


def _x():
    return '<span class="icb" role="button" aria-label="Close" title="Close">%s</span>' % _ic("x")


def _hdr(title):
    return '<div class="dhdx"><h4>%s</h4>%s</div>' % (title, _x())


def _dialogs():
    branch = ("fix/login", "main", "feat/settings-icons", "release/0.43")
    meta = {"fix/login": "Current", "main": "", "feat/settings-icons": "2 ahead", "release/0.43": "Remote only"}
    rows = ""
    for b in branch:
        cur = b == "fix/login"
        rows += ('<div class="tr" style="grid-template-columns:20px minmax(0,1fr) auto"><span>%s</span><span class="mono">%s</span><span class="t3" style="font-size:12px">%s</span></div>'
                 % (_ic("check2", "ic sm", "color:var(--t1)") if cur else "", b, meta[b]))
    switch = ('<div class="dlg" role="dialog" aria-label="Switch branch" style="width:420px">' + _hdr("Switch branch")
              + '<div class="field"><span style="display:flex;align-items:center;gap:8px;width:100%%">%s<span class="ph" style="padding:0">Find a branch</span></span></div>' % _ic("search")
              + '<div class="tbl">' + rows + '</div><p style="font-size:12.5px">Choosing a branch switches to it.</p></div>')
    folders = ("orbyn-engineering", "orbyn-planner", "orbyn-engine", "orbyn-references")
    frows = "".join('<div class="tr" style="grid-template-columns:20px minmax(0,1fr) auto"><span>%s</span><span>%s</span><span class="ghost sm">Use</span></div>' % (_ic("folder"), f) for f in folders)
    base = ('<div class="dlg" role="dialog" aria-label="Base directory" style="width:460px">' + _hdr("Base directory")
            + '<p>New projects are created in this folder. Use applies a folder at once.</p>'
            + '<div class="field"><span class="v mono" style="color:var(--t1)">~ / Documents / Github</span></div>'
            + '<div class="tbl">' + frows + '</div></div>')
    files = (("screenshot.png", "184 kB"), ("notes.md", "2 kB"), ("error.log", "12 kB"))
    srows = "".join('<div class="tr" style="grid-template-columns:20px minmax(0,1fr) auto auto"><span>%s</span><span class="mono">%s</span><span class="t3" style="font-size:12px">%s</span><span class="ghost sm">Open</span></div>'
                    % (_ic("clip"), n, z) for n, z in files)
    sent = ('<div class="dlg" role="dialog" aria-label="Sent files" style="width:460px">' + _hdr("Sent files")
            + '<p>Files and images attached to this thread.</p><div class="tbl">' + srows + '</div></div>')
    return switch, base, sent


RULE = ("A dialog with no footer actions shows a close X at the top right; a dialog with footer buttons has no X and closes with its Cancel or Escape. "
        "A footerless dialog also closes on Escape and on a tap on the backdrop; a destructive confirm never closes on a backdrop tap. "
        "The X is the page’s icon button with the tooltip “Close”, and focus returns to the control that opened the dialog. "
        "The rule covers item details, workflow controls, sent files, linked pull requests and Switch branch. The Base directory picker has footer buttons, so it has no X.")
UPD = ("Update everything is the only update action in this dialog; updating one item at a time stays in Providers (agent CLIs) and Projects (the Skills library). "
       "The app row has a “What’s new” disclosure that opens its release notes, and the Skills library row lists the incoming changes; agent CLI rows and rows that are up to date have none.")


def fix(e):
    info = {}
    if ".wnb ul{" not in e:
        j = e.rfind("</style>")
        e = e[:j] + CSS + e[j:]
    # 2. Update everything: disclosures on the collapsed rows -------------------------------------
    for sid in ("update", "update-current"):
        m = _sec(e, sid)
        s = _with_disclosure(m.group(0))
        e = e[:m.start()] + s + e[m.end():]
        e = _p_append(e, sid, UPD)
    if 'id="update-notes"' not in e:
        base = _sec(e, "update").group(0)
        d = base[base.index('<div class="dlg"'):base.rindex("</div></div></div></section>")]
        dlg_a = _with_disclosure(_strip_wn(d), "Orbyn Engineering")
        dlg_b = _with_disclosure(_strip_wn(d), "Skills library")
        a = _clone_update(e, "update-notes", "Updates, one row open",
                          "Opening “What’s new” on a row shows its release notes inline; the dialog grows and the other rows stay collapsed.", dlg_a, keep_pill=True)
        b = _clone_update(e, "update-notes-library", "Updates, Skills library open",
                          "For the Skills library the disclosure lists the incoming changes: the count, then one line per change with its short id.", dlg_b, keep_pill=True)
        e = _after(e, "update-current", a + b)
        e = _toc(e, "update-current", "update-notes", "Updates, one row open")
        e = _toc(e, "update-notes", "update-notes-library", "Updates, Skills library open")
    # 1. footerless dialogs -----------------------------------------------------------------------
    if 'id="dialog-switch-branch"' not in e:
        sw, bs, sn = _dialogs()
        frames = ""
        for sid, h2, p, d in (
                ("dialog-switch-branch", "Dialog without a footer: Switch branch", "Choosing a branch row switches to it and closes the dialog. There is no footer, so the dialog has a close X. " + RULE, sw),
                ("dialog-base-directory", "Dialog without a footer: Base directory", "Use on a folder applies it at once and closes the dialog, so the dialog needs no footer and has a close X. " + RULE, bs),
                ("dialog-sent-files", "Dialog without a footer: Sent files", "Open opens a file; nothing needs confirming, so the dialog has only a close X. " + RULE, sn)):
            frames += _clone_update(e, sid, h2, p, d)
        e = _after(e, "toasts", frames)
        e = _toc(e, "toasts", "dialog-switch-branch", "Dialog without a footer: Switch branch")
        e = _toc(e, "dialog-switch-branch", "dialog-base-directory", "Dialog without a footer: Base directory")
        e = _toc(e, "dialog-base-directory", "dialog-sent-files", "Dialog without a footer: Sent files")

    e = e.replace('Each row that has an update has a “What’s new” disclosure that opens its release notes; the Skills library lists the incoming changes. Rows that are up to date have none.', 'The app row has a “What’s new” disclosure that opens its release notes, and the Skills library row lists the incoming changes; agent CLI rows and rows that are up to date have none.')
    # 3. agent CLI rows have no release notes ------------------------------------------------------
    for sid in ("update", "update-current", "update-notes", "update-notes-library"):
        m = _sec(e, sid)
        if not m:
            continue
        sec = m.group(0)
        sec = re.sub(r'(<b style="font-weight:500">([^<]+)</b><br><span class="t3" style="font-size:12px">[^<]*</span>)<br><span class="wn">.*?</span>',
                     lambda k: k.group(0) if k.group(2) in DISCLOSURE_ROWS else k.group(1), sec, flags=re.S)
        e = e[:m.start()] + sec + e[m.end():]
        if CLI_NOTE not in e:
            e = _p_append(e, sid, CLI_NOTE)
        else:
            m2 = _sec(e, sid)
            if CLI_NOTE not in m2.group(0):
                e = _p_append(e, sid, CLI_NOTE)
    e = _p_append(e, "new-thread", "The side panel is closed on a draft; there is no launcher.")
    cnt = e.count("<section id=")
    e = re.sub(r"\b\d+ screens, each drawn", "%d screens, each drawn" % cnt, e)
    e = _p_append(e, "toasts", "Dialogs without footer actions show a close X (see dialog-switch-branch and dialog-sent-files); dialogs with footer buttons stay as drawn.")
    return e, info


def _strip_wn(d):
    return re.sub(r'<br><span class="wn">.*?</span>', "", d, flags=re.S)


def _after(e, sid, html):
    m = _sec(e, sid)
    return e[:m.end()] + html + e[m.end():]
