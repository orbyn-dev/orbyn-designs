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

## Desktop quality review

The previous [merged gallery](https://github.com/orbyn-dev/orbyn-designs/blob/c64a2a10/artifacts/engineer-designs.html) provides the before state. These examples show the proposed changes. A gallery link simulates navigation. No preview approves a request, grants trust or writes a file.

| Area | Default | Constrained | Recovery |
|---|---|---|---|
| Chat | chat-live | chat-collapsed, narrow-chat | chat-recovery |
| Search chats | search-chats | search-narrow | search-empty |
| Decisions | inbox, inbox-project | inbox-narrow | inbox-retry, inbox-checking, inbox-resolved |
| Preview | panel-resize | panel-overlay | panel-recovery, panel-mismatch |
| Crew | crew-team | crew-setup-narrow | crew-evidence-missing |
| Code | code-editor | narrow-code | code-recent, code-diff-error |
| Preferences | preferences | settings-notice | preferences-unsaved |
| Data | skills, memory, account | usage-narrow | skills-retry, memory-denied |

Try the Files example with a draft. Select Inbox, change the scope to Atlas docs, inspect Morning checks, return to Inbox and choose Return to chat. The same Atlas textarea and reading position remain mounted. Confirming a request requires its current version. Checking and unavailable states keep uncertainty visible. Only requests requiring a decision contribute to the global count.

Use ⌘K or Ctrl+K to search, Enter to open the first match and Escape to restore the caller. Keep Find local to the document. Use the slim 48 px rail when collapsed. Use 28–32 px desktop targets with a 24 px minimum, and aim for 44 px on touch. In the file panel, drag the separator, use arrow keys with optional Shift or double-click to reset. The width cap reserves 360 px for reading and 8 px for separation. Resizing the window keeps the preferred width. The shared edge travels for 180 ms and reverses from its current position. Reduce motion changes layout immediately. Closing disables the pane immediately and restores focus. Keep edited files recoverable across closure.

## One conversation owner

New chat always starts a Chief of Staff session. Only Chief of Staff receives messages. The Chief of Staff face stays beside the composer before the first message and during the conversation. The saved model and effort in `chief-settings` match the new session. Keep drafting possible while configuration loads or fails. Keep Send unavailable until both values are known and offer a retry and Settings on failure. The historic `chat-solo` URL still shows first send. There is no mode chooser. Earlier side chats remain read-only. Ask Chief of Staff opens the parent draft with the record attached. No action starts a new side chat.

Open `crew-worker-record` from Activity to review the delegated task, evidence and parent. Ask Chief of Staff brings the review into `chat-chief-context` or `chat-chief-narrow`. Keep the existing parent draft intact, attach the worker and file as removable context and focus the composer. No action sends a message automatically. Worker faces show progress, handoffs and historical evidence only.

## Interaction contract

Chat uses a 260 px sidebar and a 760 px reading measure. Code starts from a checkout and keeps its 44 px activity rail separate from its 252 px tool pane. The workspace owns its own draft, selection, open buffers, scroll and focus. Inbox and Work keep the same navigation and project list. Narrow panes close first and return focus to their trigger on Escape. Use native controls and platform shortcuts in the client.

The project picker keeps Skills and Memory scoped to the chosen project. Account & usage holds Usage. Archived chats remain reachable from Chat. In the main window, View → Toggle Focus View follows Toggle Sidebar and uses the same command as Focus view in Search. It hides both optional panes in an active chat. It leaves viewers, Code and unavailable conversations alone. Exit Focus restores their saved state without changing OS full screen.

In chat-empty, the plus beside an empty project stays visible without hover. In code-editor, open settings.ts from Explorer and type immediately. Background refreshes leave focus alone. In preferences-access, the Connections & access group opens Providers first. Connections remains selectable and keeps its own direct route in the app.

Closing the main desktop window hides it. Quitting checks edited tabs in every checkout, including background sessions. Cancel keeps all buffers open. Save all checks revisions, stops on conflict and preserves unsaved work. Discard applies to the listed edits only. Ordinary browser tabs use the browser’s own leave-page warning.

Faces use a diamond, block, squircle, shield, hexagon and cloud for Chief of Staff, Builder, Designer, Reviewer, QA and Researcher. Motion is additional information. A visible selected face at 28 px or larger can scan, type or inspect after 400 ms. A handoff lasts 360 ms once per new event. Waiting, hidden, historical and reduced-motion states stay still. Keep compact faces at 16 or 24 px legible with static expressions and text. A successful result settles for 180 ms. Failure stays actionable without shaking or looping.

Reviews and Issues open the first matching record alongside a persistent 228–292 px queue from 1160 px. Preserve the query, filters, selection and scroll. Clear earlier controls as soon as a selection changes. Accept only the current host, tracker, project, item and request. Below 1160 px, Back restores the queue.

Keep 8 px between Inbox and Work. Highlight only the current destination. Align Archived chats, Updates, Account and Settings in one footer. The Crew shortcut opens one panel with keyboard-accessible tabs. A paused worker holds one still expression beside its status. Show the model before the limit and offer a safe recovery action.

In Code, select only the visible tool at 600 and 900 px transitions. Arrow keys move between open tabs. Home and End reach the ends. Keep distinguishing folder path endings visible. Source Control handles malformed or unavailable diffs locally with Retry and keeps the editor mounted.

## Reading and navigation safeguards

Keep the collapsed desktop rail 48 px wide beside the entire workspace, including a dirty editor. Search and Escape preserve draft text, editor changes and scroll. The Git menu keeps the repository picker available while its actions wait for branch and remote data.

For more than 80 entries, replace individual prompt ticks with one vertical range spanning every prompt, plus a bounded set of colored marks. A waiting decision takes priority over a failure in the same slot. Show the current position and prompt preview on hover or keyboard focus. The gallery demonstrates the revealed state with 5,000 prompts. Hide the map on coarse pointers.

In Search, align project names and paths with chat titles after the icon column. In a narrow new chat, show the model and effort on separate rows. An unset effort reads “Effort: Default”.

The Git menu opens immediately with disabled actions and “Checking branches…”. Focus stays on the menu until the first enabled action is available, then moves there. Arrows skip disabled items. Escape returns to the trigger and Tab closes the menu. A failed check shows “Git isn't available in this repository.”

Below 320 CSS px at high zoom, let the whole conversation scroll vertically in Chat and Reading. Reserve at least 192 px or 45% of the visible window height, whichever is greater, for the transcript area including its controls. Keep the full header, message links, file names and composer reachable by touch and keyboard. At the ends of the transcript, scrolling continues to the header or composer.

In Reviews, align the empty state and connection notices with the heading, at least 16 px from the list divider. Match this alignment in Issues. On desktop and phone, show “No open pull requests” on an empty Open tab. Reserve “No matching pull requests” for a search or filter. A failed request offers Retry instead.
