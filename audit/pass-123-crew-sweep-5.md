# Pass 123: Crew sweep 5 (the lead's rulings on what pass 120 left open)

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_sweep_5.py`, exec'd by `kit/crew.py` after `fix_crew_sweep_4.py`; `crew.py` rebuilds the page from its sources, so a second run gives the same file (sha256 c5f73277 on two runs, after the rebase onto 6ae4c89d (the secrets pass, whose caption edits did not touch these sections); `fix_crew_sweep_5.py` alone gives the same hash). 30 field edits in 25 sections (24 stages, 6 captions). App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (origin/main f659f5b2f of the app; HEAD never moved). `risk.rs` is unchanged since the tree pass 120 read (empty diff 2ae48c360..f659f5b2f). Rule: code decides; an absolute stays only if code enforces it and a test proves it.

## (a) The whole Medium sample moves to `web/nav/redirect.ts`

`crates/orbyn-core/src/crew/autopilot/merge/risk.rs` `score()` (lines 234-339): a sensitive word in a path that is not docs or a test (`auth`, `login`, `token`, `key`, `session` ... : `SENSITIVE_WORDS`, 112-141) makes High; nothing else here fires for a 2-file, 22-line change on 14% reverts, so the result is Medium, "ordinary feature work" (334-338). `web/nav/redirect.ts` has no sensitive word: Medium (verified by compiling `risk.rs` in pass 120, file unchanged).

Rule used to pick frames: the file is moved where the frame pairs it with a Medium **risk** chip of that task (`aprk rmd`, "Medium · Full" column), plus crew-board (named by the lead). Everything else that names the same file or its area on the same screen moves with it, so a frame never shows two paths for one change.

| id | before | after |
|---|---|---|
| risk-board-card | card path `auth/redirect.ts` under a Medium chip; caption silent | `web/nav/redirect.ts`; caption adds the risk.rs reason (Medium, lines 334-338) and says the old path would have been High |
| review-queue | row meta `... crew/redirect-impl · auth/redirect.ts`, Medium chip; caption silent | `web/nav/redirect.ts`; same caption sentence |
| review-item | meta (none), "The change touches just auth/redirect.ts.", "npm test auth", "npm test auth/redirect", "outside auth/" | "...just web/nav/redirect.ts.", "npm test web/nav", "npm test web/nav/redirect", "outside web/nav/"; same caption sentence |
| review-comment | as review-item plus the brief "Keep the change inside auth/redirect.ts." | same renames; brief says `web/nav/redirect.ts` |
| review-revert, review-revert-dependents | as review-item (checks list behind the dialog) | same renames |
| review-narrow-panel, mergequeue-narrow-panel | thread diff line "Edited auth/redirect.ts +2 -1" beside the Medium chip of the same change | "Edited web/nav/redirect.ts +2 -1" |
| review-narrow-window | row meta `auth/redirect.ts` | `web/nav/redirect.ts` |
| review-demoted | row meta `web/auth/redirect.ts` (an auth path, High by the code) beside a Medium chip | `web/nav/redirect.ts`; the "web/auth is on On" marker stays only on the login row, which is in `web/auth`, so the redirect row correctly carries none |
| escape-create-check-tooling, escape-report | row meta `web/auth/redirect.ts`; dialog "Counts against claude · web/auth" | `web/nav/redirect.ts`; "Counts against claude · web/nav" |
| capacity-over, capacity-resumed | row meta `auth/redirect.ts` beside a Medium chip | `web/nav/redirect.ts` |
| crew-board | Running card path `auth/redirect.ts` (card shows the model effort "Medium", no risk chip) | `web/nav/redirect.ts` (named by the lead) |

Titles kept: "Use next in the auth redirect" (and the board's "... when it points inside the app"), thread "Fix login redirect", branches `crew/redirect-impl`, `fix/login`. They are names of the work (the login redirect), and still make sense with a path under `web/nav`. The diff body (`redirect(next)`, `isInsideApp`) is unchanged.

### Frames that still name `auth/redirect.ts`: decisions

134 sections still carry the string. None pairs it with a Medium **risk** chip of the same task except the four `approval-*` frames below, which keep it on purpose:

- approval-allowed, approval-denied-lead, approval-keys-disagree, approval-one-vendor: the string is the lead's timeline line "Read auth/redirect.ts and its 3 callers" (14:12). The Medium chips there are about the pending command (`npm install`, `db/gen-migration.js` ...), not about this file. Stays.
- Board and map cards (crew-board-expanded, crew-card*, crew-map*, crew-panel-*, crew-sidebar-row, crew-board-*, join-*, lease-*, route-*, report-*, disagree-*, tag-*, levels-*, lanes-*, contract-*, needsyou-*, the `*-narrow-panel` and `entry-*` frames, crew-start-* and crew-budget-*, capacity-paused-*): the file is the task's path or lease and the only "Medium" beside it is the model effort ("Sonnet 5.5 · Medium"), not a risk tier. No risk claim, so it stays. Moving these 100+ frames is mechanical (same two regexes) if the lead wants one path everywhere; it was not done because each changed picture needs a whole-frame check in three themes.
- flow-running drawer: a security finding "medium" on `auth/redirect.ts:42` (a finding severity, not the task tier); flow-artifact-diff: "Lease auth/redirect.ts". Stay.

Left unchanged, same defect, not in this ruling: Medium chips on `auth/login.ts` ("Add a rate limit to the login route", review-queue, review-narrow-window, capacity-over, capacity-resumed, review-demoted, escape-*), and "4 more Medium changes · auth/, web/" in capacity-over/resumed/narrow. `login` and `auth` are sensitive words, so `risk.rs` scores a path like `auth/login.ts` High. Follow-up for the lead. Also still under the moved row: the checks "Paths outside the app are never followed" and "Use next ... never" style absolutes are sample claims, not examined here.

## (b) "The ledger keeps every event"

Found: crew-ledger-masked and crew-ledger-redaction-locked (picture and, new, caption), approval-many (caption: "the ledger keeps every decision"). Code does not support the absolute: `crates/orbyn-core/src/crew/bus/ledger.rs:30` says a row that fails the secret or key check is not written; `crates/orbyn-core/src/crew/autopilot/ledger.rs:4-5` says a row that still fails is stored without its free text; the nearest test, `crates/orbyn-core/src/crew/tests/autopilot.rs::the_ledger_only_grows` (577), proves only that an unknown event kind is refused, and `...::text_that_looks_like_injected_instructions_stops_the_task_and_the_ledger_keeps_only_the_class` (520) proves the opposite of "keeps every event" for that case. No test backs the absolute, so all three soften.

| id | before | after |
|---|---|---|
| crew-ledger-masked | picture "The ledger keeps every event."; caption silent | "The ledger is meant to keep every event."; caption adds the three cites above |
| crew-ledger-redaction-locked | same | same |
| approval-many (caption only; stage byte-identical) | "...the ledger keeps every decision." | "...the ledger is meant to keep every decision (autopilot/ledger.rs:1-2 and docs/crew.md say so; ...:4-5; no test proves every decision is kept)." |

Other "ledger keeps ..." lines are specific record claims, not "every": guard-approved ("keeps the two reasons with the command and the exit status that a later row gives it"), guard-approved-person, guard-approved-person-unknown (keeps your approval with the command). Kept; the `row` tests in `autopilot_guard.rs::in_full_two_keys_that_agree_allow_it_with_both_reasons_in_the_ledger` (104) back the first. Not otherwise examined.

## (c) "1 not checked yet" chip

Same fix as fork-offline in pass 120 (`white-space:nowrap;font-size:10px;padding:0 4px;margin:2px -5px 0;max-width:none`; no other layout change) in the 7 Flow frames that had the old chip: flow-task, flow-running, flow-artifact-diff, flow-artifact-pruned, lane-add, lane-locked, fork-menu. flow-narrow-panel and flow-narrow-window carry the plain `.n` count, a different markup that does not wrap: unchanged. In flow-artifact-diff, lane-add and fork-menu a popover covers the Docs node in Light and Dim, so the picture hash equals origin/main there (the DOM changed; the chip is not visible); the other four changed in all themes.

## Checks (page rebuilt; 24 changed stages x Light, Dark, Dim)

- Diff against origin/main: 25 sections differ (24 stages, 6 captions); the other 482 sections and the head and tail are byte-identical; ids and order identical; 507 sections; titles unchanged so the TOC is identical. Caption-only: approval-many, stage asserted byte-identical (the script asserts every non-edited field equal). Script asserts counts per edit, `<div>`/`<span>` balance of every changed stage, and that no old path, old ledger claim or old chip is left in the owned sections.
- By eye: all changed pictures, whole frames, one image at a time, Light, Dark and Dim, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">` first. 20 frames x 3 themes viewed after the final edit; flow-task, flow-running, flow-artifact-pruned, lane-locked, crew-board, risk-board-card, mergequeue-narrow-panel, review-queue were viewed in the render before the last two script edits (the review-item/comment/revert test line and the escape "web/nav" area), which do not touch them (their stage HTML is identical in both renders). flow-artifact-diff (Dark) viewed; lane-add and fork-menu not viewed (chip hidden under a popover, picture unchanged in Light and Dim). One defect found and fixed before the final render: review-item and siblings still showed `npm test auth`. Defect list of the final render: none; known and unchanged, the Docs chip's "yet" sits under the popover edge in lane-locked (same overlay as before).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, patched scratch copy that parses `color(srgb ...)`, viewport height 2400): 24 frames, 1652 text rects per theme (487 skipped as under a dialog or drawer, 7 as dimmed). Below 4.5: 0 in Light, Dark, Dim (lowest Light 4.66 "Merged 15:02" in mergequeue-narrow-panel, same as origin/main; Dark 5.20; Dim 5.63).
- Overflow, clip, overlap: equal to origin/main in 17 frames; fewer in 7 (clip 5 to 2 in each chip frame, overlap 8 to 7 in flow-artifact-diff); none new, in each theme. Proof the scan sees: 0 hits without and 3 with the injected overlap span, and clip 2 without / 3 with the injected clipped child, outside 0 / 1.
- html.parser: unclosed 0 and mismatches 8, identical on origin/main and after (the `<engine>` placeholders of other frames).

## Not verified, follow-ups

1. The app was not run; strings and lines come from `git show` of f659f5b2f. "No test proves it" means I found none by search (`ledger`, `keeps every`, `never drop`); a test under another name would have been missed.
2. 134 sections still name `auth/redirect.ts` (decisions above); moving them is the lead's call. The task's `auth/*.test.ts` and `auth/session.ts` neighbours on the board are untouched.
3. `auth/login.ts` on Medium rows (review-queue and others) has the same High-by-code issue; not in the ruling.
4. The app's own sample (`web/src/features/crew/autopilot/review/sampleRisk.ts`) still names `auth/redirect.ts`: Engineering follows when it matches these frames.
5. The Secrets caption edits and the Engineer page are another agent's; not touched. CI is off; no merge.
