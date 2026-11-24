# Pass 175: the kc10-notify-* frames re-judged against the merged web notifications

App read at origin/main 844c6c079 (git show only, HEAD of repo/orbyn-engineering never moved; tests read, not run). Rule: Beta only where the web draws it and a named test covers it; the rest Planned with a pill or a sentence on the unbuilt part.

Common fix: every caption said "nothing under web/ or desktop/ calls POST /api/crew/needs-you/notify" and "today no Crew item raises a system notification". Both are stale (web PR 20b775547: `useCrewNotifications.ts`, mounted in `Shell.tsx`). Replaced in all 19 captions.

## Per-frame table

| Frame | Before | After | Evidence |
| --- | --- | --- | --- |
| question | Planned; 2nd line "opencode · thread"; click opens lead thread | **Beta**; one line only; click opens Needs you inbox | notify.test.tsx "offers a new question once after the window and raises one card with its text" (title, body, tag, click hash #/crew/inbox); text.test.ts "asks a task's question and points at the inbox when the item names no thread" |
| question-long | Planned | **Beta**; 2nd line removed; click inbox | text.test.ts "cuts a line at 120 characters on a word and ends it with an ellipsis"; pure function only, no hook test with a long question (said in caption) |
| question-hidden | Planned; engine line | **Beta**; sentence kept (QUESTION_HIDDEN); engine line removed | text.test.ts "never shows a question that is hidden or absent"; service: tests/needs_you.rs "a_question_that_holds_a_secret_is_hidden_and_no_part_of_it_is_shown" |
| approval | Planned | Planned, picture unchanged | No needs-you kind is a held command (ten kinds listed in needs_you.rs); nothing produces the card |
| merge | Planned; task title, risk, path; click Merge queue | **Beta**; "A merge needs your decision." (service fixed reason); click inbox | text.test.ts "says what each other kind waits on"; notify.test.tsx grouped test counts a merge |
| review | Planned; task title, risk, window; scrolls | **Beta**; "A background run is waiting for your review."; click Review queue, no scroll | same text.test.ts case (REVIEW_QUEUE target) |
| watch-failing | Planned; "Watch failing: Redirect tests", exit codes | **Beta**; "Watch failing" + "The watch's command is failing."; click inbox | text.test.ts "names a watch only when its own fields carry the name"; service sends no watch name |
| start-refused | Planned; task and engine line | **Beta**; one line (the refusal); click inbox | notify.test.tsx "raises two single cards for two items" (title Could not start, same sentence); text.test.ts "says what each other kind waits on" |
| task-stopped | Planned | Planned, pill kept and re-worded; 2nd line removed, click inbox | Web builds "Stopped · budget" only when the reason says budget (text.test.ts "says a stop was a budget only when its reason says budget"); service reason for tripwire_stop is always "A trip wire stopped the task." |
| task-lost | Planned | Planned, pill re-worded; line "The worker stopped twice."; click inbox | Nothing in crates writes stop_reason worker_stopped_twice (only tests); no real task raises it |
| digest | Planned | Planned, picture unchanged | No code raises a digest notification; Settings row is static (crew.tsx) |
| grouped | Planned; counts with "1 approval", "1 watch failing" | **Beta**; counts "2 questions · 1 merge · 1 review · 1 watch"; rows Merge/Review/Watch in the app's words | notify.test.tsx "raises ONE grouped card for five items that arrive together" (POST of 5, title, body, tag); "raises two single cards for two items"; "raises only the claimed items..."; text.test.ts group cases. Boundary of exactly 3 untested |
| what-notifies | Planned | Planned in part; 3 rule lines, one timeline title and the pill tooltip corrected | Built+tested: once per wait ("does not offer an item again..."), told when gated (3 tests), service claim tests. Not built: thread-open check, in-app toast, "already waiting is not news" |
| settings, -off, -denied, -system-off, -denied-narrow, -not-asked | Planned | Planned, caption only, stage bytes identical (asserted) | No screen draws the "Device notifications" row; crewNotifications is a saved preference nothing sets; no permission status line |

Titles lose " (Planned)" (and so the TOC suffix) on the 8 Beta frames; the Planned pill is dropped from their pictures.

## Tell Eng 1 (odd words and gaps)
1. Watch items carry no name (`name: None` in needs_you.rs), so the card says only "Watch failing"; it cannot say which watch. Set `name` to get "Watch failing: NAME".
2. A tripwire_stop reason is always "A trip wire stopped the task."; the web's "Stopped · budget" branch is never reached with real data.
3. Nothing writes stop_reason `worker_stopped_twice`, so that item and card never occur.
4. web/mock/needsyou.ts and the tests use stand-in reasons ("The merge waits for you.", "The watch’s command is failing." with a curly apostrophe, "It used its whole turn budget.") that differ from the service's fixed words ("A merge needs your decision.", "The watch's command is failing.", "A background run is waiting for your review."). No web test asserts the service's sentences.
5. The hidden-question sentence says "Open the thread to read it" but a click opens the Needs you inbox, not a thread.
6. The web does not look at which thread is open (focus only) and raises no in-app toast; the Settings frames' words ("as toasts in the app", "a command to approve") describe things that do not exist.
7. An item never told that was already waiting when Orbyn starts is told on the first read.
8. No test sets Notification.permission to "default", and none sends a long or hidden question through the hook; exactly 3 claimed items is untested.
9. `crewNotifications` (on by default) has no Settings control.

## Who did what
No DeepSeek calls (0). All edits were words and removed lines, written by the Claude agent in `kit/fix_crew_pass_175.py` (exact-string replacements with asserted counts).

## Checks (local; CI off)
- `python3 kit/crew.py` twice: identical bytes; 640 screens; ids, order and groups stable; only the 19 kc10-notify-* sections differ; 8 caption-only stages byte-identical, 11 pictures changed (asserted and re-diffed against HEAD).
- html.parser balance of every changed stage: clean.
- By eye, whole frame, Light/Dark/Dim, fresh headless Chrome per theme and frame, copy with `<meta charset="utf-8">`.
- Contrast from rendered pixels (every text node in the 11 changed frames): minimum 5.45 (Light), 6.82 (Dark), 7.75 (Dim); none below 4.5. Overflow/clip scan of each frame: none. The 8 caption-only frames were not re-shot (stage bytes identical, asserted).
