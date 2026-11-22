# Pass 80: engine host gaps B (Claude history, Codex, Cursor)

Built on origin/main 3ae2c59e by `kit/fix_engineer_parity_gaps_b.py` (one new script). Idempotent: a second run prints "already applied". 16 frames added (screen count +16), 23 changed (22 caption only, 1 sample line); bytes outside those sections are identical, asserted by the script. Code read-only: orbyn-engineering origin/main 3e0ffb950 (#1148, #1150, #1022).

## What the code says
- #1148 (Claude rollback, readHistory, readSubagent) is Node host only. HostDriver hands history and revert_session to the Rust driver; host/tests/control.rs asserts the core sends the host no rollback. A host Claude rewind leaves a handoff; any refusal is silent (checkpoints.rs), so available, unavailable and failed look the same. No screen reads readSubagent.
- #1150 (Codex on the host) is Node host only: HostHub has slots for claude and cursor, none for codex; DeltaMapper has no Codex mapper.
- #1022 (Cursor) is built in the service behind ORBYN_ENGINE_HOST_CURSOR=1 (no setting). The web draws the cards, but cursorThreadApi is a stub (cursorthread/api.ts): Continue and Run this thread without approvals fail with "This service does not offer that yet.", and the Details Engine row never reads the notice.
- Engine host card "It can" row needs capabilities the service does not send yet (Planned).

## New frames (16)
host-claude-history-edit-from-here(+narrow), -rewound(+narrow) (Beta); -outcomes(+narrow) (Planned); host-codex-differences(+narrow) (Planned); host-cursor-built-hidden(+narrow), -continue-failed(+narrow), -override-running(+narrow), -crew-start-refused(+narrow) (Planned, built behind a flag).

## Changed
- cursor-thread-* (15): "Planned until Cursor SDK use is allowed" became "built behind a flag" with the flag; "Engineering builds the refusal" became built (409 engine_mode_refused); stub notes on first-run, refused and acknowledged frames.
- engine-acp-codex-* (5), enginehost-list(+narrow): captions say Codex has no host slot and which rows exist.
- enginehost-detail-running: "It can" sample follows the new hello list; caption names the three words the card would print raw.

## Questions (Eng 2 core/HostDriver, Eng 3 host families)
1. Swap the cursorThreadApi stub for the real notice and send-without-approvals calls (Eng 2/3).
2. hostText.ts CAPABILITY_WORDS lacks readHistory, readSubagent, stopTask: they print raw (Eng 3).
3. Does the core plan to call host rollback/readHistory/readSubagent? No subagent transcript screen is drawn, none is specified (Eng 2).
4. Codex host: no Rust slot; ORBYN_CODEX_SANDBOX and goal control have no host counterpart; Full access has no host equivalent (Eng 3).
5. Three Cursor/Crew wordings exist (chip reason, router sentence, thread notice), not unified.

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside changed sections identical, TOC and screen count by script.
- html.parser: 43 sections balanced.
- By eye: 17 stage frames x Light, Dark, Dim (51 images), one at a time, fresh headless Chrome per theme, from a copy with meta charset, after the final edit, on current main. The 22 caption-only frames were proofread as text.
- Scripted (tools/frame-contrast-overlap.mjs, 17 frames): contrast min 5.05 Light, 5.69 Dark, 6.18 Dim; none below 4.5; overflow, clip, overlap: none; 8 disabled and 119 covered texts skipped; injected overlap flagged in each theme.

## Not verified
- Nothing ran against the app; no real Claude, Codex or Cursor turn on the host.
