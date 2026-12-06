#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 551: reconcile 8 Page 1 frames in artifacts/engineer-designs.html
(unmanaged-thread-open, unmanaged-thread-first-action, t-gate, t-gate-log,
x-gate-running, x-gate-passed, x-gate-selected, x-gate-error) with shipped
orbyn-engineering#2989 (merge 78686d1f7, Pass 508 unmanaged thread notices +
task review gate panel).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 551 (app #2989, merge 78686d1f7)."

SPECS = {
    "unmanaged-thread-open": {
        "old_h2": "<h2>Unmanaged thread: opened, the one mode (Planned)</h2>",
        "new_h2": '<h2>Unmanaged thread: opened, the one mode<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: Planned. A person opens a thread whose engine acts without Orbyn "
            "asking (Kiro here; the words take the engine’s name). Built (Beta), as the app draws "
            "it. Under the composer the context row draws the word Unmanaged (a shield-off icon, "
            "warning tone) with the note “Orbyn cannot ask before Kiro acts.” where the access "
            "control would be (built, #1170 and #1171), the model pick carries an Unmanaged label "
            "(built), and there is no profile picker. Planned: the thread’s one mode, shown as the "
            "pick “No approvals (Kiro)”: dimmed, it cannot be opened, and a one-line reason shows "
            "on hover or focus. Since unmanaged-modes (#1205) a silent engine reports "
            "modes=[no_approvals], but the composer draws that pick only for an engine that never "
            "asks and is not managed:false, so for Kiro the pick and its hover reason are not "
            "built. There is no Supervised, Auto edits, Auto or Full access row: none describes "
            "this engine. No autopilot claim. A read-only history of such a thread is "
            "engine-picker-thread-history. Code read (app origin/main a67f53615): "
            "web/src/features/thread/composer/{Composer,ComposerBar,ComposerContext,useEngineGate}.tsx, "
            "features/cursorthread/{NoticeCard,ModeRefusedCard,EngineNote}.tsx, "
            "product/composer/access.ts, product/engines/unmanaged.ts; "
            "crates/orbyn-core/src/agents/{driver/acp/mod.rs,engines/notice.rs}, "
            "conversation/runs/never_asks_tests.rs (#1205). Pass 352 (app origin/main e306c7492). "
            "Designer spec: opening an existing unmanaged-engine thread displays the non-blocking "
            "Unmanaged header pill and keeps the composer active without repeating the per-project "
            "first-run notice (unmanaged-thread-first-action). Pass 508.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2989, merge 78686d1f7): opening an existing "
            "unmanaged-engine thread (Kiro here; the words take the engine’s name) keeps "
            "ComposerContext visible in web/src/features/thread/composer/Composer.tsx even when "
            "showContext=false (via !unmanaged || side), displays the non-blocking Unmanaged "
            "header pill in TopBar (web/src/features/thread/ThreadView.tsx), and keeps the "
            "composer active without repeating the per-project first-run notice "
            "(“Before the first Kiro run”). Under the composer, the context row draws Unmanaged "
            "with “Orbyn cannot ask before Kiro acts.”, the model pick carries an Unmanaged "
            "label, and Profile: and Permissions: controls are absent. Verified in jsdom "
            "(web/src/features/thread/UnmanagedThread.test.tsx: "
            "‘unmanaged-thread-open (Pass 508): displays the non-blocking Unmanaged header pill "
            "and keeps the composer active without repeating the first-run notice’). Caveat "
            "(Planned): the disabled “No approvals (Kiro)” mode pick drawn in the mockup remains "
            "Planned (omitted in the app; Permissions: is absent). There is no Supervised, Auto "
            "edits, Auto or Full access row, and no autopilot claim; a read-only history of such "
            "a thread is engine-picker-thread-history. Pass 352 (app origin/main e306c7492). "
            f"{PIN}</p>"
        ),
        "stage_reps": [],
    },
    "unmanaged-thread-first-action": {
        "old_h2": "<h2>Unmanaged thread: the first action, no approval asked (Planned)</h2>",
        "new_h2": '<h2>Unmanaged thread: the first action, no approval asked<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: Planned. Continue was pressed and the engine ran a command. The "
            "tool row reads like any other and no approval card appears, because Orbyn cannot ask "
            "before this engine acts: that is the difference from a managed thread. Once, under "
            "the first row, a neutral note carries the label and the ruled sentence (a plain line, "
            "not a warning). It is not repeated on later rows. The note row is not built: the web "
            "draws no first-action note for an engine like this (in the app today a notice row of "
            "this kind exists only for a terminal engine: “This engine runs in a terminal. Orbyn "
            "cannot review its actions.”). Built (Beta) in this picture: the word Unmanaged with "
            "the note in the context row and the Unmanaged label on the model pick. Planned: the "
            "mode pick “No approvals (Kiro)”, as in unmanaged-thread-open; the app draws none for "
            "an engine marked unmanaged. Code read (app origin/main a67f53615): "
            "web/src/features/thread/composer/{Composer,ComposerBar,ComposerContext,useEngineGate}.tsx, "
            "features/cursorthread/{NoticeCard,ModeRefusedCard,EngineNote}.tsx, "
            "product/composer/access.ts, product/engines/unmanaged.ts; "
            "crates/orbyn-core/src/agents/{driver/acp/mod.rs,engines/notice.rs}, "
            "conversation/runs/never_asks_tests.rs (#1205). Pass 352 (app origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2989, merge 78686d1f7): "
            "web/src/features/thread/UnmanagedFirstAction.tsx, "
            "web/src/features/thread/Transcript.tsx, and web/src/styles/thread-ask.css render "
            "a neutral once-per-thread note row (role=&quot;note&quot;, "
            "aria-label=&quot;Unmanaged first action&quot;, .unmanaged-first-action) directly "
            "beneath the first tool action with “Unmanaged” and “Orbyn cannot ask before Kiro "
            "acts.”, never repeated on later rows or turns, and skipped for managed engines or "
            "when a terminal :unmanaged notice (“This engine runs in a terminal. Orbyn cannot "
            "review its actions.”) already exists. Verified in jsdom "
            "(web/src/features/thread/UnmanagedThread.test.tsx: "
            "‘renders a neutral once-only note beneath the first tool action and never repeats it "
            "on later rows or turns’ and ‘does not draw the unmanaged first-action note for a "
            "managed engine or when a terminal unmanaged notice already exists’). The context row "
            "note and Unmanaged label on the model pick are built; the disabled “No approvals "
            "(Kiro)” mode pick drawn in the mockup remains Planned (omitted; Permissions: is "
            f"absent). Pass 352 (app origin/main e306c7492). {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "t-gate": {
        "old_h2": '<h2>Review gate in a thread<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Review gate in a thread<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: The gate runs before an agent commits. Findings sit in the side "
            "panel, ranked. Pass 351 (app origin/main e306c7492). Designer spec: task gate bar "
            "shows check progress (x-gate-running), pass (x-gate-passed), selected check log "
            "(t-gate-log / x-gate-selected), and failure (x-gate-error) with plain exit code and "
            "no automatic retry. Pass 508.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2989, merge 78686d1f7): the thread task gate bar and "
            "Review gate panel are built across web/src/features/panels/gate/TaskGateBar.tsx, "
            "GatePanel.tsx, gateClient.ts (useThreadGate with synchronous threadId scoping and "
            "double-click/busy guards), gateTypes.ts, and gate.css (design tokens only), wired "
            "into PanelHost.tsx, PanelBody.tsx, strip/tabs.ts ({ id: &quot;gate&quot;, label: "
            "&quot;Review gate&quot; }, hidden when no gate exists), and ThreadView.tsx covering "
            "check progress (x-gate-running), pass (x-gate-passed), selected check log and "
            "findings (x-gate-selected / t-gate-log), and failure (x-gate-error). Verified in "
            "web/src/features/panels/gate/GatePanel.test.tsx. The web UI and gateClient adapter "
            "are built and jsdom-tested; the service/daemon gate runner backend stays wired via "
            f"gateApi(). Pass 351 (app origin/main e306c7492). {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "x-gate-running": {
        "old_h2": '<h2>Review gate: reviewing<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Review gate: reviewing<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no spec yet for what the review gate reviews or who runs the "
            "review (Lead ruling, pass 315); nothing in the app draws it. The gate reads the "
            "staged diff before the commit. The steps show where it is; there is no bar or "
            "percentage because the gate does not report one. The commit waits. Pass 315 (app "
            "origin/main 446cfc176).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2989, merge 78686d1f7): GatePanel.tsx and "
            "TaskGateBar.tsx render running review steps without a percentage bar (no "
            "progressbar) while the commit waits until checks pass or you choose Commit anyway, "
            "with Cancel review wired via gateClient. Verified in "
            "web/src/features/panels/gate/GatePanel.test.tsx "
            "‘x-gate-running: shows check progress steps without a percentage bar and cancels on "
            "click’. The web UI and gateClient adapter are built and jsdom-tested; the "
            "service/daemon gate runner backend stays wired via gateApi(). Pass 315 (app "
            f"origin/main 446cfc176). {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "x-gate-passed": {
        "old_h2": '<h2>Review gate: passed<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Review gate: passed<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no spec yet for what the review gate reviews or who runs the "
            "review (Lead ruling, pass 315); nothing in the app draws it. A pass is quiet and "
            "short. The commit goes ahead. Pass 315 (app origin/main 446cfc176).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2989, merge 78686d1f7): GatePanel.tsx and "
            "TaskGateBar.tsx render the quiet pass summary (“No findings”, elapsed time, and file "
            "summary), the checks key-value card, Commit, and See full review. Verified in "
            "web/src/features/panels/gate/GatePanel.test.tsx "
            "‘x-gate-passed: displays quiet pass summary, checks card, Commit and See full "
            "review’. The web UI and gateClient adapter are built and jsdom-tested; the "
            "service/daemon gate runner backend stays wired via gateApi(). Pass 315 (app "
            f"origin/main 446cfc176). {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "x-gate-selected": {
        "old_h2": '<h2>Review gate: finding opened<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Review gate: finding opened<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no spec yet for what the review gate reviews or who runs the "
            "review (Lead ruling, pass 315); nothing in the app draws it. Pick a finding to see "
            "the line, why it matters and the fix. The gate is not in the app, so its states take "
            "no colour: amber is only for Needs you. Pass 315 (app origin/main 446cfc176).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2989, merge 78686d1f7): GatePanel.tsx and "
            "TaskGateBar.tsx render keyboard-selectable findings (ArrowUp/ArrowDown/Home/End), "
            "the suggested fix hunk, check log &lt;pre&gt; with plain exit code, Apply fix, "
            "Dismiss, Commit anyway, and Ask the agent to fix. Styling stays strictly on design "
            "tokens without literal colors or the faint step token (high uses --color-danger, "
            "medium uses --color-warnText, low uses --color-muted). Verified in "
            "web/src/features/panels/gate/GatePanel.test.tsx "
            "‘x-gate-selected / t-gate: supports keyboard selection, shows hunk and check log "
            "with plain exit code, and applies or dismisses’ and "
            "‘keeps gate.css strictly on design tokens without literal colors or the faint step "
            "token’. Pass 315 (app origin/main 446cfc176). "
            f"{PIN}</p>"
        ),
        "stage_reps": [],
    },
    "x-gate-error": {
        "old_h2": '<h2>Review gate: couldn’t run<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Review gate: couldn’t run<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no spec yet for what the review gate reviews or who runs the "
            "review (Lead ruling, pass 315); nothing in the app draws it. If the reviewer model "
            "can’t run, say so in red and let the person choose. The gate never passes silently. "
            "Pass 315 (app origin/main 446cfc176).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2989, merge 78686d1f7): GatePanel.tsx and "
            "TaskGateBar.tsx render the failure alert with plain exit code, manual-only Retry "
            "(never retrying automatically on mount or failure), Open Providers, and Commit "
            "anyway. Verified in web/src/features/panels/gate/GatePanel.test.tsx "
            "‘x-gate-error: shows plain exit code, manual Retry with no automatic retry, Open "
            "Providers, and Commit anyway’. The web UI and gateClient adapter are built and "
            "jsdom-tested; the service/daemon gate runner backend stays wired via gateApi(). "
            f"Pass 315 (app origin/main 446cfc176). {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "t-gate-log": {
        "old_h2": '<h2>Review gate history<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Review gate history<span class="sbb-label">Planned</span></h2>',
        "old_p": (
            "<p>Not for the beta: Every review, its result and the one that couldn’t run. "
            "Pass 351 (app origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Not for the beta (standalone Review gate history tool view remains Planned): "
            "every review, its result and the one that couldn’t run. Cross-reference: inline "
            "selected check logs (gate-log) inside TaskGateBar and GatePanel shipped Beta in "
            "orbyn-engineering#2989 (78686d1f7; see t-gate and x-gate-selected). "
            f"Pass 351 (app origin/main e306c7492). {PIN}</p>"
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
    assert bal(s) == 0, (i, "section tag imbalance", bal(s))
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 551: already applied (0 changes)")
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
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 551 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
