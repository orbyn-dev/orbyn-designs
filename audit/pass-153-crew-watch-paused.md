# Pass 153: Crew watch-paused agrees with the paused frames (2026-11-24)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_153.py`, exec'd last by `kit/crew.py` (after pass 151). It changes 1 existing section (`watch-paused`: picture and caption) and adds none. Screens stay 633; ids, order and TOC unchanged. The frame stays Planned. Lead ruling: redraw `watch-paused` with the banner structure of `watch-paused-passing` / `-failing` / `-could-not-run` (pass 151).

## Before and after per id

| id | before | after |
|---|---|---|
| watch-paused | banner title “Paused: it is off”, three sentences (no check runs; last result failing since Fri 6 Nov at 15:04, raised then; the next check is compared with the last result, a change during the pause is acted on once); frame height 780 | banner title “Paused”, line “Last check Fri 6 Nov, 15:04: failing. Resume to check again.” (read together: “Paused. Last check Fri 6 Nov, 15:04: failing. Resume to check again.”); frame height 740. Caption: says the banner is the short one, ruled in pass 151 and drawn here since pass 153; the rules the long banner carried stay written in the caption; the no-last-result wording (“Paused. Not checked yet. Resume to check again.”) is stated, not drawn |
| watch-list | Docs links row: chip Paused, switch Off, “Last checked Fri 6 Nov, 15:04” | unchanged (no banner text; agrees with the frame) |
| watch-history | the history of Redirect tests, no paused watch or banner | unchanged |
| watch-paused-passing, -failing, -could-not-run | short banner | unchanged; byte-identical |

The sample of `watch-paused` is “Docs links”, turned off while failing: last check Fri 6 Nov, 15:04, exit 1, it had raised in Needs you. So the state word is “failing”, and the frame, the list row and the facts agree: facts “Last checked Fri 6 Nov, 15:04 · exit 1” and “Next check: None while it is off”; changes list the person’s turn-off over the raised failure. The case with no last result (“Not checked yet”) has no sample here; `watch-setup-saved` draws the Not checked yet state and no paused frame draws it. “Open the run” captions are untouched, and the Planned note stays.

## Evidence

- Script asserts every run: occurrence count of each replacement; all other 632 sections equal before and after; ids, groups, titles and order stable; balance of the changed stage not worse. Second exec: “already applied”; a second `kit/crew.py` run gives a byte-identical file.
- Bytes: with the `watch-paused` section replaced by a placeholder, the new HTML equals `origin/main` byte for byte; ids and TOC link count equal.
- By eye, whole frame, one image per theme, Light, Dark and Dim (fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`, after the final edit): no defect; the banner matches the one in `watch-paused-failing`; about 55 px of frame under the change list, as in the sibling frames.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy that parses `color(srgb)`, viewport height 2400): 65 text rects per theme, below 4.5: none; lowest 5.61 Light, 6.68 Dark, 7.46 Dim. Nothing skipped.
- Overflow, clip, outside, overlap: 0 in all three themes. Injected-overlap proof: 0 without, 3 with.
- No CI (off). Local checks only. Not verified: nothing run in the app (a design; the built page says something else, see pass 151).
