# Pass 215: the first five provider design gaps drawn from the app

Built by `kit/fix_engineer_pass_215.py` (standalone like pass 211: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", counts asserted, bytes outside the changed and new sections identical, existing section ids and order stable, `html.parser` balance of the page and of every new and changed section, table of contents entries for every new frame, new frames placed after their closest sibling).

Source: `audit/lowest-parity-families-2026-11-30.md`, "Frames to draw", rows 1 to 5. App read at `origin/main` a59e27761 (30 Nov 2026) with `git fetch` and `git show` only. Every quoted test title and string below was re-checked against `origin/main` c19f895d9 (the head when I finished): 0 missing; nothing under the files I rely on changed between the two.

## Rules used

- Drawn from the component, not from the parity row. Where the parity row or the audit said something the code does not do, the app wins and the difference is listed below.
- Beta only where the web draws it and a named test covers it (a web unit test, or a real-service Playwright spec under `web/e2e/real`, said which in the caption). Every new frame is Beta; none is Planned, because every state drawn is built. A part that no test asserts is said in the caption.
- Not run: no web, Rust or Playwright test, no app. Test titles were checked by search.

## New frames (19)

| Row | Frame id | Label | What it draws | Evidence |
| --- | --- | --- | --- | --- |
| I9 | `s-x-provider-feedback` | Beta | Codex page, Send feedback dialog, empty: title "Send feedback to Codex?", the sentence, "What went wrong? (optional)", switch "Include Codex logs" off, Cancel and Send feedback | `ProviderParts.tsx` `FeedbackAction`, `hasFeedback`; `ProviderFeedback.test.tsx` "sends the written reason and the chosen log setting"; `provider-feedback.spec.ts` "cancel sends nothing; explicit send preserves the default privacy choice and shows the real receipt" |
| I9 | `s-x-provider-feedback-logs` | Beta | reason typed, logs on, the muted line about prompts, file paths and command output | same test; spec "logs are attached only after explicit opt-in through the real service" |
| I9 | `s-x-provider-feedback-sending` | Beta | Send feedback busy and disabled, Cancel disabled | `ProviderFeedback.test.tsx` "blocks duplicate sends and closing while the report is pending" |
| I9 | `s-x-provider-feedback-failed` | Beta | dialog stays, text kept, warning banner with the service's sentence ("Codex refused the report." is the test's sample) | "keeps the dialog open and reports a failed send"; spec "a protocol failure reaches the dialog and an explicit retry preserves the draft and recovers" |
| I9 | `s-x-provider-feedback-sent` | Beta | dialog closed, status line "Feedback sent to OpenAI through Codex. Report <id>." under the row | the first test (status has the id); the pending test |
| I40 | `s-x-provider-models-refreshing` | Beta | Refresh models busy and disabled, list kept, no failure line | `modelStore.test.ts` "waits for a forced reload instead of making it lose its turn, so loading returns to false"; the busy look is read from `Button busy`, no DOM test presses it (said) |
| I40 | `s-x-provider-models-refresh-failed` | Beta | warning line "Couldn't refresh models. <service sentence> Showing the last available list." over the kept list, button enabled | `provider-model-refresh.spec.ts` "model refresh retains the real service's good list after discovery failure and recovers"; Rust `refresh_reads_again_and_a_failure_keeps_the_last_good_list`; the sentence "The engine did not list its models in time." is `engines/mod.rs` |
| I40 | `s-x-provider-models-refresh-failed-empty` | Beta | no list yet, same line ending "Try refreshing again." | same spec (first assertion); `modelStore.test.ts` "keeps a failed read's error and reads again on the next open" |
| I40 | `s-x-provider-models-refreshed` | Beta | the line is gone, new list | same spec (status count 0); `modelStore.test.ts` "asks for a fresh list on reload and shows what the service answers" |
| I41 | `composer-provider-banner-problem` | Beta | "Codex: This engine did not respond." above the composer, draft kept | `ComposerHealth.test.tsx` "follows reported failures and recovery without treating unknown login as signed out"; `provider-health.spec.ts` "the composer follows provider health reports and recovery" |
| I41 | `composer-provider-banner-missing` | Beta | "Codex isn't installed on this machine." | same |
| I41 | `composer-provider-banner-signed-out` | Beta | "Codex is signed out. Sign in from its own terminal." | same |
| I41 | `composer-provider-banner-updating` | Beta | "Codex is updating. Wait for the update to finish." | same |
| I41 | `composer-provider-banner-recovered` | Beta | no line, the unsent draft kept; unknown authentication shows nothing | same (the test's `auth: "unknown"` step; the spec's last step) |
| I15 | `composer-skill-menu` | Beta | `$` alone: six rows, flat list of `$name` (sample library skills) | `Composer.test.tsx` "completes a $ skill from the keyboard"; `claude-skills.spec.ts` "the $ menu offers config, checkout and plugin skills"; Rust `claude_skills_come_from_config_the_checkout_and_enabled_plugins`; the bare `$`, the six-row cap and the order are not asserted (said) |
| I15 | `composer-skill-menu-claude` | Beta | `$skill` on a Claude thread: `$config-skill`, `$demo:plugin-skill`, `$project-skill` | the Rust test (exactly those three for `q=skill`) and the spec |
| I15 | `composer-skill-picked` | Beta | after Enter: `$demo:plugin-skill ` in the draft, menu closed, nothing sent | the web test (draft reads `use $architect `, no run) and the spec |
| I42 | `provider-in-use-project-off` | Beta | Providers with the project bar, Codex switched off, moved to Found on this computer, switch off | `ProviderInstances.test.tsx` "turns a provider in use on or off for the scope, through the providers-in-use preference"; `ClaudePathRows.test.tsx` "still turns the Claude engine off from the chosen row's switch"; `ProviderStates.test.tsx` "groups the list under the frame's headings by the in-use switch, in one table with one set of column headers"; `settings-project-bindings.spec.ts` "a provider turned off for one project is refused there and inherits again" |
| I42 | `engine-picker-new-thread-project-off` | Beta | new thread in that project: the line "The selected default provider is unavailable for this project. Choose another model." with Retry, Send disabled, pill lists the other providers | `useDraftModelDefaults.test.tsx` "does not silently substitute another provider when a configured default is disabled or missing" (tests the hook, not the picture; said); server refusal "Codex is turned off for this project." (`preferences.rs` `check_engine_enabled`) and the spec |

## Existing frames changed (9)

`s-x-provider-detail`, `s-x-provider-detail-update`, `claude-path-settings-sdk`, `-cli`, `-host-restarting`, `-host-unavailable`, `-host-mismatch` drew a Send feedback row on the Claude Code page. The app offers it on Codex only (`hasFeedback`: id `codex` or an instance of Codex; `ProviderFeedback.test.tsx` "offers the action only where the route exists"; the service answers 422 `unsupported` for Claude). The row is removed and the caption says so. `claude-path-settings-sdk-narrow` and `-cli-narrow` had only the sentence "The Models, Send feedback and Remove rows are unchanged." in the caption; fixed. Labels unchanged.

## Where the audit's "what to draw" differed from the app

- I9: no "narrow window" (no width test); "refused as unsupported for any other engine" is a service answer, the web never offers the entry there, so it is a caption, not a frame.
- I41: the banner has no Check again button and no "recovered" message and no "problem / missing / unknown" banner of its own. It is one warning line with one of four sentences (not installed, a reported problem, signed out, updating); unknown authentication shows nothing; Check again is on Settings > Providers. The spec `web/e2e/real/provider-health.spec.ts` exists (the audit could not locate it).
- I15: the menu is one flat list of names; there is no grouping by source, no source label and no description for `$`. There is no empty or no-match state: the menu is drawn only when it has rows (`menuOpen = matches.length > 0`), so no frame is drawn for them. It is not Claude-only: the service lists the library skills for any engine whose skill delivery allows it, and adds the Claude CLI's own (config, checkout, plugins) for Claude. The audit's "no menu on other engines" is wrong as far as I can read it; not asserted by a test. At most six rows (`MENU_ROWS`).
- I42: the toggle is the In use switch of the Providers table (`ProviderTable.tsx`, key `disabled_engines`), bound to the project picked in the "Applying settings for" bar; there is no control under Settings > Projects. The effect is not in the composer's picker: it is the new-thread screen (the pill lists only providers the project has not switched off, and a switched-off default is not silently replaced) and the service's refusal at thread creation. The Mixed state (All projects, projects differ) is built in the table and not drawn (no test names it).
- I40: `provider-cursor` and `provider-opencode` draw only the Refresh models button (Cursor's page is not in the beta). Neither draws a failure state. The app has no "partial" state (a refresh answer that lost every model never replaces the list: nearest equivalent, said in the failed frame) and no "engine moved away" state. `ProviderDetail.tsx:119` is Check for update (`api.refreshEngines`), not the model refresh; the model refresh is `useModelStore.reload` (`modelStore.ts`). `s-x-provider-detail` does not draw the Refresh models button the app has beside Add custom model (not changed; the new frames draw it).

## Seen, not changed

- `s-x-provider-detail` and the `claude-path-settings-*` frames draw a Remove row on the Claude Code page. The app draws it when `instance !== undefined || engine.tier !== "native"`; I did not verify whether Claude's tier is native, so this may be another wrong row (unverified).
- `claude-path-settings-sdk-narrow` and `-cli-narrow` have text off the left edge of the stage in the 3400 px scan (the closed sidebar), as before; their pictures are unchanged.
- The older `composer` frame draws Files and Skills headings in the `@` menu; the app's mention menu has none.

## Checks

- Light, Dark and Dim: all 19 new frames and `s-x-provider-detail` rendered with `tools/frame-pixels.mjs` (scratch copy with `<meta charset="utf-8">`) and looked at as contact sheets plus single frames. No clip, no wrong layout.
- Contrast: `tools/frame-contrast-overlap.mjs` over the 28 new and changed frames, 1,317 text rects: minimum 5.34 Light, 5.31 Dark, 5.51 Dim, none below 4.5. Disabled controls (2) and text behind the dialog scrim (402) are skipped by the tool.
- Overlap scan: the only overlaps are the dialog text over the dimmed page behind its scrim (modal, intended); the injected-overlap proof is flagged in every theme.
- Overflow scan at a 3400 px viewport: no frame wider than its stage; only the two unchanged narrow frames above.
- `html.parser` balance 0 and 0 for the page and for every new and changed section (asserted in the script).

## Unverified

- Nothing was run: no test, no app. Whether a spec passes, and how the web draws a state no test opens, is read from the code.
- The sample values (versions, account, model names, report id, the service sentences other than the ones the tests quote) are samples and are said so in the captions.
- Whether the Claude tier is native (Remove row), above.
- Which order the service lists library skills in for the bare `$` (the six names are samples).
