# Pass 22: Luan's #330 ported (update-sources, Engineering #537)

Source: Luan Nguyen's design PR #330 (branch fix/update-source-labels), ported into the kit; reviewed against the app code, read only (orbyn-engineering origin/main): `web/src/features/workspace/app-chrome/Updates.tsx` (availableCount, UpdatePill, the dialog's row order), `web/src/styles/shell.css` (.update-pill: 28px, one line), `SidebarChrome.tsx` (sidebar 180 to 420px, default 224), `crates/orbyn-core/src/operations/updates.rs` (app_status: no channel = `unconfigured`, can_apply false) and `crates/orbyn-contracts/src/updates.rs`, issue #537.

Script: `kit/fix_engineer_update_sources.py` (standalone, like the other fix_engineer scripts). His section is `kit/engineer_update_sources_537.html` exactly as he drew it (with its own style block); the script inserts it before update-current, adds one TOC link after "Updates" and bumps the screen count (902 -> 903), with asserted counts. Second run is a no-op (byte-identical). Outside that section, the TOC link and the count, artifacts/engineer-designs.html is byte-identical to origin/main (5485cc2a), checked by removing those pieces.

## Review findings (code decides)
1. Planned: the app's pill reads "Updates available · N" and names nothing. "(Planned)" in the title; the description says what N counts today (each engine with an update, the Skills library when behind, the app only when it can be applied here: `availableCount`). His rule for the no-channel build matches the code (unconfigured -> can_apply false -> no app count).
2. Order. His labels were App, Library, Engines; the dialog the pill opens lists App, Engines, Library. The pill follows the dialog.
3. "Server update" was wrong. With no count the code shows the pill when only an app update exists that cannot be applied here (`manualOnly`), which is a server (cannot replace itself) or a desktop whose runs are still active. Now "App update", and the caption says both causes. The pill has no count in that state today.
4. His pill was meant to wrap, but the page's `.app .pillx{white-space:nowrap}` still applied: at 180px (the narrowest sidebar) the longest label ran out of the pill. Fixed: it wraps between sources (each source unbreakable), with a 180px excerpt. Today's pill is a fixed 28px on one line (`shell.css`), so #537 changes it to a minimum height: said in the description and note.
5. Progress and failure ("Updating n/m", "Update failed") stay as they are: said in the note.
6. Seen, not changed: the pill's icon is the Orbyn mark (`<Logo size={16}/>`) in the app, while this frame and its siblings (`update`, `update-current`, ...) draw a download arrow. Left as is to stay consistent with the siblings; a sibling sweep should change them together. The siblings still show "Updates available · 4" and will need the new labels when #537 is built.
7. Library and engine counts ignore `can_apply` in the code (a blocked engine still counts); the frame says "each engine notice once", which matches.

## By-eye pass
update-sources, Light, Dark, Dim at 1280 (all eight excerpts in one view each), headless Chrome, fresh profile per theme, one image at a time, after the last edit; plus Light at an emulated 390px window. All four seen; no fixes needed after the last view.
- Round 1 (before the fixes) FOUND by eye: the 180px excerpt did not wrap; and a first fix that wrapped the sources in `.src` spans drew them in the monospace code style (the page already has a `.src` code class): renamed `.usrc`.
- Overlap / clip / overflow scan on the frame's text (21 text boxes per theme): 0 overlaps, 0 clips, no horizontal page overflow. Proven: with an injected box over a pill label, a clipped narrow text and a light-grey low-contrast text, the scan reports 4 overlaps, 1 clip and 1 low-contrast.
- Contrast from the rendered colours: 0 failures in the frame in all three themes (pill text and Settings rows; captions and the note are page text outside the frames).
