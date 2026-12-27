# Orbyn House Rules — Shared Cross-Product UI/UX Standards

Applies across all Orbyn product repositories: `orbyn-engineering`, `orbyn-planner`, `orbyn-compute`, `orbyn-account`, `orbyn-notes`, `orbyn-recap`, `orbyn-doc`, and `orbyn.dev`.

---

## 1. Left Sidebar Rhythm

- **Rail width:** `224px` default, user-resizable from `180px` to `420px` via an invisible `16px` edge rail (`2px` indicator on hover/focus/drag; double-click resets to `224px`).
- **Search trigger:** `Quick jump` (`⌘K`) compact button (`32px` height, `border: 0`, `9px` border radius, `var(--raise)` fill, borderless `⌘K`).
- **Navigation rows:** `28px` single-line rows (`6px` border radius). Primary nav items stay compact (`New thread`, `Pull requests`, `Crew`, `Usage`, `Scheduled` in Engineering) with zero verbose subtitles or noisy badges.
- **Project / group headers:** `11.5px` semibold (`font-weight: 600`), quiet muted count on the right, and hover/focus-only action buttons (`+`, collapse chevron).
- **Session / item rows:** `28px` single-line rows (`6px` radius) with title + at most one right-aligned signal — either a 3-colour status dot (ink running, amber waiting/needs-you, red failed) or a muted relative time (`2m`, `3h`, `1d`). Never stack nested sub-headers or T3-style visual clutter.
- **Sticky footer:** `Settings` row pinned to the bottom of the rail with a `1px solid var(--line)` top hairline.

## 2. Right Inspector = Browser-Style Tabs (Zero Overlapping Drawers)

- **Aligned `44px` tab strip:** Right inspector header is `44px` tall, aligned on the exact baseline of the main content top bar with a shared `1px solid var(--line)` bottom hairline.
- **Switchable, closable tabs:** Each inspector view (`Changes`, `Files`, `Memory`, `Details`, `Terminal`, `Browser`, `Review`) lives as a compact closable browser-style tab (`Title ×`) alongside a `+` new-tab picker button.
- **Zero overlapping drawers:** Never render a floating slide-over drawer over a side panel or leave a broken sliver behind an overlay. Every inspector tool opens inside the right tab strip or replaces the active tab cleanly.

## 3. Top-Bar Control Budget

- **Unified `44px` chrome:** Desktop window controls share the `44px` top row cleanly. Never place an app mark, logo, or decorative wordmark in the titlebar. **Exceptions:** the app's own mark and name sit centred in the row, non-interactive, in two apps only. **Orbyn Notes desktop:** they go below `761px` (`notes-title-bar-tabs.html`). **Orbyn Planner desktop and web:** they go at `980px` and below (`planner-title-bar-tabs.html`).
- **Max 3 right-side controls on content headers:** Thread and view top bars carry title + branch/context pill on the left and **at most 3 controls** on the right (in Engineering: `Git ▾`, Right-panel toggle `⌘\`, and `…` overflow menu). Secondary actions (`Details`, `Terminal`, `Memory`, archive) live inside the `…` menu or right-panel `+` picker — never as competing top-bar buttons.

## 4. Less-Text Policy

- **Empty states:** Maximum **6 words** + **1 primary action** (plus optional single-word `Manage` footer link where needed). Example: `No project memories` + `Add memory`.
- **No filler copy:** Drop redundant section subtitles, multi-sentence `"No X yet. Things will appear here when..."` paragraphs, and duplicated status labels already shown by a row dot or card header.
- **Single-line density:** Prefer one clean phrase or `title · meta` pair over stacked explanatory captions.

## 5. Three-Colour & Surface Discipline

- **Surfaces:**
  - **Light:** main `#ffffff`, rail `#f6f6f6`
  - **Dark:** main `#0a0a0a`, rail `#000000`
  - **Dim:** main `#161616`, rail `#101010`
- **Three semantic colours only:**
  - **Ink** carries the entire interface (neutral hierarchy, active states, running indicator).
  - **Amber** (`#c2710a` Light / `#fbbf24` Dark; `#8f5004` for small Light text) strictly for action needed / waiting on user.
  - **Red** (`#c22020` Light / `#f05252` Dark) strictly for errors, failed runs, and destructive actions.
- **Typography:** `Geist` (`13px` body, weights `400` and `500`, `600` only on compact headers/badges) and `JetBrains Mono` (code, counts, keycaps, branch names, `font-variant-ligatures: none`).

## 6. Responsive Breakpoints & Viewport Matrix (`1440×900`, `1280×800`, `900×700`, `768×900`, `640×800`, `390×844`)

Every Orbyn web and desktop shell is verified across six canonical viewports before release: `1440×900`, `1280×800`, `900×700`, `768×900`, `640×800`, and `390×844`.

| Viewport | Left Rail | Settings Layout | Right Inspector | Tables / Keybindings / Forms |
| --- | --- | --- | --- | --- |
| `1440×900`, `1280×800` | Pinned `224px` rail | App rail + Settings rail side-by-side | Docked side-by-side (`>= 360px` main) | Multi-column tables & inline rows |
| `900×700` | Collapsible `224px` rail (`>= 960px` pinned) | Auto-collapsed app rail (`<= 1080px`); single Settings rail + `← Back` | Overlay sheet flush at `top: var(--titlebar-h)` (`44px`) + scrim (`<= 960px`) | 3-col tables while container `> 720px` |
| `768×900` | Collapsible rail (auto-collapses for Settings / right overlay) | Single Settings rail + `← Back` | Overlay sheet flush at `top: 44px` + scrim | 2-col stacked cards (`<= 720px` container) |
| `640×800` | Auto-collapsed slide-over drawer + scrim | Compact horizontal scrollable category strip | Overlay sheet flush at `top: 44px` + scrim | 2-row Keybindings (`<= 720px`); stacked sliders (`<= 560px`) |
| `390×844` | Slide-over drawer + scrim (`2px` focus clearance) | Horizontal scrollable category strip + `overflow-wrap: anywhere` | Full-width overlay sheet at `top: 44px` + scrim | Stacked cards, `>= 44px` tap targets, safe-area bars |

- **Left sidebar:** `>= 960px` pinned `224px` rail; `768px–959px` collapsible rail (auto-collapsed when Settings or an overlay right panel opens); `<= 767px` (`640px`, `390px`) auto-collapsed slide-over drawer with backdrop scrim, `Escape` dismiss, close-on-navigation, focus return to the toggle trigger, and `2px` inner padding clearance so focus rings never clip.
- **Settings (Zero Double-Sidebar Squeeze):** At `<= 1080px` (including `900×700`), NEVER show two pinned sidebars (`440px+` combined). Auto-collapse the app rail when Settings is open (or replace it with the Settings category rail + `← Back`), and at `<= 767px` switch to a compact horizontal scrollable category strip (`overflow-x: auto; scrollbar-width: none`) that auto-scrolls the active tab into view.
- **Right Sidebar Tabs:** `>= 1024px` docked side-by-side (`>= 360px` minimum main chat width); `<= 1023px` overlay sheet flush at `top: var(--titlebar-h)` (`44px`, zero `14px` gap) with backdrop scrim (`<= 960px`). The tab strip uses `overflow-x: auto; scrollbar-width: none` with `flex-shrink: 0` on tabs so 1-word labels (`Changes`, `Memory`, `Details`, `Terminal`) never crush to `Cha…`, `Me…`, or `Det…`.
- **Tables, Keybindings & Sliders:** Data tables collapse to stacked 2-column cards below `<= 720px` container width; Keybindings switch from a 3-column table to a 2-row list item (`Action` + full shortcut keycaps + `Edit` on row 1, muted `When` scope on row 2) below `<= 720px`; form and slider rows stack vertically below `<= 560px` container width (`min-width: 0; max-width: 100%`).
- **Top Bar, Toasts, Sticky Bars & Mobile Touch Targets (`<= 640px` / `390×844`):** Single-row `44px` topbar (`0px` horizontal overflow; hide secondary project chip `< 420px` so it never clips); anchor toasts strictly bottom-right (`16px` inset); sticky bottom action bars use opaque `background` + `1px` top hairline + safe-area bottom clearance (`env(safe-area-inset-bottom)`) so they never slice across controls; mobile interactive controls maintain `>= 44px` tap targets (`8px` minimum spacing) per `mobile-web.md`.

## 7. Fluid Workspace Layouts, Providers, Composer & Shipping Hygiene

1. **Topbar + Right-Panel Tab Bar Alignment:** Exact shared `44px` height & continuous `1px solid var(--line)` bottom hairline across the content top bar and right-panel tab strip. Right-panel controls after tabs are strictly **`+`** (new tab / overflow picker), **`⤢`** (expand/restore), and **`×`** (close) — **zero duplicate `…` buttons** and **zero clipped right-edge icons** (`padding-right: 8px; flex-shrink: 0`). Thread topbar right controls stay strictly `<= 3` (`Git ▾`, Right-panel toggle, `…`); move secondary metadata chips (`Linked 1`) to the left context group or inside `Details`.
2. **Non-Centric Fluid Workspace Layouts (Supersedes Centered `960px` Settings):** Settings, Crew (Dashboard, Inbox, Map, Flow, Board, Lanes, Review, Approvals, Trust, Background), Skills, Memory, Usage, Scheduled, Issues, and Pulls use **full-width fluid workspace layouts** (`width: 100%; max-width: none; padding: 24px 32px;`) with left-aligned headers and responsive multi-column grids spreading cleanly across wide displays. **Only Thread chat prose** keeps a centered reading measure (`max-width: 780px–820px; margin-inline: auto`).
3. **No `×` Close Button in Settings:** Remove the `×` button from `.settings-head` completely; users exit via the left sidebar, Back (`⌘[`), or `Escape`.
4. **Single Collapsible `Claude` Provider + Unified `+ Add provider`:** Collapse `Claude (SDK)` and `Claude (CLI)` into ONE expandable `Claude` row (SDK default ticked, CLI mutually exclusive radio/tick inside, single version & update pill). Replace duplicate `+ Add provider` / `+ Add engine` buttons with ONE `+ Add provider` flow covering all 11 `t3code` providers (`Claude`, `Codex`, `OpenCode`, `Cursor`, `Pi`, `Kiro`, `Muse`, `FX`, `ACP`, `Antigravity`, `Grok`).
5. **Taller Auto-Grow Composer + `Full Access` Default:** Composer textarea grows comfortably (`min-height: 52px; max-height: 260px`, ~8–10 visible lines before scrolling, `14px 16px` padding). Default permission mode is **`Full Access`** (`Runs all commands without restrictions`), with clean `Supervised` / `Ask` / `Plan` alternatives.
6. **Containment & Scrollbar Polish:** Rounded scrollable cards use outer `border-radius + overflow: hidden + border` with inner `overflow-y: auto` so scrollbars never paint over rounded corners; Crew Map adds `>= 12px` top inset so top borders never clip; PR branch cells use `min-width: 0; overflow-wrap: anywhere` (or ellipsis + tooltip); Skills shows at most 1 platform-appropriate fallback banner (no Windows advice on macOS) with unclipped action bars.
7. **All 3 Layout Modes (`Console`, `Ledger`, `Reading`):** Primary navigation and bottom footer hierarchy **never invert**. `Quick jump ⌘K` + primary nav stay in the top region, scrollable triage/projects (`Needs you / Failed / Done today` first in Ledger) sit in the middle region, and `Engines` + `Settings` always stay pinned at the bottom (`margin-top: auto`). Reading mode hides the right panel by default and centers the reading column (`max-width: 760px; margin: 0 auto`).
8. **Sidebar Footer Pill & Empty Project Rows:** Status pills in the sidebar footer (`Engines 1`) stay **strictly single-line** (`white-space: nowrap; height: 28px`) — never wrap a count onto a second line. Project headers always display the **full readable project name** with quiet muted count (`0` or blank) on the right — never render inline `"No threads yet"` crushing the project title (`OP or…`).
9. **Zero Shipped `"Planned"` / `"not built"` UI:** `"Planned"` pills and unbuilt-feature notes belong **exclusively** in `orbyn-designs` specs, never in shipped product UI. Omit unavailable metadata rows cleanly, delete stub cards (`"A read that names them is not built."`), and keep diagram legends to visual keys only.

## 8. Cross-App Shell Parity & Calm Workspace Rules (Pass 596)

1. **Sidebar `Quick jump ⌘K` Trigger:** Shared across Engineering and Compute at `height: 32px`, `border: 0`, `border-radius: 9px`, soft raised fill (`var(--raise)`), and a clean borderless `⌘K` keycap (`margin-left: auto`, `var(--mono)`).
2. **`⌘K` Command Palette Modal:** `width: min(560px, calc(100vw - 32px))`, `border-radius: 14px`, elevated surface (`#ffffff` Light / `#141414` Dark / `#1c1c1c` Dim), inset `36px` rounded search input (`Search or jump…`, `1.5px` focus ring, zero inner `ESC` pill), sentence-case muted group headings (`Actions`, `Navigate`, `Settings`, live items), `36px` rows with `16px` (`1.5px` stroke) icons and soft rounded active fill (`var(--sel)`), and a `42px` bottom keycap footer (`↑` `↓` Navigate · `Enter` Select · `Esc` Close).
3. **Calm, Plain-English Settings:** Two top-level nav groups — `Basics` (`General`, `Appearance`, `Providers`, `Chat`) and `Workspace` (`Projects`, `Browser`, `Source control`, `Tools and connectors`, `Keybindings`) — plus a collapsible `▸ Advanced` group (auto-expands on search or direct visit) and a quiet `<AdvancedGroup>` inline disclosure inside `General` and `Providers`.
4. **Compaction & Session UX (`t3code`-parity):** Single-icon `"Context 90% full."` banner with flush-right `"Compact now"`, single-state `"Compacting conversation…"` spinner (no duplicate step), danger error banner with flush-right `"Try again"` + `"×"`, and centered `1px`-hairline transcript dividers (`Conversation compacted · 184k → 19k tokens`, `Context compaction failed`).
5. **Markdown Rendering:** Sanitized GitHub HTML (`<details>`/`<summary>`, blockquotes, lists, inline code, `<kbd>`, `<sup>`/`<sub>`, `<del>`) in PR summaries, and no-blank-line GFM pipe-tables with a flush-right `Copy table` action in Chat.
