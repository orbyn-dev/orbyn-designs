# Pass 53: background crew create form, daily budget (Beta, built)

Built on origin/main f1025a36 by `kit/fix_crew_background_daily_budget.py` (run by `kit/crew.py` after `fix_crew_copy_857_856.py`). Idempotent: a second run is a no-op (byte-identical page). Crew page 489 to 495 screens (6 new).

## What the code says (orbyn-engineering origin/main 47d8963ab)
- Form: `web/src/features/crew/autopilot/approvals/BackgroundCreate.tsx`. Two new fields under the per-run budget: **Runs a day** (`bg-daily-runs`) and **Turns a day** (`bg-daily-turns`), one pair (always two columns), one shared hint under both: "Daily budget for each engine. Runs 1 to 1000, turns 1 to 10000. It is set now and does not change after, and it resets at your midnight."
- Defaults `DEFAULT_DAILY` = 2 runs, 80 turns (the service never defaults them); `LIMITS.dailyRuns` 1000, `dailyTurns` 10000 (no thousands separator in the hint).
- Create is off until every number (turns, minutes, daily runs, daily turns) is a whole number in range. No sentence of the form's own: out-of-range numbers just keep Create off (`whole()`).
- Service refusals (`background_create`): "the daily budget is 1 to 1000 runs", "the daily budget is 1 to 10000 turns". `fieldOf` maps them to the field by words (checked before the per-run budget's), the sentence shows under that field, one field at a time; a refusal with no field shows as one line under the hints. No aria-invalid ring on these inputs (only Name has it).
- Local-midnight reset: the form sends `utc_offset_minutes` (the browser's clock) with the daily budget; the day turns at the person's midnight (docs/crew/background-engine-start.md, PR 2 / #750). The words "It resets at <time>." belong to a run's start refusal ("daily budget spent: <engine>. It resets at <time>."), which the form never shows; the web shows the stop in Needs you (`needsyou-daily-budget-stop`, already drawn).

## Frames
- Changed in place (fully re-viewed): `background-new`, `background-new-label`, `background-new-schedule` (two fields, hint, defaults 2 and 80; frame is 1160 by 840 so the taller dialog fits).
- New: `background-create-daily-max` (1000, 1440, 1000, 10000), `-min` (all 1), `-invalid` (1001 and 0: Create off, no sentence), `-refused-runs`, `-refused-turns` (the service's sentences under the field), `-narrow` (520 px window, dialog 488 px, choices wrap, pairs stay two columns).

## Proposed (the code does not decide)
- Frame heights 840 and 920 px (the dialog does not fit 700).
- The narrow window width (520 px) and the page left out behind the scrim.
- The refusal samples send 1000 / 10000, values the form itself accepts: the form checks the same limits first, so the state only occurs when the service's limits differ from the page's.

## Checks
- Rebuild: second run byte-identical; bytes outside the 9 sections, their TOC links and the screen count identical to origin/main; html.parser unclosed 0 and mismatched 4, same as origin/main (one raw `<engine>` in a description was caught and escaped).
- By eye: 9 frames x Light, Dark, Dim = 27 images, one at a time, after the final edit (the narrow frame was re-rendered and re-viewed in all three themes after its last change; the other eight did not change after their view). Defects found and fixed: the narrow frame's page behind the dialog had overlapping columns, a cut crew name and a header strip under the dialog (list, status lines and crew name left out; dialog moved down 90 px); a description claimed the sentence wraps in the narrow frame (it fits; text corrected).
- Scripted (not a substitute): contrast from rendered pixels, min 5.61 Light, 5.69 Dark, 6.18 Dim over 293 text rects per theme (1 disabled Create button skipped, 407 covered by the scrim skipped); 0 below 4.5, 0 clip, 0 outside. Overlap hits (7, 9, 7, 7, 7, 9, 3, 3 and 0 per frame) are all page text behind the scrim against dialog text, same in all three themes; none between two texts of the dialog. Injected overlap flagged on real content (7 without, 10 with).
- CI off (temporary): no CI ran; these are the local checks.

## Open questions
- Is a refusal state for a service whose limits differ from the form's worth drawing at all (the form blocks those values first)? Drawn for completeness.
- The run-start refusal "daily budget spent: <engine>. It resets at <time>." has no place in the web yet (no Run now button); say if it should get a frame when one is added.
- Should the form validate inline (a message under an out-of-range number) instead of only turning Create off? The code does the latter; drawn as built.
