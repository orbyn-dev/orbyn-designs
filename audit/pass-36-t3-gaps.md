# Pass 36: T3 gaps (group 4)

Script: `kit/fix_engineer_t3_gaps.py` with `kit/t3gap_lib.py` and `kit/t3gap_frames_a.py`, `_b.py`, `_c.py`. Idempotent: it does nothing when `t3gap-issues-list` is already in the page. Counts are asserted (frame ids unique and prefixed, screens n to n+53, one `</nav>`, both side chat notes found). A second run is a no-op (same md5). Bytes outside the new sections are identical to origin/main except the TOC run, the screen count (1008 to 1061) and two Planned sentences. `--out PATH` builds without touching the artifact. Main moved while this was drawn (c3f0da01 to ecb3f9a6); the branch was fast-forwarded and the kit rerun on the new main, never hand-merged. The 53 sections came out byte-identical to the ones viewed.

Data and code read: `audit/t3-gaps-eng1-data.md`; app code orbyn-engineering origin/main b3db5f00b (read only); T3 Code (MIT) for function only. No new component or style: only inline styles made of the page's tokens.

## Real data and Planned
Real data (code has it, label "Real data"): GET `/api/projects/{id}/pulls/{number}/linked-threads`, GET `.../breakdown` (files, added, modified, deleted, renamed, additions, deletions), GET `/api/threads/{id}/family` (one stored edge, `parent_thread_id`, with `relation` fork, side or subagent). Clone and publish already exist under `/api/source-control`, a project has a trusted flag and `is_git`.
Planned (a Planned pill, code does nothing): every Issues screen and the issue chip, more than one repository in a project and a thread across them, linked-from-issue, linked threads replacing the side chat (family-panel, empty, loading, error), the Welcome page.
The 8 existing side chat frames stay as built. Only `tc-side-chat` and `tc-side-needs-you` got one Planned sentence.

## Frames (53)
- Issues list (11): t3gap-issues-list, -list-all, -list-tracker-menu, -list-filters, -list-filtered, -empty, -no-match, -loading, -error, -not-connected, -phone.
- Issue detail (7): t3gap-issue-detail, -detail-closed, -detail-no-thread, -detail-loading, -detail-error, -start-thread, -detail-phone.
- Issue chips (6): t3gap-issue-chip-one, -multiple, -link, -link-error, -list, -phone.
- Multi-repository (12): t3gap-repos-settings, -add-menu, -row-menu, -clone, -publish, -remove, -trust, -new-thread, -thread, -thread-popover, -narrow, -phone.
- Linked PR (5, Real data): t3gap-linked-pr-detail, -none, -loading, -error, -phone.
- Family (7): t3gap-family-header, -tree, -phone are Real data; -panel, -empty, -loading, -error are Planned.
- Welcome (5): t3gap-welcome-page, -first-run, -no-engine, -trackers, -narrow.
Trackers drawn: GitHub, GitLab, Azure DevOps, Forgejo, Linear. Narrow variants: repos-narrow, welcome-narrow; phones for issues, detail, chip, repos, linked PR, family.

## Views (by eye)
All 53 frames in Light, Dark and Dim = 159 images, each opened at 900 px wide, one at a time, in a fresh headless Chrome profile per theme.
Found by eye and fixed: welcome-narrow title hidden under the title bar (all themes; the scanner did not catch it because the bar is absolutely positioned; fixed with top padding, height 900); settings sidebar said "3 repos" next to four rows (now 4); earlier: overlapping repo columns, mis-anchored menus, a switch used as a tick box, "—" placeholders, a tree glyph, truncated sidebar titles, a wrong "This thread" marker.
Views of the very last build: the welcome-narrow and the 12 repos frames were re-rendered and re-viewed after their last edit. The other frames were rendered from the same kit code (their code did not change after their view) and some were viewed on the render just before it. Final sections compared byte for byte with the rendered build after the rebase.
Changed, not re-viewed: the TOC links, the screen count, and the Planned sentence on `tc-side-chat` and `tc-side-needs-you` (text only; those two frames were not rendered again).

## Contrast and overlap (rendered pixels, 53 x 3 runs, about 3000 text nodes per theme)
Text colour against the pixel behind each text rect, 4.5 (3 for large). Hidden text under scrims and popovers is skipped (elementFromPoint). Overlap scan uses per-line rects over the whole frame; proven by an injected overlapping span (1 found with it, 0 without). Clip and overflow scan: none, except the scrolling category row in repos-narrow, as in the existing narrow settings frame.
Below 4.5, inherited from copied components and unchanged: the "⌘K" in the sidebar search (Light 4.17, 10.5 px, in every frame that has the sidebar); the thin red minus glyph in the copied Changes diff counts (Light 3.23, Dark 2.99, Dim 3.22; the digit passes), 6 frames.
One overlap flag, intended: issue-chip-link-error, where a popover covers the transcript text behind it.
Scripted: contrast, overlap, clip, html.parser balance (53 of 53 sections balanced). By eye: layout, wording, state coverage, the Real/Planned labelling.

## Open questions
1. Issue fields are unconfirmed (tracker, key, title, state, labels, assignees, author, updated, body, comments).
2. Does the Issues page merge trackers (All trackers) or show one at a time?
3. Where are tracker credentials kept, and how do Azure, Forgejo and Linear sign in?
4. Which filter fields can each tracker support?
5. Closed as not planned comes from T3 (`closeReason`); unconfirmed for Orbyn.
6. Are commits, pull requests and the Git menu per repository or per thread?
7. Should a thread be barred from untrusted repositories (assumed in the design)?
8. The publish dialog fields are a sample.
9. Does the Welcome page replace the empty home, the wizard's last step, or stand alone?
10. Is a linked thread created as a fork or with the side relation?
11. Is the side chat started on its own removed when linked threads ship?
12. Only 2 of the 8 side chat frames carry the Planned note.
