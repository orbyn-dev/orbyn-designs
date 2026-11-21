# Pass 36: engine host gaps (Engineer)

Script: `kit/fix_engineer_engine_host_gaps.py` (idempotent and all-or-none, counts asserted, second run leaves the file byte-identical). 16 new frames (989 to 1005 screens), 5 frames rebuilt in place under the same id, 23 frames edited through exact counted substitutions. Run on origin/main d6c21bd9 (after #363); the rendered file after the rebase is byte-identical to the file I viewed (checked with `cmp`).
Bytes outside the 28 changed sections, the 16 new sections, the TOC links and the screen count are identical to origin/main (checked by removing exactly those from both files and comparing).

## Sources (read only)
- `docs/engine-host-protocol.md`, `docs/engine-run-contract.md` (orbyn-engineering origin/main); Eng 3 and Products Research rulings from the task messages. Nothing about the keychain or in-app sign-in exists in code or protocol: the rule is Eng 3's ("never in files, never shown again, never in logs, only 'Saved in your keychain'").
- Code decides. **Planned** = the engine host and what depends on it is not built (a skeleton and a fake family only). **Behind a setting** = Products Research approved building the keychain API key and in-app sign-in behind a setting (off until the person turns it on). The two pills look alike on purpose (same chip, different words).

## Audit of the 26 merged enginehost-* frames
Already covered and left alone: host states table, list and detail (running, restarting, mismatch), crash thread frames (the exact sentence "The engine host stopped. Your work in the project is kept; send your message again."), restarted, unavailable with Try again, cause chains, kinds, Recent problems, sign-in states for Cursor, Codex, Antigravity.
Gaps, now drawn: the engine picker states (none); SDK missing in this build; not installed for each program (claude, opencode, muse, cursor); login expired as a state with Sign in again and the engine's own hint; the API key flow (the old keychain frames were about a stored sign-in, not an API key: consent, enter, saved, replace, remove, key rejected); Send while a family is unavailable; engine hosts under Maintenance > Processes; Update Orbyn on a mismatch; Not used reasons; the exit code only in details.

## New frames (16)
Picker: `enginehost-picker-states`, `-picker-missing`, `-picker-narrow`. Settings: `-gaps-list`, `-gaps-list-narrow`, `-gaps-cards` (8 cards). Thread: `-thread-fallback`, `-thread-fallback-narrow` ("Running without the engine host"), `-thread-send-disabled`, `-thread-send-disabled-narrow` (Send dimmed, reason, "Restart engine host"). Maintenance: `-maint-processes` (rows with Restart and Stop), `-maint-processes-stop` (Stop asks first). Key: `-keychain-enter`, `-keychain-saved`, `-keychain-replace`, `-keychain-rejected`.

## Rebuilt in place, same id (5)
`enginehost-keychain-list`, `-keychain-list-narrow`, `-keychain-ask` (the consent step: Continue, Don't store, Not now), `-keychain-revoke` (Remove key), `-keychain-card-states` (9 cards: Not asked, Saving, Saved, Declined, Removing, locked, denied, rejected by Cursor, removal failed). All say API key and Behind a setting; Saved says only "Saved in your keychain", never any characters of the key.

## Edited (23), where text differed from the rulings
- `enginehost-error-kinds`: network, invalid_request, unsupported, engine now Eng 3's sentences with `{engine}`; auth names the engine's own sign-in hint; the "proposed" marks are gone (column reads Eng 3). `enginehost-error-details`, `-narrow`, `-error-deep`: network sentence is now "Can't reach Claude Code's service. Check your connection, then send again."
- `enginehost-states`, `-card-states` (+3 cards: not used for a platform, mismatch in a dev build "Rebuild the engine host", crash with details open), `-list`, `-list-narrow`, `-detail-mismatch`: Update Orbyn on a mismatch (no retry), Not used with its reason (flag off, or no host for this platform) and the engine keeps working through its Rust driver, a failed start and a missed hello both count toward five in five minutes.
- `enginehost-detail-restarting`, `-maint-problems`: "exited with code 3" only in the details line. `enginehost-thread-unavailable`: the open question about Send is now answered and points at the new frames.
- `enginehost-signin-states`, `-signin-cursor`, `-signin-codex`, `-signin-antigravity`: Planned became Behind a setting; the storage row is the API key.
- `engine-new-opencode-serve`, `-stopped`: address, password and 127.0.0.1:4096 removed; "Managed by Orbyn" with Restart (Start when stopped); attaching to a server you run is a Planned row.
- `engine-new-droid`, `-droid-error`, `-omp`, `-vibe`, `-glm`: program names droid, omp, vibe, glm; Login reads "Sign in with <program>", Planned until confirmed.

## Views (by eye)
All 44 new, rebuilt and edited frames in Light, Dark and Dim = 132 images, one at a time, each from a fresh headless Chrome profile per theme (`tools/frame-pixels.mjs`). Light at full size; Dark and Dim at 70 percent (legible, not pixel-peeped). The three picker frames were re-viewed in all three themes after the last structural fix (an unclosed div found by the balance check). Defects found and fixed on the way: picker state lines were cut with an ellipsis (now wrap), the fallback and no-driver threads showed the thread as failed in the sidebar (now "now"), a duplicated Replace action in the rejected banner, the key card pills said Planned (now Behind a setting), the narrow Providers list ran to the frame edge (taller), the picker menu had empty space.
Changed, not re-viewed: the description paragraphs above each stage, the 16 TOC links and the 9 changed TOC titles, and the screen count (read in the source, not looked at in a browser).

## Contrast (rendered pixels)
Background = modal pixel of each text rect in the screenshot, foreground = computed colour over it; 2995 text nodes per theme, texts dimmed on purpose (disabled) skipped. Lowest: Light 4.73 (red notice text, error-deep), Dark 4.83, Dim 5.08. Nothing below 4.5 outside a dialog scrim. In the 5 dialog frames Light backdrop text under the scrim measures below 4.5 (2 to 7 texts each): the app's scrim, as in `provider-cursor-signout`; the dialog text passes.

## Overflow, clip, overlap scan
Whole frame, every text rect: outside the stage, cut by an overflow ancestor, covered by another element, text over text. 44 frames x 3 themes: 0 flags except `enginehost-picker-narrow` (the chip row scrolls sideways, same as `provider-picker-narrow`) and `enginehost-maint-processes-stop` (the scrim covering the backdrop by design). Proof the scan sees: a box injected over real text was flagged in 44 of 44 frames in each theme.

## Structure
html.parser depth tracking: 16 of 16 new sections balanced; the 28 changed sections balance exactly as on origin/main. Section ids unique (1005); 16 TOC links added, none removed.

## Open questions
In the pull request body.
