# Pass 96: unmanaged refusal card tint, and the Details Engine row for an unmanaged engine

Built on origin/main 36525de7 (designs, after #444) against app origin/main 0c5817adc (read only, `git show`) by `kit/fix_engineer_unmanaged_refusal_tint_details.py`. Four frames redrawn, one frame added (Beta), two captions updated. Idempotent (second run prints "already applied"). Screen count 1581 -> 1582.

## 1. Refusal card (ModeRefusedCard.tsx + cursorthread.css `.ct-notice`)
The card is the notice card's box: neutral selected tint (`--color-selected`), `CircleAlert` icon in the text colour, a `<strong>` title at weight 600 in the text colour, 10 px between icon and body and between the body's lines, the quiet line in `--color-muted`, `role="group"` with an aria-label. The frames drew a red tint, a red title at weight 500, an octagon icon, 8 px / 4 px gaps, 6 px above the buttons and `role="alert"`.
Redrawn in unmanaged-thread-mode-refused, -narrow, unmanaged-thread-mode-refused-auto-edits, -narrow (Light, Dark, Dim through the frame's own tokens `--sel`, `--t1`, `--t3`). The caption note "Look, not behaviour: this frame tints the card red..." is removed from all four. Beyond tint and weight I also matched the icon glyph, the gaps and the role, because they are the same component read from the same file; they are one place in the script (`card`) if you want them back.
Not touched: cursor-thread-mode-refused (Cursor) still draws the red card and has no note; same drift, outside the four frames asked for.

## 2. New frame unmanaged-thread-details (Beta), after unmanaged-thread-mode-refused-auto-edits-narrow
What the app draws for a managed:false ACP thread (DetailsPopover.tsx, EngineNote.tsx, DetailRows.tsx, thread-panels.css): the same Engine row every thread has, between the other rows and Open in an outside editor: label Engine, the engine name in the row's own ink, one note line under it: the model name until the project answered the notice, then "Orbyn cannot ask before Kiro acts." (unmanaged.ts). No approvals, mode or access row exists in Details. The notice client now uses the real routes (5f259dc23), the notice exists for Kiro (#1205).
Drawn: thread header with Details open, Branch, Changes, Engine (Kiro + the sentence), Open in an outside editor (as in thread-details), the composer with the model pick and its Unmanaged label, no mode pick, and the Unmanaged context row (as unmanaged-thread-first-run). Every piece is built, so Beta.
Differences from cursor-thread-acknowledged-details (Planned, Cursor, behind a flag): the name is plain ink (the app passes a plain string, not `t2`), the note is the popover's one-line `small`, no mode pick.
The popover clips that line at 190 px with an ellipsis (no tooltip): measured 172.6 px in Geist 11 px, so Kiro's sentence reads in full. Cursor's sentence (298 px) would be clipped in the app; cursor-thread-acknowledged-details wraps it (white-space:normal). Drift, not changed.
unmanaged-thread-first-run and -narrow: the clause "no frame draws that row for an unmanaged engine yet" now names the new frame. Pictures identical.

## Checks (CI off, temporary)
- Script: counts asserted per card and caption, second run no-op, bytes outside the four cards, two captions, new section, new TOC link and screen count identical, every old section id and TOC anchor stable and in order, new id directly after the narrow auto-edits frame in both the page and the TOC.
- By eye (fresh headless Chrome per theme through tools/frame-pixels.mjs, one image at a time, from a copy with `<meta charset="utf-8">`, after the final script run; the stage HTML of the five frames is byte-identical to the viewed render): 5 pictures x Light, Dark, Dim = 15 images.
- Contrast (tools/frame-contrast-overlap.mjs, scratch copy patched for `color(srgb)` and a 2400 x 2400 viewport; the stock 1000 px height left the lower half of each frame outside elementFromPoint, so I raised it): 173 text rects per theme, none skipped except one covered by the popover, min contrast 5.34 Light, 5.69 Dark, 6.18 Dim. The tool measures the pixels behind the text from a text-transparent screenshot, so semi-transparent surfaces are real rendered pixels: card background 238 Light, 31 Dark, 40 Dim; lowest card text is the quiet line, 5.49 Light, 6.37 Dark, 6.92 Dim; title and sentence 16.01 / 14.67 / 12.68; the new Engine note 5.74 / 6.87 / 7.89.
- Overflow, clip and overlap: no clip, no outside-frame element in any of the five. One overlap flagged in unmanaged-thread-details: the user message "Run the redirect tests." sits under the opaque Details popover, as in cursor-thread-acknowledged-details (a popover over the thread is how the app draws it). Injected overlap flagged (0 without, 2 with).
- html.parser: the five sections and the two first-run captions' sections balance (0 errors, empty stack).

## Questions
- cursor-thread-mode-refused (Cursor) has the same red card: redraw it too in a follow-up?
- The Cursor Engine-row note would be clipped to 190 px in the app (298 px sentence): should the app wrap it, or the frame show the clip?
- Radius: the frame cards use 12 px, `.ct-notice` uses `--radius-xl` (16 px in tokens.css). Not changed here; the notice card has the same difference.
