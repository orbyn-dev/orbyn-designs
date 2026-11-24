# Pass 176: the Default-profile sentence of the KC9 frames

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_176.py`, exec'd last by `kit/crew.py` (after pass 175). 640 screens, ids, order, groups and titles unchanged, nothing removed; the page is regenerated, never hand-edited.

## What changed
The picture sentence "Available to engines through Orbyn's skills tools. Applies to all your projects. Added to the Default selection." is now, exactly (agreed with Eng 1):
"Available to threads on the Default profile through Orbyn's skills tools. Applies to all your projects on this device."
- Pictures (10 frames, 3 themes each): kc9-skill-proposal-review, -review-narrow, -review-refused (the Approve footer), -confirm, -confirm-refused (the dialog paragraph), -approved (the added banner), -skills-item (Skills-page note), -skill-added (skill page note), kc9-skills-added-group and -group-narrow (group note; its own tail "Saved in skills-local on this device, not in your repository." is kept, so "on this device" appears twice there).
- Captions (all 21 KC9 frames that carried the pass-172 paragraph or quoted the sentence; 11 caption-only): the pass-172 paragraph "enforced for the MCP tools ... only partly" is replaced by a statement that the sentence matches the code, with the files and tests; the three quotes of the old sentence (confirm, skills-item, added-group) use the new one; each caption ends "Pass 176 note."
- Not the sentence, unchanged: the "Applies to / joins the Default selection" row of the review pictures and the "Default selection: The skill joins it" row of the confirm dialog.

## Evidence (git fetch -q, then git show origin/main:<path>; HEAD of repo/orbyn-engineering never moved; app origin/main 4d092f94f, after #1459)
- `crates/orbyn-core/src/tools/skills.rs` `tool_selection`: serves the route's selection and adds device-local skills only while `!route.limited` (the Default profile), to MCP `skill_search` and `skill_load`; tests `a_local_skill_reaches_the_mcp_reads_and_never_the_library`, `a_limited_profile_does_not_get_a_local_skill`.
- `crates/orbyn-core/src/tools/local_skills.rs` module comment: personal to this device, applies to every project; native discovery not built. `tool_selection` takes a route, no project.
- Difference: the app's own words still read the old sentence at 4d092f94f (`web/src/features/crew/lessons/proposals/model.ts` lines 12, 16, 43, `ProposalsSection.tsx` 409, `web/src/features/skills/SkillsPage.crew.test.tsx` 155). #1459 did not change them; #1451 not seen on main. The pictures are ahead of the app; the captions say so.

## Checks (CI off)
- Script asserts: each replacement count, no old sentence left in any picture or caption, no raw `<`, `>` or em dash in a caption, one mark per caption, html.parser balance per changed stage, ids and order stable, every other section byte-identical. Second run: same output bytes.
- Whole-frame renders, headless Chrome, fresh profile per theme, old vs new: stage boxes identical for all 10 frames in Light, Dark and Dim (no reflow of the frame); pixels differ only where the sentence is.
- By eye, Light, Dark and Dim, whole frame (half-scale triptychs) and a full-size crop of the confirm dialog: the longer sentence wraps inside the dialog, the Approve footer (wide and narrow), the banner and the two Skills notes; no clip, no push of buttons or cards. No text box adjusted.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, copy at a 3600 px viewport): 504 text rects per theme, below 4.5: 0; lowest 5.34 Light, 5.69 Dark, 6.18 Dim, same as before. Overlap and clip lists equal the old page's apart from the changed words (the dialog over the page, pre-existing).
- html.parser on the whole page: 13 stray end tags, 21 open at the end, identical before and after (pre-existing, simple void list).

## Not verified
- Not compared with the running app or service; tests read, not run; the web was not built.
- "No test found uses two projects" is a search of tests read, not proof.
- The rendered file was opened directly (the page has no meta charset); glyphs rendered correctly. The brief's meta-charset copy was not used.
- Contrast skips text covered by the dialog scrim (the confirm frames' dialog text: 0 rects measured); read by eye only.
