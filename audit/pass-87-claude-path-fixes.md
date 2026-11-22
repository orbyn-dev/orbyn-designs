# Pass 87: lead rulings on the claude-path frames

Built on origin/main 0aab65aa by `kit/fix_engineer_claude_path_fixes.py` (one new script, run after `fix_engineer_claude_path.py`). Idempotent: a second run prints "already applied", bytes identical (sha1 equal). No frame added or removed, ids and TOC links stable, screen count unchanged. 20 sections changed (16 stage+caption, 4 caption-only). All still Planned. App read only (origin/main, `web/src/features/enginehost/gaps.ts`, `InstallPanel.tsx`).

## Rulings applied
1. Not found (`claude-path-picker-not-found`, `-narrow`): the app's words, "Not installed" / "claude isn’t installed on this computer." plus a Check again button on both Claude rows (gaps.ts `not_found`, action `check_again`). No settings or providers frame draws a not-found state, so nothing else changed for this ruling.
2. Restarting (`claude-path-picker-host-restarting`, `claude-path-thread-host-restarting`, `claude-path-settings-host-restarting`, each + `-narrow`): Try again removed (gaps.ts: restarting has no action). Sentence and Use Claude (CLI) kept. Unavailable keeps Try again (`can_retry`).
3. Settings: the second Switch to Claude (SDK) under the radios removed (`claude-path-settings-cli`, `-narrow`). The quiet switch stays in `claude-path-thread-cli-switch`.
4. Providers section name: already so. 5. Open on either Claude row goes to the one Claude Code page: kept.
6. "Your threads keep their history on both." became "Both paths use the same transcript files." in the 10 settings stages; captions that said the same (`picker-cli`, `thread-cli-switch`, + narrow) now use the new wording.

## Changed ids
- Stage and caption (16): claude-path-picker-not-found, claude-path-picker-host-restarting, claude-path-thread-host-restarting, claude-path-settings-sdk, claude-path-settings-cli, claude-path-settings-host-restarting, claude-path-settings-host-unavailable, claude-path-settings-host-mismatch, each also -narrow.
- Caption only, stage byte-identical (4): claude-path-picker-cli, claude-path-thread-cli-switch, each also -narrow.

## Checks (CI off, temporary: these are the local checks)
- Script asserts every count, every byte outside the 20 sections identical, caption-only stages identical, second run a no-op.
- html.parser: 36 of 36 claude-path sections balanced.
- By eye: 16 changed frames x Light, Dark, Dim = 48 images, one at a time, fresh headless Chrome per theme, after the final edit and after the rebuild on 0aab65aa (the rebuilt PNGs were byte-identical to the first render). Caption-only frames proofread as text.
- Scripted: contrast from pixels (patched scratch copy for color(srgb)), 840 text rects per theme, min 5.05 Light, 5.2 Dark, 5.51 Dim, nothing below 4.5 (0 disabled, 92 covered by the menu skipped). No overlap, clip or overflow flags; injected overlap flagged (2 hits, 0 without).

## Not done / open
- `enginehost-states` stage text ("the Claude SDK path is off") is still stale after the 2026-11-22 decision; not named in the ruling, left for the host pass.
- The 19 old "Claude Code" row frames are unchanged until Eng 1's picker merges.
- Nothing ran: the setting, labels and actions are not built.
