# Pass 40: Cursor threads, the lead's final rulings (Engineer)

Script: `kit/fix_engineer_cursor_threads_rulings.py` (update mode: rebuilds the 10 merged `cursor-thread-*` frames in place under the same ids, adds 5; idempotent, all-or-none, counts asserted; second run prints "nothing to do" and leaves the file byte-identical). Run on origin/main 94c6804e. 1071 to 1076 screens. Bytes outside the 15 frames, their TOC links and the screen count are identical to origin/main (the 10 rebuilt sections swapped back and the 5 new ones removed gives origin/main exactly).
Planned until Cursor SDK use is allowed.

## Rulings drawn
1. One mode: the pick reads "No approvals (Cursor)", dimmed, with a one-line reason as tooltip ("Cursor does not ask before acting, so this thread has one mode."). No Auto, no Full access. All Cursor frames carry the pick.
2. A saved or default Supervised or Auto edits meets a Cursor thread: the core refuses to start; inline card above the composer, "Run this thread without approvals" (this thread only; the card says Orbyn does not remember it) and "Choose another engine" (opens the picker).
3. First-run notice: once per project (frame text); exact text unchanged.
4. Engine row in Details for every engine.

## Frames
Rebuilt (10, ids unchanged): `cursor-thread-mode-picker(-narrow)` (now the disabled pick and its reason), `-mode-refused(-narrow)` (now the Supervised refusal card), `-first-run(-narrow)`, `-first-run-engine(-narrow)`, `-acknowledged`, `-acknowledged-details` (Engine row for every engine). New (5): `-mode-refused-auto-edits(-narrow)`, `-refused-engine(-narrow)`, `-details-other-engine`. Five TOC titles changed.

## Views (by eye)
All 15 frames x Light, Dark, Dim = 45 images, one at a time, fresh headless Chrome profile per theme, after the last structural edit. The only edit after viewing is the description of the narrow refusal frames (text above the stage); the 45 stage images were rendered again and are byte-identical (`cmp`). None of the 10 rebuilt frames is pixel-identical to the merged one (the mode pick changed in every composer), so all were viewed in full.
Not viewed in a browser: description paragraphs, TOC links, screen count.

## Contrast (rendered pixels)
Every text node of the 15 frames per theme; texts dimmed on purpose (disabled mode pick, disabled Send, Grok row) skipped. Lowest: Light 5.34, Dark 5.31, Dim 5.51; nothing below 4.5.

## Overflow, clip, overlap scan
Whole frame, 15 frames x 3 themes, injected-overlap proof; Flags only in the four picker frames (`refused-engine`, `first-run-engine`, each with its narrow twin) and the two Details frames; injected overlap flagged in 45 of 45 runs. Same exceptions as pass 39 (the picker's own clipped last row and chip scroll; the Details popover over the sent message).

## Structure
html.parser depth tracking: 15 of 15 balanced; ids unique (1076).
