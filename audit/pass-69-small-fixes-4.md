# Pass 69: small fixes 4 (Devices omitted, sample sentences, one Planned pill)

Built on origin/main 1f1eb3cd by `kit/fix_engineer_small_fixes_4.py` (one new script, no new ids). Idempotent: a second run prints "already applied". Outside the 8 sections bytes are identical except one TOC link text (device-launcher-disabled). Code read-only (app main, `panels/strip/launcher.tsx` for the + menu, as read in pass 68).

## Lead rulings applied
1. device-launcher-disabled: the + menu omits Devices when the service reports none. The disabled Devices row and its reason row are gone; title is now "Device: no device reported", the caption explains the omission (Review and comments, then Library). The other + menu frames (panel-launcher-menu, workflow-launcher, device-launcher) already say Devices comes "when the service offers them" and draw no disabled row: unchanged.
2. s-x-instance-editor, -error: unchanged. Both draw a provider list with Claude Code instances (Personal, Work) with Edit, so "Claude Code . Personal" is edit-an-existing-instance.
3. Usage Limits title: unchanged. 6. Crew views flyout: unchanged.
4. "Sign in with codex." becomes "Sign in with Codex." (4) and "Sign in with claude." becomes "Sign in with Claude." (1); the three quoted forms "Sign in with claude" in captions follow.
5. enginehost-picker-missing: the Planned pill on the search field is removed.

## Frames (8, ids unchanged)
device-launcher-disabled; enginehost-picker-missing (pill, sentence); enginehost-picker-narrow, enginehost-gaps-list, enginehost-gaps-list-narrow (sentence); enginehost-gaps-cards (sentence); enginehost-error-kinds, enginehost-error-phrases (quoted sample in captions).

## Checks (CI off, temporary: these are the local checks)
- Idempotent script with asserted counts; second run no-op; html.parser: 1414 of 1414 sections balanced; section count unchanged.
- By eye: all 8 frames x Light, Dark, Dim (24 images), one at a time, fresh headless Chrome per theme, after the last edit, from a copy with a utf-8 meta. None left "changed, not re-viewed".
- Scripted (tools/frame-contrast-overlap.mjs ran without a crash): contrast min 5.14 Light, 5.31 Dark, 5.51 Dim; nothing below 4.5; 0 disabled skipped (the disabled row is gone), covered text under the menu/popover skipped. Overlap flags only in device-launcher-disabled (the + menu over page text, 11); clip flag only the pickers' scrolling provider chip row. Injected overlap flagged in each theme (11 to 13).

## Open questions
- enginehost-picker-narrow still draws a Planned pill on its search field (same search, not named in the ruling).
- device-launcher-disabled: the thread behind the menu still shows an earlier iPhone run; kept as drawn.

## Not verified
- Nothing was run in the app; app commits after the pass 68 read may differ.
