# Pass 73: per-repository pull request screens for multi-repository threads

Built on origin/main 9602b19e by `kit/fix_engineer_multirepo_pr.py` (one new script). Idempotent: a second run prints "already applied". 14 frames added; 5 listed edits to existing text and one shared rule; every other byte identical (asserted by the script, which also checks the TOC links and the screen count, 1449 to 1463). Code read-only: app commits af27d553f (#1095), 50930cf3f (#1096), 932ab01ab; RepoGitMenu, RepoPullDialogs, ReposChip, ActionDialog, repos.css, ChangedFiles, MergeDialog, PullChip, pullStore, api/pulls.ts, Menu.tsx, docs/multi-repo.md.

## Frames
- Beta: multirepo-pr-menu-open, -menu-merged, -menu-closed, -menu-untrusted-open, -review-planner, -merge-planner, -toast-push-failed, -toast-not-found, -toast-not-trusted, -toast-trusted, -popover-three, -popover-no-task, -popover-add-menu.
- Planned: multirepo-pr-watch-planned (a non-primary repository's pull request in the PR list with a Watch switch; the code watches the primary only).
- Already drawn and kept (ids stable): t3gap-repos-thread-git-menu, -git-menu-pr, -git-menu-untrusted, -review-*, -merge-*, -git-phone, -thread-popover, shipped-repos-remove-*, pr-detail-merge-dialog-credits-*, shipped-merge-credits-*.

## Edits to existing frames (disagree with the code)
1. Repos popover (t3gap-repos-thread-popover, shipped-repos-remove-confirm/-busy/-error-changes/-error-run, t3gap-repos-phone): the remove button is on the row's first line (app 932ab01ab); the `.sc-row` rule is now three columns with the button in column 3. Caption of the popover frame corrected.
2. t3gap-repos-merge-error: the merge and review dialogs show a 404 or 409 as an error in the dialog (they call the pull request route directly); only Commit, Push and Create pull request close and toast or open the trust prompt.
3. t3gap-repos-git-menu-untrusted: caption names which actions open the trust prompt.

## Findings
- RepoMergeDialog has no Remove agent credits switch and sends no remove_agent_credits; the live switch is only in the project MergeDialog (primary repository's page). Drawn as the code has it.
- The header PR chip, its list and Watch read the primary's links only; another repository's pull request appears only in its Git menu. No pull request page exists per repository (docs: Not done).
- No checks, title or link is shown for a repository's pull request in its menu (state word only), so no "checks" state is drawn.
- Counts column on the popover rows is not aligned between primary and other rows (per-row grid in the app).
- App contract.ts comment on ThreadGitAction still says merge/review are not offered (stale).

## Checks (CI off, temporary: local checks)
- Script: counts asserted, second run no-op, bytes outside the new frames and listed edits identical to main.
- html.parser: 14 new sections and 3 caption-edited sections balanced.
- By eye: 14 new + 6 changed (popover, 4 remove, phone) + 2 caption-edited frames x Light, Dark, Dim, one image at a time after the final edit; rebuilt on main 9602b19e: all 20 reviewed sections byte-identical to the reviewed build. None left "changed, not re-viewed".
- tools/frame-contrast-overlap.mjs on the 22 frames: contrast min 5.04 Light, 4.83 Dark, 5.08 Dim, nothing below 4.5 (18 disabled texts skipped, covered texts under scrim/popover skipped). Overlap flags are only popovers, menus and dialogs over page text (expected); clip flag only the task-path ellipsis (existing). Injected overlap flagged in each theme (5 to 7).

## Not verified
- Nothing run against a live service; states read from code and mock tests. Narrow-window layout of the Git menu has no code of its own (Menu clamps 8 px inside the window), so no narrow frame; phone sheets already exist.
- Sample texts (the push refusal sentence, the PR titles) are examples.
