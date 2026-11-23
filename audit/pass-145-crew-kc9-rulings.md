# Pass 145: Crew KC9 lead rulings and the KC10 click line

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_145.py`, exec'd last by `kit/crew.py`. It changes 17 existing sections (15 `kc9-skill-proposal-*`, `kc10-notify-merge`, `kc10-notify-review`) and adds, removes or reorders none. All frames stay Planned. Method as in passes 142 to 144.

Sources: lead rulings on KC9 (merged #509), Engineering 4's answer on the write location (message from the coordinator), the KC10 ruling. App read only through `git show origin/main:<path>` (docs/crew.md rows KC9 and KC10, docs/architecture.md, crates/orbynd/src/main.rs): the app has no personal skills area yet, so the frames draw the settled name `skills-local`.

## Task A: KC9

| ruling | before | after |
|---|---|---|
| 1. same pattern | "3 lessons with the same pattern: redirects and returnTo links"; sample lessons were a failure, an escape and a correction | "3 active lessons with the same source, check kind and path class (repeated failure, unit test, web/nav)"; the three sample lessons are now three repeated failures (unit test, web/nav). Caption: decided in code, no model. Applied in the card, card-narrow, confirm, dismiss-confirm, stale, none, approved and the Lessons lists, review, skill-added |
| 2. fixed template | "Drafted by Crew from 3 lessons" in the skill text; caption: template or model call not decided | skill text ends "Filled in from a fixed template, using 3 lessons from orbyn-engineering."; card and review say the text is filled in from a fixed template, not written by a model, and can be edited before Approve (approving says "was filled in", read-only); every caption says so; character counts recomputed (690, 762 in the refused frame) and checked against the rendered text |
| 3. stale stays | drawn, caption said open question | "Based on 2 active lessons now: needs 3", Approve off; caption says ruled; the dropped lesson is drawn Off in the list |
| 4. Now a skill | "Became a skill" chip (approved, skill-added) | "Now a skill"; briefs column "not used now, it is a skill"; caption and skill-added line say the lessons stop entering briefs while the skill exists |
| 5. no Needs you row | drawn, caption said open question | caption: as ruled |
| 6. skills-local | "Would be saved as skills/redirect-checks/SKILL.md in the skills workspace, with one line in skills/catalog.json"; "Applies to: This repository"; "Add to skills workspace" | "Would be saved in: skills-local (device-local)"; "Applies to: All your projects · joins the Default selection"; no catalog line, no repo path, no scope chip; confirm "Add redirect-checks to skills-local?", button "Add to skills-local", rows Will be saved in, Applies to, Default selection |

Engineering 4's addition: the confirm, review foot, approved line, Skills page note and skill-added page say exactly "Available to engines through Orbyn's skills tools. Applies to all your projects. Added to the Default selection." No frame or caption says an engine loads a skill by itself (asserted: no "automatic", "every engine", "all engines"); captions say native engines do not find these skills by themselves in v1 and reach them through Orbyn's skills tools (search and load).

Per id (picture changes unless said):
- card, card-narrow, confirm, dismiss-confirm, stale: pattern line, Applies to, Would be saved in, template sentence, "Until then skills-local is unchanged." The two dialogs sit 40 px lower so the card's Review, Approve and Dismiss stay visible; card-narrow is 40 px taller (2440).
- review, review-narrow, review-refused, approving, approve-failed: same rows, skill text, counts, foot "Approve saves the skill in skills-local ...", failure banner "skills-local refused the write: redirect-checks could not be created (permission denied)."
- approved: "Added to skills-local. redirect-checks is listed on the Skills page as Personal. ..." plus the sentence above; Now a skill chips.
- dismissed, none: "Crew proposes a skill when 3 or more active lessons of one repository share a source, a check kind and a path class ... nothing is added to skills-local on its own."
- skills-item: card label "From 3 lessons · Personal"; note says it will be listed under "Added from lessons" as Personal, plus the sentence. skill-added: header "Personal · Added from 3 lessons · All your projects", plus the sentence.

## Task B: KC10
- kc10-notify-merge: "A click opens that merge in the Merge queue." became "A click opens the Merge queue and scrolls to that merge, so you can act there. The card itself never approves or merges." Caption likewise.
- kc10-notify-review: became "A click opens the Review queue and scrolls to that change, so you can act there. The card itself never approves." Caption likewise.
- No other kc10 frame says only "opens the Merge queue" or "opens the Review queue" (kc10-notify-what-notifies says where an overdue review is raised, unchanged).

## Evidence
- Script asserts: per-section replacement counts, ids, order and count (622) stable, only the 17 named sections differ, balance of div and span in changed pictures, no em dash, banned wording absent (catalog, skills workspace, Became a skill, Drafted by, "personal skills", automatic loading, library in a picture). Bytes outside the changed sections, the TOC and the screen count are identical to origin/main (compared). A second exec in the same namespace is a no-op, a double-exec build and a standalone run give the same file (`cmp`).
- By eye: all 17 pictures changed. Every frame viewed as a whole single image, Light, Dark and Dim (fresh headless Chrome per theme, copy with `<meta charset="utf-8">`). Defects found and fixed: the Approve dialog covered the card's buttons (moved 40 px), card-narrow overflowed by 7 px (taller), "skills-local" broke at its hyphen (no-wrap), the stale list still showed an active third lesson (drawn Off), the approving frame still said the text could be edited. After the last edit (skills-local wording and no-wrap) re-viewed whole in all three themes: card, card-narrow, confirm, review, approved, skills-item, skill-added. Viewed whole before that last text-only edit, not again after: review-narrow, review-refused, approving, approve-failed, dismiss-confirm, dismissed, stale, none, kc10-notify-merge, kc10-notify-review (kc10 pictures unchanged since).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, patched scratch copy that parses `color(srgb ...)`, viewport height 2400): 1,490 text rects per theme, below 4.5: 0; lowest 5.34 Light, 6.13 Dark, 6.99 Dim. Skipped: 1 dimmed on purpose (stale Approve), 549 under a dialog scrim.
- Overflow and clip: outside 0 in every theme; the only clip is the intentional two-line clamp of the copied built-in cards on the Skills page (as before). Overlap only in the two dialog frames (page text behind the scrim) and the Skills page clamp, as before. Injected-overlap proof: 0 without, 2 with.
- html.parser: unclosed 21 and mismatched 13 before and after (older placeholders); the 17 changed pictures add 0.
- No CI (off). Local checks only.

## Could not verify
- No app code exists for proposals or skills-local; every field and sentence is from the rulings. The folder layout inside skills-local, whether it keeps the name line rule, and how the skills tools list the skill are Engineering 4's.
- The sample lessons were rewritten only inside the kc9 frames; the merged `lessons-list` frames still show the old mixed-source samples.
- Fonts load from the network in headless Chrome. Not published: after merge the page is published to its artifact URL.
