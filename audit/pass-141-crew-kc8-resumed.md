# Pass 141: Crew KC8 "Resume after restart" (7 Planned frames), plan row KC8 in crew-kiro-gaps.md

Page: `artifacts/crew-designs.html` (588 screens after rebasing on KC2 and the KC5 rulings, was 581 on main). Script: `kit/fix_crew_kc8_resumed.py`, exec'd last by `kit/crew.py` (after `fix_crew_pass_138.py`). `crew.py` rebuilds the page, so a second run, and the script alone, give the same file; bytes outside the 7 added sections and their 7 TOC links are identical to the page before (checked), no existing id changed. All frames are Planned: nothing resumes a task after a restart today.
Plan: docs/crew.md "Kiro Crew features" row KC8, parity row M28 (docs/parity.md). Owner Eng 2. Sources: Kiro Crew docs, reviewed for ideas, nothing copied. App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (HEAD never moved).

## What the app does today

- `crates/orbyn-core/src/crew/recover.rs`: on start, a task left `verifying` is verified again; a task left `running` whose worker has no active run and nothing queued is ended through `end_for_run(.., RunState::Failed)`; every budget timer is set again with `budget_left(created_at, minutes, now)`. A task with a forge correction is skipped.
- `settle.rs` `end_for_run`: the task becomes `stopped`, stop reason `engine_error`, summary "The worker's engine stopped with an error." No resume exists and no ledger row says a restart happened.
- `flow/board.rs` `column_of`: `stopped` sits in Stopped · Cancelled; only `needs_person` is Needs you. A stopped task with `engine_error` has no inbox item today (the inbox rows for stops are the trip wires only: too many denials, possible injected instructions).
- Flow zoom (`FlowZoom.tsx`): header "Round N" and the state, Brief with Budget, Gates, a Rounds line.

## New frames

| id | draws |
|---|---|
| kc8-resumed-card | Board, wide: the task stays in Running; its card gains "Resumed after a restart from round 3." under its files (refresh mark). Needs you 0, no sidebar count |
| kc8-resumed-card-narrow | The same line on the card in the 320 px panel list; Needs you group closed at 0 |
| kc8-resumed-detail | Task zoom at 640 px: note "Resumed after a restart from round 3. Same key and budget." plus one sentence; header Round 4 · running; stage list with Build running and the rest Waiting; Brief box adds Used 17 turns · 18 min and Left 23 turns · 12 min, "Carried over; no new budget."; Rounds 1 to 3 verified, round 4 resumed after a restart |
| kc8-resumed-timeline | Ledger (Planned Report page): round 3 verified, "Orbyn restarted. The worker's run was lost.", the resume sentence with budget left in Notes, round 4 started |
| kc8-resumed-stopped-again | Board after the second death: card in Stopped · Cancelled, "Stopped · engine error: The worker's engine stopped with an error. It had already resumed once, so it did not resume again. Round 3 is the last verified round." No button |
| kc8-resumed-stopped-again-timeline | Ledger for the same: resume, round 4, second restart, Stopped entry with the reason, last verified round in Notes |
| kc8-resumed-inbox | Needs you inbox: one row "Stopped · engine error" in the shape of the existing stop rows (Open, Dismiss); a muted line says a resumed task is not listed. Sidebar, tab and filter all read 1 |

Words: the first sentence of the stop is today's stored text; everything else is Planned. "Same key and budget" is the plan's wording; the answer key is never shown, the person only reads that it is unchanged. Placement: board frames after `crew-budget-exhausted`, narrow after `crew-board-narrow-panel`, zoom after `flow-narrow-window`, ledger frames after `crew-ledger-redaction-locked`, inbox after `needsyou-stop`. No risk chip appears, so `web/nav/redirect.ts` is not used.

## Open questions

Eng 2
1. The rule. The plan row says a task resumes once, then stops as today. The brief for this pass says "one resume per restart". Frames draw: first death resumes; a second death (a second restart) stops. If each restart may resume once, a second restart would resume again and the stopped-again frames only apply to a worker that dies twice in one run. Which is it, and where is the count kept?
2. "Round". The Flow view numbers rounds (review and fix loops); `recover.rs` and the task row have no round count. What is "the last verified round" in data, and is "of N" ever shown? The frames say "from round 3" and never "of 5", because no round cap exists.
3. Budget. `budget_left` counts minutes from `created_at`, so the time the app was closed is spent. The detail frame says so in one line; should downtime count, or should the timer restart from the resume?
4. Which tasks resume: a builder task only, or also a reviewer lane or a fix task? A task with a forge correction is skipped today.
5. Does the lost turn count in "turns used"? The frames count the turns up to the last verified round (17 of 40).
6. Ledger. Who writes the two restart entries and the resume entry (Crew, not a worker)? The ledger has none today.

Eng 2 and Eng 3
7. The inbox row. Today an `engine_error` stop is not an inbox item (it only sits in Stopped · Cancelled); the brief for this pass expected one. The inbox frame draws it as Planned. Does KC3's one needs-you field include a stop the person has not seen? If not, drop `kc8-resumed-inbox` and the sidebar 1 in `kc8-resumed-stopped-again`. (The caption of `crew-budget-exhausted` says a stopped card shows in Needs you; the code puts it in Stopped, so that frame is a separate slip.)

Eng 1
8. The card line is one extra `.ln` row; the zoom note and the two Brief rows are additions to `FlowZoom.tsx`. The inbox row reuses the stop row; Dismiss stays device-only.

## By-eye and checks

Every frame viewed whole, one image each, in Light, Dark and Dim (fresh headless Chrome per run, copy with `<meta charset="utf-8">`, after the last edit). Contrast from real pixels (`tools/frame-contrast-overlap.mjs`, scratch copy patched for `color(srgb)`, viewport height 2400): 457 text rects per theme, minimum 5.34 Light, 5.69 Dark, 6.18 Dim, 0 below 4.5. Overflow, clip, outside-frame and overlap scans: 0 in all 21 runs; injected overlap proof flagged 3 overlaps in each theme. `html.parser` balance: 0 unclosed or crossed tags in the 7 sections.
