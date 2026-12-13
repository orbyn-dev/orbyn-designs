> Moved into orbyn-designs. The design source is now `artifacts/engineer-designs.html` in this repo (in your local clone of `orbyn-designs`). `section.py` and `ids.txt` sit beside this file; `section.py` already reads it from there. Always work from the repo, never from a temp folder. Re-read the file after any new version is pushed.

# Shared rules for every Orbyn Engineering design-match worker

## Azure DevOps and Forgejo

[Source control frames](../../artifacts/engineer-designs.html#scm-publish-azure-narrow) · [Engineering #3308](https://github.com/orbyn-dev/orbyn-engineering/issues/3308). Each pair shows the affected part of the window at 320 and 1440 px. Keep existing navigation, typography and theme tokens. Use the shared dialog, fields, host table and PR actions. The frames use fictional accounts.

| Frames | Behavior |
|---|---|
| `scm-publish-azure-narrow`, `scm-publish-azure-wide` | In the Git actions Publish repository dialog, put Host first. List GitHub (default), GitLab, Azure DevOps and Forgejo. GitHub and GitLab keep Repository name and Private. For Azure DevOps, require Organization URL, an existing Project and Repository name. Replace Private with “Visibility follows the Azure DevOps project.” Below this, “Allow publishing to a public project” starts unchecked. Reset it after changing the host, organization or project. An unchecked box permits only private projects. A checked box does not change project visibility. |
| `scm-publish-forgejo-narrow`, `scm-publish-forgejo-wide` | Require the HTTPS Host URL. When the account matches, show “Publish as {owner}” below the URL. Use the active account on that host. Keep Private checked initially. Changing the host immediately clears the old identity. |
| `scm-linked-providers-narrow`, `scm-linked-providers-wide` | Use Publish repository… on a trusted linked folder without a remote. Choose a supported provider before continuing. |
| `scm-linked-azure-narrow`, `scm-linked-azure-wide` | Verify the selected destination before publishing. Check the folder and branch, then publish only this repository. |
| `scm-linked-forgejo-narrow`, `scm-linked-forgejo-wide` | Verify the selected destination before publishing. Check the folder and branch, then publish only this repository. |
| `scm-linked-done-narrow`, `scm-linked-done-wide` | Show the branch and provider after a confirmed publish. The link opens the published repository on that provider. |
| `scm-hosts-narrow`, `scm-hosts-wide` | Keep Hosts in Settings → Source control. Show the current identity and instance, or a specific setup step, below the provider name. Retain the More menu and existing Off behavior. Long account names, commands and hostnames wrap. |
| `scm-access-azure-narrow`, `scm-access-azure-wide` | A repository read succeeds without a verified viewer. Do not infer a viewer from a device login. |
| `scm-access-custom-narrow`, `scm-access-custom-wide` | Detection has no matching Forgejo login. A person can associate this origin with Forgejo on this machine. |
| `scm-access-forgejo-narrow`, `scm-access-forgejo-wide` | A saved association can be removed even if a later sign-in fails. Automatic detection may still recognize the active login. |
| `scm-work-items-narrow`, `scm-work-items-wide` | After Linked threads on Azure pull requests, expand “Azure Boards” to read native links. Show the count, linked titles and each item’s own state. Link by “Work item ID” or Unlink one row. Never change its state. |
| `scm-work-recovery-narrow`, `scm-work-recovery-wide` | If a change cannot be confirmed, keep the typed ID for recovery. “Refresh work items” reads the list without resending the change. Keep edits unavailable until a fresh result confirms the current review scope. |
| `scm-pr-evidence-narrow`, `scm-pr-evidence-wide` | Keep a failed read in its own section. Show “Checks unavailable” when checks cannot load. Offer Retry for a recoverable failure and Open in Azure DevOps for the verified PR. Never turn unknown checks into a passing or empty result. |
| `scm-pr-discussion-narrow`, `scm-pr-discussion-wide` | Preserve the comment and author. When the API cannot reply or resolve, replace those controls with “Open the discussion in Forgejo to reply or resolve this thread.” Open in Forgejo links to the verified discussion or its PR. Omit any host link without a trusted destination. |

**Azure Boards.** Start collapsed. Read on expansion and refresh. Show “No linked work items.” only after a successful empty read. Distinguish unavailable links and permission errors from an empty list. Show “Refresh pull request” if the commit changed. Keep verified links readable when editing is unavailable. Use the existing side column and stack it below the summary in a narrow view. Titles wrap before the Unlink action. The work item ID accepts a positive number from this project. Only a confirmed response updates the list. Keep other providers unchanged.

**Publish linked folders.** In Settings → Projects → Repositories, choose “Publish repository…” from a folder’s Actions menu. For a linked folder, follow the three steps above in place of the GitHub-only examples in `t3gap-repos-publish-provider`, `t3gap-repos-publish` and `t3gap-repos-publish-done`. Start with no provider selected. On step 2, use the same account checks, fields and visibility rules as the Git actions dialog. Back returns to the provider list and clears host fields and public consent. Keep the selected folder and branch visible before the write. Errors stay in the dialog. Require an explicit retry. The summary names the selected host and opens the verified destination. Azure uses “Open on Azure DevOps”. If the address cannot be confirmed, omit the link. No provider fallback.

**Repository access.** Below Hosts, use the scoped project or ask the person to select one in Settings. For a single repository, show its name in place of the selector. Show “Check access” before any probe. Keep the local repository list separate from the remote check. Selecting another repository, refreshing account information or going offline clears the previous result. While checking, announce “Checking access…” and prevent repeated requests. Show the repository address, host, verified account when available and a read result or the provider’s repair step. A successful read says nothing about write access. Never show the CLI’s global Azure identity in place of a repository viewer.

**Custom hosts.** Offer “Use Forgejo” or “Use automatic detection” only for an eligible origin. Name the machine-local scope and the current choice next to the control. Show “Saving…” until the change returns. After a conflict discard stale details, explain the origin changed and offer “Check access” again. Keep focus on the action after success. Allow long addresses, errors and controls to wrap on narrow screens.

**Publish.** Preserve the edited repository name when changing Host. Only send fields belonging to that host. Require a verified destination before enabling Publish. With an unavailable account, explain the missing step and direct the person to Settings → Source control. While publishing, prevent duplicate submissions. On failure, keep values and announce the error beside the affected fields. A partial publish identifies the repository that already exists. On success, close the dialog and announce “Published”. Return focus to the opener on dismissal. At short heights scroll the body and keep Cancel and Publish reachable.

**Hosts.** With the Azure CLI installed but its extension missing, show “Setup required” and “Install the Azure DevOps extension with az extension add --name azure-devops.” For a missing Azure login, offer `az login` or the organization’s `az devops login`. For Forgejo, distinguish an existing tea login from a gt login. Explain “Install gt 2 or later for code review.” when only tea is available. Direct a signed-out person to `gt auth login` for their instance. Rescan refreshes CLI availability and accounts. A working login alone cannot confirm access to a project.

**Layout.** Keep the dialog at most 440 px wide with 16 px of room at each window edge. At 320 px, place the host status and menu below its identity and wrap PR actions below the message. Keyboard focus follows reading order. On retry, retain the open PR, current tab, draft and scroll position. Respect reduced motion.

## Crew goals

[Compare the goal frames](../../artifacts/engineer-designs.html#crew-goal-stages-narrow) in Light, Dark and Dim. Each pair shows the same control at 320 and 1440 px. The activity frames extend vertically to show the evidence below the fold. Run times are illustrative.

| Frames | What to match |
| --- | --- |
| `crew-goal-setup-narrow`, `crew-goal-setup-wide` | Place the readiness row under Team roles, above the scrolling table. Use 12 px vertical and 16 px horizontal padding, an 8 px gap, 13 px primary copy and a muted 12 px detail. Keep Add missing roles visible below the copy at narrow widths. |
| `crew-goal-start-narrow`, `crew-goal-start-wide` | Team chat offers `/crew-goal` in the slash picker. Use the existing dialog with a 440 px maximum width and 16 px viewport margins. Focus Objective. Keep changes local by default. Preserve entries after a refusal. Cancel or Escape returns to the composer without starting work. |
| `crew-goal-stages-narrow`, `crew-goal-stages-wide` | See parallel runs opens the matching thread in Crew → Activity. Put the goal above the Reviewer ledger. Keep the objective, acceptance checks and delivery visible beside the controls. Stack controls when the title and actions cannot share a line. Use a single full-width decision below task and status when the container is at most 36 rem. Use text for every status. |
| `crew-goal-timeline-narrow`, `crew-goal-timeline-wide` | Preserve the selected task when switching views. Map all attempts to a single time axis. Show the queue with a dashed outline and each execution as its own solid bar. Leave missing intervals unknown. Retain the prerequisite names for waiting steps. Selecting a task focuses its evidence, including superseded attempts. Up and Down move between tasks. Escape in the evidence returns focus to the selected row. |

**Team setup.** Count enabled roles in the draft. Both modes need only one isolated Builder, one Codex QA and one Codex Reviewer for this setup. List just the missing roles, for example “Add Codex QA for Crew goals.” Add missing roles appends those rows once. Keep existing bots, disabled rows, limits and providers unchanged. Wait for fresh project settings before allowing edits. A failed read offers Retry. Disable additions during scanning. If Codex is unavailable, explain “Connect Codex to add QA and Reviewer.” Never silently substitute a provider. Focus the first new row and announce the additions, for example “Added QA. Review the roles, then save team setup.” Remove the action once complete. Show missing checks separately. Save failure preserves the draft. Cancel discards it.

**Work mode.** In Parallel, say “The lead adds temporary Builders as needed, up to 4 bots total.” Use the project’s actual limit. A limit of one replaces this hint with “Set Max parallel bots to at least 2 to run Builders together.” In Isolated, say “Only configured bots run. Choose Parallel in Workspace rules for temporary Builders.” Keep the existing Work mode control and the Max parallel bots stepper. Changing either updates the hint in the draft. The limit covers all active roles. Temporary Builders never appear as new saved roles. The example shows only the first two rows of Workspace rules. Keep the existing checks below them.

**Activity.** Between Acceptance and the view selector, show the count of distinct bots with a current running attempt and the count of queued tasks. Use “2 bots working in parallel · 1 task queued” only when those bots have actually started and neither has ended. A retry counts once. Exclude outdated attempts, omit zero counts and hide the summary when stale. The example has one running repair and one queued task. Earlier overlap remains in Timeline.

Pause holds new assignments while admitted work may finish. Stop opens a confirmation naming the goal. Steer in chat returns to the same thread. Keep control failures visible and allow recovery without losing the current selection.

## Team setup in chat

[Compare Team setup](../../artifacts/engineer-designs.html#layout-team-narrow) in Light, Dark and Dim.
The `layout-team-narrow` frame shows a 320 px window. The `layout-team-wide` frame shows the 736 px composer and its gutters in a 1440 px window. The two `-before` companions document the original layout.

Keep the explanation and both actions above the unsent draft. Use a wrapping row with 10 px between groups, 10 px vertical and 12 px horizontal padding. Give the explanation a flexible 24 em basis at the small text size. Use the meta size for its detail, with 2 px between lines of copy. Allow long provider names to break within the column. Set up team and Run Solo once stay in order, 6 px apart, wrapping together below the explanation when needed. If they cannot fit together, let the buttons wrap too. Use existing small controls, 36 px tall on phones and 28 px on desktop. Keep 8 px between banner and draft. Preserve the selected mode, keyboard order and draft.

## Workspace layout · terminal, sidebar and conversation

[Compare the workspace frames](../../artifacts/engineer-designs.html#layout-terminal-narrow) in Light, Dark and Dim.
Each pair uses the same invoice export thread. The width in each heading belongs to the affected pane.
The eight `-before` frames illustrate the previous layout for comparison only. Intentional clipping in those
examples is not a target. Review the focused control, selected thread and visible reply at both widths.

| Frame pair | Layout and keyboard behavior |
| --- | --- |
| `layout-terminal-narrow`, `layout-terminal-wide` | Give the terminal drawer one scrollable tab track. Keep the adjacent controls in view. At up to 440 px of toolbar content width, show 40 px inactive tabs and give the selected tab up to 150 px. Wider tabs use a 128 px basis and 112 px minimum when possible. Anchor the 7 px waiting dot to the terminal icon at every width, 2 px above and 3 px past its right edge. A waiting dot outside the track shows an 8 × 6 px amber arrow in the top padding at the corresponding edge. Clear it when the dot returns. Keyboard focus shows the full name and waiting state below the track. Escape dismisses the tooltip without moving focus. Bring selection and keyboard focus into view without scrolling the thread. |
| `layout-sidebar-narrow`, `layout-sidebar-wide` | Align Projects and Working with 8 px inline padding. At 18 em or less of heading content width, give All and Active equal widths on the next line. Files, Filter and Add stay with Projects. For a marked thread at up to 240 px of row content width, place Woke, Unpin and the trailing buttons below the title. At 150 px or less, omit the decorative clock when both Woke and Unpin appear. Snooze and Settle occupy the 42 px minimum status slot on hover or focus. Leave enough room for both marks to respond independently. Hide the Quick jump shortcut at 15 em and its icon at 11 em, retaining the keyboard hint in the tooltip. Below the thread list, shorten multiple update sources to their total at 20 em. Hide the Engines label at 245 px and the provider icons at 15 em. Preserve Settings, the status dot, engine count and full accessible names. |
| `layout-queue-narrow`, `layout-queue-wide` | Put Find below the header with 4 px vertical and 16 px side margins. The 180 px input shrinks before its counter and buttons. Keep the active match visible. Escape returns focus. Show one queue label, followed by 28 px minimum desktop rows. Reserve the smaller of 10 ch or 88 px for the prompt. Let the four actions wrap together below it when needed. At 520 px or less show up to two lines at 1.3 line height. Long queues scroll independently at `max(112px, 25dvh)`. While the queue is present, cap the draft and its highlight mirror at `clamp(64px, 50dvh - 280px, 30dvh)`. Preserve held and bot-result states, drafts, attachments and the distinction between steering the current turn and sending now. |
| `layout-reading-narrow`, `layout-reading-wide` | Reserve the same slot for streaming and final actions. Share 12 px with the existing 16 px gap between turns. Keep 4 px above and below the 24 px action row, or 36 px controls on non-hover devices. The centered Jump to latest pill occupies its own row with 4 px vertical margins only while reading history. Keep the same visible reply when the composer grows or a side panel opens. Follow output again on activation. |

The desktop frames show keyboard focus on Export tests, Unpin, Find and Cite respectively. Check the same
flows with touch, larger text and reduced motion. Keep shell dimensions, tool availability and status wording
unchanged. The terminal drawer is separate from the right panel tab strip.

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
| `reading` | Keep the viewport stable while reading history. Jump to latest follows new output again. The workspace reading frames above supersede the floating position. Keep the opaque raised pill centered with 12 px horizontal padding and 32 px minimum height. Pressing does not shift the button. |
| `tool` | Keep the 12-line cap and fade. When expanded, Open full log shows the total line count. When collapsed it shows the number of hidden lines. Allow keyboard scrolling for unwrapped wide output. |

### Motion and focus

Fade the active underline with `--m-fast` (150 ms at normal speed) and `--m-out`. Keep the existing panel
entry, expansion and completion timing. Track pointer resizing directly. Fade Jump to latest in once on mount
over 120 ms ease-out, without restarting on streamed text. Disable these new animations with reduced motion.
Keep keyboard focus distinct from selection. Escape closes the menu and returns focus to its trigger.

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

## Crew Futures · Planned · Pass 610

The [Futures frames](../../artifacts/engineer-designs.html#crew-futures-entry) show a local simulation in a trusted project.
Open **Explore consequences** beside Team to read project history and set up an experiment.
Opening the dialog starts no replay and saves no records. The [review cards](../../artifacts/engineer-designs.html#crew-futures-review)
appear separately in the Team timeline. All examples use fictional records.

| Frame | Interaction contract |
| --- | --- |
| `crew-futures-entry` | Show the inline Team timeline callout (“An earlier decision may be affected”) with one matched saved rule, its source, stale/missing evidence (“The restart check passed on the previous revision. The new format has not been checked.”) and actions (“Compare approaches”, “View original decision”, “Revise rule”). Show setup and local history as soon as loading finishes. Hide the action in Solo, scratch, removed, archived and remote contexts. |
| `crew-futures-setup` | Choose an example and experiment. Closing the optional setting model restores the example. |
| `crew-futures-preview` | Show the saved assumptions and originating thread notice when applicable. Allow stopping during startup, retrying a failed read, replacing stale inputs and copying the brief manually if clipboard access fails. |
| `crew-futures-paradox` | Toggle the company default with the keyboard. Keep saving disabled until the owner selects a choice. |
| `crew-futures-recorded` | Distinguish a binding **Project rule** (applies to later Team work) from an **Example** (stays informational only) when saving, and show the supersession chain indicator (“Supersedes v1”). Keep the original comparison visible next to the outcome of the saved rule. Copying a brief sends nothing. |
| `crew-futures-history` | Show version history and supersession badges, side-by-side conflicting project rules without silently choosing one, and missing/stale `Unknown` evidence alongside permanent deletion confirmation. Reopen saved results across threads and keep the device notice visible. |
| `crew-futures-skills` | Show observed skill read-proof states (`Verified read`, `Unobserved`, `Unavailable`) and linked verification check status (`Verified`, `Unknown`). Show checks even when a skill is excluded or missing, and distinguish an unavailable library from skill selection. |
| `crew-futures-rehearse` | Compare the typed and patch replays. Mark disagreement or an excluded candidate as Unknown. |
| `crew-futures-combine` | Require at least two behaviors and compare both original models with the combined candidate. |
| `crew-futures-conflict` | Show the conflicting requirements and return focus to the first option on revision. Record a custom rule without replay. |
| `crew-futures-stress` | Report the first missed update that reproduces the failure from fresh saved state. |
| `crew-futures-review` | Keep task completion and independent verification separate. Show warnings and decisions above the original reviewer output. |
| `crew-futures-narrow` | Include the stacked inline affected-decision callout, `Project rule` vs `Example` state, and `Supersedes v1` indicator at 390 px with zero horizontal overflow. Keep comparison tables inside the dialog and allow vertical scrolling in all three themes. |

### Checking Futures frame IDs

Regenerate these frames with `python3 kit/fix_pass_610_crew_futures.py` from the Designs root.
Run `npm test` to check all 13 IDs in the gallery, its navigation, this table and `ids.txt`.
The same check verifies direct setup, the local history notice and deletion confirmation.
To check the app inventory too, pass its path explicitly. The test accepts any row order and reports missing,
unexpected or duplicate IDs. Only the first table column counts, so a link in the prose cannot replace a row.

```sh
ORBYN_FUTURES_INVENTORY="/path/to/orbyn-engineering/docs/design-inventory.md" npm test
```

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
