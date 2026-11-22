# Pass 71: attention-* frames (W10, CLI-agent attention) against the merged code

Built on origin/main cad468b8 by `kit/fix_engineer_w10_attention.py` (one new script). Idempotent: a second run prints "already applied" and the file is byte-identical. 12 frames changed, 3 added; bytes outside those sections are identical except the 15 TOC labels/links and the screen count (1431 to 1434), asserted by the script. Code read-only: app PR #1019 (commit c0a720181, merge 164d068b6): docs/cli-agent-attention.md, crew.md W10, parity.md G19, web/mock/attention.ts, `web/src/features/panels/terminal/attention/*`, styles/terminalAttention.css, ThreadView.tsx, Toasts.tsx, TitleBar.tsx, stateLabels.ts. The attention files are unchanged on app main d541027b9.

## Pill rule applied
All attention-* frames are Planned, like the Device frames (H20): the UI is built hidden against a mock, but the service does not detect a waiting terminal, so the real app draws nothing. Captions say "Planned (W10): built, hidden." for what the code has and "Planned (W10): not built." for what it lacks. This replaces the "no label, beta" state of pass 41 (that ruling assumed the feature would be built; the code now says it is not working end to end). Needs the lead's confirmation.

## Drift fixed
- The item sits above the composer (composer stack), not in the transcript. Tag "Needs you" without a dot; the box has the engine name then the last lines, the last line marked "> " and bold (no file name in the header); buttons are Open terminal and Dismiss, "Told you at HH:MM". "Answer here" is gone from the built item.
- A secret keeps Open terminal and Dismiss (the doc says Open alone; the code draws Dismiss too). Box shows only the label.
- Many: title "N terminals are waiting for you.", rows with Open only (no Answer), one why line.
- Cleared: one quiet line per code ("Answered in the terminal “t” · time", "<Engine> in the terminal “t” continued · time", "The terminal “t” closed · time"). "You answered y" removed: what was typed is never known.
- Header status "Waiting for you", the terminal-button dot and the sidebar amber dot/count are not drawn for an attention item (they follow a run; a terminal is not a run). They stay only in attention-badge (Planned).
- Composer in these frames no longer shows Stop (no run).
- Toast: text and an Open action, above the composer at the left edge of the sheet, not for the open thread, one per terminal per 30 s; same text for a secret. Open goes to the thread and brings the terminal forward (not "at the item").
- System notification: title is the thread title; body "<Engine> in “t” · <thread>: <last line>", or "<Engine> is waiting for a password in “t”" (no thread in that body); no Open/Dismiss buttons; only in the background with permission already granted.
- Narrow: container rule at 420 px or less (box keeps the question, engine name and "Told you at" go, buttons on one row); the frame is now 460 px wide (it was 640, where the rule does not apply).
- Answer here, Yes and No, the answer field, the tab dot and strip, and the two Settings rows are Planned (not built); Settings rows got Planned pills.

## Frames
Changed: attention-thread, -answer, -answer-yesno, -password, -cleared, -badge, -many, -toast, -notification, -notification-password, -narrow, -settings. Added: attention-hostile (markup shown as text), attention-cleared-more (one waiting, two moved on: continued, closed), attention-many-narrow. No frame for loading, error, empty or dismissed: the code has none (no client draws nothing; a dismissed item draws nothing).

## Questions for Eng 2 / the lead (code unclear or differs from the doc)
1. The doc says a secret item has "Open terminal alone"; the code draws Open terminal and Dismiss. Drawn as the code.
2. The doc says the toast says "is waiting for a password" for a secret; `toastText` has one sentence for every kind ("needs you in “t”"). Drawn as the code.
3. Pill: Planned (as Devices) or Beta (pass 41 ruling)? Drawn Planned.
4. Does the thread header or the sidebar row ever show attention? The code says no today.

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside the changed frames identical to main.
- html.parser: the 15 sections balanced.
- By eye: all 15 frames x Light, Dark, Dim, one image at a time, fresh headless Chrome per theme, from a copy with a meta charset. Light renders of frames not touched by the last four edits (answer WHY line, yes/no WHY line, toast position and sidebar, hostile caption) were viewed on the render before those edits; those three frames were re-viewed after.
- Scripted (tools/frame-contrast-overlap.mjs, it ran without a crash): contrast min 5.26 Light, 5.20 Dark, 5.51 Dim, nothing below 4.5; 3 disabled texts skipped, 138 covered texts skipped. Clip and outside: none. Overlap only in the two system-notification frames (the card over the page, intended). Injected overlap flagged in each theme (2).

## Not verified
- Nothing ran against a real engine console, the real service or the packaged app; the item was read from code, not run (no `#/preview/attention` run).
- The notification card is drawn in our style; the OS's own rendering is not seen.
