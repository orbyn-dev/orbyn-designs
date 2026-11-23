"""Crew gap KC5, Lessons (docs/crew.md "Kiro Crew features", parity row M25, Engineering 2's design note ruled 2026-11-23, output/harness-crew/g5-lessons-design.md of the workspace; the lead's rulings
in assignments-2026-11-23.md): the Lessons page, a lesson's card, its edit, disable, promote and delete states, the per-repository "use lessons" switch, the empty, loading and error states and the
narrow variants. Every frame is Planned: no code stores, reads or serves a lesson today (git grep -i lesson on origin/main finds only docs/crew.md and docs/parity.md).

Executed by crew.py (exec in its namespace, after fix_crew_sweep_6.py, before build()). Adds the sections below as a new group "32. Lessons" at the end of the page and touches nothing else: no existing
section, no CSS. Idempotent: crew.py rebuilds the page from its sources, and this file asserts that none of its ids exist yet, that the sections before it are unchanged, that the new count is exact and
that every new stage balances its div and span tags.

Where it sits: Settings › Crew has one row per page that opens (Review capacity, Escapes, Independent oracle, Reviewer backtest) and CrewSettings.tsx routes each by `crewPage`. Lessons follows that
pattern (a row with an Open button and a page of its own, lessons-settings-row): no new top-level destination, Crew tab or sidebar entry.

What the data allows (the design note): text up to 300 characters; scope repo or global (only a person promotes, and not while the text names a path; a global lesson names path classes only); source
fingerprint (the same fingerprint on 2 tasks of one repository within 60 days), escape, revert or person (typed words only); state active or disabled; edited_by_person; uses and last_used; evidence ids
only; 50 per repository and 20 global, the oldest unused hidden first and never deleted by Crew; at most 5 and 1500 characters reach one brief, wrapped as data. Editing re-runs the secret scan.
"""
import re as _re_l5
from html.parser import HTMLParser as _HP_l5

_L5_GROUP = "32. Lessons"
_L5_SNAP = list(SECTIONS)
_L5_N0 = len(SECTIONS)

_L5_WHY = "Planned: no code stores, reads or serves a lesson, and the page and its Open row are not built (KC5, parity M25)"
_L5_SRC = ("Source: Crew gap KC5 (docs/crew.md, Kiro Crew features; parity row M25) and Engineering 2’s KC5 design note, ruled 2026-11-23. "
           "Sources: Kiro Crew docs, reviewed for ideas, nothing copied.")


def _l5_pl(why=_L5_WHY):
    return '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="%s">Planned</span>' % why


_l5_esc = [s for s in SECTIONS if s[1] == "escape-settings"][0][4]
_l5_m = _re_l5.search(r'^(<div class="stage"><div class="app uni has-side collapsed" style=")height:\d+px(">)(' + _re_l5.escape(TBC) + r')(<div class="ebody".*?<main class="emain"[^>]*>)(<div class="split"><div class="l">.*?)<div class="cwsheet"', _l5_esc, _re_l5.S)
assert _l5_m, "fix_crew_g5_lessons: escape-settings shell not found"
_L5_A, _L5_B, _L5_TB, _L5_EBODY, _L5_SPLIT = _l5_m.groups()
assert _L5_TB == TBC, "title bar differs from crew.py TBC"
assert _L5_SPLIT.count("Archive</div></div>") == 1

_IC = '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>'
_H3 = '<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">%s<span class="cwpv">Preview</span>%s</h3>'
_P = '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">%s</p>'
_SM = '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">%s</p>'
_NOTE = ('<p class="t11n" style="margin:2px 0 0;display:flex;gap:6px;align-items:flex-start;color:var(--t3);font-size:12px;line-height:1.45">' + _IC % "info" +
         '<span>Workers run as you, with your machine’s permissions.</span></p>')
_BACK = ('<div style="display:flex"><span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px" role="link" aria-label="Back to Lessons">' + _IC % "left" +
         '<span style="text-decoration:underline;text-underline-offset:2px">Back to Lessons</span></span></div>')
_REPO = '<span class="t10sel">' + _IC % "folder" + 'orbyn-engineering' + _IC % "down" + '</span>'
_TAGS = '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span><span style="margin-left:auto">' + _REPO + '</span></div>'
_BANNER = ('<div class="cwbn " style="margin:0">' + _IC % "info" + '<span><b>Lessons are data, not rules.</b> A worker gets at most 5 of them as text in its brief, after a secret scan and a check '
           'against the answer key. Crew is built so the router, the verifier, the answer key, a lease, a budget and the checks never read one.</span></div>')
_INTRO = ('What Crew has learned on this device. A lesson comes from a failure that repeated, an escape or a revert you confirmed, or something you typed as a correction. '
          'You can read, edit, turn off, promote and delete each one.')


def _l5_u(t):
    return '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>' % t


def _l5_sw(on):
    return ('<span style="display:flex;align-items:center;gap:8px;white-space:nowrap"><span class="tgl%s" role="switch" aria-checked="%s" aria-label="Use lessons in orbyn-engineering"></span>'
            '<span style="font-size:12px;color:var(--t2)">%s</span></span>' % (" on" if on else "", "true" if on else "false", "On" if on else "Off"))


def _l5_use(on):
    return ('<div class="cwdlgx"><div class="setrow"><div><b>Use lessons in orbyn-engineering</b><small>%s</small></div>%s</div></div>' %
            ("When it is on, a brief for this repository gets its active lessons first, then the ones for all repositories, newest first, at most 5 and 1,500 characters." if on else
             "It is off, so the briefs for this repository get no lesson. Lessons already learned are kept, and you can still read, edit and delete them.", _l5_sw(on)))


# sample lessons (sample data; today is Sat 7 Nov 2026, as in the escape log)
_LS = {
    "fail": dict(
        text="Checks like a unit test failed on auth-paths before: a redirect followed a target outside the app.",
        kind="Repeated failure", chip="apchip ", link="Task 5b2d8a3 and 1 more", links="Task 5b2d8a3, Task 91c4e07", sub="Use next in the auth redirect", when=("Sat 7 Nov", "14:20"), scope="repo",
        what="The same failing check, ended the same way, with the same names of what failed, on 2 tasks of this repository within 60 days. The text is built from names Crew already redacts for a worker, never from worker output.",
        fp="1 failing check · ended: failed · what failed: redirect.test.ts › keeps next inside the app", used="Used in 2 briefs · last Sat 7 Nov, 16:40", on=True),
    "esc": dict(
        text="A change like web/nav escaped: old returnTo links stopped redirecting after a helper was renamed.",
        kind="Confirmed escape", chip="apchip no", link="Rename the legacy returnTo helper", links="Rename the legacy returnTo helper", sub="Escape log · confirmed by you", when=("Sat 7 Nov", "15:40"), scope="repo",
        what="You confirmed this escape on Sat 7 Nov, 15:40. The merge removed the old helper and old returnTo links stopped redirecting; Crew reverted it. The text is the escape’s own recorded reason.",
        fp=None, used="Used in 1 brief · last Sat 7 Nov, 16:40", on=True),
    "rev": dict(
        text="A change like web/date was reverted: the dates in the digest changed shape.",
        kind="Revert", chip="apchip ", link="Revert 3b9f2c1", links="Revert 3b9f2c1", sub="Switch the date helper to Intl.DateTimeFormat", when=("Fri 30 Oct", "11:05"), scope="repo",
        what="You reverted this merge on Fri 30 Oct, 11:05. The text is the reason that was recorded with the revert.",
        fp=None, used="Used in 4 briefs · last Sat 7 Nov, 16:40", on=True),
    "ans": dict(
        text="Ask me before changing a test’s expected value to make it pass.",
        kind="Your correction", chip="apchip dim", link="Task 91c4e07", links="Task 91c4e07", sub="Your answer · question in Fix login redirect", when=("Sat 7 Nov", "16:12"), scope="repo",
        what="You answered a question from the lead in this task. The lesson is the words you typed, capped, and it is marked as yours.",
        fp=None, used="Not used yet", on=True),
    "path": dict(
        text="Keep the redirect check in web/nav/redirect.ts, not in the login page.",
        kind="Your correction", chip="apchip dim", link="Task 91c4e07", links="Task 91c4e07", sub="Your override · Fix login redirect", when=("Sat 7 Nov", "16:30"), scope="repo",
        what="You overrode a decision of the lead in this task. The lesson is the words you typed, capped, and it is marked as yours.",
        fp=None, used="Not used yet", on=True),
    "edit": dict(
        text="Leave the lockfile alone unless the task changes a dependency.",
        kind="Your correction", chip="apchip dim", link="Task 7e3a0c4", links="Task 7e3a0c4", sub="Finding edited · Update the login docs", when=("Mon 2 Nov", "17:05"), scope="repo",
        what="You edited a finding in this task. The lesson is the words you typed, capped, and it is marked as yours.",
        fp=None, used="Used in 3 briefs · last Wed 4 Nov, 10:12", on=False),
    "g1": dict(
        text="Write test names as plain sentences that say what should happen.",
        kind="Your correction", chip="apchip dim", link="Task 2f9b6d1", links="Task 2f9b6d1", sub="Your answer · Add a keyboard shortcut to the web client", when=("Thu 29 Oct", "10:42"), scope="global",
        what="You answered a question from the lead in this task, in orbyn-engineering, and promoted the lesson to all repositories on Thu 5 Nov, 10:50. Crew never promotes one by itself.",
        fp=None, used="Used in 6 briefs · last Sat 7 Nov, 16:40", on=True),
    "g2": dict(
        text="Ask before deleting a file the task did not create.",
        kind="Your correction", chip="apchip dim", link="Task 5d1c8e0", links="Task 5d1c8e0", sub="Your override · Clean up build output", when=("Wed 21 Oct", "09:30"), scope="global",
        what="You overrode a decision of the lead in this task, in orbyn-engineering, and promoted the lesson to all repositories on Thu 5 Nov, 10:51. Crew never promotes one by itself.",
        fp=None, used="Used in 2 briefs · last Thu 5 Nov, 11:20", on=True),
}
_REPO_ORDER = ["fail", "esc", "rev", "ans", "path", "edit"]
_ALL_ORDER = ["g1", "g2"]


def _l5_scope_chip(scope):
    return '<span class="apchip ">%s</span>' % ("This repository" if scope == "repo" else "All repositories")


def _l5_row(k):
    x = _LS[k]
    off = '' if x["on"] else '<span class="apchip dim" style="margin-bottom:4px">Off</span><br>'
    return ('<div style="color:%s">%s%s</div><div><span class="%s">%s</span><small>%s<br>%s</small></div><div><b>%s</b><small>%s</small><small>%s</small></div><div>%s</div>'
            '<div><span class="ghost" style="height:24px;font-size:11.5px;padding:0 9px" role="link" aria-label="Open this lesson">Open</span></div>'
            % ("var(--t1)" if x["on"] else "var(--t2)", off, x["text"], x["chip"], x["kind"], _l5_u(x["link"]), x["sub"], x["when"][0], x["when"][1], x["used"], _l5_scope_chip(x["scope"])))


_COLS = "minmax(0,2fr) minmax(0,1.4fr) minmax(0,1.1fr) minmax(0,.9fr) 74px"
_HEADS = '<div class="h">Lesson</div><div class="h">Learned from</div><div class="h">Learned · used</div><div class="h">Applies to</div><div class="h"></div>'


def _l5_group(title, count, line, keys):
    return ('<h5 class="t10h5">%s<span class="t10r" style="text-decoration:none">%s</span></h5>' % (title, count) + _SM % line +
            '<div class="aptb" style="grid-template-columns:%s">%s%s</div>' % (_COLS, _HEADS, "".join(_l5_row(k) for k in keys)))


def _l5_table(repo_keys, all_keys):
    n, m = len(repo_keys), len(all_keys)
    return (_l5_group("This repository · orbyn-engineering", "%d of 50" % n, "Go into briefs for work in orbyn-engineering only. A lesson here may name a path of the repository.", repo_keys) +
            _l5_group("All repositories", "%d of 20" % m, "Go into briefs in every repository on this device. They name path classes, never a path.", all_keys) +
            _SM % "When a group is full, Crew hides the oldest lesson that was never used. It never deletes one.")


def _l5_wide(h, body, overlay=""):
    return (_L5_A + "height:%dpx" % h + _L5_B + _L5_TB + _L5_EBODY + _L5_SPLIT +
            '<div class="cwsheet" style="max-width:760px;margin-top:44px">' + body + '</div></div>' + overlay + '</main></div></div></div>')


def _l5_narrow(h, body, overlay=""):
    return ('<div class="stage"><div class="app uni has-side collapsed" style="width:640px;height:%dpx">' % h + _L5_TB +
            '<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain" style="grid-template-columns:minmax(0,1fr)"><div class="split" style="grid-template-columns:minmax(0,1fr)">'
            '<div class="cwsheet" style="margin-top:44px;padding:14px">' + body + '</div></div>' + overlay + '</main></div></div></div>')


def _l5_card_narrow(k):
    x = _LS[k]
    off = '<span class="apchip dim">Off</span>' if not x["on"] else ""
    return ('<div class="t14card"><span style="color:var(--t1);font-size:12.5px;line-height:1.45">%s</span><div class="t14r">%s<span class="%s">%s</span>%s</div>'
            '<small>Learned %s, %s · %s</small><small>%s · %s</small><div style="display:flex"><span class="ghost" style="height:24px;font-size:11.5px;padding:0 9px" role="link" aria-label="Open this lesson">Open</span></div></div>'
            % (x["text"], off, x["chip"], x["kind"], _l5_scope_chip(x["scope"]), x["when"][0], x["when"][1], x["used"], _l5_u(x["link"]), x["sub"]))


# ------------------------------------------------------------------ the card and its states
def _l5_kv(x, edited):
    rows = [("Learned from", '<span class="%s">%s</span>' % (x["chip"], x["kind"])),
            ("Source", _l5_u(x["links"]) + " · " + x["sub"]),
            ("What happened", x["what"])]
    if x["fp"]:
        rows += [("Fingerprint", x["fp"]), ("Seen", "On 2 tasks of orbyn-engineering within 60 days")]
    rows += [("Learned", "%s, %s" % x["when"]),
             ("Applies to", _l5_scope_chip(x["scope"]) + ' <span style="color:var(--t3)">%s</span>' % ("orbyn-engineering" if x["scope"] == "repo" else "every repository on this device")),
             ("Edited", edited)]
    return '<div class="fbx"><h6>Where it came from</h6><div class="fkv" style="grid-template-columns:112px minmax(0,1fr)">%s</div></div>' % "".join("<span>%s</span><b>%s</b>" % r for r in rows)


def _l5_used(x):
    return ('<div class="fbx"><h6>How a lesson is used</h6><div class="fkv" style="grid-template-columns:112px minmax(0,1fr)">'
            '<span>State</span><b>%s</b><span>Used</span><b>%s</b>'
            '<span>Given to</span><b>A worker, as text in its brief, among at most 5 lessons. The text is marked as data and grants no permission</b>'
            '<span>Checked first</span><b>A secret scan and a check against the answer key, on the way in</b>'
            '<span>Never read by</span><b>The router, the verifier or the answer key. Crew is built so a lesson cannot change them</b>'
            '<span>Did it help</span><b>Not measured. Crew records each finished task with the lessons it carried; nothing reads that record yet, and the router does not</b>'
            '<span>Kept</span><b>On this device only. Nothing is written to your repository</b></div></div>'
            % ("On: goes into briefs" if x["on"] else "Off: stays here and does not go into a brief", x["used"]))


def _l5_actions(x, mode):
    b = '<span class="ghost">' + _IC % "edit" + 'Edit</span>'
    b += ('<span class="ghost">' + _IC % "pause" + 'Turn off</span>') if x["on"] else ('<span class="ghost">' + _IC % "play" + 'Turn on</span>')
    if x["scope"] == "repo":
        b += '<span class="ghost">' + _IC % "up" + 'Promote to all repositories</span>'
    b += '<span class="ghost">' + _IC % "trash" + 'Delete</span>'
    return '<div class="t13row" style="flex-wrap:wrap">%s</div>' % b


def _l5_edit_box(text, busy, bad=False):
    ring = "var(--red)" if bad else ("var(--line2)" if busy else "var(--t2)")
    return ('<div class="t12fl"><span class="t12lb">Lesson</span><div class="t12ip" role="textbox" aria-multiline="true" aria-label="Lesson text" %s style="height:auto;min-height:74px;align-items:flex-start;padding:8px 10px;'
            'font-family:var(--sans);font-size:12.5px;line-height:1.5;box-shadow:inset 0 0 0 1px %s">%s</div><span class="t12lb" style="text-align:right">%d of 300 characters</span></div>'
            % ('aria-readonly="true"' if busy else "", ring, text, len(text.replace("’", "'"))))


def _l5_banner(kind, head, msg, act):
    return ('<div role="alert" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--red-bg);color:var(--t1);font-size:12.5px;line-height:1.45">'
            '<span style="flex:none;margin-top:1px;color:var(--red)">' + _IC % "alert" + '</span><span style="display:flex;flex-direction:column;flex:1;min-width:0"><b style="font-weight:500">%s</b>'
            '<span style="color:var(--t2)">%s</span></span>%s</div>' % (head, msg, act))


def _l5_status_ok(msg):
    return '<div class="cwbn " role="status" style="margin:0;background:var(--green-bg)">' + _IC % "ok" + '<span><b>Saved.</b> %s</span></div>' % msg


_L5_EDIT_TEXT = "Ask me before changing a test’s expected value to make it pass. Say which test and why."


def _l5_card(k, mode="view", text=None, banner=""):
    x = _LS[k]
    body = _BACK + _H3 % ("Crew › Lesson", _l5_pl())
    if mode in ("view", "saved", "disabled", "promote-refused"):
        if mode == "saved":
            body += _l5_status_ok("The lesson is changed on this device. Briefs that start from now on get this text.")
        if mode == "disabled":
            body += '<div class="cwbn " role="status" style="margin:0">' + _IC % "info" + '<span><b>This lesson is off.</b> It stays here and does not go into a brief until you turn it on.</span></div>'
        body += banner
        shown = text if text is not None else x["text"]
        chip = "" if x["on"] else ' <span class="apchip dim" style="vertical-align:middle">Off</span>'
        body += '<div class="fbx"><h6>The lesson%s</h6><p style="font-size:13.5px;line-height:1.5;color:var(--t1)">%s</p></div>' % (chip, shown)
        body += _l5_actions(x, mode) + _l5_kv(x, "You, Sun 8 Nov, 09:12" if mode == "saved" else "Not edited") + _l5_used(x)
    else:
        busy = mode == "saving"
        body += banner
        body += _P % "Editing changes the lesson’s text. Saving runs the secret scan again. What it was learned from, and when, stay as they are."
        body += _l5_edit_box(text, busy, bad=(mode == "refused"))
        save = '<span class="btn" aria-busy="true" aria-disabled="true">Saving…</span>' if busy else '<span class="btn">Save</span>'
        cancel = '<span class="ghost" aria-disabled="true">Cancel</span>' if busy else '<span class="ghost">Cancel</span>'
        body += ('<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span style="color:var(--t3);font-size:12px">%s</span><span style="margin-left:auto;display:flex;gap:8px">%s%s</span></div>'
                 % ("Saving to this device." if busy else "Nothing is saved until you press Save.", cancel, save))
        body += _l5_kv(x, "Not edited")
    return body + _NOTE


def _l5_dialog(title, text, k, rows, ok, red=True):
    x = _LS[k]
    return ('<div class="cwov"><div><div class="cwdlg" style="width:600px"><h4>%s</h4><p>%s</p>'
            '<div class="fbx"><div class="fkv"><span>Lesson</span><b>%s</b>%s</div></div>'
            '<div class="ra"><span class="ghost">Cancel</span><span class="btn%s">%s</span></div></div></div></div>' % (title, text, x["text"], rows, " cwbtnred" if red else "", ok))


def _l5_delete_overlay():
    x = _LS["ans"]
    return _l5_dialog("Delete this lesson?", "This removes the lesson from this device. A brief that starts after this does not get it. The task, escape or revert it was learned from is not changed.", "ans",
                      "<span>Learned from</span><b>%s · %s</b><span>Applies to</span><b>This repository (orbyn-engineering)</b>" % (x["kind"], x["sub"]), "Delete lesson")


def _l5_promote_overlay():
    x = _LS["ans"]
    return _l5_dialog("Promote to all repositories?", "A lesson for all repositories goes into briefs in every repository on this device. Crew never promotes one by itself, and it refuses while the text names a path.", "ans",
                      "<span>Learned from</span><b>%s · %s</b><span>Now applies to</span><b>This repository (orbyn-engineering)</b><span>Would apply to</span><b>All repositories</b>" % (x["kind"], x["sub"]), "Promote lesson", red=False)


# ------------------------------------------------------------------ the list states
def _l5_list_body(repo_keys, all_keys, status="", on=True):
    return (_H3 % ("Crew › Lessons", _l5_pl()) + _TAGS + _P % _INTRO + _BANNER + _l5_use(on) + status + _l5_table(repo_keys, all_keys) + _NOTE)


def _l5_empty_body():
    trig = [("A failure that repeats", "The same checks fail the same way on 2 tasks of one repository within 60 days. Crew writes down what failed, in names it already redacts for a worker."),
            ("An escape or a revert you confirm", "You confirm an escape in the escape log, or you revert a merge. Crew writes down that a change like it went wrong, with the reason that was recorded."),
            ("A correction you type", "You answer a question a worker asked, override a decision of the lead, or edit or dismiss a finding. Crew keeps your own words. A plain “looks good” is not one.")]
    cards = "".join('<div class="t14card"><b>%s</b><small>%s</small></div>' % t for t in trig)
    return (_H3 % ("Crew › Lessons", _l5_pl()) + _TAGS + _P % _INTRO + _BANNER + _l5_use(True) +
            '<div class="fbx" role="status"><h6>Nothing learned yet</h6><p>Nothing has become a lesson on this device. A lesson is written only after one of these three things happens.</p></div>'
            '<div style="display:flex;flex-direction:column;gap:8px">%s</div>' % cards + _NOTE)


def _l5_loading_body():
    sk = '<span aria-hidden="true" style="display:block;height:14px;width:%s;border-radius:6px;background:var(--raise)"></span>'
    return (_H3 % ("Crew › Lessons", _l5_pl()) + _TAGS + _P % _INTRO + _BANNER +
            '<div role="status" aria-label="Reading lessons" style="display:flex;flex-direction:column;gap:8px;padding:4px 0">%s%s%s%s</div>' % (sk % "62%", sk % "88%", sk % "74%", sk % "80%"))


def _l5_error_body():
    return (_H3 % ("Crew › Lessons", _l5_pl()) + _TAGS + _P % _INTRO + _BANNER +
            '<div class="cwbn red" style="margin:0">' + _IC % "alert" + '<span>Can’t read the lessons. The lessons on this device can’t be read, so none is shown. Nothing was changed.</span>'
            '<span class="acts"><span class="ghost">Copy the error</span><span class="btn">Try again</span></span></div>'
            '<small style="color:var(--t3)">unreadable: the lessons on this device can’t be read</small>')


def _l5_row_frame():
    pl = ('<span style="display:inline-flex;gap:6px;align-items:center"><span class="cwpv" style="height:16px;vertical-align:middle;white-space:nowrap" title="%s">Planned</span>'
          '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px" aria-disabled="true">Open Lessons</span></span>' % _L5_WHY)
    rows = ('<div class="setrow"><div><b>Escapes</b><small>Every revert, and every bug found after a merge that you don’t revert, is a possible escape. You confirm it; from a confirmed escape you can ask Crew to propose a check. Nothing runs until you accept it.</small></div>'
            '<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap"><span class="ghost" style="height:26px;font-size:12px;padding:0 10px">Open</span></span></div>'
            '<div class="setrow"><div><b>Lessons</b><small>What Crew has learned on this device from a failure that repeated, an escape or a revert you confirmed, and your corrections. You can read, edit, turn off, promote and delete each one, and turn lessons off for a repository.</small></div>' + pl + '</div>'
            '<div class="setrow"><div><b>Independent oracle</b><small>Who writes the answer key (an engine other than the builder) and whether a mutation gate checks that the key can catch a break.</small></div>'
            '<span style="display:inline-flex;gap:6px;align-items:center"><span class="cwpv" style="height:16px;vertical-align:middle;white-space:nowrap" title="Planned: no code reads or writes the Independent oracle; the Open button is drawn disabled and opens nothing">Planned</span>'
            '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px;opacity:.6" aria-disabled="true">Open Independent oracle</span></span></div>')
    return _l5_wide(560, '<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew<span class="cwpv">Preview</span></h3><div class="cwdlgx">' + rows + '</div>')


# ------------------------------------------------------------------ the sections
_P0 = "Planned, not built: "
_RULES = ("A lesson is data in a brief, never an input to routing or checking. crates/orbyn-core/src/crew/README.md, Rules to keep: the router’s inputs are the brief and this machine’s own configuration, a brief has no field for the answer key, "
          "messages and facts pass the secret scan and the answer-key check on the way in, and the verifier is code. Crew is built to add the lessons after those checks, as a block marked as data, and a test is meant to prove the key, the route, the lease and the checks are the same with and without them. ")
_SAMPLE = "Sample data: the repository, tasks, escapes, reverts, lessons, counts and dates are examples. "
_NEW = []


# frame heights, from the rendered content (the settings list on the left needs about 820 px)
_L5_H = {"lessons-settings-row": 820, "lessons-list": 1510, "lessons-use-off": 1510, "lessons-empty": 820, "lessons-loading": 820, "lessons-error": 820, "lessons-card": 830,
         "lessons-from-escape": 820, "lessons-from-revert": 820, "lessons-from-correction": 820, "lessons-disabled": 820, "lessons-edit": 820, "lessons-edit-saving": 820,
         "lessons-edit-error": 820, "lessons-edit-refused": 820, "lessons-edit-saved": 820, "lessons-promote-confirm": 820, "lessons-promote-refused": 860,
         "lessons-delete-confirm": 820, "lessons-deleted": 1480, "lessons-list-narrow": 1740, "lessons-edit-narrow": 640}


def _l5_add(id_, title, desc, stage):
    stage, n = _re_l5.subn(r'height:\d+px', "height:%dpx" % _L5_H[id_], stage, count=1)
    assert n == 1
    _NEW.append((_L5_GROUP, id_, title, desc, stage))


_l5_add("lessons-settings-row", "Settings › Crew: the Lessons row (Planned)",
        _P0 + "the Lessons row and its page. Lessons are one more page of Settings › Crew, entered like the others: a row with its sentence and an Open button, no value drawn from a project. CrewSettings.tsx routes each page by crewPage, "
        "so Lessons adds a route and a row and no top-level destination, Crew tab or sidebar entry. The row sits after Escapes, the page it follows from; the position is a proposal for Engineering 1. The Open button is drawn beside the Planned pill because nothing opens yet. "
        "The other two rows are drawn as in settings-crew. " + _SAMPLE + _L5_SRC, _l5_row_frame())

_l5_add("lessons-list", "Settings › Crew › Lessons: the list (Planned)",
        _P0 + "the Lessons page. It lists what Crew has learned on this device, grouped by where each lesson applies: This repository (the project in the chip) and All repositories, each with its count against the cap (50 and 20). A row has the text, where it came from "
        "(a failure that repeated, a confirmed escape, a revert or your correction, linking to the task, escape or revert), when it was learned, how often it was used (uses and last used are in the stored shape) and a scope chip; Open shows the card. "
        "One row is Off (turned off by you): it stays and goes into no brief. At the top, the per-repository “Use lessons” switch (on by default under Preview). The banner says what a lesson is. " + _RULES +
        "When a group is full Crew hides the oldest lesson that was never used and never deletes one; where a hidden lesson is read is an open question for Engineering 2. " + _SAMPLE + _L5_SRC,
        _l5_wide(1560, _l5_list_body(_REPO_ORDER, _ALL_ORDER)))

_l5_add("lessons-use-off", "Settings › Crew › Lessons: lessons turned off for a repository (Planned)",
        _P0 + "the list with the “Use lessons” switch off for orbyn-engineering: the briefs for this repository get no lesson, the lessons already learned are kept and can still be read, edited and deleted. "
        "Whether the switch also stops Crew from learning here, and whether it silences the All repositories lessons for this repository, are open questions for Engineering 2; the frame claims the first answer only (a brief gets none). " + _SAMPLE + _L5_SRC,
        _l5_wide(1560, _l5_list_body(_REPO_ORDER, _ALL_ORDER, on=False)))

_l5_add("lessons-empty", "Settings › Crew › Lessons: nothing learned yet (Planned)",
        _P0 + "the empty Lessons page. It says nothing has been learned on this device and lists the three things that write a lesson: a failure that repeats (2 tasks of one repository within 60 days), an escape or a revert you confirm, and a correction you type (an answer, an override, or an edited or dismissed finding). "
        "No button adds a lesson from nothing: the ruled row in docs/crew.md lists see, edit, turn off, delete and promote only, while Engineering 2’s note also lists “add a lesson by hand” among the writes (open question). " + _SAMPLE + _L5_SRC,
        _l5_wide(960, _l5_empty_body()))

_l5_add("lessons-loading", "Settings › Crew › Lessons: reading the lessons (Planned)",
        _P0 + "the Lessons page while the lessons are read from this device: the head and the banner stay, three grey lines stand where the rows will be, and no control that changes anything is drawn. " + _SAMPLE + _L5_SRC, _l5_wide(620, _l5_loading_body()))

_l5_add("lessons-error", "Settings › Crew › Lessons: can’t read the lessons (Planned)",
        _P0 + "the Lessons page when the read fails: one red banner says the lessons can’t be read and nothing was changed; Try again reads once more and Copy the error copies the line under it. No lesson is drawn, because an old list could show one you deleted. " + _SAMPLE + _L5_SRC,
        _l5_wide(620, _l5_error_body()))

_l5_add("lessons-card", "A lesson: learned from a repeated failure (Planned)",
        _P0 + "a lesson’s card, opened from a row (Back to Lessons returns to the list). It shows the full text, where it came from, when it was learned and where it applies, how it is used, and Edit, Turn off, Promote to all repositories and Delete. "
        "A repeated-failure lesson also shows the fingerprint the loop guard compared (README: the failing checks, how each ended and the names of what failed, never the output) and that it was seen on 2 tasks within 60 days. The text is built from names Crew already redacts for a worker. "
        "The fingerprint is for you; a brief gets the lesson’s text only. A test’s name in the fingerprint line is an open question for Engineering 2, because the answer-key check must not let the key’s text through. "
        "“Did it help” reads Not measured: Crew records each finished task with the lessons it carried (EvalHistory) and nothing reads that record yet. " + _SAMPLE + _L5_SRC, _l5_wide(1180, _l5_card("fail")))

_l5_add("lessons-from-escape", "A lesson: learned from a confirmed escape (Planned)",
        _P0 + "a lesson’s card when the source is an escape you confirmed. The source link names the escape as the escape log does and opens it. The lesson is written after you confirm, never from a possible escape, which the log counts apart. "
        "The text is the escape’s own recorded reason. Editing or deleting the lesson changes nothing on the escape. " + _SAMPLE + _L5_SRC, _l5_wide(1150, _l5_card("esc")))

_l5_add("lessons-from-revert", "A lesson: learned from a revert (Planned)",
        _P0 + "a lesson’s card when the source is a merge that was reverted. The design note names a revert a person made as the trigger; whether a revert Crew made after main broke writes one too is an open question for Engineering 2. This frame is a revert by you. " + _SAMPLE + _L5_SRC,
        _l5_wide(1150, _l5_card("rev")))

_l5_add("lessons-from-correction", "A lesson: learned from your correction, for all repositories (Planned)",
        _P0 + "a lesson’s card when the source is your correction (an answer, an override, or an edited or dismissed finding), here promoted to All repositories by you. It has no Promote action, because it already applies everywhere, "
        "and it names path classes only. The words are yours, capped at 300 characters and scanned. Whether a promoted lesson can be moved back to one repository is not in the design, so no action is drawn: open question for Engineering 2. " + _SAMPLE + _L5_SRC,
        _l5_wide(1130, _l5_card("g2")))

_l5_add("lessons-disabled", "A lesson: turned off (Planned)",
        _P0 + "a lesson you turned off: it stays on the page with an Off chip and a line saying it goes into no brief; Turn on puts it back. A turned-off lesson is kept as it is and is never deleted by Crew. " + _SAMPLE + _L5_SRC,
        _l5_wide(1190, _l5_card("edit", "disabled")))

_l5_add("lessons-edit", "A lesson: editing the text (Planned)",
        _P0 + "editing in place on the card: the text becomes a box with its count against the 300-character cap, and Save and Cancel. Saving marks the lesson as edited by you and runs the secret scan again. What it was learned from, and when, cannot be edited. "
        "Where a lesson applies is not a choice here: widening it is Promote, a separate action with its own confirmation (lessons-promote-confirm). " + _SAMPLE + _L5_SRC, _l5_wide(980, _l5_card("ans", "edit", text=_L5_EDIT_TEXT)))

_l5_add("lessons-edit-saving", "A lesson: saving the edit (Planned)",
        _P0 + "the card while the edit is sent: the box stays as typed, both buttons are inert and Save reads Saving…; the line beside them says it is saving to this device. The pending label is not dimmed, because it is the text that says what is happening. " + _SAMPLE + _L5_SRC,
        _l5_wide(980, _l5_card("ans", "saving", text=_L5_EDIT_TEXT)))

_l5_add("lessons-edit-error", "A lesson: the edit could not be saved (Planned)",
        _P0 + "the card when a save fails because the service can’t be reached: one red banner says so and that your changes are still here; Try again sends the same text once more. When the service refuses with its own message, that message is shown here verbatim, as Settings › Crew does for the worker provider. " + _SAMPLE + _L5_SRC,
        _l5_wide(1060, _l5_card("ans", "error", text=_L5_EDIT_TEXT,
                                banner=_l5_banner("e", "Can’t save the lesson", "Check that the Orbyn service is running. Your changes are still here, and nothing was saved.", '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px;flex:none">Try again</span>'))))

_l5_add("lessons-edit-refused", "A lesson: the secret scan refused the edit (Planned)",
        _P0 + "the card when the secret scan refuses the edited text. The design note says an edit re-runs the scan; the wording of the refusal is a proposal, and the service’s own words win when it is built. The box keeps what you typed and is outlined red, and nothing was saved. "
        "What happens when a lesson fails the scan or the answer-key check later, on its way into a brief (the block left out, or the start refused), is not in the note, so no held or redacted lesson is drawn: open question for Engineering 2. " + _SAMPLE + _L5_SRC,
        _l5_wide(1060, _l5_card("ans", "refused", text="Ask me before changing a test’s expected value. The token is sk-live-xxxxxxxxxxxx.",
                                banner=_l5_banner("e", "Can’t save the lesson", "It looks like it contains a secret, so it was not saved. Take the secret out and save again. Your text is still here.", ""))))

_l5_add("lessons-edit-saved", "A lesson: saved (Planned)",
        _P0 + "the card after a successful save: a green line says it is saved on this device, the text is the new one and Edited names you with the time. What it was learned from, and when, are unchanged. "
        "“From now on” is all the line claims: whether a brief already running keeps what it was given is an open question for Engineering 2. " + _SAMPLE + _L5_SRC, _l5_wide(1210, _l5_card("ans", "saved", text=_L5_EDIT_TEXT)))

_l5_add("lessons-promote-confirm", "A lesson: promote to all repositories asks first (Planned)",
        _P0 + "the confirmation over the card when you press Promote to all repositories. Only a person promotes; Crew never does it by itself. A lesson for all repositories goes into briefs in every repository on this device, so the dialog says that and shows what changes. "
        "The button is the plain one, not red: nothing is lost. " + _SAMPLE + _L5_SRC, _l5_wide(1180, _l5_card("ans"), _l5_promote_overlay()))

_l5_add("lessons-promote-refused", "A lesson: promotion refused while the text names a path (Planned)",
        _P0 + "the card after Promote is refused: a lesson for all repositories names path classes only, never a path, so a lesson that names one (here web/nav/redirect.ts) is refused until you edit the text. The banner says so and offers Edit. "
        "The wording is a proposal; the rule is the lead’s ruling for KC5. " + _SAMPLE + _L5_SRC,
        _l5_wide(1190, _l5_card("path", "promote-refused",
                                banner=_l5_banner("e", "Can’t promote this lesson", "It names the path web/nav/redirect.ts, and a lesson for all repositories may name a path class, never a path. Edit the text, then promote it.", '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px;flex:none">Edit</span>'))))

_l5_add("lessons-delete-confirm", "A lesson: delete asks first (Planned)",
        _P0 + "the delete confirmation over the card, in the dialog the Crew pages use for a removal: a title with the question, one sentence of what happens, the lesson and where it came from, Cancel and a red Delete lesson. "
        "It removes the lesson from this device and does not change the task, escape or revert it came from. Whether the same failure may write the lesson again after a delete (the fingerprint is the dedupe key), and whether a delete can be undone, are open questions for Engineering 2, so the dialog claims neither. " + _SAMPLE + _L5_SRC,
        _l5_wide(1180, _l5_card("ans"), _l5_delete_overlay()))

_l5_add("lessons-deleted", "Settings › Crew › Lessons: after a delete (Planned)",
        _P0 + "the list after Delete lesson: the page returns to the list, one line says the lesson is deleted, and the row is gone. The repository group counts five of 50. " + _SAMPLE + _L5_SRC,
        _l5_wide(1560, _l5_list_body([k for k in _REPO_ORDER if k != "ans"], _ALL_ORDER,
                                     '<div class="cwbn " role="status" style="margin:0">' + _IC % "ok" + '<span><b>Lesson deleted.</b> It is removed from this device.</span></div>')))

_l5_add("lessons-list-narrow", "Settings › Crew › Lessons in a narrow window (640 px) (Planned)",
        _P0 + "the Lessons page below 640 px, where the settings list is behind the sidebar toggle. The switch stays on top, and the table becomes one card per lesson: the text, the Off, source and scope chips, when it was learned and used, the link to its source and Open. The groups keep their headings. " + _SAMPLE + _L5_SRC,
        _l5_narrow(2820, _H3 % ("Crew › Lessons", _l5_pl()) +
                   '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>' + _REPO + '</div>' + _P % _INTRO + _BANNER + _l5_use(True) +
                   '<h5 class="t10h5">This repository · orbyn-engineering<span class="t10r" style="text-decoration:none">6 of 50</span></h5>' + "".join(_l5_card_narrow(k) for k in _REPO_ORDER) +
                   '<h5 class="t10h5">All repositories<span class="t10r" style="text-decoration:none">2 of 20</span></h5>' + "".join(_l5_card_narrow(k) for k in _ALL_ORDER) + _NOTE))

_l5_add("lessons-edit-narrow", "A lesson: editing in a narrow window (640 px) (Planned)",
        _P0 + "the edit state below 640 px: the same box, count and buttons in one column. " + _SAMPLE + _L5_SRC, _l5_narrow(1330, _l5_card("ans", "edit", text=_L5_EDIT_TEXT)))

# ------------------------------------------------------------------ checks and insertion
_L5_IDS = [s[1] for s in _NEW]
_L5_COUNT = 22
assert len(_L5_IDS) == _L5_COUNT and len(set(_L5_IDS)) == _L5_COUNT, (len(_L5_IDS), _L5_IDS)
assert all(i.startswith("lessons-") for i in _L5_IDS)
assert not (set(_L5_IDS) & {s[1] for s in _L5_SNAP}), "fix_crew_g5_lessons: an id already exists"


class _Bal(_HP_l5):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.st, self.bad = [], 0

    def handle_starttag(self, t, a):
        if t in ("div", "span"):
            self.st.append(t)

    def handle_endtag(self, t):
        if t in ("div", "span"):
            if self.st and self.st[-1] == t:
                self.st.pop()
            else:
                self.bad += 1


for _g, _i, _t, _d, _s in _NEW:
    _b = _Bal()
    _b.feed(_s)
    assert not _b.st and not _b.bad, ("fix_crew_g5_lessons: unbalanced", _i, _b.st[-3:], _b.bad)
    assert "—" not in _s + _d + _t and "G5" not in _d, _i

SECTIONS.extend(_NEW)
assert SECTIONS[:_L5_N0] == _L5_SNAP and len(SECTIONS) == _L5_N0 + _L5_COUNT
assert len({s[1] for s in SECTIONS}) == len(SECTIONS)
print("crew KC5 lessons: added %d sections (%s .. %s); %d screens" % (len(_NEW), _L5_IDS[0], _L5_IDS[-1], len(SECTIONS)))
