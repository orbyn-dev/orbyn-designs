# Pass 12 sweep: "Working tree" label in every Changes frame

App (read only, orbyn-engineering origin/main): the scope name appears in `ChangesHeader.tsx` DIFF_SOURCES (button text, `aria-label="Scope: Working tree"`, menu item) and the empty state "No changes in Working tree." (DiffPanel). No tooltip, header or count carries it; no "Uncommitted" anywhere in web/src.

## Changed (kit/fix_engineer_working_tree.py, artifacts/engineer-designs.html only)
- W1 scope button "Uncommitted" -> "Working tree" (+ aria-label): 104 frames, 208 occurrences (text + aria-label).
- W2 thread-details-empty: "No uncommitted changes" -> "No changes in Working tree." (1 occurrence).
- W3 descriptions: changes-default, changes-markdown-rendered, changes-staged, 4 occurrences; stale scope names now the code's five.
- Total: 104 frames (ids in audit/sweep-ids-wt.json), 213 occurrences. 107 scope buttons now read Working tree (3 already did: changes-scope-menu, changes-empty, explorer-default).
- Left alone: "uncommitted changes" in s-worktrees, s-x-worktrees-cleanup, s-x-worktrees-delete (the cleanup rule's own wording, not the scope).
- Second run changes nothing. Outside the 104 changed sections the file is byte-identical (checked section by section, 107 sections + preamble).

## Checks
- Scripted, all 104 frames x Light/Dark/Dim, before and after (headless Chromium): button overflow, button outside its row, sibling overlap, clipping by an overflow ancestor, row overflow, empty-title overflow, label contrast. New issues 0, issues before 0. The button is 3 px narrower after ("Working tree" is narrower than "Uncommitted"), so nothing can collide. Lowest label contrast 14.04:1.
- By eye: 16 frames, one theme each (Light 5, Dark 6, Dim 5): changes-default L, changes-narrow D, changes-split Dim, changes-view-menu L, hunk-revert-confirm D, comment-thread Dim, explorer-narrow L, thread-details-empty Dim, panel-tab-menu D, attention-toast L, block-menu Dim, input-completions D, english-shell L, hunk-narrow Dim, changes-staged D, details-popover Dim.
- Changed but not re-viewed by eye: the other 88 frames (scripted only). The thread-details-empty heading sits behind the Details popover in the viewed crop, so "No changes in Working tree." was verified by script and text only.
