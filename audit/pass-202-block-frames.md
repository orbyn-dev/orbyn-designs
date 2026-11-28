# Pass 202: the older G17 command-block frames against the app

Built by `kit/fix_engineer_pass_202.py` (standalone like passes 193, 196, 199 and 201: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections identical, section ids and their order stable, `html.parser` balance checked on the whole file; the big HTML was not edited by hand). The app was read only with `git fetch` and `git show` on origin/main `8e05e6f97` (29 Nov 2026). No frame was added or removed.

Asked for by pass 201: the `block-*` frames behind the app (pinned at `cc70228fc`). Kept untouched on purpose: `block-run-new-tab`, `-off`, `-failed` and every `redact-*` frame (Planned proposals), and `block-empty`.

## What the app draws now (and the old pictures did not)

Read in `BlockCard.tsx`, `CommandBlocks.tsx`, `FullscreenStrip.tsx`, `blockText.ts`, `web/src/styles/commandBlocks.css`, `TerminalDrawerBody.tsx`, `ClearBlocksDialog.tsx`, `terminalChip.ts`, `composerContext.ts` (`chipLabel`), `ComposerChips.tsx`, and the tests named below.

- The hover row is **Copy output, Run again, Filter output, Find in output, Collapse, More**. An idle header keeps room for all six (144 px), so the exit code sits further left than the old pictures drew it.
- **Send to agent** is a plain text button (no icon) in the foot of every finished, open block that has a command, not only a failed one; a running block and a full-screen program's block have none. It adds a terminal chip and toasts "Output added to your message". There is no Ask Crew beside it.
- **Filter output** and **Find in output** are built (icons in the row, a bar under the header).
- **Clear all blocks** is built in the tab menu, with its confirmation and toast.
- The full-screen strip is built: one bordered line "Full-screen program running · cmd" and "Blocks resume when it exits"; the finished blocks stay above it.
- **Ask Crew to fix / Start a crew with this brief**: no code in the web (`git grep` finds none), so still Planned.
- Narrow: the list is a container, `@container cb (width < 480px)` hides only Collapse and keeps the actions visible. No test measures a width.

## Verdicts, frame by frame

Beta only where the web draws it and a named web test covers it; Planned otherwise. Test names are in each caption.

| frame | was | now | verdict | what changed |
|---|---|---|---|---|
| `block-default` | Beta | Beta | fixed | hover row (Filter, Find); Send to agent foot on both blocks (plain, no icon); Ask Crew still marked Planned; caption: Send to agent, Filter, Find are built; test names; pin |
| `block-running` | Beta | Beta | fixed | idle header room 144 px; caption: no Send to agent while running, Filter and Find work on the live text; test names; pin |
| `block-failed` | Beta | Beta | fixed | Send to agent now as built (plain button, chip, toast, too-long message); Ask Crew marked Planned; hover/idle row; caption rewritten |
| `block-actions` | Beta | Beta | fixed | hover row with Filter and Find; Send to agent foot on both blocks; caption: order of actions, narrow, Send to agent built |
| `block-menu` | Beta | Beta | fixed | picture: git status gained its Send to agent foot, menu moved 39 px down to stay above More (the old menu/title overlap is gone); caption: Clear all blocks is built, the Planned "Run again in a new tab" row kept; test names. The menu rows themselves match the app (Copy command, Copy output, Copy both, Run again, Collapse, Collapse all) |
| `block-clear-menu` | Planned | **Beta** | fixed | label and caption only: built in the tab menu, `canSendPersonKey` rule, tests `TerminalDrawerBody.clear.test.tsx` ("offers Clear all blocks… after Copy all output…", split tab, no person key). Picture already matched (menu order, words) |
| `block-clear-confirm` | Planned | **Beta** | fixed | label and caption only: words match `ClearBlocksDialog.tsx` exactly (title, body, Cancel focused, red Clear all blocks); refusal toast added to the caption |
| `block-clear-empty` | Planned | **Beta** | fixed | label and caption only: toast words match ("Cleared 5 blocks. 1 running command kept.", "Cleared 1 block.", "There were no blocks to clear."); tests named |
| `block-filter` | Planned | **Beta** | fixed | label, caption, Send to agent foot; count "1 of 7 lines" became "1 of 6 lines" (the picture's block has 6 lines; the app does not count a final newline); the 7 is the test fixture's |
| `block-find` | Planned | **Beta** | fixed | label, caption, Send to agent foot; git status shown as its collapsed row so the foot fits. Bar matches the app (Previous match, Next match, Close find, "1 of 1", `<mark>`). ⌘F stays a proposal (named in the caption) |
| `block-collapsed` | Beta | Beta | fixed | hover row on the failed row gets Filter and Find; caption: Filter or Find on a collapsed block opens it |
| `block-long` | Beta | Beta | fixed | Send to agent foot; git status as a collapsed row (room); caption: the chip reads all pages of the output |
| `block-fullscreen` | Planned | **Beta** | fixed | the strip is built: picture is now one bordered line with the whole line bold as the app draws it, the "Planned, not built" line removed, a finished block above it; caption rewritten; tests "shows a strip instead of the block while a full-screen program runs", "leaves the command out of the strip's first line…", "shows the finished full-screen card…" |
| `block-fullscreen-ended` | Beta | Beta | kept (caption) | picture already right (Run again, Collapse, More; no Copy output, Filter, Find or Send to agent); caption says the running frame is built |
| `block-empty` | Planned (preview only) | Planned (preview only) | **kept, untouched** | words match the preview card in `CommandBlocks.tsx`; the real terminal draws nothing |
| `block-send-chip` | Planned | **Beta** | fixed | Send to agent is built: chip "npm test lines 1–6 · exit 1" with Copy and Remove terminal chip (was "npm test · exit 1 · 7 lines"), toast "Output added to your message", failed block hovered, Ask Crew marked Planned, the "Exit code 1" the app never draws removed. Tests: "adds the block to the message as a chip…", "is absent while the command runs…"; the chip is drawn by `ComposerChips.tsx` (`Composer.test.tsx` draws a terminal chip) |
| `block-ask-crew` | Planned | Planned | fixed (words) | Send to agent as the app draws it; evidence label "npm test lines 1–6 · exit 1"; caption says nothing in the web draws Ask Crew and updates the build order |
| `block-start-crew` | Planned | Planned | fixed (words) | same as `block-ask-crew` |
| `block-narrow` | Beta | **Planned** | fixed | no width test: the label is Planned for the layout. Row now Copy output, Run again, Filter, Find, More (Collapse hidden, as the CSS does); Send to agent no longer carries a Planned pill; caption: the rule is on the list's own width (under 480 px), not the window, so the 640 px picture is a drawer that narrow |

Result: 18 frames changed, 1 kept as is (`block-empty`). Beta 15 (was 9 of these 19), Planned 4 (`block-empty`, `block-ask-crew`, `block-start-crew`, `block-narrow`).

## The page note

"1636 screens" lives in the page's `<p class="note">` (`Sample data, not a real workspace. 1636 screens, each drawn at 1160 by 700…`). No generator keeps it: the older kits (for example `add_engineer_codemode_frames.py`) bump it by hand-written counts, and passes since then did not. The kit now sets it to the number of `<section id=` in the file after the pass: **1661**. The outside-bytes check ignores only that number.

## Seen on the way, left alone

- `docs/command-blocks.md` still says "Not in this version: Send to agent … and the full-screen frame while the program runs", and `docs/parity.md` G17 says "not built: Send to agent … the full-screen program frame" while `BlockCard.tsx` and `FullscreenStrip.tsx` have both. A doc lag for Engineering 1.
- The narrow frame is drawn in a 640 px window; the rule is on the list's width. Whether a real narrow window or a drawer beside a wide panel gets under 480 px is not verified.
- The Settings row says "Replaced by a grey mask." while a block shows plain dots (from pass 201, unchanged).
- Rename and Move to window in `block-clear-menu` are Planned pills from an earlier pass; not part of G17, not touched.

## Frames checked

Rendered with `tools/frame-pixels.mjs` from a scratch copy with `<meta charset="utf-8">` in front of the file, scanned with `tools/frame-contrast-overlap.mjs` on a scratch copy with a 2600 px-tall window, before and after.

- Viewed by eye (Read on the PNGs): Light `block-default`, `-menu`, `-filter`, `-find`, `-fullscreen`, `-send-chip`, `-start-crew`, `-narrow`; Dark `-long`, `-menu`, `-collapsed`, `-send-chip`, `-actions`; Dim `-long`, `-running`, `-narrow`, `-ask-crew`, `-fullscreen`. After the first render I fixed: git status header with no reserved room in `block-send-chip` and the Crew frames, the clipped foot in `block-long` and `block-find`, the menu position.
- Not viewed by eye (pictures unchanged or the change is a repeat of a viewed one): `block-failed`, `block-clear-*`, `block-fullscreen-ended`, `block-running` in Light and Dark, and the other theme of each frame above. Their pixels were scanned.
- Contrast from rendered pixels, all 18 frames: minimum 5.04 Light, 4.83 Dark, 5.08 Dim; none under 4.5 (the minimum is in the unchanged `block-clear-confirm`, same as before). The new "Copy" in the chip passes.
- Overflow, clip, outside-frame, below-the-fold: none in any of the 18 frames, in all three themes. Overlaps: only `block-clear-menu` 4, `block-clear-confirm` 2, `block-ask-crew` 6, `block-start-crew` 9 (a dialog or popover over the page, the same classes as before; `block-start-crew` has one more, text of the git status meta now sitting under the dialog). `block-menu` went from 2 overlaps to 0.
- Injected-overlap proof: flagged in every theme.

## Not verified

- The app was read from source and tests, not run. The web tests were read, not executed; a named test means a test of that name exists at `8e05e6f97`.
- Nothing was observed against a real service or the packaged app (G17).
- Whether `Composer.test.tsx` covers the terminal chip's Copy and Remove words: its terminal chip fixture was seen, the assertions were not read.
- No pull request was merged and nothing was published to the artifact server.
