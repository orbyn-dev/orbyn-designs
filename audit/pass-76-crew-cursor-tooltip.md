# Pass 76: Crew Cursor "Reviewer only" frames follow the merged app

Built on origin/main a812a5c8 by `kit/fix_crew_cursor_reviewer_tooltip.py` (one new script, exec'd last from kit/crew.py). Code read-only: orbyn-engineering origin/main e9086f73b (#1166, #1170, #1171).

## What the code says
- Cursor's reason is "Not yet confined for writing work" (notice.rs REVIEWER_ONLY_REASON; docs/cursor-thread-contract.md, Crew; tests in EngineNote.test.tsx and crew/tests/reviewer_only.rs). It is a tooltip only (title on the chip, CrewRole.tsx), no engine name, no full stop.
- Engines Orbyn cannot gate get "Orbyn cannot ask before it acts" (UNMANAGED_REASON), the wording on engine-picker-crew-tiers and acp-status-crew-tiers. The "<Engine>" sentence of #1171 is for thread notices, not this tooltip.
- Reviewer only is a Crew role limit (`crew_role`), not a tier; the chip is separate from the tier row. Map it is a small Button on a row with no saved tier.
- Cursor is reviewer_only only on the engine host (ORBYN_ENGINE_HOST_CURSOR=1); flag off it is a plain ACP engine, role any.

## Changed (frames crew-cursor-reviewer-only, crew-cursor-reviewer-only-narrow)
Planned to Beta (title, TOC, description); invented confinement-check tooltip replaced by the code's reason (title attribute and the drawn-open tooltip); row pill "Planned" and the "Role limit" sentence removed; Map it drawn as a small button; tooltip box sized to its one line (row room 84 to 52 px, frame 32 px shorter). Description names the Engineer frames and what is still Planned (the confinement check that would lift the limit: no code reads one).

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run byte-identical, 507 sections before and after, same order; only the two sections and their two TOC titles differ; screen count unchanged.
- html.parser: both changed sections balanced.
- By eye: 2 frames x Light, Dark, Dim (6 images), one at a time, fresh headless Chrome per theme, after the final edit, on current main.
- Scripted (tools/frame-contrast-overlap.mjs): contrast min 5.61 Light, 6.68 Dark, 7.46 Dim; nothing below 4.5; overflow, clip, overlap: none; injected overlap flagged in each theme. Covered texts (105 per theme) are skipped by the tool, so the open tooltip and chip were read by eye only.

## Not verified
- No real Cursor turn on the host; the flag path was read in code, not run.
