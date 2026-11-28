# Pass 195: held-command, sidebar-count, Review-queue and Idle claims in the Crew frames

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_195.py`, exec'd last by `kit/crew.py` (after pass 194). 649 screens, ids stable, titles and groups unchanged. 11 sections edited; every other section is byte-identical (asserted in the script). A second exec prints "already applied". App read at `origin/main 7ee25e61f` by `git show` only; tests read, not run.

## Per frame

| Frame | Label | What changed |
| --- | --- | --- |
| `needs-one-source-board` | Beta (kept) | Removed the held-command card (its pill said the field has no such kind; `command_approval` exists but its id is the hold's, and `flow/board.rs` matches the field to tasks by id, so the board has no card) and the "The review waits for you" card (that is `merge_waiting`, already drawn). Drew the manual check instead. Needs you counts 3; sidebar Crew count removed (`CrewNavRow.tsx` draws none). Test name `a_dismissed_could_not_start_card_...` updated to the renamed test. Frame 800 px tall (was 1060, empty) |
| `needs-one-source-dashboard` | Beta (kept) | Picture unchanged. Caption: `command_approval` and `merge_gate_waiting` exist and are worded "A command to approve" / "A merge to release" (`waitingKindLabel`); only `model.test.ts` asserts either word, `rightNow.test.tsx` sends a question and a merge that waits, so the picture draws only tested rows. No Idle tile and no Idle count. The Inbox lists waits from separate routes |
| `needs-one-source-working-board` | Beta | Caption only: the "same 0 on the Inbox, Review queue and sidebar" claim is replaced (sidebar draws no count; Inbox reads separate routes; the web does not read the Review queue's count) |
| `kc8-resumed-stopped-again` | Planned | Caption "the sidebar's 1 is that row" removed; sidebar count removed from the picture |
| `needs-one-source-review-queue` | Planned | Lead ruling: `waiting_elsewhere` is design, the waits that have an Inbox row besides the queue's own lists. Skips `merge_waiting`, `background_review` (own lists), `command_approval`, `merge_gate_waiting` (no Inbox row yet). Line drawn for the final state: "5 more wait for you in the Inbox: 1 refused start, 1 question, 1 watch, 1 command, 1 merge", the last two with their own Planned pill (counted once Eng 1 builds the Inbox rows, M23 a and b). Whole line Planned for web |
| `needs-one-source-cleared`, `needs-one-source-merge-gate-waiting` | Planned | Review queue cell reworded to the same framing |
| `needs-one-source-idle` | Planned | Idle is a crew-level state only: the crew has had a task, none owns live work, the field names nothing; a crew that never ran stays "no workers yet". The per-member Idle row ("Holds no task", "idle 2h") is gone; the crew header carries "Idle" with a Planned pill. Core: Eng 2, web: Eng 1 |
| `levels-map`, `levels-l0-selfreported`, `join-joined` | Planned (tree) | The joined member's Idle chip removed (no per-worker Idle); caption sentence added |

## Left as found

- The Crew sidebar row still draws a count in roughly 150 other frames (the same drawn "4"). The claim "the sidebar count reads the field" was only in the frames above; the drawn counts elsewhere are a separate sweep.
- `needsyou-inbox` says amber is on "the sidebar and tab counts"; not changed.
- Pass 194's audit finding 2 now carries a correction pointer.

## Checks

`tools/frame-pixels.mjs` and `tools/frame-contrast-overlap.mjs`, fresh headless Chrome per theme, scratch copy with `<meta charset="utf-8">`: ten frames (dashboard is caption only) in Light, Dark and Dim. Min contrast 5.34 (Light), 6.03 (Dark), 6.5 (Dim). Overlap, clip counts equal the pre-change counts per frame (board 4 and 4 before, 3 and 3 now; levels and join frames unchanged); the injected-overlap proof was flagged each theme. `html.parser` balance of the whole file: 13 and 21 before and after. Viewed by eye (Read on the PNG): review-queue, idle, board, cleared, gate, kc8, join-joined, levels-map, levels-l0-selfreported, each in Light, Dark and Dim.

## Not verified

- No test names `waiting_elsewhere`'s skips; the framing rests on the code and the lead's ruling.
- `merge_gate_waiting` card sentence on the board: no web test names it, so it is not drawn.
- "Idle" as a crew-level state is a target; core and web build it later.
- Tests were read, not run; the board's Beta rests on jsdom tests (no pixels).
