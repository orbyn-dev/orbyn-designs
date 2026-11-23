# Pass 147: clearing a text generator choice and the project scope (Planned)

One new script, `kit/fix_engineer_pass_147.py`. Idempotent (second run prints "already applied", sha1 equal). 6 frames added and 6 changed in `artifacts/engineer-designs.html`; every existing id is still there in the same order (asserted); TOC gets exactly the 6 links; screen count 1607 to 1613; bytes outside the new and changed sections identical (asserted, TOC and count aside). App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 6aa2b90ec (#1333 landed).

## Evidence
- `crates/orbyn-core/src/agents/text_models.rs`: `layers()` (global map, the project's own map, effective = global with the project's entries replacing per engine), `text_generators()` (engine-level `chosen` reads the global map only; `project.chosen` = effective entry, `project.own` = the project's own map names the engine). Tests: `the_read_lists_an_engines_models_choice_reason_and_project` (writes the project map `{}`: `own` false, `chosen` back to the global model, `resolved` the global one) and `a_project_entry_wins_over_the_global_one`.
- `crates/orbyn-contracts/src/text_generators.rs` (`TextGeneratorProject { project_id, chosen, own, resolved, reason }`), `crates/orbynd/tests/threads.rs` (`the_text_generators_read_lists_models_choices_and_project_scope`), `docs/architecture.md` (Text generators: clearing is a write of the map without that engine at either scope; PUT /api/preferences, PUT /api/projects/{id}/preferences).
- Consequence drawn: no null write and no delete of one key, so the page sends the whole map for the scope minus the engine. A project cannot be set to Automatic over an all-projects choice (only set or removed), so a project menu has "Same as all projects" where Automatic would stand.

## Before and after, per id
New (all Planned):
- `textgen-picker-chosen`: menu open on Codex with GPT-5.2 Codex ticked (set for this project), Automatic enabled and pickable; caption says picking it clears (map without that engine).
- `textgen-project-inherited`: Codex shows the all-projects model, line "Same as all projects", no layers icon; other rows Automatic.
- `textgen-project-own`: layers icon, line "Set for this project · all projects use GPT-5.2 Codex Max", action "Use the global choice" (writes the project map without codex).
- `textgen-project-picker`: menu on that row: "Same as all projects" (hint: the global model), then models, own model ticked.
- `textgen-project-cleared`: back to the inherited row, plus a proposed confirmation "Saved. Codex follows all projects again."
- `textgen-project-own-narrow`: the own row in a 560 px window (action, icon and control wrap together under the text).

Changed:
- `textgen-picker`: picture. Before: menu on Codex with a model already ticked (it would have been identical to the new chosen frame). After: menu on a row with nothing chosen, Automatic ticked with its resolved model; caption rewritten (Automatic always enabled, a write goes to the scope the bar names).
- `textgen-list`, `textgen-no-models`, `textgen-save-refused`, `textgen-narrow`: picture, one line. The Codex row line "Your choice" under the layers icon now reads "Set for this project". Layers icon and that line mark only a value the project's own map names. `textgen-list` and `textgen-narrow` captions also extended (clearing, inherited, project scope).
- `textgen-default`: caption only, stage asserted identical.
- `textgen-empty`, `textgen-loading`, `textgen-error`: untouched (whole section asserted identical).

Not found in main: no frame drew Automatic as disabled or "Can't be cleared yet" (script asserts none of the 9 frames has that text or an `aria-disabled` control). So there was nothing to remove; the wording was only in the pass 133 audit note's open question 6.

New strings are proposals (said in each caption): "Same as all projects", "Use the global choice", "Saved. Codex follows all projects again.", the row lines. "Set for this project" is the layers icon's existing tip.

## Open questions
For Eng 1 (web):
1. Where is the all-projects choice edited? The scope bar under the title always names a project (no "All projects" entry in `s-x-scope`), so no frame can show the global write. `textgen-picker` and `-picker-chosen` therefore sit on a project view where nothing is chosen in all projects (first item Automatic).
2. The icon rule differs from `s-x-inherit`, which says every scoped row carries the icon with one of three tips (Set for this project, From this device, Default). Here an inherited row has no icon and says "Same as all projects", as asked. The Title model row above still shows its "From this device" icon. Keep both, or extend the tip set?
3. Should the action "Use the global choice" and the state label "Same as all projects" read alike?
4. The clear needs the whole map: send what the last read gave for the other engines (a stale read could drop a concurrent edit). Acceptable?
For Eng 4 (service):
5. The own row says what the project falls back to ("all projects use X"); that value is the engine-level `chosen`, which is global-only in the code. Is that meant to stay stable? `project.chosen` alone cannot give it when `own` is true.
6. A project cannot force Automatic over a global choice. If that is wanted, it needs a write the service does not have.

## Checks (CI off, temporary)
- Script asserts: counts and ids; existing ids unchanged and in order; TOC links and screen count; bytes outside new and changed sections identical; caption-only frame stage identical; one-line changes asserted as the only stage difference; div and span balance per section; Planned label and Source line per frame; second run a no-op.
- html.parser: unbalanced 0 over the 15 textgen sections.
- By eye, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, whole frame as one image, Light, Dark and Dim: the 6 new frames and the 5 picture-changed frames (11 frames, 33 images). Fixed on the way: fallback line broke inside "GPT-5.2", the narrow action sat left of the column (now right), project menu touched its select. `textgen-default` is caption only (proofread, not re-viewed).
- Contrast from real rendered pixels (patched scratch copy of `tools/frame-contrast-overlap.mjs`, `color(srgb)` parsed, viewport height 2400), 15 frames x 3 themes, 956 text rects per theme: minimum 5.47 Light, 5.69 Dark, 6.18 Dim; none below 4.5. 1 dimmed rect (the off select) and 15 covered rects (under popovers) skipped as the tool does. No clip, outside-frame or overlap flag; injected overlap flagged (1 hit, 0 without) in each theme. Clip and outside not injection-tested.

## Not verified
The app was not run and the web page does not exist: nothing here was seen against a live service or a running page, only code and tests were read. Samples (engines, models, project) are not real data. The Light, Dark and Dim themes of the real app were not compared.
