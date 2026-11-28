# Pass 208: sweep of the non-Crew "not built" / Planned / "not drawn" captions in Engineer Designs

Built by `kit/fix_engineer_pass_208.py` (standalone like passes 202 and 206: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections identical apart from two table-of-contents status words, section ids and order stable, `html.parser` balance of the whole page 0 bad / 0 open before and after). The app was read only with `git fetch` and `git show` / `git grep` on origin/main `b253ab1e7` (29 Nov 2026).

## Method

- Matched every caption in `engineer-designs.html` that says not built, not drawn or does not draw: 256 frames. 181 are named by an older audit note (by id, in backticks). Of the 75 named by none, 27 were judged here (the ones that claim a feature is missing); 6 pb-h10 frames named only by the notes of the sprint that drew them were judged too; 48 were not (see "Not judged").
- `components.html` has two Planned captions: `type-scale-pages` (judged in pass 189) and `terminal-input` (not judged, see below).
- Each frame: read the claim, then `git show` of the web file and the named tests, plus the service file and its tests. A verdict of "fixed" means a caption sentence was wrong or stale; "kept" means every not-built claim holds at `b253ab1e7`.
- Rules used: Planned becomes Beta only where the web draws it and a named web test covers it; service-only is said as such; a narrow layout with no width test stays Planned for layout. The 19 web test titles and 8 service test names quoted in the changed captions were each checked to exist at `b253ab1e7`.

## Verdicts

### Issue trackers (9 frames): fixed

False claim: "Reading GitLab / Azure DevOps / Forgejo / Linear issues is not built: the service answers 'arrives in a later update'". The four readers are built: `crates/orbyn-core/src/issues/{gitlab,azure,forgejo,linear}.rs`, each with a `*_tests.rs` (list, detail, comments, create, comment, react), and `docs/issues.md` has a "<Tracker> as built" section for each. No real tracker was contacted (fake servers).

| Frame | Verdict | Label | Evidence and change |
| --- | --- | --- | --- |
| `issues-linear-list` | fixed | Planned to **Beta** | `linear_tests.rs` `a_list_maps_fields_states_labels_and_assignee`; web `IssuesPage.test.tsx` "scopes the list to one tracker from the picker and says which are not connected" draws the Linear rows (mock service). State name after Open/Closed and Sort stay Planned (`stateWord` in `model.ts` returns Open or Closed only; "shows Sort: Updated as a Planned control ..."). Scope sentence corrected: a dialog connection stores no scope and the service reads the key's teams (docs "Linear as built"); the dialog has no scope field. Header pill Beta. TOC word Beta |
| `issues-linear-detail` | fixed | Planned to **Beta** | `a_detail_carries_the_description_the_comments_and_no_linked_pulls`; web `IssueDetail.test.tsx` "draws another tracker's host, between Tracker and Author" opens ORB-87 on Linear. Same scope fix. "No comment box" was false: `IssueDetail.tsx` draws `CommentBox` on every tracker's page (service `a_comment_resolves_the_issue_id_and_answers_the_stored_comment`); picture gains the Comment card. Header pill Beta. TOC word Beta |
| `issues-linear-list-narrow` | fixed | Planned | not-built sentence replaced. Phone layout is tested for the list in general ("keeps one column on a phone and moves the tracker and filters into one Filters sheet", 390 px) but not with Linear rows and the state name is Planned |
| `issues-gitlab-list` | fixed | Planned | `gitlab_tests.rs` `a_list_maps_fields_states_and_totals`. No web test draws a GitLab row (only Linear's rows are drawn by a test), so Planned, said in the caption |
| `issues-gitlab-detail` | fixed | Planned | `a_detail_carries_the_body_the_comments_and_no_linked_pulls`. The caption and picture said GitLab reports a linked pull request: false, `linked_pull_requests` stays empty (docs "GitLab as built", Planned). Card removed from the picture, sentence corrected. Comment box added (`a_comment_sends_the_body_and_answers_the_stored_note`) |
| `issues-azure-list` | fixed | Planned | `azure_tests.rs` `a_list_maps_fields_states_tags_and_assignee`; no Azure web test |
| `issues-azure-detail` | fixed | Planned | same linked-pull-request error as GitLab, card removed; Comment box added (`a_comment_sends_markdown_and_answers_the_stored_comment`) |
| `issues-forgejo-list` | fixed | Planned | `forgejo_tests.rs` `a_list_maps_fields_states_and_totals`; no Forgejo web test |
| `issues-forgejo-detail` | fixed | Planned | detail test above; Comment box added (`a_comment_sends_the_body_and_answers_the_stored_comment`). Its picture already drew no linked-pull card |

Unchanged and re-verified in these frames: scope from git remotes by matching host (docs scope bullets), no scope field in the connect dialog (`TrackerTokens.tsx` has none), rows show Open or Closed only, no comment count, no activity events (`IssueDetail.tsx` draws none), no "not planned" reason for these trackers (docs "Planned, not built" close reasons).

### Settings > Browser profiles, parity H10 (11 frames): fixed

False claim: "the Settings page for them is not built yet (parity H10)" and "the service has no rename call yet". Built: `web/src/features/settings/browser/BrowserProfiles.tsx` in the Code group after Worktrees (`SettingsPage.tsx`), rename in the service (`profiles.rs rename_browser_profile`, `RenameBrowserProfile` contract). Rename is a dialog ("Rename the profile Work?"), not the inline row the picture drew. Service tests: `rename_changes_the_stored_name_and_returns_it`, `a_profile_name_is_one_to_sixty_four_characters_for_create_and_rename`, `renaming_an_open_profile_keeps_it_in_use_and_the_folder_in_place` (`profiles.rs`); `a_named_profile_outlives_its_tab_and_holds_one_at_a_time`, `a_browser_profile_rename_is_person_only_and_updates_the_stored_name` (`crates/orbynd/tests/preview.rs`). All pictures: the action reads "Rename…" as in the app. The pictures were otherwise already as built (intro line, columns, "New" row, banner with Dismiss, toast "Cleared the profile Work.", dialog words).

| Frame | Verdict | Label | Web test named (`BrowserProfiles.test.tsx`) and note |
| --- | --- | --- | --- |
| `pb-h10-list` | fixed | Beta | "lists each profile with whether a tab has it open, and offers Rename, Clear and Delete" |
| `pb-h10-create` | fixed | Beta | "creates a profile with one write however fast Create is pressed, then lists it", "cancels a new profile without a write". The Profile choice on a new tab is drawn by `StartView.tsx` but no web test asserts it (said in the caption) |
| `pb-h10-create-invalid` | fixed | Beta | "shows the service's refusal of a bad name under the field, adds nothing and lets Create try again". Red outline is `aria-invalid` CSS, no colour test (said) |
| `pb-h10-rename` | fixed, **picture redrawn** | Beta | "renames a profile with one write on Save, then says so in a toast and the list", "closes an unchanged name without a write or a toast, and treats extra spaces as unchanged", "shows the service’s refusal of a bad name in the dialog, keeps the old name and lets Save try again". Inline field replaced by the dialog (copy of the clear-confirm frame's stage, asserted equal up to the table) |
| `pb-h10-clear-confirm` | fixed | Beta | "asks before clearing, with Cancel as the safe default, then clears once and says so in a toast" (`cancelFocus`, button "Clear profile") |
| `pb-h10-cleared` | fixed | Beta | same test (toast) |
| `pb-h10-delete-confirm` | fixed | Beta | "deletes only after confirming, and the profile leaves the list" |
| `pb-h10-empty` | fixed | Beta | "says there are no profiles yet, with New profile, rather than an empty table"; Profile-choice note as above |
| `pb-h10-in-use` | fixed | Beta | "shows the service's answer for a profile open in a tab as a banner above the list and removes nothing"; sentence "Close the tab using this profile first." is `profiles.rs:126` |
| `pb-h10-error` | fixed | Beta | "says the list could not be read, never an empty list, and reads again on Try again" |
| `pb-h10-list-narrow` | fixed | Beta to **Planned** (layout) | the one-row layout is a container query in `browserProfiles.css` (max-width 520px); no test measures a width (jsdom), so Planned for layout |

### Others (13 frames)

| Frame | Verdict | Evidence |
| --- | --- | --- |
| `x-term-ended` | fixed (caption) | the caption said the tab "offers a restart" and, two sentences later, that Restart is not built. App: "Ended" and Close tab only (`TerminalDrawerBody.tsx`; test "keeps the output of a process that ended and offers Close tab"); Restart not drawn, the picture marks it Planned |
| `t3gap-issues-phone` | fixed (caption) | "Engineering 4 builds the backend and Engineering 1 the interface this sprint" replaced by the built state and the phone test ("keeps one column on a phone and moves the tracker and filters into one Filters sheet", viewport 390 px). Comment count Planned re-verified (`IssueRows.tsx` draws none) |
| `t3gap-issue-closed-date-detail` | fixed (caption, picture) | the Closed row is built and tested (`IssueDetail.test.tsx` "shows Opened under the facts, and a Closed row with its date only for a closed issue that has one" and two siblings); "the page draws ... no box to comment" was false: Comment card added to the picture; activity events stay Planned |
| `panel-launcher-crew` | kept | `strip/launcher.tsx crewViewsItem`: disabled row, Planned pill, no submenu; `PanelHost.tabs.test.tsx` "shows Crew views in the launcher as Planned, before Open file…, and opens nothing" |
| `review-comments-pr` | kept | `ForgeComments.tsx` draws the author badge and a count badge only, no source name and no time; `ForgeComments.test.tsx` titles exist |
| `s-tasks`, `s-x-tasks-list` | kept | no control or text for running while the app is closed in `settings/scheduled-tasks/*`; `desktop` has no background runner (`git grep` for background, login item, autostart finds only the tray) |
| `provider-pi` | kept | `provider_list.rs` note "Pi speaks its own protocol, not ACP. Orbyn has no driver for it yet."; `provider_list/tests.rs` `assert!(!row(&found, "pi").openable)` |
| `unmanaged-thread-open`, `-narrow` | kept | `ComposerEngineGate.test.tsx` "says the one mode in the composer context row and its hover reason" asserts the Unmanaged word, the note and no `Permissions:` button for Kiro (`managed: false`); the No approvals pick is drawn only for Cursor ("reads No approvals (Cursor), cannot be opened, and says why") |
| `unmanaged-thread-first-action`, `-narrow` | kept | no first-action note row in the thread for an unmanaged engine (`git grep unmanaged` under `web/src` finds the composer, draft view and notice card only); the terminal-engine notice `driver/terminal.rs` is the only such row |
| `attention-answer` | kept | `TerminalAttention.test.tsx` "draws the engine, the terminal, the question and why, with Open terminal and Dismiss only" asserts no Answer here, Yes or No; `SilenceStrip.tsx` says so |

## Pictures changed

15 pictures: pb-h10 (9 pictures with rows: Rename…; rename redrawn as a dialog), issues-gitlab-detail and issues-azure-detail (Linked pull requests card removed, Comment card added), issues-forgejo-detail, issues-linear-detail and t3gap-issue-closed-date-detail (Comment card added), issues-linear-list and issues-linear-detail (header pill Planned to Beta).

## Not judged

- **Device family, 16 frames** (`device-launcher-disabled`, `-none`, `-running`, `-tabs`, `-menu`, `-narrow-panel`, `-panel-list-narrow`, `-platform-unavailable-ios`, `-platform-unavailable-both`, `-action-not-booted`, `-action-timeout`, `-action-too-large`, `-tool-versions-checking`, `-fold-working`, `-fold-unfolded-again`, `-fold-narrow`): all say "the service (Engineering 4) is not built ... built against a mock". That is stale: `crates/orbyn-core/src/devices/` (with tests) and `crates/orbynd/tests/devices.rs` exist, and the web has `DevicesPanel`, `DeviceTabs`, `DevicesToolsPreview`, `AgentDevice`, `FloatingDevice`, `SetupHub`. Their other claims (live screen, tools, Agent access, fold) have moved too, so this needs its own pass.
- 32 frames whose "not drawn" is descriptive, not a missing-feature claim, and that older notes cover by family: `engine-acp-*`, `acp-status-*`, `engine-picker-open-narrow`, `acp-detail`, `claude-path-*`, `cursor-thread-mode-picker-narrow`, `host-cursor-built-hidden*`, `tc-many`, `s-x-source-states`.
- `components.html` `terminal-input` ("Planned: terminal for commands you type"): the editor is built (`TerminalInput.tsx` mounted in `TerminalPanel.tsx`, nine test files), so the Planned label looks stale, but its other claims (syntax colours, completions, selection) were not checked.

## Not verified

- No app run; web tests use the web's mock service in jsdom, so "Beta" for Linear means drawn and tested against the mock, not run against the real reader. The tracker readers were tested against fake servers only (docs "Not verified").
- The state menu a GitLab detail may draw (docs say edits and state moves are built for GitHub and GitLab) was not compared with the GitLab detail picture.
- Pictures other than the ones listed were not changed and not re-viewed.
- The overlap, clip and outside scan ran at the frames' own height, not at an extra-tall height; findings are identical before and after.

## Checks

- Whole frame by eye: pb-h10-rename (Light), issues-gitlab-detail (Dark), issues-linear-detail (Dim), t3gap-issue-closed-date-detail (Light), pb-h10-list-narrow (Dark). 9 of the 15 changed pictures (pb-h10-list, -list-narrow, -rename; issues-gitlab/azure/forgejo/linear-detail; issues-linear-list; t3gap-issue-closed-date-detail) and x-term-ended shot in Light, Dark and Dim (30 renders, `tools/frame-pixels.mjs`, scratch copy with `<meta charset="utf-8">`); the other changed pictures were checked by the scan, not each viewed.
- Scan (`tools/frame-contrast-overlap.mjs`, 23 frames, 3 themes, before and after): min contrast 5.04 Light, 4.83 Dark, 5.08 Dim, identical before and after (the minimum is `pb-h10-clear-confirm: Clear profile`); 0 below 4.5; overlap, clip, outside and below findings identical before and after in all 138 runs; the injected-overlap proof is flagged (the scan sees). Measured-text counts differ by a few per frame (Rename… labels, the new dialog covering the page, the Comment card), no finding changed.
- `html.parser` balance of the whole page: 0 bad, 0 open before and after; each changed section balanced.
- Idempotence: second run "already applied"; the in-place result equals the scratch build byte for byte; 23 sections differ, nothing else but the two TOC words.
