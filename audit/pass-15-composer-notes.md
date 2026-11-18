# Pass 15: composer control labels (sweep) and contract-changed consumers

## Ruling and what the app does (read only, orbyn-dev/orbyn-engineering origin/main)
- Ruling (Products Research, final): `.composer-control` is `color: var(--color-muted)` at full opacity; `opacity: 0.6` only on `:disabled` (web/src/styles/model-picker.css).
- ComposerBar.tsx passes `disabled={busy}` to the model picker, the effort trigger and the access button. `busy = thread.active_run !== null` (Composer.tsx:148). RunState (generated/RunState.ts) includes `awaiting_approval`, so a thread waiting for approval is busy: its pickers are disabled.
- Service down: the app dims the whole composer lane to 0.6 (browser.css `.thread-stage[data-connection="service-down"] .composer-lane`), not the labels.
- The design token for the app's `--color-muted` is `--t3` (`.ecomp .r` colour); contrast-tokens (pass 11) set it to .60 / .58 / .64.

## Sweep (scripted, every frame of engineer-designs, crew-designs, components, crew-motion; Studio is on hold and untouched)
Composers drawn with pickers at .6 (all 3 pickers each):
- engineer-designs: 308 composers, 920 labels, 306 frames. 306 end in Stop, 1 in Queue (subagents), 1 in Send on a Running thread (hunk-send-chip).
- crew-designs: 43 composers, 129 labels, 43 frames. 28 end in Stop (the 21 narrow-panel frames and 7 others), 15 are the tag-* frames: a draft and a Send button on a Working thread.
- components, crew-motion: none.
Every one of them sits on a thread that is running or waiting (header Running, Working, Waiting for you; or the composer says Stop or Queue). In the app these pickers are disabled, so 0.6 is right.
Kept: 351 composers, 1049 labels, 349 frames. Changed: 0.
Not touched on purpose: 7 service-down frames (the lane dims; engineer-designs conn-service-down, -plain, -files, -activity, -side, conn-service-restart, conn-service-down-browser).
Already at full colour: 144 Engineer composers (Send, idle or no run shown) and 1 Crew composer; nothing to do.

So the ruling's premise (enabled controls drawn at .6) holds for no frame: the narrow-panel frames incl. disagree, fork and report show "Waiting for you" under a pending approval, which is an active run. background-narrow-panel has the same thread column as disagree/fork/report and stays for the same reason. If Products Research still wants these at full colour, the frames would have to draw an idle thread (a design change per frame), not a style change; the kit scripts assert the rule and fail if a composer at .6 sits on an idle thread.

## Contrast of the muted token on the composer background (computed over the composer's own background, then checked on rendered pixels of the picker labels, 2x)
| Theme | token | background | ratio computed | ratio rendered (extreme text pixel) |
| --- | --- | --- | --- | --- |
| Light | rgba(0,0,0,.60) = #666 | #fff | 5.74 | 5.74 |
| Dark | rgba(255,255,255,.58) = #989898 | #0a0a0a | 6.87 | 6.86 |
| Dim | rgba(255,255,255,.64) = #ababab | #161616 | 7.89 | 7.88 |
The token passes 4.5:1 everywhere; nothing to raise. For information, the disabled pickers (opacity .6 over the same background): 2.52 Light, 3.11 Dark, 3.63 Dim; disabled controls are exempt from the 4.5:1 rule.

## contract-changed
Listed 3 consumers; contract-consumers lists 4. Now the same four, same names and order: codex's redirect tests, the web client, the docs example (new row, a stale check like the other two, "Its worker was told at 14:51" so no worker is invented), the mobile app (Unverified). Header "4 consumers". The extra row is 81 px, so the window is 800 px tall (other Crew frames use 760 to 860). Banner "2 workers were told" is unchanged: the docs task's worker is not named.

## Changed frames
crew-designs: contract-changed (audit/fix-pr-ids-15.json). Nothing else.

## Method
- By eye (final state, Light, Dark and Dim unless noted): contract-changed (Light, Dark), tag-suggest, tag-chip-role, tag-multi (Dim), tag-narrow (Dark), tag-failed-offline (Light), hunk-send-chip, background-narrow-panel, disagree-narrow-panel, fork-narrow-panel, report-narrow-panel, approval, subagents, shell-console, conn-service-down. 15 frames; the composer region for 12 of them, the whole frame for 4 (contract-changed, tag-multi, tag-narrow, tag-failed-offline; 1 of them both).
- Scripted (Playwright, Light, Dark, Dim): the 1 changed frame x 3 themes: horizontal overflow, clipped or ellipsised text, composer overlap, content below the window, contrast of every text in the new list: 0 issues, minimum 5.61 / 6.68 / 7.44. The 9 kept sample frames x 3 themes: only pre-existing ellipsis truncation in unchanged rows (report-narrow-panel and the other narrow panels: "Preview check ..." line; subagents: "Also check the signup redirect"), not touched.
- Changed and not re-viewed by eye: none for Dim of contract-changed's final layout (scripted only).

## Seen, not changed (outside this ruling)
- tag-* frames: header Working, composer has a draft and an up-arrow Send. In the app a busy thread with a draft shows "Queue" (the button label); the frames draw plain Send. hunk-send-chip is the same on a Running thread.
- Studio Designs draws 3 frames with a Stop composer at full colour (Studio is on hold).
