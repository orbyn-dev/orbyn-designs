# Pass 77: transcript composer copy after app PR #1179

Built on origin/main 882a32ae by `kit/fix_engineer_transcript_1179.py` (one script, text only). Idempotent: a second run prints "already applied". No frame added or removed: 1494 screens, TOC entries unchanged except one title (transcript-attach-error-key). 10 sections edited; bytes outside them and that one TOC title are identical, asserted by the script. Code read-only: app origin/main b953d8732 (#1179: TranscriptShelf.tsx, useTranscripts.ts, their tests, composer.css .transcript-note; ImportTranscriptDialog.tsx refusalFor for the sheet).

## What the code does now, and the drift fixed
- The line "Attached to your next message only." is built: under the kept chips only (not under a chip being read or refused), before the strip of reading and refused chips. It was marked "proposed". pc-b43-dropped loses that marking (Beta, built); the line is named in pc-b43-narrow and transcript-attach-sent; transcript-attach-dropped-count stays Planned for the left-out count only, and says so.
- desktop_required and person_required both give "This action is only available in the desktop app." in the composer (the sentence the sheet already showed for both). The old "Sign in on this computer to add a transcript." is gone; desktop_required no longer falls to "Couldn't read this transcript.".
  - transcript-attach-error-key: drawn for person_required with the old sentence; kept its id, retitled "desktop app only", chip and caption now stand for both codes (the caption says so).
  - transcript-attach-error-failed: desktop_required removed from its causes.
  - transcript-attach-errors-narrow: first chip takes the new sentence; caption fixed (it said "three others" and listed two; a "longest sentence" claim I tried was false by pixels and was dropped).
  - pc-b43-rejected: points to the two other reasons with the new sentence.
  - transcript-import-error-key-missing (and -narrow): the sheet was already right; captions now say the composer agrees, and that the sentence is the sheet's own mapping, not the service's words.
- Checked and unchanged (code agrees): the three service refusals in the composer, Add as a file only for unreadable, reading chip, kept chip, send clears kept chips and keeps refused, drag-over frames, transcript-attach-reading(-narrow), -drag-unknown, pc-b43-dropped-many, the other import sheet frames.

## Changed frames (ids)
pc-b43-dropped, pc-b43-narrow, pc-b43-rejected, transcript-attach-sent, transcript-attach-error-key, transcript-attach-error-failed, transcript-attach-dropped-count, transcript-attach-errors-narrow, transcript-import-error-key-missing, transcript-import-error-key-missing-narrow.
Only the picture of transcript-attach-error-key and -errors-narrow changed (the sentence); the others are caption edits.

## Questions
1. The note's style in the app (.transcript-note: 16 px side padding, label size, muted) is drawn as 11.5 px muted text under the chip row; the exact size is not measured against the app.
2. The composer now maps desktop_required and person_required to a sentence that tells a person in the desktop app nothing to do. Intended for a stale key after a restart?
3. `dropped` and `problems` of the attach answer are still not shown (transcript-attach-dropped-count, Planned).

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, 10 changed sections compared, TOC and screen count unchanged; rebuilt on origin/main 882a32ae and byte-identical to the reviewed file.
- html.parser: the 10 changed sections balanced.
- By eye: all 10 changed frames x Light, Dark, Dim (30 images, whole section with caption), fresh headless Chrome per theme, one image at a time, after the final edit. Defect found and fixed: one false caption claim and one wrong count in the narrow frame.
- Scripted (not a substitute): contrast min 4.89 Light, 5.14 Dark, 5.30 Dim (0 disabled, 48 under a scrim skipped); no overlap, outside-frame or clip hits except ellipsis noted; injected overlap flagged (2 vs 0).

## Not verified
- Nothing ran in the app: every state is read from code and tests, none seen.
