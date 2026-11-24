# Pass 160: twelve watch frames drawn in the app's words

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_160.py`, exec'd last by `kit/crew.py` (after pass 159). It changes 12 existing sections (picture and caption of each) and adds or removes none: 634 screens before and after, same ids, titles, groups and order, TOC unchanged (asserted).
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main a74e23b7e; HEAD never moved): `web/src/features/crew/autopilot/approvals/` (`watchModel.ts`, `WatchPanel.tsx`, `Background.tsx`, `BackgroundCreate.tsx`, `watch.test.tsx`, `watchModel.test.ts`, `background.test.tsx`), `crates/orbyn-core/src/crew/watch.rs`, `crew/tests/background_watch.rs`. Tests were read, not run.

Rule (lead): the app's words win unless one is wrong. A pill comes off where the app draws the element and a test covers it; "Open the run" (#1354) stays Planned; what the app does not draw leaves the picture.

## What changed per frame

| frame | picture | pills left |
|---|---|---|
| watch-setup-refused | refusal sentence is the service's: "That command is not allowed: force-push, history rewrite or any push to main." (`background.test.tsx` "shows the service's refusal of a denied command under Command, and drops it when the command is edited") | 0 |
| watch-setup-saved | order as `Background.tsx` draws it: count line, box "A watch makes no model call" (was missing here), box "The first check is a baseline", then "Per-crew Autopilot is Planned."; frame 640 to 680 px so the added box is not clipped | 3 (count line and both boxes: drawn, no test) |
| watch-list | same order (note after the box, not before the count) | 2 (count line and box: drawn, no test) |
| watch-failing-baseline | banner is the app's whole sentence, with the date: "The first check, on Sat 7 Nov at 14:02, exited 1. A first failing check never raises: ..." (`watch.test.tsx` "a failing baseline reads Failing, ..."; `watchModel.test.ts` "a first failing check is the baseline: ...") | 0 |
| watch-failing-template | banner "It turned failing on Sat 7 Nov at 14:02: the check exited 1. That change started one run of the Fix failing CI template at 14:02." (`watchModel.test.ts` "a change that started the template names it and offers Open the run"); the run-state sentence and the "Could not start Fix failing CI: ..." row are gone (the app draws neither); the refused start reads "Raised in Needs you." (service: a refused start is written `needs_you`, `a_template_watch_starts_one_run_and_nothing_while_nothing_changes`); "Resolved the Needs you row from 6 Nov, 09:02." (the app's `whenMoment`); baseline row "Recorded. A first check never raises." | 1 (Open the run) |
| watch-still-failing | banner "The latest check, at 16:02, exited 2. It raised once, at 14:02, and is meant not to raise again until a check passes and a later one fails.", drawn amber as the app draws a Failing watch (`WatchPanel.tsx`); Last checked "exit 2" only; output title without "replaces the one from 15:02" (`watchModel.test.ts` "keeps the latest output of a failing check ..."); under the table the app's line | 1 (that line: drawn, no test for a failing watch) |
| watch-paused, -paused-passing, -paused-failing | banner "Paused: it is off" and the app's sentence, word for word (`watchModel.test.ts` "a paused watch claims nothing about a row: its last result stays in the facts"; `watch.test.tsx` "a paused watch says no check runs and what the next check is compared with") | 0 each |
| watch-paused-could-not-run | same banner; facts "3 checks in a row" and "One row, raised after the third check in a row"; no Latest output box (`watch.test.tsx` "a check that could not run is its own page, with no tail and its own words") | 1 (the Needs you fact: drawn, no test) |
| watch-command-error | banner is the app's whole sentence, drawn amber as the app draws Could not run; same two facts; no Latest output box | 1 (the Needs you fact) |
| watch-history | the line "Checks that found the same result as the one before are not listed." removed: the app draws it only for a failing watch whose last check is not listed, and this frame's newest change is a pass (`watch.test.tsx` "a passing watch carries no note ..."); caption no longer says the box is "the detail of the selected change" (nothing is selected: the app shows the newest change that kept a tail) | 0 |

Captions: each frame's evidence sentence is rewritten (`App words (pass 160).` is the idempotency marker); the sentences that described design-only words are replaced; absolutes without code and a test ("nothing is read from the project", "no row is raised or resolved while it is off") are replaced by what a test shows.

## Tell Eng 1: app words that look wrong or misleading (kept as the app has them, not changed here)

1. `watchModel.ts` paused banner: "A change during the pause is acted on once, on the first check after you turn it on." No check runs while it is off, so no change is seen during the pause; the first check after turn-on compares with the last result. The service re-asks an unresolved failure the moment the watch is turned on, before any check (`a_failing_watch_asks_for_the_person_again_when_it_is_turned_back_on`), which the sentence does not say. The unit test asserts the sentence word for word, so it is deliberate; the claim itself has no service test.
2. `watchModel.ts` facts, Needs you line of a check that could not run: "One row, raised after the third check in a row", also on a paused watch. A crew that is off asks for nothing in Needs you (`turning_a_watch_off_writes_one_turned_off_row_and_hides_its_row`, asserted for a failing watch's row), so on a paused page the line can read as a row that is waiting.
3. `watchModel.ts` Kept fact: "... Nothing else." An absolute no test asserts (`watchModel.test.ts` checks only "2 KiB at most, secrets hidden"); a watch also keeps its state, reason, streak and change rows.
4. `watchModel.ts` baseline row: "Recorded. A first check never raises." also on a watch that starts its template; the baseline starts nothing either, and "raises" names Needs you only. Minor.

## Judgment for the lead

The ruling says to keep Planned only for "Open the run" and what the app does not draw. I also kept a small pill on five elements the app does draw and no test asserts (the count line and both boxes under the list, the line under a still-failing table, the Needs you fact of a check that could not run), because pass 159's rule was Beta only where the web draws it and a test covers it. Dropping them is one regex per pill in `_PIC160`; say so and I change it.

## Evidence

- Rebuild twice: same sha256; the script alone gives the same bytes; a second exec in the same namespace prints "already applied" and leaves SECTIONS equal. Against origin/main: 635 chunks, exactly 12 differ (the 12 ids), head identical, same ids in the same order.
- html.parser (void and self-closing handled): 0 mismatched, 0 unclosed in the 12 changed pictures (asserted in the script). Per-frame pill counts and the presence or absence of named words are asserted in the script.
- By eye (fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`, after the final edit): all 12 changed pictures viewed whole in Light, Dark and Dim (one image per frame, three themes side by side, scaled to 1900 px). Nothing clipped, overlapping or mis-spaced; the pills sit inline after their text.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy with viewport height 2400): 769 text rects per theme, 47 skipped as covered by the dialog scrim. Below 4.5: 0 in Light, Dark and Dim (lowest 5.45, 5.31, 5.51).
- Overflow, clip, outside: 0 in all 12 frames x 3 themes after the watch-setup-saved frame grew 40 px (the first run found 21 px of clip there). Overlap: only watch-setup-refused (the dialog over the page), 11 pairs, the same pairs as on origin/main, with the one changed sentence in the same place. Proof the scan sees overlap: 11 without and 14 with an injected overlapping span. A clipped-child injection was not run.

## Could not verify

- That the tests pass: I read them at a74e23b7e and ran none, and I did not run the app.
- Strings the app draws that no test asserts and that I did not pill because I did not change them: Last checked "could not run: timed out · no exit code", the note "Could not run is not a change of result and has no row here.", the change row "Started the Fix failing CI template.", and "no network" in Checks.
- Whether the sample data matches what a real read gives: watch-paused draws no Latest output box for a failing last check (the app draws one only when the check kept a tail), and the dates assume the sample's today is Sat 7 Nov (`whenMoment`, `whenShort`).
- The wider dialog, list and page chrome around the changed elements was compared with the app only where a changed element sits; the eight whole-Beta frames and the 14 Starts when frames are as pass 159 left them.
- CI is off; no merge.
