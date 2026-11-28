# Pass 196: the linked sibling frames match the built page

Built by `kit/fix_engineer_pass_196.py` (standalone like passes 188, 189 and 193: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections identical, TOC untouched, section ids and order stable, `html.parser` balance checked). The big HTML was never hand-edited. App read at `origin/main 7ee25e61f` with `git fetch` and `git show` only; tests read, not run.

## The five frames (all stay Beta; each caption names its web test)

| frame | was | now (IssueDetail.tsx, LinkedThreadsChip.tsx, links.ts, issues.css) |
|---|---|---|
| issue-linked-pr-checks | dots between items, row dividers, state pill, one-line ellipsis rows, one thread row with Running at the right, no chip, one button | rows as `.iss-pr-line` / `.iss-pr-sub`: number first, state a quiet word, no dividers or dots, titles wrap, checks end the line (all seven check states kept); chip "Linked from 1 thread"; three-line thread row; both card buttons |
| issues-detail-built | same thread card and no chip | chip, three-line row, both buttons; caption sentence updated |
| t3gap-issue-detail-no-thread | Activity list and a Planned comment box (the app has neither; the comment box is built, #1633), "Linked from 0 threads" chip with refresh and link buttons, Repository row, "No thread is linked to this issue." | the built page of issues-detail-built with nothing linked: no chip, built empty text "No thread is linked to this issue yet.", both buttons, no Repository row |
| t3gap-issue-linked-empty | same header buttons, Repository row, only Link to a thread… | no chip; Open on GitHub and Start a thread in the left column; both card buttons; no Repository row |
| t3gap-issue-linked-error | red alert icon, no chip, no pull request card, only Retry with refresh icon | chip "Linked from 1 thread" and the Linked pull requests card stay (IssueDetail.test.tsx: the header still counts, the facts and pull requests stay); quiet text, plain Retry, then both buttons |

Also, per the coordinator (Eng 1 confirmed both buttons are built, not Planned): every other frame that draws the Linked threads card now draws both "Start a thread from this issue" and "Link to a thread…", with three-line rows and the built empty text. Card only, nothing else in those frames changed: issue-write-comment, -comment-refused, -comment-planned, -description, -description-refused, -labels, -assignees, -not-offered, -tracker-not-supported, -title, -reactions; issues-gitlab-detail, -azure-detail, -forgejo-detail, -linear-detail; t3gap-issue-closed-date-not-planned. Their captions and statuses are untouched.

Facts: Tracker and Host are two rows in the app (Host only when the tracker reports one); drawn as two rows in the five frames and in t3gap-issue-linked-items and -many (which pass 193 drew as one "GitHub · github.com" row).

## Status (Beta only where the web draws it and a named web test covers it)

- pr-checks: tests already named (checks) plus "lists the linked threads, counts them in the header and offers to start or link another".
- no-thread and empty: "says nothing is linked yet, draws no header chip and offers the two actions"; "draws no Linked pull requests card when the tracker reports none". The no-thread frame's other content is the page of issues-detail-built.
- error: "says the thread links could not be read, offers Retry, and keeps the facts and the pull requests"; the not-drawn case is "keeps the listed threads visible and retries only the links read when the read after a link fails".
- The old "Beta: Engineering 4 builds the backend ..." sprint sentences are gone from the rewritten captions.

## Frames checked

Rendered with `tools/frame-pixels.mjs` and scanned with `tools/frame-contrast-overlap.mjs` (fresh headless Chrome per theme, scratch copy with `<meta charset="utf-8">`; the scan run in a 2600 px-tall window so no text below the first screen is skipped as "covered") in Light, Dark and Dim, for the five frames, items, many, and the 16 card-only frames.

- Contrast: min 5.34 (Light), 5.20 (Dark), 5.63 (Dim); none under 4.5; injected-overlap proof flagged.
- Overflow, clip, overlap: none, except issue-write-reactions overlaps ("Thumbs down", "Hooray" over comment text), which is identical in the unchanged origin/main file (not from this pass), and the screen-reader-only "Checks" spans in pr-checks (intended).
- Viewed by eye (Read on the PNG): pr-checks Light and Dim, issues-detail-built Dark, no-thread Dim, empty Dark, error Light, issue-write-comment Light. Not viewed by eye: the rest (scans only).

## Not verified, and left alone

- Nothing run against a real tracker or the running app; the app was read from source only.
- Sprite has one pull request icon; the app draws a glyph per state (said in the captions).
- t3gap-issue-detail-phone (a separate phone page, with a "Linked from 2 threads" list card, dividers and one button) still draws the older idiom and a Link-only card; it needs its own pass.
- The card-only frames still draw their own headers (no chip) and "GitHub · github.com" Tracker rows.
- The built header also shows the issue state beside the number and the page has a "Back to Issues" link; no frame draws either.
