#!/usr/bin/env python3
"""Engineer page, pass 155: the web built the Cancel run button and the Edit from here rewind (app origin/main 6ec23a831).

Checked frame by frame against web/src on origin/main (read only) and its tests; see audit/pass-155-cancel-run-beta-motion-labels.md.
  Planned -> Beta (pill, TOC ' (Planned)' suffix, caption 'Beta. ...'):
    codemode-cancel-run, codemode-cancel-run-narrow, codemode-cancel-run-cancelling, codemode-cancel-run-failed (picture redrawn: the app's
    inline error is red text only, no icon), codemode-cancel-run-failed-person (same redraw),
    rewind-edit-confirm, rewind-edit-confirm-narrow, rewind-edit-went-back, rewind-edit-reran.
  Stay Planned, caption corrected, reason named (built, but no web test): rewind-edit-running, rewind-edit-error.
  Caption only (pill unchanged): codemode-run-running, codemode-cancel-run-cancelled, codemode-runs-list, codemode-worker-tools,
    host-claude-history-edit-from-here(+narrow), host-claude-history-rewound(+narrow).
  Picture changed (pill unchanged, Beta): host-claude-history-rewound(+narrow): the note line is the app's native wording.
Idempotent: does nothing once codemode-cancel-run carries Beta. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

HEAD_RE = re.compile(r'(<section id="[^"]*"><h2>)(.*?)(<span class="sbb-label">)([^<]*)(</span></h2><p>)(.*?)(</p>)', re.S)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new)


def pill(s):
    return HEAD_RE.match(s).group(4)


def cap(s):
    return HEAD_RE.match(s).group(6)


def stage(s):
    return s[HEAD_RE.match(s).end():]


def with_cap(s, new):
    m = HEAD_RE.match(s)
    return s[:m.start(6)] + new + s[m.end(6):]


def with_pill(s, new):
    m = HEAD_RE.match(s)
    return s[:m.start(4)] + new + s[m.end(4):]


if pill(sec(out, 'codemode-cancel-run').group(0)) == 'Beta':
    print('already applied: nothing to do')
    sys.exit(0)

N0 = len(re.findall(r'<section id=', src))
APP_OLD, APP = 'app origin/main f7bb43533', 'app origin/main 6ec23a831'
changed = {}   # sid -> (old, new)


def tail_of(c, web_old=None, web_new=None):
    t = c[c.index('Source (' + APP_OLD):].replace(APP_OLD, APP)
    if web_old:
        t = once(t, web_old, web_new)
    return t


CODE_WEB_OLD = ', web/src/features/codemode (RunBlock.tsx, CallList.tsx, api.ts; no cancel call exists there).'
CODE_WEB_NEW = ', web/src/features/codemode (RunBlock.tsx, api.ts, codemode.css, RunBlockCancel.test.tsx, RunBlockCancel.browser.test.tsx).'
REW_WEB_OLD = 'web/src/features/thread/MessageActions.tsx, web/src/product/timeline/projection.ts.'
REW_WEB_NEW = ('web/src/features/thread/MessageActions.tsx and its test, web/src/product/timeline/projection.ts and projection.test.ts '
               '(app 3a9f4259b, hide what a rewind removed and say how it went back).')


def edit(sid, fn):
    old = sec(out, sid).group(0)
    new = fn(old)
    assert new != old, sid
    changed[sid] = (old, new)


# ------------------------------------------------------------------------------------------------ Cancel run, Beta
CANCEL_WHO = ('No MCP tool, script or Crew worker can cancel (crates/orbyn-core/src/crew/tests/code_mode.rs::no_tool_or_script_can_cancel_a_run).')


def cancel_run(s):
    c = cap(s)
    new = (
        'Beta. The Cancel run button is built (app ad8cbcff7). It sits at the right end of the run block’s own header line, the Run ID line, after the plug mark '
        'and the run id (RunBlock.tsx; codemode.css keeps it on that line at every width). It is the app’s small secondary button with no icon (Button small). '
        'It shows while the record says running or paused, the two states the service cancels, and on no settled block (canCancel), and only where the page can '
        'send the person key: a browser tab with no desktop shell and no dev preview gets no button (canSendPersonKey, api/personKey.ts). One press sends one '
        'POST /api/code-runs/{id}/cancel with no body; the answer is the updated run record, which every block showing that run settles from '
        '(codemode-cancel-run-cancelled). It does not ask first, as Stop in the composer does not. A call whose effect was already in flight may still finish '
        'that effect (docs/code-mode.md, Cancel). The thread’s own turn is not stopped by it: the engine is handed the cancelled reply and goes on. '
        + CANCEL_WHO + ' The runs list has no row action (RunsList.tsx has only the row that opens the run). A paused run carries the same button; cancelling it '
        'denies the approvals it waits on with the reason “The run was cancelled.” (::a_paused_run_with_a_pending_approval_is_cancelled_and_the_approval_is_denied); '
        'no separate frame. Tests: RunBlockCancel.test.tsx “is offered on a %s run” (running and paused), “is absent on a %s run” (completed and error), “is absent '
        'where the page cannot send the person key”, and “sends exactly one POST to the run’s cancel route, then settles to Cancelled”; '
        'RunBlockCancel.browser.test.tsx for the browser tab with no shell. The picture draws the button in the page’s own small secondary style, not the app’s exact '
        'button. ' + tail_of(c, CODE_WEB_OLD, CODE_WEB_NEW))
    return with_pill(with_cap(s, new), 'Beta')


def cancel_narrow(s):
    c = cap(s)
    new = (
        'Beta. The same button in a 640 px window. The Run ID line stays one row with the button at its right end: the button is flex: none on the run’s header row '
        '(.cm-cancel) and the run id wraps before it does. No test measures the layout at this width (jsdom has none); the tests of codemode-cancel-run cover that '
        'the button is offered. Everything else is the narrow run block of codemode-run-narrow, drawn while the script runs. Person-only, no confirm; see '
        'codemode-cancel-run for the route, who can press it and what it does to the thread. ' + tail_of(c, CODE_WEB_OLD, CODE_WEB_NEW))
    return with_pill(with_cap(s, new), 'Beta')


def cancel_cancelling(s):
    c = cap(s)
    new = (
        'Beta. While the request is out the button is disabled, shows a spinner and says Cancelling (the app’s busy button: disabled and aria-busy, a spinner before '
        'the label; RunBlock.tsx cancel()). Nothing else on the block moves yet: the footer still says Running and the last call still spins, because the service '
        'answers only after it has stopped the script (the route waits up to 2 seconds for the task to drop, docs/code-mode.md) and the answer is the updated run '
        'record, which the block then draws (codemode-cancel-run-cancelled). A second press cannot happen while busy: the block also holds a ref, so a second press '
        'is not another request, and the service would answer the same record and write nothing new '
        '(crates/orbyn-core/src/crew/tests/code_mode.rs::two_concurrent_cancels_answer_the_record_once). Test: RunBlockCancel.test.tsx “shows a disabled spinner and '
        'Cancelling while the request is out, with the block otherwise unchanged” (the button named Cancelling is disabled and aria-busy, the footer says Running, '
        'one POST, then the footer says Cancelled). ' + tail_of(c, CODE_WEB_OLD, CODE_WEB_NEW))
    return with_pill(with_cap(s, new), 'Beta')


# the app's inline error is a plain <p class="field-error">: red text, no icon (RunBlock.tsx, base.css)
OLD_ALERT = ('<div role="alert" style="display:flex;align-items:flex-start;gap:8px;padding:0 12px 8px;font:12.5px/1.5 var(--sans);color:var(--red)">'
             '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg><span style="flex:1;min-width:0;overflow-wrap:anywhere">%s</span></div>')
NEW_ALERT = '<p role="alert" style="margin:0;padding:0 12px 8px;font:12.5px/1.5 var(--sans);color:var(--red);overflow-wrap:anywhere">%s</p>'
MSG_FINISHED = 'This run already ended.'
MSG_PERSON = 'This action needs the person at the desktop app.'


def redraw_alert(s, msg):
    return once(s, OLD_ALERT % msg, NEW_ALERT % msg)


def cancel_failed(s):
    c = cap(s)
    new = (
        'Beta. When the service answers 409 run_finished, a red line under the Run ID line says “This run already ended.” and the block reads the run again '
        '(refreshCodeRun), so it repaints from the record; until it says otherwise the button is offered again (RunBlock.tsx cancel(): the app words this code '
        'itself). The line is the app’s inline error (field-error): red text only, no icon, under the header line, role alert. What the person gets when the run '
        'finished between the last read and the press, or when the record still says running but the run is no longer live here (after a restart): '
        'crates/orbyn-core/src/crew/tests/code_mode.rs::a_finished_run_is_not_cancellable_and_unknown_or_lost_runs_are_not. The picture shows the block before the '
        'reload repaints it. The other answers: 404 not_found is read as “not offered” (cancelCodeRun gives null): no line, the run is read again and the button '
        'stays; any other failure shows the service’s own message under the line, for example 503 “The service is restarting.”; 403 person_required is '
        'codemode-cancel-run-failed-person; 400 invalid_input, “This route takes no body.”, cannot happen from the web, which sends no body. Tests: '
        'RunBlockCancel.test.tsx “says the run already ended on 409, reloads it, and offers the button again”, “reloads a run that answered 404 silently” and '
        '“shows another failure’s own message and offers the button again”. ' + tail_of(c, CODE_WEB_OLD, CODE_WEB_NEW))
    s = redraw_alert(s, MSG_FINISHED)
    return with_pill(with_cap(s, new), 'Beta')


def cancel_failed_person(s):
    c = cap(s)
    new = (
        'Beta. 403 person_required: the line says “This action needs the person at the desktop app.” (the app words this code itself, RunBlock.tsx), red text under '
        'the Run ID line with no icon, as in codemode-cancel-run-failed. Nothing was cancelled, the run goes on and the button is offered again. The button is only '
        'drawn where the page can send the person key, so this is the answer when the service still refuses the key (canSendPersonKey, api/personKey.ts). A '
        'service started without a shell answers 403 desktop_required, “This action is only available in the desktop app.”, and the line shows that message as '
        'it is. Tests: RunBlockCancel.test.tsx “says the person is needed at the desktop app on 403, and offers the button again”; the service side is '
        'crates/orbynd/tests/code_mode.rs::cancel_needs_the_person_key_like_every_person_route and ::a_shell_less_service_answers_desktop_required. '
        + tail_of(c, CODE_WEB_OLD, CODE_WEB_NEW))
    s = redraw_alert(s, MSG_PERSON)
    return with_pill(with_cap(s, new), 'Beta')


edit('codemode-cancel-run', cancel_run)
edit('codemode-cancel-run-narrow', cancel_narrow)
edit('codemode-cancel-run-cancelling', cancel_cancelling)
edit('codemode-cancel-run-failed', cancel_failed)
edit('codemode-cancel-run-failed-person', cancel_failed_person)

# ------------------------------------------------------------------------------------------------ Cancel run, caption only
STALE_PASS = '; the codemode-cancel-run frames still carry Planned and are due a pill pass)'
FRESH_PASS = '; its frames codemode-cancel-run, -narrow, -cancelling, -failed and -failed-person are Beta since pass 155)'


def run_running(s):
    c = cap(s)
    c = once(c, 'The web has no Cancel run button yet, so this picture draws none; the Planned button is drawn in codemode-cancel-run and the frames after it (cancelling, failed, cancelled). The rest of this frame is built, which is why the pill stays Beta.',
             'The web draws a Cancel run button at the right end of the Run ID line while a run is running or paused, where the page can send the person key (RunBlock.tsx canCancel, built in app ad8cbcff7); this picture draws the block without it, and the button is drawn in codemode-cancel-run and the frames after it (cancelling, failed, cancelled), all Beta. The rest of this frame is built.')
    return with_cap(s, c)


def cancelled(s):
    return with_cap(s, once(cap(s), STALE_PASS, FRESH_PASS))


def runs_list(s):
    return with_cap(s, once(cap(s), STALE_PASS, FRESH_PASS))


def worker_tools(s):
    # this frame's heading carries a Planned status chip, not the sbb pill: edit the section text directly
    return once(s, '(docs/code-mode.md, Cancel); the web has no Cancel run button yet.',
                '(docs/code-mode.md, Cancel); the web’s Cancel run button on the run block (RunBlock.tsx, codemode-cancel-run) is the person’s way to it.')


edit('codemode-run-running', run_running)
edit('codemode-cancel-run-cancelled', cancelled)
edit('codemode-runs-list', runs_list)
edit('codemode-worker-tools', worker_tools)

# ------------------------------------------------------------------------------------------------ Edit from here
CONFIRM_WORDS = ('“Edit from here?”, “The conversation continues from before this message. Messages from here on are hidden; the log keeps them.”, '
                 '“Claude Code goes back in its own session when it can. When it can’t, it carries on in a new session and is given the earlier conversation as text.” '
                 '(the engine’s name comes from the thread’s engine, “The engine” when the catalogue has not named it), the unchecked box “Also restore files to this point”, '
                 'Cancel and Rewind')


def rewind_confirm(s):
    c = cap(s)
    new = (
        'Beta. The dialog is built word for word (MessageActions.tsx and ConfirmDialog): ' + CONFIRM_WORDS + '. Test: MessageActions.test.tsx “says what a rewind hides '
        'and who goes back” asserts the heading, both sentences and the unchecked box; “edits a user message in the same thread without offering another fork action” '
        'presses Rewind and asserts the call. It asks Claude Code to go back to before this message in its own session; where it cannot, it carries on in a new '
        'session and is given the earlier conversation as text, up to 16,000 characters with the oldest dropped first (docs/architecture.md). The page cannot say '
        'which will happen before the press: the route takes {run_id, restore_files} and answers 204 with no body, and which path ran appears only afterwards, in the '
        'logged thread.rewound event, which the web reads and words in the note (rewind-edit-went-back, rewind-edit-reran). “Messages from here on are hidden; the log '
        'keeps them” is built: the web leaves out what a rewind removed and keeps the log whole (projection.ts; projection.test.ts “hides what a rewind removed and keeps '
        'what came after it”). “Also restore files to this point” is unchanged: the files go back first, from the run’s start checkpoint, and it is refused while '
        'another live thread shares the folder (rewind-edit-error). The text of the message goes back to the composer when it succeeds (MessageActions.tsx puts it in the '
        'draft; the first test asserts it). ' + tail_of(c, REW_WEB_OLD, REW_WEB_NEW))
    return with_pill(with_cap(s, new), 'Beta')


def rewind_confirm_narrow(s):
    c = cap(s)
    new = ('Beta. The dialog of rewind-edit-confirm in a 640 px window: the same words, tested in MessageActions.test.tsx. The dialog keeps its 440 px width and the '
           'sentences wrap inside it; the buttons stay on one row. No test measures the layout at this width. Everything else is as in the wide frame. '
           + tail_of(c, REW_WEB_OLD, REW_WEB_NEW))
    return with_pill(with_cap(s, new), 'Beta')


def rewind_running(s):
    c = cap(s)
    c = once(c, 'Planned, not built: the wording; the busy state is built. While the request is out',
             'Planned: built, but no web test holds a rewind in flight. The wording is built and tested (rewind-edit-confirm). While the request is out')
    c = once(c, 'the checkbox state is kept in the picture. Source (app origin/main f7bb43533)',
             'the checkbox state is kept in the picture. The busy button and the disabled Cancel are ConfirmDialog’s own (Dialog.tsx); Dialog.test.tsx covers only that a busy dialog ignores Escape, and MessageActions.test.tsx never holds the request, so the frame keeps its Planned pill until a test does. Source (app origin/main f7bb43533)')
    c = c.replace(APP_OLD, APP)
    return with_cap(s, c)


def rewind_error(s):
    c = cap(s)
    c = once(c, 'Planned, not built: the wording; the inline error is built. A failed rewind',
             'Planned: built, but no web test makes a rewind fail. The wording is built and tested (rewind-edit-confirm). A failed rewind')
    c = once(c, 'There is no error for a rewind point that expired',
             'The app shows the line as ConfirmDialog’s field-error under the checkbox (Dialog.tsx); no test in web/src makes the rewind throw, so the frame keeps its Planned pill until one does. There is no error for a rewind point that expired')
    c = c.replace(APP_OLD, APP)
    return with_cap(s, c)


CAVEAT_START = 'Caveat that is not drawn (open question 1 for Eng 2)'


def rewind_went_back(s):
    c = cap(s)
    caveat = c[c.index(CAVEAT_START):c.index(' The messages after the note are drawn hidden')]
    new = (
        'Beta. After a native rewind the web draws one quiet line, “Went back to before this message. Claude Code continues in its own session from there.” '
        '(projection.ts LIFECYCLE_NOTES reads native from the logged thread.rewound event and takes the engine’s name from the thread). The core logs thread.rewound '
        'with {through, native: true} only when Claude Code went back in its own session (conversation/checkpoints.rs; the Codex twin is asserted in '
        'crates/orbynd/tests/checkpoints.rs a_codex_rewind_reverts_its_own_session_and_keeps_it). The words say went back only because the event says native: true '
        '(projection.test.ts “says went back only for a native rewind, naming the engine”, which also pins the line without an engine name and for a native that is '
        'not the boolean true). ' + caveat + ' The messages after the note are drawn hidden: the web leaves out what the rewind removed (projection.test.ts '
        '“hides what a rewind removed and keeps what came after it”, “drops every item and usage the removed events produced”). The edited text is back in the '
        'composer (built; MessageActions.test.tsx). ' + tail_of(c, REW_WEB_OLD, REW_WEB_NEW))
    return with_pill(with_cap(s, new), 'Beta')


def rewind_reran(s):
    c = cap(s)
    head = c[len('Planned, not built: the note. '):c.index(' Today’s note is the same line')]
    new = (
        'Beta. ' + head + ' The web words it from the event: “Continued from before this message in a new session. Claude Code was given the earlier conversation as '
        'text, not its own history.” (projection.ts; projection.test.ts “says went back only for a native rewind, naming the engine” pins this line for an event with '
        'no native field and for one whose native is not the boolean true). So the person can tell this note from rewind-edit-went-back, although the route answers 204 '
        'for both. The messages the rewind removed are hidden, as in rewind-edit-went-back, and the edited text is back in the composer (built). '
        + tail_of(c, REW_WEB_OLD, REW_WEB_NEW))
    return with_pill(with_cap(s, new), 'Beta')


edit('rewind-edit-confirm', rewind_confirm)
edit('rewind-edit-confirm-narrow', rewind_confirm_narrow)
edit('rewind-edit-running', rewind_running)
edit('rewind-edit-error', rewind_error)
edit('rewind-edit-went-back', rewind_went_back)
edit('rewind-edit-reran', rewind_reran)

# ------------------------------------------------------------------------------------------------ host-claude-history-*: stale statements
OLD_NOTE = 'Rewound to an earlier point.</p>'
NEW_NOTE = 'Went back to before this message. Claude Code continues in its own session from there.</p>'


def host_edit(s):
    return with_cap(s, once(cap(s),
        'and the web reads the event’s name only, so the dialog and the note are the same for both: the Planned frames rewind-edit-* draw what the person should be told.',
        'and the dialog is the same for both; the web reads native from the event and words the note (rewind-edit-went-back, rewind-edit-reran) and hides the messages the rewind removed (projection.ts, app 3a9f4259b).'))


def host_rewound(s):
    c = cap(s)
    c = once(c, 'a quiet line says “Rewound to an earlier point.” (thread.rewound, projection.ts)',
             'a quiet line says “Went back to before this message. Claude Code continues in its own session from there.” (thread.rewound with native: true, projection.ts; when the core had to hand the conversation over it says “Continued from before this message in a new session. Claude Code was given the earlier conversation as text, not its own history.” instead, rewind-edit-reran)')
    c = once(c, 'and the note is the same line either way, because the web reads the event’s name only (the Planned frames rewind-edit-went-back and rewind-edit-reran draw the two honest wordings).',
             'and the note says which happened (rewind-edit-went-back, rewind-edit-reran).')
    c = once(c, 'No code in web/src hides the messages after the note, although docs/architecture.md says clients do; the picture draws them hidden (open question, pass 132).',
             'The web hides the messages the rewind removed and keeps the log whole (projection.ts; projection.test.ts “hides what a rewind removed and keeps what came after it”); the picture draws them hidden.')
    s = with_cap(s, c)
    return once(s, OLD_NOTE, NEW_NOTE)


for sid in ('host-claude-history-edit-from-here', 'host-claude-history-edit-from-here-narrow'):
    edit(sid, host_edit)
for sid in ('host-claude-history-rewound', 'host-claude-history-rewound-narrow'):
    edit(sid, host_rewound)

# ------------------------------------------------------------------------------------------------ apply
for sid, (a, b) in changed.items():
    out = out.replace(a, b)
    assert out.count(b) == 1, sid

TOC_BETA = ['codemode-cancel-run', 'codemode-cancel-run-narrow', 'codemode-cancel-run-cancelling', 'codemode-cancel-run-failed',
            'codemode-cancel-run-failed-person', 'rewind-edit-confirm', 'rewind-edit-confirm-narrow', 'rewind-edit-went-back', 'rewind-edit-reran']
toc_old = {}
for sid in TOC_BETA:
    pat = re.compile(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(sid))
    assert len(pat.findall(out)) == 1, sid
    out = pat.sub(r'\1\2', out)

# ------------------------------------------------------------------------------------------------ checks
def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert len(ids(out)) == N0 and ids(out) == ids(src) and len(set(ids(out))) == N0
assert out.count('<a href="#') == src.count('<a href="#')
assert re.search(r'Sample data, not a real workspace\. %d screens' % N0, out)
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid

# TOC: only the nine ' (Planned)' suffixes differ
src_toc = src
for sid in TOC_BETA:
    src_toc = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(sid), r'\1\2', src_toc)


def strip_sections(t):
    return re.sub(r'<section id="[^"]*">.*?</section>', '<S/>', t, flags=re.S)


assert strip_sections(out) == strip_sections(src_toc), 'bytes outside the changed sections differ'
assert [x for x in re.findall(r'<a href="#[^"]*">[^<]*</a>', out) if 'Planned' in x] == \
       [x for x in re.findall(r'<a href="#[^"]*">[^<]*</a>', src) if 'Planned' in x and not any('href="#%s"' % i in x for i in TOC_BETA)]


class Bal(HTMLParser):
    VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'rect', 'circle', 'line', 'polyline', 'polygon'}

    def __init__(self):
        super().__init__()
        self.stack, self.bad = [], 0

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.bad += 1
        else:
            self.stack.pop()


PICTURE_CHANGED = {'codemode-cancel-run-failed', 'codemode-cancel-run-failed-person', 'host-claude-history-rewound', 'host-claude-history-rewound-narrow'}
EXPECT_PILL = {i: 'Beta' for i in TOC_BETA}
EXPECT_PILL.update({'rewind-edit-running': 'Planned', 'rewind-edit-error': 'Planned'})
for sid, (a, b) in changed.items():
    bs = sec(out, sid).group(0)
    bal = Bal()
    bal.feed(bs)
    assert bal.bad + len(bal.stack) == 0, sid
    assert bs.count('<div') == bs.count('</div>'), sid
    if sid == 'codemode-worker-tools':
        assert bs.replace('the web’s Cancel run button on the run block (RunBlock.tsx, codemode-cancel-run) is the person’s way to it.', 'the web has no Cancel run button yet.') == a
        continue
    ma, mb = HEAD_RE.match(a), HEAD_RE.match(bs)
    assert ma.group(2) == mb.group(2), sid          # same heading
    assert ma.group(6) != mb.group(6), sid          # caption changed
    want = EXPECT_PILL.get(sid, ma.group(4))
    assert mb.group(4) == want, (sid, mb.group(4))
    if sid in EXPECT_PILL and sid in TOC_BETA:
        assert ma.group(4) == 'Planned', sid
    if sid not in PICTURE_CHANGED:
        assert stage(a) == stage(bs), 'stage differs: ' + sid
    if sid.startswith(('codemode-cancel-run', 'rewind-edit')) and sid != 'codemode-cancel-run-cancelled':
        assert 'f7bb43533' not in cap(bs), sid
a, b = changed['codemode-cancel-run-failed']
assert stage(b) == stage(a).replace(OLD_ALERT % MSG_FINISHED, NEW_ALERT % MSG_FINISHED) and OLD_ALERT % MSG_FINISHED in stage(a)
a, b = changed['codemode-cancel-run-failed-person']
assert stage(b) == stage(a).replace(OLD_ALERT % MSG_PERSON, NEW_ALERT % MSG_PERSON) and OLD_ALERT % MSG_PERSON in stage(a)
for sid in ('host-claude-history-rewound', 'host-claude-history-rewound-narrow'):
    a, b = changed[sid]
    assert stage(b) == stage(a).replace(OLD_NOTE, NEW_NOTE) and stage(a).count(OLD_NOTE) == 1
assert 'Rewound to an earlier point.' not in ''.join(sec(out, i).group(0) for i in ('host-claude-history-rewound', 'host-claude-history-rewound-narrow'))
assert len(changed) == 19, len(changed)

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed, %d pills relabelled' % (OUT, len(changed), len(TOC_BETA)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed, %d pills relabelled' % (len(changed), len(TOC_BETA)))
