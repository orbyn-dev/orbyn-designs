# Pass 25: Maintenance states frame shows the checked-time card

Source: app `origin/main` `web/src/features/settings/maintenance/Maintenance.tsx`, `MaintenanceSection()` (read only). Fix: `kit/fix_engineer_maint_checked.py` (idempotent; second run changes 0 sections; bytes outside `s-x-maint-updates-states` identical to origin/main f5e09354).

## What the app shows
- Version description is `<current> · checked HH:MM` (24 h, `hour12: false`) when `updates.checked_at` is set, `app.latest` exists (a newer version was found) and the build is not checking, downloading or ready (no byte progress yet).
- Nothing else changes in that state: no banner, no update-available indicator in this section; the right side is the enabled `Check for updates` button (disabled only offline). Update track and Background checks follow as in every state.
- Status: built, not Planned.

## Changed (1 frame)
- s-x-maint-updates-states: new "Update found" card, second (Checking, Update found, Downloading, Update ready, Couldn't check, Offline, Not set up). 7 cards, same 2-column grid, 400 px cards; the last row holds one card (Not set up). States text names the new state.

## Checks (headless Chrome, fresh profile per theme, one image at a time)
- By eye after the last edit: s-x-maint-updates-states in Light, Dark, Dim (all 7 cards). No clipping, overlap or misalignment.
- Overlap/clip/hscroll scan on all 7 cards, 3 themes: 0 issues, no sideways scroll at 1000 px. Injected overlap (text over the Version line in card 2) was reported, so the scan works on real content.
- Contrast from rendered pixels (tools/contrast-measure.py): new card 5.74 / 6.87 / 7.89 (Version help text), Check for updates 9.6 / 10.2 / 10.4, title 18+ (Light / Dark / Dim). Only the known dimmed Nightly and disabled Offline button stay under 4.5, unchanged.
