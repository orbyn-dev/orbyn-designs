# Pass 129: the engine host frames draw the In use engines in the current Providers table

One new script, `kit/fix_engineer_enginehost_provider_layout.py`, on designs origin/main 36a13420. Idempotent (second run prints "already applied", sha1 equal). 6 sections changed (picture and caption); no frame added or removed; ids, TOC and the screen count unchanged; every byte outside the 6 sections identical (asserted); h2 and labels unchanged. App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 95a10671c: `ProviderTable.tsx`, `ClaudePathRows.tsx`, `settingsDesign.css`, `Providers.tsx`, `engineHost/HostGroup.tsx`, `NeedsAttention.tsx`, `engineHost.css`, `product/engines/claudePath.ts`.

## What the code draws (it decides)
- The In use engines are the `ProviderTable`: header row (Provider, Version, Status, In use), group heading, rows on the grid `28 / 120+ / 90 / 130 / 60 / 88`; below 800 px of table width Version is hidden. The one Claude engine is two rows (`claudePathRows`): Claude (SDK) with the host chip (`HostChip`) and Claude (CLI); the row of the path that is not chosen shows "Not selected" in the In use cell and a "Choose in Claude path" link under its note. The default path is `sdk`, so the CLI row is the unchosen one. Ready is the check pill; the line under Codex is "Signed in" (`subtitle`).
- The Engine host group (`HostGroup.tsx`), the API key storage group and the Needs attention group (`NeedsAttention.tsx`) are separate tables, `.set-tbl.eh-table`, grid `28px 1fr auto auto`, with their own buttons (Try again, Replace…, Open, Sign in again). They are as drawn and are not touched.
- The page order is banner, Needs attention, the table, Add provider / Check again, Agent history import, ACP registry, Engine host, API key storage. The frames drew a crop (banner, In use, then the group); the rows between were never drawn, and the captions now say they are left out.

## Ids found (grep of every `enginehost-` section for the old row)
Old layout (one "Claude Code" row with the engine version as its line, Ready dot pill, Open button, grid `28px minmax(0,1fr) auto auto`, no header): enginehost-list, enginehost-list-narrow, enginehost-keychain-list, enginehost-keychain-list-narrow, enginehost-keychain-nokey, enginehost-unknown-list (6; all drew Claude Code 2.1.318 and Codex 0.166.0, both Ready, both Open).
Left alone, with the reason:
- enginehost-gaps-list, enginehost-gaps-list-narrow: the "Claude Code" row with the Open button is the Needs attention group, which `NeedsAttention.tsx` draws exactly so (its own table, `plain(engine.name)`, Open or Sign in again). Code decides: unchanged. They draw no Providers table.
- enginehost-unknown-narrow (the id in the request, "enginehost-unknown-list-narrow", does not exist): it draws only the Engine host group, whose "Claude Code" row is the host, not an engine row. Unchanged.
- enginehost-gaps-cards, enginehost-keychain-nokey-narrow and the other enginehost-* frames: cards, details or groups without an In use table. Unchanged (asserted byte-identical for the five named).

## Before and after
| id | before | after | frame height |
|---|---|---|---|
| enginehost-list | Claude Code (2.1.318, Ready dot, Open), Codex (0.166.0, Ready, Open) | header; In use: Claude (SDK) Ready + Running, switch on; Claude (CLI) Ready, Not selected, Choose in Claude path; Codex Signed in, Ready, switch on | 860 to 1015 |
| enginehost-list-narrow | same | same, table 527 px, notes wrap, pad 16 px as provider-list-narrow | 1040 to 1230 |
| enginehost-keychain-list | same | same rows | 784 to 945 |
| enginehost-keychain-list-narrow | same | same rows, 527 px | 840 to 1030 |
| enginehost-keychain-nokey | same | same rows | 1000 to 1155 |
| enginehost-unknown-list | same | same rows | 900 to 1055 |
Each frame's own story (host group states, key storage states and the Opted in, no key banner, the Unknown host) is byte-identical below the table. Captions: one added sentence per frame naming the table, the rows and the missing rows between; nothing else changed (the old captions never described the Open button).

## Decisions
- Version is hidden in all six. The wide frames have the sidebar open, so the table is 619 px (measured), under the 800 px threshold; the app hides Version there. The wide frames therefore do not show a version at all (the old line showed 2.1.318). The narrow frames are 527 px (528 in the app) and take pad 16 px like provider-list-narrow.
- The Running chip on Claude (SDK): enginehost-list and enginehost-unknown-list draw a Claude Code host row Running in the same frame, so the chip agrees. enginehost-keychain-list(+narrow) and -nokey draw no host group; Running is the sample's choice there, said in their captions. In the app the chip shows only when the service reports a host.
- Codex "Signed in" is what `subtitle` draws for a logged-in engine; the frames never said so before, the keychain frames' Codex lines (keeps its own sign-in) agree.
- The version numbers were the only old content lost; they live in the Version column the table does not show below 800 px.

## Checks (CI off, temporary)
- Script asserts: the old block is found once per frame with exactly the two rows (names, versions, Open twice); templates read from provider-list and provider-list-narrow (rows Claude (SDK), Claude (CLI), Codex, OpenCode, Goose, Update pills replaced by Ready); heights replaced once; h2 identical; two switches on and one Not selected per stage; ids/TOC/screen count stable; bytes outside the 6 sections identical; the five named frames identical; div/span open minus close equal before and after; second run a no-op.
- html.parser per section: div, span, b, small, svg open and close counts equal; the parser's unbalanced figure rises by 4 per section only because it counts the 3 `path` and 1 `use` void tags the new rows add (same as the existing rows).
- By eye, after the final edit, fresh headless Chrome per theme (`tools/frame-pixels.mjs`) from a copy with `<meta charset="utf-8">`, one image at a time, whole frames: all 6 frames in Light, Dark and Dim (18 images). Two Claude rows, Running only on the SDK row, switches on the Claude (SDK) and Codex rows, Not selected and the link on the CLI row, nothing clipped or overlapping, the group below intact.
- Contrast from real rendered pixels (scratch copy of tools/frame-contrast-overlap.mjs: colours through a canvas because the original crashes on `color(srgb)`; viewport height 2400), 6 frames x 3 themes, 532 text rects per theme: minimum 5.45 Light, 5.31 Dark, 5.51 Dim (all on the untouched host group's "Can’t start" chip; the new rows are above 5.05). No overflow, clip or overlap flag; the injected overlap is flagged (1 hit, 0 without) in each theme.
- Heights: space below the last table to the frame bottom is within 15 px of before in the wide frames except enginehost-keychain-list (266 to 272), narrow 146 and 160 (before 146 and 161).

## Not verified
The app was not run; the rows are the design's own CSS and markup copied from provider-list(-narrow), matched to the app by reading. Whether a host chip shows in a keychain-only state is the sample's choice. The table widths (619 and 527 px) are the frames'; the app's own width depends on the window.
