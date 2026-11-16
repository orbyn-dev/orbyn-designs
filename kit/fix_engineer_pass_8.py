#!/usr/bin/env python3
"""Engineer pass 8 (2026-11-16): the damage found by eye in the 40-frame sample (seed 20261116; 24 Engineer, 16 Crew).
Compared with the real app (orbyn-dev/orbyn-engineering origin/main, read only): crates/orbyn-core/src/agents/driver/codex/protocol.rs and docs/crew/beta-rows.md
(I10 "App access approvals: MCP elicitation handling" is open: no card for an MCP app's request exists in web/src), web/src/features/panels/strip/tabs.ts
(the panel's tabs: Changes, Browser, Activity, Side chat, Tools; no Gate), web/src/features/thread/ApprovalCard.tsx ("Waiting for approval").

Defects (by eye, Light + Dark + Dim) and the fix:
  A  device-tools-push-android (sample), device-input-android (same defect, found by the class search): the panel is a Pixel 8 on Android 15 but the thread says
     "iPhone simulator" and "Opened iPhone 16 · iOS 18.2". The thread now names the Android emulator and "Pixel 8 · Android 15".
  B  mcpaccess-url (sample) and its 9 siblings: no code counterpart (I10 open) and no Planned marker; the right-hand label read "Supervised · waiting 8s", the
     wording the approval card no longer has. Planned pill on the heading, one sentence, and the label is the approval card's "Waiting for approval" (8 frames carry it).
  C  x-panel-tabs-more (sample): draws the Gate tab open (not a tab of the app) with no marker. After the beta label and one sentence, as x-gate-passed.
Not changed (found outside the sample, same class as the sampled leftover wording): tc-denied, tc-side-needs-you, tc-phone-needs-you (the old approval card: Allow once,
"Supervised · waiting 1m", "Planned" where the card exists) and thread-details-ledger ("Run 3"). They need the card redrawn, not a text edit.

Idempotent: python3 kit/fix_engineer_pass_8.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}
IDS = re.findall(r'<section id="([^"]+)"', src)


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def run(item, ids, fn):
    global src
    CHANGED.setdefault(item, set())
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        new = fn(sec)
        if new != sec:
            src = src[:a] + new + src[b:]
            CHANGED[item].add(sid)


def add_to_desc(sec, note):
    if note in sec:
        return sec
    i = sec.index('</p>')
    return sec[:i] + note + sec[i:]


# A  Android panel, Android thread
def android(sec):
    sec = sec.replace('Open the sign-in screen on the iPhone simulator and check', 'Open the sign-in screen on the Android emulator and check')
    sec = sec.replace('Opened <span class="t2">iPhone 16 · iOS 18.2</span>', 'Opened <span class="t2">Pixel 8 · Android 15</span>')
    return sec


run('A android thread', ['device-tools-push-android', 'device-input-android'], android)

# B  MCP app access: Planned, and the approval card's waiting label
PL_H2 = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
MCP_NOTE = ' Planned: the app has no card for an MCP app’s request yet (I10, App access approvals, is open); an approval of a command or a file change uses the approval card.'


def mcp(sec):
    sec = re.sub(r'<span class="pa-n">Supervised · waiting [^<]*</span>', '<span class="pa-n">Waiting for approval</span>', sec)
    if PL_H2 not in sec:
        m = re.match(r'(<section id="[^"]+"><h2>[^<]*)(</h2>)', sec)
        if not m:
            sys.exit('mcpaccess heading not plain')
        sec = sec[:m.end(1)] + PL_H2 + sec[m.end(1):]
    return add_to_desc(sec, MCP_NOTE)


run('B mcpaccess', [i for i in IDS if i.startswith('mcpaccess-')], mcp)

# C  Gate tab open in the overflow frame
GATE_NOTE = ' The open Gate tab is After the beta: the app’s panel has Changes, Browser, Activity, Side chat and Tools.'


def gate(sec):
    lab = '<span class="sbb-label">After the beta</span>'
    if lab not in sec:
        m = re.match(r'(<section id="[^"]+"><h2>[^<]*)(</h2>)', sec)
        if not m:
            sys.exit('x-panel-tabs-more heading not plain')
        sec = sec[:m.end(1)] + lab + sec[m.end(1):]
    return add_to_desc(sec, GATE_NOTE)


run('C gate tab', ['x-panel-tabs-more'], gate)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values()))
for k, v in sorted(CHANGED.items()):
    print('%-20s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
if os.environ.get('P8_IDS'):
    json.dump(changed_all, open(os.environ['P8_IDS'], 'w'), indent=1)
