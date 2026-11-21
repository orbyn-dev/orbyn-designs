# Pass 39: Crew, Cursor is Reviewer only (Crew)

Script: `kit/fix_crew_cursor_reviewer_only.py`, run by `kit/crew.py` (one line added after `fix_crew_entry_back.py`). Counts asserted; idempotent (a frame already present is skipped); `python3 kit/crew.py` twice gives a byte-identical page. 2 new frames, 484 to 486 screens, none edited. The beta frames that draw Cursor as an ACP engine with a mapped tier (the Worker provider frames of Settings > Crew, built, #691) are left as they are: they draw what the app does today; the new frames are Planned and sit right after the "Any provider" frame and the narrow frame they are cloned from.
Bytes outside the 2 new sections, their 2 TOC links and the screen count are identical to origin/main (compared).

## Source (read only)
orbyn-engineering origin/main `docs/engine-host-protocol.md`: a pooled Cursor host cannot carry a per-run prefix, so a Crew writing worker on Cursor is refused until the host is started under the prefix per run; a family passes a confinement probe before Crew routes writing briefs to it. The label "Reviewer only" and the sentence are the lead's ruling plus that doc.

## New frames (2)
`crew-cursor-reviewer-only` (Settings > Crew, Engine tiers list: the Cursor row reads "Reviewer only" with a Planned pill and "Reviews only. Crew can't confine a Cursor run that writes, so it sends writing briefs to other engines."; no Map it); `crew-cursor-reviewer-only-narrow` (640 px window).

## Views (by eye)
Both frames x Light, Dark, Dim = 6 images, one at a time, fresh headless Chrome profile per theme, whole tall frame. Rebuilt on origin/main 94c6804e (after #371): the only difference in the cloned page is the Escapes button text ("Open"), so all 6 images were viewed again, one at a time.

## Contrast, scan
Same method as pass-39-cursor-threads. Both frames: lowest Light 5.61, Dark 6.68, Dim 7.46; nothing below 4.5. Overflow/clip/overlap scan: 0 flags in 2 frames x 3 themes; injected overlap flagged in every run.

## Structure
html.parser depth tracking: 2 of 2 balanced; section ids unique (486).
