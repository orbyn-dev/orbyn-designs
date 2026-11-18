# Pass 27: stray closing divs removed at the source (Crew, Engineer)

Follow-up to pass 25 (#344, Crew) and pass 26 (#346, Engineer). Those passes made the layout independent of the stray `</div>`; this one removes the stray closes. The four style lines from #344 and #346 stay (harmless). Planner is held and not touched.

## Counts
| Page | Sections | Sections fixed | Strays removed | Missing close added |
|---|---|---|---|---|
| Crew | 448 | 17 | 17 | 0 |
| Engineer | 903 | 230 | 232 | 1 (`acp-label`) |
| Planner | not touched | | | |

Divs counted with `html.parser` depth tracking per section (never regex), before and after.
- Crew before: 17 sections go below depth 0 (one extra close each). After: 0.
- Engineer before: 226 sections with one extra close, 3 with two (`signout-syncing`, `signout-sync-failed`, `signout-failed`) = 229 sections, 232 closes, plus `acp-label` one short. After: 0 sections off; all 903 balanced.
- Page level (live DOM in Chrome): Crew before, 95 of 448 sections and the note were children of `<body>`; Engineer before, 767 of 903 sections. After: `<body>` holds the two sprite SVGs, `div.wrap` and the scripts; every section and group header and the note are inside `.wrap` (Crew `.wrap`: 1 header, 32 group headers, 448 sections, 1 note; Engineer: 1, 21, 903, 1).

## Where each stray came from
- Crew, all 17: `_page()` in `kit/fix_crew_escapes_20.py` (#335) wrote `cr + body + '</div>' + _E_STAGE_END`. The body is already a closed `t14pg` block, so that `</div>` was one too many. Every frame built by `_page` (and so `_log_page`, `_chk_page`) had it: escape-log, escape-possible, escape-confirmed, escape-dismissed, escape-gap, escape-detail, escape-detail-tooling, the eight escape-check-* frames, escape-low-sample, escape-limit. The other escape frames (create-check, report, ...) use `_dlg` or their own tail and were balanced. Fix: delete `'</div>' +` there; `python3 kit/crew.py` now rebuilds balanced sections. `kit/fix_crew_group_headers.py` now asserts that no section has an extra close (it only printed the count before), so a rebuild cannot bring it back unnoticed. Second `python3 kit/crew.py`: no change.
- Engineer: the extra close is the stage wrapper's end written once too often, always the last `</div>` before `</section>` (the last two in the three double cases). It is in the frames of `build_eng.py`'s scratch source (`pub/orbyn-engineer-designs.src.html`, outside the repo) and in the group blocks it splices in; the `fix_engineer_*.py` scripts patch inside the frames and keep the tail. There is no single generator to edit, so the durable place is `kit/fix_engineer_stray_divs.py`: edits `artifacts/engineer-designs.html` in place, asserts 903 sections, 229 with strays, 232 closes, 3 with two, `acp-label` short by one, removes the trailing closes, checks every section is balanced; a second run says "no change". A rebuild from the scratch source must be followed by it (same note as `fix_engineer_group_headers.py`).

## Not trivially a stray (decisions)
- `acp-label` (Engineer): one close short, not extra. It ended `...</div></div></div></main></div></div></div></section>`; the missing close goes right before `</main>`, where the browser had already closed the open div (same DOM, proven below).
- The three double sections: the last two closes removed; nothing between them has content.
- No stray belonged to a deleted wrapper: in all 229 + 17 frames the removed close is the last close of the frame (Engineer) or the one `_page` added (Crew), and removing it left the frame's own opens and closes matched.
- Not changed, report only: 7 Crew sections close fewer divs than they open (net open at `</section>`): crew-panel-tabs-overflow (4), flow-narrow-window (6), lanes-messages (6), lanes-board-facts (6), lanes-narrow-panel (4), autonomy-override-warning (1), autonomy-override-off-warning (1). They are not strays: the browser ends the open divs at `</section>`, so nothing leaks out of the section and `.wrap` is not closed. They come from several older frame sources (not from #335), so they were left out of this PR; a follow-up can close them (the DOM would not change).

## Proof: frames identical
1. Bytes: for every changed section the only difference is the removed `</div>` (Crew 17 of 17 differ by exactly one `</div>`; Engineer 229 by the trailing 1 or 2, `acp-label` by one added `</div>` before `</main>`). Outside the sections the two pages are identical (the 4 style lines are the same as before).
2. Live DOM text and attributes: for every section's `.stage`, SHA-256 of the DOM `outerHTML` and of `innerText`, and the box size, before vs after: 0 differing (Crew 445 sections with a stage, Engineer 897; the 3 and 6 sections without a `.stage` were balanced before and are byte-identical).
3. Pixels: `tools/frame-pixels.mjs` shoots every section's `.stage` in headless Chrome (fresh profile per run, other sections hidden, animations off, prefers-color-scheme and the page's theme button set to Light, Dark, Dim), `tools/frame-compare.py` compares. origin/main (6da9b4c0) vs this branch, all sections, 6 runs per pair: Crew 445 x 3 themes and Engineer 897 x 3 themes, 0 differing in pixels, DOM, text and box. Position check from the same runs: `.stage` width and left edge equal before and after.
   - Honest note: a run is not always clean under load. Three observations, all in "before" runs or a single frame: (a) Engineer Dim before, first run: every frame rendered off from the second run of the same file; (b) Crew Light before, second full pass: the same; (c) one frame (`capacity-projects-error`, Crew Light after) once hashed differently. Re-running the same file gave the clean result each time (Engineer Dim before rerun twice, identical to each other and to after; Crew Light before twice identical and equal to after; `capacity-projects-error` four solo runs before and four after, one hash). The final numbers above are from clean reruns, never from dropping frames.
   - The check can fail: with `filter:hue-rotate(3deg)` added to one Engineer stage it reports that section's pixels and DOM as differing and the untouched one as equal.
4. A rebuild: `python3 kit/crew.py` twice (no change on the second); `python3 kit/fix_engineer_stray_divs.py` twice (second: no change, all 903 sections balanced).

## By eye (fresh headless Chrome profile per run, one image at a time)
13 sections, after the fix:
- Engineer: welcome-reopen (Light, Dark, Dim), add-project (the first section after it; Light, Dark, Dim), acp-label (Light, Dark, Dim), signout-syncing (Light, Dark, Dim), signout-sync-failed (Light), s-general (Dark), thread-menu (Dim).
- Crew: escape-log (Light, Dark, Dim), escape-possible (the first after it; Light, Dim), escape-detail (Dark), escape-check-retry (Dim), escape-limit (Light), escape-create-check (Dark).
Seen: complete frames, correct size and alignment, sidebars, dialogs and scrims, chips and tables intact, nothing clipped, nothing missing in any theme. The dim scrim over the settings page in signout-syncing and signout-sync-failed is unchanged; acp-label shows the composer, the Goose row and its Ready badge. The "escape-log" frame in Light was first captured while the page was still smooth-scrolling (a harness fault, fixed with `scroll-behavior:auto`, then re-shot and checked).
