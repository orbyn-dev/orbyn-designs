#!/usr/bin/env python3
"""Engineer maintenance-updates states fix (pass 23, 2026-11-19): s-x-maint-updates and s-x-maint-updates-states match the app.
Source of truth: the app (read only, orbyn-engineering origin/main): web/src/features/settings/maintenance/Maintenance.tsx, MaintenanceSection().
  - Version description: "<current> · up to date" once checked with no update, "<current> · checked HH:MM" only when an update was found and is
    not downloaded yet, "<current> · not checked yet" before any check. s-x-maint-updates draws a checked build with no update: "up to date".
  - unsupported || updates.app.unconfigured: the group's first row is SettingRow "App updates" / "Updates aren't set up for this build." The Version
    row (Check for updates, enabled unless offline), the Update track and Background checks still draw below it. New card "Not set up".
  - There is no idle state: the app has checking, downloading, ready, failed (banner + Retry), offline and not set up; a resting build is up to date or
    not checked yet. The -states text no longer lists "Idle"; the resting wording is named instead.
  - Cards are 400 px high (350 clipped Nightly in the Couldn't check card once the heading padding applied).
  - Also: the Update track heading padding was written "10 0 4px" / "14 0 4px" (no unit, so the browser dropped it); now "10px" / "14px".
Idempotent: python3 kit/fix_engineer_maint_states.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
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
    if new in sec and old not in sec:
        return sec
    if sec.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:70], sec.count(old)))
    return sec.replace(old, new)


def updates(sec):
    sec = rep(sec, '<small>0.42.1 · checked 09:12</small>', '<small>0.42.1 · up to date</small>')
    sec = rep(sec, '<div class="grp" style="padding:14 0 4px">Update track', '<div class="grp" style="padding:14px 0 4px">Update track')
    return sec


NOTSET = ('<div class="app" style="width:auto;height:400px;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol">'
          '<div class="ph" style="padding:14px 20px 4px"><span class="t3" style="font-size:12px">Not set up</span></div>'
          '<div class="pad" style="padding:0 20px 14px;gap:0">'
          '<div class="srow"><div class="lab2"><b>App updates</b><small>Updates aren’t set up for this build.</small></div></div>'
          '<div class="srow"><div class="lab2"><b>Version</b><small>0.42.1 · not checked yet</small></div><span class="ghost sm">Check for updates</span></div>'
          '<div class="grp" style="padding:10px 0 4px">Update track</div><div style="display:flex;flex-direction:column;gap:8px;margin-bottom:10px">'
          '<div class="pc-opt on"><span class="radio on" style="margin-top:3px"></span><div><b>Stable</b><small>Tested releases. Recommended.</small></div>'
          '<span style="margin-left:auto"><span class="st ok"><i class="sd"></i>Current</span></span></div>'
          '<div class="pc-opt off"><span class="radio" style="margin-top:3px"></span><div><b>Nightly</b><small>A build every night. Newer, and sometimes broken.</small></div>'
          '<span style="margin-left:auto"><span class="st planned"><i class="sd"></i>Planned</span></span></div></div></div></div></main></div>')
END = '</div></div></section>'


def states(sec):
    sec = rep(sec, '<div class="grp" style="padding:10 0 4px">Update track', '<div class="grp" style="padding:10px 0 4px">Update track', count=5) \
        if '<div class="grp" style="padding:10 0 4px">Update track' in sec else sec
    # the Couldn't check card clipped Nightly at 350 px once the heading padding applied, and Not set up has one more row: all six cards 400 px
    if 'height:350px;grid-template-rows' in sec:
        sec = rep(sec, 'class="app" style="width:auto;height:350px;grid-template-rows', 'class="app" style="width:auto;height:400px;grid-template-rows', count=sec.count('height:350px;grid-template-rows'))
    if 'Not set up</span>' not in sec:
        if not sec.endswith(END) or sec.count('<div class="app" ') != 5:
            sys.exit('unexpected states layout')
        sec = sec[:-len(END)] + NOTSET + END
    sec = rep(sec, '<p>Idle, checking, downloading, an update ready, a failed check and offline. ',
              '<p>Checking, downloading, an update ready, a failed check, offline and a build with no update feed. The app has no separate idle state: a resting build reads “up to date” or “not checked yet” in the Version row (see the app updates frame). ')
    sec = rep(sec, '<span class="sbb-note">The unsigned beta has no update feed: the app says “Updates aren’t set up for this build.” in Maintenance and “This build has no update channel.” where it cannot restart. This frame is the build that has a feed (After the beta).</span>',
              '<span class="sbb-note">The unsigned beta has no update feed: the app adds an App updates row, “Updates aren’t set up for this build.”, above the Version row (the Not set up card; the Version row, Update track and Background checks still follow it), and says “This build has no update channel.” where it cannot restart. The other cards are the build that has a feed (After the beta).</span>')
    return sec


edit('s-x-maint-updates', updates)
edit('s-x-maint-updates-states', states)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
a, b = span('s-x-maint-updates-states')
s = src[a:b]
if s.count('<div class="app" ') != 6 or s.count('Update track</div>') != 6 or s.count('height:400px') != 6 or 'height:350px' in s or 'padding:10 0' in s or s.count('Updates aren’t set up for this build.</small>') != 1:
    sys.exit('states assertions failed')
a, b = span('s-x-maint-updates')
if 'checked 09:12' in src[a:b] or src[a:b].count('0.42.1 · up to date') != 1:
    sys.exit('updates assertions failed')
print('sections changed this run: %d of %d  %s' % (len(CHANGED), N_SECTIONS, ' '.join(sorted(CHANGED))))
