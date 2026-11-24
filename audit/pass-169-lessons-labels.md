# Pass 169: the remaining 28 lessons-* frames judged against the built web

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_169.py`, exec'd last by `kit/crew.py` (after pass 168). 28 sections change (25 Beta, 3 Planned); 635 screens, ids, order and groups unchanged, nothing removed. App read only with `git fetch -q` then `git show origin/main:<path>` on `repo/orbyn-engineering` at origin/main ab1c3ba5f (HEAD never moved; the lessons web, the lesson routes and CrewSettings are identical to 5a36021f5, the pin of pass 168). Tests read, not run.

## Rule used (lead)
App's words win. Beta only where the web draws it and a named test covers it; else Planned. A small Planned pill only on an element the app does not draw; built-but-untested elements get a caption note. The stale title pill ("no code stores, reads or serves a lesson") goes in all 28: the page, its read and the service routes (crew_lessons.rs, crew_lessons_tests.rs) exist.

## Per frame
Tests: L = live.test.tsx, C = card.test.tsx, A = add.test.tsx, U = undo.test.tsx, E = entry.test.tsx (all in web/src/features/crew/lessons/). Names are quoted in each caption and were all found in the files.
| id | before | after | evidence (test) | picture |
|---|---|---|---|---|
| lessons-settings-row | Planned | Beta | E "is drawn after one answered probe, with its words, and opening it only navigates"; "puts the Lessons row after Escapes" | pill and disabled Open Lessons removed |
| lessons-list | Planned | Beta | L "groups the list by scope with its counts, and carries its intro and banner words"; "names a row and opens its card ..." | redrawn to LessonsList.tsx |
| lessons-use-off | Planned | Beta | L "keeps every row readable with the switch off"; "sends the switch's PUT once per own click ..." | redrawn; switch sentence is the app's (same on and off) |
| lessons-hidden | Planned | Beta | L "reads under the Hidden filter and says why a lesson is hidden"; crew_lessons_tests "the_hidden_filter_lists_over_cap_lessons_and_the_counts_keep_them_apart" | redrawn: rows with "Hidden: over the limit, never used.", counts N of cap, app sentences |
| lessons-empty | Planned | Beta | L "says what an empty list means, and offers the Add a lesson button" | one box with the app's sentence; the three cards gone |
| lessons-loading | Planned | Beta | L "keeps the head and the banner while loading, and draws no changing control" | 3 lines (was 4) |
| lessons-error | Planned | Beta | L "fails in one red banner that changes nothing, and Try again reads the list again" | app's banner: title, "Nothing was changed. code: message" |
| lessons-card | Planned | Beta | C "draws the lesson, its evidence ids, how it is used and the person's actions"; "links a task to its thread ..." | Fingerprint and Seen rows each get a small Planned pill (the read carries neither) |
| lessons-from-escape | Planned | Beta | C "draws the evidence text of a confirmed escape, a revert and a person's correction"; "links ..." | pill only |
| lessons-from-revert | Planned | Beta | same two | pill only |
| lessons-from-correction | Planned | Beta | C sources test; "moves a global lesson back to this repository through its confirm" | "Crew never promotes one by itself." removed from What happened (app's sentence ends at "marked as yours.") |
| lessons-disabled | Planned | Beta | C "says a lesson is off and left out of two briefs, and offers Turn on"; "turns a disabled lesson back on" | pill only |
| lessons-left-out | Planned | Beta | C "says a lesson is off and left out of two briefs ..." (banner and Left out row, plural) | Fingerprint and Seen pills |
| lessons-edit | Planned | Beta | C "edits the text with PATCH, counting characters, and says Saved." | pill only |
| lessons-edit-saving | Planned | **Planned** | none: EditLesson draws the saving state, no test asserts it | stale title pill replaced by a Planned pill with an accurate tip |
| lessons-edit-error | Planned | Beta | C "keeps the typed text when the save failed, and Try again sends it again" (unreachable-service sentence asserted only for delete) | pill only |
| lessons-edit-refused | Planned | Beta | C "keeps the typed text and says the scan refused it, in the contract's exact sentence" | pill only |
| lessons-edit-saved | Planned | Beta | C "edits the text with PATCH ..." | pill only |
| lessons-add | Planned | Beta | A "draws the form, its scope choice and its 300-character count, and sends nothing yet"; "adds a lesson for this repository ..."; "adds one for all repositories ..." | pill only |
| lessons-add-error | Planned | Beta | A "keeps the text and says the scan refused it, staying on the form"; "keeps the text when the service refused the write ..." | pill only |
| lessons-add-saved | Planned | Beta | C "says Saved once on the card the Add page opened"; "says a lesson added by hand has no task, escape or revert behind it" | pill only |
| lessons-promote-confirm | Planned | Beta | C "promotes through its confirm, with where the lesson would apply, and draws the answer" | pill only |
| lessons-promote-refused | Planned | Beta | C "refuses a promotion the contract refuses, sending nothing, and offers Edit" | pill only |
| lessons-move-back-confirm | Planned | Beta | C "moves a global lesson back to this repository through its confirm" | pill; "Crew never promotes ..." sentence removed |
| lessons-deleted-undo | Planned | Beta | U "counts the service's window down and goes away when it shuts"; "is drawn over the list and takes the delete back, reading the list again"; C "deletes at once, with no confirm ..." | redrawn list (5 of 50), toast unchanged |
| lessons-deleted | Planned | Beta | U (toast closes), L (groups), C (delete); no test draws the list after a real delete | redrawn list |
| lessons-list-narrow | Planned | **Planned** | none: lessons.css container query (max-width 460px), no test names a width, jsdom has no layout | redrawn rows to the app's words, stacked; pill on title with accurate tip |
| lessons-edit-narrow | Planned | **Planned** | none: no test names a width | pill with accurate tip |
The four lessons-card-* frames of pass 168 are untouched (asserted).

## Redraw (9 list-family frames)
Head `Lessons` + Preview + This device only + project chip (the design's "Sample data" tag kept); banner as a column with no icon; filter chips (All lessons, Hidden (over 50) · N) and Add a lesson; groups with `N of 50` / `N of 20` and the app's sentences; a row is text, a "source · Learned day · Used ..." line (no ids, no clock), scope chip, Off chip, Open. Removed because LessonsList.tsx does not draw them: the Learned from / Learned · used / Applies to table, the group-full note, the "Workers run as you" line, the empty state's three cards. Stage heights shortened to fit (card frame 830 to 850 for the wrapped pill).

## Not touched: needs redraw
The 8 kc9-skill-proposal-* frames that embed the old list (-card, -card-narrow, -confirm, -approved, -dismiss-confirm, -dismissed, -stale, -none) still draw the table (or its narrow cards) with a Planned pill on each group heading. Not mechanical: their sample rows differ from lessons-list (three repeated failures, 16:40) and their long captions and the pills' tips describe "the lessons-list design ... a table with a Learned from column", now outdated. They need one pass of their own (rows, pills, captions).

## Fixed on the way
Raw `<id>` in the old tails of the from-escape and from-revert captions was swallowed by the browser as a tag; now `&lt;id&gt;`.

## Checks (CI off)
- Script asserts: 28 targets, ids/order/groups unchanged, every other section equal, one stale pill per frame, group counts equal rows drawn, old table gone, html.parser balance of each new picture, no raw angle bracket or bare ampersand in captions, no stale phrase. Second exec prints "already applied"; two builds byte-identical (md5 1e91ffeb).
- By eye: all 28 pictures, Light, Dark and Dim, fresh headless Chrome per theme, copy with `<meta charset="utf-8">` (side-by-side triptychs at half scale for all, full size Light for list, hidden, empty, error, deleted-undo, use-off, narrow, card, settings-row, edit-saving). Found and fixed: deleted-undo toast touched the list (taller stage); lessons-card clipped 8 px after the pill wrap.
- Contrast from rendered pixels (viewport 2600 high, scratch copy of tools/frame-contrast-overlap.mjs): 1,717 text rects per theme, below 4.5: 0; lowest 5.61 Light, 6.68 Dark, 7.46 Dim. Clip 0, outside 0 (after the fix), overlap 18 = dialog text behind the scrim in promote-confirm and move-back-confirm (as before); injected-overlap proof fired.

## Not verified
- Not compared with the running app; web not built or run, tests read not run.
- Pixel hashes of the other 607 sections were not recompared (the script asserts they are equal as data).
- Whether the 640 px window is under the app's 460 px container breakpoint.
- Fonts load from the network in headless Chrome. Not published.

## Tell Eng 1
- Fingerprint and Seen rows (design) are not in the card or the read.
- No test asserts: the switch sentence, the two group sentences (live.test), the Learned row, Given to's not-in-brief wording, the saving state of the edit, any narrow width.
- The list draws no ids line, no clock times, no group-full note, no "Workers run as you" line (the design had them).
- Error sample code "unreadable" appears only in tests; the service has no such code.
- "Now a skill" chip and "not used now, it is a skill" line still untested (pass 166).
- Edit's unreachable-service sentence is asserted for delete only.
