# Pass 173: a run's own page, and the "Could not start" change row

All Planned until Eng 2's service PR merges. App read only via `git show origin/main:<path>` (280b55cf7): `backgroundModel.ts` (runRow, state and reason words), `Background.tsx` (Runs), `WatchPanel.tsx`/`watchModel.ts` (page and change rows), `background_listeners.rs`.

## Frames
- `background-run-detail` (new, after `background-runs`, TOC "(Planned)"): eight rows only (Watch, Template, Ran at = started_at, Ended, State, Spent against budget, Review waiting, Crew id). No log, tail, button or cost. Chip and spend words are the Recent runs table's.
- `watch-failing-template` (changed): the Fri 6 Nov 09:02 row now reads "Could not start Fix failing CI: No engine is set up for this template. Choose one in Settings." with a Planned pill and a muted line that the Needs you row stays raised. Caption: stale clause "Gone because the app draws neither ... the row Could not start" replaced, pass 173 note appended.
- `watch-could-not-start-reasons` (new, after `watch-failing-template`): the seven fixed sentences (disk_low, no_engine, folder_untrusted, run_in_progress, not_allowed, crew_gone, refused) as history rows.

Kit: `kit/fix_crew_pass_173.py`, wired last in `kit/crew.py`, idempotent, ids stable (2 added, none moved), no other section changed (asserted).

## Who did what
- DeepSeek (dsh-ask.sh --write, 1 call, no 429): drafted all of `kit/fix_crew_pass_173.py` from my spec and the one `crew.py` exec line; ran it twice (identical output) and a tag-balance check. It escaped `<template>`/`<sentence>` as `&lt;`/`&gt;` in the caption on its own (correct: raw `<template>` swallows the page).
- Review, line by line against the spec and the rendered pictures (Claude agent):
  - changed: the Planned pill in the Fri 6 Nov cell moved before the muted line (it dropped to its own, misaligned line);
  - changed: frame A height 640 to 500 px (a third of the frame was empty);
  - kept as drafted: shell reuse from `watch-failing-template`, all rows, captions, order, assertions.

## Checks (local; CI off)
By eye, whole frame, Light/Dark/Dim, fresh headless Chrome per theme, `<meta charset="utf-8">`; text contrast from rendered pixels at least 4.5 everywhere (none below); overflow/clip scan clean; text-overlap scan: one false positive (a wrapped cell's range box includes the pill that sits on its last line; seen fine by eye); `html.parser` balanced for the 3 sections; second kit run leaves the artifact byte-identical.

## Open, not changed (other frames)
- `kc4-low-disk-background-run` caption says "The page has no run detail view to draw"; `background-run-detail` now draws one (Planned). Left for the owner of that frame.
- The sample run is Stopped · Budget; the not-started variant (reason_code, e.g. Not started · Disk) is described in the caption and not drawn.
- `watch-history` and the Beta frames are untouched.
- Whether the page shows the crew id as a mono value is my reading of "crew_id" in the read; drop the row if Eng 2 does not show it.
