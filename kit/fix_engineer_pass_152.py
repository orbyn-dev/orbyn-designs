#!/usr/bin/env python3
"""Engineer page, pass 152: the Code Mode runs list reads error_kind (app #1336 plus the web read, origin/main 3fcb0a831).

The service puts error_kind (syntax|runtime|limit|denied|lost|cancelled; null when the run did not fail) on every CodeRunSummary, and the web
reads it: web/src/features/codemode/RunsList.tsx wordOf() gives a cancelled run the word Cancelled (tone done, drawn like Completed), a lost run
Lost (tone wait, amber), and every other error, with or without a kind, stays Error (RunsList.test.tsx "draws an errored run of kind %s as %s").
So no Planned frame is needed: codemode-runs-list is redrawn with two rows added (Cancelled, Lost) and its caption corrected; the caption of
codemode-cancel-run-cancelled loses its "the list reads Error" sentence. Idempotent: does nothing once run_9a05d1 is in the list.
`--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src
if 'run_9a05d1' in out:
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new)


HEAD_RE = re.compile(r'(<section id="[^"]*"><h2>)(.*?)(<span class="sbb-label">)([^<]*)(</span></h2><p>)(.*?)(</p>)', re.S)


def cap(s):
    return HEAD_RE.match(s).group(6)


def with_cap(s, new):
    m = HEAD_RE.match(s)
    return s[:m.start(6)] + new + s[m.end(6):]


N0 = len(re.findall(r'<section id=', src))
APP = 'app origin/main d84ebfa74'
changed = {}

# ---------------------------------------------------------------------------------------------------- codemode-runs-list
RL = 'codemode-runs-list'
old = sec(out, RL).group(0)
new = old

ROW = ('<div class="cm-rr" role="button" tabindex="0" aria-label="Run %(id)s, %(w)s"><div class="l1"><span class="cm-id">%(id)s</span>'
       '<span class="cm-st %(c)s"><svg class="ic sm" aria-hidden="true"><use href="#%(i)s"/></svg>%(w)s</span></div>'
       '<div class="l2">%(t)s</div><div class="l3">%(h)s</div></div>')
CANCELLED = ROW % dict(id='run_9a05d1', w='Cancelled', c='', i='i-stop', t='12:34:10 to 12:34:52 · 5 calls',
                       h='const all = await tools.orbyn_thread_list({}); const out = []; for (const t of all) { const r = await tools.orbyn_thread_read({ thread_id: t.id }); out.push(r.status); } return out;')
LOST = ROW % dict(id='run_5f2c80', w='Lost', c='pa', i='i-clock', t='12:26:03 to 12:27:15 · 2 calls',
                  h='const a = await tools.orbyn_thread_list({}); const b = await tools.orbyn_thread_read({ thread_id: a[0].id }); return b.messages.length;')
ERR_START = '<div class="cm-rr" role="button" tabindex="0" aria-label="Run run_b218f4, Error">'
DONE2_START = '<div class="cm-rr" role="button" tabindex="0" aria-label="Run run_0e63c7, Completed">'
new = once(new, ERR_START, CANCELLED + ERR_START)
new = once(new, DONE2_START, LOST + DONE2_START)
new = once(new, '<div class="app uni has-side" style="height:700px">', '<div class="app uni has-side" style="height:860px">')

c = cap(new)
c = once(c, 'Status is running, paused, completed or error; the error kind belongs to the run, not the list. The list has no Stop: the service can cancel a live run (POST /api/code-runs/{id}/cancel, the person only) and a cancelled run ends as error: cancelled, but the web has no Cancel run button yet.',
         'Status is running, paused, completed or error, and every row also carries error_kind (CodeRunSummary: syntax, runtime, limit, denied, lost or cancelled; null when the run did not fail; app #1336), which the list reads to choose the word: a run the person cancelled says Cancelled, drawn like Completed and never as a failure (run_9a05d1); a run a restart interrupted says Lost, in amber (run_5f2c80); every other error, whatever its kind, and an error with no kind says Error (run_b218f4). The exact kind is in the run block when a row is opened (Error · runtime, Error · cancelled). The list itself has no Stop and no row action: the Cancel run button is on the run block of a live run, in the thread and when a row is opened, and only where the page can send the person key (RunBlock.tsx canCancel, built in the app; the codemode-cancel-run frames still carry Planned and are due a pill pass).')
c = once(c, 'a real run is listed and read in the contract shape (::a_real_run_is_listed_and_read_with_the_contract_shape).',
         'a real run is listed and read in the contract shape (::a_real_run_is_listed_and_read_with_the_contract_shape), and a cancelled run’s row carries error_kind cancelled (crates/orbynd/tests/code_mode.rs). The words are RunsList.tsx wordOf(), pinned by RunsList.test.tsx (“draws an errored run of kind %s as %s”: cancelled gives Cancelled, lost gives Lost, the other four and a missing kind give Error). The picture adds a status icon to each word that the app does not draw.')
new = with_cap(new, c)
changed[RL] = (old, new)

# ---------------------------------------------------------------------------------------------------- codemode-cancel-run-cancelled (caption only)
CC = 'codemode-cancel-run-cancelled'
old = sec(out, CC).group(0)
c = cap(old)
c = once(c, 'In the list of runs the same run reads Error: CodeRunSummary carries no error kind, so the list cannot say Cancelled (RunsList.tsx).',
         'In the list of runs the same run reads Cancelled: CodeRunSummary carries error_kind (app #1336) and RunsList.tsx wordOf() draws a cancelled run as Cancelled, like Completed and not as a failure (see codemode-runs-list).')
c = once(c, 'Beta: the end state is built; Planned: the Cancel run button that leads here (codemode-cancel-run).',
         'Beta: the end state is built, and in the app so is the Cancel run button that leads here (RunBlock.tsx canCancel and api.ts cancelCodeRun, checked at %s; the codemode-cancel-run frames still carry Planned and are due a pill pass).' % APP)
c = once(c, 'web/src/features/codemode (RunBlock.tsx, CallList.tsx, api.ts; no cancel call exists there).',
         'web/src/features/codemode (RunBlock.tsx, CallList.tsx, RunsList.tsx, api.ts).')
changed[CC] = (old, with_cap(old, c))

for sid, (a, b) in changed.items():
    out = out.replace(a, b)
    assert out.count(b) == 1

# ---------------------------------------------------------------------------------------------------- checks
def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert len(ids(out)) == N0 and ids(out) == ids(src) and len(set(ids(out))) == N0
assert out.count('<a href="#') == src.count('<a href="#')
assert re.search(r'Sample data, not a real workspace\. %d screens' % N0, out)
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid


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


for sid in changed:
    b = Bal()
    b.feed(sec(out, sid).group(0))
    assert b.bad + len(b.stack) == 0, sid
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    pa, pb = HEAD_RE.match(changed[sid][0]), HEAD_RE.match(sec(out, sid).group(0))
    assert pa.group(2) == pb.group(2) and pa.group(4) == pb.group(4) and pa.group(6) != pb.group(6), sid
# cancelled frame: stage identical
a, b = changed[CC]
assert a[HEAD_RE.match(a).end():] == b[HEAD_RE.match(b).end():]
# runs list: only the two rows and the stage height differ in the stage
a, b = changed[RL]
sa, sb = a[HEAD_RE.match(a).end():], b[HEAD_RE.match(b).end():]
assert sb.replace(CANCELLED, '').replace(LOST, '').replace('height:860px', 'height:700px') == sa
assert sb.count('class="cm-rr"') == 6 and sa.count('class="cm-rr"') == 4
assert 'Beta' in cap(b)[:200] or 'One row per run' in cap(b)
assert re.sub(r'<section id="(%s)">.*?</section>' % '|'.join(changed), '<S/>', out, flags=re.S) == re.sub(r'<section id="(%s)">.*?</section>' % '|'.join(changed), '<S/>', src, flags=re.S), 'bytes outside changed sections differ'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed' % (OUT, len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed' % len(changed))
