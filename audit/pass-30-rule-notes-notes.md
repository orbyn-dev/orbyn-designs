# Pass 30: Rule notes frames are built (orbyn-engineering#837)

Frames: classes-rule-notes, classes-rule-notes-narrow, classes-rule-notes-truncated. Script: `kit/fix_crew_rule_notes_built.py`, exec'd from `kit/crew.py` right after `fix_crew_rule_notes.py` (every exec line kept). Second `crew.py` run: identical file (md5 checked).

## Compared with the merged code (read only, orbyn-engineering origin/main bbe96547)
Read: `web/src/features/crew/autopilot/approvals/PathClasses.tsx` (`RuleNotes`, its place in `Loaded`), `autopilot.css` (`.ap-rule-notes*`), `crates/orbyn-core/src/crew/autopilot/hosts.rs` (`allowed_host_notes`), `crew/classes/file.rs` (`parse`).
Differences found: none.
- Strings: heading, intro, "allowed_hosts[N] is not a valid host entry and is ignored.", the one-label wildcard sentence, "More rule notes were omitted. Review the remaining entries in .orbyn/crew.json.", the closing line, "Check again", the wrong-type lines, the unread-key line (backticks around the quoted key, cut at 80 characters).
- Order in `Loaded`: working-copy note, default-branch block, class problems banner, Rule notes, table; the list filters out the default-branch note and the working-copy note.
- Cap: first 16 of the notes it receives, then the panel's own sentence (the service's own omission note is the 17th and is cut); unread-key notes sorted first, then host notes.
- Check again: `disabled={read.refreshing}`, read-only re-fetch; notes stay while it is disabled.
- Layout: `.ap-rule-notes` line-height 1.45, body `overflow-wrap:anywhere`, column at <= 640 px.

## What changed
- " (Planned)" removed from the three titles; the Planned pill removed from the Rule notes heading (1 + 4 excerpts, 1, 1); the descriptions now say "Built in orbyn-engineering#837 (drawn for #457)" instead of "built in #837 (open)" and "the Classes panel draws no Rule notes today". Other content unchanged. TOC links lose " (Planned)" with the titles.
- Byte-identical outside the three sections and their TOC links (checked by script); CSS unchanged; section count unchanged (451).
- Sections balanced (html.parser depth tracking): all three end at depth 0, no closing tag below 0.

## By-eye pass
All three frames in Light, Dark and Dim (9 views, all seen), 1400 px window, headless Chrome, fresh profile per theme, one image at a time, after the last edit (the first frame includes the four excerpts). Nothing clipped, overlapping or missing; the omission sentence sits after the 16th note; narrow frame stacks Check again under the notes.
- Overlap / clip / outside-the-window / page-overflow scan on 58 / 28 / 72 text boxes per theme: 0 overlaps, 0 clipped, 0 outside, no page overflow. Proven with injected content: an injected box over a note and an injected narrow, clipped, low-contrast text are reported as 1 overlap, 1 clip and 2 low-contrast per frame.
- Contrast from the rendered (composited) colours: minimum 5.61 Light, 6.68 Dark, 7.44 Dim (>= 4.5). The disabled Check again in the first excerpt is exempt as a disabled control (drawn at .55 opacity).
