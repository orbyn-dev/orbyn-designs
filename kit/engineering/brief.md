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
