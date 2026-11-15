# Orbyn Notes: Settings, account and sync

Navigation contract 6 of 6 for the Orbyn Notes design board, `artifacts/notes-designs.html`. Draft for agreement before any section is added.

Scope: the Settings sections of the board (`settings-general` and the Settings, account and sync sections after it), plus `sync-states`. Only Settings sections change. Format follows `#journal-phone` on the Journal branch: one section per surface, desktop first, then narrow web and a phone row of several phones with a one-line explanation of how they connect.

## Product facts to keep

- One Orbyn account for Notes, Planner, Studio and Engineering.
- Free works on one device; Plus syncs. Nothing is lost by staying Free.
- Notes are encrypted on the device before upload. Advanced protection is a paid-plan option.
- Export everything at any time, on any plan.
- The CLI and the MCP server act only through grants the person sees, scopes and can revoke, with a log.

## Already designed (desktop only)

| Section | Has | Missing |
|---|---|---|
| `settings-general` | Account row (email, one account), Plan (Free, See Plus), Appearance, Language, Open at login, Week starts | Account switcher, sign out, Plus state |
| `settings-editor` | Font, size, width, Markdown, spelling, backlinks, chip target | Nothing for this contract |
| `settings-sync` | Sync status, devices table, Remove, mobile data, Protection row with Change | Pause, Free limit, conflict entry, what Change opens |
| `settings-study` | Owned by Study | Row stays; page untouched |
| `settings-journal` | Owned by Journal (`feat/notes-journal-web-states`) | Row stays; page untouched |
| `settings-apps` | Planner, Studio, Engineering, browser extensions | Agents: CLI and MCP grants, scope, log, revoke |
| `settings-data` | Export all, export Journal, storage, last export, erase device | Import entry, export progress and done |
| `sync-states` | Synced, Syncing, Offline, Couldn't sync, Local; two banners | Paused, Needs review (conflict), Local · limit reached; the sync popover |
| Elsewhere, not ours | `first-run` sync step, `share` Advanced note, `lock`, `conflict` view | We link into them |

The sidebar footer (Synced badge, Settings) and the account row at the top are drawn on every desktop screen, but nothing shows what clicking them does.

## Gaps by surface

**Desktop**
1. Account menu from the avatar: current account, other signed-in accounts, Add an account, Account and plan, Settings ⌘,, Sign out.
2. Sync popover from the badge: state in words, devices with last seen, Pause sync, Sync settings.
3. `settings-sync` additions: Pause and Resume, conflicts waiting ("2 notes need review", opens the `conflict` view).
4. Free limit reached: what happens when a second device signs in (sheet plus banner).
5. Encryption and recovery: what Protection › Change opens; recovery key; trusted devices. Reuses the account protection flow, not a new one.
6. Agents (CLI and MCP) inside `settings-apps` or as its own section: grants with scope, last used, revoke; activity log; the grant request sheet.
7. `sync-states`: add Paused, Needs review, Local · limit reached.

**Narrow web, under 900px** (none exists for Settings)
8. Settings as a single column: section list first, a section opens full width with Back. The badge and account row live in the collapsed sidebar sheet.

**Phone** (none exists for Settings)
9. Entry: ••• menu sheet with the account row, Settings, and the sync line.
10. Settings list (account card, sections, "In Notes" rows for Editor, Journal, Study, Clips), and one pushed section (Devices and sync).
11. Sync sheet from the "Synced" subtitle in each non-healthy state: offline, paused, needs review, couldn't sync, Free limit.
12. Agents on the phone: view and revoke only.

## Sections to add (proposed)

| Id | Title | Holds |
|---|---|---|
| `settings-account` | Account menu and switching | Desktop menu open; switching to a second account |
| `settings-sync-popover` | Sync status from the sidebar | Popover in Synced and Needs review |
| `settings-sync` (revise) | Sync and devices | Adds Pause and conflicts waiting |
| `settings-free-limit` | Free: one device | Banner and the choice sheet |
| `settings-protection` | Encryption and recovery | Level, recovery key, trusted devices |
| `settings-agents` | Agents: CLI and MCP | Grants, log, request sheet |
| `sync-states` (revise) | Sync states | Eight states instead of five |
| `settings-narrow` | Narrow web, under 900px | List, then a section with Back |
| `settings-phone` | Phone: menu, settings, sync | ••• sheet, Settings list, Devices and sync, sync sheet in Needs review, Free limit |

Existing sections keep their ids; Study and Journal pages are not touched.

## Handoffs

- **Library and editor**: the `conflict` view, note header save states, per-note lock, the narrow sidebar sheet.
- **Journal**: Journal settings and lock (`feat/notes-journal-web-states`).
- **Study**: Study settings.
- **Clips**: browser extension connection rows in Connected apps.
- **Search**: a search for "sync" or "settings" lands on these pages.
- **Orbyn account (site)**: sign-in, checkout and the protection change flow (`previews/account-*.html`).

## Open questions

1. Free limit: when a second device signs in, does it get nothing until the person picks one device? Draft: it asks "Use this device instead?"; the first keeps a read-only copy.
2. Accounts: several signed in at once? Draft: yes, one open at a time.
3. Agents: a section of its own, or rows inside Connected apps? Draft: its own section; Connected apps keeps Orbyn apps and extensions.
4. Pause: stops both directions? Draft: yes.
5. Phone grants: revoke only? Draft: yes; granting happens where the agent runs.
6. Encryption: a separate Settings section, or keep it as the Protection row inside Sync and devices? Draft: its own section; the row links to it.

## Decision when merging main (2026-11-15)

Main's rule from #125 wins: devices and the protection level are managed once, in the Orbyn account (Account › Devices and Protection). So in Notes Settings:

- `settings-sync` keeps main's Devices and Protection rows with Open account, and adds this contract's Pause sync, "2 notes need review" and Last synced.
- Gap 5 (Encryption and recovery) is dropped: no `settings-protection` frame and no menu item; Protection opens the account.
- `settings-narrow` and `settings-phone` show Devices and Protection as rows that open the account, not device lists.
- The menu name is "Sync", not "Sync and devices".
- `kit/notes_settings.py` still generates the earlier version; regenerate only after updating it to this decision.
