"""Crew taskboard pass (2026-11-14): accepted rulings on the Taskboard and the lanes, and the leftovers of the follow-up (#239).

Executed by crew.py (exec in its namespace, after fix_crew_followup.py, before build()). Idempotent: crew.py rebuilds the page from its sources and every edit asserts
that the text it replaces is there. No CSS is added: the page head stays the one pinned by fix_crew_final_pass.py (kit/crew_head_pinned.html), so no other frame is restyled.
The labels reuse the existing `cwpv` pill.

RULINGS (Products Research + Engineering 1/2; the data wins)
A1. A board card is a work task. A reviewer run or a fix run is a lane of its task in Flow, not a card: no such card on a board frame.
A2. Within a column the newest activity is first; in Needs you a High-risk or overdue task is first, then the newest.
A3. Effort on a card is Low or Medium (the stored values).
A4. A card reads "updated {time}", from the task. No per-worker last activity.
A5. The checks bar ("2 of 3 checks", a count, for a task that is verifying or later) stays drawn and is marked "After first board".
A6. The beta has two writes: Cancel and Re-run a check (the answer key's checks, through the Crew verifier, not the repo's own). Both read
    "Available when the write route ships" (inert, no date).
A7. After the beta: Reassign, Message into a lane, Add a reviewer lane, Answer a worker's question, Propose a check, drag a card. Split the task: no frame.
B.  Leftovers of #239: the Proof from Crew frames on a PR are Planned; nine escape frames read "Not measured" instead of sample counts; areas are two folders
    in the coverage and risk frames; "Switch this repo to Full" on risk-high-on.
"""
import re

_TB_PLN = '<span class="cwpv">Planned</span>'
_TB_ABT = '<span class="cwpv">After the beta</span>'
_TB_AFB = '<span class="cwpv" style="margin-left:0">After first board</span>'
_TB_WR = "Available when the write route ships"
_TB_WRP = '<span class="cwpv">' + _TB_WR + '</span>'


def _tb_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_taskboard: no section " + id_)


def _tb_get(id_, where):
    return SECTIONS[_tb_idx(id_)][{"t": 2, "d": 3, "s": 4}[where]]


def _tb_put(id_, where, txt):
    i = _tb_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    SECTIONS[i] = (g, i_, txt if where == "t" else t, txt if where == "d" else d, txt if where == "s" else s)


def _tb_sub(id_, old, new, where="s", count=1):
    txt = _tb_get(id_, where)
    assert txt.count(old) >= 1, ("fix_crew_taskboard", id_, where, old[:140])
    _tb_put(id_, where, txt.replace(old, new, count))


def _tb_desc_add(id_, sentence):
    d = _tb_get(id_, "d")
    assert sentence not in d, (id_, sentence)
    _tb_put(id_, "d", d + " " + sentence)


def _tb_title_label(id_, label):
    t = _tb_get(id_, "t")
    assert "(" + label + ")" not in t, (id_, t)
    _tb_put(id_, "t", t + " (" + label + ")")


# ============================================================ cards
def _tb_div_end(s, start):
    """index just after the </div> that closes the <div starting at `start`"""
    depth = 0
    for m in re.finditer(r"<div\b|</div>", s[start:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError("unbalanced div")


def _tb_cards(s):
    """(start, end) of every task card in s, in order (a card never nests another)"""
    out, pos = [], 0
    while True:
        m = re.compile(r'<div class="cwcard[ "]').search(s, pos)
        if not m:
            return out
        e = _tb_div_end(s, m.start())
        out.append((m.start(), e))
        pos = e


def _tb_dec_count(s, before, by=1):
    """lower the column / group count (the last <span class="n">N</span>) before index `before`"""
    ms = list(re.finditer(r'<span class="(?:n|num)"[^>]*>(\d+)</span>', s[:before]))
    assert ms, "no count before card"
    m = ms[-1]
    n = int(m.group(1)) - by
    assert n >= 0
    return s[:m.start(1)] + str(n) + s[m.end(1):]


_TB_NOCHECK_COLS = ("Queued", "Routed", "Running", "Needs you")


def _tb_col_of(s, pos):
    """name of the column or group that holds the card at pos ('' when there is none)"""
    heads = list(re.finditer(r'<span class="st [a-z]+"><i class="(?:sd|spin)"[^>]*></i>([^<]+)</span><span class="(?:n|num)"[^>]*>\d+</span>', s[:pos]))
    return heads[-1].group(1) if heads else ""


def _tb_fix_card(card, col, keep_answer, col_override=None):
    col = col_override or col
    kind = re.search(r'<div class="k"><b>([^<]*)</b>', card).group(1)
    # A4: "updated {time}" from the task, after the kind (it wraps under it when a narrow card has no room); no owner, no per-worker activity
    mk = re.search(r'<div class="k"><b>[^<]*</b>((?:· [^<]*)?)</div>', card)
    tail = re.sub(r"^· (?:Lead(?: · |$))?", "", mk.group(1)).strip()
    card = card[:mk.start(1)] + "<span>updated " + (tail if tail else "16:52") + "</span>" + card[mk.end(1):]
    card = card.replace('<div class="k"><b>', '<div class="k" style="flex-wrap:wrap"><b>', 1)
    # A3: effort is Low or Medium
    card = re.sub(r'(<span class="mdl">[^<]*?) · High</span>', r"\1 · Medium</span>", card)
    # A5: the checks bar is for a task that is verifying or later; "N of M checks"
    mck = re.search(r'<div class="ck">(<div class="bar">.*?</div>)(\d+)/(\d+)( checks)?</div>', card)
    if mck:
        a, b = int(mck.group(2)), int(mck.group(3))
        drop = col in _TB_NOCHECK_COLS or (col.startswith("Stopped") and a == 0) or (col == "" and a < 2)
        if drop:
            card = card[:mck.start()] + card[mck.end():]
        else:
            lbl = "%d of %d%s" % (a, b, " checks" if mck.group(4) else "")
            pill = "<div>" + _TB_AFB + "</div>"
            card = card[:mck.start()] + '<div class="ck">' + mck.group(1) + lbl + "</div>" + pill + card[mck.end():]
    # A7: a worker's question is read-only on the card (Answer is After the beta)
    if not keep_answer:
        card = card.replace('<div class="ca"><span class="btn">Answer</span><span class="ghost">Open</span></div>', '<div class="ca"><span class="ghost">Open</span></div>')
    return card


def _tb_board(id_, keep_answer=False, drop_reviewers=True, col_override=None):
    s = _tb_get(id_, "s")
    removed = 0
    for st, en in reversed(_tb_cards(s)):
        card = s[st:en]
        kind = re.search(r'<div class="k"><b>([^<]*)</b>', card)
        if not kind:
            # the separate Answer card of the narrow lists (a button alone)
            if "Answer</span></div>" in card and 'class="cwcard csm needs"' in card:
                if not keep_answer:
                    s = _tb_dec_none(s, st, en)
                    removed += 1
                continue
            raise AssertionError((id_, card[:120]))
        kind = kind.group(1)
        title = re.search(r'<div class="t">([^<]*)</div>', card).group(1)
        col = _tb_col_of(s, st)
        if drop_reviewers and kind == "review" and title.startswith("Review the diff"):
            s = _tb_dec_count(s[:st], st) + s[en:]
            removed += 1
            continue
        new = _tb_fix_card(card, col, keep_answer, col_override)
        if drop_reviewers and kind == "review" and ("Asked you a question" in card or "needs" in card[:60]):
            new = new.replace("<b>review</b>", "<b>research</b>", 1)
        s = s[:st] + new + s[en:]
    _tb_put(id_, "s", s)
    return removed


def _tb_dec_none(s, st, en):
    return s[:st] + s[en:]


# ============================================================ A1-A5, A7 (Answer): every frame that draws board cards
TB_BOARD_FRAMES = ["crew-panel-board", "crew-tabs-overflow-menu", "crew-board", "crew-board-expanded", "crew-card-reassign", "crew-card-cancel",
                   "crew-card-addcheck", "crew-board-one", "crew-board-many", "crew-board-drag", "crew-board-moved", "crew-board-narrow-panel",
                   "crew-board-narrow-window", "crew-header-redaction-off-board", "capacity-paused-board", "capacity-paused-card"]
TB_CARD_ONLY = ["crew-budget-exhausted", "risk-board-card", "tag-multi", "tag-multi-sequenced", "tag-board", "tag-narrow-panel"]
TB_REMOVED = {}
for _id in TB_BOARD_FRAMES:
    TB_REMOVED[_id] = _tb_board(_id)
TB_REMOVED["crew-card-answer"] = _tb_board("crew-card-answer", keep_answer=True)
for _id in TB_CARD_ONLY:
    TB_REMOVED[_id] = _tb_board(_id, drop_reviewers=False)
TB_REMOVED["crew-card"] = _tb_board("crew-card", col_override="Verifying")
# the narrow lists never drew the reviewer run (a collapsed group shows only its count): the Running count loses it
for _id in ("crew-board-narrow-panel", "crew-board-narrow-window", "crew-tabs-overflow-menu"):
    _tb_sub(_id, 'Running</span><span class="n">2</span>', 'Running</span><span class="n">1</span>')


# ============================================================ A1-A5 and A7 in the descriptions
_TB_SORT = "A column lists its newest activity first; in Needs you a High-risk or overdue task is first, then the newest."
_TB_WORK = "A card is a work task: a reviewer or fix run is a lane of its task in Flow, not a card."
_TB_CHK = "The checks count (“2 of 3 checks”) shows for a task that is verifying or later, and is After first board."
_TB_UPD = "A card ends with “updated” and the time the task last changed."

# ---- crew-board
_tb_sub("crew-board", "A card is a brief. Columns are", "A card is a brief, a work task: a reviewer or fix run is a lane of its task in Flow, not a card. Columns are", where="d")
_tb_sub("crew-board", "Crew, not the person, moves cards; the person can cancel, reassign, add a check, answer or open. Needs you is the only amber.",
        "Crew, not the person, moves cards. " + _TB_SORT + " The person can open a card or cancel it (Cancel reads “" + _TB_WR + "”); Reassign, Add check, answering a worker’s question and dragging a card are After the beta. "
        "A task that needs you shows its reason, read-only. " + _TB_UPD + " " + _TB_CHK + " Needs you is the only amber.", where="d")
# ---- crew-board-expanded
_tb_desc_add("crew-board-expanded", _TB_WORK + " " + _TB_SORT + " " + _TB_CHK)
# ---- crew-board-one, crew-board-many
_tb_desc_add("crew-board-one", _TB_WORK)
_tb_desc_add("crew-board-many", _TB_SORT)
# ---- narrow frames
_tb_sub("crew-board-narrow-panel", "A card keeps its kind, outcome, engine, checks and last activity. Actions are in the card’s ⋯ menu.",
        "A card keeps its kind, outcome, engine and when it was updated; the checks count shows for a task that is verifying or later (After first board). Actions are in the card’s ⋯ menu: Open, and Cancel (“" + _TB_WR + "”); "
        "Reassign and Add check are After the beta. A task that needs you shows its reason, read-only. " + _TB_SORT.replace("A column lists", "A group lists"), where="d")
_tb_sub("crew-board-narrow-window", "Below 640 px the Crew page shows the same state-group list, full width, with the sidebar behind the toggle.",
        "Below 640 px the Crew page shows the same state-group list, full width, with the sidebar behind the toggle. " + _TB_SORT.replace("A column lists", "A group lists") + " A task that needs you shows its reason, read-only.", where="d")
_tb_desc_add("crew-panel-board", _TB_WORK + " " + _TB_SORT.replace("A column lists", "A group lists"))
_tb_sub("tag-board", "The usual card actions still work, and Reassign engine replaces the tag.",
        "The usual card actions still work (Open, and Cancel, which reads “" + _TB_WR + "”), and Reassign engine, which replaces the tag, is After the beta.", where="d")

# ---- the tag-narrow-panel docs task was drawn as a review
_tb_sub("tag-narrow-panel", "<b>review</b>", "<b>docs</b>")

# ---- the Reassign menu at narrow widths and the card menu are described in crew-card; the dialogs below carry their own label
# ---- crew-card (anatomy)
_tb_sub("crew-card", "<div><b>Kind · owner · last activity</b></div><div>One of plan, implement, review, test, research, ui, docs. The owner is the lead, or a person if they started it. Last activity is the worker’s latest event.</div>",
        "<div><b>Kind</b></div><div>One of plan, implement, test, research, ui, docs: a work task. A reviewer or fix run is a lane of its task in Flow, not a card.</div>")
_tb_sub("crew-card", "<div><b>Checks</b></div><div>Passed of total, as a bar: green passed, red failed, grey not run yet. 1 of 3 here, with one failed. No limit on the number.</div>",
        "<div><b>Checks</b></div><div>For a task that is verifying or later: the count, “1 of 3 checks”, and a bar (green passed, red failed, grey not run yet; here one failed). No limit on the number. " + _TB_AFB.replace(' style="margin-left:0"', '') + "</div>")
_tb_sub("crew-card", "<div><b>Lease</b></div><div>The files the worker may change. “read only” when it shares the lead’s checkout.</div>",
        "<div><b>Lease</b></div><div>The files the worker may change. “read only” when it shares the lead’s checkout.</div>"
        "<div><b>Updated</b></div><div>“updated” and the time the task last changed, taken from the task. The card shows no per-worker last activity.</div>")
_tb_sub("crew-card", "<div><b>Actions</b></div><div>Open (the worker’s thread), Add check, Reassign engine, Cancel. Answer replaces them on a card that needs you. They show on hover and keyboard focus; on touch they are in the card menu.</div>",
        "<div><b>Actions</b></div><div>Open (the worker’s thread) and Cancel, which reads “" + _TB_WR + "”. Add check and Reassign engine are " + _TB_ABT + ". "
        "A card that needs you shows its reason, read-only, with no Answer button (answering is After the beta). They show on hover and keyboard focus; on touch they are in the card menu.</div>")
_tb_put("crew-card", "d", "Every part of a card, and what it says. Actions appear on hover or focus and stay out of the way at rest. " + _TB_WORK + " The checks count is After first board; Cancel reads “" + _TB_WR + "”; Reassign and Add check are After the beta.")

# ---- the dialogs and the drag frames
# crew-card-reassign
_tb_title_label("crew-card-reassign", "After the beta")
_tb_sub("crew-card-reassign", "<div class=\"hd\">Reassign “Update the login docs” to…</div>", "<div class=\"hd\">Reassign “Update the login docs” to…" + _TB_ABT + "</div>")
_tb_desc_add("crew-card-reassign", "After the beta: Reassign is target design, and the card menu entry that opens it is After the beta too.")
# crew-card-cancel
_tb_sub("crew-card-cancel", "The tests task waiting on it will be blocked.</p>", "The tests task waiting on it will be blocked.</p><div><span class=\"cwpv\" style=\"margin-left:0\">" + _TB_WR + "</span></div>")
_tb_desc_add("crew-card-cancel", "Cancel is one of the beta’s two writes (the other is Re-run a check): it reads “" + _TB_WR + "”.")
# crew-card-addcheck
_tb_title_label("crew-card-addcheck", "After the beta")
_tb_sub("crew-card-addcheck", "<h4>Add a check</h4>", "<h4>Add a check" + _TB_ABT + "</h4>")
_tb_desc_add("crew-card-addcheck", "After the beta: proposing a check from a card is target design (the same Add a check as on the report).")
# crew-card-answer
_tb_title_label("crew-card-answer", "After the beta")
_tb_sub("crew-card-answer", "<h4>OpenCode asks</h4>", "<h4>OpenCode asks" + _TB_ABT + "</h4>")
_tb_desc_add("crew-card-answer", "After the beta: answering a worker’s question is target design. In the beta a task that needs you shows its reason, read-only, with Open.")
# crew-board-drag
_tb_title_label("crew-board-drag", "After the beta")
_tb_sub("crew-board-drag", '<div class="cwdrop"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg>Drop to cancel this task</div>',
        '<div class="cwdrop"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg>Drop to cancel this task</div><span class="cwpv" style="margin:8px auto 0">After the beta</span>')
_tb_put("crew-board-drag", "d", "After the beta: a person will be able to drag a card in two ways: onto Stopped · Cancelled to cancel it (a confirmation follows), or onto an engine chip to reassign. "
        "Every other column dims: nothing can be dropped there, because Crew moves cards by what the work does, never by hand. The card follows the pointer with a shadow, and Escape drops it back.")
# crew-board-moved
_tb_title_label("crew-board-moved", "After the beta")
_tb_sub("crew-board-moved", "2 of 3 checks</div><div>" + _TB_AFB + "</div>", "2 of 3 checks</div><div>" + _TB_AFB + "</div><div>" + _TB_ABT.replace('class="cwpv"', 'class="cwpv" style="margin-left:0"') + "</div>")
_tb_desc_add("crew-board-moved", "After the beta: the live move and the outline are target design, like dragging a card.")


# ============================================================ A7: Add a reviewer lane (the chip in every Flow toolbar, the dialog, the other entries)
_TB_CHIP = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add reviewer</span>'
TB_CHIP_FRAMES = [i_ for g, i_, t, d, s in SECTIONS if _TB_CHIP in s]
assert len(TB_CHIP_FRAMES) == 35, (len(TB_CHIP_FRAMES), TB_CHIP_FRAMES)
for _id in TB_CHIP_FRAMES:
    s_ = _tb_get(_id, "s")
    assert s_.count(_TB_CHIP) == 1 + (1 if _id == "backtest-lane-picker" and False else 0), _id
    _tb_sub(_id, _TB_CHIP, _TB_CHIP.replace("Add reviewer</span>", "Add reviewer" + _TB_ABT + "</span>"))
    if _id != "lane-add":
        _tb_desc_add(_id, "Add reviewer, which adds a reviewer lane, is After the beta.")
# the dialog and the frames that are about the lane being added
_tb_title_label("lane-add", "After the beta")
_tb_sub("lane-add", "<h4>Add a reviewer</h4>", "<h4>Add a reviewer" + _TB_ABT + "</h4>")
_tb_desc_add("lane-add", "After the beta: adding a reviewer lane is target design, here and in every Flow view.")
# other entries
_tb_sub("flow-you-blocked", '<span class="ghost">Add reviewer</span><span class="ghost">Send back to Build</span>', '<span class="ghost">Add reviewer' + _TB_ABT + '</span><span class="ghost">Send back to Build</span>')
_tb_sub("tag-same-engine", '<span class="btn">Add a reviewer on another engine</span>', '<span class="btn">Add a reviewer on another engine</span>' + _TB_ABT)
_tb_sub("backtest-lane-picker", "<h4>Add a reviewer: choose an engine</h4>", "<h4>Add a reviewer: choose an engine" + _TB_ABT + "</h4>")

# ============================================================ A7: Message into a lane
_tb_title_label("lanes-message", "After the beta")
_tb_sub("lanes-message", '<div class="dh"><b>Message · live</b>', '<div class="dh"><b>Message · live</b>' + _TB_ABT.replace('class="cwpv"', 'class="cwpv" style="margin-left:0;align-self:flex-start"'))
_tb_desc_add("lanes-message", "After the beta: sending a message into a lane yourself is target design; this frame shows how a message between members reads.")

# ============================================================ A6, A7: Re-run a check; Propose a check
# report-add-check: the Add a check dialog is After the beta; "Run all again" (Re-run a check) is one of the beta's two writes
_tb_title_label("report-add-check", "After the beta")
_tb_sub("report-add-check", "<h4>Add a check</h4>", "<h4>Add a check" + _TB_ABT + "</h4>")
_tb_sub("report-add-check", '</svg>Run all again</span>', '</svg>Run all again</span><span class="cwpv">' + _TB_WR + '</span>')
_tb_desc_add("report-add-check", "After the beta: proposing a check from the report is target design. Run all again (Re-run a check) is one of the beta’s two writes, with Cancel: it re-runs the answer key’s checks through the Crew verifier, not the repo’s own checks, and reads “" + _TB_WR + "”.")
# review-reverted: the Propose a check button (the entry to the escape dialogs)
_tb_sub("review-reverted", ">Propose a check</span>", ">Propose a check</span>" + _TB_ABT)
_tb_desc_add("review-reverted", "Propose a check is After the beta.")
# the escape dialogs and the frames that draw proposing
for _id, _h4 in (("escape-create-check", "Propose a check from this revert"), ("escape-create-check-tooling", "Propose a check from this escape")):
    _tb_sub(_id, "<h4>" + _h4 + _TB_PLN + "</h4>", "<h4>" + _h4 + _TB_PLN + _TB_ABT + "</h4>")
    _tb_desc_add(_id, "After the beta: proposing a check is target design.")
_tb_desc_add("escape-detail-tooling", "Proposing the check is After the beta.")
_tb_desc_add("escape-check-invalid", "Proposing a check, and letting a worker try again, are After the beta.")

# ============================================================ B: Proof from Crew on a PR is Planned (proof-pr and proof-verify were done in #239)
for _id in ("proof-same-engine", "proof-stale", "proof-failed-verify", "proof-narrow-window"):
    _tb_sub(_id, 'Proof from Crew<span class="cwpv">Preview</span>', 'Proof from Crew<span class="cwpv">Preview</span>' + _TB_PLN)
_tb_sub("proof-none", "No proof from Crew</h6>", "No proof from Crew" + _TB_PLN + "</h6>")
_TB_PROOF = "Planned: Crew has no crew-to-PR link in v1 (no table, no route), so the Proof from Crew card on a pull request page is not built."
for _id in ("proof-same-engine", "proof-stale", "proof-failed-verify", "proof-none", "proof-narrow-window"):
    _tb_desc_add(_id, _TB_PROOF)
    _tb_title_label(_id, "Planned")


# ============================================================ B: nine escape frames read "Not measured" instead of sample counts (no backend, no invented numbers)
def _tb_re(id_, pat, repl, where="s", count=1, flags=re.S):
    txt = _tb_get(id_, where)
    new, n = re.subn(pat, repl, txt, count=count, flags=flags)
    assert n >= 1, ("fix_crew_taskboard re", id_, where, pat[:120])
    _tb_put(id_, where, new)


_NM = "Not measured"
_NM_FOOT = "No escape log is kept in v1, so nothing is counted."
_NM_DESC = " The counts read Not measured; the rows and areas are samples of the layout, not data."
_ESC_TAIL_OLD = " The counts drawn here are samples of the target, not measurements."
TB_ESC9 = ["escape-log", "escape-possible", "escape-check-invalid", "escape-dashboard", "escape-route-counts", "escape-route-shifted", "escape-low-sample",
           "escape-narrow-panel", "escape-narrow-window"]
for _id in TB_ESC9:
    _tb_sub(_id, _ESC_TAIL_OLD, _NM_DESC, where="d")
_BARS = r'<div class="t10bars".*?</div></div>(?=<span class="t10f">)'   # the chart: merges per week, escapes filled

# ---- escape-log
_tb_re("escape-log", r'<span class="t10b">8%</span><span class="t10s">of merges got past review and checks</span>' + _BARS + r'<span class="t10f">[^<]*</span>',
       '<span class="t10b">' + _NM + '</span><span class="t10s">of merges got past review and checks</span><span class="t10f">' + _NM_FOOT + '</span>')
_tb_re("escape-log", r'<span class="t10b">2 test gaps</span><span class="t10s">and 1 tooling gap</span><span class="t10f">3 escapes · last 60 days</span>',
       '<span class="t10b">' + _NM + '</span><span class="t10s">test gaps and tooling gaps</span><span class="t10f">No escapes are counted.</span>')
_tb_re("escape-log", r'<span class="t10b">2 added</span><span class="t10s">and 1 being proposed</span><span class="t10f">3 escapes · last 60 days</span>',
       '<span class="t10b">' + _NM + '</span><span class="t10s">checks added and being proposed</span><span class="t10f">No escapes are counted.</span>')
_tb_re("escape-log", r'<div class="t10e"><span><i>Claude Code</i><b>2 of 21</b></span><span><i>Codex</i><b>1 of 12</b></span><span><i>OpenCode</i><b>0 of 5</b></span></div><span class="t10f">Merges per engine · last 60 days</span>',
       '<div class="t10e"><span><i>Claude Code</i><b>' + _NM + '</b></span><span><i>Codex</i><b>' + _NM + '</b></span><span><i>OpenCode</i><b>' + _NM + '</b></span></div><span class="t10f">Last 60 days</span>')
_tb_sub("escape-log", '<span class="t10r">3 in last 60 days</span>', '<span class="t10r">' + _NM + '</span>')
_tb_sub("escape-log", "The tiles carry the sample under every figure (3 of 38 merges, last 60 days), and a rate shows from 10 merges.",
        "The tiles read Not measured, because there is no escape log in v1; when it exists, a rate will show from 10 merges.", where="d")

# ---- escape-possible
_tb_sub("escape-possible", "<span class=\"t10r\">3 in last 60 days · 38 merges</span>", "<span class=\"t10r\">" + _NM + "</span>") if "<span class=\"t10r\">3 in last 60 days · 38 merges</span>" in _tb_get("escape-possible", "s") else \
    _tb_re("escape-possible", r"3 in last 60 days · 38 merges", _NM)
_tb_sub("escape-possible", "web/shortcuts.ts · crew/web-shortcut", "web/app/shortcuts.ts · crew/web-shortcut")
_tb_sub("escape-possible", "counts it against Codex · GPT-5.5 · web/</", "counts it against Codex · GPT-5.5 · web/app</") if "counts it against Codex · GPT-5.5 · web/</" in _tb_get("escape-possible", "s") else \
    _tb_re("escape-possible", r"(counts it against Codex · GPT-5\.5 · )web/", r"\1web/app")
_tb_sub("escape-possible", "The three counted escapes stay below.", "The three escapes stay below.", where="d")

# ---- escape-check-invalid
_tb_sub("escape-check-invalid", "The escape counts against Codex · GPT-5.5 · auth/ while you decide: 1 escape in 12 merges for this engine, last 60 days.",
        "The escape is recorded against Codex · GPT-5.5 · web/auth while you decide. Escape counts are Not measured.")
_tb_sub("escape-check-invalid", "Nothing was merged, and the escape is still counted.", "Nothing was merged, and the escape is still recorded.", where="d")

# ---- escape-dashboard
_tb_re("escape-dashboard", r'<span class="t10b">3 in 60 days</span><span class="t10s">reverted or found after the merge</span>' + _BARS + r'<span class="t10f">[^<]*</span>',
       '<span class="t10b">' + _NM + '</span><span class="t10s">reverted or found after the merge</span><span class="t10f">' + _NM_FOOT + '</span>')
_tb_re("escape-dashboard", r'<span class="t10b">8%</span><span class="t10s">3 of 38 merges</span>(<span class="ghost"[^>]*>Open the escape log</span>)<span class="t10f">[^<]*</span>',
       r'<span class="t10b">' + _NM + r'</span><span class="t10s">of merges got past review and checks</span>\1<span class="t10f">Last 60 days</span>')
_tb_re("escape-dashboard", r'(<div><b>(?:Claude Code · Sonnet 5\.5|Codex · GPT-5\.5|OpenCode · DeepSeek V4)</b></div>)(?:<div><b>[^<]*</b><small>[^<]*</small></div>){3}',
       r'\1<div><b>' + _NM + '</b></div><div><b>' + _NM + '</b></div><div><b>' + _NM + '</b></div>', count=3)
_tb_re("escape-dashboard", r'(<div><b>(?:auth/|docs/|web/)</b></div>)(?:<div><b>[^<]*</b><small>[^<]*</small></div>){3}',
       r'\1<div><b>' + _NM + '</b></div><div><b>' + _NM + '</b></div><div><b>' + _NM + '</b></div>', count=3)
for _a, _b in (("<div><b>auth/</b></div>", "<div><b>web/auth</b></div>"), ("<div><b>docs/</b></div>", "<div><b>docs/guides</b></div>"), ("<div><b>web/</b></div>", "<div><b>web/app</b></div>")):
    _tb_sub("escape-dashboard", _a, _b)
_tb_sub("escape-dashboard", "<h6>Why some rows have no percentage</h6><p>A rate on a handful of merges mostly says luck. Crew shows the escapes themselves until an engine or an area has 10 merges, over the period, for that repo on this device.</p>",
        "<h6>Why there is no percentage</h6><p>There is no escape log in v1, so Crew counts no escapes and shows no rate. When it exists, a rate will show from 10 merges, because a rate on a handful of merges mostly says luck.</p>")
_tb_put("escape-dashboard", "d", re.sub(r"^The Dashboard shows how often.*?Open the escape log lists each one\.",
        "The Dashboard shows, by engine and by area, how often a merge got past review and checks. Every figure reads Not measured: there is no escape log in v1, so Crew counts no escapes and shows no rate. "
        "Areas are the first two folders of a path (web/auth, docs/guides, web/app). Open the escape log lists each one.", _tb_get("escape-dashboard", "d"), flags=re.S))
assert "2 of 21" not in _tb_get("escape-dashboard", "d")

# ---- escape-route-counts and escape-route-shifted
_tb_sub("escape-route-counts", "<b>web/shortcuts.ts</b><span>Area</span><b>web/</b>", "<b>web/app/shortcuts.ts</b><span>Area</span><b>web/app</b>")
_tb_sub("escape-route-counts", "Escape counts in web/ · last 60 days", "Escape counts in web/app · last 60 days")
_tb_sub("escape-route-counts", "<small>0 escapes in 4 merges · too few for a rate</small>", "<small>" + _NM + "</small>")
_tb_sub("escape-route-counts", "<small>0 escapes in 5 merges · too few for a rate</small>", "<small>" + _NM + "</small>")
_tb_sub("escape-route-counts", "Escape counts break a tie between engines that suit a task equally. They count when both engines have at least 10 merges in the area and one rate is at least double the other (Proposed). Here neither engine has 10, so the counts don’t change the choice.",
        "Escape counts will break a tie between engines that suit a task equally, when both engines have at least 10 merges in the area and one rate is at least double the other (Proposed). In v1 they are Not measured, so they don’t change the choice.")
_tb_sub("escape-route-counts", "Escape counts did not decide this: see the right column.", "Escape counts did not decide this: they are Not measured.")
_tb_sub("escape-route-counts", "The escape counts are Crew’s own records on this device, and the decision is in the ledger.", "Escape counts are Not measured in v1, so they decide nothing yet; the decision is in the ledger.")
_tb_put("escape-route-counts", "d", re.sub(r"^The Route card shows the escape counts it looked at for the area.*?\(Proposed\)\.",
        "The Route card shows the escape counts it looked at for the area, and in v1 they read Not measured: for web/app, Codex and Claude Code both show Not measured, so the card says the counts did not change the choice. "
        "The rule is stated in the card: counts will break a tie between engines that suit the task equally, when both have at least 10 merges in the area and one rate is at least double the other (Proposed).", _tb_get("escape-route-counts", "d"), flags=re.S))
assert "0 escapes in 4" not in _tb_get("escape-route-counts", "d")
_tb_put("escape-route-counts", "t", "Route card: escape counts Not measured, so they don’t change the choice (Planned)")

_tb_sub("escape-route-shifted", "<b>api/list.ts</b><span>Area</span><b>api/</b>", "<b>web/api/list.ts</b><span>Area</span><b>web/api</b>")
_tb_sub("escape-route-shifted", "Escape counts in api/ · last 60 days", "Escape counts in web/api · last 60 days")
_tb_sub("escape-route-shifted", "<small>1 escape in 14 merges · 7%</small>", "<small>" + _NM + "</small>")
_tb_sub("escape-route-shifted", "<small>4 escapes in 12 merges · 33%</small>", "<small>" + _NM + "</small>")
_tb_re("escape-route-shifted", r"Both engines suit the task equally, and the escape counts decided between them: in api/ Claude Code had.*?\(Sample data · last 60 days\)\.",
       "Both engines suit the task equally. Escape counts are Not measured, so they did not decide between them, and you can pin either engine.")
_tb_sub("escape-route-shifted", "The counts are open in the escape log.", "The escape log is Planned.")
_tb_sub("escape-route-shifted", "The escape counts are Crew’s own records on this device, and the decision is in the ledger.", "Escape counts are Not measured in v1, so they decide nothing yet; the decision is in the ledger.")
_tb_re("escape-route-shifted", r"^When two engines suit a task equally and both have at least 10 merges in the area, a rate at least twice the other decides between them.*?\(7%\)\. ",
       "When two engines suit a task equally and both have at least 10 merges in the area, a rate at least twice the other will decide between them, and the card will say so in plain words with both samples. "
       "In v1 escape counts are Not measured, so this card shows Not measured for both engines and they decide nothing. ", where="d")
_tb_put("escape-route-shifted", "t", "Route card: a tie between two engines, escape counts Not measured (Planned)")

# ---- escape-low-sample
_tb_sub("escape-low-sample", "This repo has 5 merges in the last 60 days. A rate shows from 10 merges, so each tile says what it rests on and the escape is listed below.",
        "Escape counts are Not measured in v1, so each tile says so. The escape below is a sample of the layout.")
_tb_sub("escape-low-sample", '<span class="t10b">1 of 5</span><span class="t10s">merges got past review and checks</span><span class="t10f">5 merges · too few for a rate</span>',
        '<span class="t10b">' + _NM + '</span><span class="t10s">of merges got past review and checks</span><span class="t10f">' + _NM_FOOT + '</span>')
_tb_sub("escape-low-sample", '<span class="t10b">1 test gap</span><span class="t10s">and 0 tooling gaps</span><span class="t10f">1 escape · last 60 days</span>',
        '<span class="t10b">' + _NM + '</span><span class="t10s">test gaps and tooling gaps</span><span class="t10f">No escapes are counted.</span>')
_tb_sub("escape-low-sample", '<span class="t10b">1 added</span><span class="t10s">and 0 being proposed</span><span class="t10f">1 escape · last 60 days</span>',
        '<span class="t10b">' + _NM + '</span><span class="t10s">checks added and being proposed</span><span class="t10f">No escapes are counted.</span>')
_tb_sub("escape-low-sample", '<div class="t10e"><span><i>Claude Code</i><b>1 of 3</b></span><span><i>Codex</i><b>0 of 2</b></span></div><span class="t10f">Merges per engine · last 60 days</span>',
        '<div class="t10e"><span><i>Claude Code</i><b>' + _NM + '</b></span><span><i>Codex</i><b>' + _NM + '</b></span></div><span class="t10f">Last 60 days</span>')
_tb_sub("escape-low-sample", '<span class="t10r">1 in last 60 days</span>', '<span class="t10r">' + _NM + '</span>')
_tb_sub("escape-low-sample", "<small>feed/</small>", "<small>web/feed</small>")
_tb_put("escape-low-sample", "d", re.sub(r"^A new repo has almost no history.*?A rate shows from 10 merges\.",
        "A new repo has almost no history. Each tile reads Not measured, because there is no escape log in v1, and the escape itself is listed with its check, so nothing is hidden. When the log exists, a rate will show from 10 merges.",
        _tb_get("escape-low-sample", "d"), flags=re.S))

# ---- escape-narrow-panel and escape-narrow-window
_tb_sub("escape-narrow-panel", '<div class="t14card"><b>3 of 38 merges · 8%</b><small>Escaped in the last 60 days: 2 reverted, 1 found after the merge. 2 checks added, 1 being proposed.</small></div>',
        '<div class="t14card"><b>' + _NM + '</b><small>Escape counts are Not measured in v1; the cards below are samples of the layout.</small></div>')
_tb_re("escape-narrow-window", r'<span class="t10b">8%</span>(<span class="t10s">[^<]*</span>)<span class="t10f">3 of 38 merges · 60 days</span>',
       r'<span class="t10b">' + _NM + r'</span>\1<span class="t10f">Last 60 days</span>')
_tb_re("escape-narrow-window", r'<span class="t10b">2 test gaps</span><span class="t10s">and 1 tooling gap</span><span class="t10f">3 escapes</span>',
       '<span class="t10b">' + _NM + '</span><span class="t10s">test gaps and tooling gaps</span><span class="t10f">Last 60 days</span>')
_tb_sub("escape-narrow-panel", "In the side panel the log opens with the sample (3 of 38 merges, 8%), then one card per escape:", "In the side panel the log opens with the tiles, which read Not measured, then one card per escape:", where="d")

# areas in the rows of the nine frames: two folders (web/auth), like the other escape frames
for _id in ("escape-log", "escape-possible", "escape-narrow-panel", "escape-narrow-window"):
    s_ = _tb_get(_id, "s")
    s_ = s_.replace("<small>auth/</small>", "<small>web/auth</small>").replace("· auth/</small>", "· web/auth</small>")
    _tb_put(_id, "s", s_)

# ============================================================ B: two-folder areas (path only) and one wording
for _id in ("capacity-coverage", "capacity-coverage-low", "capacity-coverage-narrow-panel", "capacity-coverage-narrow-window"):
    s_ = _tb_get(_id, "s")
    n0 = len(re.findall(r">(?:auth|docs|web)/<|>(?:auth|docs|web)/ ?[·<]", s_))
    s_ = re.sub(r">auth/(?=<| ·)", ">web/auth", s_)
    s_ = re.sub(r">docs/(?=<| ·)", ">docs/guides", s_)
    s_ = re.sub(r">web/(?=<| ·)", ">web/app", s_)
    _tb_put(_id, "s", s_)
    assert not re.search(r"(?<![\w/.])(?:auth|docs|web)/(?=<| ·)", re.sub(r"<[^>]+>", "<", s_)), _id
for _id in ("risk-reasons", "risk-high-on", "risk-popover", "risk-raised"):
    s_ = _tb_get(_id, "s")
    s_ = re.sub(r"(?<![\w/.])docs/(?= · \d)", "docs/guides", s_)
    s_ = re.sub(r"(?<![\w/.])auth/(?= (?:· )?\d+ of)", "web/auth", s_)
    s_ = re.sub(r"(?<![\w/.])keys/(?= · \d+ of)", "crates/orbyn-core", s_)
    _tb_put(_id, "s", s_)
_tb_sub("risk-raised", "3 of the last 12 merges in auth/ were reverted", "3 of the last 12 merges in web/auth were reverted", where="d")
_tb_sub("risk-high-on", "Switch to Full</span>", "Switch this repo to Full</span>")

# crew-board-expanded: with the extra lines the Passed column no longer shows its third card; like crew-board-many it ends with "+N more" (the count stays 3)
_s = _tb_get("crew-board-expanded", "s")
_ex = [(a, b) for a, b in _tb_cards(_s) if "Update the redirect section of the README" in _s[a:b]]
assert len(_ex) == 1
_s = _s[:_ex[0][0]] + '<div class="cwcap" style="text-align:center;padding:4px">+1 more</div>' + _s[_ex[0][1]:]
_tb_put("crew-board-expanded", "s", _s)
_tb_desc_add("crew-board-expanded", "A column shows as many cards as fit and ends with “+N more”; its count is the real total.")

# crew-board-drag: its columns are narrow; "Medium" no longer fits on the engine line of the Needs you card, so the model line may wrap
_tb_sub("crew-board-drag", '<span class="mdl">DeepSeek V4 · Medium</span>', '<span class="mdl" style="white-space:normal">DeepSeek V4 · Medium</span>')

# the other entries to a new reviewer lane, and the Re-run a check button of the pruned-artifact popover
_tb_sub("lane-same-engine", '<span class="btn">Run a second Security lane on another engine</span>', '<span class="btn">Run a second Security lane on another engine</span>' + _TB_ABT)
_tb_sub("lane-locked", '<span class="ghost">Add another Security lane</span></div>', '<span class="ghost">Add another Security lane</span></div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Add another Security lane: After the beta</span></div>')
_tb_sub("flow-artifact-pruned", '<span class="ghost">Re-run the check</span></div>', '<span class="ghost">Re-run the check</span></div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Re-run the check: ' + _TB_WR + '</span></div>')
_tb_desc_add("flow-artifact-pruned", "Re-run the check is one of the beta’s two writes (the other is Cancel): it re-runs the answer key’s checks through the Crew verifier, not the repo’s own checks, and reads “" + _TB_WR + "”.")
_tb_desc_add("lane-locked", "Add another Security lane is After the beta.")
_tb_sub("escape-route-shifted", "It decides between equal engines. It doesn’t block", "Once counts exist, it will decide between equal engines. It won’t block")
_tb_sub("escape-check-invalid", "Still counted</h6>", "Still recorded</h6>") if "Still counted</h6>" in _tb_get("escape-check-invalid", "s") else _tb_sub("escape-check-invalid", "Still counted", "Still recorded")
