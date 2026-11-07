"""Engineer Designs: Base directory picker (with a footer), Switch branch create row, Sent files Planned.
Orbyn Engineering 2, 2026-11-08.
1. dialog-base-directory has actions, so it follows the footer rule (no X): Cancel and Use this folder. The path field is editable,
   an Up button sits left of it, a folder row opens that folder (chevron, no per-row Use). New frames dialog-base-directory-empty
   and dialog-base-directory-error. Base directory leaves the footerless-dialog list in the notes.
2. dialog-switch-branch keeps a 'Create branch' row when the typed text matches no branch (new frame dialog-switch-branch-create);
   the '2 ahead' count is data-gated (note).
3. dialog-sent-files is Planned (label in its title, note); it keeps the close X.
Runs after fix_dialogs, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

from fix_dialogs import _after, _clone_update, _ic, _p_append, _sec, _toc, _x

PLANNED = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
FOCUS = "outline:2px solid var(--t1);outline-offset:2px"

OLD_RULE_TAIL = "The rule covers item details, workflow controls, sent files, linked pull requests, Switch branch and the Base directory picker."
NEW_RULE_TAIL = "The rule covers item details, workflow controls, sent files, linked pull requests and Switch branch. The Base directory picker has footer buttons, so it has no X."


def _row(icon, label, chevron=True):
    return ('<div class="tr" style="grid-template-columns:20px minmax(0,1fr) auto"><span>%s</span><span>%s</span><span>%s</span></div>'
            % (_ic(icon), label, _ic("right", "ic sm", "color:var(--t3)") if chevron else ""))


def _base_dialog(body, use_disabled=False, path="~/Documents/Github"):
    use = '<span class="btn%s"%s>Use this folder</span>' % (" dis" if use_disabled else "", ' aria-disabled="true"' if use_disabled else "")
    return ('<div class="dlg" role="dialog" aria-label="Base directory" style="width:460px"><h4>Base directory</h4>'
            '<p>New projects are created in this folder. Open a folder to look inside it, then use the folder that is shown.</p>'
            '<div style="display:flex;gap:8px;align-items:center">'
            '<span class="icb" role="button" aria-label="Up one level" title="Up one level">%s</span>'
            '<div class="field" style="flex:1"><span class="v mono" style="color:var(--t1)">%s</span></div></div>'
            '%s<div class="acts"><span class="ghost" style="%s">Cancel</span>%s</div></div>'
            % (_ic("up"), path, body, FOCUS, use))


def _base_dialogs():
    folders = ("orbyn-engineering", "orbyn-planner", "orbyn-engine", "orbyn-references")
    rows = "".join(_row("folder", f) for f in folders)
    main = _base_dialog('<div class="tbl">%s</div>' % rows)
    empty = _base_dialog('<div class="tbl"><div class="tr" style="grid-template-columns:minmax(0,1fr)"><span class="t3">No folders here.</span></div></div>')
    err = _base_dialog('<div class="tbl"><div class="tr" style="grid-template-columns:20px minmax(0,1fr) auto"><span>%s</span>'
                       '<span>Couldn’t read this folder.</span><span class="ghost sm">Try again</span></div></div>' % _ic("alert", "ic sm", "color:var(--red)"),
                       use_disabled=True)
    return main, empty, err


def _switch_create():
    field = ('<div class="field"><span style="display:flex;align-items:center;gap:8px;width:100%%">%s'
             '<span class="v mono" style="color:var(--t1);padding:0">fix/login-2</span></span></div>' % _ic("search"))
    create = ('<div class="tr" style="grid-template-columns:20px minmax(0,1fr) auto;background:var(--raise);border-radius:8px">'
              '<span>%s</span><span>Create branch “fix/login-2”</span><span class="t3" style="font-size:12px">Enter</span></div>' % _ic("plus"))
    return ('<div class="dlg" role="dialog" aria-label="Switch branch" style="width:420px"><div class="dhdx"><h4>Switch branch</h4>%s</div>%s'
            '<div class="tbl">%s</div><p style="font-size:12.5px">No branch matches. Enter creates it from the current branch and switches to it.</p></div>'
            % (_x(), field, create))


def _replace_section(e, sid, new_html):
    m = _sec(e, sid)
    return e[:m.start()] + new_html + e[m.end():]


def _retitle_toc(e, sid, title):
    return re.sub(r'(<a href="#%s">)[^<]*(</a>)' % re.escape(sid), lambda k: k.group(1) + title + k.group(2), e, count=1)


def fix(e):
    # 1. Base directory has actions: footer, Up, open-a-folder rows ------------------------------
    if 'id="dialog-base-directory-empty"' not in e:
        main, empty, err = _base_dialogs()
        p_main = ("The picker has actions, so it follows the footer rule: Cancel (focused when it opens) and Use this folder, and no close X. "
                  "The path field is editable (typing a path jumps there); Up one level sits left of it; a folder row opens that folder (the chevron says so) "
                  "and Use this folder picks the folder that is shown.")
        e = _replace_section(e, "dialog-base-directory",
                             _clone_update(e, "dialog-base-directory", "Dialog with a footer: Base directory", p_main, main))
        e = _after(e, "dialog-base-directory", _clone_update(e, "dialog-base-directory-empty", "Base directory: empty folder",
                   "A folder with no sub-folders says so; Use this folder stays enabled, so the folder shown can still be picked.", empty)
                   + _clone_update(e, "dialog-base-directory-error", "Base directory: couldn’t read the folder",
                   "When the folder can’t be read the row says so with Try again, and Use this folder is disabled until a folder reads.", err))
        e = _retitle_toc(e, "dialog-base-directory", "Dialog with a footer: Base directory")
        e = _toc(e, "dialog-base-directory", "dialog-base-directory-empty", "Base directory: empty folder")
        e = _toc(e, "dialog-base-directory-empty", "dialog-base-directory-error", "Base directory: couldn’t read the folder")
    # the footerless list no longer names the Base directory picker
    e = e.replace(OLD_RULE_TAIL, NEW_RULE_TAIL)
    e = e.replace("(see dialog-switch-branch, dialog-base-directory and dialog-sent-files)", "(see dialog-switch-branch and dialog-sent-files)")
    # 2. Switch branch: Create row, data-gated count ------------------------------------------------
    if 'id="dialog-switch-branch-create"' not in e:
        e = _after(e, "dialog-switch-branch", _clone_update(
            e, "dialog-switch-branch-create", "Switch branch: create a branch",
            "When the typed text matches no branch, the list ends in a Create row with a plus icon; Enter creates the branch from the current branch and switches to it. The dialog stays footerless, so it keeps the close X.",
            _switch_create()))
        e = _toc(e, "dialog-switch-branch", "dialog-switch-branch-create", "Switch branch: create a branch")
    e = _p_append(e, "dialog-switch-branch", "The “2 ahead” count on a branch row is hidden until the service reports it (data-gated).")
    # 3. Sent files is Planned -----------------------------------------------------------------------
    m = _sec(e, "dialog-sent-files")
    s = m.group(0)
    if "Planned: all files and images sent in a thread" not in s:
        s = s.replace("<h2>Dialog without a footer: Sent files</h2><p>",
                      "<h2>Dialog without a footer: Sent files%s</h2><p>Planned: all files and images sent in a thread, opened from the thread’s menu (Sent files). "
                      "Today a sent attachment opens in the image dialog. " % PLANNED, 1)
        e = e[:m.start()] + s + e[m.end():]
    # 4. Raw path text and typed-path rule; Create-row rule with partial matches ---------------------
    for sid in ("dialog-base-directory", "dialog-base-directory-empty", "dialog-base-directory-error"):
        m = _sec(e, sid)
        e = e[:m.start()] + m.group(0).replace("~ / Documents / Github", "~/Documents/Github") + e[m.end():]
    e = _p_append(e, "dialog-base-directory",
                  "The picker jumps to a typed path on Enter or when the field loses focus, never on each keystroke (a partial path would otherwise show “Couldn’t read this folder.”).")
    CREATE_RULE = ("The Create row shows whenever no branch has exactly the typed name, even when other branches partly match (for example “fix” when “fix/login” exists). "
                   "Enter creates only when nothing matches at all; otherwise Enter picks the highlighted match and the Create row is reached with the arrow keys or a click.")
    e = _p_append(e, "dialog-switch-branch", CREATE_RULE)
    e = _p_append(e, "dialog-switch-branch-create", CREATE_RULE)
    cnt = e.count("<section id=")
    e = re.sub(r"\b\d+ screens, each drawn", "%d screens, each drawn" % cnt, e)
    return e
