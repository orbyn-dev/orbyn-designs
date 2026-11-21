# Pass 39: back links from the escape settings and the log, and the Escapes row button

Built by `kit/fix_crew_back_links.py` (run from `kit/crew.py`). `artifacts/crew-designs.html` is not hand-edited. 484 sections, no frame added or retired, ids stable.

## What changed
1. escape-settings: "Back to escapes" above the page title (same control as the coverage map). It returns to the escape log for the same project and window.
2. Escape log in the 320 px panel and the 640 px window: "Back to Review" on its own line above the title, back to the Review card (panel) or Review view (window). Wide frames keep the breadcrumb and the active Review tab, so they are unchanged.
3. The Escapes row button in Settings > Crew reads "Open".

## Pixels changed (re-viewed Light, Dark, Dim, one image at a time)
escape-settings, escape-narrow-panel, entry-crew-coverage-link-log-narrow-panel, entry-crew-possible-narrow-panel, escape-narrow-window, entry-crew-coverage-link-log-narrow-window, entry-crew-possible-narrow-window, settings-crew, entry-crew-settings-narrow-window.

## Pixels changed, Escapes row region only re-viewed
settings-crew-worker-provider, -any, -narrow, -saving, -error, -error-narrow: only the button text changed. The row was viewed in all three themes as a crop; the rest of each frame is byte-identical to main and was not re-viewed. The full-frame scan covers them.

## Text only (not re-viewed, pixels unchanged)
entry-crew-review-escapes-narrow-panel (its "not drawn" sentence now points to the back link), entry-crew-review-escapes-narrow-window (one added sentence).

## Checks
- Overlap, clip, overflow scan on all 17 frames, 3 themes: 0 flags; the scan was proven by an injected overlap.
- Contrast from rendered pixels: all text >= 4.5.
- Balance: per changed section identical to main; outside the sections the file is identical.
- A second `crew.py` run and the standalone kit run are byte-identical.

## Open
- The Review capacity button reads "Open Review capacity" in these frames, as do Independent oracle and Reviewer backtest. The brief said the capacity row reads "Open". Only the Escapes button was renamed.
- Review is Planned in the beta, which opens the log from Settings > Crew > Escapes. "Back to Review" therefore returns to the page the person came from until the Review tab exists.
