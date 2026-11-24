# Pass 161: three Edit from here states go Beta (Engineer page)

Script: `kit/fix_engineer_pass_161.py`. Idempotent (second run prints "already applied", bytes identical); `--out PATH` leaves the artifact alone. Asserts: section ids, order and count unchanged (1633); TOC and the "N screens" line unchanged except the two `(Planned)` suffixes removed; every untouched section byte-identical; bytes outside changed sections identical; headings unchanged; pills as listed (Planned 351 -> 349, Beta 493 -> 495); stages identical except the one picture edit below; html.parser balance 0 and div counts equal; no `f7bb43533`, `6ec23a831`, `RESUME_AT_TTL` or "2 minutes" in the new captions.

App read only with `git show origin/main:<path>` (origin/main b5f60561c, PR #1435 merge; HEAD never moved). Nothing built; tests read, not run.

## Frames

| id | old -> new | named test (web/src/features/thread/MessageActions.test.tsx) | picture |
|---|---|---|---|
| rewind-edit-running | Planned -> Beta, TOC suffix removed | "holds the dialog while a rewind is in flight": Rewind disabled + aria-busy, Cancel disabled, Escape and the cancel event leave the dialog, no draft or refresh until the request answers, then dialog gone, draft set, one refresh | unchanged |
| rewind-edit-error | Planned -> Beta, TOC suffix removed | "keeps the dialog open with the service's sentence when a rewind fails" (409 shared_directory, box ticked) and "shows the service's sentence when the thread already has an active run" (409 thread_busy) | unchanged; sentence is word for word the test's and error.rs SharedDirectory |
| rewind-edit-menu-running | already Beta with no TOC suffix and no test named; caption now names the test | "turns Edit from here off while a turn runs, and keeps Copy": disabled, name and title "Edit from here", no aria-description or aria-describedby, Copy enabled, click opens no dialog | disabled pencil opacity .45 -> .55 (base.css `.icon-btn:disabled`) |
| rewind-edit-confirm | caption only, Beta unchanged | -- | unchanged; "files go back first" corrected to after the engine step, before the store write |

## Differences found against the brief and the old captions

- **Rewind point has no 2-minute life.** `RESUME_AT_TTL` is gone from origin/main (removed in app 277cdf80d). `pool.rs` `note_resume_at`/`take_resume_at` say it waits with no expiry, and `tests/pool.rs` says "no clock or TTL exists". Captions say that; the old "no error for a rewind point that expired" now says why.
- **Core sentences changed before this pass.** The rewind route sends `409 thread_busy` "This thread has an active run. Rewind it once the run finishes." (checkpoints.rs `rewind_busy`), `403 folder_untrusted` "Trust this folder before rewinding its thread.", 404 "This run was not found in this thread." / "This thread was not found." / "The checkpoint for this run was not found.", and files failures "Your files were not changed. The thread was not rewound." / "Your files may have changed. The thread was not rewound.". The old error caption quoted older sentences. Only the two 404s are asserted by a core test (`crates/orbynd/tests/checkpoints.rs`); the web tests pin that the web shows whatever sentence the service sends. The thread_busy web test uses its own sentence, which the rewind route does not send; the caption says so.
- **Order.** Old caption said files restore before the session is touched (open question). Now: engine step, files, one store write; a failed restore forgets the native point and leaves the thread unrewound (core test `a_failed_file_restore_leaves_the_thread_unrewound_and_its_point_forgotten`).
- **Pencil also disabled while the thread is not loaded** (`busy = thread ? active_run !== null : true`); caption says it.
- **Tooltip.** The pencil's title is its own name (IconButton `title={label}`), not a reason. The picture draws a tip with that name; whether a browser shows a title on a disabled button is the browser's and not tested.

## By eye

Fresh headless Chrome per theme (Light, Dark, Dim), copy with `<meta charset="utf-8">`, each of the three frames viewed whole (9 screenshots). `tools/frame-contrast-overlap.mjs`: no text below 4.5 (min 5.34 Light, 6.03 Dark, 6.50 Dim), no overlap, clip or outside-stage; injected-overlap proof fires. That tool skips text under the dialog scrim and dimmed disabled text, so the dialog text of the error frame was measured from the screenshot pixels: alert line 5.96 / 5.69 / 6.18, paragraph 5.74 / 6.86 / 7.79 (Light / Dark / Dim), a lower bound from the most extreme antialiased pixel. Disabled and busy controls are dimmed on purpose and exempt.
