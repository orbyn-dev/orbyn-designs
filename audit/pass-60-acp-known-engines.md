# Pass 60: ACP known-engine data, start issues and the Unmanaged label (Engineer)

Built on origin/main 92988547 by `kit/fix_engineer_acp_known_engines.py` (one new script). Idempotent: a second run is a no-op (it stops when `engine-acp-droid-states` already says Factory Droid). The 18 `engine-acp-*` frames are rebuilt in place (same ids) and 14 `engine-new-*` frames are edited in place. Read against app main 22ce0eb9 (read only): `known.rs`, `provider_list.rs`, `provider_facts.rs`, `vendor_pages.rs`, orbyn-engineering #1152, #1153.

## What changed
- Names and programs: Kiro `kiro-cli acp --agent-engine=v3 --auth-method=cli` (sign-in `kiro-cli login`); Factory Droid `droid exec --output-format acp` (unverified); Oh My Pi `omp acp` (unverified; guides also show `--mode acp`); Mistral Vibe `vibe-acp` (unverified; needs a Mistral API key or a Le Chat plan); GLM `glm-acp-agent` (unverified, npm, Z.AI GLM Coding Plan); Kimi Code `kimi acp` (sign-in `kimi login`). Marks FD and OP replace Dr and OM.
- Labels: the five new engines carry Unmanaged and Not verified on rows and on the Version row of every page; Kimi Code carries Not verified only. The note under the label reads exactly "Not seen asking before it acts." (ready rows and Version rows). No autopilot claim anywhere in these frames.
- A program that rejects its arguments is a failed start: the failed sentence names the launch command.
- Planned (shape agreed with Eng 2): `EngineStatus.start_issue {kind: signed_out|failed, message, at}` and the provider labels Signed out and Start failed (the word is not fixed). signed_out also sets auth to logged out and shows the sign-in command (Kiro, Kimi); the other four name none. Messages are Orbyn's own sentences, never agent output.
- Beta now: `engine-acp-list-ready`, `-list-not-installed`, `-list-ready-narrow` (they draw only what the code builds). Planned: signed-out and failed lists, host group, every Codex-on-host frame, the six per-engine state frames.
- Layout: the per-engine state frames are two columns instead of three (three controls no longer fit one row); some list frames widened to 1120 px for the extra label; narrow ready list taller.

## Checks (CI off, temporary: local checks)
- Rebuild on 92988547: second run no-op; bytes outside the changed sections and the TOC line identical; screen count unchanged (1360); html.parser balance of the changed sections: 0 unbalanced.
- By eye: 32 changed frames x Light, Dark, Dim = 96 images, one at a time from a fresh headless Chrome profile per theme, after the final edit. Defects found and fixed: three-label rows wrapped (Kiro signed out, Factory Droid, glm-acp-agent): frames widened; Version rows overlapped inside three-column cards: two columns; failed rows squeezed the sentence: one short line in the list, full sentence in the detail; narrow ready list clipped after the note: taller.
- Scripted (not a substitute): contrast from rendered pixels, 2498 text rects per theme, min 5.05 Light, 5.31 Dark, 5.51 Dim (nothing below 4.5); overflow, clip, outside-frame, overlap: 0 flags; an injected overlap on real content was flagged in each theme.

## Open questions
1. Engine picker: the lead says the Unmanaged label belongs where a person picks the engine. No frame draws Kiro, Droid, OMP, Vibe or GLM in a picker today; not drawn here (undesigned: Designer).
2. Signed out / Start failed label wording is unconfirmed.
3. `engine-new-list`, `-found`, `-signin`, `-not-found`, `-error` stay Planned (they mix in Pi, Muse Code and OpenCode serve, not in the code); flip the ACP-only parts to Beta?
4. Existing `provider-list` (Goose) and `provider-extras` (Kimi Ready) were changed by #403; these frames agree (Goose has no Not verified, it is not a known engine).
5. Owner and order of the Rust hub slots for acp and codex, and of start_issue: the lead and Eng 2.
6. Launch commands for Droid, Oh My Pi, Mistral Vibe, GLM are unverified in the code.
