# Pass 191: six built-and-tested Crew states that had no frame

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_191.py`, exec'd last by `kit/crew.py` (after pass 187). 642 -> 648 screens. Ids stable, nothing removed, every existing section byte-identical (asserted in the script, and re-checked against origin/main: with the six sections, their TOC links and the screen count removed, the page equals origin/main). The page is regenerated, never hand-edited. Idempotent: a second exec prints "already applied".

App read at origin/main `ea5eee279` by `git show` only (HEAD of `repo/orbyn-engineering` never moved). Tests read, not run. Every audit claim below was checked by me against the file, not taken from the audit that found them.

## New frames

| Id | After | Status in caption | Draws | Test |
| --- | --- | --- | --- | --- |
| `kc9-skill-proposal-approve-unknown` | `kc9-skill-proposal-approve-failed` | Beta | red banner "Can't add the skill" + "Check that the Orbyn service is running. Whether the skill was added is not known: ..." and the footer "It is not known whether the skill was written. ..." | `review.test.tsx` "says the outcome is unknown, not that nothing was added, when the connection failed mid-write" |
| `kc9-skill-proposal-review-lesson-changed` | `kc9-skill-proposal-review-stale` | Beta | amber note "This proposal is stale: a lesson it was based on was deleted or turned off. Go back to dismiss it.", Based on "3 lessons", Approve off | `review.test.tsx` "says a lesson was deleted or turned off while the lessons read has not answered" |
| `kc8-resumed-inbox-narrow` | `kc8-resumed-inbox` | Planned for the layout | 320 px panel: chips "Needs you 1" / "Stops 1", one Stopped card with Dismiss alone, the "not listed" note | `workerStoppedTwice.test.tsx` (wide row); `panel.test.tsx` names 320 px only for other kinds |
| `lessons-projects-error` | `lessons-add-error` | Beta | Add a lesson when the projects cannot be read: "Can't read the projects", "The service is unavailable.", Details, Retry | `states.test.tsx` "says Can't read the projects, and its Retry reads the projects again" |
| `lessons-delete-final` | `lessons-deleted` | Beta | the list after Undo was refused: a plain toast with the service's message | `undo.test.tsx` "says the delete is final when the service no longer takes it back" |
| `settings-crew-digest-save-failed` | `settings-crew` | Beta (the Daily digest row only) | Daily digest row with a red line under it, the stored 17:00 still shown | `DigestTime.test.tsx` "says plainly that a save failed and leaves the stored time shown" |

A2 check: `kc9-skill-proposal-review-stale` only mentions the sentence as "(not drawn here)", so it was a real gap, not a duplicate.

Skipped on purpose: A7 (an unknown single-kind notification falls back), low priority.

## What was cut from where

Each picture is its sibling's markup with named pieces replaced (every replaced string asserted to occur the expected number of times). A3 takes its shell, thread and panel from `needsyou-could-not-start-narrow` and its words from the wide kc8 frame (each word asserted present there once). A4 puts the `capacity-projects-error` block in the Add page's card. A5 adds the shared toast `kc9-skill-proposal-approve-moved-on` draws.

## Beta limits, per frame

- A1: the test asserts the title, the one phrase, the two absent sentences and the second read. The opening sentence ("Check that the Orbyn service is running.") and the footer sentence come from `SkillProposalPage.tsx` `refusal()` and `model.ts` `UNKNOWN_FOOT`; no test asserts them. Said in the caption.
- A2: the test asserts the note, no "now rests on", and "3 lessons". Approve being disabled is the code's `can_approve` rule, asserted only for the counted case.
- A3: not Beta, because no test renders this item narrow (the 320 px test uses `crew-held-account`).
- A4: the lesson card page (`LessonCardPage.tsx` line 38) draws the same block by the same code; no test names it, so no frame.
- A5: the test reads the toast store, not the page; the toast's look and the list under it are not asserted.
- A6: the test asserts the alert text and the field value.

## Findings outside the six frames (not changed here)

1. **13 older kc9 frames drift from the app.** `kc9-skill-proposal-card`, `-review`, `-review-narrow`, `-review-refused`, `-confirm`, `-confirm-refused`, `-approving`, `-approve-failed`, `-approve-moved-on`, `-dismiss-confirm`, `-stale`, `-review-stale` (and `-card-narrow` for the words) draw "joins the Default selection" where the app reads "Default profile" (`model.ts` `DEFAULT_SELECTION_NOTE`); 12 of them draw the Based on row count-first with a Planned pill on the task ids, where the app draws the ids first (linked, no pill) and the count last (`SkillProposalPage.tsx` `BasedOn`; `review.test.tsx` asserts "Task 5b2d8a3 and 1 more · Task 8c1d4f6 · Task 3e6a9b0 and 1 more · 3 lessons" and three links to `#/threads/<id>`, since app commit b88e3e61b). The two new kc9 frames draw the app's current rows, so they differ from their siblings on purpose; their captions say so. These 13 need a caption and picture pass (pass 190's stale relabel is the natural owner).
2. **`kc8-resumed-inbox` still says "Planned, not built"** and carries a Planned pill, but `assemble.ts` `workerStoppedTwiceItems` and `workerStoppedTwice.test.tsx` (titled "(kc8-resumed-inbox)") build and test the wide row. Not changed here, so it is not in this diff.
3. **The existing narrow Needs you frames leave out the filter chips.** `needsyou-narrow-panel` and `needsyou-could-not-start-narrow` draw no chip bar; `NeedsYouInbox.tsx` draws `NeedsBar` above the cards at any width. The new A3 frame draws it.
4. **Shell inconsistency in the 320 px frames.** The thread behind the panel (copied from the could-not-start frame) shows an approval waiting, while the panel shows only the stop. Same in the sibling. The sidebar counts were set to 1 here; the thread was not redrawn.
5. **A6 keeps the design's value box** where the app draws a native time field (`DigestTime.tsx` header comment: the design draws no time control). Said in the caption.

## Tell Eng 1 (odd app words)

- **Final delete reads "lesson not found".** After a refused Undo the toast shows the service's own 404 message, which is the error type's text (`crates/orbyn-core/src/error.rs` `NotFound`, `public_message`), lowercase, naming no delete. The test stubs "That delete is final now.", which no real service sends. The app has no sentence of its own for this case; one would say the delete is final and the lesson is gone. Drawn as the app would show it.
- **The digest save failure prints the service's message as is.** The test's "Could not save the daily digest time." is the dev mock's (`web/mock/crew.ts`); for a store failure the real service says "Orbyn hit an internal error. Check the service log." The row does not say the time is unchanged.
- **After an unknown approve outcome the page can go blank.** The page reads the proposal again; if it is now approved, `if (!proposal) return null` draws nothing, with no "added" line and no way back except the browser. A move to the Lessons page, as the stale/not-open path does, would match.
- **The Add page's and lesson page's "Can't read the projects" hide the way back** (no "Back to Lessons", no heading): only the block and Retry.

## Checks run

- By eye, whole frame, Light, Dark and Dim, all six (headless Chrome, fresh profile per theme, copy with `<meta charset="utf-8">`, `tools/frame-pixels.mjs`). First pass found `lessons-projects-error` 700 px tall, which cut the settings nav; set to 820 px like its siblings.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs` with the viewport raised to 1900 px so nothing is below the fold; a scratch copy, the tool in the repo is unchanged): minimum 5.47 Light, 5.69 Dark, 6.18 Dim; 447 text rects per theme; 5 skipped as dimmed on purpose (the disabled Approve in `kc9-skill-proposal-review-lesson-changed`, and the frames' existing disabled controls), 0 covered. The red line in A6 and the red block in A4 are inside those numbers.
- Overflow, clip, outside-the-frame and overlap scan: 0 findings, six frames, three themes (the injected-overlap proof is flagged, so the scan sees).
- `html.parser` balance: each new frame equals the frame it is cut from; the whole page is (13 bad, 21 open) before and after.
- Existing sections byte-identical: yes (page minus the six sections, six TOC links and the count equals origin/main).
- Idempotence: second exec prints "already applied", 648 screens both times; a rebuild gives the same bytes.

## Not verified

- No app run: the app was read by `git show`, tests read, not run.
- Native time field look, the shared toast's real look and the real service's messages were read from code, not seen.
- No DeepSeek call was made: this worker tier may not start CLI inference, so every frame was written through the kit.
