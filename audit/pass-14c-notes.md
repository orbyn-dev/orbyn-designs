# Pass 14c by-eye notes (Crew batch 6). format: id | themes viewed | ok or damage
Selection: rank-crew-10.json order, status-counts-9 category re-touched or never passed, plus the 2 never-passed (lane-remove-reason, settings-acp-tier-editor). App code: orbyn-engineering origin/main 634a9a80 (read only). Seen = Light, Dark and Dim, fresh headless Chrome profile per image, one image at a time. Machine load 110-130 during the pass, so renders ran one frame at a time.
Harness note: the first caption of lane-remove-reason and settings-acp-tier-editor ("Editing") shows its E clipped by ~2 px in the 1240 px capture in all three themes; no overlay or clip in the DOM (elementFromPoint = the section, overflow visible); treated as a capture artefact, same in both frames.

lane-remove-reason | light,dark,dim | ok (matches RemoveLane.tsx strings; 9 states; Remove lane, Check again, Reload task, read-only line all in the app)
settings-acp-tier-editor | light,dark,dim | DAMAGE: Reconciled and Remote variants drew "Example ACP · Builder / Pinned model: ..."; EngineTiers.tsx has no such line (engine name, Connects over ACP, id, Saved model, Current default, "Mapped by you · Builder · model"). fix E
disagree-narrow-panel | light,dark,dim | ok (Planned pill in the filter row, description says the card is Planned; Supervised is the app's name)
fork-narrow-panel | light,dark,dim | ok (Planned pill on the title)
report-narrow-panel | light,dark,dim | ok (Planned note under the tabs; 3 of 5 = 1 passed shown + 1 stale + 1 unverified listed, header adds up as described)
fork-menu | light,dark,dim | ok (re-shot at 1170 px: menu over the running rows is layering; Preview and Planned pills on the menu title)
fork-offline | light,dark,dim | ok-with-nit (dialog has no pill of its own but the page's Planned pill after the task title stays visible; "1 not checked yet" chip wraps in the Docs node)
fork-running | light,dark,dim | DAMAGE (text): description says the fork "appears as its own row under the stage" but the frame draws Build · fork and Checks · fork as graph nodes and no list row. fix R
lanes-main | light,dark,dim | ok-with-nit (Planned pill for the swim lanes sits under the chart; arrows cross lane-bar labels, inherent to the Planned swim lanes, as in lanes-many)
lanes-message | light,dark,dim | ok (same nit; 1 of 3 exchanges, 4 of 30 posts, Text and What the receiver was told carry Planned, title says After the beta)
mergequeue-empty | light,dark,dim | ok
mergequeue-forecast | light,dark,dim | ok (Planned pill on the card and the Review tab; 2 tasks in the planned order)
oracle-dashboard | light,dark,dim | ok (24 of 38 = 24 + 14 = 9+3+2; 17+4+1+2 = 24; keys by author 13+8+3 = 24; gates 16+6+2 = 24; 241/287 = 84%; escapes 1 in 24, 2 in 14; nit: "With an independent key" label wraps in the Escapes card)
oracle-empty | light,dark,dim | ok
oracle-low-sample | light,dark,dim | ok (5 merges, 2 of 5, 12 of 14 and 9 of 9 mutants; Sat 31 Oct and Wed 4 Nov match 2026)
risk-raised | light,dark,dim | ok (64 files and 1,600 lines = 64 files +1,310 -290; 3 of 12 = 25% raises, 1 of 11 = 9% no effect as the description says)
risk-reasons | light,dark,dim | ok (rolling 71 files +1,480 -310 over 60 files, 1,200 lines; 0 of 31, 2 of 14 = 14% no effect, 3 of 11 = 27% raises)
trust-crew-vs-solo | light,dark,dim | ok (22 vs 31 min = 9 min faster; 71k vs 60k = 11k more; 3 solo runs under 5)
trust-low-sample | light,dark,dim | ok (3+2 = 5 merges)
trust-scores | light,dark,dim | ok (engines 21+12+5 = 38 = areas 14+15+9; 1/21 = 5%, 3/21 = 14%, 1/12 = 8%, 2/12 = 17%, 2/15 = 13%, 3/15 = 20%, 2/14 = 14%)
watch-asks | light,dark,dim | ok (options match sampleWatch.ts; the Re-run note is the app's wording)
watch-flaky | light,dark,dim | ok (3 runs, exit codes and times consistent)
watch-reverted | light,dark,dim | ok (reproduced twice 15:20 and 15:24 as the flaky frame; 5 of 5 checks)
autopilot-first-run | light,dark,dim | ok (FirstRunBanner in the app)
escape-error | light,dark,dim | ok (Planned pill by the title and in the breadcrumb)
contract-breaks | light,dark,dim | DAMAGE: the contract page (versions, diff, consumers and their checks, Step in, Open the brief) has no Planned mark; the app has no contract page: a contract is only a fact on the shared board in Lanes (contract class, key, author, revision; map.test.tsx "contract · implement · rev 2"). fix C: Planned pill after the breadcrumb and a line in the description (same for breaks-ask, changed, consumers, empty, publish)
contract-breaks-ask | light,dark,dim | DAMAGE: as contract-breaks (Send the brief, Edit the brief unmarked). fix C
escape-low-sample | light,dark,dim | ok (Planned breadcrumb pill; Sat 7 Nov and Fri 6 Nov match 2026)
escape-narrow-window | light,dark,dim | ok (Planned pill by the title; dates Sat 7 Nov, Tue 3 Nov match 2026; tiles two across, cards below as described)
lane-same-engine-full | light,dark,dim | ok-with-nit (the run drawer covers Pause crew, Stop crew and the usage line: layering as in flow-offline)
approval-tripwire | light,dark,dim | ok (copy matches Tripwire.tsx: 3 in a row, 20 in a run, Review the denials, Write a new brief)
approval-tripwire-injected | light,dark,dim | ok (Review the text, Write a new brief as Tripwire.tsx)
backtest-narrow-window | light,dark,dim | ok (#392 to #455 = 64; 6/9 = 67%, 5/9 = 56%, 6/21 and 5/17 = 29%, 3 of 9 = 33%; Planned pill by the title)
capacity-coverage | light,dark,dim | ok (every row and column adds up: 1,420 = 910+310+200; 3,660 = 1,420+1,060+1,180; 2,280 = 430+1,850; engines 2,300+1,030+330 = 3,660; 62% / 36% / 89% / 70%; Mon 12 Oct and Sat 7 Nov 2026 right; 14 not in it = 38 - 24)
flow-you-blocked | light,dark,dim | ok-with-nit (no Replay timeline in this frame; 4 of 5 stages not green adds up; the Code review row wraps to two lines in its half of the grid)
capacity-coverage-low | light,dark,dim | DAMAGE (text): description says "14 earlier merges are Not measured"; the banner says 2 earlier merges (3 recorded + 2 = the 5 merges of orbyn-planner in oracle-low-sample); 150+60+200 = 410, 260/410 = 63% ok. fix L: description 14 -> 2
capacity-coverage-narrow-window | light,dark,dim | DAMAGE: the docs/guides card says "In your queue 0 · Not in a queue 940"; capacity-coverage has 40 and 900 (120+40+900 = 1,060). fix K: 40 and 900. Other cards match (910/310/200, 350/80/750)
contract-changed | light,dark,dim | DAMAGE: as contract-breaks (Run their checks again unmarked; 2 workers told + 1 not covered = 3 consumers adds up). fix C
contract-consumers | light,dark,dim | DAMAGE: as contract-breaks (page has no mark). 4 consumers, 3 got a check adds up; question: contract-changed lists 3 consumers for the same contract (no docs example), not edited. fix C
contract-empty | light,dark,dim | DAMAGE: as contract-breaks (empty contract page, no Planned mark). fix C
contract-publish | light,dark,dim | DAMAGE: as contract-breaks (publish step unmarked, no app route). fix C

## Re-view after the fixes (Light, Dark, Dim, fresh profile per image, one image at a time)
Re-viewed ok: settings-acp-tier-editor (rows now engine name / Connects over ACP / id / Saved model / Current default / Mapped by you), contract-breaks, contract-breaks-ask, contract-changed, contract-consumers, contract-empty, contract-publish (Planned pill after the breadcrumb, nothing moved), fork-running (description now says node in the graph), capacity-coverage-low (2 earlier merges; 150+60+200 = 410), capacity-coverage-narrow-window (docs/guides 120 + 40 + 900 = 1,060).
Changed, not re-viewed: none.

## Scripted scans (rebuilt html, 41 frames)
Overlap/clip scan (scan11g, injected overlap and clip both reported): flagged report-narrow-panel (code block scrolls by design), fork-menu and fork-offline (menu and notice layered over rows), lanes-main and lanes-message (textarea scrolls), lane-same-engine-full (run drawer over the header). All six were seen by eye and are intentional layering or scrolling, none changed.
Contrast scan (min 4.5, rendered pixels, 41 frames x 3 themes): 38 frames 0 under 4.5; disagree-narrow-panel, fork-narrow-panel, report-narrow-panel have 3 nodes each (12 px, opacity 0.6: 'Opus 5.5', 'High', 'Supervised') under 4.5 in all themes (2.52 light, 3.11 dark, 3.63 dim). Not changed here: shared panel meta style; question for the designer.

## Counts
By eye: 41 frames viewed in 3 themes each (123 images) plus 30 re-view images of changed frames.
Scripted: overlap/clip 41 frames x 1 (6 flagged, 0 real), contrast 41 frames x 3 themes.
Damage: 10 of 41 frames damaged (24%): 6 contract frames (unmarked Planned page), settings-acp-tier-editor, fork-running, capacity-coverage-low, capacity-coverage-narrow-window. All 10 fixed in kit/fix_crew_pass_14a.py. 31 clean.
Skipped: audit/fix-pr-ids-14.json never appeared; only flow-task skipped as a Replay timeline sibling (replaced by contract-empty and contract-publish).
