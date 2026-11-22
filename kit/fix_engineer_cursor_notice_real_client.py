#!/usr/bin/env python3
"""Cursor notice frames tell what the real web client does (app origin/main c1d3d9431, read only with `git show`).

Since app 5f259dc23 the web notice client is real (cursorthread/api.ts): GET /api/projects/{project}/engines/{engine}/notice (404 reads as no notice),
POST .../notice/acknowledge and POST /api/threads/{id}/send-without-approvals, the last two with the person key. Ten frames still described the old stub
(“This service does not offer that yet.”, “the notice is never read”). What the code does instead:

- Continue (useEngineGate.tsx `acknowledge`): one write; on success the card closes and the message is sent; on failure the composer shows
  "Couldn't save that. <reason> Your message is kept." (setError, a `<p class="field-error composer-error" role="alert">`), the card stays, Send stays dimmed,
  Continue is pressable again (no Retry button). A service that cannot be reached gives the reason "Can't reach the Orbyn service." (api/client.ts NETWORK_ERROR).
- Run this thread without approvals (Composer.tsx `send(.., true, true)`): failure shows "Couldn't start the run. <message> Your message is kept." and the refusal card stays;
  a 409 engine_notice_required draws the notice card first.
- Placement: Composer.tsx draws the error line at the top of .composer-inner, above the gate cards. host-cursor-continue-failed(-narrow) drew it below the notice card: moved above.
- The three web sentences have straight apostrophes in the code (as pass 90 did for the service's): "Couldn't save that.", "Couldn't start the run.", "Can't reach the Orbyn service."

Changed: host-cursor-continue-failed(-narrow) (picture: the real network failure, line above the card; caption), host-cursor-built-hidden(-narrow) (picture: the
"stub client" card; caption untouched), the six cursor-thread-first-run / -mode-refused / -mode-refused-auto-edits frames (caption only),
host-cursor-override-running(-narrow) (caption only, one sentence). Every frame stays Planned (Cursor runs only behind ORBYN_ENGINE_HOST_CURSOR=1). Nothing about licences or SDK approvals.

Run: python3 kit/fix_engineer_cursor_notice_real_client.py [--out PATH]. Idempotent (second run prints "already applied"), all-or-none, counts asserted,
bytes outside the changed parts identical, ids / TOC / screen count unchanged, stage HTML of caption-only frames identical.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PATH
src = open(PATH, encoding='utf-8').read()

NET = "Can't reach the Orbyn service."
SAVE_LINE = "Couldn't save that. " + NET + " Your message is kept."
RUN_LINE = "Couldn't start the run. " + NET + " Your message is kept."

# ---- host-cursor-continue-failed (picture + caption) ----------------------------------------------------------------------------------------
FAILED = ['host-cursor-continue-failed', 'host-cursor-continue-failed-narrow']
CARD_RE = re.compile(r'(<div role="group" aria-label="Before the first Cursor run".*?Choose another engine</span></span></div></div>)'
                     r'(<p class="field-error composer-error" role="alert" style="margin:0 28px )8(px;max-width:660px;color:var\(--red\)">)'
                     r'Couldn’t save that\. This service does not offer that yet\. Your message is kept\.</p>')
NEW_STAGE_TAIL = '6'

CAP_FAILED_OLD = ('Planned: built behind a flag, and not reachable in the web build today. Continue on the first-run notice writes the acknowledgement (POST notice/acknowledge, the person’s write, one audit row). '
                  'The service has the route (app #1022), but the web’s client for it is a stub (cursorthread/api.ts): it sends nothing and answers “This service does not offer that yet.”, and the composer shows “Couldn’t save that. &lt;reason&gt; Your message is kept.” (useEngineGate.tsx). '
                  'The notice stays, Send stays dimmed and the message stays in the box; pressing Continue again tries again. Run this thread without approvals fails the same way, with “Couldn’t start the run. This service does not offer that yet. Your message is kept.”. '
                  'The frame is what the current code does, not the intended design (cursor-thread-first-run). Question for Eng 2 and Eng 3: swap the stub for the real calls. ')
CAP_FAILED_NEW = ('Planned: built behind a flag, and not reachable in the web build today. Continue on the first-run notice writes the acknowledgement (POST notice/acknowledge, the person’s write with the person key, one audit row). '
                  'The web sends it for real (cursorthread/api.ts, since app 5f259dc23), so this is a genuine failure: the Orbyn service cannot be reached. The composer shows one line above the notice, “' + SAVE_LINE + '” '
                  '(useEngineGate.tsx; when the service does answer with an error, its own sentence, tidied to one line, takes the place of the second one). '
                  'The notice stays, Send stays dimmed and the message stays in the box. There is no Retry button: Continue is pressable again and pressing it tries again (while a write runs it shows a spinner and a second click does nothing). '
                  'Run this thread without approvals fails the same way, with “' + RUN_LINE + '” above its refusal card (Composer.tsx), and the card stays. '
                  'When the write works the card closes and the message is sent at once (cursor-thread-first-run). ')
TAIL_FAILED_OLD = {'host-cursor-continue-failed': 'Code read (app origin/main 3e0ffb950): web/src/features/cursorthread/api.ts, web/src/features/thread/composer/useEngineGate.tsx.</p>',
                   'host-cursor-continue-failed-narrow': 'In a 640 px window the card and the line keep the same layout. Code read (app origin/main 3e0ffb950): cursorthread/api.ts, useEngineGate.tsx.</p>'}
TAIL_FAILED_NEW = {'host-cursor-continue-failed': 'Code read (app origin/main c1d3d9431): web/src/features/cursorthread/{api.ts,NoticeCard.tsx}, web/src/features/thread/composer/{Composer.tsx,useEngineGate.tsx}, web/src/api/client.ts.</p>',
                   'host-cursor-continue-failed-narrow': 'In a 640 px window the card and the line keep the same layout. Code read (app origin/main c1d3d9431): cursorthread/{api.ts,NoticeCard.tsx}, Composer.tsx, useEngineGate.tsx, api/client.ts.</p>'}

# ---- host-cursor-built-hidden (picture) -----------------------------------------------------------------------------------------------------
HIDDEN = ['host-cursor-built-hidden', 'host-cursor-built-hidden-narrow']
STUB_OLD = ('<b style="font-weight:500;color:var(--t1)">Built in the web, with a stub client</b><div class="acs-cl">'
            '<div><b>Drawn from the service’s answers</b>')
STUB_NEW = ('<b style="font-weight:500;color:var(--t1)">Built in the web, with the real notice client</b><div class="acs-cl">'
            '<div><b>Drawn from the service’s answers</b>')
ROW_OLD = ('<div><b>Continue and Run this thread without approvals <span class="st planned" style="vertical-align:middle;margin-left:6px">Stub</span></b>'
           '<small>cursorThreadApi makes no request and answers “This service does not offer that yet.”, so both fail with their message kept (host-cursor-continue-failed). The notice is never read, so the Details Engine row shows the model.</small></div>'
           '<div><b>The run it is meant to start <span class="st planned" style="vertical-align:middle;margin-left:6px">Planned</span></b>')
ROW_NEW = ('<div><b>Continue and Run this thread without approvals</b>'
           '<small>cursorThreadApi sends POST notice/acknowledge and POST send-without-approvals with the person key. When the write works the card closes and the message is sent; when the service cannot be reached it fails with “' + SAVE_LINE + '” or “' + RUN_LINE + '” (host-cursor-continue-failed).</small></div>'
           '<div><b>The notice is read</b>'
           '<small>GET notice; a 404 reads as no notice. Once the project has acknowledged it, the Details Engine row shows the notice text instead of the model (cursor-thread-acknowledged-details).</small></div>'
           '<div><b>The run it starts <span class="st planned" style="vertical-align:middle;margin-left:6px">Planned</span></b>')

# the card grew by 105 px (wide) / 122 px (narrow): the frame is taller by the same, so the last card keeps its margin and nothing is clipped
HEIGHT = {'host-cursor-built-hidden': ('width:1120px;height:1090px', 'width:1120px;height:1195px'),
          'host-cursor-built-hidden-narrow': ('width:560px;height:1220px', 'width:560px;height:1342px')}

# ---- caption-only frames --------------------------------------------------------------------------------------------------------------------
FIRST_RUN = ['cursor-thread-first-run', 'cursor-thread-first-run-narrow']
REFUSED = ['cursor-thread-mode-refused', 'cursor-thread-mode-refused-narrow', 'cursor-thread-mode-refused-auto-edits', 'cursor-thread-mode-refused-auto-edits-narrow']
OVERRIDE = ['host-cursor-override-running', 'host-cursor-override-running-narrow']
FIRST_OLD = ('In the web build today Continue is a stub: the notice client (cursorthread/api.ts) makes no request and answers “This service does not offer that yet.”, so it fails; see host-cursor-continue-failed.')
FIRST_NEW = ('Continue sends the acknowledgement for real (POST notice/acknowledge with the person key, cursorthread/api.ts): when it works the card closes and the message is sent at once; '
             'when the service cannot be reached it fails with “' + SAVE_LINE + '”, the card stays and pressing Continue again tries again; see host-cursor-continue-failed.')
REFUSED_OLD = ('Run this thread without approvals is the same stub in the web build today: it fails with “Couldn’t start the run. This service does not offer that yet. Your message is kept.”; '
               'see host-cursor-override-running for the run it is meant to start.')
REFUSED_NEW = ('Run this thread without approvals sends the message through POST send-without-approvals (the person key, the prompt and its attachments, no mode; cursorthread/api.ts): when it works one turn starts (host-cursor-override-running); '
               'when the service cannot be reached the card stays and the composer shows “' + RUN_LINE + '”; and if the project has not answered the notice, the service answers 409 engine_notice_required and the notice card is drawn first (cursor-thread-first-run).')
OVR_OLD = 'The web’s client for this route is a stub today, so the person sees host-cursor-continue-failed’s kind of error instead.'
OVR_NEW = ('The web sends this route for real (cursorthread/api.ts); when the service cannot be reached the person sees an error line of host-cursor-continue-failed’s kind instead, “' + RUN_LINE + '”.')
OVR_START_OLD = 'is meant to start (cursor-thread-mode-refused)'
OVR_START_NEW = 'starts (cursor-thread-mode-refused)'

CAPTION_ONLY = FIRST_RUN + REFUSED + OVERRIDE
ALL = FAILED + HIDDEN + CAPTION_ONLY  # 14


def span_of(text, sid):
    a = text.index('<section id="%s">' % sid)
    return a, text.index('</section>', a) + len('</section>')


def stage_of(text, sid):
    a, b = span_of(text, sid)
    h = text[a:b]
    return h[h.index('<div class="stage'):]


if 'does not offer that yet' not in src and 'stub client' not in src:
    print('already applied: nothing to do')
    sys.exit(0)


def sub_in(text, sid, old, new, count=1):
    a, b = span_of(text, sid)
    h = text[a:b]
    assert h.count(old) == count, (sid, old[:50], h.count(old))
    return text[:a] + h.replace(old, new) + text[b:]


out = src
for sid in FAILED:
    a, b = span_of(out, sid)
    h = out[a:b]
    assert len(CARD_RE.findall(h)) == 1, sid
    h = CARD_RE.sub(lambda m: m.group(2) + NEW_STAGE_TAIL + m.group(3) + SAVE_LINE + '</p>' + m.group(1), h)
    out = out[:a] + h + out[b:]
    out = sub_in(out, sid, CAP_FAILED_OLD, CAP_FAILED_NEW)
    out = sub_in(out, sid, TAIL_FAILED_OLD[sid], TAIL_FAILED_NEW[sid])
for sid in HIDDEN:
    out = sub_in(out, sid, STUB_OLD, STUB_NEW)
    out = sub_in(out, sid, ROW_OLD, ROW_NEW)
    out = sub_in(out, sid, 'class="app uni has-side%s" style="%s"' % (' collapsed' if sid.endswith('narrow') else '', HEIGHT[sid][0]), 'class="app uni has-side%s" style="%s"' % (' collapsed' if sid.endswith('narrow') else '', HEIGHT[sid][1]))
for sid in FIRST_RUN:
    out = sub_in(out, sid, FIRST_OLD, FIRST_NEW)
for sid in REFUSED:
    out = sub_in(out, sid, REFUSED_OLD, REFUSED_NEW)
for sid in OVERRIDE:
    out = sub_in(out, sid, OVR_OLD, OVR_NEW)
    out = sub_in(out, sid, OVR_START_OLD, OVR_START_NEW)

for needle in ['does not offer that yet', 'a stub', 'stub client', 'is a stub', 'is never read', 'reads none today']:
    for sid in ALL:
        assert needle not in out[span_of(out, sid)[0]:span_of(out, sid)[1]], (sid, needle)


def undo(t):
    """The new text reduced to the old text; compared with the source it proves nothing else moved."""
    for sid in FAILED:
        a, b = span_of(t, sid)
        h = t[a:b]
        m = re.search(r'(<p class="field-error composer-error" role="alert" style="margin:0 28px )6(px;max-width:660px;color:var\(--red\)">)' + re.escape(SAVE_LINE) + r'</p>'
                      r'(<div role="group" aria-label="Before the first Cursor run".*?Choose another engine</span></span></div></div>)', h)
        assert m, sid
        h = h[:m.start()] + m.group(3) + m.group(1) + '8' + m.group(2) + 'Couldn’t save that. This service does not offer that yet. Your message is kept.</p>' + h[m.end():]
        h = h.replace(CAP_FAILED_NEW, CAP_FAILED_OLD).replace(TAIL_FAILED_NEW[sid], TAIL_FAILED_OLD[sid])
        t = t[:a] + h + t[b:]
    for sid in HIDDEN:
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace(STUB_NEW, STUB_OLD).replace(ROW_NEW, ROW_OLD).replace(HEIGHT[sid][1], HEIGHT[sid][0]) + t[b:]
    for sid in FIRST_RUN:
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace(FIRST_NEW, FIRST_OLD) + t[b:]
    for sid in REFUSED:
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace(REFUSED_NEW, REFUSED_OLD) + t[b:]
    for sid in OVERRIDE:
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace(OVR_NEW, OVR_OLD).replace(OVR_START_NEW, OVR_START_OLD) + t[b:]
    return t


assert undo(out) == src, 'bytes outside the changed parts differ'
assert re.findall(r'<section id="([^"]+)"', src) == re.findall(r'<section id="([^"]+)"', out)
assert re.findall(r'<a href="#([^"]+)">', src) == re.findall(r'<a href="#([^"]+)">', out)
assert out.count('<section id=') == src.count('<section id=')
assert re.search(r'(\d+) screens, each drawn', out).group(1) == re.search(r'(\d+) screens, each drawn', src).group(1)
for sid in CAPTION_ONLY:
    assert stage_of(src, sid) == stage_of(out, sid), 'stage changed: ' + sid
changed = [sid for sid in re.findall(r'<section id="([^"]+)"', src) if src[span_of(src, sid)[0]:span_of(src, sid)[1]] != out[span_of(out, sid)[0]:span_of(out, sid)[1]]]
assert sorted(changed) == sorted(ALL), changed
for sid in FAILED + HIDDEN:
    a, b = span_of(out, sid)
    h = out[a:b]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>') and h.count('<svg') == h.count('</svg>') and h.count('<small>') == h.count('</small>'), sid
    assert 'class="sbb-label">Planned</span>' in h
open(OUT, 'w', encoding='utf-8').write(out)
print('cursor notice real client: %d pictures (%d failed + %d built-hidden), %d caption-only' % (len(FAILED + HIDDEN), len(FAILED), len(HIDDEN), len(CAPTION_ONLY)))
