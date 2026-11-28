# Pass 197: the Crew sidebar count is design again, and the words on a Stopped card

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_197.py`, exec'd last by `kit/crew.py` (after pass 195). 651 screens (two new), ids stable, titles and groups of the eight edited frames unchanged. Every other section is byte-identical (asserted in the script; outside the sections only the TOC entries and the screen count moved). A second exec prints "already applied". App read at `origin/main f85ad3cbe` by `git show` only; tests read, not run.

## Part A: the sidebar count (lead ruling)

The count on the Crew row of the sidebar is intended design (Eng 1 builds it): it reads the one needs-you field, the same number as the Inbox, hidden at zero. The app draws none today (`CrewNavRow.tsx`: icon, "Crew", Preview), so it stays Planned: a caption note, never part of a Beta claim.

| Frame | Change |
| --- | --- |
| `crew-sidebar-row` | The dedicated sidebar frame: one line says the count reads the one field, same number as the Inbox, hidden at zero, Planned |
| `needs-one-source-board` | Count 3 drawn again (the field holds the three cards); caption says the Beta label rests on the cards, not on the count |
| `needs-one-source-board-narrow-panel` | Count 4 drawn (the field also holds the held command; the panel draws three cards) |
| `needs-one-source-inbox` | Count 4 drawn (the four rows, the Needs you filter's 4) |
| `kc8-resumed-stopped-again` | Count 1 drawn (the stopped-twice row of the field, the Inbox's 1) |
| `needs-one-source-working-board` | "Same 0 as the Inbox, the Review queue and the sidebar" restored, the sidebar part Planned and hidden at zero; Beta stays for the board's sentence and cards |
| `needs-one-source-review-queue`, `needs-one-source-cleared` | Caption sentences "draws no count" / "nothing to clear" replaced |

`needsyou-inbox` says amber is on "the sidebar and tab counts": it does not contradict the ruling (a sidebar count exists by design), so unchanged. `crew-sidebar-row` already said "(amber)", while the drawn count is not amber (neutral `.n`); left as found, owner to rule. `kc8-resumed-inbox` says "The sidebar's 1 is the shell's and no test of this page asserts it": still true, unchanged. About 150 other frames draw the sidebar count as before.

## Part B: the words per stop reason (Eng 1's request)

| Frame | State | What |
| --- | --- | --- |
| `kc8-stopped-reasons` | Planned | Stopped column of six cards: the muted second line "Stopped · <sentence>" for repeated_failure, budget, too_many_denials, injection_suspected, lead_stopped, and a Cancelled card with no reason that says nothing. No amber, no action, no raw code. Needs you rail 0, sidebar count hidden (none of these stops is a field row) |
| `kc8-stopped-could-not-start-dismissed` | Planned | A dismissed could-not-start card: "Could not start · <the service's sentence>" (the web draws that today, `BoardView.tsx`, `board.test.tsx` line 86), and plain "Stopped" without a sentence (lead ruling, instead of the web's fallback "The worker never ran."). No amber, no action. Sidebar count hidden: dismissing took it out of the field |

Caption rules: Cancelled with no stop_reason is silent; unknown or missing reason is silent, never a raw code; a service-sent sentence wins; engine_error and worker_stopped_twice are already drawn in `kc8-resumed-stopped-again`. The wording is the Designer's proposal sent to Eng 1; Planned until the web draws it with a test. No existing frame drew the dismissed card (the Stopped rail is collapsed in the board frames), so it was added, not fixed.

## Checks

`tools/frame-pixels.mjs` and `tools/frame-contrast-overlap.mjs`, fresh headless Chrome per theme, scratch copy with `<meta charset="utf-8">`: the ten changed or new frames in Light, Dark and Dim. Min contrast 5.34 (Light), 5.69 (Dark), 6.18 (Dim). Overlap and clip counts equal the pre-change counts (board 3 and 3, working-board 2 and 2, sidebar-row 0 and 4; the two new frames and the others 0); the injected-overlap proof was flagged in each theme. `html.parser` balance of the whole file: 13 and 21 before and after. Viewed by eye (Read on the PNG): both new frames in Light, Dark and Dim; board (Dark), inbox (Dim), kc8 (Light), narrow panel (Dim); the other themes of those four and the sidebar-row, working-board, review-queue and cleared frames were measured, not viewed.

## Not verified

- The sidebar count is a design target; no test or core read names it.
- The five sentences are proposals; the app draws none, so no test reads them.
- Whether the count is amber is open (`crew-sidebar-row` says so, the picture is neutral).
- Tests read, not run.
