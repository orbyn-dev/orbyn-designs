# Pass 18: Engineer frames follow the code (run-failure red line, found-not-fixed list, Queue chip)

Source of truth: app code, read only (orbyn-engineering origin/main c2ff39a7). Only `kit/fix_engineer_found_18.py` edits `artifacts/engineer-designs.html`.
Resend: `git grep -i resend` in web/src and crates finds only the sign-up code resend, so Resend on a failed run is still Planned; ThreadErrorBanner still has Retry.

## Per-frame notes (by eye, Light / Dark / Dim)
- Round 1 (first script run, Light only so far): s-archive OK; s-tools-claude OK; s-x-chat-steer OK; s-x-chat-shortcut OK.
- Round 1 FOUND by eye: s-x-maint-diag-copied and s-x-maint-diagnostics still showed "port 7313", "1 waiting", "3 migrations applied": the script's rep() treated "Running · 0.42.1" (new) as already present inside the old "... · port 7313" and skipped the edit. Scripted checks (changed-section counts) did not catch it. Fixed in rep() (longer text first); second run now no-op and idempotent from pristine main.
- Round 2 (after the rep() fix, all 24 changed sections re-rendered, fresh Chrome profile per render): Light 22 frames viewed, Dark 21, Dim 21 (one image at a time, batches of at most 6). Not viewed in Dark/Dim: x-chat-error; not viewed at all: update, update-current (their change is description text only, which the renders hide; pixel-compared before/after in all three themes, 0 differing pixels).

### A. Red line above the composer (thread-run-no-reply, -narrow, thread-run-session-lost, -narrow)
- Light/Dark/Dim OK: the line above the composer is now the failure text and the dismiss, no Retry; Resend (with its Planned pill) stays on the failed run. Narrow variants: the line wraps to two lines for No reply, one line for lost conversation; no overlap.
- x-chat-error: drawing unchanged (still Retry, generic failure); one sentence added to its description pointing at the two frames. Pixel-identical before/after.
- Code check: ThreadBanners.tsx on origin/main c2ff39a7 still has Retry in ThreadErrorBanner and nothing named Resend exists in web/src or crates (only the sign-up code resend), so Resend stays Planned.

### B. Found-not-fixed list
- s-archive: search is a Planned box (no search in ArchiveSection.tsx), colour dots gone from the 3 project heads. OK x3 themes.
- s-tools-claude: "Applying settings for" bar removed (Tools and connectors is not in SCOPE_LINE_SECTIONS); description no longer says "chosen project". OK x3.
- s-x-chat-steer, s-x-chat-shortcut: "Applies to this computer" removed (Chat has no scope line). The "While a turn runs, Enter" description already matched ChatSection.tsx. OK x3.
- changes-default, changes-narrow: ⋯ "Actions for <file>" button added after Open in editor (FileView.tsx MenuButton: Open in editor, Copy path). The ruling's parenthetical said "no Actions menu in the app"; FileView.tsx on origin/main has it, and the frames' own description already claimed it, so the code was followed. The other 107 fh2 headers are not touched (out of scope). OK x3.
- update, update-current: "Projects (the Skills library)" is "Maintenance (the Skills library)". Text only.
- s-x-maint-diagnostics, diag-copied, repair-confirm, stop-confirm, processes-empty: no port, no "1 waiting", no migrations, no Last action row in the card; "0 threads running"; order Recent problems then Processes; Processes as rows (name, Running time, red Stop) not a table with pills; the copied frame shows the whole service card. OK x3.
- s-x-maint-diag-states (extra, same page): the red banner is the app's one sentence (no "restarted once", no menu hint, no Check again); the empty state says "Nothing went wrong in the last 24 hours." OK x3.
- s-x-maint-otel: an endpoint plus Test per signal with the check result under the name, Discard and Save disabled; no toggles. OK x3.
- s-x-projects-general, s-x-projects-remove: Skill library row removed. OK x3.
- device-booting: the thread shows one "Opening iPhone 16 · iOS 18.2" step with a spinner; the screenshot, tap and answer are gone. OK x3.

### C. hunk-send-chip
- The send button is `aria-label="Queue"` (ComposerBar.tsx: busy ? "Queue" : "Send"); the thread is Running. By eye the button is the same arrow, so this is not visible in a screenshot; the description now says so. OK x3 (nothing else changed).

## Checks (scripted)
- Section counts: 24 of 902 sections differ; the bytes outside them are identical; second run changes 0 sections and the file is byte-identical.
- Overlap/clip scan (audit/scan11g.py, injected overlap and injected clip both reported): only overlays flagged, all intended (the open select menu over the next row in s-x-chat-shortcut; the dialog over the page behind it in repair-confirm, stop-confirm, s-x-projects-remove, update, update-current).
- Contrast from rendered pixels (audit/cfp_contrast.py, 24 frames x 3 themes = 72 renders). Nothing I drew is below 4.5: the new red lines, Resend, the Maintenance rows, OpenTelemetry rows and Opening step pass. What is below 4.5 is not from this pass: the dimmed composer pickers "High" and "Opus 5.5" at opacity .6 (composer-label sweep owns them), disabled controls (Unarchive on a removed project, Discard and Save, by design), the sidebar "⌘K" (4.17 Light), the diff "−" marker on a pink line (3.0 to 3.2, same in the untouched x-chat-error), and every text run behind a dialog scrim or an open menu (the tool measures the dimmed text under the overlay; repair-confirm, stop-confirm, s-x-projects-remove, update, update-current, s-x-chat-shortcut).
- Pixel check of the three description-only frames (update, update-current, x-chat-error): 0 differing pixels in Light, Dark and Dim (re-rendered 3 times for update-current in Dim after one run differed by an animated spinner).

## Counts
- By eye: 64 final-state images (Light 22, Dark 21, Dim 21) plus 6 round-1 Light images = 70 views, one at a time. Round-1 by-eye finds: 2 frames (the substring skip in rep(), above).
- Scripted: 24 sections diffed against pristine main; 72 contrast renders; overlap/clip scan over 24 frames with injected overlap and clip; 9 pixel compares; idempotence and outside-bytes check. Scripted-only finds: none (the rep() bug was found by eye, not by the script).

## Limits
- Changed, not re-viewed by eye: update and update-current (all themes) and x-chat-error (Dark, Dim); all three changed in description text only and are pixel-identical to main.
- Dark views of repair-confirm, stop-confirm and s-x-projects-remove were cropped to the page and cut the dialog; the dialog was viewed in Light (full) and Dim (full).
- hunk-send-chip: Queue is an accessible name only, so it is not visible in a screenshot.
- Not fixed, found on the way: 107 other file headers (fh2) still lack the ⋯ Actions button; s-x-maint-updates and s-x-maint-updates-states are drawn as "After the beta" but lack the Update track group the app shows; the "Yesterday 22:03" cell wraps in its 90 px column (the app's column is the same width); the empty-state heading "No problems" is indented in s-x-maint-diag-states (existing .empty style).
