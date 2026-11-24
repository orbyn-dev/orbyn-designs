# Pass 150: Crew KC5 lessons, the Designer's rulings of 2026-11-24 (items 1 to 10)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_150.py`, exec'd by `kit/crew.py` last (after pass 146). All frames stay Planned. App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (web/src/features/crew/lessons: LessonCard.tsx, LessonParts.tsx, model.ts, UndoToast.tsx, LessonsList.tsx; docs/crew-lessons.md); HEAD never moved. Rulings: `output/harness-crew/parked-designer.md`, section RULINGS 2026-11-24, KC5.

Script guarantees (asserted on every run): every replacement has its exact count; existing ids and order are unchanged; every section not listed is equal before and after; every listed section really changed; the six list frames change their caption only (stage asserted identical); changed and added stages balance div and span; no "Your answer / Your override / Finding edited / Not edited / Edited" row is left in a card frame; no "@ v1xx" stamp exists in any lessons-* or kc9-skill-proposal-* frame. A second build is byte-identical (`cmp`). Outside the changed and added sections the page differs only by 3 TOC links and the screen count (625 to 628), checked.

## Rulings and where they landed

1. Fingerprint and Seen rows kept as design intent on lessons-card and lessons-left-out; the captions say "not in the read yet". The three new frames leave both rows out.
2. A correction reads "Your correction" with the task id as the link; no subtype, no task title. The "Learned from" row in the two dialogs reads "Your correction".
3. lessons-add-saved: Source reads "Added by you · no task, escape or revert behind it" (derived client-side, no field).
4. lessons-promote-refused: "It names a path, so it can’t apply to all repositories. Edit the text first." (no path name).
5. lessons-left-out: banner "Left out of 1 brief: it matched that task’s checks."; the row reads "1 brief. That task started without it"; task and time dropped.
6. Label "Updated" (updated_at) in place of "Edited" on every card frame. Value: the Learned moment, except lessons-disabled (Thu 5 Nov, 08:15, the turn-off), lessons-from-correction and -move-back-confirm (Thu 5 Nov, 10:51, the promotion), lessons-edit-saved (Sun 8 Nov, 09:12, the save).
7. lessons-deleted-undo caption: the list draws its own toast from undo_until with the countdown bar and role=status; the app's shared toast has no countdown.
8. NEW lessons-card-not-in-brief-cap, -skill, -switch-off (after lessons-left-out), cut from lessons-card; State row and Given to row (the build's "Not in the next brief, so no worker gets it yet..." wording).
9. lessons-from-escape / -from-revert: Source is "Escape 9be4410" / "Revert 3b9f2c1" as the link, no display name.
10. "What happened": escape "You confirmed this escape on Sat 7 Nov, 15:40. The text is the escape’s own recorded reason."; correction and added by hand "The lesson is the words you typed, capped, and it is marked as yours." (the promoted card adds "Crew never promotes one by itself."); fingerprint "2 or more tasks" as built. The revert sentence is unchanged (it already matches the build, plus its date).

Version stamps: none present. "@ v121" lives in the app's docs and pr-preview catalog, not in any lessons-* or kc9-skill-proposal-* caption or picture (asserted by the script).

## Before and after, per id

Picture and caption changed (19 ids):
- lessons-card: Source ids as two links, no display name; "2 or more tasks"; Updated; caption (Fingerprint/Seen not in the read yet).
- lessons-left-out: same as the card, plus the Left out row (count only) and caption.
- lessons-from-correction, lessons-move-back-confirm: Source task link only; shorter What happened; Updated Thu 5 Nov, 10:51; dialog Learned from "Your correction".
- lessons-from-escape: Source "Escape 9be4410"; shorter What happened; Updated; caption.
- lessons-from-revert: Source "Revert 3b9f2c1"; Updated; caption.
- lessons-add-saved: Source and What happened; Updated; caption.
- lessons-promote-refused: banner without the path; Source task link only; shorter What happened; Updated; caption.
- lessons-disabled, lessons-edit, -edit-saving, -edit-error, -edit-refused, -edit-narrow, -edit-saved, lessons-promote-confirm: Source task link only; shorter What happened; Updated (edit-saved shows the save time); captions.
Added (3): lessons-card-not-in-brief-cap, -skill, -switch-off.
Caption only (6, stage identical): lessons-list, -use-off, -hidden, -list-narrow, -deleted-undo, -deleted: the row source lines (task titles, kind of correction, "promoted by you") are design intent, not in the read yet; lessons-deleted-undo also carries ruling 7.
Not touched: lessons-settings-row, -empty, -loading, -error, -add, -add-error, and all kc9-skill-proposal-* frames.

## Evidence

- By eye: all 19 frames whose picture changed or was added, whole frame, one image at a time, Light, Dark and Dim (57 views), from a copy with `<meta charset="utf-8">`, fresh headless Chrome per theme, after the last picture-changing edit (the later edits were caption-only, asserted: every stage is identical to the one viewed). Defects found: none. Seen and accepted: the two dialog frames show page text behind the scrim, as every dialog frame does; the three new frames and several card frames keep blank room under the content (the frame heights are the card's).
- Caption-only frames: stage asserted identical, captions proofread.
- Contrast from real rendered pixels (scratch copy of `tools/frame-contrast-overlap.mjs` patched to parse `color(srgb ...)`, viewport height 2400): 1,088 text rects per theme, below 4.5: 0 in each theme; lowest 5.61 Light, 6.68 Dark, 7.46 Dim. About 133 rects skipped as under a dialog scrim.
- Overflow, clip, overlap: clip 0, outside 0 in each theme; overlap only in the two dialog frames (page text behind the scrim). Injected-overlap proof: 0 without, 2 with.
- html.parser: every changed or added stage balances its div and span tags (script assertion).

## Could not verify

Contrast and overlap were measured on the 19 changed frames, not on the 6 caption-only frames (their pictures did not change). Fonts load from the network in headless Chrome. The build's own wording for the three not-in-brief states differs from the ruling (it says "over the cap", "became a skill", and one catch-all for the switch); Engineering 1 follows the ruling. The "Updated" moments for lessons-disabled and the promoted lesson are sample values: the read carries one updated_at. CI is off, so no remote check ran.
