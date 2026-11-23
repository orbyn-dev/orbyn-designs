# Pass 139: Crew KC5 Lessons, the lead's rulings (docs/crew.md row KC5, parity M25)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_139_kc5_rulings.py`, exec'd by `kit/crew.py` right after `fix_crew_g5_lessons.py`. All frames stay Planned. Sources: the lead's five rulings (message to the drawing agent, 2026-11-23); Kiro Crew docs for ideas only, nothing copied. Nothing in the app was read for this pass.

Script guarantees (asserted on every run): no new id existed; the old ids keep their order; every section not listed below is equal before and after; each listed section really changed; every changed or added stage balances its div and span tags; the refusal wording and the left-out sentence appear exactly; a second run gives the same file (checked with `cmp`).

## Rulings and where they landed

1. After routing, EvalHistory not read: banner, "How a lesson is used" box on every card, list and use-off captions. "Did it help" stays Not measured and now says an EvalHistory sample is recorded and nothing reads it yet. Router and score are named as never reading a lesson.
2. No held or redacted state anywhere. Secrets are refused when written; at crew_start only the answer-key check can fail a lesson, which is left out of that one brief (new `lessons-left-out`, sentence exact).
3. Delete: final after a 10 s Undo toast (`lessons-deleted-undo`); fingerprint remembered (captions of delete-confirm, deleted, deleted-undo). Move back to one repository, a person action (`lessons-move-back-confirm`, button on the promoted card, promote-confirm caption).
4. The switch stops delivery only, own and All repositories alike; learning continues. Switch text in list, use-off, empty, narrow, hidden, and the settings row.
5. Refusal wording exact in `lessons-edit-refused` and `lessons-add-error`. The promote-refused frame (a path, not a secret) is a different refusal and is unchanged.

Also: Add a lesson by hand (`lessons-add`, `-add-error`, `-add-saved`, markup reused from the edit frames; the one new control is the scope choice, a `segx` radiogroup as Settings uses). Hidden lessons read under "Hidden (over 50)" (`lessons-hidden`, filter and caption line in the list). Fingerprint samples checked: test name plus a repo-relative path (`web/nav/redirect.test.ts`), no absolute path anywhere (grepped). A revert Crew made itself writes no lesson until a person confirms it as an escape (`lessons-from-revert`, `-from-escape`).

## Delete: dialog or toast (justified)

The app's convention for a reversible delete is a toast with Undo and no dialog (components.html, Toasts and banners: "Note moved to Trash"). I kept the dialog and added the toast after it, because this delete is reversible for 10 seconds only and also makes Crew remember the fingerprint, so a slip is costly. If Engineering 1 prefers the toast alone, `lessons-delete-confirm` is the one frame to drop. No frame was removed in this pass.

## Before and after, per id

Changed picture (19 ids, stage differs):
- lessons-settings-row: row text now names add by hand, move back, and what the repository switch does.
- lessons-list: banner after-routing and left-out sentence; intro; switch text; filter (All lessons, Hidden (over 50) 0) and Add a lesson; hidden line under the groups. Caption rewritten.
- lessons-use-off: switch text (no lesson reaches a brief, own or All; learning continues); same additions; caption rewritten (the open questions are now answered).
- lessons-empty: Add a lesson button, "You can also add one by hand"; caption (the old "no button adds a lesson" claim removed).
- lessons-loading, lessons-error: banner and intro text only.
- lessons-card: fingerprint shows a repo-relative path; used box (after routing, Checked, Never read by, Did it help); caption states the test-name rule.
- lessons-from-escape, -from-revert, -disabled, -edit-saved, -promote-confirm, -promote-refused: used box. From-escape caption: a Crew revert writes no lesson. From-revert: "What happened" states the rule; caption rewritten.
- lessons-from-correction: Move back to one repository action; caption.
- lessons-edit-refused: banner is exactly the ruled sentence; caption (never stored, no held state).
- lessons-delete-confirm: dialog says Undo for 10 s, then gone; caption (fingerprint, why the dialog stays).
- lessons-deleted: the green "Lesson deleted" line removed (the toast says it); caption.
- lessons-list-narrow: banner, intro, switch, filter and Add a lesson; frame height 2820 to 1800 (content ends near 1750; the old height left a large empty area).

Changed caption only (stage identical): lessons-edit (Move back named beside Promote). Not touched: lessons-edit-saving, -edit-error, -edit-narrow (proofread; nothing contradicts a ruling).

Added (7): lessons-hidden (after use-off), lessons-left-out (after disabled), lessons-add, -add-error, -add-saved (after edit-saved), lessons-move-back-confirm (after promote-refused), lessons-deleted-undo (after delete-confirm). Removed: none. Screens 554 to 561; the TOC gains exactly those 7 links (checked).

Proposals for Engineering 1, not rulings: the repository a moved-back lesson returns to (drawn as the one it was learned in); the filter label says "over 50" though All repositories is capped at 20 (the rows say 20); the toast bar drawn at 7 s of 10; the Add page is its own page like Lesson.

## Evidence

- By eye: all 25 frames whose picture changed or was added, whole frame, one image at a time, Light, Dark and Dim (75 views), from a copy with `<meta charset="utf-8">`, fresh headless Chrome per theme, after the last pixel-changing edit. Exception: the Light view of the narrow list was taken at the earlier, taller frame height (same markup); the move-back frame was re-rendered and re-viewed in all three themes after a late fix (its card behind the dialog still had the old used box). Defects found and fixed: the toast left a dangling dot away from Undo; the frame heights left blank areas; the move-back card used the old text. Defects left: none seen.
- Caption-only frame (`lessons-edit`): stage asserted identical, caption proofread.
- Contrast from real rendered pixels (patched scratch copy of `tools/frame-contrast-overlap.mjs` that parses `color(srgb ...)`, viewport height 2400): 1,826 text rects per theme, below 4.5: 0 in each theme; lowest 5.61 Light, 6.47 Dark and Dim. 1 skipped as dimmed on purpose, about 204 skipped as under a dialog scrim.
- Overflow, clip, overlap: clip 0, outside 0 in each theme; overlap only in the three dialog frames (page text behind the scrim, as in the other dialog frames). Injected-overlap proof: 0 without, 2 with.
- html.parser: every changed or added stage balances its div and span tags (script assertion and a second check on the built page). The page's old unclosed `<engine>` placeholders are untouched.

## Could not verify

No app code exists for lessons, so every field and message is from the lead's rulings. The toast's real countdown motion and the Undo hit area are not drawn as motion (a separate motion artifact would). Fonts load from the network in headless Chrome. CI is off, so no remote check ran.
