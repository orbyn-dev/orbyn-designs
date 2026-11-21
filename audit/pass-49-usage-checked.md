# Pass 49: "Checked N min ago" on the usage limit readouts (Beta)

Built on origin/main 28a82c9b (after #390) by `kit/fix_engineer_usage_checked.py` (frames in `kit/usage_checked_frames.py`). Idempotent: a second run is a no-op; 19 new ids asserted; nothing existing is edited. Screens 1274 to 1293. App issue #989 (J19, deferred from #988).

## What the code says
- `limitsStore.ts` (#988): one answer per engine instance, kept five minutes; an automatic check inside the window is answered from memory; a person's refresh goes out at once; after a failure, automatic checks wait 30 seconds; a failed automatic check keeps the last good answer, a failed manual one reports its error. `limitsAge(key)` exists and nothing shows it: the label has no frame and no text in the app.
- Wording: `agoWords` in `lib/format.ts` ("just now", "N min ago", "N hr ago", "N d ago"), the same words as the pull request toolbar's "Updated 2 min ago". So the label is "Checked just now", "Checked 5 min ago", "Checked 3 hr ago". The brief wrote "minutes"; the app writes "min".
- Usage page: Refresh limits is an icon button in the page bar, disabled with a spinning icon while it runs (`UsagePage.tsx`). The composer panel (`InlineLimits`) and the Details Limits row have no refresh control today.

## Frames (all Beta, wide unless noted)
- Usage page: `usage-checked-page-fresh`, `-minutes`, `-old`, `-refreshing`, `-failed`, `-minutes-narrow`, `-failed-narrow`
- Composer panel (/usage-limits): `usage-checked-panel-fresh`, `-minutes`, `-old`, `-refreshing`, `-failed`, `-minutes-narrow`, `-failed-narrow`
- Details popover Limits row: `usage-checked-row-fresh`, `-minutes`, `-old`, `-refreshing`, `-failed` (the popover has no narrow frame, so none is drawn)

States: fresh; 5 min; 3 hr (same ink, the age is the whole warning); refreshing ("Checking…", button disabled with a spinner, figures stay); failed (figures stay, label keeps its age, red line "Couldn't check limits. Showing the answer from 12 min ago." with Try again; on the row a red "Couldn't check limits" line and the refresh button, selected and named Try again).

## Proposed (the code does not decide)
- A Refresh control on the composer panel and on the Details row (new; the Usage one is real).
- Figures stay during a refresh and after a failure. Today `useAsync` with `fresh: true` blanks the data on a reload, so the panel and row would need the last good answer kept (the Usage page too on its forced reload). The store already keeps it.
- Wording: "Checking…", "Couldn't check limits. Showing the answer from 12 min ago."; label recompute rate.
- Failed Usage page and panel use a red line (red means failed). Old age gets no colour.

## Checks
- Rebuild: second run no-op; bytes outside the 19 sections and their 19 TOC links identical to origin/main except the screen count; html.parser unclosed and mismatched tag counts equal origin/main (146 and 122 on both, the parser does not model svg or void tags).
- By eye: 19 frames x Light, Dark, Dim (57 images), one at a time, after the final edit. Defects found and fixed: the composer panel header was hidden by the render harness because it was a `header` element (now a div); the refreshing spinner was too faint at 55% opacity (now full ink on a 13 px ring); two descriptions claimed the failure line wraps at 640 px (it fits on one line).
- Scripted (not a substitute): contrast from rendered pixels on the new text (label, buttons, lines, figures): min 5.49 Light, 5.25 Dark, 5.69 Dim, none below 4.5. 0 clip, 0 overflow in all 57. Overlap: 0 hits on the page and panel frames; the five row frames show the same hits as the untouched `thread-details-limit-near` (text of the side panel behind the popover), none on the new row. Injected overlap flagged on a real label (`Checked just now` x injected text, 0 without); on the Limits row the injected frame counts 9 hits against 7.
- Not from this pass: the sidebar's `⌘K` hint reads 4.17 in Light on every frame (shared sidebar, 10.5 px); the base frame's `·` separator reads 4.23.
