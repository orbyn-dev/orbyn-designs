"""Engineer Designs: pull request pages (Orbyn Engineering 2, Phase 2b, 2026-11-08).
Fifteen decisions, applied to the final HTML after fix_term. Idempotent: every step checks its own marker first.
1  List rows: no Review column; PR icon + one state label after the title (Draft, Merged, Closed, Conflicts, Ready to merge).
2  Passing is muted. 3  Counts at first paint, the bar only when the list carries none. 4  '<Forge> doesn’t provide <thing> here.'
5  Reviewer names are logins and @slugs. 6  Review requested from: after Review; chips; Teams hidden (data-gated).
7  Row checkbox + hover actions. 8  Narrow widths. 9  Empty list text. 10  Sign in / Not now. 11  New skeleton header.
12 Detail data the service does not send is dropped; the rest is marked Planned. 13 Existing features drawn. 14 Merge menu defaults. 15 Error with nothing cached."""
import re

from fix_dialogs import _ic, _p_append, _sec, _after
from fix_gaps import _clone, _match_end
from fix_term import _swap, PLANNED, REVIEW_NOTE, _toc

NEW_GRID = "24px minmax(0,1fr) 180px 118px 130px 56px 50px"
NARROW_GRID = "24px minmax(0,1fr) 36px 96px 130px"
AMBER = "color:var(--amber-text)"

COMMENTS = [3, 12, 1, 2, 4, 0]
LOGINS = [("Riley Chen", "riley"), ("Sam Reyes", "sam"), ("Marilyn Ortiz", "marilyn")]


# ---------- row building ----------
def _pr_ic(muted):
    st = ' style="color:var(--t3)"' if muted else ""
    return '<span><svg class="ic sm" aria-hidden="true"%s><use href="#i-pr"/></svg></span>' % st


def _pill(label, amber=False):
    return ('<span class="pillx%s" style="margin-left:8px;height:18px;font-size:11px;flex:none">%s</span>'
            % (" amber" if amber else "", label))


def _title_cell(title, meta, state, amber, muted):
    pill = _pill(state, amber) if state else ""
    return ('<span style="display:block;min-width:0"><span style="display:flex;align-items:center;min-width:0">'
            '<b style="font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0"%s>%s</b>%s</span>'
            '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s</span></span>'
            % (' class="t3"' if muted else "", title, pill, meta))


def _checks(kind, text, narrow=False):
    if narrow:
        if kind == "pass":
            return '<span class="res" aria-label="Passing" title="Passing">%s</span>' % _ic("check")
        if kind == "fail":
            return '<span class="res red" aria-label="%s" title="%s">%s</span>' % (text, text, _ic("x"))
        if kind == "run":
            return '<span class="res blue" aria-label="%s" title="%s"><i class="spin" aria-label="Working"></i></span>' % (text, text)
        return '<span class="t3" aria-label="No checks" title="No checks">—</span>'
    if kind == "pass":
        return '<span class="res">%s%s</span>' % (_ic("check"), text or "Passing")
    if kind == "fail":
        return '<span class="res red">%s%s</span>' % (_ic("x"), text)
    if kind == "run":
        return '<span class="res blue"><i class="spin" aria-label="Working"></i>%s</span>' % text
    return '<span class="t3">No checks</span>'


def _avs(tail):
    return ('<span class="avs"><span class="av2" style="background:#3b82f6">RC</span><span class="av2" style="background:#16a34a">SR</span></span>'
            + tail)


def _revs(kind):
    if kind == "none":
        return '<span class="t3">—</span>'
    if kind == "approved":
        return _avs('<span class="t3" style="margin-left:6px;font-size:11.5px">Approved</span>')
    if kind == "changes":
        return _avs('<span style="margin-left:6px;font-size:11.5px;%s">Changes</span>' % AMBER)
    return _avs('<span class="t3" style="margin-left:6px;font-size:11.5px">+1</span>')


def _cm(n):
    if not n:
        return '<span class="t3">—</span>'
    return '<span class="t3" style="display:inline-flex;align-items:center;gap:4px">%s%d</span>' % (_ic("chat"), n)


def _row(title, meta, state=None, amber=False, ck=("pass", ""), rv=None, your="", cm=0, up="", muted=False, narrow=False,
         lead=None, extra="", rstyle=""):
    grid = NARROW_GRID if narrow else NEW_GRID
    t = _title_cell(title, meta, state, amber, muted)
    y = ('<span style="%s">%s</span>' % (AMBER, your)) if your else '<span class="t3">—</span>'
    cells = [lead or _pr_ic(muted), t, '<span class="tcell">%s</span>' % _checks(ck[0], ck[1], narrow),
             '<span class="tcell">%s</span>' % _revs(rv), '<span>%s</span>' % y]
    if narrow:
        cells = cells[:5]
    else:
        cells += ['<span class="tcell">%s</span>' % _cm(cm), '<span><span class="t3">%s</span></span>' % up]
    return '<div class="tr" style="grid-template-columns:%s;%s">%s%s</div>' % (grid, rstyle, "".join(cells), extra)


def _header(narrow=False):
    if narrow:
        cells = ['<span></span>', '<span>Title and state</span>', '<span aria-label="Checks">%s</span>' % _ic("check"),
                 '<span>Reviewers</span>', '<span>Your review</span>']
        return '<div class="tr h" style="grid-template-columns:%s">%s</div>' % (NARROW_GRID, "".join(cells))
    cells = ['<span></span>', '<span>Title and state</span>', '<span>Checks</span>', '<span>Reviewers</span>', '<span>Your review</span>',
             '<span aria-label="Comments">%s</span>' % _ic("chat"), '<span>Updated</span>']
    return '<div class="tr h" style="grid-template-columns:%s">%s</div>' % (NEW_GRID, "".join(cells))


def _skel_rows(n, narrow=False):
    grid = NARROW_GRID if narrow else NEW_GRID
    out = []
    for _ in range(n):
        out.append('<div class="tr" style="grid-template-columns:%s"><span><span class="skel" style="width:18px;height:18px;border-radius:6px"></span></span>'
                   '<span style="display:flex;flex-direction:column;gap:8px"><span class="skel" style="width:55%%;border-radius:6px"></span><span class="skel" style="width:30%%;border-radius:6px"></span></span>'
                   '<span><span class="skel" style="width:72px;border-radius:6px"></span></span><span></span>'
                   '<span><span class="skel" style="width:84px;border-radius:6px"></span></span><span></span>'
                   '<span><span class="skel" style="width:32px;border-radius:6px"></span></span></div>' % grid)
    return "".join(out)


# ---------- converting the old tables ----------
def _fields(row_html):
    t = re.sub(r"<svg.*?</svg>", "", row_html, flags=re.S)
    t = re.sub(r"<[^>]+>", "|", t)
    return [x for x in re.sub(r"\|+", "|", t).strip("|").split("|")]


def _convert_row(f, i, narrow):
    title, meta, checks, review, updated = f[0], f[1], f[2], f[3], f[4]
    state, amber, your, rv, muted = None, False, "", None, False
    if title.startswith("Draft · "):
        title, state, rv, muted = title[8:], "Draft", "none", True
    if review == "Draft":
        state, rv, muted = "Draft", "none", True
    elif review == "Merged":
        state, muted = "Merged", True
    elif review == "Closed":
        state, muted = "Closed", True
    elif review == "Merge conflict":
        state, amber = "Conflicts", True
    elif review == "Approved · ready":
        state, rv = "Ready to merge", "approved"
    elif review == "Approved":
        rv = "approved"
    elif review == "Changes requested":
        rv = "changes"
    elif review == "Your review":
        your = "Review requested"
    if checks.startswith("Running"):
        ck = ("run", checks)
    elif checks.startswith("Failing"):
        ck = ("fail", checks)
    elif checks.startswith("Passing"):
        ck = ("pass", checks)
    else:
        ck = ("none", "")
    return _row(title, meta, state, amber, ck, rv, your, COMMENTS[i % len(COMMENTS)] if rv != "none" else 0, updated, muted, narrow)


def _tbl_span(s):
    a = s.find('<div class="tbl">')
    if a < 0:
        return None
    return a, _match_end(s, a)


def _convert_table(s, narrow=False):
    sp = _tbl_span(s)
    if not sp:
        return s
    a, b = sp
    old = s[a:b]
    if "Title and state" in old:
        return s
    if ">Review</span>" not in old:
        return s
    rows = re.split(r'(?=<div class="tr(?: h)?")', old)[1:]
    out = [_header(narrow)]
    body = rows[1:]
    if body and "skel" in body[0]:
        out.append(_skel_rows(len(body), narrow))
    else:
        for i, r in enumerate(body):
            r = r.rstrip()
            if r.endswith("</div></div>") and i == len(body) - 1:
                r = r[: -len("</div>")]
            f = _fields(r)
            if len(f) < 5:
                continue
            out.append(_convert_row(f, i, narrow))
    return s[:a] + '<div class="tbl">' + "".join(out) + "</div>" + s[b:]


LIST_STATE = ["pr-list-offline", "pr-list-running", "pr-list-failed", "pr-list-review", "pr-list-changes", "pr-list-approved",
              "pr-list-conflict", "pr-list-merged", "pr-list-closed", "pr-list-draft"]
TB_TABLES = ["pr-tb-default", "pr-tb-search", "pr-tb-filters", "pr-tb-chips", "pr-tb-sort", "pr-tb-project", "pr-tb-refreshing",
             "pr-tb-loading", "pr-tb-filter-waiting", "pr-tb-filter-failed", "pr-tb-author", "pr-tb-author-none", "pr-tb-narrow"]


def _swap_ids(e, ids, fn):
    for sid in ids:
        if re.search(r'<section id="%s">' % re.escape(sid), e):
            e = _swap(e, sid, fn(sid))
    return e


def _note_p(e, sid, text):
    return _p_append(e, sid, text)


def _rename_logins(s):
    for a, b in LOGINS:
        s = s.replace(a, b)
    return s


def _row_variants(s):
    s = s.replace("<span>Pull request</span>", "<span>Title and state</span>")
    # Teams subgroup hidden (the service doesn't say which teams the person is in)
    s = re.sub(r'<div class="mh2">Teams</div><div class="mi"><span class="cbx"></span><span class="av2 team" title="Team">.*?</span>@orbyn-dev/web<span class="k">team</span></div>', "", s, flags=re.S)
    s = s.replace("Riley Chen, @orbyn-dev/web", "riley, @web")
    s = _rename_logins(s)
    s = re.sub(r"(\w+) doesn't provide ([a-z ]+?)(?=<)", lambda k: "%s doesn’t provide %s here." % (k.group(1), k.group(2)), s)
    return s


def _author_rows(s):
    def conv(m):
        row = m.group(0)
        pn = re.search(r'<span class="pn">(.*?)</span>', row, re.S)
        hd = re.search(r'<span class="hd">@(.*?)</span>', row, re.S)
        if not (pn and hd):
            return row
        av = re.search(r'<span class="av">.*?</span>', row, re.S).group(0)
        head = row[: row.index('<span class="av">')]
        tail = '</div>'
        return head + av + '<span class="pn">' + hd.group(1) + '</span>' + tail
    s = re.sub(r'<div class="prs[^"]*"[^>]*>.*?</div>', conv, s, flags=re.S)
    return _rename_logins(s)


def _add_rrf_group(s):
    if "Review requested from" in s:
        return s
    grp = ('<div class="mh2">Review requested from</div><div class="mi"><span class="cbx"></span>Me</div>')
    return s.replace('<div class="mh2">Checks</div>', grp + '<div class="mh2">Checks</div>', 1)


def fix(e):
    if 'id="pr-row-tooltips"' in e and "Title and state" in e:
        return e
    # ---------- 1-3, 5, 11: the list rows ----------
    e = _swap_ids(e, LIST_STATE, lambda sid: (lambda s: _convert_table(s)))
    e = _swap_ids(e, TB_TABLES, lambda sid: (lambda s: _convert_table(s, narrow=(sid == "pr-tb-narrow"))))

    # state frames: notes
    notes = {
        "pr-list-offline": "Rows use the same columns as every list: title with one state label, Checks, Reviewers, Your review, Comments, Updated.",
        "pr-list-running": "Passing is quiet, not green. Running is blue. " + REVIEW_NOTE,
        "pr-list-failed": REVIEW_NOTE,
        "pr-list-review": "The Your review column says Review requested in amber only for a review asked of the signed-in person. " + REVIEW_NOTE,
        "pr-list-changes": "Changes requested on your pull request show in Reviewers, in amber. The state label stays for Draft, Merged, Closed, Conflicts and Ready to merge only.",
        "pr-list-approved": "Ready to merge is the state label: open, not draft, checks passing, mergeable and approved. The merge happens in the detail page, or from the row on hover.",
        "pr-list-conflict": "Conflicts is the state label, in amber text, because a conflict needs a decision.",
        "pr-list-merged": "Merged is the state label; the icon and the title go quiet.",
        "pr-list-closed": "Closed is the state label; the icon and the title go quiet; Reopen is on hover.",
        "pr-list-draft": "Draft is the state label after the title (not a prefix); a draft asks no one for review, so Reviewers is a dash.",
    }
    for sid, t in notes.items():
        e = _note_p(e, sid, t)
    e = _swap(e, "pr-list-running", lambda s: s.replace("Blue for what is running. Nothing needs you yet.", "Blue for what is running. Nothing needs you yet."))

    # item 3: pending frames: counts at first paint
    def pending(s):
        marks = ['<span class="skel" style="width:72px;height:12px;border-radius:6px;display:block"></span>']
        parts = s.split("The same rows with the values landed")
        first = parts[0]
        cnt = ["4 checks", "4 checks", "4 checks", "2 checks"]
        out, n = [], 0

        def rep(m):
            nonlocal n
            if n < len(cnt):
                v = '<span class="t3" style="font-size:12px">%s</span>' % cnt[n]
                n += 1
                return v
            return m.group(0)
        first = re.sub(r'<span style="display:flex;align-items:center;width:72px;height:20px"><span class="skel" style="width:72px;height:12px;border-radius:6px;display:block"></span></span>',
                       rep, first)
        s2 = first + "The same rows with the values landed" + "The same rows with the values landed".join(parts[1:])
        return s2.replace("<span>Pull request</span>", "<span>Title and state</span>")
    e = _swap(e, "pr-row-pending", pending)
    e = _note_p(e, "pr-row-pending", "The list already carries the check counts, so Checks shows them (for example 4 checks) at first paint; the progress bar appears only on a row where the list carries none (the last two rows).")
    e = _swap(e, "pr-row-pending-failed", lambda s: s.replace("<span>Pull request</span>", "<span>Title and state</span>"))

    # item 4/5/6: row variants
    e = _swap(e, "pr-row-variants", _row_variants)
    e = _note_p(e, "pr-row-variants", "A missing value says why: “&lt;Forge&gt; doesn’t provide &lt;thing&gt; here.” Reviewer names are logins and team slugs (riley, @web), never full names. Passing is quiet, not green. The Review requested from group sits right after Review in Filters; its chip reads “Review requested from: Me”. The Teams subgroup is hidden until the service says which teams the person is in (data-gated).")
    e = _swap(e, "pr-tb-chips", lambda s: s.replace('Filters · 2', 'Filters · 3', 1).replace('<span class="ghost sm">Clear all</span>',
                                                                                            '<span class="fchip">Review requested from: Me<span class="icb" role="button" aria-label="Remove filter Review requested from: Me">%s</span></span><span class="ghost sm">Clear all</span>' % _ic("x"), 1)
              if "Review requested from: Me" not in s else s)
    e = _note_p(e, "pr-tb-chips", "Every chip reads Group: value, for example “Review: needs my review” and “Review requested from: Me”.")
    for sid in ("pr-tb-filter-waiting", "pr-tb-filter-failed"):
        e = _swap(e, sid, lambda s: s.replace('fchip">Needs my review', 'fchip">Review: needs my review'))
    for sid in ("pr-tb-filters", "pr-tb-author", "pr-tb-author-none"):
        e = _swap(e, sid, _add_rrf_group)
    for sid in ("pr-tb-author", "pr-tb-author-none"):
        e = _swap(e, sid, _author_rows)
    e = _note_p(e, "pr-tb-filters", "Review requested from sits right after Review. The Teams subgroup is hidden until the service says which teams the person is in (data-gated).")
    e = _note_p(e, "pr-tb-author", "People are shown by login, never by full name.")
    e = _note_p(e, "pr-tb-narrow", "At this width the columns drop: Updated, then Comments, then Reviewers, and Checks becomes an icon (see List: narrow window).")
    e = _note_p(e, "pr-tb-loading", "The skeleton uses the same column header as the loaded list, with static bars under Checks, Your review and Updated (no shimmer).")
    e = _note_p(e, "pr-tb-filter-waiting", "The skeleton uses the same column header as the loaded list, with static bars under Checks, Your review and Updated (no shimmer).")

    # item 11: pr-list-loading skeleton gets the real header
    def list_loading(s):
        if "Title and state" in s:
            return s
        a = s.find('<div class="skelrow">')
        b = s.rfind("</div></div></div></main>")
        pad_end = s.find("</div>", s.rfind('<div class="skelrow">'))
        # replace all skelrows inside the pad
        m = re.search(r'(<div class="pad" style="padding-top:0">)(.*?)(</div></div></div></main>)', s, re.S)
        tbl = '<div class="tbl">%s%s</div>' % (_header(), _skel_rows(5))
        return s[: m.start(2)] + tbl + s[m.end(2):]
    e = _swap(e, "pr-list-loading", list_loading)
    e = _note_p(e, "pr-list-loading", "The skeleton uses the same column header as the loaded list, with static bars under Checks, Your review and Updated (no shimmer).")

    # item 9: empty list; item 10: sign-in
    def none(s):
        s = s.replace('<span class="t3" style="max-width:460px">Pull requests from your projects show up here, with checks and review state. Open one from a thread when its changes are ready.</span>',
                      '<span class="t3" style="max-width:460px">Pull requests from your projects show up here, with checks and review state.</span><span class="t3">Open one from a thread’s Git menu.</span>')
        s = s.replace("No pull requests</b>", "No pull requests yet.</b>")
        s = re.sub(r'<div style="display:flex;gap:6px;margin-top:6px"><span class="btn"><svg[^>]*><use href="#i-pr"/></svg>Open a pull request</span></div>', "", s)
        return s
    e = _swap(e, "pr-list-none", none)
    e = _p_append(e, "pr-list-none", "No button: a pull request starts from a thread’s Git menu.")
    e = _note_p(e, "pr-list-signedout", "Sign in to GitHub opens Settings › Source control. Not now dismisses this card and returns to where the person came from.")
    e = _note_p(e, "pr-detail-signedout", "Sign in to GitHub opens Settings › Source control. Not now dismisses this card and returns to where the person came from.")
    return fix2(e)


def fix2(e):
    from fix_prpages2 import fix as f2
    return f2(e)
