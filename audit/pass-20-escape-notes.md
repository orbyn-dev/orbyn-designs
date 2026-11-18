# Pass 20: escape frames follow the built backend (4k)

Branch fix/escape-frames-20 off origin/main a3be666f. Code read (app repo, read-only, origin/main): docs/crew/escapes.md "As built" PR 1 to 4,
crates/orbyn-contracts/src/crew_escapes.rs, crates/orbynd/src/routes/crew_escapes.rs (routes), web/src/features/crew/escape (display-only Preview frames, not wired).

## What the code does (facts used)
- Built: store; states possible/confirmed/dismissed (final, no undo); sources revert, person_marked, post_merge_check, follow_up_fix; GET /escapes (counts per engine:
  merges, possible, confirmed, dismissed, low_sample; NO rate), /escapes/{id} (events, check), /escapes/possible, /escapes/thresholds (GET only);
  person acts confirm, dismiss, mark, gap; check propose, accept, approve, retry, withdraw; scan (3 signals; device repo checks only); limits 5,000 / 20,000 refuse, pruning not built.
- NOT built: GET /escapes/report (week/engine/area/lane, rates, gap and check counts), GET /escapes/counts, PUT /escapes/thresholds, a person's "scan now",
  tooling-gap checks (no proposal), model and lane on the row (stay empty), the breaker/Router feed (decided: never in v1), forge CI status, web wiring of the 17 screens (PR 5).
- EscapeRow has no check; the check is on GET /escapes/{id}. So the log table has no check column.

## Frame decisions
(filled in as frames are built)
Changed (17): escape-log, -possible, -create-check, -create-check-tooling, -report, -detail, -detail-tooling, -check-invalid, -dashboard, -route-counts, -route-shifted, -settings,
-empty, -low-sample, -error, -narrow-panel, -narrow-window. New (11): escape-confirmed, -dismissed, -gap, -check-proposed, -check-writing, -check-approve, -check-proven,
-check-retry, -check-withdraw, -check-withdrawn, -limit. Ids stable.

| frame | what the code says | change |
|---|---|---|
| escape-log | GET /escapes: counts per engine (merges, possible, confirmed, dismissed, low_sample), rows with state/source/gap, no rate, no check on a row | tiles show counts, never a rate (Rate: Not measured, Planned); gap/check tiles Planned (report); table has State column and no check column; 6 rows, 3 states; low sample per engine; Planned pill on the crumb removed |
| escape-possible | /escapes/possible; Confirm / Dismiss final; dismissed merge never offered again; 3 signals; device checks only | two cards (later fix on a line the merge added; failed repo check, forge CI Planned); buttons Confirm / Dismiss; "again for that commit" corrected to "merge" |
| escape-confirmed (new) | confirmed, gap null; Set gap, Propose a check allowed | detail with no check |
| escape-dismissed (new) | dismissed is final, gap refused, not re-offered | detail with no actions |
| escape-gap (new) | POST /gap, test or tooling, possible or confirmed only, reclassified event | dialog |
| escape-create-check | propose takes path, asserts, run, fix_commit; writes no task; accept starts the worker; proof rule; passes on both -> failed | dialog fields as the contract; Not an escape / Open in editor / "opens a task" removed |
| escape-create-check-tooling | tooling gap: no proposal, no row | Propose button off; check for a tooling gap Planned |
| escape-report (mark) | mark = confirm at once; only note kept (200 chars); how found / fix not kept; possible -> confirmed; dismissed refused; no undo | "You can remove it later with Not an escape" removed; Planned pills kept |
| escape-detail / -detail-tooling / -check-invalid | trail = events only; check row; failed has Retry / Withdraw | timelines are events; tooling frame has no "being proposed" check; failed shows proof booleans |
| escape-check-proposed / -writing / -approve / -proven / -retry / -withdraw / -withdrawn (new) | propose, accept, approve, retry, withdraw as built | one frame per state; approve shows full 40-hex commit and 64-hex hash, only where the proof can't be confined |
| escape-limit (new) | 5,000 escapes / 20,000 events refused, confirmed never dropped, pruning not built | banner, pruning Planned |
| escape-error | 500 unreadable, fails closed | "Can't read escapes" |
| escape-empty / -low-sample / -narrow-* | measured zeros; low_sample under 10 merges; no rate | rewritten; check lines removed from cards |
| escape-dashboard, -route-counts, -route-shifted | report and counts routes not built; Router/breaker do not read escapes | stay Not measured with Planned; text corrected |
| escape-settings | GET thresholds only (60/14/10/2, stored flag); PUT not built; ask each time fixed | read-only rows with "default"; editing Planned |

Backtest (not an escape-* frame): the backtest is Planned in v1 and counts confirmed escapes only; the log description and "A rate" row say possible ones stay apart.

## By-eye pass and measurements
Method: `kit/crew.py` rebuilt from kits only; every one of the 28 frames (17 changed, 11 new) rendered in Light, Dark and Dim in headless Chrome, a fresh profile per image,
after the last edit (the final heights of escape-check-approve, -check-retry and escape-dashboard were set last). Each image was opened and read by eye; where an earlier view
was followed by an edit of that frame, it was opened again.

- Seen after the last edit: all 28 frames in Dim; all 28 in Dark; all 28 in Light (escape-window, -writing, -invalid, -dismissed Light were seen after their last edit and have not changed since).
- Overlap / clip / outside-the-window scan on all 84 renders (1,612 text boxes per theme, including clip by any scrolling or hidden ancestor): 0 overlap, 0 clip, 0 outside.
- Injection proof: a magenta box laid over real text (and a clipped box in the window corner) is reported as overlap 1 and clip 1 on escape-log, escape-narrow-window, escape-check-approve and escape-gap.
- Contrast from rendered pixels (every text box, most extreme pixel against the box's own background): 0 below 4.5 in Light, Dark and Dim, apart from disabled text (the off Propose button in escape-create-check-tooling, opacity .4), which is exempt.
- Fixes found by the views: heights too short (confirmed, writing, invalid, settings, narrow panel and window, approve), the asserts field running to the edge of the dialog (shortened), "Planned" after "Planned" (reworded), a pill that read as if the model was the Planned field (labelled "Model: Planned"),
  a Planned pill on the whole settings page (removed; "Open by itself: Planned" on its row), blank space under escape-dashboard, -possible, -approve, -retry (heights trimmed).
- Idempotent: `python3 kit/crew.py` twice and `python3 kit/fix_crew_escapes_20.py` alone leave artifacts/crew-designs.html byte-identical (md5 unchanged). Outside the 17 changed and 11 new sections the page differs only in the table of contents and the screen count.
- Rebased onto origin/main 5384465b (the capacity/coverage and composer-queue merges): kit/crew.py keeps every exec line (both agents'), the artifact was rebuilt from the kits, not merged by hand; byte-identical on a second run.
  escape-narrow-panel was rendered again in Light, Dark and Dim after the rebase (it carries the shared thread): scan 0 / 0 / 0, Light seen, unchanged.
