# Pass 37: Code Mode texts follow the contract (follow-up to pass 34)

Eng 4's answers (docs/code-mode.md, "Error texts") replace the placeholders in the Code Mode frames. Built by `kit/add_engineer_codemode_frames.py`, which now has an update mode: on a page that already has the frames it rebuilds each `codemode-` section from the kit, adds missing ones after the section before them, and changes nothing else. Second run prints "nothing to do" and the file is byte-identical. Screens 1005 to 1008 (rebuilt on main after #364).

## What changed
- Error texts shown as is: limit "The script used more than its CPU time." (the other five are listed in the frame text), denied "The person said no." (the gate's own reason), lost "This run was lost when Orbyn restarted. Call orbyn_code_run again with the same code and run_id to replay it."
- New `codemode-paused-lost-changed` and `codemode-paused-lost-inflight`: the two failed-replay messages, verbatim. `codemode-paused-lost` now lists the 4 recorded calls only and shows the first message.
- New `codemode-runs-list`: one row per run (id, status, start and end, call count, first 120 characters of the script, no calls), drawn as a panel tab. Placement is not settled; the frame says so.
- No Stop: the composer no longer draws Stop in Code Mode frames, and `codemode-run-running` says a run has no cancel in v1. Five frames show Send instead (run-running, approval-answered, paused-resumed, worker-tools, worker-search; the composer is the only change in the last two).
- `codemode-approval` text: args come from the ask's detail; `via` is run id, call number and script hash, display only, no line highlight.
- `codemode-paused-expired`: the error message is the gate's timeout reason. The real text is not known, so "The approval timed out." is a placeholder and the frame says so.
- Simple-task: unchanged, matches the doc (no bypass, plain tool row).

## Frame ids
Changed, visual: codemode-approval-answered, codemode-run-running, codemode-run-error-limit, codemode-run-error-denied, codemode-paused-resumed, codemode-paused-expired, codemode-paused-lost, codemode-worker-tools, codemode-worker-search.
Changed, text only (nothing in the window): codemode-approval.
New: codemode-runs-list, codemode-paused-lost-changed, codemode-paused-lost-inflight. No narrow variant for the run list: a panel does not exist in a narrow window.

## Method
- By eye: 12 frames (9 changed visual + 3 new) in Light, Dark and Dim, one image at a time, after the final edit: 36 images. Fixed on the way: status chip stacked its icon over its word (class name clash with an existing `.rs`, now `.cm-st`); script lines broke mid-word and were cut at 2 lines (now 3 lines, break only where needed); curly apostrophe in two error texts made straight, as in the doc.
- Scripted: overflow, clip and overlap scan of whole frames for the 12 plus `codemode-approval`, 3 themes: 0 findings except the sidebar thread name ellipsis in the two worker frames, which is the existing sidebar truncation (same on main). Injected overlap flagged in all 3 themes.
- Contrast (tools/contrast-measure.py on a copy holding only the 40 codemode sections): 2,697 text runs per theme; lowest, excluding the composer's dimmed pickers (existing disabled state): Light 5.35, Dark 5.19, Dim 5.61. The lowest text on the new and changed frames is the same row.
- Outside the 40 sections the page differs only by one new CSS block (`Code Mode run list`), 3 TOC links and the screen count.

## Changed, not re-viewed
- `codemode-approval`: text only; its window did not change (the window pixels are the same as pass 34).

## Open
- The gate's timeout reason text (denied after an expired approval).
- Where the run list opens (drawn as a panel tab).
