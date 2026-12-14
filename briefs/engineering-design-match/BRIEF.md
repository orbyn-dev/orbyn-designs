> Moved into orbyn-designs. The design source is now `artifacts/engineer-designs.html` in this repo (in your local clone of `orbyn-designs`). `section.py` and `ids.txt` sit beside this file; `section.py` already reads it from there. Always work from the repo, never from a temp folder. Re-read the file after any new version is pushed.

# Shared rules for every Orbyn Engineering design-match worker

## IDE mode & ADE switch

[IDE mode frames](../../artifacts/engineer-designs.html#ide-mode-switch-wide) · [Engineering #3335](https://github.com/orbyn-dev/orbyn-engineering/issues/3335). Keep the unified Orbyn top bar, shared Geist UI and JetBrains Mono typography, and Light, Dark and Dim theme tokens across ADE and IDE modes. The frames use fictional `billing` repository data. Keyboard shortcuts (`⌘⇧E`, `⌘L`, `⌘K`) are keyboard-only (or tooltips only) and are not rendered inside buttons or headers—keep buttons clean with plain labels or icons only.

| Frame | Interaction contract |
| --- | --- |
| [`ide-mode-switch-wide`](../../artifacts/engineer-designs.html#ide-mode-switch-wide) | Show the unified top bar (clean `ADE \| IDE` segmented toggle, `billing · main` project/worktree pill, Quick Jump button, active Crew/agent status, and sidebar toggle icon) with IDE mode active: Orbyn-themed RSCode workbench (activity bar, explorer, `src/rounding.rs` editor tab, bottom terminal) beside the docked Orbyn right sidebar with live thread and composer. |
| [`ide-mode-switch-narrow`](../../artifacts/engineer-designs.html#ide-mode-switch-narrow) | At 320 px keep the unified `ADE \| IDE` top bar and show the compact docked thread drawer with an attached IDE selection context chip (`src/rounding.rs:42-58`), active streaming reply, composer, and an **Expand to ADE** action. |
| [`ide-mode-docked-thread-wide`](../../artifacts/engineer-designs.html#ide-mode-docked-thread-wide) | Highlight the active editor selection (`src/rounding.rs:42-58`) and sync it to the docked Orbyn right sidebar (toggled via keyboard-only `⌘L`) with thread switcher, live selection chip, **Fix with Orbyn** diagnostic action, and clickable file links that open directly in IDE. |
| [`ide-mode-unavailable-narrow`](../../artifacts/engineer-designs.html#ide-mode-unavailable-narrow) | In a browser-only session or non-IDE desktop build, show “IDE mode needs the Orbyn desktop IDE shell. Your ADE workspace stays ready here.” with a clean **Return to ADE** action, no broken controls, and zero horizontal overflow. |
| [`ide-integrated-workspace-wide`](../../artifacts/engineer-designs.html#ide-integrated-workspace-wide) | [Engineering #3350](https://github.com/orbyn-dev/orbyn-engineering/issues/3350). Built-in Orbyn IDE workspace with no external installs: unified top bar with clean `ADE \| IDE` toggle (`IDE` active, zero inline shortcut badges), `billing · main` pill, and clean icon toggles for Explorer, Terminal, and right Thread drawer; left Orbyn `Explorer` file tree (`src/rounding.rs`, `src/invoice.rs`, `Cargo.toml`) with git status letters; center multi-tab editor (`src/rounding.rs`, `src/invoice.rs`) in Geist UI + JetBrains Mono with collapsible bottom `Terminal` (`cargo test`); right docked live Orbyn `ThreadView` sharing the same live session as ADE with zero reload. |
| [`ide-integrated-workspace-narrow`](../../artifacts/engineer-designs.html#ide-integrated-workspace-narrow) | [Engineering #3350](https://github.com/orbyn-dev/orbyn-engineering/issues/3350). At 320 px keep the clean `ADE \| IDE` top chrome and switch cleanly between `Explorer`, `Editor`, `Terminal`, and `Thread` tabs with zero horizontal overflow. |

## Watch this step · Pass 613

These Planned frames follow a fictional Billing pull request through the linked pull list, Crew Inbox and Activity. Ordinary **Watch** can wake the thread with a prompt. **Watch this step** only records check results. Turn off the first before enabling the second, and stop observation before turning on ordinary Watch. Read-only observation never posts a message, calls an agent, edits code or merges. Opening a fix uses the existing [Start a crew dialog](../../artifacts/engineer-designs.html#crew-step-watch-handoff) and requires a fresh check of the commit and plan before dispatch.

| Frame | Interaction contract |
| --- | --- |
| [`crew-step-watch-setup`](../../artifacts/engineer-designs.html#crew-step-watch-setup) | Expand Watch this step under a linked pull request. Select an open step in the accepted plan. Cancel preserves the existing Watch switch. |
| [`crew-step-watch-checks-only`](../../artifacts/engineer-designs.html#crew-step-watch-checks-only) | Default to Checks only. Keep this option available without an attached plan. Starting a watch never sends a prompt. |
| [`crew-step-watch-conflict`](../../artifacts/engineer-designs.html#crew-step-watch-conflict) | Keep prompt-based Watch explicit. Never change it when opening or cancelling a read-only watch. |
| [`crew-step-watch-error`](../../artifacts/engineer-designs.html#crew-step-watch-error) | Keep the selection on a failed save. Reload plan reads the latest revision without starting a watch. |
| [`crew-step-watch-waiting`](../../artifacts/engineer-designs.html#crew-step-watch-waiting) | Show the watching device. Do not invent a check time, head or successful result before the first read. |
| [`crew-step-watch-pending`](../../artifacts/engineer-designs.html#crew-step-watch-pending) | Keep pending separate from failure and recovery. Never resolve a previous failure from an incomplete read. |
| [`crew-step-watch-paused`](../../artifacts/engineer-designs.html#crew-step-watch-paused) | Keep the watching device visible while polling is off. Never imply that closing the window has the same effect as quitting. |
| [`crew-step-watch-failed`](../../artifacts/engineer-designs.html#crew-step-watch-failed) | Group checks for this revision in one card. Include only verified evidence. Review opens the existing handoff preview and starts no work. |
| [`crew-step-watch-secondary`](../../artifacts/engineer-designs.html#crew-step-watch-secondary) | Name the repository that owns the failure. Opening a session is safe. A fix requires the watched repository as the primary project. |
| [`crew-step-watch-blocked`](../../artifacts/engineer-designs.html#crew-step-watch-blocked) | Identify the unfinished prerequisite after Review fix with Crew. Keep watching and leave the session link available. |
| [`crew-step-watch-assigned`](../../artifacts/engineer-designs.html#crew-step-watch-assigned) | Keep the watch active. An earlier assignment still reserves the step even when the plan revision advances. |
| [`crew-step-watch-handoff`](../../artifacts/engineer-designs.html#crew-step-watch-handoff) | Open the prefilled goal and brief for this exact revision. Show the saved acceptance check when present. Keep private evidence out of the preview and task. If prerequisites are incomplete or a Crew task still owns the step, explain why handoff is blocked on the watch card and keep observing. If the saved plan changes or another task takes the step during submission, keep the draft visible and disable Start crew. Close the dialog to rebind manually. Cancel starts nothing. Check the current head, accepted revision, prerequisites and assignments again before starting Crew. |
| [`crew-step-watch-recovered`](../../artifacts/engineer-designs.html#crew-step-watch-recovered) | Update the existing card and clear the interruption. Keep the result in Activity. Only positive evidence counts as recovery. |
| [`crew-step-watch-stale`](../../artifacts/engineer-designs.html#crew-step-watch-stale) | Pause the binding when the saved plan changes. Rebind step reopens the selector. Do not transfer the step automatically. |
| [`crew-step-watch-limited`](../../artifacts/engineer-designs.html#crew-step-watch-limited) | Omit the commit and fix action when the check cannot be tied to the current head. Keep an unavailable result distinct from a pass. |
| [`crew-step-watch-offline`](../../artifacts/engineer-designs.html#crew-step-watch-offline) | Distinguish a saved failure from a current reading. On reconnect, read the current revision before offering a handoff. |
| [`crew-step-watch-degraded`](../../artifacts/engineer-designs.html#crew-step-watch-degraded) | Show when the reader last succeeded. A failed request must never clear an outstanding failure. |
| [`crew-step-watch-revoked`](../../artifacts/engineer-designs.html#crew-step-watch-revoked) | End the watch when access changes. Keep the affected repository in Activity without check details, a stop action or a Needs you alert. |
| [`crew-step-watch-superseded`](../../artifacts/engineer-designs.html#crew-step-watch-superseded) | Move the earlier observation to history after a commit or step changes. Never offer a fix for the previous binding. |
| [`crew-step-watch-closed`](../../artifacts/engineer-designs.html#crew-step-watch-closed) | Resolve the interruption and end the watch. Keep the last observation in Activity without reporting a pass. |
| [`crew-step-watch-stopped`](../../artifacts/engineer-designs.html#crew-step-watch-stopped) | Remove the interruption and leave a history entry. Starting a new watch requires an explicit choice. |
| [`crew-step-watch-activity`](../../artifacts/engineer-designs.html#crew-step-watch-activity) | Show current and prior observations for the same pull request in chronological context. Collapse repeat reads of the same result. |
| [`crew-step-watch-narrow`](../../artifacts/engineer-designs.html#crew-step-watch-narrow) | At 320 px keep the complete check name, repository and next action visible. Wrap actions in reading order. |

Use the linked pull list’s 392 px popover and the existing phone sheet. **Unlink** sits below the ordinary **Watch** switch. Disable that switch while read-only observation is active. Show the check link next to its result, then use **Review fix with Crew** as the primary action only for a current, confirmed failure in the primary repository. **Stop watching** stays quiet. A review opens the existing 440 px dialog, capped at the viewport width minus 32 px. Keep the selected step and constraints above Goal and Brief. The goal receives focus. **Cancel** returns to the watch without starting a run.

Use a 12 px inset and a 10 px radius on the compact check card. Keep the repository and pull number together. Use one card per watched revision, update it in place and keep a newer commit separate. Never infer a review dependency or ownership from a failed check. Only show a check link when a verified destination exists. Keep the watching device and last successful read distinct from the time the pull list refreshed. A stopped watch has no next check.

Use the shared Light, Dark and Dim tokens. Let names wrap, then wrap buttons in reading order. At 320 px wrap controls together without clipping text. Keep the existing sheet on phones. Preserve the selected step and focus on errors. Cancel or Escape returns focus to the originating control. Announce a changed outcome once, never each poll. No auto-dismiss or motion is required.

## Session continuity · Engineering 2

[Start with the invoice example](../../artifacts/engineer-designs.html#eng2-activity).
These proposed frames use fictional project data. The saved plan belongs to the thread. Keep its revision
separate from live turn progress, linked sources and estimates. Show only confirmed owners and evidence.

| Frame | Interaction contract |
| --- | --- |
| [`eng2-activity`](../../artifacts/engineer-designs.html#eng2-activity) | Keep the elapsed turn separate from the span of thread calls. Selected calls open their original records. |
| [`eng2-activity-outcome`](../../artifacts/engineer-designs.html#eng2-activity-outcome) | Open Activity in `invoice-outcome` at `#/threads/t-done` and expand the three reads. Keep live tools and tasks first when present. Show the latest confirmed run state independently of failures. A later read or a finished run cannot establish recovery. Count individual calls and include gaps in their elapsed range. Expand only consecutive matching reads within a run, preserving each record. **Review failures** keeps the scope and opens the original attempts. **Back to overview** restores the starting view. Stack the two states at narrow widths. |
| [`eng2-activity-failure`](../../artifacts/engineer-designs.html#eng2-activity-failure) | Filter by recorded outcome. Keep both attempts, original order and timestamps. Never retry on open. |
| [`eng2-plan-receipt`](../../artifacts/engineer-designs.html#eng2-plan-receipt) | In `invoice-receipt`, open `#/threads/t-done` and search Activity for **Plan revision**. Show the saved Solo revision and masking status per attempt, newest first. Prepared alone leaves inclusion unconfirmed. Included confirms adapter start only. Omit the plan title, contents, constraints and identifiers. |
| [`eng2-turn-skills`](../../artifacts/engineer-designs.html#eng2-turn-skills) | Open `invoice-skills` at `#/threads/t-done`. Expand **Skills loaded · 1** below the message actions, independently of the work fold. **See in Activity** opens the recorded load for that same turn. |
| [`eng2-skill-loaded`](../../artifacts/engineer-designs.html#eng2-skill-loaded) | Show only a recorded skill load. Include its source, content digest and known library revision. |
| [`eng2-run-gate`](../../artifacts/engineer-designs.html#eng2-run-gate) | Use the exact worker attempt. Keep blocked, pending, stale, unknown and passed outcomes distinct from human approval. |
| [`eng2-quick-jump`](../../artifacts/engineer-designs.html#eng2-quick-jump) | Distinguish same-title threads with project, known branch and compact age. Keep this context in the accessible name. From a trusted project thread, search attached plan titles after two characters within that project only. Show the owning thread and completed fraction. Selecting a plan opens its thread. Keep plan bodies and constraints out of results. Use the dedicated Search plan steps action for checklist text. |
| [`eng2-step-search`](../../artifacts/engineer-designs.html#eng2-step-search) | From the active trusted project, search only its attached plans. In the invoice-jump fixture, open `#/threads/t-tools`, choose **Search plan steps** after Project overview under Actions and type “failed date”. Back returns to Quick jump without passing the step query to message search. Below two characters show “Enter at least 2 characters to search this project.” For partial results show “Showing limited results. Refine your search.” The Plan steps group names the owning project and thread and shows the saved completion fraction. Enter opens the owning Session, expands Checklist and focuses the matching step without checking it or sending a message. |
| [`eng2-project-overview`](../../artifacts/engineer-designs.html#eng2-project-overview) | Use project-scoped counts. Keep the filter on See all. In a quiet project offer Resume last session and New session. |
| [`eng2-session`](../../artifacts/engineer-designs.html#eng2-session) | One Session button opens the popover. Hide empty groups. Keep errors visible with Retry. Collapse merged work. |
| [`eng2-session-narrow`](../../artifacts/engineer-designs.html#eng2-session-narrow) | At narrow widths use one sheet. Close returns to the originating message. Paths and values wrap. |
| [`eng2-plan-attach`](../../artifacts/engineer-designs.html#eng2-plan-attach) | Use as session plan opens a proposal for review. Attach plan starts a new checklist. Saving does not start a run. |
| [`eng2-plan-active`](../../artifacts/engineer-designs.html#eng2-plan-active) | Show the saved plan title, checked fraction and first open step under the thread title. Open Session from that line on desktop. Keep the saved checklist separate from a turn’s progress. |
| [`eng2-plan-continue`](../../artifacts/engineer-designs.html#eng2-plan-continue) | Preview the accepted revision and saved progress. Create an empty linked session and show the link in both sessions. |
| [`eng2-plan-revise`](../../artifacts/engineer-designs.html#eng2-plan-revise) | Keep stable step IDs when editing. Show validation beside the affected field and preserve the draft on failure. |
| [`eng2-plan-dependencies`](../../artifacts/engineer-designs.html#eng2-plan-dependencies) | In `invoice-plan` at `#/threads/t-done`, expand **Prerequisites for step 3** in revision 2 and select **Resolve two failed date edits**. Use stable step IDs. Omit the current step and disable choices that would create a cycle, explaining why. After saving revision 3, **Verify the download** waits for step 2. Keep blocked steps visible, disable completion and Crew handoff until their prerequisites are complete, and suggest the next available step. Stack editor and summary on narrow screens. |
| [`eng2-plan-draft`](../../artifacts/engineer-designs.html#eng2-plan-draft) | In `invoice-plan` at `#/threads/t-done`, open the revision 1 draft in the revision 2 editor. **Save draft file** exports plaintext JSON with a session reference to the chosen location only. No automatic storage or upload. **Open draft file** rejects a different service, session or plan before displaying file contents. Compare the two checklists side by side, stacked on narrow screens. Preserve current completion states and newer steps. **Cancel** keeps unsaved edits. **Replace editor contents** changes only the local editor. Saving the revision remains a separate action. |
| [`eng2-plan-detach`](../../artifacts/engineer-designs.html#eng2-plan-detach) | Detach only the displayed revision. Preserve the original message, revision history and work already in progress. |
| [`eng2-plan-compare`](../../artifacts/engineer-designs.html#eng2-plan-compare) | Compare the selected revisions by stable step ID. Show added, changed and removed items in text. Stack the pair on narrow screens. |
| [`eng2-plan-conflict`](../../artifacts/engineer-designs.html#eng2-plan-conflict) | On conflict, preserve the draft. Never overwrite, silently merge or auto-submit. Read the latest revision before saving again. |
| [`eng2-crew-handoff`](../../artifacts/engineer-designs.html#eng2-crew-handoff) | Show Start a crew and the later Session view in sequence. Preview the goal and brief. The first worker receives the selected step, its acceptance check and plan constraints. Private evidence stays in the source session. After a revision conflict, review the same step with the existing draft before starting a crew. Refresh handoffs reads task status without dispatching work. |
| [`eng2-crew-activity`](../../artifacts/engineer-designs.html#eng2-crew-activity) | Distinguish same-role workers on a shared assignment. Show their reported outcomes and individual evidence. Mark partial sources, retry and load older activity without losing earlier rows. |
| [`eng2-run-diagram`](../../artifacts/engineer-designs.html#eng2-run-diagram) | Crew Activity → Diagram this run. Use loaded, explicit bot and task IDs only. Keep a source fallback, per-link evidence, edited labels on regeneration and a shapes-only SVG download. Verify Light, Dark and Dim. |
| [`eng2-run-decisions`](../../artifacts/engineer-designs.html#eng2-run-decisions) | In `crew-decisions`, open `#/crew/activity?project=p-app` and choose **Diagram this run** for the workspace task **Check invoice dates**. Show the four recorded gate decisions. Preserve the assignment view for reported bot relationships. |
| [`eng2-draft-missing`](../../artifacts/engineer-designs.html#eng2-draft-missing) | Choose a replacement explicitly. Keep the original draft and files until the person sends or discards them. |
| [`eng2-draft-recovery`](../../artifacts/engineer-designs.html#eng2-draft-recovery) | After a thread is created, an interrupted response requires review. Do not repeat the write on reconnect. |
| [`eng2-welcome-retry`](../../artifacts/engineer-designs.html#eng2-welcome-retry) | Offer independent retries for failed agent and project reads. Keep working entry points available. |
| [`eng2-right-sidebar`](../../artifacts/engineer-designs.html#eng2-right-sidebar) | Streamline the right sidebar from 14 to 8 built-in tabs (Primary: Changes, Terminal, Browser, Review; Secondary: Activity, Tools, conditional Crew, conditional Devices; plus dynamic file and bot session tabs) and remove Details, Memory, Side chat, Linked threads, Library, and Review gate. Render floating pill tabs inside the 44 px topbar-aligned rail with `--card`/`--bg` active surface, `1px solid var(--line)` border, `font-weight: 500`, clean hover pills, `+N` narrow overflow pill with attention dot, 2-section launcher menu, calm `Open a workspace tool` empty state (Changes, Terminal, Browser, Activity), and `contain: layout style` + rAF-coalesced `ResizeObserver` performance constraints. |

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
The latest revision must match when saving, detaching or handing off a step. Preserve a conflicting draft for comparison.

**Review a checkpoint failure.** In [Session](../../artifacts/engineer-designs.html#eng2-session), **Since you left**
shows two failed calls. **Review failed call · Event 16** opens **Activity evidence** for the original edit,
even when it began before the checkpoint. Event 21 is a separate attempt. **Review run error · Event N** opens
that error. Match the thread, run and exact event. Count duplicate failure reports once and omit links for
ambiguous calls. If the selected record disappears, show “This event is no longer available in the loaded history.”
Show only recorded evidence. Never send, retry or update the checkpoint on review. **Back to Session** and Escape
restore focus, scroll position and expanded step details at both widths. If the button disappeared, focus **Since you left**.

**Decision sequence.** Use the workspace task’s gate provenance. Show the recorded stage, outcome and
category (Automated, Finding or Person). The 13:25 UTC check precedes the 13:29 reviews. Group both reviews
under **Same time · order unknown** even when they stack at narrow widths. Keep the undated check outside
the timeline under **Time unknown**. Do not infer a handoff, causal link or approval from the order.
The frame shows **Review · Fail** selected. Each decision opens its own **Decision evidence** below the drawing.
**Back to diagram** returns to the selected row. Keep the original fields independent from edits to diagram labels.
Omit reasons from the drawing, evidence, source and export. Keep the existing assignment diagram separate.

**Skills loaded.** Start collapsed and omit the disclosure when the turn has no recorded loads.
The first message mentions a skill without loading it. The second turn records the same library load twice
and shows one entry. The last turn has two Device entries and stays collapsed. Opening the earlier library
record must never jump to the newer Device load. Keep the skill name, source and first 12 characters of a known library
revision together. Use **Library · Revision unknown** or **Device** where applicable. Wrap long names
and keep the link reachable in the narrow layout. The link targets the original event in its thread and
run, even when another turn has loaded the same skill. Leave full evidence in Activity. A skill mentioned
in chat or present in the library is insufficient evidence of a load.

**Save as memory.** The bookmark on a completed user or assistant message opens the
[editable preview](../../artifacts/engineer-designs.html#eng2-save-memory). Start with an empty title,
the message text in **Lesson**, an empty **Why (optional)** and **This project** selected. Exclude attachments.
Name the current project and explain the wider reach of **Personal** before saving. Keep the draft private.
Keep **Save memory** disabled while the title or lesson is blank. Show long messages in full for editing.
Above 2,000 characters show “Keep the lesson within 2,000 characters.” and disable saving until corrected.
Only **Save memory** writes the reviewed fields. **Cancel** discards the draft. Leave the transcript unchanged.
On success show only **Memory saved**. Stack the two examples at narrow widths.

**Revise plan from message.** From the actions on your own message, open the
[revision preview](../../artifacts/engineer-designs.html#eng2-plan-revise). Start with **Choose a step**.
Preload only the message text. Exclude attached files and their contents. Choose **1. Check invoice dates**,
compare its current acceptance check and edit the proposed replacement to remove the aside about the sample.
Keep the Solo and Crew sharing notice visible before **Review revision**. That action opens the existing
**Revise plan** editor with a draft change to the selected step. It saves nothing, starts no work and sends
nothing to Crew. Review the affected steps before choosing **Save revision**.

**Review changed requirements.** In [Revise plan](../../artifacts/engineer-designs.html#eng2-plan-revise),
change the invoice date acceptance check on step 1. Compare the saved and proposed checks in **Affected steps**.
Group direct changes separately from dependent steps. Step 2 depends on step 1 and step 3 depends on step 2.
Count each affected step once, even when several paths reach it. Keep the independent column order check complete.
**Reopen affected steps** changes only the draft. Disable it once all three steps are open. Saving an affected step
open clears its unchanged note in the new revision. Earlier revisions retain their notes. Show no private note
text in the impact summary. Reopening starts no work and leaves Crew tasks alone. Stack the comparison on narrow screens.

**Read step details.** In [the saved checklist](../../artifacts/engineer-designs.html#eng2-plan-dependencies),
expand **Step details** with Enter or Space. Name the disclosure “Step details for” followed by the step title.
Show direct prerequisites and dependent steps by title and status. Wrap long text. Show only this step’s acceptance
check and private evidence note when present. Opening the disclosure shares nothing and changes no progress.
A note doesn’t prove verification. Reset disclosures on a new revision and keep search focus on the matched row.

**Older Crew assignment.** If Crew still holds step 2 from revision 2, replace **No active Crew handoff** with
**Assigned to Crew · Revision 2 (earlier revision)**, linked to the task in this project. Explain “This handoff used
the earlier step details.” Match the plan and step IDs even as their
titles change. Step 3 is blocked, so omit **Next step** in this variant. When checking ownership or when the
read fails or is unavailable, use **First open step** for orientation and show **Checking Crew ownership…** or
**Crew ownership unavailable** in the details. Only a fresh read can establish that no active task holds the step.

**Follow the saved plan.** With no steps, show the title alone. With every step checked, end the line with
**All steps checked**. On narrow screens keep the line as a single truncated label and show its full text in
the Session menu entry. Hide the line when detached. Use **Plan unavailable** for a temporary read failure.
Keep **Fork plan…** and **Export Markdown** beside revision actions where supported. Restoring an earlier
revision opens a draft for review. It never replaces a different active plan.

**Plan summary** opens independently of Checklist. Group saved step numbers and titles under **Marked complete**,
**Blocked by prerequisites**, **Ready to start** and **Held by Crew**. Count each step once. An active task, including
one on an earlier revision, takes precedence. Show its checklist status in the same row. Without a fresh ownership
read, omit the Crew count, show the checking or unavailable state and say “Counts reflect the saved checklist only.”
Add “Ready to start means prerequisites are met. Crew may already hold these steps.”
The active invoice example has one marked complete, two ready to start and no blocked or assigned steps.
Opening the summary changes no progress and makes no verification or skipped-work claim.

**Continue in new session…** previews the saved checklist, plan and constraints before creation.
Cancel leaves the original and any drafts untouched. If access or the accepted revision changes,
require a fresh preview. Check for an existing receipt before retrying an uncertain creation.
Create a Supervised Solo session at the same project root with the same engine. Only the accepted
plan and eligible progress carry over. Private evidence notes stay in the source session. Reopen previously
checked steps that have a note and every checked step that depends on them, including indirect dependents.
Show the resulting complete and remaining totals, the number reopening, and the reason beside each reopened title.
The continuation frame uses a separate revision 2 example with all three steps checked. Step 2 has a private note
and step 3 depends on it, leaving only step 1 checked. Retain acceptance checks without exposing note text.
Messages, drafts, worktrees, activity, assignments, approvals and verification stay with the original. Show the source revision on both links.
Opening the new session starts no work. **Fork plan…** remains an independent draft.

**Reconcile handoffs.** Show **Crew handoffs** only for recorded assignments in this trusted project.
Match an open step by plan and step IDs. An active task still reserves the same step across revisions.
Use **Earlier handoff** for historical rows without borrowing a title from today’s checklist. Preserve these
rows after detach. Label active and ended tasks separately from dispatch claims and engine starts. Neither
confirms acceptance or changes the checklist. In the step and its task row, show **Worker accepted revision 2**
with the local time only for an explicit receipt on that assignment. Keep the original revision visible after edits.
Missing receipts and older clients show **Worker acceptance unconfirmed**. Acceptance leaves completion and
verification unchanged. A stale active assignment without a start shows why dispatch
is blocked. **View Crew task** opens that exact task. **Retry handoffs** retries a failed read only. Warn
before detaching if work may continue. Never send another handoff while the assignment read is unresolved.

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

The queue, preferences and Crew sections in [Engineer Designs](../../artifacts/engineer-designs.html#eng2-pr-list)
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
| `eng2-settings-reset` | Show the exact affected checkouts and all four inherited fields before applying a grouped reset. When a project file cannot be read from this view, avoid promising a value. Cancel writes nothing. |
| `eng2-settings-links` | Keep device and checkout on row links and breadcrumbs. Explain unknown rows, retired Crew paths and unsupported device links. Include bot and agent aliases only while Crew is enabled. |
| `eng2-crew` | Link to existing request, thread, session and result views. Never infer verification from completion. Keep historical review and coordinator behavior intact. |
| `eng2-bot-motion` | Replay uses synthetic events. In the app, react once to live confirmed events only. Skip hydration, retries of the same event, reconnects and history. A new blocking or failed state wins immediately. |
| `eng2-states` | Apply the relevant recovery row to its pane. Keep actions within current permissions and suppress unavailable data. |

The face reference uses the existing six states. Small 16 and 24 px icons stay quiet. At 32, 48 and 64 px,
use staggered blinks, gaze and the existing compacting pulse. A fresh assignment focuses for 320 ms,
a request looks up for 420 ms and holds, and a confirmed success smiles and nods for 560 ms.
In the thread’s Active bots strip, show two 28 px faces with status dots. Ada remains “Building” and Lee
remains “Queued”. A live direct dispatch to one bot’s queue triggers a 360 ms glance, then a 360 ms nod
starting at 280 ms. This confirms queueing only. Acceptance and completion require separate evidence.
Match both visible participants by distinct bot IDs in the same thread. Never pair by role in the Team roster.
Skip both reactions for missing, hidden, blocked or retired participants, snapshots and replayed task IDs.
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

## Crew Next-Gen Harness Surfaces · Planned · Pass 614

The [Next-Gen Crew frames](../../artifacts/engineer-designs.html#crew-continuity-fallback) cover Phases 2–7 inside the existing 3-tab Crew home (**Team | Activity | Inbox**) with zero new dashboards or toggles. Every frame pairs wide (1440 px) and narrow (390 px) parity across Light (`#ffffff`), Dark (`#0a0a0a`), and Dim (`#161616`) using only Ink, Amber, and Red semantic tokens.

| Frame | Interaction contract |
| --- | --- |
| `crew-continuity-fallback` | Show the continuity pause card inside Crew Activity/Inbox with `Strict (NoSilentModelSwap)` selected as default vs opt-in ordered `Authorized fallback` targets, `PauseForOwner` after external action, `Persisted hold reset` badge, and `Resume` / `Abandon` actions. |
| `crew-workspaces-takeover` | Show the role-scoped workspace strip, expiring role grants (`Read`, `Write`, `Deploy preview`, expiry TTL, `Revoke`), and epoch-gated live browser `Take control` / `Release control` bar with `SecretGuard active` redaction notice. |
| `crew-reality-compare` | Show side-by-side Parallel Reality Testing candidate comparison with shared base revision, shared fixture digest, hard-gate pass/fail results, p95 latency, memory, migration/offline/accessibility/security matrix, trade-off summary, and explicit `No winner` / `Inconclusive` state with zero AI-preference badges. |
| `crew-return-briefing` | Show the deterministic, LLM-free `Return Briefing` card at the top of Crew Activity/Inbox listing verified outcomes, unresolved blockers, challenged decisions, paused checkpoints, discovered regressions, and the conditional routine chain approval pause. |
| `crew-feature-health` | Show Continuous Feature Maintenance status badges (`Verified`, `At risk`, `Invalidated`, `Restored`) with bound decisions and checks, a bounded repair proposal button, and a reversible `Pause watcher` toggle preserving evidence. |

### Checking Next-Gen Crew frame IDs

Regenerate these frames with `python3 kit/fix_pass_614_crew_next_gen.py` from the Designs root.
Run `npm test` to verify all 5 IDs in `artifacts/engineer-designs.html`, its navigation, this table, and `ids.txt`.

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
