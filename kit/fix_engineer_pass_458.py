#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 458: flip verified built+tested frames to Beta and refresh captions from recent
orbyn-engineering origin/main merges:
- Page 1: M23 worker-question card (5 frames, app #2830, merge 6a07975bc),
  Welcome session picker (welcome-history, app #2828, merge ca2ab36c4),
  Execution profiles real spec (profile-none, app #2855, merge f50b534a1).
- Page 2: Sidebar pulls count (2 frames, app #2800, merge 9db698b63),
  Crashed engine host Try again (3 frames, app #2797, merge c6211561a).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
PIN_P1 = "Pass 458 (app origin/main 6a07975bc; M23 worker-question card built, app #2830)."
PIN_P2 = "Pass 458 (app origin/main 9db698b63; sidebar pulls count built, app #2800)."
DRY = "--dry-run" in sys.argv


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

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
    m = re.findall(r'<section id="%s">.*?</section>' % i, t, re.S)
    assert len(m) == 1, (i, len(m))
    return m[0]


def edit_doc(t, i, fn):
    o = sec(t, i)
    s = fn(o)
    assert bal(s) == 0, i
    return t.replace(o, s)


def label(s):
    return rep(s, '<span class="sbb-label">Planned</span></h2>', '<span class="sbb-label">Beta</span></h2>')


def replace_cap(s, old_cap, new_cap):
    return rep(s, "<p>" + old_cap + "</p><div class=\"stage\">", "<p>" + new_cap + "</p><div class=\"stage\">")


t1 = open(P1, encoding="utf-8", newline="").read()
t2 = open(P2, encoding="utf-8", newline="").read()

if PIN_P1 in t1 and PIN_P2 in t2:
    print("Pass 458: already applied")
    sys.exit(0)

# --- Page 1: M23 worker-question card (app #2830, merge 6a07975bc) ---
WQ_DIFF = (
    " Built differences from the drawing: the card spans the lane’s full width instead of 28 px inset margins (660 px max), "
    "and the lock icon appears on every secret answer box."
)
WQ_NOT_COMMON = " Not asserted: pixels, colours, motion; the 1.5 s polling interval; the stage’s sidebar, thread text and Changes panel."
WQ_WT = "web/src/features/thread/WorkerQuestion.test.tsx"
WQ_REAL = "web/e2e/real/crew-needs-you-worker-ask.spec.ts"
WQ_PIN = PIN_P1
WQ_PIN_OTHER = "Pass 458 (app origin/main 6a07975bc; M23 worker-question card built, app #2830)."

OLD_WQ_PENDING = (
    "Planned: a crew worker’s question is answered in the worker’s own thread, not in the Inbox; not built "
    "(app PR #2826 raises the item; the answer surface is this design). While the worker waits on the person, "
    "its thread shows the existing question card in place of the read-only “Runs on its own” bar, with the same "
    "numbered choices, Other answer, Attach a file, Dismiss and Submit answers as any thread; the header says "
    "Waiting for you and the sidebar row is amber. The thread is the one the Inbox row’s Open thread opens "
    "(item.thread_id is the worker’s thread). The composer is not drawn: a worker thread has none, so nothing else "
    "sits under the card. Not asserted: pixels, colours, motion; the app’s timing (the card polls the service about "
    "every 1.5 seconds and shows the first pending request); the stage’s sidebar, thread text and Changes panel. "
    "Built today: the read-only “Runs on its own” bar (SubagentBar, shown when the thread’s relation is subagent) "
    "and the question card above the composer (QuestionCard, “The agent asks”, numbered choices, Other answer, "
    "Attach a file, Dismiss, Submit answers; frame “question”). Pass 454 (a crew worker’s question is answered in the "
    "worker’s thread; app PR #2826 raises the item)."
)
NEW_WQ_PENDING = (
    f"Beta (jsdom and Mac real-browser tested; app #2830, merge 6a07975bc, {WQ_WT}, "
    "‘shows the question card in place of the bar while the worker waits, with the choices and a free-text answer’, "
    "‘draws a worker's question as plain text, never as markup’; "
    f"{WQ_REAL}, ‘a worker's question is one item every reader draws, and answering it clears it and continues the worker’, "
    "‘a worker's hostile question text is drawn as plain text, never as markup’). "
    "While the worker waits on the person, its thread shows QuestionCard in place of the read-only “Runs on its own” bar "
    "(with numbered choices, Other answer, Attach a file, Dismiss and Submit answers), with no composer beneath it."
    + WQ_DIFF
    + WQ_NOT_COMMON
    + " Pass 454 (design). "
    + WQ_PIN
)

OLD_WQ_SEVERAL = (
    "Planned: several questions pending for one worker; not built (app PR #2826 raises the item; the answer surface is this design). "
    "The card shows the first and says how many more wait, “first (and 2 more)”; answering or dismissing it brings the next one in. "
    "Not asserted: the “first (and N more)” words, which are Designer-worded: the built QuestionCard shows the first pending request "
    "and no count, and no string like it is in the app source, so the wording and the count need the app change; pixels, colours, motion; "
    "the app’s timing (the card polls the service about every 1.5 seconds and shows the first pending request); the stage’s sidebar, thread text "
    "and Changes panel. Built today: the read-only “Runs on its own” bar (SubagentBar, shown when the thread’s relation is subagent) and the "
    "question card above the composer (QuestionCard, “The agent asks”, numbered choices, Other answer, Attach a file, Dismiss, Submit answers; "
    "frame “question”). Pass 454 (a crew worker’s question is answered in the worker’s thread; app PR #2826 raises the item)."
)
NEW_WQ_SEVERAL = (
    f"Beta (jsdom-tested; app #2830, merge 6a07975bc, {WQ_WT}, "
    "‘says how many more questions wait, and brings the next one in after the first is answered’, "
    "‘says no count for a single question’). "
    "When multiple requests wait, QuestionCard renders “first (and N more)” for pending requests and brings in the next request "
    "after answering or dismissing; the count appears on every thread’s card, not only workers’. "
    "Not asserted: real-browser count display (the real spec’s fake worker asks one question at a time); "
    "pixels, colours, motion; the 1.5 s polling interval; the stage’s sidebar, thread text and Changes panel."
    + WQ_DIFF
    + " Pass 454 (design). "
    + WQ_PIN_OTHER
)

OLD_WQ_SECRET = (
    "Planned: a worker’s question whose text looked like a key or a token; not built (app PR #2826 raises the item; the answer surface is this design). "
    "The service’s secret scan refused to show the question (question_hidden, as the Inbox row does, which then falls back to its fixed words), "
    "so the card shows one line saying so, never a part of the text, and the answer box is a password field (“Answer, not stored”, the built "
    "secret-question input) with no choices and no Attach a file. Dismiss and Submit answers are as in any question. Not asserted: the line "
    "“Hidden: it looked like a key or a token.”, which is Designer-worded (the app has the field and the Inbox fallback “The worker is waiting for your answer.”, "
    "and no thread-side line for a hidden question); the dots in the password field; pixels, colours, motion; the app’s timing (the card polls the service "
    "about every 1.5 seconds and shows the first pending request); the stage’s sidebar, thread text and Changes panel. Built today: the read-only "
    "“Runs on its own” bar (SubagentBar, shown when the thread’s relation is subagent) and the question card above the composer (QuestionCard, "
    "“The agent asks”, numbered choices, Other answer, Attach a file, Dismiss, Submit answers; frame “question”). "
    "Pass 454 (a crew worker’s question is answered in the worker’s thread; app PR #2826 raises the item)."
)
NEW_WQ_SECRET = (
    f"Beta (jsdom and Mac real-browser tested; app #2830, merge 6a07975bc, {WQ_WT}, "
    "‘shows one line instead of a hidden question, with no choices, no attach and a masked answer box’, "
    "‘never draws the text of a question it could not check for a secret’, "
    "‘keeps the bar, not the raw text, until the service has said whether the question is hidden’; "
    f"{WQ_REAL}, ‘a question the service hid is one line and a masked answer box, never any of its text’). "
    "When the service’s secret scan marks question_hidden (or the hidden check fails closed), QuestionCard renders "
    "“Hidden: it looked like a key or a token.” with a masked “Answer, not stored” field and no choices or Attach a file."
    + WQ_DIFF
    + " Not asserted: the dots in the password field; pixels, colours, motion; the 1.5 s polling interval; the stage’s sidebar, thread text and Changes panel."
    + " Pass 454 (design). "
    + WQ_PIN_OTHER
)

OLD_WQ_ANSWERED = (
    "Planned: once the question is answered, dismissed or cleared by the service, the card goes and the read-only “Runs on its own” bar returns "
    "where it stood: the worker’s model, its effort, its run state, “Runs on its own” and Open parent (the lead thread). Not built "
    "(app PR #2826 raises the item; the answer surface is this design). The header status goes back to Working and the sidebar row stops being amber. "
    "The bar is built (SubagentBar, same words); the swap back is the new part. Not asserted: pixels, colours, motion; the model and effort words, "
    "which are samples; the stage’s sidebar, thread text and Changes panel. Pass 454 (a crew worker’s question is answered in the worker’s thread; app PR #2826 raises the item)."
)
NEW_WQ_ANSWERED = (
    f"Beta (jsdom and Mac real-browser tested; app #2830, merge 6a07975bc, {WQ_WT}, "
    "‘answers a worker's question with an option and brings the bar back once it is answered’, "
    "‘answers a worker's question with typed text’, "
    "‘brings the bar back when the worker's question is dismissed’, "
    "‘brings the bar back when the service clears the question without the person’; "
    f"{WQ_REAL}, ‘a typed answer from the worker's own thread clears the item and the worker goes on’, "
    "‘cancelling the task clears the item and the worker's question is closed’). "
    "Once answered, dismissed or cleared, the card goes and SubagentBar (“Runs on its own”, Open parent) returns. "
    "Not asserted: the header’s “Working” word after an answer (not checked in the real spec); pixels, colours, motion; "
    "the sample model and effort words; the stage’s sidebar, thread text and Changes panel. Pass 454 (design). "
    + WQ_PIN_OTHER
)

OLD_WQ_NARROW = (
    "Planned: the pending question in a 640 px window (the small layout), as in question-rich-narrow; not built "
    "(app PR #2826 raises the item; the answer surface is this design). The left bar is a drawer, folded here; "
    "the card is the same as in worker-question-pending and uses the full width, and longer text wraps inside it. "
    "The read-only “Runs on its own” bar is not drawn while the question is pending. Not asserted: pixels, colours, motion; "
    "the app’s timing (the card polls the service about every 1.5 seconds and shows the first pending request); "
    "the stage’s sidebar, thread text and Changes panel. Built today: the read-only “Runs on its own” bar (SubagentBar, "
    "shown when the thread’s relation is subagent) and the question card above the composer (QuestionCard, “The agent asks”, "
    "numbered choices, Other answer, Attach a file, Dismiss, Submit answers; frame “question”). "
    "Pass 454 (a crew worker’s question is answered in the worker’s thread; app PR #2826 raises the item)."
)
NEW_WQ_NARROW = (
    f"Beta (jsdom and Mac real-browser tested at 640 px; app #2830, merge 6a07975bc, {WQ_WT}, "
    "‘shows the question card in place of the bar while the worker waits, with the choices and a free-text answer’; "
    f"{WQ_REAL}, tested at 640 px viewport with narrow screenshots compared against the frame). "
    "In a 640 px window the left bar folds into a drawer and QuestionCard fills the width in place of SubagentBar. "
    "Not asserted: a dedicated jsdom narrow-width measurement; pixels, colours, motion; the 1.5 s polling interval; "
    "the stage’s sidebar, thread text and Changes panel. Pass 454 (design). "
    + WQ_PIN_OTHER
)

for fid, old_c, new_c in [
    ("worker-question-pending", OLD_WQ_PENDING, NEW_WQ_PENDING),
    ("worker-question-several", OLD_WQ_SEVERAL, NEW_WQ_SEVERAL),
    ("worker-question-secret", OLD_WQ_SECRET, NEW_WQ_SECRET),
    ("worker-question-answered", OLD_WQ_ANSWERED, NEW_WQ_ANSWERED),
    ("worker-question-narrow", OLD_WQ_NARROW, NEW_WQ_NARROW),
]:
    t1 = edit_doc(t1, fid, lambda s, oc=old_c, nc=new_c: replace_cap(label(s), oc, nc))

# --- Page 1: Welcome session picker (app #2828, merge ca2ab36c4, fixes #2819) ---
OLD_WH = (
    "Beta (jsdom-tested; app #2812, merge b63db9e9b, web/src/features/onboarding/HistoryImportStep.test.tsx, "
    "‘welcome-history: the ready step says the agents kept the sessions, names no engine and says nothing is changed’). "
    "Not asserted: pixels, colours, motion; the session table, which the built ready step does not draw (it shows the sentence and the buttons); "
    "the stepper, Back and Skip; the sample rows and “Import 3 sessions” (the step reads “Import N sessions”). "
    "The step offers to bring in past sessions from your coding agents found on this computer; Skip leaves the history where it is. "
    "Behaviour as built in pass 388/389: the three most recent are chosen; Select all and Scan again are in Settings › Providers. "
    "Nothing in the agents’ own history changes. Step 3 of 3 (K36). Pass 388 (app origin/main 99fdc02a6). "
    "Pass 452 (engine-neutral agent history import copy). Pass 453 (agent history import copy built, app #2812)."
)
NEW_WH = (
    "Beta (jsdom-tested; app #2812 merge b63db9e9b and app #2828 merge ca2ab36c4, "
    "web/src/features/onboarding/HistoryImportStep.test.tsx, "
    "‘welcome-history: the ready step says the agents kept the sessions, names no engine and says nothing is changed’, "
    "‘welcome-history: lists the sessions in a table with Session, Project and Last used columns’, "
    "‘welcome-history: the three most recent sessions start chosen and the button counts them’, "
    "‘welcome-history: the footer counts the sessions, the projects and the ones chosen, with real numbers’, "
    "‘welcome-history: Import sends only the chosen sessions, Pi rows included’, "
    "‘welcome-history: with nothing chosen the Import button is disabled and starts nothing’, "
    "‘welcome-history: Select all and Scan again stay in Settings, not in the ready step’). "
    "Built differences: real checkboxes replace toggles and the table sits in a 200 px scroll area with a sticky header; "
    "“Found N” counts importable unlinked sessions handed to the step. "
    "Not asserted: real-service browser run, Light and Dim themes, narrow width, pixels, colours, motion; the stepper, Back and Skip. "
    "Step 3 of 3 (K36). Pass 388 (app origin/main 99fdc02a6). Pass 452 (copy). Pass 453 (app #2812). "
    "Pass 458 (app origin/main ca2ab36c4; Welcome session picker built, app #2828)."
)
t1 = edit_doc(t1, "welcome-history", lambda s: replace_cap(s, OLD_WH, NEW_WH))

# --- Page 1: Execution profiles real spec (app #2855, merge f50b534a1) ---
OLD_PN_HEAD = "Beta: built (app #2480, merge f3dee6b2c; jsdom only, no real-browser run)."
NEW_PN_HEAD = (
    "Beta (jsdom and real-browser tested; app #2480 merge f3dee6b2c; app #2855 merge f50b534a1, "
    "web/e2e/real/profiles-settings.spec.ts, ‘duplicate a built-in, rename the copy and delete it from the profiles list’)."
)
OLD_PN_TAIL = "Pass 376 (app origin/main f3dee6b2c)."
NEW_PN_TAIL = "Pass 376 (app origin/main f3dee6b2c). Pass 458 (app origin/main f50b534a1; profiles real spec, app #2855)."
t1 = edit_doc(t1, "profile-none", lambda s: rep(rep(s, OLD_PN_HEAD, NEW_PN_HEAD), OLD_PN_TAIL, NEW_PN_TAIL))

# --- Page 2: Sidebar pulls count (app #2800, merge 9db698b63, fixes #2749) ---
SP_WT = "web/src/features/workspace/sidebar/pullsCount.test.tsx"
SP_REAL = "web/e2e/real/sidebar-pulls-count.spec.ts"
OLD_SP_COUNT = (
    "Planned: waits on an app PR (orbyn-engineering#2749, Lead ruling). Today the Pull requests row in the left bar has no count: "
    "the app draws the label and the icon only (pr-tb-default). The count is the open pull requests that wait on the person: "
    "one whose review was requested from them, or one that is theirs and ready to merge. It is the same pattern as the Crew row’s "
    "needs-you count (NeedsCount in CrewNavRow.tsx): a bare number in the muted ink at the end of the row, the same for one and for many, "
    "hidden at zero and while the count is not known. Here two rows qualify: “Return to the page people came from” (Review requested) and "
    "“Calendar feed token” (Ready to merge); the two others do not. The count follows the list’s own data, so a pull request that merges, "
    "closes or gets reviewed leaves it at once. Designer-worded: the sample, and the scope. The request said “in the project”; the sidebar row "
    "is not per project, so this draws the count across every project the page lists (to be confirmed by the Lead). Sample data. "
    "Two are waiting on the person, so the row reads 2. Pass 446 (sidebar pull request count)."
)
NEW_SP_COUNT = (
    f"Beta (jsdom and real-browser tested; app #2800, merge 9db698b63, {SP_WT}, "
    "‘sidebar-pulls-count: ends in a bare number in the muted ink for the open pull requests waiting on the person’; "
    f"{SP_REAL}, ‘the row shows the number of open pull requests waiting on the person, and drops it when nothing waits’). "
    "Counts open pull requests across every project the page lists where review is asked of the person or theirs is ready to merge, "
    "matching NeedsCount’s bare muted number at the end of the row (accessible label “2 pull requests wait for you”). "
    "Sample data; here two rows qualify, so the row reads 2. Pass 446 (design). "
    + PIN_P2
)

OLD_SP_ZERO = (
    "Planned: waits on an app PR (orbyn-engineering#2749, Lead ruling). Today the Pull requests row in the left bar has no count: "
    "the app draws the label and the icon only (pr-tb-default). The count is the open pull requests that wait on the person: "
    "one whose review was requested from them, or one that is theirs and ready to merge. It is the same pattern as the Crew row’s "
    "needs-you count (NeedsCount in CrewNavRow.tsx): a bare number in the muted ink at the end of the row, the same for one and for many, "
    "hidden at zero and while the count is not known. Here two rows qualify: “Return to the page people came from” (Review requested) and "
    "“Calendar feed token” (Ready to merge); the two others do not. The count follows the list’s own data, so a pull request that merges, "
    "closes or gets reviewed leaves it at once. Designer-worded: the sample, and the scope. The request said “in the project”; the sidebar row "
    "is not per project, so this draws the count across every project the page lists (to be confirmed by the Lead). Sample data. "
    "Nothing waits on the person here, so the row shows no number at all, exactly as it does today; open pull requests that wait on someone else "
    "do not count. The two rows that carried Review requested and Ready to merge in the frame above are drawn without them. "
    "Pass 446 (sidebar pull request count)."
)
NEW_SP_ZERO = (
    f"Beta (jsdom and real-browser tested; app #2800, merge 9db698b63, {SP_WT}, "
    "‘sidebar-pulls-count-zero: shows no number when nothing waits on the person’, "
    "‘shows no number while the count is not known: the details never came’, "
    "‘shows no number while the person is signed out of the forge’; "
    f"{SP_REAL}, ‘the row shows the number of open pull requests waiting on the person, and drops it when nothing waits’). "
    "Nothing waits on the person (or details are unread, signed out, or rate-limited), so the row shows no number. "
    "Sample data. Pass 446 (design). "
    + PIN_P2
)

t2 = edit_doc(t2, "sidebar-pulls-count", lambda s: replace_cap(label(s), OLD_SP_COUNT, NEW_SP_COUNT))
t2 = edit_doc(t2, "sidebar-pulls-count-zero", lambda s: replace_cap(label(s), OLD_SP_ZERO, NEW_SP_ZERO))

# --- Page 2: Crashed engine host Try again (app #2797, merge c6211561a, fixes #2736) ---
EH_BASE = (
    "Beta (jsdom-tested; app #2797, merge c6211561a, "
    "web/src/features/settings/engineHost/EngineHostSurfaces.test.tsx, "
    "‘enginehost-crashed-try-again, -busy, -failed: the card draws Try again beside Crashed, shows the spinner while sent, and says why in red when it fails’; "
    "web/src/features/enginehost/hostControl.test.tsx, "
    "‘Try again appears for a host that can’t start and for a crashed one, once per click, and restarts only that host without a question’, "
    "‘a crashed host’s Try again says why in red under the row when the restart fails’). "
    "Not asserted: real-service browser run (web/e2e/real/engine-host.spec.ts skipped on the Linux box); layout, pixels and colour (jsdom). "
)
EH_PIN = "Pass 458 (app origin/main c6211561a; crashed host Try again built, app #2797)."

OLD_EH_IDLE = (
    "Planned: the Lead’s ruling for orbyn-engineering#1011 and #2736, not built. A crashed engine host gets Try again beside its Crashed state "
    "in Settings · Providers: one press asks the service to restart only that host (POST /api/engine-host/{family}/restart, the route Restart "
    "and the can’t-start Try again already use), and nothing else is touched: no other host, no thread, no confirm, because a crashed host has no "
    "thread left running on it. It is the same ghost button the can’t-start row draws (enginehost-card-states). Today the app draws none for a crashed "
    "host (hostControl.test.tsx “Try again appears for a host that can’t start, once per click, and not for a crashed one”). The sentence “Restarting next.” "
    "is dropped from the state line here because the person can now restart it themselves; that rewording and the sample times and counts are designer-worded. "
    "Details are shown open here, as in enginehost-crash-stderr; Try again is there with them closed too. Pass 444 (engine host anyway and Try again)."
)
NEW_EH_IDLE = (
    EH_BASE
    + "Try again sits beside Crashed in Settings · Providers and restarts only that host (no confirm), with “Restarting next.” removed from the state line. "
    "Sample times and counts; details shown open here. Pass 444 (design). "
    + EH_PIN
)

OLD_EH_BUSY = (
    "Planned: the Lead’s ruling for orbyn-engineering#1011 and #2736, not built. A crashed engine host gets Try again beside its Crashed state "
    "in Settings · Providers: one press asks the service to restart only that host (POST /api/engine-host/{family}/restart, the route Restart "
    "and the can’t-start Try again already use), and nothing else is touched: no other host, no thread, no confirm, because a crashed host has no "
    "thread left running on it. It is the same ghost button the can’t-start row draws (enginehost-card-states). Today the app draws none for a crashed "
    "host (hostControl.test.tsx “Try again appears for a host that can’t start, once per click, and not for a crashed one”). The sentence “Restarting next.” "
    "is dropped from the state line here because the person can now restart it themselves; that rewording and the sample times and counts are designer-worded. "
    "While the request is out the word gets the working spinner and the button cannot be pressed again: one write per press, as for Restart in Processes. "
    "The row changes to Restarting when the service reports it. Pass 444 (engine host anyway and Try again)."
)
NEW_EH_BUSY = (
    EH_BASE
    + "While the restart request is in flight, Try again shows the spinner and rejects duplicate clicks (one write per press). "
    "Sample times and counts. Pass 444 (design). "
    + EH_PIN
)

OLD_EH_FAILED = (
    "Planned: the Lead’s ruling for orbyn-engineering#1011 and #2736, not built. A crashed engine host gets Try again beside its Crashed state "
    "in Settings · Providers: one press asks the service to restart only that host (POST /api/engine-host/{family}/restart, the route Restart "
    "and the can’t-start Try again already use), and nothing else is touched: no other host, no thread, no confirm, because a crashed host has no "
    "thread left running on it. It is the same ghost button the can’t-start row draws (enginehost-card-states). Today the app draws none for a crashed "
    "host (hostControl.test.tsx “Try again appears for a host that can’t start, once per click, and not for a crashed one”). The sentence “Restarting next.” "
    "is dropped from the state line here because the person can now restart it themselves; that rewording and the sample times and counts are designer-worded. "
    "A failed press leaves the row as it was and says why under it in red, in the service’s own words cut to plain text, the same line Processes draws "
    "(enginehost-actions-processes). The words in the sample are that frame’s. Pass 444 (engine host anyway and Try again)."
)
NEW_EH_FAILED = (
    EH_BASE
    + "A failed press keeps the row Crashed and shows the service’s error as plain text in red underneath. Sample words from enginehost-actions-processes. "
    "Pass 444 (design). "
    + EH_PIN
)

for fid, old_c, new_c in [
    ("enginehost-crashed-try-again", OLD_EH_IDLE, NEW_EH_IDLE),
    ("enginehost-crashed-try-again-busy", OLD_EH_BUSY, NEW_EH_BUSY),
    ("enginehost-crashed-try-again-failed", OLD_EH_FAILED, NEW_EH_FAILED),
]:
    t2 = edit_doc(t2, fid, lambda s, oc=old_c, nc=new_c: replace_cap(label(s), oc, nc))

# Integrity checks for both pages
for label_name, text, pin in [("page 1", t1, PIN_P1), ("page 2", t2, PIN_P2)]:
    assert pin in text, (label_name, "missing pin")
    ids = re.findall(r'<section id="([^"]+)"', text)
    assert len(ids) == len(set(ids)), (label_name, "duplicate ids")
    assert len(text.encode("utf-8")) < 16.6e6, (label_name, "size guard")

if DRY:
    print("dry run ok", len(t1.encode("utf-8")), len(t2.encode("utf-8")))
    sys.exit(0)

open(P1, "w", encoding="utf-8", newline="").write(t1)
open(P2, "w", encoding="utf-8", newline="").write(t2)
print("Pass 458 applied", len(t1.encode("utf-8")), len(t2.encode("utf-8")))
