# Pass 143: Crew KC10 "Device notifications", plan row KC10 in crew-kiro-gaps.md

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_kc10_notify.py`, exec'd by `kit/crew.py` after the pass-144 script. 18 new frames in a new group "34. Device notifications" (607 sections after rebasing on #505, was 589 on main); no existing section is touched. All frames are Planned: no Crew item raises a toast or a system notification today.
Plan: docs/crew.md "Kiro Crew features" row KC10; parity row M30 (docs/parity.md). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (HEAD never moved).

## What the app does today (read, not run)

- The system notification is the web `Notification` API in the window; `desktop/` has no notification code. `new Notification(title, { body })`, and `onclick` does `window.focus()` then opens the place (`web/src/features/panels/terminal/attention/useAttention.ts`). The card has no buttons and carries no icon or tag today.
- Gates, the same in `useAttention.ts`, `web/src/app/shell/notifications.tsx` and `web/src/app/taskNotifications.ts`: Thread notifications on, the app hidden or unfocused, `Notification.permission === "granted"`. It asks for no permission. A toast goes (In-app notifications) only when the thread is not the open one. A value read from the open-items route (`delivery.source === "open"`) is not news.
- One per new waiting item, none for an update: `useAttention.test.tsx` ("raises one toast and one notification for a new waiting item, none for an update"); one per terminal in 30 s (`NOTICE_GAP_MS`).
- Secret text: `text.ts` `secretText` is the engine and nothing else; `text.test.ts` proves it for a hostile prompt. Lines go through `oneLine` (terminal escapes stripped, one line, cut).
- Permission: `GeneralSection.tsx` calls `Notification.requestPermission()` when the person picks Notifications or Both; nothing draws a blocked state. Thread notifications is off by default (`defaults.ts`).
- Crew: `web/src/features/crew/settings/crew.tsx` has "Daily digest 17:00" and "Digest notification On" as static rows; `crates/orbyn-core/src/crew/autopilot/merge/digest.rs` holds the schedule. I found no code that raises a digest notification.
- Words reused: the KC3 sentences (needs-one-source-board, needs-one-source-inbox), the KC4 refusal text (kc4-low-disk-task-row), the KC6 row (watch-needsyou, watch-failing), the existing stop text "Stopped · budget: ... Nothing failed; the work so far is kept." and `recover.rs` (a running task whose worker has no run stops with `engine_error`).

## Frames

All frames use the neutral system card (the classes of the existing `attention-notification` frame, `.pe-os`, made static) on a neutral desktop with a clock bar, and under it the one line "A click opens ..." with the Planned mark. The Planned mark is never inside the card.

| id | shows |
|---|---|
| kc10-notify-question | "Asked you a question"; line 1 the question; line 2 engine and thread; click: the lead thread |
| kc10-notify-question-long | a long question cut at 120 characters on a word, with "..." |
| kc10-notify-question-hidden | the scan hid the question: "The question is not shown here. Open the thread to read it." and the engine only |
| kc10-notify-approval | "A command needs your approval"; the command; engine and task; click: the task's thread (the card cannot approve) |
| kc10-notify-merge | "The merge waits for you"; task title; "Medium risk · web/nav/redirect.ts"; click: the Merge queue |
| kc10-notify-review | "The review waits for you"; task title; merged, risk, path, review window; click: the Review queue |
| kc10-notify-watch-failing | "Watch failing: Redirect tests"; exit codes only, no output; click: the watch |
| kc10-notify-start-refused | "Could not start"; the disk refusal text word for word; task and engine; click: Needs you at that row |
| kc10-notify-task-stopped | "Stopped · budget"; the existing stop text; task; click: the task |
| kc10-notify-task-lost | "Stopped: its worker stopped twice" (the KC8 Needs you row); sent only for the stop after the one resume, once per task; a resumed task raises nothing; click: the task |
| kc10-notify-digest | "Crew digest" / "3 things waited, 2 are still open"; click: the digest page |
| kc10-notify-grouped | "Crew: 5 things need you" / "2 questions · 1 approval · 1 merge · 1 watch failing", counts only; the five items it stands for, each "told here" |
| kc10-notify-what-notifies | four timelines (question, watch, review, a question you are looking at) and the six-line rule |
| kc10-notify-settings | Settings › Crew: new row "Device notifications", switch on, status "Allowed", beside the existing two digest rows |
| kc10-notify-settings-off | switch off: what still shows |
| kc10-notify-settings-denied | the computer blocks notifications: boxed text with where to allow them (macOS and Windows paths) |
| kc10-notify-settings-system-off | Thread notifications is Off in General: box with Open General |
| kc10-notify-settings-denied-narrow | the denied state at 640 px, settings list hidden |

Choices: title is the same sentence every Crew surface uses for the item, so a person learns one wording. Line 1 is the item's own title or reason, line 2 who and where. Each line is at most 120 characters (asserted in the script). The text is built from the item's title and reason only, never the answer key, a check's output or a command's output; "is meant to" everywhere, because no test exists. Approval is never answered from a card. A watch's card carries the exit code and nothing from the log. A merge, review or risk line appears only where the item's data has it; the sample path is `web/nav/redirect.ts`. Digest rows are the app's own static rows, copied unchanged.

## Evidence

- `python3 kit/crew.py`, `python3 kit/fix_crew_kc10_notify.py` alone, and a second exec of the script in the same namespace give the same bytes and add 0 frames (607 before and after).
- Against origin/main (9908cbbb, after #505): removing the 18 sections, their 18 TOC links and the group header and setting the note back to 589 screens gives main's file byte for byte; the 589 old ids are in the same order. html.parser: every new section 0 unclosed, 0 mismatched.
- By eye: 18 frames x Light, Dark, Dim = 54 images, each one whole frame in a single image, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, rendered after the last edit. Defects found and fixed before the final render: the "click opens" line sat inside the desktop (the stage `.app` is a grid by default; fixed with block layout); a long question was cut inside a word; the first timeline used "Clears" for a plain Running state; narrow settings had a tall empty area; two captions claimed actions the Merge and Review queues were not read to have.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs` as a scratch copy that parses `color(srgb ...)`, viewport height 2400): 374 text rects per theme; below 4.5: 0 in Light, Dark, Dim (lowest 5.47, 6.68, 7.46; the lowest in Light is the clock text on the desktop bar). Overflow, clip, outside: 0. Overlap: 0 in every frame, and the injected-overlap proof goes from 0 to 1. A clipped-child injection was not run.

## Open questions for Engineering 3 (desktop and service)

1. Does the desktop webview raise OS notifications at all? The app uses the web `Notification` API; `desktop/` has no notification code, and a macOS WKWebView does not always expose it. If it does not, the card needs a Tauri notification plugin or the Rust side, and its click must still focus and open the place.
2. The permission and the click. A web notification has no buttons (drawn so). Can the app name a card (a tag) so a second burst replaces the first, as kc10-notify-grouped assumes? Can it open the system's notification settings (not drawn)?
3. Where "told" is kept. Drawn: per wait, on this device, so a restart does not tell again. A wait starts when the one needs-you field first says the item waits and ends when it does not. Does the service give a wait a stable id, or must the web derive it?
4. Grouping: the hold (10 seconds proposed), the number at which items group (two drawn), and whether the first item of a burst may be delayed by the hold. Grouped text carries counts and kinds only.
5. A question while the person looks at its thread with Orbyn in front: drawn as nothing raised, counted as told. Confirm, or say it should notify when the app later goes to the background.
6. The digest line "3 things waited, 2 are still open": what the service counts. The digest page lists merged, waiting for review and reverted, not items that needed the person. Also the existing Digest notification row is static; nothing raises it today.
7. A refusal at start that stores no task leaves no item, so no card (as in kc4-low-disk-lead-thread). Confirm.
8. Task stopped twice (KC8 ruling): a first loss after a restart resumes and raises nothing; the card is for the stop after the one resume, once per task, in the words of kc8-resumed-inbox.
9. Windows: the same card has the app's name and icon from the system; macOS groups by app. Confirm the title and the first line are what each system shows when the card is collapsed.

## Open questions for Engineering 1 (web)

1. The new row sits in Settings › Crew and follows Thread notifications in Settings › General (off by default): the row is drawn as on, with a box when General is off (kc10-notify-settings-system-off) and one when the computer denies. Today General draws no blocked state at all; the denied wording is new and follows the Planner's blocked row. Do you read `Notification.permission` for it, and does the box live in General too?
2. The Digest notification row today is a static "On"; its switch is meant to become real. The digest time row stays as it is (a value, edited where it is today).
3. Reaching a place from a click: the thread for a question and a held command, the Merge queue for a merge, the Review queue for a review, the watch, the task for a stop, Needs you for a refused start and for a group. Is "scroll to the item" needed in the Merge and Review queues?
4. The in-app toast when Orbyn is in front (In-app notifications) is not redrawn: Crew items are meant to use the existing toast with its Open action (attention-toast).

## Could not verify

No live app and no system card: nothing is built, so every sentence about what the feature does is design intent ("is meant to"). The card is drawn in our neutral style; real macOS and Windows cards differ in layout, truncation and grouping. Whether the desktop webview raises OS notifications was not run. The 120-character cut and the 10-second window are proposals. The sample tasks, engines, times and counts are examples. The reviewer-window values (4 h High, 24 h Medium) come from settings-crew.
