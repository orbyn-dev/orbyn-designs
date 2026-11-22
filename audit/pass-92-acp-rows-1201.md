# Pass 92: ACP provider-list rows as orbyn-engineering #1201 draws them (code decides)

Built on origin/main 8a4b87d6 by `kit/fix_engineer_acp_rows_1201.py` (one new script, no new frames). Idempotent: a second run prints "already applied". 21 frames changed: 8 pictures, 13 caption-only. 0 TOC lines, ids and screen count (1581) unchanged, asserted by the script. App read: origin/main c6803dd72, `ProviderTable.tsx`, `ProviderStates.test.tsx`, `provider_list.rs`, `providerLabels.ts`, `settingsDesign.css`, `gaps.ts`.

## What #1201 draws
- Status cell: a failed start (start_issue.kind failed, or the start_failed label) reads a warning pill "Start failed" instead of Ready (`set-pill warn`, no dot). A signed-out start (auth logged out, start_issue.kind signed_out, or the signed_out label) reads the Signed out pill (dot) and the sign-in command when there is one.
- `Labels` drops the signed_out and start_failed labels, so neither word is drawn twice. What follows the status: Unmanaged, then Not verified (service order, provider_list.rs).
- The note is the issue message; the group is unchanged (a failed ACP engine stays in More engines, nothing to open: `openable` is false for ACP).

## Pictures changed (8)
- engine-acp-list-signed-out, acp-status-list-signed-out-narrow: the second Signed out chip dropped in the six ACP rows (Codex untouched, it had one).
- engine-acp-list-failed, engine-acp-list-failed-narrow: Ready + Start failed chip became one warning pill "Start failed", then Unmanaged, Not verified (6 rows, 2 rows).
- acp-status-list-mixed: Factory Droid and Kimi Code Signed out once; Oh My Pi Start failed instead of Ready.
- engine-new-list, engine-new-list-narrow, engine-new-error: the Start failed chip is the warning pill. In engine-new-list the Mistral Vibe row also gets Unmanaged and Not verified (the app's labels). In -narrow and -error those two are left out (no room: the sentence column and the frame's height; the narrow frame clipped its last row when they were added), and the caption says so.

## Caption-only (13)
engine-new-signin, engine-new-kiro-signed-out, engine-new-droid-error, engine-acp-kiro-states, engine-acp-droid-states, engine-acp-omp-states, engine-acp-vibe-states, engine-acp-glm-states, engine-acp-kimi-states, engine-picker-open-states, engine-picker-open-narrow, acp-status-picker-states, acp-status-picker-states-narrow. Their stage HTML is asserted identical. Only the stale shared sentences changed ("a signed-out ACP row says Signed out twice", "a failed one reads Ready beside Start failed", "the Signed out and Start failed chips").

## Beta / Planned: no label changes
No Planned frame qualifies for Beta, so every h2 and TOC line is as before (asserted).
- acp-status-list-signed-out-narrow stays Planned: the rows stack the labels under the sentence, but the app's row keeps its six-column grid at any width (settingsDesign.css has no narrow rule for `.set-tr`), so the arrangement is not what the code draws. Caption says so.
- engine-new-* stay Planned (Pi, Muse Code, OpenCode serve, the older "Found, can't start" grouping with an Open button, the Open buttons).
- engine-acp-*-states stay Planned (no ACP detail page: providerDetailFamily.ts), picker frames stay Planned (the picker does not read start_issue).

## "isn’t installed on this computer." (task 2): left as it is
The provider list never draws that sentence: a Not found ACP row reads "via ACP" and the Not found pill only (ProviderStates.test.tsx). The two places the web does draw it use the typographic apostrophe: the picker and Needs attention gap row `engineGap` (gaps.ts: `${program} isn’t installed on this computer.`, program = the engine id, as the picker frames already show: omp, kiro, mistral-vibe) and the detail page's install banner (InstallPanel.tsx: `${engine.name} isn’t installed on this computer.`, the form of the six engine-acp-*-states notes). Both are web text, not a service sentence, so they stay typographic. The straight "isn't installed on this machine." of ComposerExtras.tsx is the composer's banner above the input (ComposerBanners), a surface no frame here draws (no design frame contains "on this machine"). No frame changed for it.

## Left alone, for the lead
- provider-list, provider-list-narrow, provider-list-more, provider-extras still say no ACP row reads Signed out / an ACP engine never reads Signed out. True without a start issue, stale next to #1187. Not touched (other frames, other owner).
- engine-acp-list-failed-narrow stays Beta although its 560 px arrangement has the same unverified-against-code question as the Planned narrow frame.
- The design's list rows omit the app's Version column, Edit button and In use switch (COLUMNS in ProviderTable.tsx): an existing gap across the Beta list frames, not changed here.
- The Ready pill is drawn green with a dot; the app's is the neutral pill with a check icon. Existing, not changed.

## Checks (CI off, temporary)
- Script: counts per frame asserted (6 + 2 + 6 Signed out chips dropped, 6 + 2 + 1 Ready dropped, 8 picture frames, 13 caption-only), second run no-op, bytes outside the changed sections identical, every h2 and the TOC identical, caption-only stages identical, stale phrases gone. html.parser: 0 unbalanced tags before and after.
- By eye (headless Chrome, fresh per theme, one image at a time, final file, `<meta charset="utf-8">`): 8 pictures x Light, Dark, Dim = 24 images. engine-new-error and engine-new-list-narrow were redrawn after a first look showed a squeezed sentence column and a clipped last row; the final pictures are the ones checked.
- Scripted (tools/frame-contrast-overlap.mjs, patched scratch copy for color(srgb) and a 1400x1600 viewport so no row is skipped as off-screen; 726 text rects per theme): min contrast 5.05 Light, 5.31 Dark, 5.51 Dim (nothing below 4.5, the Start failed pills included). Overlap, clip and outside-frame flags: none, same as origin/main for the 8 frames. Injected overlap flagged in every run.
- Caption text diff proofread sentence by sentence for the 21 frames.
