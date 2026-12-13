> Moved into orbyn-designs. The design source is now `artifacts/engineer-designs.html` in this repo (in your local clone of `orbyn-designs`). `section.py` and `ids.txt` sit beside this file; `section.py` already reads it from there. Always work from the repo, never from a temp folder. Re-read the file after any new version is pushed.

# Shared rules for every Orbyn Engineering design-match worker

## Session continuity · Engineering 2

[Start with the invoice example](../../artifacts/engineer-designs.html#eng2-activity).
These proposed frames use fictional project data. The saved plan belongs to the thread. Keep its revision
separate from live turn progress, linked sources and estimates. Show only confirmed owners and evidence.

| Frame | Interaction contract |
| --- | --- |
| [`eng2-activity`](../../artifacts/engineer-designs.html#eng2-activity) | Keep the elapsed turn separate from the span of thread calls. Selected calls open their original records. |
| [`eng2-activity-failure`](../../artifacts/engineer-designs.html#eng2-activity-failure) | Filter by recorded outcome. Keep both attempts, original order and timestamps. Never retry on open. |
| [`eng2-skill-loaded`](../../artifacts/engineer-designs.html#eng2-skill-loaded) | Show only a recorded skill load. Include its source, content digest and known library revision. |
| [`eng2-run-gate`](../../artifacts/engineer-designs.html#eng2-run-gate) | Use the exact worker attempt. Keep blocked, pending, stale, unknown and passed outcomes distinct from human approval. |
| [`eng2-project-overview`](../../artifacts/engineer-designs.html#eng2-project-overview) | Use project-scoped counts. Keep the filter on See all. In a quiet project offer Resume last session and New session. |
| [`eng2-session`](../../artifacts/engineer-designs.html#eng2-session) | One Session button opens the popover. Hide empty groups. Keep errors visible with Retry. Collapse merged work. |
| [`eng2-session-narrow`](../../artifacts/engineer-designs.html#eng2-session-narrow) | At narrow widths use one sheet. Close returns to the originating message. Paths and values wrap. |
| [`eng2-plan-attach`](../../artifacts/engineer-designs.html#eng2-plan-attach) | Use as session plan opens a proposal for review. Attach plan starts a new checklist. Saving does not start a run. |
| [`eng2-plan-active`](../../artifacts/engineer-designs.html#eng2-plan-active) | Save completion explicitly. Running tests and passing them are separate facts. Preserve the accepted plan across turns. |
| [`eng2-plan-revise`](../../artifacts/engineer-designs.html#eng2-plan-revise) | Keep stable step IDs when editing. Show validation beside the affected field and preserve the draft on failure. |
| [`eng2-plan-detach`](../../artifacts/engineer-designs.html#eng2-plan-detach) | Detach only the displayed revision. Preserve the original message, revision history and work already in progress. |
| [`eng2-plan-compare`](../../artifacts/engineer-designs.html#eng2-plan-compare) | Compare the selected revisions by stable step ID. Show added, changed and removed items in text. Stack the pair on narrow screens. |
| [`eng2-plan-conflict`](../../artifacts/engineer-designs.html#eng2-plan-conflict) | On conflict, preserve the draft. Never overwrite, silently merge or auto-submit. Read the latest revision before saving again. |
| [`eng2-crew-handoff`](../../artifacts/engineer-designs.html#eng2-crew-handoff) | Share only the selected step, constraints and evidence. Builder stays responsible until Reviewer accepts. Recheck the revision before delivery. |
| [`eng2-crew-activity`](../../artifacts/engineer-designs.html#eng2-crew-activity) | Distinguish same-role workers on a shared assignment. Show their reported outcomes and individual evidence. Mark partial sources, retry and load older activity without losing earlier rows. |
| [`eng2-run-diagram`](../../artifacts/engineer-designs.html#eng2-run-diagram) | Crew Activity → Diagram this run. Use loaded, explicit bot and task IDs only. Keep a source fallback, per-link evidence, edited labels on regeneration and a shapes-only SVG download. Verify Light, Dark and Dim. |
| [`eng2-draft-missing`](../../artifacts/engineer-designs.html#eng2-draft-missing) | Choose a replacement explicitly. Keep the original draft and files until the person sends or discards them. |
| [`eng2-draft-recovery`](../../artifacts/engineer-designs.html#eng2-draft-recovery) | After a thread is created, an interrupted response requires review. Do not repeat the write on reconnect. |
| [`eng2-welcome-retry`](../../artifacts/engineer-designs.html#eng2-welcome-retry) | Offer independent retries for failed agent and project reads. Keep working entry points available. |

Use the existing Light, Dark and Dim tokens. Check 375, 640 and 1160 px. At 640 px or less, the inspector replaces
the conversation, paired revisions stack and Session becomes a sheet. Preserve the last message and scroll offset.
Use a visible focus ring and named controls. Escape and Cancel restore focus. Never animate counts or announce each tick.
Use the existing loading delay and motion rules below. Never show a missing read as an empty plan or a failed edit as a change.
For the first local plan release, put **Session** first in Thread menu, before Details. Keep the toolbar slot free
until the project and participant data are ready. Use the shared 540 px plan dialog for this release. **Plan actions**
on a proposal offers **Use as session plan** only inside its thread. If an attached plan exists, let the person read
it first and detach explicitly before attaching a different proposal. An empty session shows **No plan attached**
and **Attach plan**. A saved plan shows the current revision and checklist, with **Read plan**, **Compare revisions**
from the second revision, **Detach plan** and **Revise plan**. The first attachment sets a title, Markdown,
constraints and editable checklist. Above the form show “Future Solo turns in this thread use the saved plan as context.
Saving starts no work.” A failed load offers Retry.
The latest revision must match when saving or detaching. Show the conflict before changing the current owner or sending a handoff.

## Right panel and conversation · panel-workflow v1

[Compare the narrow, default and expanded strips](../../artifacts/engineer-designs.html#panel-workflow-320)
in Light, Dark and Dim. Each frame links to the previous state. The paired strips show the same eight tabs.
The “Before” and “After” captions are comparison labels only. This revision supersedes the names-only overflow
menu and two-action Changes menu. Preserve all availability rules, file permissions and platform shortcuts.

| Frame suffix after `panel-workflow-` | Interaction contract |
| --- | --- |
| `320`, `380`, `520`, `720` | Use the available strip width after platform controls. Keep the active tab visible, with a 2 px primary underline. Preserve 90 px minimum tabs, 2 px gaps and the 26 px add button. Reserve 44 px for More tabs when needed. Give each panel tab 7 px start and 4 px end padding, a 2 px gap before the 16 px close target and a 6 px icon-to-label gap. Below 94 px of tab content width, hide the leading icon to preserve the name. Drag, keyboard reorder, resize, maximize and restore retain order, focus and the reading position. The phone sheet keeps its own close button. |
| `more` | The chevron count reports hidden tabs. A 6 px warning dot flags a hidden unsaved file or waiting device request. Expose both count and attention to assistive technology. Show Unsaved or Waiting in the corresponding row, include the actual request count in its accessible name, and promote the selected item. |
| `add` | A check marks the current tool. Open marks other tools in the strip or overflow. Keep shortcuts in a separate column. Activating an open tool selects it. Retain device, library, gate and Crew availability rules. |
| `changes`, `changes-wide`, `file-menu`, `editor` | Keep a visible basename and quieter directory, tabular signed line counts and a leading selection rule. Preserve rename, binary and conflict labels. At 640 px the file list can sit beside the patch. Keep the file header fixed at the top of a scrolling patch with an opaque panel background. Open in tab uses the same repository as the chosen file. Omit it for deleted files. For matching basenames, put the shortest unique parent suffix first in the tab and More tabs, as in “ui · index.ts” and “api · index.ts”. Expand a shared parent to “client/ui” and “server/ui” as needed. Keep the basename in the file header and expose the complete label to assistive technology. Keep path tooltips, Unsaved and Save. Closing a dirty tab or a group keeps the existing save guard. |
| `terminal`, `browser` | The selected session has the same underline as the panel tab. Keep running, finished, failed and waiting indicators distinct. Group history actions near the address. Below 380 px allow page actions to wrap. Switching panels preserves the session and current preview. |
| `review`, `activity` | Distinguish open comments and failed calls with 2 px primary and danger rules respectively, 8 px start padding and status text. Keep draft actions, existing send confirmation and latest-first activity. |
| `memory`, `details` | Separate the memory title from its lesson and adjacent detail rows with thin rules. Long values remain available at 320 px. Respect hidden rows and project access. |
| `states` | Loading, empty, offline, unavailable service and failed reads are separate examples. Keep the existing delayed static skeleton and offer Try again only for a retryable read. |
| `cite`, `draft` | A selection must belong to the cited reply. A complete excerpt says “Cited in your message”. A shortened one says “Cited the first 4,000 characters”. On a device without hover, keep message actions visible with 36 px targets. A successful send consumes only its own attachments. |
| `reading` | Keep the viewport stable while reading history. Jump to latest follows new output again. Its opaque raised pill stays centered 12 px above the bottom, with 12 px horizontal padding and 32 px minimum height. Pressing does not shift the button. |
| `tool` | Keep the 12-line cap and fade. When expanded, Open full log shows the total line count. When collapsed it shows the number of hidden lines. Allow keyboard scrolling for unwrapped wide output. |

### Motion and focus

Fade the active underline with `--m-fast` (150 ms at normal speed) and `--m-out`. Keep the existing panel
entry, expansion and completion timing. Track pointer resizing directly. Fade Jump to latest in once on mount
over 120 ms ease-out, without restarting on streamed text. Disable these new animations with reduced motion.
Keep keyboard focus distinct from selection. Escape closes the menu and returns focus to its trigger.

## Engineering 2 · Returning to work

The nine queue, preferences and Crew sections in [Engineer Designs](../../artifacts/engineer-designs.html#eng2-pr-list)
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
