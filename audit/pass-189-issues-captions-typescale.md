# Pass 189: stale issue captions re-judged, and the type-scale frame (#1115)

Built by `kit/fix_engineer_pass_189.py` (idempotent: a second run prints "already applied"). Edits `artifacts/engineer-designs.html` (8 sections, no id, order or TOC change) and `artifacts/components.html` (1 new section `type-scale-pages` and its TOC link). Read against the app at `origin/main ac3bb2eaf` (29 Nov 2026), via `git show`, no checkout.

## A. Captions (engineer-designs)

| id | was | now | why (file, test) |
|---|---|---|---|
| issue-write-new | Planned, "web create is not built" | Beta | `IssueCreate.tsx`; `IssueCreate.test.tsx` "opens one dialog from the page bar ... no Template row on GitHub", "files one issue with one create ...", "one click is one create ..." |
| issue-write-new-template | Planned, "picker is not built", "GitHub answers []" | Beta | same file; "draws the Template row only where the service offers templates ..." and "a template fills only a missing description ..."; GitHub markdown templates are read since #1548 |
| issue-write-new-refused | Planned, "web create is not built" | Beta | "a create whose outcome is unknown offers Check the list ..." and "a refused create keeps the draft ..." |
| t3gap-issue-linked-items | Planned, "contract carries no checks" | Planned, sentence replaced | cards are built (`IssueDetail.test.tsx` "lists the linked pull requests the tracker reports ...", "lists the linked threads ..."); checks since #1628/#1650 are drawn in issue-linked-pr-checks (Beta) |
| t3gap-issue-linked-many, -phone | Planned, "Beta detail frames draw none" | Planned, sentence replaced | same |
| t3gap-issue-linked-error | "(linked pull requests are Planned ...)" | parenthetical fixed | test "says the thread links could not be read ... keeps the facts and the pull requests" |
| issues-detail-built | "linked pull requests are Planned for the beta" | sentence fixed | points to issue-linked-pr-checks |

Why the linked frames stay Planned: the picture differs from the built page in three places (the number sits at the right of the title where the app draws it first in the second line; the thread card is titled "Linked from 2 threads" where the app says "Linked threads"; no Start a thread button in that card). Not redrawn: they are design frames, and issue-linked-pr-checks and issues-detail-built are the Beta pictures. A later pass can redraw them and flip the chip.

Redrawn: issue-write-new-refused only. The app turns Tracker, Title, Description and both pickers off once an outcome is unknown (`disabled={busy || unknown !== null}`); the picture drew them on. They are now dimmed (opacity .55, `aria-disabled` on the two pickers), which is what let the chip move to Beta.

Not redrawn: the Template row words. The pictures never drew "Blank" or "No template" (the closed button shows the chosen name, "Bug report"; the hint "Fills the description if it is empty." matches the app). The captions say the app's word is Blank.

TOC: Beta frames carry no suffix on this page and the three TOC links already had none; the Planned linked frames keep "(Planned)". No TOC text changed.

## B. type-scale-pages (components), Planned

State of the app found: the page title is already one rule (`--text-page`, 22 px / 500 / -0.015em; pages.css `.settings-title`, `.settings-main > h1`; `pageTypeScale.test.ts` lists the five title rules), and the 13 px / 500 ink section heading is already on Usage, Skills and `.setting-group > h2`. #1115 as filed is therefore mostly fixed in the app (d4f3c8e8c). Open: the Settings group label (`settingsDesign.css`, 11.5 px / 400 muted, kept "as drawn" because Engineer Designs draws it so; the test comment says it needs a design ruling), the body scale, and the 8 px / 700 `.badge` and `.project-monogram`.

Ruling drawn: page title 22 / 500 / 28 px, -0.33 px, ink; section heading 13 / 500 / 19 px, ink (Settings group labels adopt it); body 13 / 19, secondary 12 / 18 muted, meta 11.5 / 16 muted; badge 10 / 600 minimum. Maps: `--text-body` 14 (44 uses), `--text-nav` 12.5 (79), `--text-read` 13.5 (0) into body; `--text-caption` 11 (53) into meta; `--text-micro` 8 (2) to 10. Base `h1` (20 px, `--text-heading`) takes the page-title style. Out of the ruling and said so in the caption: `--text-thread` 14.5 (2 uses), `--text-lead` 15 (3), dialog titles, display sizes, control sizes. Line-heights are fixed pixels; token names for them are proposed, not decided.

Existing frames not redrawn: the Settings frames in Engineer Designs still draw an 18 px h3 title and the quiet 11.5 px group label (counted by markup: 227 Settings split-layout frames draw the 18 px h3 title, 111 of them also the quiet group label). The new caption says so. A follow-up pass redraws them once the ruling is accepted.

## Checks (local; CI off)

- Kit asserts: edited set equals the expected 8 engineer sections; section ids and order unchanged; the TOC text identical; bytes outside sections and the TOC identical (whitespace-normalised, markers removed); `html.parser` balance on both finished pages; in components 1 section added, all 25 others byte-identical, no duplicate id, every TOC link resolves. A second run prints "already applied".
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, fresh headless Chrome per theme): type-scale-pages min 5.58 Light, 6.87 Dark, 7.89 Dim; issue-write-new-refused min 5.34, 5.69, 6.18 (dimmed disabled controls skipped on purpose: 10 rects). Computed from the tokens: ink 18.4, 17.4, 15.3; muted 5.7, 6.9, 7.9. Overflow, clip and outside scans: none. The 10 overlap hits in issue-write-new-refused are the dialog over the scrimmed list, identical on the unchanged baseline (the tool's injected-overlap proof is flagged).
- Whole frame by eye in Light, Dark and Dim: type-scale-pages and issue-write-new-refused.
- Not done: no by-eye pass of the caption-only frames (issue-write-new, -template, the linked frames: pictures unchanged, bytes identical outside the caption); no real tracker or app run; no live read of the app beyond `git show origin/main`; DeepSeek not used (the worker harness forbids starting CLI inference processes).

## Tell Eng 1

1. The Template row, create dialog, linked pull request cards and their captions now say Beta where tests exist; nothing to build for those.
2. Page title: Settings already on `--text-page`; also make base `h1` (20 px) the page-title style, so a new page needs no restatement.
3. Settings group labels (`settingsDesign.css .settings-page .setting-group > h2`, 11.5 / 400 muted): adopt the section-heading rule (13 / 500 / ink); update `pageTypeScale.test.ts` "keeps the quiet label" to the new rule. Planned until accepted.
4. Body scale 13/19, 12/18, 11.5/16 with pixel line-heights; remap `--text-body` 14, `--text-nav` 12.5, `--text-caption` 11. Biggest blast radius: the body default (14 px, 1.43) becomes 13 / 19.
5. Badges: `.badge`, `.project-monogram` 10 px / 600, not 8 px / 700.
