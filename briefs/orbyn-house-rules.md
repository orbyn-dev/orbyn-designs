# Orbyn House Rules — Shared Cross-Product UI/UX Standards

Applies across all Orbyn product repositories: `orbyn-engineering`, `orbyn-planner`, `orbyn-compute`, `orbyn-account`, `orbyn-notes`, `orbyn-recap`, `orbyn-doc`, and `orbyn.dev`.

---

## 1. Left Sidebar Rhythm

- **Rail width:** `224px` default, user-resizable from `180px` to `420px` via an invisible `16px` edge rail (`2px` indicator on hover/focus/drag; double-click resets to `224px`).
- **Search trigger:** `Quick jump` (`⌘K`) compact button (`28px` height, `6px` border radius, `var(--raise)` fill).
- **Navigation rows:** `28px` single-line rows (`6px` border radius). Primary nav items stay compact (`New thread`, `Pull requests`, `Crew`, `Usage`, `Scheduled` in Engineering) with zero verbose subtitles or noisy badges.
- **Project / group headers:** `11.5px` semibold (`font-weight: 600`), quiet muted count on the right, and hover/focus-only action buttons (`+`, collapse chevron).
- **Session / item rows:** `28px` single-line rows (`6px` radius) with title + at most one right-aligned signal — either a 3-colour status dot (ink running, amber waiting/needs-you, red failed) or a muted relative time (`2m`, `3h`, `1d`). Never stack nested sub-headers or T3-style visual clutter.
- **Sticky footer:** `Settings` row pinned to the bottom of the rail with a `1px solid var(--line)` top hairline.

## 2. Right Inspector = Browser-Style Tabs (Zero Overlapping Drawers)

- **Aligned `44px` tab strip:** Right inspector header is `44px` tall, aligned on the exact baseline of the main content top bar with a shared `1px solid var(--line)` bottom hairline.
- **Switchable, closable tabs:** Each inspector view (`Changes`, `Files`, `Memory`, `Details`, `Terminal`, `Browser`, `Review`) lives as a compact closable browser-style tab (`Title ×`) alongside a `+` new-tab picker button.
- **Zero overlapping drawers:** Never render a floating slide-over drawer over a side panel or leave a broken sliver behind an overlay. Every inspector tool opens inside the right tab strip or replaces the active tab cleanly.

## 3. Top-Bar Control Budget

- **Unified `44px` chrome:** Desktop window controls share the `44px` top row cleanly. Never place an app mark, logo, or decorative wordmark in the titlebar.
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
