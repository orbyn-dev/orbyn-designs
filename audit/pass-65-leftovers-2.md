# Pass 65: + menu, providers, one-scroll Library, repo env set

Built on origin/main fbdce10f by `kit/fix_engineer_workflow_leftovers_2.py` (one new script; `fix_engineer_leftovers_2.py` already exists from #275). Idempotent: a second run prints "already applied", bytes identical. 1 new id, 29 changed in place. Read against app origin/main 308c7afcc (read only): `panels/{PanelHost.tsx,strip/tabs.ts,strip/launcher.tsx}`, `library/{LibraryPanel,Pages}.tsx`, `library.css`, `settings/providers/ProviderTable.tsx`, `thread/composer/ModelPicker.tsx`.

## What the code says (code decides)
- + menu order: Changes, Browser, Activity, Side chat, Tools, Linked threads (always), Review and comments, Devices and Library (when offered), Crew views (disabled, Planned pill, no submenu, no arrow), Open file.
- Model picker: a model row is label, description and a check. No Preview pill; Search models is built; state rows exist only for an engine whose host is not ready.
- Provider list: one row per registered engine. "Claude Code . Name" rows exist only after a person adds an instance.
- Library: one scroll; the list and the chosen item's page side by side from 700 px of window (2fr / 3fr), stacked below. No back arrow.
- A repo env set page: names with "Name only", no mask, no Edit names or Delete, source line, Copy to Personal.

## Frames
- + menus (6): workflow-launcher, panel-launcher-menu, panel-launcher-crew (labelled Planned), explorer-non-git, device-launcher, device-launcher-disabled. Linked threads added, Crew views chevron removed; the device menus' Crew views Beta is now Planned. panel-tabs-narrow: prose only.
- Pickers (2): provider-picker, provider-picker-narrow: Preview pill and the Planned pill on the (built) search removed; Planned pill on each engine heading whose state words the code does not draw.
- Provider list (2): provider-list, provider-list-narrow: one Claude Code row.
- Library one scroll (17): workflow-detail, -insert, -run, -run-error, -run-result (thread kept, panel 460), shipped-workflow-run-confirm-source/-env/-env-many/-cancel/-unreadable, workflow-prompt, -env, -env-apply, -edit, -conflict, -readonly: list and page side by side (panel maximised), back arrow gone, dialogs byte-identical. workflow-narrow: 690 px window, list with the page below. workflow-repo: prose only.
- New (1): workflow-env-repo (Beta), after workflow-env; TOC link; screen count 1383 to 1384.

## Checks (CI off, temporary: these are the local checks)
- Rebuilt on fbdce10f; outside the 30 sections bytes identical except one TOC link and the screen count. Second run no-op. html.parser: 30 of 30 balanced.
- By eye: 29 frames x Light, Dark, Dim, one image at a time, fresh headless Chrome per theme, after the final edit (workflow-run-result and workflow-narrow re-viewed after their last change). workflow-repo and panel-tabs-narrow are prose only (stage byte-identical).
- Scripted: contrast min 5.04 Light, 4.83 Dark, 5.08 Dim (nothing below 4.5; 14 disabled, 659 covered skipped). Overlap flags only where a menu or dialog sits over page text, plus the pre-existing picker note; clip flags: pre-existing picker chip row and cut list, and the thread title ellipsis in workflow-narrow. Injected overlap flagged in each theme. Patched scratch copy of the scan tool (color(srgb)).

## Changed, not re-viewed
- Prose paragraphs and heading labels are outside the screenshots; proofread as text.

## Open questions for the engineer
- library.css switches to two columns on the viewport (`@media (min-width: 700px)`), not the panel. At the default 380 px panel in a normal window the list gets ~138 px, and a list with nothing chosen fills only 2fr. Intended, or a container query?
- Repo env set: the lead's list said "mask"; the code shows "Name only" for a repo set, so that is drawn.
- Device menus: the code labels the tab "Devices" and orders it after Review and comments; those frames still say "Device" beside Browser with a Beta pill (the devices pass owns them).
- t3gap-family-* frames say there is no Linked threads tab; the code has one.
- enginehost-*, usage-* and settings frames still show "Claude Code . Personal/Work" rows; not touched here.
- panel-launcher-crew submenu sits at a fixed top, not beside the row (pre-existing).

## Not verified
- App at a later commit may differ; nothing was run in the app.
