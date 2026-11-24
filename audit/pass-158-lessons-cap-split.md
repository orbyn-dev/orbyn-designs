# Pass 158: the lessons card mixed two caps; now one frame each

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_158.py`, exec'd last by `kit/crew.py` (after pass 157). It changes 2 existing sections and adds 1: 633 to 634 screens (the page note count follows). Other sections, ids, titles, groups and order are asserted unchanged; the TOC gets one link.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main a74e23b7e; HEAD never moved).

## Code evidence

- `web/src/features/crew/lessons/LessonCard.tsx` `stateWords()`: the State row has separate branches. `in_next_brief` reads "On: goes into briefs"; else `hidden_by_cap` reads "On, but over the cap: readable under Hidden, never in a brief" (no final full stop in the app); else a skill; else "On, but not in the next brief right now: the repository's switch, the newest five or the 1500-character cap."
- `card.test.tsx` "does not claim a hidden lesson goes into briefs, and says it is over the cap" asserts the hidden-by-cap sentence and no "On: goes into briefs".
- Store cap: `crates/orbyn-core/src/store/crew_lessons.rs` `REPO_CAP` 50, `GLOBAL_CAP` 20; `crew/README.md` (at the cap the oldest least-used lesson is hidden, never deleted); `docs/crew-lessons.md` (`hidden_by_cap`: over the cap, readable under Hidden). Per-brief cap: `brief_cap` 5 lessons and 1500 characters.
- `Given to` follows `in_next_brief` only, so a hidden lesson gets the same "Not in the next brief, so no worker gets it yet" row as the cap frame.

## Changes

| id | change |
|---|---|
| lessons-card-not-in-brief-cap | State row is only "On, not in the next brief: this repository is over the 5-lesson limit for a brief." Caption: the store-cap sentence pass 156 appended is removed and the frame points to the new one; "in one sentence" restored. |
| lessons-card-hidden-by-cap (new, after it, same group 32) | Same picture and size; State row is "On, but over the cap: readable under Hidden, never in a brief." Caption cites the code above and says it is not the per-brief limit. |
| lessons-card | One caption sentence names the new frame. Picture unchanged. |

The final full stop in the new State row is kept (the lead's wording; the app has none), and the caption says so.

## Evidence

- Rebuild twice and the script alone: sha256 9efa557aeb40 each time. Before the pass the rebuild matched the committed file (f958b9da5820). Against HEAD: exactly the 3 sections above differ (plus the last chunk, which holds the page note), head identical except one TOC link, same other ids in order. Second exec prints "already applied".
- html.parser (void and self-closing handled): 0 mismatched, 0 unclosed in the 2 pictures (asserted in the script).
- By eye (fresh headless Chrome per theme, `.stage` clipped whole, viewport 1400x2400): lessons-card-hidden-by-cap and lessons-card-not-in-brief-cap x Light, Dark, Dim = 6 images. Nothing clipped, overlapping or mis-spaced; the new State row fits on one line.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy with viewport height 2400 so no text counts as covered): 140 text rects per theme, 0 skipped, below 4.5: 0 in Light, Dark, Dim (lowest 5.61, 6.68, 7.46, the sidebar "Find a setting").
- Overflow, clip, outside, overlap: 0 in both frames x 3 themes. The scan sees overlap: 0 without and 2 with an injected span.

## Could not verify

- A clipped-child injection was not run.
- Whether the Designer wants the final full stop dropped to match the app.
- The app's per-brief sentence differs from the frame's (the app says "right now: the repository's switch, the newest five or the 1500-character cap."); the frame keeps the Designer's wording, as before.
- CI is off; no merge.
