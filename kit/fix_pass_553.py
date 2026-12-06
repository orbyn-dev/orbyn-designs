#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 553: reconcile 9 Page 1 frames in artifacts/engineer-designs.html
(summary-crew-collapsed, summary-crew-expanded, summary-crew-running,
summary-crew-failed, summary-crew-stale, summary-crew-empty, summary-crew-narrow,
engine-new-list, engine-new-list-narrow) with shipped orbyn-engineering#2991
(merge b608c0406, Pass 501 Crew summary card + Settings > Providers > Add engine list).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 553 (app #2991, merge b608c0406)."

CREW_STAGE_REP = (
    '<b>Crew summary</b><span class="st beta">Preview</span>'
    '<span class="st planned" style="margin-left:6px">Planned</span>',
    '<b>Crew summary</b><span class="st beta">Preview</span>',
)

SPECS = {
    "summary-crew-collapsed": {
        "old_h2": '<h2>The lead’s crew summary, collapsed<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>The lead’s crew summary, collapsed<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Waits on an app PR (the Crew summary card in a thread; Engineering 1 confirms the "
            "service serves its data): When a lead hands work to a crew, its last message in the "
            "thread is one summary card. Collapsed it says how many tasks passed, how many checks "
            "passed and how much is not verified, in the same plain sentence every time. It sits "
            "in the Engineering chat as a message type; there is no second chat. The card is "
            "Planned: the app draws no crew summary in the thread. Pass 372 (app origin/main "
            "346b24852). Pass 374 (app origin/main 346b24852). Designer spec: render a compact "
            "collapsed Crew summary card at the top of a crew-run thread showing task title, "
            "status pill, elapsed time, and an Expand toggle; expanding (summary-crew-expanded) "
            "reveals stage progress, active reviewer lanes, and Open in Crew, with running, "
            "failed, stale, empty, and narrow variants reusing the same card tokens. Pass 501.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/crew/thread/CrewSummaryCard.tsx, crewSummary.ts, and "
            "crewSummary.css render the compact collapsed Crew summary card at the top of a "
            "crew-run thread in web/src/features/thread/ThreadView.tsx (mounted at top of "
            "ThreadView, gated by crewPreview, keyed by thread.id, with a quiet 30 s refresh), "
            "starting collapsed with task title, Preview badge, elapsed time, and an Expand "
            "toggle, and expanding (summary-crew-expanded) to show stage progress, active "
            "reviewer lanes, and Open in Crew. Verified in "
            "web/src/features/crew/thread/CrewSummaryCard.test.tsx: "
            "‘summary-crew-collapsed &amp; summary-crew-expanded: starts collapsed and expands "
            "to show stage progress, active reviewer lanes, and Open in Crew’, "
            "‘resets expanded state when switching to a different thread id’, and "
            "‘mounts at the top of a crew-run thread in ThreadView’. Preview scope: “Workers run "
            "as you, with your machine’s permissions.” (Orbyn keeps the answer key out of the "
            "worker’s tools; that is all Preview promises). Sample names and counts in the mockup "
            "remain illustrative. Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main "
            f"346b24852). Pass 501 shipped in {PIN}</p>"
        ),
        "stage_reps": [CREW_STAGE_REP],
    },
    "summary-crew-expanded": {
        "old_h2": '<h2>The lead’s crew summary, expanded<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>The lead’s crew summary, expanded<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Waits on an app PR (the Crew summary card in a thread; Engineering 1 confirms the "
            "service serves its data): Opened, one row per worker with its engine, the task, its "
            "state and its checks; Needs you is the only amber and a budget stop reads Stopped, "
            "not Failed. The Not verified list is always part of the card. Each row opens that "
            "worker. The plain line “Workers run as you, with your machine’s permissions.” sits "
            "next to the Preview label: Orbyn keeps the answer key out of the worker’s tools, "
            "and that is all Preview promises. The card is Planned: the app draws no crew summary "
            "in the thread. Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main "
            "346b24852).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/crew/thread/CrewSummaryCard.tsx, crewSummary.ts, and "
            "crewSummary.css (mounted at top of web/src/features/thread/ThreadView.tsx, gated by "
            "crewPreview, keyed by thread.id, quiet 30 s refresh) expand the card to show stage "
            "progress, active reviewer lanes, worker rows with engine, state and checks, the Not "
            "verified list, and Open in Crew; Needs you is the only amber and a budget stop "
            "reads Stopped rather than Failed. Verified in "
            "web/src/features/crew/thread/CrewSummaryCard.test.tsx: "
            "‘summary-crew-collapsed &amp; summary-crew-expanded: starts collapsed and expands "
            "to show stage progress, active reviewer lanes, and Open in Crew’, "
            "‘resets expanded state when switching to a different thread id’, and "
            "‘mounts at the top of a crew-run thread in ThreadView’. Preview scope: “Workers run "
            "as you, with your machine’s permissions.” (Orbyn keeps the answer key out of the "
            "worker’s tools; that is all Preview promises). Sample names and counts in the mockup "
            "remain illustrative. Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main "
            f"346b24852). {PIN}</p>"
        ),
        "stage_reps": [CREW_STAGE_REP],
    },
    "summary-crew-running": {
        "old_h2": '<h2>The crew summary while the crew works<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>The crew summary while the crew works<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Waits on an app PR (the Crew summary card in a thread; Engineering 1 confirms the "
            "service serves its data): While workers run the card keeps its place and updates in "
            "place: the count reads “0 of 4 tasks passed so far”. ACP engines say “next turn” "
            "because Orbyn reaches them between turns; “Quiet for 5 min” is neutral, not amber. "
            "The plain line “Workers run as you, with your machine’s permissions.” sits next to "
            "the Preview label: Orbyn keeps the answer key out of the worker’s tools; that is "
            "what Preview claims. Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main "
            "346b24852).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/crew/thread/CrewSummaryCard.tsx, crewSummary.ts, and "
            "crewSummary.css (mounted at top of web/src/features/thread/ThreadView.tsx, gated by "
            "crewPreview, keyed by thread.id, quiet 30 s refresh) keep the card in place while "
            "workers run, showing in-progress counts (“0 of 4 tasks passed so far”) and ACP "
            "next-turn delivery because Orbyn reaches ACP engines between turns. Verified in "
            "web/src/features/crew/thread/CrewSummaryCard.test.tsx: "
            "‘summary-crew-running: shows in-progress counts and ACP next-turn delivery’. "
            "Preview scope: “Workers run as you, with your machine’s permissions.” (Orbyn keeps "
            "the answer key out of the worker’s tools; that is what Preview claims). Sample names "
            "and counts in the mockup remain illustrative. Pass 372 (app origin/main 346b24852). "
            f"Pass 374 (app origin/main 346b24852). {PIN}</p>"
        ),
        "stage_reps": [CREW_STAGE_REP],
    },
    "summary-crew-failed": {
        "old_h2": '<h2>The crew summary when a task failed<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>The crew summary when a task failed<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Waits on an app PR (the Crew summary card in a thread; Engineering 1 confirms the "
            "service serves its data): A failed task is counted as failed, not as done: “2 of 3 "
            "tasks passed · 1 failed”. Red marks the failed row. The card says what to do next in "
            "one line and opens the report with the failing check. The plain line “Workers run "
            "as you, with your machine’s permissions.” sits next to the Preview label: Orbyn "
            "keeps the answer key out of the worker’s tools; that is what Preview claims. Pass "
            "372 (app origin/main 346b24852). Pass 374 (app origin/main 346b24852).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/crew/thread/CrewSummaryCard.tsx, crewSummary.ts, and "
            "crewSummary.css (mounted at top of web/src/features/thread/ThreadView.tsx, gated by "
            "crewPreview, keyed by thread.id, quiet 30 s refresh) count failed tasks explicitly "
            "(“2 of 3 tasks passed · 1 failed”), mark the failed row, render What failed with the "
            "report link, and classify budget stops as Stopped rather than Failed. Verified in "
            "web/src/features/crew/thread/CrewSummaryCard.test.tsx: "
            "‘summary-crew-failed: highlights failed task count and shows What failed’ and "
            "‘treats budget stops as Stopped rather than Failed’. Preview scope: “Workers run as "
            "you, with your machine’s permissions.” (Orbyn keeps the answer key out of the "
            "worker’s tools; that is what Preview claims). Sample names and counts in the mockup "
            "remain illustrative. Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main "
            f"346b24852). {PIN}</p>"
        ),
        "stage_reps": [CREW_STAGE_REP],
    },
    "summary-crew-stale": {
        "old_h2": '<h2>The crew summary when a worker goes quiet<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>The crew summary when a worker goes quiet<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Waits on an app PR (the Crew summary card in a thread; Engineering 1 confirms the "
            "service serves its data): No event for 5 minutes shows “Quiet for 5 min” in neutral "
            "text. At 15 minutes the task moves to Needs you as “May be stuck”, and the card "
            "counts it as waiting for you, not as done. Cancel is a beta action. On the Board, "
            "the card menu on a task that could not start lists “Start on &lt;engine&gt;” "
            "(built; app pull requests #2174 and #2176; frame crew-board-reassign-menu) while "
            "the pointer drag stays Planned (frame crew-board-drag); a task that did start has "
            "Reassign engine off, with “Only a task that could not start”. The plain line "
            "“Workers run as you, with your machine’s permissions.” sits next to the Preview "
            "label: Orbyn keeps the answer key out of the worker’s tools; that is what Preview "
            "claims. Pass 270 (app origin/main 41f0a5b5f). Pass 372 (app origin/main 346b24852). "
            "Pass 374 (app origin/main 346b24852).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/crew/thread/CrewSummaryCard.tsx, crewSummary.ts, and "
            "crewSummary.css (mounted at top of web/src/features/thread/ThreadView.tsx, gated by "
            "crewPreview, keyed by thread.id, quiet 30 s refresh) distinguish neutral “Quiet for "
            "5 min” from amber “May be stuck · 15 min” under Needs you, counting it as waiting "
            "for you rather than done, with Cancel as a beta action. Verified in "
            "web/src/features/crew/thread/CrewSummaryCard.test.tsx: "
            "‘summary-crew-stale: distinguishes neutral Quiet for 5 min from amber May be stuck "
            "· 15 min’. On the Board, the card menu on a task that could not start lists “Start "
            "on &lt;engine&gt;” (built; app pull requests #2174 and #2176; frame "
            "crew-board-reassign-menu) while pointer drag stays Planned (frame crew-board-drag); "
            "a task that did start has Reassign engine off, with “Only a task that could not "
            "start”. Preview scope: “Workers run as you, with your machine’s permissions.” (Orbyn "
            "keeps the answer key out of the worker’s tools; that is what Preview claims). Sample "
            "names and counts in the mockup remain illustrative. Pass 270 (app origin/main "
            "41f0a5b5f). Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main "
            f"346b24852). {PIN}</p>"
        ),
        "stage_reps": [CREW_STAGE_REP],
    },
    "summary-crew-empty": {
        "old_h2": '<h2>The crew summary before any task starts<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>The crew summary before any task starts<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Waits on an app PR (the Crew summary card in a thread; Engineering 1 confirms the "
            "service serves its data): Right after a crew is created and before the lead has "
            "handed out work the card says so, with the crew’s name and one link. No counts are "
            "shown until there is something to count. Pass 372 (app origin/main 346b24852). "
            "Pass 374 (app origin/main 346b24852).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/crew/thread/CrewSummaryCard.tsx, crewSummary.ts, and "
            "crewSummary.css (mounted at top of web/src/features/thread/ThreadView.tsx, gated by "
            "crewPreview, keyed by thread.id, quiet 30 s refresh) render the empty state when a "
            "crew thread has crew tool calls and no tasks yet, omitting task counts until work "
            "starts. Verified in web/src/features/crew/thread/CrewSummaryCard.test.tsx: "
            "‘summary-crew-empty: renders empty state when a crew thread has crew tool calls and "
            "no tasks yet’. Preview scope: “Workers run as you, with your machine’s permissions.” "
            "(Orbyn keeps the answer key out of the worker’s tools; that is all Preview "
            "promises). Sample names and link copy in the mockup remain illustrative. Pass 372 "
            f"(app origin/main 346b24852). Pass 374 (app origin/main 346b24852). {PIN}</p>"
        ),
        "stage_reps": [CREW_STAGE_REP],
    },
    "summary-crew-narrow": {
        "old_h2": '<h2>The crew summary in a narrow window<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>The crew summary in a narrow window<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Waits on an app PR (the Crew summary card in a thread; Engineering 1 confirms the "
            "service serves its data): At 640 px the card keeps its sentence, the worker rows "
            "drop their right-hand state under the name and the two links wrap onto the next "
            "line. The plain line “Workers run as you, with your machine’s permissions.” sits "
            "next to the Preview label: Orbyn keeps the answer key out of the worker’s tools; "
            "that is what Preview claims. Pass 372 (app origin/main 346b24852). Pass 374 (app "
            "origin/main 346b24852).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/crew/thread/CrewSummaryCard.tsx, crewSummary.ts, and "
            "crewSummary.css (mounted at top of web/src/features/thread/ThreadView.tsx, gated by "
            "crewPreview, keyed by thread.id, quiet 30 s refresh) define a 640px container query "
            "in crewSummary.css so worker rows stack their state below the name and footer links "
            "wrap cleanly in a narrow pane. Verified in "
            "web/src/features/crew/thread/CrewSummaryCard.test.tsx: "
            "‘summary-crew-narrow: defines container query at 640px stacking worker state below "
            "the name’. Preview scope: “Workers run as you, with your machine’s permissions.” "
            "(Orbyn keeps the answer key out of the worker’s tools; that is what Preview claims). "
            "Sample names and counts in the mockup remain illustrative. Pass 372 (app "
            f"origin/main 346b24852). Pass 374 (app origin/main 346b24852). {PIN}</p>"
        ),
        "stage_reps": [CREW_STAGE_REP],
    },
    "engine-new-list": {
        "old_h2": "<h2>Settings · Providers: eight new engines in the list (Planned)</h2>",
        "new_h2": '<h2>Settings · Providers: eight new engines in the list<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: Planned. The list as it would read once the eight are added, "
            "each in a different group so every group is drawn: OpenCode serve under In use next "
            "to OpenCode, Kiro, Factory Droid and Oh My Pi under More engines (Not verified: none "
            "was run on a real install), Mistral Vibe under Found, can’t start, GLM under Not "
            "found, Pi and Muse Code under Not built yet (what the code says today). The words "
            "are the app’s own; the next frames draw every engine in each state. Mistral Vibe’s "
            "failed row reads Start failed, a warning pill, then Unmanaged and Not verified (the "
            "app, orbyn-engineering #1201); its group here, Found, can’t start, and its Open "
            "button are not built: the app keeps a failed ACP engine in More engines, with "
            "nothing to open. The values are samples. Planned. Kiro, Factory Droid, Oh My Pi, "
            "Mistral Vibe and GLM are known engines in the app now (known.rs) and list when "
            "their program is found; the Factory Droid, Oh My Pi, Vibe and GLM launch commands "
            "are unverified there. The five carry Unmanaged (they cannot be gated (known.rs: "
            "asks false)) and Not verified. Pi and Muse Code sit under Not built yet, and "
            "OpenCode serve is not in the code: each needs a driver of its own. The paths in "
            "these frames are samples. Start issue (merged, orbyn-engineering #1187, #1194, "
            "#1198; app origin/main 9bf683476): the service sends start_issue and the labels "
            "signed_out and start_failed. The web draws the row note (the message), the Signed "
            "out status with its command or the Start failed status in place of Ready (once each, "
            "in the Status cell: #1201), the labels Unmanaged and Not verified after it (the "
            "Signed out and Start failed labels of providerLabels.ts, #1194, are not drawn again "
            "as chips), the detail banner with the message alone (#1198: no “Couldn’t run "
            "&lt;path&gt;.” before it) and the Login row. Planned: the Version row note and any "
            "start state in the picker or on the Welcome row (neither reads start_issue). "
            "Sentences: “&lt;Name&gt; isn't signed in. Run &lt;command&gt;, then try again.” "
            "(no command: “&lt;Name&gt; isn't signed in. Sign in with its own app, then try "
            "again.”) and “Couldn't run &lt;Name&gt;. &lt;reason&gt;.”, the reason being “The "
            "agent did not answer its handshake” or “The agent did not open a session”. The "
            "sentence is Orbyn’s own, never agent output; the forms with the program’s path and "
            "an exit code need the spawn layer and are Planned, not drawn. Pass 352 (app "
            "origin/main e306c7492). Designer spec: Settings › Providers › Add engine lists "
            "detected and registry engines with install/sign-in status pills (found, needs "
            "sign-in, not found, error rendered inline without modals) and marks unbuilt engines "
            "Planned with no active install button. Pass 501.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2991, merge b608c0406): "
            "web/src/features/settings/providers/AddEngineView.tsx, Providers.tsx, and "
            "ProviderTable.tsx implement the Settings › Providers › Add engine sub-view "
            "(returned from via BackBar), listing detected engines with Found, Needs sign-in, "
            "Start failed, Can't start, and Not found pills plus Unmanaged/Not verified/Limited "
            "support chips, ACP registry entries with inline Install and inline install error "
            "messages without modals, search filtering, and unbuilt Not built yet rows marked "
            "Planned with no active install button. Verified in "
            "web/src/features/settings/providers/AddEngineView.test.tsx: "
            "‘lists detected engines with Found, Needs sign-in, Start failed, and Not found "
            "pills without modals’, ‘renders registry install errors inline in the row without "
            "opening any modal’, ‘opens Add engine from ProvidersSection and returns cleanly "
            "with BackBar’, ‘installs a registry engine inline and filters rows via search’, and "
            "‘does not duplicate unregistered planned entries that carry a planned label outside "
            "group planned’. Caveats: unbuilt drivers (Pi, Muse Code) stay Planned under Not "
            "built yet, OpenCode serve still needs a driver of its own, and the sample paths, "
            "rows, Found, can’t start grouping, and Open button on the failed row in the mockup "
            "remain illustrative. Start issue (merged, orbyn-engineering #1187, #1194, #1198; app "
            "origin/main 9bf683476): the service sends start_issue and the labels signed_out and "
            "start_failed; Version row notes and start states in the picker or Welcome row stay "
            "Planned, and sentences (“&lt;Name&gt; isn't signed in. Run &lt;command&gt;, then "
            "try again.” / “Couldn't run &lt;Name&gt;. &lt;reason&gt;.”) remain Orbyn’s own, "
            "never agent output (spawn-layer path/exit-code variants stay Planned). Pass 352 "
            f"(app origin/main e306c7492). Pass 501 shipped in {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "engine-new-list-narrow": {
        "old_h2": "<h2>Settings · Providers: eight new engines, in a narrow window (Planned)</h2>",
        "new_h2": "<h2>Settings · Providers: eight new engines, in a narrow window (Planned)</h2>",
        "old_p": (
            "<p>Not for the beta: Planned. The same list in a window of 560 px: the left bar and "
            "the category column are folded, rows keep their name, state labels and action on "
            "one line, descriptions wrap in their column and nothing is cut. Mistral Vibe’s "
            "failed row reads Start failed, a warning pill (the app, orbyn-engineering #1201), "
            "and the app adds Unmanaged and Not verified after it, left out here so the frame "
            "keeps its height; its group here, Found, can’t start, and its Open button are not "
            "built: the app keeps a failed ACP engine in More engines, with nothing to open. The "
            "values are samples. Start issue (merged, orbyn-engineering #1187, #1194, #1198; app "
            "origin/main 9bf683476): the service sends start_issue and the labels signed_out and "
            "start_failed. The web draws the row note (the message), the Signed out status with "
            "its command or the Start failed status in place of Ready (once each, in the Status "
            "cell: #1201), the labels Unmanaged and Not verified after it (the Signed out and "
            "Start failed labels of providerLabels.ts, #1194, are not drawn again as chips), the "
            "detail banner with the message alone (#1198: no “Couldn’t run &lt;path&gt;.” before "
            "it) and the Login row. Planned: the Version row note and any start state in the "
            "picker or on the Welcome row (neither reads start_issue). Sentences: “&lt;Name&gt; "
            "isn't signed in. Run &lt;command&gt;, then try again.” (no command: “&lt;Name&gt; "
            "isn't signed in. Sign in with its own app, then try again.”) and “Couldn't run "
            "&lt;Name&gt;. &lt;reason&gt;.”, the reason being “The agent did not answer its "
            "handshake” or “The agent did not open a session”. The sentence is Orbyn’s own, "
            "never agent output; the forms with the program’s path and an exit code need the "
            "spawn layer and are Planned, not drawn. Pass 352 (app origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Not for the beta: Planned (560 px narrow-window layout is not separately "
            "asserted in AddEngineView.test.tsx). Cross-reference: the Settings › Providers › "
            "Add engine sub-view shipped Beta in orbyn-engineering#2991 (b608c0406, "
            "web/src/features/settings/providers/AddEngineView.tsx; see engine-new-list). In "
            "this 560 px target layout, the left bar and category column fold, rows keep name, "
            "state labels and action on one line, descriptions wrap, and unbuilt drivers (Pi, "
            "Muse Code) stay Planned under Not built yet; sample rows, Found, can’t start "
            "grouping, and Open on the failed row remain illustrative. Start issue (merged, "
            "orbyn-engineering #1187, #1194, #1198; app origin/main 9bf683476): the service "
            "sends start_issue and the labels signed_out and start_failed. The web draws the row "
            "note (the message), the Signed out status with its command or the Start failed "
            "status in place of Ready (once each, in the Status cell: #1201), the labels "
            "Unmanaged and Not verified after it (the Signed out and Start failed labels of "
            "providerLabels.ts, #1194, are not drawn again as chips), the detail banner with the "
            "message alone (#1198: no “Couldn’t run &lt;path&gt;.” before it) and the Login row. "
            "Planned: the Version row note and any start state in the picker or on the Welcome "
            "row (neither reads start_issue). Sentences: “&lt;Name&gt; isn't signed in. Run "
            "&lt;command&gt;, then try again.” (no command: “&lt;Name&gt; isn't signed in. "
            "Sign in with its own app, then try again.”) and “Couldn't run &lt;Name&gt;. "
            "&lt;reason&gt;.”, the reason being “The agent did not answer its handshake” or “The "
            "agent did not open a session”. The sentence is Orbyn’s own, never agent output; the "
            "forms with the program’s path and an exit code need the spawn layer and are "
            f"Planned, not drawn. Pass 352 (app origin/main e306c7492). {PIN}</p>"
        ),
        "stage_reps": [],
    },
}

TARGET_IDS = list(SPECS.keys())


class Bal(HTMLParser):
    V = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


def sec(t, i):
    open_re = re.compile(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(i))
    matches = list(open_re.finditer(t))
    assert len(matches) == 1, (i, len(matches))
    start = matches[0].start()
    depth = 0
    end = -1
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = start + tag.end()
            break
    assert end > start, (i, "unclosed section")
    return t[start:end]


def edit_doc(t, i, spec):
    old_h2 = spec["old_h2"]
    new_h2 = spec["new_h2"]
    old_p = spec["old_p"]
    new_p = spec["new_p"]
    stage_reps = spec["stage_reps"]

    assert new_p.startswith("<p>") and new_p.endswith("</p>"), i
    inner = new_p[3:-4]
    assert "<" not in inner and ">" not in inner, (i, "raw angle bracket in prose")
    assert "&amp;lt;" not in inner and "&amp;gt;" not in inner and "&amp;amp;" not in inner, (
        i,
        "double-escaped entity",
    )
    assert not re.search(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)", inner), (
        i,
        "bare ampersand in prose",
    )

    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert h2_before == old_h2, (i, "unexpected h2_before", h2_before)
    stage_before = o.split('<div class="stage">', 1)[1]

    s = o
    if old_h2 != new_h2:
        s = rep(s, old_h2, new_h2)
    s = rep(s, old_p, new_p)
    for a, b in stage_reps:
        s = rep(s, a, b)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == new_h2, (i, "unexpected h2_after", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    if not stage_reps:
        assert stage_before == stage_after, (i, "stage changed unexpectedly")
    else:
        assert stage_before != stage_after, (i, "stage should have changed")
    assert PIN in s, (i, "missing PIN")
    sec_bal = bal(s)
    assert sec_bal == 0, (i, "section tag imbalance", sec_bal)
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 553: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        t1 = edit_doc(t1, sec_id, SPECS[sec_id])

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))
    assert "&amp;lt;" not in t1 and "&amp;gt;" not in t1 and "&amp;amp;" not in t1, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert len(ids) == 1761 and len(all_ids) == 1761, (len(ids), len(all_ids))

    sec_bals = {i: bal(sec(t1, i)) for i in TARGET_IDS}
    assert all(v == 0 for v in sec_bals.values()), sec_bals
    doc_bal = bal(t1)
    assert doc_bal == 0, ("document tag imbalance", doc_bal)

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(
            f"dry run ok: {size_bytes} bytes, unique_ids={len(ids)}, doc_bal={doc_bal}, sec_bals={sec_bals}"
        )
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(
        f"Pass 553 applied: {size_bytes} bytes, unique_ids={len(ids)}, doc_bal={doc_bal}, sec_bals={sec_bals}"
    )


if __name__ == "__main__":
    main()
