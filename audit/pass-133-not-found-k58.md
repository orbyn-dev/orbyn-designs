# Pass 133: not-found frames (Beta) and K58 text generators (Planned)

One new script, `kit/fix_engineer_pass_133.py`. Idempotent (second run prints "already applied", sha1 equal). 12 frames added to `artifacts/engineer-designs.html`; no frame changed; every existing id is still there in the same order (asserted); TOC gets exactly the 12 links; screen count 1595 to 1607; every byte outside the 12 new sections, their 12 TOC links and the count is identical (asserted). App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 715b4153f.

## New frames
Beta (app #1253, built):
- `not-found-page`: Empty "Page not found", no body text, one action "Back to workspace" (link to `#/`). After `thread-empty`.
- `not-found-page-narrow`: the same in a 640 px window, left bar folded.
- `not-found-thread`: Empty "Thread not found" (404 on the thread read only), same one action.

Planned (K58, service in, web page not built):
- `textgen-list`, `textgen-default` (nothing chosen, Title model Not set), `textgen-picker`, `textgen-no-models`, `textgen-empty` (no engine for the scope), `textgen-loading`, `textgen-error` (read failed), `textgen-save-refused` (400 from the write), `textgen-narrow`. After `s-x-threads-titles`, on the Threads page.

## Evidence
- Not found: `web/src/app/shell/routes.tsx` (case "not-found"), `web/src/features/thread/ThreadView.tsx` (404 gives Empty, any other failure gives ErrorState), `web/src/product/ui/states.tsx` (Empty is `p.empty-title` plus children), `web/src/ui/controls.tsx` (LinkButton), `base.css` (.empty, .btn) and `shell.css` (.page), `web/src/app/App.test.tsx` (three tests: unknown address keeps its hash and draws Page not found with Back to workspace; unknown thread id draws Thread not found; a known route draws neither).
- The designs draw no address bar anywhere, so the address is said in the caption, not drawn. The Empty sits top left inside `.page` (24 px and 32 px padding), not centred, unlike the older `thread-empty` picture; drawn as the code does.
- Settings Close: the app test says Close returns to the page Settings covered with no extra history entry. No settings frame states where Close returns (only `s-general`: "a Close settings button, and Escape closes Settings"), so nothing was changed there, as the brief says.
- K58 route `GET /api/text-generators[?project=<id>]`: `crates/orbynd/src/routes/text_generators.rs`, `crates/orbyn-core/src/agents/text_models.rs` (`text_generators`, `choose`, `check_offered`), `crates/orbyn-contracts/src/text_generators.rs` (fields: `engines[]` with `engine`, `name`, `models[]` (ModelInfo: id, label, description, is_default, custom, options, input_modalities, upgrade), `chosen`, `resolved`, `reason` in chosen, legacy, small, thread, and `project{project_id, chosen, resolved, reason}`), test `crates/orbynd/tests/threads.rs` (`the_text_generators_read_lists_models_choices_and_project_scope`), `docs/architecture.md` (Text generators), `docs/parity.md` K58 ("Planned: web page").
- Write: no route of its own; `PUT /api/preferences` (or the project's preferences route) with `text_generation_models`, an object of engine id to model id, merged per top-level key (`settings/preferences/scoped.rs set_value`); a model an engine has listed and does not offer is a 400, message "{engine} does not list {model} as a model."
- What the model writes: a thread's first-message title and a confirmed commit or pull request text. Order: per-engine choice, then legacy `text_generation_model` (the Threads page's existing Title model row), then the engine's small model (haiku, luna, mini, flash, small), then the thread's model. Branch names and cleanup have no generator, so nothing is drawn for them.
- Nav: `SettingsPage.tsx` lists no Text generators section and web has no client for the route. So no nav entry is drawn; the group sits on the Threads page (which already holds Title model and has the scope bar), and the caption says so.
- Fields only from the route: engine name, model labels, chosen, resolved and reason, `is_default` (Default), `custom` (Added in settings), project choice (layers icon). Sentences on rows, empty and error titles, and the "Not set" text are proposed copy, said in the captions.

## Open questions
For Eng 1 (web):
1. A group on Threads or a page of its own? Today's nav has no entry; the group was drawn where Title model lives.
2. Does the Title model row stay once the per-engine choice exists? It is still step two of the order (the legacy fallback), so the frames keep it unchanged.
3. Empty state: where does "turn an engine on" go (Providers, "Providers in use" is bound to the scope per architecture.md)? Copy is proposed.
4. After a refused write (`textgen-save-refused`), does the row reload the engine's list?
5. Engine with no model list (`textgen-no-models`): control off, or a typed model id (the write accepts any plain id for an engine that has not listed)?
For Eng 4 (service):
6. There is no way to go back to Automatic: the write validates a model id as non-empty and objects merge per key, so a key cannot be removed or blanked through `PUT /api/preferences`. How does a person clear a per-engine choice (and a project's override)? The Automatic row in `textgen-picker` assumes an answer.
7. `reason` is never `thread` in this read (no thread), so a null `resolved` is drawn as "the thread's own model writes", from the architecture doc, not from a field.
8. Project scope: is `project.chosen` the project's own key or the merged effective one (the contract says effective map)? The frames show the layers icon on a project choice; the read does not say which scope a value came from.

## Checks (CI off, temporary)
- Script asserts: counts and ids; existing ids unchanged and in order; TOC links and screen count; bytes outside the new sections identical; div, span and main balance per frame; no bare placeholder tag in a caption; label, `(Planned)` suffix and `Source:` line per frame; second run a no-op.
- html.parser: unbalanced count over the 12 sections 0 (it caught two captions with a raw `<id>` and `<model>`; escaped).
- By eye, after the final stage edit (only two caption strings changed afterwards, stages asserted identical), fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, one whole frame per image: all 12 frames in Light, Dark and Dim (36 images). Fixed on the way: sidebar clipped at 460 px (now 640), narrow title under the title bar, picker menu over its own select, `textgen-default` Title model still showing a value, narrow frame too tall.
- Contrast from real rendered pixels (scratch copy of `tools/frame-contrast-overlap.mjs`, `color(srgb)` parsed, viewport height 2400), 12 frames x 3 themes, 629 text rects per theme: minimum 5.47 Light, 5.69 Dark, 6.18 Dim; none below 4.5. 1 dimmed rect (the off select) and 7 rects under the picker popover skipped, as the tool does. No clip, no outside-frame flag, no overlap. Injected overlap flagged (1 hit, 0 without) in each theme; clip and outside were not injection-tested.

## Not verified
The app was not run: no not-found page and no text generators response was seen in a real browser, the packaged app or a live service (read from code and tests). The Empty's top-left placement, sizes and the 640 px narrow width are matched by reading the CSS, not measured. The text-generators page does not exist, so every frame of it is a proposal. Samples (engines, models, the project name) are not real data. The Light, Dark and Dim themes of the real app were not compared with these pictures, only the design set's own themes.
