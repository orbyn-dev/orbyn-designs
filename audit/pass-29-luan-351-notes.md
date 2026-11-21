# Pass 29: Luan's #351 ported (classes-rule-notes, -narrow, -truncated, Engineering #457)

Source: Luan Nguyen's design PR #351 (branch feat/path-class-rule-notes), ported into the kit. Reviewed against the app code, read only: orbyn-engineering#837 (branch fix/autopilot-host-diagnostics, open; origin/main has no Rule notes): `crates/orbyn-core/src/crew/autopilot/hosts.rs` (`allowed_host_notes`), `crew/classes/file.rs` (`parse`: unread-key notes sorted first, then host notes), `web/.../approvals/PathClasses.tsx` (`RuleNotes`, the filter, the order in `Loaded`), `autopilot.css` (`.ap-rule-notes`), `PathClassesNotes.test.tsx`; issue #457.

Script: `kit/fix_crew_rule_notes.py`, exec'd from `kit/crew.py` right after fix_crew_pinned_ref_recovery.py (all exec lines kept). His markup is `kit/crew_rule_notes_457.html` exactly as he drew it (it had no page CSS: every style was inline); the CSS file `kit/crew_rule_notes_457.css` is only for my excerpts. Asserted counts in the script. Second `crew.py` run: identical file. With the three sections, their TOC links, the appended CSS and the screen count (448 -> 451) removed, the artifact is byte-identical to origin/main (f6c061bb), checked by script.

## Matches the code (no change)
- Every string: heading "Rule notes", "These notes do not block engines. Existing path-class and host rules still apply.", "allowed_hosts[N] is not a valid host entry and is ignored.", the one-label wildcard sentence, "More rule notes were omitted. Review the remaining entries in .orbyn/crew.json.", "Edit .orbyn/crew.json in your editor and commit the change, then Check again."
- 16 notes plus the panel's own sentence; zero-based indices; no host value echoed (the service never quotes one); amber banner, button right, stacked at <= 640 px; plain text; the working-copy note stays its own banner above.

## Differences found, and what was done
1. Not built on main (the panel reads `notes` only for the default-branch block and the working-copy note). Whole set is Planned: "(Planned)" in each title, a Planned pill on each Rule notes heading, descriptions say it is built in #837 (open).
2. His description said "the future host diagnostic helper has its own separate cap". It exists in #837: 16 host notes and one omission note of its own ("More allowed_hosts notes were omitted..."). The panel counts every note it receives, shows the first 16 (service order: unread-key notes sorted first, then host notes) and then its own sentence; the service's note is the 17th and is cut. Description now says so, and where the list sits (after the working-copy note, the default-branch block and the problems banner; before the table).
3. Check again is disabled while the view is read (`disabled={read.refreshing}`); the notes stay. Not drawn: now an excerpt.
4. The list also carries the existing "`key` is not read by this version and is ignored" notes (quotes the key name, redacted, cut at 80 characters, backticks turned to quotes). Not drawn, and his "no submitted values" wording covers host values only: now an excerpt, said in the description.
5. A wrong type makes the whole list refused: "allowed_hosts must be an array of strings; no configured hosts are allowed." and "allowed_hosts[N] must be a string; no configured hosts are allowed." Not drawn: two excerpts.
6. Banner CSS: `.ap-rule-notes` has line-height 1.45 and `overflow-wrap:anywhere` on the whole body (his had it on the list only). Both applied.

Not changed: the stage heights (the truncated frame leaves empty space below the notes, no clipping), his frame ids, his table/cards, "Test a path". The Rule notes list and a default-branch block can show together; the order is the block first (code order), not drawn together.

## By-eye pass
All three frames, Light, Dark and Dim, 1400 px window, headless Chrome, fresh profile per theme, one image at a time, after the last edit: 9 views, all seen (the first frame includes the four excerpts). No fixes needed after the last view.
- Overlap / clip / overflow scan on 84 / 28 / 69 text boxes per theme: 0 overlaps, 0 clipped, 0 outside their window, no page overflow. At 640 and 390 px windows: no page-level horizontal overflow; the `.stage` scrolls sideways as on every other frame (clip hits are that scroll). Proven: with an injected box over a note and an injected narrow, clipped, low-contrast text, the scan reports 3 overlaps, 1 clip, 1 low-contrast.
- Contrast from the rendered colours (his PR did not measure it), text including the Planned pill, notes, captions, the Check again label and "Built in": minimum 5.61 Light, 6.68 Dark, 7.44 Dim (>= 4.5). Only the disabled Check again in the first excerpt is lower (2.86 Light, 3.80 Dark, 3.83 Dim): disabled controls are exempt, as for the inert Forget it in pass 22.
- Sections balanced (html.parser depth tracking): the three sections end at depth 0, no closing tag below 0; the page's own div surplus is unchanged (+2 before and after).
