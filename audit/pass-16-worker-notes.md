# Pass 16: Worker provider setting and Could-not-start card (5 new Crew frames)

Source of truth: the app code (read-only, orbyn-engineering origin/main). Frames added only by `kit/fix_crew_worker_provider.py` (exec'd from `kit/crew.py` after `fix_crew_composer_labels.py`; every exec line kept). Second run: byte-identical. Outside the 5 new sections (and their TOC links and the "N screens" count) `artifacts/crew-designs.html` is byte-identical to origin/main. Sections 412 -> 417.

## Frames
| id | what | built or Planned |
|---|---|---|
| settings-crew-worker-provider | Settings > Crew + Worker provider row, Same as lead selected | row Planned (pill); page built |
| settings-crew-worker-provider-any | same, Any provider selected | row Planned |
| settings-crew-worker-provider-narrow | 640 px window, one column, control under its text | row Planned |
| needsyou-could-not-start | inbox, 2 Could-not-start rows, Retry on another engine (primary) + Dismiss | all built |
| needsyou-could-not-start-narrow | 320 px panel, 2 cards | all built |

## Code read (what decided the drawing)
- `settings/crew.tsx`: every row is label + help + a read-only `cx-sv` value; no row is an editable control. `worker_provider` appears nowhere in web/, crates/ or mock/. So the row is Planned, and its two-choice control is the Crew segmented control (`cx-segx`, same as the Crew views), not a new component.
- `needsyou/assemble.ts` `couldNotStartItems`: title "Could not start", cost = service reason or "The worker never ran.", from "Task <name> · <engine>", actions Retry on another engine (primary) + Dismiss, no approve/deny. `couldNotStart.test.tsx`: Retry and Dismiss each ask first; no-engine refusal text. `web/mock/board.ts`: sample tasks and the reason "Crew workers on Codex are not available yet." Drawn from those.
- Not approval-styled: no Allow/Deny/Approve, no amber, own filter chip. The thread behind the narrow frame has no pending approval (the approval block of the source frame was removed so the frame does not contradict the inbox).

## Differences from the ruling (for Products Research)
- Ruling said title "Could not start: <reason>". The app's title is "Could not start" and the reason is the line under it. Drawn as the app does.
- App finding, not fixed here: `NeedsCard` shows `item.engine ?? item.from`, so a Could-not-start card in the narrow panel shows "codex" and not the task's name, and its kind line and title both read "Could not start". Drawn as built, said in the frame description.

## By-eye pass (headless Chrome, fresh profile per run, one image at a time)
- 5 frames x Light, Dark, Dim = 15 views. Found and fixed: narrow settings frame stretched every value pill to full width (now `justify-self:start`); narrow frame clipped at 1700 px (now 1900); wide frame had 130 px of spare height (1590); the cloned narrow-panel thread showed an approval and a decline-feedback composer (removed, composer placeholder is the thread default). Re-viewed all after the fixes: no damage.
- Overlap/clip scan: 0 on all 15 views; an injected overlapping box and an injected clipped box were reported on every frame (overlap 1 to 4, clip 2), so the scan can fail.
- Contrast from rendered pixels, >= 4.5 for text: all pass. Only exception: the three composer pickers (Opus 5.5, High, Supervised) in needsyou-could-not-start-narrow at opacity .6 (2.5 to 3.6): disabled on a busy thread, exempt.
