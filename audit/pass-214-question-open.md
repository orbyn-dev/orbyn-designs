# Pass 214: "Open" on a question row opens the thread

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_214.py`, exec'd last by `kit/crew.py` (after pass 213). 658 screens, no frame added, existing ids and order stable, 11 frames edited, 8 of them in the picture. A second exec prints "already applied"; the built file is byte-identical across runs. Bytes outside the 11 changed sections are identical to `main` (header, table of contents and screen count included).

App read at `origin/main a744c7b50` with `git fetch`, `git grep` and `git show` only; the app checkout never moved. Tests read, **not run**.

## Ruling applied

Open on a question row goes to the thread where the question was asked. It needs the thread id on the question item (core, Eng 2). No separate Questions-list target. No frame said the target was undecided (searched: Questions list, open target, undecided, thread id, "no thread"); the only "no thread" wording is the notification (below), which is a different click.

Caption clause on every edited question frame: "Open goes to the thread where the question was asked; needs the thread id on the question item (core, Eng 2)."

## Why Planned (evidence, app a744c7b50)

- `crates/orbyn-contracts/src/crew/needs_you.rs` header: an item carries "no path and no thread id".
- `web/src/features/crew/needsyou/model.ts`: `LIVE_KINDS` leaves `questions` out, so the live Inbox draws no question row.
- `needsyou/samples.ts` (Preview frame only): the question item has actions `answer` "Answer 3" and `open-thread` "Open thread". That is the app's own wording, so the label stays "Open thread" (not "Open the thread").
- `NeedsYouInbox.tsx` `act` has no `open-thread` branch: nothing handles it. No web test covers it, so the label rule keeps it Planned.

## Frames changed

| Frame | Picture | Caption |
| --- | --- | --- |
| needsyou-inbox | Planned mark added beside Open thread | clause + evidence |
| needsyou-inbox-off | same | same |
| needsyou-batch | same | same |
| needsyou-approval | same | same |
| needsyou-conflict | same | same |
| guard-needsyou | same | same |
| needsyou-demoted | same | same |
| needs-one-source-inbox | row 1 button "Open thread to answer" now "Open thread" (the app's word), with its own Planned mark | sentence rewritten: goes to the thread where the worker asked; clause + evidence |
| crew-card-answer | unchanged | clause (the dialog's Open thread is the same action; frame stays Planned) |
| dash-empty | unchanged | test name added to the order note |
| needs-one-source-dashboard | unchanged | same note (it also states Right now above No merges yet) |

Order note (both dashboard frames): "Order rests on the JSX in Dashboard.tsx ProjectView; rightNow.test.tsx 'still draws Right now for a repository with no merges, beside No merges yet' asserts both are drawn, not their order." Re-checked at a744c7b50: `Dashboard.tsx` line 203 returns the row then the empty state; the test (line 124) is unchanged.

## Looked at, left alone

- needsyou-narrow-panel, needsyou-source-error: the question row draws Answer 3 only, no Open.
- crew-board and Board-card frames, capacity-paused-card: the card's Open opens the task or the paused-card dialog, not a thread; already Planned in their captions.
- kc10-notify-question, -long, -hidden: the notification card's click opens the Inbox (`notify/text.ts` target `NEEDS_YOU_INBOX`; `text.test.ts` "points at the inbox when the item names no thread"). That is Eng 3's card, not the row's Open; unchanged. If the thread id lands, whether the card should open the thread is a question for Eng 3.
- needs-one-source-cleared: names the question row as Planned, no Open drawn.

## By eye

All 8 changed pictures viewed in Light, Dark and Dim (`tools/frame-pixels.mjs` on a scratch copy with `<meta charset="utf-8">`; spot-viewed needsyou-inbox Light, needs-one-source-inbox Dark, guard-needsyou Dim, needsyou-conflict Light; the other renders taken, scanned by tool). `tools/frame-contrast-overlap.mjs`: min contrast 5.34 Light, 6.03 Dark, 6.50 Dim, none below 4.5; no clip, none outside. Overlap flags only in the three frames with a dialog over the list (needsyou-batch, -approval, -conflict): the same flags exist on `main` (15, 5, 8); needsyou-conflict gains one pair ("Answer 3 | Self-reported"), text hidden behind the dialog scrim, not visible. `html.parser` balance 0 unclosed, 0 stray on every changed picture (asserted by the script).
