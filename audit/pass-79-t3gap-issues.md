# Pass 79: Issues frames against the app code (t3gap-issues-*, t3gap-issue-*, issues-*)

Built on origin/main 23f68da7 by `kit/fix_engineer_t3gap_issues.py` (one new script). Idempotent: a second run prints "already applied". 10 frames added, 55 changed; bytes outside the changed sections are identical except the TOC links and the screen count, asserted by the script. Code read-only: app main f8ca450e4 (web features/issues, docs/issues.md, orbyn-contracts issues.rs, orbyn-core issues/*).

Rule (lead ruling): nothing deleted that the code lacks. What the code does not do carries a Planned pill and the target stays visible; frames for what the code really draws are Beta.

## What the code draws
- One flat list: Title and tracker, Labels, State, Assignees, Updated. Tracker in the row's second line. No section per tracker, no comment-count column. State is Open, Closed or Closed as not planned (GitHub); the tracker's own state name is only in the (Planned) state menu. Sort is Planned. One Load more row after the whole list. A whole-read failure says "Can't reach the tracker / <name>".
- `IssueList.failed` is sent by the service (GitHub: "GitHub did not answer.", "GitHub asked us to slow down. Try again in a minute.") and ignored by the page.
- The detail page: description (pencil Planned), Linked pull requests card on every issue ("No pull request is linked to this issue." when empty), comments as plain entries, Facts (State with a Planned note, Assignees and Labels editors Planned), Linked threads. No activity events, no comment box, no comment count.
- Connect dialog: host (not Linear) and token. No scope or team key field. Scope from the project's git remote is built for GitHub only.

## Frames
New, Beta: issues-list-built, issues-list-built-more, issues-detail-built.
New, Planned: issues-linear-connect-team-key, issues-list-failed-{github,gitlab,azure,forgejo,linear}, issues-list-add-project.
Relabelled Planned (per-tracker sections, comment column): t3gap-issues-list, -list-all, -paging-more, -paging-loading, -paging-last, -paging-error, -list-tracker-menu, -list-filters, -list-filtered, -empty, -no-match; t3gap-issue-closed-date. Section header and comment-count header carry Planned pills.
Activity heading and comment box carry Planned pills (frames stay Beta): t3gap-issue-detail, -detail-closed, -detail-no-thread, -detail-state-menu, -start-thread, t3gap-issue-chip-link, -chip-link-error, t3gap-issue-closed-date-detail, -closed-date-not-planned.
Caption only (comment count in small rows): t3gap-issues-paging-phone, -phone, t3gap-issue-closed-date-phone, t3gap-issue-chip-one, -chip-multiple, -chip-phone, t3gap-thread-link-issue-picker, -narrow.
Rebuilt in place, ids unchanged: issues-{gitlab,azure,forgejo,linear}-{list,detail}, issues-linear-list-narrow, issues-gitlab-not-readable (state names for Azure DevOps and Linear, scope words, Linked pull requests card only where the tracker reports one).
Edited: issues-linear-connect-enter (Team key field, Planned pill); six other connect frames and issues-linear-connect-needs-attention (caption on scope); t3gap-issues-error (app's own words "Can't reach the tracker"); six frames "Address and API token" now "Host and API token" (the code's words).

## Questions for the app side
- Linked pull requests: the code draws the card on every page, with an empty sentence; the ruling says only when present. Planned frames follow the ruling; the Beta frame follows the code.
- "Publish dialog" in the brief: no issue frame has one; the repository publish frames (t3gap-repos-publish*) are not issues and were left alone.
- Welcome-page frames still say "Address and API token" (not touched: not issue frames).
- Non-GitHub failed-row messages are samples of the service's shape.
- t3gap-issues-list-tracker-menu still draws "Unavailable" in the tracker menu (code says "Not connected"); only labelled.

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside the changed sections, TOC links and screen count identical to main (23f68da7).
- html.parser: every section balanced (void tags aware).
- Scripted (tools/frame-contrast-overlap.mjs, 46 frames, final build): contrast min 5.04 Light, 5.78 Dark, 5.78 Dim; no clip or outside; overlap only where a dialog or menu sits over the page (intended). Injected overlap flagged in each theme. A first build clipped the long title of #409 in six list frames (comment header column); fixed by column widths and a shorter sample title in those frames.
- By eye (fresh headless Chrome per theme, from a copy with meta charset, final markup, after the last edit, one image at a time): all 49 frames whose picture changed (10 new + 39 changed) viewed in Light (49), Dark (49) and Dim (49) = 147 views. Defects found in the earlier pass (title clip beside the comment-count Planned pill, GitLab line drift) were fixed and the affected frames re-viewed in all three themes. Zero "changed, not re-viewed" among them.
- Caption-only, proofread as text with stage HTML asserted identical to main (16 frames): t3gap-issues-paging-phone, t3gap-issues-phone, t3gap-issue-closed-date-phone, t3gap-issue-chip-one, t3gap-issue-chip-multiple, t3gap-issue-chip-phone, t3gap-thread-link-issue-picker, t3gap-thread-link-issue-narrow, issues-gitlab-connect-replace, issues-gitlab-connect-refused-address, issues-azure-connect-address-required, issues-azure-connect-narrow, issues-forgejo-connect-keychain-unavailable, issues-forgejo-connect-remove, issues-linear-connect-needs-attention, issues-gitlab-not-readable.
