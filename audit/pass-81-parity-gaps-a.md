# Pass 81: parity gaps A (Review tab forge comments, MCP App tool info, updater signed version)

Built on origin/main adf10c84 by `kit/fix_engineer_parity_gaps_a.py` (idempotent: second run prints "already applied"). 16 new frames, 10 changed in place; screens 1520 to 1536 (TOC and count by script). Bytes outside the new and changed sections are asserted identical.

## Findings from the code (app origin/main 3e0ffb950, read only)
1. App #1149 (Review tab): forge threads of the linked PRs (max five, open first) under "On the pull request · N" and a closed "Resolved · N"; author badge ("Unknown" if none), "N comments", first comment as text cut at 400 with Show more; read only; failed read = "Pull request comments could not be read." + Try again; nothing is drawn while reading. Old frames drew things the code does not build (sent times, "With the agent", Resolved for local comments, Flow link rows, GitHub source and time on PR comments, a search-box filter, "Hover a line number ... press +"): fixed or moved to captions as Planned.
2. App #991 (MCP App tool info): test and docs only; with #828/#830 the read is built, but Orbyn draws nothing from it in any state (the page gets it as host context). No frame can show it, so the frames draw the card, and the only tool words a person reads: the host dialog "<server> wants to run <tool>" and its refusal. Stated in every caption.
3. App #981 (updater): a release whose signature is unsigned, has no version or names another version is refused; the web shows the generic "Couldn't download X. Try again." because Maintenance prints update_error only when failed_phase is empty. Nothing in the UI says signed or verified. Beta has no feed, so frames are After the beta (built, hidden). The reason lines are drawn Planned.

## New frames
review-forge-{threads,resolved-open,filtered,loading,error,narrow,error-narrow} (Beta); mcp-appinfo-{card,card-narrow,run-tool,run-tool-refused,run-tool-narrow} (Beta); updater-signed-{refused,refused-narrow} (After the beta), updater-signed-{reasons,reasons-narrow} (Planned).
## Changed
review-comments-{empty,drafts,mixed,pr,narrow,send-confirm,send-confirm-message,sent} (Beta label, item borders and badges as built, Edit and Delete on drafts, select filter, no chevrons, no times, empty wording); s-x-maint-updates-states and -notify (captions).

## Checks (CI off, temporary: local checks)
- Script asserts, second run no-op, bytes outside changed sections identical, html.parser balance on all 26 sections.
- By eye: all 24 stage-changed frames x Light, Dark, Dim, one image at a time, fresh headless Chrome per theme, on the final base; every edit after a first view was re-viewed.
- tools/frame-contrast-overlap.mjs (24 frames, ran without a crash): min contrast 5.05 Light, 5.69 Dark, 6.18 Dim; none below 4.5; injected overlap flagged in all three. Remaining overlap flags are text under the dialog scrim (by design).

## Questions for the lead
- Send all to engine sends every draft even when the file filter hides some; intended?
- Maintenance hides the shell's reason on a refused signature (retry can never succeed until re-signed): build the reason line?
- review-comments-sent shows the thread Running; badge drawn as Waiting for the agent.
## Not verified
Nothing ran in the app. Cosmetic fidelity (spacing, colours) is from review.css and rich-content.css by reading, not by rendering the app. A service answer with threads for a PR the thread no longer links, and the 400-character cut on non-ASCII text, are not checked.
