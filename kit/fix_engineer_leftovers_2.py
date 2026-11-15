#!/usr/bin/env python3
"""Engineer Designs: the leftovers of the code-decides pass (after #272). Compared with the real app
(orbyn-dev/orbyn-engineering origin/main a69873b5, read only: web/src/features/thread/ThreadView.tsx (ThreadHeader, RunStatusLine),
features/thread/ThreadStates.tsx (useThreadChip), features/thread/ConnectionStatus.tsx, product/runs/stateLabels.ts,
features/pulls/list/PullRows.tsx, features/pulls/pulls.css, features/settings/sections/AboutSection.tsx,
features/account/{Card,ConfirmItsYou,SignUpCard,SignedInPage}.tsx). Only <section> frames change; ids and order are unchanged.
Idempotent: an edit that is already applied matches nothing the second time. From the repository root:
  python3 kit/fix_engineer_leftovers_2.py

  1. Thread header status. The code draws, only while a run is active, the plain word runStateLabels[state] (Queued, Starting,
     Running, Waiting for you) after the branch and project: no elapsed time, ever. With no active run it draws nothing about the run
     (a failed, stopped or finished thread has no header word; the end of the turn says it). Compacting, Archived <day>, Waiting ·
     <time left> (a usage limit) and Offline are the code's own chips and stay. So: "Working · 42s" -> "Running"; "Waiting for you · 42s"
     -> "Waiting for you"; the Done and Stopped header words go (the code has none). Icons and colours are left as they are.
  2. Narrow Pull requests rows: the code's meta line is always "#N · branch · project · author" (no width hides it).
  3. About: Third-party notices has no row in the code (Planned pill on that element); Agent CLIs comes before Triage; the card is the
     version only, with the Check for updates automatically row (the code has no "no update channel" line).
  4. "It needs no connection." under Sign out is not in the code ("Signs out on this computer only.").
  5. Throttled notice in Confirm it's you and in Create account is the code's <Failure> (var(--color-danger)): red, as #272 did for sign-in.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
CHANGED = {}  # item -> set of section ids changed by this run
N_SECTIONS = src.count('<section id="')
ALL = re.findall(r'<section id="([^"]+)"', src)


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        return True
    return False


def run(item, ids, fn):
    CHANGED.setdefault(item, set())
    for sid in ids:
        if edit(sid, fn):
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


PL = '<span class="st planned"><i class="sd"></i>Planned</span>'

# ------------------------------------------------------------------ 1. thread header status
ST = '<span class="status">'
RE_WORKING = re.compile(r'<span class="status"><i class="spin" aria-label="Working"></i>Working · [^<]*</span>')
RE_WAITING = re.compile(r'(<span class="status">(?:<[^>]*>)*Waiting for you) · [^<]*</span>')
RE_DONE = re.compile(
    r'<span class="status"><svg class="ic sm" aria-hidden="true"><use href="#i-(?:check|minus|stop)"/></svg>(?:Done|Stopped)(?: · [^<]*)?</span>'
    r'|<span class="status"><span class="fail"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>Stopped</span></span>')


def header_part(regex, repl):
    def fn(sec):
        return regex.sub(repl, sec)
    return fn


CHANGED['1 Running'] = set()
CHANGED['1 Waiting'] = set()
CHANGED['1 Done'] = set()
CHANGED['1 prose'] = set()
for sid in ALL:
    if edit(sid, header_part(RE_WORKING, '<span class="status"><i class="spin" aria-label="Running"></i>Running</span>')):
        CHANGED['1 Running'].add(sid)
    if edit(sid, header_part(RE_WAITING, lambda m: m.group(1) + '</span>')):
        CHANGED['1 Waiting'].add(sid)
    if edit(sid, header_part(RE_DONE, '')):
        CHANGED['1 Done'].add(sid)


PROSE1 = [
    ('The header says Working and the composer shows Stop.', 'The header says Running and the composer shows Stop.'),
    ('and the thread header says Stopped.', 'and the thread header shows no run word (the app draws one only while a run is active).'),
    ('The sidebar row and the thread status show how many wait.', 'The sidebar row shows how many wait.'),
    ('At the minimum the thread header keeps its title, branch and status;', 'At the minimum the thread header keeps its title and branch (and the run word while a run is active);'),
    ('The agent has finished its turn, so the thread says Done.', 'The agent has finished its turn, so the thread header draws no run word.'),
]


def prose1(sec):
    for old, new in PROSE1:
        sec = sec.replace(old, new)
    return sec


for sid in ('tc-running', 'tc-cancelled', 'mcpaccess-queued', 'layout-minimum', 'device-agent-permission-revoked', 'device-agent-off'):
    if edit(sid, prose1):
        CHANGED['1 prose'].add(sid)

# ------------------------------------------------------------------ 2. narrow Pull requests rows: project and author
ROW = {'142': ('orbyn-engineering', 'riley'), '139': ('orbyn-engineering', 'mika'), '138': ('orbyn-engineering', 'sam'),
       '131': ('orbyn-engineering', 'sam'), '3': ('orbyn-planner', 'sam'), '57': ('orbyn-engine', 'mika')}
RE_META = re.compile(r'#(\d+) · ([A-Za-z0-9/_.\-]+)(?: · ([A-Za-z0-9\-]+))?(?: · ([A-Za-z0-9\-]+))?(?=<)')


def meta(m):
    n, head = m.group(1), m.group(2)
    if n not in ROW:
        sys.exit('item 2: unknown pull request #%s' % n)
    proj, author = ROW[n]
    if m.group(3) not in (None, proj) or m.group(4) not in (None, author):
        sys.exit('item 2: unexpected meta #%s %r' % (n, m.group(0)))
    return '#%s · %s · %s · %s' % (n, head, proj, author)


PHONE_META_OLD = '<span class="t3" style="font-size:12px">'
PHONE_META_NEW = '<span class="t3" style="font-size:12px;display:block;max-width:100%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">'  # the code's .pull-open small


def rows(sec):
    sec = RE_META.sub(meta, sec)
    return sec


def phone_rows(sec):
    sec = rows(sec)
    # the phone row's meta line is one line with an ellipsis, as the code's `.pull-open small`; the Crew run marker rides inside it
    return re.sub(r'<span class="t3" style="font-size:12px">((?:<span class="pf-crewrun[^"]*"[^>]*>.*?</span>)?#\d+ · )',
                  lambda m: PHONE_META_NEW + m.group(1), sec)


run(2, ['pr-list-narrow-900', 'pr-tb-narrow'], rows)
run(2, ['pr-tb-phone', 'pr-phone-list'], phone_rows)

# ------------------------------------------------------------------ 3. About
ROW_TRIAGE = re.compile(r'(<div class="srow"><div class="lab2"><b>Triage a problem</b>(?:(?!<div class="srow">).)*?<span class="ghost">Start triage</span></div>)'
                        r'(<div class="srow"><div class="lab2"><b>Agent CLIs</b>(?:(?!<div class="srow">).)*?<span class="ghost">Check</span></div>)')
NOTICES_OLD = '<div class="lab2"><b>Third-party notices</b><small>'
NOTICES_NEW = '<div class="lab2"><b>Third-party notices</b>' + PL + '<small>'
CHECKS_ROW = '<div class="srow"><div class="lab2"><b>Check for updates automatically</b></div><span class="tgl on"></span></div>'


def about_order(sec):
    sec = ROW_TRIAGE.sub(lambda m: m.group(2) + m.group(1), sec)
    if sec.index('<b>Agent CLIs</b>') > sec.index('<b>Triage a problem</b>'):
        sys.exit('about: Agent CLIs still after Triage')
    return sec


run('3 order', ['s-about', 's-x-about', 's-x-about-triage-error'], about_order)
run('3 notices pill', ['s-x-about', 's-x-about-triage-error', 'logo-settings-about'],
    lambda sec: sub1(sec, NOTICES_OLD, NOTICES_NEW, 'notices row'))


def notices_page(sec):
    sec = sub1(sec, '<h3 style="font-size:18px">Third-party notices</h3>',
               '<h3 style="font-size:18px">Third-party notices</h3>' + PL, 'notices heading')
    return sub1(sec, '<h2>Settings · About: third-party notices</h2><p>',
                '<h2>Settings · About: third-party notices</h2><p>Planned: the app has no Third-party notices row or page yet. ', 'notices prose')


run('3 notices page', ['s-about-notices'], notices_page)


def logo_about(sec):
    sec = sec.replace('<br><span class="t3" style="font-size:12px">This build has no update channel.</span></div></div>', '</div></div>')
    if 'no update channel' in sec:
        sys.exit('logo-settings-about: the no-update-channel line is still there')
    if CHECKS_ROW not in sec:
        sec = sec.replace('<div class="srow"><div class="lab2"><b>Agent CLIs</b>', CHECKS_ROW + '<div class="srow"><div class="lab2"><b>Agent CLIs</b>', 1)
    return sec


run('3 logo-settings-about', ['logo-settings-about'], logo_about)


def logo_cards(sec):
    sec = sub1(sec, '<span class="t3" style="font-size:12px">Update 0.43.0 downloaded · what’s new</span></div>'
               '<span style="margin-left:auto" class="btn">Restart to update</span></div>',
               '<span class="t3" style="font-size:12px">Update 0.43.0 downloaded</span></div>'
               '<span style="margin-left:auto;display:flex;gap:6px"><span class="ghost">Later</span><span class="btn">Restart to update</span></span></div>',
               'update card')
    return sub1(sec, '<span class="sbb-note">Target design: the unsigned beta build has no update channel.</span>',
                '<span class="sbb-note">The About card is as the app draws it: the downloaded version, Later and Restart to update.</span>',
                'logo-cards note')


run('3 logo-cards', ['logo-cards'], logo_cards)

# ------------------------------------------------------------------ 4. Sign out sentence
run(4, ['acct-settings-error', 'acct-settings-offline'], lambda sec: sec.replace(' It needs no connection.</small>', '</small>'))

# ------------------------------------------------------------------ 5. throttled notice = the code's <Failure>
RE_THR = re.compile(r'<div class="ac-note" role="alert">(<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>)'
                    r'<div>(Too many attempts\. Try again in \d+ minutes\.)</div></div>')


def throttled(sec):
    if not RE_THR.search(sec) and 'class="ac-err" role="alert"' not in sec:
        sys.exit('throttled notice not found')
    return RE_THR.sub(lambda m: '<div class="ac-err" role="alert">' + m.group(1) + '<span>' + m.group(2) + '</span></div>', sec)


run(5, ['acct-reauth-throttled', 'acct-signup-too-many'], throttled)

# ------------------------------------------------------------------ write
if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values()))
for k, v in CHANGED.items():
    print('%-24s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) < 12 else '(%d frames)' % len(v)))
print('changed sections: %d of %d' % (len(changed_all), N_SECTIONS))
if os.environ.get('LEFTOVERS_IDS'):
    json.dump({k: sorted(v) for k, v in CHANGED.items()}, open(os.environ['LEFTOVERS_IDS'], 'w'), indent=1)
