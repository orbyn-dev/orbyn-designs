# Pass 47: Issues fields the app code types but the designs did not draw

Built on origin/main ccf00c37 by `kit/fix_engineer_t3_issues_fields.py` (idempotent: second run is a no-op; counts asserted). Frame sources: `kit/t3gap_frames_d.py` (paging, closed date, linked items), `kit/t3gap_frames_e.py` (Git menu, merge and review dialogs, Changes grouping), edits in `t3gap_frames_a.py`, `t3gap_frames_b.py`, `t3gap_lib.py`. Screens 1216 to 1243. All Beta except the marked Planned pills and the proposed success toasts.

Read first: the app's Issues contract and code (origin/main f6b5067ee) and PR #947.

## Matched to the code
- Paging: forward only (`next_cursors`, no previous page), one page-wide "Load more" row under all trackers, failure shown as a line with the button as retry; last page = no row.
- `closed_at`: row meta "closed N ago", detail row "Closed"; "Closed as not planned" is its own state.
- `linked_pull_requests`: title, number, state (Draft, Merged, Closed), repository, "Closes this issue"; no CI in the type, so none drawn. `linked_threads`: title, agent, branch, status or age.
- State: text plus a Planned pill (changing state is not in the beta); `t3gap-issue-detail-state-menu` is labelled Planned.
- Git menu per repo: Commit, Push, Create pull request; Merge pull request and Review only when the repo has a PR (absent otherwise). Merge sends auto, delete_branch and strip_credits false; review sends no line comments. Busy and error follow ActionDialog.
- Changes panel: grouped per repo, an "Other files" group; the diff selects by path only, so same-named files in two repos are told apart by the group header and a repo prefix (proposal, Beta).

## Checks
- By eye: all 37 frames x Light, Dark, Dim (111 images), one at a time, after the last edit; no defect left.
- Scripted (not a substitute), 37 frames x 3 themes: contrast from rendered pixels 0 below 4.5 (min 5.04 Light, 5.20 Dark, 5.51 Dim); 0 outside; 1 clip per theme, the intended ellipsis in `t3gap-issue-linked-phone`; overlap hits are text behind menus, dialogs and the issue picker (checked by eye); the injected overlap is flagged (0 without, 1 with).
- html.parser balance equals origin/main (0 and 0). Outside the 10 changed and 27 added sections, only the TOC, the group header and the screen count differ from main.
