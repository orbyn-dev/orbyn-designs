# Pass 170: the lessons list embedded in the eight KC9 proposal frames, redrawn to the app

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_170.py`, exec'd last by `kit/crew.py` (after pass 169). 8 sections change; 635 screens, ids, order, groups and titles unchanged, nothing removed. App read only with `git fetch -q` then `git show origin/main:<path>` on `repo/orbyn-engineering` at origin/main ab1c3ba5f (HEAD never moved). Tests read, not run.

## What changed
Frames: kc9-skill-proposal-card, -card-narrow, -confirm, -approved, -dismiss-confirm, -dismissed, -stale, -none (the ones pass 169 left on the old table).
- The two groups are drawn as `LessonsList.tsx` draws them, with the shared pass 169 helpers (`_row169`, `_group169`, `_rows_from_cards169`): heading with `N of 50` / `N of 20` and no Planned pill, the app's sentence, then one row per lesson (text, source, `Learned day`, used line, scope chip, Off chip, Open). The Learned from / Learned · used / Applies to table is gone, and in -card-narrow its cards (rows stack as in lessons-list-narrow). No ids line, no clock time.
- The group-full note and the "Workers run as you" line under the groups are gone (the list does not draw them), as in pass 169.
- Sample kept as the proposal's own, same lessons in the same order: three repeated failures behind redirect-checks, a revert, a correction, one Off lesson, two for all repositories. -stale keeps its second Off row (a lesson turned off, so 2 active now).
- -approved: the three lessons behind the new skill carry the green "Now a skill" chip with the skill's name, and the line "not used now, it is a skill". LessonRow draws both; no test asserts them on a list row (search of the web tests for "Now a skill": only SkillsPage.crew.test.tsx's page sentence). So each chip has a small Planned pill with a tip saying that, as the lead asked for this pass. Pass 169's own rule said a built-but-untested element gets a caption note and no pill; this pass follows the lead's instruction, one line to switch back.
- Captions: the sentence that called the list "the lessons-list design ... a small Planned pill on each of its two group headings ... no Learned from column" is replaced by what is drawn now, its test (live.test.tsx "groups the list by scope with its counts, and carries its intro and banner words") and what no test asserts; -card-narrow's "drawn here as cards, and is not claimed" is replaced by the stacking sentence (container query, no test names a width, Planned for the same reason as lessons-list-narrow); -approved gains the chip sentence; every caption ends with a Pass 170 note. The Beta line and the pass 167 caveat ("Web-built and web-tested; the proposal routes are not built yet, so it draws nothing on a real service.") are asserted present and unchanged.
- Pill tips: the group-heading pills (the only tips that described the table) are gone; the remaining pills (task ids under a lesson in the proposal card, the mute box, the toast) are about the proposal and are untouched.
- Stage heights: each frame's `.app` is as much shorter as the list got (measured in headless Chrome, Light): card 2440 to 2164, card-narrow 2440 to 2193, confirm 2440 to 2164, approved 1890 to 1638, dismiss-confirm 2440 to 2164, dismissed 1740 to 1464, stale 2460 to 2160, none 1740 to 1464. The margin under the page is as before, dialogs and toast keep their positions.
- Added CSS: `.lsskill` (the chip and name line, 2 rules, guarded so a second exec adds nothing).

## Not changed (as asked)
Head, intro, banner, switch row, filters, the Skill proposals section, the card, dialogs and toasts. Those above-the-list parts still use the earlier markup (e.g. the filter is the `segx` radio group, the banner keeps its icon), not pass 169's chips and icon-less banner; they look alike but are not the same markup as lessons-list. Worth one more pass if they should match exactly.

## Checks (CI off)
- Script asserts: 8 targets found once; each group heading and sentence are the expected ones; group counts equal rows drawn; old table, cards, group note and foot line gone; exactly 2 groups per frame; `Now a skill` chips 3 in -approved and 0 elsewhere; html.parser balance of each new picture; captions have no raw angle bracket or bare ampersand, no stale phrase, keep the Beta line and caveat; all other 627 sections equal as data, titles equal. Second exec in the same namespace prints "already applied", sections and CSS unchanged. Two builds byte-identical (md5 13fe5e36).
- Diff against the old page: exactly 8 sections differ, and outside the sections only the 254-byte CSS addition. html.parser: the 8 new sections unbalanced 0 (as before).
- By eye: all 8 frames, Light, Dark and Dim, whole frame, fresh headless Chrome per theme, copy with `<meta charset="utf-8">`: full size Light for -approved, -card-narrow and -confirm, half-scale Light/Dark/Dim side by side for all 8. Nothing clipped, toast and dialogs clear of the list, no overlap.
- Contrast from rendered pixels (scratch copy of tools/frame-contrast-overlap.mjs at a 2600 px viewport): 733 text rects per theme, below 4.5: 0; lowest 5.58 Light, 6.13 Dark, 7.46 Dim. Clip 0, outside 0. Overlap: 16 in -confirm and 11 in -dismiss-confirm, the dialog text over the list behind the scrim (as before, 22 and 11). Injected-overlap proof fired (0 then 2).

## Not verified
- Not compared with the running app (not built or run); tests read, not run.
- Text under the scrim in -confirm and -dismiss-confirm is skipped by the contrast tool (covered); 176 and 181 rects.
- Pixel hashes of the other 627 sections were not recompared (equal as data).
- Whether a 640 px window is under the app's 460 px container breakpoint.
- Fonts load from the network in headless Chrome. Not published.
