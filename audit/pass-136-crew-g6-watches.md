# Pass 136: Crew KC6 "Watches" (heartbeat), plan row G6 in crew-kiro-gaps.md

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_g6_watches.py`, exec'd last by `kit/crew.py`. 16 new frames, no existing section touched (523 sections, was 507). All frames are Planned: nothing runs a command on a schedule without a model today.
Plan: docs/crew.md "Kiro Crew features" row KC6; parity row M26 (docs/parity.md). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 3323e1e50; HEAD never moved).

## What the code has today (so what is Planned and what is reused)

- `crates/orbyn-core/src/crew/background.rs`: four trigger kinds (`ci_failure`, `issue_label`, `schedule`, `dependency_update`); a trigger setting is 1 to 100 characters (SETTING_MAX), redacted by the locked redactor; `every_hours` 1 to 720; the crew is created off; per-run budget (turns 1 to 1000, minutes 1 to 1440) and daily budget per engine (runs 1 to 1000, turns 1 to 10000). No `watch` kind, no command setting, no last-result store.
- `background_listeners.rs`: the schedule timer (bucket of `every_hours`), `claim_background_event` as the dedupe (first write wins), at most one start per crew per pass, only enabled crews are read; event text never reaches a prompt. A watch is meant to reuse the timer and the claim; none of it runs a command.
- `autopilot/screen.rs` `crew_screen_command`: the command rules a person's check command gets today (empty or quote left open = "unreadable"; N1 to N10 from `hard.rs`; the blast-radius guard = "blast"; a refusal names the rule, never the command). Called today only by `rerun.rs` (re-running a task's checks). Using it at create and before each check is the plan, not code.
- Form: `web/.../BackgroundCreate.tsx`: field refusals as "Use 1 to N ..." (RANGE table), Create off until every number is in range, a service refusal drops when the field is edited. The frames follow it.

## Frames

| id | shows |
|---|---|
| watch-setup | Create form, Kind picker with Watch beside the four existing kinds, Command, Every N hours (the existing schedule control), When it turns failing = Raise Needs you, "no model call, no model budget" note |
| watch-setup-template | Same with Start the crew template: the four templates as the app lists them, per-run and daily budget (only a started run spends it) |
| watch-setup-error | Empty command ("Use 1 to 100 characters") and schedule 0 ("Use 1 to 720 hours"); Create off |
| watch-setup-refused | Service refusal under Command: "refused by N5: force-push, history rewrite or any push to main" (rule text from `hard.rs` RULES); Create on again |
| watch-setup-narrow | 520 px window, Kind and When-failing choices wrap, 488 px dialog |
| watch-setup-saved | List after Create: new watch, Off, "Not checked yet" |
| watch-list | Mixed list by name: Paused, Needs review (a normal crew), Could not run, Passing, Failing; "Last run or check" column |
| watch-passing | Quiet: last check exit 0, next check, only changes listed |
| watch-failing | Turned failing, raised once in Needs you; action Open in Needs you |
| watch-failing-template | Turned failing, started one run of Fix failing CI; action Open the run |
| watch-still-failing | Later checks exit 1: no repeat, says it already raised and when; no new history row |
| watch-recovered | Passing again; raises nothing; a new failure is a new change |
| watch-paused | Off: no checks; last result kept; what the next check is compared with |
| watch-command-error | Could not run (amber), distinct from Failing; nothing raised; last result unchanged |
| watch-history | The change list alone |
| watch-needsyou | The inbox row the watch raises (group 9); second row is the existing "Needs approval" row, so the count stays 2 |

Design choices: result = exit status; a change is passing to failing (raise), failing to passing (recovery, raises nothing), a first check (baseline), could not run (not a failure). "Failing" is one chip, "still failing" and "recovered" are states of the detail page, not new chips. Sample path `web/nav/redirect.ts` appears only inside the sample command `npm test web/nav/redirect` (not a risk sample; no risk chip is drawn). "Once per change" appears only as "is meant to" and "raised once, at 14:02" in a state that is sample data; no test backs it.

## Evidence

- Page rebuilt twice and `fix_crew_g6_watches.py` alone: sha256 b4258d26d1ca each time; a second exec in the same namespace adds 0 frames.
- Against origin/main: removing the 16 new sections and their 16 TOC entries gives origin/main's file byte for byte (the screen-count note is 523 vs 507); all 507 old ids in the same order. html.parser: every new section 0 unclosed, 0 mismatched.
- By eye: 16 frames x Light, Dark, Dim, each a whole frame in its own image, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, after the last script edit (the last edit, the history frame's rows, was viewed in all three themes; the narrow frame's height change in all three).
  Defects found and fixed before the final render: a Planned pill that overflowed the Kind segment (moved to the label: "Watch is Planned"); the history frame carried turn-on and turn-off rows that the other Redirect-tests frames lacked; Create was off after a service refusal (it is on again for the next try in the app).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy that parses `color(srgb ...)`, viewport height 2400): 847 text rects per theme, 206 skipped as covered by the dialog, 1 as dimmed. Below 4.5: 0 in Light, Dark, Dim (lowest 5.34 Light, 5.31 Dark, 5.51 Dim).
- Overflow, clip, outside: 0 in all 16 frames and 3 themes. Overlap: 0 in 12 frames; 10 or 11 in the four dialog frames, all of them dimmed page text under the dialog (same cause as `background-new-schedule`, 7). Proof the scan sees: 10 without and 13 with the injected overlap span. A clipped-child injection was not run.

## Open questions for Eng 4 (service)

1. The first check after a watch is turned on (or created): is a failing first result a change that raises once, or a baseline? Drawn: first check is a baseline; a failing baseline is not drawn.
2. After pause and turn-on: compare with the stored last result (drawn) or treat the current state as new, as the listeners do for a crew turned on later?
3. A different failure while it stays failing (another exit code, another output): drawn as no change. Should a new fingerprint count?
4. Command error: does a run of N errors in a row raise one Needs you row? Drawn: never raised, visible only in the list and the detail.
5. Does recovery clear the Needs you row from the failure? Drawn: not promised.
6. Command length: 1 to 100 characters if stored as a trigger setting (SETTING_MAX). Real commands may need more; a separate limit?
7. Daily cap: none drawn for the checks. The schedule floor of 1 hour already bounds a watch to 24 checks a day; is a per-day cap needed beyond that?
8. Does the page keep a redacted tail of the output (drawn: exit code only)? The reason words for Could not run (could not start, did not finish in time, refused now by the rules, folder not trusted) are examples.
9. Start the crew template: key of the claim (`watch:<crew>:<change number>` would follow `crew_background_events`); what the change row says when the start is refused (daily budget, run in progress, untrusted folder).
10. Run time limit of a check, and which cwd and environment the command gets (drawn: the repository's checkout on this device).

## Open questions for Eng 1 (web)

1. The picker is labelled Kind in these frames; the existing frames call it "Starts when" (and carry a "Not built yet" chip the app still shows although the schedule timer and CI watch are built). Keep "Starts when" with a fifth option, or rename to Kind when Watch lands?
2. The list's "Last run or check" column and the "Watch · no model · command" sub-line are new; the detail page (back link, state chip, switch, Turn on/off, Changes table) is a new page, not an existing one.
3. The five existing background frames still say "Triggers are not built yet; they are Planned (4h)" although `background-engine-start.md` says the schedule timer and CI watch are built. Not changed here.

## Could not verify

No live app: nothing is built, so every sentence about a watch is design intent. `crew_screen_command`'s sentences for "unreadable" and "blast" are not written in the app; only N5's text comes from the code (`hard.rs`). Whether `issue_label` and `dependency_update` listeners (plan row G7/KC7) change the kind list was not checked.
