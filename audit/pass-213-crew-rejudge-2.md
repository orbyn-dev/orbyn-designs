# Pass 213: Crew frames re-judged after #1922 and #1923

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_213.py`, exec'd last by `kit/crew.py` (after pass 209). 658 screens (one added, `needsyou-reading`), existing ids and order stable, 15 frames edited, 5 of them in the picture. A second exec prints "already applied" and the built file is byte-identical. Bytes outside the 16 changed or added sections differ only in the table-of-contents line and the screen count.

App read at `origin/main a2e0b21df` (after #1922) with `git fetch` and `git show` / `git grep` only; the app checkout never moved. Tests read, **not run**. Range checked: `b253ab1e7..a2e0b21df` (pass 209's base to now): web files only, no change under `crates/`.

## The question: is "Right now" above "No merges yet"?

**Yes, by the code.** `web/src/features/crew/dashboard/Dashboard.tsx` `ProjectView`, since #1923 (`869654c66`):

```
if (model.merges === 0) return <>{!compact && model.live ? <RightNow live={model.live} /> : null}<Empty name={name} /></>;
```

The row comes first in the JSX, so it is drawn above the empty state. It ignores the window (the comment in the code says so), and it is not drawn in the 320 px panel (`compact`) or when the service sends no `live` block.

**Test:** `web/src/features/crew/dashboard/rightNow.test.tsx` "still draws Right now for a repository with no merges, beside No merges yet". It asserts that "No merges yet" is on the page, the Needs you value is 1, its one row is "A watch that is failing", and the four history tiles (`dashboard-tiles`) are absent. **It does not assert the order**; the order rests on the JSX above. The app's own Preview frame (`#/preview/crew/dash-empty`, sample client in `web/mock/crewDashboard.ts`) sends a zero live block for `orbyn-engine`, so it draws the row with "Nothing waits for you." and "Nothing is running." above "No merges yet".

**What the designs said:** `dash-empty` drew "No merges yet" alone, with no row. That differed. Fixed (see below).

## Verdicts

| Frame | Verdict | Evidence (app `a2e0b21df`) |
| --- | --- | --- |
| dash-empty | **fixed**, picture redrawn | The zero Right now row now sits above "No merges yet" (stage taller by 152 px). The disabled "Open the Review queue" button now carries the Planned mark the app draws (`dashboard/parts.tsx` `WHY.queue`, `Dashboard.tsx` `Empty`). Test: `rightNow.test.tsx` above; `frames.test.tsx` lists `dash-empty` text. |
| dash-default, dash-filters | **fixed**, picture redrawn | The app draws the row above the four tiles on every non-compact page with a live block (`ProjectView`; `mock/crewDashboard.ts` sends two waits and two workers for the default repository). The picture had no row. Added (copied from `needs-one-source-dashboard`); stage taller by 213 px. |
| dash-low-sample | **fixed**, picture redrawn | Row drawn under the "few merges" note and above the tiles, in its zero state, as the Preview frame sends it for `orbyn-planner`. Test: `rightNow.test.tsx` "draws zeroes with no rows and its own lines when nothing waits and no worker works". Stage taller by 161 px. |
| dash-narrow-window | **fixed**, picture redrawn | At 640 px the app is not compact, so the row is drawn (compact is the side panel only). Stage taller by 204 px. |
| needsyou-reading | **added**, Beta | New. #1923 `869654c66`: `needsyou/useNeedsYou.ts` stays loading while any source reads and nothing is listed; `NeedsYouInbox.tsx` draws `Loading` "Reading what needs you" (`product/ui/states.tsx`, skeleton after 400 ms). Tests: `needsyou/firstLoad.test.tsx` "never says Nothing needs you while the shared read is still on its way, then lists what it holds"; `needsyou/inbox.test.tsx` "announces the wait while the sources are read"; `product/ui/states.test.tsx` "draws the static skeleton only after the wait, with the label read at once". The picture draws the four bars (62, 88, 62, 62 percent wide, as `base.css` `.skeleton`) and no count in the sidebar. |
| needsyou-empty | **fixed** (caption only) | "Nothing needs you" now appears only after every source has answered (#1923); points at `needsyou-reading`. Picture unchanged. |
| needsyou-inbox | **fixed** (caption note) | One shared read (#1922). Picture unchanged. |
| crew-sidebar-row, kc8-resumed-stopped-again, needs-one-source-board, needs-one-source-board-narrow-panel, needs-one-source-inbox, needs-one-source-working-board | **fixed** (caption only) | Pass 209 said the sidebar count comes "from the Inbox's own read". Since #1922 (`c5fdb03ea`) `Shell.tsx` mounts `NeedsYouShared` once and `CrewNavRow.tsx` and `NeedsYouInbox.tsx` take their state from it. Test: `needsyou/sharedCount.test.tsx` "show one number from one read, and both change at once when a row is dismissed" (count equals list, the pair sends no more reads than the Inbox alone, a dismissal drops the count and shows "Nothing needs you" together). The older `flow/live/flow.test.tsx` count test (line 468) is unchanged and still stands for the lone sidebar. `needs-one-source-inbox` also notes that the notification comment its caption called stale was corrected in the same change (`notify/text.ts`). |
| needs-one-source-dashboard | **fixed** (caption) | The caption said no web module reads the crew-level idle flag. Since `cf5c5fe03` `dashboard/model.ts` `DashLive.idle` carries it ("Carried, not drawn: the page has no Idle tile"); no screen draws it. Picture unchanged: it already drew the row above the tiles. The tile is still its own read (the dashboard route), not the shared one. |
| needs-one-source-cleared | **kept** Planned; caption note | The Inbox-and-sidebar half of "one answer, cleared everywhere" now has a test (`sharedCount.test.tsx`). The Board, dashboard and Review queue still read their own routes, no test follows one answer through them, and the Inbox still keeps dismissals in this browser (`DISMISSED_KEY`; the service dismiss route is never called). |

## Re-checked, not changed

| Frame | Verdict | Evidence |
| --- | --- | --- |
| kc8-stopped-reasons, kc8-resumed-stopped-again (stop sentences), kc8-stopped-could-not-start-dismissed | **kept** Beta | #1913 `c306381d6`. `board/model.ts`, `board/BoardView.tsx` and `board/board.test.tsx` are not in `git diff b253ab1e7 origin/main`. |
| needs-one-source-idle (Map header "Idle"), needs-one-source-working-not-idle | **kept** | #1915 `48de9048e`. `map/MapView.tsx` and `map/kc3.test.tsx` unchanged; `map/model.ts` changed by a comment only (the crew-level flag is drawn by the Map header). |
| Sidebar count sentences (#1914) in crew-sidebar-row and the needs-one-source frames | **kept**, wording updated above | `CrewNavRow.tsx` was refactored into `NeedsCount`, `Alone`, `Count`: same markup, same "N thing(s) wait(s) for you" label, nothing at zero or while not ready. |
| needs-one-source-review-queue | **kept** Planned | Nothing outside `web/src/generated` reads `waiting_elsewhere` (`git grep`). The sentence that the count equals the Inbox's is still true (shared read). |
| needs-one-source-merge-gate-waiting, kc10-notify-merge, kc10-notify-review | **kept** | `notify/text.ts` changed by a comment only. |
| dash-metric (`MetricView`), dash-breakdown (a crop below the tiles), dash-many-repos (`AllRepos`), dash-loading (`Skeleton`, no row), dash-error (`Failure`), dash-narrow-panel (compact, no row), dash-area-history | **kept** | The app draws no Right now row on these paths (`Dashboard.tsx`). |

## Checks

- Idempotent: a second exec of `fix_crew_pass_213.py` in the same namespace prints "already applied"; the built file hash is identical to the first build (`shasum`).
- Asserts in the script: caption sentence counts (once each), picture-piece counts, `html.parser` balance (0 unmatched, 0 open) per changed picture and for the new one, no angle brackets or em dashes in captions, one "Pass 213 note." mark per caption, ids and order, every other section byte-equal. Source (`kit/`) and built file rebuilt together; `git status` shows only `artifacts/crew-designs.html`, `kit/crew.py`, the new script and the audit files.
- By eye in Light, Dark and Dim (`tools/frame-pixels.mjs` on a scratch copy with `<meta charset="utf-8">`): all six changed pictures (dash-empty, dash-default, dash-filters, dash-low-sample, dash-narrow-window, needsyou-reading) in all three themes were rendered; dash-empty (Light, Dark), dash-default (Light, Dark, Dim), dash-filters (Dim), dash-low-sample (Dim), dash-narrow-window (Light, Dark), needsyou-reading (Light, Dark, Dim) were opened and looked at.
- `tools/frame-contrast-overlap.mjs`, three themes, the six pictures plus needsyou-empty: minimum contrast 5.42 (Light), 6.03 (Dark), 6.50 (Dim); zero below-threshold text, overlap, clip or outside-the-frame text in every frame and theme.
- Overflow scan at a 3000 px viewport: no horizontal overflow (`scrollWidth` equals `clientWidth` on every stage: 1160, and 640 for dash-narrow-window); the vertical clip check found one 6 px clip in dash-default at an earlier growth of 201 px, which was raised to 213 px and then read zero.

## Not verified

- `html.parser` over the whole page reports 13 unmatched end tags and 21 open tags before this pass and the same after: pre-existing and outside the pictures changed here; the per-picture balance (0 and 0) is what the script asserts.
- No app test was run. "Tested" means a named test reads as asserting the claim; the order of the row and the empty state is **not** asserted by any test.
- The skeleton's bar widths come from `base.css` (62 and 88 percent, 14 px tall) and the `:nth-child` rule, read, not measured in the app.
- `needsyou-reading` shows the sidebar without a Crew count; that follows `Count` returning null when the state is not ready, read, not run.
- The dash-breakdown crop and the dash-metric page were judged from the code path, not re-rendered.
- dash-filters: the open project menu covers the right tile's rows in the picture; it does in the app's Preview frame too by position, but this was not compared pixel for pixel.
