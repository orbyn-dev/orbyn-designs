# Pass 168: the All repositories sentence and four lesson-card labels

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_168.py`, exec'd last by `kit/crew.py` (after pass 167). 15 sections change; 635 screens, ids, order and groups unchanged, nothing removed. App read only with `git fetch -q` then `git show origin/main:<path>` on `repo/orbyn-engineering` at origin/main 5a36021f5 (HEAD never moved). Tests read, not run.

## 1. The app's sentence (the app wins)
`web/src/features/crew/lessons/LessonsList.tsx` line 297, the second group's `sub`: "Go into briefs for work in every repository on this device. A lesson here names path classes, never a path." The first group's sub (line 289) already matched the pictures. No test asserts either sentence (live.test.tsx "groups the list by scope with its counts, and carries its intro and banner words" does not name them).
The pictures drew "Go into briefs in every repository on this device. They name path classes, never a path." in 11 frames: lessons-list, lessons-use-off, lessons-deleted-undo, lessons-deleted, kc9-skill-proposal-card, -confirm, -approved, -dismiss-confirm, -dismissed, -stale, -none. Each is redrawn to the app's sentence (exactly once per picture, asserted). The eight kc9 captions already quote the app's sentence (pass 166); no caption quoted the old one, so no caption changed. `grep "They name path classes"` now finds nothing in the page. The sentence stays on one line (708 px wide paragraph, 18 px high, no overflow) in all three themes.

## 2. The four lesson-card labels
`LessonCard.tsx` `stateWords()` returns all four State sentences, `card.test.tsx` asserts each, and `crates/orbynd/src/routes/crew_lessons.rs` serves the lesson routes (tested in `crew_lessons_tests.rs`, including the hidden filter and its count).
| frame | before | after | web | test (card.test.tsx unless noted) |
|---|---|---|---|---|
| lessons-card-hidden-by-cap | Planned | Beta | `stateWords()` hidden_by_cap branch, after in_next_brief | "does not claim a hidden lesson goes into briefs, and says it is over the cap" |
| lessons-card-not-in-brief-cap | Planned | Beta | switch known on, not hidden, not a skill | "says a lesson over the five-lesson limit is not in the next brief"; loading and failed-read tests say only "On, not in the next brief." |
| lessons-card-not-in-brief-skill | Planned | Beta | lesson.skill, needs no list read | "says a lesson that became a skill is not in the next brief"; "says a lesson is now a skill even while the lessons list has not answered" |
| lessons-card-not-in-brief-switch-off | Planned | Beta | switch known off | "says the repository's lessons are switched off when its list answers use_lessons:false" |
Checked element by element on hidden-by-cap (the others share the card): State row (test), Used, the Where it came from rows, Checked, Never read by, Did it help, Kept, the four buttons, Back to Lessons, the Preview chip (card.test "draws the lesson, its evidence ids, how it is used and the person's actions"), the Source ids as links (test "links a task to its thread ..."), the Fingerprint and Seen rows left out (the read carries neither; LessonCard.tsx has none). The Hidden filter and "Hidden (over 50)" are not drawn in this frame; the list's button is `LessonsList.tsx` line 256, asserted by live.test.tsx "reads under the Hidden filter and says why a lesson is hidden" ("Hidden (over 50) · 1"). Caption says so.
**Built, asserted by no test** (caption says it, no pill, because the app draws them): the Given to row's not-in-the-next-brief wording (tests assert only the in-brief variant) and the Learned row. Pass 166's rule was a Planned pill only for elements the app does not draw.
Picture: the page-title Planned pill ("no code stores, reads or serves a lesson ...") is dropped in the four frames; nothing else in the stage changes. Captions: "Beta: built in the web and tested (read at origin/main 5a36021f5)." first, file and test names, the stale "the build's own sentences differ" line gone (the app now draws the Designer's wording), pin moved from a305629bf to 5a36021f5. TOC titles lose " (Planned)".

## Checks (CI off)
- Section parse before (origin/main) and after: exactly 15 sections differ; the preamble differs only by the four TOC suffixes; 635 ids, same order.
- Script asserts: sentence found once per picture and the stage equals the old stage with only that replacement; card frames equal the old stage minus the one title pill; captions and titles of the sentence frames unchanged; every other section equal; no raw angle bracket or bare ampersand in a new caption; no stale phrase; html.parser balance of each card picture. html.parser tag balance of all 15 changed sections compared with origin/main: no difference.
- Second exec prints "already applied"; a second build is byte-identical (md5 c6f7fe3f).
- By eye: all 15 changed pictures, Light, Dark and Dim, fresh headless Chrome per theme, copy with `<meta charset="utf-8">`: the four card frames whole in all three themes (montages), the sentence crop of all 11 list frames in all three themes, and two whole tall frames (lessons-list, kc9-skill-proposal-stale) in Light. Nothing wrong found.
- Contrast from rendered pixels (viewport 2600 high, scratch copy of tools/frame-contrast-overlap.mjs): 1,684 text rects per theme, below 4.5: 0; lowest 5.58 Light, 6.13 Dark, 7.46 Dim. 558 rects skipped (under a scrim), as before (4 fewer rects than before: the four removed pills). Overflow, clip, outside: 0. Overlap 33 (kc9-skill-proposal-confirm 22, -dismiss-confirm 11: page text behind the dialog scrim), identical to before in every frame; the scan's injected-overlap proof fired (0 without, 2 with).

## Not verified
- Not compared with the running app (web not built or run); code and tests read, not run.
- Fonts load from the network in headless Chrome.
- That any test asserts the Given to not-in-brief wording or the list's second-group sentence: none found.
- Not published: after merge the page is published to its artifact URL.

## Left alone, for the lead to rule
- The other 29 lessons-* frames (settings-row, list, use-off, hidden, empty, loading, error, card, from-escape/-revert/-correction, disabled, left-out, edit*, add*, promote/move-back, deleted*, list-narrow, edit-narrow) still say "Planned" and carry the same stale title pill. The same web code and tests (live.test, card.test, edit/add/undo tests) may cover many of them; pass 166 removed the pill only from the KC9 frames. A full lessons sweep would flip most of them.
- The lists embedded in the kc9 frames and drawn in lessons-list are still the old table design ("Learned from" column of task ids); the built list draws each lesson as text with a source line (pass 166 note, still true). Only the sentence was redrawn here.

## Tell Eng 1
- LessonsList.tsx line 297 and 289 (group subs) have no test; add one and the pictures can claim them.
- LessonCard.tsx: no test asserts the Given to not-in-brief wording or the Learned row.
