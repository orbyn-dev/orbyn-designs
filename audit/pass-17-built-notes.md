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

## By-eye pass (headless Chrome, fresh profile per frame and theme, one image at a time, after the last edit)
All 24 views seen: each of the 8 frames in Light, Dark and Dim. Nothing needed fixing (an earlier scripted crop at 1000 px was the screenshot script, not the frames). Kit re-run twice after the views: working tree clean (byte-identical).

- Overlap/clip/outside scan: 0 on all 24 real views. Injected overlapping and clipped boxes were reported on every frame: overlap 1 to 2 and clip 1 on the 6 wide and Needs-you frames; the two 640 px settings frames were re-injected over real rows (left 60, top 270) and report overlap 1, clip 1, outside 1 in Light, Dark and Dim.
- Contrast from rendered pixels (180 text samples, 3 themes): all >= 4.88 except the dimmed labels of the busy control in the saving frame (2.5 to 3.5): disabled, exempt. Error text >= 5.6.
