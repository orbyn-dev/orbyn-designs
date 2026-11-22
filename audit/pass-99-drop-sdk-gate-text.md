# Pass 99: drop the SDK-gate text, notice Info icon at 16 px, stale Details caption

Built on origin/main 7945f066 (designs, after #446) against app origin/main f8ca450e4 (read only, `git show`; app clone HEAD unchanged at f8ca450e4) by `kit/fix_engineer_drop_sdk_gate_text.py`. Only `artifacts/engineer-designs.html` changed: 21 sections (13 caption-only, 8 with a changed picture). Idempotent (second run prints "already applied"). Screen count and ids unchanged (1582). No Crew edit was needed: crew-designs, components and crew-motion contain no such text (grep below), so there is no kit/fix_crew_ script.

## 1. Lead ruling: no licence or approval gate for the Claude or Cursor SDK
The Anthropic and Cursor permissions are granted with no open-source condition, so no replacement text about licences is written. What the code says stays: Cursor starts on the engine host only with `ORBYN_ENGINE_HOST_CURSOR=1` and `ORBYN_ENGINE_HOST` set (`HostConfig::with_cursor`, crates/orbynd/src/main.rs, engine-host/src/main.mjs). It is a flag, not a licence gate. The Claude host has the same shape with `ORBYN_ENGINE_HOST_CLAUDE=1` (host/mod.rs); no Claude frame carried gate text. Every Cursor frame keeps its Planned label (nothing turns the flag on by default).

Grep (engineer-designs, crew-designs, components, crew-motion): 'not yet allowed', 'Cursor SDK', 'SDK', 'open-source', 'licence/license', 'permission', 'approval', 'gate', 'terms', 'decision', 'agreement', each read near Claude/Cursor/Anthropic/SDK. Only the sentences below matched. Unrelated hits left alone: permission modes, OS permissions, tool approvals, Review gate, Crew gates, the Settings · About open-source licences page (s-x-licences, the app's own licences list), the orbyn-workflow skill card text ("open-source contribution intake"), "The decision of 2026-11-22 makes the SDK the default" (Claude path default, not a gate), and the provider-list rows "The Cursor SDK is not included in this build" (enginehost-gaps-list, -narrow, -cards, provider-cursor; those are provider-list/ACP rows owned by another agent, and they state a build fact, not a licence).

Caption sentence, in the 15 frames cursor-thread-mode-picker, -mode-refused, -first-run, -first-run-engine, -mode-picker-narrow, -mode-refused-narrow, -first-run-narrow, -first-run-engine-narrow, -acknowledged, -acknowledged-details, -mode-refused-auto-edits, -mode-refused-auto-edits-narrow, -refused-engine, -refused-engine-narrow, -details-other-engine (all `cursor-thread-*`):
- Before: "...run only with ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST set, and no setting turns that on; Cursor SDK use is also not yet allowed."
- After: "...run only with ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST set, and no setting turns that on."

host-cursor-built-hidden and host-cursor-built-hidden-narrow (three changes each):
- Caption before: "...no setting turns it on, so a person cannot reach it, and Cursor SDK use is also not yet allowed." After: "...no setting turns it on, so a person cannot reach it."
- Caption before: "No real Cursor turn has run: there is no key and no terms decision, and the tests use a stand-in engine." After: "No real Cursor turn has run: there is no key, and the tests use a stand-in engine."
- Picture, last row of "Hidden, or not drawn". Before: "Terms [Planned] / Cursor SDK use is not yet allowed, so every Cursor host frame is Planned." After: "On by default [Planned] / Cursor on the host runs only behind ORBYN_ENGINE_HOST_CURSOR=1, so every Cursor host frame is Planned until it is on by default."

## 2. First-run notice icon
NoticeCard.tsx draws lucide `Info` at `size={16}`. The six notice cards drew the 13 px `#i-info` symbol (`ic sm`, circle r 8.5). Now an inline lucide Info (circle r 10, `M12 16v-4`, `M12 8h.01`) at 16 px, the way the refusal cards draw CircleAlert. Frames: cursor-thread-first-run, cursor-thread-first-run-narrow, host-cursor-continue-failed, host-cursor-continue-failed-narrow, unmanaged-thread-first-run, unmanaged-thread-first-run-narrow. These are all the frames with the notice card (`Before the first <Engine> run`); no other notice card exists. The Info icons in banners and notes elsewhere are other components and untouched.

## 3. cursor-thread-acknowledged-details caption
- Before: "The notice line shows once the web reads the notice; its client reads none today (cursorthread/api.ts), so the row shows the model until the real calls replace the stub."
- After: "The notice line shows once the project has answered the notice: the web reads it from the service (GET /api/projects/{project}/engines/{engine}/notice in cursorthread/api.ts, a 404 reads as no notice), and until then the row shows the model."
Code: 5f259dc23 makes `cursorThreadApi.notice` a real GET (404 reads as null); `EngineNote` shows the notice text once `notice.acknowledged`, else the model. The picture is unchanged.

## Changed ids
Caption-only (stage HTML identical, asserted): the 13 of the 15 `cursor-thread-*` frames above except cursor-thread-first-run and -first-run-narrow. Picture changed: those two, host-cursor-built-hidden(-narrow), host-cursor-continue-failed(-narrow), unmanaged-thread-first-run(-narrow). Total 21 sections.

## Checks (CI off, temporary)
- Script: counts asserted per section, second run no-op, text outside the changed sentences and icons byte-identical (the script rebuilds the old file from the new one and compares), everything outside `<section>` blocks identical, 1561 sections byte-identical, section ids, TOC anchors and screen count identical, div/span/svg balance of the 8 picture frames.
- By eye (fresh headless Chrome per theme, tools/frame-pixels.mjs, from a copy with `<meta charset="utf-8">`; every image viewed, none skipped): 8 picture frames x Light, Dark, Dim = 24 images. Images were mostly opened one per call; the three Dark/Dim/Light narrow host-cursor-continue-failed images and the host-cursor-built-hidden Dark/Dim pair were opened together. Pixel hashes of those 8 frames are identical before and after the last caption-only edit.
- Caption-only frames proofread as text (all 13 listed above plus the captions of the 8 picture frames); stage HTML asserted identical for the 13.
- Contrast (tools/frame-contrast-overlap.mjs, scratch copy patched for `color(srgb)` and a 2400 viewport) on the 8 picture frames: 267 text rects per theme, 4 skipped as dimmed on purpose (disabled Send/mode pick), 0 covered; none below 4.5. Minimum 5.34 Light, 5.69 Dark, 6.18 Dim.
- Overflow, clip, overlap: no clip, nothing outside the frame, no overlap in any of the 8 frames x 3 themes. Injected overlap flagged (0 without, 2 with).
- html.parser: the 21 changed sections balance (0 errors, empty stack).

## Not verified / open
- Not run in the app; the icon size and shape come from reading NoticeCard.tsx and lucide's Info.
- Still stale since 5f259dc23 and not touched (outside the ask): the web notice client is no longer a stub, but these captions still say Continue / Run without approvals fail with "This service does not offer that yet" and the notice is never read: host-cursor-continue-failed(-narrow) (the whole frame draws that error), host-cursor-built-hidden(-narrow) (the "Built in the web, with a stub client" card and the Details row note), cursor-thread-first-run(-narrow), cursor-thread-mode-refused(-narrow), cursor-thread-mode-refused-auto-edits(-narrow). The Details caption fixed above now disagrees with them. Needs a ruling: redraw host-cursor-continue-failed as a real network failure, or retire it.
