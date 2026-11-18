# By-eye pass 15a: Maintenance redraw + 10 Settings frames

Source of truth: the app code (read-only). Fixes only in `kit/fix_engineer_pass_15a.py` (idempotent: second run changes 0 sections, byte-identical). Each frame viewed in Light, Dark and Dim before and after the fix.

## Counts
- Viewed by eye: 11 frames x 3 themes
- Damaged: 9 (82%). OK: 2 (s-providers, s-x-chat-display)
- Fixed by the script: 9 sections, all by-eye findings (no scripted-only finds)

## Fixed
- s-maintenance: redrawn to the app's page (Diagnostics, Retention, Delete now, OpenTelemetry, Skills library, App updates); Nightly track and background checks marked Planned
- s-projects: Checkouts show paths only; Choose file and Choose from computer added; Add checkout Planned; Skills library no longer listed (moved to Maintenance)
- s-tools-codex, s-tools-error: "Applying settings for" bar removed (not on Tools and connectors)
- s-worktrees: Submodules is Recursive / Top level only / Skip; Setup script and Delete settled worktrees Planned
- s-x-appearance-display: scope line and Edit theme ghosts removed; Theme editor row (Edit...) added
- s-x-appearance-env: Default theme Dark, icon select Laptop, banner reworded
- s-x-appearance-sizes: scope line removed; Resets disabled at default
- s-x-archive-delete: search box Planned; project colour dots removed

## Checks
- Overlap/clip scan (scan11g, injected overlap and clip both reported): only s-x-archive-delete flagged, which is the confirm dialog drawn over the page behind it (intended)
- Contrast at 4.5 from rendered pixels: all frames pass except dimmed Planned/disabled items on s-maintenance in Dark/Dim (Review update, Roll back, Nightly description, Planned pill; 2.8 to 3.95 at opacity 0.55, disabled by design)

## Found, not fixed (out of reduced scope; for the designer)
- s-archive: same search and dots damage; description says the search is hidden in the build
- s-tools-claude: same scope bar
- s-x-chat-steer, s-x-chat-shortcut: "Applies to this computer" on Chat
- changes-default, changes-narrow: file header lacks the Actions menu that FileView.tsx has (109 frames draw an fh2 header without it)
- update, update-current: "Projects (the Skills library)" should say Maintenance
- s-x-maint-diagnostics, diag-copied, repair-confirm, stop-confirm, processes-empty: port 7313, "1 waiting", "3 migrations applied", Last action, Processes as a table in wrong order
- s-x-maint-otel: per-signal toggles; the app has an endpoint and a Test button
- s-x-projects-general, s-x-projects-remove: Skill library row moved to Maintenance in the app
- device-booting: thread already shows screenshot/tap while Starting
- Composer pickers dimmed at 0.6: owned by the composer-label sweep, not touched

## Designer questions
- Should the unfixed frames above go into a 15b batch, or be redrawn with the Maintenance split?
- Edit on provider rows is data-dependent (saved instances only); keep as drawn?
