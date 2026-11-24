# Pass 156: Crew Lessons list rows read the card's source line; revert source is plain text; two card captions

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_156.py`, exec'd by `kit/crew.py` last (after pass 153). All frames stay Planned. App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (web/src/features/crew/lessons: LessonsList.tsx, LessonCard.tsx, LessonParts.tsx, model.ts); HEAD never moved. Rulings: the Designer's to Engineering 1 (list rows after pass 150; items 1 to 4 below).

Script guarantees (asserted on every run): every replacement has its exact count; ids, order and screen count (633) unchanged, nothing added; every section not listed is equal before and after; every listed section really changed; the six caption-only card frames and the caption-only parts of the rest keep their stage byte-identical; div and span balance of every changed stage equals what it was; no task title, correction subtype, fingerprint line, "promoted by you" or linked revert is left in any list row; the second exec in one process finds its marker and does nothing, a second build is byte-identical. Outside the 32 changed sections the page is byte-identical (checked).

## Rulings and where they landed

1. List rows. Every row's source cell is now the source line the card uses: evidence ids only, no second line. Correction: "Task 91c4e07" (link). Repeated failure: both task ids as links ("Task 5b2d8a3, Task 91c4e07"; "and 1 more" is gone). Escape: "Escape 9be4410" (link, no title, no path class, no "confirmed by you"). Revert: "Revert 3b9f2c1". "promoted by you" and the fingerprint line are gone. A task id never breaks between "Task" and its number (nowrap).
2. Revert is plain text, not underlined: lessons-from-revert (card Source row) and every list row. Task links to the task's thread, Escape to the Escapes page: said in the captions.
3. lessons-card-not-in-brief-cap: State row second sentence "On, but over the cap: readable under Hidden, never in a brief."
4. lessons-card-not-in-brief-switch-off caption: use_lessons is read from the lessons list read already on the page.

## Before and after, per id

Picture and caption changed (16 ids):
- lessons-list, lessons-use-off, lessons-hidden, lessons-deleted-undo, lessons-deleted: source cells as ruling 1 (8, 8, 4, 7, 7 rows). Captions: the pass 146 and 150 row-source descriptions replaced by one pass 156 sentence; lessons-list also no longer says rows link to the revert.
- lessons-list-narrow: same 8 rows as cards ("Task X" instead of "Task X · Your answer · title").
- lessons-from-revert: Source "Revert 3b9f2c1" plain text; caption.
- lessons-card-not-in-brief-cap: State row; caption.
- kc9-skill-proposal-card, -card-narrow, -confirm, -approved, -dismiss-confirm, -dismissed, -stale, -none: the embedded Lessons list (8 rows each) as ruling 1. In -card, -confirm, -dismiss-confirm and -stale the proposal's own "Show the N lessons" rows also give both task ids instead of "and 1 more" so the two lists agree in one frame. Caption: one Pass 156 sentence.

Caption only, stage asserted identical (16 ids): lessons-card, lessons-left-out, lessons-card-not-in-brief-skill, lessons-card-not-in-brief-switch-off (ruling 4), lessons-edit, -edit-saving, -edit-error, -edit-refused, -edit-saved, -edit-narrow, lessons-promote-confirm, -promote-refused, lessons-disabled, lessons-from-correction, -move-back-confirm (the Source task id links to the task's thread), lessons-from-escape (the escape id links to the Escapes page).

Not touched: lessons-settings-row, -empty, -loading, -error, -add, -add-error, -add-saved, kc9-skill-proposal-review*, -approving, -approve-failed, -skills-item, -skill-added, kc9-skills-added-group*.

## Evidence

- By eye: all 16 frames whose picture changed, each viewed as a whole single image, Light, Dark and Dim (48 views), fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`, after the last picture-changing edit (the later edit changed a caption only). Defects found and fixed along the way: a task id wrapped between "Task" and its number (nowrap added); the proposal's own lesson rows still said "and 1 more" beside rows with two ids (aligned). Seen and accepted: the two dialog frames show page text behind the scrim; the list frames keep blank room under the content (the frame heights were not reduced).
- Contrast from real rendered pixels (scratch copy of `tools/frame-contrast-overlap.mjs` patched to parse `color(srgb ...)`, viewport height 2400): 1,872 text rects per theme over the 16 frames, below 4.5: 0 in each theme; lowest 5.58 Light, 6.13 Dark, 7.46 Dim. About 527 rects skipped per theme (covered by a dialog scrim or the toast).
- Overflow, clip, overlap: clip 0, outside 0 in each theme; overlap only in kc9-skill-proposal-confirm (23) and -dismiss-confirm (10), page text behind the dialog scrim, as in pass 150. Injected-overlap proof: 0 without, 2 with.
- html.parser: each changed stage balances like before.
- Caption-only frames: stage asserted identical, captions proofread.
- No CI (off). Local checks only.

## Could not verify, and left as is
- The built list (LessonsList.tsx) draws only the source word, the date learned and the use; the ids line in the rows is design intent, said in the captions. The built card shows the Source ids as plain text; the links (task thread, Escapes page) are the Designer's ruling.
- Sample values: the second task ids 0b5d7c3 (lessons-hidden) and 6d2f8a1 (the kc9 frames) are invented; 91c4e07 is the card's own.
- lessons-card-not-in-brief-cap: its first sentence says "over the 5-lesson limit for a brief", while the second (the build's) and the Hidden filter say over 50. The two sentences name different limits; ruling 3 asked for the second sentence only, so the first is unchanged. Needs a Designer decision.
- Frame heights of the list frames were not reduced; they now have more blank room under the content.
- Fonts load from the network in headless Chrome. Not published: after merge the page is published to its artifact URL.
