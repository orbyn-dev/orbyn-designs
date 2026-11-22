# Pass 78: ACP wording, from Eng 4's answers (#404, #406, #412, #413, #422)

Built on origin/main 832b70b1 by `kit/fix_engineer_acp_wording.py` (one new script, no new frames). Idempotent: a second run prints "already applied". 49 frames corrected in place (36 with stage changes, 13 caption-only); bytes outside those sections are identical and the section list (TOC, screen count 1494) is unchanged, asserted by the script. Code read-only for the claims below; Eng 4's answers and the lead's rulings decide where the code has not landed.

## What changed
1. "Not seen asking before it acts." removed everywhere (list rows, Version rows, picker lines, host rows, welcome row, captions). Row note = program name (Ready), or the issue message (Signed out, Start failed). Kimi Code's twin line ("Asks before it acts. Not seen working on a real install.") became "kimi"; its Version rows now carry a note like the five others. Unmanaged and Not verified stay.
2. start_issue: new sentences are primary on every ACP frame, "<Name> isn't signed in. Run <command>, then try again." (no command: "... Sign in with its own app, then try again.") and "Couldn't run <Name>. <reason>." with the core's words ("The agent did not answer its handshake" / "The agent did not open a session"). The path / exit-code forms are Planned (spawn layer) and named as such in captions, not drawn. ACP rows that were "Can't start" now read Start failed (ProviderLabel start_failed). Planned pills stay until Eng 4's change merges.
3. Kimi Code: checked on every frame by the script (no Unmanaged, no Reviewer only on its row).
4. Two wordings kept apart: the router's "<Name> can't be gated by Orbyn, so it can't write." only on the start-refused frames; "Orbyn cannot ask before it acts" only as the Reviewer only reason (tooltip, and the visible line on the Planned writer picker) and "Orbyn cannot ask before <Engine> acts." as the thread notice stem. Start-refused caption no longer uses the notice wording in the router's place; both captions say they are not unified.
5. Tier / writer-picker captions (acp-status-crew-tiers*, engine-picker-crew-tiers*, acp-status-crew-writer-picker*): one line, a save-time refusal of a Builder mapping is Planned post-beta (lead ruling); today the router refuses at run start, never swaps.
6. unmanaged-thread-mode-refused* and first-run captions: engine_mode_refused fires at run start (not at thread creation), allowed=["no_approvals"], the first-run notice comes first (engine_notice_required); Planned until unmanaged-modes merges.

Also: acp-status-list-signed-out-narrow rows stack the labels under the sentence (the sentence was squeezed to a few characters per line) and the frame is 190 px taller (the scan found 167 px clipped).

## Left as is, on purpose
- engine-picker-welcome-agents: Factory Droid row reads "Needs sign-in" and "Not signed in. Sign in with its own app, then try again." These are the welcome page's own built words (welcomeModel.ts), not the provider-row start issue. Question for the lead if they should match.
- Codex and Claude Code failure sentences (path and exit code are built for those), Pi, Muse Code, OpenCode serve rows, enginehost-* frames.
- Pre-existing: engine-acp-list-failed-narrow draws Start failed without the red tone; engine-new-kiro shows "No login needed" beside a login command.

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside changed sections identical, section list identical, no leftover "Not seen asking", no path-form sentence, Kimi row check.
- html.parser: all 73 engine/acp/unmanaged sections balanced (two run-ins of `<Name>` in captions found and escaped).
- By eye: all 36 stage-changed frames x Light, Dark, Dim (108 images), one at a time, fresh headless Chrome per theme, on the final base (832b70b1) and after the last edit (the Kimi Version rows and the narrow signed-out frame were re-rendered and re-viewed in all themes). The 13 caption-only frames were proofread as text.
- Scripted (tools/frame-contrast-overlap.mjs, 36 frames): contrast min 5.05 Light, 5.31 Dark, 5.51 Dim, nothing below 4.5; 8 disabled and 483 covered texts skipped. Flags: the picker chip row (scrolls sideways by design) and hidden thread text under the opaque narrow popover, both identical on origin/main. Injected overlap flagged in each theme.

## Not verified
- Nothing ran against the app: start_issue and unmanaged-modes are not merged, so every sentence and refusal timing is from Eng 4's and the lead's words, not from running code.
- Reason assignment per engine (handshake vs session) is a sample.
