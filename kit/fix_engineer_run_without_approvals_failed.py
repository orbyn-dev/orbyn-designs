#!/usr/bin/env python3
"""Frames for "Run this thread without approvals" failing on a refusal card (app origin/main c1d3d9431, read only with `git show`).

What the code does (web/src/features/thread/composer/Composer.tsx `send(.., true, true)`, useEngineGate.tsx `override`, cursorthread/api.ts):
- the click sends POST /api/threads/{id}/send-without-approvals (person key, prompt + attachment ids, no mode);
- a failure that is not a 409 engine_mode_refused / engine_notice_required (runRefusal) is the composer's own error:
  "Couldn't start the run. <message> Your message is kept." (setError, `<p class="field-error composer-error" role="alert">`),
  drawn first inside .composer-inner, above the gate cards; the refusal card stays, Send stays dimmed, the message stays in the box,
  and Run this thread without approvals is pressable again (no Retry button);
- <message> is the service's sentence (ApiFailure.message) or, when the service cannot be reached, api/client.ts NETWORK_ERROR
  "Can't reach the Orbyn service.". Straight apostrophes in the code, so straight here.
- a sentence the service really answers on this route (crates/orbyn-core conversation/runs/admission.rs `admit_asked` -> `check_goal_action`
  -> engines/mod.rs `check_enabled`): "kiro is turned off." (CoreError::Invalid, the engine id as the code has it), when the engine was
  turned off in Settings after the card was drawn.

New sections (each placed right after the matching refused frame, ids new, existing ids stable):
  unmanaged-thread-run-without-approvals-failed(-narrow)         Beta  (service cannot be reached)
  unmanaged-thread-run-without-approvals-service-error(-narrow)  Beta  (the service answers with its own sentence)
  cursor-thread-run-without-approvals-failed(-narrow)            Planned (same code path; Cursor runs only behind ORBYN_ENGINE_HOST_CURSOR=1)
The pictures are the matching refused frame's stage with one extra line above the refusal card; nothing else in the stage changes.

Run: python3 kit/fix_engineer_run_without_approvals_failed.py [--out PATH]. Idempotent (second run prints "already applied"), all-or-none,
counts asserted, bytes outside the new sections / TOC links / screen-count line identical, every old id and TOC anchor stable and in order.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PATH
src = open(PATH, encoding='utf-8').read()

NET = "Can't reach the Orbyn service."
SVC = "kiro is turned off."
LINE_OPEN = '<p class="field-error composer-error" role="alert" style="margin:0 28px 6px;max-width:660px;color:var(--red)">'


def line(reason):
    return LINE_OPEN + "Couldn't start the run. " + reason + " Your message is kept.</p>"


def shown(reason):
    return "Couldn't start the run. " + reason + " Your message is kept."


CODE_READ = ('Code read (app origin/main c1d3d9431): web/src/features/thread/composer/{Composer,useEngineGate}.tsx, features/cursorthread/{api,refusal}.ts, '
             'web/src/api/client.ts; crates/orbyn-core/src/conversation/runs/admission.rs, agents/engines/mod.rs.')

COMMON = ('The card is the refusal frame’s (%s) and stays: the service refused the one-turn override, so nothing started, the saved mode is untouched, '
          'the message stays in the box, Send stays dimmed and Run this thread without approvals is pressable again (there is no Retry button; pressing it tries again, and while it runs a second click does nothing). ')

NOTE_NET = ('Run this thread without approvals sends POST send-without-approvals (the person key, the prompt and its attachments, no mode; cursorthread/api.ts). '
            'Here the Orbyn service cannot be reached, so the composer (Composer.tsx) draws one line at the top of its box, above the card: “' + shown(NET) + '”. '
            '“Couldn’t start the run.” is the composer’s own, “' + NET + '” is the client’s (api/client.ts), both with straight apostrophes in the code. ')
NOTE_SVC = ('Run this thread without approvals sends POST send-without-approvals (the person key, the prompt and its attachments, no mode; cursorthread/api.ts). '
            'Here the service answers, but with an error that is not a refusal of the mode or the notice (those two, 409 engine_mode_refused and engine_notice_required, draw the cards instead). '
            'The composer (Composer.tsx) shows “Couldn’t start the run.”, then the service’s own sentence as it sent it, then “Your message is kept.”, as one line above the card. '
            'The sentence drawn is one the service really sends on this route: “' + SVC + '” (admission.rs checks that the engine is turned on before it checks the mode; the engine id is written as the code has it). '
            'A person gets it when Kiro was turned off in Settings after the card was drawn. Other service sentences take the same place. ')
TAIL_NARROW = 'In a 640 px window the card and the line keep the same layout. '

# source frame, new id, title, caption pieces
UNM_BASE = 'unmanaged-thread-mode-refused'
CUR_BASE = 'cursor-thread-mode-refused'
UNM_BETA = ('Beta. Built in the app: the refusal card (#1205), the one-turn override and its client (cursorthread/api.ts, since app 5f259dc23) and the composer’s error line are all merged, '
            'and Kiro needs no flag. ')
CUR_PLANNED = ('Planned: built behind a flag. The service and the web are merged (app #1022, #1170, #1171, 5f259dc23) but run only with ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST set, '
               'and no setting turns that on. The code path is the same as for an unmanaged engine (unmanaged-thread-run-without-approvals-failed). ')

SPECS = []  # (base id, new id, title, caption, reason, after id)
for narrow in ('', '-narrow'):
    win = ' in a narrow window' if narrow else ''
    tail = (TAIL_NARROW if narrow else '') + CODE_READ
    base_u, base_c = UNM_BASE + narrow, CUR_BASE + narrow
    SPECS.append((base_u, 'unmanaged-thread-run-without-approvals-failed' + narrow,
                  'Unmanaged thread: Run this thread without approvals fails, the service cannot be reached%s (Beta)' % win,
                  UNM_BETA + (COMMON % base_u) + NOTE_NET + 'When the override works one turn starts instead (host-cursor-override-running draws that run for Cursor). ' + tail,
                  NET, base_u))
    SPECS.append((base_u, 'unmanaged-thread-run-without-approvals-service-error' + narrow,
                  'Unmanaged thread: Run this thread without approvals fails, the service answers with an error%s (Beta)' % win,
                  UNM_BETA + (COMMON % base_u) + NOTE_SVC + tail,
                  SVC, 'unmanaged-thread-run-without-approvals-failed' + narrow))
    SPECS.append((base_c, 'cursor-thread-run-without-approvals-failed' + narrow,
                  'Cursor thread: Run this thread without approvals fails, the service cannot be reached%s (Planned)' % win,
                  CUR_PLANNED + (COMMON % base_c) + NOTE_NET + 'When the override works one turn starts instead (host-cursor-override-running). ' + tail,
                  NET, base_c))
NEW_IDS = [s[1] for s in SPECS]


def span_of(text, sid):
    a = text.index('<section id="%s">' % sid)
    return a, text.index('</section>', a) + len('</section>')


if all(('<section id="%s">' % i) in src for i in NEW_IDS):
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('<section id="%s">' % i) in src for i in NEW_IDS), 'partly applied'

GROUP = re.compile(r'<div role="group" aria-label="[^"]* can’t start in [^"]*" style="display:flex;')


def make(base_id, new_id, title, caption, reason):
    a, b = span_of(src, base_id)
    h = src[a:b]
    m = re.match(r'<section id="[^"]+"><h2>([^<]*)</h2><p>(.*?)</p><div class="stage"', h, re.S)
    assert m, base_id
    assert len(GROUP.findall(h)) == 1 and 'role="alert"' not in h and 'composer-error' not in h, base_id
    stage = h[h.index('<div class="stage"'):]
    g = GROUP.search(stage)
    stage = stage[:g.start()] + line(reason) + stage[g.start():]
    return '<section id="%s"><h2>%s</h2><p>%s</p>%s' % (new_id, title, caption, stage)


out = src
placed = []
for base_id, new_id, title, caption, reason, after in SPECS:
    assert ('<h2>' + title + '</h2>') not in src
    sec = make(base_id, new_id, title, caption, reason)
    nb = span_of(out, after)[1]
    out = out[:nb] + '\n' + sec + out[nb:]
    anchor = '<a href="#%s">' % after
    assert out.count(anchor) == 1, after
    k = out.index('</a>', out.index(anchor)) + 4
    out = out[:k] + '<a href="#%s">%s</a>' % (new_id, title) + out[k:]
    placed.append(new_id)

n0 = int(re.search(r'(\d+) screens, each drawn', src).group(1))
assert n0 == src.count('<section id='), (n0, src.count('<section id='))
assert out.count('<section id=') == n0 + len(SPECS)
out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + len(SPECS)), 1)


def undo(t):
    for new_id in NEW_IDS:
        a, b = span_of(t, new_id)
        assert t[a - 1] == '\n'
        t = t[:a - 1] + t[b:]
        t = re.sub(r'<a href="#%s">[^<]*</a>' % re.escape(new_id), '', t, count=1)
    return t.replace('%d screens, each drawn' % (n0 + len(SPECS)), '%d screens, each drawn' % n0, 1)


assert undo(out) == src, 'bytes outside the new sections / links / count differ'
old_ids = re.findall(r'<section id="([^"]+)"', src)
assert [i for i in re.findall(r'<section id="([^"]+)"', out) if i not in NEW_IDS] == old_ids
assert [i for i in re.findall(r'<a href="#([^"]+)">', out) if i not in NEW_IDS] == re.findall(r'<a href="#([^"]+)">', src)
ids_out = re.findall(r'<section id="([^"]+)"', out)
toc_out = re.findall(r'<a href="#([^"]+)">', out)
for base_id, new_id, title, caption, reason, after in SPECS:
    assert ids_out.index(new_id) == ids_out.index(after) + 1, new_id
    assert toc_out.index(new_id) == toc_out.index(after) + 1, new_id
for new_id in NEW_IDS:
    a, b = span_of(out, new_id)
    h = out[a:b]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>') and h.count('<svg') == h.count('</svg>') and len(re.findall(r'<p[ >]', h)) == h.count('</p>'), new_id
    assert h.count('role="alert"') == 1 and h.count('composer-error') == 1, new_id
    assert h.index('composer-error') < h.index('role="group"') < h.index('class="ecomp"'), new_id
    assert '’' not in shown(NET) and "'" in h
    assert ('(Beta)</h2>' in h) == new_id.startswith('unmanaged')
    assert ('(Planned)</h2>' in h) == new_id.startswith('cursor')
open(OUT, 'w', encoding='utf-8').write(out)
print('run without approvals failed: %d sections added (%d Beta, %d Planned)' % (len(NEW_IDS), sum(i.startswith('unmanaged') for i in NEW_IDS), sum(i.startswith('cursor') for i in NEW_IDS)))
