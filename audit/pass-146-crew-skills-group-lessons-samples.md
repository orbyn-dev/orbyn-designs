# Pass 146: the "Added from lessons" group on the Skills page, and one source per sample lesson

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_146.py`, exec'd last by `kit/crew.py` (after pass 145). It adds 3 sections at the end of group "32. Lessons" and changes 11 existing ones (10 pictures, 1 caption). Screens 622 to 625; the TOC gains exactly the 3 links. All frames stay Planned: nothing proposes, stores or lists a skill from lessons, and no lesson exists in the app yet (KC5, KC9). Sources: Kiro Crew docs, reviewed for ideas, nothing copied. App read only through `git show origin/main:<path>` (`web/src/features/skills/SkillsPage.tsx`, `skills.css`, `docs/crew.md` rows KC5 and KC9); HEAD never moved. Method as in passes 135, 139, 142 and 145.

## Task 1: the group, drawn

What the Skills page does today (read from code): one grid of read-only cards, every one "Built in", an optional category per card; no group headings. A library with no skill shows one sentence ("No skills in this workspace yet."), a filter with no match shows one sentence. The grid is 3 columns, 2 below 800 px, 1 below 500 px. A skill with no category shows under All only.

New ids (card layout of the page, copied from the `skills-item` frame's markup):
- `kc9-skills-added-group`: header "37 built in · 2 added from lessons"; group "Added from lessons" with count 2, then Built in. Two cards, `redirect-checks` (From 3 lessons in orbyn-engineering) and `date-format-checks` (From 3 lessons in orbyn-planner): name, one line, neutral Personal chip where a built-in card says Built in, source line whose repository name is a link to those 3 lessons. Group note: "Available to engines through Orbyn's skills tools. Applies to all your projects. Saved in skills-local on this device, not in your repository." (the ruled sentence plus the location; nothing says an engine loads a skill by itself). Order top to bottom: Proposed (only while a proposal waits), Added from lessons, Built in: Proposed asks for a decision, Added is yours, Built in is the library. Sidebar Skills number 39 (37 + 2), said to be for Engineering 4.
- `kc9-skills-added-group-narrow`: 640 px, sidebar hidden, 2 columns as `skills.css` does below 800 px, note wraps.
- `kc9-skills-added-group-empty`: the group is absent and one line above Built in says where such a skill will be listed. Chosen because the page never draws an empty group (a category with no skill has no filter and no heading; empty states are one sentence), and an empty heading with a 0 would show a group a person cannot fill from that page. The line stays so a person learns that approving a proposal adds a skill here; shown only while Crew Preview is on (a proposal for Engineering 1, not ruled). The Lessons page's always-present "Skill proposals" section has a different reason. Sidebar number 37. No narrow empty frame: same markup, the line wraps.

Changed (caption only, stage asserted identical): `kc9-skill-proposal-skills-item` now names the three new frames where it described the group.

## Task 2: Lessons list samples, before and after per id

Finding: most rows were already single-source, and the group counts already equal the rows drawn (6 of 50, 2 of 20, 5 of 50 after a delete, hidden 3 and 1, filter 4). What was not coherent, and what changed:

| row | before | after |
|---|---|---|
| repeated failure | text named `auth-paths`; source "Task 5b2d8a3 and 1 more / Use next in the auth redirect" (no fingerprint) | text "failed on web/nav before"; source line shows the fingerprint `web/nav/redirect.test.ts › keeps next inside the app · failed on 2 tasks` (same as the card) |
| confirmed escape | source "Escape log · confirmed by you" | "Escape 9be4410 · web/nav · confirmed by you" (the merge, as the escape log names it) |
| revert | source "Switch the date helper..." | "... · your revert" |
| All repositories rows (2) | scope All, no word on who promoted | "... · promoted by you" (only a person promotes) |
| last used | "last Sat 7 Nov, 16:40" on four rows while two corrections learned at 16:12 and 16:30 read "Not used yet" (a 16:40 brief would have carried them) | "last Sat 7 Nov, 16:05", before the corrections |
| hidden list | `build-cache`, "Task ... / Use next in the build cache", "Escape log", "Keep migration files..." (a High-risk path class word) | `web/build`, fingerprint `web/build/cache.test.ts › rebuilds a changed file · failed on 2 tasks`, "Escape 4d7a2e6 · web/settings · confirmed by you", "Keep formatting changes out of a refactor task", "promoted by you" |

Per id (pictures): `lessons-list`, `lessons-use-off`, `lessons-deleted-undo`, `lessons-deleted` (rows above; frames 90 px taller because the source lines wrap: 1600 to 1690, 1520 to 1610), `lessons-list-narrow` (same rows as cards), `lessons-hidden` (1320 to 1360), `lessons-card` and `lessons-left-out` (`auth-paths` to `web/nav`, last used 16:05), `lessons-from-escape` (source adds "Escape 9be4410", last used), `lessons-from-revert` (last used). Captions of these frames gain a "Pass 146" sentence. Correction rows keep "Task ... / Your answer or override · task" (it already reads "your correction on <task>"). `lessons-edit*`, `-promote-*`, `-move-back-confirm`, `-disabled`, `-add*` untouched (their cards show other rows).

## Evidence

- Script asserts: per-section replacement counts, ids and order of the 622 existing sections stable, only the 11 listed sections differ, the `skills-item` picture unchanged, div and span balance of every new and changed stage, no em dash, banned wording absent in the new frames ("automatic", "every engine", "all engines", "skills workspace"), leftovers absent (`auth-paths`, `build-cache`, `Escape log · confirmed`, `16:40`). Compared against origin/main: 11 sections differ, 3 added, nothing removed, order stable, everything outside the sections, the 3 TOC links and the screen count byte-identical. A second exec in the same namespace is a no-op; a standalone run gives the same file.
- By eye: the 10 changed pictures and the 3 added frames (13), each viewed as a whole single image, Light, Dark and Dim (39 views), fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`, after the last edit that changes pixels (the last edit after the renders was caption text only). Defects found and fixed along the way: the two new cards' footers wrapped differently (now one column), the narrow header action was shortened without need (full "Check for updates" fits), the narrow frame was 440 px too tall, the list frames ended almost at the bottom edge with the longer rows (taller). Defects left: none seen. Caption-only frame (`kc9-skill-proposal-skills-item`): stage asserted identical, caption proofread.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, patched scratch copy that parses `color(srgb ...)`, viewport height 2400): 1,310 text rects per theme over the 13 frames, below 4.5: 0 in each theme (lowest 5.34 Light, 6.29 Dark, 6.99 Dim). Skipped 15 per theme: the clamped lines of the copied built-in cards.
- Overflow, clip, overlap: outside 0; clip and overlap only on the three Skills frames and only the intentional two-line clamp of the copied built-in cards (3 clipped descriptions, as in `kc9-skill-proposal-skills-item`); none on the new Personal cards or on any Lessons frame. Injected-overlap proof: 0 without, 2 with.
- html.parser: each changed or added stage balances (0 unclosed); the whole page differs from main only by the old unclosed `<engine>` placeholders' effect on later `</section>` tags (21 and 13 on main, 27 and 17 with the 3 new sections).
- No CI (off). Local checks only.

## Could not verify, and left as is
- The `kc9-skill-proposal-*` frames (pass 142 and 145) embed their own copy of the Lessons list with another sample (three repeated failures in web/nav, so a pattern exists). Not changed: the pattern rule needs those rows, and each frame would need its own by-eye pass. They still say "last 16:40" and the old source wording for the rows that did not change; if wanted, a follow-up can align them to this pass.
- The escape log frames (`escape-*`) name the area web/auth for the same escape as the lesson row ("web/nav" here); not changed in this pass.
- No app code exists for lessons, proposals or skills-local; every field and sentence is from the rulings. Whether skills-local skills count in the sidebar number, and whether the Personal chip and the group are rendered by the Skills page or by the skills tools, are Engineering 4's.
- Fonts load from the network in headless Chrome. Not published: after merge the page is published to its artifact URL.
