# Rulings 14: sign-out, Changes behind dialogs, Replay timeline, Report/Review tabs, node-state pills, profile default, repo rules

App read only (orbyn-engineering origin/main 634a9a80): account/SignOutDialogs.tsx, account/syncCopy.ts, account/account.test.tsx, crew/settings/crew.tsx, crew/autopilot/approvals/CrewSurface.tsx, crew/map/MapView.tsx, crates crew/classes (4i, #572, #580), crew/review/rules.rs.
Scripts: kit/fix_engineer_rulings_14.py (in place, asserted counts), kit/fix_crew_rulings_14.py (exec'd from kit/crew.py after fix_crew_rulings_13.py; every existing exec line kept). Both run twice: the second run changes nothing (md5 identical).
Section diff against origin/main: engineer 12 of 894 sections, crew 9 of 412, 0 bytes outside those sections.

## Per frame
- profile-duplicate: Use for new threads is the design default again (on, "This is the Default profile.") with a Planned pill in the row; the #319 "off" reading and its description sentence are gone, replaced by a neutral Planned sentence. Only this frame draws the row (profile-editor only mentions it in text). Seen: Light, Dark, Dim (crop).
- profile-list, profile-none, profile-invalid, profile-in-use: exchange, post and Repo rules rows say what crew.tsx says (a repo rule can lower the limits, never raise them; Orbyn reads the file for class rules). Seen: Light/Dark/Dim (crop of the lower rows; the exchange and post rows are scripted text only in none, invalid, in-use and in Dark/Dim of list).
- settings-crew: description and rows no longer say "aren't read from the repo"; exchange and post rows and Repo rules follow crew.tsx. Seen: Light full, Dark, Dim (lower rows).
- crew-decisions: same sentence in "Leases, limits and interruptions"; the Report tab of the crew page gets a Planned pill (the app's views: Approvals, Trust, Background, Inbox, Flow, Board, Map, Lanes). The Review mention in the Autopilot bullet already had a Planned pill (#11f). Seen: Light full, Dark, Dim (changed bullets).
- signout-with-unsynced, signout-syncing, signout-failed: Account page behind the dialog says "Syncing…" with Pause only. signout-with-unsynced: Keychain wording replaced by the app's "deletes this device's keys and its sealed sync copy from this computer". Seen: Light/Dark/Dim.
- signout-offline: Keychain list item and description follow the app's sign-out copy. Seen: Light/Dark/Dim.
- dialog-switch-branch, palette, shell-project-controls: scope header (Working tree, +4 -3, view options, refresh; pair main > fix/login) added above the file list in the Changes panel. Seen: Light/Dark/Dim. In palette the dialog covers the scope button, by design.
- flow-task, flow-task-loop, flow-artifact-diff, flow-lanes-many, flow-pr-review, guard-in-flow: Planned pill after "Now · following" and a description sentence. Seen: Light/Dark/Dim (timeline strip).
- crew-node-states: Open (After the beta), Open log, Retry, Sign in to codex (Planned) pills beside the Answer and Reassign engine ones; description line. Seen: Light full, Dark, Dim.

## Checks
- Scripted (headless Chrome, fresh profile per call, Light/Dark/Dim, before and after, 22 frames, 132 renders): no new clipped text, no new overflow, no new text under 4.5:1 measured from rendered pixels, apart from text behind a dialog scrim (signout-offline "Mac mini") and wrapped-line box overlaps reported for crew-decisions and signout-offline (text boxes of wrapped lines, not overlapping glyphs). Lowest contrast in changed text: 4.26 (crew-decisions Light, a comma glyph; unchanged from before). Disabled Save in profile-duplicate 2.65 (unchanged).
- By eye: 22 of 22 changed frames, 66 frame-theme views after the fix: 14 full-frame Light views and 52 views of the changed region.
- Changed and not seen by eye in full: the exchange and post rows of profile-none, profile-invalid, profile-in-use (and of profile-list in Dark and Dim) are the same text as profile-list Light, checked by script.

## Limits
- autonomy-thresholds says the thresholds "are not read from the repo file": a different claim (Engineering sets the values), left.
- flow-you-rule and flow-skipped say merge rules and stage rules are not read from .orbyn/crew.json: narrower claims (the code reads class rules, lanes, hosts, checks), left.
- Sign-out dialogs keep their other differences from the app (button tone of Sign out in the unsynced and offline frames, the extra sentence under the spinner, "Signing out" title in signout-syncing): not part of the ruling.
- Motion page palette (motion-designs.html) is a separate page and is untouched.
