# Pass 201: G17 Run again in a new tab, and the redaction frames against the app

Built by `kit/fix_engineer_pass_201.py` (standalone like passes 193, 196 and 199: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections identical, the TOC gains exactly three links, existing section ids and their order stable, `html.parser` balance checked on the whole file). The app was read only with `git fetch` and `git show` on origin/main `fda96c5b6` (29 Nov 2026).

Asked by Engineering 1 (G17 command blocks): frames for (1) Run again in a new tab and (2) redaction.

## 1. Run again in a new tab: three new frames (all Planned)

What the app says: `docs/command-blocks.md` lists "Run again in a new tab" under "Not in this version" and describes nothing else about it. G17 in `docs/parity.md` repeats that. No code exists (`git grep` for "new tab" in `web/src/features/panels/terminal` finds none). So these frames are a proposal built from what the neighbouring code does, and each caption says so.

Built from the code that exists:

- New terminal (`TerminalDrawerBody.tsx` `open`): `startTerminal(threadId, {})`, then select the tab (`setActive`) and focus it (`setFocusId`); on failure `fail` shows the toast "Couldn't do that. <the service's message>" and changes nothing else.
- The service (`routes/terminal.rs` `open`, `host/terminal.rs` `open_named_with`): the shell starts in the thread's folder (`thread.cwd`), titled "Terminal" by default, and a thread holds at most 32 terminals ("A thread can hold 32 terminals.").
- Run again (`BlockCard.tsx`): `canRerun = rerunText(command) !== null && write !== undefined && !running`; `rerunText` refuses empty, over 4096 characters, a newline or any control character; Watch only gives the block no `write`. Tests: `CommandBlocks.test.tsx` "run again", `TerminalDrawerBody.blocks.test.tsx` "offers no Run again in Watch only", `blockText.test.ts` `rerunText`.

| id | what it draws |
|---|---|
| `block-run-new-tab` | the result of the click: a third tab "Terminal", selected, with the command in its input and a caret, no Enter, no output; the shell's prompt is a sample. Caption: same call as New terminal, same line and refusals as Run again, no service route; the block stays on its own tab; **the new tab opens in the thread's folder, not the block's `cwd`** (a label the web never opens), so a command typed after a `cd` can behave differently |
| `block-run-new-tab-off` | the block menu on a running block: Run again and Run again in a new tab both dimmed (the tab's own `canRerun` rule); the other off cases are listed in the caption |
| `block-run-new-tab-failed` | the new terminal could not be opened: no tab, nothing written, the block untouched, one toast "Couldn't do that. A thread can hold 32 terminals." (the service's text, a sample) |

`block-menu` gets one sentence in its caption pointing at the three frames.

Honest status: Planned for all three (not built, nothing for a web test to cover).

Open points named in the captions, not decided here: whether the line waits until the new shell can take input (the write goes through the terminal view's controls, which exist once the tab has mounted: not verified); what the person sees if the shell prints its banner after the line; the wording of the folder-not-trusted and folder-gone refusals (not read).

## 2. Redaction frames, re-judged

Checked against `docs/command-blocks.md` (Security, Decisions 4 and 5), `redactor.rs` (`dotted`: one `•` per hidden character), `host/blocks/store.rs`, the `redaction/README.md`, `SecretsSection.tsx`, `PatternDialog.tsx`, `ProjectsOffDialog.tsx`, `Secrets.test.tsx`, `BlockCard.tsx`, `terminalChip.ts`, `composerContext.ts`, `ComposerChips.tsx`.

| frame | was | now |
|---|---|---|
| `redact-block` | masks of 12 and 18 dots for a 20- and a 40-character key while the caption said one dot per character; hover row without Filter and Find; the Planned strip not marked in the picture; no Send to agent | 20 and 40 dots; hover row Copy output, Run again, Filter output, Find in output, Collapse, More (BlockCard.tsx); a Planned pill on the strip; the built Send to agent under the block; caption rewritten (built: the dots, the Terminal blocks switch; Planned: the grey chip, the "2 values hidden" line, Reveal here, and why the line needs a field the service does not send) |
| `redact-revealed` | said "Revealing is local" as if the web held the real values | **Reveal here cannot work on the service as built**: the service redacts before it stores and again before it answers, so the web never has a real value (docs/command-blocks.md Security, Decisions 5). Caption says so, says it needs an Engineering and security decision (the service would have to keep unredacted text and add a Person read), and says to build neither Reveal here nor Hide again from this frame. Picture: full 20- and 40-character AWS documentation keys (the old secret was cut to 30), the hover row, a Planned pill, Send to agent. Label stays Planned: the Designer decides whether it becomes Removed |
| `redact-chip` | chip text "npm run deploy · exit 0 · 4 lines"; tooltip "replaced with a label such as [hidden: AWS secret key]"; caption "Send to agent is not built" | Send to agent is built (commit 0b94ca316; `CommandBlocks.test.tsx` "adds the block to the message as a chip naming the command, its exit and its lines, and sends nothing"). Chip in the app's words: "npm run deploy lines 1–4 · exit 0" (`chipLabel`), with Copy and Remove ("Remove terminal chip"). Tooltip: "They were hidden as dots in the block, so the agent reads the same dots." (the chip carries the service's already-dotted text; the `[hidden: …]` label belongs to the message path, redaction README). Planned pill beside the chip: the "2 hidden" mark needs a count the service does not send (`CommandBlock` has no field, and dots a program printed cannot be told from dots the mask wrote). Block in the picture as `redact-block` |
| `redact-pattern-add` | "Matched 1 value" drew 24 dots | 32 dots: the app's `Masked` draws one dot per matched character and `sk_live_[A-Za-z0-9]{24}` matches `sk_live_` plus 24 |
| `redact-settings`, `redact-off-project`, `redact-manage-projects`, `redact-builtin-off`, `redact-pattern-remove`, `-menu`, `-error`, `-broad`, `redact-off-indicator` | | read against the app and left unchanged: every string checked agrees (intro, row titles and descriptions, "Replaced by a grey mask.", the dialogs' words and buttons, "Redaction on/off" in Manage). `redact-off-indicator` stays Planned: the web draws no "Redaction off" label in a thread header. `redact-settings-narrow` and `redact-ledger` were not re-read |

Labels: every changed redaction frame stays Planned. Beta needs the web to draw it and a named web test to cover it; what these frames add on top of the dots (the chip, the line, Reveal, the "2 hidden" mark) is not drawn by the web.

## Seen on the way, left alone (for the Designer)

- The `block-*` frames in the same group are behind the app (they were pinned at `cc70228fc`): Send to agent is built (the foot of a finished block, no Ask Crew), Filter output and Find in output are built and in the hover row, Clear all blocks is built (tab menu, confirm, toast; parity G17). Frames `block-actions`, `block-failed`, `block-default`, `block-send-chip`, `block-filter`, `block-find`, `block-clear-*` still say Planned or "not drawn". The three new frames draw the block as the app does now, so they differ from `block-actions` on purpose. A `block-*` refresh pass is the next step.
- `docs/command-blocks.md` still says "Not in this version: Send to agent" and `docs/parity.md` G17 says "not built: Send to agent", while `BlockCard.tsx` has it (a doc lag, for Engineering 1).
- The Secrets page's row says "Replaced by a grey mask." while a block shows plain dots; the grey chip around the dots is the Planned part.
- `redact-settings` says "Pattern changes apply to new output." The block store reads the terminal's rules when the terminal opens and again when it answers, so the rule may be narrower than that sentence; not changed, not verified.
- The page's note counts "1636 screens"; the file holds 1661 sections after this pass (it already differed). Not touched.

## Frames checked

Rendered with `tools/frame-pixels.mjs` (fresh headless Chrome per theme) from a scratch copy with `<meta charset="utf-8">` in front of the file, scanned with `tools/frame-contrast-overlap.mjs` on a scratch copy with a 2600 px-tall window.

- Viewed by eye (Read on the PNGs, Light, Dark and Dim): `block-run-new-tab`, `block-run-new-tab-off`, `block-run-new-tab-failed`, `redact-block`, `redact-revealed`, `redact-chip`, `redact-pattern-add`. Full-size for the first four in Light, then drawer crops of all six drawer frames in all three themes; `redact-pattern-add` full-size dialog crop in Light, Dark and Dim. `block-menu` changed only in its caption (not viewed).
- Contrast from rendered pixels, 8 frames per theme (the seven above and block-menu): minimum 5.23 Light, 5.20 Dark, 5.51 Dim; none under 4.5. The dimmed Run again icon is an inactive control (skipped as disabled by the scan); the disabled menu rows use the muted text colour, not opacity, so they are measured.
- Overflow, clip, outside-frame: none in the new and changed frames. `redact-pattern-add` flags 1 clip, 3 outside and 7 overlaps, identical to the unchanged file (a dialog over the page). Overlap: `block-run-new-tab-off` 2 (the menu over the composer and a block title, the same 2 as `block-menu`, intended).
- Injected-overlap proof: flagged in every theme.
- Moved the two popovers once after the first render (the menu so it does not cover the block header, the tooltip so it stays inside the column).

## Not verified, and left alone

- The app was read from source and tests, not run. Nothing here was observed against a real service or a real shell.
- Whether a command written into a just-opened tab arrives before the shell is ready (named as open in the caption).
- The service's wording for a folder that is not trusted or a thread folder that is gone on terminal open.
- Whether Run again in a new tab will be built as proposed: it is Planned and Engineering 1 rules on it.
- No pull request was merged and nothing was published to the artifact server.
