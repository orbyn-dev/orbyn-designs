# Pass 94: the Ledger sections place a terminal wait in Needs you (app PR #1206)

Built on origin/main 411542a6 by `kit/fix_engineer_ledger_terminal_wait.py` (one new script, run after `fix_engineer_terminal_wait_counts.py`). Idempotent: a second run prints "already applied", bytes identical. No frame added or removed; ids, TOC links and screen count (1581) unchanged. 15 sections changed: 2 pictures with caption, 13 caption only. Bytes outside the 15 sections are identical and the script asserts it, with the stage of the 13 caption-only frames byte-identical; attention-settings(-off), attention-many-narrow, attention-narrow, engine-acp / engine-new / acp-status and windows-* frames are asserted untouched.

## What the code says (app origin/main c6803dd72, read only; PR #1206 merged as c6803dd72)
- `ledgerKey(thread, terminalWaiting)`, `ledgerGroupsOf(active, waiting)`, `arrangeThreads(..., needsYouFirst, waiting)`, `drawnOrder({waiting})` (`sidebar/groups.ts`) and `Sidebar.tsx` (group, sort, drag-fit, keyboard order) all pass `waitingTerminals` (`useWaitingThreadIds`). A thread whose terminal waits ranks 0, so it sits in Needs you, whatever else it does. The Ledger passes `workingSection && !ledger`, so no Working shelf takes it first. Inside Needs you the saved order breaks ties. `groups.test.ts` covers sort and grouping.
- Row look: `ThreadRow` in the Ledger shows the reason in lower case, amber warn tone, no dot: for a terminal wait the reason is `terminal` (approval, question, limit are the others). The word Terminal with a dot is the Threads view row, not the Ledger.
- Files (Explorer) view: dot only, same as an approval (lead ruling: fine for the beta).

## Changed ids
- Picture and caption (2): shell-ledger, thread-details-ledger. Needs you gains a third row, Rebuild search index, `terminal` in amber (sample name; the other two rows are unchanged); section count 2 -> 3; title bar "2 waiting on you" -> "3 waiting on you". The caption drops the pass-91 Planned sentence and says the sections place it, the drag stays inside Needs you and the keyboard follows the drawn order (#1206, Beta).
- Caption only (1): attention-badge. The Planned sentence about the Ledger sections is replaced by one saying they place it (shell-ledger, #1206, Beta).
- Caption only (12), one added sentence each: In the Files view a terminal wait shows as the dot only, the same as an approval; accepted for the beta. Ids: attention-thread, -answer, -answer-yesno, -password, -hostile, -cleared, -cleared-more, -many, -notification, -notification-password, -toast, -toast-password.

## Labels (Beta / Planned split)
- The two Ledger frames have no label of their own and every piece they draw is built (title bar count #1200, sections #1206), so there is nothing to relabel; no Planned sentence remains on them. Nothing moves between labels.
- attention-answer and attention-answer-yesno stay Planned (Answer here, Yes, No unbuilt); every other attention frame keeps Beta.
- Not touched: windows-integrated-toolbar frames (Planned, draw a Ledger sidebar with "2 waiting on you" and no terminal row; they show no terminal wait).

## Checks (CI off, temporary)
- Script: counts asserted, second run no-op (sha identical), bytes outside the 15 sections identical, caption-only stages identical, ids / TOC / screen count stable.
- html.parser: 15 of 15 changed sections balanced.
- By eye (headless Chrome, fresh per theme, one image at a time, final file, copy with `<meta charset="utf-8">`): shell-ledger and thread-details-ledger x Light, Dark, Dim = 6 images; the `terminal` row, the count 3 and the title bar fit and read. The 13 caption-only frames are text, proofread in the diff (the sentence is byte-identical in 12).
- Scripted (`tools/frame-contrast-overlap.mjs` patched in scratch for color(srgb); 2 frames x 3 themes, 78 and 84 text rects): the new row and counts pass 4.5. Below 4.5 in Dark and Dim, identical on origin/main before this change: the red "Failed" header (2.33 Dark, 3.14 Dim) and the red diff "-3"/"-4" (2.2 Dark, 2.99 Dim). Clip and outside: none. Overlap: none in shell-ledger; thread-details-ledger three pairs where the Details popover covers the page (intended, same before). Injected overlap flagged (2 hits, 0 without) in each theme.

## Not verified
- Nothing ran: every claim is from reading origin/main; no packaged app, no real terminal.
- The Ledger with a terminal wait was not observed live.

## Questions
1. The red Ledger "Failed" header and red diff numbers fall under 4.5 in Dark and Dim (pre-existing, not touched here). Fix in a separate pass?
2. Sample thread name Rebuild search index is invented; the Ledger frames do not share the attention frames' thread (Fix login redirect shows `question` here). Keep?
