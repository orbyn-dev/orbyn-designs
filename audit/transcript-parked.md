# Transcript export/import frames: parked

Branch feat/design-transcript-import-export, from origin/main c3d5fe1d. Parked on the lead's pause. No frame is built and nothing is viewed by eye. artifacts/engineer-designs.html is untouched.

## Done (research only)
Read app PR #1073 and origin/main of orbyn-engineering (contracts/transcripts.rs, core conversation/transcripts.rs, routes/threads.rs, docs/attachments-transcripts.md, personKey.ts, ThreadHeaderMenu.tsx, threadMenu.tsx, folderMenu.tsx, Sidebar.tsx, HistoryImport.tsx, Toasts/store, runpage/download.ts). Found the kit and render tools (kit/fix_engineer_usage_checked.py pattern, tools/frame-pixels.mjs, tools/frame-contrast-overlap.mjs). Rendered base frames to the scratchpad for reference.

## Findings that decide the frames
- Export: no app dialog. `GET /api/threads/{id}/export` is Local; the web saves with Blob and anchor, like the Run page, whose toast is "Download started". Plan: toast frames (exporting, started, failed with Try again), entry in the thread header menu and the sidebar thread menu.
- Import: `POST /api/threads/import?project_id=..&dry_run=true` (Person class, sends the person key). A project is required, so the entry is the project folder menu (folderMenu.tsx: New thread, Copy path, Project settings, Grouping). The sidebar header "Add project" is a plain button, not a + menu. Plan: "Import transcript…" in the project menu, a drop on a project row, then the sheet: reading, preview, preview with dropped (codes only, never text), importing.
- Error wording from the code: 2 MiB "A transcript is at most 2 MiB."; newer "This transcript was made by a newer Orbyn."; unreadable "This file is not an Orbyn transcript."; key missing (desktop_required) "This action is only available in the desktop app." (stale key, person_required: "This action needs the person at the desktop app.").
- Result: the thread has source "orbyn-transcript" and imported_at; messages are ordinary log events, so history is read-only and searchable. Reuse pc-k36-earlier for the marker.
- pc-b43-* contradict the code: the composer chip route is not built, the ending is `.orbyn.json` (not `.transcript`), the limit is 2 MiB (not 50 MiB), and export exists. Their notes need a rewrite once the new frames exist.

## Left
All ids transcript-*, a kit script (idempotent, counts asserted), pc-b43/pc-k36 note edits, by-eye pass in Light, Dark and Dim, contrast and overlap scans, audit/pass-NN-transcript.md, TOC and count, PR.

## Open questions
- Toast wording: "Download started" (code) or a file name in it. Does the desktop shell show where the file went?
- Engine missing in the file makes import fail with "engine: name the engine for this thread." Does the sheet need an engine choice?
- A second entry in Settings, Maintenance next to agent history import? It needs a project.

## Rulings from the lead (2026-11-22, while paused)

- Export toast reads "Download started"; the file is named after the thread title plus `.orbyn.json`.
- The import preview includes an engine choice that defaults to the project's default engine.
- No second entry in Settings > Maintenance.
- The composer-chip attach IS coming (POST /api/threads/{id}/transcripts, Eng 3): keep pc-b43-*, but fix it to `.orbyn.json` and 2 MiB.
- #391 and #328 stay as they are.
