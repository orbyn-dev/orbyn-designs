# Pass 216: idle compaction as built, warm next turn, Update all re-judged, Remove on the Claude Code page

Built by `kit/fix_engineer_pass_216.py` (standalone like pass 215: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", counts asserted, bytes outside the changed and new sections identical, existing section ids and order stable, `html.parser` balance of the page and of every changed section, a table of contents entry for the new frame).

Source: app `origin/main` 7d73663d9 (29 Nov 2026), read with `git fetch` and `git show` only. Every quoted test title below was checked by search against that revision: 0 missing. Not run: no web, Rust or Playwright test, no app.

## Rules used

- Drawn from the component, not from the parity row. Where the two differ, the app wins and the difference is listed.
- Beta only where the web draws it and a named web test covers it; a part no test asserts is said in the caption. Planned only for what is not built.

## 1. I14 idle compaction (app PR #1933)

`s-x-chat-links` redrawn as built, labelled **Beta** (it had no label).

- `ChatSection.tsx`: Idle compaction is a segmented control. Never is the only live choice; On return and Before cache expiry are `disabled` with the tooltip "Planned: compaction spends model usage you did not ask for at that moment"; the row's help line reads "When an idle thread is compacted. The other two choices are Planned: compaction spends model usage you did not ask for at that moment." A stored value of either planned choice reads as Never (`shown: () => "never"`).
- The frame drew On return selected and three live choices; now Never selected and the two others disabled with the tooltip, and the help line is the app's.
- Compact idle threads drew On. The preference defaults to off (`preferences.rs`, `preferenceCatalog.ts`) and nothing reads it (parity I14), so it is drawn off and the caption says it does nothing today.
- Search engine: the select also offers Custom… (`SearchEngineRows.tsx`); the caption named six engines only. Added.
- Tests named: `PreferenceSections.test.tsx` "offers Never as the only live idle-compaction choice and says why the other two wait", "shows Open links from other apps here on a Mac client", "offers the reference usage-limit defaults with their existing preference keys"; `SearchAddress.test.tsx` (select). Not asserted: Open links in, Compact idle threads, the disabled look (the app gives a disabled choice no style of its own; the frame dims it, close not exact).
- Judgement: Beta is honest for the frame because every row but two has a named test and the two are said.

New frame **`idle-compaction-return`** (Planned, after `s-x-chat-links`, table of contents entry added): the later design as a proposal pending the owner (parity I14). Idle thread reopened (sidebar row 5h); one muted line "Summarised the earlier conversation to save usage · Undo" after the last answer, before the next message sends; the draft is in the composer. The caption says: compaction runs only on return, compacts only what the thread would on its own limit (x-chat-compacting), and "Before cache expiry" is Rejected (background spend with nobody present); the later Settings row offers On return and Never only, Never stays the default. The rejection is in the caption with a Rejected chip; the picture is the thread only (one frame, as asked).

## 2. I61 warm next turn

No frame mentions warm next turn, so the note is a sentence in the `s-x-chat-links` caption: off by default, no control (the parity row records this as a ruling), revisit after one real signed-in Claude run.

## 3. O26 try without install

No frame or caption says "try without install", `npx t3@latest` or an Orbyn npm launcher; the parity row's audit entry says "none (no screen: command line)". The frames that contain `npx` (`install-registry`, `s-x-acp-states`, `tc-timeout`, `tc-long-hover`, `tc-long-open`) are about ACP registry entries that run with npx and a test command in a terminal block: a different thing, left alone. So nothing was edited. Row text for whoever draws or captions it: "Not doing: distribution is the signed app and the install-page CLI (lead ruling 29 Nov; Anh may reverse)". The app's parity row O26 says "owner ruling (2026-11-30)"; the date differs from the brief's 29 Nov.

## 4. I38 / I39 Update all re-judge

`updateall-*` (6) were titled Planned with a note that the unsigned beta has no update feed and the frame is "the build that has a feed". That conflates two things: the app's own update feed ("Updates aren't set up for this build.", `Maintenance.tsx`, `updates.rs`) and engine updates. Engine `latest` and `update_command` come from the engine's driver or the npm registry (`engines/mod.rs` `latest_version`), `wantsUpdate` in `Providers.tsx` reads only those, and parity I39 records a macOS observation of update-all on 6 Nov. Update all is built. All six are now **Beta**, the note is replaced by that explanation, and every caption names its tests and what none asserts.

| Frame | Label | Draw | Tests | Not asserted |
| --- | --- | --- | --- | --- |
| `updateall-confirm` | Beta | `Providers.tsx` (Update all, `ConfirmDialog` "Update N engines?"), `UpdateAllFacts` (commands, Skipped) | `ProviderFeedback.test.tsx` "offers update all for two owned engines with newer versions and reports a failure"; "names an engine with no installer as skipped, and Try again runs only the one that failed" | version arrows, list order |
| `updateall-running` | Beta | `UpdateAllView` rows (`Row`), footer sentence | heading "Updating engines" in the first test; the store lines for a single engine in `ProviderUpdateProgress.test.tsx` "shows the installer's command and lines while the update runs, and drops them when it finished" | rows' lines and the Updating… pill in this view |
| `updateall-partial` | Beta | banner "1 of 2 engines couldn’t be updated.", failure reason, Try again | both tests above | "still on 2.1.318", the Updated pill |
| `updateall-offline` | Beta | Update all `disabled={offline}`; banner with Check again | `ProviderRecheck.test.tsx` "updates catalogue rows after repeated checks with unchanged engine status, including offline" (banner, Check again) | the disabled Update all |
| `updateall-none` | Beta | no Update all with fewer than two | "does not offer update all for a single engine or one already current" | the "Every engine is up to date" banner is a proposal and keeps its own Planned chip (the app does not draw it) |
| `updateall-narrow` | Beta | as confirm | the two confirm tests | the 560 px layout (jsdom has no layout) |

Pictures: the service updates engines in list order (`update_all` iterates `statuses`), and the dialog and table list Claude Code before Codex, but `updateall-running` and `updateall-partial` drew Codex first. Fixed: running shows Claude Code updating (its command as the latest line, which is what the `started` event sets) and Codex waiting on 0.166.0 with no pill (the app's own state for a row that has not started); partial shows Claude Code Failed with Try again, then Codex Updated. The earlier running picture of a finished Codex row ("changed 2 packages in 4s", "Updated to 0.167.0") is no longer drawn; the caption says a finished row reads that way.

I38: `install-running`, `install-done`, `install-failed` already draw the installer's command and latest lines (`ProviderInstalls.test.tsx` has the tests; the audit's "should show the latest line" is already met). They carry no label; not changed (outside the brief).

## 5. Remove on the Claude Code page

Wrong, like Send feedback. `ProviderDetail.tsx`: `removable = instance !== undefined || engine.tier !== "native"`; Claude's driver tier is `EngineTier::Native` (`claude/mod.rs:134`, `instances.rs:128`). So the Claude Code page has no Remove row (and its empty group draws nothing).

- Removed the row from `s-x-provider-detail` (the Claude Code page) and `claude-path-settings-{sdk,cli,host-restarting,host-unavailable,host-mismatch}`; captions of those and of `claude-path-settings-{sdk,cli}-narrow` now say so ("The Models row is unchanged"); `s-x-provider-detail` caption no longer says "and Remove at the end in red".
- `s-x-provider-detail-update` is the Goose page (ACP): Remove is correct there; unchanged. Of the nine frames pass 215 touched, that is the one not changed.
- No test asserts the absence on Claude: `ProviderModels.test.tsx` draws the row by setting the tier to acp on a Claude fixture (said in the captions).

## Checks

- Light, Dark and Dim: `tools/frame-pixels.mjs` on a scratch copy with `<meta charset="utf-8">`; viewed `s-x-chat-links` (Light, Dark), `idle-compaction-return` (Light, Dim), `updateall-running` (Light), `updateall-partial` (Dark), `updateall-none` (Dim), `s-x-provider-detail` (Dim); the other renders of the eleven rendered frames were produced in all three themes but not individually opened.
- Contrast and overlap, `tools/frame-contrast-overlap.mjs` over all 16 changed and new frames: minimum 5.34 Light, 5.20 Dark, 5.51 Dim, none below 4.5. Disabled controls (3) and text behind the dialog scrim are skipped by the tool. The only overlaps are the dialog over the dimmed page in `updateall-confirm` and `updateall-narrow` (modal, intended); the injected-overlap proof is flagged in every theme.
- Overflow scan at a 3400 px viewport: no frame wider than its stage; the three narrow frames keep their closed-sidebar items left of the stage, as before, pictures unchanged.
- `html.parser` balance 0 on the page and every changed section.

## Unverified

- No test was run; titles checked by search only.
- The disabled-choice look in the app (browser default) was not rendered in the app.
- The later idle-compaction behaviour (Undo semantics, where the line sits) is a proposal, not an owner decision.
