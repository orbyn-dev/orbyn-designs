# Pass 44: parity batch 1, chat and attachments (rebuilt on main 8408b086)

Script: `kit/fix_engineer_parity_chat.py` (frame sources `kit/pc_lib.py`, `pc_frames_a.py`, `_b.py`, `_c.py`). It appends one group header ("Parity: chat and attachments (batch 1)"), 37 `pc-*` sections after the last section, 37 TOC links before `</nav>`, and bumps the screen count (1121 to 1158). Counts asserted (4 + 5 + 6 + 10 + 10 + 2); a second run is a no-op (md5 8286d484dd4346aa27fd9602651c44e9 both times); a frame already in the page is regenerated in place, so editing a frame source and rerunning updates it. Bytes outside the 37 sections, their TOC links, the group header and the screen count are identical to origin/main 8408b086 (checked by stripping those four things from both and comparing). Whole page and every `pc-*` section pass `html.parser` balance (0 unbalanced).

Sources (read only): orbyn-engineering origin/main 5134ffbb5 (`AttachmentStrip.tsx`, `useAttachments.ts`, `Composer.tsx` onDrop and `composer-box[data-dragging]`, `QueuedMessages.tsx`, `SteerState/SteerDelivery/SteerStateEvent.ts`, `threadLogs.ts`, `projection.ts`, `MarkdownMedia.tsx`, `mediaSource.ts`, `SentFiles.tsx`, `rich-content.css`, `FileViewer.tsx`, `useFileTabMenu.tsx`, `NativeSessions.tsx`, `composer.rs` limits), `docs/parity.md` rows B8, B43, B61, C19, D27, K36, `output/harness-crew/eng1-parity-triage-2026-11-21.md`. No upstream source was needed.

## Code decides: what each item has and what the frames say

| Item | Code today | Status of frames |
| --- | --- | --- |
| B8 HEIC and big photos | Nothing converts or shrinks. Images up to 10 MiB, others 50 MiB, else "Images can be up to 10 MiB."; a chip with no kept id turns Send off. HEIC appears only in project icons. | Planned (core converts, web shows state) |
| B43 transcript file dragged in | A dropped file uploads as a plain attachment; the box draws a 2 px dashed outline. No transcript file is produced anywhere (export is core work). The thread link chip exists (x-chat-mention-thread-chip). | Planned |
| B61 steer marks | Wire done: steer answers `message_id` and delivered or queued, `steer.state` carries delivered, queued or failed, a refused steer returns the text to the queue and the timeline shows one lifecycle line. No mark under the message. | Beta (Eng 1 builds the marks on a finished contract) |
| C19 gallery and lightbox | Dialog built (Previous, "N of M", Next, zoom, Copy link, Copy image, Save, Close; arrows, Escape, focus back; "Image unavailable · alt"); one gallery per message. A sent attachment is a text chip that opens one image alone. | Beta (the join of sent images into the gallery is the web build) |
| D27 file viewer controls | Built: Copy contents (toast "Contents copied" / "Couldn't copy. ..."), Add file to message, Save file (download, no toast), Open in editor, Preview/Source/Edit, Edit's Save errors. Plain text files have no bar; the actions are in the ⋯ menu. | Beta; one frame Planned: the "Download started" toast on Save file (the code raises none) |
| K36 earlier messages | An import resumes the engine session and copies no messages; the thread opens empty. | Planned |

## Frames (37; Planned 12, Beta 25)

- B8 (4, Planned): `pc-b8-converting` (HEIC "Converting photo…" and a PNG "Shrinking photo", Send dimmed), `pc-b8-done`, `pc-b8-failed` (red chip, Retry, Remove; Send stays off), `pc-b8-narrow`.
- B43 (5, Planned): `pc-b43-drag-over` (dashed outline and "Drop to add this thread's transcript"), `pc-b43-dropped` (24 px chip), `pc-b43-dropped-many`, `pc-b43-rejected` (newer Orbyn, damaged or not a transcript with "Add as a file", over 50 MiB), `pc-b43-narrow`.
- B61 (6, Beta): `pc-b61-pending` ("Sending…"), `pc-b61-delivered`, `pc-b61-queued` (engine with no mid-turn input; row without Steer), `pc-b61-failed` (red mark, lifecycle line, back in the queue row), `pc-b61-several`, `pc-b61-narrow`.
- C19 (10, Beta): `pc-c19-gallery-three`, `-gallery-mixed` (each message its own gallery), `-gallery-many` (12), `-closed` (focus ring on the opener), `-gallery-narrow`, `-lightbox-open` (1 of 3), `-lightbox-next` (2 of 3, 150%, "Image copied"), `-lightbox-many` (7 of 12), `-lightbox-unavailable`, `-lightbox-narrow`.
- D27 (10; 9 Beta, `pc-d27-save-file` Planned): `-header` (hover on Save file), `-source`, `-edit`, `-copied`, `-copy-failed`, `-copy-off` (archive: Copy and Add dimmed), `-save-file`, `-save-error` (409 line), `-tab-menu` (Copy contents and Add file to message in the editor's ⋯), `-narrow`.
- K36 (2, Planned): `pc-k36-earlier` (earlier messages above "Imported 21 Nov · continues in Orbyn", "Show earlier"), `pc-k36-unreadable`.

Left as is, on purpose: `editor-tab-menu` still draws Reveal in the left bar and has no Copy contents; `pc-d27-tab-menu` is the menu the code has. Replacing it is a decision for the Designer lead (open question in the PR).

## Method and results

- By eye: all 37 frames in Light, Dark and Dim, one image at a time (111 images), after the last edit. The last edit (a colour change of the stand-in network screenshot) was viewed again for the 7 frames it touches in all 3 themes (21 more). After the rebuild on 8408b086 all 111 renders were byte-identical to the viewed ones (md5 of every PNG), so nothing was viewed twice for nothing.
- Scripted (`tools/frame-pixels.mjs`, `tools/frame-contrast-overlap.mjs`, fresh headless Chrome profile per theme): 37 frames x 3 themes. Contrast from rendered pixels (text made transparent for the exact background): 1843 text rects per theme, minimum 4.89 Light, 5.14 Dark, 5.30 Dim (all >= 4.5), the lowest is the failure sentence on the red chip. Skipped by rule: 18 rects of controls dimmed on purpose (opacity under .9: the model, effort and access picks while a turn runs, the same dimming as the Subagents frame) and 5 covered by an overlay.
- Overflow, clip and overlap over the whole frame: none outside the window; the only clips are ellipses on purpose (the long path in `pc-d27-narrow`); the only overlap is the popover of `pc-d27-tab-menu`, whose opaque menu covers four words of code (4 pairs, same in all 3 themes). Proof the overlap scan sees: an injected span over real content in the first frame is flagged (0 without it, 2 with it, in each theme).
- Behind a dialog (the lightbox) and under the drop label the page content is `visibility:hidden`, so the scan does not count text a person cannot see.

## Decisions to check

- Photo chip: 40 px high, a 28 px lead (picture, spinner or alert), name, one line. The code draws a 28 px thumbnail in a 24 px chip; the frames make the chip taller instead.
- The queued row's label wraps to two lines (116 px) so the message text it carries is readable; the code truncates the text instead.
- File names and endings of transcripts (`.transcript`) are placeholders until the export exists.
- B61 adds the "Queued for the next turn" mark (the code's `queued` state) to the three the item names.
- Lightbox backdrop is the page's own surface colour; the app's `--color-backdrop` may differ.
