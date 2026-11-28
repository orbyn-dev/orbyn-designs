# Pass 207: the Run page draws the four new page checks (preview, accessibility audit, performance budget, visual compare)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_207.py`, exec'd last by `kit/crew.py` (after pass 204). 652 to 657 screens, ids stable, five frames added after `proof-narrow-window`. Idempotent (second exec prints "already applied"; the artifact md5 is unchanged).

App read at `origin/main 9938b23bb` by `git fetch` and `git show` only (the app checkout never moved). Tests read, not run.

## New frames (all Planned)

| Frame | What it draws |
| --- | --- |
| `pagecheck-preview` | passed, failed, skipped runs of a `preview` check: address, how it answered, console errors, screenshot |
| `pagecheck-a11y` | the same for `accessibility_audit`: violation count and list, optional screenshot |
| `pagecheck-performance` | the same for `performance_budget`: the measured value against its limit, in words and on a bar |
| `pagecheck-visual` | the same for `visual_compare`: baseline, current, difference, difference against tolerance |
| `pagecheck-narrow-window` | 640 px (the `runpage-narrow` width): preview skipped, a11y failed, performance failed, visual failed |

Each card is the Checks section of one run page, drawn in the idiom of the `runpage-*` frames of the Engineer designs (`pf-sec`, `pf-chk`). The row at the top follows the app's own row: outcome word (`pass`, `fail`, `skipped`), the label in mono, "no exit code", the duration, "commit a41c9e2", "Proves:" (RunPage.tsx). Under it, a Planned evidence block.

## What the service says per kind (origin/main 9938b23bb)

| Kind | Contract params (`check.rs`) | Runs? | Skipped sentence (checks.rs `ACCEPTED_LIMITS`, verbatim) |
| --- | --- | --- | --- |
| `preview` | `PageParams`: loopback `url`, optional `screenshot`; "a preview also requires no console errors" | No. `run_check_with` has no runner: skipped on every device | "A preview needs the app's browser engine, which lives in app/transport, and a decision on who serves the page and what counts as a console error." |
| `accessibility_audit` | `PageParams` | No | "An accessibility audit needs a rendered page and a decision on which accessibility bar counts as passing." |
| `performance_budget` | `BudgetParams`: `metric` token, `max` (no url, no unit) | No | "A performance budget needs a rendered page and a decision on the metric, how it is measured and its maximum." |
| `visual_compare` | `VisualParams`: `frame`, `tolerance_permille` (0 to 1000) | No | "A visual compare needs that browser engine and a decision on the baseline frame, its tolerance and where the image is kept." |
| `screenshot_only` (not one of the four, the model for them) | `PageParams` | Yes, with the desktop browser host (`browser.rs`, `tests/page_host.rs`): pass on a PNG, fail on a non-2xx, error when the host cannot answer, skipped with no host | "A screenshot needs the desktop app's browser engine, and this device offers none. The decision on storage is made: the image stays in the run's evidence." |

The skipped row's label is `<kind>: not run by this version. <sentence>` (checks.rs `skipped()`), at most 200 characters (164 to 180 here). The same line is the result's not-verified line.

**"no browser on this device" is not in the service.** No kind has that sentence. The nearest is screenshot_only's "this device offers none". The four sentences are about decisions each kind still waits on (who serves the page, the accessibility bar, the metric, the baseline), not about a missing browser. The frames use the service's sentences, word for word. When a runner exists and a device has no host, the service will need a sentence for that case; Eng 2 and Eng 3 choose it and the frames follow.

Screenshot evidence: `browser.rs` keeps the PNG in `<data dir>/crew-evidence/<task>/<check id>.png`; "its path and bytes never reach the worker or the lead". Every evidence block that has an image says "Kept on this device for you. The worker never receives it." No route serves the image yet.

## What the web says

`FlowRunCheck` has `label`, `outcome`, `exit_code`, `duration_ms`, `proves`, `commit` and nothing else. The page draws a row from it (`RunPage.test.tsx` "uses the run read for the prompt, checks, not-verified lines, commit and pull request": a pass row and a fail row). No field carries a URL status, console errors, violations, a measured value, a baseline or an image. No web test names a skipped row or a page kind. So every frame is Planned: "Service built and tested (unrun_kinds.rs: `every_kind_this_version_does_not_run_records_the_limit_it_waits_on`, `the_documented_limits_are_the_ones_a_skip_reports`) for the skipped state; the web does not draw it yet, so it is Planned." Pass and fail are not built in the service.

## Odd words and open points for Eng 2 and Eng 3 (not decided here)

- "per mille" is the contract's unit (`tolerance_permille`). What the difference measures is not written anywhere; the card says "Difference 38 per mille".
- `performance_budget` has no url and no unit; the card says neither. Which page is measured is open.
- Rule names and impact words in the a11y card (color-contrast, serious, ...) are examples; the audit tool and the bar are undecided.
- "preview start": the service says who serves the page is undecided, so the card shows the address and the answer, not a started server.
- How a skipped check counts in "N of M passed" is not covered by any test; the cards draw "0 of 1 passed".
- A non-2xx answer fails and a browser that cannot load is an `error` (screenshot_only's behaviour); `error` is not drawn.

## Reconciliation

crew.py's rebuild differed from main in one section, `crew-ledger-redaction-locked`: pass 203 removed a sentence by patching the built file (`fix_engineer_pass_203.py`), not the source, so any rebuild brought it back. This pass removes the sentence in the source (asserted once); the section is byte-identical to main.

## Checks

- Bytes outside the new sections, the table-of-contents entries and the screens count: identical to main (git diff: 3 hunks).
- html.parser balance asserted per new picture; no angle brackets or em dashes in captions.
- By eye in Light, Dark and Dim (`tools/frame-pixels.mjs`, scratch copy with a charset meta): all five frames, three themes.
- `tools/frame-contrast-overlap.mjs`: minimum contrast 5.61 (Light), 6.68 (Dark), 7.46 (Dim) over 155 measured text rects per theme; no overlap, clip or outside text. The tool skipped 169 rects as covered by another element. The red measured value (`3180`) hand-checked at 5.04 (Light), 5.69 (Dark), 6.18 (Dim).
- Overflow: each window is as tall as its content (no clipped card), no inner horizontal overflow.

## Not verified

- Nothing runs: the app's tests were read, not run. No claim about a runner that does not exist.
- The skipped label's 200-character cut: the service's cut mark is not drawn because no sentence reaches it.
- Phone width below 640 px: not drawn (the run page's narrow idiom is 640 px).
