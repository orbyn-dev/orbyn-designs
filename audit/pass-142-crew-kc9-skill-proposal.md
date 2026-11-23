# Pass 142: Crew KC9 Skill proposals (docs/crew.md row KC9, parity M29)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_kc9_skill_proposal.py`, exec'd last by `kit/crew.py` (after the KC2 and KC8 lines). Support file `kit/crew_kc9_skills_shell.html` (the title bar and sidebar of the `t-skills` frame in `engineer-designs.html`). It adds 15 sections at the end of group "32. Lessons" and changes nothing else. All are Planned: nothing proposes, stores or adds a skill from lessons, and no lesson exists in the app yet either (KC5 is Planned). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.

Sources read (app only through `git show origin/main:<path>`, HEAD never moved): `docs/crew.md` row KC9, `docs/parity.md` M29 ("remaining: not built; frames not drawn"), `docs/architecture.md` Workspace, `web/src/features/skills/SkillsPage.tsx`, `crates/orbyn-core/src/tools/skills.rs`, `crates/orbynd/src/routes/skills.rs`, `crates/orbyn-core/src/project/workspace.rs`, and the merged Lessons frames (pass 135 and 139).

## What the app does today (it shaped the frames)

The skills workspace is the library, a Git folder (`<data>/workspace`, or a checkout adopted in place). A skill is `skills/<name>/SKILL.md` and is listed only if `skills/catalog.json` has an entry for it with the same name as the file's `name:` line (`catalog()` drops it otherwise, silently). `category` is a required string but may be empty. The Default profile enables every skill except rea and social ones. The Skills page is read-only and calls every skill "Built in". Nothing in the app writes a skill. A library move refuses local edits ("The library has local edits. Commit or move them first.").

So "Approve" is a write of one folder plus one catalog line into a Git folder, and the frames say that.

## Where a proposal appears (justified)

The plan names no Needs you row. KC3's field is for a task, a run or a merge that waits for a person; a proposal blocks nothing. So: the Lessons page (a "Skill proposals" section above the groups, always present) and the Skills page (a "Proposed" group above Built in). Whether KC3's field should ever carry one is a question for Eng 2.

## Frames (ids)

| id | what it shows |
|---|---|
| kc9-skill-proposal-card | Lessons page, one proposal: name, one line, Based on 3 lessons (open, each with Open), scope, would-be path, first 8 of 14 lines, secret scan line, Review, Approve, Dismiss |
| kc9-skill-proposal-card-narrow | the same at 640 px: lessons folded, 6 lines, actions wrap |
| kc9-skill-proposal-review | full review page: whole SKILL.md editable, path, "Nothing is installed or enabled until you press Approve", Approve and Cancel |
| kc9-skill-proposal-review-narrow | the review at 640 px |
| kc9-skill-proposal-review-refused | edited text holds a key: "Not added: this looks like it holds a secret. Edit it and approve again." (proposed wording, parallel to the lead's lesson wording) |
| kc9-skill-proposal-confirm | Approve from the card asks first ("Add to skills workspace"), full text not opened yet |
| kc9-skill-proposal-approving | review while writing: read-only box, inert buttons, Adding… |
| kc9-skill-proposal-approved | Lessons page: green "Added to skills workspace" with a link; the 3 lessons carry "Became a skill" |
| kc9-skill-proposal-approve-failed | write refused: plain reason, file named, nothing added, text kept, Try again |
| kc9-skill-proposal-dismiss-confirm | Dismiss asks, with "Don’t propose this pattern again" |
| kc9-skill-proposal-dismissed | card gone, "No proposals", the app toast with Undo (10 s, the lessons-deleted-undo toast) |
| kc9-skill-proposal-stale | "Based on 2 lessons now: needs 3", Approve off, Review and Dismiss on |
| kc9-skill-proposal-none | no proposals yet: when Crew proposes, nothing is added on its own |
| kc9-skill-proposal-skills-item | Skills page with a "Proposed" card and one button, Review |
| kc9-skill-proposal-skill-added | the added skill's own page: "Added from 3 lessons · This repository" |

Screens 607 to 622 (572 on the branch point; KC2 and KC8 added 16 before this rebase). The TOC gains exactly the 15 links.

## Honest copy

Every caption starts "Planned, not built:" and cites KC9 and M29; the title says (Planned) and the page shows the Planned pill. The secret scan is "is meant to" (nothing built, no test run). The skill text is an example: how Crew decides that three lessons share a pattern, and who writes the text (a template filled from the lessons, or a model call with a budget), are not decided and not drawn.

## Evidence

- Script guarantees (asserted every run): 15 unique ids, all `kc9-skill-proposal-*`; every stage balances div and span tags; no em dash, no raw `<name>` placeholder in a caption; the added sections sit together at the end of group 32; no existing section changed. `scratch` comparison (`git show origin/main:` copy with the 15 sections, 15 TOC links and the count edited back out): byte-identical; existing ids stable and in order. A second `kit/crew.py` run and a standalone run of the script give the same file (`cmp`).
- By eye: all 15 frames, whole frame, one image at a time, Light, Dark and Dim (45 views), from a copy with `<meta charset="utf-8">`, one fresh headless Chrome per theme. Defects found and fixed: the Approve dialogs hid the Approve button (dialog moved under the card), a raw `<name>` in a caption swallowed text, the Review button on the Skills card had dark text on dark (the page's `.skc span` rule), the toast ended with a stray dot, the "Became a skill" row text wrapped badly, the approving page still said "until you press Approve", the dismiss checkbox drew a box inside a box. Not re-viewed whole after the very last edits: kc9-skill-proposal-dismiss-confirm (tick glyph; the dialog was re-viewed as a crop in all three themes) and kc9-skill-proposal-approving (re-viewed whole in all three themes).
- Contrast from real rendered pixels (`tools/frame-contrast-overlap.mjs`, patched scratch copy that parses `color(srgb ...)`, viewport height 2400): 1,440 text rects per theme; below 4.5: 0 in each theme; lowest 5.34 Light, 6.13 Dark, 6.99 Dim. Skipped: 1 dimmed on purpose (the stale card's Approve), 535 under a dialog scrim.
- Overflow, clip, overlap: outside 0 in each theme. Overlap only in the two dialog frames (page text behind the scrim, as in the other dialog frames) and in the Skills page (the clamped text of the copied Built in card descriptions, intentional two-line ellipsis; the same card as `t-skills`; clip 3 is the same clamp). Injected-overlap proof: 0 without, 2 with.
- html.parser: unclosed 21 and mismatched 13 on origin/main and after (the older `<engine>` placeholders); my 15 sections add 0.
- No CI (off). Local checks only.

## Open questions

Engineering 2 (core):
1. How is "same pattern" decided for three lessons (the same fingerprint family, the same path, a model judgement), and does a pattern need all three in one repository?
2. Who writes the proposal text: a template filled from the lesson texts (no model call), or a model call (which engine, which budget, and does it pass the answer-key check)? Is a proposal that holds a secret refused before it is stored, and is that tested?
3. A deleted lesson leaves a proposal at "2 lessons now": does Crew withdraw it, keep it until dismissed, or propose again when a third lesson appears? Drawn: it stays, Approve off.
4. Does "Don’t propose this pattern again" mute only this exact pattern, and where does a person see and clear a muted pattern? Does Undo clear the mute? Not drawn: no list of muted patterns.
5. Does a lesson that became a skill keep going into briefs (it would repeat the skill)? Drawn: a chip and a link only.
6. Should KC3's one needs-you field ever carry a proposal? Drawn: no.

Engineering 4 (library and skills workspace):
1. Where is the file written, and how is it listed? The frames say `skills/<name>/SKILL.md` plus one line in `skills/catalog.json` with no category. Confirm the catalog line and the empty category.
2. Writing makes the library dirty, and a library move refuses local edits today. What happens to an added skill when the library updates or is replaced by a clone? Where should a person's own skill live so an update never drops it?
3. How is a skill scoped to one repository? The app has profiles (global) and no repository scope; the frames draw "This repository" and no way to widen it.
4. Is an added skill in the Default selection as soon as it is listed (the default selection enables every skill except rea and social)? The plan says nothing is enabled until Approve, which holds, but can a person add it and leave it off?
5. Refusals not drawn: a skill with that name already exists; the edited name line no longer matches the folder. Should the service refuse before writing?

Engineering 1 (web):
1. The Skills page is read-only and says "Built in" for every skill; a Proposed group, a Proposed chip, and "Added from 3 lessons" in place of "Built in" are new.
2. The Lessons page needs a Skill proposals section (always shown) and a "Became a skill" chip on a lesson row; the review is a page of its own like a lesson's card.
3. Review from the Skills page opens the same page; its Back link should return to where you came from.
4. The Approve dialog and the toast reuse the Crew dialog and the app toast. The dialog's position (under the card) is a drawing choice because the frame is taller than a window.

## Could not verify

No app code exists for proposals, so every field and message is from the plan row and the frames. The read of the app code is from origin/main at the time of the pass. The proposed wording of the refusals is mine. The toast's countdown motion is not drawn. Fonts load from the network in headless Chrome. Not published: after merge the page is published to its existing artifact URL.
