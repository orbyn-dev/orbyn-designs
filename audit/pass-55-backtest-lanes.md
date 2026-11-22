# Pass 55: reviewer backtest lanes and budgets

Built on origin/main 42c148ad by `kit/fix_crew_backtest_lanes.py` (one new script, one `exec` line in `kit/crew.py`). Idempotent: a second run, in `crew.py` or alone, is a no-op. 7 new ids (`backtest-lanes-*`), 9 changed in place. Read against app origin/main 47d8963a (#1041 migration 71, #1103 web fix).

## What the code says
- Built in the service: `GET /api/crew/backtest/start-view?project=` returns `{project, run: null | {id, state, lanes[{lane, engine, model, kind: review|check|null}], budgets[{engine, tokens}]}}`: the project's most recent run, nothing defaulted. No run means `run: null`; a lane from before the kind column has `kind: null` (never a review); budgets are one entry per engine, never summed, and an engine with no entry reads unset. The report serves each lane's kind too.
- Not built in the web: no screen calls start-view. `LivePage.tsx` still prints "Not shown" with two Planned pills; `model.ts` `WHY` still says "no read". The frames draw the page reading it and say so.
- Not in the code at all: any route that sets or edits a lane set or a budget; a lane set or budget before a first run; a per-lane budget (budgets are per engine, so there is no per-lane budget editing and no refusal to draw); replays per lane; a start or stop of a live run (the live runner is not approved, a start is refused).
- Last backtest: start-view names the latest run (any state), its report gives date, state, stop reason, tokens per engine and lanes scored. The old line "64 pull requests, 9 confirmed escapes" is gone: the report does not serve a lane's replays.

## Frames
- Changed in place: `entry-crew-backtest-page` (+ `-not-measured`, `-no-history`, `-narrow-window`: run null, Which lanes and Run budget Not set with a Planned pill each, Last backtest None yet), `-running`, `-last-finished`, `-last-stopped` (lanes, kinds, budgets and the last run, no Planned pill), `-loading` and `-error` (description only; the picture is byte-identical). Two TOC titles lose "(Planned)".
- New: `backtest-lanes-reading`, `-error`, `-kind-not-recorded`, `-budget-not-set`, `-last-failed`, `-narrow-window`, `-data-map` (the start-view fields and what each becomes).
- Not drawn: Run again on the report and the estimate/report/stopped frames' older "not built in v1" text (stale, not part of this change); a check lane (its engine and model are not known); the Estimated state of Last backtest.

## Checks (CI off, temporary: these are the local checks)
- Rebuild: second run no-op; bytes outside the 9 changed and 7 new sections, their TOC entries and the screen count identical to origin/main (apart from the last section carrying the page tail); html.parser unclosed and mismatched counts equal origin/main (0 and 4), every new and changed section balanced.
- By eye: 14 frames x Light, Dark, Dim (42 images, plus 6 re-views of `backtest-lanes-reading` after its bars changed), one at a time after the final edit. Defects found and fixed: skeleton bars collapsed to zero width in a grid cell (now 320 px, 100% in the 640 px window); the lane list was inline (t10e class did not apply in a setrow); lists too narrow for "Kind not recorded" (320 px); a stray Sample data tag on the data map; frame heights trimmed; skeleton colour moved to the selection tone.
- Scripted (not a substitute): contrast from rendered pixels, min 5.41 Light, 6.53 Dark, 7.43 Dim (1 disabled control skipped in the no-history frames); 0 clip, 0 outside the frame, 0 overlap; an injected overlap on real content was flagged.

## Open questions
- The web page does not read start-view yet (Engineering). Should the page build wait for the Run again and first-run settings design?
- Where a first backtest's lanes and budgets are set (no route, no stored value before a run): a Settings write is not designed.
- `backtest-report`, `-stopped`, `-estimate` still say "not built in v1": their old Planned text needs its own pass.
