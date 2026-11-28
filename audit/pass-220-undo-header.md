# Pass 220: Undo ruling in the idle-compaction caption, Crew report page header whole

Two kit scripts: `kit/fix_engineer_pass_220.py` (standalone) and `kit/fix_crew_pass_220.py` (wired last in `kit/crew.py`). A second run prints "already applied" (engineer) or leaves the built file byte-identical (crew). Counts asserted, bytes outside the changed text identical, ids and order stable, html.parser balance equal.

## 1. Engineer: `idle-compaction-return` (Planned)

Lead ruling: Undo restores the thread exactly as it was before the summary (the earlier messages come back, the summary line goes), in one step, available until the next message is sent.

Caption only; the picture is byte-identical (DOM hash old vs new equal). Two sentences changed:

- "A proposal until the owner decides (parity I14)." became "The rest of this design is a proposal until the owner decides (parity I14); the Undo behaviour is ruled."
- "Undo puts the earlier conversation back and the message then sends on the full thread." became the ruling above, then "the message then sends on the full thread".

The rest of the later-design proposal and the Rejected "Before cache expiry" note are untouched.

## 2. Crew: `report-proof`, `report-preview-evidence`

Cause: both frames draw a side panel (380 and 420 px), so the page header's sub line has 372 and 332 px. The kit's `.ph .sub` is the app's rule (`.crew-sub` in `review.css` at origin/main: `flex: 1 1 0; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap`), so the cut is the app's behaviour, but the sample text (387 px) is a sample, not data. Root fix: the sample drops " on claude": "Login redirect crew · Lead: Fix login redirect · 3 workers" (fits both). Pass 217 had added nothing to the header; the text was already too long for these two widths.

Scan of all 658 frames at 1400 and 3400 px (every element in a `.stage` with `text-overflow: ellipsis` whose scrollWidth exceeds its clientWidth):

- Page headers (`.ph .sub`) cut before: 2 (these two). After: 0.
- Other cut text is in bodies, not page headers, and left alone: 91 `.stp` card lines (the app cuts these too; e.g. crew-header-redaction-off), 10 `.cme`, 10 `B` and 5 `SMALL` (flow-all, flow-truncated, crew-map-many, approval-one-vendor: row titles, flow-truncated is intentionally the cut case), 3 `lbar b` (lanes-main, lanes-message, lanes-empty: the lane bar title).
- Two stages already overflow their width before and after, unchanged by this pass: `lane-remove-reason`, `settings-acp-tier-editor`. Page overflow at 3400 px: none.

Checks: html.parser balance per changed frame equals the old; By eye, Light, Dark and Dim: report-proof and report-preview-evidence (changed, header whole in all six), idle-compaction-return (picture unchanged; caption text change only). The sample text contrast is `--t3` on `--main`: 5.7 (Light), 6.9 (Dark), 7.8 (Dim), computed with alpha; the colour did not change.

## Unverified or known

- The app's real header at these panel widths was not measured (read, not run). The app draws "on Claude Code" in its own sample and would cut it at 372 and 332 px too; the frames avoid showing a cut by using shorter sample text, not by changing the rule.
- Other text still cut by design in bodies (list above) was not judged against the app in this pass.
- The idle-compaction caption states the ruling from the lead's brief; the parity row I14 is not edited here.
