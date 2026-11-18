# Pass 22: Maintenance updates frames show the Update track group

Source of truth: app `origin/main` `web/src/features/settings/maintenance/Maintenance.tsx` (`UpdateTrack()`, the "App updates" group order) and `settingsDesign.css` (`.set-track*`), read only. Fix: `kit/fix_engineer_maint_updates.py` (idempotent; second run changes 0 sections; byte-identical outside the 2 changed sections, checked).

## What the app draws
App updates group: banners (offline, failed check), Version row, **Update track**, Background checks. Update track: radiogroup with Stable (selected, ringed, Current pill, "Tested releases. Recommended.") and Nightly (dimmed .55, aria-disabled, Planned pill, "A build every night. Newer, and sometimes broken."). Default Stable. Shown in every update state, nothing to switch to.

## Changed (2 frames)
- s-x-maint-updates: Update track added between Version and Background checks; description names it.
- s-x-maint-updates-states: all 5 state cards (Checking, Downloading, Update ready, Couldn't check, Offline) show the group under the Version row; the failed and offline cards gain the Version row that follows their banner (not checked yet / up to date, Check for updates disabled when offline); card height 200 to 350.

## Siblings checked, no change needed
- s-maintenance: already draws the same group (pass 15a).
- update-tracks, -switch, -nightly, -back, -narrow: carry the group (not edited).
- Other s-x-maint-* (delete, diag-copied, diag-states, diagnostics, otel, processes-empty, repair-confirm, retention, stop-confirm): no App updates group in the app's page for them; none drew one.

## Checks (headless Chrome, fresh profile per run)
- By eye, Light, Dark and Dim, after the last edit, one image at a time: s-x-maint-updates x3, s-x-maint-updates-states x3. No clipping, overlap or misalignment seen.
- Overlap/clip scan: 0 on both frames in all 3 themes; an injected overlap (text over "Version") and an injected clip (30 px overflow-hidden span) were each reported.
- Contrast from rendered pixels (tools/contrast-measure.py): everything at 4.5 or better except the dimmed Nightly option (title, help, Planned pill: 2.3 Light, 2.8 Dark, 3.25 Dim) and the disabled Check for updates (2.3 / 3.0 / 3.2). Both are dimmed by design in the app (`.set-track.off` opacity .55; disabled Button).

## Found, not fixed
- s-x-maint-updates: Version reads "checked 09:12" with no update available; the app shows "up to date" when nothing newer exists (the checked time shows only with a newer version). States Checking/Downloading omit the app's description text for the downloading case ("checked 09:12").
- The states description still begins "Idle" but there is no idle card.
- "Updates aren't set up for this build." state (unconfigured) has no card.
