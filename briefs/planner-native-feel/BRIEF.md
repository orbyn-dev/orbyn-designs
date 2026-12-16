# Orbyn Planner · Native feel · Pass 618–619

Design source for the Planner native-feel redesign. **Pass 618** is the accepted first slice: the shell, shared controls, Lists and Today. **Pass 619** is the second slice: the shipped Tasks surfaces (including the panel’s loading and error states) and the remaining Today states. Frames are illustrative states, not a release or verification record. This pass changes design files only; no Planner code, route, shortcut, data, sync or account contract changes.

- **Artifact:** [planner-native-feel.html](../../artifacts/planner-native-feel.html) — 31 frames in a vertical gallery (10 from Pass 618, 21 from Pass 619), one Light / Dark / Dim switch, all frames visible.
- **Pass / version:** Pass 618 = native feel `nf-1`; Pass 619 = native feel `nf-2` · 16 December 2026. App slices cite `Frames built: <ids> @ nf-1` or `@ nf-2`.
- **Shipped baseline:** Planner `0521ffd` on `feat/planner-native-feel` (“rebuild shell and Lists/Today in native feel”, tokens/kit in `32f8333`, match docs in `cc6a239`). Pass 618 frames are that accepted baseline; Pass 619 extends them.
- **Plan:** `docs/work/planner-native-feel-redesign.md` in the workspace checkout (stages 0 and 1).
- **Status:** Pass 619 ready for review. The old Planner Designs gallery is not edited; this set is additive. Sharing, Booking and “Planned” labels are not drawn because they are not built.
- **Publication:** no published URL yet; [artifacts.json](../../artifacts.json) lists the file without a server URL.

## Baseline and authority

- **Engineering** `origin/main` at `27ddd6529`: `web/src/styles/tokens.css`, `base.css`, `shell.css`, `web/src/app/TitleBar.tsx`, `web/src/ui/native/native.css`; the `docs/workspace-review/after/*.png` captures; the Pass 617 [Engineering brief](../engineering-design-match/BRIEF.md) and [native-feel tokens](../../tokens/orbyn-native-feel-tokens.json) v2.0.0.
- **Planner at `0521ffd`** (not the older inventory): `web/src/app/shellChrome.ts`, `web/src/ui/product/TopBar.tsx`, `PageAction.tsx`; `web/src/features/today/TodayPage.tsx`, `lists/ListsPage.tsx`, `sync/SyncLine.tsx`; `web/src/features/tasks/{TasksPage,TaskRow,TaskPanel,NewTaskDialog,QuickAddField,RowPopovers,TagsRow,ViewOptionsButton,CardMenu,taskFilters,viewOptions,selectors,reminder}.tsx`, `web/src/ui/primitives/WhenField.tsx`, `web/src/features/tasks/RepeatPicker.tsx`, `web/src/core/planner/taskStatus.ts`, `web/src/lib/contentWidth.ts`, `web/src/styles/app.css`; `web/tools/match/fixture.ts` for the `tasks`, `board`, `task-panel*` and `today-*` scenarios; `web/tools/match/frames.json` and `web/scripts/match.mjs` for the native-gallery mappings.
- **Old designs:** [Planner Designs](../../artifacts/planner-designs.html) (264 sections; the app inventory cites v73) as a state and copy inventory only. Where it differs from the current source, the source wins and the difference is listed under “Flags and conflicts”.
- **Sizes:** [match kit](../../../orbyn-planner/docs/match-kit.md) — desktop `1160 × 700`, phone `390 × 730`.
- **Stale references:** `docs/design.md`, the old house rules, the old 224 px sidebar and the old page-header actions/SyncLine are not used for this set. Where the token JSON and shipped Engineering CSS differ, the shipped CSS wins, as the plan says.

## Adopted values

| Role | Light | Dark | Dim |
| --- | --- | --- | --- |
| Sidebar / sheet | `#f9f9fa` / `#ffffff` | `#0a0a0a` / `#000000` | `#101010` / `#161616` |
| Text: primary / soft / muted / faint | 92 / 74 / 60 / 44% black | 94 / 74 / 58 / 42% white | 92 / 78 / 64 / 48% white |
| Hairlines: border / strong / control / hover | 6.5 / 11 / 8 / 22% | 7.5 / 14 / 10 / 22% | 8 / 14 / 10 / 24% |
| Selection / hover / chip | 6.5 / 3.5 / 3.5% | 8.5 / 5 / 5% | 8 / 4 / 4% |
| Ink primary / on-accent / focus | `#111111` / `#ffffff` / `#111111` | `#ffffff` / `#000000` / `#ffffff` | `#f2f2f2` / `#101010` / `#f2f2f2` |
| Amber (warn) text / solid / soft | `#8f5004` / `#f59e0b` / 7% | `#fbbf24` / `#fbbf24` / 8% | `hsl(40 78% 63%)` / same / 10% |
| Red (danger) / soft | `#c22020` / 7% | `#f05252` / 10% | `hsl(4 82% 67%)` / 14% |
| Scrim (modal, Pass 619) | 16% black | 50% black | 50% black |
| Popover / shadows | `rgb(255 255 255 / 96%)`; `0 10px 28px …` | `rgba(18,18,20,.92)`; `0 12px 32px …` | `rgba(26,26,28,.94)`; `0 12px 30px …` |

- **User content colours** (list dots and calendar swatches): blue, green, purple, orange — `#2563eb`, `#16a34a`, `#7c3aed`, `#ea580c` Light; `#60a5fa`, `#4ade80`, `#c084fc`, `#fb923c` Dark and Dim. A fourth calendar colour (`--ev-4`) is the same orange, added for the Home calendar in the overnight sample. They are the only saturated hues inside the app besides the traffic lights.
- **Radii:** pill 999; menus, cards, notices 14; controls and fields 10; icon buttons 7–8; phone 40. **Shadows:** popover/heavy float only; no bordered cards.
- **Controls:** pill buttons 32 px (28 small), 13 px/500; hairline secondary; ghost; red danger; disabled 48%; press 0.98. Search 32 px pill; select 32 px; field 36 px; toggle 34 × 20; checkbox 16; status pill 20; filter pill 28; menu rows 30 inside a 14 px surface; board card radius 10 with a hairline.
- **Type:** Geist 400 / 500 / 600; page title 22/500/28; section 18/500/24; list title 18/500; body 13/400/19; nav and labels 13/500; meta 12; micro 11–11.5; time 11 mono; phone body 14; JetBrains Mono for time, `kbd` and spec labels.
- **Icons:** one 16 px family (18 rail, 20 phone tabs; 12–14 in pills), 24 viewBox, 1.5 stroke so the rendered stroke is about 1 px.
- **Motion:** transform and opacity only; `--spring-snappy: cubic-bezier(.22, 1.12, .36, 1)`; hover/focus 150 ms; menus 200 ms with a 4 px lift; no loops; `prefers-reduced-motion`: 120 ms linear, no press scale, caret still, spinner still.

## Baseline decisions recorded as assumptions

- Use the current Engineering web tokens as the baseline: the surfaces, text steps, selection, 6.5% / 7.5% / 8% hairlines, soft fills and hairline control grammar above.
- Shell: 260 px sidebar, 180–420 resize, 16 px edge rail, double-click reset, 48 px collapsed rail, 44 px top chrome, one unified top row, no titlebar wordmark.
- Planner navigation stays Today, Tasks, Calendar, Lists, Projects, Notifications; Settings is pinned in the footer.
- Native grammar: pill buttons (primary ink, 32 px), secondary hairline pill, borderless soft status and filter pills, 14 px elevated floating menus, 32 px search, one 1 px icon family, GPU-only spring motion, 120 ms reduced motion, 2 px keyboard focus ring.
- Amber means due, overdue or waiting on the person; red means failure or destructive; list and calendar colours are user content; blue and green are not interface status colours.
- No shipped “Planned” labels, no Booking item, no copied Engineering Chat / Crew / Code / review screens.
- Keep Planner’s IA, routes, shortcuts, data, sync, offline, undo and account flows. Task rules (`web/src/core/planner`), sync and account modules, routes, shortcuts, persistence and permission paths are not to change in behaviour for this slice. No new feature is drawn in Pass 619.

## What the shell owns: Pass 618 baseline (mandatory vs illustrative)

**Mandatory** means the design expects it when the slice is implemented and matched; **illustrative** means it is sample data, OS chrome or a specimen that does not create a product requirement.

| Area | Frames | Mandatory app change | Illustrative / not required |
| --- | --- | --- | --- |
| **Top row ownership** | all desktop | The shell owns one 44 px row across sidebar and sheet on desktop: window controls, sidebar toggle, Back, Forward on the left; the global sync state and a **page-action slot** on the right. Pages no longer draw their own top bar. No page name or wordmark in the row; pages keep their own headings. | Traffic lights are drawn as macOS reference; the packaged app draws them and a browser build has none. The Windows title row (its own menu button and caption controls, on the 44 px chrome baseline) is not drawn; check it in the shell slice. |
| **Global sync** | `nf-today`, `nf-today-empty`, `nf-lists`, `nf-lists-offline`, `nf-shell-collapsed`, `nf-controls`, `nf-today-offline`, `nf-today-sync-failed`, `nf-today-error` | Move `SyncLine` out of the Today page header into the shell, shown on **every desktop page**. Keep the existing state machine, hold timing, waiting-change list, Retry and copy: `Synced · N devices`, `Syncing`, `Offline · N changes waiting`, `Couldn’t sync` + Retry, `On this device`, `Couldn’t save on this device`, `Not saved on this device`. Only the location and visual grammar change to a 24 px borderless pill in the top row. Today no longer renders `SyncLine`. The waiting-change popover (`nf-today-offline`) and the failed-sync row with Retry (`nf-today-sync-failed`) are now drawn; `Syncing` is the neutral pill in `nf-controls` only. | The “3 devices” and “2 changes” values are sample data. The list inside the waiting popover is the existing `OfflinePill` content. Phone keeps its current rule: sync shows only when not synced (Today header, menu, Calendar). |
| **Today page actions** | `nf-today`, `nf-today-empty`, `nf-shell-collapsed`, `nf-today-*` | The Today page header keeps only the greeting and subtitle on desktop; `New task` moves from the page header into the top-row page-action slot. The page still owns its stats, Today and Overdue rows, Next 7 days, Progress and empty block. | The exact slot API is an implementation choice; the shell must be able to receive a page action. |
| **Lists actions** | `nf-lists*` | The top row has **no** action on Lists. The detail header keeps `…` and the primary `Add a task`; `New list` stays at the foot of the lists column. | The `…` menu opening under the trigger and the filled trigger are expected menu behaviour, not a new control. |
| **Empty states** | `nf-today-empty`, `nf-lists-empty` | Keep the current copy; enforce **one ink CTA per screen**: Today’s primary `New task` is in the top row, so the empty block’s `Add a task` becomes a secondary hairline pill; Lists’ primary `Add a task` is in the list header, so its empty block’s `Add a task` is secondary and the quick-add field follows. | The empty-block height and top padding are illustrative. |
| **Row rhythm** | `nf-today`, `nf-lists*`, `nf-shell-collapsed`, `nf-phone-lists`, Tasks frames | Today and Lists rows are **44 px minimum** with one hairline per row; week-list rows are 32 px; phone rows are 50 px; the list header is 62 px; Tasks rows are 44 px (compact 46 px). This is a deliberate change from the current 38 px `.row` and 40 px `.tr` (`web/src/styles/app.css`). | If 40 px must stay, the frames need redrawing first; do not stretch rows in code only. |
| **Sidebar** | all desktop | Default width **260 px** (was `SIDEBAR_DEFAULT = 224` in `web/src/ui/product/sidebarWidth.ts`; updated in the Pass 618 pilot). Range 180–420, 16 px steps, 16 px edge rail with a 3 px pill on hover/drag, width chip while dragging, double-click resets to 260, width remembered per device. 48 px collapsed rail with Search, icon nav, amber due dot, unread badge and Settings pinned. Collapse toggle is in the top row. | The collapsed rail is shown on Today only; the same rail applies on every page. |
| **Lists menu contents** | `nf-lists-menu` | **No menu content change.** The current app has `Rename`, `Colour`, `Completed and deleted` (and Inbox only `Completed and deleted`); the frames match it. The old gallery’s `Delete list` is stale and is not carried. | The destructive menu row is drawn only on the task menu in `nf-controls` (`Open`, `Duplicate`, `Copy link`, `Delete`, from the existing task menu); that menu is a specimen. |
| **Lists copy** | `nf-lists*` | **No copy change.** `No tasks in Errands`, `Add the first one, or move a task here from another list.`, `Couldn’t load Errands`, `The list is safe on your other devices. Check your connection and try again.`, `Open another list`, `Try again`, `You’re offline. Everything here is saved on this device and will sync when you’re back.`, `Not synced yet`, `6 open · offline`, `Add a task: Post the parcel tomorrow` all match the source. The old gallery’s “Add one…” is stale. The quick-add field stays at the foot of the list in populated, empty and offline states; the error frame omits it because the list did not load. | The sample tasks, dates and counts are illustrative. |
| **Today copy** | `nf-today`, `nf-today-empty`, `nf-today-*` | **No copy change.** `Good morning`, `Nothing planned today`, `No events or tasks. Add one, or look at the week.`, `Today`, `Overdue`, `Coming up`, `Done today`, `Next 7 days`, `Progress`, `Spring launch`, `70% · goal today` are unchanged. The state copy in Pass 619 is quoted under “Flags and conflicts”. | Rows, places, durations and dates are sample data. |
| **Controls** | `nf-controls` | Adopt the control grammar across the touched screens: ink pill buttons, hairline secondary, borderless soft status/filter pills, 32 px search, 32 px select, 36 px field, ink toggle, 14 px menu, 2 px keyboard ring, 1 px icons, motion constants. | The page itself is a specimen, not a route; it has no active nav item. The task menu, the “260” width pill, the static focus ring and pressed sample are illustrative. |
| **Phone** | `nf-phone-lists` | Keep the current phone navigation and layout: search, horizontal list chips, selected list header and add field, five-tab bar (Today, Tasks, Calendar, Lists, Search), round menu only on Today, phone rows 50 px, phone body 14 px. | The **`Lists` page title** above the search is a proposal; the current build has no Lists page title (the old phone frame used the list name as the title). Drop it if phone layouts must stay verbatim and let `Groceries` be the 22 px heading. The status bar is device chrome. |
| **Theme and motion** | all | Light `#f9f9fa`/`#fff`, Dark `#0a0a0a`/`#000`, Dim `#101010`/`#161616`; one switch updates every frame; remembered. Motion and reduced motion as above. Toggles and sync are ink/neutral, not Engineering’s blue; only amber and red carry semantics. | Default theme is Light; the switch remembers the choice and accepts `?th=light\|dark\|dim`. The old gallery followed the OS; this one does not. |

## What the shell owns: Pass 619 Tasks and Today states

| Area | Frames | Mandatory app change | Illustrative / not required |
| --- | --- | --- | --- |
| **Tasks page actions** | `nf-tasks-list`, `nf-tasks-board`, `nf-tasks-view-options`, `nf-task-panel*` | The shell top row keeps the page’s one primary action: **`Add a task` moves into the top-row slot**, as Today’s `New task` did. The page content keeps its heading `Tasks` + the count or `Board`, and **`View options` stays a secondary ghost button in the page head**. No page title in the row. The Tasks page no longer draws its own top-right primary button. | The slot API is an implementation choice. `View options` could move next to the view pills later; the frames keep it in the head, as the current page header does. |
| **Tasks list** | `nf-tasks-list`, `nf-tasks-view-options` | 44 px rows, hairline per row; columns checkbox / Task / List / Due / Priority (no Owner; sharing is not built); List colour dot; blocked is the word `· Blocked`; done-today stays in its group, struck and muted, and is **not counted** in the group count; Overdue label, due and `Overdue 1d` are amber; `Today 12:00` and later times are plain; group counts are open tasks only; quick add at the foot with the shipped placeholder `Add a task: Call Sam tomorrow 3pm #work !high`; List / Board pills, `Any due date`, `Any priority`, `Any list`, `Search tasks`; no Tag chip while no tags exist. | The sample is the `tasks` fixture: 7 open, 1 overdue, 3 today open + 1 done, 3 next week. The Tag chip is shipped but appears only when live tags exist (none in this sample). `Anyone` / Owner and the older `Search tasks` field are not part of the current wide layout. |
| **View options** | `nf-tasks-view-options` | 14 px popover under the button: Group by (None, Due date, List, Priority), Sort by (Due date, Priority, Created, Name), Ascending / Descending, Show completed tasks (off by default), Completed and deleted. Choices apply at once; Escape or a click outside closes and returns focus. | Drawn for the List view only; the Board variant swaps Sort for `Sort within lanes` and adds `Show Done lane`. `Selected` hints and the Ascending/Descending pills are the design’s marking of the current values; the app uses a segmented control for direction. |
| **Tasks board** | `nf-tasks-board` | Four lanes by status: To do, In progress, Blocked, Done. Lanes are quiet soft fills; cards are hairline, no shadow; a card shows title, list dot + list name + due, and a 4 px checklist bar when the task has steps; the `…` trigger appears on hover or focus; the keyboard hint keeps its shipped words; quick add follows the hint. `Show Done lane` and `Show completed tasks` default on/off as shipped (Done shown, completed off). | The sample is the `board` fixture: To do 2, In progress 2, Blocked 1, Done 1 (the old frame had a third To do card). The card menu, drag/over states and focus ring (`p-board-card-menu`, `p-board-drag`, `p-board-card-focus`, `p-board-card-moved`) are not redrawn. Owner names are not shown. |
| **Task panel** | `nf-task-panel*` | 420 px column beside the page (the page shrinks below 880 px and overlays below that; the compact table drops List and Priority below 640 px). Rows in order: Due, List, Tags, Priority, Repeat, Reminder, Status, Project (Project only because the sample has a project; Section only for a project with sections). Then Checklist (with each step’s remove button), Notes, Delete / Complete. The chosen task row is filled in the compact list. Title and notes save 500 ms after typing and on leave; row pickers apply as you pick. The panel keeps its existing close/Escape/focus-return rules. | Tags, checklist, notes, priority, reminder and the 1-hour-before value are the `task-panel*` fixture; the Project row is current behaviour with a project present. `LinkedNotes` appears only when the ecosystem switch is on and a note is linked; not drawn. The repeat-edit scope dialog is not drawn. |
| **Panel loading and error** | `nf-task-panel-loading`, `nf-task-panel-error` | Match `TaskPanelState`. While the planner is still being read, nothing shows for 400 ms, then the head is a 220 × 16 skeleton, `Loading this task` shows with the spinner, and the five shipped rows Due, List, Priority, Repeat and Reminder carry 90 px skeleton bars (no Tags, Status, Project, Checklist, Notes or footer). The compact page shows its shipped `Loading tasks` line without toolbar or table, and the top-row `Add a task` is disabled. When the task is not found after reading, the panel shows `Couldn’t open this task`, the shipped sentence, `Close` (ghost) and `Try again` (primary); the compact list stays with no row filled and `Add a task` is enabled. | The soft notice with the red alert disc is the native rendering (the source uses a `red-ring` card); the words and actions are unchanged. The page’s own loading line and the disabled top-row action follow the shipped page loading state and the Today page-action rule. |
| **Panel pickers** | `nf-task-panel-due`, `-repeat`, `-reminder`, `-status`, `-tags` | Each picker is a 14 px popover under its row with the shipped content and the shared note: `Changes apply as you pick; there is no Save. Escape or a click outside closes it and focus returns to the row.` Due: November 2026 Monday-first, chosen/today day 7 filled, 24-hour time with `No time`, Today / Tomorrow / Next week / No date. Repeat: Never, Every day, Every weekday, Every week, Every month, Every year, Custom…. Reminder: None, At time, 5 / 15 / 30 minutes before, 1 hour before, 1 day before, Custom…. Status: To do, In progress, Blocked; Done is the checkbox. Tags: search field, matching live tags with checkboxes, `Create tag “…”`, Enter. | The repeat menu and the New task repeat select use different shipped wording (`Every day` in the panel, `Daily` in the dialog); the frames use each where it lives. The Reminder custom form (amount, unit, Set) and the Repeat custom dialog are not drawn. The Tags sample types `er`: only `errands` matches and `Create tag “er”` shows; `bug` and `email` stay on the task. |
| **New task** | `nf-new-task`, `nf-new-task-due` | Modal over the **whole app** with the current scrim (16% / 50% / 50%), page behind it; fields Title, Due (typeable WhenField + calendar button), List, Repeat, Reminder, Priority, Project; Cancel ghost, `Add task` primary, disabled until the title has words. Due picker: November 2026, chosen day, time + No time, Today / Tomorrow / Next week / No date, Done. | The unreadable typed-due hint (`Couldn’t read that` / `Try “tomorrow 3pm” or pick from the calendar.`) and the Custom repeat dialog are not drawn. Project appears because the sample has a project. |
| **Today states** | `nf-today-all-day`, `-overnight`, `-long`, `-week-empty`, `-loading`, `-error`, `-offline`, `-sync-failed` | All-day group above `Timed` with per-day titles (`· day 3 of 4`) and week counts; overnight copy (`Until 06:00`, `Started yesterday 22:00`, `Until 06:00 tomorrow`) with a widened time column; long day scrolls the day column while the week and Progress stay, with a soft bottom fade; `Nothing planned` quiet in the week; 400 ms skeleton with `Loading today` and a disabled `New task`; persistence failure notice alone + `Couldn’t save on this device` + disabled `New task`; offline pill + waiting popover + `· offline` in the subtitle + `· not synced yet` on the unsynced open row; red `Couldn’t sync` + `Retry`. | Counts follow the current fixtures (see each note). The fade, the wider time column and the error layout are flagged below. A full `Syncing` Today frame is not drawn (pill in `nf-controls`); multi-day timed events (`p-today-overnight-long`), goal labels and local-only Today are not drawn. |

**In one sentence:** the shell owns the 44 px row, the global sync state, one page-action slot (Today’s `New task`, Tasks’ `Add a task`) and the sidebar; pages own their headings, content, view options and list-header actions; Pass 619 adds no new behaviour and no copy changes — it restyles the shipped Tasks surfaces and draws the remaining Today states, with the conflicts below flagged rather than silently resolved.

## Flags and conflicts found in the source

1. **Today time column.** The accepted 44 px time column fits `09:00` and `Any`, but not the current copy `All day` (~46 px) or `Until 06:00` (~73 px). `nf-today-all-day` and `nf-today-overnight` widen the time column to **76 px** for every row in that state so times stay on one line and aligned. Proposed: widen Today’s time column globally (56–76 px) or shorten the overnight copy to `to 06:00`; not changed silently. The base `nf-today` still shows 44 px.
2. **Long day order.** The old `p-today-long` drew Overdue first. The shipped `TodayPage` renders the day’s items and then Overdue, so `nf-today-long` follows the code: Overdue is below the fold while the stats show Overdue 1. Confirm if Overdue-first is wanted for long days; that would be a behaviour change, not a styling one.
3. **Bottom fade on a scrolled day.** The old notes describe a fade and the current page clips the day column at the edge. The frames add a 30 px mask fade to the scrolling column (it also softens the all-day cut). Proposed visual; confirm adding it in code or accepting a hard clip.
4. **Today error layout.** The old `p-today-error` drew the greeting and date above the card and a synced pill. The shipped `TodayError` renders the notice alone, only when persistence failed, and `withPersistence` makes the top row say `Couldn’t save on this device`; `New task` is disabled. `nf-today-error` follows the code. Confirm whether the greeting should be restored. A failed sync is separate (`nf-today-sync-failed`).
5. **Repeat and reminder wording differ by surface.** The panel’s Repeat menu says `Every day`, `Every weekday`, `Every week`, `Every month`, `Every year`; the New task repeat select and the custom dialog say `Daily`, `Weekdays`, `Weekly on…`, `Monthly`, `Yearly`. The panel Reminder says `At time`; the dialog says `At the due time`. Both are shipped; the frames use each where it lives. Do not unify by accident; decide separately if wanted.
6. **Board sample.** The current `board` fixture has 6 cards (To do 2, In progress 2, Blocked 1, Done 1); the old frame had a third To do card. The frame follows the current fixture; the card menu, drag and focus states from the old gallery are not redrawn.
7. **Project row.** The current Task panel renders Project whenever projects exist; the sample world has `Spring launch`, so the frame shows `Project: None`. Section appears only when a project with sections is chosen. This is current behaviour, not a new field.
8. **Tags filtering.** The current Tags popover filters live tags by the query; the old frame showed every tag. With `er` typed, only `errands` matches and `Create tag “er”` is offered; `bug` and `email` remain on the task. The frame follows the code.
9. **View options direction.** The design marks Ascending / Descending with selected ink and soft pills; the shipped control is a segmented pair. Either fits the grammar; confirm which the app uses before matching.
10. **Panel loading and error treatment.** `TaskPanelState` has no page state of its own: while the planner is not ready the page’s shipped `Loading tasks` line is shown without toolbar or table and `Add a task` is disabled in the top row; when the task is missing the compact list stays with no row filled and `Add a task` is enabled. The error is drawn as the soft notice with the red alert disc (source: `red-ring` card) and the shipped words and actions. Confirm these placements before building the panel.

## Interaction contract

### Shell and top row

- 44 px row across the full window; sidebar `260 px`, sheet `minmax(0, 1fr)` with a 1 px hairline between them. The row is part of the design and is not hidden for matching.
- Left: macOS traffic lights, sidebar toggle (28 px, 7 px radius, 1 px icons), Back, Forward (dim when empty). Top row left padding 16; lights lane 64 px.
- Right: global sync pill; then the page-action slot. Today fills it with the primary `New task` pill; Tasks fills it with the primary `Add a task` pill; Lists and Controls leave it empty. Right padding 24, gap 8.
- The row has no background of its own: the sidebar colour shows under its left part and the sheet colour under its right part; the sheet hairline runs full height. It is one row and never scrolls with the content.
- Window controls: when the sidebar is collapsed the left controls stay left; at 48 px the traffic lights still sit in the window corner and the controls overlay the sheet’s top edge. On Windows, use the same content in one row with the menu button and caption controls; the Windows row is checked in the shell slice, not drawn here.

### Sidebar, rail and resize

- 260 px default, 180–420 range, 16 px arrow/step increments, double-click resets to 260; the width lives on this device (`orbyn-planner.sidebar-width`).
- The 16 px edge rail is invisible at rest. On hover or keyboard focus it shows a 3 px ink pill on the hairline; while dragging the width chip reads `260` or `180 · minimum` / `420 · maximum` (the existing `SidebarRail` behaviour). The rail is a focusable separator with arrows; it is hidden on phone and when collapsed.
- Sidebar content: `Search or add` 32 px pill with `⌘K` / `Ctrl+K`; nav rows 32 px (Today, Tasks, Calendar, Lists, Projects, Notifications) with 16 px icons, 13 px/500 labels and right counts (`4 due` amber, unread count muted); at 180 px labels ellipsis before badges, never wrap. Settings is pinned in the footer above the bottom edge with a hairline.
- Collapsed: 48 px rail, no resize; Search, sep, Today, Tasks (6 px amber dot when due), Calendar, Lists, Projects, Notifications (unread badge), Settings at the foot with a hairline. Tooltips and accessible names carry the labels and counts; the toggle in the top row becomes Expand. The content keeps its layout.
- Phone: no sidebar; the round menu on Today opens Notifications, Projects, Settings and the account/sync row as today. Lists keeps the tab bar and no round menu.

### Lists

- Layout: 248 px lists column + detail, 24 px horizontal padding. Backgrounds are the sheet colour; one hairline between the column and the detail.
- Lists column: `Find a list` 32 px search pill, Inbox with count, `My lists`, rows with colour dot and open count, `New list` at the foot. Selected row is the 6.5% / 8.5% / 8% selection fill. A zero count is hidden.
- Detail header: 10 px colour dot, 18/500 name, 12 px muted `N open` (plus `· offline` when offline), soft 32 px `…` button, primary `Add a task` 32 px pill. Clicking the name renames in place as today.
- Rows: 44 px, hairline per row, checkbox 16 px, title 13 px, right meta 12 px muted. Done: checked ink box, struck muted title, meta `Done`. Offline: meta `Not synced yet` in ink for unsynced items, replacing date/Done. The list keeps its inline quick add at the bottom (`Add a task: Post the parcel tomorrow`) in populated, empty and offline states.
- Empty: `No tasks in Errands` 16/500, the current sentence, secondary `Add a task`, then the quick add. Offline: a soft notice under the header with the cloud-off icon and the current sentence; no amber/red. Error: a soft 14 px notice with a 30 px red alert disc, `Couldn’t load Errands`, the current sentence, secondary `Open another list` and primary `Try again`; header and actions stay, no quick add.
- The `…` menu: 14 px floating surface, 216 px wide, 5 px padding, 30 px rows, 1 px hairline, 18 px blur, popover shadow. First item `Rename` is focused/filled on open; Escape or outside click closes and returns focus to the trigger; the trigger is filled while open; Tab closes; arrow/Home/End keep existing popover behaviour.

### Today

- Page: 24 px padding; `Good morning` 22/500 with the 12 px subtitle inline; four soft 12 px stat tiles (Today, Overdue, Coming up, Done today; Overdue value amber when non-zero); two columns (1fr + 280 px, 32 px gap).
- Left: `Today` header with `Sat 7 Nov`; 44 px event/task rows (time mono 11, marker 16, title 13, meta 12); events use an 8 px calendar-colour swatch, tasks a 16 px checkbox; `Any` for no time; done rows struck and muted; then `Overdue` amber header, count and rows with amber time/meta (`Fri`, `1 day late`). Right: `Next 7 days` 32 px rows; `Progress` with the 4 px meter (ink fill on a hairline track).
- Empty: the Today header and date, `Nothing planned today`, the current sentence, secondary `Add a task`; Next 7 days, Progress and the top-row `New task` stay.
- **All day:** an `All day` group above `Timed` (shown only when an All day group exists), each event with time `All day`, its calendar colour, title + muted `· day N of M` for a day of a longer event, and its calendar name on the right; week rows keep the same suffix. Ordered by start date, then multi-day before single-day, then title, as today.
- **Overnight:** a timed event that began before today shows its end as `Until 06:00` (or with a date beyond tomorrow) and sorts first with `Started yesterday 22:00`; an event that starts today and ends after midnight shows its start and `Until 06:00 tomorrow`. The 76 px time column keeps these on one line.
- **Long day:** the day column scrolls inside the page (hidden scrollbar) while Next 7 days and Progress stay in view; a 30 px fade marks more below. Rows keep their 44 px pitch; Overdue stays after the day’s items as shipped.
- **Week empty:** a day with nothing says `Nothing planned` in the muted colour; a day with items keeps its summary (`1 task · 1 event`, `2 tasks · 1 event`, a title or a time).
- **Loading:** greeting, skeleton subtitle, spinner + `Loading today` at the right of the header, stat labels with skeleton values, six skeleton rows and five quiet week rows; nothing appears until 400 ms have passed; New task disabled; no Progress while loading.
- **Error:** `Couldn’t open your planner on this device.` / `Nothing was changed. Your other devices still have everything.` / `Try again` in a soft notice at the top of the content; the top row says `Couldn’t save on this device`; New task disabled. Only when the local store reports the failure; not a network error.
- **Offline:** the top-row pill says `Offline · N changes waiting`; tapping it shows the waiting changes (`Waiting to sync`, the sentence, each change with `Edited HH:MM`, `Last synced HH:MM`); the subtitle is `Saturday 7 November · offline`; an unsynced open row’s meta becomes `… · not synced yet`; done rows keep `Done`.
- **Sync failed:** the top-row pill says `Couldn’t sync` in red with a `Retry` secondary pill; the page keeps its content, stats and New task. `Syncing` uses the neutral pill in `nf-controls`.
- On phone (not redrawn here): Today keeps its own header with SyncLine when not synced, the round menu and the New task pill; `A clear day` and its two actions on an empty day, as today.

### Tasks list and board

- Content: 24 px padding; `Tasks` 22/500 + 12 px sub (`7 open`, or `N of M open` when filters are on, or `Board` in board view); `View options` ghost 28 px button at the right of the head (with a chevron). Top row: sync + primary `Add a task`.
- Toolbar: `List` / `Board` view pills (selected ink, the other soft), 12 px gap before the filters, then `Any due date`, `Any priority`, `Any list` soft filter chips; `Search tasks` soft pill at the right. The `Tag` chip and `Filters` + search-icon pills belong to states with tags or a narrow table and are not drawn in the wide sample.
- List table: 44 px rows; columns `22px / minmax(0,1fr) / 120px / 110px / 70px` with 10 px gaps: checkbox, Task (+ tag chips and `· Blocked`), List (dot + name), Due, Priority. Headers 11.5/500 muted at 26 px. Groups: `Overdue` amber, `Today (planned or due)`, `Next week`; group header 28 px with the open count; one hairline per row, top and bottom of each group.
- States: overdue rows take amber for the due text and due label; a due time within the hour is amber, later today plain; a Done-today task stays in place, struck and muted, meta muted, and is not counted; an empty priority cell stays empty; the add field at the foot uses the shipped `Add a task: Call Sam tomorrow 3pm #work !high`.
- View options (List): Group by / Sort by with the chosen row filled and `Selected`; Ascending / Descending; `Show completed tasks` ink toggle; `Completed and deleted` with a chevron. The Board variant changes the labels (Sort within lanes, Show Done lane) — not drawn.
- Board: four equal lanes in a 12 px grid on the sheet, lane fill the quiet soft fill, 10 px padding, lane header `To do` / `In progress` / `Blocked` / `Done` with counts. Cards: hairline, 10 px radius, 13/500 title, 11.5 muted list dot + list + due; a 4 px checklist bar when steps exist (3 of 5 on `Launch brief`); the `…` trigger is `opacity 0` until hover/focus (shown on `Launch brief` here). Done cards are struck and muted. The hint under the board uses the shipped words and keys. Quick add follows.
- Menus/actions: `…` on a card opens `Open`, `Mark done` and `Move to`; Alt+← / Alt+→ moves a focused card one lane; those states are existing behaviour and are not redrawn. Changing Status in the panel moves the card between lanes.

### Task panel and New task

- The panel is a 420 px column with a 1 px left hairline, beside the page at 900 px sheet or wider; the page column becomes 480 px and uses the compact table (checkbox / Task with list under it / Due; no Priority; `Filters` + search icon). The chosen row is filled. On a narrower sheet the panel overlays the page, as today; that overlay state is not drawn.
- Panel: editable title with checkbox and close; rows 31 px with one hairline; the value is a 25 px hit/control with the row’s current value (Tags shows chips + `+` or muted `Add tag`). The open row’s value is filled. Project is a plain select with a chevron, not a popover. Checklist shows `1 of 3`, each step with the done box, struck title when done, and a quiet remove button; `Add a step` field follows. Notes is a 64 px text area. Delete (red ghost) and Complete (primary) at the foot.
- Popovers: 14 px surface, popover fill and blur, shadow; anchored under the row and right-aligned to the panel content; 222 px for menus, 296 px for Due, 292 px for Tags; padding 10–12; each ends with the shared note. The selected menu row is filled and 500 weight; focus starts on the selected row. The Due grid is 7 × 6 with 28 px days (26 px in the New task picker); today/selected is the ink-filled day; out-of-month days are faint; the time field is 34 px; quick pills are 28 px soft pills.
- Tags: search field focused 32 px with a 2 px ring; rows are 30 px with a 16 px checkbox; `Create tag “…”` is 30 px with `Enter` on the right; the note follows. The sample task carries `bug` and `email`; typing `er` leaves `errands` and offers `Create tag “er”`.
- Loading and error: while the planner is not ready the panel shows nothing for 400 ms, then the head skeleton, `Loading this task` and the five skeleton rows (Due, List, Priority, Repeat, Reminder). The compact page shows `Loading tasks` and the top-row `Add a task` is disabled. When the planner is ready and the task is not in it, the panel shows the notice with `Close` and `Try again`; the compact list stays with no filled row and `Add a task` is enabled. Close closes the panel; Try again re-checks; focus follows the existing panel rules.
- New task: the modal covers the whole app with the scrim; dialog 460 px, 14 px radius, 16/500 `New task`, fields as above, 34 px rows for Repeat / Reminder / Priority with chevrons, `Cancel` ghost and `Add task` primary. The due popover is 296 px, left-aligned under the Due line, and contains the same calendar, time, quick pills and `Done`; it may extend past the dialog (portal behaviour) but stays inside the window. Typeable due words and the unreadable hint keep their shipped behaviour; only the calendar-open state is drawn.
- Keyboard: Escape closes the panel or dialog; a menu returns focus to its row/button; the dialog returns focus to the opener; the Due picker returns focus to the Due line; Tab stays in the open dialog/menu as it does today. The click-outside/Escape/focus-return contract is unchanged.

### Controls

- `nf-controls` is a specimen page inside the shell, not a Planner route; no nav item is selected. It exercises every shared Pass 618 control and the real hover/focus/press states. Pass 619 reuses those controls and adds no new ones: filter chips, view pills, selects, toggles, checkboxes, the 14 px popover and the 2 px ring are the same grammar.

### Keyboard, focus and menus

- 2 px solid focus ring in the focus colour (ink in Light, white in Dark/Dim), offset 2 px (fields 1 px); keyboard only — pointer focus shows nothing. The static ring in `nf-controls` is the same ring; the tag search shows the same ring in `nf-task-panel-tags`.
- Tab order follows the visual order: top-row controls, sidebar search, nav, page action, page content, panel/popover. Hit targets: 28 px minimum on desktop, 32 px buttons and 44–50 px rows on touch; phone controls keep 44 px hit areas even where the visible pill is 32 px.
- Search or add keeps `⌘K` on macOS and `Ctrl+K` elsewhere; Enter adds or opens, Escape closes and returns focus to the opener. Keep existing route history and shortcuts; no new shortcut is invented.
- Menus: 30 px rows, first enabled item focused on open, arrows skip disabled rows, Home/End, Escape returns to the trigger, Tab closes, a click outside closes. Menus inside dialogs stay in the dialog (existing behaviour).
- Escape in a phone sheet/drawer closes and returns focus to the top-row toggle; focus never stays on a removed row.

### Narrow and phone

- Phone threshold stays `PHONE_MAX_PX = 767`; phone tab bar Today, Tasks, Calendar, Lists, Search; 50 px status bar + 730 px app area (crop). Phone body 14 px, rows 50 px, tab icons 20 px, labels 10.5 px, bottom padding for the home indicator.
- Lists on phone: `Lists` page title (proposal), `Find a list` 32 px pill, horizontal list chips (Inbox and lists with dots and counts, selected ink, `New list` ghost), then the selected list header (`Groceries`, `6 open`, soft `…`, primary `Add a task`), 50 px task rows, quick add and the tab bar. The round menu stays on Today.
- **Tasks on phone and narrow desktop are not drawn in Pass 619.** The current compact layout (Filters pill, search icon, list with `data-table` columns, the Filters sheet, the board at 480, the task panel overlay at 480/600, phone Tasks and the task panel) is unchanged and remains in the old gallery / `app.css` for the next design pass. Likewise the 900 px window and 1440 wide frame.

### Theme and motion

- One switch (`#th`) sets `data-theme` on the page and `data-th` on every `.app`; remembers `orbyn-nf-th`; `?th=light\|dark\|dim` overrides for captures; Light is the default.
- Hover, focus and press are live in the artifact; menus and buttons use the motion tokens; `prefers-reduced-motion` changes all app transitions to 120 ms linear, stops the caret blink and spinner, and removes the press scale and loops. No layout property is animated.

## Frame table: Pass 618 (accepted baseline)

| Frame id | Title | Size | What it proves |
| --- | --- | --- | --- |
| `nf-today` | Today | 1160 × 700 | Shell, top-row sync + New task, greeting, stats, Today rows, Overdue, Next 7 days, Progress. |
| `nf-today-empty` | Today · Nothing planned | 1160 × 700 | Empty Today keeps the week; one ink CTA in the top row, secondary in-place action. |
| `nf-lists` | Lists | 1160 × 700 | Lists pilot: 248 px lists column, Groceries header, 6 open + 1 done, quick add, counts that add up. |
| `nf-lists-empty` | Lists · Empty list | 1160 × 700 | Empty list, zero count hidden, current empty copy, secondary action + quick add. |
| `nf-lists-offline` | Lists · Offline | 1160 × 700 | Global offline pill, `6 open · offline`, soft notice, two `Not synced yet` rows. |
| `nf-lists-menu` | Lists · List menu | 1160 × 700 | 14 px list menu: Rename focused, Colour, Completed and deleted; trigger filled. |
| `nf-lists-error` | Lists · Couldn’t load | 1160 × 700 | Soft error notice, safe-on-other-devices copy, Open another list + Try again. |
| `nf-shell-collapsed` | Shell · Collapsed rail | 1160 × 700 | 48 px rail, icon-only nav with amber due dot and unread badge, Settings pinned, content reflows wider. |
| `nf-controls` | Controls | 1160 × 700 | Buttons, fields, toggles, status/filter pills, focus + icons, task menu, edge rail, motion constants. |
| `nf-phone-lists` | Phone · Lists | 390 × 730 app + 50 px status bar | Phone Lists: title, search, chips, list detail, 50 px rows, quick add, five-tab bar. |

## Frame table: Pass 619 (Tasks and remaining Today states)

| Frame id | Title | Size | What it proves |
| --- | --- | --- | --- |
| `nf-tasks-list` | Tasks · List | 1160 × 700 | Top-row Add a task; Tasks head + View options; List/Board, filters, Search tasks; three groups, 7 open, done in place, Overdue amber, quick add. |
| `nf-tasks-board` | Tasks · Board | 1160 × 700 | Four lanes with the current 6-card sample, hairline cards, checklist bar, `…` on hover/focus, keyboard hint, quick add. |
| `nf-tasks-view-options` | Tasks · View options | 1160 × 700 | 14 px popover: Group by, Sort by, direction, Show completed tasks, Completed and deleted. |
| `nf-task-panel` | Task panel | 1160 × 700 | 420 px panel beside the compact Tasks list; all rows incl. Project, checklist, notes, Delete / Complete. |
| `nf-task-panel-due` | Task panel · Due | 1160 × 700 | Due picker: November 2026, day 7, time + No time, quick pills, note. |
| `nf-task-panel-repeat` | Task panel · Repeat | 1160 × 700 | Repeat menu: Never selected, Every day…Yearly, Custom…. |
| `nf-task-panel-reminder` | Task panel · Reminder | 1160 × 700 | Reminder menu: None…1 day before, Custom…; 1 hour before selected. |
| `nf-task-panel-status` | Task panel · Status | 1160 × 700 | To do / In progress / Blocked; In progress selected; Done is the checkbox. |
| `nf-task-panel-tags` | Task panel · Tags | 1160 × 700 | Tags chips + `+`; search `er`, errands, Create tag “er”, Enter, note. |
| `nf-task-panel-loading` | Task panel · Loading | 1160 × 700 | 400 ms skeleton: head skeleton, Loading this task, the five rows Due / List / Priority / Repeat / Reminder; page Loading tasks; Add a task disabled. |
| `nf-task-panel-error` | Task panel · Couldn’t open | 1160 × 700 | Shipped error words, Close + Try again in the 420 px panel; compact list stays, no row filled; Add a task enabled. |
| `nf-new-task` | New task | 1160 × 700 | Modal over the app with scrim; filled Title, Due, List, Repeat, Reminder, Priority, Project; Cancel / Add task. |
| `nf-new-task-due` | New task · Due, open | 1160 × 700 | The typeable Due line with its calendar popover: month, time, quick pills, Done. |
| `nf-today-all-day` | Today · All-day events | 1160 × 700 | All day group + Timed header; day 3 of 4; week day 4 of 4; 76 px time column; scrolling day column with fade. |
| `nf-today-overnight` | Today · Events across midnight | 1160 × 700 | Until 06:00, Started yesterday 22:00, Until 06:00 tomorrow; no Timed header; counts. |
| `nf-today-long` | Today · A long day | 1160 × 700 | 15 rows scrolling inside the day column; week and Progress pinned; Overdue below the fold as shipped. |
| `nf-today-week-empty` | Today · Empty days in the week | 1160 × 700 | Quiet `Nothing planned` days in Next 7 days; Sun 8 `1 task · 1 event`; counts add up. |
| `nf-today-loading` | Today · Loading | 1160 × 700 | Greeting, skeleton subtitle, spinner + Loading today, stat labels, six skeleton rows, five skeleton week rows; New task disabled. |
| `nf-today-error` | Today · Error | 1160 × 700 | Persistence failure: notice alone, Try again, red Couldn’t save on this device, New task disabled. |
| `nf-today-offline` | Today · Offline, waiting to sync | 1160 × 700 | Offline pill + waiting popover (change, Edited, Last synced); `· offline` subtitle; `Errands · not synced yet`. |
| `nf-today-sync-failed` | Today · Couldn’t sync | 1160 × 700 | Red sync pill + Retry; page content, stats and New task intact. |

## What this supersedes, proposes, and leaves old

**New in Pass 618 (accepted):** `artifacts/planner-native-feel.html`, `briefs/planner-native-feel/BRIEF.md`, one `artifacts.json` entry. **New in Pass 619:** 21 further sections in the same artifact and this brief update. No old frame, old brief or app source is edited by this pass.

**Proposed beyond the recorded baseline:** the Pass 618 proposals (top-row sync and page action, 44 px rows, one ink CTA, 260 px sidebar, phone Lists title, due dot/unread badge, phone type) still stand. Pass 619 adds: 44 px Tasks rows and 46 px compact rows; the Tasks top-row `Add a task` with View options in the head; the 420 px panel layout and its popovers; the whole-app modal; the Today state treatments listed above (wide time column, bottom fade, error layout, offline popover, red sync pill).

**Replaced once the implementation lands** (the old frames stay in Git and in the old gallery as history):

| Old frame(s) | Replaced by |
| --- | --- |
| `today`, `p-today-empty` | `nf-today`, `nf-today-empty` |
| `lists`, `p-lists-empty`, `p-lists-offline`, `p-lists-error`, `p-list-menu` | `nf-lists`, `nf-lists-empty`, `nf-lists-offline`, `nf-lists-error`, `nf-lists-menu` |
| `phone` list, `p-phone-offline`, list part of `p-phone-empty` | `nf-phone-lists` (online populated only) |
| `p-sidebar-dragging`, `p-sidebar-min`, `p-sidebar-max` | Shell contract + `nf-controls` edge rail; no 180/420/272 pixel frames yet |
| `work-list` | `nf-tasks-list` |
| `work-board` | `nf-tasks-board` |
| `p-view-options-list` | `nf-tasks-view-options` |
| `task-panel` | `nf-task-panel` |
| `p-task-loading` | `nf-task-panel-loading` |
| `p-task-error` | `nf-task-panel-error` |
| `p-row-due` | `nf-task-panel-due` |
| `p-row-repeat` | `nf-task-panel-repeat` |
| `p-row-reminder` | `nf-task-panel-reminder` |
| `task-panel-status-open` | `nf-task-panel-status` |
| `task-panel-tags`, `p-row-tags` | `nf-task-panel-tags` |
| `new-task` | `nf-new-task` |
| `p-due-task` | `nf-new-task-due` |
| `p-today-all-day` | `nf-today-all-day` |
| `p-today-overnight` | `nf-today-overnight` |
| `p-today-long` | `nf-today-long` (order follows current code; see flags) |
| `p-today-week-empty` | `nf-today-week-empty` |
| `p-today-loading` | `nf-today-loading` |
| `p-today-error` | `nf-today-error` (layout follows current code; see flags) |
| `sync-waiting` (offline Today) | `nf-today-offline` |
| `p-today-sync-failed` | `nf-today-sync-failed` |

**Still old / not drawn in Pass 619:** Today goal labels, local-only Today (`p-today-no-name`), multi-day timed events (`p-today-overnight-long`), a full `Syncing` Today frame; Tasks page loading (`Loading tasks`), empty and search states, the narrow Filters sheet, narrow Tasks and phone Tasks; `p-view-options-board`; board card menu, drag, focus, moved and Done-lane-hidden states; the completed view and `p-task-completed`; the List and Priority pickers (`p-row-list`, `p-row-priority`), the Custom repeat dialog, the reminder custom form, the repeat-edit scope dialog, the unreadable typed-due hint; phone Today, phone Lists offline/empty, phone task panel; Calendar, event panel, Projects, Notifications, Settings, account/auth/first run; sharing, attachments, comments and assignee (not built); Booking, context menus (`p-cm-*`), brand and splash; narrow desktop (900 window / 420 sidebar) and wide 1440; Windows title row.

**Old conventions not carried:** 224 px default sidebar, Booking, `Planned` pills, centred titlebar wordmark, 1.6 px icon strokes, bordered raised cards/fields, 40/28 row rhythm, `Delete list`, sharing copy where sharing is not built, the `Anyone` Owner column, the old `to 06:00` copy, the old `Guests`/attendance states of tasks that do not ship.

## Match kit and integration notes

- Pass 618 and 619 frames keep the geometry the kit crops: `.app` content `1160 × 700` with a 1 px frame (1162 × 702); `.app.phone` content `390 × 780` with a 1 px frame (392 × 782) = 50 px status bar + 390 × 730 app area. Verified with the match-kit crop: desktop `x + 1, y + 1, 1160 × 700`; phone `x + 1, y + 51, 390 × 730`. All 93 theme × frame crops are exact (90 desktop, 3 phone).
- The `0521ffd` kit already reads the native gallery for `designPage: "native"` (`planner-native-feel.html` from `origin/main`, or `ORBYN_NATIVE_DESIGN_FILE`); the old `.tb` hide line is a no-op because native frames use `.topbar`, and the 44 px row is compared as part of the design. The new `nf-*` ids need entries in `web/tools/match/frames.json` when these surfaces are built; the ids here are the mapping keys.
- The frame gallery is a vertical gallery (all frames visible), not the Engineering single-frame viewer; the theme switch sets `data-th` on every `.app`, as the old Planner gallery did.
- Captures are not committed. Scratch captures and verification scripts live outside Git.

## Verification

Done on 16 December 2026 against the checked-in artifact, in headless Chromium (1×, fonts loaded):

- **Frames:** 31 sections, one `.app` each, in gallery order (10 from Pass 618, 21 from Pass 619); 93 theme × frame crops; desktop crops 90/90 `1160 × 700`, phone crops 3/3 `390 × 730`; the phone crop starts at the `Lists` title and excludes the status bar; no rounded corner or page background leaks into a crop.
- **Theme switch:** clicking Light → Dark → Dim → Light updates `data-theme`, all 31 `data-th` values and `aria-pressed`; computed sheet/sidebar are `rgb(255,255,255)`/`rgb(249,249,250)` Light, `rgb(0,0,0)`/`rgb(10,10,10)` Dark, `rgb(22,22,22)`/`rgb(16,16,16)` Dim. A stored choice survives reload; `?th=dim` overrides.
- **Errors:** no page errors, console errors or failed requests in all three themes; Google Fonts loaded.
- **Layout:** no element extends past its app (the scrolling Today day column in `nf-today-all-day` and `nf-today-long` is the one deliberate scroller; its clipped rows are masked); no unplanned scroll container clips its content (`scrollHeight` ≤ `clientHeight` for `.content`, `.list-body`, `.tasks-compact`, `.task-panel`, `.sheet`, `.sidebar`, `.panel-layout`); no horizontal page overflow at 1280; every stage fits without scrolling. The New task due popover lands 21 px inside the app; the offline waiting popover and all panel popovers stay inside it, and the loading skeleton and error notice stay inside the 420 px panel.
- **Focus and motion:** shown focus states compute a 2 px solid ring (button offset 2 px, field offset 1 px, tag search 2 px); with `prefers-reduced-motion: reduce`, transitions are `0.12s linear`, the caret animation is `none` and the spinner stops.
- **HTML:** tag stack balanced with no stray text; 31 frame sections; 29 symbols and 551 `<use>` icons; the five stray leading `+` markers left before sections by the previous commit are removed; the HTML4-era `tidy` flags only SVG/HTML5 elements as unknown after the font URL ampersands were escaped.
- **Not run:** the Planner app match kit and app tests, because this pass changes no app code. Reviewed by eye: all 21 new frames in Light, plus Dark and Dim spot checks (Tasks list, board, view options, task panel and its loading and error states, New task, all-day Today, offline Today, loading).

## Open choices and flags for review

1. **Top row:** no page title; pages keep their own heading. Confirm, or carry the page name in the bar as Engineering’s Inbox/Crew do.
2. **Rows:** 44 px Today/Lists/Tasks, 46 px compact Tasks, 32 px week (old 40/28). Confirm, or keep 40 and redraw.
3. **Empty states:** one ink CTA per screen, secondary in-place action. Confirm the emphasis change; copy is unchanged.
4. **Ink toggles and neutral sync:** Engineering’s shipped toggle is blue; this design keeps ink and amber/red semantics only. Confirm.
5. **Phone Lists title:** the proposed `Lists` title above the search. Confirm, or drop it to keep the current phone layout exactly.
6. **Menu contents:** no destructive row on the list menu (current app); old `Delete list` dropped. Confirm that removal is intended; the destructive row is on the task menu specimen only.
7. **Today time column (flag):** 44 px cannot hold `All day` or `Until 06:00`; the all-day and overnight frames widen it to 76 px. Widen Today’s time column (and redraw the 44 px base) or shorten the overnight copy. Confirm.
8. **Long day (flag):** current code puts Overdue after the day’s items; the old frame put it first. Frame follows code. Confirm whether to change the order in app code.
9. **Scroll fade (flag):** the frames add a 30 px bottom fade to a scrolled day column; the current page clips at the edge. Confirm adding the fade.
10. **Today error layout (flag):** the current code shows the notice alone and the top row says `Couldn’t save on this device`; the old frame showed the greeting and a synced pill. Frame follows code; confirm whether to restore the greeting.
11. **Tasks actions (confirm):** `Add a task` in the top row, `View options` in the page head. Or keep both in the page head until the shell owns page actions on every page.
12. **Panel loading and error (confirm):** `nf-task-panel-loading` shows the page’s shipped `Loading tasks` line (no toolbar or table) with `Add a task` disabled; `nf-task-panel-error` keeps the compact list with no filled row and `Add a task` enabled, using the soft notice (source: `red-ring` card) with the shipped words and actions. Confirm these two placements.
13. **Wording by surface (flag):** the panel’s Repeat menu says `Every day` / `Every weekday` and Reminder says `At time`; the New task select says `Daily` / `Weekdays` and `At the due time`. Both ship; the frames use each where it lives.
14. **Sample choices (confirm):** board uses the current 6-card fixture (no third To do card); the panel shows the Project row because a project exists; the Tags sample types `er` so only `errands` + `Create tag “er”` show; Ascending/Descending are pills rather than a segmented control.
15. **Not drawn yet:** Today goal labels, multi-day timed events, a full Syncing Today frame; Tasks page loading/empty/search, narrow Tasks and the Filters sheet, board card menu/drag/focus; List/Priority pickers and custom repeat/reminder dialogs; phone Tasks, task panel, phone offline/empty Lists; narrow desktop and wide 1440; Windows title row; the old `p-today-no-name` local-only Today.

## Adding or changing a frame

Direct HTML/CSS; no generator or scratch file is needed. Copy the nearest `section.frame` in `artifacts/planner-native-feel.html`, give it a new `id` and `fid`, keep desktop `.app` content at 1160 × 700 (phone 390 × 780 with the 50 px status bar), set `data-th="light"` (the switch overrides it), and use the shared classes and the tokens at the top of the style. Pass 619’s CSS begins at `/* ===== Pass 619: Tasks, task panel, new task and the remaining Today states (nf-2) ===== */`; new icons are `i-x`, `i-chevron-left` and `i-chevron-right`. Add the id to the frame index and the tables in this brief. Use the `nf-` prefix for Planner native-feel frames; do not edit old frames in `planner-designs.html` for this set.
