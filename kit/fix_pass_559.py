#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 559: reconcile 6 pb-h16 Page 1 frames in artifacts/engineer-designs.html
(pb-h16-agent-active, pb-h16-agent-paused, pb-h16-handed-back,
pb-h16-agent-active-narrow, pb-h16-agent-paused-narrow, pb-h16-human-hold)
with shipped orbyn-engineering#2999 (a5b60622a34, Pass 504 agent takeover pause
and hand-back resume banner). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 559 (app #2999, merge a5b60622a)."

SPECS = {
    "pb-h16-agent-active": {
        "old_h2": '<h2>Browser panel: an agent is using the page<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Browser panel: an agent is using the page<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no service signal and no pause spec yet (Lead ruling, pass 325); "
            "the Browser panel draws none of this agent-control state. Planned. Two parts, one built. "
            "Built: when the agent clicks or scrolls on the page its pointer is drawn on the picture "
            "for about 0.7 s (the dwell and the click ring; AgentCursor.tsx, parity H6), and clears "
            "with a new page or a resize; this frame now draws it as the app does, an arrow with a "
            "ring, where it drew a blue circle before; what the app shows today is "
            "pb-h16-agent-cursor. Not built: the footer that says an agent is using the page and "
            "offers Take control (the Hand button is the only Take control today). The service gives "
            "the web no sign that an agent is on a tab (control is human or none; opened_by only "
            "says who opened it), so the footer needs a signal from the service first (parity H16 "
            "keeps it Planned). Service: a tab’s control is one of two words, “human” while a person "
            "holds the page and “none” otherwise (PreviewTab.control, tabs.rs set_control), the same "
            "for every window that lists the tab; there is no agent-held, paused or handing-back "
            "state. Input needs the person to hold the page, else the service answers 400 “Take "
            "control of this page first.” (crates/orbynd/tests/preview.rs "
            "a_tab_streams_frames_and_a_person_must_take_it_to_click asserts the 400, not the "
            "sentence). An agent acts on a page with orbyn_preview_act (click, type, scroll) and "
            "orbyn_preview_evaluate behind the tool approval; those calls never read the control "
            "word, so taking control does not pause them (docs/architecture.md: taking control “does "
            "not suspend approved agent actions”; crates/orbynd/tests/preview.rs "
            "a_page_is_read_and_driven_by_an_agent). Sample: names and page are examples. Read from "
            "the source with git show; the app was not run. Pass 222 (app origin/main 929bda5ce). "
            "Pass 325 (app origin/main 36579c5d6). Designer spec: while an agent drives Preview, show "
            'the blue focus ring and top banner "Agent is using Preview" with a "Take over" button; '
            "pressing Take over pauses agent browser actions immediately without reloading the page. "
            "Pass 504.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested + Rust preview tests; app #2999, merge a5b60622a): when the agent "
            "clicks or scrolls on the page its pointer is drawn on the picture for about 0.7 s "
            "(the dwell and the click ring; AgentCursor.tsx, parity H6), and clears with a new page "
            "or a resize (arrow with a ring, also shown in pb-h16-agent-cursor). Implemented across "
            "web/src/features/panels/browser/{AgentControlBanner,BrowserPanel,PageView}.tsx, "
            "web/src/styles/browser.css (outline: 2px solid var(--color-blueSolid) on "
            ".browser-frame[data-agent-active]), crates/orbyn-contracts/src/preview.rs &amp; "
            'crates/orbyn-core/src/browser/preview/{mod,tabs}.rs (PreviewTab.agent_control '
            '"active" | "paused" | "handed_back"). AgentControlBanner renders above the frame '
            '("Agent is using Preview" + "Take over") while the toolbar keeps the Hand toggle '
            "(Take control / Give control back); pressing Take over pauses pending agent browser "
            "actions immediately without reloading the page. Verified in "
            "web/src/features/panels/browser/BrowserPanel.control.test.tsx: "
            "'pb-h16-agent-active and pb-h16-handed-back: transitions through agent-active -&gt; "
            "Take over -&gt; Hand back -&gt; handed-back', 'guards double-clicks with busy state "
            "during Take over and Hand back', 'shows an alert and preserves state when Take over or "
            "Hand back is refused', and 'keeps keyboard focus on the banner action button across "
            "Take over -&gt; Hand back'; and in crates/orbyn-core/src/browser/preview/tests.rs: "
            "'agent_takeover_pauses_agent_actions_and_handback_resumes_without_reloading'. "
            "Sample: names and page are examples. Pass 222 (app origin/main 929bda5ce). Pass 325 "
            f"(app origin/main 36579c5d6). Pass 504 shipped in {PIN}</p>"
        ),
        "stage_reps": [
            (
                '<div class="pb-foot"><i class="spin" aria-label="Working"></i>'
                "<span>Claude Code is using this page</span>"
                '<span class="pb-sp"></span>'
                '<span class="ghost sm" role="button">Take control</span></div>',
                '<div class="pb-foot"><i class="spin" aria-label="Working"></i>'
                "<span>Agent is using Preview</span>"
                '<span class="pb-sp"></span>'
                '<span class="ghost sm" role="button">Take over</span></div>',
            ),
        ],
    },
    "pb-h16-agent-paused": {
        "old_h2": '<h2>Browser panel: paused because you took control<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Browser panel: paused because you took control<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no service signal and no pause spec yet (Lead ruling, pass 325); "
            "the Browser panel draws none of this agent-control state. Planned, and not what the "
            "service does. The frame draws taking control pausing the agent: the footer “Paused. You "
            "are in control.” with Hand back (the words of the device panel’s paused footer, "
            "device-agent-paused), the agent’s next call waiting and the thread saying “Waiting for "
            "you”. Today nothing pauses: an approved agent click lands while the person holds the "
            "page, and the thread shows no waiting. The pressed Hand button is built "
            "(pb-h16-human-hold). The pause itself needs a service change (a wait the agent’s calls "
            "honour, a state the tab reports) and a ruling that the pause is wanted; until then this "
            "is a proposal. Service: a tab’s control is one of two words, “human” while a person "
            "holds the page and “none” otherwise (PreviewTab.control, tabs.rs set_control), the same "
            "for every window that lists the tab; there is no agent-held, paused or handing-back "
            "state. Input needs the person to hold the page, else the service answers 400 “Take "
            "control of this page first.” (crates/orbynd/tests/preview.rs "
            "a_tab_streams_frames_and_a_person_must_take_it_to_click asserts the 400, not the "
            "sentence). An agent acts on a page with orbyn_preview_act (click, type, scroll) and "
            "orbyn_preview_evaluate behind the tool approval; those calls never read the control "
            "word, so taking control does not pause them (docs/architecture.md: taking control “does "
            "not suspend approved agent actions”; crates/orbynd/tests/preview.rs "
            "a_page_is_read_and_driven_by_an_agent). Sample: names and page are examples. Read from "
            "the source with git show; the app was not run. Pass 222 (app origin/main 929bda5ce). "
            "Pass 325 (app origin/main 36579c5d6).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested + Rust preview tests; app #2999, merge a5b60622a): taking control "
            "pauses pending agent preview actions without reloading the page. Implemented in "
            'web/src/features/panels/browser/AgentControlBanner.tsx (data-agent-state="paused", '
            '"You have control" + "Hand back"), BrowserPanel.tsx, PageView.tsx (pressed Hand '
            "button, pb-h16-human-hold), and crates/orbyn-core/src/browser/preview/{mod,tabs}.rs "
            "(AgentControlState::Paused, pausing pending agent preview actions without reloading "
            "the tab). Verified in web/src/features/panels/browser/BrowserPanel.control.test.tsx "
            "('pb-h16-agent-active and pb-h16-handed-back: transitions through agent-active -&gt; "
            "Take over -&gt; Hand back -&gt; handed-back', 'guards double-clicks with busy state "
            "during Take over and Hand back', 'shows an alert and preserves state when Take over or "
            "Hand back is refused') and crates/orbyn-core/src/browser/preview/tests.rs "
            "('agent_takeover_pauses_agent_actions_and_handback_resumes_without_reloading', "
            "'closing_a_paused_tab_unblocks_the_waiting_agent_call', and "
            "'finishing_an_agent_thread_unblocks_paused_wait_and_leaves_agent_control_idle'). "
            "Sample: names and page are examples. Pass 222 (app origin/main 929bda5ce). Pass 325 "
            f"(app origin/main 36579c5d6). Pass 504 shipped in {PIN}</p>"
        ),
        "stage_reps": [
            (
                '<div class="pb-foot"><svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>'
                "<span>Paused. You are in control.</span>"
                '<span class="pb-sp"></span>'
                '<span class="btn sm" role="button">Hand back</span></div>',
                '<div class="pb-foot"><svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>'
                "<span>You have control</span>"
                '<span class="pb-sp"></span>'
                '<span class="btn sm" role="button">Hand back</span></div>',
            ),
        ],
    },
    "pb-h16-handed-back": {
        "old_h2": '<h2>Browser panel: control handed back<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Browser panel: control handed back<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no service signal and no pause spec yet (Lead ruling, pass 325); "
            "the Browser panel draws none of this agent-control state. Planned, and only meaningful "
            "with the pause of pb-h16-agent-paused. Hand back (or the pressed Hand button) returns "
            "the page; for a few seconds the footer says so with no button and the thread runs "
            "again. Today giving control back only sets the tab’s control to “none”: nothing in the "
            "footer or the thread changes, and the agent was never waiting. The pointer is drawn as "
            "the app draws it (arrow and ring). Service: a tab’s control is one of two words, "
            "“human” while a person holds the page and “none” otherwise (PreviewTab.control, tabs.rs "
            "set_control), the same for every window that lists the tab; there is no agent-held, "
            "paused or handing-back state. Input needs the person to hold the page, else the service "
            "answers 400 “Take control of this page first.” (crates/orbynd/tests/preview.rs "
            "a_tab_streams_frames_and_a_person_must_take_it_to_click asserts the 400, not the "
            "sentence). An agent acts on a page with orbyn_preview_act (click, type, scroll) and "
            "orbyn_preview_evaluate behind the tool approval; those calls never read the control "
            "word, so taking control does not pause them (docs/architecture.md: taking control “does "
            "not suspend approved agent actions”; crates/orbynd/tests/preview.rs "
            "a_page_is_read_and_driven_by_an_agent). Sample: names and page are examples. Read from "
            "the source with git show; the app was not run. Pass 222 (app origin/main 929bda5ce). "
            "Pass 325 (app origin/main 36579c5d6). Designer spec: after the person takes over "
            'Preview, show "You have control" with a "Hand back" button that resumes the paused '
            "agent turn on the current page state. Pass 504.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested + Rust preview tests; app #2999, merge a5b60622a): Hand back (or "
            "the pressed Hand button) returns control to the agent and resumes paused agent "
            "preview actions on the current page state without reloading. Implemented in "
            "web/src/features/panels/browser/AgentControlBanner.tsx "
            '(data-agent-state="handed-back", showing "Handed back. Agent is continuing." for '
            "HANDED_BACK_WINDOW), BrowserPanel.tsx, and "
            "crates/orbyn-core/src/browser/preview/{mod,tabs}.rs. The pointer cue is drawn as the "
            "app draws it (arrow and ring; AgentCursor.tsx). Verified in "
            "web/src/features/panels/browser/BrowserPanel.control.test.tsx "
            "('pb-h16-agent-active and pb-h16-handed-back: transitions through agent-active -&gt; "
            "Take over -&gt; Hand back -&gt; handed-back', 'keeps keyboard focus on the banner "
            "action button across Take over -&gt; Hand back') and "
            "crates/orbyn-core/src/browser/preview/tests.rs "
            "('agent_takeover_pauses_agent_actions_and_handback_resumes_without_reloading'). "
            "Sample: names and page are examples. Pass 222 (app origin/main 929bda5ce). Pass 325 "
            f"(app origin/main 36579c5d6). Pass 504 shipped in {PIN}</p>"
        ),
        "stage_reps": [
            (
                '<div class="pb-foot"><i class="spin" aria-label="Working"></i>'
                "<span>Handed back. Claude Code is continuing.</span>"
                '<span class="pb-sp"></span></div>',
                '<div class="pb-foot"><i class="spin" aria-label="Working"></i>'
                "<span>Handed back. Agent is continuing.</span>"
                '<span class="pb-sp"></span></div>',
            ),
        ],
    },
    "pb-h16-agent-active-narrow": {
        "old_h2": '<h2>Browser panel in a 320 px panel: an agent is using the page<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Browser panel in a 320 px panel: an agent is using the page<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no service signal and no pause spec yet (Lead ruling, pass 325); "
            "the Browser panel draws none of this agent-control state. Planned. In a 320 px panel "
            "the footer (pb-h16-agent-active, not built) keeps its text and its button on one line; "
            "the address row keeps the page address, Pick, the Hand button and ⋯. The pointer cue "
            "is drawn as the app draws it. Service: a tab’s control is one of two words, “human” "
            "while a person holds the page and “none” otherwise (PreviewTab.control, tabs.rs "
            "set_control), the same for every window that lists the tab; there is no agent-held, "
            "paused or handing-back state. Input needs the person to hold the page, else the service "
            "answers 400 “Take control of this page first.” (crates/orbynd/tests/preview.rs "
            "a_tab_streams_frames_and_a_person_must_take_it_to_click asserts the 400, not the "
            "sentence). An agent acts on a page with orbyn_preview_act (click, type, scroll) and "
            "orbyn_preview_evaluate behind the tool approval; those calls never read the control "
            "word, so taking control does not pause them (docs/architecture.md: taking control “does "
            "not suspend approved agent actions”; crates/orbynd/tests/preview.rs "
            "a_page_is_read_and_driven_by_an_agent). Sample: names and page are examples. Read from "
            "the source with git show; the app was not run. Pass 222 (app origin/main 929bda5ce). "
            "Pass 325 (app origin/main 36579c5d6).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2999, merge a5b60622a): in a 320 px panel the banner "
            '(AgentControlBanner.tsx, "Agent is using Preview" + "Take over") keeps its text and '
            "button on a single line while the address row keeps the page address, Pick, the Hand "
            "button (Take control), and ⋯; the pointer cue is drawn as the app draws it. Styled "
            "in web/src/styles/browser.css (.browser-agent-banner, .browser-agent-banner-text, "
            ".browser-agent-banner .btn). Verified in "
            "web/src/features/panels/browser/BrowserPanel.control.test.tsx "
            "'pb-h16-agent-active-narrow: keeps banner text and button on a single line in a 320 px "
            "viewport'. Sample: names and page are examples. Pass 222 (app origin/main 929bda5ce). "
            f"Pass 325 (app origin/main 36579c5d6). Pass 504 shipped in {PIN}</p>"
        ),
        "stage_reps": [
            (
                '<div class="pb-foot"><i class="spin" aria-label="Working"></i>'
                "<span>Claude Code is using this page</span>"
                '<span class="pb-sp"></span>'
                '<span class="ghost sm" role="button">Take control</span></div>',
                '<div class="pb-foot"><i class="spin" aria-label="Working"></i>'
                "<span>Agent is using Preview</span>"
                '<span class="pb-sp"></span>'
                '<span class="ghost sm" role="button">Take over</span></div>',
            ),
        ],
    },
    "pb-h16-agent-paused-narrow": {
        "old_h2": '<h2>Browser panel in a 320 px panel: paused because you took control<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Browser panel in a 320 px panel: paused because you took control<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no service signal and no pause spec yet (Lead ruling, pass 325); "
            "the Browser panel draws none of this agent-control state. Planned, as "
            "pb-h16-agent-paused: in a 320 px panel “Paused. You are in control.” and Hand back share "
            "one line. The service does not pause agent calls today. Service: a tab’s control is one "
            "of two words, “human” while a person holds the page and “none” otherwise "
            "(PreviewTab.control, tabs.rs set_control), the same for every window that lists the "
            "tab; there is no agent-held, paused or handing-back state. Input needs the person to "
            "hold the page, else the service answers 400 “Take control of this page first.” "
            "(crates/orbynd/tests/preview.rs a_tab_streams_frames_and_a_person_must_take_it_to_click "
            "asserts the 400, not the sentence). An agent acts on a page with orbyn_preview_act "
            "(click, type, scroll) and orbyn_preview_evaluate behind the tool approval; those calls "
            "never read the control word, so taking control does not pause them "
            "(docs/architecture.md: taking control “does not suspend approved agent actions”; "
            "crates/orbynd/tests/preview.rs a_page_is_read_and_driven_by_an_agent). Sample: names "
            "and page are examples. Read from the source with git show; the app was not run. Pass "
            "222 (app origin/main 929bda5ce). Pass 325 (app origin/main 36579c5d6).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2999, merge a5b60622a): as pb-h16-agent-paused, in a "
            '320 px panel "You have control" and "Hand back" share one line in '
            "AgentControlBanner.tsx while agent preview actions stay paused without reloading. "
            "Styled in web/src/styles/browser.css (.browser-agent-banner, "
            ".browser-agent-banner-text, .browser-agent-banner .btn). Verified in "
            "web/src/features/panels/browser/BrowserPanel.control.test.tsx "
            "'pb-h16-agent-active-narrow: keeps banner text and button on a single line in a 320 px "
            'viewport\' (asserts Take over transitions to "You have control" + "Hand back" at '
            "320 px). Sample: names and page are examples. Pass 222 (app origin/main 929bda5ce). "
            f"Pass 325 (app origin/main 36579c5d6). Pass 504 shipped in {PIN}</p>"
        ),
        "stage_reps": [
            (
                '<div class="pb-foot"><svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>'
                "<span>Paused. You are in control.</span>"
                '<span class="pb-sp"></span>'
                '<span class="btn sm" role="button">Hand back</span></div>',
                '<div class="pb-foot"><svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>'
                "<span>You have control</span>"
                '<span class="pb-sp"></span>'
                '<span class="btn sm" role="button">Hand back</span></div>',
            ),
        ],
    },
    "pb-h16-human-hold": {
        "old_h2": '<h2>Browser panel: you hold the page<span class="sbb-label">Beta</span></h2>',
        "new_h2": '<h2>Browser panel: you hold the page<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Beta. With no agent on the page, Take control holds it for the person: the Hand "
            "button shows pressed, its label becomes Give control back, and the page takes clicks, "
            "keys, paste and the wheel (PageView.tsx forwards input only while the tab says human). "
            "Pressing it again gives control back; a quick second press sends nothing. The control "
            "word belongs to the tab, not to a window: every window that lists the tab shows it "
            "pressed once its list catches up, so this is not “this window only”. Web test: "
            "web/src/features/panels/browser/BrowserPanel.control.test.tsx “says Give control back, "
            "pressed, while the person holds the page, and sends the hand-back once”. Service: a "
            "tab’s control is one of two words, “human” while a person holds the page and “none” "
            "otherwise (PreviewTab.control, tabs.rs set_control), the same for every window that "
            "lists the tab; there is no agent-held, paused or handing-back state. Input needs the "
            "person to hold the page, else the service answers 400 “Take control of this page first.” "
            "(crates/orbynd/tests/preview.rs a_tab_streams_frames_and_a_person_must_take_it_to_click "
            "asserts the 400, not the sentence). An agent acts on a page with orbyn_preview_act "
            "(click, type, scroll) and orbyn_preview_evaluate behind the tool approval; those calls "
            "never read the control word, so taking control does not pause them "
            "(docs/architecture.md: taking control “does not suspend approved agent actions”; "
            "crates/orbynd/tests/preview.rs a_page_is_read_and_driven_by_an_agent). Sample: names "
            "and page are examples. Read from the source with git show; the app was not run. Pass "
            "222 (app origin/main 929bda5ce).</p>"
        ),
        "new_p": (
            "<p>Beta. With no agent on the page, Take control holds it for the person: the Hand "
            "button shows pressed, its label becomes Give control back, and the page takes clicks, "
            "keys, paste and the wheel (PageView.tsx forwards input only while the tab says human). "
            "Pressing it again gives control back; a quick second press sends nothing. The control "
            "word belongs to the tab, not to a window: every window that lists the tab shows it "
            "pressed once its list catches up, so this is not “this window only”. Web test: "
            "web/src/features/panels/browser/BrowserPanel.control.test.tsx “says Give control back, "
            "pressed, while the person holds the page, and sends the hand-back once”. Service: "
            'PreviewTab.control is “human” while a person holds the page and “none” otherwise '
            "(tabs.rs set_control), the same for every window that lists the tab; input needs the "
            "person to hold the page, else the service answers 400 “Take control of this page first.” "
            "(crates/orbynd/tests/preview.rs a_tab_streams_frames_and_a_person_must_take_it_to_click "
            "asserts the 400, not the sentence). Agent takeover state (PreviewTab.agent_control "
            '"active" | "paused" | "handed_back", added in app #2999 / merge a5b60622a) stays '
            "absent on an idle tab without an active agent, so no agent banner renders "
            "(pb-h16-agent-active / pb-h16-agent-paused show the active-agent banner flow). "
            "Verified in web/src/features/panels/browser/BrowserPanel.control.test.tsx "
            "'pb-h16-human-hold: shows no agent banner when a person holds an idle tab without an "
            "agent' and crates/orbyn-core/src/browser/preview/tests.rs "
            "'human_hold_without_agent_keeps_agent_control_absent'. Sample: names and page are "
            f"examples. Pass 222 (app origin/main 929bda5ce). {PIN}</p>"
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
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:], re.DOTALL):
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
    h2_before = re.search(r"<h2>.*?</h2>", o, re.DOTALL).group(0)
    assert h2_before == old_h2, (i, "unexpected h2_before", h2_before)
    stage_before = o.split('<div class="stage">', 1)[1]

    s = o
    if old_h2 != new_h2:
        s = rep(s, old_h2, new_h2)
    s = rep(s, old_p, new_p)
    for a, b in stage_reps:
        s = rep(s, a, b)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.DOTALL).group(0)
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
        print("Pass 559: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        t1 = edit_doc(t1, sec_id, SPECS[sec_id])

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))
    assert "&amp;lt;" not in t1 and "&amp;gt;" not in t1 and "&amp;amp;" not in t1, (
        "double-escaped entity"
    )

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
        f"Pass 559 applied: {size_bytes} bytes, unique_ids={len(ids)}, doc_bal={doc_bal}, sec_bals={sec_bals}"
    )


if __name__ == "__main__":
    main()
