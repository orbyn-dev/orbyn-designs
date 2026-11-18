# Pass 14a by-eye notes (Engineer batch 7). format: id | themes viewed | ok or damage
Selection: rank-engineer-10.json order, re-touched per status-counts-9 (res9.json), minus hold frames (terminal wording), minus frames in pass-11/12/13 notes. fix-pr-ids-14.json never appeared (waited about 50 minutes); the fallback skip list (signout-*, dialog-switch-branch, palette, shell-project-controls, profile-*, settings-crew) holds no frame of the first 40 anyway. App code: orbyn-engineering origin/main 634a9a80. Seen = Light, Dark and Dim, fresh headless Chrome profile per image, one image at a time; fixed frames were viewed again after the fix in all three themes (before-fix views of fixed frames were Light only, except changes-binary, three themes).
Fixes: kit/fix_engineer_pass_14a.py (idempotent, run twice, byte-identical outside the 10 changed sections).
details-popover | l,d,dim | ok (DetailsPopover.tsx row order and labels)
changes-binary | l,d,dim | DAMAGE (sizes "214 KB -> 236 KB" on the row and header; the app reports no sizes) fixed
changes-conflict | l,d,dim | ok
changes-rename | l,d,dim | ok
changes-staged | l,d,dim | DAMAGE (Staged / Unstaged groups do not exist in the app) fixed: Planned pills and description
comment-hover | l,d,dim | ok
comment-pending | l,d,dim | DAMAGE (chip under the removed line 15; the app draws it under the new-side line, and a pending comment has Remove comment) fixed
details-popover-empty | l,d,dim | ok
details-popover-error | l,d,dim | DAMAGE (only Branch and the error row; the app keeps Pull requests, Automations, Tools, Limits and the editor row) fixed
details-popover-loading | l,d,dim | ok
details-popover-many-servers | l,d,dim | ok
details-popover-tools-not-reported | l,d,dim | ok
device-launcher | l,d,dim | ok (Device is Planned)
device-launcher-disabled | l,d,dim | ok
explorer-collapsed | l,d,dim | ok
explorer-crew | l,d,dim | ok (Crew row Planned)
explorer-empty | l,d,dim | ok ("This folder is empty." in model.ts)
panel-launcher-crew | l,d,dim | ok
panel-launcher-menu | l,d,dim | ok
s-appearance | l,d,dim | DAMAGE (Reset to default drawn on an empty Code font field; app draws it only when a font is set) fixed
s-archive | l,d,dim | ok (ArchiveSection.tsx)
s-chat | l,d,dim | DAMAGE ("Applies to this computer" line; the app draws it only on General and Maintenance) fixed
s-diffs | l,d,dim | DAMAGE (Word-level highlights, Pull request title and body, Delete the branch after merge are not in DiffsSection.tsx) fixed: Planned pills and description
s-keys | l,d,dim | ok (Keybindings.tsx clash banner)
s-labs | l,d,dim | DAMAGE (Agent cursor, Voice input, MCP apps rows are not in LabsSection.tsx) fixed: Planned pills and description
s-source | l,d,dim | ok (SourceControlSection.tsx)
s-tasks | l,d,dim | ok (ScheduledTasks.tsx TaskDefaults)
s-threads | l,d,dim | DAMAGE (Archive threads after / Done and untouched; app: Settle idle threads; "opening message" vs "first message"; Sort the sidebar and Show thread costs not in the app) fixed
s-tools-claude | l,d,dim | ok (ToolsConnectors.tsx)
comment-thread | l,d,dim | extra: same chip-under-removed-line damage as comment-pending, fixed and viewed in 3 themes (not one of the 40)
s-maintenance | l only | DAMAGE found, NOT fixed: draws orbynd Restart, Native sessions, Caches, Logs, Reset; the app page is Diagnostics, Retention cleanup, OpenTelemetry, Library, App updates. Designer question.
Not viewed (shot only or not reached): s-projects, s-providers, s-tools-codex, s-tools-error, s-worktrees, s-x-appearance-display, s-x-appearance-env, s-x-appearance-sizes, s-x-archive-delete, s-x-chat-display, s-maintenance (dark, dim).
Known, left: the "+" (New file) glyph in the Files header of 236 frames has no app counterpart; kit/fix_explorer_extras.py already says Planned on the pair frame.
Scans: overlap/clip scan (scan11g.py) on the 29 viewed frames: only popover and menu overlays flagged (by design, seen by eye); injected overlap and clip both reported. Contrast scan (fp_contrast.py, 4.5, 29 frames x 3 themes = 87 runs): the only rows under 4.5 are the composer labels Opus 5.5, High and Supervised (opacity 0.6: 2.52 Light, 3.11 Dark, 3.63 Dim), shell-wide in every thread frame, not content of this batch. Designer question.
