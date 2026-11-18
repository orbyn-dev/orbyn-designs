# Pass 16: Run failure Resend and Background stopped notice (8 new Engineer frames)

Source of truth: the app code, read only (orbyn-engineering origin/main). Frames are added only by `kit/fix_engineer_run_failure_frames.py`
(idempotent; a second run changes nothing; every byte outside the 8 new sections and their 8 TOC links is unchanged, except the footer screen count).

## What the code has
- Failed run: `.notice-error` in `items.tsx` Notice() (Run failed, the message, the code as a Pill). Only workspace_preparation_failed / _unavailable add an action, PreparationRetryButton (quiet small Button, Retry).
- `ThreadErrorBanner` (red line above the composer): the failure text, Retry (sends the last prompt again), dismiss. Not shown for preparation failures.
- Messages: "No reply: the engine finished without answering. Send your message again." (core `turn.rs` NO_REPLY), "The engine lost this conversation." (core `execute.rs`, SessionLost).
- `background.stopped {taskId, taskType, description|null}` is emitted by the Claude and Codex drivers; the app has no UI for it (agents/README.md says so). Workflow keeps its Stopped state (WorkflowControls.tsx).
- Not in the code, so Planned in the frames: Resend on the failed run; the "Stopped when the run ended" line and its rows.

## Frames
thread-run-no-reply, thread-run-no-reply-narrow, thread-run-session-lost, thread-run-session-lost-narrow, thread-background-stopped, thread-background-stopped-narrow, thread-background-stopped-many, thread-background-stopped-many-narrow
Chrome cloned from x-chat-error (desktop) and workflow-narrow (800 px window, sidebar folded, side panel at 320 px). Panels: changes-empty (nothing ran) or the x-chat-error diff.

## By-eye pass (headless Chrome, fresh profile per render; 8 frames x Light, Dark, Dim = 24 images, one at a time)
- Round 1 found: the first "narrow" version only narrowed the panel and the column stayed wide (message did not wrap), so it proved nothing; redrawn as the 800 px window with the sidebar folded.
- Round 1 found: titles read "...: several tasks: narrow panel" (double colon); now "..., narrow panel".
- Round 1 found: in the 320 px panel the longest diff line (`return inside(next) ? next : "/"`) touched the hunk edge; narrow frames show the shorter form of the same change (`return safe(next)`).
- Round 1 found: narrow description of the several-tasks frame claimed a long description it does not draw; now has its own sentence.
- Re-viewed all 24 after the fixes: no further damage.

## Checks
- Contrast from rendered pixels (tools/contrast-measure.py on the 8 frames, 402 text runs per theme): minimum 4.76 Light, 5.19 Dark, 5.36 Dim; nothing below 4.5, nothing disabled.
- Overlap, clip and outside-the-window scan, with an injected overlap and an injected clipped text both reported: clean. Only the intended ellipsis row in thread-background-stopped(-narrow) is reported (its text range runs past the clip on purpose).
- Idempotence: second run "no change"; the file built from the pristine main text is byte-identical to the file after two runs.

## Found, not fixed
- The footer said "877 screens" while the page had 894 sections; it now says 902 (kit/build_eng.py and fix_account_sync.py keep it in step the same way).
- Frames 1 and 2 show only the transcript notice. With the real app both the notice's Resend and the red line's Retry would show on the same failed run; the designer should rule whether the line above the composer drops Retry once Resend exists (not decided here).
- The error code Pill (items.tsx) is not drawn: neither message comes with a known code.
