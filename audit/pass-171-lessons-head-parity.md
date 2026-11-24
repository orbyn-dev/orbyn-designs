# Pass 171: head, intro, banner, switch row and filters above the Lessons list match the app

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_171.py`, exec'd last by `kit/crew.py` (after pass 170). 17 sections change (9 `lessons-*`, 8 `kc9-skill-proposal-*`); 635 screens, ids, order, groups and titles unchanged, nothing removed. App read only with `git fetch -q` then `git show origin/main:web/src/features/crew/lessons/LessonsList.tsx` (and `lessons.css`, `ProjectChip` in `escape/live/parts.tsx`, `ui/controls.tsx`) on `repo/orbyn-engineering` at origin/main 441304279 (HEAD never moved). Tests read, not run.

## One helper
`_top171` builds the block for every frame: head, intro, banner, switch row, filters. The eight kc9 frames and the nine lessons-list family frames are read, rebuilt by it and written back. For the nine lessons-* frames the script asserts the helper's output equals what pass 169 drew, apart from the two changes below, so the families cannot drift. Pass 169's choice is kept: the head carries the design's own "Sample data" tag beside "This device only".

## What the app draws, and what changed
| Part | App (LessonsList.tsx) | kc9 frames before | Now |
|---|---|---|---|
| Head | `Lessons`, Preview, This device only, project chip, in one row | "Crew › Lessons" title, then a tags row | one row, as lessons-list |
| Banner | column, bold title, sentence, no icon | row with an info icon | column, no icon |
| Filters | two chips (All lessons, Hidden (over 50) · N) | segmented `segx` radio group | two chips |
| Add a lesson | `Button tone="primary"`, no icon | plus icon | no icon (also in the 7 lessons-* frames that had it) |
| Intro, switch row | same words | same | same; intro now has the app's class `lsintro` (no pixel change) |
| Narrow | container query max-width 460px takes `Add a lesson`'s auto margin off | auto margin | `lsadd nr`, margin 0, in lessons-list-narrow and kc9-card-narrow |

Not changed: the words of intro, banner and switch row (already the app's), the "Sample data" tag (design's own), the project chip with its chevron (the app draws the chevron when two or more projects exist, as in every frame), KC9 content, the Beta line and the caveat sentence (asserted present and unchanged).

## Pictures
- Visibly changed: 15 (all 8 kc9 frames; lessons-list, -use-off, -hidden, -empty, -deleted-undo, -deleted, -list-narrow lose the plus icon).
- Markup only, pixel-identical Light, Dark and Dim (checked against the old page): lessons-loading, lessons-error.
- kc9 stage heights are 18 px shorter (19 in -stale) because the new head is shorter, measured in headless Chrome: card 2164 to 2146, card-narrow 2193 to 2175, confirm 2164 to 2146, approved 1638 to 1620, dismiss-confirm 2164 to 2146, dismissed 1464 to 1446, stale 2160 to 2141, none 1464 to 1446. The dialog's scrim offset in -confirm and -dismiss-confirm moves 1300 to 1282 so the dialog covers the list where it did; the toast in -dismissed is bottom-anchored and follows.
- Captions: the eight kc9 captions replace "The head, the banner and the filters above the list are not part of this pass and are drawn as before." with what is drawn and which tests cover it (live.test.tsx: intro and banner words, the switch's PUT, the Hidden chip; the switch's sentence and the filters' look are asserted by no test), plus a Pass 171 note; the narrow one also says the Add margin is the app's container query and not claimed (no test names a width). The seven lessons-* captions with a visible change get a one-line Pass 171 note. No Planned pill is needed: every element drawn is built, none removed was a pill.

## Checks (CI off)
- Script asserts: head, intro, banner, switch row and filters found once per frame in either earlier markup; state (switch on or off, chip on, hidden count) read and rebuilt; app's intro, banner and switch words present; lessons-* output equals pass 169's; blocks of all 17 frames identical after state normalisation; no segx, no "Crew › Lessons", no plus icon left; html.parser balance of each new picture; captions have no raw angle bracket or bare ampersand, no stale phrase, keep the Beta line and caveat; all other 618 sections equal as data, titles and groups equal. Second exec in the same namespace prints "already applied"; sections and CSS unchanged. Two builds byte-identical.
- Diff against the old page: exactly 17 sections differ (15 caption and picture, 2 picture only), outside the sections only a CSS addition (`.lsintro`, `.lsadd.nr`).
- By eye: all 17 frames, Light, Dark and Dim, whole frame, fresh headless Chrome per theme, copy with `<meta charset="utf-8">`: half-scale triptychs of every frame, head crops old and new at full size for kc9-card and lessons-list. Nothing clipped, dialogs and toast clear of the heading, no overlap beyond the scrim case below.
- Contrast from rendered pixels (scratch copy of tools/frame-contrast-overlap.mjs at a 3600 px viewport): 1,612 text rects per theme, below 4.5: 0; lowest 5.58 Light, 6.13 Dark, 7.46 Dim. Clip 0, outside 0. Overlap: 16 in -confirm and 11 in -dismiss-confirm, dialog text over the list behind the scrim (same counts as pass 170). Injected-overlap proof fired (0 then 3). Covered text skipped: 176 in each of the two dialog frames.

## Not verified
- Not compared with the running app (web not built or run); tests read, not run.
- Whether a 640 px window is under the app's 460 px container breakpoint, so the narrow Add margin is by the code only.
- Pixel hashes of the other 618 sections were not recompared (equal as data; diff shows only the 17).
- In kc9-skill-proposal-approved the caption still has an older sentence "No switch is drawn." (KC9 content, not touched); the Lessons page switch row above the list is drawn there as in every frame.
- Fonts load from the network in headless Chrome. Not published.
