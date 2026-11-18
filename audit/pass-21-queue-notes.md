# Pass 21: Crew composer shows Queue on a busy thread

Source: app code, read only (orbyn-engineering origin/main), `web/src/features/thread/composer/ComposerBar.tsx`. The submit button is one `<button className="send-btn">` with the same ArrowUp icon in both states; only `aria-label` differs: `serviceDown ? "Send, unavailable" : busy ? "Queue" : "Send"`, `busy` = the thread has an active run. So Queue looks exactly like Send (same dark disc, same arrow); the difference is the accessible name. Drawn as in PR #332 (hunk-send-chip): `role="button" aria-label="Queue"`, icon `aria-hidden`. No visual change.

Script: `kit/fix_crew_tag_queue.py` (exec'd from `kit/crew.py` after fix_crew_capacity_gaps.py; every exec line kept). Asserts 15 sections, each with one composer on a Working thread with pickers at .6. Second run byte-identical; outside the 15 sections (and nothing else) `artifacts/crew-designs.html` is byte-identical to origin/main (bd068e29), checked per section.

## Counts
- Crew frames: 436. Frames with an arrow/stop button in the composer: 44.
- Changed Send -> Queue: 15 (all tag-*): tag-suggest, -model, -role, -empty, -unmapped, tag-chip, -model, -role, tag-multi, tag-multi-sequenced, tag-failed-notinstalled, -signedout, -offline, -reasons, tag-narrow.
- Left: 29 composers with a Stop button (run in progress, already correct). Send left on an idle thread: 0 (no Crew frame draws an idle composer; every composer is on a Working or Waiting thread). Service-down frames are not Crew frames.
- tag-suggest description gains one sentence saying the button is Queue on this Working thread.

## By-eye pass
15 frames x Light, Dark, Dim = 45 views, headless Chrome, fresh profile per theme, one image at a time, last edit before the pass, no fixes needed so no re-view. Seen: all 45. Nothing moved; the send disc, pickers (.6), Planned pill, menus and cards look as before.
- Overlap/clip scan: 0 overlaps, 0 clips, no horizontal page overflow on all 45. Proven on tag-suggest with an injected box over the composer (2 overlaps reported), a clipped text (1 clip) and a low-contrast text (reported 2.9:1).
- Contrast from rendered pixels (text >= 4.5, large >= 3): the only text under 4.5 on all 45 views are the 3 composer pickers (Opus 5.5, High, Supervised) at 2.5 to 2.6, disabled in the app on a running thread and kept at .6 on purpose (pass 15 ruling); disabled controls are exempt. 0 other failures.
- Attributes read from the DOM on all 45: send is role=button, aria-label=Queue, icon aria-hidden; pickers opacity .6.
