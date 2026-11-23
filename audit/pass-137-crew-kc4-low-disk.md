# Pass 137: Crew KC4 "Disk guard" (refusal only), plan row G4 in crew-kiro-gaps.md

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_kc4_low_disk.py`, exec'd by `kit/crew.py` after the KC6 script. 11 new frames, no existing section touched (565 sections after rebasing on KC3 and KC5, was 554 on main; 534 and 523 before the rebase). All frames are Planned: nothing reads free disk space before a worker starts today.
Plan: docs/crew.md "Kiro Crew features" row KC4; parity row M24 (docs/parity.md). Scope ruled by the lead: a refusal only, no prune, no cleanup, nothing deleted to make room. Sources: Kiro Crew docs, reviewed for ideas, nothing copied.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (HEAD never moved).

## One sentence, one source

`Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.` is the service's refusal text. Every place draws it word for word. The extra muted line `No worker ran. Nothing was removed to make room.` is fixed interface text beside it (task row, background run) and lead-written words in the thread (an example, labelled as such in the caption). The two numbers are what the service measured when it refused; no frame refreshes them.

## What the code has today

- `crates/orbyn-core/src/crew/start.rs`: `crew_start` refuses before anything is stored (`refuse_spent_crew_budget`, `refuse_unrunnable_route`) with code-owned plain text (`CREW_TURNS_SPENT`); its comment says no frame drew a start refusal. No disk check exists.
- Could-not-start item: `retry_start.rs`, `flow_board.rs` (`could_not_start`, `reason` "in the core's words"), `web/src/features/crew/needsyou/` and `board/BoardView.tsx` ("Could not start" + reason, "The worker never ran." when none). Actions are Retry on another engine and Dismiss. The item exists only when a task was stored and then refused.
- `background_listeners.rs`: a refused firing writes an audit row (`crew.background.listener.refused`) with a fixed word from `refusal_reason` ("never the refusal's own text") and no run row. So today a refused background start leaves no row in Recent runs.
- `web/src/features/crew/autopilot/approvals/CrewSettings.tsx`: Settings › Crew is a list of rows (the frames `settings-crew*`); numeric limits there are read-only ("3 · Default", "30 · Default") or a stepper on the Review capacity page. There is no editable number field on the main page today.

## Frames

| id | shows |
|---|---|
| kc4-low-disk-task-row | Needs you, two "Could not start" items, reason = the refusal sentence, muted "No worker ran..." line, Dismiss only |
| kc4-low-disk-task-row-narrow | The same as 320 px cards (kind line with Planned mark, name, reason, muted line, Dismiss) |
| kc4-low-disk-lead-thread | Lead thread: the `Start task` step failed ("Not started"), the sentence under it, the lead's example reply; composer ordinary, no side panel |
| kc4-low-disk-background-run | Background Recent runs: a new top row, state chip `Not started · Disk` (built like `Stopped · Budget`), result = the sentence, no spend |
| kc4-low-disk-floor-setting | Settings › Crew row "Free disk space Crew needs": 5 GB field, GB unit, Save (off until edited), helper line |
| kc4-low-disk-floor-error-empty | Empty: "Enter a number of GB." |
| kc4-low-disk-floor-error-text | Not a number ("five"): "Use a number, like 5." |
| kc4-low-disk-floor-error-zero | Zero or negative: "Use a number above 0." |
| kc4-low-disk-floor-saved | 8 GB saved, "Saved" beside it, Save off again |
| kc4-low-disk-floor-save-failed | Service message verbatim under the row (sample: "Couldn't reach the Orbyn service. The floor was not changed."), typed value kept, Save on, box not outlined (the value is fine) |
| kc4-low-disk-floor-narrow | 640 px window: control under the text, error full width (drawn with the zero error, the longest state) |

Choices: Retry on another engine is not drawn for this refusal (another engine uses the same disk; `retry_start` would answer "No other engine is set up..." which is wrong here). The "too large" state is not drawn: the plan gives no range, so the range is not decided. The unit is GB only; a sub-1-GB free amount is not drawn. No risk chip appears; the sample path `web/nav/redirect.ts` is not used (no risk sample is needed).

## Evidence

- Rebuild (`python3 kit/crew.py`) and `kit/fix_crew_kc4_low_disk.py` alone give the same bytes (sha256 f1de2019cead before the rebase onto KC3 and KC5; after it the page was rebuilt from the merged sources); a second exec in the same namespace adds 0 frames (565 before and after).
- Against origin/main (854ad62e, after #498 and #499): removing the 11 sections and 11 TOC entries and setting the note to 554 screens gives main's file byte for byte; all old ids in the same order; the 11 sections are byte-identical to the pre-rebase build. html.parser: every new section 0 unclosed, 0 mismatched (a literal `<name>` in the task-row caption was escaped after the first check showed it).
- By eye: 11 frames x Light, Dark, Dim = 33 images, each one whole frame in a single image, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, rendered after the last visual edit (the save-failed frame's box outline was removed and the lead-thread Planned mark and the background-run muted line fix were made before that render; the later caption-only edit does not change any frame). Defects found and fixed before the final render: muted line cut with an ellipsis in the background row; no Planned mark on the lead-thread frame; the save-failed frame outlined a valid value in red; spare height in the settings frames.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs` as a scratch copy that parses `color(srgb ...)`, viewport height 2400): 940 text rects per theme; below 4.5: 0 in Light, Dark, Dim (lowest 5.34, 5.69, 6.18); 16 skipped as dimmed on purpose (the Save button when off, opacity .5, as the Independent oracle button) and 4 as covered. Overflow, clip, outside: 0. Overlap: 0 in all frames; proof the scan sees: 0 without and 3 with the injected overlap span. A clipped-child injection was not run.

## Open questions for Eng 3 (service, floor)

1. Where does the guard sit? Drawn both: before anything is stored (like the turn-budget refusal: no task, only the lead's tool answer, so the thread frame is the only place) and at worker launch (a task exists and becomes a Could not start item, so the task-row frames apply). Which is it, or both?
2. The exact sentence, the rounding of the free space (one decimal, decimal or binary GB) and the wording below 1 GB. Is the floor shown as "5 GB" when the person typed 5.0?
3. Which volume: the one holding the lead's folder, as the plan says. A worker's checkout or temp files on another volume are not measured.
4. A refused background firing keeps only a fixed word today and has no run row. Does the listener keep this sentence (it holds numbers only, no path) and write a history row? A fixed word such as `low_disk` is the minimum. The row drawn assumes a row exists.
5. Retry for this refusal: `retry_start` needs another engine, which does not help a full disk. Does the item carry a flag so the card drops Retry, or does it get its own "Try again" that starts the same task after the space is freed? Only Dismiss is drawn.
6. The floor: where stored (a preference like the crew turn budget, per device), the range, whether 0 means off (drawn as refused), whether `.orbyn/crew.json` may raise it, and the default 5 GB confirmed. Validation drawn: empty, not a number, zero or negative only.
7. Every start path (lead, reviewer lanes, fixes, background, retry) checks the floor and answers with the same text; which paths exist today is not verified here.

## Open questions for Eng 1 (web)

1. The Settings row uses an editable text field with a GB unit and a Save button. The main Crew page has no editable number row today (the Review capacity page uses a stepper). Keep the text field, or a stepper (5 GB steps are awkward for a free-space figure)?
2. The lead thread: how a refused `crew_start` renders today is not drawn anywhere. The step label (`Start task: <name>`), the red mark with "Not started" and the sentence under the step are drawn here as a proposal.
3. The background list: a new state chip `Not started · Disk` and a row that has no spend. The list has no run detail view, so the row carries the whole reason.
4. Needs you: the could-not-start card shows only Dismiss for this reason; it needs the service to say so (see Eng 3, question 5).

## Could not verify

No live app: nothing is built, so every sentence about a disk refusal is design intent. Whether `crew_start` refusals reach the thread as a failed step with the text, and how the step row would look, was not checked in a running app. The lead's reply in the thread frame is an example, not code-owned text.
