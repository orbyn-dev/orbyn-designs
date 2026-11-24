# Pass 163: kc2-close-lead-could-not-stop in the app's words

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_163.py`, exec'd last by `kit/crew.py` (after pass 162). Changes one section, `kc2-close-lead-could-not-stop` (id and position stable; 635 screens before and after; every other section asserted equal). Lead ruling: the app's words win.

App read only through `git show origin/main:<path>` on repo/orbyn-engineering, at b5f60561c (HEAD never moved). `web/src/features/crew/board` and `needsyou` are unchanged since 75cb562e9, the commit pass 162 read.

## What changed in the picture

The Board card and the Needs you row are now byte-for-byte the pictures of `kc2-close-lead-could-not-stop-board` (asserted in the script).

| earlier drawing | now |
|---|---|
| two lines: "Could not stop" / "Its worker may still be running." | one amber line: **Could not stop** · The worker could not be stopped. Stop it again. |
| locked-files line (`auth/*.test.ts`) | removed: the card draws no such line (`BoardView.tsx` Card) |
| ghost Stop again | primary Stop again |
| no menu, `GPT-5.5`, no owner | kind, "updated now", card menu, `GPT-5.5 · Medium`, `owner Lead` |
| row: "cancelled when ... was settled" note with a Planned pill, earlier sentence | row as the app draws it: name, `codex · GPT-5.5`, the same sentence, Stop again, Open task |
| header Planned pill | removed |

Nothing the app does not draw was kept, so no Planned pill remains: the locked-files line and the "cancelled when" note are not deliberate design elements the lead asked to keep.

## Caption: the frame was stale, not only the words

The old caption opened "Planned, not built: settling or archiving a lead thread cancels its tasks" and said Settle and Archive only patch the thread. At b5f60561c that is built: `lead/closeLead.ts` asks, `threadActions.ts` (`toastClosed`) says what failed, `crates/orbyn-core/src/crew/close_lead.rs` cancels one by one. The caption is rewritten as built and cites tests:

- `web/src/features/crew/lead/closeLead.test.tsx`: "cancels on confirm, patches the thread, says how many, and leaves no Undo"; "says a failed task could not be stopped, with a way to open it".
- `crates/orbyn-core/src/crew/tests/close_lead.rs`: `a_task_that_cannot_be_stopped_is_named_and_the_others_and_the_thread_still_close` (thread closes, others cancel, a failed stop keeps the task's state).
- Card: `board/board.test.tsx` and row: `needsyou/couldNotStop.test.tsx`, same tests as pass 162.

Removed as absolutes with no code plus a named test: "it never restarts the task", "Crew has no task transfer today, a task's lead is written once", "Today Settle and Archive only change the thread and no code reads the Crew tasks". Title now says "after a settle" so the two frames' table-of-contents entries differ.

## Tell the lead

1. `kc2-close-lead-could-not-stop-board` (pass 162) caption says the card is "a cancelled, final card". `close_lead.rs` asserts a failed stop "keeps the state" (the stuck task stays `running`), so "cancelled, final" is not backed. Not changed here (that frame was out of scope); the new caption here says "keeps the task's state".
2. The two frames now share one picture; they differ by caption and title only. Merge or drop one if you want.
3. `kc2-close-lead-result-failed` (not touched) still carries the app's toast words "Its worker may still be running. Stop it again from the Crew board." That is the toast's own text (`threadActions.ts`, asserted in closeLead.test.tsx), so it stays.
4. Other frames may still say the settle cancel is Planned; not checked beyond this frame.

## Evidence

- Rebuild twice: same bytes; the script alone and a second exec in one namespace print "already applied" (checked).
- html.parser: 0 mismatched, 0 unclosed in the changed section.
- By eye: the whole frame viewed in Light, Dark and Dim (fresh headless Chrome per theme, copy with `<meta charset="utf-8">`); nothing clipped or overlapping.
- `tools/frame-contrast-overlap.mjs` per theme: 53 text rects (51 Dim); minimum contrast 5.34 (Light), 6.67 (Dark), 7.18 (Dim); below 4.5: none; overlap, clip, outside: 0; injected-overlap proof flagged (3). 20 rects (22 in Dim) skipped by the scan as covered (elementFromPoint); not listed one by one.
- `node --test tools/pr-preview/sections.test.mjs`: 4 pass.
- Not verified: the app was not run or compared to a rendered screenshot; the tests were not run; words and structure come from reading source and tests.
