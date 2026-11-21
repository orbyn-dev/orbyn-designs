# Pass 39: Cursor threads (Engineer)

Script: `kit/fix_engineer_cursor_threads.py` (idempotent and all-or-none, counts asserted; second run prints "nothing to do" and leaves the file byte-identical). 10 new frames, 1061 to 1071 screens. Run on origin/main 6d073b85 (after #365, #367, #368). Nothing edited, nothing rebuilt.
Bytes outside the 10 new sections, their 10 TOC links and the screen count are identical to origin/main (removed exactly those and compared: equal).

## Sources (read only)
- orbyn-engineering origin/main `docs/engine-host-protocol.md` (Cursor is pooled in one host; a pooled Cursor host cannot carry a per-run prefix) and `docs/engine-run-contract.md`. Neither says anything about Supervised, Auto edits or a first-run notice: the texts are the lead's ruling of this task (final).
- Existing frames reused: `provider-picker(-narrow)` (thread header, composer, engine picker), `composer-menus(-engine)` (mode menu rows and wording), `enginehost-thread-send-disabled` (red line above the composer), `thread-details` (Details popover rows).
- Planned until Cursor SDK use is allowed.

## New frames (10)
`cursor-thread-mode-picker`, `-mode-picker-narrow` (a: Supervised and Auto edits dimmed and not pickable, the reason at the menu's foot); `-mode-refused`, `-mode-refused-narrow` (b: the same sentence as the red line above the composer, mode unchanged); `-first-run`, `-first-run-narrow` (c: exact text "Cursor does not ask before acting. Its own sandbox applies." with Continue / Choose another engine, Send dimmed, message kept in the box); `-first-run-engine`, `-first-run-engine-narrow` (Choose another engine: the engine picker opens with Cursor ticked); `-acknowledged` (after Continue: a normal thread, no repeat); `-acknowledged-details` (an Engine row in Details carries the notice in small type).
Narrow = the 640 px window of `provider-picker-narrow`. Acknowledged has no narrow twin: it is an ordinary thread.

## Views (by eye)
All 10 frames x Light, Dark, Dim = 30 images, one at a time, each from a fresh headless Chrome profile per theme (`tools/frame-pixels.mjs`), after the last edit. Defects found and fixed on the way: the mode menu and the engine picker covered the composer's text (lifted above the composer), the Cursor row of the picker was cut at the bottom (list taller). The four frames changed by those fixes were re-viewed in all three themes; the other six were rendered again and are byte-identical to the images viewed (`cmp`). After the rebase onto 6d073b85 all 10 sections are byte-identical to the viewed ones, so all 30 images are byte-identical to the viewed ones.
Not viewed in a browser: the description paragraphs above each stage, the TOC links, the screen count (read in the source).

## Contrast (rendered pixels)
Text rect background = modal pixel of the rect in the screenshot, foreground = computed colour; every text node of the 10 frames in each theme; texts dimmed on purpose (disabled rows, disabled Send, Grok row) skipped. Lowest: Light 5.34, Dark 5.69, Dim 6.18. Nothing below 4.5.

## Overflow, clip, overlap scan
Whole frame (`tools/codemode-scan.mjs`), 10 frames x 3 themes. Flags: none, except the two `first-run-engine` frames: the picker's own chip row scrolls sideways, its last row ("fx · Unmanaged") is cut at the bottom of its scrolling list, as in `provider-picker`; and `acknowledged-details`: the Details popover covers the sent message, as in `thread-details`. Proof the scan sees: a box injected over real text was flagged in every frame and theme (2 to 6 overlaps).

## Structure
html.parser depth tracking: 10 of 10 new sections balanced; section ids unique (1071); 10 TOC links added, none removed.

## Open questions
In the pull request body.
