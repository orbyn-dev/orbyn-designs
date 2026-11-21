# Pass 51: menu and dialog share state, credits follow the setting, Review asked on phone-width rows

Built on origin/main a04d42bd (after #393) by `kit/fix_engineer_pr_merge_followup.py` (uses `kit/pr_merge_columns_frames.py`; do not rerun `fix_engineer_pr_merge_columns.py` after it). Idempotent. 2 new ids, 8 existing frames edited; screens 1302 to 1304.

## Lead's answers drawn
1. Merge when checks pass and Delete the branch stay in both the menu and the dialog and share one state. `pr-detail-merge-menu` now shows both as checks (drawn on, as in `pr-detail-merge-dialog-auto`); the dialog note says the same.
2. The credits switch starts from the account setting Remove agent credits on merge and decides for that merge. Until the service obeys the per-merge value it is read-only with "Follows your account setting": `pr-detail-merge-dialog-credits-readonly` (setting off) and `-readonly-on`. `pr-detail-merge-dialog` stays the editable target.
3. A review asked of you stays visible under 600 px as a small amber Review asked marker at the end of the last (checks) line: `pr-list-narrow-580` and `pr-phone-list`. At 640 px Your review is still a column ("Review requested"), so the row has no marker there; the note says so. The width table (in all five narrow frames) has the new Phone list row and a line saying where the marker sits.
4. `pr-list-narrow-580` rows are cards like `pr-phone-list` (title, number line, checks line with icon and word), not a 14 px icon. Frame height raised so all four rows show.
5, 6 as drawn.

## Checks
- Rebuild: second run no-op; only the 8 edited and 2 new sections differ from origin/main, text outside sections identical except 2 TOC links and the count; `pr-detail-merge-dialog` stage identical (its note changed). Div open and close counts equal in every touched section.
- By eye: 10 frames x Light, Dark, Dim (30 images), one at a time after the last edit. Defects found and fixed: menu checks used the boxed icon (now the plain tick); Review asked wrapped onto its own line in `pr-phone-list`; the 580 frame lost its card spacing and checks icons and clipped its fourth row; the table footnote had no side padding.
- Scripted (not a substitute): contrast from rendered pixels min 5.38 Light, 5.20 Dark, 5.63 Dim (Review asked amber included); inside both new dialogs 0 overlap, 0 clip, injected overlap flagged (1) in all three themes; 640 track widths measured 24 · 349 · 36 · 130 with no cell outside its row. The whole-frame overlap counts include page text behind the dialogs, as in #393.
- CI is off (temporary): local checks only.
