# Pass 193: the three linked frames match the built page

Built by `kit/fix_engineer_pass_193.py` (standalone like passes 188 and 189: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections and the TOC identical, section ids and order stable, `html.parser` balance checked). The big HTML was never hand-edited. `dsh-ask.sh` was not used. App read at `origin/main f63ae575f` with `git fetch` and `git show` only; tests read, not run.

## Differences fixed (frames t3gap-issue-linked-items, -many, -phone)

| # | was | built (IssueDetail.tsx, LinkedThreadsChip.tsx, issues.css) | action |
|---|---|---|---|
| 1 | thread card titled "Linked from N threads" | card h2 is "Linked threads"; only the header chip says "Linked from N threads" (link icon, "Linked from 1 thread" for one) | card retitled; header chip redrawn; the header's "Link to thread" and "Refresh issue" buttons and its "Open on GitHub" removed (the app's PageBar carries only the chip) |
| 2 | pull request number at the right of the title | `.iss-pr-sub`: number first, then repository, "Closes this issue", checks; state is a quiet word, not a pill; no row dividers or dots | number first, state word, gap layout; titles wrap |
| 3 | no Start button anywhere | card ends with "Start a thread from this issue" and "Link to a thread…"; the left column has Open on GitHub and the primary "Start a thread" | both drawn as built (the brief's "drop unless the app has it": the app has both) |
| 4 | thread rows: title with Running at the right, engine line | three lines: title, Running or the age, engine and branch (`.iss-threads a` is a column) | redrawn |
| 5 | Facts card has a Repository row | none (the Facts function in IssueDetail.tsx, rows: State, Tracker, Host, Author, Assignees, Labels, Opened, Closed, Updated) | row removed |
| 6 | read-failure card: red alert icon, no buttons | quiet text, plain Retry, then the two card buttons | redrawn (phone, second screen) |

## Status (Beta only where web draws it and a named web test covers it)

- -items: Planned -> Beta. Tests named in the caption: "lists the linked pull requests the tracker reports: state, title, number, repository and whether it closes the issue", "lists the linked threads, counts them in the header and offers to start or link another", "opens the served linked threads from the header chip, read only, and follows one to its thread".
- -many: Planned -> Beta. Tests named: "keeps the tracker's order for linked pull requests", "counts and lists every linked thread the issue's read carries, in its order", "keeps a linked thread the app has not loaded in the count and opens it by its id", "caps a pull request's title and repository so one long word cannot take the card over". The old claims "oldest link first" and "nothing is cut off by scrolling" were dropped: no test covers the card's thread order, and the card lists only threads the app has loaded.
- -phone: stays Planned. The single column is the `@media` rule `.iss-cols` in issues.css; no web test opens the issue page at phone width (thread-issue-links.spec.ts covers the header chip as a sheet only). Its two cards and the failure card are test-covered ("says the thread links could not be read, offers Retry, and keeps the facts and the pull requests"). The frame draws only the two cards and the caption says so.
- TOC: "(Planned)" dropped for items and many; phone keeps it. issue-linked-pr-checks: one sentence about the earlier frames rewritten.

## Frames checked

Rendered whole with `tools/frame-pixels.mjs` and scanned with `tools/frame-contrast-overlap.mjs` (fresh headless Chrome per theme, scratch copy with `<meta charset="utf-8">`) in Light, Dark and Dim: the three frames plus issue-linked-pr-checks (caption only).

- Contrast: min 5.34 (Light), 5.20 (Dark), 5.63 (Dim); none under 4.5. The minimum is in the untouched checks frame or the "Beta" chip, not in the new rows.
- Overflow, clip, overlap: none in the three frames in any theme; injected-overlap proof flagged. issue-linked-pr-checks reports its screen-reader-only "Checks" spans as clipped (intended, untouched).
- Viewed by eye (Read on the PNG): items in Light and Dim, many in Light and Dark, phone in Light and Dim. Not viewed by eye: items Dark, many Dim, phone Dark (covered by the scans only).

## Not verified, and left alone

- Nothing run against a real tracker or the running app; the app was read from source only.
- The design sprite has one pull request icon; the app draws a different glyph per state (open, draft, merged, closed). Said in the captions.
- issue-linked-pr-checks, issues-detail-built and t3gap-issue-detail-no-thread, -linked-empty and -linked-error still draw the older idiom (dots between the second-line items, row dividers, a state pill, a red alert icon, a Repository row in some). Not changed here; a follow-up pass can bring them to the same page.
- The phone header chip as a sheet is not drawn.
