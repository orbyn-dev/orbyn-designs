"""Engineer Designs: Phase 2b decisions (Orbyn Engineering 2, 2026-11-08).
1. Panel '+': always drawn; with nothing closed its menu says 'All tabs are open.' (x-panel-plus-menu-empty); Reset tab order only after the order changed.
2. Link a pull request by number: details card empty row + popover footer row; link-by-number popover; Unlink on row hover.
3. Terminal drawer header: '+' (new terminal), Maximise/Restore, Collapse. No 'Close terminal'; closing a tab ends that shell (x-term-end-confirm).
4. 'New terminal' button only in the empty drawer (x-term-empty).
5. No 'Ended'/'Exited' times.
6. Forge name in the refresh-failed error (thread-prs-refresh-failed-gitlab).
7. 'Review requested' is data-gated.
8. Planned: split panes, agent-started tab, terminal Rename / Move to window / Restart.
Runs after fix_banner, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

from fix_dialogs import _ic, _p_append, _sec, _toc as _toc_strict, _after
from fix_gaps import _clone, _match_end

PLANNED = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
PLANNED_H2 = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
QL = 'style="text-decoration:underline;text-underline-offset:2px;color:var(--t2)"'

REVIEW_NOTE = "Review requested is hidden until the app knows the signed-in GitHub login (data-gated)."


def _toc(e, after_id, new_id, title):
    try:
        return _toc_strict(e, after_id, new_id, title)
    except ValueError:
        return e


def _swap(e, sid, fn):
    m = _sec(e, sid)
    return e[:m.start()] + fn(m.group(0)) + e[m.end():]


def _h2_append(e, sid, html):
    def f(s):
        if html in s:
            return s
        return re.sub(r"(<h2>[^<]*)(</h2>)", lambda k: k.group(1) + html + k.group(2), s, count=1)
    return _swap(e, sid, f)


def _set_p(e, sid, text):
    def f(s):
        return re.sub(r"(<h2>[^<]*</h2><p>)[^<]*(</p>)", lambda k: k.group(1) + text + k.group(2), s, count=1)
    return _swap(e, sid, f)


def _strip_spans(html, cls_prefix):
    """Remove every top-level <span class="cls_prefix..."> ... </span> (depth counted)."""
    out, i = [], 0
    pat = re.compile(r'<span class="%s' % re.escape(cls_prefix))
    while True:
        m = pat.search(html, i)
        if not m:
            out.append(html[i:])
            break
        out.append(html[i:m.start()])
        depth = 0
        for t in re.finditer(r"<span\b|</span>", html[m.start():]):
            depth += 1 if t.group(0) == "<span" else -1
            if depth == 0:
                i = m.start() + t.end()
                break
    return "".join(out)


def _max_btn():
    return '<span class="icb" role="button" aria-label="Maximise terminal" title="Maximise terminal">%s</span>' % _ic("max")


def _coll_btn():
    return '<span class="icb" role="button" aria-label="Collapse terminal" title="Collapse terminal">%s</span>' % _ic("down")


def _drawer_header(sec_html):
    """Rewrite the terminal drawer's tab row controls in one section."""
    if 'aria-label="Maximise terminal"' in sec_html or 'aria-label="Restore terminal"' in sec_html or 'class="drawer"' not in sec_html:
        return sec_html
    k = sec_html.index('class="drawer"')
    m = re.compile(r'(<div class="ptabs btabs"[^>]*>)(.*?)(</div>)', re.S).search(sec_html, k)
    head = m.group(2)
    # stray empty tab in the older terminal frame
    head = re.sub(r'<span class="ptab"><svg[^>]*>.*?</svg><span class="ptl"></span><span class="ptx" aria-label="Close "><svg[^>]*>.*?</svg></span></span>', "", head, flags=re.S)
    # the extra New terminal icon button goes; the '+' in the tab row is the new-terminal action
    head = re.sub(r'<span class="icb" role="button" aria-label="New terminal"><svg[^>]*>.*?</svg></span>', "", head, flags=re.S)
    head = head.replace('<span class="padd" aria-label="Open a tab">', '<span class="padd" role="button" aria-label="New terminal" title="New terminal">', 1)
    em = re.search(r'<span class="end"[^>]*>(.*?)</span></span>(?=$)', head, re.S)
    assert em, "drawer end controls"
    end_inner = em.group(1) + "</span>"
    split = re.search(r'<span class="icb" role="button" aria-label="Split pane">.*?</span>', end_inner, re.S)
    restore = re.search(r'<span class="icb" role="button" aria-label="Restore terminal size">(.*?)</span>', end_inner, re.S)
    new_end = ""
    if split:
        new_end += split.group(0)
    if restore:
        new_end += '<span class="icb" role="button" aria-label="Restore terminal" title="Restore terminal">%s</span>' % restore.group(1)
    else:
        new_end += _max_btn()
    new_end += _coll_btn()
    head = head[:em.start()] + '<span class="end">' + new_end + "</span>"
    return sec_html[:m.start(2)] + head + sec_html[m.end(2):]


def fix(e):
    # ---------- terminal drawer header (all frames with a drawer) ----------
    ids = re.findall(r'<section id="([^"]+)">', e)
    for sid in ids:
        s = _sec(e, sid).group(0)
        if 'class="drawer"' in s and ("Close terminal" in s or sid == "terminal") and 'aria-label="Maximise terminal"' not in s and 'aria-label="Restore terminal"' not in s:
            e = _swap(e, sid, _drawer_header)

    # ---------- no times on Ended / Exited ----------
    e = e.replace('<span class="t3">npm test · 38s</span>', '<span class="t3">npm test</span>')
    e = e.replace("Ended · 14:21", "Ended")
    e = _swap(e, "x-term-failed", lambda s: s.replace("The exit code and time are on the bar", "The exit code is on the bar. The service gives no end time, so none is shown"))
    e = _p_append(e, "x-term-ended", "No time is shown after Ended (the service gives none). Restart " + PLANNED + " is not built yet: today the tab keeps its output and Close tab ends it.")
    e = _swap(e, "x-term-ended", lambda s: s if "Restart</span><span class=\"st planned\"" in s else s.replace("Restart</span>", "Restart</span>" + PLANNED, 1))

    # ---------- drawer rules in the notes ----------
    e = _p_append(e, "x-term-tabs",
                  "Drawer header: the plus opens a new terminal, Maximise fills the column (it becomes Restore), and Collapse hides the drawer while processes keep running and leaves a slim bar with the count. "
                  "There is no separate Close terminal: a tab’s X ends that shell, and a running process asks first (see x-term-end-confirm).")
    e = _p_append(e, "x-term-closed", "Collapse is the only way to hide the drawer; the processes keep running and the bar keeps their count.")
    e = _p_append(e, "x-term-maximised", "Restore returns the drawer to its height; Collapse still hides it.")

    # ---------- Planned marks ----------
    for sid, txt in (("x-term-split", "Planned: the app has no split panes yet."),
                     ("x-term-agent", "Planned: the app does not yet flag a terminal as started by the agent, so there is no read-only labelled tab or Take over.")):
        e = _p_append(e, sid, txt)
        e = _h2_append(e, sid, PLANNED_H2)

    def menu(s):
        if "Move to window<span" in s:
            return s
        s = re.sub(r'(Rename)(<span class="k">F2</span>)', r'\1' + PLANNED.replace("margin:0 2px", "margin:0 8px 0 6px") + r'\2', s, count=1)
        s = re.sub(r'(Split right)(</div>)', r'\1' + PLANNED.replace("margin:0 2px", "margin:0 6px") + r'\2', s, count=1)
        s = re.sub(r'(Move to window)(</div>)', r'\1' + PLANNED.replace("margin:0 2px", "margin:0 6px") + r'\2', s, count=1)
        s = s.replace("left:110px;bottom:196px;width:230px", "left:110px;bottom:196px;width:290px")
        return s
    e = _swap(e, "x-term-menu", menu)
    e = _p_append(e, "x-term-menu", "Rename, Split right and Move to window are " + PLANNED + " (not built yet); Restart for an ended process is Planned too. Clear output, Copy all output and End process work today.")

    # ---------- x-term-end-confirm ----------
    if 'id="x-term-end-confirm"' not in e:
        s = _clone(e, "x-term-running", "x-term-end-confirm", "Terminal: ending a running terminal",
                   "A tab’s X ends that shell. When a process is still running the app asks first: End is the red button and Cancel has focus. A shell with nothing running closes without asking. The dialog has a footer, so it has no close X.")
        dlg = ('<div class="scrim"><div class="dlg" style="width:440px"><h4>End this terminal?</h4><p>npm run dev is still running. Ending the terminal stops it.</p>'
               '<div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger">End</span></div></div></div>')
        k = s.rindex("</main>")
        s = s[:k] + dlg + s[k:]
        e = _after(e, "x-term-running", s)
        e = _toc(e, "x-term-running", "x-term-end-confirm", "Terminal: ending a running one")

    # ---------- x-term-empty ----------
    if 'id="x-term-empty"' not in e:
        s = _clone(e, "x-term-tabs", "x-term-empty", "Terminal: no terminals open",
                   "With every tab closed the drawer stays open and says so. New terminal appears here as a button; with tabs open the plus in the tab row is the same action.")
        k = s.index('class="drawer"')
        m = re.compile(r'(<div class="ptabs btabs"[^>]*>)(.*?)(</div>)', re.S).search(s, k)
        head = m.group(2)
        head = _strip_spans(head, "ptab")
        s = s[:m.start(2)] + head + s[m.end(2):]
        t0 = s.index('<div class="term">', m.start())
        t1 = s.index("</div>", t0) + 6
        s = s[:t0] + ('<div class="term" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;text-align:center;white-space:normal">'
                      '<span class="t3">No terminals open.</span><span class="btn sm">New terminal</span></div>') + s[t1:]
        d0 = s.find('<div class="dock">', t0)
        if d0 > 0:
            d1 = s.index("</div>", d0) + 6
            s = s[:d0] + s[d1:]
        e = _after(e, "x-term-closed", s)
        e = _toc(e, "x-term-closed", "x-term-empty", "Terminal: no terminals open")

    # ---------- '+' with nothing closed ----------
    if 'id="x-panel-plus-menu-empty"' not in e:
        e = _p_append(e, "x-panel-plus-menu", "Reset tab order shows only when the tab order has been changed (here it has).")
        s = _clone(e, "x-panel-plus-menu", "x-panel-plus-menu-empty", "Panel: the plus with nothing closed",
                   "When every surface is open and the order is the default, the plus menu has nothing to list: it says “All tabs are open.” and offers no Reset tab order (that item shows only after the order has been changed). "
                   "The plus stays drawn so the tab row never jumps.")
        full = _sec(e, "x-term-ended").group(0)
        pm = re.search(r'<aside class="panel">(<div class="ptabs btabs">.*?</div>)<div class="pbody">', full, re.S)
        a0 = s.index('<aside class="panel">')
        p0 = s.index('<div class="ptabs btabs">', a0)
        p1 = s.index('<div class="pbody">', p0)
        s = s[:p0] + pm.group(1) + s[p1:]
        mm = re.search(r'<div class="menu" role="menu" aria-label="Open a tab"[^>]*>', s)
        menu_end = _match_end(s, mm.start())
        s = (s[:mm.start()] + '<div class="menu" role="menu" aria-label="Open a tab" style="right:100px;top:80px;width:190px">'
             '<div class="mi" role="presentation" style="color:var(--t3);cursor:default">All tabs are open.</div></div>' + s[menu_end:])
        e = _after(e, "x-panel-plus-menu", s)
        e = _toc(e, "x-panel-plus-menu", "x-panel-plus-menu-empty", "Panel: plus, nothing closed")

    # ---------- link a pull request by number ----------
    links = '<small><span %s>Open a pull request</span> · <span %s>Link by number</span></small>' % (QL, QL)
    e = _swap(e, "thread-details-empty",
              lambda s: s if "Link by number" in s else s.replace('<span class="t3">Not opened</span></span></span>', '<span class="t3">No pull request yet</span></span>' + links + '</span>', 1))
    e = _p_append(e, "thread-details-empty", "The Pull requests row offers two quiet links: Open a pull request and Link by number.")

    def empty(s):
        if "Link by number" in s:
            return s
        s = s.replace('<span class="t3">No pull request yet</span></span></span><span class="ghost sm" style="margin-left:8px">Open a pull request</span></div>',
                      '<span class="t3">No pull request yet</span></span>' + links + '</span></div>', 1)
        return s
    e = _swap(e, "thread-prs-empty", empty)
    e = _set_p(e, "thread-prs-empty",
               "A thread with no pull request has no chip at all, so the header stays quiet. The details card’s Pull requests row says “No pull request yet” and offers two quiet links: Open a pull request and Link by number. The Git menu has the same two actions.")

    foot = ('<div role="button" tabindex="0" aria-label="Link a pull request" style="display:flex;align-items:center;gap:8px;padding:8px 14px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">'
            + _ic("plus") + "Link a pull request…</div>")
    for sid in ("thread-prs-one", "thread-prs-three"):
        e = _swap(e, sid, lambda s: s if "Link a pull request…" in s else s.replace('<div class="ft">', foot + '<div class="ft">', 1))
        e = _p_append(e, sid, "The footer’s Link a pull request… opens the link-by-number popover (thread-prs-link-by-number).")

    def popover(err):
        num = "9999" if err else "142"
        ring = ";box-shadow:0 0 0 1px var(--red)" if err else ""
        msg = '<span style="color:var(--red);font-size:12px">No pull request #9999 in this repository.</span>' if err else ""
        return ('<div class="prpop" role="dialog" aria-label="Link a pull request" style="right:470px;top:54px;width:300px"><div class="ph0">Link a pull request</div>'
                '<div style="padding:8px 14px 12px;display:flex;flex-direction:column;gap:8px"><span class="t3" style="font-size:12px">Pull request number</span>'
                '<div class="field" style="height:32px;border-radius:10px;padding:0 10px;gap:6px%s"><span class="t3">#</span><span class="mono" style="color:var(--t1)">%s</span></div>%s'
                '<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm">Cancel</span><span class="btn sm">Link</span></div></div></div>' % (ring, num, msg))
    for new, err, h2, p in (("thread-prs-link-by-number", False, "Pull request: link by number",
                             "Link by number opens a small popover: the number, Cancel and Link. Enter links. It works from the details card’s empty row and from the chip popover’s footer."),
                            ("thread-prs-link-by-number-error", True, "Pull request: link by number, not found",
                             "If the repository has no pull request with that number the popover says so under the field and nothing is linked.")):
        if 'id="%s"' % new not in e:
            s = _clone(e, "thread-prs-one", new, h2, p)
            a = s.index('<div class="prpop"')
            s = s[:a] + popover(err) + s[_match_end(s, a):]
            e = _after(e, "thread-prs-link-by-number" if err else "thread-prs-one", s)
            e = _toc(e, "thread-prs-one", new, h2.replace("Pull request: ", "PR: "))

    if 'id="thread-prs-unlink-hover"' not in e:
        s = _clone(e, "thread-prs-three", "thread-prs-unlink-hover", "Pull request popover: unlink on hover",
                   "Unlink is a text button that shows on a row’s hover or focus, not all the time. It unlinks the pull request from this thread only; the pull request itself is untouched.")
        k = s.index('aria-label="#57 Footer links"')
        k0 = s.rindex('<div class="prr"', 0, k)
        s = s[:k0] + s[k0:k].replace('<div class="prr"', '<div class="prr" style="background:var(--raise)"', 1) + s[k:]
        k2 = s.index("Footer links</b>", k)
        s = s[:k2] + 'Footer links</b><span role="button" tabindex="0" aria-label="Unlink #57" class="t3" style="font-size:12px;text-decoration:underline;text-underline-offset:2px;margin-left:10px">Unlink</span>' + s[k2 + len("Footer links</b>"):]
        e = _after(e, "thread-prs-three", s)
        e = _toc(e, "thread-prs-three", "thread-prs-unlink-hover", "PR popover: unlink on hover")

    # ---------- forge name in the error ----------
    e = _p_append(e, "thread-prs-refresh-failed",
                  "The error names the forge, taken from the pull request address: GitHub, GitLab, Azure DevOps or Forgejo. When the host can’t be told it says “The host didn’t answer.”")
    if 'id="thread-prs-refresh-failed-gitlab"' not in e:
        s = _clone(e, "thread-prs-refresh-failed", "thread-prs-refresh-failed-gitlab", "Pull request popover: GitLab didn’t answer",
                   "On a GitLab project the error names GitLab and the pull requests are merge requests, written !3. Azure DevOps and Forgejo are named the same way; an unknown host reads “The host didn’t answer.”")
        s = s.replace("GitHub didn’t answer", "GitLab didn’t answer")
        for n in ("3", "57", "142"):
            s = s.replace('class="n">#%s<' % n, 'class="n">!%s<' % n).replace('aria-label="#%s ' % n, 'aria-label="!%s ' % n)
        e = _after(e, "thread-prs-refresh-failed", s)
        e = _toc(e, "thread-prs-refresh-failed", "thread-prs-refresh-failed-gitlab", "PR popover: GitLab error")

    # ---------- Review requested is data-gated ----------
    for sid in re.findall(r'<section id="([^"]+)">', e):
        if "Review requested" in _sec(e, sid).group(0):
            e = _p_append(e, sid, REVIEW_NOTE)

    # counts
    cnt = e.count("<section id=")
    e = re.sub(r"\b\d+ screens, each drawn", "%d screens, each drawn" % cnt, e)
    return e
