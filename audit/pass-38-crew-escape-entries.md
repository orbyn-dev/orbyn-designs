# Pass 38: entries to the escape log, its settings and its possible list

Built by `kit/fix_crew_escape_entries.py` (run from `kit/crew.py`). `artifacts/crew-designs.html` is not hand-edited. 484 sections.

## What changed
- Settings > Crew "Escapes" row opens the live escape log (not thresholds). Text fixed in settings-crew, entry-crew-settings-narrow-window and escape-settings. The six settings-crew-worker-provider* descriptions only say "rows as in settings-crew" and are unchanged.
- "Settings" link in the escape log header opens escape-settings. Window: right of the project chip. Panel: own line under the title.
- Tab strip under the header: "All escapes" and "Possible N" (N is the Possible tile). Opens the possible list.

## Text and pixels changed (re-viewed Light, Dark, Dim)
escape-log, escape-possible, escape-empty, escape-low-sample, escape-error, escape-limit, escape-narrow-window, escape-narrow-panel, entry-crew-coverage-link-log, entry-crew-coverage-link-log-narrow-window, entry-crew-coverage-link-log-narrow-panel.

## Text only (pixels unchanged, not re-viewed)
settings-crew, entry-crew-settings-narrow-window, escape-settings (title and note).

## New (re-viewed Light, Dark, Dim)
entry-crew-possible-narrow-window, entry-crew-possible-narrow-panel, entry-crew-possible-empty, entry-crew-escape-tab-states, entry-crew-escape-tab-states-narrow-panel.

## Checks
- Overlap, clip, overflow scan: 0 flags in all three themes, scan proven by an injected overlap.
- Contrast from rendered pixels: all text >= 4.5.
- html.parser balance: identical to origin/main; per-frame div balance asserted by the kit.
- Second `crew.py` run is byte-identical. Diff is confined to the changed and new sections, TOC, group header and count.

## Open
- Escapes row button still reads "Open Escapes".
- Way back from escape-settings to the log is not drawn.
- Way back from the log to the Review card (panel) is not drawn.
- entry-crew-settings-narrow-window: Kimi CLI "Not installed" chip spans the row (pre-existing).
