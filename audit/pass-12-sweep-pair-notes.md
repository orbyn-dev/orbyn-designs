# Pass 12 sweep: pair head shows the thread branch

App (read only, origin/main): web/src/features/panels/diff/ChangesHeader.tsx (`Pair`: base, arrow, head, chevron; aria-label "Compare <base> to <head>") and DiffPanel.tsx
(`head` = the branch the thread's worktree is on; Turn and Commit scopes draw their own pair, "turn 1 -> turn 2" and "<sha>^ -> <sha>", already right in the frames).
`.pair .mono` is overflow hidden with an ellipsis in the app and in the frames.

Found by grep: `origin/main` in 111 sections, 223 text occurrences.
- artifacts/engineer-designs.html: 109 frames, 219 occurrences (109 aria-labels, 109 pair heads, 1 prose line in changes-default). The 110th pair frame, changes-compare-menu, was fixed in PR #314.
- artifacts/components.html: 1 frame (changes-diff), 2 occurrences.
- artifacts/crew-motion.html: 1 frame (changes-scope), 2 occurrences (two demo pairs, full and reduced motion).
Head: fix/login in every frame; attention-toast alone uses feat/icons, because its open thread is "Project icon picker" (the toast is about the other thread).
Nothing differs from a plain swap: no frame draws the Turn or Commit scope with origin/main, so no pair needed a different shape.

Method: kit/fix_engineer_pair_head.py (asserted counts, exact strings; second run changes nothing). Everything outside the 111 changed sections is byte-identical;
inside them, reversing the substitution restores the original text exactly.
Checks: scripted scan of all 109 engineer pairs x Light/Dark/Dim (clip, overflow outside the window, overlap with siblings, wrap, contrast of the pair text, min 10.00:1): no finding.
The new text is shorter than origin/main (9 against 11 characters), so no frame gets tighter.
By eye (15 frames, headless Chrome, 1280 px): changes-default L, changes-wide D, changes-narrow Dim, hunk-narrow L, changes-scope-menu D, hunk-revert-confirm Dim, explorer-default Dim,
attention-toast L+Dim, changes-conflict D, block-ask-crew L, preview-more-moved D, changes-split D, explorer-narrow L, changes-view-menu Dim.

Rebase onto main b987750 (#316, Working tree sweep): rebuilt from the script, no hand merge. Same counts (109 / 219, 1 / 2, 1 / 2); second run a no-op; byte-identical outside the changed
sections against the new base; scan repeated with no finding. Re-viewed after the rebase, Light, Dark and Dim: changes-default, changes-wide, changes-narrow, changes-scope-menu
(scope button reads Working tree, or Branch in changes-wide, with the pair beside it; no collision). crew-motion stays in the PR.
