# Pass 135: Crew KC5 Lessons (plan row G5, renamed KC5; parity row M25)

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_g5_lessons.py`, exec'd last by `kit/crew.py`. It adds 22 sections as the new group "32. Lessons" and changes nothing else. All 22 are Planned: nothing stores, reads or serves a lesson (`git grep -i lesson` on origin/main finds only `docs/crew.md` and `docs/parity.md`).

Sources read (app read only through `git show origin/main:<path>`; HEAD never moved): `docs/crew.md` "Kiro Crew features" (row KC5), `docs/parity.md` M25, `crates/orbyn-core/src/crew/README.md` (Rules to keep, `EvalHistory`), `score.rs` (`EvalHistory` holds pass rates per engine and brief kind), `web/src/features/crew/autopilot/approvals/CrewSettings.tsx` (pages are rows with an Open button, routed by `crewPage`), and Engineering 2's design note `g5-lessons-design.md` with the lead's rulings in `assignments-2026-11-23.md` (workspace `output/harness-crew/`). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.

## Placement

Lessons follow the existing Crew settings pattern: a row on Settings › Crew with an Open button, and a page of its own. No new nav destination, Crew tab or sidebar entry (`lessons-settings-row`, after Escapes; the position is a proposal for Engineering 1).

## Frames (ids)

| id | what it shows |
|---|---|
| lessons-settings-row | the Lessons row (Open beside Planned), between Escapes and Independent oracle |
| lessons-list | the page: per-repository "Use lessons" switch, groups This repository (6 of 50) and All repositories (2 of 20), one Off row; text, source chip and link, learned, used, scope chip, Open |
| lessons-use-off | the same list with the switch off |
| lessons-empty | nothing learned yet, the three triggers |
| lessons-loading, lessons-error | reading, and can't read (Try again, Copy the error) |
| lessons-card | a repeated-failure lesson: fingerprint, "seen on 2 tasks within 60 days", how it is used, Did it help: Not measured |
| lessons-from-escape, lessons-from-revert | the same card for a confirmed escape and a revert |
| lessons-from-correction | a promoted All repositories lesson from an override (no Promote action) |
| lessons-disabled | a lesson turned off (Off chip, Turn on) |
| lessons-edit, -saving, -error, -refused, -saved | text box with the 300-character count; saving; service unreachable; secret scan refused (proposed wording); saved with Edited by you |
| lessons-promote-confirm, lessons-promote-refused | Promote to all repositories asks first; refused while the text names a path |
| lessons-delete-confirm, lessons-deleted | the Crew removal dialog (red Delete lesson); the list after |
| lessons-list-narrow, lessons-edit-narrow | 640 px window |

## What changed after the lead's naming message and the ruled design

The first draft followed plan row G5 alone. `docs/crew.md` KC5 and Engineering 2's ruled note add: turn off (state `disabled`), promote (only a person; refused while the text names a path, because a global lesson names path classes only), a "use lessons" switch per repository (on by default under Preview), at most 5 lessons and 1,500 characters in one brief, 50 per repository and 20 global, 300 characters, `uses` and `last_used`, evidence ids only, and EvalHistory recording that the router does not read. The scope switch asked for in the task became Promote (the note has no way back to one repository). "Used in N briefs" is drawn because the shape holds `uses` and `last_used`.

## Honest copy

Every frame says Planned (pill on the title, "Planned, not built:" caption, Source line citing KC5 and M25). "Is built to" is used for the data-only rule, citing the README Rules to keep (router inputs are the brief and the machine's configuration; the brief has no answer-key field; messages and facts pass the secret scan and answer-key check; the verifier is code). No absolute is promised: "Did it help" reads Not measured; the frames never say the router cannot be reached by lessons beyond "is built so". Held or redacted lessons are not drawn (see question 4). Medium risk sample path: no risk chip appears; the only path is `web/nav/redirect.ts`.

## Evidence (page rebuilt; 22 frames x Light, Dark, Dim)

- Diff against origin/main: 22 sections, one group header and 22 TOC links added; every other byte equal (script asserts it, `scratch` check repeated after the rebase onto f50ad082); ids and order of the 532 existing sections unchanged; 532 to 554 screens. A second run of `kit/crew.py` gives the same file.
- By eye: all 22 frames, whole frame, one image at a time, in Light, Dark and Dim (66 views), from a copy with `<meta charset="utf-8">`, one fresh headless Chrome per render, after the last edit that changes pixels. Defects found and fixed before the final render: the confirm dialog sat left of centre (percentage width in a shrink-wrapped overlay; now fixed 600 px as the other Crew dialogs), group counts looked like links (underline removed), the Open button was clipped by the table edge (column widened), and a key-shaped sample string in the refused frame (now a plain placeholder). Defects in the final render: none.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, patched scratch copy that parses `color(srgb ...)`, viewport height 2400): 1,442 text rects per theme; below 4.5: 0 in each theme (lowest Light 5.61, Dark 6.47, Dim 6.47); 1 skipped as dimmed on purpose (the existing Open Independent oracle button), 132 skipped as under a dialog.
- Overflow, clip, overlap: clip 0, outside 0 in each theme; overlap hits only in the two dialog frames (page text behind the scrim, as in the other dialog frames). Proof the scan sees: 0 hits without and 2 with the injected overlap span.
- html.parser: the page has the same 11 unclosed and 9 mismatched tags on origin/main and after (other frames' `<engine>` placeholders); each new stage balances its div and span tags (asserted in the script).

## Open questions

Engineering 2 (data shape):
1. The README says `EvalHistory` is the slot learning feeds and the router reads it (`score.rs`); the plan says lessons never reach the router and KC5 says the router does not read it yet. The frames say only that Crew records each task with the lessons it carried. Confirm lessons are added after routing, as text, and not as a brief field the router sees (the README says a router's inputs are the brief).
2. What does a failure of the secret scan or answer-key check do at `crew_start`: leave the block out, leave the lesson out, or refuse the start? Not drawn.
3. Does a delete stop the same fingerprint writing the lesson again (the hash is the dedupe key)? Can a delete be undone? Can a promoted lesson go back to one repository? The dialogs claim none.
4. A refused edit: wording of the scan refusal (the frame's is a proposal). Where is a lesson hidden by the cap read (oldest unused hidden first)?
5. Does the per-repository switch stop learning, and does it silence the All repositories lessons? The frame claims only that briefs get none.
6. May a fingerprint lesson show a test's name to the person (the fingerprint line does), given the answer-key check?
7. "Add a lesson by hand" is a write in the note but not in the ruled KC5 row; no add control is drawn.
8. Does a revert Crew made after main broke write a lesson, or only a person's revert?

Engineering 1 (web): the Lessons row and route (`crewPage`), the table and card, Promote as its own confirm, and the narrow cards. Nothing is built; Eng 1 builds from these frames after the by-eye pass merges.

## Could not verify

No app code exists to read, so every field name and message is from the design note. Wording of refusals is proposed. Fonts load from the network in headless Chrome; if offline the fallback face is used, which only changes widths slightly.
