# Pass 59: backtest running banner and the two narrow report frames

`kit/fix_crew_backtest_narrow.py` (one new script, one `exec` line in `kit/crew.py`, after `fix_crew_backtest_pass.py`). Idempotent: a second run is a no-op. 4 frames changed in place, 0 new (507 screens), no TOC change. Lead rulings after #401.

## Changes
- No stop sentence where no run can be stopped (no live runner, no Stop in the web): `entry-crew-backtest-page-running` banner now reads "Only one runs at a time: it finishes by itself." and its description no longer says a person stops it on its report; `backtest-running` box loses "if you stop it" (and the earlier Partial clause). Eng fixes the app copy to match.
- `backtest-narrow-panel` and `backtest-narrow-window` redrawn from the fields `LiveReport` and the report route serve (the app's run fixture): a run card (state, day, Outcomes Partly measured, lanes that scored 2 of 3, tokens per engine) and one card per lane (state, escapes caught with recall, findings raised with unresolved, findings matched with precision; Not measured where the escape log can't say), lanes as the ids the service has. Removed: "64 pull requests replayed", the window, vendor-style display names (Sonnet 5.5, DeepSeek V4), the Checks card, "9 confirmed escapes: 6 reverted, 3 fixed". Planned pill: replays per lane are not served. Frame heights 860 and 900 so nothing clips.

## Checks (CI off, temporary: these are the local checks)
- Rebuild: second run no-op; bytes outside the 4 changed sections identical to origin/main (6618c991); html.parser balanced in each changed section.
- By eye: 4 frames x Light, Dark, Dim (fresh headless Chrome profile per theme, one image at a time after the final edit; a first dark pass showed mis-decoded characters because the local file has no charset meta, so the pages were re-shot from a copy with `<meta charset="utf-8">`; the pages themselves are unchanged).
- Scripted: clip, outside and overlap 0; contrast min 5.41 Light, 6.61 Dark, 7.43 Dim for the running frames and 5.33 / 6.44 / 7.43 for the narrow-window. `backtest-narrow-panel` Light reads 3.71 on "Waiting for you", the thread-header string of the shared Engineer shell; 54 Crew sections carry it, so it is left alone (a shell change, not part of this pass).

## Open questions
- The shell string "Waiting for you" (3.71 Light) is in 54 Crew sections: fix in the shell snapshot if wanted.
