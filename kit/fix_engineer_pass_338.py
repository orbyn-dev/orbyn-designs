#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 338: engine host stop/restart routes and crash rows are built (Eng 3): enginehost-maint-processes(-stop) and -problems are Beta; stale "not routes yet" captions fixed; status-only frames superseded. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 338 (app origin/main 473f021d5).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 338: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)




PL = '<span class="sbb-label">Planned</span>'
BE = '<span class="sbb-label">Beta</span>'
PILL_CAP = '<div class="pa-cap" style="padding-top:10px"><span class="st planned">Planned</span> Engine hosts are not listed here today. The last two rows are built.</div>'
E2E = ('web/e2e/real/engine-host.spec.ts ‘stops and restarts a running engine host against the live service’ runs the same actions against the live service; the service routes are '
       'POST /api/engine-host/{family}/stop and /restart (crates/orbynd/src/routes/engines.rs, routes/engine_host_tests.rs)')
STALE = 'The service answers GET /api/engine-host; stop, restart and retry-host are not routes yet.'
FRESH = 'The service answers GET /api/engine-host and has the stop and restart routes (POST /api/engine-host/{family}/stop and /restart; Try again is the restart).'
STALE_FRAMES = ['enginehost-unknown-list','enginehost-unknown-detail','enginehost-unknown-narrow','enginehost-crash-stderr','enginehost-crash-stderr-long','enginehost-crash-stderr-narrow',
                'enginehost-exit-lines','enginehost-error-phrases','enginehost-actions','enginehost-actions-processes','enginehost-actions-restart-ask','enginehost-restart-count',
                'enginehost-restart-count-narrow','enginehost-maint-processes-readonly','enginehost-maint-processes-readonly-narrow']

P_OLD = ('Planned. Each engine host that is running, restarting or stuck is a row under Processes')
P_NEW = ('Beta (jsdom-tested; app origin/main 473f021d5, HostProcesses.test.tsx: ‘lists a host that is running, restarting or stuck, and not one that is idle, never started or refused’, ‘offers Restart and Stop on a running host, only Stop while restarting, only Restart when it can’t start’, '
         '‘Restart is one write per click’ and ‘restarting a running host with threads asks first; one with none restarts at once’; ' + E2E + '). Each engine host that is running, restarting or stuck is a row under Processes')
S_OLD = 'Planned. Stop on a host asks first'
S_NEW = ('Beta (jsdom-tested; HostProcesses.test.tsx: ‘Stop asks first, says what it costs with Cancel focused, then writes once’ and ‘cuts a failure message the service chose before the Stop question shows it’; ' + E2E + '). '
         'A host with a background task open answers 409 and the app asks once more, “Stop the … engine host anyway?”, which this frame does not draw. Stop on a host asks first')
PB_OLD = ('Planned. Recent problems gets a row for each host crash. The row is the short message and the time; Show opens the cause chain and, only here, the stack: it is stored in diagnostics and never shown in a thread or on the Providers page. '
          'Copy report includes the open row. Nothing about prompts or tokens is in it: the host redacts before it sends. Engine hosts also appear under Processes (enginehost-maint-processes). The exit code or signal is in these details only.')
PB_NEW = ('Beta (jsdom-tested; app origin/main 473f021d5, HostCrashes.test.tsx: ‘adds a row for each host crash, and Show opens how it ended and its last words, with no stack’, ‘copies the report with the open crash, last words included, and without it when closed’ and '
          '‘shows how it ended alone for a crash that left no words, a signal as Stopped by signal N, and no Show details for one with neither’). Recent problems gets a row for each host crash: the short message and the time, and a Show details button that opens '
          'one line of how the host ended and how it failed (“Exited with code 3 · The host closed its output”) and “Last words from the host”, what the host wrote to its error output, already redacted and cut to 1024 characters, kept as written. '
          'There is no cause chain and no stack: the crash the service sends has no stack field, so a stack would need a host protocol and contract change. Not for the beta: no cause chain and no stack. A crash that left no words shows only the first line; one with neither has no button. '
          'Copy report includes the open row. Engine hosts also appear under Processes (enginehost-maint-processes). Sample: names, times and counts are examples.')
DETAIL_NEW = ('<div style="margin-top:6px;border-left:1px solid var(--line2);padding-left:12px"><div class="t3" style="font-size:12px;padding-bottom:2px">Exited with code 3 · The host closed its output</div>'
              '<div class="t3" style="font-size:12px;padding:6px 0 0">Last words from the host</div><div class="mono t3" style="padding:6px 0 2px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px;line-height:1.5">Error: write EPIPE\n    at HostProcess.onExit (host.mjs:212)</div></div>')
THIRD_ROW = '<div class="tr" style="grid-template-columns:90px minmax(0,1fr) 70px"><span>Yesterday 22:03</span><span>Git fetch for orbyn-planner failed: network unreachable.</span><span></span></div>'
PB_CAP = '<div class="pa-cap" style="padding-top:10px"><span class="st planned">Planned</span> Host crashes are not recorded here today, and a problem row has no Show for its own details yet.</div>'

ACT_OLD = 'A button is drawn only when the service can do the thing: today it cannot (no stop, restart or retry-host route), so no button shows anywhere and the Beta page reads state only.'
ACT_NEW = 'A button is drawn only when the service can do the thing: it can since the stop and restart routes (app origin/main 473f021d5), so the Processes rows and the Providers actions show their buttons; a read-only host client shows none.'
ACT_LATER_OLD = 'The frames after it draw the rows as they will read once the routes exist.'
ACT_LATER_NEW = 'The frames after it draw the rows with the routes.'
ACT_STAGE_OLD = 'While the service has no stop, restart or retry route (today): the screens say what runs and offer nothing. Not disabled: absent.'
ACT_STAGE_NEW = 'While the host client is read-only (hostWritable is false): the screens say what runs and offer nothing. Not disabled: absent.'
AP_OLD = 'These buttons are built and are not shown until the service has the routes (the beta shows enginehost-maint-processes-readonly).'
AP_NEW = 'These buttons are built and shown now that the service has the routes (the status-only rows of enginehost-maint-processes-readonly are superseded by this frame and enginehost-maint-processes).'
RO_OLD = 'Beta. Until the service has stop and restart routes, an engine host'
RO_NEW = 'Superseded: the service has the stop and restart routes now, so a running host has Restart and Stop (enginehost-maint-processes). This status-only drawing no longer matches the build and carries no label. It showed that, until the service had the routes, an engine host'
RO_NARROW_OLD = 'Beta. The same rows in a 560 px window'
RO_NARROW_NEW = 'Superseded (see enginehost-maint-processes-readonly): the routes exist now, so the rows carry Restart and Stop and this status-only drawing no longer matches the build; it carries no label. It showed the same rows in a 560 px window'

def edit(sec, fid):
    sec = sec.replace(STALE, FRESH) if STALE in sec else sec
    if fid in ('enginehost-maint-processes', 'enginehost-maint-processes-stop'):
        sec = rep(sec, ' (Planned)</h2>', BE + '</h2>', fid)
        sec = rep(sec, P_OLD if fid.endswith('processes') else S_OLD, P_NEW if fid.endswith('processes') else S_NEW, fid)
        sec = rep(sec, PILL_CAP, '', fid)
    elif fid == 'enginehost-maint-problems':
        sec = rep(sec, ' (Planned)</h2>', BE + '</h2>', fid)
        sec = rep(sec, PB_OLD, PB_NEW, fid)
        sec = rep(sec, '<small>3 in the last 24 hours</small>', '<small>2 in the last 24 hours</small>', fid)
        a = sec.index('<div style="margin-top:6px;border-left:1px solid var(--line2);padding-left:12px">')
        e = sec.index('</div></div></span>', a) + len('</div></div>')
        sec = sec[:a] + DETAIL_NEW + sec[e:]
        sec = rep(sec, '<span><span class="ghost sm" role="button">Hide</span></span>', '<span><span class="ghost sm" role="button">Hide details</span></span>', fid)
        sec = rep(sec, THIRD_ROW, '', fid)
        sec = rep(sec, PB_CAP, '', fid)
    elif fid == 'enginehost-actions':
        sec = rep(sec, ACT_OLD, ACT_NEW, fid); sec = rep(sec, ACT_LATER_OLD, ACT_LATER_NEW, fid); sec = rep(sec, ACT_STAGE_OLD, ACT_STAGE_NEW, fid)
    elif fid == 'enginehost-actions-processes':
        sec = rep(sec, AP_OLD, AP_NEW, fid)
    elif fid in ('enginehost-maint-processes-readonly', 'enginehost-maint-processes-readonly-narrow'):
        sec = rep(sec, BE, '', fid)
        if fid.endswith('narrow'): sec = rep(sec, RO_NARROW_OLD, RO_NARROW_NEW, fid)
        else: sec = rep(sec, RO_OLD, RO_NEW, fid)
    return sec
IDS = ['enginehost-maint-processes', 'enginehost-maint-processes-stop', 'enginehost-maint-problems'] + STALE_FRAMES

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 338: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
