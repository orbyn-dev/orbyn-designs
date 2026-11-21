# Pass 32: new engines in Settings > Providers (Kiro, Droid, OMP, Mistral Vibe, GLM, Pi, Muse Code, OpenCode serve)

19 new frames, `engine-new-*` (907 to 926 screens), built only by `kit/fix_engineer_new_engines.py` (idempotent, counts asserted, second run a no-op; bytes outside the new sections identical except one run of 19 TOC links after "Providers: in a narrow window" and the screen count). Every frame is Planned: it says so in its title and first sentence. No new component or style: the app shell, rows, pills, banners and setting rows are copied from provider-list, provider-list-narrow, provider-opencode, provider-cursor and install-failed.

## What the code and T3 say, per engine (code decides)

Read only: orbyn-engineering main c4f264c40; T3 Code (MIT) 9168ca73d for function only.

| Engine | In the app code today | Detection | Sign-in | Install hint | Capabilities |
| --- | --- | --- | --- | --- | --- |
| Kiro | nothing | not in `known.rs`; T3 runs `kiro-cli` | T3: `kiro-cli whoami`, `kiro-cli login`; app ACP engines have no signed-out state | none (`vendor_pages.rs` has no Kiro) | none stated |
| Droid, OMP, Mistral Vibe, GLM | nothing | program names not in code; T3 sync plan lists them as registry ACP agents | an ACP engine reads "No login needed"; a sign-in command is shown only if the engine names one in its handshake | ACP registry (install-registry) | none stated |
| Pi | Planned row ("Pi speaks its own protocol, not ACP. Orbyn has no driver for it yet.") | T3: `pi --mode rpc`; the existing frame says 0.80.5 or later | not stated anywhere: Login unknown | none | none stated |
| Muse Code | Planned row | T3: `muse serve` | T3: `muse login` | none | none stated |
| OpenCode serve | nothing (OpenCode is `opencode acp`, ran real turns) | same program as OpenCode | OpenCode's own | opencode.ai (OpenCode's page) | none stated |

Unknown, so drawn generic with a Planned pill or a sample: the program names and paths of Droid, OMP, Mistral Vibe and GLM (samples in every frame, said in the frame text), Pi's and OpenCode serve's sign-in check, OpenCode serve's address and password (T3's default address 127.0.0.1:4096 and optional password, a sample, not in the app code). Capability chips: none drawn, because no code states one; every detail has a Planned "What it can do" row instead.

The app's words win: Not verified, Signed out, Can't start, Not found, Planned, Running (OpenCode serve only), Stopped. The coordinator's "Needs sign-in" maps to the app's Signed out and "Error" to Can't start with the app's error banner and Check again.

## Frames

Lists (1000 px unless noted): `engine-new-list` (every group once, eight engines), `engine-new-list-planned` (all eight under Not built yet), `engine-new-list-narrow` (560 px), `engine-new-found`, `engine-new-signin`, `engine-new-not-found`, `engine-new-error`.
Details: `engine-new-kiro`, `engine-new-kiro-signed-out`, `engine-new-droid`, `engine-new-droid-error`, `engine-new-omp`, `engine-new-vibe`, `engine-new-glm`, `engine-new-pi`, `engine-new-muse`, `engine-new-muse-signed-out`, `engine-new-opencode-serve`, `engine-new-opencode-serve-stopped`.

Findings that shaped the frames: an ACP engine's auth is Not applicable in the app, so only Kiro and Muse Code (where T3 can ask) get a Signed out state; the other ACP engines say "Its own sign-in. It tells you when it runs." An ACP engine's version is not probed, so Version reads Unknown. A missing engine is not hidden by the app: `labels()` gives every registered engine that is not installed a Not found label.

## Views and checks

By eye: all 19 frames, Light, Dark and Dim, 57 images, each from a fresh headless Chrome profile per theme, viewed one image at a time after the last edit; the 3 frames changed by the last two copy edits (`engine-new-opencode-serve`, `engine-new-opencode-serve-stopped`, `engine-new-droid-error`) were re-viewed in all 3 themes, and the pixel hash of the other 16 frames was identical before and after, so their earlier view stands. Scripted, per theme: contrast from rendered pixels over 1501 text nodes, lowest 5.04 (Light, the Ready and Running pills), 5.69 (Dark, Remove…), 6.18 (Dim); nothing below 4.5. Overflow, clip, overlap and row-child scan over the full frame, 19 of 19 clean in each theme; an injected overlap on real content was flagged in 19 of 19 in each theme. Sections balanced by html.parser depth tracking: 19 of 19 (the new sections are written balanced; the older Providers frames keep their known slip, left alone).

Changed, not re-viewed: the 19 TOC links and the screen-count sentence at the end of the page (text only, not looked at in a browser); no existing frame changed (bytes identical).

## Open questions

1. Droid, OMP, Mistral Vibe, GLM: program names and sign-in are not in the code; paths here are samples. Eng 3 confirms them before the frames are built.
2. Where should Pi and OpenCode serve check sign-in, and should the host adapters add a Signed out state for ACP engines at all (the app has none today)?
3. OpenCode serve: should Orbyn expose Address, Password and Start/Stop (T3 does), or only Running/Stopped? Those rows are Planned.
4. Open on every new row is drawn because each has a detail frame here; today only claude, codex and opencode have a detail page.
5. Narrow variants of the four state frames and of the details were not drawn; only the main list has one.
