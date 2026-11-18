# Pass 17: Could-not-start and Worker provider follow the built code

Source of truth: app code, read-only (orbyn-engineering origin/main, #691 Worker provider UI, #692 Could-not-start title). Changes only by `kit/fix_crew_built_17.py` (exec'd from `kit/crew.py` after `fix_crew_worker_provider.py`; every exec line kept). Second run, and the script alone: byte-identical. Outside the 8 sections (plus TOC links and the screen count 417 -> 420) `artifacts/crew-designs.html` is byte-identical to origin/main.

## Frames
| id | change | built |
|---|---|---|
| settings-crew-worker-provider, -any, -narrow | Planned pill dropped; title/description say Built; control wrapped in `.wp-seg` (aria-busy=false) | row built (#691) |
| settings-crew-worker-provider-saving (new) | control dimmed (opacity .6), aria-busy=true, no text, old choice selected | built |
| settings-crew-worker-provider-error (new) | inline plain-text alert under the row, "This action is only available in the desktop app.", old choice selected, no toast | built |
| settings-crew-worker-provider-error-narrow (new) | same at 640 px | built |
| needsyou-could-not-start | look unchanged (bold "Could not start", "Task <name> · <engine>", reason, Retry primary + Dismiss); description rewritten: confirms name "Task <name> · <engine>", busy label "Waiting for the answer", Retry replaced by the service message on task_busy | built |
| needsyou-could-not-start-narrow | card = kind label, the task's name, the reason; engine line removed | built |

## Code read
- `WorkerProvider.tsx` + `autopilot.css`: `.wp-row` (border-top like a row, grid 1fr auto, stacks under 640 px), `.wp-seg[aria-busy=true]{opacity:.6}`, `.wp-error` (p, role=alert, danger colour, full row). A failed read with nothing to show draws the same `p` with the read's message and no control (said in the error frame description). Order in `CrewSettings.tsx`: Autopilot rows, Worker provider, Engine tiers. The frame has no Path classes row (the app draws Path classes last), so the row stays immediately before Engine tiers.
- `NeedsYou.tsx`: NeedsRow shows `KIND_ONE` bold, `from`, cost; it renders no time (the ruling's "the time" is not in the code, so none is drawn). NeedsCard: kind, title (task name or id), no engine line for could_not_start, then cost. `NeedsYouInbox.tsx`/`TaskWrite.tsx`: off reasons and the two confirms (not drawn: both would cover the list; described).

## By-eye pass (headless Chrome, fresh profile per frame and theme, one image at a time)
Light, Dark, Dim viewed for the narrow Needs-you card and the wide row, and the settings frames in all three themes across the set (saving dark, any dim, base light, error light/dim, error-narrow light/dark, narrow dim). Findings: a first run cropped the Needs-you frames at 1000 px (script height, not the frames); none else. No damage after the build.

- Overlap/clip/outside scan: 0 on every real view. With an injected overlapping and clipped box, overlap was reported on every wide frame and the narrow Needs-you frame (1 to 2), clip on all (the 640 px settings frames reported the clip only; the injected overlap box fell on empty space there, so overlap in those two was proven on the wide frames that share the row).
- Contrast from rendered pixels (180 text samples across the changed rows, errors and cards, 3 themes): all >= 4.88 except the dimmed Any provider and Same as lead labels in the saving frame (2.5 to 3.5 on Any provider): the busy control is disabled, exempt. Error text: >= 5.6 in all themes.
