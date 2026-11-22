# Pass 52: transcript export and import entry points (Beta)

Built on origin/main c3d5fe1d by `kit/fix_engineer_transcript.py` (frames in `kit/transcript_frames.py`). Idempotent: a second run is a no-op. 21 new ids, screens 1304 to 1325. App PR #1073 (service routes), docs/attachments-transcripts.md.

## What the code says
- Export: `GET /api/threads/{id}/export` is Local, writes nothing and takes no path; the web saves the answer itself. Saving in this web is a Blob and a download link with no dialog (`runpage/download.ts`), and the toast there reads "Download started". So no file-name sheet: menu entry, then toasts. File name = thread title + `.orbyn.json` (lead's ruling).
- Import: `POST /api/threads/import?project_id=..&engine=..&dry_run=true`, Person class (person key). It needs a project, so the entry is the project folder menu (`folderMenu.tsx`) and a drop on a project row. The Add project button is a plain button, not a + menu. Per the lead: no entry in Settings > Maintenance.
- The answer carries `title`, `message_count`, `dropped`, `problems[{kind,index,code}]`, never text. Dropping codes: not_an_object, unknown_role, text_missing, text_empty, message_limit; changing codes (text_cut, time_replaced, title_missing, unknown_fields_dropped) are not listed in the sheet.
- Engine: `?engine=` or the file's label, else "engine: name the engine for this thread." (the lead's ruling: the sheet has an engine select starting at the project's default).
- Refusal sentences are the service's: "A transcript is at most 2 MiB.", "This transcript was made by a newer Orbyn.", "This file is not an Orbyn transcript.", "This action is only available in the desktop app." (no key) and "This action needs the person at the desktop app." (wrong key, same place).
- Result: thread has `source: orbyn-transcript` and `imported_at`; the messages are log events (read-only history, searchable); no tool items; the first run starts a fresh session.

## Frames (all Beta)
- Export: `transcript-export-menu`, `-menu-sidebar`, `-exporting`, `-saved`, `-failed`
- Import entry: `transcript-import-project-menu`, `-drop`
- Sheet: `transcript-import-reading`, `-preview`, `-preview-dropped`, `-importing`, `-engine-menu`, `-preview-no-engine`
- Refusals: `transcript-import-error-too-large`, `-too-new`, `-unreadable`, `-key-missing`
- Narrow (640 px): `transcript-import-preview-dropped-narrow`, `-error-key-missing-narrow`, `transcript-imported-thread-narrow`
- Result: `transcript-imported-thread`
- Edited text only: pc-b43-drag-over, -dropped, -dropped-many, -rejected, -narrow (the file now exists and ends in `.orbyn.json`; the attach route is still next; the 50 MiB and the three refusal sentences follow the service; `.transcript` names became `.orbyn.json`); pc-k36-earlier and -unreadable (one sentence: a transcript import has its messages in the thread).

## Proposed (the code does not decide)
The three menu entries and the drop target; the "Exporting transcript…" in-flight toast and the failed toast with Try again; the whole sheet; the second line under each refusal; the "Orbyn transcript · N messages" and "Imported 22 Nov · new messages start a fresh session" lines. The "Imported" pill is the one pc-k36 draws.

## Checks
- Rebuild: second run no-op; bytes outside the 21 sections, their 21 TOC links, the screen count and the seven edited sections identical to origin/main; html.parser unclosed and mismatched counts equal origin/main (146 and 122). One raw `<project>` in a description was caught and escaped.
- By eye: 21 frames x Light, Dark, Dim (63 images), one at a time, after the final edit (pixel hashes of the last render equal the viewed ones, apart from 1 level noise). Defects found and fixed: spinners too faint (now 13 px, full ink ring); the engine list covered the hint line and the buttons (now sits on a spacer under the select); the drop label and the project menu covered thread rows (moved over the empty thread area); the too-large frame said 184 KB beside "3.4 MiB" (the file row now says 3.4 MiB); two descriptions claimed wrapping and a narrow sheet width that the frames do not show.
- Scripted (not a substitute): contrast from rendered pixels, min 5.28 Light, 5.20 Dark, 5.51 Dim (5 disabled controls skipped, 415 covered by a scrim or popover skipped); 0 clip, 0 outside, 0 below. Overlap hits (18 per theme) are all page text behind a scrim or popover (the three export-menu hits and eight sidebar-menu hits are the base frames' own); none inside a sheet. Injected overlap flagged on real content (3 without, 5 with).
- CI off (temporary): no CI ran; these are the local checks.

## Open questions
- Toast: "Download started" says nothing about where the file went; does the desktop shell reveal it?
- The sheet's engine select when the project has no default engine (described in transcript-import-preview-no-engine, not drawn).
- A file made with an engine this install lacks answers 404: its sentence is not drawn (no wording in the code yet).
- Where a transcript dropped on a non-project part of the window should go (drawn: nowhere; the composer keeps attach, pc-b43).
