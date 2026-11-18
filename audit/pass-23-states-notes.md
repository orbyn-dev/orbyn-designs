# Pass 23: Maintenance updates states match the app

Source of truth: app `origin/main` `web/src/features/settings/maintenance/Maintenance.tsx` (`MaintenanceSection()`), read only. Fix: `kit/fix_engineer_maint_states.py` (idempotent; second run changes 0 sections; from clean origin/main it reproduces the file byte for byte; only the 2 sections below differ from origin/main).

## States the code has vs the frame's cards
- Version description: `<current> · up to date` (checked, nothing newer), `· checked HH:MM` (newer version found, not downloaded yet), `· not checked yet`, `· <latest> is downloaded` (ready).
- Checking (spinner), Downloading (bar + %), Ready (Restart to update), Failed (error banner + Retry), Offline (banner; button disabled), Not set up (`unsupported || app.unconfigured`: an "App updates" row reading "Updates aren't set up for this build." first; Version, Update track and Background checks still draw; Check for updates stays enabled unless offline).
- No idle state in the code. A resting build is up to date or not checked yet.
- Cards before: Checking, Downloading, Update ready, Couldn't check, Offline. Missing: Not set up (added). Not drawn: "checked HH:MM" with an update found but not downloading (a real wording, no card; reported).

## Changed (2 frames)
- s-x-maint-updates: Version "checked 09:12" -> "up to date" (no update available); Update track heading padding unit fixed ("14" -> "14px").
- s-x-maint-updates-states: new "Not set up" card (6 cards now, two even rows); text no longer starts with "Idle", names the no-feed build and the resting wording; note says what the Not set up card shows; heading padding "10" -> "10px" in 5 cards; card height 350 -> 400 (Nightly touched the bottom edge in Couldn't check once the padding applied).
- Planned pills: none missing; Nightly keeps Planned in every card, as the app draws it.

## Siblings checked
Same "Updates aren't set up" sentence appears only inside the sbb-note of the updateall-* and update-* frames (not a card; unchanged). "checked 09:12" occurred only in s-x-maint-updates. s-maintenance, update-tracks* already say "up to date".

## Checks (headless Chrome, fresh profile per run, one image at a time)
- By eye after the last edit: s-x-maint-updates Light, Dark, Dim; s-x-maint-updates-states Light, Dark, Dim (all 6 cards each). No clipping, overlap or misalignment.
- Overlap/clip scan: 0 on both frames in all 3 themes (the 1160 px app inside a 1000 px window reports the stage's sideways scroll only; at 1300 px 0). Injected overlap (text over Version) and injected clip (130 px in 100 px overflow-hidden) were both reported.
- Contrast from rendered pixels (tools/contrast-measure.py): all 4.5 or better except dimmed Nightly (title Light 4.06; help text and Planned 2.3 Light, 2.8 Dark, 3.25 Dim) and the disabled Check for updates (2.3 / 3.0 / 3.2). Dimmed by design in the app (`.set-track.off` opacity .55; disabled Button); unchanged from pass 22.
