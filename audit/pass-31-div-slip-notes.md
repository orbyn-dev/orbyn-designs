# Pass 31: `</main>` closes where `<main>` opens (Engineer)

Script: `kit/fix_engineer_div_slip.py` (counts asserted, second run is a no-op, md5 identical). Followup to `kit/fix_engineer_stray_divs.py` (PR #347).

## Root cause
First failing section: `welcome-reopen`. The stage is `.stage > .app > .ebody > aside + main > .ecol > .split > .r > .pad`. The content ended with five `</div>` before `</main>` where four belong (pad, r, split, ecol), then two after it (`.app`, `.stage`). The fifth close is the one for `.ebody`, written one place early. Section total stayed 0, so the earlier div-count pass never saw it; with html.parser `</main>` sat at depth 2 where `<main>` opened at 3.
Browsers: the early `</div>` pops `<main>` and `.ebody` together, the late `</main>` is ignored. Same DOM as the fixed source.

## Shapes (225 sections)
- A, 176: `...</div>x5</main></div></div>` (3 of them have two early closes: updateall/signout multi-slot).
- B, 49 (`redact-*`): the same early close, then a `.scrim` dialog or `.menu` written after it, still inside `<main>` for html.parser; `</main>` then comes after the overlay.
Fix for both: put `</main>` directly before the first `</div>` seen while `<main>` is the innermost open element, delete the later stray `</main>`. One tag moves per section; `</div>` count and file length unchanged.

## Counts
- 907 sections; 225 changed (families: s 70, acct 65, devices 12, provider 11, redact 10, signout 10, profile 7, install 7, scopes 7, updateall 6, update 5, host 4, snapshot 3, sync 3, welcome, pr, attention, acp, settings 1 each); 682 untouched.
- Brief said about 239; this file measures 225 with the same tools. No other section has a main or div mismatch.
- Left alone: `pr-detail-checks` has an unclosed `<span>` (different defect, not a div slip).

## Verified
- Full tag-stack check (div, main, aside, section...) per section: 906 of 907 clean after, was 681 (the one left is `pr-detail-checks`).
- Whole page: div depth 0 and `<main>` count balanced before and after.
- Frame ids: set and order of 907 section ids identical; all `id=` attributes identical.
- Bytes outside the 225 changed sections identical; file length identical.
- Rendered with `tools/frame-pixels.mjs` (headless Chrome, fresh profile per run): all 225 changed sections x Light, Dark, Dim, before vs after. Pixel hash, stage DOM hash, text hash and box: 0 differences in all 675 pairs (every family above covered). Light was rerun once alone after a first parallel run produced a spurious all-differ; the rerun was 0 differences. Themes really rendered: all 225 pixel hashes differ across the three themes.
- Not viewed by eye: no screenshots were opened; the claim rests on hashes.
