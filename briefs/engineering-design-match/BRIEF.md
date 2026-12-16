# Orbyn Engineering · Pass 619

Design reference for the rebuilt desktop workspace. These are illustrative states, not a release or verification record. Open [the gallery](../../artifacts/engineer-designs.html), select a frame, and switch Light, Dark or Dim. Replay restarts the active motion example. Reduce motion and the operating system preference both disable movement. Links simulate navigation without sending data or performing operations.

Regenerate with `python3 kit/build_eng.py` from the repository root. Edit the generator, `kit/engineering/` or [the tokens](../../tokens/orbyn-native-feel-tokens.json). The generator reads [the existing Orbyn mark](../../assets/engineering-logo/symbol-24.svg) unchanged. The same source writes this index, `ids.txt`, and the four focused galleries. No earlier pass or local scratch directory is required.

## Migration

The main gallery replaces the previous Engineering collection. The second volume opens Work, preferences, providers and usage. Phase 0 opens Startup and recovery. Crew Designs and Crew Motion are focused views of the same current frames. Legacy anchors with no direct equivalent open the first current frame. Historical snapshots remain in Git.

| Retired structure | Current destination |
|---|---|
| Home, Welcome and New | first-run, chat-empty and warm |
| IDE with a docked session or file inspector | code-editor, code-split and code-terminal |
| Bot children, separate working shelf and duplicate run headers | chat-live, chat-approval and crew-activity |
| Eight-tab sidebar and standalone run pages | chat-plan, work-diff, crew-activity and preview-devices |
| Quick jump, tray and archive settings | launcher, tray and archive |
| Separate Crew setup, activity and status hubs | crew-team, crew-setup and inbox |
| Settings presets and specialist pages | preferences, project-settings and account |

## Pass 619 · Bot-motion reconciliation and Team connection states

Focused reconciliation after W7 implemented Pass 618 against the frames. The design remains the source of truth; the app slice follows from this pass (W7 evidence: bot-motion-round1.md).

| Item | Decision | Frames / tokens | App follow-up |
|---|---|---|---|
| Reading lean | 2° subtle and 4° expressive; 2 px shift toward the work; static alternative holds the 4° expressive lean | reading token; motion CSS `--rx-lean`; reading card | Current app gives 2° × 1.45 = 2.9° and 2.9 px. Set expressive reading lean to 4° and 2 px. |
| Expressive halo | One halo opacity step 1 → 0.55 → 1, opacity only, on assigned, reading, building, waiting, handoff-recipient and verified; none on failure or the handoff sender | `haloStep` per reaction; motion CSS; visible halo on motion cards | Matches W7 implementation. No change. |
| Waiting durable pose | Attentive pose raises and widens the eyes 2 px; the glance adds 2.5 px; static glance holds 4.5 px | waiting token; `rx-waiting`; `alt-glance`; durable waiting class | Matches W7. No change. |
| Failure static alternative | Durable X-eyed failed face stays still; a lost-connection row keeps its last-known face (not X-eyed) and the connection row carries recovery | failure token; `face(failed=True)`; `bot-motion-failure` | Matches W7. No change. |
| Handoff direction | Sender glances right in a horizontal lane and down in the vertical thread strip; recipient perks up; both faces visible only | handoff token; `rx-handoff-send-down`; vertical strip card in `bot-motion-handoff` | Add a direction for handoff (down in the strip) and a downward sender keyframe; keep right in lanes. |
| Team tab lost connection | New frames `crew-team-offline` and `crew-team-disconnected`. Offline keeps “Offline · Reconnect to refresh sessions”, shows last activity from 10:41 and has no button (the online event refreshes automatically). Disconnected says “Disconnected”, “Can’t reach the Orbyn service”, last activity from 10:41, and offers Check again (checkConnectionNow). Unavailable keeps Retry; Refreshing has no action. Role pills: Offline and Status unavailable use waiting tone; Disconnected uses failed tone; Refreshing uses working tone. | `crew-team-offline`, `crew-team-disconnected` (Run states; also in Crew Motion); `bot-motion-failure` | Add the secondary “Showing last activity from 10:41.” / “Can’t reach the Orbyn service.” copy; map offline and unavailable role pills to waiting in botStatusTone; offline keeps no Check again button; keep Check again for service-down; update the trigger tests. |

### Provider readiness in the chat picker and Crew setup (Pass 619 addition)

W2 landed two placements that reuse the shared readiness record. Six frames track them with the same copy and states as provider-readiness-* and the existing picker and Crew setup designs:

| Surface | Frames | States |
|---|---|---|
| Chat model picker | `picker-readiness`, `picker-readiness-recheck`, `picker-readiness-narrow` | Engine group readiness: first failing stage (`Not ready · signed in`, `Not ready · models available`), sentence, fix hint and Recheck; native session Unknown (`Ready · session unverified` + “Orbyn has not confirmed a session start for this profile yet.” + Recheck); normal model list below a ready/unverified group; Recheck busy; failed Recheck keeps the last record; 300 px narrow picker. |
| Crew setup (Team setup) | `crew-setup-readiness`, `crew-setup-readiness-recheck`, `crew-setup-readiness-narrow` | One row per unique enabled role provider that needs attention, above the role table: `Claude SDK · not ready (models available)` + refresh hint, `DeepSeek Harness · not ready (runtime installed)` + Repair Orbyn hint, `Codex · session start unverified`; two roles on Claude SDK share one row; a ready OpenCode provider adds no row; Recheck busy; failed Recheck keeps the last record; narrow rows stack above role cards. |

**Decisions.** Readiness rows use the existing `eh-gap` treatment (title, sentence, hint, Recheck) inside the model-picker group and above the Crew setup role table; they appear only where an existing picker gap does not already cover the engine, and never replace a ready engine’s models. A native session start that is Unknown is shown as **Ready · session unverified**, never as not ready and never as confirmed. One probe per engine is shared by the picker, Crew setup and Settings; late answers for an older generation are discarded. The composer’s selected model matches the picker selection. In the narrow picker (300 px) chips scroll sideways and rows wrap with Recheck reachable; narrow Team setup stacks rows above role cards with one vertical scroll owner.

**App follow-ups for W2.** (1) On a failed Recheck, keep the last known row and show “Couldn’t recheck. Showing the last record from 11:58.” with Recheck available; `ModelReadiness` and `CrewSetupReadiness` currently return null when `error` is set, which silently drops the warning. (2) Give the busy Recheck a visible spinner/label next to `aria-busy`; the current button only dims. (3) Allow readiness rows to wrap the Recheck under the text where the narrow picker or long provider names would squeeze it (the design wraps at ≤520 px).

Cross-links were added from `provider-readiness-shared` to `picker-readiness` and `crew-setup-readiness`.

Inspect the reactions in [Crew Motion](../../artifacts/crew-motion.html#bot-motion-assigned) and the Team states in [Crew Designs](../../artifacts/crew-designs.html#crew-team-offline). All frames support Light, Dark and Dim; motion frames support Replay and Reduce motion; `bot-motion-controls` and `bot-motion-spec` carry the reconciled durable poses and halo rules. The 66 frames added in Pass 618 keep their ids.

## Pass 618 · Provider settings, usage, Crew sessions and bot motion

Pass 618 adds 66 tracked frames and keeps every existing frame id stable. The frames were designed before the matching app UI: provider settings and readiness, the four usage readings, the Crew session experience and bot reactions. Every new frame supports Light, Dark and Dim; narrow frames use the 420 px app; motion frames support Replay and Reduce motion.

| Surface | Frames | Where to inspect |
|---|---|---|
| Providers | providers-index, provider-deepseek, provider-deepseek-repair, provider-antigravity, provider-codex, provider-claude, provider-pi, provider-opencode, provider-connection-binding, provider-behavior, provider-behavior-variant, provider-antigravity-behavior, provider-config, provider-config-conflict, provider-usage, provider-unknown, provider-readiness-states, provider-readiness-shared, provider-narrow | [Providers gallery](../../artifacts/engineer-designs-2.html#providers-index) |
| Usage | usage-overview, usage-session, chat-context-usage, usage-cost, usage-limits, usage-limits-providers, usage-billing, usage-coverage, usage-loading, usage-error, usage-overview-narrow | [Usage gallery](../../artifacts/engineer-designs-2.html#usage-overview) |
| Crew sessions | crew-direct-empty, crew-direct-draft, crew-direct-quote, crew-direct-offline, crew-direct-stopped, crew-direct-narrow, crew-todos-collapsed, crew-todos-expanded, crew-todos-empty, crew-todos-complete, session-panel, session-panel-ten, session-panel-narrow, shared-task, shared-task-states, background-jobs, verification-evidence, crew-monitoring, crew-recovery, crew-deliverables, crew-context, crew-compaction, crew-toolcalls, session-search, crew-outline, crew-history, crew-timeline | [Crew Designs](../../artifacts/crew-designs.html#crew-direct-empty) |
| Bot motion | bot-motion-assigned, bot-motion-reading, bot-motion-building, bot-motion-waiting, bot-motion-handoff, bot-motion-verified, bot-motion-failure, bot-motion-controls, bot-motion-spec | [Crew Motion](../../artifacts/crew-motion.html#bot-motion-assigned) |

### Provider settings and readiness

Settings → Providers → selected harness has six areas: Runtime, Connections, Models, Behavior, Config and Usage. The left navigation lists the six priority harnesses and the truthful limited adapter. Readiness separates installed, reachable, authenticated, model available and able to start a session, then lists role capabilities (follow-up, steer, stop, resume, skills). The first failing step is named; later steps read Not checked. Locate executable appears only for external providers; DeepSeek Harness is bundled and offers Repair Orbyn only. Codex shows advertised effort values without a hard-coded Medium override; Claude Code keeps prompt modifiers separate from native effort and names its login, backend and resolved model; Pi keeps provider and model paired and preserves Off, Minimal and per-model exclusions; OpenCode covers multiple accounts, per-account controls and prices, explicit credential binding and custom variants; Antigravity shows installed-but-unusable and effort scoped to the model with Unconfirmed readback; the custom adapter claims only declared capabilities. One readiness record is shared by Settings, Crew setup and the chat picker.

### Usage and the four readings

The composer meter is current context occupancy; session usage is cumulative; Limits is remaining quota with a reporting window and reset time; Account billing is the provider’s own statement over its own window. Usage uses Tokens, Cost, Limits and Account billing tabs. Cost prefers a request-reported charge, otherwise a versioned rate card; zero charge differs from missing pricing; unpriced requests are separate; currencies are never combined. Account billing compares local records with a separately authorized organization connection: unmatched external use, delayed data and overlapping sources stay separate and are never added to local estimates or allocated to a bot. Coverage names partial history, unknown splits and unavailable attribution. Existing `usage-narrow` stays as the compact row example.

### Crew sessions

The Chief conversation and each bot conversation are independent panes with separate drafts, scroll, selection and busy states. Opening a bot exposes the recipient selector before typing: Message U2 directly or Ask Chief about U2. With both drafts empty the Chief pane shows a disabled Send and the U2 pane shows Stop U2. Steer, Queue and Continue appear with explicit labels; parked queue items can be edited or removed without starting a run; a stopped bot never redirects to a replacement attempt. To-dos sit above the composer: no items reserve no space; ten items start collapsed as 3 complete · 1 in progress · 6 pending; expanding keeps source order and a second active task updates both rows and the summary. The thread-scoped session panel shows Environment, Workers, Shared tasks and Background jobs in that order: 3 workers, 8 tasks and 12 jobs fold by lowest hidden weight first (Shared tasks then Background jobs), while ten items do not fold. Shared task detail separates brief, planned and actual owner, scope, checks, observed results and blockers; Ready until dispatch confirmed and Completed · Verification unknown are explicit. Monitoring keeps routine recovery in Activity and shows one concise Chief message for a stuck task; recovery cards preserve last durable progress and unsent drafts; explicit deliverables flag changed or missing files; context rows use Available, Included by Orbyn, Confirmed by provider and Unknown; compaction distinguishes committed, unavailable and cancelled; grouped calls count one Read + two Greps + one Glob as four; search, outline, history boundary and timeline reports are separate surfaces.

### Bot motion

Seven proposed reactions keep every bot’s existing shape, colour, eyes and personality. `assigned` (320 ms, once per new assignment), `reading` (600 ms, head lean and two eye scans, settle, no restart per tool event), `building` (480 ms, two dips, phase change only), `waiting` (350 ms, one upward glance, approval and action stay visible), `handoff` (420 ms, both faces visible, layout and scroll preserved), `verified` (450 ms, one hop with smiling eyes, once per verified result, checklist alone insufficient) and `failure` (180 ms quiet settle with a specific recovery action, no celebration, flashing or distress). Subtle, Expressive and Off remain; reduced motion wins and every reaction has a static alternative. Dedupe is event + attempt; timers stop in hidden panes; transforms stay inside fixed slots with zero layout shift; small icons stay static. `bot-motion-spec` maps the current app durations (focus 320 ms, look-up 700 ms timer, send/receive 360 ms, success 180 ms) to the proposed reactions; the existing Run states frames remain the durable-state illustrations.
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

New chat always starts a Chief of Staff session and the main composer defaults to the Chief. Opening a bot gives that bot its own conversation pane with a visible recipient selector: Message U2 directly or Ask Chief about U2. Direct messages stay in the bot’s conversation and do not wake the Chief; the Chief keeps coordination, leases and the shared plan. The Chief of Staff face stays beside the composer before the first message and during the conversation. The saved model and effort in `chief-settings` match the new session. Keep drafting possible while configuration loads or fails. Keep Send unavailable until both values are known and offer a retry and Settings on failure. The historic `chat-solo` URL still shows first send. There is no mode chooser. Earlier side chats remain read-only. Ask Chief of Staff opens the parent draft with the record attached. No action starts a new side chat.

Open `crew-worker-record` from Activity to review the delegated task, evidence and parent. Ask Chief of Staff brings the review into `chat-chief-context` or `chat-chief-narrow`. Keep the existing parent draft intact, attach the worker and file as removable context and focus the composer. No action sends a message automatically. Worker faces show progress, handoffs, direct-conversation presence and historical evidence; reactions follow the Bot motion spec.

## Interaction contract

Chat uses a 260 px sidebar and a 760 px reading measure. Code starts from a checkout and keeps its 44 px activity rail separate from its 252 px tool pane. The workspace owns its own draft, selection, open buffers, scroll and focus. Inbox and Work keep the same navigation and project list. Narrow panes close first and return focus to their trigger on Escape. Use native controls and platform shortcuts in the client.

The project picker keeps Skills and Memory scoped to the chosen project. Account & usage holds Usage. Archived chats remain reachable from Chat. In the main window, View → Toggle Focus View follows Toggle Sidebar and uses the same command as Focus view in Search. It hides both optional panes in an active chat. It leaves viewers, Code and unavailable conversations alone. Exit Focus restores their saved state without changing OS full screen.

In chat-empty, the plus beside an empty project stays visible without hover. In code-editor, open settings.ts from Explorer and type immediately. Background refreshes leave focus alone. In preferences-access, the Connections & access group opens Providers first. Connections remains selectable and keeps its own direct route in the app.

Closing the main desktop window hides it. Quitting checks edited tabs in every checkout, including background sessions. Cancel keeps all buffers open. Save all checks revisions, stops on conflict and preserves unsaved work. Discard applies to the listed edits only. Ordinary browser tabs use the browser’s own leave-page warning.

Faces use a diamond, block, squircle, shield, hexagon and cloud for Chief of Staff, Builder, Designer, Reviewer, QA and Researcher. Motion is additional information. A visible selected face at 28 px or larger can scan, type or inspect after 400 ms. In the existing Run states frames a handoff lasts 360 ms once per new event and a result settles for 180 ms; the Bot motion reactions set handoff at 420 ms and verified success at 450 ms. Pass 619 aligns durable poses with the app: waiting eyes are raised 2 px and widened, failed faces are X-eyed, reading leans 2° (4° expressive), expressive adds one halo opacity step, and handoff glances right in a lane or down in the vertical strip. Waiting, hidden, historical and reduced-motion states stay still. Keep compact faces at 16 or 24 px legible with static expressions and text. Failure stays actionable without shaking or looping.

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

## Chat · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `chat-empty` | [New chat](../../artifacts/engineer-designs.html#chat-empty) | Show the new chat plus on an empty project without hover. Start with the composer ready. Every new chat starts a Chief of Staff session. |
| `chat-chief-loading` | [Loading Chief of Staff](../../artifacts/engineer-designs.html#chat-chief-loading) | The draft remains editable. Wait for the configured model and effort before sending. |
| `chat-chief-unavailable` | [Chief of Staff settings unavailable](../../artifacts/engineer-designs.html#chat-chief-unavailable) | Keep the draft, offer Retry and Settings, and never substitute another model. |
| `chat-live` | [Live run](../../artifacts/engineer-designs.html#chat-live) | Open settings.ts:7 to focus Code at the linked location. A later click, typing or focus change takes priority. Expand the run for assignments. Typing reveals Queue alongside Stop. Thread menu → Details shows pull requests and Automations. Manage scheduled tasks opens Scheduled directly. Activity → Linked threads opens a read-only side record. Ask Chief of Staff attaches it to the parent draft. In a standalone chat, Bring back, Delete and Close sit below the header. Bring back needs a used chat and an idle parent. Tools → Library opens saved items when available. Back to Tools restores the engine report. Menus inside a modal stay above its content and keep focus in that dialog. Import and export use sample data only. |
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
| `chat-focus` | [Focus view](../../artifacts/engineer-designs.html#chat-focus) | Toggle Focus view or use ⌘⌥F / Ctrl+Alt+F. Hide both optional panes. Exit restores the previous view and width. |
| `chat-chief-context` | [Ask Chief of Staff](../../artifacts/engineer-designs.html#chat-chief-context) | Restore the parent session and draft. Remove the review context independently. No message is sent on navigation. |
| `chat-chief-narrow` | [Ask Chief of Staff](../../artifacts/engineer-designs.html#chat-chief-narrow) | Restore the parent session and draft. Remove the review context independently. No message is sent on navigation. |
| `chat-side-context` | [Ask about a previous side chat](../../artifacts/engineer-designs.html#chat-side-context) | Open a read-only side record through Details. The question belongs in its parent chat. |
| `project-picker` | [Project picker](../../artifacts/engineer-designs.html#project-picker) | Select a project for Skills or Memory. Shift adds another project to the conversation filter. In a nested picker, selecting a value or pressing Escape returns focus to its field and keeps the parent open. |
| `chat-plan` | [Remember notifications](../../artifacts/engineer-designs.html#chat-plan) | Keep plan edits local until saved. Show prerequisites before handing work to Crew. |
| `picker-readiness` | [Model picker · Provider readiness](../../artifacts/engineer-designs.html#picker-readiness) | Chat model picker with shared readiness: each engine group names the first failing stage, its sentence, the fix hint and Recheck. A native session start that is Unknown reads “Ready · session unverified” with its sentence and Recheck; a fully ready engine keeps the normal model list. Readiness rows appear only where no existing picker gap already covers the engine (missing program, signed-out ACP, host state); they never replace the model rows of a ready engine. Light, Dark and Dim; narrow in picker-readiness-narrow. |
| `picker-readiness-recheck` | [Model picker · Recheck and recheck error](../../artifacts/engineer-designs.html#picker-readiness-recheck) | Recheck states in the picker. One probe in flight per engine keeps the row and shows the busy, disabled Recheck; a failed Recheck keeps the last known row and adds “Couldn’t recheck. Showing the last record from 11:58.” with Recheck available again. On success the row updates or disappears and the models become the normal list; late answers for an older generation are discarded. The cache and in-flight probe are shared with Crew setup and Settings. App follow-up: ModelReadiness currently returns null on an error, which would silently drop the warning; keep the last record and show the error line. |
| `picker-readiness-narrow` | [Model picker · readiness narrow](../../artifacts/engineer-designs.html#picker-readiness-narrow) | Narrow picker (300 px inside the narrow app): chips scroll sideways, titles and hints wrap, Recheck stays reachable and nothing scrolls sideways. The selected model matches the composer. Same readiness rows and copy as the desktop picker. |
| `chat-unscoped` | [Chat without a project](../../artifacts/engineer-designs.html#chat-unscoped) | The prompt stays first. Choose a folder before granting file access. |
| `chat-draft-narrow` | [New chat · narrow controls](../../artifacts/engineer-designs.html#chat-draft-narrow) | Show the model name alone, then the selected effort on its own row. Keep both controls available. |
| `chat-collapsed` | [Collapsed sidebar](../../artifacts/engineer-designs.html#chat-collapsed) | Keep all 48 pixels of the shortcut rail clear of the unsaved file. Search returns to the same draft. |
| `search-chats` | [Search chats](../../artifacts/engineer-designs.html#search-chats) | Type to filter. Enter opens the first match. Escape restores the control that opened Search chats. |
| `search-empty` | [Search chats · no results](../../artifacts/engineer-designs.html#search-empty) | Type to filter. Enter opens the first match. Escape restores the control that opened Search chats. |
| `search-narrow` | [Search chats · narrow](../../artifacts/engineer-designs.html#search-narrow) | Type to filter. Enter opens the first match. Escape restores the control that opened Search chats. |
| `chat-long-prompts` | [Long chat · prompt navigation](../../artifacts/engineer-designs.html#chat-long-prompts) | The right edge reveals one vertical control for every prompt. Use the arrow keys to move one prompt at a time. |
| `chat-git-checking` | [Git · checking repository](../../artifacts/engineer-designs.html#chat-git-checking) | The repository picker stays available while Git checks branches and remotes. Wait for a response before enabling actions. |

## Run states · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `crew-handoff` | [Handoff](../../artifacts/engineer-designs.html#crew-handoff) | Builder glances toward Reviewer, who acknowledges once. Replay demonstrates a new transfer. |
| `crew-waiting` | [Waiting for you](../../artifacts/engineer-designs.html#crew-waiting) | No worker is running. Resolve the first of two scoped decisions. |
| `crew-quota` | [Model limit reached](../../artifacts/engineer-designs.html#crew-quota) | Keep one still face and no active typing. Name the model and show the next safe action. |
| `crew-stop` | [Stop failed](../../artifacts/engineer-designs.html#crew-stop) | State the remaining work and keep the failed stop visible until resolved. |
| `crew-cancelled` | [Stopped](../../artifacts/engineer-designs.html#crew-cancelled) | Keep partial changes available for review. Do not mark them verified. |
| `crew-verified` | [Verified](../../artifacts/engineer-designs.html#crew-verified) | Present actual successful checks separately from the result. |
| `crew-team-offline` | [Project Crew · Offline](../../artifacts/engineer-designs.html#crew-team-offline) | Project Crew → Team tab while the device is offline: reviewed copy keeps “Offline · Reconnect to refresh sessions”, shows last activity from 10:41 and offers no button because sessions refresh when the device reconnects. Role cards use an Offline waiting pill and responsibility text instead of stale Working labels. Last-known faces keep their durable face and settle once, then still; reduced motion keeps them still. Light, Dark and Dim. |
| `crew-team-disconnected` | [Project Crew · Disconnected](../../artifacts/engineer-designs.html#crew-team-disconnected) | Project Crew → Team tab when the service does not answer: reviewed copy names Disconnected, explains “Can’t reach the Orbyn service”, shows last activity from 10:41 and offers Check again. Offline has no button; unavailable sessions keep Retry. Last-known faces settle once and are never X-eyed; role-card faces stay static; reduced motion keeps them still. Light, Dark and Dim. |

## Panels · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `panel-crew` | [Crew panel](../../artifacts/engineer-designs.html#panel-crew) | The Crew shortcut opens one panel. Switch sections with arrow keys or Home and End. |
| `panel-resize` | [Resize files](../../artifacts/engineer-designs.html#panel-resize) | Drag the edge or use arrows and Shift. Double-click to reset. Escape closes and resets maximization. Files reopens with the saved width and draft. |
| `panel-maximized` | [Files · maximized](../../artifacts/engineer-designs.html#panel-maximized) | Drag the edge or use arrows and Shift. Double-click to reset. Escape closes and resets maximization. Files reopens with the saved width and draft. |
| `panel-overlay` | [Files · overlay](../../artifacts/engineer-designs.html#panel-overlay) | Drag the edge or use arrows and Shift. Double-click to reset. Escape closes and resets maximization. Files reopens with the saved width and draft. |
| `panel-recovery` | [Files · retry](../../artifacts/engineer-designs.html#panel-recovery) | Drag the edge or use arrows and Shift. Double-click to reset. Escape closes and resets maximization. Files reopens with the saved width and draft. |
| `panel-closed` | [Files closed](../../artifacts/engineer-designs.html#panel-closed) | Drag the edge or use arrows and Shift. Double-click to reset. Escape closes and resets maximization. Files reopens with the saved width and draft. |
| `panel-mismatch` | [Pinned preview](../../artifacts/engineer-designs.html#panel-mismatch) | Drag the edge or use arrows and Shift. Double-click to reset. Escape closes and resets maximization. Files reopens with the saved width and draft. |

## Code · Pass 619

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
| `code-recent` | [Recent folders](../../artifacts/engineer-designs.html#code-recent) | Retain the editor and isolate failures to the active tool. Use distinguishing checkout names. |
| `code-diff-error` | [Source Control](../../artifacts/engineer-designs.html#code-diff-error) | Retain the editor and isolate failures to the active tool. Use distinguishing checkout names. |
| `code-diff-states` | [Changes](../../artifacts/engineer-designs.html#code-diff-states) | Retain the editor and isolate failures to the active tool. Use distinguishing checkout names. |

## Startup · Pass 619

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

## Crew · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `crew-team` | [Project Crew](../../artifacts/engineer-designs.html#crew-team) | Show configured roles and actual availability. Open Activity for project events. |
| `crew-worker-record` | [Reviewer · settings.ts](../../artifacts/engineer-designs.html#crew-worker-record) | Delegated work is read-only. Ask Chief of Staff returns to the parent draft with this review attached. |
| `crew-bots` | [Bot identities](../../artifacts/engineer-designs.html#crew-bots) | Each role has its own silhouette. The selected worker can animate at 28 px or larger. Compact identities stay still. |
| `crew-setup` | [Set up your team](../../artifacts/engineer-designs.html#crew-setup) | Chief of Staff coordinates the available roles. A missing worker does not block a new chat. |
| `crew-activity` | [Project activity](../../artifacts/engineer-designs.html#crew-activity) | Keep failed calls separate from the run outcome. Expand grouped reads for evidence. |
| `crew-continuity-fallback` | [Continuity](../../artifacts/engineer-designs.html#crew-continuity-fallback) | Open the supporting record from Activity and return to the same run. |
| `crew-workspaces-takeover` | [Workspace access](../../artifacts/engineer-designs.html#crew-workspaces-takeover) | Open the supporting record from Activity and return to the same run. |
| `crew-reality-compare` | [Compare evidence](../../artifacts/engineer-designs.html#crew-reality-compare) | Open the supporting record from Activity and return to the same run. |
| `crew-return-briefing` | [While you were away](../../artifacts/engineer-designs.html#crew-return-briefing) | Open the supporting record from Activity and return to the same run. |
| `crew-feature-health` | [Feature health](../../artifacts/engineer-designs.html#crew-feature-health) | Open the supporting record from Activity and return to the same run. |
| `crew-setup-readiness` | [Team setup · Provider readiness](../../artifacts/engineer-designs.html#crew-setup-readiness) | Crew setup (Team setup) readiness rows from the same shared record: one row per unique enabled role provider that needs attention, above the role table. Claude SDK (models available), DeepSeek Harness (runtime installed → Repair Orbyn) and Codex (session start unverified) name the first failing stage, sentence, fix hint and Recheck. Reviewer shares Claude SDK’s single row; OpenCode is fully ready and adds no row. Copy matches the picker and provider-readiness-*. Light, Dark and Dim; narrow in crew-setup-readiness-narrow. |
| `crew-setup-readiness-recheck` | [Team setup · Recheck and recheck error](../../artifacts/engineer-designs.html#crew-setup-readiness-recheck) | Crew setup recheck states: one provider’s Recheck is busy (row kept, one probe in flight); a failed Recheck keeps the last record with the error line and Recheck available again; another row stays unchanged. Success removes the row; a fully ready provider adds no row. Cache and in-flight probe are shared with the picker and Settings. App follow-up: keep the last record and error line instead of returning null on error. |
| `crew-setup-readiness-narrow` | [Team setup · readiness narrow](../../artifacts/engineer-designs.html#crew-setup-readiness-narrow) | Narrow Team setup: readiness rows stack above the role cards; titles and hints wrap, Recheck stays reachable, and one vertical scroll owner keeps the page and role edits in place. Role cards reuse the narrow Crew setup pattern. Light, Dark and Dim. |

## Settings · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `chief-settings` | [Chief of Staff](../../artifacts/engineer-designs.html#chief-settings) | New sessions inherit the saved model and effort together. Preserve the draft while loading. |
| `preferences` | [General](../../artifacts/engineer-designs.html#preferences) | Inspect reveals the workspace behind Settings, including docked navigation. Escape or Cancel returns without changing colours. |
| `preferences-chat` | [Chat & Code](../../artifacts/engineer-designs.html#preferences-chat) | Search across six groups. Preserve edits and focus on return. |
| `preferences-projects` | [Projects](../../artifacts/engineer-designs.html#preferences-projects) | Search across six groups. Preserve edits and focus on return. |
| `preferences-crew` | [Crew & automation](../../artifacts/engineer-designs.html#preferences-crew) | Device notifications apply across projects. Turning them off keeps the five trigger choices. Only General requests permission. Recheck system access on return. Keep one Add a lesson action in the filter row when the list is empty. |
| `preferences-access` | [Connections & access](../../artifacts/engineer-designs.html#preferences-access) | Connections & access opens Providers. Select Connections to manage connected services. At 1440 px and above the provider table gets up to 920 px to keep Version visible. |
| `preferences-account` | [Account & usage](../../artifacts/engineer-designs.html#preferences-account) | Maintenance → Storage appears for All projects only. The default is 5 GB. Save accepts changed whole numbers from 1 to 500. |
| `preferences-unsaved` | [Save your changes?](../../artifacts/engineer-designs.html#preferences-unsaved) | Keep the current section open after a failed save or cancellation. |
| `project-settings` | [Atlas](../../artifacts/engineer-designs.html#project-settings) | Manage the active checkout separately from account defaults. |
| `account` | [Account and usage](../../artifacts/engineer-designs.html#account) | Show actual capacity and an actionable connection error near model selection. |

## Work · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `work-reviews` | [Keep notification preferences](../../artifacts/engineer-designs.html#work-reviews) | Inspect the change, checks and unresolved comments. Below 900 px, stack supporting details under the change with a divider and 16 px gutters. |
| `work-diff` | [Review changes](../../artifacts/engineer-designs.html#work-diff) | Inspect the file at reading width and keep feedback beside the relevant lines. |
| `work-review-failed` | [Checks unavailable](../../artifacts/engineer-designs.html#work-review-failed) | Retain the selected change while its status is unknown. |
| `work-issues` | [Reset on restart](../../artifacts/engineer-designs.html#work-issues) | At 1160 px and up, show the first matching issue beside the queue. Preserve filter and scroll on selection. |
| `work-issue-comment` | [Add a comment](../../artifacts/engineer-designs.html#work-issue-comment) | Keep the draft if posting fails. |
| `work-reviews-next` | [Retry sync](../../artifacts/engineer-designs.html#work-reviews-next) | Replace the selected record in place. Ignore late responses from earlier selections. |
| `work-reviews-loading` | [Reviews · Loading](../../artifacts/engineer-designs.html#work-reviews-loading) | Remove old content and actions immediately when selecting another row. |
| `work-reviews-list` | [Reviews · List](../../artifacts/engineer-designs.html#work-reviews-list) | Below 1160 px, keep one pane open. Back restores the query and scroll. |
| `work-reviews-narrow` | [Reviews · Detail](../../artifacts/engineer-designs.html#work-reviews-narrow) | Return to the same selection with Back. |
| `work-issues-next` | [Missing icon](../../artifacts/engineer-designs.html#work-issues-next) | Replace the selected record in place. Ignore late responses from earlier selections. |
| `work-issues-loading` | [Issues · Loading](../../artifacts/engineer-designs.html#work-issues-loading) | Remove old content and actions immediately when selecting another row. |
| `work-issues-list` | [Issues · List](../../artifacts/engineer-designs.html#work-issues-list) | Below 1160 px, keep one pane open. Back restores the query and scroll. |
| `work-issues-narrow` | [Issues · Detail](../../artifacts/engineer-designs.html#work-issues-narrow) | Return to the same selection with Back. |
| `updates` | [Updates](../../artifacts/engineer-designs.html#updates) | Keep unread updates separate from approval counts. |
| `work-scheduled` | [Morning checks](../../artifacts/engineer-designs.html#work-scheduled) | Show the checkout, cadence and authority before allowing edits. |
| `work-schedule-edit` | [Edit schedule](../../artifacts/engineer-designs.html#work-schedule-edit) | Confirm the local time zone and permissions for unattended work. |
| `archive` | [Archived chats](../../artifacts/engineer-designs.html#archive) | Archive belongs to Chat. Restore a session without changing the current project. |
| `inbox` | [Inbox · ready](../../artifacts/engineer-designs.html#inbox) | Open a row to preview consequences. Only the specific decision control grants approval. Paused work is separate. |
| `inbox-checking` | [Inbox · checking](../../artifacts/engineer-designs.html#inbox-checking) | Refresh on entry, focus and reconnect. Never infer zero from an unverified response. |
| `inbox-project` | [Inbox · filtered](../../artifacts/engineer-designs.html#inbox-project) | Scope the list to Atlas without clearing the global decision badge. |
| `inbox-docs` | [Inbox · docs](../../artifacts/engineer-designs.html#inbox-docs) | The blocked start belongs to Atlas docs. Keep the original Atlas draft intact. |
| `inbox-empty` | [Inbox · empty](../../artifacts/engineer-designs.html#inbox-empty) | Verified for Atlas only. A decision still waits in another project. |
| `inbox-retry` | [Inbox · failed](../../artifacts/engineer-designs.html#inbox-retry) | Keep last good results, timestamp and retry when a source fails. |
| `inbox-paused` | [Inbox · paused](../../artifacts/engineer-designs.html#inbox-paused) | A reset makes Resume available. A passive limit does not count as a decision. |
| `inbox-resolved` | [Inbox · resolved](../../artifacts/engineer-designs.html#inbox-resolved) | Refresh a stale request without sending a duplicate answer. Move focus to the next item. |
| `inbox-narrow` | [Inbox · ready](../../artifacts/engineer-designs.html#inbox-narrow) | Wrap long requests without displacing the action. |

## Specialists · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `skills` | [Skills](../../artifacts/engineer-designs.html#skills) | Keep project scope, source and save destination visible while editing. |
| `memory` | [Memory](../../artifacts/engineer-designs.html#memory) | Keep project scope, source and save destination visible while editing. |
| `preview-devices` | [Devices](../../artifacts/engineer-designs.html#preview-devices) | Browser sizing is separate from device access. The device selector shares a 380 px toolbar with the dimensions, lock and Rotate. On narrower panels the selector wraps above them. |
| `preview` | [Phone preview](../../artifacts/engineer-designs.html#preview) | Show a read-only snapshot until the device grants control. |
| `launcher` | [Search chats](../../artifacts/engineer-designs.html#launcher) | Resume a specific session, open a file or review a pending request without losing context. |
| `tray` | [Orbyn Engineering](../../artifacts/engineer-designs.html#tray) | Resume a specific session, open a file or review a pending request without losing context. |

## Providers · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `providers-index` | [Providers](../../artifacts/engineer-designs.html#providers-index) | The entry point for the six priority harnesses and a truthful limited adapter. Readiness, account and default model are visible before opening a provider. Installed is not usable; read the same record everywhere. |
| `provider-deepseek` | [DeepSeek Harness](../../artifacts/engineer-designs.html#provider-deepseek) | Bundled runtime. Distinguish installed, reachable, authenticated, model available and able to start a session. Show role capabilities and the first failing step. Never search PATH, call an external installer or fall back to a global CLI. |
| `provider-deepseek-repair` | [DeepSeek Harness · Repair](../../artifacts/engineer-designs.html#provider-deepseek-repair) | When the bundled runtime is missing or altered, show the first failing step and Repair Orbyn. Keep other providers and chats available. Never run an external installer, PATH lookup or fallback runtime. |
| `provider-antigravity` | [Antigravity](../../artifacts/engineer-designs.html#provider-antigravity) | An installed app and executable are not a usable provider. Show the chosen executable, execution host, first failing step, role capabilities and recovery actions. Locate executable is only for external providers; installed-but-unusable must be visible for Antigravity and DeepSeek Harness. |
| `provider-codex` | [Codex · Models](../../artifacts/engineer-designs.html#provider-codex) | List live models per account with source, inputs, tools, context limit, reasoning values and last refresh. Remove the silent Medium override for gpt-6-astra; show the advertised default. Preserve stale and custom entries visibly. |
| `provider-claude` | [Claude Code · Behavior](../../artifacts/engineer-designs.html#provider-claude) | Identify the active login, direct API or supported cloud backend, alias, resolved model and precedence. Show effort applicable to that model and keep prompt modifiers separate from native settings. |
| `provider-pi` | [Pi · Behavior](../../artifacts/engineer-designs.html#provider-pi) | Provider and model are one pair. Show thinking values per model, preserve Off and Minimal, respect per-model exclusions and keep an unavailable saved choice visible until it is replaced. |
| `provider-opencode` | [OpenCode · Connections](../../artifacts/engineer-designs.html#provider-opencode) | Multiple accounts on one provider. Show the masked alias, backend, protocol, endpoint, organization or project and credential binding. The same model ID on two accounts keeps separate controls and prices. Never send a credential to a changed endpoint without explicit binding. |
| `provider-connection-binding` | [OpenCode · Endpoint change](../../artifacts/engineer-designs.html#provider-connection-binding) | Never send a credential to a changed endpoint without explicit binding. Keep the saved endpoint, allow cancelling or choosing another credential, and state exactly what the binding changes and what it does not spend. |
| `provider-behavior` | [DeepSeek Harness · Behavior](../../artifacts/engineer-designs.html#provider-behavior) | Show requested, sent and confirmed values separately. Explicit Off is different from Default. Applying now, next turn or after restart is stated per control. A model switch invalidates effort instead of silently substituting max for high. |
| `provider-behavior-variant` | [OpenCode · Behavior](../../artifacts/engineer-designs.html#provider-behavior-variant) | Variant and service tier are separate fields. Preserve user-defined variant IDs, show custom variants as unconfirmed when the endpoint does not report them, and keep controls per account and model. |
| `provider-antigravity-behavior` | [Antigravity · Behavior](../../artifacts/engineer-designs.html#provider-antigravity-behavior) | After sign-in, effort is scoped to the current model and refreshed after switching. ACP does not report the applied effort, so show Unconfirmed; never treat the CLI effort command as proof of the ACP option. |
| `provider-config` | [OpenCode · Config ownership](../../artifacts/engineer-designs.html#provider-config) | Orbyn-only defaults are the safe default. Deliberately edit a supported profile only with preview, effective source, locks and overrides; preserve comments and unknown fields, validate, write atomically and recover the prior version. |
| `provider-config-conflict` | [OpenCode · Profile conflict](../../artifacts/engineer-designs.html#provider-config-conflict) | Re-read before writing. Keep the user’s edits and the file on disk, show both, and offer restore of the prior version. Comments and unknown fields stay untouched; no write happens on a conflict. |
| `provider-usage` | [Codex · Usage](../../artifacts/engineer-designs.html#provider-usage) | Keep session totals, limits, account cost and billing source separate. Always show the reporting window, last refresh, coverage and whether a value is measured, estimated or unavailable. |
| `provider-unknown` | [Custom adapter · Limited support](../../artifacts/engineer-designs.html#provider-unknown) | A truthful limited UI for an unknown or generic adapter. Claim only declared capabilities, label unknowns, hide controls it does not declare and never promise role readiness without evidence. |
| `provider-readiness-states` | [Provider readiness states](../../artifacts/engineer-designs.html#provider-readiness-states) | Show the first failing step, keep later steps Not checked, and offer only the action that fixes the failure. Stale and offline views keep the last known result and timestamp. One in-flight probe is shared across views; never send paid model traffic during discovery. |
| `provider-readiness-shared` | [One readiness record](../../artifacts/engineer-designs.html#provider-readiness-shared) | Settings, Crew setup and the chat picker read the same readiness record per executable, profile, account and host. Every surface shows the same failure, timestamp, capability and next action; one in-flight probe is shared. |
| `provider-narrow` | [Antigravity · Narrow](../../artifacts/engineer-designs.html#provider-narrow) | Narrow layout keeps the first failing step, the required action and role capabilities reachable. Tabs scroll in one row; readiness steps and facts stack; nothing clips or scrolls sideways. |

## Usage · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `usage-overview` | [Usage](../../artifacts/engineer-designs.html#usage-overview) | Measured tokens from request-level evidence, with cache reads, reasoning and unknown splits shown honestly. Separate from cost, limits, account billing and the composer context meter. |
| `usage-session` | [Usage · Session](../../artifacts/engineer-designs.html#usage-session) | Per-agent and per-session readings with context occupancy separated from cumulative usage. Unknown and measured zero stay distinct; Crew usage is never double-billed. Session cumulative usage is not the cost of one attempt. |
| `usage-cost` | [Usage · Cost](../../artifacts/engineer-designs.html#usage-cost) | Measured tokens and estimated cost are separate readings. Prefer the request-reported charge; otherwise apply a versioned rate card and show provenance. Zero charge is different from missing pricing; currencies stay separate. |
| `usage-limits` | [Usage · Limits](../../artifacts/engineer-designs.html#usage-limits) | Subscription and model quota windows with remaining amount, reset time, reporting window and source. Reuse the existing limits row pattern; never derive limits from token totals, never convert them into spend, and never show zero for a route that did not report. |
| `usage-limits-providers` | [Usage · Limits · Other providers](../../artifacts/engineer-designs.html#usage-limits-providers) | Limits for providers beyond Claude and Codex: OpenCode’s reported allowance, Antigravity quota where reported, and explicit Not reported, Unavailable or Unknown states for Pi, DeepSeek direct API and limited adapters. |
| `usage-billing` | [Usage · Account billing](../../artifacts/engineer-designs.html#usage-billing) | Provider-reported charges over the provider’s own window, reconciled against local records. Unmatched external use, delayed data and overlapping sources are shown separately; never added to local estimates or allocated to a bot. |
| `usage-coverage` | [Usage · Coverage](../../artifacts/engineer-designs.html#usage-coverage) | Coverage and partial history: what is measured, what is an estimate, what is unknown or unavailable, and how imports, overlapping sources, changed rates and interrupted calls are handled without rewriting history. |
| `usage-loading` | [Usage · Refreshing](../../artifacts/engineer-designs.html#usage-loading) | One in-flight request per source; last good values and timestamps stay visible; limits placeholder rows appear after 400 ms; nothing is inferred as zero while loading. |
| `usage-error` | [Usage · Partial refresh failed](../../artifacts/engineer-designs.html#usage-error) | Keep last good values, timestamps and the answered sources when one source fails. Show stale state and a specific recovery, never zeros or a blank page. |
| `usage-overview-narrow` | [Usage · Narrow](../../artifacts/engineer-designs.html#usage-overview-narrow) | Narrow layout: tiles stack two across, long model labels wrap before the value, tabs scroll in one row, and no content clips or scrolls sideways. |
| `chat-context-usage` | [Session stats and context meter](../../artifacts/engineer-designs.html#chat-context-usage) | The composer carries two different readings: current context occupancy for the next request and cumulative session usage. The session stats footer follows the selected session. Neither is spend, and neither replaces the Usage page. |

## Crew session · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `crew-direct-empty` | [Two conversations](../../artifacts/engineer-designs.html#crew-direct-empty) | The Chief conversation and each bot conversation are independent. With both drafts empty, the Chief pane offers only a disabled Send and the U2 pane offers Stop U2. Stop targets only the confirmed U2 attempt. The recipient is visible before typing. |
| `crew-direct-draft` | [Two conversations · drafts](../../artifacts/engineer-designs.html#crew-direct-draft) | Both panes keep their own draft and busy state. Typing in the U2 pane shows Steer U2 with Queue explicit and Stop reachable separately; Enter matches the visible primary action. Typing in the Chief pane never moves the U2 draft, and the reverse is also true. |
| `crew-direct-quote` | [Two conversations · quote and attachment](../../artifacts/engineer-designs.html#crew-direct-quote) | Quoting a bot reply to the Chief is explicit and addressed: the quote lands in the Chief draft, while U2 keeps its own draft and its attachment. Changing recipients never moves attachments; image variants regenerate only after a provider change requires it. |
| `crew-direct-offline` | [Two conversations · Chief offline](../../artifacts/engineer-designs.html#crew-direct-offline) | Direct chat stays available for a reachable, authorized U2 while the Chief is offline. A direct message sends once to U2 without waking the Chief. A Chief-addressed message waits on its own route with durable queue status and is never rerouted. |
| `crew-direct-stopped` | [Two conversations · stopped bot](../../artifacts/engineer-designs.html#crew-direct-stopped) | A stopped bot keeps its parked queue with edit and remove before dispatch. Continue resumes the same eligible session explicitly; a one-shot child stays read-only. There is no automatic redirect to a replacement attempt and no run starts from inspecting history. |
| `crew-direct-narrow` | [Two conversations · narrow](../../artifacts/engineer-designs.html#crew-direct-narrow) | Narrow layout switches conversations with the top tabs. The recipient stays visible before typing and on Send; the quote and attachment stay on the direct route; changing recipients never moves attachments. Escape returns focus from the recipient selector to the composer. |
| `crew-todos-collapsed` | [To-dos · collapsed](../../artifacts/engineer-designs.html#crew-todos-collapsed) | With ten items the dock starts collapsed and shows 3 complete · 1 in progress · 6 pending. Zero-count segments are omitted. The header is the trigger; expanding lists every item in source order. |
| `crew-todos-expanded` | [To-dos · expanded](../../artifacts/engineer-designs.html#crew-todos-expanded) | Expanded in source order. Starting a second task at 10:43 updates both active rows and the summary without closing or reopening the dock; a polite live region announces the change. Each row states Complete, In progress or Pending in text, not colour alone. |
| `crew-todos-empty` | [To-dos · no items](../../artifacts/engineer-designs.html#crew-todos-empty) | With no items the dock renders nothing and reserves no space. The composer stays in place when the first item arrives; the shared board and provider steps are never mixed into this list. |
| `crew-todos-complete` | [To-dos · all complete](../../artifacts/engineer-designs.html#crew-todos-complete) | Finishing every task keeps the completed count: 10 complete. In progress and pending are zero and omitted. The list stays in the composer dock; the shared task list and the Chief plan are separate. |
| `session-panel` | [Session panel · 3 workers, 8 tasks, 12 jobs](../../artifacts/engineer-designs.html#session-panel) | Thread-scoped session panel in the order Environment, Workers, Shared tasks, Background jobs. Workers put attention first, then running, then waiting, then settled. Full counts stay visible when folded; above ten items the lower-weight section folds first, keeping up to four active rows. Focus or hover a worker for mode, elapsed time and attributable usage; missing values stay Unknown. Escape returns focus to the trigger; switching threads clears the old selection. |
| `session-panel-ten` | [Session panel · ten items stay open](../../artifacts/engineer-designs.html#session-panel-ten) | At ten activity rows nothing auto-folds: every row stays visible with the same full counts. Above ten, eligible sections fold from the lowest hidden weight, lower section first on ties, keeping up to four active rows; folding stops within the visible budget without hard-truncating rows. |
| `session-panel-narrow` | [Session panel · narrow](../../artifacts/engineer-designs.html#session-panel-narrow) | Narrow window: the thread-scoped panel opens as a sheet within bounds. Environment, Workers, Shared tasks and Background jobs stack in order; section counts stay visible when folded; the close control sits in the header and Escape returns focus to the trigger that opened it. Switching threads clears the old selection before showing new data. |
| `shared-task` | [Shared task · Shared controls](../../artifacts/engineer-designs.html#shared-task) | Expanded shared task detail: complete brief, planned versus actual owner, scope, acceptance checks, observed results and blockers. A test command in a brief is an instruction until a result arrives; planned and actual ownership stay separate; task revision and Git revision are different. |
| `shared-task-states` | [Shared task · ownership and verification states](../../artifacts/engineer-designs.html#shared-task-states) | Ready until dispatch is confirmed, Completed · Verification unknown, race and stale completion, reassignment authority and the difference between task revision and Git revision. Releasing a claim never implies completion. |
| `background-jobs` | [Background jobs](../../artifacts/engineer-designs.html#background-jobs) | Job rows show status and duration without opening a log stream. Expand to see output, gaps and errors; a nonzero exit is failure; Stop is only for a stoppable job; unlinked jobs stay at thread level. |
| `verification-evidence` | [Verification evidence](../../artifacts/engineer-designs.html#verification-evidence) | Actual successful checks are shown separately from the result, tied to the current candidate revision. Checklist complete · Verification pending and Completed · Verification unknown are explicit states; a checklist alone is never Verified. |
| `crew-monitoring` | [Chief monitoring](../../artifacts/engineer-designs.html#crew-monitoring) | Six monitoring conditions with bounded Chief responses: stuck on one to-do, checklist complete with verification pending, unexpected overlap, redistributed work, lost plan after compaction and quota recovery. Routine recovery stays in Activity; one concise Chief message appears when human input or a material plan change is needed. |
| `crew-recovery` | [Recovery](../../artifacts/engineer-designs.html#crew-recovery) | Restart recovery keeps last durable progress, reconciles unknown writes first, suppresses crash loops and resumes the same attempt explicitly. A recoverable setup card rechecks an existing provider after another window finishes setup, preserves the unsent draft and never reinstalls. |
| `crew-deliverables` | [Explicit deliverables](../../artifacts/engineer-designs.html#crew-deliverables) | Selected final files presented with producing bot and revision. Moved, missing or changed files are flagged; intermediate logs stay in Activity; no deliverable implies the whole run is verified. |
| `crew-context` | [Context inclusion · U2](../../artifacts/engineer-designs.html#crew-context) | Per-worker, per-attempt, per-checkpoint context rows with Available, Included by Orbyn, Confirmed by provider and Unknown evidence. Show source, origin, digest and the opaque-provider Context unavailable case; never turn delivery into proof that an instruction was followed. |
| `crew-compaction` | [Compaction checkpoints](../../artifacts/engineer-designs.html#crew-compaction) | Compaction checkpoint states: covered items and before/after tokens, safe preview, unavailable summary and cancelled compaction. A checkpoint is never a savings claim or a completion indicator; only committed checkpoints count as available summaries. |
| `crew-toolcalls` | [Grouped tool calls](../../artifacts/engineer-designs.html#crew-toolcalls) | Grouped tool calls by purpose: a mixed program of one Read, two Greps and one Glob counts as four calls; same-activity calls share an activity heading; source is excluded from the count; failures, stopped and denied states stay visible when collapsed. |
| `session-search` | [Session search](../../artifacts/engineer-designs.html#session-search) | Search the selected session and its workers with attributed results. Jumping never launches a run, preserves draft, selection and scroll, and Escape restores the trigger. Tool output, injected instructions and retries never become human questions. |
| `crew-outline` | [Question and answer outline](../../artifacts/engineer-designs.html#crew-outline) | Outline of human questions and settled answers with approval and failure markers preserved. Jump to older turns without loading the transcript; never promote injected instructions, retries or tool output into user questions. |
| `crew-history` | [Worker history boundary](../../artifacts/engineer-designs.html#crew-history) | Default to brief only; explicitly capture selected finished turns for continuation work at dispatch. Never include unfinished turns, later messages, another workspace or inherited authority; resolve policy and skills fresh. |
| `crew-timeline` | [Timeline checkpoints and progress reports](../../artifacts/engineer-designs.html#crew-timeline) | Timeline checkpoints and progress reports that show what changed since the previous report, what is blocked and which evidence arrived. Preserve bot-local lists; never interrupt every few minutes or create a second board. |

## Bot motion · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `bot-motion-assigned` | [Bot motion · Assigned](../../artifacts/engineer-designs.html#bot-motion-assigned) | Assigned a task: eyes brighten, a quick lift and an eager nod in 320 ms, once per new assignment. Expressive adds one halo opacity step (1 → 0.55 → 1, no loop). Reduced motion uses a static bright-eyed pose and the assignment row. Preserves each bot’s own shape, colour and eyes. |
| `bot-motion-reading` | [Bot motion · Reading or searching](../../artifacts/engineer-designs.html#bot-motion-reading) | Reading or searching: head leans 2 degrees (4 degrees expressive) and shifts 2 px toward the work while eyes scan twice in 600 ms, then settle. Expressive adds one halo opacity step. One reaction per read/search phase; tool events never restart it. Static 4-degree lean for reduced motion. |
| `bot-motion-building` | [Bot motion · Building or testing](../../artifacts/engineer-designs.html#bot-motion-building) | Building or testing: two small concentrating dips in 480 ms, only on a meaningful phase change such as edit to build or test. Progress text animates independently; no restart per command or file write. |
| `bot-motion-waiting` | [Bot motion · Waiting for a person](../../artifacts/engineer-designs.html#bot-motion-waiting) | Waiting for a person: the durable attentive pose raises and widens the eyes 2 px; one curious glance adds 2.5 px upward in 350 ms when an approval or question appears. Expressive adds a 1 px head lift and one halo opacity step. Keep the approval and action visible; no repeated nudging or looping glance. Reduced motion holds a static attentive glance (eyes raised 4.5 px). |
| `bot-motion-handoff` | [Bot motion · Handoff](../../artifacts/engineer-designs.html#bot-motion-handoff) | Handoff: the sender glances toward the recipient and the recipient perks up in 420 ms, only when both faces are visible. Direction follows the layout: right in a lane, down in the vertical thread strip. Expressive adds one halo opacity step on the recipient only. Preserve layout and scroll; one paired gesture per transfer. Static faces plus a handoff row for reduced motion. |
| `bot-motion-verified` | [Bot motion · Verified success](../../artifacts/engineer-designs.html#bot-motion-verified) | Verified success: one small hop with smiling eyes in 450 ms, once per verified result. Expressive adds one halo opacity step. Checklist completion alone is insufficient; failed, stale or unverified results never celebrate. Static smiling pose for reduced motion; compact icons use a static check mark. |
| `bot-motion-failure` | [Bot motion · Failure or quota](../../artifacts/engineer-designs.html#bot-motion-failure) | Failure, quota or lost connection: settle quietly in 180 ms and show a specific recovery action. The durable face does not change: an X-eyed failed face for a failed bot, or the last-known face for a stale session; no expressive halo step. No celebration, flashing or exaggerated distress; no looping failure performance. Reduced motion keeps the durable face still with the recovery text. |
| `bot-motion-controls` | [Bot face animations](../../artifacts/engineer-designs.html#bot-motion-controls) | Subtle, Expressive and Off; reduced motion wins. Identities, faces, colours, halos and personalities are preserved; Pass 619 reconciles expressive halo, the waiting durable pose, the failure static alternative and reading lean. Twenty faces under synthetic load, static small icons, and validation checks for load, layout shift and hidden work. |
| `bot-motion-spec` | [Bot motion specification](../../artifacts/engineer-designs.html#bot-motion-spec) | Complete motion spec: triggers, timings, easing, bounds, guards, dedupe by event and attempt, reduced-motion alternatives and the mapping from the current app reactions. Pass 619 reconciles reading, expressive halo, waiting, failure, handoff direction and Team-tab connection states. |

## Futures · Pass 619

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

## Desktop quality · Pass 619

| Frame | View | Interaction |
|---|---|---|
| `inbox-source` | [Morning checks](../../artifacts/engineer-designs.html#inbox-source) | Keep the source checkout visible before any change. |
| `crew-setup-narrow` | [Team · Atlas](../../artifacts/engineer-designs.html#crew-setup-narrow) | Stack long role names above switches. Preserve one vertical scroll owner. |
| `crew-evidence-missing` | [Activity · Atlas](../../artifacts/engineer-designs.html#crew-evidence-missing) | Maintain the result when a supporting record is unavailable. |
| `settings-notice` | [Notifications](../../artifacts/engineer-designs.html#settings-notice) | Reserve space for notices outside interactive rows. |
| `work-host-error` | [Reviews · Atlas](../../artifacts/engineer-designs.html#work-host-error) | Keep selected review, query and scroll when a host is unavailable. |
| `schedule-missed` | [Morning checks](../../artifacts/engineer-designs.html#schedule-missed) | Expose the local zone, missed run and disabled state together. |
| `archive-return` | [Scheduled · Atlas](../../artifacts/engineer-designs.html#archive-return) | Return links name the real destination. |
| `project-denied` | [Folder access declined](../../artifacts/engineer-designs.html#project-denied) | Offer a safe alternative without silently trusting the folder. |
| `chat-tools-narrow` | [Thread menu](../../artifacts/engineer-designs.html#chat-tools-narrow) | Keep the popup within the viewport. Escape restores its trigger. |
| `ui-states` | [Control states](../../artifacts/engineer-designs.html#ui-states) | Tab for focus, hover for help, and hold a button to inspect pressed feedback. |
| `skills-retry` | [Skills · Atlas](../../artifacts/engineer-designs.html#skills-retry) | Show which library is unavailable and retain the query. |
| `memory-denied` | [Memory · Atlas](../../artifacts/engineer-designs.html#memory-denied) | Keep proposed edits when write permission is denied. |
| `usage-narrow` | [Usage · Atlas](../../artifacts/engineer-designs.html#usage-narrow) | Long model labels wrap before the value. |
| `update-failed` | [Update interrupted](../../artifacts/engineer-designs.html#update-failed) | Keep a safe retry and an exit when offline. |
