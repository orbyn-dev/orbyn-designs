# Pass 35: Crew entry points (Crew page, group 30)

Script: `kit/fix_crew_entry_points.py`, execed from `kit/crew.py` after `fix_crew_coverage_wording.py`. Idempotent: counts asserted, div balance asserted per new frame, a second `python3 kit/crew.py` is byte-identical, and the script also runs standalone. Against the merge base the Crew HTML differs only in the 24 new sections, the 7 changed sections, the TOC line, the group header and the screen count (451 to 475). The big HTML was never hand-edited.

## Built and Planned
Built (the app or service has it): the escape reads (`GET /api/crew/escapes`, `/thresholds`, `/possible`, `/{id}`), `GET /api/crew/capacity/coverage`, the backtest estimate and report reads, the Review capacity row (PR #874) and the escape-create-check dialog.
Engineering builds from these frames (the frames show the entry, the code has none yet): the Review tab and its Escapes section, the Escapes settings row, the Coverage link on the capacity sheet and on the escape log header, the Reviewer backtest page.
Planned (a Planned pill, the code does nothing): Independent oracle row (disabled "Open Independent oracle"); backtest Which lanes and Run budget (no read, #760 pending); Last backtest (no read of past runs); Review queue box on the Review tab; Change the limit on Review capacity (existing pill).
The live backtest runner is NOT approved: the page says so in a banner in every state except Running. Start and stop are person-only and are never drawn as buttons on this page.

## Frames (24 new)
- Review tab, Escapes section: entry-crew-review-escapes (counts), -clear, -empty, -loading, -error, -narrow-window, -narrow-panel.
- Settings > Crew Escapes row: entry-crew-settings-escapes-reading, -escapes-error, entry-crew-settings-narrow-window. The Escapes row opens the existing escape-settings frame (not redrawn).
- Coverage link: entry-crew-coverage-link-capacity, -capacity-narrow, -log, -log-narrow-window, -log-narrow-panel. It opens the existing capacity-coverage frames in place.
- Backtest page: entry-crew-backtest-page (idle), -not-measured, -no-history, -running, -last-finished, -last-stopped, -loading, -error, -narrow-window. Estimate, report and stopped link to the existing backtest-estimate, backtest-report and backtest-stopped. Running, last-finished and last-stopped cannot occur until a runner and a past-run read exist; they show the page for that day.

## Changed in place (7)
settings-crew and settings-crew-worker-provider, -any, -narrow, -saving, -error, -error-narrow: four rows (Review capacity, Escapes, Independent oracle, Reviewer backtest) replace the old three; heights and one description sentence follow. All 7 re-viewed in Light, Dark and Dim.

## Views (by eye)
Final render after the last edit to the kit script, a fresh headless Chrome profile per theme, one image at a time: 24 new + 7 changed = 31 frames x 3 themes = 93 images. Two defects found by eye and fixed on the way: the Coverage link was not underlined and its chevron sat low, and the narrow value chips stretched (now start-aligned). The earlier views of the link frames predate those two fixes and were re-viewed after.
Changed, not re-viewed: none of the existing frames outside the 7 above changed. The six worker-provider frames were re-viewed in full, as asked.

## Contrast (rendered pixels, 31 x 3 runs)
Text colour against the modal pixel of each text rect, threshold 4.5, 3 for large text, disabled controls excluded (the disabled Independent oracle button and the disabled Open the estimate button). 0 below threshold in Light, Dark and Dim.

## Overflow, clip, overlap
Per-rect text boxes checked for overlap, clip by an overflow ancestor and out-of-stage text. 0 flags in 31 x 3 runs after the last edit. Proof the scan sees: a box injected over real content was flagged. An earlier run flagged bold text against the text after it; that was a union-box false positive and the scan now compares per rect.

## Structure
html.parser balance on the 31 sections: 0 unbalanced. Whole page balance unchanged by this pass.

## Open questions
- The way back from the coverage map to where it was opened from (the capacity sheet or the escape log) is not drawn; the panel's own back control is not confirmed in code.
- The Escapes row value chip shows "Defaults" (the thresholds read is device-level). Say if the row should show nothing, as Review capacity does.
- Whether the Review tab stays a Planned tab in the beta or becomes a section of an existing tab.
