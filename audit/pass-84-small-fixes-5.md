# Pass 84: small fixes 5 (welcome wording, Issues detail card, start issue)

Built on origin/main 6c49b63d by `kit/fix_engineer_small_fixes_5.py` (one new script, no new frames). Idempotent: a second run prints "already applied". 63 frames changed in place (29 pictures, 34 caption-only) and 6 TOC lines; bytes outside those are identical; the section list and screen count (1536) are unchanged, asserted by the script. App code read only (orbyn-engineering origin/main 4b202726d).

## 1. Host and API token
- Five t3gap-welcome-page frames said "Address and API token" (9 places); now the app's trackerLine wording. engine-picker-welcome-agents never carried it; its Factory Droid row is corrected to welcomeModel.ts (detail "Not signed in", button "Sign in").

## 2. Issues (app #1186, #1190, coordinator's Eng 4 correction)
- Linked pull requests card hidden unless the tracker reports one (#1186): removed from 12 Beta/Planned detail frames; withdrawn the "draws the card on every issue" note. Linked pull requests and the close reason are Planned: t3gap-issue-linked-items, -many, -phone and t3gap-issue-detail-closed, t3gap-issue-closed-date-not-planned became Planned (title label, caption, TOC). Beta frames draw plain Closed (list, chip, thread-details and phone frames: glyph and word).
- GitLab/Azure/Forgejo scope: only from git remotes whose host matches the connection's address; a dialog connection keeps no scope (captions of 6 connect frames, list/detail frames and issues-list-add-project). Linear team key stays Planned.
- #1190 connect states (480 px address dialogs, banner above the group, narrow rows) compared with issues-*-connect-* and t3gap-tracker-*: no drift found. Rate limited: no screen (already so).

## 3. Start issue (app #1187)
- Service only: start_issue and the labels signed_out/start_failed. The web draws the row note (message), the Signed out status with the command, the detail banner with Check again and the Login row. It does not draw the two provider labels (providerLabels.ts lacks them: the app shows an empty chip), the Version row note, or any start state in the picker or on the Welcome row.
- Relabelled Beta: engine-acp-list-signed-out. Everything else stays Planned; 21 captions now say what is built and what is not. Mode refusal (unmanaged-modes) untouched.

## Questions for the lead / app
- providerLabels.ts LABEL_TEXT has no entry for signed_out / start_failed (type Record<ProviderLabel,string>): empty chip, and a type error unless excluded.
- ProviderDetail's banner prepends "Couldn't run <path>." to the issue message, doubling the failed sentence. Not drawn.
- Detail Version row shows "Unknown" only; the note under it on the engine-acp-*-states frames is a design.

## Checks (CI off, temporary)
- Script: counts asserted, second run no-op, bytes outside changed sections and TOC lines identical, no Beta Issues frame with a not-planned reason or a card.
- html.parser: 63 changed sections balanced.
- By eye (headless Chrome, fresh per theme, one image at a time, final file): all 29 changed pictures x Light, Dark, Dim = 87 images viewed (the 29: engine-picker-welcome-agents, engine-acp-list-signed-out, issues-list-built, issues-detail-built, t3gap-issue-{detail,detail-closed,closed-date-detail,closed-date-not-planned,closed-date-phone,detail-no-thread,linked-empty,linked-error,detail-state-menu,start-thread,chip-multiple,chip-link,chip-link-error,chip-list,chip-phone,linked-items,linked-many,linked-phone}, t3gap-thread-details-issues-{several,narrow}, t3gap-welcome-page{,-first-run,-no-engine,-trackers,-narrow}). Images viewed before a later edit were kept only where the PNG bytes were identical after it (hash compare). The 34 caption-only frames were proofread as text with stage HTML asserted identical: engine-new-{list,list-narrow,signin,error,kiro-signed-out,droid-error}, engine-acp-{list-failed,list-failed-narrow,kiro-states,droid-states,omp-states,vibe-states,glm-states,kimi-states}, acp-status-{list-mixed,list-signed-out-narrow,picker-states,picker-states-narrow}, engine-picker-open-{states,narrow}, issues-{gitlab,azure,forgejo}-list, issues-{gitlab,azure,forgejo,linear}-detail, issues-list-add-project, issues-{gitlab-connect-replace,gitlab-connect-refused-address,azure-connect-address-required,azure-connect-narrow,forgejo-connect-keychain-unavailable,forgejo-connect-remove}.
- Found and fixed in the by-eye pass: GitLab's Welcome row read "API token" (trackerLine says "Host and API token") in four frames; the second phone of t3gap-issue-linked-phone drew the empty Linked pull requests card.
- Scripted (tools/frame-contrast-overlap.mjs patched in scratch for color(srgb), 29 picture frames x 3 themes): contrast min 5.04 Light, 5.20 Dark, 5.51 Dim, nothing below 4.5; injected overlap flagged in every batch. Overlap and ellipsis flags are the same as on main (popover over hidden thread text, ellipsis rows); compared on 9 frames.

## Not verified
- Nothing ran against the app; all app claims are from reading origin/main.
- Not every changed picture was viewed in all three themes (see PR body).
