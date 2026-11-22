# Pass 68: leftovers 3 (Linked threads tab, one Claude Code row, Crew flyout, Devices row, one sentence for Unmanaged)

Built on origin/main 203462f0 by `kit/fix_engineer_workflow_leftovers_3.py` (one new script, no new ids). Idempotent: a second run prints "already applied". Outside the 50 sections bytes are identical except one TOC link text (t3gap-family-panel). Code read-only: `panels/{PanelHost.tsx,strip/tabs.ts,strip/launcher.tsx}`, `family/{FamilyPanel,FamilyChip}.tsx`, `settings/providers/{ProviderTable,ProviderDetail,Providers}.tsx`, `usage/UsageLimits.tsx`, `docs/parity.md` A48 (app main 7d9e33752).

## What the code says (code decides)
- Linked threads is a panel tab (RIGHT_TABS "linked", after Tools in the + menu). FamilyPanel: loading rows, "Can't load linked threads" with Retry, "No linked threads" with Start a linked thread (a side chat), else the tree. FamilyChip draws no chip for no relatives or a failed read. There is no "Link a thread" action.
- One row per registered engine; Usage Limits title is the engine name (plus a reported plan). The default engine's detail page has no Edit (Edit only for an instance).
- Devices comes after Review and comments, before Library; Crew views is a disabled Planned row with no submenu.

## Frames (50, ids unchanged)
- Linked threads (7): t3gap-family-panel (now the tab, tree), -empty, -loading, -error (tab states, no popover, chip hidden or unpressed as the code does), -tree (Link a thread row removed), -header, -phone (prose).
- One Claude Code row (35): usage-claude-windows, -loading, -near, -reached, -signedout, -narrow; usage-checked-page-fresh, -minutes, -old, -refreshing, -failed, -minutes-narrow, -failed-narrow; enginehost-list, -list-narrow (Work rows and the Stopped host row removed), enginehost-states (prose), enginehost-detail-running, enginehost-keychain-list, -list-narrow, -nokey, enginehost-unknown-list, -narrow, enginehost-picker-missing, -picker-narrow (SDK missing stays on Claude Code, sign in again moves to Codex, Team row removed, Codex chip added), enginehost-gaps-list, -list-narrow (same), updateall-offline, -none, s-x-provider-detail (Edit removed), s-x-provider-states, s-x-projects-general, -remove, codemode-setting-off, -on, -not-offered (Edit removed), codemode-setting-narrow.
- panel-launcher-crew: the Crew views flyout opens beside its row (level with it, on the left of the + menu because the window has no room on its right).
- device-launcher, device-launcher-disabled: row is "Devices", after Review and comments.
- One sentence "Orbyn cannot ask before Kiro acts." (lead ruling): engine-picker-closed, engine-picker-project-default, engine-picker-thread-header, engine-picker-thread-history (a plain note, not a warning). Cursor frames (cursor-thread-*) and "Not seen asking before it acts." on rows and lists unchanged.

## Checks (CI off, temporary: these are the local checks)
- Idempotent script with asserted counts; second run no-op; html.parser: 50 of 50 balanced; sections 1414 = screen count 1414; TOC link updated.
- By eye: all 50 frames x Light, Dark, Dim, one image at a time, fresh headless Chrome per theme, from a copy with a utf-8 meta (prose-only frames t3gap-family-header and -phone are stage-identical and not re-viewed). Crew flyout and the pickers re-viewed after their last edit.
- Scripted (tools/frame-contrast-overlap.mjs ran without a crash on this main): contrast min 5.04 Light, 4.83 Dark, 5.08 Dim (nothing below 4.5; 7 disabled, 196 covered skipped). Overlap flags only where a menu, popover or dialog sits over page text; clip flags: the pickers' scrolling chip row. Injected overlap flagged in each theme.

## Open questions
- device-launcher-disabled: the code leaves Devices out of the + menu when the service reports none; the frame still draws it disabled with a reason (kept, only renamed and moved).
- Instance editor frames (s-x-instance-editor, -error) still say "Claude Code . Personal": an instance exists once a person adds one. Kept.
- Usage Limits title may carry the reported plan ("Claude Code . Max"); drawn without.
- The sign-in sentence for Codex ("Sign in with codex.") is a sample, as before for claude.
- enginehost-picker-missing still draws a Planned pill on the search field (the search is built); not part of this list.
- Crew views flyout has no code; its place is the design's.

## Not verified
- Nothing was run in the app; app commits after 7d9e33752 may differ.
