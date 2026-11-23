# Pass 140: Crew KC2 "Closing the lead closes its workers", plan row G2 in crew-kiro-gaps.md

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_kc2_close_lead.py`, exec'd by `kit/crew.py` after the pass-138 script (and the pass-139 KC5 script). 9 new frames in a new group "33. Closing a lead thread" (581 sections after rebasing on #502, was 572 on main); no existing section is touched. All frames are Planned: closing or archiving a thread changes only the thread today.
Plan: docs/crew.md "Kiro Crew features" row KC2; parity row M22 (docs/parity.md). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (HEAD never moved).

## What the app does today (read, not run)

- `web/src/features/workspace/sidebar/threadActions.ts`: `settleThreads` and `archiveThreads` patch the thread (`settled` or `archived`) and push an Undo toast. Archive asks first only when Settings > General "Archive confirmation" is on (default off), with the browser prompt `window.confirm("Archive this thread?")`. Nothing reads a Crew task.
- `web/src/features/thread/ThreadHeaderMenu.tsx`: the thread menu has Settle, Snooze, Rename, Archive (off while the thread has an active run) and Delete thread. Delete uses the shared `ConfirmDialog` (`web/src/ui/Dialog.tsx`: Cancel first, a danger button, busy blocks Escape). There is no command called "Close". The owner's word "close" is drawn as Close; today's verb is Settle.
- `web/src/product/ui/Toasts.tsx`: icon (check or red x), one line of text, optional action.
- `crates/orbyn-core/src/crew/cancel.rs`: the person's cancel is one task per call. Failures say "The task was not cancelled. Try again." (the stop did not confirm, task keeps its state) and "The task is cancelled, but its worker could not be stopped. Try again." (state changed, worker may run). Cancelled already answers `already: true`; passed and stopped tasks answer `TaskEnded`.
- Existing Crew frames reused: `crew-card-cancel` (words: "Its worker is stopped and the task ends as cancelled."), `crew-cancel-busy` ("the service answers once"), `kc4-low-disk-lead-thread` (the shell and thread), `s-x-archive-delete` (the thread delete dialog markup, `.scrim` and `.dlg`).

## Frames

| id | shows |
|---|---|
| kc2-close-lead-confirm | Close confirm, 3 live tasks: question, one paragraph (what happens, work already merged stays), list "Will be cancelled (3)" with each task's state, "A cancelled task is not restarted if the thread is reopened.", Keep open (focused) and red "Close and cancel 3 tasks" |
| kc2-close-lead-confirm-many | 12 live tasks: first 5 listed, then "and 7 more"; button counts all 12 |
| kc2-close-lead-confirm-handed-elsewhere | 2 to cancel, 2 handed to another thread under "Will stay open (2)" with the owner's name; paragraph says 2 own and 2 handed away; button counts 2 |
| kc2-close-lead-confirm-none | Nothing added: lead whose tasks all passed; the existing Archive prompt drawn as the system draws it (only when Archive confirmation is on); close has no prompt today |
| kc2-close-lead-progress | Dialog stays: Keep open off, red button with spinner and the same words, "Cancelling 3 tasks. The answer comes when every task has been tried." No per-task progress |
| kc2-close-lead-result | Thread gone, next thread open, one toast "Closed 3 tasks."; no Undo |
| kc2-close-lead-result-failed | Toast "Closed 3 tasks. 1 could not be cancelled: <title>" with the plain reason under it and "Open task" (the title is a link); red only on the icon |
| kc2-close-lead-confirm-narrow | 640 px window, sidebar hidden, the longest dialog (two lists); titles wrap, state moves under a long title |
| kc2-archive-lead-confirm | The same confirm for Archive: "Archive and cancel 3 tasks" |

Choices: the dialog is the app's thread dialog (`.scrim`/`.dlg`, as the thread delete confirm), not the Crew pages' `cwdlg`, because it belongs to a thread action. Keep open takes focus (as `cancelFocus`). A list shows five rows then "and N more" (no scroll, no expand): the dialog keeps one height. The button counts every task that will be cancelled, also the ones not listed. Handed-away tasks never count and never appear in the button. The "Planned" mark sits in the dialog header or the toast; the unchanged-path frame carries no mark because it shows what exists. No risk chip appears; the sample path `web/nav/redirect.ts` is not used.

## Evidence

- Rebuild (`python3 kit/crew.py`) and `kit/fix_crew_kc2_close_lead.py` alone give the same bytes; a second exec in the same namespace adds 0 frames (581 before and after).
- Against origin/main (bb640c33, after #502): removing the 9 sections, the group header and 9 TOC entries and setting the note to 572 screens gives main's file byte for byte; all old ids in the same order. html.parser: every new section 0 unclosed, 0 mismatched (a literal `<task title>` in the caption was escaped after the first check showed it).
- By eye: 9 frames x Light, Dark, Dim = 27 images, each one whole frame in a single image, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, rendered after the last visual edit (the later caption-only edit renders the failed-result frame byte for byte the same in all three themes). Defects found and fixed before the final render: the handed-elsewhere paragraph said "2 tasks" when 4 were live; the thread behind the 12-task frame said three tasks; the busy button's spinner was red on red.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs` as a scratch copy that parses `color(srgb ...)`, viewport height 2400): 206 text rects per theme; below 4.5: 0 in Light, Dark, Dim (lowest 5.04, 4.83, 5.08, all the white text on the red button); 1 skipped as dimmed on purpose (Keep open while busy, opacity .5) and 269 skipped as covered (the thread's own text under the scrim). Overflow, clip, outside: 0. Overlap: the raw scan flags 5 pairs in the first frame, all thread text sitting behind the modal dialog; comparing only text on the same layer gives 0 in every frame, and the injected-overlap proof goes from 0 to 2. A clipped-child injection was not run.

## Open questions for Eng 3 (service)

1. When some tasks fail, does the thread still close? Drawn: yes (the person asked, the answer lists both). The alternative is to keep the thread open and say so; that is a different toast and not drawn.
2. One request or many: does the service take the thread and cancel each task in one call and answer `{closed, failed}` once (as drawn, one wait, no per-task progress), or does the web call the cancel route once per task?
3. How the service knows a task was handed elsewhere, whether it can give the new owner's name ("With 'Docs refresh'") and whether a lead with only handed-away tasks counts as having no live tasks (then the plain path applies; no dialog is drawn for it).
4. The plain reason for a failed task: only the cancel's own text is used. Is it kept per task in the answer, and is its length bounded?
5. Which statuses count as live: drawn Queued, Routed, Running, Verifying and Needs you. Passed, stopped and cancelled are not cancelled again.

## Open questions for Eng 2 (core cancel)

1. "The task is cancelled, but its worker could not be stopped. Try again." leaves the task cancelled with a worker that may still run. Is that `closed` or `failed`? The result frame shows the other failure ("The task was not cancelled...").
2. A cancel does not undo files a worker already changed in the lead's folder. The dialog says only that work already merged stays and claims nothing about unmerged changes; is that the right line?
3. Cancelling many tasks: sequential or parallel, what happens when the lead's own turn is running, and are later tasks skipped after one failure (drawn: no, every task is tried).
4. Is a cancelled task ever restarted when a thread is reopened or unarchived? The dialog says it is not.

## Open questions for Eng 1 (web)

1. "Close" is the owner's word; the menus say Settle. Does Settle get this dialog under the name Close, or does the dialog say Settle ("Settle and cancel 3 tasks")? Archive keeps its name.
2. The rule is the live-task count alone: a lead with live tasks always gets the dialog, also when Archive confirmation is off, because a cancel cannot be undone. Confirm. The window.confirm prompt stays as is for a lead with no live tasks.
3. Undo: today Settle and Archive push an Undo toast. Undo cannot bring cancelled tasks back, so none is drawn on "Closed 3 tasks." Keep no Undo, or a thread-only Undo labelled so?
4. The list limit (five, then "and N more") and whether more than five should scroll instead.
5. A failed task after the toast is gone: the board and Needs you read the task, so nothing new is drawn there. Is that enough, or does the closed thread keep a line?
6. Reaching it: the thread header menu and a sidebar row's menu both call the same actions, so both open the dialog. Bulk archive from a selection of several threads (`bulkMenuItems`) is not drawn: one dialog per lead, or a combined count?
7. Delete thread is not part of this plan row and no dialog is drawn for it; a lead with live tasks being deleted is a question for the lead.

## Could not verify

No live app: nothing is built, so every sentence about closing a lead is design intent ("is meant to"). Whether the thread menu's Archive stays off while a worker runs (the lead idle, its tasks live) was read in the code, not run. The unchanged prompt frame is drawn from the code (`window.confirm`), not from a screenshot of the running app. The sample task states, the thread "Docs refresh" and the counts are examples.
