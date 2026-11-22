# Pass 95: the provider list drawn as ProviderTable.tsx draws it (code decides)

Built on origin/main 7945f066 by `kit/fix_engineer_provider_list_match_app.py` (one new script, no new frames). Idempotent: a second run prints "already applied". 14 frames changed (all pictures and captions); ids, section count (1582) and every other byte outside the changed sections are unchanged, asserted by the script. The only h2 and TOC changes are the four relabels to Planned below. App read: origin/main c6803dd72, `ProviderTable.tsx`, `providerLabels.ts`, `settingsDesign.css`, `base.css`, `pages.css`, `provider_list.rs`, `ProviderStates.test.tsx`, `Providers.tsx`. The read-only clone's HEAD was not moved (f8ca450e4 before and after).

## What the app draws (and the frames did not)
- One table, one header row (Provider, Version, Status, In use) and six columns, `28px minmax(0,1fr) 90px minmax(130px,auto) 60px 72px`; the groups are row groups inside the table; a group's note is plain muted text, not a banner. Each `.set-tr` is its own grid, so the Status column starts where its pills need it.
- Name weight 500. No Open button (the name and the row open the detail where there is one). Edit only on a person-added instance (none by default). The In use switch on every engine row, on unless this project switched the engine off; none on a row with no engine behind it (`plainRow`: not built, refused, an app that cannot start).
- Placement is by the switch (`place` in ProviderTable.tsx): a startable engine under Found on this computer or More engines is one that is switched off; the default (`disabled_engines` = `[]`) puts it under In use. The frames keep their groups, so the switches in those groups are drawn off.
- Pills: Ready neutral with a check icon (not green, no dot); Update X neutral; Signed out neutral with a dot, then the command; Start failed warning, no ring, no dot; every label (Unmanaged, Not verified, Not found, Can't start) neutral with a dot; Planned outlined; pill text weight 400.
- An ACP engine has no version (`EngineProbe::default()`), so its Version cell is empty. The line under a name is the instance, who is signed in and the note: Codex reads "Signed in" / "Not signed in", the version has its own column.
- A registered engine that is not found reads the Not found label (neutral dot pill), not a warning pill (`Status` returns null when the label is there).
- Codex under Found, can't start reads Ready beside Can't start: `Status` does not read the can't-start label. Drawn as the code does it; flagged in the caption.

## Task 1: the stale Signed out sentences
provider-list, provider-list-narrow, provider-list-more, provider-extras no longer say no ACP row reads Signed out. They say an ACP row reads Ready (Not verified beside it) until a start issue: signed_out gives Signed out once with the command, failed gives Start failed in place of Ready (#1187, #1201), with the two frames that draw it named. The status order sentence also gained Start failed first. provider-list also said engines not found do not appear: it now says a registered engine not found sits under Not found (engine-acp-list-not-installed already drew that).

## Task 2: engine-acp-list-failed-narrow and the other narrow frames
The app keeps its six columns at any width: settingsDesign.css has no narrow rule for `.set-tr`, the table has no overflow rule (`.settings-scroll` scrolls vertically; the grid fits its box), so nothing stacks or scrolls. Measured with the app's CSS (tokens.css, pages.css, settingsDesign.css, ProviderInstances.css from c6803dd72) in headless Chrome, system font, rows of Kiro-like content:

| content width | three-pill row | one-pill row |
| --- | --- | --- |
| 528 px (560 window, 16 px gutters) | name column 0 px, row 177 to 257 px tall | name column 24 px |
| 580 px | 0 px | 76 px |
| 628 px (1168 window, sidebar open) | 0 px | 124 px |
| 852 px (1160 window, sidebar closed) | about 190 px | about 350 px |

So a redraw "the way the app draws at 560" would be a squeezed, overlapping layout, not a design. Relabeled Planned with a caption (the arrangement is a proposal, not built, with the measurement): engine-acp-list-failed-narrow, and for the same reason engine-acp-list-ready-narrow, acp-status-list-not-installed-narrow, provider-list-narrow (unlabeled before). acp-status-list-signed-out-narrow was Planned already; its caption now carries the measurement. The four relabels change the h2 label span and add " (Planned)" to the TOC line, like the other Planned frames. Their rows take the app's pill looks, name weight and the In use switch (the Open button is gone, the switch takes its cell); the Version column and Edit are left out and the caption says so.

## Task 3: the wide frames (9)
provider-list, provider-list-more, provider-extras, engine-acp-list-ready, engine-acp-list-only-ready, engine-acp-list-signed-out, engine-acp-list-not-installed, engine-acp-list-failed, acp-status-list-mixed. 87 rows redrawn over the 14 frames (wide and narrow), the wide ones in 18 groups of the app's table as above.
- The wide frames are now the window with the sidebar closed, 1160 px: with the sidebar open the page is about 630 px and a three-pill row leaves its sentence column 0 px (table above), so the app's columns do not fit there. The caption says it. The frame's left sidebar is removed and the toolbar reads Show sidebar, as the narrow frames already do.
- provider-list-more and provider-extras are scrolled frames: no header row and the first heading are above them, the caption says so. In provider-list the Update all button moved to the top of the page, where Providers.tsx puts it (it was inside the In use group).
- engine-acp-list-only-ready drew a made-up "ACP engines" heading; it is the app's More engines heading and note now, caption says the frame is that group without the rows around it. Its top note was a grey banner, the app's is the info banner.
- Update 2.1.319 and Update 0.167.0: the "x is available" sentence is gone from the line (the app's line is who is signed in); the version moved to its column; Claude Code's line is a sample account.
- Beta labels unchanged on the wide frames: what they now draw is what the code draws. engine-acp-list-failed keeps its Planned engine host group (outside the table, unchanged).

## Not touched
- Other Planned frames with the old look (engine-new-*, enginehost-*, claude-path-providers-list, updateall-*, install-registry): Planned, other owners.
- s-providers (unlabeled, older): draws Edit on every row and Signed out without a dot; the app shows Edit on instances only. Open question for the lead.
- enginehost-unknown-list, enginehost-unknown-narrow, enginehost-restart-count-narrow (Beta): the engine host rows (HostGroup), a different component; not provider-list rows.
- provider-cursor, provider-cursor-signout, provider-grok, provider-antigravity, provider-pi, provider-muse, provider-fx, attention-notification say "has no Open": about detail pages, not the table; not read against the app here.

## Checks (CI off, temporary)
- Script: counts asserted (14 frames, 87 rows, 18 groups, 9 wide, 5 narrow, 4 relabels), second run no-op, bytes outside the changed sections identical (TOC lines of the four relabels excepted), ids and 1582 sections unchanged, every other h2 unchanged, no green Ready, no checkbox glyph, no Open button left in the 14 pictures, stale phrases gone from the captions. html.parser: 0 unbalanced tags before and after.
- By eye (headless Chrome, fresh per theme, one image at a time, from a copy with `<meta charset="utf-8">`): 14 pictures x Light, Dark, Dim = 42 images. The first look showed the checkbox glyph (`#i-check` is a boxed check) where the app has a plain tick, the grey banner in engine-acp-list-only-ready, and a 1120 px frame that squeezed the sentence column; all three were fixed and re-rendered. Six Light images (provider-list, -more, -extras, engine-acp-list-ready, -signed-out, -not-installed) were viewed on the run before the only-ready banner fix; the section bytes of those six did not change after.
- Scripted (tools/frame-contrast-overlap.mjs run from a scratch copy with a 1400x2600 viewport so no row is skipped as off-screen; the color(srgb) patch of pass 92 was not needed, no such value appeared): 882 text rects per theme, min contrast 5.45 Light, 5.31 Dark, 5.51 Dim (nothing below 4.5, Start failed and the neutral pills included). Overlap, clip and outside-frame flags: none. Injected overlap flagged in every run. The 20 "covered" skips per theme are the four off-screen nav items of each narrow frame, as on origin/main.
- Caption text proofread sentence by sentence for the 14 frames. No caption-only frame in this pass: every changed frame also changed its picture.
