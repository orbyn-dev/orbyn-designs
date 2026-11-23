# Pass 138: Crew KC6 watches updated to Eng 4's decisions, "Starts when" label, KC3 caption fixes

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_138.py`, exec'd last by `kit/crew.py` (after `fix_crew_g5_lessons.py`). It changes 22 existing sections and adds none: 565 screens before and after (554 when drawn, 565 after the rebase onto KC4 #500; the HTML was taken from main and rebuilt), same ids, titles, groups and order (asserted in the script). Plan rows KC6 and KC3 (docs/crew.md "Kiro Crew features"; parity M26, M23). Decisions: harness-crew/parked-designer.md ("KC6 label fix", "KC6 Eng 4 decisions", "KC3 Eng 1 answers"). App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 88ef30b57; HEAD never moved).

All watch frames stay Planned: Eng 4's rules are the intended behaviour and nothing is built. Every watch caption now says so once (`_P_PLANNED`) and the source line says the command limit is 100 today (SETTING_MAX) and 500 by Eng 4's decision.

## (1) "Kind" -> "Starts when", and the "Not built yet" chip

Code (88ef30b57): `BackgroundCreate.tsx` line 164 still draws `Starts when` + `<Chip>Not built yet</Chip>`; `Background.tsx` still draws "Triggers not built yet" (line 96, 168), the "Not built yet" chip on the Triggers header (line 114) and the sentence "Triggers are not built yet" (line 158). The code has NOT dropped the chip, so:
- the 6 watch-setup* frames now read `Starts when` + the app's `Not built yet` chip + a `Watch is Planned` pill (Watch is one more choice in the built picker; the picture before said `Kind`);
- the 27 existing frames that carry the chip are left as they are and not changed: settings-crew, background-new, background-new-label, background-new-schedule, background-create-daily-max, -min, -invalid, -range-per-run, -range-empty, -range-hours, -range-name-label, -range-narrow, -refused-runs, -refused-turns, -narrow, background-triggers, escape-possible, escape-settings, escape-empty, escape-low-sample, escape-error, escape-limit, escape-narrow-panel, escape-narrow-window, entry-crew-coverage-link-log, entry-crew-coverage-link-log-narrow-window, entry-crew-coverage-link-log-narrow-panel. When Eng 1 removes the chip in the app, these 27 plus the 6 setup frames lose it together (ids listed for that pass).

## (2) Eng 4's ten decisions: before -> after per frame

| id | before | after |
|---|---|---|
| watch-setup | Kind picker; command 1 to 100; "no model call" note | Starts when + chip; command 1 to 500; help line: checkout root, no network, 5 minutes a check (could not run: timed out), same always-denied and blast-radius screen as a re-run check; hours hint "at most 24 checks a day" (no extra cap); "at most 10 watches" in the dialog intro; baseline sentence in the note. Height 800 -> 860 |
| watch-setup-template | same | same additions; height 1130 -> 1170; caption points to watch-failing-template for a refused start |
| watch-setup-error | "Use 1 to 100 characters" | "Use 1 to 500 characters"; label and notes as above; 830 -> 890 |
| watch-setup-refused | N5 sentence only | same picture plus new label and notes; caption: same screen as re-run checks, runs again before each check, a later refusal is "could not run: refused" (not failing); 830 -> 850 |
| watch-setup-narrow | Kind choices wrap | Starts when choices wrap, chip and pill on the label, new notes; 520 x 1060 -> 520 x 1100 |
| watch-setup-saved | list, "Not checked yet" | adds "2 of 10 watches in this project" and a box "The first check is a baseline" (never raises; row then reads Passing or Failing); 700 -> 640 |
| watch-list | five rows | count line "4 of 10 watches"; Lockfile row "could not run: timed out" and command `npm run lockfile:check` (the old `npm ci --dry-run` needs the network, which a watch does not get); failing row "exit 2 · failing since 14:02"; note: 3 could-not-run checks raise one row. 800 -> 740 |
| watch-passing | exit 0, baseline row "First check -> Passing" | banner says the first check was a baseline; facts: no network, 5 minutes, "Kept: exit code and the last 20 lines, 2 KiB, secrets hidden, nothing else"; baseline row "Baseline: Passing / Recorded. A first check never raises."; recovery row "Passing again / Resolved the Needs you row from ..." |
| watch-failing | exit code only, no output | adds the redacted tail box (last 20 lines, 2 KiB, secrets hidden, exit 1); banner "the row resolves itself when a check passes"; caption: a change during a pause raises once, on the first check after resume. 760 -> 970 |
| watch-failing-template | one started run | history has both outcomes: 14:02 started Fix failing CI; Fri 6 Nov 09:02 "Could not start Fix failing CI: its 2 runs for today are used. The Needs you row stays raised." and the later "Passing again" that resolved it; 760 -> 870 |
| watch-still-failing | 15:02 and 16:02 exit 1, no row | 16:02 exits 2 (a different failure): latest line and tail updated ("replaces the one from 15:02"), still one row, no new change row; 760 -> 960 |
| watch-recovered | "Recovered. Nothing raised"; Needs-you clearing "not promised" | "Passing again": the pass resolved the Needs you row by itself and wrote the change row "Passing again"; fact "Needs you: the row from 14:02 is resolved"; 760 -> 880 |
| watch-paused | next check "compared with last result" | banner and caption: stored last result is the comparison, a change during the pause is acted on once on the first check after turn-on (a pass = "Passing again"); 760 -> 780 |
| watch-command-error | one "Passing -> Could not run" row; "never raised" | 3 checks in a row (00:02, 06:02, 12:02) cut off at 5 minutes: "could not run: timed out", no exit code; one Needs you row after the third, updated not repeated; facts "Could not run: 3 in a row", "Needs you: one row"; output box; history has no could-not-run row (not a change). 760 -> 850 |
| watch-history | five rows, no output | rows use "Baseline: Passing" and "Passing again"; box "Change detail" for Sat 7 Nov 14:02 with exit 1 and the redacted tail; foot says a different failure or a could-not-run check is not a row. 700 -> 720 |
| watch-needsyou | 1 watch row + approval, count 2 | 3 rows: Watch failing, **Watch could not run: Lockfile check** (3 in a row, updated not repeated), Needs approval; sidebar and filter count 3; both watch rows resolve themselves on a pass |

Decision-to-frame map: 1 baseline (setup, setup-saved, passing, history); 2 pause (paused, failing caption); 3 only pass<->fail (still-failing, history); 4 could not run (command-error, needsyou, list); 5 recovery (recovered, history, needsyou); 6 500 chars (setup, template, error); 7 24 a day, 10 a project (setup, saved, list); 8 tail and exit code (failing, still-failing, history, command-error); 9 refused start (failing-template); 10 5 minutes, checkout root, same screen, no network (setup, refused, every detail's facts, command-error).

Sample data: the tails (`FAIL web/nav/redirect.test.ts ...`, `Cannot find module "./redirect.helpers"`) are examples; no secret-looking text is drawn.

## (3) KC3 (Eng 1 answers)

| id | change |
|---|---|
| needs-one-source-dashboard | picture: next to "Right now / Planned" the line "Live count. Ignores the 30, 60 and 90 day range."; caption: the tiles are a live count of now, not a figure over the window; changing the range moves only the four history tiles |
| needs-one-source-inbox | picture: the question row's `Answer` button + Planned pill + `Open thread` became one `Open thread to answer`; caption: there is no new Answer screen; each action opens the existing place (thread, the held-command Approve and Deny, the merge's place in the Merge queue, the Review queue) |
| needs-one-source-cleared | caption: "Answering a question has no screen yet (Planned)" replaced by: the answer is typed in the existing thread, the row only opens it |
| needs-one-source-board, -board-narrow-panel, -review-queue | caption only: a card opens the existing place that answers it; no Answer screen is added. Picture asserted byte-identical |

The Inbox's "Open the merge" keeps its Planned pill: the Merge queue tab is itself Planned in the frames.

## Evidence

- Rebuild twice: sha256 f1180cd94a0f both times after the rebase (3579096a2cf7 before it); the script alone leaves it unchanged; a second exec in the same namespace prints "already applied" and leaves SECTIONS equal. Against origin/main (0954d151, KC4 merged): 565 ids in the same order, head and tail identical, exactly 22 sections differ (16 watch, 6 needs-one-source), 10492 links before and after (TOC unchanged), the 4 caption-only frames (board, board-narrow-panel, review-queue, cleared) have stage markup identical to before and the 18 picture frames differ.
- html.parser (void and self-closing handled): 0 unclosed and 0 mismatched in all 22.
- By eye: 18 frames whose picture changed x Light, Dark, Dim, each a whole frame in one image, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, after the final edit (heights tuned from Light first, then all 54 images viewed). Defect found and fixed: the first heights, sized for the added rows, left 150 to 250 px of empty frame under most detail frames (all cut to the content); nothing clipped or overlapping in the final render.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy that parses `color(srgb ...)`, viewport height 2400): 1112 text rects per theme (206 skipped as covered by the dialog, 1 as dimmed). Below 4.5: 0 in Light, Dark, Dim (lowest 5.34, 5.31, 5.51).
- Overflow, clip, outside: 0 in all 18 frames x 3 themes. Overlap: 0 except the four dialog frames (16, 13, 7, 11), all of them dimmed page text under the dialog (listed: every pair has the page's Flow, Trust, Every 24 hours ... on one side). Proof the scan sees: 16 without and 19 with the injected overlap span. A clipped-child injection was not run.

## Could not verify

- Nothing is built: every watch sentence is design intent from Eng 4's ten decisions; none was checked against service code. The "same always-denied and blast-radius screen" is `crew_screen_command` today only for re-runs.
- Whether Eng 1 has already removed the chip in a branch not on origin/main; read at 88ef30b57 only.
- The six KC3 frames I did not redraw (board, narrow panel, review queue, cleared) were not re-viewed: their stage markup is identical to before.
- The only rebase conflict was the exec list in `kit/crew.py` (both KC4 and this script kept); the HTML was taken from main and rebuilt. The by-eye pass was done before the rebase on the same 22 sections; the rebase touched none of them (asserted: exactly the same 22 differ from main).
- CI is off; no merge.
