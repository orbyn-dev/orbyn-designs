# Planner curvature: a softer radius scale

Status: applied in this PR for review; not approved. No app code has changed.

## Why

The owner reports that the Planner app reads slightly softer than the current Planner frames, likes that softer read, and wants the design source to follow it rather than flattening the app back to the frames.

This is a design-direction change, not a token-drift fix. In the current app tree (`fce580b`) and the current design source (`14d6986`), the shared values already agree on most surfaces: `.search` is 9 px, `.nav` 8 px, `.btn` 9 px, `.card`/`.stat`/`.lane` 12 px, `.tcard`/`.field` 10 px, `.banner` 14 px and `.authcard` 16 px on both sides. The proposal therefore changes the shape language deliberately and applies it consistently; it does not pretend the current values are wrong.

This PR applies the scale to `artifacts/planner-designs.html` and regenerates the seven `previews/planner-*.html` files from it. Every Planner stage/window carries `data-curvature="soft"` so the PR preview renderer captures the shared CSS change; no frame content was hand-edited.

## Proposed scale

Keep the existing hierarchy, but move every non-pill Planner surface one deliberate step softer. Tiny content marks (2–3 px swatches and bars), circles and pills do not change.

| Role | Current | Proposed | Examples |
| --- | ---: | ---: | --- |
| Small inner marks | 2–3 px | unchanged | colour swatch, thin bar |
| Checkbox | 5 px | 6 px | task check |
| Segmented thumb | 7 px | 8 px | selected segment inside its track |
| Compact row or icon control | 8 px | 10 px | menu row, icon button, small button, select |
| Standard control | 9 px | 10 px | search, button, ghost button, segment track |
| Field and raised item | 10 px | 12 px | field, choice row, task card |
| Main surface | 12 px | 14 px | card, stat, board lane, menu, toast, desktop sheet |
| Banner and callout | 14 px | 16 px | offline banner, assistant ask box |
| Shell and dialog | 16 px | 20 px | app stage, auth card, dialog |
| Phone sheet | 22 px | 24 px | month sheet, phone sheet top edge |

Pills (`999 px`) and circles (`50%`) stay as they are. The scale is capped: do not add another step to nested children. When a child sits inside a padded parent, use the parent radius minus the padding, so the curves stay concentric.

## Scope

Apply this to Planner only. Do not touch Engineering, Notes, Studio, Account, Components or Motion.

Representative frames to review first:

- `today`, `p-today-empty`, `p-today-loading`
- `work-board`, `task-panel`, `p-task-delete`
- `calendar-week`, `settings`
- `booking`, `share`
- `p-phone-task`, `p-phone-week`

The change reaches every Planner frame that uses the shared classes `.nav`, `.search`, `.btn`, `.ghost`, `.field`, `.card`, `.stat`, `.lane`, `.tcard`, `.menu`, `.toast`, `.banner`, `.authcard`, `.sheet` and the phone sheet classes.

## Implementation plan

1. Applied in this PR: update the radius values in `artifacts/planner-designs.html` and regenerate the seven `previews/planner-*.html` files from that artifact. The old `kit/build_planner.py` still points at a scratchpad, so it cannot reproduce the current artifact; no frame markup was hand-edited.
2. The PR preview renders the changed Planner frames in Light, Dark and Dim; the first twelve are in the comment and every frame is in the workflow download.
3. Review the three highest-risk groups first: nested cards on the Today board, dialogs and popovers over the page, and the phone sheet's top corners.
4. Keep copy, spacing, type, colour, motion and data unchanged. This is a radius-only pass.
5. After the design merges, the Planner app gets a separate PR: map the new values to `web/src/styles/tokens.css` and replace the affected `--r-*` uses. The app PR cites this design PR and the changed frame ids.

## Acceptance

- The frames read softer at a glance without changing density or hierarchy.
- No child radius exceeds its parent; nested surfaces remain concentric.
- Pills, avatars, colour dots and the spinner are unchanged.
- Light, Dark and Dim match in shape; phone and desktop both hold.
- The app and design use the same final values, with no literal radii left in either.

## Decision needed

Approve the scale above, or choose a smaller step (for example +1 px on 8–16 px surfaces) before the frames are regenerated.

## Out of scope

Booking and sharing behaviour, data density, colour, typography, motion, and any new screen. Those follow their own design and app work.
