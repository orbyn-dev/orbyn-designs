# Rulings 13: Source control, Crew settings rows, profile default, explorer sub-rows, Planned cards, report-narrow

App (read only, orbyn-engineering origin/main): SourceControlSection.tsx, SourceControlWriting.tsx, forge/status.rs, scm/forges.rs, preferences.rs, states.tsx, crew/settings/crew.tsx, CrewNavRow.tsx, review/sampleMerge.ts, oracle/report.tsx, crew/README.md.
Scripts: kit/fix_engineer_rulings_13.py (in place, string-targeted), kit/fix_crew_rulings_13.py (exec'd from kit/crew.py). Both run twice: the second run changes nothing (crew-designs.html md5 identical).
Section diff against HEAD: crew 18 sections, engineer 14 sections, 0 bytes changed outside those sections.

## Per frame
- s-source (Engineer): its rows were not the code's (Commit messages, Who writes them, Sign commits, GitHub Manage, Check pull requests). Now Writing style (Repository conventions, templates switch on), Automatically pull (off, the code default), Hosts + Rescan, five hosts (GitHub, GitLab, Azure DevOps, Forgejo, Bitbucket). Seen: Light (before the 172 px pill column), Dim by script only.
- s-x-source-more: Custom instructions + textarea, Automatically pull on, accounts joined with ", ", pills as the code (amber "Can't reach X" for a host with a problem). Sign out / Sign in kept with a Planned pill (the code has no such buttons). Seen: Dark.
- s-x-source-states: scanning is three skeleton rows (words screen-reader only), none found, one can't be reached (reason under the name, no Retry button), error state "Couldn't check source control" with Retry (new), offline with a disabled Rescan. Seen: Light (before sr-only fix), Dim.
- profile-list, profile-none, profile-invalid, profile-in-use: "Tiers, limits and digest" group replaced by the 16 flat rows of crew.tsx order; page heights 1664/1600/1724/1664. Seen: profile-list Light, profile-none Dim, profile-invalid Dark, profile-in-use Light.
- profile-duplicate: Use for new threads is off, "New threads keep using Careful, the Default profile." No code exists for profiles, so the off state is the rule "a new profile is not the Default". Seen: Dark.
- explorer-default, -conflict-states, -readonly-locked, -truncated, -non-git, -no-thread: the Login redirect fix and Calendar feed token rows under Crew removed (7 pairs, one frame has 2). explorer-crew keeps them (Planned frame). Seen: explorer-no-thread Light.
- settings-crew: engine names as the code (Claude Code, Codex, OpenCode, Cursor, Kimi CLI). Not seen by eye (scripted only); the Crew designs' repo-rule sentences differ from the code on purpose (product ruling), left.
- disagree-card, -tiebreak, -resolved, -you, -history, -narrow-panel (4c) and fork-menu, -compare, -few, -rate, -running, -picked, -inconclusive, -offline, -narrow-panel (4d): Planned pill on the card (crumb for the Flow-stage frames) and a sentence. Seen: disagree-narrow-panel Dim, fork-menu Dark, fork-running Dark.
- report-narrow-panel: "3 verified · 1 unverified" over three claims contradicted the full report (5 claims). Report has no code; the sample's numbers are used: "3 of 5 verified", "1 stale", "1 unverified"; three claims listed, one of each. Seen: Light. report-narrow-window carries no count: unchanged.
- mergequeue-forecast: planned-order agent "claude" to "Claude Code" (2 rows). Seen: Dark.

## Checks
- Scripted (headless Chrome, fresh profile, Light/Dark/Dim, before and after): 14 Engineer + 18 Crew frames. New issues are only dialog or menu overlays over rows (profile-in-use, fork-menu), which are overlays by design; no clipping, no outside-frame text, lowest contrast 4.69 (Crew, unchanged tokens) and 4.83 (Engineer).
- By eye: 14 of the 32 changed frames (one theme each, 15 views). Changed and not re-viewed by eye: 18 frames (scripted only): explorer-default, explorer-conflict-states, explorer-readonly-locked, explorer-truncated, explorer-non-git, settings-crew, disagree-card, disagree-tiebreak, disagree-resolved, disagree-you, disagree-history, fork-compare, fork-few, fork-rate, fork-picked, fork-inconclusive, fork-offline, fork-narrow-panel.
