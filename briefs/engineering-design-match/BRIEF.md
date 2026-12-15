# Orbyn Engineering · Pass 617

Design reference for the rebuilt desktop workspace. These are illustrative states, not a release or verification record. Open [the gallery](../../artifacts/engineer-designs.html), select a frame, and switch Light, Dark or Dim. Replay restarts the active motion example. Reduce motion and the operating system preference both disable movement. Links simulate navigation without sending data or performing operations.

Regenerate with `python3 kit/build_eng.py` from the repository root. Edit the generator, `kit/engineering/` or [the tokens](../../tokens/orbyn-native-feel-tokens.json). The generator reads [the existing Orbyn mark](../../assets/engineering-logo/symbol-24.svg) unchanged. The same source writes this index, `ids.txt`, and the four focused galleries. No earlier pass or local scratch directory is required.

## Migration

The main gallery replaces the previous Engineering collection. The second volume now opens Work and preferences. Phase 0 opens Startup and recovery. Crew Designs and Crew Motion are focused views of the same current frames. Legacy anchors with no direct equivalent open the first current frame. Historical snapshots remain in Git.

| Retired structure | Current destination |
|---|---|
| Home, Welcome and New | first-run, chat-empty and warm |
| IDE with a docked session or file inspector | code-editor, code-split and code-terminal |
| Bot children, separate working shelf and duplicate run headers | chat-live, chat-approval and crew-activity |
| Eight-tab sidebar and standalone run pages | chat-plan, work-diff, crew-activity and preview-devices |
| Quick jump, tray and archive settings | launcher, tray and archive |
| Separate Crew setup, activity and status hubs | crew-team, crew-setup and inbox |
| Settings presets and specialist pages | preferences, project-settings and account |

## Interaction contract

Chat uses a 248 px sidebar and a 760 px reading measure. Code starts from a checkout and keeps its 44 px activity rail separate from its 252 px tool pane. The workspace owns its own draft, selection, open buffers, scroll and focus. Work replaces the session list. Narrow panes close first and return focus to their trigger on Escape. Use native controls and platform shortcuts in the client.

The project picker keeps Skills and Memory scoped to the chosen project. Account & usage holds Usage. Archived chats remain reachable from Chat. Focus view temporarily hides navigation and restores the saved sidebar setting on exit.

In chat-empty, the plus beside an empty project stays visible without hover. In code-editor, open settings.ts from Explorer and type immediately. Background refreshes leave focus alone. In preferences-access, the Connections & access group opens Providers first. Connections remains selectable and keeps its own direct route in the app.

Closing the main desktop window hides it. Quitting checks edited tabs in every checkout, including background sessions. Cancel keeps all buffers open. Save all checks revisions, stops on conflict and preserves unsaved work. Discard applies to the listed edits only. Ordinary browser tabs use the browser’s own leave-page warning.

Faces use a diamond, block, squircle, shield, hexagon and cloud for Chief of Staff, Builder, Designer, Reviewer, QA and Researcher. Motion is additional information. A visible selected face at 28 px or larger can scan, type or inspect after 400 ms. A handoff lasts 360 ms once per new event. Waiting, hidden, historical and reduced-motion states stay still. Keep compact faces at 16 or 24 px legible with static expressions and text. A successful result settles for 180 ms. Failure stays actionable without shaking or looping.

## Chat · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `chat-empty` | [New chat](../../artifacts/engineer-designs.html#chat-empty) | Show the new chat plus on an empty project without hover. Start with the composer ready. Team setup stays optional. |
| `chat-live` | [Live run](../../artifacts/engineer-designs.html#chat-live) | Open settings.ts:7 to focus Code at the linked location. A later click, typing or focus change takes priority. Expand the run for assignments. Typing reveals Queue alongside Stop. Thread menu → Details shows pull requests and Automations. Manage scheduled tasks opens Scheduled directly. Activity → Linked threads opens a side chat. In a standalone chat, Bring back, Delete and Close sit below the header. Bring back needs a used chat and an idle parent. Tools → Library opens saved items when available. Back to Tools restores the engine report. Menus inside a modal stay above its content and keep focus in that dialog. Import and export use sample data only. |
| `chat-solo` | [First message](../../artifacts/engineer-designs.html#chat-solo) | Dock the composer in 200 ms. Reveal the first reply once, then stream without animating individual words. |
| `chat-queued` | [Queued follow-up](../../artifacts/engineer-designs.html#chat-queued) | Editing a queued message must preserve the live run and the other drafts. |
| `chat-attachments` | [Attachments](../../artifacts/engineer-designs.html#chat-attachments) | Review a local file and the draft before sending. |
| `chat-approval` | [Mixed approvals](../../artifacts/engineer-designs.html#chat-approval) | Keep one decision in context. Only the two running assignments count as working. |
| `chat-history` | [Reading earlier messages](../../artifacts/engineer-designs.html#chat-history) | Preserve selection and scroll position. Only Jump to latest resumes following the live edge. |
| `chat-recovery` | [Interrupted send](../../artifacts/engineer-designs.html#chat-recovery) | Keep the draft and attachments. A connection failure leaves delivery uncertain. |
| `chat-restored` | [Connection restored](../../artifacts/engineer-designs.html#chat-restored) | Read current state before offering a retry. Never replay a sent message. |
| `chat-complete` | [Finished](../../artifacts/engineer-designs.html#chat-complete) | Show changed files and distinguish completion from verification. |
| `narrow-chat` | [Narrow conversation](../../artifacts/engineer-designs.html#narrow-chat) | Open the sidebar on demand. Queue and Stop stay reachable. |
| `windows` | [Windows title bar](../../artifacts/engineer-designs.html#windows) | Reserve space for system caption controls. Keep the mode switch in the title bar. |
| `chat-focus` | [Focus view](../../artifacts/engineer-designs.html#chat-focus) | Toggle Focus view or use ⌘⌥F / Ctrl+Alt+F. Restore the sidebar without changing its saved width. |
| `project-picker` | [Project picker](../../artifacts/engineer-designs.html#project-picker) | Select a project for Skills or Memory. Shift adds another project to the conversation filter. In a nested picker, selecting a value or pressing Escape returns focus to its field and keeps the parent open. |
| `chat-plan` | [Remember notifications](../../artifacts/engineer-designs.html#chat-plan) | Keep plan edits local until saved. Show prerequisites before handing work to Crew. |

## Run states · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `crew-handoff` | [Handoff](../../artifacts/engineer-designs.html#crew-handoff) | Builder glances toward Reviewer, who acknowledges once. Replay demonstrates a new transfer. |
| `crew-waiting` | [Waiting for you](../../artifacts/engineer-designs.html#crew-waiting) | No worker is running. Resolve the first of two scoped decisions. |
| `crew-stop` | [Stop failed](../../artifacts/engineer-designs.html#crew-stop) | State the remaining work and keep the failed stop visible until resolved. |
| `crew-cancelled` | [Stopped](../../artifacts/engineer-designs.html#crew-cancelled) | Keep partial changes available for review. Do not mark them verified. |
| `crew-verified` | [Verified](../../artifacts/engineer-designs.html#crew-verified) | Present actual successful checks separately from the result. |

## Code · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `code-empty` | [No folder](../../artifacts/engineer-designs.html#code-empty) | Open or clone a folder without creating a conversation. |
| `code-editor` | [Editor](../../artifacts/engineer-designs.html#code-editor) | Opening a file in Explorer puts the caret in the editor, ready to type. Use arrows, Home and End to navigate. Expand fixtures for 200 rows at a time, up to 1,000 of 1,206 shown. Filter to reach the rest. A + after the total marks a lower bound. Drag types.ts to tests or Checkout root, or use Rename or move. Refuse outside drags and moves with unsaved edits. Right-click a file for Open in an outside editor or Add to Chat. Both actions need an open chat on this checkout. Dropping on Chat also adds a removable path without sending unsaved text or the draft. The status bar and checkout picker follow external branch changes. |
| `code-search` | [Search and replace](../../artifacts/engineer-designs.html#code-search) | Inspect matches and the replacement diff before writing. |
| `code-git` | [Source Control](../../artifacts/engineer-designs.html#code-git) | Review the selected diff and stage or unstage a file. Keep pending edits in the tree. |
| `code-terminal` | [Terminal](../../artifacts/engineer-designs.html#code-terminal) | Open the checkout shell on demand. In the narrow terminal drawer, Add selection shares the Connected slot so the output stays in place. Watch only shows a checkmark in the Terminal menu. |
| `code-split` | [Split editors](../../artifacts/engineer-designs.html#code-split) | The second group opens on request. Collapse the split before clipping code. |
| `code-conflict` | [File conflict](../../artifacts/engineer-designs.html#code-conflict) | Compare disk and local versions before overwriting either. Explorer highlights conflicts with ! and strikes through deleted files marked D. |
| `code-stale` | [Checkout recovery](../../artifacts/engineer-designs.html#code-stale) | Show the update guidance only when the selected folder exists and the service returns no checkout revisions. Label missing and locked checkouts in the picker and disable entries without a revision. Keep unsaved edits when a folder moves. Offer Open replacement folder only after verifying the new checkout. |
| `code-dirty` | [Close dirty file](../../artifacts/engineer-designs.html#code-dirty) | Keep the tab open until the user chooses how to handle unsaved changes. |
| `code-quit` | [Quit with edits](../../artifacts/engineer-designs.html#code-quit) | Save all checks each revision. Discard needs an explicit choice. Cancel is focused by default. |
| `code-quit-failed` | [Quit blocked](../../artifacts/engineer-designs.html#code-quit-failed) | Leave the window open and list only unsaved files. Resolve disk conflicts in Code before retrying. |
| `code-readonly` | [Read-only root](../../artifacts/engineer-designs.html#code-readonly) | Explain the missing permission and keep file content available. |
| `code-disconnected` | [Disconnected shell](../../artifacts/engineer-designs.html#code-disconnected) | Reconnect without repeating the last command. In a terminal drawer up to 600 px wide, wrap the status and Reconnect below the tabs so both stay reachable. |
| `narrow-code` | [Narrow editor](../../artifacts/engineer-designs.html#narrow-code) | Keep code usable with the tree closed. Toggle the tree with the sidebar control. |

## Startup · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `first-run` | [Open a project](../../artifacts/engineer-designs.html#first-run) | Choose a folder or clone a repository to get started. |
| `trust` | [Trust Atlas?](../../artifacts/engineer-designs.html#trust) | Opening ~/Projects/Atlas allows project tools to run scripts and change files. Only trust code you know. |
| `sign-in` | [Connect your provider](../../artifacts/engineer-designs.html#sign-in) | Sign in through your browser to use this provider. Your project stays open. |
| `launch-slow` | [Restoring your workspace](../../artifacts/engineer-designs.html#launch-slow) | Waiting for the local service to respond… |
| `launch-error` | [The service didn’t start](../../artifacts/engineer-designs.html#launch-error) | The local service closed before Atlas could open. Your files are unchanged. |
| `restart` | [Restart the local service?](../../artifacts/engineer-designs.html#restart) | Active commands may stop. Your unsent drafts will be kept. |
| `missing-project` | [Atlas has moved](../../artifacts/engineer-designs.html#missing-project) | The previous folder is unavailable. Locate the project to restore its tabs. |
| `unknown-link` | [This link is unavailable](../../artifacts/engineer-designs.html#unknown-link) | The project may have moved, or you may no longer have access. |
| `narrow-start` | [Open a project](../../artifacts/engineer-designs.html#narrow-start) | Choose how to open your workspace. |
| `launch` | [Cold launch](../../artifacts/engineer-designs.html#launch) | Skip the mark on a fast launch. After 400 ms, fade it in for 140 ms. Show the actual stage after two seconds. |
| `warm` | [Warm return](../../artifacts/engineer-designs.html#warm) | Restore the previous workspace directly, without replaying a splash. |
| `clone` | [Clone repository](../../artifacts/engineer-designs.html#clone) | Confirm the destination before cloning. Resolve trust separately. |
| `switch-project` | [Switch projects](../../artifacts/engineer-designs.html#switch-project) | Preserve the active checkout and branch context across switches. |

## Crew · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `crew-team` | [Project Crew](../../artifacts/engineer-designs.html#crew-team) | Show configured roles and actual availability. Open Activity for project events. |
| `crew-bots` | [Bot identities](../../artifacts/engineer-designs.html#crew-bots) | Each role has its own silhouette. The selected worker can animate at 28 px or larger. Compact identities stay still. |
| `crew-setup` | [Set up your team](../../artifacts/engineer-designs.html#crew-setup) | Resolve unavailable roles when Team is selected. Solo stays available. |
| `crew-activity` | [Project activity](../../artifacts/engineer-designs.html#crew-activity) | Keep failed calls separate from the run outcome. Expand grouped reads for evidence. |
| `crew-continuity-fallback` | [Continuity](../../artifacts/engineer-designs.html#crew-continuity-fallback) | Open the supporting record from Activity and return to the same run. |
| `crew-workspaces-takeover` | [Workspace access](../../artifacts/engineer-designs.html#crew-workspaces-takeover) | Open the supporting record from Activity and return to the same run. |
| `crew-reality-compare` | [Compare evidence](../../artifacts/engineer-designs.html#crew-reality-compare) | Open the supporting record from Activity and return to the same run. |
| `crew-return-briefing` | [While you were away](../../artifacts/engineer-designs.html#crew-return-briefing) | Open the supporting record from Activity and return to the same run. |
| `crew-feature-health` | [Feature health](../../artifacts/engineer-designs.html#crew-feature-health) | Open the supporting record from Activity and return to the same run. |

## Work · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `inbox` | [Inbox](../../artifacts/engineer-designs.html#inbox) | Go directly to the request behind the count. Resolve one scoped item at a time. |
| `inbox-empty` | [You’re caught up](../../artifacts/engineer-designs.html#inbox-empty) | Keep the project filter and return path after the final decision. |
| `work-reviews` | [Keep notification preferences](../../artifacts/engineer-designs.html#work-reviews) | Inspect the change, checks and unresolved comments. Below 900 px, stack supporting details under the change with a divider and 16 px gutters. |
| `work-diff` | [Review changes](../../artifacts/engineer-designs.html#work-diff) | Inspect the file at reading width and keep feedback beside the relevant lines. |
| `work-review-failed` | [Checks unavailable](../../artifacts/engineer-designs.html#work-review-failed) | Retain the selected change while its status is unknown. |
| `work-issues` | [Reset on restart](../../artifacts/engineer-designs.html#work-issues) | Keep the issue description, discussion and next action together. |
| `work-issue-comment` | [Add a comment](../../artifacts/engineer-designs.html#work-issue-comment) | Keep the draft if posting fails. |
| `work-scheduled` | [Morning checks](../../artifacts/engineer-designs.html#work-scheduled) | Show the checkout, cadence and authority before allowing edits. |
| `work-schedule-edit` | [Edit schedule](../../artifacts/engineer-designs.html#work-schedule-edit) | Confirm the local time zone and permissions for unattended work. |
| `archive` | [Archived chats](../../artifacts/engineer-designs.html#archive) | Archive belongs to Chat. Restore a session without changing the current project. |

## Settings · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `preferences` | [General](../../artifacts/engineer-designs.html#preferences) | Inspect reveals the workspace behind Settings, including docked navigation. Escape or Cancel returns without changing colours. |
| `preferences-chat` | [Chat & Code](../../artifacts/engineer-designs.html#preferences-chat) | Search across six groups. Preserve edits and focus on return. |
| `preferences-projects` | [Projects](../../artifacts/engineer-designs.html#preferences-projects) | Search across six groups. Preserve edits and focus on return. |
| `preferences-crew` | [Crew & automation](../../artifacts/engineer-designs.html#preferences-crew) | Device notifications apply across projects. Turning them off keeps the five trigger choices. Only General requests permission. Recheck system access on return. Keep one Add a lesson action in the filter row when the list is empty. |
| `preferences-access` | [Connections & access](../../artifacts/engineer-designs.html#preferences-access) | Connections & access opens Providers. Select Connections to manage connected services. At 1440 px and above the provider table gets up to 920 px to keep Version visible. |
| `preferences-account` | [Account & usage](../../artifacts/engineer-designs.html#preferences-account) | Maintenance → Storage appears for All projects only. The default is 5 GB. Save accepts changed whole numbers from 1 to 500. |
| `preferences-unsaved` | [Save your changes?](../../artifacts/engineer-designs.html#preferences-unsaved) | Keep the current section open after a failed save or cancellation. |
| `project-settings` | [Atlas](../../artifacts/engineer-designs.html#project-settings) | Manage the active checkout separately from account defaults. |
| `account` | [Account and usage](../../artifacts/engineer-designs.html#account) | Show actual capacity and an actionable connection error near model selection. |

## Specialists · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `skills` | [Skills](../../artifacts/engineer-designs.html#skills) | Keep project scope, source and save destination visible while editing. |
| `memory` | [Memory](../../artifacts/engineer-designs.html#memory) | Keep project scope, source and save destination visible while editing. |
| `preview-devices` | [Devices](../../artifacts/engineer-designs.html#preview-devices) | Browser sizing is separate from device access. The device selector shares a 380 px toolbar with the dimensions, lock and Rotate. On narrower panels the selector wraps above them. |
| `preview` | [Phone preview](../../artifacts/engineer-designs.html#preview) | Show a read-only snapshot until the device grants control. |
| `launcher` | [Quick jump](../../artifacts/engineer-designs.html#launcher) | Resume a specific session, open a file or review a pending request without losing context. |
| `tray` | [Orbyn Engineering](../../artifacts/engineer-designs.html#tray) | Resume a specific session, open a file or review a pending request without losing context. |

## Futures · Pass 617

| Frame | View | Interaction |
|---|---|---|
| `crew-futures-entry` | [Explore consequences](../../artifacts/engineer-designs.html#crew-futures-entry) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-setup` | [Revise a project rule](../../artifacts/engineer-designs.html#crew-futures-setup) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-preview` | [Preview experiment](../../artifacts/engineer-designs.html#crew-futures-preview) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-paradox` | [Conflicting evidence](../../artifacts/engineer-designs.html#crew-futures-paradox) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-recorded` | [Recorded decision](../../artifacts/engineer-designs.html#crew-futures-recorded) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-history` | [Decision history](../../artifacts/engineer-designs.html#crew-futures-history) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-skills` | [Skill evidence](../../artifacts/engineer-designs.html#crew-futures-skills) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-rehearse` | [Rehearse the change](../../artifacts/engineer-designs.html#crew-futures-rehearse) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-combine` | [Compare approaches](../../artifacts/engineer-designs.html#crew-futures-combine) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-conflict` | [Conflicting project rules](../../artifacts/engineer-designs.html#crew-futures-conflict) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-stress` | [Stress test](../../artifacts/engineer-designs.html#crew-futures-stress) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-review` | [Review an experiment](../../artifacts/engineer-designs.html#crew-futures-review) | Compare consequences from the current plan. A preview never edits project files. |
| `crew-futures-narrow` | [Narrow decision](../../artifacts/engineer-designs.html#crew-futures-narrow) | Compare consequences from the current plan. A preview never edits project files. |
