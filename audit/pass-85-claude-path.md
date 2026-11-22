# Pass 85: the Claude path, Claude (SDK) and Claude (CLI)

Built on origin/main 570d20bc by `kit/fix_engineer_claude_path.py` (one new script). Idempotent: a second run prints "already applied", bytes identical (sha1 equal). 36 ids added (18 pairs, wide and narrow), 1 caption changed in place (`enginehost-detail-running`, stage identical). All Planned. App and docs read only (app origin/main 4166056bb).

## What the code says
- Nothing of the setting is built: no `claude_engine_path`, no Claude (SDK) or Claude (CLI) label; the engine is still "Claude Code" and the host is opt-in through ORBYN_ENGINE_HOST_CLAUDE=1 (docs/sdk-default-plan.md step 5 is Planned).
- Built and reused: the picker's host state row (HostUi.tsx PickerGapRow), the red line above the composer (ComposerHostLine), the Providers detail page and its host card.
- Service sentences used verbatim (host/state.rs problem(), host/outcome.rs): stopped and restarting; unavailable after repeated failures (reason is a sample); mismatch with both protocol numbers and Update Orbyn; the cut run.

## Frames (ids prefix claude-path-, each also with -narrow)
- picker-sdk, picker-cli, picker-not-found, picker-signed-out, picker-host-unavailable, picker-host-mismatch, picker-host-restarting
- thread-cli-switch (quiet Switch to Claude (SDK)), thread-host-restarting, thread-host-unavailable, thread-host-mismatch, thread-run-cut
- settings-sdk, settings-cli, settings-host-restarting, settings-host-unavailable, settings-host-mismatch (Claude path group on the Claude Code page, under Location)
- providers-list (two Claude rows with the helper lines)
Hosts down show "Use Claude (CLI)" and "Try again" (mismatch: "Update Orbyn" and "Use Claude (CLI)"); nothing switches by itself.

## Other frames that say "Claude Code" as an engine row (left as they are, 19)
composer, composer-no-effort, model-picker, model-picker-scroll-end, model-picker-narrow, engine-picker-open-unmanaged, engine-picker-open-states, engine-picker-open-narrow, acp-status-picker-states(-narrow), provider-picker(-narrow), enginehost-picker-states, enginehost-picker-missing, enginehost-picker-narrow, cursor-thread-first-run-engine(-narrow), cursor-thread-refused-engine(-narrow). They become the two Claude rows when Eng 1's picker merges. `enginehost-states` (stage text "the Claude SDK path is off") is stale after the 2026-11-22 decision; not changed here (stage text), for the next host pass.

## Checks (CI off, temporary: these are the local checks)
- Script asserts counts, ids stable, every byte outside the 36 new sections, the changed section, their 36 TOC links and the screen count (the count by script (+36)) identical, caption-only change with identical stage. Second run a no-op.
- html.parser: 37 of 37 balanced.
- By eye: 36 frames x Light, Dark, Dim = 108 images, one at a time, fresh headless Chrome per theme, after the final edit (images scaled to at most 900 px on the long side). One later label change ("Used by Claude (SDK)") touched 10 settings frames: pixel hashes proved only those 10 changed (all themes), and their 30 images were viewed again as crops.
- Scripted (not a substitute): contrast from pixels, 1825 text rects per theme, min 4.73 Light, 5.2 Dark, 5.43 Dim (nothing below 4.5; 0 disabled, 170 covered by the menu skipped). No overlap, clip or overflow flags in any new frame in any theme; injected overlap flagged (2 hits, 0 without). The tool ran unpatched (no color(srgb) crash).
- Narrow picker tab strips show four tabs so nothing clips.

## Open (code vs frames, for Eng 3 and Eng 1)
- Not found: the app writes "claude isn’t installed on this computer." with a Check again button; Eng 3's "Claude Code was not found. Install it, then try again." is drawn, no button.
- Try again on the restarting sentence: the host restarts by itself; drawn because Eng 3 lists it for every host problem.
- The settings screen is named Providers in the app; Eng 3 says Engines. Frames follow the app.
- Switch to Claude (SDK) also appears next to the radios in Settings (the same choice twice); drawn because it was asked for wherever the host-down actions are.
- Open on either Claude row in Providers goes to the one Claude Code page (assumed).
- Eng 3's apostrophe in "Orbyn's" is drawn as ’ like the rest of the page.
- The host chip on a Not found or Signed out SDK row (Running) is independent of the engine's state; confirm it should show.

## Not verified
Nothing ran: the setting, the labels, the actions and the notice are not built, so no behaviour was observed. The host-unavailable reason is a sample.
