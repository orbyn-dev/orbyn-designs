# Pass 151: Crew KC9, KC6 and KC10 rulings (2026-11-24)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_151.py`, exec'd last by `kit/crew.py` (after pass 146). It changes 20 existing sections (5 pictures, 15 captions only) and adds 5. Screens 628 to 633 after the rebase onto pass 150 (it was 625 to 630 before); the TOC gains exactly the 5 links. All frames stay Planned. Rulings: `output/harness-crew/parked-designer.md` "RULINGS 2026-11-24" (KC9, KC6, KC2, KC10; KC5 is pass 150, another agent). KC2: Stop again has no confirm, so no frame changes.

App read only through `git show origin/main:<path>` (HEAD never moved): `web/src/features/crew/lessons/proposals/{model.ts,SkillProposalPage.tsx,proposals.css}` (KC9, #1358) and `web/src/features/crew/autopilot/approvals/{WatchPanel.tsx,watchModel.ts,BackgroundCreate.tsx}` (KC6, #1363). The two PR numbers are the other way round from the task text (#1358 is the skill proposals, #1363 the watches).

## KC9 (ids `kc9-skill-proposal-*`, `kc9-skills-*`)

| id | before | after |
|---|---|---|
| approve-failed | footer already “Nothing was written. Approve or Try again sends the same text once more.” (a Try again exists) | picture unchanged; caption says it, and that the built footer differs when the service did not answer (not drawn) |
| review-refused | normal footer (“Approve saves the skill in skills-local …”) | picture unchanged; caption says the scan refusal keeps it |
| card | “Three active lessons … made one proposal”; “with the three lessons listed”; quoted “Based on 3 lessons” | “3 or more active lessons … make one proposal (the sample has 3)”; “its lessons listed”; quote matches the picture (“3 active lessons with the same source, check kind and path class”) |
| card-narrow | “The three lessons fold …” | “The lessons fold … (3 in the sample)” |
| review, skill-added | “the three lessons it is based on / came from” | “the lessons …” |
| approved | caption and picture “the three lessons it came from” | “the lessons it came from” (picture changed) |
| dismiss-confirm | dialog “The three lessons it was based on stay as they are.” | “The lessons it was based on stay as they are.” (as built; picture changed) |
| none | already “3 or more active lessons” | caption notes the ruling |
| stale | amber lead sentence bold (already) | caption says bold as built, and that Review opens the new review-stale frame |
| skills-item, skills-added-group, skills-added-group-narrow | card name plain text (checked: no underline or link drawn) | caption says plain text, not a link |
| **ADDED** review-stale | none | review page of a stale proposal: amber note, bold lead “This proposal is stale:” then “it now rests on 2 lessons and needs 3. Go back to dismiss it.”; Approve off (dimmed on purpose), no Dismiss, no footer sentence; “Based on” lists the 2 that remain and “(2 lessons now, 3 when it was proposed)”; text still editable, as built |

Built differs (for Engineering 1): the stale review note reads “Approve is off: a lesson it was based on was deleted or turned off. You can still read the text; go back to dismiss it.”; the ruled words above are the design. The built `UNKNOWN_FOOT` (service did not answer) is not drawn in any frame.

## KC6 (ids `watch-*`)

| id | before | after |
|---|---|---|
| needsyou | filter chips “Needs you 3 · Background 2” | “Needs you 3 · Background 3”; no chip of its own for a watch; caption says the two watch rows count under Background (picture changed). `needsyou-background` (no watch row) still draws 2 |
| setup-template | Template picker and budget after “When it turns failing”; hint “Budget for each run the watch starts.” | already as built; picture unchanged; caption confirms against `BackgroundCreate.tsx` |
| failing-template | “Open the run” with no target said | button kept; caption: opens the run’s own page in Background › Recent runs, needs the run route (#1354, Planned), until then the app returns to the list |
| paused | long “Paused: it is off” banner | unchanged; caption points to the three new frames (it draws the rules of a pause at length) |
| failing | caption only | pointer: a first failing check is not this, see watch-failing-baseline |
| **ADDED** paused-passing | none | cut from watch-passing: chip Paused, Off and Turn on, banner title “Paused” and line “Last check Fri 6 Nov, 10:02: passing. Resume to check again.”, next check “None while it is off”, “Turned off by you” row on top |
| **ADDED** paused-failing | none | cut from watch-failing: same banner with “Sat 7 Nov, 14:02: failing”; plain (not amber), no Needs you action |
| **ADDED** paused-could-not-run | none | cut from watch-command-error: “Sat 7 Nov, 12:02: could not run”; Needs you row “raised at 12:02” (no “updated at each later check” while off) |
| **ADDED** failing-baseline | none | cut from watch-failing: amber banner “First check failed. It is recorded as the baseline and does not raise. It raises if the check passes and then fails again.”, no Needs you action, only the “Baseline: Failing” change row |

Banner titles “Paused” and “Failing: baseline” follow the built page’s title and line structure; the ruled sentence is the line (the paused frames read together as “Paused. Last check <time>: <state>. Resume to check again.”). The built texts for both states are longer today (`watchModel.ts`); Engineering 1 adopts the ruled words. Open for the lead: `watch-paused` still draws the long banner for a paused failing watch, next to the short one in `watch-paused-failing`; I left it (the ruling names new frames and does not amend it).

## KC10

| id | before | after |
|---|---|---|
| notify-grouped | “two or more become one grouped card (… open question …; two is drawn)”; 10 s “the proposal” | “3 or more items within 10 seconds are one card; one or two each raise their own, never a group of two”; 10 s “as ruled”; the picture (5 items stays) gains one sentence: with one or two there is no group (picture changed) |
| notify-what-notifies | no grouping rule | one more rule line (3 or more within 10 s: one grouped card; one or two: their own cards), and the caption names it (picture changed, 665 to 702 px high) |

## Evidence

- Script asserts every run: occurrence counts per replacement; unlisted sections equal before and after; existing ids and order stable; group, id and title of changed sections unchanged; the set of pictures that changed is exactly the five above; 5 unique new ids; no “three lessons” rule left in `kc9-skill-*`; no em dash in the new captions; balance of every touched or added stage (never worse than before; new stages 0 unclosed). Second exec in one namespace: “already applied”; standalone run and a second `kit/crew.py` run give a byte-identical file.
- Bytes: with the 20 changed and 5 added sections and the 5 TOC links removed and the count edited back (633 to 628), the new HTML equals `origin/main` byte for byte (checked again after the rebase onto pass 150).
- Caption-only frames: stage DOM and text hashes identical old vs new in Light, Dark and Dim (15 frames; `tools/frame-pixels.mjs`). Pixel hashes of the whole stage were equal for only some of them (the identical DOM shows the rest is sub-pixel rendering noise from the caption above moving the frame); proofread instead.
- By eye, whole frame, one image at a time, Light, Dark and Dim (45 views of 15 frames, fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`, after the last edit): the 5 added frames and the 5 changed pictures (watch-needsyou, kc9 approved, kc9 dismiss-confirm, kc10 grouped, kc10 what-notifies). No defects.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy that parses `color(srgb)`, viewport height 2400), 25 frames, 2,016 text rects per theme: below 4.5 none in any theme; lowest 5.34 Light, 5.31 Dark, 5.51 Dim. Skipped: 2 dimmed on purpose (the Approve of review-stale and of the stale card), 389 under a dialog scrim.
- Overflow, clip, overlap: outside 0. Overlap and clip only in frames whose pictures did not change (watch-setup-template and dismiss-confirm: page text behind the dialog; the Skills cards: the two-line clamp of the built-in card descriptions, as in pass 142). 0 in every added or changed picture. Injected-overlap proof: 0 without, 3 with.
- No CI (off). Local checks only. Not verified: nothing run in the app; the frames are designs, and `origin/main` read through git only.
