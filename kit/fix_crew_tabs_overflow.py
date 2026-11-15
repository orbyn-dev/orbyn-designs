"""Crew view tabs in the 320 px panel (2026-11-12): the overflow rule with room to spare, a count chip on the ⋯, one new frame.

Executed by crew.py after crew_part17.py (exec in its namespace; it reuses SECTIONS, add_in(), stage(), thread_win(), panel_crew(), board_list()).
Idempotent: crew.py rewrites the page.

The rule (already drawn in crew-panel-tabs-overflow): tabs in order; those that do not fit go into a ⋯ menu at the end of the strip; the active tab is always visible
(a view chosen from the menu takes the last visible slot). Two changes make it hold in the app too:
- The split is drawn with 10% room (SEG_SLACK in crew.py) and a count after a name ("Inbox 4") adds its own width, so a wider font never clips a tab: at 320 px Flow, Review, Map, Board and Lanes show,
  and Inbox 4 and Report sit in the menu. The app measures real widths; it does not hard-code which tabs show.
- A hidden tab that has a count puts that count on the ⋯ (one count: the number; several: a dot), neutral ink like the Inbox tab; the menu row shows the count at its right.
One new frame, crew-tabs-overflow-menu: the ⋯ menu open at 320 px with Board active.
"""

_RULE = ("At the panel’s minimum width of 320 px the seven Crew views don’t all fit. The tabs that fit stay as they are, the rest go into a ⋯ menu at the end, and the active tab is always visible: "
         "a view chosen from the menu takes the last visible slot. The same rule as the panel’s own tab strip: slots = floor((width − 2 border − 16 padding − 58 end buttons) ÷ 34) for that strip; "
         "here each tab is measured, with 10% room so a wider font never clips a tab, and a count after a name (Inbox 4) counts as part of the name. At 320 px Flow, Review, Map, Board and Lanes show and Inbox and Report are in the menu. "
         "A hidden tab that has a count puts it on the ⋯, and the menu row shows it at its right. The app measures real widths and does not hard-code which tabs show. At 380 px and wider all seven fit.")

_old = [s for s in SECTIONS if s[1] == "crew-panel-tabs-overflow"][0]
SECTIONS[SECTIONS.index(_old)] = (_old[0], _old[1], _old[2], _RULE, _old[4])

add_in("1. Where Crew lives", "crew-tabs-overflow-menu", "Crew side panel at 320 px: the ⋯ menu with Board active",
       "The Board is the active tab and stays visible. The ⋯ at the end holds the views that don’t fit: Inbox, which has a count, and Report. The count (4) is on the ⋯ so it is never out of sight, and the menu row shows it at its right. "
       "Choosing Inbox from the menu takes the last visible slot (it replaces Lanes in the strip) and the menu closes. The ⋯ menu belongs to the Crew view tabs; the ⋯ on the title line belongs to the panel tab. "
       "The app measures real widths: the tabs that show depend on the font and the width, and the active tab is always one of them.",
       stage(thread_win(panel_crew(board_list(), width=320, active="Board", menu_open=True))))
