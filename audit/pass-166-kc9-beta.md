# Pass 166: the KC9 skill-proposal frames judged against the built web

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_166.py`, exec'd last by `kit/crew.py`. 19 sections change (17 go Beta, 2 stay Planned); 635 screens, ids and order unchanged, nothing removed or added.
App read only with `git show origin/main:<path>` on `repo/orbyn-engineering` at origin/main f02bde99d (HEAD never moved). Tests read, not run.

## The audit claim, checked
The web has the KC9 code: `web/src/features/crew/lessons/proposals/` (ProposalsSection, SkillProposalPage, model, proposals.css, section.test, review.test), `web/src/features/skills/SkillsPage.tsx` with `SkillsPage.crew.test.tsx`, and the `kc9-*` frames in `web/tools/pr-preview/catalog.mjs`. The "no KC9 code" claim is wrong.
The brief said the stale sentence, "N lessons now, M when proposed" and the narrow frames were not built. At f02bde99d they are: commit 26c19b528 (KC9 stale review, approved line and narrow layouts to Crew Designs v129) landed them with tests. Judged on that evidence.
**Big limit:** the service side is not in crates. `/api/crew/skill-proposals` exists only in `docs/crew-lessons.md` and in `web/mock/skillProposals.ts` (dev server only). A real service answers 404 and the web draws nothing (tested). The writer `crates/orbyn-core/src/tools/local_skills.rs` exists and is tested; nothing calls it for proposals. Every Beta caption says so. "Beta" here means web-built and web-tested, as briefed.

## Per frame
| id | before | after | named test (file, name) | picture |
|---|---|---|---|---|
| kc9-skill-proposal-card | Planned | Beta | section.test "draws one proposal: its name and line, what it is based on, its text and the person's three acts"; "hides and shows the lessons it is based on" | Based on suffix gone; rows "Learned ..."; ids keep a Planned pill; list group pills; title pill gone |
| ...-card-narrow | Planned | Beta | section.test "folds the lessons and previews 6 lines at a narrow width, while the wide card stays unfolded at 8" | suffix gone; fact column 96 px as the CSS; pills |
| ...-review | Planned | Beta | review.test "draws the whole text to edit, the proposal's facts and the two acts"; "cancels back ..."; "goes back to the Lessons page, telling why, when the proposal moved on" | Based on = "3 lessons" + ids pill |
| ...-review-narrow | Planned | Beta | review.test "stacks the facts and keeps Approve and Cancel on one row at a narrow width, and leaves the wide page unchanged" | facts now stack (they did not); window 1000 to 1110 px so the footer stays inside |
| ...-review-refused | Planned | Beta | review.test "keeps the edited text and relays the service's own secret refusal, never a placeholder" | sentence is the contract's "Not saved: ... save again." (docs/crew-lessons.md, core) |
| ...-confirm | Planned | Beta | section.test "approves through its confirm, ..."; "keeps the confirm open with the service's own words ..."; "sends the proposal's new revision ..." | suffix gone, rows, pills |
| ...-approving | Planned | Beta | review.test "says it is adding the skill and takes no second edit until the write answers" | banner not bold |
| ...-approved | Planned | Beta | section.test "approves through its confirm, ..."; "draws the added line the review page hands over, once" | list pills only. "Now a skill" chips are drawn by LessonsList.tsx but no test asserts them (said in caption) |
| ...-approve-failed | Planned | Beta | review.test "keeps the text when the write was refused, and Try again sends it again" | Based on |
| ...-dismiss-confirm | Planned | Beta | section.test "dismisses through its confirm and says so, without claiming the pattern is muted" | "Don't propose again" box kept with a Planned pill (app has none, test asserts no checkbox) |
| ...-dismissed | Planned | Beta | same test | toast "Proposal dismissed."; Undo and bar kept with a Planned pill |
| ...-stale | Planned | Beta | section.test "draws a proposal whose pattern lost a lesson, with Approve off"; "draws no lesson toggle for a stale proposal with no source lesson left"; "says what is true when Approve is off although three active lessons remain" | rows, pills |
| ...-review-stale | Planned | Beta | review.test "offers no Approve for a proposal whose pattern lost a lesson, and says why with the lessons it still rests on"; "says a lesson was deleted or turned off while the lessons read has not answered" | Based on, ids pill |
| ...-none | Planned | Beta | section.test "says there are no proposals yet, in the design's words" | list pills |
| ...-skills-item | Planned | Beta | SkillsPage.crew.test "draws a proposal waiting for the person as a Proposed card, and Review opens its page" (+ three "no Crew group" tests) | note "3 or more active lessons" (app's words); Check for updates pill |
| ...-skill-added | Planned | **Planned** | SkillsPage.crew.test "draws one skill added from lessons on its own page" covers the built page only | unchanged. The app page is one column with no Open folder, time, evidence rows or Files |
| kc9-skills-added-group | Planned | Beta | SkillsPage.crew.test "lists a skill approved from lessons under Added from lessons, as Personal"; "names an added skill by the service's own skill name, ..."; "lists no added skill when the proposal carries none" | Check for updates pill |
| ...-added-group-narrow | Planned | **Planned** | none (CSS only, no layout test) | unchanged |
| ...-added-group-empty | Planned | Beta | SkillsPage.crew.test "says where an approved skill will be listed while none is, and draws no Added heading" | Check for updates pill |

## Rules used
- Words differ: redraw to the app's. Element missing in the app but ruled in the design: keep it with a small Planned pill on that element (task ids, the mute box, Undo, Check for updates). The embedded Lessons list is the lessons-list design (still Planned in the file): a pill on each of its two group headings; the page-title pill went (the page is built: live.test).
- Honest copy: nothing about skills-local is stated as absolute. The two writer tests are named; "native engines only through skill_search/skill_load" is cited as a code comment with no test.

## Checks (CI off)
- Stage pixels, DOM and text hashes of all 635 sections before and after (Light, fresh headless Chrome): only these 19 differ. The two caption-only frames have byte-identical stage HTML; their pixel hashes differ by sub-pixel text anti-aliasing (max channel diff 6, 14 pixels above 8) because the caption above them is taller or shorter.
- By eye: every changed picture whole, Light, Dark and Dim (51 views; Dark and Dim as side-by-side pairs), fresh headless Chrome per theme, copy with `<meta charset="utf-8">`. Defect found and fixed: review-narrow clipped its footer once the facts stacked (window taller now); the confirm and dismiss-confirm cards still showed the old Based on suffix (removed).
- Contrast from rendered pixels (viewport 2600 high, scratch copy of tools/frame-contrast-overlap.mjs): 1,513 text rects per theme over the 17 pictures, below 4.5: 0; lowest 5.34 Light, 6.13 Dark, 6.99 Dim. About 595 rects skipped (under a scrim or toast).
- Clip 0 except the intended two-line clamp of built-in skill descriptions (9, as before); outside 0; overlap only as before (page text behind the two dialogs, clamped description text in the Skills frames). dismiss-confirm 10 to 11: the new Planned pill sits behind the scrim.
- html.parser balance of every changed picture asserted in the script; a second build is byte-identical; a second exec prints "already applied".
- Cited test names checked to exist in the files at f02bde99d.

## Could not verify
- Pixel parity with the running app: the web was not built or run; pictures are compared with code and tests.
- That a real service ever serves the routes (not in crates), that the template/scan exist, and the card's flex-wrap/narrow layout beyond the asserted fold and 6 lines.
- Fonts load from the network in headless Chrome. Not published: after merge the page is published to its artifact URL.

## Tell Eng 1
- Task-id links in card rows, the review's Based on row and the skill page are not built (Planned pills).
- Dismiss: no "Don't propose again" box, no Undo, toast is "Proposal dismissed." (pills mark the design's version).
- Skills page header has no Check for updates button (the Skills library design draws it).
- Skill page (PersonalSkill) has no Open folder, approval time, lesson rows or Files; skill-added stays Planned for that.
- Lessons list: second group sub is "A lesson here names path classes, never a path." (design: "They name path classes, never a path."), rows are not a table with a Learned from column.
- "Now a skill" chip and "not used now, it is a skill" line in LessonsList.tsx have no test; add one and the approved frame can claim them.
- Wording the web shows only while the lessons read is pending: "This proposal is stale: a lesson it was based on was deleted or turned off. Go back to dismiss it." and "3 lessons" (not drawn).
- The proposals service routes and the call into local_skills.rs are not in crates.
