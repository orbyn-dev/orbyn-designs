# After the beta becomes Planned: ONE vocabulary, Beta / Planned

Lead ruling (2026-11-22). The label "After the beta" is gone from both pages: it promised a time, "Planned" does not. Scripts: `kit/fix_engineer_after_beta_vocab.py` (Engineer, in place, idempotent), `kit/fix_crew_after_beta_vocab.py` (Crew, exec'd from `kit/crew.py` after the other `fix_crew_*.py`), shared rules in `kit/after_beta_vocab_lib.py`. Built on main e6c817f6 (#430).

## Counts

| | Engineer | Crew |
|---|---|---|
| strings "After the beta" / "after the beta" in the page today | 196 | 491 (483 in the sections, 8 more are the TOC links `crew.py` builds from the section titles) |
| **a** status pill / label (an element that ends with the phrase) | 162 | 199 |
| **a** title: heading, TOC link, `title` attribute | 0 | 123 |
| **b** prose (a sentence that uses the phrase as a status label) | 33 | 161 |
| **c** CSS comment, class names, ids (left) | 1 comment, 3 uses of the class name `bph-after` | 0 |
| changed (frames = sections) | 180 | 108 |

Crew: the 8 TOC links are copies of the 8 section titles that carry "(After the beta)"; they are changed with the title (the 123 a-title changes count title attributes and headings; the TOC copy comes with the heading).

## Rules used

1. a: an element whose text ends with the phrase becomes Planned (pills `sbb-label`, `cwpv`, labels "Reassign engine: After the beta"). A heading, TOC link, `title` or `aria-label` reads "(Planned)" / "Planned: ...".
2. b: kept as sentences, only the word changes, so none promises a time: "X is After the beta" reads "X is Planned"; "they come after the beta" reads "they are Planned" (and "it comes", "features come"); "Planned, after the beta." reads "Planned." The phrase is a status label in every one of the 194 prose hits (33 Engineer, 161 Crew): none is left as plain prose.
3. c: left.
4. Merged (two identical Planned marks in one heading): Engineer devices-rename and devices-this-device-detail (the Planned status pill stays), update-tracks-switch, -nightly and -back (the "(Planned)" in the title goes, in the heading and in the TOC; the pill stays). Crew: no merge (no heading or row pairs two Planned marks).
5. Built but hidden: pill Planned plus the caption pill "built, hidden" on updater-signed-refused, updater-signed-refused-narrow (both say "Built, hidden"), s-x-maint-updates-notify and s-x-about-update-downloaded (both say "Built in #514", and the unsigned beta shows no update feed). s-x-maint-updates-notify-edge (the same flow, its text does not say built) has only the Planned pill: ask the owner if it is built too.
6. Quotes of the app: the app still draws "After the beta" (`CardMenu.tsx`, `MapView.tsx`, `FlowHead.tsx`, `FlowView.tsx`, `SnapshotSettingsSection.tsx`, "Planned, after the beta."; checked read-only at app main d1a54ade). The four acp-status-crew-* captions that quote it (“After the beta”: board/CardMenu.tsx) and the Crew sentence “the rest say “After the beta”” now read Planned; like the claims sweep, these app strings need the same wording change in the app. This PR does not make it.
7. Honest copy (`audit/claims-sweep-2.md`): no new promise. Planned names a state, not a date; "built, hidden" is stated from the frame's own text.

## Review tab: Send N to engine (Engineer)

The app's "Send all to engine" sends every draft, the ones a Filter by file hides too (app origin/main 3e0ffb950, as review-forge-filtered said). The frames now draw the button as the count of the drafts the filter shows: "Send 2 to engine", "Send 1 to engine" (singular "Send 1 to engine"; "Send 3 to engine" for three shown). It is Planned until the app change (Eng 1) merges: a second Planned pill in the heading and one caption sentence on every frame with the button.

| frame | old | new |
|---|---|---|
| review-comments-drafts | button "Send all to engine"; caption "with Send all to engine", "when Send all to engine is pressed" | "Send 2 to engine"; "Send 2 to engine" in both sentences; Planned pill and sentence |
| review-comments-mixed | button, caption | "Send 2 to engine"; Planned pill and sentence |
| review-comments-narrow | button on its own row, caption | "Send 1 to engine"; Planned pill and sentence |
| review-comments-send-confirm | h2 and TOC "send all as one message"; button; caption "all drafts go as one message" | h2 and TOC "send the shown drafts as one message"; "Send 2 to engine"; "the drafts shown go as one message"; Planned pill and sentence |
| review-comments-send-confirm-message | button behind the dialog | "Send 2 to engine"; Planned pill and sentence |
| review-forge-threads, review-forge-loading, review-forge-error | button | "Send 1 to engine"; Planned pill and sentence |
| review-forge-filtered | Drafts · 1, no draft shown, "Send all to engine stays and sends every draft" | Drafts · 3, the filter (auth/redirect.ts) shows one (a new draft card, auth/redirect.ts:31), button "Send 1 to engine", the two hidden drafts stay and are not sent; frame 590 px tall (was 470); Planned pill and sentence, with "the button is disabled and reads Send 0 to engine" when the filter shows none (not drawn) |
| review-forge-narrow | caption "no Send all row" | "no Send row" |

The nine Planned sentences are the only places that still say "Send all to engine": they say what the app reads today.

## Verification

- Counts asserted in the scripts (196 and 483 hits; 195 and 483 changes; 180 and 108 sections changed). Second run: Engineer "already applied: nothing to do" (file hash unchanged); Crew rebuilt twice, same hash.
- Bytes outside the changed sections identical (Engineer 1536 sections, Crew 507; TOC ids and screen counts unchanged), asserted in the Engineer script and checked for both pages against main.
- html.parser: Engineer 0 unbalanced before and after; Crew 8 before and the same 8 after (already on main).
- Pixel hashes (tools/frame-pixels.mjs, fresh headless Chrome per theme and page, before and after, Light/Dark/Dim): stages changed in 20 Engineer frames (25 in Dim: 5 more narrow ones with an identical DOM, render noise) and 93 Crew frames; box size changed in review-forge-filtered (intended) and crew-card (one line fewer: "After the beta" was wider). 

- Contrast from pixels and overflow/clip/overlap scan (`tools/frame-contrast-overlap.mjs`, patched scratch copy that parses `color(srgb ...)`; headless Chrome, a fresh browser per run, Light/Dark/Dim, batches of 30): 861 frame views (every changed frame except `phone`, which has no stage: 179 Engineer and 108 Crew frames, 3 themes), 48,937 text rects; skipped as disabled (opacity under .9) 738 and covered by a scrim or popover 14,525. Below 4.5 (3 for large text): 3 views, all on main too (the same "3/3" and "No findings" badge text in Light, 4.37 and 4.18; flow-all, flow-truncated, risk-popover), none from this change. Overlap, clip or outside-the-frame lines: 291 frame views, all also on main (popovers and drawers over the header, ellipsis); the same scan on the before copy for those 291 views found 12 views (crew lane-same-engine, lane-same-engine-full, tag-same-engine, tag-same-engine-security) with one overlap line more: a side drawer that covers the right-aligned header covers "Pause crew" now, because the shorter Planned pills move it right. Viewed (lane-same-engine, Light): the drawer is by design, nothing collides. Injected overlap proof: flagged in 30 of 30 runs (0 without injection in every run). Lowest contrast 4.18 (on main).
- Rebuilt on main ca19c2ea (#431, 53 device-* sections): the kit run again, counts unchanged (196 and 491 strings, 180 and 108 sections), no "After the beta" in any device-* section. The by-eye views and scans were taken on e6c817f6; #431 changes only device-* sections, which the kit does not touch (bytes outside the changed sections identical on ca19c2ea).

## By-eye pass: what was viewed (Light, Dark, Dim; fresh headless Chrome per theme; copies with `<meta charset="utf-8">`; after the final edit of the kit)

- Layout could change, all three themes: the 5 merged headings, the 4 "built, hidden" headings, review-comments-drafts, -mixed, -narrow, -send-confirm, -send-confirm-message, review-forge-threads, -filtered, -loading, -error, and crew-card (the one frame whose box changed): 19 Engineer frames x 3 + 1 Crew frame x 3 = 60 views. review-forge-narrow (caption only) in all three as a heading crop.
- Sample of the others (shorter text only), all three themes: Engineer comment-crew-menu, block-fullscreen, block-fullscreen-ended, tc-terminal, x-term-agent, conn-defs, snapshot-settings-shortcut (7); Crew lane-add, crew-board-drag (heading crops), flow-you-rule, crew-write-remote, report-add-check, flow-check-failed, flow-replay, flow-skipped, flow-artifact-pruned, flow-task-404, lane-finding, lane-locked, crew-node-states, join-expired, needsyou-source-error, disagree-you, fork-few, risk-high-full, watch-flow (19): 26 frames, 78 views (46 frames viewed in all, 138 views). Several were viewed as three themes stacked in one image (listed in the PR).
- Not viewed: 288 changed frames minus 46 viewed = 242 (Engineer 154 incl. `phone`, which has no stage; Crew 88). They were covered by pixel hashes and the scans only.

## Other edits (Engineer)

| frame | kind | old | new |
|---|---|---|---|
| devices-rename | merge | `Planned pill + Planned pill (was After the beta)` | `one Planned pill` |
| devices-this-device-detail | merge | `Planned pill + Planned pill (was After the beta)` | `one Planned pill` |
| update-tracks-switch | merge | `Settings · Maintenance: switching to Nightly (Planned)Planned` | `Settings · Maintenance: switching to NightlyPlanned` |
| update-tracks-switch | merge-toc | `Settings · Maintenance: switching to Nightly (Planned)` | `Settings · Maintenance: switching to Nightly` |
| update-tracks-nightly | merge | `Settings · Maintenance: on the Nightly track (Planned)Planned` | `Settings · Maintenance: on the Nightly trackPlanned` |
| update-tracks-nightly | merge-toc | `Settings · Maintenance: on the Nightly track (Planned)` | `Settings · Maintenance: on the Nightly track` |
| update-tracks-back | merge | `Settings · Maintenance: back to Stable (Planned)Planned` | `Settings · Maintenance: back to StablePlanned` |
| update-tracks-back | merge-toc | `Settings · Maintenance: back to Stable (Planned)` | `Settings · Maintenance: back to Stable` |
| updater-signed-refused | caption | `pill Planned` | `pill Planned + caption "built, hidden"` |
| updater-signed-refused-narrow | caption | `pill Planned` | `pill Planned + caption "built, hidden"` |
| s-x-maint-updates-notify | caption | `pill Planned` | `pill Planned + caption "built, hidden"` |
| s-x-about-update-downloaded | caption | `pill Planned` | `pill Planned + caption "built, hidden"` |
| review-comments-drafts | send | `(not sent yet, with Send all to engine)` | `(not sent yet, with Send 2 to engine)` |
| review-comments-drafts | send | `the agent gets them when Send all to engine is pressed.` | `the agent gets them when Send 2 to engine is pressed.` |
| review-comments-drafts | send | `Send all to engine` | `Send 2 to engine` |
| review-comments-drafts | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-comments-mixed | send | `(not sent yet, with Send all to engine)` | `(not sent yet, with Send 2 to engine)` |
| review-comments-mixed | send | `Send all to engine` | `Send 2 to engine` |
| review-comments-mixed | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-comments-narrow | send | `and Send all to engine moves to its own row.` | `and Send 1 to engine moves to its own row.` |
| review-comments-narrow | send | `Send all to engine` | `Send 1 to engine` |
| review-comments-narrow | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-comments-send-confirm | send | `Review and comments: send all as one messageBeta` | `Review and comments: send the shown drafts as one messageBeta` |
| review-comments-send-confirm | send-toc | `Review and comments: send all as one message` | `Review and comments: send the shown drafts as one message` |
| review-comments-send-confirm | send | `Send all to engine confirms the behaviour before it happens: all drafts go as one message` | `Send 2 to engine confirms the behaviour before it happens: the drafts shown go as one message` |
| review-comments-send-confirm | send | `Send all to engine` | `Send 2 to engine` |
| review-comments-send-confirm | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-comments-send-confirm-message | send | `Send all to engine` | `Send 2 to engine` |
| review-comments-send-confirm-message | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-forge-threads | send | `Send all to engine` | `Send 1 to engine` |
| review-forge-threads | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-forge-loading | send | `Send all to engine` | `Send 1 to engine` |
| review-forge-loading | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-forge-error | send | `Send all to engine` | `Send 1 to engine` |
| review-forge-error | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-forge-filtered | send | `Drafts · 1Send all to engine` | `Drafts · 3Send 1 to engine<div style="margin:0 12px 8px;padding:` |
| review-forge-filtered | edit | `width:380px;height:470px` | `width:380px;height:590px` |
| review-forge-filtered | send | `and Drafts · 1 shows none (its Send all to engine stays and sends every draft, as the code builds it).` | `and Drafts · 3 shows one, with Send 1 to engine: the two drafts the filter hides stay drafts and are not sent ` |
| review-forge-filtered | planned | `pill Beta` | `pills Beta + Planned; caption: Planned until Eng 1’s app change merges: the button reads Se` |
| review-forge-narrow | send | `No drafts, so no Send all row.` | `No drafts, so no Send row.` |

## Full log: every change

Columns: page, frame id, field (Engineer: the frame section; Crew: title, description or body), class, old and new text around the phrase (tags removed, `›` marks a tag), number of identical changes. The 57 Crew `title="After the beta: no route yet..."` tooltips on Pause crew and Stop crew are one row per frame.

| page | frame | field | class | old | new | n |
|---|---|---|---|---|---|---|
| engineer | editor-default | section | b prose | `picker. Language-server features come after the beta. This is W5. ›` | `picker. Language-server features are Planned. This is W5. ›` | 1 |
| engineer | comment-crew-menu | section | b prose | `reviewer lane… each carry a small After the beta label. Outside a crew the menu is` | `reviewer lane… each carry a small Planned label. Outside a crew the menu is` | 1 |
| engineer | comment-crew-menu | section | a pill | `Comment › ⌘↵ › Brief a worker… › After the beta › Finding for a reviewer lane… ›` | `Comment › ⌘↵ › Brief a worker… › Planned › Finding for a reviewer lane… ›` | 1 |
| engineer | comment-crew-menu | section | a pill | `› Finding for a reviewer lane… › After the beta ›` | `› Finding for a reviewer lane… › Planned ›` | 1 |
| engineer | summary-crew-stale | section | b prose | `cel is a beta action; Reassign is After the beta. The plain line “Workers run as y` | `cel is a beta action; Reassign is Planned. The plain line “Workers run as y` | 1 |
| engineer | tc-terminal | section | b prose | `Send to the agent is Planned too. After the beta: Open in terminal needs an intera` | `Send to the agent is Planned too. Planned: Open in terminal needs an intera` | 1 |
| engineer | tc-terminal | section | a pill | `› After the beta ›` | `› Planned ›` | 1 |
| engineer | snapshot-settings-shortcut | section | b prose | `Shift keys, or one modifier pair. Planned, after the beta. › Both Shift keys › Modifier pai` | `Shift keys, or one modifier pair. Planned. › Both Shift keys › Modifier pai` | 1 |
| engineer | acp-status-crew-writer-picker | section | b prose | `wer lane” are inert in the beta (“After the beta”: board/CardMenu.tsx), and no Cre` | `wer lane” are inert in the beta (“Planned”: board/CardMenu.tsx), and no Cre` | 1 |
| engineer | acp-status-crew-writer-picker-narrow | section | b prose | `wer lane” are inert in the beta (“After the beta”: board/CardMenu.tsx), and no Cre` | `wer lane” are inert in the beta (“Planned”: board/CardMenu.tsx), and no Cre` | 1 |
| engineer | acp-status-crew-reviewer-picker | section | b prose | `wer lane” are inert in the beta (“After the beta”: board/CardMenu.tsx), and no Cre` | `wer lane” are inert in the beta (“Planned”: board/CardMenu.tsx), and no Cre` | 1 |
| engineer | acp-status-crew-reviewer-picker-narrow | section | b prose | `wer lane” are inert in the beta (“After the beta”: board/CardMenu.tsx), and no Cre` | `wer lane” are inert in the beta (“Planned”: board/CardMenu.tsx), and no Cre` | 1 |
| engineer | updateall-confirm | section | a pill | `ers: Update all, before it runs › After the beta › Update all appears when two or` | `ers: Update all, before it runs › Planned › Update all appears when two or` | 1 |
| engineer | updateall-confirm | section | b prose | `ame is the build that has a feed (After the beta). › The dialog lists only the eng` | `ame is the build that has a feed (Planned). › The dialog lists only the eng` | 1 |
| engineer | updateall-running | section | a pill | `roviders: Update all is running › After the beta › Engines update one after anothe` | `roviders: Update all is running › Planned › Engines update one after anothe` | 1 |
| engineer | updateall-running | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | updateall-partial | section | a pill | `: Update all, one engine failed › After the beta › When one engine fails the other` | `: Update all, one engine failed › Planned › When one engine fails the other` | 1 |
| engineer | updateall-partial | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | updateall-offline | section | a pill | `ers: Update all with no network › After the beta › Offline, Update all is disabled` | `ers: Update all with no network › Planned › Offline, Update all is disabled` | 1 |
| engineer | updateall-offline | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | updateall-none | section | a pill | `· Providers: nothing to update › After the beta › With fewer than two engines to` | `· Providers: nothing to update › Planned › With fewer than two engines to` | 1 |
| engineer | updateall-none | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | updateall-narrow | section | a pill | `: Update all in a narrow window › After the beta › At 640 px the dialog is 360 px` | `: Update all in a narrow window › Planned › At 640 px the dialog is 360 px` | 1 |
| engineer | updateall-narrow | section | b prose | `ame is the build that has a feed (After the beta). › Below 600 px the app puts the` | `ame is the build that has a feed (Planned). › Below 600 px the app puts the` | 1 |
| engineer | s-x-maint-updates | section | a pill | `ings · Maintenance: app updates › After the beta › Version, Check for updates, the` | `ings · Maintenance: app updates › Planned › Version, Check for updates, the` | 1 |
| engineer | s-x-maint-updates | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | s-x-maint-updates-states | section | a pill | `nance: app updates, every state › After the beta › Checking, an update found, down` | `nance: app updates, every state › Planned › Checking, an update found, down` | 1 |
| engineer | s-x-maint-updates-states | section | b prose | `ds are the build that has a feed (After the beta). › Checking ›` | `ds are the build that has a feed (Planned). › Checking ›` | 1 |
| engineer | s-x-maint-updates-notify | section | a pill | `· Maintenance: notify download › After the beta › Built in #514. A configured des` | `· Maintenance: notify download › Planned › Built in #514. A configured des` | 1 |
| engineer | s-x-maint-updates-notify-edge | section | a pill | `· Maintenance: notify recovery › After the beta › Offline and active runs explain` | `· Maintenance: notify recovery › Planned › Offline and active runs explain` | 1 |
| engineer | updater-signed-refused | section | a pill | `oad the signature check refuses › After the beta › Built, hidden: the unsigned bet` | `oad the signature check refuses › Planned › Built, hidden: the unsigned bet` | 1 |
| engineer | updater-signed-refused-narrow | section | a pill | `eck refuses, in a narrow window › After the beta › Built, hidden: the unsigned bet` | `eck refuses, in a narrow window › Planned › Built, hidden: the unsigned bet` | 1 |
| engineer | update-tracks | section | a pill | `gs · Maintenance: update tracks › After the beta › Nightly appears only when the r` | `gs · Maintenance: update tracks › Planned › Nightly appears only when the r` | 1 |
| engineer | update-tracks | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | update-tracks-switch | section | a pill | `switching to Nightly (Planned) › After the beta › Planned › Once a Nightly build` | `switching to Nightly (Planned) › Planned › Planned › Once a Nightly build` | 1 |
| engineer | update-tracks-switch | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | update-tracks-nightly | section | a pill | `on the Nightly track (Planned) › After the beta › Planned › On Nightly the page s` | `on the Nightly track (Planned) › Planned › Planned › On Nightly the page s` | 1 |
| engineer | update-tracks-nightly | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | update-tracks-back | section | a pill | `nance: back to Stable (Planned) › After the beta › Planned › Choosing Stable from` | `nance: back to Stable (Planned) › Planned › Planned › Choosing Stable from` | 1 |
| engineer | update-tracks-back | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | update-tracks-narrow | section | a pill | `e: update tracks, narrow window › After the beta › In a 640 px window the left bar` | `e: update tracks, narrow window › Planned › In a 640 px window the left bar` | 1 |
| engineer | update-tracks-narrow | section | b prose | `ame is the build that has a feed (After the beta). › Below 600 px the app puts the` | `ame is the build that has a feed (Planned). › Below 600 px the app puts the` | 1 |
| engineer | s-x-about-update-downloaded | section | a pill | `ings · About: update downloaded › After the beta › Built in #514. Once an app upda` | `ings · About: update downloaded › Planned › Built in #514. Once an app upda` | 1 |
| engineer | t-memory | section | a pill | `› Memory › After the beta › One memory for Claude, Codex an` | `› Memory › Planned › One memory for Claude, Codex an` | 1 |
| engineer | t-memory-detail | section | a pill | `› A memory in detail › After the beta › The lesson, why it exists and w` | `› A memory in detail › Planned › The lesson, why it exists and w` | 1 |
| engineer | t-memory-forget | section | a pill | `› Forget a memory › After the beta › Removed from this device, with` | `› Forget a memory › Planned › Removed from this device, with` | 1 |
| engineer | t-memory-states | section | a pill | `Memory: empty, offline and MCP › After the beta › Empty says how memories arrive.` | `Memory: empty, offline and MCP › Planned › Empty says how memories arrive.` | 1 |
| engineer | t-gate | section | a pill | `› Review gate in a thread › After the beta › The gate runs before an agent c` | `› Review gate in a thread › Planned › The gate runs before an agent c` | 1 |
| engineer | t-gate-log | section | a pill | `› Review gate history › After the beta › Every review, its result and th` | `› Review gate history › Planned › Every review, its result and th` | 1 |
| engineer | t-gate-settings | section | a pill | `› Settings · Review gate › After the beta › What blocks a commit, which mod` | `› Settings · Review gate › Planned › What blocks a commit, which mod` | 1 |
| engineer | t-diagrams | section | a pill | `› Diagrams › After the beta › Architecture, sequence and stat` | `› Diagrams › Planned › Architecture, sequence and stat` | 1 |
| engineer | t-diagrams-new | section | a pill | `› New diagram › After the beta › From the code or a description;` | `› New diagram › Planned › From the code or a description;` | 1 |
| engineer | t-audit-start | section | a pill | `› Start a security audit › After the beta › Threat model or source audit, r` | `› Start a security audit › Planned › Threat model or source audit, r` | 1 |
| engineer | t-audit | section | a pill | `› Security audit report › After the beta › Findings ranked by severity, ea` | `› Security audit report › Planned › Findings ranked by severity, ea` | 1 |
| engineer | t-audit-finding | section | a pill | `› A finding › After the beta › What’s wrong, the code, how to` | `› A finding › Planned › What’s wrong, the code, how to` | 1 |
| engineer | t-inspect | section | a pill | `› Inspect › After the beta › Look inside a shipped app or bi` | `› Inspect › Planned › Look inside a shipped app or bi` | 1 |
| engineer | t-inspect-empty | section | a pill | `› Inspect: empty and error › After the beta › A drop zone, and an error that` | `› Inspect: empty and error › Planned › A drop zone, and an error that` | 1 |
| engineer | t-phone | section | a pill | `› Memory and review on a phone › After the beta › Approve a lesson or a commit on` | `› Memory and review on a phone › Planned › Approve a lesson or a commit on` | 1 |
| engineer | t-phone | section | b prose | `a lesson or a commit on a phone. After the beta: needs an account. › 9:41 › ●●● ›` | `a lesson or a commit on a phone. Planned: needs an account. › 9:41 › ●●● ›` | 1 |
| engineer | x-gate-running | section | a pill | `› Review gate: reviewing › After the beta › The gate reads the staged diff` | `› Review gate: reviewing › Planned › The gate reads the staged diff` | 1 |
| engineer | x-gate-passed | section | a pill | `› Review gate: passed › After the beta › A pass is quiet and short. The` | `› Review gate: passed › Planned › A pass is quiet and short. The` | 1 |
| engineer | x-gate-selected | section | a pill | `› Review gate: finding opened › After the beta › Pick a finding to see the line,` | `› Review gate: finding opened › Planned › Pick a finding to see the line,` | 1 |
| engineer | x-gate-error | section | a pill | `› Review gate: couldn’t run › After the beta › If the reviewer model can’t run` | `› Review gate: couldn’t run › Planned › If the reviewer model can’t run` | 1 |
| engineer | x-panel-tabs-more | section | a pill | `› Panel: tabs overflow › After the beta › When the panel is narrow, extra` | `› Panel: tabs overflow › Planned › When the panel is narrow, extra` | 1 |
| engineer | x-panel-tabs-more | section | b prose | `ays visible. The open Gate tab is After the beta: the app’s panel has Changes, Bro` | `ays visible. The open Gate tab is Planned: the app’s panel has Changes, Bro` | 1 |
| engineer | x-term-agent | section | a pill | `t › After the beta ›` | `t › Planned ›` | 1 |
| engineer | block-fullscreen | section | a pill | `Terminal: a full-screen program › After the beta › Programs that take over the scr` | `Terminal: a full-screen program › Planned › Programs that take over the scr` | 1 |
| engineer | block-fullscreen | section | b prose | `› After the beta: full-screen programs need an int` | `› Planned: full-screen programs need an int` | 1 |
| engineer | block-fullscreen-ended | section | a pill | `al: after a full-screen program › After the beta › When a full-screen program exit` | `al: after a full-screen program › Planned › When a full-screen program exit` | 1 |
| engineer | block-fullscreen-ended | section | b prose | `› After the beta: full-screen programs need an int` | `› Planned: full-screen programs need an int` | 1 |
| engineer | redact-block | section | a pill | `› Secrets: hidden in a block › After the beta › Values that look like secrets a` | `› Secrets: hidden in a block › Planned › Values that look like secrets a` | 1 |
| engineer | redact-revealed | section | a pill | `ecrets: revealed on this screen › After the beta › Reveal here shows the real valu` | `ecrets: revealed on this screen › Planned › Reveal here shows the real valu` | 1 |
| engineer | conn-defs | section | b prose | `ine offline › With remote access (after the beta: it needs an account), the Mac th` | `ine offline › With remote access (Planned: it needs an account), the Mac th` | 1 |
| engineer | conn-remote | section | a pill | `red machine offline, on a phone › After the beta › With remote access, the phone n` | `red machine offline, on a phone › Planned › With remote access, the phone n` | 1 |
| engineer | conn-remote | section | b prose | `ded; a reply queues for that Mac. After the beta: remote access needs an account,` | `ded; a reply queues for that Mac. Planned: remote access needs an account,` | 1 |
| engineer | update | section | a pill | `› Updates › After the beta › A pill at the foot of the sideb` | `› Updates › Planned › A pill at the foot of the sideb` | 1 |
| engineer | update | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | update-current | section | a pill | `ates, skills library up to date › After the beta › When the Skills library is alre` | `ates, skills library up to date › Planned › When the Skills library is alre` | 1 |
| engineer | update-current | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | update-notes | section | a pill | `› Updates, one row open › After the beta › Opening “What’s new” on a row s` | `› Updates, one row open › Planned › Opening “What’s new” on a row s` | 1 |
| engineer | update-notes | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | update-notes-library | section | a pill | `› Updates, Skills library open › After the beta › For the Skills library the disc` | `› Updates, Skills library open › Planned › For the Skills library the disc` | 1 |
| engineer | update-notes-library | section | b prose | `ame is the build that has a feed (After the beta). ›` | `ame is the build that has a feed (Planned). ›` | 1 |
| engineer | account | section | a pill | `› Sign in to Orbyn › After the beta › The same sign-in card as Orbyn` | `› Sign in to Orbyn › Planned › The same sign-in card as Orbyn` | 1 |
| engineer | acct-settings-signed-out | section | a pill | `Settings › Account: signed out › After the beta › Without an account the Account` | `Settings › Account: signed out › Planned › Without an account the Account` | 1 |
| engineer | settings-account-gate-off | section | b prose | `s drawn. Only the Account frames (After the beta) draw the gate on and list Accoun` | `s drawn. Only the Account frames (Planned) draw the gate on and list Accoun` | 1 |
| engineer | acct-settings-signed-in | section | a pill | `› Settings › Account: signed in › After the beta › Signed in, the sidebar footer s` | `› Settings › Account: signed in › Planned › Signed in, the sidebar footer s` | 1 |
| engineer | acct-settings-not-connected | section | a pill | `gned in, settings not connected › After the beta › Signed in, but this computer’s` | `gned in, settings not connected › Planned › Signed in, but this computer’s` | 1 |
| engineer | acct-settings-paused | section | a pill | `Settings › Account: sync paused › After the beta › When the person has paused sync` | `Settings › Account: sync paused › Planned › When the person has paused sync` | 1 |
| engineer | acct-settings-signed-in-windows | section | a pill | `Account: signed in, on Windows › After the beta › The same page as acct-settings-` | `Account: signed in, on Windows › Planned › The same page as acct-settings-` | 1 |
| engineer | acct-settings-loading | section | a pill | `› Settings › Account: loading › After the beta › Labels stay and values load. Th` | `› Settings › Account: loading › Planned › Labels stay and values load. Th` | 1 |
| engineer | acct-settings-error | section | a pill | `ttings › Account: couldn’t load › After the beta › If the account can’t be read, t` | `ttings › Account: couldn’t load › Planned › If the account can’t be read, t` | 1 |
| engineer | acct-settings-offline | section | a pill | `› Settings › Account: offline › After the beta › Offline, the page shows the las` | `› Settings › Account: offline › Planned › Offline, the page shows the las` | 1 |
| engineer | acct-settings-narrow | section | a pill | `gs › Account in a narrow window › After the beta › In a narrow window the category` | `gs › Account in a narrow window › Planned › In a narrow window the category` | 1 |
| engineer | acct-connect-workspace | section | a pill | `onnect this computer’s settings › After the beta › After the first sign-in on a co` | `onnect this computer’s settings › Planned › After the first sign-in on a co` | 1 |
| engineer | acct-connect-progress | section | a pill | `onnecting settings, in progress › After the beta › The first sync shows a small di` | `onnecting settings, in progress › Planned › The first sync shows a small di` | 1 |
| engineer | acct-connect-done | section | a pill | `› Account: settings connected › After the beta › The first sync of a local-only` | `› Account: settings connected › Planned › The first sync of a local-only` | 1 |
| engineer | acct-signin | section | a pill | `› Settings › Account: sign in › After the beta › The sign-in card inside Setting` | `› Settings › Account: sign in › Planned › The sign-in card inside Setting` | 1 |
| engineer | acct-signin-checking | section | a pill | `› Sign in: checking › After the beta › After Sign in the button shows` | `› Sign in: checking › Planned › After Sign in the button shows` | 1 |
| engineer | acct-signin-wrong-password | section | a pill | `ign in: wrong email or password › After the beta › One message for a wrong passwor` | `ign in: wrong email or password › Planned › One message for a wrong passwor` | 1 |
| engineer | acct-signin-invite-required | section | a pill | `ting an account needs an invite › After the beta › While sign-up is invite-only th` | `ting an account needs an invite › Planned › While sign-up is invite-only th` | 1 |
| engineer | acct-signin-network | section | a pill | `› Sign in: couldn’t reach Orbyn › After the beta › The check could not reach Orbyn` | `› Sign in: couldn’t reach Orbyn › Planned › The check could not reach Orbyn` | 1 |
| engineer | acct-signin-throttled | section | a pill | `› Sign in: too many attempts › After the beta › After too many tries in an hour` | `› Sign in: too many attempts › Planned › After too many tries in an hour` | 1 |
| engineer | acct-signin-narrow | section | a pill | `› Sign in in a narrow window › After the beta › In a narrow window the category` | `› Sign in in a narrow window › Planned › In a narrow window the category` | 1 |
| engineer | acct-signup-invite | section | a pill | `ount, invite code (step 1 of 5) › After the beta › Shown while sign-up is invite-o` | `ount, invite code (step 1 of 5) › Planned › Shown while sign-up is invite-o` | 1 |
| engineer | acct-signup-details | section | a pill | `te account: email (step 2 of 5) › After the beta › After an accepted code the form` | `te account: email (step 2 of 5) › Planned › After an accepted code the form` | 1 |
| engineer | acct-signup-password | section | a pill | `account: password (step 3 of 5) › After the beta › Step 3 of 5. The password comes` | `account: password (step 3 of 5) › Planned › Step 3 of 5. The password comes` | 1 |
| engineer | acct-signup-password-weak | section | a pill | `ate account: password too short › After the beta › A password under 12 characters` | `ate account: password too short › Planned › A password under 12 characters` | 1 |
| engineer | acct-signup-password-mismatch | section | a pill | `account: passwords don’t match › After the beta › If the two passwords differ, th` | `account: passwords don’t match › Planned › If the two passwords differ, th` | 1 |
| engineer | acct-signup-password-network | section | a pill | `e account: couldn’t reach Orbyn › After the beta › If Orbyn can’t be reached when` | `e account: couldn’t reach Orbyn › Planned › If Orbyn can’t be reached when` | 1 |
| engineer | acct-signup-check | section | a pill | `ng this device (a visible wait) › After the beta › When the server asks for proof` | `ng this device (a visible wait) › Planned › When the server asks for proof` | 1 |
| engineer | acct-signup-check-failed | section | a pill | `n’t finish checking this device › After the beta › If the check can’t complete the` | `n’t finish checking this device › Planned › If the check can’t complete the` | 1 |
| engineer | acct-signup-too-many | section | a pill | `eate account: too many attempts › After the beta › After too many tries in an hour` | `eate account: too many attempts › Planned › After too many tries in an hour` | 1 |
| engineer | acct-signup-email-code | section | a pill | `the emailed code (step 4 of 5) › After the beta › An emailed 8-character code in` | `the emailed code (step 4 of 5) › Planned › An emailed 8-character code in` | 1 |
| engineer | acct-signup-code-resent | section | a pill | `te account: a new code was sent › After the beta › After Send a new code the card` | `te account: a new code was sent › Planned › After Send a new code the card` | 1 |
| engineer | acct-signup-code-network | section | a pill | `nt: couldn’t reach Orbyn (code) › After the beta › If Orbyn can’t be reached when` | `nt: couldn’t reach Orbyn (code) › Planned › If Orbyn can’t be reached when` | 1 |
| engineer | acct-signup-code-wrong | section | a pill | `› Create account: wrong code › After the beta › A code that does not work turns` | `› Create account: wrong code › Planned › A code that does not work turns` | 1 |
| engineer | acct-signup-code-expired | section | a pill | `e didn’t work, 30 minutes later › After the beta › This is the same single failure` | `e didn’t work, 30 minutes later › Planned › This is the same single failure` | 1 |
| engineer | acct-signup-done | section | a pill | `ate account: done (step 5 of 5) › After the beta › The last step confirms the acco` | `ate account: done (step 5 of 5) › Planned › The last step confirms the acco` | 1 |
| engineer | acct-2fa-code | section | a pill | `› Sign in: two-factor code › After the beta › When the account has two-factor` | `› Sign in: two-factor code › Planned › When the account has two-factor` | 1 |
| engineer | acct-2fa-wrong | section | a pill | `Sign in: wrong two-factor code › After the beta › A wrong code turns the field re` | `Sign in: wrong two-factor code › Planned › A wrong code turns the field re` | 1 |
| engineer | acct-2fa-closed | section | a pill | `: closed after five wrong codes › After the beta › The closed state of acct-2fa-wr` | `: closed after five wrong codes › Planned › The closed state of acct-2fa-wr` | 1 |
| engineer | acct-2fa-recovery | section | a pill | `› Sign in: recovery code › After the beta › A recovery code replaces the au` | `› Sign in: recovery code › Planned › A recovery code replaces the au` | 1 |
| engineer | acct-2fa-recovery-wrong | section | a pill | `› Sign in: wrong recovery code › After the beta › A recovery code that isn’t acce` | `› Sign in: wrong recovery code › Planned › A recovery code that isn’t acce` | 1 |
| engineer | acct-device-waiting | section | a pill | `ew device: waiting for approval › After the beta › A new device asks a trusted dev` | `ew device: waiting for approval › Planned › A new device asks a trusted dev` | 1 |
| engineer | acct-device-enter-digits | section | a pill | `New device: type the six digits › After the beta › The trusted device has allowed` | `New device: type the six digits › Planned › The trusted device has allowed` | 1 |
| engineer | acct-device-check-failed | section | a pill | `ice: couldn’t check the request › After the beta › A failed check, not a closed ap` | `ice: couldn’t check the request › Planned › A failed check, not a closed ap` | 1 |
| engineer | acct-device-approved | section | a pill | `› New device: approved › After the beta › When the trusted device has all` | `› New device: approved › Planned › When the trusted device has all` | 1 |
| engineer | acct-device-denied | section | a pill | `New device: denied or cancelled › After the beta › If a trusted device says no, or` | `New device: denied or cancelled › Planned › If a trusted device says no, or` | 1 |
| engineer | acct-device-codes-mismatch | section | a pill | `evice: those digits don’t match › After the beta › Wrong digits do not close the r` | `evice: those digits don’t match › Planned › Wrong digits do not close the r` | 1 |
| engineer | acct-device-digits-locked | section | a pill | `› New device: too many tries › After the beta › When the tries run out the requ` | `› New device: too many tries › Planned › When the tries run out the requ` | 1 |
| engineer | acct-device-timeout | section | a pill | `New device: the request expired › After the beta › After ten minutes the request e` | `New device: the request expired › Planned › After ten minutes the request e` | 1 |
| engineer | acct-device-approve-prompt | section | a pill | `d device: approve a new sign-in › After the beta › A trusted device gets a dialog` | `d device: approve a new sign-in › Planned › A trusted device gets a dialog` | 1 |
| engineer | acct-device-approve-digits | section | a pill | `these digits on the new device › After the beta › After Allow the dialog shows si` | `these digits on the new device › Planned › After Allow the dialog shows si` | 1 |
| engineer | acct-password-form | section | a pill | `› Account › Password: change › After the beta › Planned: changing the password` | `› Account › Password: change › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-checking | section | a pill | `› Account › Password: checking › After the beta › Planned: changing the password` | `› Account › Password: checking › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-wrong | section | a pill | `assword: wrong current password › After the beta › Planned: changing the password` | `assword: wrong current password › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-weak | section | a pill | `› Account › Password: too short › After the beta › Planned: changing the password` | `› Account › Password: too short › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-mismatch | section | a pill | `Password: passwords don’t match › After the beta › Planned: changing the password` | `Password: passwords don’t match › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-error | section | a pill | `unt › Password: couldn’t change › After the beta › Planned: changing the password` | `unt › Password: couldn’t change › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-done | section | a pill | `› Account › Password: changed › After the beta › Planned: changing the password` | `› Account › Password: changed › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-too-new | section | a pill | `assword: this device is too new › After the beta › Planned: changing the password` | `assword: this device is too new › Planned › Planned: changing the password` | 1 |
| engineer | acct-password-other-device | section | a pill | `device after a password change › After the beta › Planned, with the rest of passw` | `device after a password change › Planned › Planned, with the rest of passw` | 1 |
| engineer | acct-reauth | section | a pill | `’s you: asking for the password › After the beta › Orbyn asks for your password ag` | `’s you: asking for the password › Planned › Orbyn asks for your password ag` | 1 |
| engineer | acct-reauth-checking | section | a pill | `› Confirm it’s you: checking › After the beta › After Confirm the button shows` | `› Confirm it’s you: checking › Planned › After Confirm the button shows` | 1 |
| engineer | acct-reauth-wrong-password | section | a pill | `onfirm it’s you: wrong password › After the beta › A wrong password is said under` | `onfirm it’s you: wrong password › Planned › A wrong password is said under` | 1 |
| engineer | acct-reauth-throttled | section | a pill | `irm it’s you: too many attempts › After the beta › After too many tries in an hour` | `irm it’s you: too many attempts › Planned › After too many tries in an hour` | 1 |
| engineer | acct-reauth-network | section | a pill | `it’s you: couldn’t reach Orbyn › After the beta › Confirm it’s you is a full netw` | `it’s you: couldn’t reach Orbyn › Planned › Confirm it’s you is a full netw` | 1 |
| engineer | acct-reauth-narrow | section | a pill | `irm it’s you in a narrow window › After the beta › In a narrow window the dialog k` | `irm it’s you in a narrow window › Planned › In a narrow window the dialog k` | 1 |
| engineer | acct-reauth-before-remove | section | a pill | `s you: before removing a device › After the beta › Pressing Remove device in devic` | `s you: before removing a device › Planned › Pressing Remove device in devic` | 1 |
| engineer | sync-line | section | a pill | `› Sync line: the sidebar footer › After the beta › Signed in, the bottom of the le` | `› Sync line: the sidebar footer › Planned › Signed in, the bottom of the le` | 1 |
| engineer | sync-popover | section | a pill | `› Sync popover: up to date › After the beta › The popover lists only the zone` | `› Sync popover: up to date › Planned › The popover lists only the zone` | 1 |
| engineer | sync-popover-offline | section | a pill | `› Sync popover: offline › After the beta › Offline, the popover says so an` | `› Sync popover: offline › Planned › Offline, the popover says so an` | 1 |
| engineer | sync-popover-failed | section | a pill | `› Sync popover: couldn’t sync › After the beta › Red appears only when the serve` | `› Sync popover: couldn’t sync › Planned › Red appears only when the serve` | 1 |
| engineer | sync-popover-not-connected | section | a pill | `› Sync popover: not connected › After the beta › The footer reads “Not connected` | `› Sync popover: not connected › Planned › The footer reads “Not connected` | 1 |
| engineer | sync-popover-sample-later | section | a pill | `Sync popover: sample for later › After the beta › A sample of the multi-row patte` | `Sync popover: sample for later › Planned › A sample of the multi-row patte` | 1 |
| engineer | sync-paused | section | a pill | `› Sync: paused by the person › After the beta › Paused is a choice, so it is ne` | `› Sync: paused by the person › Planned › Paused is a choice, so it is ne` | 1 |
| engineer | sync-paused-reason | section | a pill | `a reason other than the person › After the beta › When sync is paused by somethin` | `a reason other than the person › Planned › When sync is paused by somethin` | 1 |
| engineer | sync-paused-reason-deletion | section | a pill | `ync: paused, deletion scheduled › After the beta › Sync is paused for a reason tha` | `ync: paused, deletion scheduled › Planned › Sync is paused for a reason tha` | 1 |
| engineer | sync-paused-reason-protection | section | a pill | `paused, protection is changing › After the beta › Sync is paused for a reason tha` | `paused, protection is changing › Planned › Sync is paused for a reason tha` | 1 |
| engineer | sync-paused-reason-keybindings | section | a pill | `, keybindings file needs fixing › After the beta › Sync is paused for a reason tha` | `, keybindings file needs fixing › Planned › Sync is paused for a reason tha` | 1 |
| engineer | sync-paused-reason-unknown | section | a pill | `› Sync: paused, unknown reason › After the beta › Sync is paused for a reason tha` | `› Sync: paused, unknown reason › Planned › Sync is paused for a reason tha` | 1 |
| engineer | sync-conflict | section | a pill | `› Sync: changed on two devices › After the beta › The Engine merges settings one` | `› Sync: changed on two devices › Planned › The Engine merges settings one` | 1 |
| engineer | sync-conflict-resolved | section | a pill | `› Sync: conflict reviewed › After the beta › After “Use the other value”, th` | `› Sync: conflict reviewed › Planned › After “Use the other value”, th` | 1 |
| engineer | sync-first-sync | section | a pill | `› Sync: the first sync › After the beta › Right after connecting a local-` | `› Sync: the first sync › Planned › Right after connecting a local-` | 1 |
| engineer | sync-line-narrow | section | a pill | `› Sync line: narrow window › After the beta › Below the width where the left` | `› Sync line: narrow window › Planned › Below the width where the left` | 1 |
| engineer | devices-list | section | a pill | `› Account › Devices › After the beta › Each trusted device shows the n` | `› Account › Devices › Planned › Each trusted device shows the n` | 1 |
| engineer | devices-list-windows | section | a pill | `› Account › Devices: on Windows › After the beta › The same list as devices-list w` | `› Account › Devices: on Windows › Planned › The same list as devices-list w` | 1 |
| engineer | devices-waiting-approval | section | a pill | `: a device waiting for approval › After the beta › A device that asked to sign in` | `: a device waiting for approval › Planned › A device that asked to sign in` | 1 |
| engineer | devices-empty | section | a pill | `unt › Devices: only this device › After the beta › With no other device the list s` | `unt › Devices: only this device › Planned › With no other device the list s` | 1 |
| engineer | devices-loading | section | a pill | `› Account › Devices: loading › After the beta › Labels stay and rows load; the` | `› Account › Devices: loading › Planned › Labels stay and rows load; the` | 1 |
| engineer | devices-error | section | a pill | `ccount › Devices: couldn’t load › After the beta › If the list can’t be read the p` | `ccount › Devices: couldn’t load › Planned › If the list can’t be read the p` | 1 |
| engineer | devices-narrow | section | a pill | `nt › Devices in a narrow window › After the beta › In a narrow window each device` | `nt › Devices in a narrow window › Planned › In a narrow window each device` | 1 |
| engineer | devices-rename | section | a pill | `ices: rename a device › Planned › After the beta › Rename turns the name into a fi` | `ices: rename a device › Planned › Planned › Rename turns the name into a fi` | 1 |
| engineer | devices-remove-confirm | section | a pill | `unt › Devices: remove Mac mini? › After the beta › Remove asks once and says what` | `unt › Devices: remove Mac mini? › Planned › Remove asks once and says what` | 1 |
| engineer | devices-removed | section | a pill | `› Account › Devices: removed › After the beta › After removing, the row leaves` | `› Account › Devices: removed › Planned › After removing, the row leaves` | 1 |
| engineer | devices-remove-too-new | section | a pill | `ce is too new to remove devices › After the beta › A device trusted less than an h` | `ce is too new to remove devices › Planned › A device trusted less than an h` | 1 |
| engineer | devices-this-device-detail | section | a pill | `Devices: this device › Planned › After the beta › This device’s own page: its nam` | `Devices: this device › Planned › Planned › This device’s own page: its nam` | 1 |
| engineer | signout-confirm | section | a pill | `unt: sign out of this computer? › After the beta › Sign out asks once and says wha` | `unt: sign out of this computer? › Planned › Sign out asks once and says wha` | 1 |
| engineer | signout-everywhere | section | a pill | `› Account: sign out everywhere? › After the beta › Sign out everywhere ends every` | `› Account: sign out everywhere? › Planned › Sign out everywhere ends every` | 1 |
| engineer | acct-reauth-before-signout-everywhere | section | a pill | `: before signing out everywhere › After the beta › Pressing Sign out everywhere as` | `: before signing out everywhere › Planned › Pressing Sign out everywhere as` | 1 |
| engineer | signout-everywhere-blocked | section | a pill | `off while deletion is scheduled › After the beta › While an account is waiting to` | `off while deletion is scheduled › Planned › While an account is waiting to` | 1 |
| engineer | signout-everywhere-done | section | a pill | `Account: signed out everywhere › After the beta › After Sign out everywhere the a` | `Account: signed out everywhere › Planned › After Sign out everywhere the a` | 1 |
| engineer | acct-reauth-before-delete-account | section | a pill | `ou: before deleting the account › After the beta › Delete account asks for the pas` | `ou: before deleting the account › Planned › Delete account asks for the pas` | 1 |
| engineer | signout-offline | section | a pill | `Account: sign out while offline › After the beta › Signing out needs no connection` | `Account: sign out while offline › Planned › Signing out needs no connection` | 1 |
| engineer | signout-with-unsynced | section | a pill | `ith changes that haven’t synced › After the beta › If settings changes haven’t syn` | `ith changes that haven’t synced › Planned › If settings changes haven’t syn` | 1 |
| engineer | signout-syncing | section | a pill | `unt: signing out, syncing first › After the beta › When there are changes that hav` | `unt: signing out, syncing first › Planned › When there are changes that hav` | 1 |
| engineer | signout-sync-failed | section | a pill | `idn’t finish before signing out › After the beta › When nothing goes out within 15` | `idn’t finish before signing out › Planned › When nothing goes out within 15` | 1 |
| engineer | signout-failed | section | a pill | `ount: signing out didn’t finish › After the beta › When signing out itself fails t` | `ount: signing out didn’t finish › Planned › When signing out itself fails t` | 1 |
| engineer | signout-done | section | a pill | `› Account: signed out › After the beta › After signing out the Account p` | `› Account: signed out › Planned › After signing out the Account p` | 1 |
| engineer | signout-other-device-removed | section | a pill | `s removed or its sessions ended › After the beta › The Engine answers “this device` | `s removed or its sessions ended › Planned › The Engine answers “this device` | 1 |
| engineer | connect-planner | section | a pill | `› Connect Orbyn Planner › After the beta › The connected-app consent, shar` | `› Connect Orbyn Planner › Planned › The connected-app consent, shar` | 1 |
| engineer | pair-phone | section | a pill | `› Remote access and pairing › After the beta › Pair a phone to follow threads` | `› Remote access and pairing › Planned › Pair a phone to follow threads` | 1 |
| engineer | phone | section | a pill | `› On a phone › After the beta › A paired phone lists the thread` | `› On a phone › Planned › A paired phone lists the thread` | 1 |
| engineer | logo-cards | section | a pill | `n update and pull request cards › After the beta › Where the mark appears on cards` | `n update and pull request cards › Planned › Where the mark appears on cards` | 1 |
| crew | crew-decisions | body | b prose | `udge are Planned, and Reassign is After the beta. › › Budget: › the person sets it` | `udge are Planned, and Reassign is Planned. › › Budget: › the person sets it` | 1 |
| crew | flow-all | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-all | body | a title | `laude · 8 of 31 tasks › Pause crewAfter the beta` | `laude · 8 of 31 tasks › Pause crewPlanned` | 1 |
| crew | flow-all | body | a pill | `de · 8 of 31 tasks › Pause crew › After the beta › Stop crew ›` | `de · 8 of 31 tasks › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-all | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-all | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-task | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-task | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-task | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-task | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-task | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-task | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-task | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-task-loop | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-task-loop | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-task-loop | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-task-loop | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-task-loop | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-task-loop | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-task-loop | body | a pill | `direct › Round 2 › Add reviewer › After the beta › Round 2 ›` | `direct › Round 2 › Add reviewer › Planned › Round 2 ›` | 1 |
| crew | flow-check-failed | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-check-failed | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-check-failed | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-check-failed | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-check-failed | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-check-failed | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-check-failed | body | a pill | `direct › Round 2 › Add reviewer › After the beta › Round 2 ›` | `direct › Round 2 › Add reviewer › Planned › Round 2 ›` | 1 |
| crew | flow-artifact-diff | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-artifact-diff | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-artifact-diff | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-artifact-diff | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-artifact-diff | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-artifact-diff | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-artifact-diff | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-artifacts | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-artifacts | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-artifacts | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-artifacts | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-artifacts | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-gates | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-gates | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-gates | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-gates | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-gates | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-replay | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-replay | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-replay | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-replay | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-replay | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-replay | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-replay | body | a pill | `41:06 › Planned › Add reviewer › After the beta › Round 1 ›` | `41:06 › Planned › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-running | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-running | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-running | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-running | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-running | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-running | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-running | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-lanes-many | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-lanes-many | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-lanes-many | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-lanes-many | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-lanes-many | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-lanes-many | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-lanes-many | body | a pill | `irect › 11 lanes › Add reviewer › After the beta › Round 1 ›` | `irect › 11 lanes › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-long-loop | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-long-loop | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-long-loop | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-long-loop | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-long-loop | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-long-loop | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-long-loop | body | a pill | `direct › Round 7 › Add reviewer › After the beta › Round 1 › Rounds › 1 to 5 · 4 f` | `direct › Round 7 › Add reviewer › Planned › Round 1 › Rounds › 1 to 5 · 4 f` | 1 |
| crew | flow-skipped | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-skipped | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-skipped | body | a title | `e login docs · 5 runs › Pause crewAfter the beta` | `e login docs · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-skipped | body | a pill | `ogin docs · 5 runs › Pause crew › After the beta › Stop crew ›` | `ogin docs · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-skipped | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-skipped | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-skipped | body | a pill | `e the login docs › Add reviewer › After the beta › Round 1 ›` | `e the login docs › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-offline | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-offline | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-offline | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-offline | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-offline | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-offline | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-offline | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-pr-review | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | flow-pr-review | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-pr-review | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-pr-review | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-pr-review | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-pr-review | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-pr-review | body | a pill | `R #482 › Planned › Add reviewer › After the beta › Round 1 ›` | `R #482 › Planned › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-you-ready | description | b prose | `r, which adds a reviewer lane, is After the beta. The You node reads Waiting, and` | `r, which adds a reviewer lane, is Planned. The You node reads Waiting, and` | 1 |
| crew | flow-you-ready | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-you-ready | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-you-ready | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-you-ready | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-you-ready | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-you-ready | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-you-rule | description | b prose | `r, which adds a reviewer lane, is After the beta. The You node reads Waiting, and` | `r, which adds a reviewer lane, is Planned. The You node reads Waiting, and` | 1 |
| crew | flow-you-rule | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-you-rule | body | a title | `e login docs · 5 runs › Pause crewAfter the beta` | `e login docs · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-you-rule | body | a pill | `ogin docs · 5 runs › Pause crew › After the beta › Stop crew ›` | `ogin docs · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-you-rule | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-you-rule | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-you-rule | body | a pill | `e the login docs › Add reviewer › After the beta › Round 1 ›` | `e the login docs › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-you-blocked | description | b prose | `r, which adds a reviewer lane, is After the beta. The Review button, where the app` | `r, which adds a reviewer lane, is Planned. The Review button, where the app` | 1 |
| crew | flow-you-blocked | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-you-blocked | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-you-blocked | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-you-blocked | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-you-blocked | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-you-blocked | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-you-blocked | body | a pill | `d the task back. › Add reviewer › After the beta › Send back to Build ›` | `d the task back. › Add reviewer › Planned › Send back to Build ›` | 1 |
| crew | flow-you-waiting-on | description | b prose | `r, which adds a reviewer lane, is After the beta. The Review button is drawn disab` | `r, which adds a reviewer lane, is Planned. The Review button is drawn disab` | 1 |
| crew | flow-you-waiting-on | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-you-waiting-on | body | a title | `signing key · 5 runs › Pause crewAfter the beta` | `signing key · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-you-waiting-on | body | a pill | `gning key · 5 runs › Pause crew › After the beta › Stop crew ›` | `gning key · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-you-waiting-on | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-you-waiting-on | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-you-waiting-on | body | a pill | `the signing key › Add reviewer › After the beta › Round 1 ›` | `the signing key › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-you-off | description | b prose | `r, which adds a reviewer lane, is After the beta. The Review button is drawn disab` | `r, which adds a reviewer lane, is Planned. The Review button is drawn disab` | 1 |
| crew | flow-you-off | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-you-off | body | a title | `e login docs · 5 runs › Pause crewAfter the beta` | `e login docs · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-you-off | body | a pill | `ogin docs · 5 runs › Pause crew › After the beta › Stop crew ›` | `ogin docs · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-you-off | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-you-off | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-you-off | body | a pill | `e the login docs › Add reviewer › After the beta › Round 1 ›` | `e the login docs › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-artifact-pruned | description | b prose | `r, which adds a reviewer lane, is After the beta. Re-run the check is one of the b` | `r, which adds a reviewer lane, is Planned. Re-run the check is one of the b` | 1 |
| crew | flow-artifact-pruned | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-artifact-pruned | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | flow-artifact-pruned | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-artifact-pruned | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-artifact-pruned | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-artifact-pruned | body | a pill | `ay · 41 days ago › Add reviewer › After the beta › Round 1 ›` | `ay · 41 days ago › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | flow-empty-tasks | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-empty-tasks | body | a title | `direct crew · 0 tasks › Pause crewAfter the beta` | `direct crew · 0 tasks › Pause crewPlanned` | 1 |
| crew | flow-empty-tasks | body | a pill | `ect crew · 0 tasks › Pause crew › After the beta › Stop crew ›` | `ect crew · 0 tasks › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-empty-tasks | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-empty-tasks | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-empty-filter | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-empty-filter | body | a title | `irect crew · 31 tasks › Pause crewAfter the beta` | `irect crew · 31 tasks › Pause crewPlanned` | 1 |
| crew | flow-empty-filter | body | a pill | `ct crew · 31 tasks › Pause crew › After the beta › Stop crew ›` | `ct crew · 31 tasks › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-empty-filter | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-empty-filter | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-truncated | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-truncated | body | a title | `rect crew · 500 tasks › Pause crewAfter the beta` | `rect crew · 500 tasks › Pause crewPlanned` | 1 |
| crew | flow-truncated | body | a pill | `t crew · 500 tasks › Pause crew › After the beta › Stop crew ›` | `t crew · 500 tasks › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-truncated | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-truncated | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | flow-task-404 | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | flow-task-404 | body | a title | `irect crew · 31 tasks › Pause crewAfter the beta` | `irect crew · 31 tasks › Pause crewPlanned` | 1 |
| crew | flow-task-404 | body | a pill | `ct crew · 31 tasks › Pause crew › After the beta › Stop crew ›` | `ct crew · 31 tasks › Pause crew › Planned › Stop crew ›` | 1 |
| crew | flow-task-404 | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | flow-task-404 | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-anatomy | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-anatomy | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-anatomy | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-anatomy | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-anatomy | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-security | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-security | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-security | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-security | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-security | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-finding-states | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-finding-states | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-finding-states | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-finding-states | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-finding-states | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-finding | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-finding | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-finding | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-finding | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-finding | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-add | title | b prose | `Add a reviewer (After the beta)` | `Add a reviewer (Planned)` | 1 |
| crew | lane-add | description | b prose | `when. There is no limit on lanes. After the beta: adding a reviewer lane is target` | `when. There is no limit on lanes. Planned: adding a reviewer lane is target` | 1 |
| crew | lane-add | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-add | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-add | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-add | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-add | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-add | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | lane-add | body | a pill | `hat it carries › Add a reviewer › After the beta › A lane is its own run: it revie` | `hat it carries › Add a reviewer › Planned › A lane is its own run: it revie` | 1 |
| crew | lane-after-pass | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | lane-after-pass | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-after-pass | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-after-pass | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-after-pass | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-after-pass | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-after-pass | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 › You added Accessibili` | `he auth redirect › Add reviewer › Planned › Round 1 › You added Accessibili` | 1 |
| crew | lane-rules | description | b prose | `r, which adds a reviewer lane, is After the beta. Pause crew and Stop crew are mar` | `r, which adds a reviewer lane, is Planned. Pause crew and Stop crew are mar` | 1 |
| crew | lane-rules | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-rules | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-rules | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-rules | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-rules | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-rules | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | lane-locked | description | b prose | `r, which adds a reviewer lane, is After the beta. Add another Security lane is` | `r, which adds a reviewer lane, is Planned. Add another Security lane is` | 1 |
| crew | lane-locked | description | b prose | `. Add another Security lane is After the beta. The wide graph is Planned: in th` | `. Add another Security lane is Planned. The wide graph is Planned: in th` | 1 |
| crew | lane-locked | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-locked | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-locked | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-locked | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-locked | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-locked | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | lane-locked | body | a pill | `lane › Add another Security lane: After the beta ›` | `lane › Add another Security lane: Planned ›` | 1 |
| crew | lane-same-engine | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | lane-same-engine | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-same-engine | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-same-engine | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-same-engine | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-same-engine | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-same-engine | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | lane-same-engine | body | a pill | `Security lane on another engine › After the beta › Open the run ›` | `Security lane on another engine › Planned › Open the run ›` | 1 |
| crew | lane-same-engine-full | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | lane-same-engine-full | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | lane-same-engine-full | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | lane-same-engine-full | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | lane-same-engine-full | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | lane-same-engine-full | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | lane-same-engine-full | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | crew-map-list | description | b prose | `se the Board card”, the rest say “After the beta”. Open on Board (beside Close, fo` | `se the Board card”, the rest say “Planned”. Open on Board (beside Close, fo` | 1 |
| crew | crew-map-list | body | a pill | `failed › +3 more › Open thread › After the beta › Cancel › Use the Board card › R` | `failed › +3 more › Open thread › Planned › Cancel › Use the Board card › R` | 1 |
| crew | crew-map-list | body | a pill | `he Board card › Reassign engine › After the beta › Message into a lane ›` | `he Board card › Reassign engine › Planned › Message into a lane ›` | 1 |
| crew | crew-map-list | body | a pill | `› Message into a lane › After the beta › Add reviewer lane ›` | `› Message into a lane › Planned › Add reviewer lane ›` | 1 |
| crew | crew-map-list | body | a pill | `› Add reviewer lane › After the beta › Propose a check ›` | `› Add reviewer lane › Planned › Propose a check ›` | 1 |
| crew | crew-map-list | body | a pill | `› Propose a check › After the beta ›` | `› Propose a check › Planned ›` | 1 |
| crew | crew-node-states | description | b prose | `udge are Planned, and Reassign is After the beta). An engine whose status is Broke` | `udge are Planned, and Reassign is Planned). An engine whose status is Broke` | 1 |
| crew | crew-node-states | description | b prose | `gine silently. Reassign engine is After the beta; Cancel and Re-run checks on a no` | `gine silently. Reassign engine is Planned; Cancel and Re-run checks on a no` | 1 |
| crew | crew-node-states | description | b prose | `Answer and Reassign engine: Open (After the beta; a member’s detail has Open on Bo` | `Answer and Reassign engine: Open (Planned; a member’s detail has Open on Bo` | 1 |
| crew | crew-node-states | body | a pill | `test.ts › Answer › Open › Answer: After the beta › Open:` | `test.ts › Answer › Open › Answer: Planned › Open:` | 1 |
| crew | crew-node-states | body | a title | `› After the betaOpen:` | `› PlannedOpen:` | 1 |
| crew | crew-node-states | body | a pill | `› Open: After the beta › Passed › codex › Passed › GPT` | `› Open: Planned › Passed › codex › Passed › GPT` | 1 |
| crew | crew-node-states | body | a pill | `eassign engine › Reassign engine: After the beta › Open log: Planned › Quiet › cod` | `eassign engine › Reassign engine: Planned › Open log: Planned › Quiet › cod` | 1 |
| crew | crew-node-states | body | a pill | `engine › Retry › Reassign engine: After the beta › Retry: Planned › Engine status:` | `engine › Retry › Reassign engine: Planned › Retry: Planned › Engine status:` | 1 |
| crew | crew-node-states | body | a pill | `eassign engine › Reassign engine: After the beta › Sign in to codex: Planned › Sub` | `eassign engine › Reassign engine: Planned › Sign in to codex: Planned › Sub` | 1 |
| crew | crew-map-problems | description | b prose | `lease frames). Reassign engine is After the beta. The drawn tree is Planned: the b` | `lease frames). Reassign engine is Planned. The drawn tree is Planned: the b` | 1 |
| crew | crew-map-problems | body | a pill | `ed › Open log › Reassign engine › After the beta ›` | `ed › Open log › Reassign engine › Planned ›` | 1 |
| crew | crew-map-offline | description | b prose | `in the banner and on the card, is After the beta. The drawn tree is Planned: the b` | `in the banner and on the card, is Planned. The drawn tree is Planned: the b` | 1 |
| crew | crew-map-offline | body | a pill | `tons: Planned › Reassign engine › After the beta › Open codex settings ›` | `tons: Planned › Reassign engine › Planned › Open codex settings ›` | 1 |
| crew | crew-map-signedout | description | b prose | `in the banner and on the card, is After the beta. The drawn tree is Planned: the b` | `in the banner and on the card, is Planned. The drawn tree is Planned: the b` | 1 |
| crew | crew-map-signedout | body | a pill | `n in to codex › Reassign engine › After the beta ›` | `n in to codex › Reassign engine › Planned ›` | 1 |
| crew | crew-map-selected | description | b prose | `ewer lane and Propose a check are After the beta, in the ⋯ menu (crew-map-list). T` | `ewer lane and Propose a check are Planned, in the ⋯ menu (crew-map-list). T` | 1 |
| crew | crew-map-selected | body | a title | `run checks › Use the Board card › After the beta ›` | `run checks › Use the Board card › Planned ›` | 2 |
| crew | crew-node-stuck | description | b prose | `ancel of its own) and Reassign is After the beta. Nudge is Planned: the app draws` | `ancel of its own) and Reassign is Planned. Nudge is Planned: the app draws` | 1 |
| crew | crew-node-stuck | body | a pill | `l: Use the Board card › Reassign: After the beta ›` | `l: Use the Board card › Reassign: Planned ›` | 1 |
| crew | crew-board | description | b prose | `question and dragging a card are After the beta. A task that needs you shows its` | `question and dragging a card are Planned. A task that needs you shows its` | 1 |
| crew | crew-card | description | b prose | `hips”; Reassign and Add check are After the beta.` | `hips”; Reassign and Add check are Planned.` | 1 |
| crew | crew-card | body | a pill | `d check and Reassign engine are › After the beta › . A card that needs you shows i` | `d check and Reassign engine are › Planned › . A card that needs you shows i` | 1 |
| crew | crew-card | body | b prose | `th no Answer button (answering is After the beta). They show on hover and keyboard` | `th no Answer button (answering is Planned). They show on hover and keyboard` | 1 |
| crew | crew-card-reassign | title | b prose | `Reassign engine (After the beta)` | `Reassign engine (Planned)` | 1 |
| crew | crew-card-reassign | description | b prose | `onfirms per engine when building. After the beta: Reassign is target design, and t` | `onfirms per engine when building. Planned: Reassign is target design, and t` | 1 |
| crew | crew-card-reassign | description | b prose | `card menu entry that opens it is After the beta too.` | `card menu entry that opens it is Planned too.` | 1 |
| crew | crew-card-reassign | body | a pill | `ign “Update the login docs” to… › After the beta › codex · GPT-5.5 › Current choic` | `ign “Update the login docs” to… › Planned › codex · GPT-5.5 › Current choic` | 1 |
| crew | crew-write-remote | description | b prose | `uns on.” The other menu items are After the beta, as everywhere.` | `uns on.” The other menu items are Planned, as everywhere.` | 1 |
| crew | crew-write-remote | body | a pill | `er computer › Reassign engine › › After the beta › Message into a lane › ›` | `er computer › Reassign engine › › Planned › Message into a lane › ›` | 1 |
| crew | crew-write-remote | body | a pill | `› Message into a lane › › After the beta › Add reviewer lane › ›` | `› Message into a lane › › Planned › Add reviewer lane › ›` | 1 |
| crew | crew-write-remote | body | a pill | `› Add reviewer lane › › After the beta › Propose a check › ›` | `› Add reviewer lane › › Planned › Propose a check › ›` | 1 |
| crew | crew-write-remote | body | a pill | `› Propose a check › › After the beta ›` | `› Propose a check › › Planned ›` | 1 |
| crew | crew-card-addcheck | title | b prose | `Add a check (After the beta)` | `Add a check (Planned)` | 1 |
| crew | crew-card-addcheck | description | b prose | `nd, a command and what to expect. After the beta: proposing a check from a card is` | `nd, a command and what to expect. Planned: proposing a check from a card is` | 1 |
| crew | crew-card-addcheck | body | a pill | `opped · Cancelled › Add a check › After the beta › Checks run in the worker’s work` | `opped · Cancelled › Add a check › Planned › Checks run in the worker’s work` | 1 |
| crew | crew-card-answer | title | b prose | `Answer from the card (After the beta)` | `Answer from the card (Planned)` | 1 |
| crew | crew-card-answer | description | b prose | `codex, next turn for ACP engines. After the beta: answering a worker’s question is` | `codex, next turn for ACP engines. Planned: answering a worker’s question is` | 1 |
| crew | crew-card-answer | body | a pill | `ped · Cancelled › opencode asks › After the beta › “Which target wins when both ne` | `ped · Cancelled › opencode asks › Planned › “Which target wins when both ne` | 1 |
| crew | crew-board-drag | title | b prose | `Taskboard, dragging a card (After the beta)` | `Taskboard, dragging a card (Planned)` | 1 |
| crew | crew-board-drag | description | b prose | `After the beta: a person will be able to drag a` | `Planned: a person will be able to drag a` | 1 |
| crew | crew-board-drag | body | a pill | `ssed › Drop to cancel this task › After the beta › Stopped · Cancelled ›` | `ssed › Drop to cancel this task › Planned › Stopped · Cancelled ›` | 1 |
| crew | crew-board-moved | title | b prose | `Taskboard, a card has just moved (After the beta)` | `Taskboard, a card has just moved (Planned)` | 1 |
| crew | crew-board-moved | description | b prose | `The motion is on the Motion page. After the beta: the live move and the outline ar` | `The motion is on the Motion page. Planned: the live move and the outline ar` | 1 |
| crew | crew-board-moved | body | a pill | `.com › codex › GPT-5.5 · Medium › After the beta › auth/*.test.ts › Needs you › 1` | `.com › codex › GPT-5.5 · Medium › Planned › auth/*.test.ts › Needs you › 1` | 1 |
| crew | crew-board-narrow-panel | description | b prose | `ips”); Reassign and Add check are After the beta. A task that needs you shows its` | `ips”); Reassign and Add check are Planned. A task that needs you shows its` | 1 |
| crew | join-command | description | b prose | `no such button yet. The dialog is After the beta: L0 join is not built, so the tok` | `no such button yet. The dialog is Planned: L0 join is not built, so the tok` | 1 |
| crew | join-command | body | a title | `Copy this command into the harnessAfter the beta` | `Copy this command into the harnessPlanned` | 1 |
| crew | join-command | body | a pill | `y this command into the harness › After the beta › Run it where the harness runs.` | `y this command into the harness › Planned › Run it where the harness runs.` | 1 |
| crew | join-waiting | description | b prose | `no such button yet. The dialog is After the beta: L0 join is not built, so the tok` | `no such button yet. The dialog is Planned: L0 join is not built, so the tok` | 1 |
| crew | join-waiting | body | a title | `Waiting for “Aider in my terminal”After the beta` | `Waiting for “Aider in my terminal”Planned` | 1 |
| crew | join-waiting | body | a pill | `ting for “Aider in my terminal” › After the beta › Nothing has connected yet. This` | `ting for “Aider in my terminal” › Planned › Nothing has connected yet. This` | 1 |
| crew | join-revoke | description | b prose | `no such button yet. The dialog is After the beta: L0 join is not built, so the tok` | `no such button yet. The dialog is Planned: L0 join is not built, so the tok` | 1 |
| crew | join-revoke | body | a title | `d › Revoke “Aider in my terminal”?After the beta` | `d › Revoke “Aider in my terminal”?Planned` | 1 |
| crew | join-revoke | body | a pill | `Revoke “Aider in my terminal”? › After the beta › Its token stops working now and` | `Revoke “Aider in my terminal”? › Planned › Its token stops working now and` | 1 |
| crew | join-expired | description | b prose | `no such button yet. The dialog is After the beta: L0 join is not built, so the tok` | `no such button yet. The dialog is Planned: L0 join is not built, so the tok` | 1 |
| crew | join-expired | body | a title | `t prompt › This join token expiredAfter the beta` | `t prompt › This join token expiredPlanned` | 1 |
| crew | join-expired | body | a pill | `rompt › This join token expired › After the beta › “Old laptop harness” tried to j` | `rompt › This join token expired › Planned › “Old laptop harness” tried to j` | 1 |
| crew | join-revoked | description | b prose | `hing failed. Reassign its task is After the beta. Revoking a member is Planned: no` | `hing failed. Reassign its task is Planned. Revoking a member is Planned: no` | 1 |
| crew | join-revoked | body | a pill | `. › Planned › Reassign its task › After the beta ›` | `. › Planned › Reassign its task › Planned ›` | 1 |
| crew | lanes-message | title | b prose | `One message, in full (After the beta)` | `One message, in full (Planned)` | 1 |
| crew | lanes-message | description | b prose | `way conversation stops by itself. After the beta: sending a message into a lane yo` | `way conversation stops by itself. Planned: sending a message into a lane yo` | 1 |
| crew | lanes-message | body | a pill | `ivers disagree › Message · live › After the beta › 14:12 › claude → codex › a fact` | `ivers disagree › Message · live › Planned › 14:12 › claude → codex › a fact` | 1 |
| crew | needsyou-inbox | description | b prose | `a worker’s question (Answer 3) is After the beta. Engines are named by their id (c` | `a worker’s question (Answer 3) is Planned. Engines are named by their id (c` | 1 |
| crew | needsyou-inbox | body | a pill | `all three together. › Answer 3 › After the beta › Open thread › 4 › Main broke an` | `all three together. › Answer 3 › Planned › Open thread › 4 › Main broke an` | 1 |
| crew | needsyou-inbox-off | description | b prose | `a worker’s question (Answer 3) is After the beta. In the app the inbox’s Approve o` | `a worker’s question (Answer 3) is Planned. In the app the inbox’s Approve o` | 1 |
| crew | needsyou-inbox-off | body | a pill | `all three together. › Answer 3 › After the beta › Open thread › 4 › Review “Use n` | `all three together. › Answer 3 › Planned › Open thread › 4 › Review “Use n` | 1 |
| crew | needsyou-batch | description | b prose | `a worker’s question (Answer 3) is After the beta.` | `a worker’s question (Answer 3) is Planned.` | 1 |
| crew | needsyou-batch | body | a pill | `all three together. › Answer 3 › After the beta › Open thread › 4 › Main broke an` | `all three together. › Answer 3 › Planned › Open thread › 4 › Main broke an` | 1 |
| crew | needsyou-batch | body | a pill | `estions from opencode › Preview › After the beta › opencode asked these over 9 min` | `estions from opencode › Preview › Planned › opencode asked these over 9 min` | 1 |
| crew | needsyou-approval | description | b prose | `r this crew” has no route yet and comes after the beta. Answering a worker’s question (A` | `r this crew” has no route yet and is Planned. Answering a worker’s question (A` | 1 |
| crew | needsyou-approval | description | b prose | `a worker’s question (Answer 3) is After the beta. In the app the inbox’s Approve o` | `a worker’s question (Answer 3) is Planned. In the app the inbox’s Approve o` | 1 |
| crew | needsyou-approval | body | a pill | `all three together. › Answer 3 › After the beta › Open thread › 4 › Review “Use n` | `all three together. › Answer 3 › Planned › Open thread › 4 › Review “Use n` | 1 |
| crew | needsyou-conflict | description | b prose | `a worker’s question (Answer 3) is After the beta.` | `a worker’s question (Answer 3) is Planned.` | 1 |
| crew | needsyou-conflict | body | a pill | `all three together. › Answer 3 › After the beta › Open thread › 4 › Main broke an` | `all three together. › Answer 3 › Planned › Open thread › 4 › Main broke an` | 1 |
| crew | needsyou-background | description | b prose | `pt on this device; their triggers come after the beta. A background run carries no risk` | `pt on this device; their triggers are Planned. A background run carries no risk` | 1 |
| crew | needsyou-source-error | description | b prose | `a worker’s question (Answer 3) is After the beta.` | `a worker’s question (Answer 3) is Planned.` | 1 |
| crew | needsyou-source-error | body | a pill | `all three together. › Answer 3 › After the beta › 2 › Main broke and the cause is` | `all three together. › Answer 3 › Planned › 2 › Main broke and the cause is` | 1 |
| crew | needsyou-narrow-panel | description | b prose | `a worker’s question (Answer 3) is After the beta. In the app the inbox’s Approve o` | `a worker’s question (Answer 3) is Planned. In the app the inbox’s Approve o` | 1 |
| crew | needsyou-narrow-panel | body | a pill | `encode · DeepSeek V4 › Answer 3 › After the beta ›` | `encode · DeepSeek V4 › Answer 3 › Planned ›` | 1 |
| crew | join-used | description | b prose | `no such button yet. The dialog is After the beta: L0 join is not built, so the tok` | `no such button yet. The dialog is Planned: L0 join is not built, so the tok` | 1 |
| crew | join-used | body | a title | `› This join token was already usedAfter the beta` | `› This join token was already usedPlanned` | 1 |
| crew | join-used | body | a pill | `his join token was already used › After the beta › A harness tried to join at 14:1` | `his join token was already used › Planned › A harness tried to join at 14:1` | 1 |
| crew | join-command-other | description | b prose | `no such button yet. The dialog is After the beta: L0 join is not built, so the tok` | `no such button yet. The dialog is Planned: L0 join is not built, so the tok` | 1 |
| crew | join-command-other | body | a title | `is into the harness’s MCP settingsAfter the beta` | `is into the harness’s MCP settingsPlanned` | 1 |
| crew | join-command-other | body | a pill | `into the harness’s MCP settings › After the beta › For a harness that isn’t listed` | `into the harness’s MCP settings › Planned › For a harness that isn’t listed` | 1 |
| crew | report-add-check | title | b prose | `Add a check, any kind, any time (After the beta)` | `Add a check, any kind, any time (Planned)` | 1 |
| crew | report-add-check | description | b prose | `n add one before or after a pass. After the beta: proposing a check from the repor` | `n add one before or after a pass. Planned: proposing a check from the repor` | 1 |
| crew | report-add-check | body | a pill | `your decision do. › Add a check › After the beta › Checks run in the worker’s work` | `your decision do. › Add a check › Planned › Checks run in the worker’s work` | 1 |
| crew | disagree-card | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | disagree-card | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | disagree-card | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | disagree-card | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | disagree-card | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | disagree-tiebreak | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | disagree-tiebreak | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | disagree-tiebreak | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | disagree-tiebreak | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | disagree-tiebreak | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | disagree-resolved | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | disagree-resolved | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | disagree-resolved | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | disagree-resolved | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | disagree-resolved | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | disagree-you | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | disagree-you | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | disagree-you | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | disagree-you | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | disagree-you | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | disagree-history | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | disagree-history | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | disagree-history | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | disagree-history | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | disagree-history | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-menu | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | fork-menu | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-menu | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | fork-menu | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-menu | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-menu | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-menu | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | fork-compare | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-compare | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | fork-compare | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-compare | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-compare | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-few | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-few | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | fork-few | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-few | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-few | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-rate | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-rate | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | fork-rate | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-rate | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-rate | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-running | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | fork-running | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-running | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | fork-running | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-running | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-running | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-running | body | a pill | `Planned › Add reviewer › After the beta › Round 1 ›` | `Planned › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | fork-picked | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-picked | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | fork-picked | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-picked | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-picked | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-inconclusive | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-inconclusive | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | fork-inconclusive | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-inconclusive | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-inconclusive | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-offline | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | fork-offline | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | fork-offline | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | fork-offline | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | fork-offline | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | fork-offline | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | fork-offline | body | a pill | `Planned › Add reviewer › After the beta › Round 1 ›` | `Planned › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | risk-reasons | description | b prose | `the autonomy-by-area feature: it comes after the beta and is not an input to the tier i` | `the autonomy-by-area feature: it is Planned and is not an input to the tier i` | 1 |
| crew | risk-reasons | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | risk-reasons | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | risk-reasons | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | risk-reasons | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | risk-reasons | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | risk-popover | description | b prose | `the autonomy-by-area feature: it comes after the beta and is not an input to the tier i` | `the autonomy-by-area feature: it is Planned and is not an input to the tier i` | 1 |
| crew | risk-popover | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | risk-popover | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | risk-popover | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | risk-popover | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | risk-popover | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | risk-popover | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | risk-popover | body | a pill | `irect › › Medium › Add reviewer › After the beta › Round 1 ›` | `irect › › Medium › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | risk-high-full | description | b prose | `the autonomy-by-area feature: it comes after the beta and is not an input to the tier i` | `the autonomy-by-area feature: it is Planned and is not an input to the tier i` | 1 |
| crew | risk-high-full | description | b prose | `r, which adds a reviewer lane, is After the beta. The You node reads Waiting, and` | `r, which adds a reviewer lane, is Planned. The You node reads Waiting, and` | 1 |
| crew | risk-high-full | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | risk-high-full | body | a title | `ct on claude · 5 runs › Pause crewAfter the beta` | `ct on claude · 5 runs › Pause crewPlanned` | 1 |
| crew | risk-high-full | body | a pill | `on claude · 5 runs › Pause crew › After the beta › Stop crew ›` | `on claude · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | risk-high-full | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | risk-high-full | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | risk-high-full | body | a pill | `ing key › › High › Add reviewer › After the beta › Round 1 › Merged by Crew at 15:` | `ing key › › High › Add reviewer › Planned › Round 1 › Merged by Crew at 15:` | 1 |
| crew | risk-high-on | description | b prose | `the autonomy-by-area feature: it comes after the beta and is not an input to the tier i` | `the autonomy-by-area feature: it is Planned and is not an input to the tier i` | 1 |
| crew | risk-high-on | description | b prose | `r, which adds a reviewer lane, is After the beta. Pause crew and Stop crew are mar` | `r, which adds a reviewer lane, is Planned. Pause crew and Stop crew are mar` | 1 |
| crew | risk-high-on | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | risk-high-on | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | risk-high-on | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | risk-high-on | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | risk-high-on | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | risk-high-on | body | a pill | `ing key › › High › Add reviewer › After the beta › Round 1 › Waiting for you befor` | `ing key › › High › Add reviewer › Planned › Round 1 › Waiting for you befor` | 1 |
| crew | risk-raised | description | b prose | `the autonomy-by-area feature: it comes after the beta and is not an input to the tier i` | `the autonomy-by-area feature: it is Planned and is not an input to the tier i` | 1 |
| crew | risk-raised | description | b prose | `r, which adds a reviewer lane, is After the beta. Pause crew and Stop crew are mar` | `r, which adds a reviewer lane, is Planned. Pause crew and Stop crew are mar` | 1 |
| crew | risk-raised | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | risk-raised | body | a title | `on claude · 3 workers › Pause crewAfter the beta` | `on claude · 3 workers › Pause crewPlanned` | 1 |
| crew | risk-raised | body | a pill | `claude · 3 workers › Pause crew › After the beta › Stop crew ›` | `claude · 3 workers › Pause crew › Planned › Stop crew ›` | 1 |
| crew | risk-raised | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | risk-raised | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | risk-raised | body | a pill | `sign-in › › High › Add reviewer › After the beta › Round 1 › High ›` | `sign-in › › High › Add reviewer › Planned › Round 1 › High ›` | 1 |
| crew | review-reverted | description | b prose | `t in the beta. Propose a check is After the beta.` | `t in the beta. Propose a check is Planned.` | 1 |
| crew | review-reverted | body | a pill | `en the revert › Propose a check › After the beta › Comment › Reverted automaticall` | `en the revert › Propose a check › Planned › Comment › Reverted automaticall` | 1 |
| crew | watch-flow | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | watch-flow | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | watch-flow | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | watch-flow | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | watch-flow | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | watch-flow | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | watch-flow | body | a pill | `irect › › Medium › Add reviewer › After the beta › Round 1 ›` | `irect › › Medium › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | background-list | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-templates | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-new | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-new-label | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-new-schedule | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-triggers | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-runs | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-empty | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-narrow-panel | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | background-budget-stopped | description | b prose | `Triggers are not built yet; they come after the beta (4h), and until then only the sto` | `Triggers are not built yet; they are Planned (4h), and until then only the sto` | 1 |
| crew | tag-flow | description | b prose | `r, which adds a reviewer lane, is After the beta. The reviewer lanes the person ta` | `r, which adds a reviewer lane, is Planned. The reviewer lanes the person ta` | 1 |
| crew | tag-flow | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | tag-flow | body | a title | `he CLI tests · 5 runs › Pause crewAfter the beta` | `he CLI tests · 5 runs › Pause crewPlanned` | 1 |
| crew | tag-flow | body | a pill | `CLI tests · 5 runs › Pause crew › After the beta › Stop crew ›` | `CLI tests · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | tag-flow | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | tag-flow | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | tag-flow | body | a pill | `un the CLI tests › Add reviewer › After the beta › Round 1 ›` | `un the CLI tests › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | tag-board | description | b prose | `ngine, which replaces the tag, is After the beta. The review card the person tagge` | `ngine, which replaces the tag, is Planned. The review card the person tagge` | 1 |
| crew | tag-same-engine | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | tag-same-engine | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | tag-same-engine | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | tag-same-engine | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | tag-same-engine | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | tag-same-engine | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | tag-same-engine | body | a pill | `he auth redirect › Add reviewer › After the beta › Round 1 ›` | `he auth redirect › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | tag-same-engine | body | a pill | `dd a reviewer on another engine › After the beta › Open the run ›` | `dd a reviewer on another engine › Planned › Open the run ›` | 1 |
| crew | tag-same-engine-security | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | tag-same-engine-security | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | tag-same-engine-security | body | a title | `uth redirect · 5 runs › Pause crewAfter the beta` | `uth redirect · 5 runs › Pause crewPlanned` | 1 |
| crew | tag-same-engine-security | body | a pill | `redirect · 5 runs › Pause crew › After the beta › Stop crew ›` | `redirect · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | tag-same-engine-security | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | tag-same-engine-security | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | tag-same-engine-security | body | a pill | `irect › › Medium › Add reviewer › After the beta › Round 1 ›` | `irect › › Medium › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | guard-in-flow | description | b prose | `r, which adds a reviewer lane, is After the beta. The wide graph is Planned: in th` | `r, which adds a reviewer lane, is Planned. The wide graph is Planned: in th` | 1 |
| crew | guard-in-flow | description | b prose | `use crew and Stop crew are marked After the beta: no Flow route pauses or stops a` | `use crew and Stop crew are marked Planned: no Flow route pauses or stops a` | 1 |
| crew | guard-in-flow | body | a title | `test orders · 5 runs › Pause crewAfter the beta` | `test orders · 5 runs › Pause crewPlanned` | 1 |
| crew | guard-in-flow | body | a pill | `st orders · 5 runs › Pause crew › After the beta › Stop crew ›` | `st orders · 5 runs › Pause crew › Planned › Stop crew ›` | 1 |
| crew | guard-in-flow | body | a title | `› Stop crewAfter the beta` | `› Stop crewPlanned` | 1 |
| crew | guard-in-flow | body | a pill | `› Stop crew › After the beta › Approvals › Trust › Background` | `› Stop crew › Planned › Approvals › Trust › Background` | 1 |
| crew | guard-in-flow | body | a pill | `the test orders › Add reviewer › After the beta › Round 1 ›` | `the test orders › Add reviewer › Planned › Round 1 ›` | 1 |
| crew | guard-needsyou | description | b prose | `a worker’s question (Answer 3) is After the beta.` | `a worker’s question (Answer 3) is Planned.` | 1 |
| crew | guard-needsyou | body | a pill | `all three together. › Answer 3 › After the beta › Open thread › 4 › Main broke an` | `all three together. › Answer 3 › Planned › Open thread › 4 › Main broke an` | 1 |
| crew | autonomy-promoted | description | b prose | `Planned, after the beta: earning upward is not in v1 and` | `Planned: earning upward is not in v1 and` | 1 |
| crew | review-promoted | description | b prose | `Planned, after the beta: earning upward is not in v1 and` | `Planned: earning upward is not in v1 and` | 1 |
| crew | needsyou-demoted | description | b prose | `a worker’s question (Answer 3) is After the beta.` | `a worker’s question (Answer 3) is Planned.` | 1 |
| crew | needsyou-demoted | body | a pill | `all three together. › Answer 3 › After the beta › Open thread ›` | `all three together. › Answer 3 › Planned › Open thread ›` | 1 |
| crew | backtest-lane-picker | body | a pill | `dd a reviewer: choose an engine › After the beta › Each engine shows what the last` | `dd a reviewer: choose an engine › Planned › Each engine shows what the last` | 1 |
