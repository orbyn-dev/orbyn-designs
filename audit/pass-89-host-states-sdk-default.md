# Pass 89: engine host states say the SDK path is the default (Planned)

Built on origin/main f43e5cdd by `kit/fix_engineer_host_states_sdk_default.py` (one new script, run after `fix_engineer_claude_path_fixes.py`). Idempotent: a second run prints "already applied", bytes identical. No frame added or removed, ids, TOC links and screen count unchanged. 21 sections changed. Nothing is built: all still Planned where they were.

## What is true (app origin/main 215093d89, read only)
- Today the host runs for Claude Code only with `ORBYN_ENGINE_HOST_CLAUDE=1` (`orbyn-core/.../host/mod.rs`, `orbynd/src/main.rs`, `engine-host/src/main.mjs`); there is no `claude_engine_path`.
- Planned: `docs/sdk-default-plan.md` step 5 makes the SDK the default, the setting `claude_engine_path` (sdk default | cli), the flag an opt-out; a down host shows its reason and offers Use Claude (CLI); nothing switches silently.
- The 36 `claude-path-*` frames already draw Eng 3's strings (restarting, unavailable with reason, mismatch with Update Orbyn, run cut with Use Claude (CLI) and Try again, no Try again on Restarting, chips Running/Starting/Restarting/Can't start/Version mismatch). Reused, asserted present, not edited.

## Changed ids
- Stage and caption (2): enginehost-states (Not used no longer says "the Claude SDK path is off"; Restarting, Can't start, Version mismatch name what a Claude (SDK) thread shows; Planned footer says what exists today; frame 784 to 924 px so nothing clips), enginehost-card-states (Not used card: "Claude (CLI) is selected").
- Caption only, stage byte-identical (7): enginehost-detail-running, enginehost-list, enginehost-list-narrow, host-claude-history-edit-from-here, host-claude-history-edit-from-here-narrow, host-claude-history-outcomes, host-claude-history-outcomes-narrow (today's flag vs Planned default and setting).
- Task 2, caption only (12): attention-thread, attention-answer, attention-answer-yesno, attention-password, attention-hostile, attention-cleared-more, attention-badge, attention-many, attention-toast, attention-toast-password, attention-notification, attention-notification-password: the word Terminal beside the amber dot on the sidebar thread row tells a terminal wait apart from a run (lead ruling; the code decides).
- Untouched (asserted): all claude-path-*, engine-acp-*, engine-new-*, acp-status-* frames, the 19 old "Claude Code" row frames.

## Checks (CI off, temporary)
- Script asserts counts, bytes outside the 21 sections identical, caption-only stages identical, second run a no-op.
- html.parser: 21 of 21 changed sections balanced.
- By eye: 2 changed pictures x Light, Dark, Dim = 6 images, one at a time, fresh headless Chrome per theme, after the final edit (copy with meta charset). The 19 caption-only frames proofread as text, stage HTML asserted identical.
- Scripted (tools/frame-contrast-overlap.mjs, ran unpatched): 159 text rects per theme, min 5.05 Light, 5.31 Dark, 5.51 Dim, none below 4.5; no overlap, clip or overflow flags after the height fix (first run flagged a 10 px clip at 784/900 px; fixed); injected overlap flagged (1 hit, 0 without).

## Not verified
- Nothing ran: the setting, labels and actions are not built; strings are Eng 3's, the picker (Eng 1) is not merged.
