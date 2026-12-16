# Orbyn Planner · Native feel · Pass 618

Design source for the first Planner native-feel slice: the shell, shared controls, Lists and Today. Frames are illustrative states, not a release or verification record. This pass changes design files only; no Planner code, route, shortcut, data, sync or account contract changes.

- **Artifact:** [planner-native-feel.html](../../artifacts/planner-native-feel.html) — 10 frames in a vertical gallery, one Light / Dark / Dim switch, all frames visible.
- **Pass / version:** Pass 618 · native feel `nf-1` · 16 December 2026. App slices cite `Frames built: <ids> @ nf-1`.
- **Plan:** `docs/work/planner-native-feel-redesign.md` in the workspace checkout (stages 0 and 1).
- **Status:** first slice ready for review. The old Planner Designs gallery is not edited; this set is additive. Sharing, Booking and “Planned” labels are not drawn because they are not built.
- **Publication:** no published URL yet; [artifacts.json](../../artifacts.json) lists the file without a server URL.

## Baseline and authority

- **Engineering** `origin/main` at `27ddd6529`: `web/src/styles/tokens.css`, `base.css`, `shell.css`, `web/src/app/TitleBar.tsx`, `web/src/ui/native/native.css`; the `docs/workspace-review/after/*.png` captures; the Pass 617 [Engineering brief](../engineering-design-match/BRIEF.md) and [native-feel tokens](../../tokens/orbyn-native-feel-tokens.json) v2.0.0.
- **Planner** `main` at `535798b`: `web/src/features/lists/ListsPage.tsx`, `web/src/features/tasks/QuickAddField.tsx`, `web/src/features/today/TodayPage.tsx`, `web/src/features/sync/SyncLine.tsx`, `web/src/app/nav.ts`, `web/src/ui/product/sidebarWidth.ts` and `web/src/styles/app.css` for current copy, structure, sizes and behaviour.
- **Old designs:** [Planner Designs](../../artifacts/planner-designs.html) (264 sections; the app inventory cites v73) for Planner objects, copy and states, used as a checklist rather than a template.
- **Sizes:** [match kit](../../../orbyn-planner/docs/match-kit.md) — desktop `1160 × 700`, phone `390 × 730`.
- **Stale references:** `docs/design.md`, the old house rules and the old 224 px sidebar are not used for this set. Where the token JSON and shipped Engineering CSS differ, the shipped CSS wins, as the plan says.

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
| Popover / shadows | `rgb(255 255 255 / 96%)`; `0 10px 28px …` | `rgba(18,18,20,.92)`; `0 12px 32px …` | `rgba(26,26,28,.94)`; `0 12px 30px …` |

- **User content colours** (list dots and calendar swatches): blue, green, purple, orange — `#2563eb`, `#16a34a`, `#7c3aed`, `#ea580c` Light; `#60a5fa`, `#4ade80`, `#c084fc`, `#fb923c` Dark and Dim. They are the only saturated hues inside the app besides the traffic lights.
- **Radii:** pill 999; menus, cards, notices 14; controls and fields 10; icon buttons 7–8; phone 40. **Shadows:** popover/heavy float only; no bordered cards.
- **Controls:** pill buttons 32 px (28 small), 13 px/500; hairline secondary; ghost; red danger; disabled 48%; press 0.98. Search 32 px pill; select 32 px; field 36 px; toggle 34 × 20; checkbox 16; status pill 20; filter pill 28; menu rows 30 inside a 14 px surface.
- **Type:** Geist 400 / 500 / 600; page title 22/500/28; section 18/500/24; list title 18/500; body 13/400/19; nav and labels 13/500; meta 12; micro 11–11.5; time 11 mono; phone body 14; JetBrains Mono for time, `kbd` and spec labels.
- **Icons:** one 16 px family (18 rail, 20 phone tabs; 12–14 in pills), 24 viewBox, 1.5 stroke so the rendered stroke is about 1 px.
- **Motion:** transform and opacity only; `--spring-snappy: cubic-bezier(.22, 1.12, .36, 1)`; hover/focus 150 ms; menus 200 ms with a 4 px lift; no loops; `prefers-reduced-motion`: 120 ms linear, no press scale, caret still.

## Baseline decisions recorded as assumptions

- Use the current Engineering web tokens as the baseline: the surfaces, text steps, selection, 6.5% / 7.5% / 8% hairlines, soft fills and hairline control grammar above.
- Shell: 260 px sidebar, 180–420 resize, 16 px edge rail, double-click reset, 48 px collapsed rail, 44 px top chrome, one unified top row, no titlebar wordmark.
- Planner navigation stays Today, Tasks, Calendar, Lists, Projects, Notifications; Settings is pinned in the footer.
- Native grammar: pill buttons (primary ink, 32 px), secondary hairline pill, borderless soft status and filter pills, 14 px elevated floating menus, 32 px search, one 1 px icon family, GPU-only spring motion, 120 ms reduced motion, 2 px keyboard focus ring.
- Amber means due, overdue or waiting on the person; red means failure or destructive; list and calendar colours are user content; blue and green are not interface status colours.
- No shipped “Planned” labels, no Booking item, no copied Engineering Chat / Crew / Code / review screens.
- Keep Planner’s IA, routes, shortcuts, data, sync, offline, undo and account flows. Task rules (`web/src/core/planner`), sync and account modules, routes, shortcuts, persistence and permission paths are not to change in behaviour for this slice.

## What the shell owns: mandatory changes vs illustrative parts

This is the answer to what the app should expect to build; the rest of the brief repeats it per screen. **Mandatory** means the design expects it when the slice is implemented and matched; **illustrative** means it is sample data, OS chrome or a specimen that does not create a product requirement.

| Area | Frames | Mandatory app change | Illustrative / not required |
| --- | --- | --- | --- |
| **Top row ownership** | all desktop | The shell owns one 44 px row across sidebar and sheet on desktop: window controls, sidebar toggle, Back, Forward on the left; the global sync state and a **page-action slot** on the right. Pages no longer draw their own top bar. No page name or wordmark in the row; pages keep their own headings. | Traffic lights are drawn as macOS reference; the packaged app draws them and a browser build has none. The Windows title row (its own menu button and caption controls, on the 44 px chrome baseline) is not drawn; check it in the shell slice. |
| **Global sync** | `nf-today`, `nf-today-empty`, `nf-lists`, `nf-lists-offline`, `nf-shell-collapsed`, `nf-controls` | Move `SyncLine` out of the Today page header into the shell, shown on **every desktop page**. Keep the existing state machine, hold timing, waiting-change list, Retry and copy: `Synced · N devices`, `Syncing`, `Offline · N changes waiting`, `Couldn’t sync` + Retry, `On this device`, `Couldn’t save on this device`, `Not saved on this device`. Only the location and visual grammar change to a 24 px borderless pill in the top row. Today no longer renders `SyncLine`. | The “3 devices” and “2 changes” values are sample data. The waiting-change popover under the pill is not redrawn; existing behaviour stays. “Couldn’t sync + Retry” is in `nf-controls` as a pill and button specimen, not in a full state frame yet. Phone keeps its current rule: sync shows only when not synced (Today header, menu, Calendar). |
| **Today page actions** | `nf-today`, `nf-today-empty`, `nf-shell-collapsed` | The Today page header keeps only the greeting and subtitle on desktop; `New task` moves from the page header into the top-row page-action slot. The page still owns its stats, Today and Overdue rows, Next 7 days, Progress and empty block. | The exact slot API is an implementation choice; the shell must be able to receive a page action. |
| **Lists actions** | `nf-lists*` | The top row has **no** action on Lists. The detail header keeps `…` and the primary `Add a task`; `New list` stays at the foot of the lists column. | The `…` menu opening under the trigger and the filled trigger are expected menu behaviour, not a new control. |
| **Empty states** | `nf-today-empty`, `nf-lists-empty` | Keep the current copy; enforce **one ink CTA per screen**: Today’s primary `New task` is in the top row, so the empty block’s `Add a task` becomes a secondary hairline pill; Lists’ primary `Add a task` is in the list header, so its empty block’s `Add a task` is secondary and the quick-add field follows. | The empty-block height and top padding are illustrative. |
| **Row rhythm** | `nf-today`, `nf-lists*`, `nf-shell-collapsed`, `nf-phone-lists` | Today and Lists rows are **44 px minimum** with one hairline per row; week-list rows are 32 px; phone rows are 50 px; the list header is 62 px. This is a deliberate change from the current 38 px `.row` and 40 px `.tr` (`web/src/styles/app.css`). | If 40 px must stay, the frames need redrawing first; do not stretch rows in code only. |
| **Sidebar** | all desktop | Default width **260 px** (currently `SIDEBAR_DEFAULT = 224` in `web/src/ui/product/sidebarWidth.ts`; update the constant and its tests). Range 180–420, 16 px steps, 16 px edge rail with a 3 px pill on hover/drag, width chip while dragging, double-click resets to 260, width remembered per device. 48 px collapsed rail with Search, icon nav, amber due dot, unread badge and Settings pinned. Collapse toggle is in the top row. | The collapsed rail is shown on Today only; the same rail applies on every page. |
| **Lists menu contents** | `nf-lists-menu` | **No menu content change.** The current app has `Rename`, `Colour`, `Completed and deleted` (and Inbox only `Completed and deleted`); the frames match it. The old gallery’s `Delete list` is stale and is not carried. | The destructive menu row is drawn only on the task menu in `nf-controls` (`Open`, `Duplicate`, `Copy link`, `Delete`, from the existing task menu); that menu is a specimen for this pass. |
| **Lists copy** | `nf-lists*` | **No copy change.** `No tasks in Errands`, `Add the first one, or move a task here from another list.`, `Couldn’t load Errands`, `The list is safe on your other devices. Check your connection and try again.`, `Open another list`, `Try again`, `You’re offline. Everything here is saved on this device and will sync when you’re back.`, `Not synced yet`, `6 open · offline`, `Add a task: Post the parcel tomorrow` all match the current source. The old gallery’s “Add one…” is stale. The quick-add field stays at the foot of the list in populated, empty and offline states; the error frame omits it because the list did not load. `ListsPage` already renders it. | The sample tasks, dates and counts are illustrative. |
| **Today copy** | `nf-today`, `nf-today-empty` | **No copy change.** `Good morning`, `Nothing planned today`, `No events or tasks. Add one, or look at the week.`, `Today`, `Overdue`, `Coming up`, `Done today`, `Next 7 days`, `Progress`, `Spring launch`, `70% · goal today` are unchanged. `3 events, 4 tasks` and the counts are sample data. | Rows, places, durations and dates are sample data. |
| **Controls** | `nf-controls` | Adopt the control grammar across the touched screens: ink pill buttons, hairline secondary, borderless soft status/filter pills, 32 px search, 32 px select, 36 px field, ink toggle, 14 px menu, 2 px keyboard ring, 1 px icons, motion constants. | The page itself is a specimen, not a route; it has no active nav item. The task menu, the “260” width pill, the static focus ring and pressed sample are illustrative. |
| **Phone** | `nf-phone-lists` | Keep the current phone navigation and layout: search, horizontal list chips, selected list header and add field, five-tab bar (Today, Tasks, Calendar, Lists, Search), round menu only on Today, phone rows 50 px, phone body 14 px. | The **`Lists` page title** above the search is a proposal; the current build has no Lists page title (the old phone frame used the list name as the title). Drop it if phone layouts must stay verbatim and let `Groceries` be the 22 px heading. The status bar is device chrome. |
| **Theme and motion** | all | Light `#f9f9fa`/`#fff`, Dark `#0a0a0a`/`#000`, Dim `#101010`/`#161616`; one switch updates every frame; remembered. Motion and reduced motion as above. Toggles and sync are ink/neutral, not Engineering’s blue; only amber and red carry semantics. | Default theme is Light; the switch remembers the choice and accepts `?th=light\|dark\|dim`. The old gallery followed the OS; this one does not. |

**In one sentence:** the shell owns the 44 px row, the global sync state, a page-action slot and the sidebar; pages own their headings, content, list-header actions and empty/error copy; the only mandatory copy/flow changes are none — the visible changes are where sync and Today’s action live, the 44 px rows, the 260 px sidebar default, the new visual grammar and the phone Lists title if accepted.

## Interaction contract

### Shell and top row

- 44 px row across the full window; sidebar `260 px`, sheet `minmax(0, 1fr)` with a 1 px hairline between them. The row is part of the design and is not hidden for matching.
- Left: macOS traffic lights, sidebar toggle (28 px, 7 px radius, 1 px icons), Back, Forward (dim when empty). Top row left padding 16; lights lane 64 px.
- Right: global sync pill; then the page-action slot. Today fills it with the primary `New task` pill; Lists and Controls leave it empty. Right padding 24, gap 8.
- The row has no background of its own: the sidebar colour shows under its left part and the sheet colour under its right part; the sheet hairline runs full height. It is one row and never scrolls with the content.
- Window controls: when the sidebar is collapsed the left controls stay left; at 48 px the traffic lights still sit in the window corner and the controls overlay the sheet’s top edge. On Windows, use the same content in one row with the menu button and caption controls; the 40 px Engineering frame variant is checked in the shell slice, not drawn here.

### Sidebar, rail and resize

- 260 px default, 180–420 range, 16 px arrow/step increments, double-click resets to 260; the width lives on this device (`orbyn-planner.sidebar-width` today).
- The 16 px edge rail is invisible at rest. On hover or keyboard focus it shows a 3 px ink pill on the hairline; while dragging the width chip reads `260` or `180 · minimum` / `420 · maximum` (the existing `SidebarRail` behaviour). The rail is a focusable separator with arrows; it is hidden on phone and when collapsed.
- Sidebar content: `Search or add` 32 px pill with `⌘K` / `Ctrl+K`; nav rows 32 px (Today, Tasks, Calendar, Lists, Projects, Notifications) with 16 px icons, 13 px/500 labels and right counts (`4 due` amber, unread count muted); 260 px default means labels do not truncate at default; at 180 px labels ellipsis before badges, never wrap. Settings is pinned in the footer above the bottom edge with a hairline.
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
- On phone (not redrawn here): Today keeps its own header with SyncLine when not synced, the round menu and the New task pill; `A clear day` and its two actions on an empty day, as today.

### Controls

- `nf-controls` is a specimen page inside the shell, not a Planner route; no nav item is selected. It exercises every shared control and the real hover/focus/press states. The type steps are not in the specimen, only in the frames themselves.

### Keyboard, focus and menus

- 2 px solid focus ring in the focus colour (ink in Light, white in Dark/Dim), offset 2 px (fields 1 px); keyboard only — pointer focus shows nothing. The static ring in `nf-controls` is the same ring.
- Tab order follows the visual order: top-row controls, sidebar search, nav, page actions, content, menu. Hit targets: 28 px minimum on desktop, 32 px buttons and 44–50 px rows on touch; phone controls keep 44 px hit areas even where the visible pill is 32 px.
- Search or add keeps `⌘K` on macOS and `Ctrl+K` elsewhere; Enter adds or opens, Escape closes and returns focus to the opener. Keep existing route history and shortcuts; no new shortcut is invented.
- Menus: 30 px rows, first enabled item focused on open, arrows skip disabled rows, Home/End, Escape returns to the trigger, Tab closes, a click outside closes. Menus inside dialogs stay in the dialog (existing behaviour).
- Escape in a phone sheet/drawer closes and returns focus to the top-row toggle; focus never stays on a removed row.

### Narrow and phone

- Phone threshold stays `PHONE_MAX_PX = 767`; phone tab bar Today, Tasks, Calendar, Lists, Search; 50 px status bar + 730 px app area (crop). Phone body 14 px, rows 50 px, tab icons 20 px, labels 10.5 px, bottom padding for the home indicator.
- Lists on phone: `Lists` page title (proposal), `Find a list` 32 px pill, horizontal list chips (Inbox and lists with dots and counts, selected ink, `New list` ghost), then the selected list header (`Groceries`, `6 open`, soft `…`, primary `Add a task`), 50 px task rows, quick add and the tab bar. The round menu stays on Today.
- Narrow desktop (a 900 px window with the sidebar at 420 px; Today at 480, Lists list column at 200) is **not drawn** in this set. The current rules in `app.css` (Today stacks below 560 px; Lists column becomes 200 px, then chips) stay until the next design pass draws those states.

### Theme and motion

- One switch (`#th`) sets `data-theme` on the page and `data-th` on every `.app`; remembers `orbyn-nf-th`; `?th=light|dark|dim` overrides for captures; Light is the default.
- Hover, focus and press are live in the artifact; menus and buttons use the motion tokens; `prefers-reduced-motion` changes all app transitions to 120 ms linear, stops the caret blink, and removes the press scale and loops. No layout property is animated.

## Frame table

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

## What this supersedes, proposes, and leaves old

**New in this pass (additive):** `artifacts/planner-native-feel.html`, `briefs/planner-native-feel/BRIEF.md`, one `artifacts.json` entry. No old frame, old brief or app source is edited.

**Proposed beyond the recorded baseline** (accept or change before the pilot):

- Sync moves from Today’s header to the shell top row on every desktop page; Today’s `New task` moves into the same row; the row carries no page title.
- 44 px Today/Lists rows and 32 px week rows (old: 40/28; current 38–40).
- Empty states use a secondary in-place action when the primary CTA is already on screen; Today and Lists empty copy is unchanged.
- Sidebar default 260 px (old/current 224), with the same 180–420 range and 16 px step.
- The `Lists` page title on phone.
- Tasks due dot on the collapsed rail (6 px amber), unread Notifications badge, and the soft `…` trigger; the task menu is drawn only as a control specimen.
- Type in the phone frame: 22 px page title (Lists), 18 px detail title (Groceries), 14 px rows; the desktop keeps 13 px body.

**Replaced for the first slice once merged** (the old frames stay in Git and in the old gallery as history):

| Old frame(s) | Replaced by |
| --- | --- |
| `today`, `p-today-empty` | `nf-today`, `nf-today-empty` |
| `lists`, `p-lists-empty`, `p-lists-offline`, `p-lists-error`, `p-list-menu` | `nf-lists`, `nf-lists-empty`, `nf-lists-offline`, `nf-lists-error`, `nf-lists-menu` |
| `phone` list, `p-phone-offline`, list part of `p-phone-empty` | `nf-phone-lists` (online populated only; phone offline/empty lists stay old for now) |
| `p-sidebar-dragging`, `p-sidebar-min`, `p-sidebar-max` | Shell contract + `nf-controls` edge rail; no 180/420/272 pixel frames in this set yet |
| `p-list-menu` | `nf-lists-menu`; the old `Delete list` item is dropped to match the current app |

**Still old until the next pass:** Today loading, error, syncing, sync-failed, all-day, long day, goal labels, week empty, overnight; `p-today-no-name` (local only); `p-lists-loading`; `p-lists-no-results`; Tasks, Calendar, Projects, Notifications, Settings, account, auth, first run, Booking, sharing, completed/deleted, context menus (`p-cm-*`), brand and splash; phone Today, Tasks, Calendar, offline, empty and menu; narrow desktop and wide 1440; Windows title row.

**Old conventions not carried:** 224 px default sidebar, Booking, `Planned` pills, centred titlebar wordmark, 1.6 px icon strokes, bordered raised cards/fields, 40/28 row rhythm, `Delete list`, sharing copy where sharing is not built.

## Match kit and integration notes

- The frames keep the old geometry so the existing crop works: `.app` content `1160 × 700` with a 1 px frame (1162 × 702); `.app.phone` content `390 × 780` with a 1 px frame (392 × 782) = 50 px status bar + 390 × 730 app area. Verified with the match-kit crop: desktop `x + 1, y + 1, 1160 × 700`; phone `x + 1, y + 51, 390 × 730`. All 30 theme × frame crops are exact.
- Before the Lists pilot can be matched, the kit needs two small changes: read `artifacts/planner-native-feel.html` (or add a `designPage` option) and **do not hide the top row** — the old kit hides `.tb`, and the new row is `.topbar`, which is part of the design now. Keep the phone status-bar crop. The kit selects `#<id> .app`, which works unchanged.
- The frame gallery is a vertical gallery (all frames visible), not the Engineering single-frame viewer; the theme switch sets `data-th` on every `.app`, as the old Planner gallery did.
- Captures are not committed. Scratch captures and verification scripts live outside Git.

## Verification

Done on 16 December 2026 against the checked-in artifact, in headless Chromium (1×, fonts loaded):

- **Frames:** 10 sections, one `.app` each, ids in the required order; 30 theme × frame crops; desktop crops 27/27 `1160 × 700`, phone crops 3/3 `390 × 730`; the phone crop starts at the `Lists` title and excludes the status bar; no rounded corner or page background leaks into a crop.
- **Theme switch:** clicking Light → Dark → Dim → Light updates `data-theme`, all 10 `data-th` values and `aria-pressed`; computed sheet/sidebar are `rgb(255,255,255)`/`rgb(249,249,250)` Light, `rgb(0,0,0)`/`rgb(10,10,10)` Dark, `rgb(22,22,22)`/`rgb(16,16,16)` Dim. A stored choice survives reload; `?th=dim` overrides.
- **Errors:** no page errors, console errors or failed requests in all three themes; Google Fonts loaded.
- **Layout:** no element extends past its app; no scroll container clips its content (`scrollHeight` ≤ `clientHeight`); no horizontal page overflow at 1280; every stage fits without scrolling.
- **Focus and motion:** shown focus states compute a 2 px solid ring (button offset 2 px, field offset 1 px); with `prefers-reduced-motion: reduce`, transitions are `0.12s linear` and the caret animation is `none`.
- **HTML:** tag stack balanced with no stray text; 10 frame sections, 26 symbols, 180 `<use>` icons; the HTML4-era `tidy` flags only SVG/HTML5 elements as unknown after the font URL ampersands were escaped.
- **Not run:** the Planner app match kit and app tests, because this pass changes no app code. The design was also reviewed in the rendered gallery in Light, Dark and Dim (Today, Lists, Lists states, collapsed rail, controls, phone).

## Open choices for review

1. **Top row:** no page title; pages keep their own heading. Confirm, or carry the page name in the bar as Engineering’s Inbox/Crew do.
2. **Rows:** 44 px Today/Lists and 32 px week (old 40/28). Confirm, or keep 40 and redraw.
3. **Empty states:** one ink CTA per screen, secondary in-place action. Confirm the emphasis change; copy is unchanged.
4. **Ink toggles and neutral sync:** Engineering’s shipped toggle is blue; this design keeps ink and amber/red semantics only. Confirm.
5. **Phone Lists title:** the proposed `Lists` title above the search. Confirm, or drop it to keep the current phone layout exactly.
6. **Menu contents:** no destructive row on the list menu (current app); old `Delete list` dropped. Confirm that removal is intended; the destructive row is shown on the task menu specimen only.
7. **Not drawn yet:** Lists loading skeleton, narrow desktop (900 window / 420 sidebar) and wide 1440, Today sync-failed/loading/error, phone offline/empty Lists, the offline waiting-change popover, and the Windows title row. Draw them before those states are built; the old frames remain the reference for now.

## Adding or changing a frame

Direct HTML/CSS; no generator or scratch file is needed. Copy the nearest `section.frame` in `artifacts/planner-native-feel.html`, give it a new `id` and `fid`, keep desktop `.app` content at 1160 × 700 (phone 390 × 780 with the 50 px status bar), set `data-th="light"` (the switch overrides it), and use the shared classes and the tokens at the top of the style. Add the id to the frame index and the table in this brief. Use `nf-` prefix for Planner native-feel frames; do not edit old frames in `planner-designs.html` for this set.
