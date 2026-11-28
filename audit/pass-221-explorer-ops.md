# Pass 221: Files explorer create, rename and delete (R1) and the Float pages agents open row (H43)

Engineer designs only (`artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_221.py`). App read from `origin/main` `929bda5ce` with `git show` only; the app was not run, so every claim rests on source and on the tests named. Source: `partial-triage-2026-11-30.md` (R1 DESIGN item) and `docs/parity.md` R1 and H43.

Label rule: Beta only where the web draws it and a named web test covers it. The web draws none of the file operations (no screen calls `rpcWritesApi.mutateFile`) and no test names the H43 row, so all 27 frames are **Planned**, and each caption says what the service already does and what the web lacks.

## What the service does (the facts every frame rests on)

Route `POST /api/threads/{id}/files/mutate` (person key), body `ExplorerFileAction` = `create_file | create_directory | move | delete` with `path` (and `destination`); answers 204. `Core::mutate_thread_files` in `crates/orbyn-core/src/project/explorer/write.rs`.

- Create: one empty file (create_new, never overwrites) or one folder; the parent must exist.
- Rename = `move`: destination must not exist; a folder cannot move into itself; a folder over 20,000 entries is refused; a folder carrying `.git` or a link is refused.
- Delete: a file or an **empty** folder only; never recursive; permanent (`remove_file` / `remove_dir`): no Trash, no undo route.
- Refuses: paths outside the checkout, `.git` in any case, the root, Orbyn's and the library's data folders, links and special files, an existing destination, an active run or open engine console in the folder, an untrusted folder.
- One action at a time (writer lock); every attempt audited as `file.mutate`.
- Not refused (the brief listed them): binary and big files (only a folder move has a size limit), ignored files, a permission failure is an OS error (`CoreError::Io`, code `internal`; what the route sends for it was not checked, so no frame draws it). A concurrent change by something outside Orbyn is not locked against.

The service's sentences, as `write.rs` and `guard.rs` give them (none is asserted verbatim by a test except "inside itself"):

| Sentence | When |
|---|---|
| That path is outside this worktree. | `..`, absolute, backslash, control character, `.git`, the root, data folders |
| The destination already exists. | create or rename onto an existing name, case-fold on macOS |
| Only empty folders can be deleted. | delete of a folder with anything in it |
| File actions refuse links and special files. | link, device, pipe |
| A folder cannot move inside itself. | rename into itself, any spelling |
| This folder is too large to move here. | folder move over 20,000 entries |
| This folder's file system cannot move files safely. | no exclusive rename on the disk |
| This worktree has an active session. | a run or engine console in the folder |
| file or folder not found | the entry vanished (lower case, no full stop: the service's words) |
| trust this folder before starting an engine in it | untrusted folder; wrong for a file action, not drawn (needs a ruling) |

## What the web has today

`Explorer.tsx` `openMenu` offers only Open, Open in an outside editor, Add to this thread, Copy path, Copy relative path, Reveal (files) and New thread here, Copy path (worktrees); a folder row has no menu; `onKey` has the arrows, Home, End, Enter, Space, @, Menu, Shift+F10 and no rename or delete key; the toolbar has Collapse all and Refresh. Failures elsewhere in the explorer are toasts `Couldn't open it. {message}`. A file tab is keyed by its path (`fileTabId` `["x", projectId, worktreeId, path]`), and a read that 404s draws `Empty` "This file isn't in this checkout." (`FileViewer.tsx`).

## New frames (27), all Planned

| Id | Draws | Evidence |
|---|---|---|
| explorer-op-menu-folder | Folder menu (new, absent today): New file, New folder, Rename F2, Delete… ⌘⌫ (red), copies | `ExplorerRow.tsx` onContextMenu returns for any row but file or worktree; tests: rpc_writes "a_threads_file_mutate_creates_renames_and_deletes", rpcWrites.test.ts "posts each action as the service's tagged body, with the person key" |
| explorer-op-menu-file | File menu + Rename F2, Delete… | same; existing items from `Explorer.tsx` openMenu |
| explorer-op-menu-worktree | Own worktree row: New thread here, New file, New folder, Copy path | `Explorer.tsx` worktree menu; root refused: `guard.rs` mutation_path (empty path) |
| explorer-op-new-file | Empty inline name field at the top of the folder | write.rs create_file; the Devices tab rename's field idiom (`DeviceTabs.tsx`, `dev-tab-edit`) |
| explorer-op-new-file-typing | Typed name, focused ring | same |
| explorer-op-new-file-invalid | `.git` -> "That path is outside this worktree." under the field | rpc_writes "file_mutate_refuses_paths_outside_the_checkout_and_git_metadata"; write.rs "every_action_refuses_escapes_git_and_the_root_and_audits_denials" |
| explorer-op-new-file-exists | `session.ts` -> "The destination already exists." | write.rs "occupied_destinations_and_nonempty_deletion_preserve_data", "concurrent_creates_have_one_winner", "a_case_only_rename_is_refused_as_an_existing_destination_where_case_folds" |
| explorer-op-new-file-created | Row in sorted place, letter U, empty file tab | rpc-files.spec.ts create over the real service; letter after Git read: unverified |
| explorer-op-new-folder | Same field with folder icon | write.rs create_directory; same tests |
| explorer-op-new-folder-created | Unfolded row + "This folder is empty." | Explorer.test.tsx "says a folder with nothing in it is empty, not an error" |
| explorer-op-rename | Row becomes field, stem selected | write.rs move; rpc_writes create/rename/delete test |
| explorer-op-rename-typing | New name typed | same |
| explorer-op-rename-exists | "The destination already exists." | rpc_writes "file_mutate_never_overwrites_an_existing_file_by_move" (400, sentence not asserted) |
| explorer-op-rename-open-file | Open tab follows the renamed file | `fileTabId` is path-keyed: the web must retarget the tab; no test |
| explorer-op-delete-file | Confirm: permanent, no Trash, no undo | write.rs `platform::delete` (remove_file); idiom of `s-x-worktrees-delete` |
| explorer-op-delete-open | Confirm for a file open with unsaved changes | `editor-unsaved` marks; consequence is by the code, not a test |
| explorer-op-deleted-open | The tab after: "This file isn't in this checkout." | `FileViewer.tsx` 404 branch |
| explorer-op-delete-folder | Confirm an empty folder | write.rs `DirectoryNotEmpty` mapping; rpc_writes create/delete test |
| explorer-op-delete-folder-items | Refusal dialog: count (sample 14) + "Only empty folders can be deleted." | write.rs "occupied_destinations_and_nonempty_deletion_preserve_data"; rpc_writes refuses `delete src` (400) |
| explorer-op-refused-session | Toast "Couldn't rename it. This worktree has an active session." | `refuse_active_sessions`; tests cover the worktree route only ("untrusted_unknown_and_running_targets_refuse_mutation", "an_open_engine_console_blocks_writes_like_a_running_session") |
| explorer-op-refused-link | Inline: "File actions refuse links and special files." | rpc_writes "file_mutate_through_a_link_that_leaves_the_checkout_touches_nothing_outside"; write.rs "links_and_folder_moves_carrying_git_are_refused" |
| explorer-op-refused-large | Inline: "This folder is too large to move here." (+ inside itself, file system sentences in the caption) | write.rs "moving_a_folder_into_itself_by_another_spelling_says_so" (asserts "inside itself"), "a_folder_into_itself_is_refused_and_into_a_sibling_of_a_similar_name_is_not", "a_file_system_without_exclusive_rename_gets_a_clear_error_and_no_fallback"; the 20,000 limit has no test |
| explorer-op-refused-gone | Toast "Couldn't delete it. file or folder not found" | write.rs NotFound mapping; "a_disappeared_worktree_cannot_be_recreated_by_an_action" |
| explorer-op-keyboard | F2 rename, ⌘⌫ / Delete delete…, Enter and Escape in the field and dialog | `Explorer.tsx` onKey has none of these; shortcuts are a proposal |
| explorer-op-narrow | 180 px: field shows the end of the name, refusal wraps | `explorer-narrow` idiom; no test |
| s-x-chat-float-off | Settings > Chat row off (default), focus ring | `ChatSection.tsx` Toggle `chat-float-pages-agents-open`; `defaults.ts` `autoFloatPreview: false`; no test names the row |
| s-x-chat-float-on | Row on; effect described | `PreviewFloat.tsx` (`newAgentTab`, 3 s poll); no test covers the effect |

New frames follow their closest sibling in the table of contents: the menus, create, rename, delete and refusal frames after `explorer-file-menu`, the keyboard frame after `explorer-keyboard`, the narrow frame after `explorer-narrow`, the two setting frames after `s-x-chat-display`.

## Existing frames touched (one caption sentence each, no redraw)

- explorer-file-menu, explorer-keyboard: say the app has no Rename, Delete, folder menu or key, and point to the new frames.
- browser-float-agent: its "setting row has no frame yet (H43)" now points to s-x-chat-float-off and s-x-chat-float-on.

## Differences between the brief and the app

- H43: the row is in **Settings > Chat**, not Browser (`ChatSection.tsx`; the settings index lists only Browser profiles under Browser). Frames show it in the Chat page's third group, between "Show skills in the slash menu" and "Open Changes after large turns".
- R1 delete: the service never deletes a non-empty folder, so "folder with N items" is a refusal dialog, not a confirm; the recoverable-or-not answer is "not recoverable": permanent, no Trash.
- R1: the service's route is the thread's own checkout, so the entries are offered only for rows of the open thread's own worktree; other worktrees stay read-only.
- The existing frames already draw a Planned toolbar New file (+) (explorer-threads-files-pair); the new frames say it creates in the selected folder.

## Checks run

- Script: second run prints "already applied", counts asserted (27 new, 3 changed), bytes outside the changed and new sections identical (whitespace-normalised, table of contents removed), existing section ids and order unchanged, the table of contents only gained 27 entries, html.parser balance (0 bad, 0 open) for the file and each new section, one label (Planned) per new frame.
- 16 quoted test titles found in the app (`git grep -F` on `origin/main`).
- Viewed Light, Dark and Dim with `tools/frame-pixels.mjs` on a scratch copy with `<meta charset="utf-8">` (the 27 new frames in each theme, sampled by contact sheet; scratch only, deleted).
- Contrast of every text node in the new frames' stages, computed in Chrome against the composited background: nothing under 4.5:1 in Light, Dark or Dim except the disabled Save button in explorer-op-deleted-open (2.3, 3.0, 3.2; disabled controls are exempt, the base frame draws it the same). The borrowed chat column's pickers were dimmed (opacity .6, 2.5:1) in the base frame, so the new frames draw them undimmed. The two touched existing frames (explorer-file-menu, explorer-keyboard) still carry the dimmed pickers, unchanged.
- Overflow scan at a 3400 px viewport: no stage scrolls, no element sits outside its stage, page scroll width equals the viewport.

## Unverified

- The app was not run; layout and the menu and dialog look are read from the existing designs (`.menu`, `.dlg`, `.x2banner`), not from the web CSS.
- Menu and dialog positions, the sample count 14, file names, and "session.ts is a link" are samples.
- Whether the route shows the service's words unchanged to the web (the `ApiFailure` message), and what it sends for an OS permission error: not read. Toast prefixes ("Couldn't rename it.") are proposed, following "Couldn't open it.".
- Whether a thread waiting for approval holds an active run for the fence (the design assumes so); no test sends a thread mutate during a run.
- Whether Git status gives a created file U and a renamed one a letter (no letter drawn on rename); whether the tree draws links differently.
- Whether `autoFloatPreview` is synced between devices (`savedPrefs.ts` saves it with the other interface preferences; the storage layer was not read to the end).
- Drag to move (the service's `move` can change folders) has no frame; not asked, noted as a gap.
- The "Untrusted folder" sentence is the service's own and wrong for a file action; not drawn until the designer's lead rules on the words.
