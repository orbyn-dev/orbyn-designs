# Pass 36: Crew entry points, follow-up (back control, Review tab Planned, no Escapes value)

Script: `kit/fix_crew_entry_back.py`, execed from `kit/crew.py` after `fix_crew_entry_points.py`. Idempotent: counts asserted, a second `python3 kit/crew.py` is byte-identical, it also runs standalone. Against origin/main the Crew HTML differs only in the changed and new sections, the retired ones, the TOC line, the group header and the screen count (475 to 479).

## Answers from the code (Eng 1) and what changed
1. The app has no back control on the coverage page. New frames beside the existing coverage frames (their ids are untouched): `entry-crew-coverage-back-capacity`, `-capacity-narrow-window`, `-capacity-narrow-panel` ("Back to Review capacity") and `entry-crew-coverage-back-log`, `-log-narrow-window`, `-log-narrow-panel` ("Back to escapes"). Each is the existing capacity-coverage frame with the control on the left where the breadcrumb was (wide) or on its own line above the title (640 px window, 320 px panel). The five Coverage-link frames now name their back frame. Not built: the control, which Engineering builds. Built: the coverage read.
2. The Escapes row has no value, so the "Defaults" chip is gone from settings-crew, the six settings-crew-worker-provider frames and entry-crew-settings-narrow-window. The two frames that drew a value being read or failing, `entry-crew-settings-escapes-reading` and `-error`, had nothing left to show and are retired (removed from the page; nothing else referenced them).
3. The beta has no Review tab. The Review tab is drawn as Planned in the seven Review-tab frames and the three escape-log link frames: a Planned pill on the tab (wide frames and 640 px windows), and in the 320 px panel (no room on the strip) a note row with the Planned pill: "Review is not a tab in the beta. The escape log opens from Settings › Crew › Escapes." The frame notes say that the beta enters the escape log from Settings › Crew › Escapes only.

## Views (by eye)
24 frames in Light, Dark and Dim, one image at a time, a fresh headless Chrome profile per theme, after the last edit that changes pixels: the 6 new back frames, settings-crew and its six worker-provider frames, entry-crew-settings-narrow-window, the 7 Review-tab frames and the 3 log-link frames. Two defects found by eye and fixed: a low-contrast separator dot beside the wide back control (removed), and the Planned pill pushing the 320 px tab strip past the panel edge (the pill moved to the note row). The two Coverage-link capacity frames changed in their notes only, not their pixels, so they were not re-viewed.
Changed, not re-viewed: none beyond that.

## Contrast, overflow, structure
Rendered-pixel contrast (4.5, disabled controls excluded), overlap, clip and out-of-stage scan over the 24 frames x 3 themes: 0 flags after the last edit. The scan was proven earlier by an injected overlap on real content (same script as pass 35). html.parser balance on the 26 new and changed sections: 0 unbalanced.

## Known nit, not fixed here
In entry-crew-settings-narrow-window the Kimi CLI "Not installed" chip spans the full row (it keeps a class the narrow stacking does not start-align). It was like this in pass 35.

## Open questions
- The escape-settings page (Settings › Crew › Escapes) has no "Open the escape log" control drawn. Engineering says the beta enters the log from there only; does the Escapes row's Open button go to the log directly, or does the thresholds page carry the link? Not drawn until answered.
- How a person gets back from the log to the Review card in the 320 px panel is still not drawn.
