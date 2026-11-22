# Pass 91: a terminal wait counts as needing you (W10 attention frames, app PR #1200)

Built on origin/main 8a4b87d6 by `kit/fix_engineer_terminal_wait_counts.py` (one new script, run after `fix_engineer_host_states_sdk_default.py`). Idempotent: a second run prints "already applied", bytes identical. No frame added or removed; ids, TOC links (1578) and screen count (1581) unchanged. 15 sections changed: 12 pictures with caption, 3 caption only. Bytes outside the 15 sections are identical and the script asserts it, with the stage of the 3 caption-only frames byte-identical and every other attention / ACP / engine-new frame untouched.

## What the code says (app origin/main 215093d89, read only; PR #1200 merged as 215093d89)
- `attentionRank(thread, terminalWaiting)` (`sidebar/groups.ts`): a thread whose terminal waits ranks 0 (needs you), like an approval, a question or a limit, whatever else it is doing (a failed thread with a terminal waiting is needs you). A thread counts once.
- Passed the flag (via `useWaitingThreadIds`): the sidebar folder number (`Sidebar.tsx` -> `FolderHeader`, read out "N waiting on you"); the Explorer project number and the Explorer thread row's "Needs you" amber dot (`Explorer.tsx`, `ExplorerRow.tsx` `ThreadStatus`); the title bar "N waiting on you" with an amber dot, Ledger layout only (`TitleBar.tsx`).
- NOT passed: `ledgerKey(thread)` in `Sidebar.tsx` and `ledgerGroupsOf` / `arrangeThreads` in `groups.ts` call it without the flag, so the Ledger sections (Needs you, Failed, Running, Done) and their order do not move a terminal wait into Needs you. The PR title says the Ledger counts it; the code does not (title bar yes, sections no). Drawn as Planned.
- Wording: a bare number, the same for one and for many; the sentence "N waiting on you" has no plural form.
- The word Terminal is drawn only by the Threads view row (`ThreadRow.tsx`); the Files (Explorer) row is the dot alone. Not changed by #1200.

## Changed ids
- Files view, picture and caption (9): attention-thread, -answer, -answer-yesno, -password, -hostile, -cleared-more, -many, -notification, -notification-password. Project number 1 -> 2 (this thread and Project icon picker); the Fix login redirect row is the amber dot alone, as `ExplorerRow` draws it (it drew the word Terminal, which this view does not). Captions say which view draws what.
- Files view, picture and caption (2): attention-toast, attention-toast-password. The project row gains the number 1 (this thread; Project icon picker is running and does not count); dot alone.
- Threads view, picture and caption (1): attention-badge. Sidebar redrawn in the Threads view (the view that says Terminal): folder number 2, the row "Terminal" with the amber dot. Caption adds the title bar and the Ledger sentence.
- Caption only (3): attention-cleared (number reads 1 once the terminal is answered), shell-ledger, thread-details-ledger (title bar count includes a terminal wait, Beta; sections do not yet, Planned).
- Untouched (asserted): attention-settings, attention-settings-off, attention-many-narrow, attention-narrow, engine-acp-*, engine-new-*, acp-status-*.

## Labels (Beta / Planned split)
- Beta, unchanged: the 12 picture frames keep their W10 label (attention-answer and attention-answer-yesno stay Planned: Answer here / Yes / No are not built). The counts in them (folder, project, Explorer dot, title bar) are Beta, built by #1200.
- Planned, stated in captions: the Ledger sections placing a terminal wait in Needs you. Nothing moves from Planned to Beta on a label; the three Ledger / title bar frames have no label of their own.
- Not touched, no code change in #1200: palette, notifications (`shell/notifications.tsx` has its own terminal toast), windows-integrated-toolbar frames (they say "N waiting on you" in the Ledger layout only, still true).

## Checks (CI off, temporary)
- Script: counts asserted, second run no-op (sha identical), bytes outside the 15 sections identical, caption-only stages identical, ids / TOC / screen count stable; rerun on origin/main 8a4b87d6 after #440, changed sections identical to the checked ones.
- html.parser: 15 of 15 changed sections balanced.
- By eye (headless Chrome, fresh per theme, one image at a time, final file, page copy with `<meta charset="utf-8">`): 12 changed pictures x Light, Dark, Dim = 36 images, all read well (numbers, dots, Terminal word fit at the sidebar width). The 3 caption-only frames proofread as text.
- Scripted (`tools/frame-contrast-overlap.mjs` patched in scratch for color(srgb), 12 frames x 3 themes, 848 text rects each): contrast min 5.03 Light, 5.20 Dark, 5.51 Dim, nothing below 4.5; 3 disabled and 181 covered texts skipped. Clip and outside: none. Overlap only in the two system-notification frames (the card over the page, intended, as in pass 86). Injected overlap flagged in each theme (2 hits, 0 without).

## Not verified
- Nothing ran: every claim is from reading origin/main; no packaged app, service or real terminal.
- The Threads view and the title bar with a terminal wait were not observed live.

## Questions
1. Ledger: is `ledgerKey` meant to get the flag too (Eng 1's description says the Ledger counts it)? Today only the title bar count does.
2. The Files view thread row is the dot alone, so a terminal wait and an approval look the same there; the Threads view says Terminal. Intended?
