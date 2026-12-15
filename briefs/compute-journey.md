# Compute journey v2

Open [Interactive journey](../artifacts/compute-designs.html#compute-journey) and change the preview scenario to reset its simulated state. The scenario selector belongs to the design viewer. No sample action invokes a worker or writes settings.

## Screen map

The review frame is `compute-journey`. Its `data-frame` value uses the prefix `compute-` followed by one of these names. Keep existing detailed frames for the command palette, tray, native titlebar, terminal and advanced resource controls.

| Owner | States | Acceptance |
| --- | --- | --- |
| App and AccountLogin | welcome, connect, offline, denied, locked | A connected client can use existing workers without sharing its own resources. Preserve the current environment and pending edits. |
| DashboardView | overview | Show the first failure, free capacity, queue and active work. Distinguish missing telemetry from zero. |
| FleetView | fleet, worker | Show individual worker limits alongside availability. A request must fit on a compatible worker. |
| JobsView | jobs, verify, submitted, failure, evidence, queue, cancel, cancelled, running | Use the actual snapshot, compatible base, source location, measured timings and reuse reason when available. Keep unresolved failures visible. Cancelling one subscription leaves other subscribers active. |
| MachineView | machine, limits, consent, stop | Check actual worker eligibility before offering opt-in. Never switch a client to a worker from a budget edit. Apply limits within device ceilings. Mirror acknowledged state and distinguish stopping intake from cancelling active work. |
| SettingsView | preferences, saved, diagnostics | Offer supported preferences only. Remove sensitive values from diagnostics and exports. |
| Web dashboard | grant, expired, leave | Account owns consent. Use only aggregate node role and status counts, job status and shard progress. The web versions of overview, fleet, jobs, failure, queue and running have separate fixtures. Open desktop for names, limits, assignments, queue reasons and verification evidence. Exclude local settings, logs, worker controls, job submission and cancellation. Expiry clears protected content. |

Use the existing theme variables, Compute mark and icon set. Wrap navigation below 720 CSS pixels and stack actions. Move focus to the new heading, retain inputs on retry, and restore focus to the invoking control after dismissal. Respect reduced motion. Production actions must check the actual grant and server capabilities. Sample notification, submission and evidence states are proposals until the corresponding APIs are available. Verification remains advisory.
