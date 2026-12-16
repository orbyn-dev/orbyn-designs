"""Build the Orbyn Counterexamples gallery (artifacts/counterexamples-designs.html).

Run from the repository root:  python3 kit/build_counterexamples.py

The page reuses the Engineering Pass 617 stylesheet, shell helpers and
native-feel tokens, and adds only the Counterexamples surfaces in
kit/counterexamples/. It is a stacked gallery, like the Account and Planner
designs, so the PR preview workflow can render every frame in Light, Dark and
Dim without navigating.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "kit"
BRIEF = ROOT / "briefs/counterexamples-designs"
ART = ROOT / "artifacts/counterexamples-designs.html"
sys.path.insert(0, str(KIT))

import build_eng as be  # noqa: E402
from counterexamples import cx_parts as P  # noqa: E402

TOKENS = be.TOKENS


def chief(text):
    return f'<p class="reply">{text}</p>'


def result_row(name, sub, tone, pill, text, action, *, fail=False):
    cls = "cx-result cx-result-fail" if fail else "cx-result"
    return (
        f'<div class="{cls}">'
        + f"<div><b>{name}</b><small>{sub}</small></div>"
        + f'<div class="cx-result-state"><span class="cx-pill {tone}">{pill}</span><span>{text}</span></div>'
        + action
        + "</div>"
    )


def task_row(n, title, detail, tone, pill):
    return (
        '<div class="cx-attempt">'
        + f'<span class="cx-attempt-n" aria-hidden="true">{n}</span>'
        + f"<div><b>{title}</b><small>{detail}</small></div>"
        + f'<span class="cx-pill {tone}">{pill}</span></div>'
    )


def attempt_row(n, title, detail, tone, pill):
    return task_row(n, title, detail, tone, pill)


def text_version():
    items = []
    for time, text, fail in P.FINDING_TEXT:
        cls = ' class="cx-fail-line"' if fail else ""
        items.append(f'<li{cls}><b>{time}</b> {text}</li>')
    return ('<details class="cx-text" open><summary>The replay as text</summary><ol>'
            + "".join(items) + "</ol></details>")


def frame_finding():
    card = (
        '<article class="cx-card" aria-label="Counterexample found">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill failed">Fails</span><span class="cx-meta">3 of 3 repeats</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">The body still shows #41 while #42 is selected</h3>'
        + '<p class="cx-lede">The reply for #41 lands last and replaces the body and the enabled action. The row and header still say #42. The final screen is correct.</p>'
        + '<div class="cx-stage">' + P.screen("mismatch", layout="stack") + "</div>"
        + '<div class="cx-readout"><span class="cx-pill failed">Mismatch</span><p>Row #42 and the header say #42; the body and enabled Approve action belong to #41.</p></div>'
        + P.rule()
        + '<div class="cx-actions">'
        + P.a("Play 3 s replay", "cx-replay", "cx-btn cx-btn-primary", glyph="play")
        + P.a("Which changes caused it", "cx-cause", "cx-linkbtn")
        + P.btn("Open test", "cx-linkbtn", title="Opens the saved test in Code")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "3 of 3 repeats", "reviews.switch-identity.v1", "runner 0.4.2")
        + "</article>"
    )
    content = (
        P.USER
        + chief("I reproduced it. Select #41, then #42, and release #42 first and #41 last. The selected row says #42 while the body still shows #41. It lasted one sampled frame.")
        + card
        + P.provision("builder", "Repair sent to Builder", "Reviewer checks the same case independently.", "cx-repair")
    )
    return ('cx-finding', "Finding", "One card in the Chief reply: what broke, the still frame, the check and the next actions. Replay expands in place in the app; here it opens the Replay frame.",
            P.app(content), False)


def frame_replay():
    card = (
        '<article class="cx-card cx-pair" aria-label="Replay of the counterexample">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill failed">Fails</span><span class="cx-meta">3 of 3 repeats</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">The body still shows #41 while #42 is selected</h3>'
        + '<p class="cx-lede">The row and header stay on #42; the body and enabled action belong to #41. One timeline moves the frame, the verdict and the caption.</p>'
        + P.finding_replay(initial=3, layout="wide")
        + text_version()
        + P.rule()
        + '<div class="cx-actions">'
        + P.a("Which changes caused it", "cx-cause", "cx-btn cx-btn-primary", glyph="arrow-right")
        + P.btn("Open test", "cx-linkbtn", title="Opens the saved test in Code")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "3 of 3 repeats", "reviews.switch-identity.v1", "runner 0.4.2")
        + "</article>"
    )
    content = (
        P.USER
        + chief("Here is the replay. The body still shows #41 at 1.5 s, one frame after #42’s reply. The final screen is already correct.")
        + card
    )
    return ('cx-replay', "Replay", "A 3 s replay of A + B. One timeline moves the frame, the verdict and the caption; the text version carries the same steps without motion.",
            P.app(content), False)


def frame_cause():
    rows = (
        result_row("Shared base", "No changes", "done", "Pass", "#42 stayed in the panel",
                   P.btn("View", "cx-linkbtn", title="Opens the passing replay for the shared base"))
        + result_row("Change A", "Faster row selection", "done", "Pass", "#42 stayed in the panel",
                     P.btn("View", "cx-linkbtn", title="Opens the passing replay for Change A"))
        + result_row("Change B", "Cached review details", "done", "Pass", "#42 stayed in the panel",
                     P.btn("View", "cx-linkbtn", title="Opens the passing replay for Change B"))
        + result_row("A + B", "Change A, then Change B", "failed", "Fails", "#41 showed while #42 was selected",
                     P.a("Replay", "cx-replay", "cx-linkbtn"), fail=True)
    )
    card = (
        '<article class="cx-card" aria-label="Which changes caused it">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("branch") + 'Counterexample</span>'
        + '<span class="cx-pill failed">Only A + B fails</span><span class="grow"></span>'
        + '<span class="cx-meta">4 runs · one clock</span></div>'
        + '<h3 class="cx-title">Only A and B together show #41</h3>'
        + '<p class="cx-lede">The shared base passes and each change passes alone. With A then B applied, the panel shows #41 while #42 is selected.</p>'
        + '<div class="cx-results" role="group" aria-label="Results by version">' + rows + "</div>"
        + '<p class="cx-note">The shared base passes, so this is not pre-existing. Each change passes alone, so it isn’t either change by itself. All four runs used the same saved list, replies and clock.</p>'
        + '<div class="cx-actions">'
        + P.a("Replay A + B", "cx-replay", "cx-btn cx-btn-primary", glyph="play")
        + P.btn("Open test", "cx-linkbtn", title="Opens the saved test in Code")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "4 runs", "reviews.switch-identity.v1", "runner 0.4.2")
        + "</article>"
    )
    content = (
        P.USER
        + chief("It takes both changes. Change A passes on its own and Change B passes on its own. With both applied, the body shows #41 while #42 is selected.")
        + card
        + P.provision("builder", "Repair owner: Builder", "Reviewer checks the same case independently.", "cx-repair")
    )
    return ('cx-cause', "Which changes caused it", "Four runs from the same saved list, replies and clock. Only A + B fails; a passing base rules out pre-existing.",
            P.app(content), False)


def frame_pair():
    content = (
        P.USER
        + chief("Two fixes both keep #42 correct. Pick what should happen while #42 loads.")
        + P.pair_card()
    )
    return ('cx-pair', "Two valid fixes", "Both fixes keep identity. One timeline plays both; the question, the still-frame text and the controls stay in the card. Try the choices: they confirm in place.",
            P.app(content, count=1, decision=1), False)


def frame_decided():
    card = (
        '<article class="cx-card" aria-label="Decision saved">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("check") + 'Decision</span>'
        + '<span class="cx-pill done">Rule saved</span><span class="cx-meta">Today · 12:08</span>'
        + '<span class="grow"></span><span class="cx-meta">Fix 2 chosen</span></div>'
        + '<h3 class="cx-title">While #42 loads, keep #41 visible and labelled</h3>'
        + '<p class="cx-lede">The rule now checks that the previous review stays visible with its own label and its actions off until #42 arrives. A blank panel now fails.</p>'
        + P.facts([
            ("Rule", "<code>reviews.loading-label</code> · Atlas"),
            ("Runs", "On future changes that touch review loading, from either bot."),
            ("Fixes", "Fix 2 passes. Fix 1, the blank panel, now fails."),
            ("Authority", "Only you can change this rule."),
        ])
        + '<div class="cx-actions">'
        + P.a("Change answer", "cx-pair", "cx-btn")
        + P.btn("Open test", "cx-linkbtn", title="Opens the saved test in Code")
        + "</div>"
        + P.evidence("Saved Today · 12:08", "Atlas · main @ e421c7", "chosen by you", "reviews.loading-label")
        + "</article>"
    )
    content = (
        P.USER
        + chief("Saved. While #42 loads, the previous review stays visible with its own label.")
        + card
        + P.provision("builder", "Repair continues with Builder", "Reviewer still checks the final revision.", "cx-repair")
    )
    return ('cx-decided', "After you choose", "A choice becomes a check other changes run, and the behavior the person did not choose is named. Only the person can change the rule.",
            P.app(content), False)


def frame_outcomes():
    notes = P.notes_block(
        "What this means",
        "<ul>"
        "<li>Only the person can save or change a project rule. Choosing or accepting both never merges or ships a change.</li>"
        "<li>While a question is open and its evidence is current it counts once in Inbox. When the revision changes it moves to Paused until it is replayed.</li>"
        "<li>Decide later keeps the question open. Dismiss closes it. Neither records a rule.</li>"
        "</ul>",
    )
    return ('cx-outcomes', "What each answer saves", "Choose one, accept both, decide later or dismiss. Only choosing a behavior adds a rule; defer keeps the question open; dismiss records no policy.",
            P.outcome_cards() + notes, False)


def frame_repair():
    tasks = (
        '<div class="cx-attempts">'
        + task_row(1, "Repair owner · Builder", "Fixing the late reply after selecting another row", "working", "Working")
        + task_row(2, "Independent check · Reviewer", "Runs the unchanged case and one new timing, without seeing Builder’s fix", "preview", "Waiting")
        + task_row(3, "Recheck · A + B on the final revision", "Runs after the fix lands. Evidence stays tied to that revision.", "preview", "Queued")
        + "</div>"
    )
    card = (
        '<article class="cx-card" aria-label="Repair in progress">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("refresh") + 'Repair</span>'
        + '<span class="cx-pill working">In progress</span><span class="cx-meta">Sent 12:06</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">Builder is fixing A + B. Reviewer checks independently.</h3>'
        + '<div class="cx-repro"><b>Case</b><span>Select #41, then #42. Release #42 first and #41 last.</span></div>'
        + tasks
        + '<p class="cx-note">If the same case survives two repairs, I’ll stop and ask you instead of trying again. <a href="#cx-loop-stopped">What happens then</a></p>'
        + '<div class="cx-actions">'
        + P.btn("Message Builder", "cx-linkbtn", title="Opens the Builder task")
        + P.a("Original replay", "cx-replay", "cx-linkbtn")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "3 of 3 repeats before repair", "reviews.switch-identity.v1", "runner 0.4.2")
        + "</article>"
    )
    content = (
        P.USER
        + chief("I sent the same case to Builder to fix, and asked Reviewer to check it independently.")
        + card
    )
    return ('cx-repair', "Repair ownership", "One repair owner and an independent checker. The case and evidence stay with the finding across the handoff.",
            P.app(content), False)


def frame_loop_stopped():
    attempts = (
        '<div class="cx-attempts">'
        + attempt_row(1, "Keep the late reply", "Builder · 11:48 · Reviewer checked the same case", "failed", "Still fails")
        + attempt_row(2, "Drop stale replies", "Builder · 12:02 · Reviewer checked the same case", "failed", "Still fails")
        + "</div>"
    )
    ask = (
        '<div class="cx-ask">'
        + "<h4>What I need from you</h4>"
        + '<p class="cx-sub">No further repair runs until you choose. Reply here, or pick one.</p>'
        + '<div class="cx-actions">'
        + P.btn("Assign a different owner", "cx-btn cx-btn-primary", title="Choose another owner for this repair")
        + P.btn("Take over the fix", "cx-btn", title="Take the repair yourself")
        + P.btn("Stop checking this case", "cx-linkbtn", title="Stop checking this case")
        + "</div>"
        + '<p class="cx-fine">If the expected behavior is wrong, tell me and I’ll revise the check. The finding and its evidence are kept.</p>'
        + "</div>"
    )
    card = (
        '<article class="cx-card" aria-label="Repair stopped, needs you">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("refresh") + 'Repair</span>'
        + '<span class="cx-pill waiting">Needs you</span><span class="cx-meta">Today · 12:09</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">Two repairs, same case</h3>'
        + '<p class="cx-lede">Builder tried two fixes. Each time the same case showed #41 while #42 was selected. I won’t send another automatic repair for this finding.</p>'
        + attempts
        + ask
        + P.evidence("Atlas · main @ e421c7", "2 repairs", "3 repeats per repair", "repair limit reached")
        + "</article>"
    )
    content = (
        P.USER
        + chief("I stopped automatic repair. The same case has survived two fixes.")
        + card
    )
    return ('cx-loop-stopped', "Repair stopped", "Two failed repairs on the same finding stop automatic work and ask the person. Nothing keeps looping in the background.",
            P.app(content, count=1, decision=1, decision_target="#cx-loop-stopped"), False)

def frame_probing():
    progress = (
        '<div class="cx-progress" role="progressbar" aria-label="Timings checked" aria-valuemin="0" aria-valuemax="8" aria-valuenow="5" aria-valuetext="5 of 8 timings checked">'
        + '<div class="cx-progress-bars" aria-hidden="true">' + '<i class="on"></i>' * 5 + "<i></i>" * 3 + "</div>"
        + '<div class="cx-progress-label"><b>5 of 8 timings</b><span>No mismatch yet</span></div></div>'
    )
    card = (
        '<article class="cx-card" aria-label="Checking for a counterexample">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill working">Checking</span><span class="cx-meta">Started 12:04</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">Testing 8 ways to switch rows</h3>'
        + '<p class="cx-lede">Looking for a frame where the body shows a different pull request than the row and header. I’ll post the result here.</p>'
        + progress
        + P.facts([
            ("Repeats", "A mismatch is repeated 3 times before I call it."),
            ("Limit", "8 timings, 2 minutes after the build. Build time is separate."),
            ("Project", "Runs in a copy of Atlas. Nothing changes in your checkout."),
        ])
        + '<div class="cx-actions">'
        + P.a("Stop checking", "cx-cancelled", "cx-btn")
        + '<span class="cx-sub">You can keep writing. I’ll post the result here.</span>'
        + "</div>"
        + "</article>"
    )
    content = (
        P.USER
        + chief("I’m testing whether switching can show the old review. This runs in a copy of Atlas; your files stay as they are.")
        + card
    )
    return ('cx-probing', "Checking", "Bounded work inside the conversation: schedules, time limit, repeats and one stop control. The person can keep writing.",
            P.app(content, draft="Also check Issues."), False)


def frame_empty():
    card = (
        '<article class="cx-card" aria-label="No counterexample found">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill preview">No finding</span><span class="cx-meta">Today · 12:05</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">No mismatch in 8 timings</h3>'
        + '<p class="cx-lede">All 8 timings kept #42 in the panel. I found no counterexample for A + B on main @ 7c2a91.</p>'
        + P.facts([
            ("Checked", "8 timings: reply order, warm and cold cache, rapid switching and switching back."),
            ("Repeats", "3 for any mismatch. None occurred."),
            ("Not covered", "Other screens, replies slower than 2 s, or three changes together."),
            ("Project", "Ran in a copy of Atlas. Nothing changed."),
        ])
        + '<p class="cx-note">No failure was recorded, no repair was sent and no rule was added. This only covers the timings above.</p>'
        + '<div class="cx-actions">'
        + P.btn("Open test", "cx-linkbtn", title="Opens the saved test in Code")
        + P.btn("View the 8 timings", "cx-linkbtn", title="Shows the timings that ran")
        + "</div>"
        + P.evidence("Atlas · main @ 7c2a91", "8 of 8 timings", "3 repeats each", "runner 0.4.2")
        + "</article>"
    )
    content = (
        P.USER
        + chief("I couldn’t make the old review appear in these timings. I’m not calling it a pass.")
        + card
    )
    return ('cx-empty', "No finding", "A bounded result with what was and was not covered. It is not a pass and sends no repair.",
            P.app(content), False)


def frame_error():
    card = (
        '<article class="cx-card" aria-label="Runner unavailable">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill failed">Couldn’t check</span><span class="cx-meta">Today · 12:04</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">The runner didn’t answer</h3>'
        + '<p class="cx-lede">Dispatch stopped before any timing ran. No result was recorded and nothing in Atlas changed.</p>'
        + P.facts([
            ("Runner", "Capability check failed · runner 0.4.2"),
            ("Timings", "None ran"),
            ("Project files", "Unchanged"),
        ])
        + '<p class="cx-note">I didn’t record a pass or a failure and didn’t ask Builder to fix anything.</p>'
        + '<div class="cx-actions">'
        + P.a("Try again", "cx-probing", "cx-btn cx-btn-primary")
        + P.btn("Runner setup", "cx-btn", title="Opens runner settings")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "no result", "runner unavailable")
        + "</article>"
    )
    content = (
        P.USER
        + chief("I couldn’t test the switch. The browser runner isn’t available for Atlas.")
        + card
    )
    return ('cx-error', "Runner unavailable", "When the runner can’t be verified, no result is recorded. Retry is the only forward path; nothing is marked as passing.",
            P.app(content), False)


def frame_cancelled():
    card = (
        '<article class="cx-card" aria-label="Check stopped">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill preview">Stopped</span><span class="cx-meta">Today · 12:05</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">Stopped after 3 of 8 timings</h3>'
        + '<p class="cx-lede">No mismatch showed in the three timings that finished. The other five weren’t tested.</p>'
        + P.facts([
            ("Finished", "3 of 8 timings"),
            ("Mismatch", "None in the finished timings"),
            ("Not tested", "5 timings"),
            ("Result", "None recorded"),
        ])
        + '<p class="cx-note">I didn’t record a pass, didn’t send a repair and kept the partial runs for this check only.</p>'
        + '<div class="cx-actions">'
        + P.a("Run the full check", "cx-probing", "cx-btn cx-btn-primary")
        + P.btn("View finished runs", "cx-linkbtn", title="Shows the three finished runs")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "3 of 8 timings", "no result")
        + "</article>"
    )
    content = (
        P.USER
        + chief("I stopped the check when you asked. Nothing is confirmed.")
        + card
    )
    return ('cx-cancelled', "Stopped", "Partial counts stay visible and clearly labelled as not a result. No pass and no repair.",
            P.app(content), False)


def frame_stale():
    content = (
        P.USER
        + chief("Atlas main changed after this replay. I can’t use it to choose.")
        + P.stale_card()
    )
    return ('cx-stale', "Needs replay", "The revision changed after the paired replay. Choices wait for a current replay; Decide later and Dismiss still record no rule. The old replay is kept and labelled.",
            P.app(content), False)


def frame_inconclusive():
    repeats = (
        '<div class="cx-repeats">'
        + '<div class="cx-repeat"><span class="cx-pill failed">Mismatch</span><span>Repeat 1 · body showed #41 while #42 was selected</span></div>'
        + '<div class="cx-repeat"><span class="cx-pill failed">Mismatch</span><span>Repeat 2 · body showed #41 while #42 was selected</span></div>'
        + '<div class="cx-repeat"><span class="cx-pill done">Match</span><span>Repeat 3 · #42 stayed in the panel</span></div>'
        + "</div>"
    )
    card = (
        '<article class="cx-card" aria-label="Inconclusive result">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill waiting">Inconclusive</span><span class="cx-meta">Today · 12:04</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B · Reviews</span></div>'
        + '<h3 class="cx-title">Two repeats showed #41. One didn’t.</h3>'
        + '<p class="cx-lede">Same steps, same build and same saved list. The mismatch didn’t reproduce every time, so I can’t call it a failure.</p>'
        + repeats
        + P.facts([
            ("Result", "Inconclusive. Not a failure and not a pass."),
            ("Recorded", "No repair sent. No rule changed."),
        ])
        + '<p class="cx-note">Timeouts, missing observations and incomplete fixtures are reported the same way, with the cause named.</p>'
        + '<div class="cx-actions">'
        + P.a("Run 3 more repeats", "cx-probing", "cx-btn cx-btn-primary")
        + P.btn("View the 3 runs", "cx-linkbtn", title="Shows the three repeats")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "3 repeats", "runner 0.4.2")
        + "</article>"
    )
    content = (
        P.USER
        + chief("The flash showed in two of three repeats. I can’t call it repeatable yet.")
        + card
    )
    return ('cx-inconclusive', "Inconclusive", "Repeats disagreed. The result is neither failure nor pass, and repairs and rules do not change.",
            P.app(content), False)

def frame_narrow():
    card = (
        '<article class="cx-card cx-pair" aria-label="Counterexample with replay">'
        + '<div class="cx-head"><span class="cx-kind">' + P.ic("pulse") + 'Counterexample</span>'
        + '<span class="cx-pill failed">Fails</span><span class="cx-meta">3 of 3 repeats</span>'
        + '<span class="grow"></span><span class="cx-meta">A + B</span></div>'
        + '<h3 class="cx-title">The body still shows #41 while #42 is selected</h3>'
        + '<p class="cx-lede">The reply for #41 lands last and replaces the body and the enabled action. The final screen is correct.</p>'
        + P.finding_replay(initial=3, layout="stack")
        + text_version()
        + P.rule()
        + '<div class="cx-actions">'
        + P.a("Which changes caused it", "cx-cause", "cx-btn cx-btn-primary", glyph="arrow-right")
        + P.btn("Open test", "cx-linkbtn", title="Opens the saved test in Code")
        + "</div>"
        + P.evidence("Atlas · main @ e421c7", "3 of 3 repeats", "runner 0.4.2")
        + "</article>"
    )
    content = (
        P.USER
        + chief("I reproduced it. The selected row says #42 while the body still shows #41. It lasted one sampled frame.")
        + card
    )
    return ('cx-narrow', "Narrow · finding", "390 px: the expanded finding and replay run edge to edge in the transcript. The selected row sits above the detail; controls and the text version stay reachable.",
            P.app(content, narrow=True), True)


def frame_narrow_pair():
    content = (
        P.USER
        + chief("Two fixes both keep #42 correct. Pick what should happen while #42 loads.")
        + P.pair_card()
    )
    return ('cx-narrow-pair', "Narrow · paired question", "390 px: fixes stack, one timeline still moves both, and choices stay equal weight and full width.",
            P.app(content, narrow=True, count=1, decision=1), True)


def frame_keyboard():
    content = (
        P.USER
        + chief("Two fixes both keep #42 correct. Pick what should happen while #42 loads.")
        + P.pair_card(focus=True)
    )
    notes = P.notes_block(
        "Keyboard and focus",
        "<h3>Focus order in the card</h3>"
        "<ol>"
        "<li>Play, then Step back. In reduced motion Play is hidden, so Step back comes first.</li>"
        "<li>The timeline. Arrow keys step one frame; Home and End jump to the ends.</li>"
        "<li>Step forward.</li>"
        "<li>Fix 1’s Choose button, then Fix 2’s Choose button.</li>"
        "<li>Accept both, Decide later, Dismiss, then the What this answer saves link.</li>"
        "<li>Then the composer and its own controls.</li>"
        "</ol>"
        "<h3>Keys</h3>"
        "<ul>"
        "<li><kbd>Tab</kbd> / <kbd>Shift</kbd> + <kbd>Tab</kbd> move through the card in reading order.</li>"
        "<li><kbd>←</kbd> / <kbd>→</kbd> on the timeline step one frame. Both fixes, the caption and the verdict move together.</li>"
        "<li><kbd>Home</kbd> / <kbd>End</kbd> jump to the first or last frame.</li>"
        "<li><kbd>Space</kbd> or <kbd>Enter</kbd> on Play starts or pauses playback. Play always starts at 0.0 s.</li>"
        "<li><kbd>Space</kbd> or <kbd>Enter</kbd> on a choice records it. Focus stays on the choice and the result is announced.</li>"
        "<li><kbd>Esc</kbd> closes the sidebar drawer in a narrow window and returns focus to its trigger. No decision is a modal, so Escape never dismisses one.</li>"
        "</ul>"
        "<h3>Rules</h3>"
        "<ul>"
        "<li>The ring is the shared 2 px focus ring; this frame shows it on the timeline. Tab next reaches Step forward, then Fix 1’s Choose button.</li>"
        "<li>Focus never moves on its own. After a choice, the other controls become unavailable and the saved result appears in a status region.</li>"
        "<li>The timeline, Play and the step buttons are native controls; no extra shortcuts replace browser or operating-system ones.</li>"
        "<li>Each screen is a labelled image. The caption, the text version and “The difference in words” carry the same facts, so the replay is never the only way to learn the difference.</li>"
        "</ul>",
    )
    return ('cx-keyboard', "Keyboard and focus", "Focus order, frame stepping and the decision controls. The ring is shown on the timeline; Tab next reaches Step forward, then Fix 1’s Choose button.",
            P.app(content, count=1, decision=1) + notes, False)


def frame_motion():
    content = (
        P.USER
        + chief("Two fixes both keep #42 correct. Pick what should happen while #42 loads.")
        + P.pair_card(reduced=True)
    )
    notes = P.notes_block(
        "Reduced motion",
        "<h3>What changes</h3>"
        "<ul>"
        "<li>Play is hidden and replaced by Step back and Step forward. The timeline, caption, choices and text stay.</li>"
        "<li>Frames switch immediately. No cross-fade, slide, progress animation or face motion runs.</li>"
        "<li>Playback never starts by itself. In normal motion it advances one frame every 0.5 s and stops on the last frame; Play always begins at 0.0 s.</li>"
        "<li>In normal motion the screen swap fades over 120 ms and the timeline fill moves over 180 ms. Nothing loops.</li>"
        "</ul>"
        "<h3>Where it applies</h3>"
        "<ul>"
        "<li>Both fixes move together under reduced motion: one step or one arrow key changes every pane and the caption at once.</li>"
        "<li>The product follows the operating system’s reduce-motion setting and its own Reduce motion setting. This gallery’s Reduce motion box previews the same state.</li>"
        "<li>Faces hold still. Status is always written as a pill and a sentence, never shown by motion alone.</li>"
        "</ul>",
    )
    return ('cx-motion', "Reduced motion", "The same paired question with Play replaced by frame steps. Frames switch immediately; the caption and text explanation carry the difference.",
            P.app(content, count=1, decision=1, attrs=' data-cx-reduce="true"') + notes, False)


BUILDERS = [
    ("Finding", frame_finding, "Finding"),
    ("Finding", frame_replay, "Replay"),
    ("Finding", frame_cause, "Which changes caused it"),
    ("Decision", frame_pair, "Two valid fixes"),
    ("Decision", frame_decided, "After you choose"),
    ("Decision", frame_outcomes, "What each answer saves"),
    ("Repair", frame_repair, "Repair ownership"),
    ("Repair", frame_loop_stopped, "Repair stopped"),
    ("States", frame_probing, "Checking"),
    ("States", frame_empty, "No finding"),
    ("States", frame_error, "Runner unavailable"),
    ("States", frame_cancelled, "Stopped"),
    ("States", frame_stale, "Needs replay"),
    ("States", frame_inconclusive, "Inconclusive"),
    ("Narrow · 390 px", frame_narrow, "Narrow · finding"),
    ("Narrow · 390 px", frame_narrow_pair, "Narrow · paired question"),
    ("Keyboard & motion", frame_keyboard, "Keyboard and focus"),
    ("Keyboard & motion", frame_motion, "Reduced motion"),
]

INTRO = (
    '<p class="cx-intro"><b>Native Counterexamples inside the Crew conversation.</b> Every frame is a state of one thread, '
    "Atlas / Review flash: the Chief reports what broke, plays the replay, narrows the cause, asks only when two valid "
    "behaviors differ, and keeps repair bounded. Design version v1 · 16 December 2026 · built on Orbyn Engineering Pass 617 "
    "and tokens v2.0.0. Theme switches Light, Dark and Dim for the whole page; Reduce motion previews the reduced replay. "
    'The frame and state map, decision semantics and app-PR citation are in the '
    '<a href="../briefs/counterexamples-designs/README.md">Counterexamples brief</a>.</p>'
)


def stylesheet():
    css = be.styles()
    for name, theme in TOKENS["themes"].items():
        pills = theme["statusPills"]
        decls = "".join(
            f"--cx-{key}-bg:{pills[key]['bg']};--cx-{key}-text:{pills[key]['text']};"
            for key in ("working", "done", "waiting", "failed", "preview")
        )
        css += f'.app[data-th="{name}"]{{{decls}}}\n'
    return css + "\n" + (KIT / "counterexamples/cx.css").read_text()


def build():
    sections = {}
    nav = []
    all_ids = []
    for group, builder, short in BUILDERS:
        fid, title, note, body, narrow = builder()
        sections[fid] = P.section(fid, title, note, body, narrow=narrow)
        all_ids.append(fid)
        group_list = next((pairs for g, pairs in nav if g == group), None)
        if group_list is None:
            group_list = []
            nav.append((group, group_list))
        group_list.append((fid, short))

    body = []
    for group, pairs in nav:
        body.append(f'<p class="cx-group">{P.esc(group)}</p>')
        for fid, _ in pairs:
            body.append(sections[fid])

    js = (KIT / "counterexamples/cx.js").read_text()
    html = (
        '<!doctype html>\n<html lang="en" data-theme="light"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<meta name="artifact-version" content="{P.VERSION}">\n'
        f'<title>Orbyn Counterexamples · {P.VERSION}</title>\n'
        f"<style>{stylesheet()}</style></head>\n"
        "<body>\n"
        + P.header(be.LOGO)
        + "\n"
        + P.toc(nav)
        + '\n<main class="cx-main">\n'
        + INTRO
        + "\n"
        + "\n".join(body)
        + "\n</main>\n"
        + f"<script>{js}</script>\n</body></html>\n"
    )
    ART.write_text(html)
    BRIEF.mkdir(parents=True, exist_ok=True)
    (BRIEF / "ids.txt").write_text("\n".join(all_ids) + "\n")
    brief = BRIEF / "README.md"
    if brief.exists():
        text = brief.read_text()
        missing = [fid for fid in all_ids if f"`{fid}`" not in text]
        if missing:
            raise SystemExit("brief misses frame ids: " + ", ".join(missing))
    print(f"Built {len(all_ids)} Counterexamples frames -> {ART.relative_to(ROOT)} ({len(html):,} bytes)")


if __name__ == "__main__":
    build()
