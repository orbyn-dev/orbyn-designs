# Pass 174: KC10 "not asked yet" settings state, and one stale caption

## Frames
- `kc10-notify-settings-not-asked` (new, after `kc10-notify-settings-denied-narrow`, TOC "(Planned)"): the `kc10-notify-settings` page with the switch on and one muted line (info icon, no box, no button) for notification permission "default": "Not asked yet. Choose Notifications or Both in Settings › General to allow it." Crew asks for no permission; Settings › General is the one place that does. The stage differs from `kc10-notify-settings` by the status line only (icon and words; asserted).
- `kc4-low-disk-background-run` (caption only): the sentence "The page has no run detail view to draw" now points to `background-run-detail` and says it is Planned. Stage bytes identical (asserted and re-checked against HEAD).

## Label judgement (app read at origin/main cfc2f442b, never moved HEAD)
- The premise "nothing under web/ calls POST /api/crew/needs-you/notify" is out of date: web PR 20b775547 merged. `useCrewNotifications.ts` calls it (mounted once in `Shell.tsx`); `notify.test.tsx` covers one card per wait, the grouped card, claimed-only cards, and no card when the permission is "denied", Thread notifications is off or the window is focused. No test sets the permission to "default".
- But no screen draws the Settings › Crew "Device notifications" row: `crewNotifications` is a saved preference (default on) that nothing in Settings sets, and nothing draws a permission status line. So this frame stays Planned and nothing in it is Beta. The new caption says so.
- Not changed, flagged: the 18 older `kc10-notify-*` captions (pass 165) still say nothing in web/ calls the route and "today no Crew item raises a system notification". Both are now stale; the new caption says it supersedes them. Left for a sweep owner (out of this brief's scope).

## Who did what
- DeepSeek (dsh-ask.sh --write, 1 call, no 429): drafted all of `kit/fix_crew_pass_174.py` from my spec (verbatim strings, replacement targets, asserts), and ran it twice (second run printed "already applied").
- Claude agent review, line by line: kept the code, asserts, ordering, stage derivation, group lookup and the kc4 replacement as drafted; checked the docstring group name against the built page ("34. Device notifications", correct); changed one phrase in the caption ("and no longer Planned" became "(the card frames are not re-judged in this pass)", because this pass does not re-judge the card frames); wired the exec line last in `kit/crew.py`.

## Checks (local; CI off)
- `python3 kit/crew.py` twice: identical output, 640 screens; only `kc10-notify-settings-not-asked` added, only `kc4-low-disk-background-run` changed, its stage identical; ids stable.
- html.parser tag balance of the new section: clean.
- By eye, whole frame, Light/Dark/Dim, fresh headless Chrome per theme, copy with `<meta charset="utf-8">`: status line sits under the switch like its siblings, nothing clipped.
- Contrast from rendered pixels, every text node: minimum 5.64 (Light), 6.67 (Dark), 7.43 (Dim); none below 4.5.
- Overflow/clip scan of the frame: none.
