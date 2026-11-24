# Pass 167: KC9 Beta caveat, watch TOC suffixes, one re-pin

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_167.py`, exec'd last by `kit/crew.py` (after pass 166). 23 sections change (caption or TOC title only); 635 screens, ids, order and groups unchanged, nothing removed. App read only with `git show a305629bf:<path>` on `repo/orbyn-engineering` (origin/main after `git fetch`; HEAD never moved).

## Why a grep for "web-built" found nothing
The caveat was in the file, in other words and not up front. Pass 166 put it only in the long "Limits of the evidence" paragraph near the end of each caption ("the routes ... are not in crates at origin/main, so a real service answers 404 and the web draws nothing"; present in all 19 KC9 captions). The Beta line reads "built in the web and tested", and the words "web-built" and "web-tested" never occurred. So the audit note's "every Beta caption says so" was true in substance and wrong in visibility. Fixed by adding the sentence up front.

## Changes
1. The 17 Beta KC9 frames (kc9-skill-proposal-card, -card-narrow, -review, -review-narrow, -review-refused, -confirm, -approving, -approved, -approve-failed, -dismiss-confirm, -dismissed, -stale, -review-stale, -none, -skills-item, kc9-skills-added-group, -added-group-empty) carry, directly after the Beta line: "Web-built and web-tested; the proposal routes are not built yet, so it draws nothing on a real service." Caption text only, in the existing caption paragraph. The two Planned frames are unchanged.
2. watch-broke, watch-bisecting, watch-reverted, watch-flow, watch-flaky: TOC title gains " (Planned)"; the Planned pills stay (1, 2, 1, 3, 1).
3. lessons-card-hidden-by-cap: pin a74e23b7e becomes a305629bf. Re-checked at the new pin: card.test.tsx "does not claim a hidden lesson goes into briefs, and says it is over the cap" exists and asserts the State sentence and that "On: goes into briefs" is absent; LessonCard.tsx stateWords() returns the sentence (no final full stop) after the in_next_brief branch and before the skill and per-brief branches; REPO_CAP 50 and GLOBAL_CAP 20 (store/crew_lessons.rs); docs/crew-lessons.md hidden_by_cap; core crew/README.md "at the cap (50 per repository, 20 global) the oldest least-used lesson is hidden, never deleted". All hold. The frame stays Planned (see below).

## Pass 166 audit note checked against the file
- "Every Beta caption says so": true only in the Limits paragraph; now up front too.
- 19 sections, 17 Beta and 2 Planned, 635 screens, titles (Beta without suffix, the two Planned with it), per-frame Planned pill counts (card 5, narrow 2, review 1, review-narrow 1, refused 1, confirm 5, approving 1, approved 2, approve-failed 1, dismiss-confirm 6, dismissed 3, stale 4, review-stale 1, none 2, skills-item 1, group 1, group-empty 1): all match the file.
- "Cited test names checked to exist": the 34 test titles in the script were searched at a305629bf in the proposals and skills test files; 33 found there, the 34th (live.test.tsx, “groups the list by scope ...”) is in a file outside those folders and was found there. All exist now.
- Routes still not in crates at a305629bf (git grep for skill-proposals under crates/: none; docs/crew-lessons.md, web/mock and web/src only).
- Not re-verifiable here, taken from the note as written: the contrast numbers, the 51 by-eye views, "dismiss-confirm 10 to 11" overlap count, the pixel and DOM hashes of 635 sections.

## Checks (CI off)
- Section parse before and after: 23 changed, stage HTML identical in all 635, everything outside the sections equal once the five TOC suffixes are applied to the old file.
- html.parser balance: the whole page has the same counts before and after (the shared shell has pre-existing unbalanced tags, so no tag count changed); no raw angle bracket in any new caption (asserted).
- Second build byte-identical; the script asserts counts, ids, order, groups, per-frame caption diff (exactly one inserted sentence), title diff (exactly " (Planned)"), pin diff.

## Not verified
- Not rendered in a browser this pass (caption and TOC text only, stage bytes identical).
- lessons-card-hidden-by-cap: the web now draws and tests the State sentence at the pin, so the "Planned, not built" label may be stale; not changed (not asked, and the Given to row and the Hidden filter were not re-checked). Lead to rule.
- Whether the five watch captions should name their Planned parts up front like pass 165's pill frames: not changed.
