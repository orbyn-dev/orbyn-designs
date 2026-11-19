# Pass 28: run-failure and background-stopped frames follow the built app (#732, #730)

Source: `audit/live-732-730-diff.md` (app orbyn-engineering main 17a63945). The code decided; app code read only (`git show origin/main:<path>`). Kit: `kit/fix_engineer_run_failure_built.py` (old-to-new edits, counts asserted, second run says "no change", bytes outside the changed and new sections identical, every changed section balanced by html.parser depth tracking).

## What the code says
- Resend: `ResendButton` is `<Button small tone="quiet">`, RotateCcw 12 before the label. `.btn`: 13 px, weight 500, gap 6, border 1px (transparent when quiet), radius 9; `.btn-small`: 28 px, padding 0 10px. So the icon sits 11 px in from the message text.
- Run card icon: OctagonAlert 16. Red line icon: CircleAlert 14. Red line has no Retry for the two resend failures; no code pill.
- Stopped section: `.stop-mark` line plus `.stopped-row` rows; no pill, no action. Frames already matched; only the Planned pills and sentences go.
- Panel: `panelOverlays` is true for small (600 to 899) and medium (900 to 1159). It docks only from 1160. So at 800 the app overlays the panel; the narrow frames keep the docked geometry and now say so.
- @ menu (#730): rows are `@` + mono name (match weight 500) and detail "Thread" for a thread row, none for a file; files first, then threads (same project, not this one, not archived, title contains the query), at most 6 rows; no group headings, no icons, no "changed" tag; files ranked by match (`git ls-files`), not recent/changed. "3h" is not shown anywhere.
- Picked thread: becomes a chip (`ComposerChipShelf`: MessageSquare 12, title, "Copy", X; 24 px row, 6 px radius, chip fill, 12 px) above the textarea; its @text leaves the draft; send starts with `Thread: [title](orbyn://thread/id)`. "Copy all" only with more than one chip.

## Changed (9) and new (1)
Changed: thread-run-no-reply, thread-run-session-lost, thread-background-stopped, thread-background-stopped-many, the four -narrow variants, x-chat-mention. New: x-chat-mention-thread-chip (no -narrow: x-chat-mention has none). Footer count 903 to 904.
- 8 frames: Planned pills gone, descriptions say Built (#732); Resend, octagon and circle icons as the app draws them (inline SVG, the page's sprite is untouched); narrow descriptions say the app overlays the panel at 800 px.
- x-chat-mention: menu redrawn as built (no headings, no icons, no "changed", "Thread" detail, menu inset 8 px and as wide as the composer, the thread row is a thread whose title matches "redir"). Planned, in the text only: folders, recent and changed first, "changed" tag, group headings, row icons.
- New frame: composer with the picked thread chip and "Also check " left in the text.

## Not drawn (app differences, per ruling)
Workflow stopped gets a "Background task" row in the app; a Codex subagent reads "Background task" instead of "Subagent". Frames stay as ruled.

## Views seen (fresh headless Chrome profile per image, one at a time, after the last edit)
All 10 frames in Light, Dark and Dim (30 images). Seen: complete frames, no clipping, Resend under the message text with the arrow 11 px in, octagon on the card, circle on the red line, section line without pill, ellipsis on the long row (wide and narrow), chip row inside the composer above "Also check", menu above the composer. The first x-chat-mention shot had the menu detached from the composer (old left 22 px, 360 px); redone with left 36 px, width 484 px and re-seen in all three themes.

## Contrast (rendered colours, composited over ancestor backgrounds, headless Chrome, 3 themes)
Lowest text in any changed frame: 4.76 Light (the sidebar "failed" badge, unchanged), 5.19 Dark, 5.36 Dim. Named: Run failed 5.45 / 5.27 / 5.44; Resend 16.9 / 16.2 / 13.6; chip title 17.1 / 16.0 / 14.0; Copy 5.61 / 6.68 / 7.44; menu detail "Thread" 5.74 / 6.87 / 7.89; stopped line 5.74 / 6.87 / 7.89; "Background task" 10.0 / 10.8 / 11.2. Icons (stroke) all at or above 3.2 (Light), 3.95 (Dark), 5.0 (Dim).

## Overflow, clip and overlap scan
Per frame and theme: text nodes not nested in each other whose boxes intersect, text clipped without an ellipsis, text outside the window. Result: none. One flag in the three narrow stopped-one frames, "· Review every caller of after...": the text range of the ellipsised row is wider than its box (it is clipped with an ellipsis, seen by eye). Proof the scan can fail: a text span injected over the real first alert/line/composer text in each frame was flagged in all 30 runs.
