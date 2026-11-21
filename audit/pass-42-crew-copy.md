# Pass 42: Crew copy that follows orbyn-engineering #857 and #856

Built by `kit/fix_crew_copy_857_856.py` (run from `kit/crew.py`). `artifacts/crew-designs.html` is not hand-edited. 486 sections become 489; one frame changed, three added, ids stable.

## Code read first (orbyn-engineering origin/main)
- #857, the escape limit banner follows retention: `LiveEscapeLog.tsx` (`LimitBanner`), `model.ts` (`WHY.retention`), `check.test.tsx`, `docs/crew/escapes.md`. Drawn only when the log total is 5,000. The log read carries no kept count and no retention result, so "How many are kept now" reads Not measured with a Planned pill. The 20,000-event limit is not on the read, so the banner does not name it.
- #856, Needs you after a daily budget stop: `assemble.ts` (`backgroundItems`), `NeedsYou.tsx` (`NeedsRow`, `NeedsCard`), `assemble.test.ts`, and the core's sentences in `settle.rs` and `background_daily.rs`. The row shows the core's sentence as read and a hint line; the reset time is the one the sentence ends with, as written. The only action is Open. The web tells a daily stop by the words "daily budget" (the read has no flag), which the frame notes say.

## Changed
- `escape-limit`: banner text and Planned pill title replaced with #857's words; description rewritten to match (no "pruning", no 20,000 events). Title unchanged. The two narrow escape frames and every other frame quote none of the old text (grepped across kit, artifacts, audit; only the historical pass-20 note keeps it).

## Added (group 9, beside needsyou-background)
- `needsyou-daily-budget-stop`: the cap row (core sentence, then "This run stays stopped. New runs can start after the daily reset: <time>. The budget is fixed at creation.") and, for comparison, the unchanged lifetime row.
- `needsyou-daily-budget-stop-narrow`: 320 px panel, two cards (cap with reset, budget could not be read with "No reset time"), drawn as `NeedsCard` does (hint in the small kind style).
- `needsyou-daily-budget-stop-no-reset`: the two "could not be read" and "could not be updated" sentences, each with "No reset time: ... Open the run to review it."
`needsyou-background` is byte-identical.

## Planned
- The kept count in the escape-limit banner (Planned pill). Nothing on the Needs you frames is Planned; #856 is built.

## Samples, flagged
Crews, engine, times and counts are examples. "3 of its 2 turns today" is the code's own example: a run already going is cancelled at the cap and what the engine spent is shown, never clamped, so the count can pass the cap. The reset time is a sample ISO time with an offset, shown as written.

## Checks
- By eye: the four frames were each viewed in full in Light, Dark and Dim, one image at a time, after the last edit (12 images, fresh headless Chrome profile per render).
- Scripted, same 12 renders: overlap, clip, outside-frame and page-scroll scan over every text box in the frame: 0 flags. The scan was proven by an injected overlap on real content: a text span placed over an existing label was flagged in escape-limit (Light) and in the narrow frame (Dim).
- Contrast from rendered pixels: every text in the three Needs you frames and escape-limit is at or above 4.5, except the composer's disabled controls (Opus 5.5, High, Supervised) in the narrow frame's thread column, which are inherited unchanged from the existing narrow frames and are disabled.
- Balance: html.parser finds no unclosed or stray tag in the four sections; div counts match.
- Sections outside the four are byte-identical to main; the file differs only by the three added sections, the changed one and three TOC links. A second `crew.py` run and the standalone kit run are byte-identical.

## Open
- Pass number 42 is used because 41 exists twice (main's `pass-41-warp-beta.md` and open PR #375's `pass-41-t3-gaps-rulings.md`); renumber if #375 takes 42.
- The row prints the reset time as the core writes it (ISO with offset). The app does not format it for the person; a friendlier format would be a code change first.
- block-* and redact-* "New terminal" pill ruling: those frames are on `engineer-designs.html`, not the Crew page, so they are not in this PR.
