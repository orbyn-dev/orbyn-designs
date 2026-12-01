#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 268: classes-readonly is Beta (and gets a checkout twin), device-setup-access
takes the built sentence, crew-board-drag stays Planned and points at a new
Beta card-menu frame.

Every changed or added caption takes the pin "Pass 268 (app origin/main
41f0a5b5f)", appended once at the end. Every target frame is read before it is
touched; a missing exact string prints the caption and exits 1, and nothing is
written. artifacts/crew-designs.html and artifacts/engineer-designs.html are
written; artifacts/engineer-designs-2.html is only read.

A. crew page, classes-readonly (stays Planned, caption opening names the label
   mismatch; h2 and toc link keep "(Planned)") and classes-readonly-checkout
   (new, Beta, right after it). App pull requests #2172 (service: the project
   read of GET /api/crew/classes carries `worktree` and `linked_worktree`;
   crates/orbyn-contracts/src/classes.rs, crates/orbyn-core/src/crew/tests/
   classes_project.rs) and #2177 (web: ClassesReadOnly.tsx, tests in
   PathClassesReadOnly.test.tsx). The banner is a <div role="note"
   aria-label="Read-only"> with the title "Read-only . not this thread's
   worktree", the line ".orbyn/crew.json is in the worktree <label>. Classes
   here can be read, not changed." (the checkout for a folder that is not a
   linked worktree), and "Start a thread here" (for a linked worktree only
   when a thread of ours already works there; always for the checkout). It has
   no icon and no Planned pill. PathClasses.tsx draws no "Who can change
   .orbyn/crew.json" table, so the stage drops it; the class table, "Test a
   path" and "Workers run as you ..." stay (PathClasses.tsx draws them). The
   linked label is the service's: a folder name (feat-crew-map in
   classes_project.rs), not the web test's feat/crew-map.

B. page 1, device-setup-access (stays Beta). App pull request #2178: SetupHub.tsx
   now says "Take over pauses the agent until you choose Hand back." The stage
   line takes the built string; the caption sentence that called the app's
   sentence wrong (and its pass-266 pin) is replaced by one that says #2178
   changed it.

C. crew page, crew-board-drag (stays Planned) and crew-board-reassign-menu (new,
   Beta, right after it). App pull requests #2174 (POST /api/crew/tasks/{id}/
   reassign; crates/orbyn-core/src/crew/retry_start.rs, tests/reassign.rs,
   crates/orbynd/src/routes/crew_retry_tests.rs) and #2176 (CardMenu.tsx
   reassignItems "Start on <engine>", TaskWrite.tsx confirm, reassign.test.tsx,
   model.test.ts). No web code handles a drag or a drop, so crew-board-drag's
   opening says the pointer drag is not built and points at the menu frame. No
   frame drew "Start on <engine>"; crew-write-remote draws the older card menu
   (Reassign engine, Planned) and is printed, not edited.

The table of contents (nav.toc at the top of the crew page) lists every frame
by its h2: the classes-readonly link keeps "(Planned)"; links for the two new
frames are added after classes-readonly and crew-board-drag. The crew page keeps
no frame count; only this script's own section count goes from 661 to 663.

artifacts/engineer-designs-2.html is read and checked but never written (size
and sha256 are printed). --out-crew PATH and --out-page1 PATH read and write
those working copies instead of the artifacts; --out-page2 PATH reads a copy of
page 2 (it must match the artifact). --dry-run exercises every assertion and
writes nothing. A second run prints "already applied" and writes nothing. If an
exact string is missing, the caption is printed and the exit status is 1.

Checks: page 1 and page 2 are balanced; their duplicate ids stay the
pre-existing ones (page 1: merge-strip-hint and pf-plan); the crew page's
pre-existing whole-document imbalance is unchanged; section ids are unique and
keep their order plus the two new ids; each edited section keeps its own
balance and each new section is balanced; bytes outside the edited sections,
the table of contents and the added sections are proved unchanged by reverting
the replacements in memory. Page 1 size guard: fail at >= 16,600,000 bytes,
warn above 16,500,000.
"""
import glob
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
PAGE1 = os.path.join(ARTIFACTS, 'engineer-designs.html')
PAGE2 = os.path.join(ARTIFACTS, 'engineer-designs-2.html')
CREW = os.path.join(ARTIFACTS, 'crew-designs.html')

PIN = 'Pass 268 (app origin/main 41f0a5b5f)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ = '‘'
RSQ = '’'
LDQ = '“'
RDQ = '”'
MID = '·'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 661          # before this pass
PAGE1_DUP_IDS = {'merge-strip-hint': 11, 'pf-plan': 12}
LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

CR_ID = 'classes-readonly'
CK_ID = 'classes-readonly-checkout'
DRAG_ID = 'crew-board-drag'
MENU_ID = 'crew-board-reassign-menu'
SETUP_ID = 'device-setup-access'
REMOTE_ID = 'crew-write-remote'      # source of the board chrome, not edited
OLD_CREW_IDS = (CR_ID, DRAG_ID)
NEW_CREW_IDS = (CK_ID, MENU_ID)

CR_H2_OLD = 'Path classes: read-only in another worktree (Planned)'
CR_H2 = CR_H2_OLD      # stays Planned: the h2 and the toc link keep "(Planned)"
CK_H2 = 'Path classes: read-only in the checkout'
MENU_H2 = 'Taskboard: the card menu on a task that could not start'
DRAG_H2 = 'Taskboard, dragging a card (Planned)'

LINKED_LABEL = 'feat-crew-map'
CHECKOUT_LABEL = 'orbyn-app'
STAGE_HEIGHT_CR = 860        # computed from the page CSS, not rendered (no browser)
STAGE_HEIGHT_MENU = 700      # computed from the page CSS, not rendered (no browser)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# --------------------------------------------------------------------------
# A. classes-readonly
CR_CAP_OLD = (
    'Planned: the service does not say whether .orbyn/crew.json belongs to '
    'another worktree than the thread' + RSQ + 's, so the app draws no banner '
    'and no read-only state yet. When it does: the classes can be read but not '
    'changed, a banner says so with ' + LDQ + 'Start a thread here' + RDQ
    + ', and the rules still apply to this repo' + RSQ + 's tasks wherever they '
    'run. Agents are read-only here and everywhere: no worker, and not the '
    'lead, can edit .orbyn/crew.json; it is on the always-denied list. The '
    'table follows the built page (no Lock column). Sample: names and patterns '
    'are examples.')

TITLE = 'Read-only ' + MID + ' not this thread' + RSQ + 's worktree'
LINE_TAIL = '. Classes here can be read, not changed.'

BANNER_OLD = (
    '<div class="t12ban"><svg class="ic sm" aria-hidden="true"><use '
    'href="#i-lock"/></svg><span><b style="font-weight:500;display:block">'
    + TITLE + '<span class="cwpv" title="Planned: the service does not say '
    'whether the file belongs to another worktree">Planned</span></b>'
    '.orbyn/crew.json is in the worktree feat/crew-map' + LINE_TAIL
    + '</span><span class="acts"><span class="btn">Start a thread here</span>'
    '</span></div>')


def banner(kind, label):
    return (
        '<div class="t12ban" role="note" aria-label="Read-only"><span>'
        '<b style="font-weight:500;display:block">' + TITLE + '</b>'
        '.orbyn/crew.json is in the ' + kind + ' ' + label + LINE_TAIL
        + '</span><span class="acts"><span class="btn" role="button">Start a '
        'thread here</span></span></div>')


WHO_OLD = (
    '<div class="t12tb" style="grid-template-columns:minmax(0,1fr) '
    'minmax(0,1.4fr)"><div class="h">Who can change .orbyn/crew.json</div>'
    '<div class="h">From this thread</div><div><b>A person</b></div><div>Not '
    'from this thread' + RSQ + 's worktree. Start a thread there; the change is '
    'a reviewed change to the repo.</div><div><b>The lead</b></div><div>'
    'Read-only. It can' + RSQ + 't edit the file.</div><div><b>A worker</b>'
    '</div><div>Read-only. Editing the file is on the always-denied list.'
    '</div></div>')
WHO_FOLLOW = '<p class="t11n"'
HEIGHT_OLD = '<div class="app uni has-side collapsed" style="height:1000px">'
HEIGHT_NEW = ('<div class="app uni has-side collapsed" style="height:%dpx">'
              % STAGE_HEIGHT_CR)

TESTS_CR = (
    'PathClassesReadOnly.test.tsx ' + LSQ + 'says the file is in another '
    'worktree when the open thread works elsewhere' + RSQ + ', ' + LSQ
    + 'starts a thread in the file' + RSQ + 's worktree when a thread of ours '
    'already works there' + RSQ + ', ' + LSQ + 'offers no Start a thread here '
    'for a linked worktree no thread of ours works in' + RSQ + ' and ' + LSQ
    + 'draws no banner for a thread in the file' + RSQ + 's own worktree, with '
    'no open thread, or when the read names no checkout' + RSQ)
SVC_CR = (
    'the service is crates/orbyn-contracts/src/classes.rs, tested by '
    'crates/orbyn-core/src/crew/tests/classes_project.rs '
    'a_project_read_names_its_checkout_and_says_when_it_is_a_linked_worktree '
    'and a_project_read_equals_the_thread_read_of_the_same_checkout')
CR_CAP = ' '.join((
    'Planned: built and tested with a mock label (app pull requests #2172 and '
    '#2177, ' + TESTS_CR + '; ' + SVC_CR + '), but the label the service sends '
    '(a folder name) is compared with the thread' + RSQ + 's branch, so the '
    'linked case may not show or offer its button for real data; reported to '
    'Engineering 1.',
    'This draws Settings › Crew › Path classes as ClassesReadOnly.tsx and PathClasses.tsx draw it for a '
    'file that is in a linked worktree. The page reads the classes by project '
    '(GET /api/crew/classes), and the service now carries `worktree`, the '
    'label of the checkout it read (for a read by project, the folder' + RSQ
    + 's name; for a read by thread, the thread' + RSQ + 's worktree branch or '
    'its folder), and `linked_worktree`. When the person last had a thread of '
    'this project open and that thread' + RSQ + 's checkout (its worktree '
    'branch, else its folder name) is not that label, a banner (role '
    + LDQ + 'note' + RDQ + ', label ' + LDQ + 'Read-only' + RDQ + ') says '
    + LDQ + TITLE + RDQ + ' and ' + LDQ + '.orbyn/crew.json is in the worktree '
    '&lt;label&gt;' + LINE_TAIL + RDQ + ' It has no icon and no Planned pill. '
    + LDQ + 'Start a thread here' + RDQ + ' is drawn because a thread of ours '
    'already works in that worktree: for a linked worktree the app offers the '
    'button only then (it looks for a thread of the project whose worktree '
    'branch is the label), and it opens a new thread that reuses that '
    'worktree; the other case is classes-readonly-checkout. The banner is not '
    'drawn for a thread in the file' + RSQ + 's own worktree, with no open '
    'thread (Settings opened on its own), or when the read names no checkout. '
    'The rules still apply to this repo' + RSQ + 's tasks wherever they run '
    '(the code' + RSQ + 's comment; the banner does not say it).',
    'The stage no longer draws the table ' + LDQ + 'Who can change '
    '.orbyn/crew.json' + RDQ + ' (A person, The lead, A worker): PathClasses.tsx '
    'draws none. The class table, ' + LDQ + 'Test a path' + RDQ + ' and the line '
    + LDQ + 'Workers run as you, with your machine' + RSQ + 's permissions.'
    + RDQ + ' follow the built page (no Lock column), and the intro still says '
    'what the built page says of agents: ' + LDQ + 'Agents can never edit the '
    'file (it is on the always-denied list).' + RDQ + ' Sample: names and '
    'patterns are examples; the label ' + LINKED_LABEL + ' is the folder name '
    'the service test gives a linked worktree (a folder name has no ' + LDQ
    + '/' + RDQ + '), while the web test uses feat/crew-map.',
    'Not settled from the source: the web compares the service' + RSQ + 's '
    'label with the thread' + RSQ + 's worktree branch by name and finds the '
    'owner thread by branch, so a branch such as feat/crew-map can never equal '
    'a folder name, and no test mounts a real folder-name label beside a '
    'thread of that branch.'))

CK_CAP = ' '.join((
    'Beta (jsdom-tested; app pull requests #2172 and #2177, '
    'PathClassesReadOnly.test.tsx ' + LSQ + 'says checkout, not worktree, when '
    'the file is in a folder that is not a linked worktree, and starts a '
    'thread there' + RSQ + '; ' + SVC_CR + ', which assert that the '
    'repository' + RSQ + 's own checkout is not linked).',
    'This is the same banner when the file is in a folder that is not a '
    'linked worktree, the repository' + RSQ + 's own checkout: the line says '
    + LDQ + 'the checkout ' + CHECKOUT_LABEL + RDQ + ' instead of ' + LDQ
    + 'the worktree ...' + RDQ + ', the title is the same, and ' + LDQ
    + 'Start a thread here' + RDQ + ' is always drawn, with no thread of ours '
    'needed. The test clicks it and asserts the new-thread route and that no '
    'worktree is reused; the code also sets the new thread to the current '
    'checkout (setCurrentCheckout), which the test does not assert. The '
    'banner shows whenever the open thread' + RSQ + 's checkout (its worktree '
    'branch, feat/other in the test, else its folder name) is not the label, '
    'so it shows for a thread in a worktree of the same project. Everything '
    'else on the stage is as in classes-readonly. Sample: the label is the '
    'test' + RSQ + 's; names and patterns are examples.'))

# --------------------------------------------------------------------------
# B. device-setup-access
SETUP_LINE_OLD = ('<small>Touching the device pauses the agent until you hand '
                  'it back.</small>')
SETUP_LINE_NEW = ('<small>Take over pauses the agent until you choose Hand '
                  'back.</small>')
SETUP_SENT_OLD = (
    ' The built setup page (SetupHub.tsx) says ' + LDQ + 'Touching the device '
    'pauses the agent until you hand it back.' + RDQ + ', but the code pauses '
    'only on Take over (touching sends the person' + RSQ + 's own input; code '
    'read, not tested), so the app' + RSQ + 's sentence is wrong and is '
    'reported to Engineering 1; the frame keeps the built wording until the '
    'app changes. Pass 266 (app origin/main a498beb65).')
SETUP_SENT_NEW = (
    ' App pull request #2178 changed the line on the built setup page '
    '(SetupHub.tsx): it now says ' + LDQ + 'Take over pauses the agent until '
    'you choose Hand back.' + RDQ + ', which is what the code does (pass 266 '
    'read it: only Take over pauses the agent, and touching sends the '
    'person' + RSQ + 's own input), and the stage line is that sentence. No '
    'web test asserts the sentence (code read, not tested).')

# --------------------------------------------------------------------------
# C. crew-board-drag and the menu frame
DRAG_OPEN_OLD = (
    'Planned: a person will be able to drag a card in two ways: onto Stopped '
    + MID + ' Cancelled to cancel it (a confirmation follows), or onto an '
    'engine chip to reassign.')
DRAG_OPEN_NEW = (
    'Planned: a pointer drag is not built and is not for the beta. What is '
    'built is the keyboard and menu way to the second of the two drops '
    'below: the card' + RSQ + 's menu, on a task that could not start, lists '
    + LDQ + 'Start on &lt;engine&gt;' + RDQ + ' for each other engine the '
    'board names and asks first (frame crew-board-reassign-menu; app pull '
    'requests #2174 and #2176; reassign.test.tsx ' + LSQ + 'offers the other '
    'engines on a task that could not start, and sends nothing before the '
    'confirm' + RSQ + ' and ' + LSQ + 'sends one POST naming the engine, by '
    'keyboard, and says its lead is asked' + RSQ + '). Nothing in '
    'web/src/features/crew/board/ handles a drag or a drop, the engine chips '
    'are filters, and cancelling stays a menu item (' + LDQ + 'Cancel' + RDQ
    + ', with its confirm), so neither drop is built. The design drawn here: '
    'a person will be able to drag a card in two ways: onto Stopped ' + MID
    + ' Cancelled to cancel it (a confirmation follows), or onto an engine '
    'chip to reassign.')

MENU_TESTS = (
    'web/src/features/crew/board/reassign.test.tsx ' + LSQ + 'offers the other '
    'engines on a task that could not start, and sends nothing before the '
    'confirm' + RSQ + ', ' + LSQ + 'sends one POST naming the engine, by '
    'keyboard, and says its lead is asked' + RSQ + ', ' + LSQ + 'shows the '
    'service' + RSQ + 's refusal and keeps the task' + RSQ + ' and ' + LSQ
    + 'is off, with its reason, on a task that did start' + RSQ + ', and '
    'model.test.ts ' + LSQ + 'draws Cancel and Re-run checks only for a task '
    'they could apply to, enabled by the write state, and the rest inert'
    + RSQ)
MENU_SERVICE = (
    'the service is crates/orbyn-core/src/crew/retry_start.rs crew_reassign, '
    'tested by crates/orbyn-core/src/crew/tests/reassign.rs '
    'an_engine_that_cannot_take_the_task_changes_nothing and '
    'a_card_dropped_on_another_engine_is_cancelled_and_the_lead_names_that_engine, '
    'and crates/orbynd/src/routes/crew_retry_tests.rs '
    'a_reassign_needs_the_engine_in_its_body_and_refuses_an_unknown_task_and_a_task_that_did_start')
MENU_CAP = ' '.join((
    'Beta (jsdom-tested; app pull requests #2174 and #2176, ' + MENU_TESTS
    + '; ' + MENU_SERVICE + ').',
    'This draws the Taskboard with the menu of one card open, a task that '
    'could not start (CardMenu.tsx cardItems and reassignItems). The menu '
    'lists Cancel (from the card' + RSQ + 's own can_cancel flag; '
    + LDQ + 'Re-run checks' + RDQ + ' appears only when can_rerun is set), '
    'then one ' + LDQ + 'Start on &lt;engine&gt;' + RDQ + ' for each engine '
    'the board' + RSQ + 's chips name other than the card' + RSQ + 's own '
    '(the card is on codex, so only ' + LDQ + 'Start on opencode' + RDQ + '; '
    'the test asserts there is no ' + LDQ + 'Start on codex' + RDQ + '), then '
    'the items that are still Planned, drawn off with the word Planned: '
    'Message into a lane, Add reviewer lane, Answer a worker' + RSQ + 's '
    'question (a needs_person card only) and Propose a check. On a task that '
    'did start the menu says ' + LDQ + 'Reassign engine' + RDQ + ' off, with '
    + LDQ + 'Only a task that could not start' + RDQ + ' (asserted); with no '
    'other engine on the board it says ' + LDQ + 'No other engine is listed'
    + RDQ + ' (in the code, not asserted).',
    'Choosing an item opens a confirm, ' + LDQ + 'Start this task on another '
    'engine?' + RDQ + ', ' + LDQ + 'This task is cancelled and its lead is '
    'asked to start it again on the engine you chose.' + RDQ + ', button '
    'Reassign, and nothing is sent before it (asserted: no POST). Confirming '
    'sends POST /api/crew/tasks/{id}/reassign with {"engine":"opencode"} and '
    'the card says ' + LDQ + 'Cancelled. Its lead is asked to start it '
    'again.' + RDQ + ' (asserted); when the lead' + RSQ + 's queue refused '
    'the message it says ' + LDQ + 'Cancelled. Its lead could not be asked: '
    'start it again yourself.' + RDQ + ' (TaskWrite.tsx, not asserted). The '
    'confirm, the result line and the refusal are not drawn here.',
    'What the service does: it does not start the task on that engine. It is '
    'the person' + RSQ + 's write (local only, Crew Preview on, else 404; no '
    'agent tool reaches it) and it is allowed only for a task whose worker '
    'never ran (derived as could-not-start). The named engine must be '
    'installed, on, signed in and allowed to run crew workers, and not the '
    'one that refused. Then it makes the person' + RSQ + 's cancel (audit rows '
    'first, leases released) and tells the lead, through its queue, to start '
    'the task again with crew_start on that engine. It refuses with 409 '
    'task_busy: a task that did start (' + LDQ + 'This task did start, so it '
    'cannot be retried on another engine.' + RDQ + '), a background run ('
    + LDQ + 'A background run is not retried here. Start a new run with Run '
    'now.' + RDQ + '), an engine that cannot take it or is the one that '
    'refused (' + LDQ + 'That engine is not set up to run crew workers, or it '
    'is the one that refused. Pick another, or dismiss this task.' + RDQ
    + '), and a task another window already cancelled (' + LDQ + 'This task '
    'was already cancelled, so nothing was started again.' + RDQ + '); 404 '
    'for an unknown task; 400 for a body with no engine or with any other '
    'field. A refusal changes nothing (an_engine_that_cannot_take_the_task_'
    'changes_nothing). The refusal text in the web test, ' + LDQ + 'That '
    'engine is not allowed to run crew workers.' + RDQ + ', is the mock' + RSQ
    + 's, not the service' + RSQ + 's.',
    'Limits: nothing ran against a real engine or a real run. The web tests '
    'use the mock API (web/mock/board.ts); the service tests use scripted '
    'engines and make the refused start by moving a routed task to '
    'needs_person in the store (refused_after_routing), and no test pairs the '
    'web with the service. Not settled from the source: the web gates Cancel '
    'and Re-run checks in a window open from another computer, but cardItems '
    'does not gate the Start on items, and what the local-only service answers '
    'a remote caller of this route was not read. The pointer drag onto an '
    'engine chip is not built: crew-board-drag stays Planned. Sample data: '
    'tasks, engines, counts and times are examples (the cards are the mock' + RSQ
    + 's crew-could-not-start).'))

# --------------------------------------------------------------------------
# Sanity checks on the strings built above.
assert PIN == 'Pass 268 (app origin/main 41f0a5b5f)'
assert PIN.count('Pass') == 1 and PIN.count('app origin/main') == 1
assert PIN.endswith(')') and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.'
assert len(OLD_CREW_IDS + NEW_CREW_IDS + (SETUP_ID,)) == 5
assert CR_CAP.startswith('Planned: built and tested with a mock label (')
for _cap in (CK_CAP, MENU_CAP):
    assert _cap.startswith('Beta (') and PIN not in _cap
    assert _cap.count(LDQ) == _cap.count(RDQ), _cap.count(LDQ) - _cap.count(RDQ)
    assert _cap.count(LSQ) <= _cap.count(RSQ)
assert PIN not in CR_CAP
assert 'the service does not say' not in CR_CAP + CK_CAP
assert SETUP_SENT_NEW.count(PIN) == 0 and 'Pass 266' not in SETUP_SENT_NEW
assert DRAG_OPEN_NEW.startswith('Planned: a pointer drag is not built')
assert DRAG_OPEN_NEW.count(LDQ) == DRAG_OPEN_NEW.count(RDQ)


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_CREW = arg('--out-crew')
OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ_CREW = os.path.abspath(OUT_CREW) if OUT_CREW else CREW
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.realpath(READ_CREW) != os.path.realpath(READ1), (
    'crew and page 1 are the same path')
assert os.path.realpath(READ_CREW) != os.path.realpath(READ2), (
    'crew and page 2 are the same path')
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
for _path in (READ_CREW, READ1, READ2):
    assert os.path.exists(_path), _path
WRITE_CREW = None if DRY else READ_CREW
WRITE1 = None if DRY else READ1


def read_bytes(path):
    with open(path, 'rb') as f:
        return f.read()


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    assert read_bytes(path) == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), path


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    out = s.replace(old, new, 1)
    assert out != s, what or old[:120]
    return out


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def id_attributes(text):
    return re.findall(r'\bid="([^"]+)"', text)


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in id_attributes(text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def read_section(text, sid):
    """A top-level section, with its nested style-only <section> boxes."""
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    depth = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', text[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            sec = text[start:start + m.end()]
            assert sec.startswith(marker) and sec.endswith('</section>'), sid
            return sec
    raise AssertionError((sid, 'unclosed section'))


def h2_of(sec):
    return re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    if sec[h2_end:h2_end + 1] == '\n':
        h2_end += 1
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not first')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + 3:p_end]
    assert cap, (sid, 'empty caption')
    return cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def add_pin(cap, sid):
    assert cap.count(PIN) == 0, (sid, 'pin already in the caption')
    if cap.endswith(' '):
        print('%s: trimming one trailing caption space before the pin' % sid)
        cap = cap[:-1]
    out = cap + PIN_SENTENCE
    assert out.count(PIN) == 1 and out.endswith(PIN_SENTENCE), sid
    return out


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def missing(sid, cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def require(text, old, sid, cap, what):
    n = text.count(old)
    if n != 1:
        missing(sid, cap, what, old, n)


class PadText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        data = re.sub(r'\s+', ' ', data).strip()
        if data:
            self.parts.append(data)


def stage_html(sec):
    return sec[sec.index('<div class="stage">'):sec.rindex('</section>')]


def stage_text(sec):
    p = PadText()
    p.feed(stage_html(sec))
    return re.sub(r'\s+', ' ', ' '.join(p.parts)).strip()


def plain(sec):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', sec)).strip()


def page1_size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line'
              % PAGE1_SIZE_WARN)
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes' % size)
        sys.exit(1)


def iter_sections(text):
    starts = [m.start() for m in re.finditer(r'<section id="[^"]+">', text)]
    ids = section_ids(text)
    assert len(starts) == len(ids), (len(starts), len(ids))
    ends = starts[1:] + [len(text)]
    for sid, start, end in zip(ids, starts, ends):
        yield sid, text[start:end]


def normalize(text):
    text = text.lower()
    text = text.replace(LDQ, '"').replace(RDQ, '"')
    text = text.replace(LSQ, "'").replace(RSQ, "'")
    return re.sub(r'\s+', ' ', text)


STALE_SCAN = (
    'reassign engine planned',
    'reassign is planned',
    'reassign and add check are planned',
    'reassign is target design',
    'the service does not say whether .orbyn/crew.json belongs',
    'touching the device pauses the agent until you hand it back',
)


def scan_other_frames(text, page, exclude):
    hits = []
    for sid, sec in iter_sections(text):
        if sid in exclude:
            continue
        low = normalize(plain(sec))
        found = [pat for pat in STALE_SCAN if pat in low]
        if found:
            hits.append((sid, found))
    if not hits:
        print('%s: no other frame says Reassign is Planned or that the '
              'service does not name the checkout' % page)
        return
    for sid, found in hits:
        print('%s: other frame %s still says %s; printed, not edited'
              % (page, sid, '; '.join(found)))


# --------------------------------------------------------------------------
# Read all three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
assert read_bytes(READ1) == page1_bytes
page1_sha, page1_len = sha256(page1_bytes), len(page1_bytes)
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
assert read_bytes(READ2) == page2_bytes
page2_sha, page2_len = sha256(page2_bytes), len(page2_bytes)
crew_before = read_text(READ_CREW)
crew_bytes = crew_before.encode('utf-8')
assert read_bytes(READ_CREW) == crew_bytes
crew_sha, crew_len = sha256(crew_bytes), len(crew_bytes)

if READ2 != os.path.abspath(PAGE2):
    assert read_bytes(READ2) == read_bytes(PAGE2), '--out-page2 is not a copy'

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), (
    'not page 1')
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<title>Orbyn Crew Designs</title>') or (
    crew_before.startswith('<!doctype html>')), 'not the crew page'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
ids_crew_before = section_ids(crew_before)
APPLIED = CK_ID in ids_crew_before or MENU_ID in ids_crew_before
EXPECT_CREW_BEFORE = EXPECTED_CREW_SECTIONS + (2 if APPLIED else 0)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS
assert len(ids_crew_before) == EXPECT_CREW_BEFORE, len(ids_crew_before)
assert len(set(ids_crew_before)) == EXPECT_CREW_BEFORE
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert crew_before.count('<section id=') == EXPECT_CREW_BEFORE
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance (literal text and existing markup): '
      '%r; the edited sections are checked against their own balance'
      % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)

ids_crew_attrs_before = id_attributes(crew_before)
dups1_before = duplicate_ids(page1_before)
assert dups1_before == PAGE1_DUP_IDS, dups1_before
assert duplicate_ids(page2_before) == {}
assert duplicate_ids(crew_before) == {}
planned_before = page1_before.count(LABEL_PLANNED)
beta_before = page1_before.count(LABEL_BETA)
print('page 1 labels before: Planned %d, Beta %d' % (planned_before,
                                                     beta_before))
for _sid in OLD_CREW_IDS + (REMOTE_ID,):
    assert ids_crew_before.count(_sid) == 1, _sid
    assert crew_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
for _sid in OLD_CREW_IDS + NEW_CREW_IDS + (REMOTE_ID,):
    assert ids1_before.count(_sid) == 0, (_sid, 'target on page 1')
    assert ids2_before.count(_sid) == 0, (_sid, 'target on page 2')
assert ids1_before.count(SETUP_ID) == 1 and ids2_before.count(SETUP_ID) == 0
assert ids_crew_before.count(SETUP_ID) == 0

old_crew = {sid: read_section(crew_before, sid) for sid in OLD_CREW_IDS}
old_caps = {sid: caption_of(old_crew[sid], sid) for sid in OLD_CREW_IDS}
old_setup = read_section(page1_before, SETUP_ID)
old_setup_cap = caption_of(old_setup, SETUP_ID)
remote_sec = read_section(crew_before, REMOTE_ID)

# The toc: one link per section, in section order.
toc_start = crew_before.index('<nav class="toc"')
toc_end = crew_before.index('</nav>', toc_start)
toc = crew_before[toc_start:toc_end]
assert toc.count('<a ') == EXPECT_CREW_BEFORE, (toc.count('<a '),)
assert re.findall(r'<a href="#([^"]+)">', toc) == ids_crew_before, (
    'the toc does not list the sections in order')


def toc_link(sid, h2):
    return '<a href="#%s">%s</a>' % (sid, h2)


TOC_CR_OLD = toc_link(CR_ID, CR_H2_OLD)
TOC_CR = toc_link(CR_ID, CR_H2)
TOC_CK = toc_link(CK_ID, CK_H2)
TOC_DRAG = toc_link(DRAG_ID, DRAG_H2)
TOC_MENU = toc_link(MENU_ID, MENU_H2)

# --------------------------------------------------------------------------
# The expected frames (a pure function of the current text).


def build_cr_section(sec, cap_for, h2, kind, label, sid):
    """The classes-readonly stage with the built banner and without the table."""
    out = sec
    assert sid == CR_ID
    assert h2_of(out) == h2 == CR_H2_OLD
    out = sub1(out, BANNER_OLD, banner(kind, label), 'banner')
    out = sub1(out, WHO_OLD + WHO_FOLLOW, WHO_FOLLOW, 'who-can-change table')
    out = sub1(out, HEIGHT_OLD, HEIGHT_NEW, 'stage height')
    cap = caption_of(out, sid)
    out = set_caption(out, sid, cap, add_pin(cap_for, sid))
    return out


def expected_cr(sec):
    cap = old_caps[CR_ID]
    if PIN in cap:
        return sec
    if cap != CR_CAP_OLD:
        missing(CR_ID, cap, 'old Planned caption', CR_CAP_OLD, cap)
    require(sec, '<h2>%s</h2>' % CR_H2_OLD, CR_ID, cap, 'old h2')
    for old, what in ((BANNER_OLD, 'old banner with the Planned pill'),
                      (WHO_OLD + WHO_FOLLOW, 'Who can change table'),
                      (HEIGHT_OLD, 'stage height 1000px')):
        require(sec, old, CR_ID, cap, what)
    return build_cr_section(sec, CR_CAP, CR_H2, 'worktree', LINKED_LABEL,
                            CR_ID)


def expected_ck(cr_final):
    """The checkout twin: the redrawn frame, its id, h2, caption and banner."""
    out = cr_final
    out = sub1(out, '<section id="%s">' % CR_ID, '<section id="%s">' % CK_ID,
               'twin id')
    out = sub1(out, '<h2>%s</h2>' % CR_H2, '<h2>%s</h2>' % CK_H2, 'twin h2')
    out = sub1(out, banner('worktree', LINKED_LABEL),
               banner('checkout', CHECKOUT_LABEL), 'twin banner')
    cap = caption_of(out, CK_ID)
    out = set_caption(out, CK_ID, cap, add_pin(CK_CAP, CK_ID))
    return out


def expected_drag(sec):
    cap = old_caps[DRAG_ID]
    if PIN in cap:
        return sec
    if first_word(cap) != 'Planned':
        missing(DRAG_ID, cap, 'Planned caption first word', 'Planned',
                first_word(cap))
    require(cap, DRAG_OPEN_OLD, DRAG_ID, cap, 'the drag opening sentence')
    new_cap = sub1(cap, DRAG_OPEN_OLD, DRAG_OPEN_NEW, 'drag opening')
    new_cap = add_pin(new_cap, DRAG_ID)
    return set_caption(sec, DRAG_ID, cap, new_cap)


# The menu frame: the board chrome of crew-write-remote, rebuilt for one card.
remote_stage = stage_html(remote_sec)
_cut = remote_stage.index('<div class="cwboard"')
MENU_HEAD = remote_stage[:_cut]
assert MENU_HEAD.count('style="height:830px"') == 1, 'remote stage height'
MENU_HEAD = MENU_HEAD.replace('style="height:830px"',
                              'style="height:%dpx"' % STAGE_HEIGHT_MENU)
assert 'Planned' not in MENU_HEAD
assert MENU_HEAD.endswith('</span></div>'), MENU_HEAD[-40:]
MENU_TAIL = '</div></main></div></div></div>'
assert remote_stage.endswith(MENU_TAIL), remote_stage[-60:]

NAME1 = 'Rename returnTo to next in the session code'
NAME2 = 'Use next in the auth redirect when it points inside the app'
NAME3 = 'Which target wins when both next and returnTo are set?'
REFUSED = 'Crew workers on Codex are not available yet.'
WAITS = ('No check this version can run decided the task, so a person '
         'decides.')
MORE = ('<span class="icb" role="button" aria-label="Actions for %s" '
        'aria-haspopup="menu" aria-expanded="%s" style="margin-left:auto">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg>'
        '</span>')
ENGINE = '<b style="font-weight:500;color:var(--t1)">%s</b><span class="mdl">%s</span>'


def card(kind, ago, name, engine, model, extra, needs, expanded):
    return (
        '<div class="cwcard%s"><div class="k" style="flex-wrap:wrap"><b>%s</b>'
        '<span>updated %s</span>%s</div><div class="t">%s</div><div class="e">'
        '%s</div><div class="ln">owner Lead</div>%s</div>'
        % (' cneeds' if needs else '', kind, ago,
           MORE % (esc(name), 'true' if expanded else 'false'), esc(name),
           ENGINE % (engine, model), extra))


def refused_line():
    return '<div class="ln"><span><b>Could not start</b> ' + MID + ' ' + esc(
        REFUSED) + '</span></div>'


def head(label, tone, n, amber=False, spin=False):
    mark = ('<i class="spin" aria-label="Working"></i>' if spin
            else '<i class="sd"></i>')
    return ('<div class="cwch%s"><span class="st %s">%s%s</span><span '
            'class="n">%d</span></div>' % (' amber' if amber else '', tone,
                                           mark, label, n))


def rail(label, n):
    return ('<div class="cwcol crail"><span class="num">%d</span><svg '
            'class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>'
            '<span class="nmv">%s</span></div>' % (n, label))


def item(label, kind=None, note=None):
    if note:
        return ('<div class="it off" role="menuitem" aria-disabled="true"><div>'
                '<b>%s</b> <span style="margin-left:6px;color:var(--t3);'
                'font-size:11.5px">%s</span></div></div>' % (esc(label), note))
    return ('<div class="it" role="menuitem"><div><b>%s</b></div></div>'
            % esc(label))


def menu_html():
    items = (item('Cancel') + item('Start on opencode')
             + item('Message into a lane', note='Planned')
             + item('Add reviewer lane', note='Planned')
             + item('Answer a worker' + RSQ + 's question', note='Planned')
             + item('Propose a check', note='Planned'))
    return ('<div style="position:absolute;right:116px;top:86px;z-index:40;'
            'width:270px"><div class="cwmenu" role="menu" aria-label="Task '
            'actions">' + items + '</div></div>')


def menu_stage():
    chips = ('<div class="cwtool" role="group" aria-label="Filter the board" '
             'style="padding:8px 16px 0;border-bottom:0"><span class="fil '
             'on">All 5</span><span class="fil">codex 4</span><span '
             'class="fil">opencode 1</span><span class="fil">implement 4'
             '</span><span class="fil">research 1</span></div>')
    cols = (
        '<div class="cwcol ">' + head('Queued', 'neutral', 0) + '</div>'
        '<div class="cwcol ">' + head('Routed', 'neutral', 0) + '</div>'
        '<div class="cwcol ">' + head('Running', 'info', 0, spin=True)
        + '</div>'
        '<div class="cwcol ">' + head('Verifying', 'info', 0, spin=True)
        + '</div>'
        '<div class="cwcol ">' + head('Needs you', 'warn', 3, amber=True)
        + '<div class="cwcards">'
        + card('implement', '2m ago', NAME1, 'codex', 'GPT-5.5 ' + MID
               + ' Medium', refused_line(), False, True)
        + card('implement', '3m ago', NAME2, 'codex', 'GPT-5.5 ' + MID
               + ' Medium', refused_line(), False, False)
        + card('research', '5m ago', NAME3, 'opencode', 'DeepSeek V4 ' + MID
               + ' Medium', '<div class="ln amb">' + esc(WAITS) + '</div>',
               True, False)
        + '</div></div>'
        + rail('Passed', 0) + rail('Stopped ' + MID + ' Cancelled', 2))
    board = ('<div class="cwboard" style="padding:14px 16px;position:'
             'relative">' + cols + menu_html() + '</div>')
    out = MENU_HEAD + chips + board + MENU_TAIL
    assert out.count('<div') == out.count('</div>')
    assert imbalance(out) == (0, 0), imbalance(out)
    assert out.count('role="menuitem"') == 6
    assert out.count('Start on opencode') == 1 and 'Start on codex' not in out
    assert out.count('>Planned</span>') == 4
    assert out.count('aria-expanded="true"') == 1
    assert out.count('Could not start</b>') == 2
    return out


def build_section(sid, h2, cap, stage):
    out = ('<section id="%s"><h2>%s</h2><p>%s</p>%s</section>'
           % (sid, h2, cap, stage))
    assert out.count('<section id="%s">' % sid) == 1
    assert out.count('id="%s"' % sid) == 1
    assert out.count(PIN) == 1, (sid, out.count(PIN))
    assert out.count('</h2>') == 1 and out.count('</p>') == 1
    assert imbalance(out) == (0, 0), (sid, imbalance(out))
    return out


EXPECTED = {}
EXPECTED[CR_ID] = expected_cr(old_crew[CR_ID])
EXPECTED[CK_ID] = expected_ck(EXPECTED[CR_ID])
EXPECTED[DRAG_ID] = expected_drag(old_crew[DRAG_ID])
EXPECTED[MENU_ID] = build_section(MENU_ID, MENU_H2, add_pin(MENU_CAP, MENU_ID),
                                  menu_stage())
EXPECTED_CAPS = {sid: caption_of(EXPECTED[sid], sid)
                 for sid in OLD_CREW_IDS + NEW_CREW_IDS}
for _sid in NEW_CREW_IDS + (CR_ID,):
    assert imbalance(EXPECTED[_sid]) == (0, 0) or _sid == CR_ID, _sid
assert imbalance(EXPECTED[CR_ID]) == imbalance(old_crew[CR_ID]), (
    imbalance(EXPECTED[CR_ID]), imbalance(old_crew[CR_ID]))
assert imbalance(EXPECTED[CK_ID]) == imbalance(old_crew[CR_ID])
assert imbalance(EXPECTED[DRAG_ID]) == imbalance(old_crew[DRAG_ID])

# page 1: the setup frame
setup_expected_cap = None


def expected_setup(sec):
    cap = old_setup_cap
    if PIN in cap:
        return sec
    if PIN in sec:
        missing(SETUP_ID, cap, 'pass-268 pin before the edit', 0, sec.count(PIN))
    if LABEL_BETA not in sec:
        missing(SETUP_ID, cap, 'the Beta label', LABEL_BETA, 0)
    require(cap, SETUP_SENT_OLD, SETUP_ID, cap,
            'the sentence that calls the built wording wrong')
    require(sec, SETUP_LINE_OLD, SETUP_ID, cap, 'the stage line')
    new_cap = sub1(cap, SETUP_SENT_OLD, SETUP_SENT_NEW, 'setup sentence')
    new_cap = add_pin(new_cap, SETUP_ID)
    out = set_caption(sec, SETUP_ID, cap, new_cap)
    out = sub1(out, SETUP_LINE_OLD, SETUP_LINE_NEW, 'setup stage line')
    assert imbalance(out) == imbalance(sec), (imbalance(out), imbalance(sec))
    return out


setup_expected = expected_setup(old_setup)

applied_crew = {sid: (old_crew[sid] == EXPECTED[sid]) for sid in OLD_CREW_IDS}
new_applied = {sid: (sid in ids_crew_before
                     and read_section(crew_before, sid) == EXPECTED[sid])
               for sid in NEW_CREW_IDS}
toc_applied = (TOC_CK in toc and TOC_MENU in toc and TOC_CR in toc)
setup_applied = (old_setup == setup_expected)
print('Pass 268 state: crew frames applied %d/%d; new frames applied %d/%d; '
      'toc %s; page 1 setup frame %s'
      % (sum(applied_crew.values()), len(OLD_CREW_IDS),
         sum(new_applied.values()), len(NEW_CREW_IDS),
         'applied' if toc_applied else 'old',
         'applied' if setup_applied else 'old'))
ALL = (all(applied_crew.values()) and all(new_applied.values())
       and toc_applied and setup_applied)
ANY = (any(applied_crew.values()) or any(new_applied.values())
       or toc_applied or setup_applied or APPLIED)
if ANY and not ALL:
    _sid = next((s for s in OLD_CREW_IDS if not applied_crew[s]), None) or next(
        (s for s in NEW_CREW_IDS if not new_applied[s]), SETUP_ID)
    missing(_sid, old_caps.get(_sid, old_setup_cap),
            'all frames old or all already applied',
            'fully old or fully applied', 0)


def final_checks(crew, page1, ids_expected):
    """Everything that must hold once the pass is in."""
    assert crew.count(PIN) == 4, crew.count(PIN)
    assert crew.count(PIN_SENTENCE) == 4
    assert page1.count(PIN) == 1 and page1.count(PIN_SENTENCE) == 1
    assert page2_before.count(PIN) == 0
    assert section_ids(crew) == ids_expected
    assert crew.count('<section id=') == EXPECTED_CREW_SECTIONS + 2
    assert crew.count('<section') == crew.count('</section>')
    assert duplicate_ids(crew) == {}, duplicate_ids(crew)
    assert imbalance(crew) == crew_imbalance_before
    for sid in OLD_CREW_IDS + NEW_CREW_IDS:
        sec = read_section(crew, sid)
        cap = caption_of(sec, sid)
        assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE), sid
        assert sec == EXPECTED[sid], sid
        assert cap == EXPECTED_CAPS[sid], sid
    # first words and h2s
    for sid in (CK_ID, MENU_ID):
        assert first_word(caption_of(read_section(crew, sid), sid)) == 'Beta'
        assert '(Planned)' not in h2_of(read_section(crew, sid)), sid
    assert first_word(caption_of(read_section(crew, CR_ID), CR_ID)) == 'Planned'
    assert h2_of(read_section(crew, CR_ID)) == CR_H2_OLD
    assert first_word(caption_of(read_section(crew, DRAG_ID), DRAG_ID)) == (
        'Planned')
    assert h2_of(read_section(crew, DRAG_ID)) == DRAG_H2
    # the classes frames
    for sid, kind, label in ((CR_ID, 'worktree', LINKED_LABEL),
                             (CK_ID, 'checkout', CHECKOUT_LABEL)):
        sec = read_section(crew, sid)
        st = stage_html(sec)
        assert st.count(banner(kind, label)) == 1, sid
        assert 'Planned' not in st and 'Who can change' not in st, sid
        assert 'i-lock' not in banner(kind, label)
        assert st.count('>Test a path</span>') == 1
        assert st.count('Workers run as you, with your machine' + RSQ
                        + 's permissions.') == 1
        assert st.count('Agents can never edit the file') == 1
        assert 'the service does not say' not in sec
        assert 'style="height:%dpx"' % STAGE_HEIGHT_CR in st
    # the menu frame
    mn = stage_html(read_section(crew, MENU_ID))
    assert mn.count('Start on opencode') == 1 and 'Start on codex' not in mn
    assert 'style="height:%dpx"' % STAGE_HEIGHT_MENU in mn
    # order
    ids = section_ids(crew)
    assert ids[ids.index(CR_ID) + 1] == CK_ID
    assert ids[ids.index(DRAG_ID) + 1] == MENU_ID
    nav = crew[crew.index('<nav class="toc"'):crew.index(
        '</nav>', crew.index('<nav class="toc"'))]
    assert nav.count('<a ') == EXPECTED_CREW_SECTIONS + 2
    assert re.findall(r'<a href="#([^"]+)">', nav) == ids
    assert nav.count(TOC_CR) == 1 and nav.count(TOC_CK) == 1  # TOC_CR is the old link, kept
    assert nav.count(TOC_MENU) == 1 and nav.count(TOC_DRAG) == 1
    assert nav.index(TOC_CR) + len(TOC_CR) == nav.index(TOC_CK)
    assert nav.index(TOC_DRAG) + len(TOC_DRAG) == nav.index(TOC_MENU)
    # page 1
    assert section_ids(page1) == ids1_before
    assert page1.count(LABEL_PLANNED) == planned_before
    assert page1.count(LABEL_BETA) == beta_before
    sec = read_section(page1, SETUP_ID)
    cap = caption_of(sec, SETUP_ID)
    assert sec == setup_expected
    assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE)
    assert LABEL_BETA in sec and LABEL_PLANNED not in sec
    assert 'is wrong' not in cap and 'reported to Engineering' not in cap
    assert 'Pass 266' not in cap and 'Pass 258' in cap
    st = stage_html(sec)
    assert st.count(SETUP_LINE_NEW) == 1 and SETUP_LINE_OLD not in st
    assert imbalance(page1) == (0, 0)
    assert duplicate_ids(page1) == dups1_before
    page1_size_guard(len(page1.encode('utf-8')), 'final check')


def print_final(crew, page1):
    for sid in OLD_CREW_IDS + NEW_CREW_IDS:
        sec = read_section(crew, sid)
        print('%s final h2: %s' % (sid, h2_of(sec)))
        print('%s final caption: %s' % (sid, caption_of(sec, sid)))
        print('%s final stage text: %s' % (sid, stage_text(sec)))
    sec = read_section(page1, SETUP_ID)
    print('%s final caption: %s' % (SETUP_ID, caption_of(sec, SETUP_ID)))
    print('%s final stage text: %s' % (SETUP_ID, stage_text(sec)))


def scan_all(crew, page1):
    scan_other_frames(crew, 'crew-designs.html', set(OLD_CREW_IDS)
                      | set(NEW_CREW_IDS))
    scan_other_frames(page1, 'engineer-designs.html', {SETUP_ID})
    scan_other_frames(page2_before, 'engineer-designs-2.html', set())


if ALL:
    final_checks(crew_before, page1_before, section_ids(crew_before))
    assert sha256(page2_bytes) == page2_sha
    print('already applied: the crew page and page 1 carry the pass-268 '
          'edits; nothing written')
    print('changed crew ids already present: %s; added: %s; page 1: %s'
          % (', '.join(OLD_CREW_IDS), ', '.join(NEW_CREW_IDS), SETUP_ID))
    print('pins already present: crew 4, page 1 1, page 2 0')
    print('page 1 bytes: %d (unchanged)' % page1_len)
    print('page 2 bytes: %d (unchanged; sha256 %s)' % (page2_len, page2_sha))
    print('crew bytes: %d (unchanged)' % crew_len)
    print('page 1 labels: Planned %d, Beta %d' % (planned_before, beta_before))
    print('counts asserted: page 1 sections %d; page 2 sections %d; crew '
          'sections %d; changed crew ids 2; added crew ids 2; page 1 ids '
          'changed 1; duplicate ids page 1 %s, page 2 {}, crew %s'
          % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS,
             EXPECTED_CREW_SECTIONS + 2, dups1_before,
             duplicate_ids(crew_before)))
    page1_size_guard(page1_len, 'already applied')
    print_final(crew_before, page1_before)
    scan_all(crew_before, page1_before)
    sys.exit(0)

# --------------------------------------------------------------------------
# Old state: exact preflight. Every target frame has been read above; a missing
# string printed that frame's caption and exited 1 without writing.
assert crew_before.count(PIN) == 0 and page1_before.count(PIN) == 0 and (
    page2_before.count(PIN) == 0)
require(toc, TOC_CR_OLD, CR_ID, old_caps[CR_ID], 'classes-readonly toc link')
require(toc, TOC_DRAG, DRAG_ID, old_caps[DRAG_ID], 'crew-board-drag toc link')
for _sid in NEW_CREW_IDS:
    assert crew_before.count('id="%s"' % _sid) == 0, _sid

print()
print('--- before (stripped stage text) ---')
for _sid in OLD_CREW_IDS:
    print('%s before caption: %s' % (_sid, old_caps[_sid]))
    print('%s before stage: %s' % (_sid, stage_text(old_crew[_sid])))
print('%s before caption: %s' % (SETUP_ID, old_setup_cap))
print('%s before stage: %s' % (SETUP_ID, stage_text(old_setup)))

# --------------------------------------------------------------------------
# Edits.
crew_after = crew_before
for _sid in OLD_CREW_IDS:
    crew_after = sub1(crew_after, old_crew[_sid], EXPECTED[_sid],
                      'crew ' + _sid)
crew_after = sub1(crew_after, EXPECTED[CR_ID],
                  EXPECTED[CR_ID] + EXPECTED[CK_ID], 'insert checkout twin')
crew_after = sub1(crew_after, EXPECTED[DRAG_ID],
                  EXPECTED[DRAG_ID] + EXPECTED[MENU_ID], 'insert menu frame')
crew_after = sub1(crew_after, TOC_CR, TOC_CR + TOC_CK, 'toc classes')
crew_after = sub1(crew_after, TOC_DRAG, TOC_DRAG + TOC_MENU, 'toc menu')
assert crew_after != crew_before

page1_after = sub1(page1_before, old_setup, setup_expected, 'page 1 setup')
assert page1_after != page1_before

ids_after = section_ids(crew_after)
_expect_ids = list(ids_crew_before)
_expect_ids.insert(_expect_ids.index(CR_ID) + 1, CK_ID)
_expect_ids.insert(_expect_ids.index(DRAG_ID) + 1, MENU_ID)
assert ids_after == _expect_ids, 'crew section ids or order changed'
_attrs_expect = list(ids_crew_attrs_before)
_attrs_expect.insert(_attrs_expect.index(CR_ID) + 1, CK_ID)
_attrs_expect.insert(_attrs_expect.index(DRAG_ID) + 1, MENU_ID)
assert id_attributes(crew_after) == _attrs_expect, (
    'crew id attributes changed or duplicated')
assert duplicate_ids(crew_after) == {}, duplicate_ids(crew_after)

# Revert in memory: only the target sections, the toc and the added sections
# differ from the input.
_reverted = crew_after
_reverted = sub1(_reverted, TOC_CR + TOC_CK, TOC_CR, 'reverse toc classes')
_reverted = sub1(_reverted, TOC_DRAG + TOC_MENU, TOC_DRAG, 'reverse toc menu')
_reverted = sub1(_reverted, EXPECTED[DRAG_ID] + EXPECTED[MENU_ID],
                 EXPECTED[DRAG_ID], 'reverse menu frame')
_reverted = sub1(_reverted, EXPECTED[CR_ID] + EXPECTED[CK_ID],
                 EXPECTED[CR_ID], 'reverse twin')
for _sid in reversed(OLD_CREW_IDS):
    _reverted = sub1(_reverted, EXPECTED[_sid], old_crew[_sid],
                     'reverse crew ' + _sid)
assert _reverted == crew_before, 'crew changed outside the target sections'
assert crew_before.count('\r') == crew_after.count('\r')
assert crew_before.endswith('\n') == crew_after.endswith('\n')
assert imbalance(crew_after) == crew_imbalance_before, (
    'crew page balance changed', crew_imbalance_before, imbalance(crew_after))

_rev1 = sub1(page1_after, setup_expected, old_setup, 'reverse page 1 setup')
assert _rev1 == page1_before, 'page 1 changed outside the setup frame'
assert imbalance(page1_after) == (0, 0), imbalance(page1_after)
assert duplicate_ids(page1_after) == dups1_before
assert section_ids(page1_after) == ids1_before
assert sha256(page2_bytes) == page2_sha

final_checks(crew_after, page1_after, ids_after)

crew_after_bytes = crew_after.encode('utf-8')
crew_after_len = len(crew_after_bytes)
crew_delta = crew_after_len - crew_len
assert crew_delta == (
    sum(blen(EXPECTED[s]) - blen(old_crew[s]) for s in OLD_CREW_IDS)
    + blen(EXPECTED[CK_ID]) + blen(EXPECTED[MENU_ID])
    + blen(TOC_CK) + blen(TOC_MENU)), crew_delta
crew_after_sha = sha256(crew_after_bytes)
page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_after_sha = sha256(page1_after_bytes)

# --------------------------------------------------------------------------
print()
print('--- after ---')
print('changed crew ids: %s' % ', '.join(OLD_CREW_IDS))
print('added crew ids: %s (after %s); %s (after %s)'
      % (CK_ID, CR_ID, MENU_ID, DRAG_ID))
print('changed page 1 id: %s' % SETUP_ID)
print('toc edits: added links %s and %s; the %s and %s links keep '
      '"(Planned)"' % (CK_ID, MENU_ID, CR_ID, DRAG_ID))
for _sid in OLD_CREW_IDS:
    print('crew %s: %d -> %d bytes' % (_sid, blen(old_crew[_sid]),
                                       blen(EXPECTED[_sid])))
print('crew %s: new, %d bytes (stage height %d px)'
      % (CK_ID, blen(EXPECTED[CK_ID]), STAGE_HEIGHT_CR))
print('crew %s: new, %d bytes (stage height %d px)'
      % (MENU_ID, blen(EXPECTED[MENU_ID]), STAGE_HEIGHT_MENU))
print('page 1 %s: %d -> %d bytes' % (SETUP_ID, blen(old_setup),
                                     blen(setup_expected)))
print('pins: crew 4, page 1 1, page 2 0')
print('page 2 bytes: %d (unchanged; sha256 %s)' % (page2_len, page2_sha))
print('crew bytes: %d -> %d (%+d)' % (crew_len, crew_after_len, crew_delta))
print('crew sha256: %s -> %s' % (crew_sha, crew_after_sha))
print('page 1 bytes: %d -> %d (%+d)' % (page1_len, page1_after_len,
                                        page1_after_len - page1_len))
print('page 1 sha256: %s -> %s' % (page1_sha, page1_after_sha))
print('page 1 labels: Planned %d -> %d, Beta %d -> %d'
      % (planned_before, page1_after.count(LABEL_PLANNED), beta_before,
         page1_after.count(LABEL_BETA)))
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d -> %d; changed crew ids 2; added crew ids 2; changed page 1 ids 1; '
      'pins 5 (crew 4, page 1 1); menu items 6 (Start on engine 1, Planned 4); '
      'toc links %d; duplicate ids page 1 %s, page 2 {}, crew %s'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         EXPECTED_CREW_SECTIONS + 2, EXPECTED_CREW_SECTIONS + 2, dups1_before,
         duplicate_ids(crew_after)))
print('unmatched exact strings: none')
print()
scan_all(crew_after, page1_after)
print_final(crew_after, page1_after)

if DRY:
    print('dry run: nothing written')
    assert read_bytes(READ_CREW) == crew_bytes, 'crew page changed on a dry run'
    assert read_bytes(READ1) == page1_bytes and read_bytes(READ2) == page2_bytes
    page1_size_guard(page1_after_len, 'dry run (not written)')
else:
    page1_size_guard(page1_after_len, 'before write')
    write_text(WRITE_CREW, crew_after)
    write_text(WRITE1, page1_after)
    assert os.path.getsize(WRITE_CREW) == crew_after_len
    assert os.path.getsize(WRITE1) == page1_after_len
    print('crew page updated: %s' % WRITE_CREW)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 not written: %s' % READ2)
    assert read_bytes(WRITE_CREW) == crew_after_bytes
    assert read_bytes(WRITE1) == page1_after_bytes
    assert sha256(read_bytes(READ2)) == page2_sha
    print('crew size on disk: %d bytes' % os.path.getsize(WRITE_CREW))
    print('page 1 size on disk: %d bytes' % os.path.getsize(WRITE1))
    print('page 2 size on disk: %d bytes (unchanged)' % os.path.getsize(READ2))
    page1_size_guard(os.path.getsize(WRITE1), 'after write')
    print('second run: prints "already applied" and writes nothing')
