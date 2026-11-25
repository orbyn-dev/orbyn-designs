# Pass 186: the issue-write frames (F68) and the Clear all blocks frames (G17)

Page `artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_186.py` (idempotent: a second run prints "already applied"). 17 new frames, five existing frames changed, no frame removed, no id renamed.

Read against the app at `origin/main 08fa490d6` (26 Nov 2026), `docs/issues.md` (Issues; "Issue writes and list controls"; "Create, comment, react, templates and project binding"), `docs/command-blocks.md` (Clear all blocks), and `docs/parity.md` rows F68 (Issues page) and G17 (command blocks). Code read: `web/src/features/issues/` (IssuesPage, IssueDetail, IssueComment #1633, IssueEdit, IssueStateMenu, Planned, api, http, edit; tests IssueComment/IssueEdit/IssueDetail/http), `web/src/features/panels/terminal/TerminalDrawerBody.tsx` (menuFor), `crates/orbyn-core/src/issues/` and `crates/orbynd/src/routes/` for the write routes and sentences, `crates/orbyn-core/src/host/blocks/` and `crates/orbynd/tests/command_blocks.rs` for the Clear route (#1497). Frame 1 was drawn because the F68 row says the web create, template picker, reaction and title controls have no frame and the editors "no frame draws them"; frame 2 because the G17 row says the Clear all blocks route is merged and the web has no button, frames first.

## New frames

| id | chip | what it draws |
|---|---|---|
| issue-write-new | Planned | the New issue button in the Issues page bar and the create dialog: Tracker and scope, Template (when the tracker has one), Title, Description, Labels and Assignees pickers; Create issue off until a title; one create per call |
| issue-write-new-template | Planned | the same dialog on GitLab with a template chosen: the template fills a missing Description, does not replace typed text and does not add labels; Labels/Assignees absent because that tracker has no candidates read |
| issue-write-new-refused | Planned | a create whose outcome is unknown: the service's "possibly created. Re-read the list before writing it again." and one button, Check the list, that re-reads and never re-sends; other refusals keep the draft and send it once more on the next click |
| issue-write-comment | Beta | the built comment box (#1633): label, box, byte count, one Comment button; posted comment shows after the tracker's own |
| issue-write-comment-refused | Beta | a refused comment: the service's sentence and "Nothing changed.", the draft kept, Comment offered again |
| issue-write-comment-planned | Beta | the box after a first "no such route": disabled, "Commenting is not available in this version.", Planned note |
| issue-write-description | Beta | the built description editor (#1593): pencil opens the inline form with the byte count, Cancel and Save |
| issue-write-description-refused | Beta | a refused edit: sentence + "Nothing changed.", draft kept, Save offered again |
| issue-write-labels | Beta | the built Labels plus and picker: current labels checked, candidates, filter, whole set in one update, 50 limit, Apply |
| issue-write-assignees | Beta | the built Assignees picker and its one special refusal: a checked assignee the candidates cannot address blocks Apply until unchecked |
| issue-write-not-offered | Beta | the not-offered state while the writers probe is unknown or answered "no such route": pencil/plus disabled with Planned pills, State as text with its Planned note, nothing sent |
| issue-write-tracker-not-supported | Beta | a tracker that reads issues but cannot edit: the picker says "Couldn't read the labels. <Tracker> issue edits arrive in a later update." with Retry; State as text with Planned |
| issue-write-title | Planned | the title in the page bar replaced by an input with Save and Cancel (the frame PR #1631 was closed for lacking) |
| issue-write-reactions | Planned | the reaction bar under the description (words and counts, Add reaction) and the eight-item add menu; add only, because the contract carries no "did I react" |
| block-clear-menu | Planned | the terminal tab menu with one more item, Clear all blocks…, after Clear output and Copy all output |
| block-clear-confirm | Planned | the confirmation: what is dropped, that a running command stays, that the terminal and its scrollback stay; Cancel focused, red Clear all blocks |
| block-clear-empty | Planned | after a clear: the finished blocks gone, the running block kept and still growing, one toast with the counts |

## Changed existing frames (minimum edits)

| id | change |
|---|---|
| issues-detail-built | the app now draws the comment box under the comments (#1633), so the picture gains it (empty, 0 of 64 KiB) and the writers are drawn live (R15 PR3); caption updated, the "no box to comment" claim removed |
| issues-list-built | caption: Sort is built and hidden until offered (the Planned pill in the picture is the not-offered state); the New issue button is not built (issue-write-new) |
| t3gap-issue-detail | writers drawn live and the comment box built in the picture; the two sentences saying "read only / Planned" replaced with pointers to the new frames; the activity events stay Planned |
| t3gap-issue-detail-state-menu | chip Planned → Beta; the State row is the built button and the menu the built one (states in the tracker's words, current marked); pencil/plus live, comment box built; caption rewritten against IssueStateMenu.tsx and the state tests |
| block-menu | the sentence saying Clear all was "dropped from the menu" because the service had no delete route is replaced: it is not in a block's menu because it acts on the terminal, the route is merged (#1497, Person) and the web button is Planned (block-clear-* frames) |

## Checks (local; this repo's CI was not run)

- Kit asserts: each replacement count, `html.parser` balance of the whole page (before and after), +17 sections and +17 TOC links with no dead link and no duplicate id, every unchanged existing section byte-identical, bytes outside the sections and the TOC identical (whitespace-normalised), and the pass pin present. Second run prints "already applied".
- Whole-frame render in fresh headless Chrome, Light, Dark and Dim: every new and changed frame at its whole stage.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 22 frames per theme, ~1624 text rects): none below 4.5 (min 5.04 Light, 4.83 Dark, 5.08 Dim); no clip and nothing outside a frame after the block-clear-confirm drawer was made 352 px tall (the added finished block clipped at 270 px); overlap only where a menu or dialog covers text, the same counts the base frames show (block-menu 2, t3gap-issue-detail-state-menu 3, t3gap-issue-start-thread 6).
- By eye: all 17 new frames and the 5 changed ones in Light, Dark and Dim; the reactions menu, the create dialog and the Clear-all dialog were checked again after their free-position adjustments.
- Copy searched for the old claims this pass invalidates ("Sort is Planned", "Clear all blocks is dropped", "no box to comment", "read only (the app code has no edit for them)"): none left in the changed frames.

## Not verified / limits

- No real tracker was contacted, no real `orbynd` run was made: every "built" sentence is from `origin/main 08fa490d6`, the route code and the test names in `docs/issues.md`.
- The web create, template picker, reaction control and title editor are not built: those frames are Planned, and their pictures are the design the web slice would build.
- The block-clear frames are Planned: the route is merged (#1497) and no web button calls it yet.
- Nothing is published: publish `artifacts/engineer-designs.html` to its URL in `artifacts.json` after the owner merges.

# Tell Eng 1 (web): what each frame covers, and the build notes

**Issue writes.** The list page gets a primary New issue button in the page bar that opens one dialog (no new route, no new navigation): Tracker + scope, Template, Title, Description, Labels, Assignees, Cancel / Create issue (issue-write-new). Create is one `POST /api/issues/item/create` through the page's one-write guard; a timeout keeps the service's "possibly created. Re-read the list before writing it again." and the dialog offers Check the list, never a re-send (issue-write-new-refused). Templates are `GET /api/issues/templates` (Local, no person key) and fill a missing body only; GitHub/Forgejo/Azure answer `[]`, so no Template row is drawn (issue-write-new-template). The Labels and Assignees pickers are the ones already built for the issue page.
**Comment.** Already built (#1633); issue-write-comment/-refused/-planned are the Beta frames to match, including the exact phrase "Commenting is not available in this version." and the draft-kept rule.
**Editors and state.** Already built (#1593); issue-write-description/-labels/-assignees and t3gap-issue-detail-state-menu are the Beta frames. The one-write guard, the byte count, the 50/25 limits and "Orbyn cannot address <login> yet. Uncheck it to continue." are the words the frames draw. The 422 "… issue edits arrive in a later update." is the tracker-not-supported frame.
**Title.** No title editor is built; PR #1631 (branch `feat/issue-title-editor`) was closed because no frame existed and the code was sound. issue-write-title is the frame; re-open the branch or drop the title field — that is a review decision.
**Reactions.** Not built. The bar (words and counts) and the eight-item menu are issue-write-reactions; the one-write route is `POST /api/issues/item/react`. Two contract gaps are named in its caption: a plain detail read carries no reactions (so the bar is only as fresh as the last write) and the counts carry no "did I react" (so the frame draws add only; taking one back needs a contract field or a comment-reaction read).
**Clear all blocks.** Add one item to the terminal tab menu (`menuFor` in `TerminalDrawerBody.tsx`), label "Clear all blocks…", after Copy all output; it opens the confirmation of block-clear-confirm (Cancel focused, red Clear all blocks); one `DELETE /api/threads/{id}/terminals/{terminal}/blocks` per terminal of the tab through the app's `request` (the route is already in `PERSON_ROUTES` in `api/personKey.ts`); the toast is "Cleared N blocks. M running command kept." or "There were no blocks to clear." and the drawer then reads the list again (block-clear-empty). Draw the item only where `canSendPersonKey()` is true (the rule Cancel run follows); a browser tab with no shell gets no item. The menu can only be offered per tab (a split tab holds more than one terminal): the drawer should clear each terminal of the tab, which is a call the design leaves to the build.

# Not decided here (for the lead / Eng 1 / Eng 4)

- **Reaction state in the contract.** The detail read carries no reactions and the counts carry no viewer state: the bar cannot show old counts after a reload and cannot draw "take mine back". Add `reactions` to the plain detail read and a "did this person react" flag, or the frames stay add-only.
- **Comment reactions.** The service supports them (`comment_id` on the react route, #1521) but the answer is the issue's counts only: the page cannot draw a comment's counts. Not drawn; needs a comment-reaction shape or a read.
- **Create on the other four trackers.** Candidates are GitHub-only, so only GitHub can fill Labels and Assignees; templates are GitLab/Linear only, and GitHub needs the issue-template file read (#1548) to have any. The frames show GitHub with pickers and GitLab with a template; the split is real until one side is built.
- **Person key in browser mode.** Every issue write and the Clear route are Person-class. Issue controls are not hidden where `canSendPersonKey()` is false today (the write answers 403 desktop_required in the same error line); RunBlock hides its Cancel button instead. Hiding or leaving the controls is a UI decision the frames do not force.
- **Clear all on a split tab.** The route is per terminal, so one menu press on a tab with more than one pane means one call per pane. If the build prefers a per-pane menu item, the frames need a second entry.
- **The toast words** ("Cleared N blocks. M running command kept." / "There were no blocks to clear.") are design copy, not app words: Eng 1 should confirm or replace them.
- **Phone/narrow create.** Not drawn; the create dialog at phone width is a separate frame if the page gets one.
