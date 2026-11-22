# Pass 63: the Library list, prompt, env set, edit form and launcher follow the app

Built on origin/main b59b0bc7 by `kit/fix_engineer_workflow_leftovers.py` (one new script). Idempotent: a second run prints "already applied", bytes identical. 0 new ids, 15 changed in place. Read against app origin/main 308c7afcc (read only): `web/src/features/library/{LibraryPanel,Pages,ItemForm,ValueForm,UseDialog,model}.tsx`, `library.css`, `web/src/features/panels/{PanelHost.tsx,strip/tabs.ts,strip/launcher.tsx}`, `web/src/features/settings/providers/ProviderTable.tsx`.

## What the code says (code decides)
- A list row is a name and one line (description or "No description", then "N parameters" / "no parameters"; an env set "N variables"; a Personal row starts with Imported, From repo or Shared when it did not start here). No icon, no Run, Insert or Apply on a row. Tabs "From repo . N", "Personal . N", a "New item" button, the search, a count line "N of M items match" with Clear search under it, and the note.
- A repo prompt page has Copy to Personal only; "changed since the last commit" is not drawn. An env set page lists names with the fixed mask or "No value on this computer", Replace/Remove/Add value, Edit names, Delete. No Plain/Secret kinds, no Reveal here; applying a set to a shell is Planned (LibraryPanel.tsx).
- Create and edit is a dialog (ItemForm): Kind only for a new item; Name, Description, Command or Prompt, Parameters (name, label, type, choices, default, Required, Remove parameter N), Environment sets, the Saved to Personal line, Cancel and Save. The conflict banner has Reload only (Compare is Planned); the conflict is another window, not a file.
- The + menu lists Library only when the service reports one, after Review and comments and Devices. No engine row carries a Preview pill.

## Frames (15, ids unchanged)
workflow-repo, workflow-personal, workflow-many (the list, search count line moved out of the field); workflow-empty-repo, workflow-empty-personal, workflow-narrow (same list top, also drawn with icons or a plus on the empty button); workflow-prompt (a repo prompt page); workflow-env (a Personal set, work-laptop, 4 variables); workflow-env-apply (kept as Planned: label, Planned pill beside Apply, dialog without plain/secret); workflow-edit, workflow-edit-error (a new workflow, so Kind shows), workflow-conflict (retitled "the item changed in another window", also in the table of contents) as dialogs over the Library; workflow-launcher (text only: position and when it is offered); provider-list, provider-list-narrow (OpenCode Preview pill removed, a sentence added to provider-list).

## Checks (CI off, temporary: these are the local checks)
- Rebuilt on b59b0bc7 after #406 merged; bytes outside the 15 sections identical to origin/main except the one table-of-contents link for workflow-conflict. Second run is a no-op.
- html.parser: 15 of 15 sections balanced (0 unclosed, 0 mismatched; div counts equal).
- By eye: 15 frames x Light, Dark, Dim = 45 images, one at a time from a fresh headless Chrome profile per theme, after the final edit of each frame. List and page frames were viewed cropped to the Library panel (the rest of the frame is byte-identical to its earlier build); the dialog, launcher and Settings frames were viewed whole.
- Scripted (not a substitute): contrast from rendered pixels over 896 text rects per theme, min 4.81 Light, 5.34 Dark, 5.88 Dim (nothing below 4.5; 1 disabled and 219 covered rects skipped); clip and outside-frame scans: 0 flags; overlap flags only where a dialog or the + menu sits over page text (existing modal pattern, checked by eye); an injected overlap was flagged in each theme. The scan tool fails on `color(srgb ...)`, so a patched scratch copy was used; the tool in the repo is unchanged.

## Changed, not re-viewed
- The prose paragraph under each heading is not in the screenshots; it was proofread in the script only. The Planned label on the workflow-env-apply heading likewise.

## Not verified or left alone
- The app shows list and page in one scroll (side by side from 700 px); the design keeps its Back to Library drill-in.
- The + menu in the sibling frames (panel-launcher-menu, panel-launcher-crew, device-launcher*, explorer-non-git) and in workflow-launcher omits "Linked threads", which the app lists after Tools; the Crew views row draws a chevron the code does not. Not changed here.
- provider-picker and provider-picker-narrow still draw a Preview pill on DeepSeek V4 under OpenCode; provider-list still shows Claude Code . Personal and . Work instances. Engine rows beyond the OpenCode pill were left to the engine-* frames' owner.
- Item pages of a repo env set (names with "Name only") are described in workflow-env, not drawn.
- The app code read is origin/main 308c7afcc; a later app change could differ.
