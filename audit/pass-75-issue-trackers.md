# Pass 75: issue trackers other than GitHub (GitLab, Azure DevOps, Forgejo, Linear); win-folder-error

Built on origin/main 897e12e3 by `kit/fix_engineer_issue_trackers.py` (one new script). Idempotent: a second run prints "already applied". 18 frames added, 3 changed (t3gap-tracker-token-rejected and t3gap-tracker-host-unreachable relabelled Planned; win-folder-error); bytes outside those sections are identical except the 18 TOC links and the screen count, asserted by the script. Code read-only: app main 14c65a6f3: docs/issues.md, orbyn-contracts issues.rs, orbyn-core issues/{mod,host,query}.rs, web features/issues/*, product/ui/FolderBrowser.tsx.

## What the code supports
- Built (Beta): connecting all four trackers in Settings > Source control. Token dialog: address field for GitLab (pre-filled gitlab.com), Forgejo and Azure DevOps (empty, "Organisation URL"); none for Linear (fixed host). Save off until filled. Row chips: Signed in, Saved, Needs attention, Not connected. Needs attention comes only from the keychain ("No token is saved", "There is no usable keychain here"). Remove asks first.
- Not built (Planned): reading any of the four. The service answers "Reading <Tracker> issues arrives in a later update." and the UI ignores the `failed` list. List/detail frames are drawn from the contract with the GitHub UI's rows.
- Rows and detail draw Open or Closed only; "Closed as not planned" is GitHub's. No comment count column and no comment box in the code.

## Frames
Beta: issues-gitlab-connect-replace, -refused-address; issues-azure-connect-address-required, -narrow; issues-forgejo-connect-keychain-unavailable, -remove; issues-linear-connect-enter, -needs-attention.
Planned: issues-gitlab-not-readable; issues-{gitlab,azure,forgejo,linear}-list; issues-{gitlab,azure,forgejo,linear}-detail; issues-linear-list-narrow.
Changed: t3gap-tracker-token-rejected, t3gap-tracker-host-unreachable (Rejected and Can't reach chips do not exist in the code: now Planned); win-folder-error (Up on, per app PR #1175; Add this folder stays off).
Not drawn on purpose: loading, empty, error and "no match" per tracker (same code as GitHub's, only the name differs; t3gap-issues-* cover them); rate limited (the service sends `rate_limited` but the page has no screen for it: it shows Can't reach with the words under Copy details).

## Drift left as is (existing frames, not mine to redraw here)
t3gap-issues-* and t3gap-issue-detail* draw a comment count column, activity events, a comment box, a section per tracker, "Unavailable" in the tracker menu and the keychain first-time question; the code has none. Not-connected lines say "Address and API token"; the code says "Host and API token".

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside the changed frames identical to main.
- html.parser: the 21 sections balanced.
- By eye: 21 frames x Light, Dark, Dim, one at a time, fresh headless Chrome per theme, from a copy with meta charset. Dark and Dim after the final build; Light after it for the three frames edited last (forgejo list and detail, not-readable), the others seen on the previous build of identical bytes.
- Scripted (tools/frame-contrast-overlap.mjs): contrast min 5.04 Light, 4.83 Dark, 5.08 Dim, nothing below 4.5 (6 disabled skipped). Clip and outside: none. Overlap only where a dialog sits over the page (intended). Injected overlap flagged in each theme.

## Not verified
Nothing was run against the real app; the token dialogs, rows and states were read from code. Whether Eng 4's readers will report linked pull requests, not-planned reasons or state names for these four is not in the contract.
