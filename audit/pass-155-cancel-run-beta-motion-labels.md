# Pass 155: Cancel run and Edit from here go Beta (Engineer page), Crew Motion spec labels

Scripts: `kit/fix_engineer_pass_155.py` (this PR, Engineer page) and `kit/fix_crew_motion_pass_155.py` (the other PR, Crew Motion page, own note `audit/pass-155-crew-motion-spec-labels.md`). Both idempotent (second run prints "already applied", bytes identical). Engineer script asserts: section ids, order and count unchanged; TOC links and the "N screens" line unchanged except the nine `(Planned)` suffixes removed; every untouched section byte-identical; bytes outside the changed sections identical (after the nine suffixes); heading of every changed frame unchanged; pill exactly as listed; every stage identical except the four redrawn ones (diff asserted to be the one replaced element each); html.parser balance 0 and div counts equal for all 19 changed sections.

App read only with `git show origin/main:<path>` on the read-only clone (origin/main 6ec23a831; HEAD never moved). Nothing built or run; tests read, not executed.

Rule used: Beta only when the web draws what the frame shows (placement, labels, spinner, error words) **and** a test covers it. Words or placement that differ: picture redrawn to the app, then Beta. Built but no test: stays Planned and says so.

## 1. Cancel run (RunBlock.tsx, app ad8cbcff7)

Web facts: `CodeRunBlock` draws `<Button small className="cm-cancel" busy={cancelling}>` at the right end of the `.cm` Run ID line, label "Cancel run" or "Cancelling"; `canCancel = (running or paused) && canSendPersonKey()`; one POST via a ref guard; failures: `run_finished` -> "This run already ended." (and reload), `person_required` -> "This action needs the person at the desktop app.", 404 -> `cancelCodeRun` returns null, silent reload, anything else -> the failure's own message; the line is `<p class="field-error cm-cancel-error" role="alert">`, plain red text, no icon, between the Run ID line and the script (`codemode.css`).

| id | old -> new | evidence | picture |
|---|---|---|---|
| codemode-cancel-run | Planned -> Beta | RunBlock.tsx canCancel; `RunBlockCancel.test.tsx` "is offered on a %s run" (running, paused), "is absent on a %s run", "is absent where the page cannot send the person key", "sends exactly one POST ... then settles to Cancelled"; `RunBlockCancel.browser.test.tsx` | stage identical (button drawn in the page's own small secondary style, said in the caption) |
| codemode-cancel-run-narrow | Planned -> Beta | same component; `.cm-cancel` flex: none on the `.cm` row. **No test measures the 640 px layout** (jsdom); said in the caption | identical |
| codemode-cancel-run-cancelling | Planned -> Beta | "shows a disabled spinner and Cancelling while the request is out, with the block otherwise unchanged": disabled, aria-busy, footer Running, one POST | identical (spinner before label, disabled, footer Running) |
| codemode-cancel-run-failed | Planned -> Beta | "says the run already ended on 409, reloads it, and offers the button again" (alert text exact, button enabled, second read) | **redrawn**: the picture had a red alert icon and a flex row; the app draws a plain `<p>` of red text. Icon removed, line is now a `<p>` with the same padding |
| codemode-cancel-run-failed-person | Planned -> Beta | "says the person is needed at the desktop app on 403, and offers the button again" (exact text) | **redrawn**, same change |
| codemode-cancel-run-cancelled | Beta (unchanged) | caption only: no longer says the sibling frames are Planned | identical |
| codemode-run-running | Beta (unchanged) | caption only: said "the web has no Cancel run button yet"; now says the web draws it on a running or paused block where the page can send the person key, this picture draws the block without it, and the button frames are Beta | identical (known gap: the picture still has no button, kept because the lead asked for the caption only) |

Other captions that said the web has no Cancel run button or that those frames are Planned: `codemode-runs-list` (pass 152 sentence "still carry Planned and are due a pill pass"), `codemode-worker-tools` ("the web has no Cancel run button yet"). Caption only, stages identical. Resolved open questions in the captions: no confirm (the app has none), the button is left out where the page has no person key (browser test), a 404 is silent.

## 2. Edit from here (MessageActions.tsx, projection.ts; app 3a9f4259b)

Web facts: pencil `IconButton "Edit from here"` on user messages with a run, `disabled={busy}`; `ConfirmDialog` title "Edit from here?", confirm label "Rewind", paragraph one and two word for word as in the frame (engine name from the thread, "The engine" if unnamed), checkbox "Also restore files to this point"; success sets the draft and refreshes the thread; `projection.ts` hides what a rewind removed (events after `through`) and draws `thread.rewound` as "Went back to before this message. {Engine} continues in its own session from there." only when `native === true`, else "Continued from before this message in a new session. {Engine} was given the earlier conversation as text, not its own history."

| id | old -> new | evidence |
|---|---|---|
| rewind-edit-menu | Beta (unchanged) | pencil and Copy message: `MessageActions.test.tsx` |
| rewind-edit-menu-running | Beta (unchanged) | `disabled={busy}` in MessageActions.tsx; **no test** covers the disabled pencil (flag, not demoted: it was Beta before and the code is plain) |
| rewind-edit-confirm | Planned -> Beta | "says what a rewind hides and who goes back": heading, both sentences, unchecked box, exact; "edits a user message..." presses Rewind and asserts the call and the draft |
| rewind-edit-confirm-narrow | Planned -> Beta | same words; no layout test (said in the caption) |
| rewind-edit-running | **Planned (kept)** | built (ConfirmDialog busy: spinner, both buttons disabled) but no web test holds a rewind in flight; `Dialog.test.tsx` covers only Escape while busy |
| rewind-edit-error | **Planned (kept)** | built (ConfirmDialog `field-error`) but no web test makes the rewind throw |
| rewind-edit-went-back | Planned -> Beta | `projection.test.ts` "says went back only for a native rewind, naming the engine" (exact line); "hides what a rewind removed and keeps what came after it" |
| rewind-edit-reran | Planned -> Beta | same test, handoff line, a `native: "true"` string, and no event field |

Captions of the confirm, running, error, went-back and reran frames no longer say that the web reads only the event's name or hides nothing. The core's two-minute caveat (core read, not run) stays in `rewind-edit-went-back`.

Found stale and fixed (caption only unless noted): `host-claude-history-edit-from-here` and `-narrow` ("the web reads the event's name only"); `host-claude-history-rewound` and `-narrow` (caption, **and the picture**: the quiet line said "Rewound to an earlier point." and now says the native wording; both frames are Beta, the line is the only stage difference). Not changed: `host-claude-history-outcomes` and `-narrow` (still true).

## 3. Crew Motion spec labels
Summary here; numbers, method and views in `audit/pass-155-crew-motion-spec-labels.md` of the Crew Motion PR.

## By eye and checks
- **Pictures that changed**: `codemode-cancel-run-failed`, `codemode-cancel-run-failed-person`, `host-claude-history-rewound`, `host-claude-history-rewound-narrow` each viewed as a **whole frame** (heading, caption and stage in one image) in Light, Dark and Dim (12 images), headless Chrome (fresh profile per theme) from a copy with `<meta charset="utf-8">`, viewport 1400x2400, theme set by the page's own switch, after the final script run. The red line reads as plain text under the Run ID line in all three; the Cancel run button is still at the right end of the line; the new note line sits under the assistant message.
- **Caption/pill only** (15 frames): stages asserted identical by the script; contrast, overflow and overlap measured in three themes; captions proofread in the rendered images above for the redrawn ones and in the script text for the rest. Not viewed one by one.
- Contrast from real rendered pixels over all 19 changed frames (868 text rects per theme): none below 4.5; smallest 5.34 (Light), 5.20 (Dark), 5.63 (Dim). `tools/frame-contrast-overlap.mjs` crashes on `color(srgb)`; a scratch copy with canvas colour conversion and viewport height 2400 was used (the tool in the repo is untouched). Skipped as in earlier passes: disabled controls (opacity .55 on purpose) and text covered by a scrim.
- Overflow, clip and overlap scan: no text outside a window; clips are the existing script-box fade, the `l3` line clamp and one ellipsis in `codemode-worker-tools`; the one overlap is "npm test" behind the narrow confirm dialog (existing, same as pass 132). Injected-overlap proof passes (probe text over real content reported, 2 overlaps).
- html.parser balance 0 (asserted in the script).

## Could not verify
App not run, tests not executed; evidence is the test source. The picture's Cancel button and notice are the page's own approximations, not pixel matches of the app. Narrow frames: no test measures layout. `rewind-edit-menu-running` has no test (left Beta). The two-minute rewind-point caveat is read from core code, not run. The pass-154 agent edits the same page: the HTML will conflict on rebase; take main's HTML and rerun the script.
