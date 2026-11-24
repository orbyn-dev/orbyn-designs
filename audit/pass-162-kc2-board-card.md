# Pass 162: the KC2 Board card, drawn as the app does

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_162.py`, exec'd last by `kit/crew.py` (after pass 160). It adds one section, `kc2-close-lead-could-not-stop-board`, right after `kc2-close-lead-could-not-stop` (same 1160 by 700 layout; the picture is that frame's picture with the card, the inbox row and the header pill redrawn). No other section changes (asserted equal before and after; ids and order stable; 634 to 635 screens).

Check first: `kc2-close-lead-could-not-stop-board` did not exist in the page (grep: only `kc2-close-lead-could-not-stop`), so it is added.

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 75cb562e9, the merge of #1434; HEAD never moved): `web/src/features/crew/board/BoardView.tsx` (`Card`), `board.css`, `model.ts`, `CardMenu.tsx`; `web/src/features/crew/needsyou/NeedsYou.tsx` (`NeedsRow`), `assemble.ts` (`couldNotStopItems`, `WORKER_MAY_RUN`); tests `web/src/features/crew/board/board.test.tsx` and `web/src/features/crew/needsyou/couldNotStop.test.tsx`, both under the describe "a card whose worker could not be stopped (kc2-close-lead-could-not-stop)"; `web/mock/board.ts` and `web/mock/needsyou.ts` for the sample.

## What the picture draws (and where the old frame differed)

| element | new frame (the app) | `kc2-close-lead-could-not-stop` (earlier design) |
|---|---|---|
| card line | `Could not stop · The worker could not be stopped. Stop it again.` on one amber line, "Could not stop" bold | two lines: "Could not stop", then "Its worker may still be running." |
| card lines | kind, "updated now", card menu, name, `codex` / `GPT-5.5 · Medium`, `owner Lead` | no menu, `GPT-5.5` only, a locked-files line the app does not draw, no owner |
| button | Stop again, primary, small | Stop again, ghost |
| row | `Could not stop: <name>`, `codex · GPT-5.5`, the same sentence, Stop again (primary), Open task | adds "test · cancelled when the lead was settled" and a Planned pill, and the earlier sentence |
| header | no Planned pill | Planned pill (the settle's cancel is planned) |

Covered by named tests: the amber line word for word and the button under it ("says Could not stop with the service's reason, not a question, and draws Stop again under it"); one click sends one cancel call, so Stop again asks nothing first ("sends one POST to the task's cancel and says what the service answered"); off from another computer ("keeps Stop again off from another computer, with the reason", not drawn); a question card keeps its own amber line and gets no Stop again; the row's name, engine and model, sentence, both buttons and no Dismiss ("is a row with the task's name, ..."); Open task goes to the Flow view.

Drawn as the app draws it, asserted by no test on this card: kind, "updated now", the card menu, engine and model lines, `owner Lead` (board.test.tsx asserts `owner Lead` on another card), the amber ground. The caption says so. No Planned pill is drawn: everything in the picture is built.

KC2 rulings: a "Could not stop" card plus a Needs you row; no Undo; Stop again with no confirm; Settle and Archive wording stays in the settle frames; no task transfer drawn. "Files the workers changed stay as they are." is the settle confirm's line (`CloseLeadDialog.tsx`), so the caption places it there and the card does not carry it. The caption makes no absolute that code plus a test does not enforce (the earlier frame's "never restarts the task" and "Crew has no task transfer" are not repeated).

## Tell Eng 1 and the lead

1. `kc2-close-lead-could-not-stop` still draws the earlier words for the same card. Not changed here (the task named one new frame). Say if you want it redrawn to the app too, or its Board half removed.
2. The sample is the app's, cropped: the app's `crew-could-not-stop` Board also holds Queued, Routed, Running and Passed cards and a second Needs you card (the question). This crop keeps the old frame's empty rails; the caption says they are sample data not drawn.
3. The card's `<b>` for "Could not stop" has no rule in `board.css`, so it renders in the browser's bold, heavier than the 500 the house style uses elsewhere. Drawn as the app does; a minor mismatch with the Orbyn weights if you want it changed in the app.

## Evidence

- Rebuild twice: same sha256 (f5f729db...); the script alone (`python3 kit/fix_crew_pass_162.py`) gives the same bytes; a second exec in one namespace prints "already applied". Diff against origin/main: only the new section and its table-of-contents entry.
- html.parser (void and self-closing handled): 0 mismatched, 0 unclosed in the new picture (asserted in the script). Assertions: the section is absent before; the source frame is found once; every replacement matches once; app words present; old design words absent; no Undo, Dismiss or transfer words; three "Stop again" in the picture.
- By eye (fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`): the whole new frame viewed in Light, Dark and Dim after the final build; nothing clipped, nothing overlapping.
- `tools/frame-contrast-overlap.mjs` per theme: 58 text rects each; minimum contrast 5.34 (Light), 6.67 (Dark), 7.18 (Dim), none below 4.5; overlap 0, clip 0, outside 0; the injected-overlap proof is flagged (3). 15 text rects per theme were skipped by the scan as covered (its elementFromPoint test); I did not list them one by one, and the screenshots show nothing covering the card or the row.
- Not verified: the app was not run, and nothing was compared to a rendered app screenshot; the words and structure come from reading source and tests. The tests were not run here.
