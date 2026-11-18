#!/usr/bin/env python3
"""Engineer maintenance states frame, pass 25 (2026-11-19): add the 'checked HH:MM' card to s-x-maint-updates-states.
Source of truth: the app (read only, orbyn-engineering origin/main) web/src/features/settings/maintenance/Maintenance.tsx, MaintenanceSection().
  Version description is "<current> · checked HH:MM" (24 h, toLocaleTimeString hour12:false) when updates.checked_at is set and app.latest exists
  (a newer version was found) and the build is not checking, downloading or ready (no byte progress). Nothing else changes in that state: the
  right side is the enabled "Check for updates" button (disabled only offline), no banner, no sidebar-style indicator in this section.
  Built, not Planned. New card "Update found" goes second (checking, found, downloading, ready, failed, offline, not set up): 7 cards, same
  2-column grid (the last row holds one card; cards stay 400 px high, no clipping). States text names it.
Idempotent: edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
SID = 's-x-maint-updates-states'

TRACK = ('<div class="grp" style="padding:10px 0 4px">Update track</div><div style="display:flex;flex-direction:column;gap:8px;margin-bottom:10px">'
         '<div class="pc-opt on"><span class="radio on" style="margin-top:3px"></span><div><b>Stable</b><small>Tested releases. Recommended.</small></div>'
         '<span style="margin-left:auto"><span class="st ok"><i class="sd"></i>Current</span></span></div>'
         '<div class="pc-opt off"><span class="radio" style="margin-top:3px"></span><div><b>Nightly</b><small>A build every night. Newer, and sometimes broken.</small></div>'
         '<span style="margin-left:auto"><span class="st planned"><i class="sd"></i>Planned</span></span></div></div>')
CARD = ('<div class="app" style="width:auto;height:400px;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol">'
        '<div class="ph" style="padding:14px 20px 4px"><span class="t3" style="font-size:12px">Update found</span></div>'
        '<div class="pad" style="padding:0 20px 14px;gap:0">'
        '<div class="srow"><div class="lab2"><b>Version</b><small>0.42.1 · checked 09:12</small></div><span class="ghost sm">Check for updates</span></div>'
        + TRACK + '</div></div></main></div>')

a = src.index('<section id="%s"' % SID)
b = src.index('</section>', a) + len('</section>')
sec = src[a:b]
if 'checked 09:12' not in sec:
    anchor = '<span class="t3" style="font-size:12px">Downloading</span>'
    if sec.count(anchor) != 1:
        sys.exit('anchor not unique')
    i = sec.index(anchor)
    j = sec.rindex('<div class="app" ', 0, i)
    sec = sec[:j] + CARD + sec[j:]
    old = '<p>Checking, downloading, an update ready,'
    if sec.count(old) != 1:
        sys.exit('text anchor')
    sec = sec.replace(old, '<p>Checking, a newer version found but not downloaded (the Version row reads “checked 09:12”, with Check for updates still enabled), downloading, an update ready,')
    src = src[:a] + sec + src[b:]
    open(PATH, 'w', encoding='utf-8').write(src)
    print('changed 1 section: ' + SID)
else:
    print('changed 0 sections')
a = src.index('<section id="%s"' % SID)
s = src[a:src.index('</section>', a)]
if src.count('<section id="') != N_SECTIONS or s.count('<div class="app" ') != 7 or s.count('checked 09:12') != 2 or s.count('height:400px') != 7 or s.count('Update track</div>') != 7:
    sys.exit('assertions failed')
