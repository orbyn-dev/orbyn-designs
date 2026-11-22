# Pass 58: frames for what shipped (Code Mode link, repo PR actions, live credits switch, library run confirm)

Built on origin/main 361f2f37 by `kit/fix_engineer_shipped_coverage.py` (one new script, no other kit file). Idempotent: a second run prints "already applied", bytes identical. 17 new ids, 26 changed in place, screens 1343 -> 1360. Read against app origin/main (#1066, #1071, #1075, #1095, #1096). Code decides; the frames are Beta where the app builds them.

## What the code says
- Code Mode approval: the approval card carries a "via" line and an "Open the run" action (#1071, #1075). If the run is gone, the action is absent and a note says so.
- Repos: each repository has its own PR menu (Commit, Push, Pull request, Review, Merge); the merge and review dialogs name the repository and act on that one only (#1095). "Remove from thread" per repository opens a confirm; the service refuses while a run is active or the worktree holds changes or ignored files (#1096).
- Credits: the merge dialog switch is live. It starts from the account setting, the person's choice wins, and "Follows your account setting." shows until the switch is touched (#1096).
- Library run confirm (#1066): the service asks for confirmation; the sheet lists the reasons and the env SET names, never values. An unreadable confirm (one the app cannot show) starts nothing and says so.

## Frames
- Changed in place: `codemode-approval`, `-script`, `-several`, `-expired`, `-narrow`, `-script-narrow`, `codemode-paused`, `-narrow` (Open the run row, Beta); `t3gap-repos-thread-popover`, `-thread-git-menu`, `-git-menu-pr`, `-merge-dialog`, `-merge-busy`, `-merge-error`, `-merge-done`, `-review-dialog`, `-review-busy`, `-review-error`, `-review-done`, `-git-phone`, `t3gap-repos-phone`; `pr-detail-merge-dialog`, `-auto`, `-rebase`, `-busy`, `-error`, `pr-list-merge-dialog`, `pr-detail-merge-dialog-credits-readonly`, `-readonly-on` (ids kept; the switch is live now).
- New: `codemode-open-run-landed`, `-missing`, `-missing-narrow`; `shipped-repos-remove-confirm`, `-busy`, `-error-changes`, `-error-run`, `-phone`; `shipped-merge-credits-chosen-on`, `-chosen-off`, `-unknown`; `shipped-workflow-run-confirm-source`, `-env`, `-env-many`, `-cancel`, `-unreadable`, `-phone`.
- Not drawn: a "missing key" state (the confirm answer does not report missing keys); key names (the web shows env set names only).

## Checks (CI off, temporary: these are the local checks)
- Rebuild on moved main (#399 landed during the pass): rebuilt from origin/main, the 43 sections are byte-identical to the pre-rebase build, so the by-eye pass stands. Bytes outside the 43 sections differ only by the CSS block, the screen count and the TOC.
- html.parser: unclosed 146 and mismatched 122, equal to origin/main; every one of the 43 sections balanced. All 43 ids are in the TOC.
- By eye: 43 frames x Light, Dark, Dim (129 images), one at a time after the final edit.
- Scripted (not a substitute): contrast from rendered pixels over 1995 text rects, min 4.83; remaining overlap flags are modal-over-content (existing pattern) and intended clips (script excerpt, path ellipsis).

## Open questions
- Run confirm: draw env set names (code) or change the app to list key names?
- The x in the Repos popover row sits alone on a third line (grid placement in the app): redesign?
- `workflow-run` frames show "Run in" and "Watch" fields the code does not have.
- ~29 other Code Mode frames are still Planned though Code Mode is built.
- `t3gap-repos-merge-done` and `-review-done` keep a proposed notice the app does not show.
- The artifact has no `<meta charset>`; render encoding is browser-dependent.
