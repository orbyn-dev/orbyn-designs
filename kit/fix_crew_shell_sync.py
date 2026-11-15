"""Crew shell sync (2026-11-15): Crew frames follow the CURRENT Engineer shell (PR #260, #261, #262), without a hand merge.

Executed by crew.py (exec in its namespace, after fix_crew_writes_map_lanes.py, before build()). It edits only the two sentences below: the shell
(sidebar, composer, title row) comes from kit/crew_shell_pinned.html, a snapshot of artifacts/engineer-designs.html at d2a173a
(kit/crew_shell_snapshot.py), so the PR #260 rulings arrive with it:
  1. the sidebar draws New thread, Pull requests, Crew (Preview) with its rows, Usage, Scheduled tasks, Tools with Skills;
     Memory, Review gate, Diagrams, Security audit and Inspect are not drawn (no Crew frame is about those features);
  2. the composer placeholder is "Ask anything. @ files, $ skills, / commands" (ComposerField.tsx, the default).
The page head stays kit/crew_head_pinned.html: the only Engineer head rule added since the pin's base (3af5090) is
".thr .m.fail{color:var(--red)}" (#261), which no Crew frame uses.
This file asserts the result, so a snapshot that moves the shell the wrong way stops the build. Idempotent (it only reads).

Not synced here, on purpose: the tag frames (tag-multi, tag-multi-sequenced, tag-failed-*) draw "Ask anything, @ to tag an engine, / for commands",
the Crew tagging design itself, not the default composer; the Pull requests count badge and the Working composer controls are decided in PR #263.

One prose fix goes with it: two sentences said Crew is "after Scheduled tasks" while every sidebar draws it after Pull requests (the position PR #260 keeps
as drawn), so they now say "after Pull requests" (crew-placement decisions frame and crew-sidebar-row).
"""
_SYNC_ROWS = ("Memory", "Review gate", "Diagrams", "Security audit", "Inspect")
_SYNC_OLD_PH = "Ask anything, @ to add files, / for commands"
_SYNC_NEW_PH = "Ask anything. @ files, $ skills, / commands"
_SYNC_PROSE = [("one item in the sidebar after Scheduled tasks:", "one item in the sidebar after Pull requests:"),
               ("Crew is one item after Scheduled tasks, labelled Preview", "Crew is one item after Pull requests, labelled Preview")]
_sync_prose = 0
for _n, (_g, _i, _t, _d, _s) in enumerate(SECTIONS):
    for _o, _w in _SYNC_PROSE:
        if _o in _d or _o in _s:
            _d, _s = _d.replace(_o, _w), _s.replace(_o, _w)
            _sync_prose += 1
    SECTIONS[_n] = (_g, _i, _t, _d, _s)
assert _sync_prose == 2, _sync_prose
_sync_sides = _sync_ph = 0
for _g, _i, _t, _d, _s in SECTIONS:
    for _lab in _SYNC_ROWS:
        assert not re.search(r'<div class="nav[^"]*"><svg[^>]*><use href="#[^"]*"/></svg>%s(?:<span class="n">[^<]*</span>)?</div>' % _lab, _s), "%s: row %s drawn" % (_i, _lab)
    assert _SYNC_OLD_PH not in _s, "%s: old placeholder" % _i
    _sync_sides += '<aside class="side">' in _s
    _sync_ph += _SYNC_NEW_PH in _s
assert _sync_sides  # the placeholder count is only printed: a later shell may draw another composer state (PR #263)
print("crew shell sync: %d sidebars without the five rows, %d frames with the new placeholder, %d sentences moved after Pull requests" % (_sync_sides, _sync_ph, _sync_prose))
