"""Engineer Designs: pull request pages, part 2 (detail edits and new frames). Called from fix_prpages.fix."""
import re

from fix_dialogs import _ic, _p_append, _sec
from fix_gaps import _clone
from fix_term import _swap, PLANNED, _toc
import fix_prpages as P

DETAIL_IDS = ["pr-detail-offline", "pr-detail-filtered", "pr-detail-running", "pr-detail-failed", "pr-detail-review", "pr-detail-changes",
              "pr-detail-approved", "pr-detail-conflict", "pr-detail-merged", "pr-detail-closed", "pr-detail-draft", "pr-detail-conversation",
              "pr-detail-files", "pr-detail-checks", "pr-detail-merge-menu"]

NOT_FIRST_BETA = "Not in the first beta"


def _common(s):
    s = re.sub(r'<b class="t3">(?:\d+m )?\d+s</b>', '<b class="t3">Passed</b>', s)
    s = s.replace("failed · 2m 4s", "Failed")
    s = s.replace("Approved by @sam. Checks passed", "1 approval. Checks passed")
    s = s.replace("<b>Approved by @sam</b>", "<b>1 approval</b>")
    s = s.replace("No conflicts · 1 approval", "1 approval · No conflicts")
    s = s.replace("Merge unlocks when checks pass.", "Checks are still running.")
    return s


def _plan_after(s, label_tail):
    """Add the Planned chip right after an action: label_tail is the text just before </span> (e.g. 'Fix in a thread')."""
    pat = label_tail + "</span>"
    if pat + PLANNED in s or pat not in s:
        return s
    return s.replace(pat, pat + PLANNED)


def _failed(s):
    s = s.replace(' after 2m 4s: <span class="code">login ignores unsafe next values</span>', "")
    s = _plan_after(s, "View log")
    s = _plan_after(s, "Fix in a thread")
    return s


def _review(s):
    return s.replace("<span>@riley asked for it 4m ago</span>", "")


def _merged(s):
    s = s.replace('Merged into main 2 min ago by you · squash · <span class="mono">a91c4e2</span>', "Merged into main.")
    return _plan_after(s, "Archive thread")


def _conflict(s):
    s = s.replace("<span>1 file · auth/redirect.ts</span>", "<span>Has conflicts</span>")
    s = s.replace("<b>1 file</b>", "<b>Has conflicts</b>")
    s = _plan_after(s, "Resolve in a thread")
    s = _plan_after(s, "Open the file")
    return s


def _changes(s):
    s = _plan_after(s, "Fix in a thread")
    return _plan_after(s, "Send to a new thread")


def _files(s):
    pat = '<span class="segx"><span class="on">Unified</span><span class="">Split</span></span>'
    if pat in s and pat + PLANNED not in s:
        s = s.replace(pat, pat + PLANNED)
    return s


def _checks(s):
    s = _plan_after(s, "Re-run")
    s = _plan_after(s, "Fix in a thread")
    if "Log pane" not in s:
        s = s.replace('<div class="plog">', '<div style="display:flex;align-items:center;gap:8px;margin-bottom:6px">' + PLANNED +
                      '<span class="t3" style="font-size:12px">Log pane: ' + NOT_FIRST_BETA.lower() + '</span></div><div class="plog">', 1)
    return s


def _merge_menu(s):
    off = '<span class="tgl" role="switch" aria-checked="false" style="margin-left:auto"></span>'
    s = s.replace('Merge when checks pass</div>', 'Merge when checks pass' + off + '</div>', 1)
    s = s.replace('Delete branch after merge</div>', 'Delete branch after merge' + off + '</div>', 1)
    return s


def _detail_edit(e):
    for sid in DETAIL_IDS:
        e = _swap(e, sid, _common)
    e = _swap(e, "pr-detail-failed", _failed)
    e = _swap(e, "pr-detail-review", _review)
    e = _swap(e, "pr-detail-merged", _merged)
    e = _swap(e, "pr-detail-conflict", _conflict)
    e = _swap(e, "pr-detail-changes", _changes)
    e = _swap(e, "pr-detail-conversation", lambda s: _plan_after(s, "Send to a new thread"))
    e = _swap(e, "pr-detail-files", _files)
    e = _swap(e, "pr-detail-checks", _checks)
    e = _swap(e, "pr-detail-merge-menu", _merge_menu)
    notes = {
        "pr-detail-failed": "The service sends no check durations and no error text, so the banner names only the check. View log and Fix in a thread are Planned (" + NOT_FIRST_BETA.lower() + ").",
        "pr-detail-review": "The banner says the review is requested; who asked and when are not sent, so neither is shown.",
        "pr-detail-changes": "Fix in a thread and Send to a new thread are Planned (" + NOT_FIRST_BETA.lower() + ").",
        "pr-detail-conflict": "The service says only that the pull request has conflicts, not which file. Resolve in a thread and Open the file are Planned (" + NOT_FIRST_BETA.lower() + ").",
        "pr-detail-merged": "The merged time, author and sha are not sent, so the banner just says Merged. Archive thread is Planned (" + NOT_FIRST_BETA.lower() + ").",
        "pr-detail-approved": "The approval count replaces names. “1 approval · No conflicts” shows only when both are known (data-gated).",
        "pr-detail-conversation": "Send to a new thread is Planned (" + NOT_FIRST_BETA.lower() + ").",
        "pr-detail-files": "The Unified / Split switch is Planned (" + NOT_FIRST_BETA.lower() + "); the diff is unified for now.",
        "pr-detail-checks": "The check log pane, Re-run and Fix in a thread are Planned (" + NOT_FIRST_BETA.lower() + "). Check rows show Passed, Failed, Running or Queued, with no durations.",
        "pr-detail-running": "Merge is off while checks run, with the tooltip “Checks are still running.” It stays enabled only when Merge when checks pass is on.",
        "pr-detail-merge-menu": "Defaults: Delete branch after merge is off (remembered per project) and Merge when checks pass is off. Merge stays enabled while checks run only when Merge when checks pass is on; otherwise it is disabled with the tooltip “Checks are still running.”",
        "pr-detail-error": "The title is the cached one. With nothing cached see the next frame.",
    }
    for sid, t in notes.items():
        e = _p_append(e, sid, t)
    return e


# ---------- new frames ----------
def _cells_row(title, meta, state, amber, ck, rv_html, your_html, cm_html, up, muted=False, lead=None, rstyle="", extra=""):
    t = P._title_cell(title, meta, state, amber, muted)
    cells = [lead or P._pr_ic(muted), t, '<span class="tcell">%s</span>' % P._checks(ck[0], ck[1]), rv_html, your_html, cm_html,
             '<span><span class="t3">%s</span></span>' % up]
    return '<div class="tr" style="grid-template-columns:%s;%s">%s%s</div>' % (P.NEW_GRID, rstyle, "".join(cells), extra)


def _tip(text, pos="left:0;top:30px"):
    return '<div class="tip" role="tooltip" style="%s">%s</div>' % (pos, text)


def _with_table(base_sec, new_id, h2, p, rows_html, narrow=False, before_tbl=""):
    s = base_sec
    s = s.replace('<section id="%s">' % re.search(r'<section id="([^"]+)">', s).group(1), '<section id="%s">' % new_id, 1)
    s = re.sub(r"<h2>[^<]*</h2><p>[^<]*</p>", lambda k: "<h2>%s</h2><p>%s</p>" % (h2, p), s, count=1)
    a = s.find('<div class="tbl">')
    from fix_gaps import _match_end
    b = _match_end(s, a)
    return s[:a] + before_tbl + '<div class="tbl">' + P._header(narrow) + rows_html + "</div>" + s[b:]


def _cbx(on=False):
    if on:
        return '<span><span class="cbx on">%s</span></span>' % _ic("check2")
    return '<span><span class="cbx"></span></span>'


def _new_list_frames(e):
    # ---- tooltips on missing data ----
    base = _sec(e, "pr-list-review").group(0)
    dash = '<span class="t3">—</span>'
    rows = (
        _cells_row("Footer links", "!57 · fix/footer · orbyn-engine · GitLab", None, False, ("pass", ""),
                   '<span class="tcell">%s%s</span>' % (dash, _tip("GitLab doesn’t provide reviewers here.", "left:0;top:30px")),
                   '<span>%s</span>' % dash, '<span class="tcell">%s</span>' % P._cm(4), "3d")
        + _cells_row("Calendar feed token", "#3 · feat/calendar · orbyn-planner", None, False, ("pass", ""),
                     '<span class="tcell">%s</span>' % P._revs(None),
                     '<span class="tcell">%s%s</span>' % (dash, _tip("GitHub doesn’t provide review state here.", "left:0;top:30px")),
                     '<span class="tcell">%s</span>' % P._cm(2), "1d")
        + _cells_row("Docs for the login flow", "#140 · docs/login-flow · orbyn-engineering", None, False, ("pass", ""),
                     '<span class="tcell">%s</span>' % P._revs(None), '<span>%s</span>' % dash,
                     '<span class="tcell">%s%s</span>' % (dash, _tip("GitLab doesn’t provide comment counts here.", "right:-4px;top:30px")), "3d")
    )
    sec = _with_table(base, "pr-row-tooltips", "Rows: missing-data tooltips",
                      "When the forge does not provide a value, the cell shows a dash and a tooltip says why, always as “&lt;Forge&gt; doesn’t provide &lt;thing&gt; here.” Shown open on one cell each: Reviewers, Your review and Comments.", rows)
    e = _after_sec(e, "pr-row-variants", sec)

    # ---- row actions on hover ----
    ready = ('<span style="position:absolute;right:62px;top:5px;display:flex;gap:6px;background:var(--main);padding-left:10px">'
             '<span class="btn sm">Merge</span><span class="ghost sm">Close</span></span>')
    rows = (
        _cells_row("Return to the page people came from", "#142 · fix/login · orbyn-engineering · riley", "Ready to merge", False, ("pass", ""),
                   '<span class="tcell">%s</span>' % P._revs("approved"), '<span class="t3">—</span>', '<span class="tcell">%s</span>' % P._cm(3), "4m",
                   lead=_cbx(False), rstyle="position:relative;background:var(--raise)", extra=ready)
        + _cells_row("Project icon picker", "#139 · feat/icon-picker · orbyn-engineering", None, False, ("fail", "Failing · e2e (macOS)"),
                     '<span class="tcell">%s</span>' % P._revs("changes"), '<span class="t3">—</span>', '<span class="tcell">%s</span>' % P._cm(12), "2h",
                     lead=_cbx(True))
        + _cells_row("Calendar feed token", "#3 · feat/calendar · orbyn-planner", None, False, ("pass", ""),
                     '<span class="tcell">%s</span>' % P._revs("approved"), '<span class="t3">—</span>', '<span class="tcell">%s</span>' % P._cm(1), "1d",
                     lead=_cbx(True))
        + _cells_row("Rename workspace", "#131 · chore/rename · orbyn-engineering", "Closed", False, ("none", ""),
                     '<span class="tcell">%s</span>' % P._revs("none"), '<span class="t3">—</span>', '<span class="tcell">%s</span>' % P._cm(0), "6d", muted=True)
    )
    bulk = ('<div style="display:flex;align-items:center;gap:8px;padding:8px 4px"><b style="font-weight:500">2 selected</b>'
            '<span class="ghost sm">Close</span><span class="ghost sm">Clear</span></div>')
    sec = _with_table(_sec(e, "pr-row-tooltips").group(0), "pr-row-actions-hover", "Rows: select and hover actions",
                      "On hover or keyboard focus the PR icon becomes a checkbox, and the row’s actions appear at its end: Merge only on a Ready to merge row (it opens the same merge dialog as the detail page), Close on an open row, Reopen on a closed row. Selected rows add a small bar with Close and Clear.", rows, before_tbl=bulk)
    e = _after_sec(e, "pr-row-tooltips", sec)

    # ---- narrow ----
    base = _sec(e, "pr-tb-narrow").group(0)
    rows = (
        P._row("Return to the page people came from", "#142 · fix/login", "Ready to merge", False, ("pass", ""), "approved", "", narrow=True)
        + P._row("Project icon picker", "#139 · feat/icon-picker", None, False, ("fail", "Failing · e2e (macOS)"), "changes", "Review requested", narrow=True)
        + P._row("Usage cost filters", "#138 · feat/usage-filters", None, False, ("run", "Running · 2 of 4"), None, "", narrow=True)
        + P._row("Rename workspace", "#131 · chore/rename", "Closed", False, ("none", ""), "none", "", muted=True, narrow=True)
    )
    sec = _with_table(base, "pr-list-narrow-900", "List: narrow window (900 px)",
                      "Below about 1000 px the columns drop in this order: Updated, then Comments, then Reviewers, and Checks becomes an icon. The title and its state label always stay. Below 720 px the list becomes the phone cards (Phase 3). Shown at 900 px: Updated and Comments are gone, Reviewers stays, Checks is an icon.", rows, narrow=True)
    e = _after_sec(e, "pr-row-actions-hover", sec)
    for new, after, title in (("pr-row-tooltips", "pr-row-variants", "Rows: missing-data tooltips"),
                              ("pr-row-actions-hover", "pr-row-tooltips", "Rows: select and hover actions"),
                              ("pr-list-narrow-900", "pr-row-actions-hover", "List: narrow window (900 px)")):
        e = _toc(e, after, new, title)
    return e


def _after_sec(e, sid, html):
    m = _sec(e, sid)
    return e[: m.end()] + html + e[m.end():]


def _new_detail_frames(e):
    approved = _sec(e, "pr-detail-approved").group(0)

    # ---- the more menu ----
    menu = ('<div class="menu" style="right:40px;top:92px;width:236px">'
            '<div class="mi">%s Edit title</div><div class="mi">%s Work on this</div><div class="mi">%s Open on GitHub</div>'
            '<div class="msep"></div><div class="mi" style="color:var(--red)">%s Close pull request</div></div>'
            % (_ic("edit"), _ic("chat"), _ic("link"), _ic("x")))
    s = _clone(e, "pr-detail-approved", "pr-detail-menu", "Detail: more actions menu",
               "The ··· menu holds the rare actions: Edit title, Work on this (starts a thread on the branch), Open on the forge (GitHub here) and Close pull request in red, which asks to confirm.")
    s = s.replace("</main>", menu + "</main>", 1)
    e = _after_sec(e, "pr-detail-merge-menu", s)

    # ---- merge dialog ----
    dlg = ('<div class="scrim"><div class="dlg" style="width:470px"><h4>Merge pull request</h4>'
           '<p>Squash and merge #142 into main.</p>'
           '<span class="t3" style="font-size:12px">Commit message</span>'
           '<div class="field" style="height:34px;border-radius:9px"><span>Return to the page people came from (#142)</span></div>'
           '<div style="display:flex;align-items:center;gap:10px"><span style="flex:1">Remove agent credits<br><span class="t3" style="font-size:12px">Strips agent credit lines from the commit message.</span></span>'
           '<span class="tgl" role="switch" aria-checked="false" aria-label="Remove agent credits"></span></div>'
           '<div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="btn">Merge</span></div></div></div>')
    s = _clone(e, "pr-detail-approved", "pr-detail-merge-dialog", "Detail: merge dialog",
               "Merge asks only for the commit message and the Remove agent credits switch (its default comes from Settings › Diffs & pull requests). Cancel has focus when it opens. The same dialog opens from the list row’s Merge.")
    s = s.replace("</main>", dlg + "</main>", 1)
    e = _after_sec(e, "pr-detail-menu", s)

    # ---- cards ----
    s = _clone(e, "pr-detail-approved", "pr-detail-cards", "Detail: description, base branch, reviewers and labels",
               "The pencil in the Summary card edits the description. The base branch is a select in the Branch row. Reviewers and Labels sit under the merge row; the plus in each card adds one. Checks collapse to one line here to make room.")
    s = s.replace('<div class="card"><b style="font-weight:500">Summary</b>',
                  '<div class="card"><div style="display:flex;align-items:center"><b style="font-weight:500">Summary</b>'
                  '<span class="icb" role="button" aria-label="Edit description" style="margin-left:auto">%s</span></div>' % _ic("edit"), 1)
    s = s.replace('<b><span class="mono">fix/login → main</span></b>',
                  '<b style="display:inline-flex;align-items:center;gap:6px"><span class="mono">fix/login →</span>'
                  '<span class="sel" style="height:24px" aria-label="Base branch">main%s</span></b>' % _ic("down"), 1)
    a = s.find('<div class="card" style="gap:2px"><div class="kv"><span>Checks</span>')
    if a >= 0:
        from fix_gaps import _match_end
        b = _match_end(s, a)
        s = s[:a] + '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b>Passed</b></div></div>' + s[b:]
    cards = ('<div class="card" style="gap:6px;margin-top:10px"><div class="kv"><b style="font-weight:500;color:var(--t1)">Reviewers</b>'
             '<span class="icb" role="button" aria-label="Request a review">%s</span></div>'
             '<div class="kv"><span style="display:inline-flex;gap:8px;align-items:center"><span class="av2" style="background:#3b82f6">RC</span>riley</span><b class="t3">Approved</b></div>'
             '<div class="kv"><span style="display:inline-flex;gap:8px;align-items:center"><span class="av2" style="background:#16a34a">SR</span>sam</span><b class="t3">Requested</b></div></div>'
             '<div class="card" style="gap:8px;margin-top:10px"><div class="kv"><b style="font-weight:500;color:var(--t1)">Labels</b>'
             '<span class="icb" role="button" aria-label="Add a label">%s</span></div>'
             '<div style="display:flex;gap:6px"><span class="pillx">bug</span><span class="pillx">auth</span></div></div>' % (_ic("plus"), _ic("plus")))
    k = s.find("1 approval · No conflicts</span>")
    k = s.find("</span>", k) + len("</span>")
    s = s[:k] + cards + s[k:]
    e = _after_sec(e, "pr-detail-merge-dialog", s)

    # ---- error with nothing cached ----
    s = _clone(e, "pr-detail-error", "pr-detail-error-uncached", "Detail: couldn’t load, nothing cached",
               "With no cached title the header shows Pull request #N, and the page says only that the details did not load. Try again is the action.")
    s = s.replace("<h3>Return to the page people came from</h3>", "<h3>Pull request #142</h3>", 1)
    s = s.replace('<span class="sub">#142 · orbyn-engineering</span>', '<span class="sub">orbyn-engineering</span>', 1)
    s = re.sub(r'<b style="font-weight:500;font-size:15px;color:var\(--t1\)">Can’t reach GitHub</b><span class="t3" style="max-width:460px">.*?</span>',
               '<span class="t3" style="max-width:460px">Couldn’t load details.</span>', s, count=1, flags=re.S)
    s = re.sub(r'<span class="btn">%s</span>' % r'<svg[^>]*><use href="#i-refresh"/></svg>Retry', '<span class="btn">%s Try again</span>' % _ic("refresh"), s, count=1)
    s = re.sub(r'<span class="ghost"><svg[^>]*><use href="#i-copy"/></svg>Copy details</span>', "", s, count=1)
    e = _after_sec(e, "pr-detail-error", s)

    for new, after, title in (("pr-detail-menu", "pr-detail-merge-menu", "Detail: more actions menu"),
                              ("pr-detail-merge-dialog", "pr-detail-menu", "Detail: merge dialog"),
                              ("pr-detail-cards", "pr-detail-merge-dialog", "Detail: description, base branch, reviewers and labels"),
                              ("pr-detail-error-uncached", "pr-detail-error", "Detail: couldn’t load, nothing cached")):
        e = _toc(e, after, new, title)
    return e


def fix(e):
    e = _detail_edit(e)
    e = _new_list_frames(e)
    e = _new_detail_frames(e)
    return e
