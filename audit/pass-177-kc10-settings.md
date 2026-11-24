# Pass 177: the KC10 Settings frames against the built Device notifications row, and the empty Skill proposals box

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_177.py`, exec'd last by `kit/crew.py` (after pass 176). 640 screens, ids, order, groups unchanged, nothing removed; the page is regenerated, never hand-edited.

App read at origin/main `c9e630aa3` (git fetch, then git show only; HEAD of repo/orbyn-engineering never moved; tests read, not run). Rule: Beta only where the web draws it and a named test covers it; the rest Planned with a pill.

## The built row
`web/src/features/crew/notify/DeviceNotifications.tsx` (web PR 1456), mounted in `CrewSettings.tsx` between AutopilotSettings and DigestTime; CSS `.dn-*` and `.ap-switch` in `autopilot.css`. Label "Device notifications", the design's sentence word for word, a `role=switch` pill (dot, "On"/"Off", green while on), one status line chosen by `statusOf`: switch off, then Thread notifications off in General (with an Open General button), then permission denied / granted / default (muted, no box, no button, never asks), none when the browser has no Notification. The permission is read again on window focus. Tests: `DeviceNotifications.test.tsx` (12).

## Per-frame table
| Frame | Before | After | Evidence (test name in DeviceNotifications.test.tsx unless said) |
| --- | --- | --- | --- |
| kc10-notify-settings | Planned | **Beta** | "starts on", "draws the design's label, sentence and switch", "says notifications are allowed when the computer grants them and General is on", "sits on Settings › Crew above the Daily digest row" |
| kc10-notify-settings-off | Planned | **Beta** | "says nothing is raised and what still shows when the switch is off", "turns the preference off with the switch, and back on". Caption said "sidebar number, in-app toasts"; the app says "on the board and as toasts in the app" |
| kc10-notify-settings-denied | Planned | **Beta** | "says how to allow notifications when the computer blocks them, and keeps the switch on", "reads the permission again when the window gains focus" |
| kc10-notify-settings-system-off | Planned | **Beta** | "points at General when Thread notifications is off, and leaves its own switch on", "opens General from that status line" |
| kc10-notify-settings-not-asked | Planned | **Beta** | "says where to allow notifications while the permission is not asked yet, with no button and no prompt" (the 'default' state IS tested here; the hook's notify.test.tsx still has none) |
| kc10-notify-settings-denied-narrow | Planned | **Planned**, pill kept | The 640 px single column is CSS only (`@media (max-width: 640px)`); no test names a width (same ruling as lessons-list-narrow). The blocked state itself is Beta in the wide frame |
| kc10-notify-what-notifies | Planned in part | **Planned in part**, caption only (stage identical, asserted) | Hook unchanged since 844c6c079 (`git diff` of `notify/` empty). New: the row says the gates. Still unbuilt: thread-open check, in-app toast, "already waiting is not news"; no test follows the watch/review timelines |

Pictures redrawn to the app (6 Settings frames; drawn by hand in the kit, no DeepSeek): row is two columns (words left, switch right; one column in the narrow frame); switch is the app's pill with a dot and the word, not a toggle; status line is one boxed line with no icon (not-asked: muted, no box); Open General button in the box. Words unchanged: the sentence and the five status lines already equalled the app's (asserted against the app strings in the kit). Added: a Planned pill on the Digest notification row in all six, because the app's Settings › Crew draws no such row (only the mock screen `settings-crew` does). The Daily digest row is a time field in the app; the picture's `17:00` value box is left (owned by settings-crew). Titles lose " (Planned)" (and the TOC suffix) on the five Beta frames.

## #1459 (no empty Skill proposals box)
`ProposalsSection.tsx` now draws the heading and count only while a proposal is open; test `section.test.tsx` "draws no proposals box and no heading when there are none". Brief expected no change; reality:
- `lessons-list` and every other lessons-* frame: no box drawn, matches. Its caption said "on a real service the page draws the section, as No proposals while none is open ... this picture does not draw it": corrected (caption only, stage identical).
- **Three frames did draw the empty box** and were redrawn (heading "Skill proposals 0", the "No proposals" box and its sentence removed, nothing else): `kc9-skill-proposal-none` (page with no proposals; test renamed in the app), `kc9-skill-proposal-approved` (after approve), `kc9-skill-proposal-dismissed` (after dismiss). Their captions and cited test names updated (the old test "says there are no proposals yet, in the design's words" no longer exists). The frames stay Beta (the test covers the new behaviour).

## #1460 (merged after the pass-176 read)
`model.ts` and `ProposalsSection.tsx` now carry the pass-176 sentence ("Available to threads on the Default profile ... on this device."), asserted in `section.test.tsx`. Ahead-of-the-app notes in the 21 pass-176 captions are replaced (caption only, stages identical). Still older in the app: `ADDED_GROUP_NOTE` (model.ts) and `SkillsPage.crew.test.tsx` ("Available to engines ... Applies to all your projects. Saved in skills-local ..."): only kc9-skills-added-group and -narrow stay "ahead of the app".

## Tell Eng 1
1. The row's off and blocked lines say Crew items show "as toasts in the app"; the web raises no Crew toast (useCrewNotifications raises only the system card). Drop the words or build the toast.
2. The row's sentence lists "a command to approve"; no needs-you kind produces one (kc10-notify-approval stays Planned).
3. The off line says "The digest notification has its own switch below", but Settings › Crew draws no Digest notification row (only the mock `crew.tsx`). Draw the row or drop the sentence.
4. `ADDED_GROUP_NOTE` in model.ts still reads the older sentence (see #1460 above).
5. Pass-175 items 1 to 8 still stand (watch has no name; budget stop never reached; `worker_stopped_twice`; stand-in reasons in the mock; hidden-question sentence says "thread" but a click opens the inbox; no thread-open check or toast; first-read item is told; no hook test for permission "default" or for exactly 3 items). Item 9 (no Settings control for crewNotifications) is resolved. Commit febe582da (typed `stop_detail` for a worker stopped twice, KC8) may change item 3 of that list; not re-judged here.

## Who did what
DeepSeek calls: 0. The harness rules for this worker forbid starting CLI inference processes, and every picture change is an exact-string markup swap (switch, status box, removed section) written in the kit with asserted counts and reviewed against `DeviceNotifications.tsx`/`autopilot.css`.

## Checks (local; CI off)
- `python3 kit/crew.py` twice: identical bytes; 640 screens; ids, order, groups stable; only the 29 sections named above differ (6 Settings: title, caption, stage; 3 empty-box: caption, stage; 20 caption only), re-diffed against HEAD and asserted in the kit; every other section byte-identical; CSS gained 8 `.dn*` lines.
- html.parser balance of every changed stage (asserted in the kit); whole page 13 stray end tags, 21 open, identical before and after (pre-existing).
- By eye, whole frame, headless Chrome, fresh profile per theme, copy with `<meta charset="utf-8">`: 9 changed frames x Light, Dark, Dim shot; 9 of the 27 images looked at (system-off Light, denied Dark, off Dim, denied-narrow Light, not-asked Dark, settings Light, none Light, approved Dark, dismissed Dim).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, copy at a 6000 px viewport so nothing reads as covered): 579 text rects per theme, none below 4.5; minimum 5.61 Light, 6.68 Dark, 7.46 Dim. Overlap, clip and outside-the-frame scans over all 27 frames: none (the scan's injected-overlap proof fires).

## Not verified
- The web was not built or run; tests were read, not run; no screenshot of the real app.
- The wide frames draw Open General on its own line below the text (the app's flex-wrap at that width); not compared with the app in a browser.
- The 640 px frame follows the app's CSS read, not a render of the app.
- 18 of the 27 changed-frame images were not looked at by eye (covered by the automated scans only).
