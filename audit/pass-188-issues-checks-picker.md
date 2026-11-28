# Pass 188: linked pull request checks (#1650) and the create dialog's template picker (#1548)

Page `artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_188.py` (idempotent: a second run prints "already applied"). 5 new frames, no existing frame edited, no id renamed. The brief said pass 186; 186 and 187 were taken (#551, #552), so this is 188.

Read against the app at `origin/main e64426a59` (29 Nov 2026): `web/src/features/issues/` (IssueDetail.tsx PullRow, model.ts linkedChecksWord, issues.css, IssueCreate.tsx, tests IssueDetail.test.tsx, model.test.ts, IssueCreate.test.tsx), `docs/issues.md`, `crates/orbyn-core/src/issues` templates and their tests.

## Where the brief and the app disagree (decided from the code)

- The web create dialog and its Template field are built (`IssueCreate.tsx`, since 26 Nov): a Template field is drawn when the service answers at least one template, Blank first, then names; a template fills an empty Description only; no description lines, no question. So the template frames are not "the web does not draw it yet". Only what the web lacks is Planned: description lines under each name, the Replace / Keep my text question, the unreadable-templates line, the small-window layout. "No templates" is built, so that frame is Beta.
- GitHub markdown templates are read since #1548's first slice (`github.rs`, `github_write_tests.rs`); not only GitLab and Linear. Forgejo and Azure DevOps answer none.
- The built word for no template is "Blank" (button "Template: Blank"), not "No template"; kept.
- #551's `issue-write-new`, `-new-template` and `-new-refused` captions still say the web create is not built, and `issue-write-new` says GitHub has no Template row; both predate the web create. Not edited here.
- `t3gap-issue-linked-items` and `-many` say "There is no CI or checks status, because the contract carries none"; false since #1628/#1650. Not edited here.
- The app writes the failing count as `+N` (`Failing · e2e (macOS) +2`), not "+N more".

## New frames

| id | chip | what it draws |
|---|---|---|
| issue-linked-pr-checks | Beta | the Linked pull requests card, seven rows: Passing, Passing · 1 skipped, Failing · name +2, Running · 2 of 3, No checks, No checks ran, and unknown (nothing drawn); checks at the end of the second line; sr-only "Checks" prefix; tones red / blue / quiet |
| issue-create-template-picker | Planned | four states of the dialog (Linear): closed on Blank; menu open with a one-line description per template; template chosen and Description filled; typed text, so Replace / Keep my text before anything is replaced |
| issue-create-template-none | Beta | Forgejo create dialog, no Template field and no message |
| issue-create-template-error | Planned | GitHub dialog, one muted line "Templates could not be read. Write the issue yourself." in the field's place; form unaffected |
| issue-create-template-narrow | Planned | 390 px: template chosen, and the menu open |

Beta only where code and a named test exist: checks (IssueDetail.test.tsx "draws each linked pull request's checks in the Pull requests list's words, coloured by state", "says nothing about checks when the tracker reported none: absent is unknown, never no checks", "draws a failing check's name as capped text, never markup"; model.test.ts "a linked pull request's checks"); none (IssueCreate.test.tsx "draws the Template row only where the service offers templates, ...").

## Checks (local; CI off)

- Kit asserts: counts, finished page balanced (`html.parser`), changed sections equal the edited set (none), no duplicate id, unchanged sections byte-identical, bytes outside sections and TOC identical. A second run prints "already applied"; the written file equals the `--out` build; 5 TOC links resolve to 5 sections.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 5 frames, 223 text rects per theme): min 5.34 Light, 5.20 Dark, 5.63 Dim; the injected-overlap proof is flagged. Text under the scrim is skipped by the tool (488 rects).
- Whole-frame render in fresh headless Chrome (`tools/frame-pixels.mjs`), by eye: all five in Light; Dark: checks, picker, narrow, none; Dim: checks, picker, error. Not looked at by eye: Dark error, Dim none, Dim narrow (rendered, contrast-scanned).
- Not done: no separate clip/overflow report was read beyond the tool's summary line; no real tracker or service contacted; DeepSeek not used (the worker harness forbids starting CLI inference processes).

## Tell Eng 1

1. Menu rows for the Template field: a second line from `IssueTemplate.description` (GitHub `about`, Linear `description`; GitLab has none, so name only).
2. When the Description has text and another template is chosen: ask (Replace / Keep my text) instead of silently keeping; today `pickTemplate` fills only when the body is empty or equals the previous template's body.
3. A failed templates read (`templates.status === "error"`) draws "Templates could not be read. Write the issue yourself." in the field's place; today it draws nothing.
4. Small window layout as in the narrow frame (the menu as wide as the field, ellipsis, no wrapping over the next row).
