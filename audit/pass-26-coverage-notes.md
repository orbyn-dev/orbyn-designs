# Pass 26: coverage frames, "Agent or unconfirmed" (Planned)

Sources (read only): app `origin/main` `web/src/features/crew/capacity/coverage.tsx`, `coverage-area.tsx`, `live/LiveCoverage.tsx`; orbyn-engineering PR #713 `docs/crew/provenance-person-signal.md`. Fix: `kit/fix_crew_coverage_wording.py` (exec line added to `kit/crew.py` after the group-headers fix; every other exec line kept).

## Facts used
- The app draws no agent or person count by authorship. Built wording stays: "lines no person has reviewed · NN%", tiles Reviewed / In your queue / Not in a queue, column "Agent-written lines" (lines recorded), "Lines of a change that is neither reviewed nor waiting in your queue".
- #713: agent = worker identity; person = a commit the app made on a person action or one a person later attests; unknown counts as agent; v1 does not credit a person's manual commits. Coverage screens will fold unknown into "Agent or unconfirmed".

## Audit (all 448 sections, text of the built page)
- No frame draws an unknown count or column, a person-wrote-the-rest line, or an authorship number. Nothing was converted from built to Planned because nothing was drawn as built. Hits for "written by / who wrote / unconfirmed" elsewhere are artifacts, answer keys, briefs and reviews (engine authorship of a document), not line provenance; left alone.

## Changed (2 frames)
- capacity-coverage: "How to read this" gets two rows, each with a Planned pill and no number: "Agent or unconfirmed" (lines an agent wrote and lines no one has confirmed as a person's; lines Crew cannot confirm count here) and "Person" (a commit the app made on a person's action, or one a person later attests; a person's own commits are not credited). Description gains the Planned authorship sentence. The frame grows 1200 to 1260 px: the two rows added 55 px and the first try clipped the Person and Shares rows inside the page box.
- capacity-coverage-area: description only (file rows draw no authorship count; later Agent or unconfirmed and a person count, no numbers).
- Byte check: before and after build compared section by section; only these two sections differ. Second run of crew.py is byte-identical.

## Checks (headless Chrome, fresh profile per theme, one image at a time)
- By eye after the last edit: capacity-coverage legend box (How to read this) in Light, Dark, Dim, plus the full frame in Light. No clipping, overlap or misalignment; the "Agent or unconfirmed" label wraps to two lines in the 84 px label column, as other long labels do.
- Overlap/clip/outside/hscroll scan on both frames, 3 themes: 0 issues. Injected overlap on real legend text was reported; the frame at the old 1200 px height was reported (clipped box and 4 outside items), so the scan works.
- Contrast from rendered pixels (tools/contrast-measure.py), Light / Dark / Dim: labels 9.6 / 10.19 / 10.41, body text 17.1 / 15.99 / 14.04, Planned pill 5.74 / 6.87 / 7.89 (all above 4.5).
