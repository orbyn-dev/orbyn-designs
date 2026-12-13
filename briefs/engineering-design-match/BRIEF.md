> Moved into orbyn-designs. The design source is now `artifacts/engineer-designs.html` in this repo (in your local clone of `orbyn-designs`). `section.py` and `ids.txt` sit beside this file; `section.py` already reads it from there. Always work from the repo, never from a temp folder. Re-read the file after any new version is pushed.

# Shared rules for every Orbyn Engineering design-match worker

## Crew Futures · Planned · Pass 608

The [Futures frames](../../artifacts/engineer-designs.html#crew-futures-entry) show a local simulation in a trusted project.
Open **Explore consequences** beside Team. The [review cards](../../artifacts/engineer-designs.html#crew-futures-review)
appear separately in the Team timeline. All examples use fictional records.

| Frame | Interaction contract |
| --- | --- |
| `crew-futures-entry` | Show loading and project opt-in. Hide the action in Solo, scratch, removed, archived and remote contexts. |
| `crew-futures-setup` | Choose an example and experiment. Closing the optional setting model restores the example. |
| `crew-futures-preview` | Show the saved assumptions and originating thread notice when applicable. Allow stopping during startup, retrying a failed read, replacing stale inputs and copying the brief manually if clipboard access fails. |
| `crew-futures-paradox` | Toggle the company default with the keyboard. Keep saving disabled until the owner selects a choice. |
| `crew-futures-recorded` | Keep the original comparison visible next to the outcome of the saved rule. Copying a brief sends nothing. |
| `crew-futures-history` | Reopen saved results across threads. Confirm disabling the project and deleting a record separately. |
| `crew-futures-skills` | Show the checks even when a skill is excluded or missing. Distinguish an unavailable library from skill selection. Selection alone cannot establish that a worker read the skill. |
| `crew-futures-rehearse` | Compare the typed and patch replays. Mark disagreement or an excluded candidate as Unknown. |
| `crew-futures-combine` | Require at least two behaviors and compare both original models with the combined candidate. |
| `crew-futures-conflict` | Show the conflicting requirements and return focus to the first option on revision. Record a custom rule without replay. |
| `crew-futures-stress` | Report the first missed update that reproduces the failure from fresh saved state. |
| `crew-futures-review` | Keep task completion and independent verification separate. Show warnings and decisions above the original reviewer output. |
| `crew-futures-narrow` | Keep comparison tables inside the dialog at 390 px. Allow vertical scrolling in all three themes. |

## Engineering 2 · Returning to work

The nine responsive `eng2-` sections in [Engineer Designs](../../artifacts/engineer-designs.html#eng2-pr-list)
show content panes within the existing shell. Each links to the previous frame. Use the shared theme switch for
Light, Dark and Dim. At narrow widths, keep the tracker visible, wrap status below the title and let the
Settings strip scroll to the active destination. Preserve the shell, platform restrictions and saved preferences.

| Frame | Interaction contract |
| --- | --- |
| `eng2-pr-list` | Preserve lifecycle, personal filters, scroll and row focus separately. Only show personal filters for a known viewer. A failed check and requested review may coexist. |
| `eng2-pr-detail` | Focus the first visible unviewed file without marking it. Reveal filtered files on request. Refresh marks after a change of head and withhold completion if data is incomplete. |
| `eng2-issues` | Clear search separately from metadata. Preserve tracker, tab and saved views. Restore focus to the nearest surviving row. Expand counts with the keyboard. |
| `eng2-investigation` | Offer existing work before creating a thread. Keep the draft editable. Use only the link, title and prompts for the optional brief. Only confirmation queues the message. |
| `eng2-settings` | All 21 destinations keep their IDs. Apply availability gates equally to navigation, results and links. Preserve the fallback notice. |
| `eng2-settings-search` | Show the full path. Focus and highlight the matching control without activating it. Keep failed edits for retry. Show inheritance only for stores that distinguish an override and support removing it. Exclude credentials. |
| `eng2-crew` | Link to existing request, thread, session and result views. Never infer verification from completion. Keep historical review and coordinator behavior intact. |
| `eng2-bot-motion` | Replay uses synthetic events. In the app, react once to live confirmed events only. Skip hydration, retries of the same event, reconnects and history. A new blocking or failed state wins immediately. |
| `eng2-states` | Apply the relevant recovery row to its pane. Keep actions within current permissions and suppress unavailable data. |

The face reference uses the existing six states. Small 16 and 24 px icons stay quiet. At 32, 48 and 64 px,
use staggered blinks, gaze and the existing compacting pulse. A fresh assignment focuses for 320 ms,
a request looks up for 420 ms and holds, and a confirmed success smiles and nods for 560 ms.
Only demonstrate a paired 640 ms handoff when both participants are visible and the handoff is explicit.
Suppress movement offscreen and under reduced motion. Keep the text visible in every state.

## Where things are
- App repo worktree: `<path-to-orbyn-engineering-wt>/design-shell` (branch feat/design-shell). Web UI is in web/.
- Design source (the current Engineer Designs page): engineer-designs.html in this folder.
  - Get one screen's exact HTML with `python3 section.py <screen-id>`.
  - The CSS classes the frames use are in the page's `<style>` blocks. Search engineer-designs.html for a class name to find its values.
- The screen list with ids is in ids.txt here. The old inventory (component paths and status per screen) is ../design-match/screens-final.json.
- Motion spec rows: ../design-match/motion-final.json.
- Designer answers given in chat so far: ../design-match/pr-row-answers.md.
- App tokens: web/src/styles/tokens.css. Map design variables to them: --t1..t4 text, --raise, --sel, --line, --line2, --amber-text means --color-warnText, and the motion tokens --m-fast, --m-base, --m-slow, --m-io, --m-out. Use the exact radius and text tokens. Never round a design value to a nearby token. If a design value has no token, add one in tokens.css with the design's exact value.

## Hard rules
1. **Build only what the design shows.** That covers every screen, state, control, copy string, layout, size, colour, motion and behaviour.
   - If something you need isn't in the design source, the motion rows or the designer answers, STOP on that piece. List it under "Needs the designer" in your report.
   - Don't invent anything, don't borrow from another app, and don't add finished-looking placeholders.
   - Anything else you can finish, finish.
2. **Copy is exact.** Use the strings the design shows, with the same capitalisation and punctuation.
3. **Check all three themes.** Every screen must work in Light, Dark and Dim.
   - The design defines `[data-th=dark]` and `[data-th=dim]`. The app's themes are in tokens.css.
   - Reduced motion: fades only, at --m-fast, with no loops.
4. **Data-gated rule.** An option whose data doesn't exist yet is hidden, and appears in its drawn place later.
5. **Loading.** Show nothing for 400ms, then a static skeleton with no shimmer.
6. **Focus.** Use the shared rule in web/src/ui/focusReturn.ts and usePopover.ts. Never write per-component focus code.
7. **Tests.** Write one test per behaviour (vitest and testing-library). Don't test the same contract at both unit and e2e level. Visual matching is proven with screenshots, not snapshot tests.
8. **Checks before committing.** From web/, run `npm run -s check` and `npx vitest run --testTimeout=30000`. Both must pass.
9. **Commits.** Commit on the branch with no AI attribution: no Co-Authored-By, no "generated", no model names. Don't push; the lead pushes.
10. **Stay in your files.** Another worker may be editing other files in the same worktree. Never stage files you didn't change (`git add <your paths>` only). Never use git stash, reset or checkout on other files.
11. **Disk space is tight.** Delete your own test-results/ and screenshot scratch files when done. Don't run cargo builds unless the brief says to.

## Screenshot proof
- Start the dev server on a free port, e.g. `npx vite --port 53xx --strictPort` from web/, using a port nobody else holds. Check with `lsof -nP -iTCP:<port> -sTCP:LISTEN`. Stop it when done.
- The mock API in dev serves deterministic data. Use the app's existing dev fixtures and preview routes (grep web/src for "preview" and "fixture") to reach each state.
- Capture each screen in Light, Dark and Dim at 1160x700, the design's frame size, with Playwright from web/node_modules.
  - Use `PLAYWRIGHT_BROWSERS_PATH=<path-to-orbyn-engineering>/web/node_modules/playwright-core/.local-browsers` so nothing is downloaded.
  - Save the shots under the screenshot folder the brief names.
- Compare each one side by side with the design frame. To render the frame, open engineer-designs.html in the same headless browser and screenshot the `#<id> .app` element. Its theme buttons set `data-th`.
- List every remaining mismatch you couldn't fix, and say why.

## Report
Keep it short:
- the commit SHA
- the files you changed
- test counts
- the screens matched, with their screenshot paths
- remaining mismatches
- "Needs the designer" items, each phrased as a question
