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
