# Pass 50: merge dialog as built, and the pull list at 800, 700, 640 and 580 px

Built on origin/main 43fa8367 (after #392) by `kit/fix_engineer_pr_merge_columns.py` (frames in `kit/pr_merge_columns_frames.py`). Idempotent: a second run is a no-op. 9 new ids; 5 existing frames edited; screens 1293 to 1302. App issue #1068 (deferred items 2 and 4), merged PR #1069 on app main e5592590.

## What the code says
- `MergeDialog.tsx`: title, one line "Squash and merge #N into main.", a Merge method select only when the method is not fixed (list row, side panel; the detail page has the merge menu choose it), a Commit message textarea (4 rows, prefilled with the pull request description, hidden for Rebase), checkboxes Merge when checks pass and Delete the branch, a switch Remove agent credits with a hint, an inline red error, footer Cancel (has focus) and Merge (Enable auto-merge when the first checkbox is on). While it runs Merge is busy and Cancel and Escape are off; the fields stay editable.
- The message is a body only: `MergePull` has an optional `subject` and the client never sends it, so the forge writes the subject. The old frame drew a one-line "Title (#N)" message and no checkboxes.
- The merge menu (`MergeRow`) has the three methods plus Merge when checks pass and Delete branch after merge. They are plain `selected` items, not `keepOpen`: no check, no switch, the chosen row is in full ink, and a choice closes the menu. The old frame drew a check and two switches.
- The same two options are in both the menu and the dialog. On the page the dialog starts from the menu's values and does not write back; a merge remembers Delete the branch per project.
- Remove agent credits starts off in the dialog, but the service ORs in the account setting `remove_agent_credits_on_merge` (`merge_project_pull`), so credits can be stripped with the switch off. The old note said the switch default comes from Settings; it does not show it.
- List columns (`pulls.css`): wide tracks 24 · title · 190 · 140 · 170 · 56 · 50; container queries at 759 (Updated), 699 (Comments), 639 (Checks icon, Reviewers 96, Your review 130) and 579 (Reviewers). The list reads its own width: window minus 56, and minus the 224 sidebar from 900 px (docked; a drawer below). Under 600 px a media query shows phone rows (18 · title · 14 · actions, no header).
- Measured: with those tracks the title is 96 px at 800 and 64 px at 700 of window.

## Frames
- Dialog: `pr-detail-merge-dialog` (changed), `-auto`, `-rebase`, `-busy`, `-error`, and `pr-list-merge-dialog` (select shown; loading and "Couldn't load details." are in the note, not drawn).
- `pr-detail-merge-menu` (changed to the code), `pr-detail-merge-stale` untouched.
- Columns: `pr-list-narrow-800` (Updated, Comments gone; Checks word 132, Reviewers 118, Your review 130), `-700` (Checks icon 36, Reviewers 96, Your review 130), `-640` (Reviewers gone), `-580` (phone rows). The ladder table is in each narrow frame, and in `pr-list-narrow-900`.
- Text only: `pr-list-narrow-900` (note: the old note said below 720 px is phone cards and drops start below 1000 px), `pr-tb-narrow`, `pr-row-actions-hover`.

## Decisions (the code does not decide)
- Hide order, lowest value first: Updated, Comments, Checks word to icon with Reviewers 96, Reviewers. Title and state, the number line and the Checks icon stay longest; Your review outlasts Reviewers because it asks something of the person.
- Tracks use the existing wide frames (132 · 118 · 130 · 44 · 44), not the code's 190 · 140 · 170 · 56 · 50.
- Steps at list widths 820, 760, 710 and 590 px (queries at 819, 759, 709, 589), each keeping the title at least about 245 px. Windows: 800 is the Comments-gone step, 700 the icon step, 640 the Reviewers-gone step, 580 the phone list. Window ranges for docked and drawer sidebars are in the table.

## Open questions
- Menu and dialog both offer Merge when checks pass and Delete the branch. Keep both, or one place? The menu shows no on/off mark as built.
- The dialog's credits switch reads off while the setting may strip anyway.
- The service accepts a subject; the dialog sends none. Show it read-only?
- 580 px: Your review is not shown, so a review asked of you is invisible in the list. Phone frames still draw a checks line (issue item 3).
- The code's wide tracks differ from the frames' (190 · 140 · 170 · 56 · 50 against 132 · 118 · 130 · 44 · 44).
- At 900 px the docked sidebar takes 224 px back, so a window of 899 shows more columns than 900.

## Checks
- Rebuild: second run no-op; sections outside the 5 edited and 9 new ones identical to origin/main; text outside sections identical except the 9 TOC links and the screen count. Each changed or new section has equal div open and close counts. No unclosed tags on the new sections (html.parser).
- By eye: 12 frames x Light, Dark, Dim (36 images), one at a time, each after the last edit that touched it. Defects found and fixed: commit message text clipped at the field's fourth row; rebase frame still named Squash behind the dialog; the 580 frame had two refresh buttons, "Filters · 2" with unfiltered rows, and a hard fade block at the right edge in Dark (`.hsw` fades to the sidebar colour); app frames too tall for their content.
- Scripted (not a substitute): contrast from rendered pixels on all 12 frames: min 5.38 Light, 5.20 Dark, 5.63 Dim, none below 4.5 (312 text runs behind the scrim or menu are skipped, as covered). Inside the dialogs: 0 overlap, 0 clip, the commit message field fits its text; an injected overlap on the dialog title is flagged (0 without, 1 with). The whole-frame overlap scan counts the page text behind each dialog (7 to 12 hits, the old dialog frame had 1 because it was shorter); the narrow frames show the title against its state pill (1, as on `pr-list-narrow-900` before) and the intended ellipsis clips. Measured track widths in the narrow frames equal the table (title 283, 301, 349 against 284, 302, 350: the 1 px is the window border), no cell outside its row, no horizontal overflow.
- CI is off (temporary): local checks only.
