"""Crew final visual pass, round 6 (2026-11-14): rulings from the Engineering sessions (the code wins), then the by-eye pass of the last 47 Crew frames.

Executed by crew.py (exec in its namespace, after crew_part24.py, before build()). Idempotent: crew.py rebuilds the page from its sources, and every edit asserts
that the text it replaces is there.

The page head is PINNED to main's (kit/crew_head_pinned.html). crew.py takes the head from engineer-designs.html, which moved on (#233 to #237: new contrast
tokens, ligature rule, "After the beta" label), so a plain rebuild would restyle every Crew frame. This pass changes frames, not the head: HEAD is the head of main
at 11e3c49 and no CSS is added.

RULINGS (A)
1. needsyou-stop: a Dismiss button beside Open (local to this device, no confirm); rows read "Task {id}".
2. needsyou-source-error: kind chips like the other Needs you frames.
3. needsyou-background: "Background crew · {name}", no engine name.
4. flow-artifacts: the Check results popover lists each check's name and result only; flow-artifact-pruned: "Check log · Tests (auth) · a41c9e2".
5. autonomy-*: area = first two folders of a path, path only; thresholds Proposed; override choices; "Escaped" reads Not measured; promoted frames Planned;
   two new frames (autonomy-demoted-ceiling-lowered, autonomy-criteria-met); needsyou-demoted says Dismiss is remembered on this browser.
6. approval-confirm, guard-approve-myself: "On Linux the dialog may open behind the main window."
7. risk-high-on: unchanged (final label still pending Engineering 2).
"""
import re, os

_HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = open(os.path.join(_HERE, "crew_head_pinned.html"), encoding="utf-8").read()
CSS = ""  # the pinned head already holds every earlier rule; this pass adds none

FP6_LOG = []


def _fp_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_final_pass: no section " + id_)


def _fp_get(id_, where):
    return SECTIONS[_fp_idx(id_)][{"t": 2, "d": 3, "s": 4}[where]]


def _fp_put(id_, where, txt):
    i = _fp_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    SECTIONS[i] = (g, i_, txt if where == "t" else t, txt if where == "d" else d, txt if where == "s" else s)


def _fp_sub(id_, old, new, where="s", count=1):
    txt = _fp_get(id_, where)
    assert txt.count(old) >= 1, ("fix_crew_final_pass", id_, where, old[:140])
    _fp_put(id_, where, txt.replace(old, new, count))


def _fp_rx(id_, rx, new, where="s", flags=re.S):
    txt = _fp_get(id_, where)
    m = re.search(rx, txt, flags)
    assert m, ("fix_crew_final_pass: no match", id_, where, rx[:140])
    _fp_put(id_, where, txt[:m.start()] + m.expand(new) + txt[m.end():])


_TAIL = "Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults that Engineering sets."
_GATE = "A High risk diff in {a} waits for you at the merge gate"


# ============================================================ 1. needsyou-stop
_fp_sub("needsyou-stop", "<span>Login redirect crew · Worker 2 · Claude Code · Sonnet 5.5</span>", "<span>Task 91c4e07</span>")
_fp_sub("needsyou-stop", "<span>Login redirect crew · Worker 1 · Claude Code · Sonnet 5.5</span>", "<span>Task 5b2d8a3</span>")
_fp_sub("needsyou-stop", '<div class="ac"><span class="btn">Open</span></div>', '<div class="ac"><span class="btn">Open</span><span class="ghost">Dismiss</span></div>', count=2)
# the rows list ends with the second row; the note sits under it
_fp_sub("needsyou-stop", '<span class="ghost">Dismiss</span></div></div></div></div></main>',
        '<span class="ghost">Dismiss</span></div></div><div style="padding:0 2px;color:var(--t3);font-size:12px">Dismiss hides this stop on this device.</div></div></div></main>')
_fp_sub("needsyou-stop",
        "with the reason in words and one action, Open, which opens the task. A stop carries no risk or reversibility chip, because its data has none; the row is not amber, and the counts in the sidebar, the tab and the filter agree (2).",
        "with the reason in words and two actions: Open, which opens the task, and Dismiss, which hides the stop on this device only (“Dismiss hides this stop on this device.”) and asks for no confirmation. "
        "The row names the task by its id (“Task 91c4e07”), not a crew or a worker. A stop carries no risk or reversibility chip, because its data has none; the row is not amber, and the counts in the sidebar, the tab and the filter agree (2).",
        where="d")

# ============================================================ 2. needsyou-source-error
_fp_sub("needsyou-source-error", '<div class="cwtool"><span class="fil on">Needs you 2</span><span style="margin-left:auto">',
        '<div class="cwtool"><span class="fil on">Needs you 2</span><span class="fil">Questions 1</span><span class="fil">Main 1</span><span style="margin-left:auto">')
_fp_sub("needsyou-source-error", "The counts count the items shown (2), not the source that did not answer.",
        "The kind chips are the same as in the other Needs you frames and count the items shown (Questions 1, Main 1), not the source that did not answer.", where="d")

# ============================================================ 3. needsyou-background
_fp_sub("needsyou-background", "<span>Background crew · Check dependencies weekly · Claude Code</span>", "<span>Background crew · Check dependencies weekly</span>")
_fp_sub("needsyou-background", "<span>Background crew · Update the docs index · Sonnet 5.5</span>", "<span>Background crew · Update the docs index</span>")
_fp_sub("needsyou-background", "with its source (the background crew and its engine) and one action",
        "with its source (“Background crew · ” and the crew’s name; no engine) and one action", where="d")

# ============================================================ 4. flow-artifacts, flow-artifact-pruned
_fp_sub("flow-artifacts",
        '<span>npm test auth</span><b>exit 0 · 21 s</b><span>tsc --noEmit</span><b>exit 0 · 14 s</b><span>File scope</span><b>exit 0 · just auth/redirect.ts</b><span>Proves</span><b>The listed tests pass. Not that other callers work.</b>',
        '<span>Check 1 of 3</span><b>Tests (auth) · passed</b><span>Check 2 of 3</span><b>Typecheck · passed</b><span>Check 3 of 3</span><b>File scope · passed</b>')
_fp_sub("flow-artifacts", "the check results (each with what it proves and what it doesn’t)",
        "the check results (each check’s name and its result; no command, no exit code)", where="d")
_fp_sub("flow-artifact-pruned", "Check log · npm test auth · a41c9e2", "Check log · Tests (auth) · a41c9e2")
_fp_sub("flow-artifact-pruned", "<b>exit 0 · 21 s · commit a41c9e2</b>", "<b>Passed · commit a41c9e2</b>")

# ============================================================ 6. Linux dialog sentence
_fp_sub("approval-confirm", " Sample: commands", " On Linux the dialog may open behind the main window. Sample: commands", where="d")
_fp_sub("guard-approve-myself", " Sample: commands", " On Linux the dialog may open behind the main window. Sample: commands", where="d")


# ============================================================ 5. autonomy
def _row(area, ceil, now, note, rev, win, merges, dim=False, ceil_dim=False):
    return ('<div><b>%s</b></div><div><span class="apchip %s">%s</span></div><div><span class="apchip %s">%s</span><span class=t13sub>%s</span></div>'
            '<div><b>%s</b></div><div><b>Not measured</b></div><div>%s<span class=t13sub>%s</span></div>'
            % (area, "dim" if ceil_dim else "", ceil, "dim" if dim else "", now, note, rev, win, merges))


R_DOCS = _row("docs/guides", "Full", "Full", "Follows your ceiling", "0 of 12", "14 days", "12 merges")
R_APP = _row("web/app", "Full", "Full", "Follows your ceiling", "0 of 7", "14 days", "7 merges")
R_CORE = _row("crates/orbyn-core", "Full", "Full", "Follows your ceiling", "0 of 6", "14 days", "6 merges")
R_KEYS = _row("crates/orbyn-keys", "On", "On", "Your ceiling is On: the record is shown, nothing changes", "2 of 6", "14 days", "6 merges")
R_CI = _row(".github/workflows", "Full", "Full", "No change until there is data", "Not measured", "14 days", "3 merges")
R_AUTH_OK = _row("web/auth", "Full", "Full", "Follows your ceiling", "1 of 8", "14 days", "8 merges")
R_AUTH_TRIP = _row("web/auth", "Full", "On", "Demoted Sat 7 Nov, 15:36: 2 reverts in 14 days", "2 of 9", "14 days", "9 merges", dim=True)

_HDR = '<div class="h">Area</div><div class="h">Ceiling</div><div class="h">Now</div><div class="h">Reverted</div><div class="h">Escaped</div><div class="h">Window</div>'
_GRID = "minmax(0,1.1fr) 58px minmax(0,1.5fr) 108px 108px 84px"


def _ap_table(rows):
    return ('<div class="aptb t13t" style="grid-template-columns:%s">%s%s</div>' % (_GRID, _HDR, "".join(rows)))


def _ap_set_table(id_, rows):
    s = _fp_get(id_, "s")
    i = s.index('<div class="aptb t13t"')
    j = s.index('<div class="h">Area</div>', i)
    # consume the 6 header cells and every following flat cell
    k = j
    cell = re.compile(r'<div(?: class="h")?>(?:(?!</?div).)*</div>', re.S)
    while True:
        m = cell.match(s, k)
        if not m:
            break
        k = m.end()
    assert s[k:k + 6] == "</div>", (id_, s[k:k + 40])
    s = s[:i] + _ap_table(rows) + s[k + 6:]
    _fp_put(id_, "s", s)


_OLD_INTRO = ("Your Autopilot mode is the ceiling: no area goes higher. For each area of the code Crew counts reverts and escapes over a rolling window. "
              "If an area crosses the threshold it drops from Full to On and says why, and it returns when its record recovers. An area can also earn Full from On with a clean record. "
              "A rate needs enough merges: below that the row says “Not enough data” and nothing changes.")
_NEW_INTRO = ("Your Autopilot mode is the ceiling: no area goes higher. An area is the first two folders of a path, such as web/app. For each area Crew counts merges and reverts over a rolling window. "
              "If an area whose ceiling is Full has at least 5 merges in the window and at least 2 of them reverted, it drops to On and says why; it returns when its record recovers. "
              "Below 5 merges the row says “Not enough data” and nothing changes. Escapes are not measured. These thresholds are Proposed.")


def _ap_intro(id_):
    _fp_sub(id_, _OLD_INTRO, _NEW_INTRO)


def _ap_asof(id_, old, new):
    _fp_sub(id_, ">As of %s<" % old, ">As of %s<" % new)


_PANEL_END = '<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="ghost">Open the thresholds'


def _ap_panel(id_, html_):
    """replace everything between the end of the table and the 'Open the thresholds' buttons"""
    s = _fp_get(id_, "s")
    i = s.index('<div class="aptb t13t"')
    # table end: after the last flat cell
    k = s.index('<div class="h">Area</div>', i)
    cell = re.compile(r'<div(?: class="h")?>(?:(?!</?div).)*</div>', re.S)
    while True:
        m = cell.match(s, k)
        if not m:
            break
        k = m.end()
    k += 6  # </div> of the table
    e = s.index(_PANEL_END, k)
    _fp_put(id_, "s", s[:k] + html_ + s[e:])


def _fbx(title, rows, buttons="", foot=""):
    kv = "".join("<span>%s</span><b>%s</b>" % (a, b) for a, b in rows)
    btn = ('<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">%s</div>' % buttons) if buttons else ""
    ft = ('<p style="margin:6px 0 0;color:var(--t3);font-size:12px;line-height:1.5">%s</p>' % foot) if foot else ""
    return '<div class="fbx"><h6>%s</h6><div class="fkv">%s</div>%s%s</div>' % (title, kv, ft, btn)


# ---- the table
_ap_intro("autonomy-table")
_ap_set_table("autonomy-table", [R_AUTH_OK, R_DOCS, R_APP, R_CORE, R_KEYS, R_CI])
_fp_put("autonomy-table", "d",
        "Under Autopilot, each area of the code has its own line. An area is the first two folders of a path (web/app, crates/orbyn-core), and only the path is shown. The line has your ceiling "
        "(the mode you chose, which no area goes above), the mode it is in now, and its record: reverts over the window, with the sample under every figure. Escapes are not measured, so that column reads “Not measured”. "
        "Here every area follows your ceiling. crates/orbyn-keys has a ceiling of On, so it stays On even with 2 of 6 merges reverted: the circuit breaker only demotes an area whose ceiling is Full, to On, and never changes a ceiling of On or Off; the record is still shown. "
        ".github/workflows has too few merges, so the row says “Not enough data” and nothing changes. " + _TAIL)

# ---- tripped
_ap_intro("autonomy-tripped")
_ap_set_table("autonomy-tripped", [R_AUTH_TRIP, R_DOCS, R_APP, R_CORE, R_KEYS, R_CI])
_ap_panel("autonomy-tripped", _fbx("Why web/auth moved from Full to On", [
    ("The record", "2 reverts in 14 days, in 9 merges (a trip needs 5 merges and 2 reverted)"),
    ("Reverts", "Rename the legacy returnTo helper (Sat 7 Nov, 15:34, reverted by Crew) and Move session helpers to web/auth/session.ts (Tue 3 Nov, reverted by you)"),
    ("What changed", "A High risk diff in web/auth waits for you at the merge gate. Low and Medium still merge by themselves. The risk tier itself is unchanged."),
    ("It returns when", "14 days have passed since the last revert with none, and 5 merges since then with none reverted (Proposed)"),
    ("Your ceiling", "Full: the circuit breaker only demotes an area whose ceiling is Full, to On, and it never goes above the ceiling"),
], '<span class="ghost">Override…</span><span class="ghost">Open the two reverts</span>'))
_fp_put("autonomy-tripped", "d",
        "When an area’s record crosses the threshold (at least 5 merges in the window and at least 2 of them reverted), an area whose ceiling is Full drops to On, by itself, and the row says when and why in the same line: "
        "“Demoted Sat 7 Nov, 15:36: 2 reverts in 14 days”. That area moves and every other area keeps its mode. The effect is one thing: a High risk diff in web/auth waits for you at the merge gate; "
        "Low and Medium still merge by themselves, and the risk tier itself is unchanged. The panel names the two reverts, says when the area returns, and offers Override and the ledger. " + _TAIL)
_fp_put("autonomy-tripped", "t", "Autopilot by area: the circuit breaker tripped")

# ---- recovering
_ap_intro("autonomy-recovering")
_ap_set_table("autonomy-recovering", [
    _row("web/auth", "Full", "On", "Recovering: day 7 of 14 with no revert; 3 of 5 merges since, none reverted", "0 of 3", "7 days", "3 merges", dim=True),
    R_DOCS, R_APP, R_CORE, R_KEYS, R_CI])
_ap_panel("autonomy-recovering",
          '<div class="fbx"><h6>web/auth is recovering</h6><div class="t13who">'
          '<div><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg><span>No revert since Sat 7 Nov, 15:34: 7 of the 14 days.</span></div>'
          '<div><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg><span>3 of the 5 merges needed since then, none reverted. Nothing returns before both counts are met.</span></div></div>'
          '<p style="margin:6px 0 0;color:var(--t3);font-size:12px;line-height:1.5">A new revert in this area starts the count again. A High risk diff in web/auth still waits for you at the merge gate.</p></div>')
_fp_put("autonomy-recovering", "d",
        "While an area is demoted the row counts toward its return in plain counts, never a bar: the days since the last revert with none out of 14, and the merges since then with none reverted out of the 5 needed (Proposed). "
        "Both have to be met. A new revert starts the count again, and the panel says so. " + _TAIL)

# ---- restored
_ap_intro("autonomy-restored")
_ap_set_table("autonomy-restored", [
    _row("web/auth", "Full", "Full", "Restored Sat 21 Nov, 16:10 at a merge: 14 days with no revert, 6 merges since", "0 of 6", "14 days", "6 merges"),
    R_DOCS, R_APP, R_CORE, R_KEYS, R_CI])
_ap_asof("autonomy-restored", "Sat 21 Nov 2026, 09:00", "Sat 21 Nov 2026, 16:10")
_ap_panel("autonomy-restored",
          '<div class="fbx"><h6>web/auth is back on Full</h6><p>14 days had passed since the last revert, with 6 merges since then and none reverted. The criteria were met on Sat 21 Nov at 15:34, '
          'and web/auth returned to your ceiling at the next merge, at 16:10. The two reverts that tripped it stay in the ledger and in the dashboard history. If the record worsens again, it drops again.</p></div>')
_fp_put("autonomy-restored", "d",
        "At the first merge after the criteria are met the area returns to your ceiling and the row says when and on what record. The history is kept: the dashboard shows each change of mode with its reason. " + _TAIL)

# ---- criteria met (new): placed after autonomy-recovering
_g, _i, _t, _d, _s = SECTIONS[_fp_idx("autonomy-recovering")]
_s2 = _s
_s2 = re.sub(r"Recovering: day 7 of 14 with no revert; 3 of 5 merges since, none reverted", "Criteria met Sat 21 Nov, 15:34; returns at the next merge", _s2)
_s2 = _s2.replace(">As of Sat 14 Nov 2026, 10:00<", ">As of Sat 21 Nov 2026, 15:40<")
assert _s2 != _s and "Criteria met" in _s2 and "15:40" in _s2
_s2 = _s2.replace('<div><b>0 of 3</b></div><div><b>Not measured</b></div><div>7 days<span class=t13sub>3 merges</span></div>',
                  '<div><b>0 of 6</b></div><div><b>Not measured</b></div><div>14 days<span class=t13sub>6 merges</span></div>', 1)
assert "0 of 6" in _s2
_k = _s2.index('<div class="fbx"><h6>web/auth is recovering</h6>')
_e = _s2.index(_PANEL_END)
_s2 = (_s2[:_k] +
       '<div class="fbx"><h6>web/auth meets the criteria, and returns at the next merge</h6><div class="t13who">'
       '<div><svg class="ic sm" aria-hidden="true"><use href="#i-ok"/></svg><span>No revert since Sat 7 Nov, 15:34: 14 of the 14 days.</span></div>'
       '<div><svg class="ic sm" aria-hidden="true"><use href="#i-ok"/></svg><span>6 merges since then, none reverted (5 needed).</span></div></div>'
       '<p style="margin:6px 0 0;color:var(--t3);font-size:12px;line-height:1.5">Both counts are met, but the restore is checked at a merge, not on a clock. '
       'web/auth stays on On until the next merge in it, and a High risk diff there still waits for you at the merge gate until then.</p></div>' + _s2[_e:])
_d2 = ("The criteria are met, and the area has not returned yet. The restore is checked at a merge in that area, not on a clock, so there can be a gap between meeting the criteria and the row changing. "
       "The row says “Criteria met; returns at the next merge”, and until then a High risk diff in web/auth still waits for you at the merge gate. " + _TAIL)
SECTIONS.insert(_fp_idx("autonomy-recovering") + 1, (_g, "autonomy-criteria-met", "Autopilot by area: criteria met, returns at the next merge", _d2, _s2))

# ---- low data
_ap_intro("autonomy-lowdata")
_ap_set_table("autonomy-lowdata", [
    _row("web/auth", "Full", "Full", "No change until there is data", "Not measured", "14 days", "3 merges"),
    _row("crates/orbyn-core", "Full", "Full", "No change until there is data", "Not measured", "14 days", "3 merges"),
    _row("web/app", "Full", "Full", "No change until there is data", "Not measured", "14 days", "3 merges"),
    R_CI])
_ap_panel("autonomy-lowdata",
          '<div class="fbx"><h6>Not enough data: each area has fewer than 5 merges</h6><p>A trip needs at least 5 merges in the window. Below that Crew shows the merges themselves and changes nothing: '
          'no area is demoted on a handful of merges, and an area that was never measured says “Not measured”.</p></div>')
_fp_put("autonomy-lowdata", "d",
        "On a new repo, or in a quiet area, the window holds too few merges to say anything. Each row says “Not enough data” with the merges it has, shows “Not measured”, and keeps your ceiling. "
        "Crew never demotes an area on fewer than 5 merges in the window. " + _TAIL)

# ---- override (menu)
_ap_intro("autonomy-override")
_ap_set_table("autonomy-override", [R_AUTH_TRIP, R_DOCS, R_APP, R_CORE, R_KEYS, R_CI])
_fp_rx("autonomy-override", r'<div class="hd">.*?</small></div></div></div></main>',
       '<div class="hd">web/auth is on On. What should it follow?</div>'
       '<div class="it on"><span style="width:16px"><svg class="ic sm" aria-hidden="true"><use href="#i-ok"/></svg></span><div><b>Follow the record</b><small>The default. It returns by itself when the record recovers</small></div></div>'
       '<div class="it"><span style="width:16px"></span><div><b>Keep the ceiling</b><small>Full, your ceiling. Needs an acknowledgement; a new trip clears it</small></div></div>'
       '<div class="it"><span style="width:16px"></span><div><b>Off</b><small>Everything in web/auth waits for you</small></div></div>'
       '<div class="hd" style="text-transform:none;letter-spacing:0">Only you can change this. Never above the ceiling.</div></div></main>')
_fp_put("autonomy-override", "d",
        "A person can overrule the record for one area, from its row. Only a person can: no worker and no Crew action changes it. The choices are Follow the record (the default), Keep the ceiling (here Full) and Off, "
        "and the choice never goes above the ceiling. Keep the ceiling asks for a deliberate step with an acknowledgement, and a new trip clears it: the area then follows the record again. " + _TAIL)

# ---- override warning (dialog)
_ap_intro("autonomy-override-warning")
_ap_set_table("autonomy-override-warning", [R_AUTH_TRIP, R_DOCS, R_APP, R_CORE, R_KEYS, R_CI])
_fp_rx("autonomy-override-warning", r'<h4>Keep Full for auth/\?</h4>.*?</div></div></div></div></div></main>',
       '<h4>Keep the ceiling for web/auth?</h4>'
       '<p>web/auth is on On because 2 of its last 9 merges were reverted in 14 days. If you keep the ceiling (Full), a High risk diff in web/auth merges by itself again, without waiting for you at the merge gate.</p>'
       '<div class="fbx"><div class="fkv"><span>The record</span><b>2 reverts in 14 days · 9 merges</b>'
       '<span>What you risk</span><b>A High risk diff in web/auth can reach main before you have looked at it. You review it afterwards, at the top of your Review queue.</b>'
       '<span>How long</span><b>Until a new trip. If web/auth is demoted again, Keep the ceiling is cleared and the area follows the record. Crew keeps measuring web/auth and shows the record next to it.</b></div></div>'
       '<div style="display:flex;gap:8px;align-items:flex-start;font-size:12.5px;line-height:1.45;color:var(--t1)"><span class="apck"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg></span>'
       '<span>I understand that High risk diffs in web/auth will merge without waiting for me.</span></div>'
       '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Only you can make this choice. It is logged with the time. It never raises an area above your ceiling, and the hard-denied list still applies.</p>'
       '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Keep the ceiling</span></div></div></div></div></div></main>', )
_fp_put("autonomy-override-warning", "d",
        "Keeping the ceiling asks first, with the record in numbers and what is at risk in words: High risk diffs in that area would merge without waiting for you at the merge gate. "
        "The person has to acknowledge it (the box is ticked here) before the button works. Only a person can make this choice. It is logged, it never goes above your ceiling, and a new trip clears it. " + _TAIL)

# ---- promoted (Planned)
_ap_intro("autonomy-promoted")
_ap_set_table("autonomy-promoted", [
    R_AUTH_OK, R_DOCS,
    _row("web/app", "Full", "Full", "Promoted from On, Sat 31 Oct, 10:00", "0 of 22", "30 days", "22 merges"),
    R_CORE, R_KEYS, R_CI])
_fp_sub("autonomy-promoted", 'Crew › Autopilot by area<span class="cwpv">Preview</span>', 'Crew › Autopilot by area<span class="cwpv">Preview</span><span class="cwpv">Planned</span>')
_ap_panel("autonomy-promoted",
          _fbx("web/app earned Full (Planned)", [
              ("It started on", "Started on On because web/app had no record when Autopilot was switched on"),
              ("It earned Full", "22 merges in 30 days with none reverted"),
              ("The rule", "20 merges in 30 days with none reverted moves an area from On to Full (Proposed)"),
              ("Your ceiling", "Full: no area goes above it"),
          ], foot="If web/app gets 2 reverts in a window of at least 5 merges, the circuit breaker can move it back to On."))
_fp_put("autonomy-promoted", "t", "Autopilot by area: earning upward (Planned)")
_fp_put("autonomy-promoted", "d",
        "Planned, after the beta: earning upward is not in v1. An area could also earn autonomy: web/app started on On because it had no record, and after 22 merges in 30 days with none reverted it moves to Full. "
        "The row would say when and on what record, the panel gives the rule, and the ceiling is stated: no area ever goes above the mode you chose. " + _TAIL)

# ---- thresholds
_s = _fp_get("autonomy-thresholds", "s")
_a = _s.index('<div class="cwdlgx">')
_b = _s.index('<div class="t13row"><span class="t13mk">Sample data</span>')


def _setrow(name, small, val, planned=False):
    return ('<div class="setrow"><div><b>%s</b><small>%s</small></div><span class="sv ro">%s</span></div>' % (name, small, val + ('<span class="cwpv">Planned</span>' if planned else "")))


_new_rows = ('<div class="cwdlgx">'
             + _setrow("Window", "How far back Crew counts merges and reverts for an area.", "14 days · Proposed")
             + _setrow("Merges needed", "Below this many merges in the window an area says “Not enough data” and nothing changes.", "5 · Proposed")
             + _setrow("Demote when", "An area whose ceiling is Full drops to On. A ceiling of On or Off is never changed.", "5 merges, 2 reverted · Proposed")
             + _setrow("Return when", "A demoted area goes back to Full once 14 days have passed since its last revert and 5 merges since then were none reverted. Checked at a merge; counts only.", "14 days, 5 merges · Proposed")
             + _setrow("Earn upward", "An area on On moves to Full after a clean record. Never above your ceiling.", "20 merges in 30 days · Proposed", planned=True)
             + '</div>'
             + '<div class="fbx"><h6>What counts</h6><div class="fkv"><span>An area</span><b>The first two folders of a path, such as web/app or crates/orbyn-core</b>'
               '<span>A revert</span><b>A merge that Crew or you reverted, counted against the area it touched most</b>'
               '<span>An escape</span><b>Not measured</b>'
               '<span>Effect</span><b>While an area is on On, a High risk diff in it waits for you at the merge gate. The risk tier itself is unchanged.</b></div></div>')
_fp_put("autonomy-thresholds", "s", _s[:_a] + _new_rows + _s[_b:])
_fp_put("autonomy-thresholds", "d",
        "The defaults that decide when an area drops and when it returns, read-only, each marked Proposed because Engineering sets the real values; they are not read from the repo file. "
        "Earning upward is Planned. Override is a person’s choice, not a threshold, and is listed under the thresholds for completeness. " + _TAIL)

# ---- narrow window
def _card(area, ceil, now, note, sub, dim=False):
    return ('<div class="t13cd"><div class="t"><b>%s</b><span class="t13row"><span class="apchip ">%s</span><span style="color:var(--t3)">ceiling</span></span>'
            '<span style="margin-left:auto"><span class="apchip %s">%s</span></span></div><span>%s</span><span class="t13sub">%s</span></div>'
            % (area, ceil, "dim" if dim else "", now, note, sub))


_s = _fp_get("autonomy-narrow", "s")
_a = _s.index('<div class="t13cd">')
_b = _s.index('<div class="t13row"><span class="ghost">Open the thresholds')
_cards = (_card("web/auth", "Full", "On", "Demoted Sat 7 Nov, 15:36: 2 reverts in 14 days.", "2 of 9 reverted · Escaped: Not measured · 14 days · 9 merges", dim=True)
          + _card("docs/guides", "Full", "Full", "Follows your ceiling.", "0 of 12 reverted · Escaped: Not measured · 14 days · 12 merges")
          + _card("web/app", "Full", "Full", "Follows your ceiling.", "0 of 7 reverted · Escaped: Not measured · 14 days · 7 merges")
          + _card("crates/orbyn-keys", "On", "On", "Your ceiling is On: the record is shown, nothing changes.", "2 of 6 reverted · Escaped: Not measured · 14 days · 6 merges")
          + _card(".github/workflows", "Full", "Full", "Not enough data: 3 of 5 merges. No change.", "Reverted: Not measured · Escaped: Not measured · 14 days · 3 merges"))
_fp_put("autonomy-narrow", "s", _s[:_a] + _cards + _s[_b:])
_fp_put("autonomy-narrow", "d",
        "In a narrow window the Settings categories sit behind one “Crew” row and each area is a card: its path, your ceiling, the mode it is in now with the reason, and its record with the window and sample. "
        "The same override and thresholds are one tap away. " + _TAIL)

# ---- ceiling lowered while demoted (new): placed after autonomy-tripped
_g, _i, _t, _d, _s = SECTIONS[_fp_idx("autonomy-tripped")]
_s3 = _s
_i0 = _s3.index('<div class="aptb t13t"')
_s3 = _s3.replace(">As of Sat 7 Nov 2026, 15:36<", ">As of Sat 7 Nov 2026, 17:05<")
assert "Your mode: Full · the ceiling" in _s3
_s3 = _s3.replace("Your mode: Full · the ceiling", "Your mode: Full · the ceiling (web/auth: Off)", 1)
assert "17:05" in _s3
_tbl = _ap_table([_row("web/auth", "Off", "Off", "Your ceiling is Off: it wins over the demotion", "2 of 9", "14 days", "9 merges", dim=True, ceil_dim=True),
                  R_DOCS, R_APP, R_CORE, R_KEYS, R_CI])
_a3 = _s3.index('<div class="aptb t13t"')
_k3 = _s3.index('<div class="h">Area</div>', _a3)
_cell = re.compile(r'<div(?: class="h")?>(?:(?!</?div).)*</div>', re.S)
while True:
    _m = _cell.match(_s3, _k3)
    if not _m:
        break
    _k3 = _m.end()
_k3 += 6
_e3 = _s3.index(_PANEL_END)
_s3 = (_s3[:_a3] + _tbl +
       _fbx("web/auth: the ceiling wins", [
           ("What you did", "Lowered the ceiling for web/auth from Full to Off, Sat 7 Nov, 17:05, while web/auth was on On"),
           ("What the row shows", "Ceiling Off, Now Off. An area never goes above its ceiling, so the demotion to On changes nothing."),
           ("The record", "2 of 9 merges reverted in 14 days: still shown, and still counted"),
           ("While it is Off", "Everything in web/auth waits for you"),
           ("If you raise it", "To Full: web/auth follows the record again, so it is on On until it recovers. To On: it stays On."),
       ]) + _s3[_e3:])
_d3 = ("An area is on On because of its record, and then you lower its ceiling to Off. The ceiling wins: no area goes above its ceiling, so the row shows Ceiling Off and Now Off, and the demotion to On no longer changes anything. "
       "The record (2 of 9 reverted) is still shown. If you raise the ceiling back to Full, the area follows the record again: it is on On until it recovers. " + _TAIL)
SECTIONS.insert(_fp_idx("autonomy-tripped") + 1, (_g, "autonomy-demoted-ceiling-lowered", "Autopilot by area: ceiling lowered while demoted", _d3, _s3))

# ---- risk-demoted
_fp_sub("risk-demoted", "<span>auth/login.ts (an auth path)</span>", "<span>web/auth/login.ts (an auth path)</span>")
_fp_sub("risk-demoted", "<span>auth/ · 2 of 15 · last 60 days</span>", "<span>web/auth · 2 of 15 · last 60 days</span>")
_fp_sub("risk-demoted", "<span>Area auth is on On: 2 reverts in 14 days · 9 merges</span>", "<span>Area web/auth is on On: 2 reverts in 14 days · 9 merges</span>")
_fp_sub("risk-demoted", "<p>auth/ is on On after 2 reverts in 14 days, so a High risk change in auth/ now waits for you before it merges.</p>",
        "<p>web/auth is on On after 2 reverts in 14 days, so a High risk diff in web/auth waits for you at the merge gate. The risk tier is unchanged: it stays Medium.</p>")
_fp_sub("risk-demoted", "<span>docs/login.md</span>", "<span>docs/guides/login.md</span>")
_fp_sub("risk-demoted", "<span>Area docs is on Full: 0 reverts in 14 days · 12 merges</span>", "<span>Area docs/guides is on Full: 0 reverts in 14 days · 12 merges</span>")
_fp_sub("risk-demoted", "<p>docs/ follows your ceiling, Full.", "<p>docs/guides follows your ceiling, Full.")
_fp_sub("risk-demoted",
        "Here auth/ is on On because of 2 reverts in 14 days, with the sample: “Area auth is on On: 2 reverts in 14 days”. The mode does not change the tier: the tier stays Medium, which still merges by itself under On. A High change in this area would wait for you before the merge.",
        "Here web/auth is on On because of 2 reverts in 14 days, with the sample: “Area web/auth is on On: 2 reverts in 14 days”. The mode does not change the risk tier: the tier stays Medium, which still merges by itself under On. "
        "The only effect is that a High risk diff in this area waits for you at the merge gate.", where="d")

# ---- review-demoted
_s = _fp_get("review-demoted", "s")
_s = _s.replace("Auth moved from Full to On at 15:36.", "web/auth moved from Full to On at 15:36.")
_s = _s.replace("A High risk change in auth/ now waits for you before it merges; Low and Medium still merge by themselves.",
                "A High risk diff in web/auth now waits for you at the merge gate; Low and Medium still merge by themselves.")
_s = _s.replace("Auth is on On: 2 reverts in 14 days", "web/auth is on On: 2 reverts in 14 days")
_s = re.sub(r"(?<![\w/])auth/(login|redirect)\.ts", r"web/auth/\1.ts", _s)
_s = _s.replace("docs/login.md", "docs/guides/login.md")
assert "web/auth/login.ts" in _s and "web/auth moved" in _s
_fp_put("review-demoted", "s", _s)
_fp_sub("review-demoted", "“Auth is on On: 2 reverts in 14 days”", "“web/auth is on On: 2 reverts in 14 days”", where="d")

# ---- review-promoted (Planned)
_fp_sub("review-promoted", "<b>web/ earned Full on Sat 31 Oct, 10:00.</b> 22 merges in 30 days with no revert and no escape. A High risk change in web/ now merges by itself and goes to the top of this queue.",
        "<b>web/app earned Full on Sat 31 Oct, 10:00.</b> <span class=\"cwpv\">Planned</span> 22 merges in 30 days with none reverted. A High risk change in web/app now merges by itself and goes to the top of this queue.")
_s = _fp_get("review-promoted", "s")
_s = _s.replace("Promoted: web is on Full", "Promoted: web/app is on Full").replace("web/session.ts", "web/app/session.ts").replace("web/shortcuts.ts", "web/app/shortcuts.ts")
_fp_put("review-promoted", "s", _s)
_d = _fp_get("review-promoted", "d")
assert "“Promoted: web is on Full”" in _d
_d = _d.replace("When an area earns Full the queue says so", "Planned, after the beta: earning upward is not in v1. When an area earns Full the queue would say so").replace("“Promoted: web is on Full”", "“Promoted: web/app is on Full”")
_fp_put("review-promoted", "d", _d)
_fp_put("review-promoted", "t", _fp_get("review-promoted", "t") + " (Planned)")

# ---- needsyou-demoted
_fp_sub("needsyou-demoted", "<b>Auth moved from Full to On: 2 reverts in 14 days. Review or override.</b>", "<b>web/auth moved from Full to On: 2 reverts in 14 days. Review or override.</b>")
_fp_sub("needsyou-demoted",
        "Nothing is blocked. A High risk change in auth/ now waits for you before it merges; Low and Medium still merge by themselves.</div>",
        "Nothing is blocked. A High risk diff in web/auth now waits for you at the merge gate; Low and Medium still merge by themselves. Dismiss is remembered on this browser.</div>")
_fp_sub("needsyou-demoted", "“Auth moved from Full to On: 2 reverts in 14 days. Review or override.”", "“web/auth moved from Full to On: 2 reverts in 14 days. Review or override.”", where="d")
_fp_sub("needsyou-demoted", "and Dismiss clears it.", "and Dismiss clears it (“Dismiss is remembered on this browser.”).", where="d")

FP6_NEW = ["autonomy-demoted-ceiling-lowered", "autonomy-criteria-met"]

# ============================================================ by-eye pass: defects found (frames in the 47)
# dash-breakdown / dash-area-history: the area is the first two folders of a path, as in Autopilot by area; escapes are not measured; earning upward is Planned
_s = _fp_get("dash-breakdown", "s")
assert ">docs/</b>" in _s and ">auth/</b>" in _s and ">web/</b>" in _s
_s = _s.replace("<b>docs/</b>", "<b>docs/guides</b>").replace("<b>auth/</b>", "<b>web/auth</b>").replace("<b>web/</b>", "<b>web/app</b>")
_fp_put("dash-breakdown", "s", _s)

_s = _fp_get("dash-area-history", "s")
for _old, _new in [
        ("<div><b>auth/</b></div><div><b>On</b>", "<div><b>web/auth</b></div><div><b>On</b>"),
        ('<div><b>1 of 9</b><span class=t13sub>escaped · 14 days</span></div>', '<div><b>Not measured</b></div>'),
        ("<div><b>docs/</b></div>", "<div><b>docs/guides</b></div>"),
        ('<div><b>0 of 12</b><span class=t13sub>escaped · 14 days</span></div>', '<div><b>Not measured</b></div>'),
        ("<div><b>web/</b></div><div><b>Full</b><span class=t13sub>promoted Sat 31 Oct</span></div>", "<div><b>web/app</b></div><div><b>Full</b><span class=t13sub>promoted Sat 31 Oct (Planned)</span></div>"),
        ('<div><b>0 of 22</b><span class=t13sub>escaped · 30 days</span></div>', '<div><b>Not measured</b></div>'),
        ("<div><b>ci/</b></div><div><b>Full</b>", "<div><b>.github/workflows</b></div><div><b>Full</b>"),
        ('<div><b>Not measured</b><span class=t13sub>3 merges</span></div></div><h5', '<div><b>Not measured</b></div></div><h5'),
        ("<span>Sat 7 Nov, 15:36</span><b>auth/</b>", "<span>Sat 7 Nov, 15:36</span><b>web/auth</b>"),
        ("<span>Sat 31 Oct, 10:00</span><b>web/</b><span>On → Full</span><span>Earned: 22 merges in 30 days, no revert or escape</span>",
         '<span>Sat 31 Oct, 10:00</span><b>web/app</b><span>On → Full <span class="cwpv">Planned</span></span><span>Earned: 22 merges in 30 days, none reverted</span>'),
        ("<span>Sun 25 Oct, 09:00</span><b>ci/</b>", "<span>Sun 25 Oct, 09:00</span><b>.github/workflows</b>")]:
    assert _old in _s, _old[:80]
    _s = _s.replace(_old, _new, 1)
# the longest area path (.github/workflows) needs a wider Area column in the history table
_a = _s.index('<div class="t13tl">')
_b = _s.index('<div class="fbx"><h6>How to read this</h6>', _a)
_blk = _s[_a:_b]
_blk = _blk.replace('<div class="h"><span>When</span>', '<div class="h" style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>When</span>', 1)
_blk = _blk.replace('<div><span>', '<div style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>')
assert _blk.count("138px") == 4, _blk.count("138px")
_s = _s[:_a] + _blk + _s[_b:]
_fp_put("dash-area-history", "s", _s)
_fp_sub("dash-area-history", "An area with too few merges says “Not measured”.",
        "An area is the first two folders of a path, and only the path is shown. An area with too few merges says “Not measured”, and escapes are not measured, so that column reads “Not measured”. Earning upward is Planned.", where="d")

# crew-board-drag: the description said the dimmed columns "say" nothing can be dropped there; the frame draws them dimmed only
_fp_sub("crew-board-drag", "Every other column dims and says nothing can be dropped there", "Every other column dims: nothing can be dropped there", where="d")
