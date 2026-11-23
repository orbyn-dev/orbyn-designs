"""Crew KC5 Lessons, the lead's rulings (pass 139; docs/crew.md "Kiro Crew features" row KC5, docs/parity.md row M25). Builds on fix_crew_g5_lessons.py (22 frames, #499).
Ideas only from Kiro Crew's docs (Apache-2.0); nothing copied. Every frame stays Planned: nothing stores, reads or serves a lesson.

Rulings applied (final, from the lead):
 1. Lessons are added to the brief AFTER routing. The router and the score never read them. KC5 only records EvalHistory samples; nothing reads them yet, so "Did it help" is Not measured.
 2. A lesson with a secret is never stored: it is refused when written. There is no held or redacted state. At crew_start only the answer-key check can fail a lesson: it is left out of that one
    brief, the task starts without it, and its card says "Left out of 1 brief: it matched that task's checks." (new frame lessons-left-out).
 3. Delete is final after a 10 s Undo toast (new frame lessons-deleted-undo). The fingerprint is remembered so the same failure does not write the lesson again. A promoted lesson can be moved back to
    one repository (a person action; new frame lessons-move-back-confirm).
 4. The per-repository switch stops lessons reaching that repository's briefs, this repository's and All repositories alike; learning keeps writing them.
 5. Refusal wording, exactly: "Not saved: this looks like it holds a secret. Edit it and save again."
 Also: "Add a lesson" by hand (lessons-add, -add-error, -add-saved); cap-hidden lessons are read under a "Hidden (over 50)" filter, never deleted (lessons-hidden); a test name and a repo-relative path may
 appear in a fingerprint line, an absolute path never; a revert Crew made itself writes no lesson until a person confirms it as an escape.

Executed by crew.py (exec in its namespace, after fix_crew_g5_lessons.py, before build()), so it edits SECTIONS and uses g5's builders (_l5_*). Idempotent: crew.py rebuilds the page from its sources on every
run; every replacement asserts the text it replaces and how often it occurs; the script asserts that exactly the sections it names changed, that the 7 new ids did not exist, that every other section is equal
before and after, that the order of the old ids is unchanged and that every new stage balances its div and span tags. Alone: python3 kit/fix_crew_pass_139_kc5_rulings.py
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

import re as _re_k
from html.parser import HTMLParser as _HP_k

_K_BEFORE = list(SECTIONS)
_K_OLD_IDS = [s[1] for s in _K_BEFORE]
_K_NEW_IDS = ["lessons-hidden", "lessons-left-out", "lessons-add", "lessons-add-error", "lessons-add-saved", "lessons-move-back-confirm", "lessons-deleted-undo"]
_K_CHANGED = {}          # id -> list of what changed
assert not (set(_K_NEW_IDS) & set(_K_OLD_IDS)), "kc5 rulings: a new id already exists"
assert all(("lessons-" + x) in _K_OLD_IDS for x in ("list", "card", "deleted")), "kc5 rulings: g5 frames missing"


def _k_idx(i):
    for n, s in enumerate(SECTIONS):
        if s[1] == i:
            return n
    raise AssertionError(("kc5 rulings: no section", i))


def _k_sub(s, old, new, count=1, what=""):
    assert s.count(old) == count, ("kc5 rulings replace", what, s.count(old), count, old[:110])
    return s.replace(old, new)


def _k_edit(i, stage=None, desc=None, note=""):
    n = _k_idx(i)
    g, sid, t, d, s = SECTIONS[n]
    if stage is not None:
        s = stage(s)
    if desc is not None:
        d = desc
    SECTIONS[n] = (g, sid, t, d, s)
    _K_CHANGED.setdefault(i, []).append(note)


def _k_height(s, h):
    s2, n = _re_k.subn(r'height:\d+px', "height:%dpx" % h, s, count=1)
    assert n == 1
    return s2


# ------------------------------------------------------------------ shared pieces (text from the g5 builders, so a change here is exact)
_K_SRC = _L5_SRC + " Lead’s KC5 rulings applied (pass 139)."

_K_INTRO = ('What Crew has learned on this device. A lesson comes from a failure that repeated, an escape or a revert you confirmed, or something you typed as a correction, '
            'or you add one by hand. You can read, edit, turn off, promote, move back and delete each one.')
assert _INTRO.endswith("You can read, edit, turn off, promote and delete each one.") and "something you typed as a correction. " in _INTRO

_K_BANNER = ('<div class="cwbn " style="margin:0">' + _IC % "info" + '<span><b>Lessons are data, not rules.</b> A worker gets at most 5 of them as text added to its brief after the route is chosen. '
             'A lesson that matches a task’s checks is left out of that brief. Crew is built so the router, the score, the verifier, the answer key, a lease, a budget and the checks never read one.</span></div>')
assert _BANNER.startswith('<div class="cwbn " style="margin:0">') and "after a secret scan and a check against the answer key" in _BANNER


def _k_use(on):
    return ('<div class="cwdlgx"><div class="setrow"><div><b>Use lessons in orbyn-engineering</b><small>%s</small></div>%s</div></div>' %
            ("When it is on, a brief for this repository gets its active lessons first, then the ones for all repositories, newest first, at most 5 and 1,500 characters. "
             "Turning it off stops both from reaching its briefs; Crew keeps learning and writing lessons here." if on else
             "It is off, so no lesson reaches a brief for this repository, neither its own nor the ones for all repositories. Crew keeps learning and writing lessons here, "
             "and you can still read, edit and delete them. Turn it on and they go into briefs again.", _l5_sw(on)))


def _k_filter(sel, n):
    on = ' class="on"'
    return ('<span class="segx" role="radiogroup" aria-label="Show"><span role="radio" aria-checked="%s"%s>All lessons</span>'
            '<span role="radio" aria-checked="%s"%s>Hidden (over 50) · %d</span></span>' % ("false" if sel == "hidden" else "true", "" if sel == "hidden" else on,
                                                                                        "true" if sel == "hidden" else "false", on if sel == "hidden" else "", n))


_K_ADD_BTN = '<span class="btn" style="height:26px;font-size:12px">' + _IC % "plus" + 'Add a lesson</span>'


def _k_ctrl(sel="all", n=0, filt=True):
    return ('<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">%s<span style="margin-left:auto">%s</span></div>' % (_k_filter(sel, n) if filt else "", _K_ADD_BTN))


_K_H5 = '<h5 class="t10h5">This repository · orbyn-engineering'
_K_CAP_OLD = "When a group is full, Crew hides the oldest lesson that was never used. It never deletes one."
_K_CAP_NEW = "When a group is full, Crew hides the oldest lesson that was never used. It never deletes one. Read the hidden ones under Hidden (over 50)."

# the "How a lesson is used" box
_K_USED_SUBS = [
    ('<span>Given to</span><b>A worker, as text in its brief, among at most 5 lessons. The text is marked as data and grants no permission</b>',
     '<span>Given to</span><b>A worker, as text added to its brief after the route is chosen, among at most 5 lessons. The text is marked as data and grants no permission</b>'),
    ('<span>Checked first</span><b>A secret scan and a check against the answer key, on the way in</b>',
     '<span>Checked</span><b>For secrets when it is written, so a lesson with a secret is never saved. Against the answer key when a task starts: a lesson that matches the task’s checks is left out of that brief</b>'),
    ('<span>Never read by</span><b>The router, the verifier or the answer key. Crew is built so a lesson cannot change them</b>',
     '<span>Never read by</span><b>The router, the score, the verifier or the answer key. Lessons are added after routing, and Crew is built so a lesson cannot change them</b>'),
    ('<span>Did it help</span><b>Not measured. Crew records each finished task with the lessons it carried; nothing reads that record yet, and the router does not</b>',
     '<span>Did it help</span><b>Not measured. Crew records an EvalHistory sample for each finished task with the lessons it carried; nothing reads these samples yet</b>'),
]


def _k_used_html(old):
    for a, b in _K_USED_SUBS:
        old = _k_sub(old, a, b, 1, "used box")
    return old


# ------------------------------------------------------------------ 1. text-level edits of the 22 frames
_K_USEDKEYS = {k: _l5_used(_LS[k]) for k in _LS}


def _k_used_stage(s):
    hits = {v for v in _K_USEDKEYS.values() if v in s}
    assert len(hits) == 1, ("kc5 rulings: used box", len(hits))
    old = hits.pop()
    return _k_sub(s, old, _k_used_html(old), 1, "used box in stage")


def _k_page_text(s, use_on=None, with_table=False, what=""):
    s = _k_sub(s, _INTRO, _K_INTRO, 1, what + " intro")
    s = _k_sub(s, _BANNER, _K_BANNER, 1, what + " banner")
    if use_on is not None:
        s = _k_sub(s, _l5_use(use_on), _k_use(use_on), 1, what + " switch")
    return s


_K_BACK = '<div style="display:flex">'  # marker only
_K_BASE_HEIGHT = {}

# frames that hold the used box
_K_CARDS = [s[1] for s in SECTIONS if s[1].startswith("lessons-") and "<h6>How a lesson is used</h6>" in s[4]]
assert len(_K_CARDS) == 9, _K_CARDS

# the old texts of the frames that change are rebuilt below; nothing is edited by hand in the HTML file.
_K_IDS_DESC = {}

_P0k = "Planned, not built: "
_K_RULES = ("Lessons are added to the brief after routing: the route is chosen first, from the brief without them, and the router and the score never read one. KC5 only records an EvalHistory sample for each finished task "
            "with the lessons it carried; nothing reads these samples yet, so “Did it help” reads Not measured. crates/orbyn-core/src/crew/README.md, Rules to keep: the router’s inputs are the brief and this machine’s own configuration, "
            "a brief has no field for the answer key, messages and facts pass the secret scan and the answer-key check on the way in, and the verifier is code. A test is meant to prove the key, the route, the lease and the checks "
            "are the same with and without lessons. ")

# ---- settings row
_k_edit("lessons-settings-row", stage=lambda s: _k_sub(s, "You can read, edit, turn off, promote and delete each one, and turn lessons off for a repository.",
        "You can add one by hand, and read, edit, turn off, promote, move back and delete each one. Turning lessons off for a repository stops them reaching its briefs.", 1, "settings row"),
        desc=None, note="row text: add by hand, move back, what the repository switch does")

# ---- list
_K_LIST_H = 1600


def _k_list_stage(s):
    s = _k_page_text(s, True, what="list")
    s = _k_sub(s, _K_H5, _k_ctrl("all", 0) + _K_H5, 1, "list ctrl")
    s = _k_sub(s, _K_CAP_OLD, _K_CAP_NEW, 1, "list cap line")
    return _k_height(s, _K_LIST_H)


_k_edit("lessons-list", stage=_k_list_stage, desc=(
    _P0k + "the Lessons page. It lists what Crew has learned on this device, grouped by where each lesson applies: This repository (the project in the chip) and All repositories, each with its count against the cap (50 and 20). "
    "A row has the text, where it came from (a failure that repeated, a confirmed escape, a revert, your correction or a lesson you added by hand, linking to the task, escape or revert), when it was learned, how often it was used "
    "(uses and last used are in the stored shape) and a scope chip; Open shows the card. One row is Off (turned off by you): it stays and goes into no brief. Above the groups, the filter (All lessons, and Hidden (over 50), none here) "
    "and the Add a lesson button (lessons-add). At the top, the per-repository “Use lessons” switch (on by default under Preview): turned off, it stops lessons reaching that repository’s briefs, this repository’s and All repositories alike, "
    "and Crew keeps learning and writing them (lessons-use-off). When a group is full Crew hides the oldest lesson that was never used and never deletes one; they are read under Hidden (over 50) (lessons-hidden). " +
    _K_RULES + _SAMPLE + _K_SRC), note="banner, intro, switch text, filter and Add a lesson, hidden line; caption")


# ---- use-off
def _k_useoff_stage(s):
    s = _k_page_text(s, False, what="use-off")
    s = _k_sub(s, _K_H5, _k_ctrl("all", 0) + _K_H5, 1, "use-off ctrl")
    s = _k_sub(s, _K_CAP_OLD, _K_CAP_NEW, 1, "use-off cap line")
    return _k_height(s, _K_LIST_H)


_k_edit("lessons-use-off", stage=_k_useoff_stage, desc=(
    _P0k + "the list with the “Use lessons” switch off for orbyn-engineering: no lesson reaches a brief for this repository, neither its own nor the All repositories ones, and the lessons already learned stay here and can still be read, "
    "edited and deleted. The switch stops lessons reaching briefs and nothing else: Crew keeps learning and writing lessons for this repository, so turning the switch on again finds them, and the switch’s text says so. "
    "Another repository has its own switch. Lessons are added after routing, so the switch never changes the route (README, Rules to keep). " + _SAMPLE + _K_SRC), note="switch text and caption: stops delivery only, learning continues")


# ---- empty
def _k_empty_stage(s):
    s = _k_page_text(s, True, what="empty")
    s = _k_sub(s, '<div class="fbx" role="status"><h6>Nothing learned yet</h6>', _k_ctrl("all", 0, filt=False) + '<div class="fbx" role="status"><h6>Nothing learned yet</h6>', 1, "empty ctrl")
    s = _k_sub(s, "A lesson is written only after one of these three things happens.", "Crew writes a lesson only after one of these three things happens. You can also add one by hand.", 1, "empty line")
    return _k_height(s, 860)


_k_edit("lessons-empty", stage=_k_empty_stage, desc=(
    _P0k + "the empty Lessons page. It says nothing has been learned on this device and lists the three things that write a lesson: a failure that repeats (2 tasks of one repository within 60 days), an escape or a revert you confirm, "
    "and a correction you type (an answer, an override, or an edited or dismissed finding). The fourth way is yours: Add a lesson (lessons-add) writes one by hand, so the page does not need a task to start. " + _SAMPLE + _K_SRC),
    note="Add a lesson button and one sentence; caption (add by hand exists)")


# ---- loading, error
for _i in ("lessons-loading", "lessons-error"):
    _k_edit(_i, stage=lambda s, _i=_i: _k_page_text(s, None, what=_i), note="banner and intro text")

# ---- cards: the used box on every card
for _i in _K_CARDS:
    _k_edit(_i, stage=_k_used_stage, note="How a lesson is used: after routing, checked, never read by, Did it help (EvalHistory, nothing reads it)")

# ---- card: fingerprint with a repo-relative path
_k_edit("lessons-card", stage=lambda s: _k_sub(s, "what failed: redirect.test.ts › keeps next inside the app", "what failed: web/nav/redirect.test.ts › keeps next inside the app", 1, "fingerprint"),
        desc=(_P0k + "a lesson’s card, opened from a row (Back to Lessons returns to the list). It shows the full text, where it came from, when it was learned and where it applies, how it is used, and Edit, Turn off, Promote to all repositories and Delete. "
              "A repeated-failure lesson also shows the fingerprint the loop guard compared (README: the failing checks, how each ended and the names of what failed, never the output) and that it was seen on 2 tasks within 60 days. "
              "The text is built from names Crew already redacts for a worker. The fingerprint line may show a test’s name and a repo-relative path (here web/nav/redirect.test.ts), never an absolute path; this is the lead’s ruling for KC5. "
              "The fingerprint is for you; a brief gets the lesson’s text only. “Did it help” reads Not measured: Crew records an EvalHistory sample for each finished task with the lessons it carried, nothing reads these samples yet and the "
              "router does not, because lessons are added after routing. " + _SAMPLE + _K_SRC),
        note="fingerprint shows a repo-relative path; caption: test name and path ruled, Did it help")

_k_edit("lessons-from-escape", desc=(
    _P0k + "a lesson’s card when the source is an escape you confirmed. The source link names the escape as the escape log does and opens it. The lesson is written after you confirm, never from a possible escape, which the log counts apart. "
    "That includes a revert Crew made itself: it writes no lesson, and the lesson here exists because you confirmed the escape on Sat 7 Nov, 15:40 (lessons-from-revert). The text is the escape’s own recorded reason. "
    "Editing or deleting the lesson changes nothing on the escape. " + _SAMPLE + _K_SRC), note="caption: a Crew revert writes no lesson until you confirm the escape")

_k_edit("lessons-from-revert", stage=lambda s: _k_sub(
    s, "You reverted this merge on Fri 30 Oct, 11:05. The text is the reason that was recorded with the revert.",
    "You reverted this merge on Fri 30 Oct, 11:05. The text is the reason that was recorded with the revert. A revert you make is a source; a revert Crew makes itself writes no lesson until you confirm it as an escape.", 1, "revert what"),
    desc=(_P0k + "a lesson’s card when the source is a revert a person made. The rule: a lesson’s source is an escape a person confirmed or a revert a person made. A revert Crew made itself after main broke writes no lesson; "
          "it can become one only when you confirm it as an escape in the escape log (lessons-from-escape). This frame is a revert by you, and the card says the rule in its “What happened” line. " + _SAMPLE + _K_SRC),
    note="What happened line states the rule; caption: person-made revert or person-confirmed escape only")

_K_G2_ACT_OLD = '<span class="ghost">' + _IC % "pause" + 'Turn off</span><span class="ghost">' + _IC % "trash" + 'Delete</span>'
_K_G2_ACT_NEW = ('<span class="ghost">' + _IC % "pause" + 'Turn off</span><span class="ghost">' + _IC % "down" + 'Move back to one repository</span>'
                 '<span class="ghost">' + _IC % "trash" + 'Delete</span>')


def _k_g2_stage(s):
    return _k_sub(s, _K_G2_ACT_OLD, _K_G2_ACT_NEW, 1, "g2 actions")


_k_edit("lessons-from-correction", stage=_k_g2_stage, desc=(
    _P0k + "a lesson’s card when the source is your correction (an answer, an override, or an edited or dismissed finding), here promoted to All repositories by you. It has no Promote action, because it already applies everywhere, "
    "and it names path classes only. Instead it has Move back to one repository, a person action with its own confirmation (lessons-move-back-confirm); Crew never moves one by itself. "
    "The words are yours, capped at 300 characters and scanned for secrets when written. " + _SAMPLE + _K_SRC), note="Move back to one repository action; caption")

_k_edit("lessons-edit", desc=(
    _P0k + "editing in place on the card: the text becomes a box with its count against the 300-character cap, and Save and Cancel. Saving marks the lesson as edited by you and runs the secret scan again. "
    "What it was learned from, and when, cannot be edited. Where a lesson applies is not a choice here: widening it is Promote and narrowing it is Move back to one repository, two separate person actions "
    "with their own confirmations (lessons-promote-confirm, lessons-move-back-confirm). " + _SAMPLE + _K_SRC), note="caption only: Move back named (stage unchanged)")

# ---- refusal wording
_K_REFUSAL = 'Not saved: this looks like it holds a secret. Edit it and save again.'


def _k_refusal_banner():
    return ('<div role="alert" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--red-bg);color:var(--t1);font-size:12.5px;line-height:1.45">'
            '<span style="flex:none;margin-top:1px;color:var(--red)">' + _IC % "alert" + '</span><span style="flex:1;min-width:0"><b style="font-weight:500">Not saved:</b> this looks like it holds a secret. Edit it and save again.</span></div>')


_K_REF_OLD = _l5_banner("e", "Can’t save the lesson", "It looks like it contains a secret, so it was not saved. Take the secret out and save again. Your text is still here.", "")
_k_edit("lessons-edit-refused", stage=lambda s: _k_sub(s, _K_REF_OLD, _k_refusal_banner(), 1, "refusal"), desc=(
    _P0k + "the card when the secret scan refuses the edited text, in the lead’s exact words: “" + _K_REFUSAL + "” The box keeps what you typed and is outlined red, and nothing was saved. A lesson with a secret is never stored: "
    "it is refused when it is written (an edit here, or Add a lesson), so there is no held or redacted lesson. At crew_start the only check that can fail a lesson is the answer-key check, and then the lesson is left out of that one brief "
    "(lessons-left-out). " + _SAMPLE + _K_SRC), note="refusal wording exact; caption: never stored, no held or redacted state")

# ---- promote
_k_edit("lessons-promote-confirm", desc=(
    _P0k + "the confirmation over the card when you press Promote to all repositories. Only a person promotes; Crew never does it by itself. A lesson for all repositories goes into briefs in every repository on this device, "
    "so the dialog says that and shows what changes. A promoted lesson can be moved back to one repository, also only by a person (lessons-move-back-confirm), so the choice is not a trap. "
    "The button is the plain one, not red: nothing is lost. " + _SAMPLE + _K_SRC), note="caption only: Promote / Move back to one repository (stage unchanged)")

# ---- delete, deleted
_K_DEL_OLD = _l5_delete_overlay()
_x = _LS["ans"]
_K_DEL_NEW = _l5_dialog("Delete this lesson?", "This removes the lesson from this device. A brief that starts after this does not get it. You can undo for 10 seconds; after that it is gone. "
                        "The task, escape or revert it was learned from is not changed.", "ans",
                        "<span>Learned from</span><b>%s · %s</b><span>Applies to</span><b>This repository (orbyn-engineering)</b>" % (_x["kind"], _x["sub"]), "Delete lesson")

_k_edit("lessons-delete-confirm", stage=lambda s: _k_sub(s, _K_DEL_OLD, _K_DEL_NEW, 1, "delete dialog"), desc=(
    _P0k + "the delete confirmation over the card, in the dialog the Crew pages use for a removal: a title with the question, what happens, the lesson and where it came from, Cancel and a red Delete lesson. "
    "It removes the lesson from this device and does not change the task, escape or revert it came from. Delete is final after a 10 second Undo toast (lessons-deleted-undo), and the dialog says so. "
    "For a lesson learned from a repeated failure, Crew remembers the fingerprint, so the same failure does not write the lesson again. "
    "Why the dialog stays: the app’s convention for a reversible delete is a toast with Undo and no dialog (components.html, Toasts and banners: Note moved to Trash), but this delete is reversible for 10 seconds only and also makes Crew "
    "remember the fingerprint, so a slip is costly and the dialog comes first; the toast follows it. If Engineering 1 prefers the toast alone, this is the one frame to drop. " + _SAMPLE + _K_SRC),
    note="dialog text: Undo for 10 seconds, then gone; caption: fingerprint remembered, why the dialog stays")

_K_DELETED_STATUS = '<div class="cwbn " role="status" style="margin:0">' + _IC % "ok" + '<span><b>Lesson deleted.</b> It is removed from this device.</span></div>'


def _k_deleted_core(s):
    s = _k_page_text(s, True, what="deleted")
    s = _k_sub(s, _K_DELETED_STATUS, "", 1, "deleted status")
    s = _k_sub(s, _K_H5, _k_ctrl("all", 0) + _K_H5, 1, "deleted ctrl")
    return _k_sub(s, _K_CAP_OLD, _K_CAP_NEW, 1, "deleted cap line")


_k_edit("lessons-deleted", stage=lambda s: _k_height(_k_deleted_core(s), 1520), desc=(
    _P0k + "the list after the Undo toast has closed: the lesson is gone for good, and the repository group counts five of 50. Nothing on the page says “deleted”: the toast said it (lessons-deleted-undo), and a delete is final after it. "
    "For a lesson learned from a repeated failure, the fingerprint is remembered, so the same failure does not write the lesson again. " + _SAMPLE + _K_SRC), note="status line removed (the toast says it); caption")

# ---- narrow list
_K_NARROW_USEOLD = _l5_use(True)


def _k_narrow_stage(s):
    s = _k_page_text(s, True, what="list-narrow")
    s = _k_sub(s, _K_H5, _k_ctrl("all", 0) + _K_H5, 1, "narrow ctrl")
    return _k_height(s, 1800)


_k_edit("lessons-list-narrow", stage=_k_narrow_stage, desc=(
    _P0k + "the Lessons page below 640 px, where the settings list is behind the sidebar toggle. The switch stays on top, then the filter and Add a lesson, and the table becomes one card per lesson: the text, the Off, source and scope chips, "
    "when it was learned and used, the link to its source and Open. The groups keep their headings. " + _SAMPLE + _K_SRC), note="banner, intro, switch text, filter and Add a lesson; caption")

# ------------------------------------------------------------------ 2. new frames
_NEWK = {}


def _k_new(i, title, desc, stage, h):
    assert i in _K_NEW_IDS and i not in _NEWK
    _NEWK[i] = ("32. Lessons", i, title, desc, _k_height(stage, h))


# --- hidden
_HID = {
    "h1": dict(text="Checks like a unit test failed on build-cache before: a stale cache entry hid a changed file.", kind="Repeated failure", chip="apchip ", link="Task 3a7e1b9 and 1 more", sub="Use next in the build cache",
               when=("Wed 9 Sep", "10:15"), scope="repo", used="Not used yet", cap="50"),
    "h2": dict(text="A change like web/settings escaped: a renamed key reset the saved values.", kind="Confirmed escape", chip="apchip no", link="Rename the saved-values key", sub="Escape log · confirmed by you",
               when=("Mon 14 Sep", "13:02"), scope="repo", used="Not used yet", cap="50"),
    "h3": dict(text="Keep migration files out of a refactor task.", kind="Your correction", chip="apchip dim", link="Task 6c0d4f2", sub="Your answer · Move the settings store",
               when=("Tue 22 Sep", "16:48"), scope="repo", used="Not used yet", cap="50"),
    "g1": dict(text="Say which command you ran when you report a check.", kind="Your correction", chip="apchip dim", link="Task 0e8a2b7", sub="Your answer · Add a keyboard shortcut to the web client",
               when=("Sun 4 Oct", "09:05"), scope="global", used="Not used yet", cap="20"),
}


def _k_hrow(k):
    x = _HID[k]
    why = "Hidden: over %s for %s, and never used. Crew hides the oldest unused lesson first." % (x["cap"], "this repository" if x["scope"] == "repo" else "all repositories")
    return ('<div style="color:var(--t2)"><span class="apchip dim" style="margin-bottom:4px">Hidden</span><br>%s<small>%s</small></div><div><span class="%s">%s</span><small>%s<br>%s</small></div>'
            '<div><b>%s</b><small>%s</small><small>%s</small></div><div>%s</div>'
            '<div><span class="ghost" style="height:24px;font-size:11.5px;padding:0 9px" role="link" aria-label="Open this lesson">Open</span></div>'
            % (x["text"], why, x["chip"], x["kind"], _l5_u(x["link"]), x["sub"], x["when"][0], x["when"][1], x["used"], _l5_scope_chip(x["scope"])))


def _k_hgroup(title, count, line, keys):
    return ('<h5 class="t10h5">%s<span class="t10r" style="text-decoration:none">%s</span></h5>' % (title, count) + _SM % line +
            '<div class="aptb" style="grid-template-columns:%s">%s%s</div>' % (_COLS, _HEADS, "".join(_k_hrow(k) for k in keys)))


def _k_hidden_body():
    return (_H3 % ("Crew › Lessons", _l5_pl()) + _TAGS + _P % _K_INTRO + _K_BANNER + _k_use(True) + _k_ctrl("hidden", 4) +
            _k_hgroup("This repository · orbyn-engineering", "3 hidden", "This repository has 50 lessons in use, the limit. These 3 were hidden to stay at 50. They go into no brief, and Crew never deletes one.", ["h1", "h2", "h3"]) +
            _k_hgroup("All repositories", "1 hidden", "All repositories has 20 lessons in use, the limit. This one was hidden to stay at 20.", ["g1"]) +
            _SM % "Hidden lessons are the oldest ones that were never used. Choose All lessons to go back to the lessons in use.")


_k_new("lessons-hidden", "Settings › Crew › Lessons: hidden over the limit (Planned)",
       _P0k + "the Lessons page under the Hidden (over 50) filter. When a group is full (50 for a repository, 20 for all repositories) Crew hides the oldest lesson that was never used and never deletes one; this filter is where a hidden lesson is read. "
       "The list shows only the hidden ones, each row says why it is hidden (over the limit, never used), and the group headings say how many. A hidden lesson goes into no brief. The filter’s name carries the number from the limit "
       "(50 for a repository; for All repositories it is over 20, as the row says). " + _SAMPLE + _K_SRC, _l5_wide(1320, _k_hidden_body()), 1320)

# --- left out
_LEFT_BANNER = ('<div class="cwbn " role="status" style="margin:0">' + _IC % "info" + '<span><b>Left out of 1 brief: it matched that task’s checks.</b> That task started without it. '
                'The lesson stays here and goes into other briefs.</span></div>')


def _k_leftout_card():
    h = _l5_card("fail", "view", banner=_LEFT_BANNER)
    h = _k_used_stage(h)
    h = _k_sub(h, "what failed: redirect.test.ts › keeps next inside the app", "what failed: web/nav/redirect.test.ts › keeps next inside the app", 1, "left-out fp")
    h = _k_sub(h, '<span>Used</span><b>Used in 2 briefs · last Sat 7 Nov, 16:40</b>',
               '<span>Used</span><b>Used in 2 briefs · last Sat 7 Nov, 16:40</b><span>Left out</span><b>1 brief: ' + _l5_u("Task 4d2a9f6") + ', Sun 8 Nov, 09:02. That task started without it</b>', 1, "left-out row")
    return h


_k_new("lessons-left-out", "A lesson: left out of one brief (Planned)",
       _P0k + "a lesson’s card after one task started without it. At crew_start the only check that can fail a lesson is the answer-key check: a lesson with a secret never gets that far, because it is refused when it is written, "
       "so there is no held or redacted lesson. When a lesson matches the task’s checks it is left out of that one brief and the task starts without it. The card says “Left out of 1 brief: it matched that task’s checks.” "
       "and names the task. The lesson stays, stays on, and goes into other briefs; nothing is deleted or turned off. " + _SAMPLE + _K_SRC, _l5_wide(940, _k_leftout_card()), 940)


# --- add by hand
_L_ADDTEXT = "Run the web tests before you open a pull request."
_L_ADDBAD = "Use the staging key sk-live-xxxxxxxxxxxx when you test the upload."


def _k_scope_choice(sel="repo"):
    return ('<div class="t12fl"><span class="t12lb">Applies to</span><span class="segx" role="radiogroup" aria-label="Applies to" style="align-self:flex-start"><span role="radio" aria-checked="%s"%s>This repository</span>'
            '<span role="radio" aria-checked="%s"%s>All repositories</span></span>'
            '<span class="t12lb">This repository is orbyn-engineering, and its lesson may name a path. All repositories names path classes only, never a path.</span></div>'
            % ("true" if sel == "repo" else "false", ' class="on"' if sel == "repo" else "", "true" if sel == "all" else "false", ' class="on"' if sel == "all" else ""))


def _k_add_card(text, banner=""):
    body = _BACK.replace("Back to Lessons", "Back to Lessons") + _H3 % ("Crew › Add a lesson", _l5_pl()) + banner
    body += _P % "Write a lesson in your own words, up to 300 characters. It is saved on this device, and a worker gets it as text in its brief. Saving scans it for secrets: a lesson that holds one is not saved."
    body += _l5_edit_box(text, False, bad=bool(banner))
    body += _k_scope_choice("repo")
    body += ('<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span style="color:var(--t3);font-size:12px">Nothing is saved until you press Save.</span>'
             '<span style="margin-left:auto;display:flex;gap:8px"><span class="ghost">Cancel</span><span class="btn">Save</span></span></div>')
    return body + _NOTE


_k_new("lessons-add", "Add a lesson by hand (Planned)",
       _P0k + "Add a lesson, opened from the button on the Lessons page. It reuses the edit frame’s box and count (lessons-edit) and adds the one thing an edit has not: where the lesson applies, This repository (orbyn-engineering) or All repositories. "
       "A lesson for All repositories names path classes only, never a path, as Promote does (lessons-promote-refused). Save runs the secret scan, and a lesson with a secret is not stored (lessons-add-error). "
       "A lesson you add by hand counts against the same limits (300 characters, 50 for a repository, 20 for all). It is the fourth way to write a lesson, after a repeated failure, an escape or revert you confirm and a correction you type. " + _SAMPLE + _K_SRC,
       _l5_wide(820, _k_add_card(_L_ADDTEXT)), 820)

_k_new("lessons-add-error", "Add a lesson: the secret scan refused it (Planned)",
       _P0k + "the add page when the secret scan refuses the text, in the lead’s exact words: “" + _K_REFUSAL + "” The box keeps what you typed and is outlined red, and nothing was saved: a lesson with a secret is never stored, "
       "whether it is added or edited (lessons-edit-refused). A service that can’t be reached looks as lessons-edit-error does, with the same Try again. " + _SAMPLE + _K_SRC,
       _l5_wide(820, _k_add_card(_L_ADDBAD, banner=_k_refusal_banner())), 820)

_LS["hand"] = dict(text=_L_ADDTEXT, kind="Added by you", chip="apchip dim", link="", links="Added on the Lessons page", sub="no task, escape or revert behind it", when=("Sun 8 Nov", "09:20"), scope="repo",
                   what="You typed this lesson on the Lessons page on Sun 8 Nov, 09:20. Nothing was learned from a task.", fp=None, used="Not used yet", on=True)
try:
    _hand = _l5_card("hand", "saved")
finally:
    del _LS["hand"]
_hand = _k_sub(_hand, _l5_u("Added on the Lessons page") + " · no task, escape or revert behind it", "Added on the Lessons page · no task, escape or revert behind it", 1, "hand source")
_hand = _k_sub(_hand, "You, Sun 8 Nov, 09:12", "Not edited", 1, "hand edited")
_hand = _k_sub(_hand, "The lesson is changed on this device. Briefs that start from now on get this text.", "The lesson is on this device. Briefs that start from now on get this text.", 1, "hand saved")
_hand = _k_used_html(_hand)
_k_new("lessons-add-saved", "Add a lesson: saved (Planned)",
       _P0k + "the card of a lesson you added by hand, right after Save: a green line says it is on this device, the text is the one you typed and Learned from says Added by you, with no task, escape or revert behind it. "
       "It is on, so briefs that start from now on get it. It can be edited, turned off, promoted and deleted like any other (lessons-card). " + _SAMPLE + _K_SRC, _l5_wide(830, _hand), 830)

# --- move back
_k_new("lessons-move-back-confirm", "A lesson: move back to one repository asks first (Planned)",
       _P0k + "the confirmation over the card when you press Move back to one repository on a lesson that applies to All repositories. Only a person does this; Crew never moves a lesson by itself. After it, briefs in other repositories stop getting the lesson "
       "and a brief for orbyn-engineering still does. The repository it returns to (here the one it was learned in) is a proposal for Engineering 1. The button is the plain one, not red: nothing is lost, and Promote puts it back (lessons-promote-confirm). " + _SAMPLE + _K_SRC,
       _l5_wide(1180, _k_sub(_k_used_stage(_l5_card("g2")), _K_G2_ACT_OLD, _K_G2_ACT_NEW, 1, "move-back card actions"),
                _l5_dialog("Move back to one repository?", "The lesson goes into briefs for one repository only, instead of every repository on this device. Briefs in other repositories stop getting it. "
                           "Crew never moves a lesson by itself.", "g2",
                           "<span>Learned from</span><b>%s · %s</b><span>Now applies to</span><b>All repositories</b><span>Would apply to</span><b>This repository (orbyn-engineering)</b>" % (_LS["g2"]["kind"], _LS["g2"]["sub"]),
                           "Move lesson back", red=False)), 820)

# --- deleted, with the Undo toast
_K_TOAST = ('<div class="toast" role="status" aria-label="Lesson deleted. Undo for 10 seconds" style="overflow:hidden"><svg class="ic sm" aria-hidden="true"><use href="#i-ok"/></svg><span>Lesson deleted ·</span>'
            '<div class="ta" style="align-items:center;margin-left:0;flex:1"><span class="ghost sm" role="button">Undo</span><span style="margin-left:auto;font-size:11.5px;color:var(--t3);white-space:nowrap">7 s</span></div>'
            '<span aria-hidden="true" style="position:absolute;left:0;bottom:0;height:2px;width:70%;background:var(--t2)"></span></div>')
_K_TAIL = '</main></div></div></div>'


def _k_undo_stage():
    s = SECTIONS[_k_idx("lessons-deleted")][4]
    assert s.endswith(_K_TAIL)
    return s[:-len(_K_TAIL)] + _K_TOAST + _K_TAIL


_k_new("lessons-deleted-undo", "Settings › Crew › Lessons: delete, with Undo (Planned)",
       _P0k + "the list right after Delete lesson: the lesson is gone from the list and a toast says “Lesson deleted · Undo”, with a thin bar that empties over 10 seconds (7 s left here). It is the app’s toast (components.html, Toasts and banners), "
       "at the bottom right of the window; the frame is drawn as tall as the list, so the toast sits at its foot. Undo puts the lesson back as it was. After the 10 seconds Delete is final. "
       "For a lesson learned from a repeated failure, Crew remembers the fingerprint, so the same failure does not write the lesson again. " + _SAMPLE + _K_SRC, _k_undo_stage(), 1520)

# ------------------------------------------------------------------ 3. placement: new frames sit beside the frames they follow from
_K_PLACE = [("lessons-hidden", "lessons-use-off"), ("lessons-left-out", "lessons-disabled"), ("lessons-add", "lessons-edit-saved"), ("lessons-add-error", "lessons-add"),
            ("lessons-add-saved", "lessons-add-error"), ("lessons-move-back-confirm", "lessons-promote-refused"), ("lessons-deleted-undo", "lessons-delete-confirm")]
for _nid, _after in _K_PLACE:
    SECTIONS.insert(_k_idx(_after) + 1, _NEWK[_nid])

# ------------------------------------------------------------------ 4. checks


class _BalK(_HP_k):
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


for _g, _i, _t, _d, _s in SECTIONS:
    if _i in _K_CHANGED or _i in _K_NEW_IDS:
        _b = _BalK()
        _b.feed(_s)
        assert not _b.st and not _b.bad, ("kc5 rulings: unbalanced", _i, _b.st[-3:], _b.bad)
        assert "—" not in _s + _d + _t, ("kc5 rulings: em dash", _i)
        assert not _re_k.search(r"\bG5\b", _d), _i

_k_after = {s[1]: s for s in SECTIONS}
assert [i for i in [s[1] for s in SECTIONS] if i in set(_K_OLD_IDS)] == _K_OLD_IDS, "kc5 rulings: old ids moved or removed"
for _s in _K_BEFORE:
    if _s[1] not in _K_CHANGED:
        assert _k_after[_s[1]] == _s, ("kc5 rulings: an unchanged section differs", _s[1])
for _i, _n in _K_CHANGED.items():
    assert _k_after[_i] != next(x for x in _K_BEFORE if x[1] == _i), ("kc5 rulings: listed as changed but equal", _i)
assert len(SECTIONS) == len(_K_BEFORE) + len(_K_NEW_IDS) and len({s[1] for s in SECTIONS}) == len(SECTIONS)
# the refusal wording is exact, in every frame that refuses a secret
for _i in ("lessons-edit-refused", "lessons-add-error"):
    _txt = _re_k.sub(r"<[^>]+>", "", _k_after[_i][4])
    assert _K_REFUSAL in _txt, ("kc5 rulings: refusal wording", _i)
assert _re_k.sub(r"<[^>]+>", "", _k_after["lessons-left-out"][4]).count("Left out of 1 brief: it matched that task’s checks.") == 1
assert "Lesson deleted ·" in _re_k.sub(r"<[^>]+>", "", _k_after["lessons-deleted-undo"][4])
print("crew KC5 rulings: changed %d sections, added %d (%s); %d screens" % (len(_K_CHANGED), len(_K_NEW_IDS), ", ".join(_K_NEW_IDS), len(SECTIONS)))
