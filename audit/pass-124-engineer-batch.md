# Pass 124: masking wording in the Library pictures, block-fullscreen caption, pattern menu icons

Script: `kit/fix_engineer_pass_124.py` (17 edits in 8 sections of `artifacts/engineer-designs.html`). Idempotent (second run prints "already applied"). Asserts: per-edit counts; section ids in order and count unchanged; TOC part byte-identical; stage of the two caption-only sections byte-identical; stage of the six picture sections equals the old stage with only the listed edits applied; bytes outside the 8 sections identical; html.parser balance of each edited section 0 before and after; no `stay hidden` / `are hidden in` left in any `workflow-*` picture. App read only with `git show origin/main:<path>` (origin/main 133474dce; clone HEAD never moved).

## Before and after, per id
| id | picture | caption |
|---|---|---|
| workflow-run, workflow-run-error | dialog: "their values stay hidden." -> "their values are masked in the output when they match exactly." | adds: the app's own text (`UseDialog.tsx:139`) still says "stay hidden" |
| workflow-env, workflow-env-repo, workflow-env-apply | page: "they are hidden in its output." -> "they are masked in its output when they match exactly." (same text in all three; `Pages.tsx:176`) | adds the same note (app text still says "hidden in its output") |
| workflow-env-apply | dialog (Planned): "they stay hidden in blocks" -> "they are masked in blocks when they match exactly" | "values are meant to stay hidden in blocks" -> "meant to be masked in blocks when they match exactly" |
| block-fullscreen (Planned, kept) | unchanged | adds: blocks above the strip stay visible (not drawn); strip has no Stop or Copy, Ctrl-C works in the program; trigger is a running block with `fullscreen=true` from the service, never the command text; the strip's command is the block's own (redacted) command as plain text, and when null the " · ..." part is dropped; caveat about the ~2 s lag (`CommandBlocks.tsx` `POLL_MS = 2000` while a block runs, 5 s idle) |
| redact-pattern-menu | menu rows lost the pencil and bin icons; Remove now has the danger colour (`mi red`) | adds: two text rows, no icons, Remove in the danger colour |
| redact-off-project | unchanged | "Terminal blocks and Crew objects are not affected" kept (it is true) and now cites why |

## Evidence
- Masking: `docs/execution-profiles-and-library.md` redaction rule 3 (line 465-471): values are masked in a workflow run's terminal output by exact match; a transform (base64, reversed, sliced) is not caught. Same as passes 121 and 122.
- Other `workflow-*` pictures: every text node of all 20 `workflow-*` stages searched for hidden/stay/never/mask/secret/output. Only the five above carried the promise (workflow-detail's `Environment: ... values stay hidden` line from `Pages.tsx:58` is not drawn in the picture).
- Pattern menu: `SecretsSection.tsx:162-172` passes `{ label: "Edit" }` and `{ label: "Remove", destructive: true }`, no `icon`; `Menu.tsx` draws `item.icon` only if given; `base.css:752` colours `[data-destructive]` with `--color-danger`. So the pencil and bin were not in the app.
- redact-off-project: `redaction/api.rs` (`redactor_from`): "The terminal set reads no project, so every project shares its one entry"; `Core::redactor` comment: "Crew does not come through here: it uses `Redactor::locked`, which no setting reaches". `settings.rs redactor()` checks `projects_off` only for `Surface::Agents`. True as drawn.

## By eye
The six frames whose picture changed (workflow-run, -run-error, -env, -env-repo, -env-apply, redact-pattern-menu) viewed as a whole frame (caption, pill and picture in one image), Light, Dark and Dim (18 images), after the final edit, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, 1400x2400, theme set by the page's own switch. The dialog sentence wraps to three lines and fits in both dialogs; no overlap or clip seen. The two caption-only frames (block-fullscreen, redact-off-project) were rendered and scanned but not viewed; their captions were proofread as text.
Contrast from real rendered pixels (patched scratch copy of `tools/frame-contrast-overlap.mjs`: `color(srgb)` parsed, viewport height 2400; text made transparent for the background shot) over all text inside the pictures of the 8 frames, 461 rects: minimum 5.04 Light, 4.83 Dark, 5.08 Dim (redact-off-project "Turn off redaction"); nothing under 4.5. Caption text was not measured here (page tokens, unchanged).
Overflow/clip/overlap scan: clip and outside-frame results are identical to the base file in all 8 frames (the 5 px `emain` clip in redact-* is pre-existing). Overlaps are dialog or menu over the page behind it, by design; before/after identical except workflow-env-apply, where the page text behind the scrim wraps differently. Proof the scan sees overlaps: an injected text span over real content in workflow-run raised the count from 2 to 3 in every theme.

## Flagged, not changed
- The app's own copy overclaims: `UseDialog.tsx:139` ("their values stay hidden"), `Pages.tsx:58` and `:176`. The pictures now say what the code does; the app text should follow.
- redact-pattern-menu picture places the menu over the pattern row's own ⋯ button; the app places it 4 px below the button (`SecretsSection.tsx` `box.bottom + 4`). Position not redrawn.

## Not verified
App not run; all from code and docs at origin/main 133474dce. The 2 s caveat is read from the poll constant; the service-side moment `fullscreen` is set was not traced. `audit/queue-2026-11-22.md` was not present in the worktree, so its last two sections were not read.
