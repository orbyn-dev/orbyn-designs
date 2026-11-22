# Pass 56: ACP engines and Codex on the engine host (Providers list and engine page states)

Built on origin/main bc6247bb by `kit/fix_engineer_acp_engines.py` (one new script). Idempotent: a second run is a no-op. 18 new ids (`engine-acp-*`), 10 `engine-new-*` frames changed in place. Read against app origin/main 6dab5a33 (read only).

## What the code says (code decides)
- Only the engine host's generic `acp` family exists (#1141, `acpAgents.mjs` ships the `default` entry only). The Rust `HostHub` has slots for claude and cursor; `DeltaMapper::for_family` knows claude. There is no `acp` or `codex` host family and no flag for either (Eng 4 confirmed: per-agent entries and the codex family are being written, not merged). So every host row, card and state in these frames is Planned.
- `known.rs` holds Kimi Code (`kimi acp`); Kiro, Droid, OMP, Mistral Vibe and GLM are not in it. The host starts Kiro as `kiro-cli acp --agent-engine=v3 --auth-method=cli` (Eng 4); Kiro's autopilot is never turned on. Droid, omp, vibe, glm are the lead's program names. Kimi's sign-in command is not stated anywhere in the code (the engine names it in its handshake); unconfirmed.
- List: a known ACP engine not run on a real install reads its program as the line, Ready and Not verified, under More engines, with no Open (only Claude Code, Codex and OpenCode have a detail page). A missing engine reads Not found (the ACP rows say via ACP). `vendor_pages.rs` has an install page for Codex (learn.chatgpt.com) and none for the six ACP engines.
- ACP auth is Not applicable: Version Unknown, Login No login needed, plus the sign-in command the engine named in its handshake (none when its method sets variables). Auth is reactive: a signed-out agent fails to open with kind auth, then the run reads "This engine is not signed in. Run `<command>`, then try again." (or "Sign in through its own CLI" with no command) and Needs attention shows Expired with Sign in again. Both displays are Planned.
- Codex: the app's built states (Not found with vendor page, Login unknown, Signed out with `codex login`, Ready, Couldn't run banner, Can't start from the signed manifest). Codex names the sign-in method, not the account: Login reads Signed in.

## Frames
- Lists: `engine-acp-list-ready`, `-list-signed-out`, `-list-not-installed`, `-list-failed` (all seven in each state), `-list-ready-narrow`, `-list-failed-narrow` (560 px), `-host-group` (Codex and ACP host rows in Not started, Running, Stopped, Restarting, Can't start).
- Codex: `engine-acp-codex-not-installed`, `-installed`, `-signed-out`, `-ready`, `-failed`.
- One frame per ACP engine, five states side by side (not installed, installed, signed out, ready, failed to start): `engine-acp-kiro-states`, `-droid-`, `-omp-`, `-vibe-`, `-glm-`, `-kimi-states`.
- Changed in place (10): `engine-new-list`, `-list-narrow`, `-found` (rows read their program as the line, plus Ready, as the code writes a known engine; `-list` frame 930 to 990 px because its last row was cut); `engine-new-kiro`, `-kiro-signed-out`, `-droid`, `-droid-error`, `-omp`, `-vibe`, `-glm` (Login reads No login needed with the engine-named command to copy; the "Orbyn starts it over ACP" suffix, which the Location row does not have, is gone).

## Checks (CI off, temporary: these are the local checks)
- Rebuild: second run no-op; bytes outside the 10 changed and 18 new sections, 18 TOC links and the screen count (1325 to 1343) identical to origin/main; html.parser: 18 of 18 new sections balanced, the 10 changed ones balance as before (0).
- By eye: 28 frames x Light, Dark, Dim = 84 images, one at a time from a fresh headless Chrome profile per theme, after the final edit. `engine-acp-list-ready` Light was re-viewed after the last change (Kimi's mark); the other frames were viewed in their final form. Defects found and fixed: two marks both read "Ki" (Kimi is Km); Codex signed out also carried a Ready pill; the Codex failed frame was 1000 px wide instead of the window width; frame heights trimmed; the Codex not-found row had a sentence the code does not write.
- Scripted (not a substitute): contrast from rendered pixels, 2143 text rects per theme, min 5.05 Light, 5.31 Dark, 5.51 Dim (nothing below 4.5; 0 disabled skipped; 85 text rects below the 1000 px viewport were re-measured in a taller window for the tall frames: 0 skipped, same minimum); overflow, clip, outside-frame and overlap: 0 flags; an injected overlap on real content was flagged in each theme. The only flag found, a clipped last row in `engine-new-list`, is fixed.

## Open questions
1. Existing `provider-list` draws Goose (an ACP engine) as Signed out; the code never sets that for an ACP engine. Left alone.
2. `provider-extras` draws Kimi Code with Not verified only; the code adds Ready. Left alone.
3. Owner and order of: ACP and Codex host families in Rust, known.rs entries for Kiro, Droid, OMP, Vibe and GLM, and a list display for signed-out (Expired) and failed-start ACP engines: the lead.
4. Kimi's sign-in command and the program names droid, omp, vibe, glm are unconfirmed in code.
