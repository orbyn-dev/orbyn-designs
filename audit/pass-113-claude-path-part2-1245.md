# Pass 113: Claude path part 2 (app #1245) drawn as built

Page: `artifacts/engineer-designs.html`. Script: `kit/fix_engineer_claude_path_part2_1245.py` (idempotent: a second run prints "already applied" and leaves the file byte-identical, sha1 848b0deb847ee2ab2954e5615704d9094b57419c).
App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (origin/main 82a8d0fdd, #1245). HEAD never moved. The app was not run.
Ids, TOC links and the screen count (1595) are unchanged. Only the " (Planned)" TOC suffix moved with the label. Bytes outside the 42 changed sections are identical.

## What #1245 built (code)

- The picker lists the Claude engine as two sections, Claude (SDK) and Claude (CLI): `web/src/features/thread/composer/ModelPicker.tsx:157` (sectionsOf), `:142` (engineState), `:173` (sectionState), `:193`/`:198` (StateWord, HostStateChip), `:306` (writePath), chips `:436-457`, path head, notes and state rows `:465-497`.
- Width class `has-claude-paths` (`ModelPicker.tsx:388`, `:391`): `web/src/styles/model-picker.css:114` (320 px), `:119` (480 px), `:122` (list auto height). Head `:303`, state word `:324`, note `:348`, state row `:355`.
- Host line above the composer and in the picker: `web/src/features/enginehost/HostUi.tsx:108` (claudeHostSentence), `:120` (ClaudeHostActions), `:176` (useHostLine), `:198` (ClaudePathLine), `:227` (ClaudeComposerHostLine), `:244` (EngineComposerHostLine). Styles `enginehost.css:3` (.eh-gap), `:45` (.eh-line), `:95` (.eh-line.info).
- Failed run: `web/src/features/thread/items.tsx:194` (CLAUDE_HOST_FAILURES), `:197` (ClaudeHostFailureActions), `:213` (Notice); `ThreadBanners.tsx:100`; stopped tool row `toolCalls.ts:75` (callState), `.tcr.s-stop` in `toolcalls.css`; `.notice-error` `thread-ask.css:303`.
- Notes text: `product/engines/claudePath.ts:11`. Plan: `docs/sdk-default-plan.md` step 5.

## Task 1: the 22 frames that stayed Planned (pass 108)

All 22 are now **Beta** (caption "built"). Every drawn piece is built, so none stays Planned.

| ids | picture now | caption |
|---|---|---|
| claude-path-picker-sdk, -cli, -not-found, -signed-out, -host-unavailable, -host-mismatch, -host-restarting, each plus `-narrow` (14) | two Claude sections, plain dot and word state (not a pill), engine-host chip, notes, Use Claude (CLI) row; 480 px wide, 320 px narrow | states what the code draws (`ModelPicker.tsx:465-497`, `model-picker.css:114-122`), then "Not observed in a packaged turn" and a code-read line |
| claude-path-thread-host-restarting, -host-unavailable, -host-mismatch, -run-cut, each plus `-narrow` (8) | host line above the composer in `.eh-line` form (blue Info for waiting, red alert otherwise, buttons on the right); run-cut draws the stopped `tcr s-stop` row and the octagon icon | sentence and buttons as `HostUi.tsx:108-120`, `items.tsx:194-213`; narrow twin says the sentence wraps and nothing is cut |

## Task 2: the 19 older frames

All 19 are updated: the picker now draws the Claude engine as two sections (`ModelPicker.tsx:157-168`, `:388`, `:391`; `model-picker.css:114/119/122`), so "Claude Code" as one chip and one section is no longer what the app shows. None is left unchanged. "Claude Code" stays wherever the app still says it (the note "using your own Claude Code", the Claude Code page, `claudePath.ts:11`).

| id | change |
|---|---|
| composer, composer-no-effort | chip and sections as above; scroll demo kept (list height and window unchanged, thumb 62); Files menu moved right (left 470 px to 588 px) |
| model-picker, model-picker-scroll-end | same; scroll demo kept; thumb 62 / 63 |
| model-picker-narrow | same; cap label "300 px" became "320 px" (`model-picker.css:114`); thumb 61; chip row fades at the right edge |
| engine-picker-open-unmanaged, -states, -narrow | list and app height grown by 127 / 128 / 143 px so the rows the frame is about stay in view; fade on the chip row |
| acp-status-picker-states, -narrow | grown 127 / 143 px; fade |
| provider-picker, provider-picker-narrow | grown 128 / 143 px; fade |
| enginehost-picker-states, -missing, -narrow | grown 119 / 128 / 143 px; fade; the SDK-missing row gets the gap padding of `.eh-gap` (`enginehost.css:3`) |
| cursor-thread-first-run-engine, -narrow, cursor-thread-refused-engine, -narrow | grown 127 / 143 px so the ticked Cursor row stays in view; fade |

Also changed: `enginehost-states` (caption and height 1130 to 1175): "Planned in the picker and the thread" is now built (three sentences), and "Use Claude (CLI) in the picker, in the thread line and on the failed run (#1245)" is stated as built. The lines that need fields the service does not send stay Planned. The "Ready" sublines the old pictures drew under Claude model rows are not in the code and are removed.

## Task 3: stale sentences

No caption in the file still says the can't-send line reads "Claude Code can't send ... no other way to run here", or that Use Claude (CLI) is not built in the thread. The script asserts both are absent.

## Checks (local)

- Script idempotent; counts asserted; bytes outside the 42 changed sections identical; screens 1595; TOC links and ids unchanged; labels 451 Beta / 322 Planned (before 429 / 344).
- html.parser balance: 0 unbalanced among the changed sections; 0 for the whole file, old and new.
- Picture text of the 14 picker frames is identical to before (only pills restyled); the thread-line frames likewise; run-cut differs only by the removed note. The 19 older frames are identical outside the Claude chip and sections, sizes and fade (normalised and asserted).
- Contrast from rendered pixels (patched scratch copy of `tools/frame-contrast-overlap.mjs`, viewport height 2400), 42 frames x 3 themes: minimum 4.73 Light (claude-path-thread-run-cut, "failed"), 5.20 Dark, 5.43 Dim; all >= 4.5. 16 disabled and 79 covered rects skipped by rule.
- Overflow, clip and overlap scan (injected proofs detected: overlap 1, outside text 1, cut 1): all 22 new frames show no cut, outside or overlap in any theme. The older frames show only the expected scroll-clipped rows, ellipsis and chip-row fade cuts (17 frames with a cut, 0 outside, 1 overlap). The one overlap is in acp-status-picker-states-narrow and exists in the old file too.
- By eye (fresh headless Chrome per theme, `<meta charset="utf-8">` copy, one image at a time, after the final edit): the WHOLE section (title, caption and stage) of all 44 frames (22 new, 19 older, enginehost-states, enginehost-thread-send-disabled and its narrow twin) in Light, Dark and Dim, 132 single images. The frames changed by the follow-up (send-disabled x2, picker-missing, picker-narrow) were re-rendered and viewed after their last edit.

## Follow-up (review of #476)

Script `kit/fix_engineer_claude_path_part2_1245_followup.py` (idempotent), 4 frames:

| id | change | code |
|---|---|---|
| enginehost-thread-send-disabled, -narrow | the can't-send line draws red text (it drew the page colour) and radius 16 (was 12) | `.eh-line` `enginehost.css:45-54` (danger text on dangerSoft, radius-xl) |
| enginehost-picker-missing | the sentence prints the engine name: "This build does not include the Claude Code SDK." (was "the Claude SDK"); caption says so | `gaps.ts:40`, `gaps.test.ts:17` |
| enginehost-picker-narrow | the SDK-missing row drew a shortened "Runs through its claude program."; it now draws the code's whole sentence (list +30 px, app +30 px) | `gaps.ts:40` |

Caption on both SDK-missing frames: "the host chip, Not used, is a sample, since the core sends no sdk_missing state yet." Contrast after the edit: min 4.73 Light, 5.20 Dark, 5.43 Dim over the 44 frames (send-disabled red text is above those minima). Scan: no cut, outside or overlap on the 22 new frames or the 4 follow-up frames.

## Not verified, open questions

- Behaviour in a packaged build was not observed; pictures follow the code read at 82a8d0fdd.
- The SDK-missing host chip "Not used" is a sample: the core sends no sdk_missing state yet (now said in both captions).
- Update Orbyn is drawn only when an app update is ready; the sample assumes it is.
- The thread frames keep their own 660 px margin and cap.
- Older frames still draw pills on other engines' headings; the Claude sections now draw a plain dot and word, as the code does (`ModelPicker.tsx:193-198`). Left as is.
