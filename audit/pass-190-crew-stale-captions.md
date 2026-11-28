# Pass 190: stale Crew captions re-judged against the web

Built by `kit/fix_crew_pass_190.py` (idempotent: a second exec prints "already applied"; wired last in `kit/crew.py`). App read at `origin/main 8eff3a58b` via `git show`, no checkout, tests read and not run. Rule: Beta only where the web draws it and a named web test covers it, else Planned. Every audit item was verified; the scout was wrong or partial in places (see "Not flipped").

## Per frame

| id | was | now | evidence (file, test) |
|---|---|---|---|
| kc8-resumed-card | Planned | Beta | BoardView.tsx RESUMED_CARD; model.test.ts "is resumed only when the service says so". Limit: no test mounts the card with resumed true |
| kc8-resumed-detail | Planned | Beta | FlowZoom.tsx resumedNote; model.test.ts "names the round it resumed from...". Redrawn: extra paragraph removed, Rounds pill "resumed after a restart" is now "Round 4 · running" (app prints the round's own state). Same render limit |
| kc8-resumed-inbox | Planned | Beta | workerStoppedTwice.test.tsx (row, Stops chip, note, Dismiss); service tests/needs_you.rs a_stopped_task_whose_worker_stopped_twice... |
| kc8-resumed-card-narrow | Planned | Planned (suffix added) | layout.test.tsx names 320 px, but the picture draws Needs you closed; the app opens it. Not redrawn |
| kc8-resumed-stopped-again | Planned | Planned (suffix) | BoardView draws no stop sentence, reads no stop_detail |
| kc8-resumed-timeline, -stopped-again-timeline | Planned | Planned (suffix) | no ledger line for restart_stopped/resumed in web |
| kc10-notify-approval | Planned | Beta | text.ts command_approval; text.test.ts "says what each other kind waits on"; service tests/needs_you.rs a_held_command_is_its_own_wait. Redrawn to "A command waits for your approval", one line, click opens Approvals |
| kc10-notify-task-lost | Planned | Beta | service now writes stop_detail worker_stopped_twice (crew_resume.rs, needs_you.rs); text.test.ts; pill removed |
| kc10-notify-task-stopped | Planned | Planned | tripwire reason is always the fixed "A trip wire stopped the task." so "Stopped · budget" is unreachable |
| kc10-notify-digest | Planned | Planned | no digest card anywhere under web/src/features/crew/notify |
| kc10-notify-merge, -review, -watch-failing | Beta | Beta (noted) | already Beta; re-read. Hook tested for question, refused start, stop and a group, not per kind |
| kc10-notify-settings* (6) | words stale | picture redrawn | DeviceNotifications.tsx: row sentence has no "a command to approve"; Off and blocked lines end "on the board". The web raises no Crew toast |
| kc10-notify-what-notifies | Planned in part | same | toast sentence fixed |
| kc9-skill-proposal-* (22) | "web does not read them yet" | sentence replaced | LessonsList.tsx + list.skill.test.tsx; ProposalsSection/SkillProposalPage evidence links + section.test.tsx, review.test.tsx. 17 lesson rows and 6 Based on rows redrawn (ids first, no Planned pill), 3 chip pills removed, 13 "joins the Default selection" now "Default profile" |
| kc9-skill-proposal-skill-added | Planned | Planned | PersonalSkill draws "Added by you." only: no time, no evidence rows |
| kc9-skills-added-group, -narrow | Beta | Beta | group note redrawn to ADDED_GROUP_NOTE (no "Applies to all your projects") |
| kc9-skills-added-group-empty | Beta | Beta | verified (SkillsPage.crew.test.tsx); Check for updates stays Planned |
| kc4-low-disk-background-run | "run page Planned" | sentence fixed | background-run-detail is Beta since 185 (RunPanel.tsx, run.test.tsx). watch-could-not-start-reasons and watch-failing-template were already Beta. `runpage/` is the task Run page, a different feature |
| capacity-coverage* (11) | pinned 1a38c75b, Preview hash route | re-pinned 8eff3a58b | LiveCoverage.tsx at #/settings/crew/capacity/coverage; live.test.tsx and entry.test.tsx cases named per frame. Picker narrow layout has no width test |

## Rebased
Rebased onto main 63e68fbf (pass 191); 191's six frames kept. The two new kc9 frames (approve-unknown, review-lesson-changed) went through the same kc9 loop where they carried the stale words.

## Not flipped / limits
- kc8 card and detail: Beta rests on the flag and sentence tests; render is a plain conditional, not mounted by a test.
- kc10 merge, approval, task-lost cards: hook not tested per kind.
- Service has 12 needs-you kinds; merge_gate_waiting (opens the task's Flow line) has no frame: candidate for a later pass.
- Settings row sentence omits a held command though the card exists: owner of the row to settle.

## Tell Eng 1
- At 320 px the Board opens Needs you and Running first (kc8-resumed-card-narrow draws Needs you closed).
- The web draws no stop sentence on a stopped Board card.

## Checks (local; CI off)
- Kit asserts: ids and order unchanged, no frame removed, only the listed frames differ, mark once per caption, no em dash or angle bracket in captions, html.parser balance unchanged per changed stage, caption-only frames' stage identical.
- Rendered pixels (fresh headless Chrome per theme, 3000 px viewport, copy with meta charset): 27 changed pictures, min contrast 5.34 Light, 6.03 Dark, 6.5 Dim; overlap, clip and outside scans identical to the baseline (kc9-skills-added-group and -narrow carry 3 pre-existing clips).
- By eye (whole frame, Light/Dark/Dim as stated): kc8-resumed-detail light, kc10-notify-approval dark, kc9 review dim, kc9 card light, kc10 settings-off light, kc9 approved dim, kc9 added-group dark. The other redrawn pictures were not each viewed in all three themes.
- DeepSeek not used (worker harness forbids CLI inference); edits via the kit.
