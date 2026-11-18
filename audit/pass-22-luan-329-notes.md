# Pass 22: Luan's #329 ported (classes-pinned-ref-blocked, Engineering #604)

Source: Luan Nguyen's design PR #329 (branch feat/pinned-ref-recovery), ported into the kit; reviewed against the app code, read only (orbyn-engineering origin/main): `crates/orbyn-core/src/crew/classes/pin.rs` (decide, missing_reason, rewritten_reason, view/confirm/reset), `classes/api.rs` (the block is one `notes` entry), `crates/orbyn-contracts/src/classes.rs` (CrewPinnedRefView), `web/.../approvals/PathClasses.tsx` (draws no `notes`, no pinned-ref call), `EngineTiers.tsx` and `RemoveLane.tsx` (remote wording), issue #604.

Script: `kit/fix_crew_pinned_ref_recovery.py`, exec'd from `kit/crew.py` after fix_crew_escapes_20.py (all exec lines kept). His markup is `kit/crew_pinned_ref_recovery_604.html` and his CSS `kit/crew_pinned_ref_recovery_604.css`, as he drew them (inline style block moved to the .css, selectors unchanged). Asserted counts in the script. Second run byte-identical; outside the one section, its TOC link, the appended CSS and the screen count (447 -> 448) the artifact is byte-identical to origin/main (fcdbd855), checked by removing those pieces.

## Review findings (code decides)
1. The panel draws none of this today: `PathClasses.tsx` renders no `notes` and there is no pinned-ref call in `web/`. Whole frame is Planned: "(Planned)" in the title, a Planned pill on the block, description says so.
2. His cards said "Allowed: No engine" on every class. The panel's rows come from the file (`view.rules`); only the built-in row says No engine, and only when the file has problems. Restored the classes-narrow engines (claude, codex, claude/codex/opencode, Any signed-in engine).
3. The service's own text for the block is the reason plus "Every engine is blocked until a person confirms or resets the remembered default branch." (`api.rs`). His block lacked the second sentence. Added under every reason. (The code joins them as `{reason}. Every engine ...` and the reasons already end in a full stop, so the app prints two: a code defect, not copied.)
4. Remote viewer line was invented. The app says "Only a person on this computer can ..." (EngineTiers.tsx, RemoveLane.tsx). Now "Only a person on this computer can confirm or forget the remembered default branch."
5. Missing ref with a local branch (view: missing=true, current ref present, so confirm is allowed) was only described in the note. Drawn as an excerpt: Confirm this commit and Forget it. No ref at all stays Forget it only (`crew_confirm_pinned_ref` refuses it).
6. The two stale/refusal strings match the code word for word: the missing reason, the rewritten reason and "the default branch is not the commit that was shown; reload and confirm the commit it has now".
7. Test a path: the route card also names "default branch changed" (classes_pin.rs); not drawn, said in the note.
8. Pending labels "Confirming..." and "Forgetting..." were dimmed (opacity .55, 2.9:1 in Light); now full strength. The inert Forget it beside Confirming... stays dimmed.
9. Phone window (<= 460 px) clipped the last card once finding 3 added a line; 970 -> 1040 px.

Not changed: labels Confirm this commit and Forget it (issue #604), full 40-character commits (the view sends whole commits), the success lines, the status-slot note.

## By-eye pass
classes-pinned-ref-blocked, Light, Dark, Dim at 1280, headless Chrome, fresh profile per theme, one image at a time, after the last edit: the panel and all nine excerpts (blocked, missing with no ref, missing with a local branch, remote, stale, pending, unavailable, reset pending, the two completions) = 3 themes x 2 views each (panel; excerpts), all seen. Plus Light at an emulated 390 px phone window (panel). No fixes needed after the last view.
- Overlap / clip / overflow scan, 128 text boxes per theme: 0 overlaps, 0 clips, no horizontal page overflow (1280 and 640 px; 390 px emulated). Proven: with an injected box over the block's text and an injected narrow clipped low-contrast text, the scan reports 3 overlaps, 1 clip and 2 low-contrast.
- Contrast from the rendered colours (text >= 4.5): 0 failures except the disabled, inert Forget it (2.86 Light, 3.80 Dark, 3.83 Dim): disabled controls are exempt. Planned pill, helper lines (t3), labels and the amber block pass in all three.
