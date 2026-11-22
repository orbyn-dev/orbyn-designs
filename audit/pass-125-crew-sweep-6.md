# Pass 125: Crew sweep 6 (no Medium chip on a path that `risk.rs` scores High)

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_sweep_6.py`, exec'd by `kit/crew.py` after `fix_crew_sweep_5.py`. `crew.py` rebuilds the page from its sources, so a second run gives the same file (sha256 5ca139e0 on two runs; the script alone gives the same hash). 26 field edits in 13 sections (13 stages, 13 captions). App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (origin/main f5f046fa7; HEAD never moved). Lead ruling applied: `risk.rs` scores auth/login/key/crypto/CI/migration/dependency/`.orbyn` paths High, so a Medium chip or row never sits on one.

## Checked by compiling `risk.rs`

`crates/orbyn-core/src/crew/autopilot/merge/risk.rs` `score()` compiled unchanged in a scratch crate (`is_ci` copied from `tier.rs`), engine rate 1 of 9, area rate as drawn:

| path | tier | reason |
|---|---|---|
| `web/nav/redirect.ts` (2 files, 22 lines, 2 of 14) | Medium | ordinary feature work |
| `web/server/rate-limit.ts` (+ a test file, 34 lines, 2 of 15) | Medium | ordinary feature work |
| `web/feed.ts`, `web/app/shortcuts.ts`, `web/nav/links.ts` | Medium | ordinary feature work |
| `auth/login.ts`, `web/auth/login.ts`, `auth/session.ts`, `web/app/session.ts` | High | it touches auth, keys or crypto |

## Decisions

1. **Rate-limit rows move to `web/server/rate-limit.ts`** (was `auth/login.ts`). Title "Add a rate limit to the login route" and branch `crew/login-limit` stay: they are names of the work, not paths the score reads (same rule as sweep 5). Frames: review-queue, review-narrow-window, capacity-over, capacity-resumed. Each caption gets the risk.rs reason (lines 334-338) and says the old path would have been High.
2. **"N more Medium changes · auth/, web/" becomes "web/, api/"** in capacity-over (4 more, show all 9) and capacity-resumed (2 more, show all 6). Counts unchanged. (`api/` is not drawn as a path elsewhere; any non-sensitive area scores Medium.) capacity-narrow-window ("6 more Medium changes follow") names no area: unchanged.
3. **Demoted-area frames: the area moves with the row.** A path under `web/auth` always carries an auth word, so no Medium row can be in that area. The two frames that put the area marker on the Medium row take `web/server`: risk-demoted (path, "Raises risk" chip becomes "No effect", revert rate `web/server · 2 of 15`, area-mode row, sentence) and review-demoted (row path, marker, banner "web/server moved from Full to On at 15:36"). escape-create-check-tooling and escape-report (the same row behind a dialog): path and marker. Other Autopilot-by-area frames (autonomy-*, needsyou-demoted, dash-area-history, escape-log and the rest) keep `web/auth` as the sample demoted area: they speak of High diffs, which that area does hold. **Open for the lead:** "Open the area" in review-demoted now points at a `web/server` row the autonomy frames do not draw; making all demotion frames one area is mechanical.
4. **review-overdue**: Medium row "Move session helpers to auth/session.ts" (title names the path) becomes "Move link helpers to web/nav/links.ts", branch `crew/session-move` to `crew/links-move`. Counts, window (24 h Medium), "Overdue 1" unchanged. Only this frame: the same title in flow, board and escape frames has no Medium chip beside it.
5. **escape-confirmed, escape-gap, escape-check-retry, escape-check-invalid**: the timeline line of the codex merge of 3 Nov (3be5a02) read "Medium risk" on `auth/session.ts`. Here the path is the story of the escape log (title in 8 frames, `tests/auth/session.test.ts`, area `web/auth`), so the **tier changed to "High risk"** instead of moving the path (a deviation from "move to a non-sensitive path", one the lead can overrule; moving it means renaming the escape log). Under Full a High change merges by itself, so the story holds. Captions say why.
6. **Sample alignment with the app's `sampleRisk.ts`** (merged, origin/main): `mediumReport` (title, `web/nav/redirect.ts`, 2 files +18 −4, revert rate `web/nav · 2 of 14`, area mode Planned, outcome "Merges by itself · review within 24 hours", "It reaches your Review queue after the merge, with its proof."), `raisedReport` and `popoverRows` equal what risk-reasons, risk-popover, risk-board-card and tag-same-engine-security draw. Not equal, left: (a) the app's Medium card has a Coverage row "84% of touched lines"; the frames draw none, because `risk.rs` says coverage is not measured and never a reason (and the app's `lowReport`/`highReport` rows differ slightly from risk-reasons: `docs/` vs `docs/guides`, `keys/` vs `crates/orbyn-core`, no Rolling size); (b) the app's `demotedMedium` still has `web/auth/login.ts (an auth path)`, effect "raises", tier Medium and "web/auth is on On": the same defect as here, **Engineering should follow risk-demoted**.

## Before and after per id

| id | before | after |
|---|---|---|
| review-queue | Medium row meta `... crew/login-limit · auth/login.ts` | `... · web/server/rate-limit.ts`; caption adds the reason |
| review-narrow-window | same row | same; caption adds the reason |
| capacity-over | same row; "4 more Medium changes ... · auth/, web/" | path `web/server/rate-limit.ts`; "· web/, api/"; caption adds the reason |
| capacity-resumed | same row; "2 more Medium changes ... · auth/, web/" | same two edits |
| review-overdue | Medium "Move session helpers to auth/session.ts", `crew/session-move` | "Move link helpers to web/nav/links.ts", `crew/links-move`; caption adds the reason |
| risk-demoted | Medium card, Paths `web/auth/login.ts (an auth path)` "Raises risk"; area `web/auth` x4 in the picture, x2 in the caption | Paths `web/server/rate-limit.ts` "No effect"; area `web/server`; caption adds the reason and why `web/auth` cannot hold a Medium row |
| review-demoted | row `... · web/auth/login.ts`, marker and banner `web/auth` | row `web/server/rate-limit.ts`, marker and banner `web/server`; same caption addition |
| escape-create-check-tooling | row `... · web/auth/login.ts`, marker "web/auth is on On" (behind the dialog) | `web/server/rate-limit.ts`, "web/server is on On"; caption addition |
| escape-report | same | same |
| escape-confirmed, escape-gap, escape-check-retry, escape-check-invalid | timeline "codex · Medium risk · 3be5a02" | "codex · High risk · 3be5a02"; caption adds the reason |

## Not changed, on purpose (listed)

- **Medium beside only an area name, no path string:** the "Rename the legacy returnTo helper · claude · Medium risk" escape frames (escape-detail, escape-check-proposed, -writing, -approve, -proven, -withdraw, -withdrawn; area `web/auth`, test file `tests/auth/return-to.test.ts`), and "Use next in the auth redirect · Medium risk" in escape-detail-tooling (area `web/auth`, but sweep 5 moved this task to `web/nav`, so the area line there should be `web/nav`: **open**). The same helper is a Medium row without a path in review-reverted, escape-create-check and digest-daily. A change in `web/auth` would be High; fixing it means a new row, the digest counts ("3 Medium") and the escape log. Lead's call.
- **Medium on a title that names CI** ("Fix failing CI · crew/ci-fix", background-budget-stopped): no path is drawn; "Fix failing CI" is the background template's name (19 frames). A change to CI files would be High.
- **approval-* "Medium risk"** (`npm install`, `db/gen-migration.js`): the action tier of the guard (`autopilot/tier.rs`), not `risk.rs`'s diff score; not in this ruling.
- **No Medium chip, `auth/redirect.ts` or `auth/login.ts`:** the 134 sections of sweep 5, the oracle frames (mutation survivors on `auth/login.ts`), High rows (`keys/rotate.ts, auth/login.ts`, `auth/tokens.ts`), review-promoted (`web/app/session.ts` is High; the Medium row is `web/app/shortcuts.ts`, Medium by the compile), `risk-raised`, `review-overdue-high`.

## Checks (page rebuilt; 13 changed pictures x Light, Dark, Dim)

- Diff against origin/main eef64bef: 13 sections differ (the ids above); the other 494 sections and the head and tail are byte-identical; ids and order identical; 507 sections; TOC identical (no title changed). The script asserts every edit's count, the `<div>`/`<span>` balance of each changed stage, that every field outside the edits is equal, and that no old path, area (`web/auth` in the two demoted frames) or "Medium risk · 3be5a02" is left in the owned sections.
- By eye: all 13 pictures x 3 themes = 39 images, whole frames, one image at a time, from the final page, fresh headless Chrome per theme (`tools/frame-pixels.mjs`, copy with `<meta charset="utf-8">` first). Defect list: none (the longer path `web/server/rate-limit.ts` fits on one line in review-narrow-window and review-demoted; box sizes equal origin/main in all 39). The changed row text in the four escape-detail frames and the two escape dialogs sits partly under a dialog or scrim; the rest of those pictures is unchanged.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, patched scratch copy that parses `color(srgb ...)`, viewport height 2400): 13 frames, 712 text rects per theme (258 skipped as under a dialog or scrim, 1 as disabled). Below 4.5: 0 in Light, Dark, Dim (lowest Light 5.61 "Approvals" in review-queue, Dark 6.67, Dim 7.18).
- Overlap, clip, outside: counts equal to origin/main in every frame and theme (overlap 46, clip 0, outside 0, the same dialog-over-page overlaps as before). Proof the scan sees overlap: 0 hits without and 3 with the injected overlap span in review-queue, in each theme.
- html.parser: unclosed 0 and mismatches 4, identical on origin/main and after (the `<engine>` placeholders of other frames).

## Not verified

1. The app was not run; strings and lines come from `git show` of f5f046fa7. `risk.rs` was compiled in a scratch crate, not through the app's own tests.
2. The scan's clip and outside checks have no injected proof in the tool (it injects only an overlap span); both read 0 before and after.
3. "Frames that name a sensitive path next to Medium" was found by a text scan of every section (Medium text and `rmd` chips against sensitive path words); a Medium chip drawn with no path or area text near it, or one whose path is only implied by the title, is not detected.
4. Engineering's frame copies (`sampleRisk.ts` `demotedMedium`; the escape and review copies) have to follow when they match these frames.
5. Another agent edits the Engineer page; not touched. CI is off; no merge.
