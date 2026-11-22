# By-eye pass, Crew batch 3 of 52 frames (the last)

Page: `artifacts/crew-designs.html`, viewed on origin/main c3167a4f and rebuilt with `kit/fix_crew_byeye_batch3.py` (14 edits in 14 fields of 9 sections, exec'd by `kit/crew.py` after `fix_crew_sweep_3.py`; `crew.py` rebuilds the page from its sources, so a second run gives the same file; 507 sections and every id, title, group and TOC entry unchanged; bytes outside the 9 changed sections identical; stage HTML of the 3 caption-only sections unchanged, checked by DOM, text and box hashes).

Method: each stage rendered in fresh headless Chrome in Light, Dark and Dim (from a copy with a utf-8 meta), every image viewed one at a time (156 images, plus the second stage of background-empty), the whole frame judged, not only the regions the sweep (#474) changed. Suspicious strings checked against origin/main of the app (read only, no checkout) and docs/crew/. After the edits all 18 changed pictures (6 frames, 3 themes) were viewed again.

Verdict is the same in Light, Dark and Dim for every frame (no theme-only defect found); the Dark and Dim columns repeat it.

## The 52 frames (page order)

| # | id | Light | Dark | Dim |
|---|---|---|---|---|
| 81 | fork-compare | ok | same | same |
| 82 | fork-rate | ok | same | same |
| 83 | fork-running | ok | same | same |
| 84 | fork-picked | ok | same | same |
| 85 | fork-inconclusive | ok | same | same |
| 86 | fork-offline | ok (the "1 not checked yet" chip wraps to two lines, cosmetic, left) | same | same |
| 87 | autopilot-hard-denied | ok | same | same |
| 88 | risk-reasons | fixed (picture + caption): "test paths raise it" was wrong, the code makes CI, migration, dependency, .orbyn/ and auth, key, crypto paths High and only small docs or tests Low; sample note added | same | same |
| 89 | risk-popover | fixed (picture + caption): the popover sat on the task title and the Medium chip, now opens below the chip; paths rule corrected; sample note added | same | same |
| 90 | risk-high-on | ok | same | same |
| 91 | risk-raised | ok | same | same |
| 92 | review-reverted | ok | same | same |
| 93 | trust-scores | ok | same | same |
| 94 | background-list | ok | same | same |
| 95 | background-templates | ok | same | same |
| 96 | background-new | ok | same | same |
| 97 | background-new-label | ok | same | same |
| 98 | background-new-schedule | ok | same | same |
| 99 | background-triggers | ok | same | same |
| 100 | background-runs | ok | same | same |
| 101 | background-empty | ok | same | same |
| 102 | background-narrow-panel | ok | same | same |
| 103 | background-budget-stopped | fixed (picture): the body is the Review queue but the Background tab was on; the Review tab (Planned) is on, as in review-reverted | same | same |
| 104 | tag-suggest-role | ok | same | same |
| 105 | tag-flow | ok (the @claude security chip overhangs its lane label, cosmetic, left) | same | same |
| 106 | tag-board | ok | same | same |
| 107 | tag-same-engine | ok | same | same |
| 108 | tag-same-engine-security | fixed (caption): sample note (the auth path is High in the code) | same | same |
| 109 | crew-ledger-masked | fixed (picture + caption): the app has no Reveal anywhere, so the footer and caption no longer offer it | same | same |
| 110 | crew-start-prefilled | ok | same | same |
| 111 | crew-start-profile-invalid | ok | same | same |
| 112 | crew-budget-from-settings | ok | same | same |
| 113 | crew-budget-none-dialog | ok | same | same |
| 114 | crew-start-independent | ok | same | same |
| 115 | crew-start-redaction-off | ok | same | same |
| 116 | crew-budget-set-table | ok | same | same |
| 117 | guard-held | ok | same | same |
| 118 | guard-held-second-key | ok | same | same |
| 119 | guard-denied-no-second | ok | same | same |
| 120 | guard-in-flow | ok | same | same |
| 121 | guard-needsyou | ok | same | same |
| 122 | guard-settings | ok | same | same |
| 123 | autonomy-promoted | ok | same | same |
| 124 | review-promoted | ok | same | same |
| 125 | needsyou-demoted | fixed (picture + caption): the app ranks the autonomy row last, it is built (no Planned pill); picture put it first with a Planned pill | same | same |
| 126 | dash-area-history | ok | same | same |
| 127 | escape-log | fixed (caption): Settings link and tab strip are built (LogHead.tsx), caption said not built | same | same |
| 128 | oracle-settings | fixed (picture + caption): page is Planned (no code reads or writes the independent oracle), chip said Preview | same | same |
| 129 | oracle-report | fixed (caption): the oracle card is Planned | same | same |
| 130 | backtest-settings-unset | ok | same | same |
| 131 | backtest-running | ok | same | same |
| 132 | backtest-lane-picker | ok | same | same |

## Changes (14 fields, 9 sections)

1. crew-ledger-masked, stage footer and caption: the app has no Reveal control (no match in web/src, crates or docs/crew), so "Reveal exists ... in the terminal block, and it stays local" is gone from both; the footer says the value is masked before the entry is written, so there is nothing to reveal.
2. risk-reasons, stage "How the tier is decided" and caption; risk-popover, caption: "CI, test and sensitive paths raise it" replaced by what crates/orbyn-core/src/crew/autopilot/merge/risk.rs does: a CI, migration, dependency, .orbyn/ or auth, key and crypto path makes a task High on its own, and only docs or tests, when small (5 files, 100 lines), make it Low. A test path does not raise the tier.
3. risk-reasons, risk-popover, tag-same-engine-security, caption: one sample note, because the Medium task is drawn on auth/redirect.ts and risk.rs scores an auth path High at once ("it touches auth, keys or crypto"). The picture is left; whether to redraw it is open (see below).
4. risk-popover, stage: the popover moved from top 128 px to 172 px; the Medium chip that opens it ends at 164 px, so the title and chip are no longer covered.
5. background-budget-stopped, stage: the body is the Review queue, so the Review tab (with its Planned pill, as in review-reverted and review-promoted) is on instead of Background.
6. needsyou-demoted, stage and caption: the autonomy row moves to last and the ranks are renumbered, because assemble.test.ts ranks it below every item that waits on the person, whatever its age; its Planned pill is dropped because the row is built (autonomyItems, Review, Override and Dismiss in NeedsYouInbox.tsx). The caption says so.
7. oracle-settings, stage and caption; oracle-report, caption: the independent oracle is Planned (CrewEntries.tsx draws its button disabled, entry.test.tsx), so the title chip says Planned, not Preview, and both captions say so.
8. escape-log, caption: "Not built yet: the Settings link and the tab strip" is wrong, LogHead.tsx draws both (head.test.tsx, entry.test.tsx); the caption says built.

## Checked against the app and left alone

- "Units are never added together" (crew-start-prefilled, crew-budget-from-settings, crew-start-redaction-off, crew-budget-set-table, escape-log, backtest frames): kept; the code and tests enforce it (core/crew/tests/dashboard.rs:634, backtest/replay.rs, contracts/crew_escapes.rs).
- Backtest constants in the backtest captions: 180 days history, 30 days outcome, recall from 5 confirmed escapes, precision from 10 findings match history.rs and score.rs.
- Needs-you autonomy wording in needsyou-demoted matches assemble.test.ts word for word.
- Same-engine Security review raises a task to High (tag-same-engine, tag-same-engine-security): cited code and tests exist (review/controls.rs, tests/review_controls.rs).

## Seen, not fixed (cosmetic, no meaning lost)

- fork-offline: the "1 not checked yet" chip wraps to two lines.
- tag-flow, tag-same-engine-security: the @claude security chip overhangs its lane label by a few px.

## Scans

- Contrast from rendered pixels (patched copy of tools/frame-contrast-overlap.mjs, viewport height 2400), 52 frames, 3405 text rects per theme: minimum 4.18 (Light), 5.69 (Dark), 6.18 (Dim). The one value under 4.5 is the 11 px green "Done" and "Passed" pills in risk-popover, Light: the scan reads colour 4,120,87 on 213,228,223; in rendered pixels the ink is 3,108,78 on 208,222,218 to 210,224,220, 4.65 to 4.74, so it passes. The same pill was 4.18 before the batch.
- Overflow, clip, outside: none in 51 frames. backtest-settings-unset reports vclip:emain:15 and two off-screen items (l:-900, cwsheet:-140); the same three appear before and after the batch, the frame is unchanged and the off-screen items are the hidden sheet by design.
- Overlap: the scan lists text under dialogs, sheets and popovers over a base page (crew-start-*, crew-budget-*, guard-held*, background-new*, backtest-lane-picker, fork-offline, tag-same-engine*); all are the intended layering and each was seen in the pictures. risk-popover had a real overlap (the popover on the title and chip); it is gone. Injected-overlap proof: a text span injected over real content in fork-compare was flagged (0 without, 3 with) in all three themes.

## Open for the lead

The Medium task on an auth path (risk-reasons, risk-popover, tag-same-engine-security). risk.rs makes any auth, key or crypto path High, so the sample cannot be Medium in the app. Options: keep the sample with the note added here, or redraw it on a path that is not sensitive (for example web/redirect.ts, which also keeps the "same-engine Security review lifts it to High" story true). Not decided here.

## Could not be verified

- Whether the sample revert rates (web/auth 2 of 14 and others) are consistent with the 20 % rule across every frame beyond the three above: they are sample data and were read, not recomputed.
- Live behaviour of the app: only source, tests and docs on origin/main were read; nothing was run.
- The cited test files were read, not executed.

## Unviewed Crew picture frames

None. crew-decisions is text only and has no picture.
