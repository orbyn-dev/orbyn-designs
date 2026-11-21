# Pass 32: Code Mode frames (group 1 of the T3 sync sprint)

37 new frames, ids start with `codemode-` (952 to 989 screens), built by `kit/add_engineer_codemode_frames.py` (idempotent: second run prints "nothing to do" and the file is byte-identical; counts asserted; bytes outside the new section group, one scoped CSS block, 37 TOC links and the screen count are identical to origin/main). New group heading "Code Mode (Planned)" at the end of the page. Every frame is Planned: nothing of Code Mode is built yet.

Sources (read only): app repo origin/main `docs/code-mode.md` (orbyn-dev/orbyn-engineering#860), plan-t3-sync section 3, `tools/mcp/tools/definitions.rs` (tool names, descriptions, argument names), `crew/workers.rs` (allow list; refusal text "A crew worker cannot use <tool>."), `web/src/features/thread/ApprovalCard.tsx` (Needs you · tool, Waiting for approval, More / Always allow this command / Deny / Allow; Approved, Declined, Expired).

## Frames
- `codemode-approval`: Code Mode: approval for one call in a script
- `codemode-approval-script`: Code Mode: approval with the whole script open
- `codemode-approval-several`: Code Mode: two calls wait at once
- `codemode-approval-answered`: Code Mode: answered calls stay in the thread
- `codemode-approval-expired`: Code Mode: the approval timed out
- `codemode-approval-narrow`: Code Mode: approval in a narrow window
- `codemode-approval-script-narrow`: Code Mode: approval with the script open, narrow
- `codemode-search`: Code Mode: orbyn_code_search
- `codemode-describe`: Code Mode: orbyn_code_describe
- `codemode-run-running`: Code Mode: run log while the script runs
- `codemode-run-completed`: Code Mode: run log, completed
- `codemode-run-error-syntax`: Code Mode: run log, error: syntax
- `codemode-run-error-runtime`: Code Mode: run log, error: runtime
- `codemode-run-error-limit`: Code Mode: run log, error: limit
- `codemode-run-error-denied`: Code Mode: run log, error: denied
- `codemode-run-long-script`: Code Mode: run log, a long script
- `codemode-run-long-logs`: Code Mode: run log, a long log
- `codemode-run-long-result`: Code Mode: run log, a result that was cut
- `codemode-run-narrow`: Code Mode: run log in a narrow window
- `codemode-run-error-narrow`: Code Mode: run log with an error, narrow
- `codemode-paused`: Code Mode: paused, waiting for an approval
- `codemode-paused-resumed`: Code Mode: approved, the run resumes
- `codemode-paused-completed`: Code Mode: resumed and completed
- `codemode-paused-denied-caught`: Code Mode: declined, the script goes on
- `codemode-paused-expired`: Code Mode: nobody answered
- `codemode-paused-lost`: Code Mode: the run was lost
- `codemode-paused-narrow`: Code Mode: paused in a narrow window
- `codemode-setting-off`: Settings · Providers: Code Mode, off
- `codemode-setting-on`: Settings · Providers: Code Mode, on
- `codemode-setting-codex`: Settings · Providers: Code Mode on Codex
- `codemode-setting-narrow`: Settings · Providers: Code Mode in a narrow window
- `codemode-tools-listed`: Tools tab: the three Code Mode tools
- `codemode-simple-task`: Code Mode: a simple task stays a plain call
- `codemode-worker-tools`: Crew worker: the tools it may call, with Code Mode
- `codemode-worker-tools-narrow`: Crew worker: allowed tools, narrow
- `codemode-worker-search`: Crew worker: search names only what it may call
- `codemode-worker-refused`: Crew worker: an inner call the worker may not make

## Planned and why
All of it. The contract exists (docs/code-mode.md) but no code does: no sandbox, no tools, no `via` field on approvals, no run record or `code_run.get`, no `code_mode` setting. Each frame has the Planned pill in its heading; the settings and Tools-tab rows carry their own pill too.

## Where the doc stops and the frames go further (questions in the PR)
- Approval args (thread_id, prompt) and the "From: A Code Mode script, call N" row: the doc gives `via {code_run, call, script_sha256}` only; args and the calls-so-far list come from the run record.
- Expired approval: doc says a held call "waits until the approval times out" and a denial throws `denied`; it does not say what the script sees on timeout. Drawn as a refusal (error `denied`).
- Error messages (limit, denied, lost) are placeholders; only the heap message is specified.
- Switch location: drawn on Settings > Providers > the engine's page; the doc says "per engine profile" (provider instance vs Crew execution profile is not settled).
- Simple-task bypass: the doc has none (the engine decides), so no switch is drawn; one frame shows a plain tool row.
- Sample results (`{"id":...,"status":...}`) are placeholders; tools return `unknown`.
- Run log placement: drawn as the expanded tool row in the thread (no new surface); `code_run.get` is named in the doc, the screen is not.

## Method
- By eye: all 37 frames in Light, Dark and Dim, one image at a time, after the final edit (111 images). Light images come from the render before the viewing copy got a `<meta charset>` tag; Dark and Dim from the tagged copy (the shipped file has no charset tag and Chrome guessed the encoding wrong in one fresh profile: mojibake in the existing sidebar too, nothing to do with these frames). Content identical.
- Scripted (tools/contrast-measure.py on a copy holding only the new sections): 2,389 text runs per theme. Lowest text, excluding the composer's dimmed pickers (existing disabled state, opacity .6, 2.5 / 3.1 / 3.6): Light 5.35, Dark 5.19, Dim 5.61.
- Overflow, clip and overlap scan of whole frames (`tools/codemode-scan.mjs`, new): 0 frames with findings in all three themes; 3 intended ellipsis cuts (call previews, one thread title). An injected overlapping text over real content was flagged in all three runs (2 overlaps found each time).
- Sections balanced by html.parser depth tracking: 37 of 37.
- Heights are fitted to content (measured); the scan checks nothing is clipped at the bottom.

## Changed, not re-viewed
None after the final build. Not done: no phone frames (Code Mode is a desktop thread feature; the phone sheet is unchanged), no sound or motion frames.
