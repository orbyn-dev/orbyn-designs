# Pass 194: parity row M23, the six needs-one-source frames

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_194.py`, exec'd last by `kit/crew.py` (after pass 192). 648 -> 649 screens. Ids stable, nothing removed; every other section is byte-identical (asserted in the script; outside the changed sections only the table-of-contents link and the "649 screens" note differ). A second exec prints "already applied". The harness's `dsh-ask.sh` was not needed: the frames were edited through the kit only.

App read at `origin/main 4d1a4c0ba` by `git show` only (the app checkout never moved). Tests read, not run. Source: Eng 3's audit `output/harness-crew/crew-tick-gap-2026-11-29.md` (M23) and `docs/parity.md` row M23.

## Per frame

| Frame | Label before | Label now | What changed |
| --- | --- | --- | --- |
| `needs-one-source-board-narrow-panel` | Planned | **Beta** (layout) | Redrawn to the arrangement `layout.test.tsx` asserts: Needs you and Running open, the other five groups collapsed behind counts; Needs you holds a question, a merge that waits and a manual check (kc3 words). The held command in the thread is the field's `command_approval`, which the board has no card for. The sidebar Crew count is gone (`CrewNavRow.tsx` draws none). Tests named: `layout.test.tsx` (two), `kc3.test.tsx`. Limit: jsdom, a ResizeObserver reporting 320, no pixels |
| `needs-one-source-idle` | Planned | Planned | Caption "Needs core: the member list (Eng 2), then web (Eng 1)". Idle row kept with its Planned pill (title now names the owners). A strip under the list shows the same moment in the built words of the Board, Inbox and dashboard |
| `needs-one-source-cleared` | Planned | Planned | Table redrawn per surface: Taskboard, Map, Dashboard built (as states, no test follows one transition); Inbox, Review queue, sidebar and Dismiss Planned. Sample is a field of four waits so the counts agree with the board rule (task cards only) |
| `needs-one-source-review-queue` | Planned | Planned | `waiting_elsewhere`: service built and tested, no web module reads it. The line now names kinds it can count (a refused start, a question, a watch), not "a command to approve and a merge" |
| `needs-one-source-inbox` | Planned | Planned | Four rows: question (Planned), the Inbox's own Approvals row (built, from the ledger, not the field), a merge that waits (Planned, opens the Review queue), a merge held at the gate (Planned). Built field kinds point to their own frames |
| `needs-one-source-merge-gate-waiting` | none | Planned (new) | The 12th kind. The service's words "A merge waits for your release." and where it shows: Taskboard card (Planned), Flow Merge cell (service), dashboard word "A merge to release" (tested), notification (tested), Inbox (none), Review queue (not counted), Merge queue tab (Planned) |

## Findings that changed the pictures

1. **The field has twelve kinds, not ten.** `command_approval` (id is the hold's) and `merge_gate_waiting` (id is the task's) are in `crates/orbyn-contracts/src/crew/needs_you.rs` and tested in `crates/orbyn-core/src/crew/tests/needs_you.rs`. The older captions said the field has no kind for a held command or a merge at the gate; both statements are corrected in the five frames above.
2. (Corrected in pass 195: this is design, not a gap; see `audit/pass-195-crew-heldcmd.md`.) **`waiting_elsewhere` leaves out four kinds** (`merge_waiting`, `background_review`, `command_approval`, `merge_gate_waiting`; `review_queue.rs`). The old Review-queue line "a command to approve and a merge" could never be sent. The exclusions have no test, so the caption says "from the code only".
3. **The sidebar's Crew row draws no count** (`CrewNavRow.tsx`), and the title bar's count is of waiting threads. Every "the sidebar's count is the field" claim was unsupported; removed from these frames.
4. **The web never calls the service's dismiss** (`POST /api/crew/needs-you/dismiss`); the Inbox keeps dismissals in browser storage.
5. **Flow's You cell reads the field only for `merge_waiting`**; the Merge cell reads the merge entry's own `waiting` state, so the gate wait shows on Flow from the entry, not from the field.

## Tell the engineers

- Eng 2: the crew member list (Idle), then `needs-one-source-idle`.
- Eng 1: the Board's empty line, "Nothing waits for you. The Inbox, the Review queue and the sidebar say the same.", names the sidebar, whose Crew row draws no count. When the Inbox reads the field, read the held command once (the ledger row and `command_approval` are one wait). `waiting_elsewhere` and the Inbox count differ on purpose.
- Eng 4: the cross-view run still needs the web open on the throwaway service.

## Not changed, found

`needs-one-source-board` (Beta) still carries two Planned cards and a caption sentence saying the field has no kind for a held command; the kind exists, but the board gets no card for it (hold id, not a task id), and "The review waits for you" on its fourth card is the same `merge_waiting` the third card words "The merge waits for you". `needs-one-source-dashboard` caption history says the same about the field. Not edited here (outside the six).

## Checks

Rendered with `tools/frame-pixels.mjs` and scanned with `tools/frame-contrast-overlap.mjs`: fresh headless Chrome per theme, scratch copy with `<meta charset="utf-8">`. Six frames, Light / Dark / Dim: min contrast 5.47 (Light), 5.69 (Dark), 6.18 (Dim), none under 4.5; no overlap, clip or outside-the-frame finding; the injected-overlap proof was flagged in each theme. 144 text rects are skipped as covered (panel cards under other elements, same as earlier passes). `html.parser` balance of the whole file equals the file before (13 and 21, both pre-existing); each new picture matches its sibling's balance.

Viewed by eye (Read on the PNG), all six frames in Light, Dark and Dim: the narrow panel, cleared, gate, idle, inbox and Review queue. Two frames were first cut off at the bottom (cleared, gate, idle) and were made taller before the final render.

## Not verified

- No web test follows an answer from one cross-view state to the next; "Built" in the cleared table means each state is tested, not the move.
- Dashboard `A merge to release`: the word is asserted by `model.test.ts`; `rightNow.test.tsx` uses other kinds.
- Flow Merge cell "Needs you": no named test found in this read.
- The Review queue's wording of the line, the Inbox rows' actions for the merge kinds, and "Release / Turn the task down" are sample wording for Planned UI.
- The narrow panel is Beta for the arrangement the jsdom test asserts, not a pixel measurement.
