"""Crew Autopilot by area follows the built page (2026-11-15): Engineering 2's app PR orbyn-dev/orbyn-engineering#573 (slice 4j, PR C), rulings of the lead session.

Executed by crew.py (exec in its namespace, after fix_crew_map_lanes_list.py, before build()), so it reuses the helpers of fix_crew_taskboard.py (_tb_get, _tb_put, _tb_idx,
_tb_div_end) and fix_crew_strings_resync.py (_cs_edit, _cs_sub, _EDITS), and of crew_part13.py (mk, LINK13, RUNAS_UI, SAMPLE13). Idempotent: crew.py rebuilds the page from its
sources and every edit asserts the text it replaces and its count. No CSS is added: every piece uses the existing classes (cwsheet, aptb, t13*, apchip, fbx, fkv, cwmenu, cwdlg, cwpv,
ghost, setrow) and the tokens. Wording is the code's (web/src/features/crew/autopilot/approvals/AutonomyAreas.tsx, AutonomyThresholds.tsx, areas.ts of #573), nothing else.

1. One ceiling per repo (service and code): "Repo ceiling: Full · change it in Settings › Crew" is said once in the page header; the table has no ceiling column (Area, Now, Reverted,
   Escaped, Window); the Now cell is the effective mode and its state. autonomy-demoted-ceiling-lowered is the repo ceiling lowered to Off: every row is Off.
2. Override…: the button is on the panels of a lowered area (tripped, recovering, criteria met, ceiling wins) and of a restored one, and in the row of an overridden area; the menu names
   the area and what it is on now, marks the current choice, and Follow the record (the default) restores. NEW autonomy-overridden draws a held choice. NEW
   autonomy-override-off-warning: Off asks first, with the same acknowledgement as Keep the ceiling.
3. Not served: when the recovery clock restarted, who reverted, when the ceiling was lowered. Those lines are gone (counts stay: window 14 days, a trip is at least 5 merges and 2 reverted,
   return is 14 days with none and 5 merges with none reverted, the breaker only demotes Full to On, the effect is a High risk diff waiting at the merge gate, Escaped is Not measured).
4. NEW autonomy-empty (no area has merges: the app draws the head row only, the sentence is Planned), autonomy-repos (the page takes ?repo= or the first project; the selector is
   Planned), autonomy-entry (Settings › Crew row that opens the page: Planned), and a back link on autonomy-thresholds (Planned).
5. autonomy-promoted (and review-promoted) stay Planned: earning upward is not built; only the table's columns and the header chip follow the repo ceiling there.
"""

_AC_SNAP = {r[1]: r for r in SECTIONS}   # the sections as they are before this file: the byte-identity check at the end undoes this file's edits against it
_AC_E0 = len(_EDITS)
_AC = {}        # ledger: item -> ids changed
_AC_NEW = []    # new ids


def _acl(item, *ids):
    lst = _AC.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


_AC_PL = '<span class="cwpv" title="%s">Planned</span>'
_AC_SHEET = '<div class="cwsheet" style="max-width:760px;margin-top:44px">'


def _ac_bounds(id_, open_tag):
    s = _tb_get(id_, "s")
    assert s.count(open_tag) == 1, ("fix_crew_autonomy_c", id_, open_tag[:70], s.count(open_tag))
    a = s.index(open_tag)
    return s, a, _tb_div_end(s, a)


def _ac_set_inner(id_, open_tag, inner):
    """replace what is inside the one <div> that begins with open_tag, as one recorded edit"""
    s, a, b = _ac_bounds(id_, open_tag)
    i, j = a + len(open_tag), b - len("</div>")
    _cs_edit(id_, "s", s[i:j], inner)


def _ac_set_block(id_, marker, new_html):
    """replace the whole <div> that begins with marker (the one copy)"""
    s, a, b = _ac_bounds(id_, marker)
    _cs_edit(id_, "s", s[a:b], new_html)


def _ac_inner(id_, open_tag):
    s, a, b = _ac_bounds(id_, open_tag)
    return s[a + len(open_tag):b - len("</div>")]


def _ac_desc(id_, text, item):
    old = _tb_get(id_, "d")
    _cs_edit(id_, "d", old, text + " " + SAMPLE13)
    _acl(item, id_)


def _ac_title(id_, text):
    _cs_edit(id_, "t", _tb_get(id_, "t"), text)


def _ac_height(id_, old_h, new_h, wide=""):
    _cs_sub(id_, 'class="app uni has-side collapsed" style="%sheight:%dpx"' % (wide, old_h), 'class="app uni has-side collapsed" style="%sheight:%dpx"' % (wide, new_h))


def _ac_add_after(after_id, id_, title, desc, s):
    assert id_ not in [r[1] for r in SECTIONS], ("already there", id_)
    i = _tb_idx(after_id)
    SECTIONS.insert(i + 1, (SECTIONS[i][0], id_, title, desc + " " + SAMPLE13, s))
    _AC_NEW.append(id_)


# ================================================================== the code's pieces (AutonomyAreas.tsx, areas.ts)
_AC_LEAD = ('<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">Your Autopilot mode is the ceiling: no area goes higher. An area is the first two folders of a path, such as web/app. '
            'For each area Crew counts merges and reverts over a rolling window. If an area whose ceiling is Full has at least 5 merges in the window and at least 2 of them reverted, it drops to On and says why; '
            'it returns when its record recovers. Below 5 merges the row says “Not enough data” and nothing changes. Escapes are not measured. These thresholds are Proposed.</p>')
_AC_H3 = '<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Autopilot by area%s</h3>'
_AC_HEAD = _AC_H3 % '<span class="cwpv">Preview</span>'
_AC_WH = "minmax(0,1.1fr) minmax(0,1.9fr) 108px 108px 84px"
_AC_COLS = ["Area", "Now", "Reverted", "Escaped", "Window"]


def _ac_chips(ceiling="Full", repo=None):
    return '<div class="t13row">%s%s%s%s</div>' % (repo or mk("Repo: orbyn-engineering", "folder"), mk("Repo ceiling: %s · change it in Settings › Crew" % ceiling), mk("Window: 14 days"), mk("Sample data"))


def _ac_asof(text):
    return '<span class="t13sub" style="margin:0">As of %s</span>' % text


def _ac_chip(mode, dim=False):
    """ModeChip: quiet when the mode is Off or the area sits below its ceiling, else plain (the code draws no green)"""
    return '<span class="apchip %s">%s</span>' % ("dim" if dim else "", mode)


def _ac_row(area, mode, why, rev, days, merges, dim=False, btn=False):
    b = '<span class="ghost" style="margin-top:6px">Override…</span>' if btn else ""
    return ('<div><b>%s</b></div><div>%s<span class=t13sub>%s</span>%s</div><div><b>%s</b></div><div><b>Not measured</b></div><div>%s<span class=t13sub>%d merges</span></div>'
            % (area, _ac_chip(mode, dim), why, b, rev, days, merges))


def _ac_table(rows):
    h = '<div class="h">' + '</div><div class="h">'.join(_AC_COLS) + "</div>"
    return '<div class="aptb t13t" style="grid-template-columns:%s">%s%s</div>' % (_AC_WH, h, "".join(rows))


_AC_FOLLOWS = "Follows your ceiling"
_AC_NODATA = "No change until there is data"
_AC_KEYS_WHY = "Your ceiling is On: the record is shown, nothing changes"


def _ac_steady(first=None):
    """the sample repo (the code's mock `steady`): web/auth, then docs/guides, web/app, crates/orbyn-core, crates/orbyn-keys, .github/workflows"""
    return [first or _ac_row("web/auth", "Full", _AC_FOLLOWS, "1 of 8", "14 days", 8),
            _ac_row("docs/guides", "Full", _AC_FOLLOWS, "0 of 12", "14 days", 12),
            _ac_row("web/app", "Full", _AC_FOLLOWS, "0 of 7", "14 days", 7),
            _ac_row("crates/orbyn-core", "Full", _AC_FOLLOWS, "0 of 6", "14 days", 6),
            _ac_row("crates/orbyn-keys", "On", _AC_KEYS_WHY, "2 of 6", "14 days", 6),
            _ac_row(".github/workflows", "Full", _AC_NODATA, "Not measured", "14 days", 3)]


_AC_BTN_ROW = '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">%s</div>'
_AC_OVR = '<span class="ghost">Override…</span>'


def _ac_box(title, facts=None, body="", acts=""):
    f = ""
    if facts:
        f = '<div class="fkv">%s</div>' % "".join("<span>%s</span><b>%s</b>" % kv for kv in facts)
    return '<div class="fbx"><h6>%s</h6>%s%s%s</div>' % (title, f, body, _AC_BTN_ROW % acts if acts else "")


_AC_MUTED = '<p style="margin:6px 0 0;color:var(--t3);font-size:12px;line-height:1.5">%s</p>'


def _ac_who(*lines):
    return '<div class="t13who">%s</div>' % "".join("<div><span>%s</span></div>" % l for l in lines)


def _ac_page(head, asof, rows, panel="", ceiling="Full", tail=True, modal_html="", repo_chip=None):
    out = head + _AC_LEAD + _ac_chips(ceiling, repo_chip)
    if asof:
        out += _ac_asof(asof)
    out += _ac_table(rows) + panel
    if tail:
        out += LINK13 + RUNAS_UI
    return out + modal_html


def _ac_menu(heading, items, style="width:408px"):
    """the override menu (Menu with heading, footer and items with a check on the current choice), opened under the button that is its anchor"""
    it = ""
    for title, text, on in items:
        it += '<div class="it%s"><span style="width:16px">%s</span><div><b>%s</b><small>%s</small></div></div>' % (" on" if on else "", ic("ok") if on else "", title, text)
    return ('<div class="cwmenu" style="%s;position:absolute;left:0;top:calc(100%% + 4px);z-index:40"><div class="hd">%s</div>%s'
            '<div class="hd" style="text-transform:none;letter-spacing:0">Only you can change this. Never above the ceiling.</div></div>' % (style, heading, it))


_AC_I_FOLLOW = ("Follow the record", "The default. It returns by itself when the record recovers")
_AC_I_KEEP = ("Keep the ceiling", "Full, your ceiling. Needs an acknowledgement; a new trip clears it")
_AC_I_OFF = ("Off", "Everything in web/auth waits for you")

# ---- the panels
_AC_REVERTS = ('<span style="display:inline-flex;align-items:center;gap:6px"><span class="ghost">Open the two reverts</span>'
               + (_AC_PL % "Planned: the service does not report which merges were reverted").replace('class="cwpv"', 'class="cwpv" style="margin-left:0"') + "</span>")
_AC_WHY_AUTH = _ac_box("Why web/auth moved from Full to On", [
    ("The record", "2 reverts in 14 days, in 9 merges (a trip needs 5 merges and 2 reverted)"),
    ("What changed", "A High risk diff in web/auth waits for you at the merge gate. Low and Medium still merge by themselves. The risk tier itself is unchanged."),
    ("It returns when", "14 days have passed since the last revert with none, and 5 merges since then with none reverted (Proposed)"),
    ("Your ceiling", "Full: the circuit breaker only demotes an area whose ceiling is Full, to On, and it never goes above the ceiling")],
    acts=_AC_OVR + _AC_REVERTS)
_AC_REC = _ac_box("web/auth is recovering", body=_ac_who("7 of the 14 days with no revert.", "3 of the 5 merges needed since then, none reverted. Nothing returns before both counts are met.")
                  + _AC_MUTED % "A new revert in this area starts the count again. A High risk diff in web/auth still waits for you at the merge gate.", acts=_AC_OVR)
_AC_CRIT = _ac_box("web/auth meets the criteria, and returns at the next merge", body=_ac_who("No revert for 14 of the 14 days.", "6 merges since then, none reverted (5 needed).")
                   + _AC_MUTED % "Both counts are met, but the restore is checked at a merge, not on a clock. web/auth stays on On until the next merge in it, and a High risk diff there still waits for you at the merge gate until then.", acts=_AC_OVR)
_AC_BACK = _ac_box("web/auth is back on Full", body='<p>web/auth returned to your ceiling at the next merge, at 16:10. The reverts that tripped it stay in the ledger and in the dashboard history. If the record worsens again, it drops again.</p>', acts=_AC_OVR)
_AC_WINS = _ac_box("web/auth: the ceiling wins", [
    ("What the row shows", "Repo ceiling Off, Now Off. An area never goes above its ceiling, so the demotion to On changes nothing."),
    ("The record", "2 of 9 merges reverted in 14 days: still shown, and still counted"),
    ("While it is Off", "Everything in web/auth waits for you"),
    ("If you raise it", "To Full: web/auth follows the record again, so it is on On until it recovers. To On: it stays On.")], acts=_AC_OVR)

_AC_TRIPPED_ROW = _ac_row("web/auth", "On", "Demoted Sat 7 Nov, 15:36: 2 reverts in 14 days", "2 of 9", "14 days", 9, dim=True)

# ================================================================== 1. the wide frames: one ceiling in the header, no ceiling column, the code's panels

_ac_set_inner("autonomy-table", _AC_SHEET, _ac_page(_AC_HEAD, "Fri 6 Nov 2026, 17:00", _ac_steady()))
_ac_set_inner("autonomy-tripped", _AC_SHEET, _ac_page(_AC_HEAD, "Sat 7 Nov 2026, 15:36", _ac_steady(_AC_TRIPPED_ROW), _AC_WHY_AUTH))
_ac_set_inner("autonomy-recovering", _AC_SHEET, _ac_page(_AC_HEAD, "Sat 14 Nov 2026, 10:00",
                                                          _ac_steady(_ac_row("web/auth", "On", "Recovering: day 7 of 14 with no revert; 3 of 5 merges since, none reverted", "0 of 3", "7 days", 3, dim=True)), _AC_REC))
_ac_set_inner("autonomy-criteria-met", _AC_SHEET, _ac_page(_AC_HEAD, "Sat 21 Nov 2026, 15:40",
                                                            _ac_steady(_ac_row("web/auth", "On", "Criteria met; returns at the next merge", "0 of 6", "14 days", 6, dim=True)), _AC_CRIT))
_ac_set_inner("autonomy-restored", _AC_SHEET, _ac_page(_AC_HEAD, "Sat 21 Nov 2026, 16:10",
                                                        _ac_steady(_ac_row("web/auth", "Full", "Restored Sat 21 Nov, 16:10 at a merge", "0 of 6", "14 days", 6)), _AC_BACK))
_AC_OFF_WHY = "Your ceiling is Off: the record is shown, nothing changes"
_ac_set_inner("autonomy-demoted-ceiling-lowered", _AC_SHEET, _ac_page(
    _AC_HEAD, "Sat 7 Nov 2026, 17:05",
    [_ac_row("web/auth", "Off", "Your ceiling is Off: it wins over the demotion", "2 of 9", "14 days", 9, dim=True),
     _ac_row("docs/guides", "Off", _AC_OFF_WHY, "0 of 12", "14 days", 12, dim=True),
     _ac_row("web/app", "Off", _AC_OFF_WHY, "0 of 7", "14 days", 7, dim=True),
     _ac_row("crates/orbyn-core", "Off", _AC_OFF_WHY, "0 of 6", "14 days", 6, dim=True),
     _ac_row("crates/orbyn-keys", "Off", _AC_OFF_WHY, "2 of 6", "14 days", 6, dim=True),
     _ac_row(".github/workflows", "Off", _AC_OFF_WHY, "Not measured", "14 days", 3, dim=True)], _AC_WINS, ceiling="Off"))
for _i in ("autonomy-table", "autonomy-tripped", "autonomy-recovering", "autonomy-criteria-met", "autonomy-restored", "autonomy-demoted-ceiling-lowered"):
    _acl("1-page", _i)
_acl("2-override-button", "autonomy-tripped", "autonomy-recovering", "autonomy-criteria-met", "autonomy-restored", "autonomy-demoted-ceiling-lowered")
_acl("3-no-dates", "autonomy-recovering", "autonomy-criteria-met", "autonomy-restored", "autonomy-demoted-ceiling-lowered", "autonomy-tripped")

# ---- targeted: frames whose panel is unchanged get the new header chips and the table only
_AC_OLD_BAR = '<div class="t13row">'


def _ac_swap_chips_table(id_, rows, ceiling="Full"):
    _ac_set_block(id_, _AC_OLD_BAR, _ac_chips(ceiling))
    _ac_set_block(id_, '<div class="aptb t13t"', _ac_table(rows))
    _acl("1-page", id_)


_ac_swap_chips_table("autonomy-lowdata", [
    _ac_row("web/auth", "Full", _AC_NODATA, "Not measured", "14 days", 3), _ac_row("crates/orbyn-core", "Full", _AC_NODATA, "Not measured", "14 days", 4),
    _ac_row("web/app", "Full", _AC_NODATA, "Not measured", "14 days", 2), _ac_row(".github/workflows", "Full", _AC_NODATA, "Not measured", "14 days", 3)])
_ac_swap_chips_table("autonomy-promoted", _ac_steady()[:2] + [_ac_row("web/app", "Full", "Promoted from On, Sat 31 Oct, 10:00", "0 of 22", "30 days", 22)] + _ac_steady()[3:])
_ac_swap_chips_table("autonomy-override-warning", _ac_steady(_AC_TRIPPED_ROW))

# ================================================================== 2. the override menu, anchored under the panel's Override… button; the warning; Off asks first
_ac_set_block("autonomy-override", '<div class="cwmenu"', "")     # the menu was drawn loose over the table: it opens under the button that opened it
_ac_set_inner("autonomy-override", _AC_SHEET, _ac_page(
    _AC_HEAD, "Sat 7 Nov 2026, 15:36", _ac_steady(_AC_TRIPPED_ROW),
    _AC_WHY_AUTH.replace(_AC_OVR + _AC_REVERTS,
                         '<span style="position:relative;display:inline-block"><span class="ghost" style="box-shadow:inset 0 0 0 1px var(--t3)">Override…</span>'
                         + _ac_menu("web/auth is on On. What should it follow?", [_AC_I_FOLLOW + (True,), _AC_I_KEEP + (False,), _AC_I_OFF + (False,)]) + "</span>"
                         + _AC_REVERTS)))
_ac_height("autonomy-override", 860, 1150)
_acl("2-menu", "autonomy-override")

# NEW autonomy-overridden: a held choice, in its row, with the menu that shows it and Follow the record to restore
_AC_HELD_ROWS = [_ac_row("web/auth", "Full", "You kept the ceiling", "2 of 9", "14 days", 9, btn=True),
                 _ac_row("docs/guides", "Full", _AC_FOLLOWS, "0 of 12", "14 days", 12), _ac_steady()[2], _ac_steady()[5],
                 _ac_row("crates/orbyn-core", "Off", "You turned this area off", "0 of 6", "14 days", 6, dim=True, btn=True), _ac_steady()[4]]
_AC_HELD_ROWS[0] = _AC_HELD_ROWS[0].replace('<span class="ghost" style="margin-top:6px">Override…</span>',
                                            '<span style="position:relative;display:inline-block;margin-top:6px"><span class="ghost" style="box-shadow:inset 0 0 0 1px var(--t3)">Override…</span>'
                                            + _ac_menu("web/auth is on Full. What should it follow?", [_AC_I_FOLLOW + (False,), _AC_I_KEEP + (True,)]) + "</span>")
_AC_HELD_ASOF = "Sat 7 Nov 2026, 17:20"


def _ac_clone(src_id, new_id, sheet_inner, height, old_height, wide=""):
    s = _tb_get(src_id, "s")
    a = s.index(_AC_SHEET)
    b = _tb_div_end(s, a)
    out = s[:a + len(_AC_SHEET)] + sheet_inner + s[b - len("</div>"):]
    assert out.count('style="%sheight:%dpx"' % (wide, old_height)) == 1, (src_id, old_height)
    return out.replace('style="%sheight:%dpx"' % (wide, old_height), 'style="%sheight:%dpx"' % (wide, height))


_ac_add_after(
    "autonomy-override", "autonomy-overridden", "Autopilot by area: a held choice",
    "An area whose override is held says so in its row (“You kept the ceiling”, “You turned this area off”) and has its own Override… button there. The menu names the area and what it is on now and marks the "
    "current choice with a check: here web/auth holds Keep the ceiling, so the menu offers Follow the record (the default, which restores) and the choice it holds, and no direct switch to Off. "
    "An area held Off offers Follow the record and Off in the same way. A new trip clears Keep the ceiling: the area then follows the record again. The record stays in the row (2 of 9 reverted, 14 days, 9 merges).",
    _ac_clone("autonomy-override", "autonomy-overridden", _ac_page(_AC_HEAD, _AC_HELD_ASOF, _AC_HELD_ROWS), 1000, 1150))
_ac_add_after(
    "autonomy-override-warning", "autonomy-override-off-warning", "Autopilot by area: turning an area off",
    "Turning an area Off asks first, in the same warning as Keep the ceiling: the record in numbers, what it does in words (everything in the area waits for you at the merge gate, whatever its risk; "
    "other areas keep their mode), how long it lasts (until you choose Follow the record) and an acknowledgement. The button works once the box is ticked (it is ticked here). Only a person can make this "
    "choice. It is logged with the time, it does not raise an area above the ceiling, and the hard-denied list still applies.",
    "")   # the body is filled in below, from the warning frame as it is after this file's edits to it

_AC_WARN_SHEET = _tb_get("autonomy-override-warning", "s")
_AC_MODAL_OLD = ('<h4>Keep the ceiling for web/auth?</h4><p>web/auth is on On because 2 of its last 9 merges were reverted in 14 days. If you keep the ceiling (Full), a High risk diff in web/auth merges by itself again, '
                 'without waiting for you at the merge gate.</p>')
_AC_MODAL_NEW = ('<h4>Turn web/auth off?</h4><p>If you turn web/auth off, everything in web/auth waits for you at the merge gate, whatever its risk.</p>')
assert _AC_WARN_SHEET.count(_AC_MODAL_OLD) == 1
_AC_FACTS_OLD = ('<span>What you risk</span><b>A High risk diff in web/auth can reach main before you have looked at it. You review it afterwards, at the top of your Review queue.</b>'
                 '<span>How long</span><b>Until a new trip. If web/auth is demoted again, Keep the ceiling is cleared and the area follows the record. Crew keeps measuring web/auth and shows the record next to it.</b>')
_AC_FACTS_NEW = ('<span>What it does</span><b>Nothing in web/auth merges until you have looked at it. Other areas keep their mode.</b>'
                 '<span>How long</span><b>Until you choose Follow the record. Crew keeps measuring web/auth and shows the record next to it.</b>')
assert _AC_WARN_SHEET.count(_AC_FACTS_OLD) == 1
_AC_ACK_OLD = "I understand that High risk diffs in web/auth will merge without waiting for me."
_AC_ACK_NEW = "I understand that everything in web/auth will wait for me."
assert _AC_WARN_SHEET.count(_AC_ACK_OLD) == 1 and _AC_WARN_SHEET.count('<span class="btn">Keep the ceiling</span>') == 1
_i = _tb_idx("autonomy-override-off-warning")
SECTIONS[_i] = SECTIONS[_i][:4] + (_AC_WARN_SHEET.replace(_AC_MODAL_OLD, _AC_MODAL_NEW).replace(_AC_FACTS_OLD, _AC_FACTS_NEW).replace(_AC_ACK_OLD, _AC_ACK_NEW)
                                   .replace('<span class="btn">Keep the ceiling</span>', '<span class="btn">Turn it off</span>'),)
_acl("2-override-warning", "autonomy-override-warning")


# ================================================================== 3. the thresholds: a back link (Planned); the sentence about an Override row there was false (the frame draws none)
_AC_TH_H3 = '<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Autopilot by area › Thresholds'
_cs_sub("autonomy-thresholds", _AC_TH_H3,
        '<div style="display:flex;align-items:center;gap:6px"><span class="ghost">‹ Autopilot by area</span>' + (_AC_PL % "Planned: the app has no link back to Autopilot by area yet").replace('class="cwpv"', 'class="cwpv" style="margin-left:0"')
        + "</div>" + _AC_TH_H3)
_cs_sub("autonomy-thresholds", "Override is a person’s choice, not a threshold, and is listed under the thresholds for completeness.",
        "The back link to Autopilot by area is Planned: the app has no link back yet.", where="d")
_acl("4-back-link", "autonomy-thresholds")

# ================================================================== 4. the narrow window: cards as the code draws them (no ceiling on a card), the header chips, the panel under the cards
_AC_NAR_OPEN = '<div class="t13cards">'


def _ac_card(area, mode, why, rev, days, merges, dim=False):
    r = ("%s reverted" % rev) if rev != "Not measured" else "Reverted: Not measured"
    return ('<div class="t13cd"><div class="t"><b>%s</b><span style="margin-left:auto">%s</span></div><span>%s</span><span class="t13sub">%s · Escaped: Not measured · %s · %d merges</span></div>'
            % (area, _ac_chip(mode, dim), why, r, days, merges))


_AC_NAR_CARDS = (_AC_H3 % '<span class="cwpv">Preview</span>').replace("margin:0", "margin:0 0 2px") + _AC_LEAD + _ac_chips() + _ac_asof("Sat 7 Nov 2026, 15:36") + "".join([
    _ac_card("web/auth", "On", "Demoted Sat 7 Nov, 15:36: 2 reverts in 14 days", "2 of 9", "14 days", 9, dim=True),
    _ac_card("docs/guides", "Full", _AC_FOLLOWS, "0 of 12", "14 days", 12),
    _ac_card("web/app", "Full", _AC_FOLLOWS, "0 of 7", "14 days", 7),
    _ac_card("crates/orbyn-keys", "On", _AC_KEYS_WHY, "2 of 6", "14 days", 6),
    _ac_card(".github/workflows", "Full", _AC_NODATA, "Not measured", "14 days", 3)]) + _AC_WHY_AUTH.replace(_AC_REVERTS, "") \
    + '<div class="t13row"><span class="ghost">Open the thresholds</span><span class="ghost">Override…</span></div>' + RUNAS_UI
_ac_set_inner("autonomy-narrow", _AC_NAR_OPEN, _AC_NAR_CARDS)
_ac_height("autonomy-narrow", 760, 1100, wide="width:640px;")
_acl("1-page", "autonomy-narrow")

# ================================================================== 5. NEW frames: empty, several repos, the entry in Settings › Crew
_AC_EMPTY_HEAD = '<div class="h">' + '</div><div class="h">'.join(_AC_COLS) + "</div>"
_AC_EMPTY_ROW = ('<div style="grid-column:1/-1;display:flex;align-items:center;gap:8px;color:var(--t3);padding:2px 0">No merges in the window yet, so there are no areas to show.'
                 + (_AC_PL % "Planned: the app draws the head row alone when the service sends no area").replace('class="cwpv"', 'class="cwpv" style="margin-left:0"') + "</div>")
_AC_EMPTY = (_AC_HEAD + _AC_LEAD + _ac_chips() + _ac_asof("Mon 2 Nov 2026, 09:00")
             + '<div class="aptb t13t" style="grid-template-columns:%s">%s%s</div>' % (_AC_WH, _AC_EMPTY_HEAD, _AC_EMPTY_ROW) + LINK13 + RUNAS_UI)
_ac_add_after(
    "autonomy-lowdata", "autonomy-empty", "Autopilot by area: no area has merges yet",
    "On a repo where nothing has merged in the window, the service sends no area. The page keeps its header (the repo, the repo ceiling and the window), the line under it and the table’s head row, and draws no row. "
    "The sentence in the table is Planned: the app draws the head row alone. Nothing is demoted and nothing changes; the first merges show up as rows that say “No change until there is data”.",
    _ac_clone("autonomy-lowdata", "autonomy-empty", _AC_EMPTY, 780, 820))

_AC_REPO_CHIP = ('<span style="position:relative;display:inline-flex;align-items:center;gap:6px"><span class="t13mk" style="box-shadow:inset 0 0 0 1px var(--t3)">%s Repo: orbyn-engineering %s</span>%s'
                 '<div class="cwmenu" style="width:280px;position:absolute;left:0;top:calc(100%% + 4px);z-index:40"><div class="hd">Repository</div>%s</div></span>'
                 % (ic("folder"), ic("down"), (_AC_PL % "Planned: the app has no repo selector; the page takes ?repo= or the first project").replace('class="cwpv"', 'class="cwpv" style="margin-left:0"'),
                    '<div class="it on"><span style="width:16px">%s</span><div><b>orbyn-engineering</b></div></div><div class="it"><span style="width:16px"></span><div><b>orbyn-notes</b></div></div>'
                    '<div class="it"><span style="width:16px"></span><div><b>orbyn-planner</b></div></div>' % ic("ok")))
_ac_add_after(
    "autonomy-empty", "autonomy-repos", "Autopilot by area: several repos",
    "With more than one repo the page is about one repo at a time. The address carries it (#/settings/crew/areas?repo=<id>); without it the page shows the first project that is not hidden. A repo selector "
    "in the page header, here the Repo chip with its list, is Planned: the app has no selector yet. The repo ceiling and the table are the selected repo’s; the window and the thresholds are the same for every repo.",
    _ac_clone("autonomy-table", "autonomy-repos", _ac_page(_AC_HEAD, "Fri 6 Nov 2026, 17:00", _ac_steady(), repo_chip=_AC_REPO_CHIP), 900, 860))

_AC_APMODE = _ac_inner("autopilot-setting", '<div class="apmode">')
_AC_ENTRY = ('<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew<span class="cwpv">Preview</span></h3>'
             '<div class="cwdlgx"><div class="setrow"><div><b>Autopilot</b><small>Who answers agents’ requests, and what merges without waiting for you. Applies to orbyn-engineering · all crews; a crew can override the repo.</small></div>'
             '<span class="sv">orbyn-engineering ▾</span></div></div><div class="apmode">' + _AC_APMODE + '</div>'
             '<div class="cwdlgx"><div class="setrow"><div><b>Autopilot by area</b><small>Each area of the code with the mode it is on now and its record, why it moved, and your override. The repo ceiling above applies to every area.</small></div>'
             '<span style="display:inline-flex;align-items:center;gap:8px"><span class="ghost">Open</span>' + (_AC_PL % "Planned: Settings › Crew has no link to Autopilot by area yet").replace('class="cwpv"', 'class="cwpv" style="margin-left:0"') + '</span></div></div>')
_ac_add_after(
    "autonomy-repos", "autonomy-entry", "Settings › Crew: the way into Autopilot by area",
    "A row under Autopilot in Settings › Crew opens Autopilot by area (#/settings/crew/areas). The row is Planned: Settings › Crew has no link to the page yet, so the page is reached by its address today. "
    "The repo ceiling the page shows is the Autopilot mode chosen here.",
    _ac_clone("autonomy-lowdata", "autonomy-entry", _AC_ENTRY, 780, 820))
_acl("5-new", "autonomy-empty", "autonomy-repos", "autonomy-entry", "autonomy-overridden", "autonomy-override-off-warning")

# ================================================================== descriptions and titles (the words that changed with the frames)
_ac_desc("autonomy-table",
         "Under Autopilot, each area of the code has its own line. An area is the first two folders of a path (web/app, crates/orbyn-core), and only the path is shown. The repo has one ceiling, the mode you chose, which no area "
         "goes above: it is said once in the header, with where to change it (Settings › Crew), and is not a column. Each line has the mode the area is on now (Full, On or Off) with its state, and its record: reverts over the "
         "window, with the sample under every figure. Escapes are not measured, so that column reads “Not measured”. Here every area follows the ceiling. crates/orbyn-keys is already on On, so the breaker has nothing to lower: "
         "its row shows the record (2 of 6 reverted) and nothing changes, because the breaker only demotes an area from Full to On. .github/workflows has too few merges, so the row says “No change until there is data”.", "text")
_ac_desc("autonomy-tripped",
         "When an area has at least 5 merges in the window and at least 2 of them reverted, and the repo ceiling is Full, the area drops to On by itself, and the row says when and why in the same line: “Demoted Sat 7 Nov, 15:36: "
         "2 reverts in 14 days”. That area moves and every other area keeps its mode. The effect is one thing: a High risk diff in web/auth waits for you at the merge gate; Low and Medium still merge by themselves, and the risk "
         "tier itself is unchanged. The panel gives the record, what changed and when the area returns, and offers Override…. It does not name the reverts or say who reverted them, because the service does not report that: "
         "“Open the two reverts” is Planned.", "text")
_ac_desc("autonomy-demoted-ceiling-lowered",
         "An area is on On because of its record, and then the repo ceiling is lowered to Off. The ceiling wins: no area goes above it, so every row shows Off, and the demotion to On no longer changes anything. web/auth keeps its "
         "record (2 of 9 reverted), still shown and still counted; every other row says “Your ceiling is Off: the record is shown, nothing changes”. If you raise the ceiling back to Full, web/auth follows the record again: it is "
         "on On until it recovers. The page does not say when the ceiling was lowered, because the service does not report it.", "text")
_ac_title("autonomy-demoted-ceiling-lowered", "Autopilot by area: the repo ceiling lowered while demoted")
_ac_desc("autonomy-recovering",
         "While an area is lowered the row counts toward its return in plain counts, never a bar: the days since the last revert with none, out of 14, and the merges since then with none reverted, out of the 5 needed (Proposed). "
         "Both have to be met. A new revert starts the count again, and the panel says so. The page does not say when the count last started, because the service does not report it. Override… is on the panel.", "text")
_ac_desc("autonomy-criteria-met",
         "The criteria are met, and the area has not returned yet. The restore is checked at a merge in that area, not on a clock, so there can be a gap between meeting the criteria and the row changing. The row says "
         "“Criteria met; returns at the next merge”, and until then a High risk diff in web/auth still waits for you at the merge gate. Override… is on the panel.", "text")
_ac_desc("autonomy-restored",
         "At the first merge after the criteria are met the area returns to the repo ceiling and the row says when: “Restored Sat 21 Nov, 16:10 at a merge”. The history is kept: the dashboard shows each change of mode "
         "with its reason. Override… is on the panel.", "text")
_ac_desc("autonomy-lowdata",
         "On a new repo, or in a quiet area, the window holds too few merges to say anything. Each row says “No change until there is data” with the merges it has, shows “Not measured”, and keeps the repo ceiling. Crew does not "
         "demote an area on fewer than 5 merges in the window.", "text")
_ac_desc("autonomy-override",
         "A person can overrule the record for one area. Override… is on the panel of a lowered area (demoted, recovering, criteria met, ceiling wins) and of a restored one, and in the row of an area that already holds a choice. "
         "Only a person can: no worker and no Crew action changes it. The menu names the area and what it is on now, marks the current choice, and offers Follow the record (the default), Keep the ceiling (here Full) and Off. "
         "The choice stays within the repo ceiling. Keep the ceiling and Off each ask first, in a warning with an acknowledgement, and a new trip clears Keep the ceiling: the area then follows the record again.", "text")
_ac_desc("autonomy-override-warning",
         "Keeping the ceiling asks first, with the record in numbers and what is at risk in words: High risk diffs in that area would merge without waiting for you at the merge gate. The person has to acknowledge it (the box is "
         "ticked here) before the button works. Only a person can make this choice. It is logged, it never goes above your ceiling, and a new trip clears it. Turning the area Off asks in the same way (autonomy-override-off-warning).", "text")
_ac_desc("autonomy-narrow",
         "In a narrow window the Settings categories sit behind one “Crew” row and each area is a card: its path, the mode it is on now (the chip at the right) with its state, and its record with the window and sample. The repo "
         "ceiling is in the header chips, once, as on the wide page. The panel of a lowered area sits under the cards, and Override… is at the foot (the ledger button is hidden at this width).", "text")
_ac_desc("autonomy-promoted",
         "Planned, after the beta: earning upward is not in v1 and not built. An area could also earn autonomy: web/app started on On because it had no record, and after 22 merges in 30 days with none reverted it moves to Full. "
         "The row would say when and on what record, the panel gives the rule, and the ceiling is stated: no area ever goes above the mode you chose. Only the table’s columns and the header follow the built page (one repo ceiling, no ceiling column).", "text")


# ================================================================== proof inside the build: undoing this file's recorded edits, in reverse, gives every earlier section byte for byte
_AC_TOUCHED = sorted({e[0] for e in _EDITS[_AC_E0:]})
for _id in _AC_TOUCHED:
    assert _id in _AC_SNAP, ("an edit of a section that was not there", _id)
    _cur = {w: _tb_get(_id, w) for w in "tds"}
    for _e in reversed([e for e in _EDITS[_AC_E0:] if e[0] == _id]):
        _, _w, _old, _new, _at = _e
        assert _cur[_w][_at:_at + len(_new)] == _new, ("undo", _id, _w, _at)
        _cur[_w] = _cur[_w][:_at] + _old + _cur[_w][_at + len(_new):]
    _g, _i, _t, _d, _s = _AC_SNAP[_id]
    assert (_cur["t"], _cur["d"], _cur["s"]) == (_t, _d, _s), ("not byte-identical after undo", _id)
assert [r[1] for r in SECTIONS if r[1] not in _AC_NEW] == [r[1] for r in _AC_SNAP.values()], "order of the earlier sections changed"
for _id, _r in _AC_SNAP.items():
    if _id not in _AC_TOUCHED:
        assert _tb_get(_id, "s") == _r[4] and _tb_get(_id, "d") == _r[3] and _tb_get(_id, "t") == _r[2], ("untouched section changed", _id)
print("crew autonomy c:", len(_AC_TOUCHED), "changed:", ", ".join(_AC_TOUCHED), "; ", len(_AC_NEW), "new:", ", ".join(_AC_NEW), "; edits:", len(_EDITS) - _AC_E0,
      "; ledger:", {k: len(v) for k, v in sorted(_AC.items())})
