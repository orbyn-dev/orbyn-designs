# Pass 199: the phone issue page matches the built page

Built by `kit/fix_engineer_pass_199.py` (standalone like passes 193 and 196: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed section identical, TOC untouched, section ids and order stable, `html.parser` balance checked). The big HTML was never hand-edited. App read at `origin/main d912c99c5` with `git fetch` and `git show` only; tests read, not run.

## t3gap-issue-detail-phone (stays Planned)

| was | now (IssueDetail.tsx, LinkedThreadsChip.tsx, PageBar.tsx, issues.css, IssueDetail.test.tsx) |
|---|---|
| title and "#412 · GitHub" with an Open pill; no back arrow, no chip | phone bar: back arrow (NarrowBack, "Back to Issues"), title, "#412 · GitHub · scope" with the state; chip "Linked from 2 threads" on the second phone only (no chip with nothing linked) |
| no Open on GitHub or Start a thread row | the row, as issues-detail-built draws it |
| Repository row in Facts; no State, Tracker, Host, Author, Opened, Updated | Facts as built: State, Tracker, Host (two rows), Author, Assignees, Labels, Opened, Updated; no Repository |
| first phone: "No thread is linked to this issue." and Link only | built text "No thread is linked to this issue yet." and both buttons |
| second phone: card titled "Linked from 2 threads", dividers, Running as a right-hand tag, Link only | chip in the bar; card "Linked threads", three-line rows, both buttons |

The old phones skipped the page around the cards; both now draw the whole page top to the Linked threads card (description with its pencil, then Facts). The first phone has nothing linked, the second has two threads. No failure is drawn (so no Retry to redraw) and no pull request is linked (the card is drawn in t3gap-issue-linked-phone).

## Status: Planned, rechecked

- Cards, chip and Facts rows are built and named by IssueDetail.test.tsx ("lists the linked threads, counts them in the header and offers to start or link another", "says nothing is linked yet, draws no header chip and offers the two actions", "shows the host the tracker reports in the Facts, as text").
- No web test opens the issue page at phone width: `web/e2e/real/issues-page.spec.ts` lists "phone width" under "Not covered"; `IssueDetail.test.tsx` has no width or layout case; the one phone-width check in `thread-issue-links.spec.ts` (420 px) opens the thread page's Issues chip. The single column (`.iss-cols`, max-width 760px, padding 16) is CSS only; the arrow-for-link swap (`NarrowBack`, `useLayoutWidth() === "phone"`) is untested here. So Planned, as pass 193 found.

## Frames checked

Rendered with `tools/frame-pixels.mjs`, scanned with `tools/frame-contrast-overlap.mjs` (a 2600 px-tall window; scratch copy with `<meta charset="utf-8">`) in Light, Dark and Dim.

- Viewed by eye (Read on the PNG): Light, Dark and Dim.
- Contrast: no text under 4.5 in this frame (run minimum over the frame and issues-detail-built: 5.34 Light, 6.03 Dark, 6.50 Dim). Injected-overlap proof flagged.
- Overflow, clip, overlap: none outside the frame. The scan lists the ellipsized title and sub line as "clip" (intended: the app ellipsizes them) and four overlaps between the sub line's full-width text rect and its neighbour; by eye the ellipsis is drawn and nothing overlaps.

## Not verified, and left alone

- The app was read from source, not run at 390 px. The app puts the title and the sub line in one nowrap row (thread.css `.crumbs`) that ellipsizes both; the frame stacks them on two lines, as the file's other phone pages do. Where the bar wraps the chip under the title is not measured. The caption says both.
- The open-state glyph is the design sprite's circle (the State row's); the app's IssueGlyph was not compared.
- Comments and the comment box (between the description and Facts), the Linked pull requests card and the chip's bottom sheet are not drawn; the caption names them.
- Sprite has no per-state pull request glyphs (no pull request is drawn here).
