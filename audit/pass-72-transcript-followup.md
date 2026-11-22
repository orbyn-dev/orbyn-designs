# Pass 72: transcript import, export and composer attach follow-up

Built on origin/main f48f783e by `kit/fix_engineer_transcript_followup.py` (one script). Idempotent: a second run prints "already applied". 14 frames added, 12 edited in text or rows; bytes outside those sections are identical except the 14 TOC links and the screen count (1435 to 1449), asserted by the script and checked by comparison. Code read-only (app origin/main 14c65a6f3: #1087 attach route, #1156 menus and sheet, #1176 composer drop; transcripts.rs, useTranscripts.ts, TranscriptShelf.tsx, transcriptsClient.ts, ImportTranscriptDialog.tsx, EngineSelect.tsx, exportAction.ts, folderMenu.tsx, threadMenu.tsx, projectFileDrop.tsx, ThreadBanners.tsx, ThreadView.tsx, SentFiles.tsx, personKey.ts). The rulings (export toast "Download started", engine choice in the preview, no Maintenance entry, composer attach) were read from audit/pass-52-transcript.md and the parked notes in git history (commit 43897ae2).

## Audit of the #395 frames and pc-b43 against the code
Correct, unchanged: export menu entries and order, the three toasts and "Try again", project menu and drop label, reading and preview rows, engine select and its note lines, the three service refusals, the Imported pill and note.
Drift fixed (text or rows only):
- pc-b43-*: the route is built and wired (#1087, #1176), not "not built"; the over-limit chip says "Transcripts can be up to 2 MiB." (no "50 MiB" remains in the page); the refusal sentences are the chip's own (Made by a newer Orbyn. Update Orbyn to read it. / This isn't a transcript Orbyn can read. / Transcripts can be up to 2 MiB.), not the service's, which #395 had put there; the refused chip draws the chat bubble, not an alert mark; "the message starts with the transcript" became "the attachment goes with the next message and the chip leaves on send".
- key-missing: the sheet maps person_required to the same sentence as desktop_required; the caption said it showed the service's other sentence.
- preview-dropped (and narrow): the list shows every message problem (text_cut, time_replaced, unknown_fields_dropped too), the pill counts only dropped ones; a row text_cut added to show it.
- importing: the engine select is disabled too (drawn dimmed).
- no-engine, project-menu, imported-thread captions: the "not drawn" case is drawn now; the picker accepts JSON files too; the "Orbyn transcript · N messages" top line is not in the app (marked Proposed); the Imported note is pinned between the thread and the composer in the app.

## New frames (ids)
Composer attach (Beta; the app builds them in #1176): transcript-attach-reading, -sent, -error-too-large, -error-too-new, -error-unreadable, -error-key, -error-failed, -drag-unknown, -reading-narrow, -errors-narrow. Planned: transcript-attach-dropped-count (the service answers `dropped`; the chip does not show it).
Import (Beta): transcript-import-error-engine, transcript-import-preview-choose-engine, transcript-import-drop-unnamed.

## Proposed (the code does not decide)
- The line "Attached to your next message only." under the chip (pc-b43-dropped, -dropped-many, -narrow and the attach frames). The code has the behaviour (the chip leaves on send) but the chip says only title and count.
- "· N messages · 2 left out" (Planned).
- The sent message's file chip name is the service's attachment name, drawn like any sent file.

## Not drawn, and why
- "Engine without transcript support": the attach route never reads the file's engine, so no such state exists.
- Thread gone / network failure: the composer shows the generic "Couldn't read this transcript." (drawn).

## Questions for the app side
1. The composer maps only person_required ("Sign in on this computer to add a transcript."). A page with no key gets desktop_required and falls to "Couldn't read this transcript."; the import sheet maps both to "This action is only available in the desktop app." Same cause, two sentences.
2. The chip says nothing about "next message only"; should it (Proposed line above)?
3. `dropped` and `problems` of the attach answer are not shown.

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, 26 changed or new sections compared; html.parser: the new and changed sections balanced (one raw `<thread title>` in a caption was caught and escaped).
- By eye: 22 frames with a changed picture x Light, Dark, Dim (66 images), fresh headless Chrome per theme, one at a time. Defects found and fixed: the sent chip sat left of the bubble (now right), Send was lit on an empty composer (dimmed), two captions that claimed things the picture does not show. The Light views of 14 frames were taken before a caption-only and sent-frame edit; their stage pixels cannot change from it, and the sent frame was re-viewed in all three themes. Captions-only frames (project menu, no-engine, key-missing, imported thread) have no picture change and were not re-viewed.
- Scripted (not a substitute): contrast min 4.89 Light, 5.14 Dark, 5.30 Dim (3 disabled skipped, 158 under a scrim skipped); overlap hits are only page text behind a sheet's scrim; injected overlap flagged (2 vs 0).

## Not verified
- Nothing ran in the app: every state is read from code, none seen. Whether the desktop shell shows where a download went is still open (pass 52).
