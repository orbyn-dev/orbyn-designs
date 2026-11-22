# Pass 62: engine picker, Unmanaged and Not verified where the engine is chosen (Engineer)

Built on origin/main fdccdfb9 by `kit/fix_engineer_engine_picker.py` (one new script, idempotent: a second run is a no-op; counts asserted; bytes outside the changed sections, the TOC links and the screen count identical).

## Code read (app origin/main 2fe6bdfb6, read only)
- One picker: `ModelPicker.tsx` serves the composer, the new-thread draft, the repository dialog and the project default. An Unmanaged engine's chip has `(Unmanaged)` in its aria-label only; nothing is visible. A gap row exists for Not installed and for the engine-host states.
- The word Unmanaged is built in `ComposerContext.tsx` (beside the composer, in place of the access control) and `DraftView/index.tsx` and `RepoStart.tsx` (new thread). Not verified is built nowhere in these.
- Crew: `EngineTiers.tsx` lists ACP engines with the `crew_role` Reviewer only chip and the reason as tooltip (`CrewRole.tsx`). `WorkerProvider.tsx` has no engine list (Same as lead / Any provider).
- Welcome: `WelcomePage.tsx` and `welcomeModel.ts` choose the default engine (Use for new threads).
- Not in the code: `EngineStatus.start_issue`, any visible label in the picker, a Crew list or a thread header, per-agent host rows. The thread header names no engine at all.

## Frames (15 touched)
New, Beta: engine-picker-closed (word Unmanaged built; Not verified Planned), engine-picker-new-thread (same), engine-picker-crew-tiers and -narrow (Reviewer only chip built; labels Planned), engine-acp-list-only-ready (all built).
New, Planned: engine-picker-open-unmanaged, -open-states, -open-narrow, engine-picker-project-default, -welcome-agents, -thread-header, -thread-history (plain note, no warning), -host-rows.
Edited (wording, no status change): engine-acp-kiro/droid/omp/vibe/glm/kimi-states, engine-acp-list-failed, -list-failed-narrow, engine-new-signin. engine-new-* list frames stay Planned.

## Sentences (Eng 4 confirmed)
Signed out: "<Name> isn’t signed in. Run <command>, then try again." (Kiro `kiro-cli login`, Kimi `kimi login`); no command: "<Name> isn’t signed in. Sign in with its own app, then try again." Failed: "Couldn’t run <path>. It exited with code <n>." / "It did not answer in time." / "It could not be started." Row labels Signed out and Start failed; login row Not signed in. Typographic apostrophes follow the app.

## Checks (CI off, temporary: local checks)
- Rebuild from origin/main fdccdfb9: second kit run byte-identical; 22 sections changed or added, screen count 1361 to 1374; html.parser balance of the 22 sections: 0 unbalanced. `provider-picker` is unchanged.
- By eye, complete: all 22 changed or added frames (13 new, 9 edited #404 frames) in Light, Dark and Dim, one image at a time from a fresh headless Chrome profile per theme, after the final kit edit. A frame viewed before the last two edits counts only where its section is byte-identical to the final one (checked section by section: only `engine-acp-kiro-states` and `engine-acp-kimi-states` changed in the last edit, and both were re-viewed in all three themes after it).
- Defects found by eye and fixed: composer still showed Supervised for an Unmanaged engine; Crew rows squeezed; project, host and list frames too short for the settings nav; new-thread label row inside the composer; history frame kept a composer; text under the open picker; Kiro and Kimi Code Installed and Ready pages read "No login needed" beside their sign-in command, now "Login unknown" (the app's label for unknown auth) with the intro sentence corrected.
- Scripted (not a substitute): contrast from pixels, 1337 text rects per theme, min 5.05 Light, 5.31 Dark, 5.51 Dim; overlap, clip, outside: 0 flags except the picker chip row that scrolls sideways on purpose (open-states, open-narrow); injected overlap flagged in each theme. 155 text rects per theme skipped as covered by a popover.

## Changed, not re-viewed
None.

## Open for Eng 4 / Eng 2
Wording above; the Crew writer filter and `crew_role_reason` on the wire; HostDriver mapping for host rows; whether the thread header should name the engine.
