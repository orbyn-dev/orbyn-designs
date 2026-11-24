# Pass 154: Keybindings, Reset to default (Planned, issue #1122)

One new script, `kit/fix_engineer_pass_154.py`. Idempotent (second run prints "already applied", sha1 equal). 6 frames added to `artifacts/engineer-designs.html` after `s-x-keys-issues`; no frame changed; every existing id is still there in the same order (asserted); TOC gets exactly the 6 links; screen count 1627 to 1633; every byte outside the new sections, their TOC links and the count is identical (asserted). App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 6ec23a831 (includes #1251).

## New frames (all Planned: Eng 1 builds them)
- `s-x-keys-reset-menu`: row More menu on a rebound rule (Command palette, default ⌘K, now ⌘⇧P, Custom): Copy id and Reset to default, default keys at the right.
- `s-x-keys-reset-menu-default`: menu on a rule already on its default (Toggle terminal ⌘J): Reset to default shown off, tip "Already the default".
- `s-x-keys-reset-done`: after Reset to default: row shows ⌘K, Custom gone, row back in its built-in place, toast "Reset to default" with Undo.
- `s-x-keys-reset-undone`: after Undo: ⌘⇧P and Custom are back, toast gone.
- `s-x-keys-reset-clash`: the reset puts Command palette on ⌘K, which Toggle sidebar (moved there earlier, applies anywhere) overlaps: reset applies, amber banner above the table, both rows' caps amber, toast and Undo still shown.
- `s-x-keys-reset-narrow`: the menu in a 640 px window, left bar folded.

## Evidence and what is app truth
- `Keybindings.tsx`: rows have a pencil and a More button; More opens a Menu with one item, Copy id. A clash is `banner-warn` text "{commands} both use {keys}{ when ...}." (unconditional rule named first) plus `kc warn` caps on every clashing row; a saved rule never blocks. A failed save sets the page's `field-error`.
- `ui/Menu.tsx`: MenuItem has `shortcut` (right-aligned), `disabled` and `title`, so the default keys and "Already the default" need no new Menu feature. `placed()` keeps a menu 8 px inside the window.
- Toast: `pushToast(text, kind, action, {durationMs})`; default `TOAST_MS = 4000`; the action button closes the toast. The only other reversible toast, a deleted lesson, uses a window the service sets (`LessonUndoToast`). A reset has no service window, so the frames say 4 s and draw no countdown.
- `keybindings.rs`: `merged()` lists the built-in rules first and the person's rules after them, so a rebound rule sits at the bottom of the table and goes back to its built-in place on reset. The frames draw that.
- Existing frames `s-x-keys-when` and `s-x-keys-issues` draw the pencil only (40 px last column); the app has pencil and More (72 px). The new frames draw both; the old ones are not changed.
- Not in the app today (so Planned): Reset to default, the Custom marker, any default key on the view. Marker wording "Custom", its place after the key caps, and the toast words are proposed copy, said in the captions.
- Sample data: Stash the draft rebound to ⌘⇧S, Command palette to ⌘⇧P, Toggle sidebar to ⌘K (clash frame only). Built-in keys are from `DEFAULTS` (Command palette `mod+k` when `!terminalFocus`, Toggle terminal `mod+j`).

## Open questions
For Eng 1 and Eng 4:
1. The page cannot tell a rebound rule from a default one: `KeybindingRule` is key, command, when, remove. Marker and menu need the service to say it (a `default_key` or `custom` on the rule, or the defaults beside the rules). Which?
2. What does reset write? `save_keybinding` only adds or replaces a rule; a `remove: true` rule turns off a default with that key and command, which is not a reset. Options: a service write that drops the person's rule (clean file, and a removal marker for sync as `save_keybinding` stages for displaced rules), or saving the default key as the person's own rule (the file keeps an entry that equals the default, and "rebound" then means "differs from the default").
3. Undo: saves the replaced rule again as a normal edit. Fine for the file; confirm it restores the same row order (it goes back to the bottom).
4. A rule with no built-in default (a hand-edited file): Reset to default would have nothing to restore. Disabled with another title ("No default"), or hidden? Not drawn.
5. Toast: 4 s is the ordinary toast. Is that enough time to notice and Undo, or should the call pass `durationMs` (for example 8 s)? The text does not name the rule (the row is in view).
6. Failed reset or failed Undo: the page's field error under the search line, as for any failed save. Not drawn.
7. Clash: the banner is the existing one and clears when the clash goes (Undo). Should the toast also say the reset made a clash? Not drawn.
8. Below about 590 px the table scrolls sideways (`kb-scroll`, tracks keep 528 px). Not drawn.

## Checks (CI off, temporary)
- Script asserts: counts and ids; existing ids unchanged and in order; new group directly after `s-x-keys-issues`; TOC links and screen count; bytes outside the new sections identical; div, span and main balance per frame; label, `(Planned)` suffix, "Planned, not built" and `Source:` per frame; second run a no-op.
- html.parser: unbalanced tags over the 6 sections 0.
- By eye, after the final edit (a stage edit to the menu width came after the first pass, so all frames were re-rendered and all 18 viewed again), fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, one whole frame per image: 6 frames x Light, Dark, Dim (18 images). Fixed on the way: Action column wrapping to two lines (grid widened), narrow frame menu below the frame bottom (frame 640 x 720), menu over the Toggle terminal key cap (menu 200 px), Custom-wrap sentence removed (it does not wrap at 150 px).
- After fetching origin/main (passes 152 and 153 landed) the artifact was rebuilt from main's HTML with the script and the 18 images re-rendered: byte-identical to the images viewed, contrast numbers unchanged.
- Contrast from real rendered pixels (scratch copy of `tools/frame-contrast-overlap.mjs` with `color(srgb)` parsed, viewport height 2400), 6 frames x 3 themes, 554 text rects per theme: minimum 5.47 Light, 6.03 Dark, 6.50 Dim; none below 4.5. Skipped as the tool does: 1 dimmed rect (the off Reset to default item, disabled controls are exempt from the contrast rule) and 7 rects under a popover. No clip, no outside-frame flag.
- Overlap: 2 frames report text rects intersecting, all one thing: the open menu sits over the Stored in line (path and Open file), as a real popover does (those rects are the covered ones above). Injected overlap flagged (1 hit without, 2 with) in each theme; clip and outside were not injection-tested.

## Not verified
The app was not run: no Reset, Custom marker or reset menu exists to look at, and the existing Keybindings page was not seen in a running app (read from code). Menu width (200 px), the menu and tooltip positions, the Custom pill size and the 640 px narrow width are matched by reading the Menu and page CSS, not measured in the app. The tip is a still of a hover or focus state. Row order after a reset is read from `merged()`, not observed. Windows and Linux key spellings (Ctrl K) are not drawn. The design set's Light, Dark and Dim were checked, not the real app's.
