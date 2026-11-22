# Pass 86: attention-* frames (W10) after app PR #1199 (the web is wired to the service)

Built on origin/main bdc3e365 by `kit/fix_engineer_w10_wired.py` (one new script). Idempotent: a second run prints "already applied" and the file is byte-identical. 16 frames changed (13 pictures, 3 caption-only), 1 added (`attention-settings-off`), none renamed. Bytes outside the changed sections, their TOC labels and the screen count (1580 to 1581) are identical, and the script asserts it, including that the stage of the three caption-only frames is byte-identical.

Code read-only, app origin/main 9bf683476 (merge of #1199): `docs/cli-agent-attention.md`, `docs/parity.md` (G19), `web/src/features/panels/terminal/attention/{client,contract,store,text,types,useAttention}.ts`, `TerminalAttention.tsx`, `styles/terminalAttention.css`, `TerminalDrawerBody.tsx`, `styles/panelTabs.css`, `features/workspace/sidebar/ThreadRow.tsx`, `product/state/waitingThreads.ts`, `features/settings/sections/GeneralSection.tsx`, `settingsSearch.ts`, `rows/ScopedPreferenceRows.tsx`, `app/shell/events.ts`, `api/shell.ts`.

## Labels
- Beta (14): attention-thread, -password, -hostile, -cleared, -cleared-more, -many, -many-narrow, -narrow, -toast, -toast-password, -notification, -notification-password, -settings, and -badge (Beta for the two dots; the strip carries an inline Planned tag, as other mixed frames do).
- Planned (2): attention-answer, attention-answer-yesno (no answer route in the service, web field and buttons not built).
- Added Beta: attention-settings-off. TOC: the 14 lose "(Planned)"; the new frame is linked after attention-settings.
- Stays Planned and said so in captions: Answer here / Yes / No, the silence strip, a header mark, and an item for a terminal that began waiting before the window opened (only a new event is announced; no read of the current state). Windows never reports `secret`: kept in the three secret frames.

## What the code says now
- Wired: the shell stream's `thread_event` notice starts following that thread's log from `seq - 1` (at most 32 threads); the item, toast, system notification, cleared lines, the dots and the two Settings rows are all built.
- Sidebar row: amber dot (`status-dot tone-warn`) and the word "Terminal" (`row-status tone-warn`), in the nested-row status slot at the right of the title, in place of the age or run status; an approval wins. Drawn in 11 frames where the thread waits; the row is back to its age in attention-cleared.
- Terminal tab: 7 px amber dot before the title (aria "<title>, waiting for you"). The design had it after the title: moved.
- Settings › General, under In-app notifications: "Terminal agents waiting for you" (switch, on by default, "Tell you when an agent in a terminal stops and waits for an answer") and "Quiet time before it counts as waiting" (number field, unit "seconds", 10 to 120, clamped and saved on blur, "How long a terminal stays quiet before it counts as waiting"; hidden while the switch is off). The frame had a "20 s" stepper, longer help text and Planned tags: now the number field, the code's help text, no tags. New frame: switch off, row hidden.
- Item, buttons (Open terminal, Dismiss, Told you at), why line, cleared lines, many rows, narrow rule (420 px), toast ("<Engine> needs you in “t” · thread", Open action, not for the open thread, once per 30 s), notification (thread title; body; only in the background with permission already granted) and the secret wording ("<Engine> is waiting for a password") re-read: no change.
- `since` is an RFC 3339 string parsed in `store.ts`: the old question about the epoch type is answered.

## Questions for the app side (trusting the code; nothing drawn from them)
1. The project row count ("1" beside orbyn-engineering) comes from another needs-you thread in these frames; does a terminal wait count toward it? The code diff does not touch it, so the number is unchanged.
2. The sidebar shows the word ("Terminal", "Approval", "Question") for a nested row in the app; the designs draw other needs-you rows as a dot only (1366 frames). Only the terminal row now carries the word; the others are out of scope.
3. A waiting item has no read route: a terminal that began waiting before the window opened shows nothing until its next event (also in docs/parity.md). Intended for the beta?
4. On Windows a "Password:" prompt reads as kind `question` by the heuristic (pass 82 question 1): still open.
5. Settings rows show Reset for a value set on this computer (`ScopedPreferenceRows`); not drawn (no other General frame draws it).

## Checks (CI off, temporary)
- Script: counts asserted, second run no-op (sha identical), bytes outside the changed sections, TOC labels and screen count identical, caption-only stages byte-identical, ran again on main bdc3e365 after #434 and #435.
- html.parser: the 17 sections balanced.
- By eye (headless Chrome, fresh per theme, one image at a time, final file, page copy with `<meta charset="utf-8">`): the 14 changed pictures x Light, Dark, Dim = 42 images (thread, answer, answer-yesno, password, hostile, badge, many, cleared-more, toast, toast-password, notification, notification-password, settings, settings-off). Found and kept: row text "Terminal" fits at the sidebar width in all; tab dot and Planned tag read well on the amber strip. The caption-only frames (attention-cleared, attention-narrow, attention-many-narrow) were proofread as text with stage HTML asserted identical.
- Scripted (tools/frame-contrast-overlap.mjs patched in scratch for color(srgb), 17 frames x 3 themes): contrast min 5.07 Light, 5.20 Dark, 5.51 Dim, nothing below 4.5; 3 disabled and 158 covered texts skipped. Clip and outside: none. Overlap only in the two system-notification frames (the card over the page, intended, as in pass 82). Injected overlap flagged in each theme (2).

## Not verified
- Nothing ran against the real service, an engine console, the packaged app or a real browser; every app claim is from reading origin/main.
- The unsaved "Reset" button and a number field's focus state are not drawn.
