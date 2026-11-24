#!/usr/bin/env python3
"""Engineer page, pass 161: the three Edit from here states the web now tests go Beta (app PR #1435, origin/main b5f60561c).

Checked frame by frame against web/src and crates on origin/main (read only, git show); see audit/pass-161-rewind-beta-flip.md.
  -> Beta (pill, TOC ' (Planned)' suffix where there is one, caption 'Beta. ...'):
    rewind-edit-running   test: MessageActions.test.tsx "holds the dialog while a rewind is in flight"
    rewind-edit-error     tests: MessageActions.test.tsx "keeps the dialog open with the service's sentence when a rewind fails" (shared_directory)
                                 and "shows the service's sentence when the thread already has an active run" (thread_busy)
    rewind-edit-menu-running   test: MessageActions.test.tsx "turns Edit from here off while a turn runs, and keeps Copy".
                          The artifact already carried Beta and no TOC suffix for this frame, with no test named; this pass names the test and
                          corrects the picture's disabled opacity to the app's .55 (base.css .icon-btn:disabled).
  Captions corrected to what the app does on origin/main: the core's refusal sentences (thread_busy, folder_untrusted, the two 404s, the files
  failures), the order (engine step, files, one store transaction) and the rewind point, which has no expiry (the 2-minute RESUME_AT_TTL was removed
  in app 277cdf80d; pool.rs note_resume_at and take_resume_at say "no expiry").
Idempotent: does nothing once rewind-edit-running carries Beta. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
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


if pill(sec(out, 'rewind-edit-running').group(0)) == 'Beta':
    print('already applied: nothing to do')
    sys.exit(0)

N0 = len(re.findall(r'<section id=', src))
APP = 'app origin/main b5f60561c'
changed = {}   # sid -> (old, new)

SERVICE_TAIL = ('POST /api/threads/{id}/rewind in crates/orbynd/src/routes/checkpoints.rs, Core::rewind_thread in '
                'crates/orbyn-core/src/conversation/checkpoints.rs, HostDriver::revert_session in agents/driver/host/driver.rs, '
                'docs/architecture.md and docs/engine-host-protocol.md (Native Claude rewind), ')
WEB_OLD = 'web/src/features/thread/MessageActions.tsx, web/src/product/timeline/projection.ts.'
WEB_NEW = ('web/src/features/thread/MessageActions.tsx and MessageActions.test.tsx (app 4b052732f, PR #1435), web/src/ui/Dialog.tsx (ConfirmDialog), '
           'web/src/ui/controls.tsx (IconButton, Button), web/src/styles/base.css (.field-error, .icon-btn:disabled).')


def tail_of(c):
    """The Source sentence of the old caption, with the new pin and the web files that matter here."""
    i = c.index('Source (app origin/main ')
    t = c[i:]
    t = re.sub(r'^Source \(app origin/main [0-9a-f]+\)', 'Source (' + APP + ')', t)
    return once(t, WEB_OLD, WEB_NEW)


def edit(sid, fn):
    old = sec(out, sid).group(0)
    new = fn(old)
    assert new != old, sid
    changed[sid] = (old, new)


# ------------------------------------------------------------------------------------------------ in flight
def running(s):
    c = cap(s)
    new = (
        'Beta. While the request is out ConfirmDialog holds the dialog: Cancel is disabled, Rewind is disabled with a spinner and aria-busy, and Escape does '
        'nothing (the dialog’s busy flag), so it cannot be closed halfway. Nothing else happens until the route answers: the message does not go back to the '
        'composer and the thread is not read again; when the route answers 204 the dialog closes, the text goes to the composer, and the thread is read once. '
        'Test: MessageActions.test.tsx “holds the dialog while a rewind is in flight” holds the request open and asserts the call, Rewind disabled and aria-busy, '
        'Cancel disabled, Escape (and the dialog’s cancel event) leaving the same dialog open, no draft and no refresh yet, then, once the request answers, the '
        'dialog gone, the draft set to the message and one refresh. The test runs with the box unticked; the picture ticks it because restoring files is the slow '
        'case, and the busy state is the same either way. The service holds the thread for the rewind: no run is admitted and no second rewind starts until it '
        'ends (conversation/runs/admission.rs hold_for_rewind; conversation/runs/tests.rs no_run_starts_while_its_thread_is_rewound). In rewind_thread the engine '
        'step comes first, then the files when asked, then one store write. The picture draws both buttons dimmed to .55, as the app does for a disabled '
        'button. The wording is built and tested (rewind-edit-confirm). ' + tail_of(c))
    return with_pill(with_cap(s, new), 'Beta')


# ------------------------------------------------------------------------------------------------ refused
def error(s):
    c = cap(s)
    new = (
        'Beta. A failed rewind keeps the dialog open, enables both buttons again and shows the service’s sentence under the checkbox in red, as the app’s inline '
        'error: ConfirmDialog setError(toFailure(failure).message), a p with class field-error and role alert (Dialog.tsx, base.css). The sentence is shown '
        'unchanged. Nothing was rewound and the text does not go to the composer. Drawn: 409 shared_directory, “1 other thread(s) work in this folder, so restoring '
        'could lose their work.” (error.rs SharedDirectory), from Also restore files while another live thread shares the folder (checkpoints.rs restore_for_rewind). '
        'Tests: MessageActions.test.tsx “keeps the dialog open with the service\'s sentence when a rewind fails” (a 409 shared_directory with the box ticked: the '
        'alert reads exactly that sentence, Rewind and Cancel are enabled, no draft, the call carries restore_files true, Cancel closes the dialog) and “shows the '
        'service\'s sentence when the thread already has an active run” (a 409 thread_busy, the same checks with the box unticked). They pin what the web does with '
        'a refusal: it shows the service’s sentence as it is. They do not pin the core’s words, and the thread_busy test uses its own sentence, “this thread '
        'already has an active run”, which is not what the rewind route sends. What the core sends today (checkpoints.rs and error.rs, read, not run; only the two '
        '404s below are asserted, in crates/orbynd/tests/checkpoints.rs): 409 thread_busy “This thread has an active run. Rewind it once the run finishes.” (a turn '
        'started after the page last read, or another rewind is under way); 403 folder_untrusted “Trust this folder before rewinding its thread.”; 404 not_found '
        '“This run was not found in this thread.” and “This thread was not found.” (both asserted), “The checkpoint for this run was not found.” (files asked, no '
        'checkpoint kept); “Your files were not changed. The thread was not rewound.” when the safety snapshot could not be made, “Your files may have changed. '
        'The thread was not rewound.” when the restore itself failed; any other store failure “Orbyn hit an internal error. Check the service log.” '
        '(CoreError::public_message). Order: the engine step is worked out first, then the files, then one store write; a failed restore forgets the native rewind '
        'point and leaves the thread where it was (checkpoints.rs a_failed_file_restore_leaves_the_thread_unrewound_and_its_point_forgotten). A rewind point waits '
        'with no expiry until the next run takes it (pool.rs note_resume_at, take_resume_at; tests/pool.rs), so there is no expired-point error; a host that cannot '
        'rewind answers 204 and the core falls back to the handoff without saying so. The wording of the dialog is built and tested (rewind-edit-confirm). '
        + tail_of(c))
    return with_pill(with_cap(s, new), 'Beta')


# ------------------------------------------------------------------------------------------------ menu, a turn runs
OLD_PENCIL = 'width:24px;height:24px;opacity:.45"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/>'
NEW_PENCIL = 'width:24px;height:24px;opacity:.55"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/>'


def menu_running(s):
    c = cap(s)
    new = (
        'Beta. While a turn runs on the thread the pencil is disabled (disabled when the thread’s active_run is set, or when the thread is not loaded yet) and '
        'carries no reason: its title is its own name, “Edit from here”, and nothing else; there is no description. Copy message stays. Pressing it does nothing; no '
        'dialog opens. Test: MessageActions.test.tsx “turns Edit from here off while a turn runs, and keeps Copy” (a thread with an active run: the pencil is disabled, '
        'its accessible name and title are “Edit from here”, it has no aria-description and no aria-describedby, Copy message is enabled, a click opens no dialog). '
        'The picture draws the disabled button dimmed to .55, as the app does (.icon-btn:disabled, not-allowed cursor), and a tip with the button’s name; the test '
        'pins the title, and whether a browser shows a title on a disabled button is the browser’s, not tested. That is the only unavailable state in the code. The '
        'service refuses the same way: while a turn runs, or while another rewind holds the thread, POST /api/threads/{id}/rewind answers 409 thread_busy '
        '(checkpoints.rs rewind_idle_thread and hold_for_rewind; conversation/runs/tests.rs no_run_starts_while_its_thread_is_rewound). A reason line '
        '(“Wait for the turn to finish.”) would be new wording; nothing in the code says one, so none is drawn. ' + tail_of(c))
    s = with_pill(with_cap(s, new), 'Beta')
    return once(s, OLD_PENCIL, NEW_PENCIL)


edit('rewind-edit-running', running)
edit('rewind-edit-error', error)
edit('rewind-edit-menu-running', menu_running)

# ------------------------------------------------------------------------------------------------ rewind-edit-confirm still says the files restore comes first
STALE = ('the files go back first, from the run’s start checkpoint, and it is refused while another live thread shares the folder (rewind-edit-error).')
FRESH = ('the files go back after the engine step and before the store is written, from the run’s start checkpoint, and it is refused while another live thread '
         'shares the folder (rewind-edit-error).')
# only edit it if the stale words are there; assert below that nothing else changes
if STALE in cap(sec(out, 'rewind-edit-confirm').group(0)):
    edit('rewind-edit-confirm', lambda s: with_cap(s, once(cap(s), STALE, FRESH)))

# ------------------------------------------------------------------------------------------------ apply
for sid, (a, b) in changed.items():
    out = out.replace(a, b)
    assert out.count(b) == 1, sid

TOC_BETA = ['rewind-edit-running', 'rewind-edit-error']
for sid in TOC_BETA:
    pat = re.compile(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(sid))
    assert len(pat.findall(out)) == 1, sid
    out = pat.sub(r'\1\2', out)
assert '<a href="#rewind-edit-menu-running">' in out and not re.search(r'<a href="#rewind-edit-menu-running">[^<]*Planned', out)


# ------------------------------------------------------------------------------------------------ checks
def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert len(ids(out)) == N0 and ids(out) == ids(src) and len(set(ids(out))) == N0
assert out.count('<a href="#') == src.count('<a href="#')
assert re.search(r'Sample data, not a real workspace\. %d screens' % N0, out)
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid

src_toc = src
for sid in TOC_BETA:
    src_toc = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(sid), r'\1\2', src_toc)


def strip_sections(t):
    return re.sub(r'<section id="[^"]*">.*?</section>', '<S/>', t, flags=re.S)


assert strip_sections(out) == strip_sections(src_toc), 'bytes outside the changed sections differ'
assert len(re.findall(r'class="sbb-label">Planned', out)) == len(re.findall(r'class="sbb-label">Planned', src)) - 2
assert len(re.findall(r'class="sbb-label">Beta', out)) == len(re.findall(r'class="sbb-label">Beta', src)) + 2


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


for sid, (a, b) in changed.items():
    bs = sec(out, sid).group(0)
    bal = Bal()
    bal.feed(bs)
    assert bal.bad + len(bal.stack) == 0, sid
    assert bs.count('<div') == bs.count('</div>'), sid
    ma, mb = HEAD_RE.match(a), HEAD_RE.match(bs)
    assert ma.group(2) == mb.group(2), sid          # same heading
    assert ma.group(6) != mb.group(6), sid          # caption changed
    if sid == 'rewind-edit-confirm':
        assert ma.group(4) == mb.group(4) == 'Beta' and stage(a) == stage(bs)
        continue
    assert mb.group(4) == 'Beta', sid
    assert ma.group(4) == ('Beta' if sid == 'rewind-edit-menu-running' else 'Planned'), (sid, ma.group(4))
    if sid == 'rewind-edit-menu-running':
        assert stage(bs) == stage(a).replace(OLD_PENCIL, NEW_PENCIL) and stage(a).count(OLD_PENCIL) == 1
    else:
        assert stage(a) == stage(bs), 'stage differs: ' + sid
    assert 'f7bb43533' not in cap(bs) and '6ec23a831' not in cap(bs) and 'b5f60561c' in cap(bs), sid
    assert 'RESUME_AT_TTL' not in cap(bs) and '2 minutes' not in cap(bs), sid
assert set(changed) >= {'rewind-edit-running', 'rewind-edit-error', 'rewind-edit-menu-running'}
assert len(changed) in (3, 4), len(changed)

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed, %d TOC suffixes removed' % (OUT, len(changed), len(TOC_BETA)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed, %d TOC suffixes removed' % (len(changed), len(TOC_BETA)))
