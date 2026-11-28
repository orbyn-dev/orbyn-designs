# Pass 192: by-eye check of pass 190 (Crew)

Built by `kit/fix_crew_pass_192.py` (wired last in `kit/crew.py`, asserted replacements, ids stable, `artifacts/crew-designs.html` regenerated, never hand-edited). App read at `origin/main 86c142516` via `git show` only; tests read, not run.

## Defects and what was done

| # | frames | finding | action |
|---|---|---|---|
| 1 | kc9-skill-proposal-confirm, -confirm-refused | row read "Default selection / The skill joins it"; the app's ApproveConfirm draws "Default profile / Threads on it can use the skill" (section.test.tsx asserts it) | redrawn to the app's words. No other picture carries "Default selection" (the rest are caption history) |
| 2 | kc10-notify-approval, -task-lost | title and line are the same sentence | the app really emits both (text.ts title from the kind, body from the service's fixed reason); pictures kept, caption says so, "Tell Eng 1" |
| 3 | kc9-skill-proposal-dismiss-confirm | "Don't propose this pattern again" drawn ticked | drawn unticked, Planned pill kept |
| 4 | 7 kc9 frames with the card rows (card, card-narrow, confirm, confirm-refused, approve-moved-on, dismiss-confirm, stale) | "Would be saved in" left "in" alone on a line | non-breaking space before "in" (now wraps "Would be / saved in") |
| 5 | kc10-notify-settings-denied, -denied-narrow | switch reads On beside the blocked line | the app does the same (test "keeps the switch on"); pictures kept, caption says the switch is the app preference, not the permission |

## Whole-frame check (43 frames, Light / Dark / Dim)

Rendered with `tools/frame-pixels.mjs` and scanned with `tools/frame-contrast-overlap.mjs` (fresh headless Chrome per theme, scratch copy with `<meta charset="utf-8">`): min contrast 5.34 (Light), 5.69 (Dark), 6.18 (Dim), none under 4.5; injected-overlap proof flagged. Flagged overlaps all intended: dialogs over the Lessons list (scrim), the repository menus of the two picker frames, and the Skills cards' two-line clamp (`vclip`). Numbers in the capacity frames add up (areas, engines, low).

Looked at by eye (Read on the PNG): every one of the 43 frames in one theme (Light, Dark or Dim, spread across them), plus the changed confirm and dismiss-confirm in Light and Dark. Not viewed by eye: the other two themes of most frames (covered by the contrast and overlap scan only). No other defect found.
