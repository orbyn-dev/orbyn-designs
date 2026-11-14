#!/usr/bin/env python3
"""Seeded by-eye pass 40-2 (2026-11-15): corrections found by eye in 26 Engineer and 20 Crew frames that changed after their last pass.
Compared with the real app (orbyn-dev/orbyn-engineering origin/main 9736972f, read only): web/src/features/settings/sections/AboutSection.tsx (Triage row),
web/src/features/panels/diff/DiffPanel.tsx (the Changes footer holds Restore files to before this response and Create pull request, no Discard, no Open pull request),
docs/crew/beta-rows.md H20-H26 (Device panel: open, "no Device surface exists anywhere"), docs/parity.md H20, web/src/features/crew (no Leases view, no
thread crew-summary card; the Map draws a node's lease as one line), web/src/product/runs/stateLabels.ts (awaiting_approval = "Waiting for you"),
web/src/features/panels/terminal (the beta terminal is app-run blocks: no prompt line, tab named Agent; see block-default, #220).

One file, two entry points (both idempotent):
  python3 kit/fix_seeded_40_2.py     Engineer Designs, edits artifacts/engineer-designs.html in place (an edit already applied matches nothing the second time)
  python3 kit/crew.py                Crew Designs, which exec()s this file in its namespace (after fix_crew_corrections_6.py) and rebuilds the page from its sources

Engineer
  E1 device-shutdown, device-tabs, device-none: the Device tab has no code (H20 to H26 open), so the panel title gets a Planned pill and the description says so.
  E2 summary-crew-collapsed: the crew summary card has no code; the sibling frames summary-crew-running/-failed/-stale/-empty/-narrow carry Planned after Preview, this one did not.
  E3 question: the Changes footer drew Discard and Open pull request. The code's footer is Create pull request (and Restore files to before this response on a turn): the label
     is the code's, Discard (no counterpart) gets a Planned pill.
  E4 redact-chip: the beta terminal draws only app-run blocks (no prompt line, tab named Agent, as block-default): the prompt line is removed, the tab is Agent.
  E5 s-about: the Triage row says what the code says: "Nothing is sent until you send it." (#280 changed s-x-about and s-x-about-triage-error, not this frame).
Crew
  C1 tag-chip, tag-chip-role: tagging in the composer is Planned (no tag routing in the beta); the sibling frames carry the pill, these two did not.
  C2 join-revoked: the fourth Map node (Aider in my terminal) was cut at the bottom of the canvas; the canvas and the frame are 60 px taller.
  C3 lease-transfer: the Leases table and the transfer dialog have no counterpart in the app (a node's lease is one line on the Map): Planned on both.
  C4 backtest-narrow-panel, oracle-narrow-panel: the thread waits on an approval, so the header reads Waiting for you (stateLabels awaiting_approval) with the amber dot,
     the project count is 2, the thread row has the amber dot and the composer shows Stop (the recipe #272 applied to details-popover-narrow).
"""
import json
import os
import re
import sys

PL_E = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
PL_E_HEAD = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
PL_E_SUM = '<span class="st planned" style="margin-left:6px">Planned</span>'
STOP = '<span class="send" role="button" aria-label="Stop"><svg class="ic" aria-hidden="true"><use href="#i-stop"/></svg></span>'

if 'SECTIONS' not in globals():
    # ------------------------------------------------------------------ Engineer (stand-alone)
    HERE = os.path.dirname(os.path.abspath(__file__))
    PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
    src = open(PATH, encoding='utf-8').read()
    CHANGED = {}
    N_SECTIONS = src.count('<section id="')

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

    def sub1(sec, old, new, what, n=1):
        """Replace old by new (n times). Skipped when already applied; stops when neither is found."""
        if new in sec:
            return sec
        if old not in sec:
            sys.exit('%r not found (%s)' % (old[:90], what))
        if sec.count(old) != n:
            sys.exit('expected %d x %r, found %d (%s)' % (n, old[:90], sec.count(old), what))
        return sec.replace(old, new)

    # E1 Device tab
    def device(sec):
        sec = sub1(sec, '<div class="phd2"><b>Device</b><span class="pha">', '<div class="phd2"><b>Device</b>' + PL_E_HEAD + '<span class="pha">', 'device title') \
            if '<div class="phd2"><b>Device</b>' in sec else sub1(sec, '<div class="phd2"><b>iPhone 16</b><span class="pha">', '<div class="phd2"><b>iPhone 16</b>' + PL_E_HEAD + '<span class="pha">', 'device title')
        return sec
    run('E1', ['device-shutdown', 'device-tabs', 'device-none'], device)
    DEV_NOTE = ' The Device tab is Planned: the app has no device panel yet (H20 to H26 are open).</p>'
    for sid in ('device-shutdown', 'device-tabs', 'device-none'):
        def desc(sec):
            if DEV_NOTE in sec:
                return sec
            m = re.search(r'<h2>[^<]*</h2><p>(.*?)</p>', sec, re.S)
            if not m:
                sys.exit('no description in ' + sid)
            return sec[:m.end() - 4] + DEV_NOTE + sec[m.end():]
        run('E1 desc', [sid], desc)

    # E2 crew summary card
    run('E2', ['summary-crew-collapsed'], lambda sec: sub1(
        sec, '<b>Crew summary</b><span class="st beta">Preview</span><span class="t3"',
        '<b>Crew summary</b><span class="st beta">Preview</span>' + PL_E_SUM + '<span class="t3"', 'summary pill'))
    SUM_NOTE = ' The card is Planned: the app draws no crew summary in the thread.</p>'
    def sum_desc(sec):
        if SUM_NOTE in sec:
            return sec
        m = re.search(r'<h2>[^<]*</h2><p>(.*?)</p>', sec, re.S)
        return sec[:m.end() - 4] + SUM_NOTE + sec[m.end():]
    run('E2 desc', ['summary-crew-collapsed'], sum_desc)

    # E3 Changes footer
    run('E3', ['question'], lambda sec: sub1(
        sec, '<span class="ghost">Discard</span><span class="ghost">', '<span class="ghost">Discard</span>' + PL_E + '<span class="ghost">', 'discard pill'))
    def create_pr(sec):
        if 'Create pull request</span></div></div></div></aside>' in sec:
            return sec
        return sub1(sec, 'Open pull request</span></div></div></div></aside>', 'Create pull request</span></div></div></div></aside>', 'create pr')
    run('E3 label', ['question'], create_pr)

    # E4 terminal: app-run blocks only
    def blocks(sec):
        sec = sub1(sec, '<use href="#i-term"/></svg><span>zsh</span>', '<use href="#i-term"/></svg><span>Agent</span>', 'tab name')
        sec = sub1(sec, 'aria-label="Close zsh"', 'aria-label="Close Agent"', 'tab close')
        if '<div class="pd-prompt">' in sec:
            sec, n = re.subn(r'<div class="pd-prompt"><span class="p">[^<]*</span><span class="pd-caret"></span></div>', '', sec)
            if n != 1:
                sys.exit('prompt line found %d times' % n)
        return sec
    run('E4', ['redact-chip'], blocks)

    # E5 About: Triage sentence
    run('E5', ['s-about'], lambda sec: sub1(
        sec, 'Starts a thread with a support playbook for this version. You choose when to send it.',
        'Starts a thread with a support playbook for this version. Nothing is sent until you send it.', 'triage sentence'))

    if src.count('<section id="') != N_SECTIONS:
        sys.exit('section count changed')
    open(PATH, 'w', encoding='utf-8').write(src)
    changed_all = sorted(set().union(*CHANGED.values()))
    for k, v in sorted(CHANGED.items()):
        print('%-10s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
    print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
    if os.environ.get('SEEDED402_IDS'):
        json.dump(changed_all, open(os.environ['SEEDED402_IDS'], 'w'), indent=1)
else:
    # ------------------------------------------------------------------ Crew (exec'd by crew.py: _cs_sub, _cs_edit, _EDITS, SECTIONS)
    _S402 = {}

    def _s402(item, *ids):
        lst = _S402.setdefault(item, [])
        for i in ids:
            if i not in lst:
                lst.append(i)

    _TAG_PL = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
               'title="Planned: no tag routing in the beta, so the composer has no tagging placeholder yet">Planned</span>')
    for _id in ("tag-chip", "tag-chip-role"):
        _cs_sub(_id, '<span class="t7cur"></span></span>', '<span class="t7cur"></span>' + _TAG_PL + '</span>')
        _cs_edit(_id, "d", _tb_get(_id, "d"), _tb_get(_id, "d") + " Tagging is Planned: the beta routes no tags, so the composer has no tagging.")
        _s402("C1", _id)

    _cs_sub("join-revoked", '<div class="app uni has-side" style="height:860px">', '<div class="app uni has-side" style="height:920px">')
    _cs_sub("join-revoked", '<div class="cwmap" style="height:640px">', '<div class="cwmap" style="height:700px">')
    _s402("C2", "join-revoked")

    _LS_PL = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
              'title="Planned: the app has no Leases view and no transfer; the Map draws a node\'s lease as one line">Planned</span>')
    _cs_sub("lease-transfer", '<h4>claude hands over auth/redirect.ts</h4>', '<h4>claude hands over auth/redirect.ts' + _LS_PL + '</h4>')
    _cs_sub("lease-transfer", '<div class="h">Paths</div>', '<div class="h">Paths' + _LS_PL + '</div>')
    _cs_edit("lease-transfer", "d", _tb_get("lease-transfer", "d"),
             _tb_get("lease-transfer", "d") + " The Leases table and the transfer are Planned: the app draws a node’s lease as one line on the Map.")
    _s402("C3", "lease-transfer")

    for _id in ("backtest-narrow-panel", "oracle-narrow-panel"):
        _cs_sub(_id, '<span class="status"><i class="spin" aria-label="Working"></i>Working · 42s</span>',
                '<span class="status"><span class="dot amber"></span>Waiting for you</span>')
        _cs_sub(_id, '<span class="n amber">1</span>', '<span class="n amber">2</span>')
        _cs_sub(_id, '<i class="spin" aria-label="Working"></i></span></div><div class="nav sub"><span class="nm">Project icon picker</span>',
                '<span class="dot amber"></span></span></div><div class="nav sub"><span class="nm">Project icon picker</span>')
        _cs_sub(_id, '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>', STOP)
        _s402("C4", _id)

    print("crew seeded 40-2: %s" % {k: v for k, v in _S402.items()})
