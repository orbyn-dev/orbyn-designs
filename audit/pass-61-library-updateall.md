# Pass 61: the Library item page and the Update all dialog follow the app

Built on origin/main 80009212 by `kit/fix_engineer_library_updateall.py` (one new script). Idempotent: a second run prints "already applied", bytes identical. 0 new ids, 13 changed in place, screens unchanged. Read against app origin/main 308c7afcc (read only): `web/src/features/library/{LibraryPanel,Pages,UseDialog,RunConfirm,model}.tsx`, `web/src/features/settings/providers/{Providers,ProviderTable,UpdateAll,providerLabels}.tsx`.

## What the code says (code decides)
- Library item page (`WorkflowPage`): name with a source pill (From repo, Imported, Shared), description, Command, Parameters (Name, Type, Default, Required), an "Environment: ... Applied by the run; values stay hidden." line when sets are listed, a source line, a note for an item that came from outside this device, then the actions. No "Where it runs", no repo file path, no last run, no Insert menu.
- A repo item: source line "From this repository's .orbyn/ [Read-only] Orbyn reads it and never writes it.", one action Copy to Personal, and "Run needs a copy in Personal first: a run starts a library item, not a file."
- A Personal item: "Only on this computer. Not in the repository.", actions Run..., Insert into the terminal line, Insert into the composer, Copy the command, Edit, Delete. Insert is two buttons, not a menu; each opens the same form as Run, titled Use "name" with the main button named for the mode.
- The last run of a workflow and another worktree's items are listed as Planned, not drawn (`LibraryPanel.tsx` doc comment).
- Update all: shown for 2 or more engines that pass `wantsUpdate` (not an instance, has an update command, no compatibility warning, newer), disabled offline. The dialog lists those engines in list order, each "name old -> new" and its command, then "Skipped: <name> has no installer Orbyn recognises." for an engine that is newer with no installer (`skippedNoInstaller`). An instance (Claude Code - Personal) is never in the list.

## Frames
- Library, 11 changed: `workflow-detail` (a repo item), `workflow-insert` (a Personal item; the menu is gone, the Use dialog is drawn), `workflow-run`, `-run-error`, `-run-result`, `shipped-workflow-run-confirm-cancel`, `-unreadable` (a Personal item behind the dialog), `-confirm-source` (Personal copy of a repo command: From repo pill and the outside-device note), `-confirm-env` (Environment line, one set), `-confirm-env-many` (From repo, note, eight sets by name), `workflow-readonly` (Planned label; a repo item's one action; the banner no longer promises Insert or Copy).
- Update all, 2 changed: `updateall-confirm`, `updateall-narrow` (the brief's `updateall-confirm-narrow` is this id; ids unchanged). Claude Code (not "- Personal"), Codex, OpenCode, Goose "via ACP" and Ready with no Open, Cursor Ready and Not verified with no Open, fx with Update 0.9.2, Unmanaged and Not verified. The dialog lists Claude Code then Codex and skips fx.
- Unchanged by decision: the dialog on top (Run, Cancel, confirm sheet) was already right.

## Checks (CI off, temporary: these are the local checks)
- Rebuild: built first on 92988547, then rebuilt on 80009212 after #404 landed; the 13 sections are byte-identical to the build that was viewed. Bytes outside the 13 sections are identical to origin/main. 92988547 and 80009212 differ outside sections only in the TOC line, so the render stays valid. Second run is a no-op.
- html.parser: 13 of 13 sections balanced (0 unclosed, 0 mismatched; div counts equal).
- By eye: 13 frames x Light, Dark, Dim = 39 images, one at a time from a fresh headless Chrome profile per theme, after the final edit.
- Scripted (not a substitute): contrast from rendered pixels over 541 text rects per theme, min 5.04 Light, 4.83 Dark, 5.08 Dim (nothing below 4.5; 4 disabled and 540 covered rects skipped); clip and outside-frame scans: 0 flags; overlap flags remain only where the dialog sits over the page (existing modal pattern), checked by eye; an injected overlap on real content was flagged in each theme. The scan tool failed on `color(srgb ...)` colours (the `.pe-c` command colour), so a patched copy was used for this run; the tool in the repo is unchanged.

## Changed, not re-viewed
- None after the final edit. Text behind a dialog is under the scrim, so the contrast scan skips it and the by-eye pass judged it dimmed; the same page text is measured in `workflow-detail`, `workflow-run-result` and `workflow-readonly`, where nothing covers it. The Environment and the outside-device lines appear only behind dialogs, with the same classes as the measured source line.

## Not verified or left alone
- Frames not in scope that still disagree with the page code: `workflow-repo` and `workflow-personal` (list rows with icons, a Run button on hover, a different repo note; the app shows list and page in one scroll, the design keeps its Back to Library drill-in), `workflow-prompt`, `workflow-env`, `workflow-env-apply` (applying a set to a shell is Planned in the code), `workflow-edit*`, `workflow-launcher`, `workflow-many`.
- The Update all button sits under the In use heading in the frames; the code puts it in a bar above the list. The OpenCode row keeps no Preview pill; `provider-list` still draws one.
- fx at 0.9.2 and the commands are samples. The code gives the version in its own column; the frames keep the design's version-in-the-line style.
- The app code read is origin/main 308c7afcc; a later app change could differ.
