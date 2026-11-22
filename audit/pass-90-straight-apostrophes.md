# Pass 90: ACP start_issue sentences with the service's straight apostrophes (code decides)

Built on origin/main 791e58e4 by `kit/fix_engineer_acp_straight_apostrophes.py` (one new script, no new frames). Idempotent: a second run prints "already applied". 21 frames changed, all pictures (the sentences are drawn in the stage; 18 of them also quote the sentence in their caption). 0 TOC lines, ids and screen count unchanged, asserted by the script.

## Rule
The service writes the two start_issue sentences with straight apostrophes (orbyn-core agents/driver/acp/mod.rs, app origin/main): "<name> isn't signed in. Run <command>, then try again.", "<name> isn't signed in. Sign in with its own app, then try again." and "Couldn't run <name>. <reason>." The app shows them as sent (#1198: banner = start_issue.message alone). Pass 88 drew typographic ones. Now straight, in those two sentences only: 76 "isn't signed in." and 56 "Couldn't run <name>." (names Kiro, Factory Droid, Kimi Code, Oh My Pi, GLM, Mistral Vibe, <Name>), in pictures and caption quotes.

## Left as it was (not a service sentence)
- The web's own path form "Couldn’t run <path>." (ProviderDetail.tsx, typographic in the app): s-x-provider-states, engine-acp-codex-failed, the Pi and Muse Code rows of engine-new-error, the captions that mention it.
- "Couldn’t start the server..." (OpenCode serve row), the Couldn’t run status chip in t-gate-log.
- "<Name> isn’t installed on this computer." and "omp isn’t installed..." (Not installed notes in the six engine-acp-*-states and the picker frames): not a start_issue sentence; the service sends no such text in the code read. Not changed, so those pictures now mix a straight and a typographic apostrophe. Question below.
- "Claude Code isn’t signed in." (english-signedout), and the Crew sentences (crew-designs.html: "codex isn’t signed in." comes from the web, crew/map/model.ts, typographic).

## Frames changed (21)
engine-new-list, engine-new-list-narrow, engine-new-signin, engine-new-error, engine-new-kiro-signed-out, engine-new-droid-error, engine-acp-list-signed-out, engine-acp-list-failed, engine-acp-list-failed-narrow, acp-status-list-mixed, acp-status-list-signed-out-narrow, engine-acp-kiro-states, engine-acp-droid-states, engine-acp-omp-states, engine-acp-vibe-states, engine-acp-glm-states, engine-acp-kimi-states, engine-picker-open-states, engine-picker-open-narrow, acp-status-picker-states, acp-status-picker-states-narrow.
Caption-only frames: none (every changed frame has the sentence in its picture).

## Questions
- Where the app draws "isn’t installed on this computer." and the picker's "<program> isn’t installed...": straight (service) or typographic (web)? Not found in the code read; left typographic.

## Checks (CI off, temporary)
- Script: counts per frame asserted (76 + 56 sentences, 21 frames, stage counts), second run no-op, bytes outside the changed sections identical, undoing the change on each changed section gives the old bytes back (nothing else moved), ids, TOC lines and section count identical.
- By eye (headless Chrome, fresh per theme, one image at a time, final file, `<meta charset="utf-8">`): 21 pictures x Light, Dark, Dim = 63 images; sentences straight, no reflow, clip or overlap introduced.
- Scripted (tools/frame-contrast-overlap.mjs, 1092 text rects per theme): min contrast 5.05 Light, 5.31 Dark, 5.51 Dim (none below 4.5); the clip/overflow/overlap flags that exist (picker chip strip, picker frames) are identical to origin/main for all 21 frames; injected overlap flagged in every run.
