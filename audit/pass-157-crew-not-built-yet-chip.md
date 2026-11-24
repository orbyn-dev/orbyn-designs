# Pass 157: the "Not built yet" chip is gone from the web, so Crew frames drop it

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_157.py`, exec'd last by `kit/crew.py` (after pass 153). It changes 53 existing sections (23 of them change the picture, the rest only the caption) and adds or removes none: 633 screens before and after, same ids, titles, groups and order, TOC links unchanged (asserted).
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 6ec23a831; HEAD never moved).

## Code evidence (what the app draws now)

- `BackgroundCreate.tsx`: `<label>Starts when</label>`, no chip. Dialog title chip is `Preview` only. Choices: CI fails, An issue gets a label, On a schedule, A dependency update opens, Watch (`STARTS`, lines 13 to 19).
- `Background.tsx`: page header draws `Preview` and `This device`; the Triggers header draws `Preview` only (line 129); the empty state is one sentence with no trigger line (line 178). `git grep "not built|built yet"` in the Background files finds nothing.
- Tests assert the removal: `pages.test.tsx` 229 to 231 ("The 'Not built yet' chip and its lines went when the watch kind landed (the Designer's ruling)"), `background.test.tsx` 490, `watch.test.tsx` 46 to 47. Removed in 7a22c452b (KC6) and #1363.
- Triggers are built: `crates/orbyn-core/src/crew/background_listeners.rs` runs the schedule timer, the CI watch, the KC6 watch timer and the issue-label listener behind Crew Preview. The `dependency_update` tick has the claim and start path but fires nothing yet, because no reader reports a dependency update (follow-up #1360). The app draws no label for that, so no frame draws one.
- No trigger is labelled "not built" anywhere in the app, so the chip is dropped everywhere. Nothing was kept.

## Chip pictures dropped (23 frames)

| id | before | after |
|---|---|---|
| background-new, background-new-label, background-new-schedule | label `Starts when` + chip `Not built yet` | `Starts when` |
| background-create-daily-max, -min, -invalid, -range-per-run, -range-empty, -range-hours, -range-name-label, -range-narrow, -refused-runs, -refused-turns, -narrow (11) | same chip | none |
| watch-setup, -template, -error, -refused, -narrow | `Starts when` + chip + `Watch is Planned` pill | `Starts when` + `Watch is Planned` pill (pill kept, see below) |
| background-list, background-templates | header chip `Triggers not built yet` | none (Preview and This device stay) |
| background-triggers | Triggers header `Preview` + `Not built yet` | `Preview` only |
| background-empty | "... waits for your review. Triggers are not built yet." | sentence ends at "your review." |

## Captions updated (no picture change)

- "Triggers are not built yet; they are Planned (4h) ..." in 10 frames (background-list, -templates, -new, -new-label, -new-schedule, -triggers, -runs, -empty, -narrow-panel, -budget-stopped) now says the page no longer says it, names the tests, and names the listeners with the dependency-update caveat.
- The source line in 20 watch-* frames ("Label read at 88ef30b57 ... draws the chip") now reads at 6ec23a831: no chip. watch-setup and watch-setup-template lose their two chip sentences.
- Not a chip, same words: "Not built yet, and what Engineering builds: the Settings link and the tab strip" in escape-possible, -empty, -low-sample, -error, -limit, -narrow-panel, -narrow-window and entry-crew-coverage-link-log (3 frames), "Not built yet: the Settings link" in escape-settings, and "Not built yet ... the Escapes row and the Reviewer backtest row" in settings-crew. These are not chips (they were in the audit list because they carry the phrase). The app has them: `CrewEntries.tsx` (Escapes row, Reviewer backtest row; b1c0b019f) and `entry.test.tsx` "the log's Settings link opens the escape settings" and "the Possible tab opens the possible list" (5200a4996). Captions now say built, with those references. Pictures unchanged.

## Labels not changed (and why)

- The watch frames still say "Planned, not built: the `watch` kind", draw the `Watch is Planned` pill and `Watches are Planned` (watch-list), and the Planned pill in the watch headers. The code now builds the watch kind (feat/web-crew-watches #1363, the service #1353), so these are probably Beta now. Relabelling needs a sentence-by-sentence check of every rule against `crew::watch` (baseline, pause, 5 minutes, 20 lines or 2 KiB, 500 characters), which this pass did not do. Left for its own pass.
- background-new and the other dialog frames still draw four Starts when choices; the app draws five (Watch). Not changed here.
- escape-settings caption still says the page has no back control "today"; not checked.

## Evidence

- Rebuild twice and the script alone: sha256 e8f535bd5535 each time (after the rebase onto pass 156, d68e479b; 0b3867f6df28 before it); second exec in the same namespace prints "already applied" and leaves SECTIONS equal. Against origin/main d68e479b: 634 chunks, exactly 53 differ, head and tail identical, same ids in the same order, same link count.
- html.parser (void and self-closing handled): 0 mismatched, 0 unclosed in the 53 changed sections (asserted in the script).
- By eye (fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`, after the final edit, each a whole frame in one image): 8 frames x Light, Dark, Dim = 24 images: background-list, background-new, background-triggers, background-empty, background-templates, watch-setup, watch-setup-narrow, background-create-daily-range-narrow. Nothing clipped, overlapping or mis-spaced; the narrow label no longer wraps around a chip. The other 15 changed pictures (10 create-daily, new-label, new-schedule, watch-setup-template, -error, -refused) were not viewed whole: their pixel difference old against new was measured in all three themes. Single-chip frames (list, empty, templates, triggers, watch-setup x5) differ in one 18 px band at the chip. The dialog frames differ only in the label row's chip rows (about 9 px of rows unmatched) and a 1 to 2 px shift of the dialog above and below it, because the label row is shorter without the chip.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy that parses `color(srgb ...)`, viewport height 2400): 804 text rects per theme, 806 skipped as covered by the dialog scrim, 7 as dimmed. Below 4.5: 0 in Light, Dark, Dim (lowest 5.61, 5.69, 6.18).
- Overflow, clip, outside: 0 in all 23 frames x 3 themes. Overlap: only the 16 dialog frames, every pair is page text behind the scrim against dialog text (same as before; the old count was equal or higher in all 6 frames where it changed). Proof the scan sees overlap: 0 without and 3 with an injected overlapping span. A clipped-child injection was not run.

## Could not verify

- Whether Eng 1 or the Designer has a later ruling than the tests on origin/main; read at 6ec23a831 only.
- The 15 pictures not viewed whole (see above).
- Whether the dependency-update trigger should carry a label in the app; the app draws none, so the frames draw none.
- CI is off; no merge.
