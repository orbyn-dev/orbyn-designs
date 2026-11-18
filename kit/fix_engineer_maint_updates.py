#!/usr/bin/env python3
"""Engineer maintenance-updates fix (pass 22, 2026-11-19): s-x-maint-updates and s-x-maint-updates-states gain the Update track group.
Source of truth: the app (read only, orbyn-engineering origin/main): web/src/features/settings/maintenance/Maintenance.tsx, UpdateTrack() and the
"App updates" group order (banners, Version, Update track, Background checks); settingsDesign.css .set-track*.
Stable is selected with a Current pill; Nightly is dimmed (opacity .55) with a Planned pill and nothing to switch to. The group shows in every state.
s-maintenance and the update-tracks* frames already draw the same group (checked, not changed); no other s-x-maint-* frame has an App updates group.

Idempotent: python3 kit/fix_engineer_maint_updates.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = set()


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
        CHANGED.add(sid)


def rep(sec, old, new, count=1):
    if new in sec:
        return sec
    if sec.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:70], sec.count(old)))
    return sec.replace(old, new)


TRACK = ('<div class="grp" style="padding:%s 0 4px">Update track</div><div style="display:flex;flex-direction:column;gap:8px;margin-bottom:10px">'
         '<div class="pc-opt on"><span class="radio on" style="margin-top:3px"></span><div><b>Stable</b><small>Tested releases. Recommended.</small></div>'
         '<span style="margin-left:auto"><span class="st ok"><i class="sd"></i>Current</span></span></div>'
         '<div class="pc-opt off"><span class="radio" style="margin-top:3px"></span><div><b>Nightly</b><small>A build every night. Newer, and sometimes broken.</small></div>'
         '<span style="margin-left:auto"><span class="st planned"><i class="sd"></i>Planned</span></span></div></div>')
BG = '<div class="srow"><div class="lab2"><b>Background checks</b>'
NOTE_TAIL = ' <span class="sbb-note">The unsigned beta has no update feed'


def updates(sec):
    sec = rep(sec, '<span class="ghost sm">Check for updates</span></div>' + BG,
              '<span class="ghost sm">Check for updates</span></div>' + TRACK % '14' + BG)
    sec = rep(sec, '<p>Version, Check for updates and Background checks.',
              '<p>Version, Check for updates, the Update track and Background checks, in the app’s order. Stable is the track a build follows (Current); Nightly is dimmed and Planned until the release feed carries one, so there is nothing to switch to (see Update tracks).')
    return sec


VER = '<div class="srow"><div class="lab2"><b>Version</b><small>%s</small></div>%s</div>'
CARD_OLD = '<div class="app" style="width:auto;height:200px;grid-template-rows:minmax(0,1fr)">'
CARD_NEW = '<div class="app" style="width:auto;height:350px;grid-template-rows:minmax(0,1fr)">'


def states(sec):
    # every state shows the group after its Version row (the app renders it in all of them)
    sec = rep(sec, CARD_OLD, CARD_NEW, count=5)
    parts = sec.split('<div class="pad" style="padding:0 20px 14px;gap:0">')
    if len(parts) != 6:
        sys.exit('expected 5 cards, found %d' % (len(parts) - 1))
    if sec.count('Update track</div>') == 5:
        return sec
    out = [parts[0]]
    tails = []
    for i in range(1, 6):
        p = parts[i]
        k = p.index('</div></div></main></div>')  # end of .pad, .ecol, main, .app
        body, tail = p[:k], p[k:]
        if i in (1, 2, 3):
            body = body + TRACK % '10'
        elif i == 4:
            body = body + VER % ('0.42.1 · not checked yet', '<span class="ghost sm">Check for updates</span>') + TRACK % '10'
        else:
            body = body + VER % ('0.42.1 · up to date', '<span class="ghost sm dis" aria-disabled="true">Check for updates</span>') + TRACK % '10'
        out.append(body + tail)
    sec = '<div class="pad" style="padding:0 20px 14px;gap:0">'.join(out)
    sec = rep(sec, 'In the sidebar, an update that is ready',
              'Every state also shows the Update track below the Version row (Stable Current, Nightly Planned), as the app does; in the failed and offline states the Version row follows the banner. In the sidebar, an update that is ready')
    return sec


edit('s-x-maint-updates', updates)
edit('s-x-maint-updates-states', states)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
for sid in ('s-x-maint-updates', 's-x-maint-updates-states'):
    a, b = span(sid)
    n = src[a:b].count('Update track</div>')
    want = 5 if sid.endswith('states') else 1
    if n != want:
        sys.exit('%s has %d Update track groups, wanted %d' % (sid, n, want))
print('sections changed this run: %d of %d  %s' % (len(CHANGED), N_SECTIONS, ' '.join(sorted(CHANGED))))
