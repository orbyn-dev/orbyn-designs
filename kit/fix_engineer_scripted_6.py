#!/usr/bin/env python3
"""Engineer Designs: stopped and failed runs, the phone header and row, update-channel notes, About Platform (after #275).
Compared with the real app (orbyn-dev/orbyn-engineering origin/main 7855a3b5, read only): web/src/features/thread/items.tsx (Notice: stop-mark,
notice-error), product/timeline/projection.ts (RUN_FINISHED cancelled = "Stopped", RUN_ERROR), features/thread/ThreadBanners.tsx (ThreadErrorBanner),
features/thread/trail/blocks/{Block,CommandBlock}.tsx (stop note), features/thread/ThreadView.tsx (ThreadHeader, RunStatusLine),
features/workspace/sidebar/ThreadRow.tsx (row status), features/settings/sections/AboutSection.tsx, features/settings/maintenance/Maintenance.tsx,
crates/orbyn-core/src/operations/updates.rs (blocked_reason), crates/orbyn-contracts ServerInfo. Only <section> frames change; ids and order are unchanged.
Idempotent: an edit that is already applied matches nothing the second time. From the repository root:
  python3 kit/fix_engineer_scripted_6.py

  1. Stopped runs. The log's stop-mark reads "Stopped · <time>" (the text is the fixed word "Stopped"; there is no "by you"), and a stopped command's
     footer starts "Stopped". A failed run is a red notice (Run failed, the service's message, the error code) plus a red line above the composer
     with Retry and a dismiss; no Details button, no "Use Sonnet", no "work is saved" line: those get a Planned pill on their own element.
     The header draws a run word only while a run is active, so the two phone headers lose "· Done".
  2. layout-phone: the thread list row is the sidebar row: "Working 42s" (no dot), not the header.
  3. The 17 update frames: the note states what the code says of a build with no update feed.
  4. About Platform: ServerInfo carries `platform`, the About card draws only the version, so the Platform row gets a Planned pill.
"""
import json
import os
import re
import sys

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


PL = '<span class="st planned"><i class="sd"></i>Planned</span>'
PLM = '<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span>'

# ------------------------------------------------------------------ 1a. the stop-mark and the footer say "Stopped"
def stop_mark(sec):
    sec = sec.replace('Stopped by you · 14:02', 'Stopped · 14:02')
    sec = sec.replace('<span class="tfm">Stopped by you <span class="t4">·</span>', '<span class="tfm">Stopped <span class="t4">·</span>')
    if 'Stopped by you' in sec:
        sys.exit('a "Stopped by you" is left')
    return sec


run('1 stop-mark', ['x-chat-interrupted', 'tc-cancelled'], stop_mark)
run('1 prose', ['tc-cancelled'], lambda sec: sec.replace('The footer says who stopped it.', 'The footer says Stopped, and a mark in the transcript says Stopped with the time.'))

# ------------------------------------------------------------------ 1b. a failed run: the code's red notice and the line above the composer
ALERT = '<svg class="ic" aria-hidden="true" style="flex:none;margin-top:2px;color:var(--red)"><use href="#i-alert"/></svg>'
NOTICE = ('<div role="alert" style="display:flex;gap:8px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;overflow-wrap:anywhere">' + ALERT +
          '<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start"><b style="color:var(--red);font-weight:500">Run failed</b>'
          '<span>Claude Code exited with code 1</span><span class="st mono">ECONNRESET</span></div></div>')
LINE = ('<div style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;margin:0 28px 8px;max-width:660px">'
        '<svg class="ic sm" aria-hidden="true" style="flex:none;color:var(--red)"><use href="#i-alert"/></svg>'
        '<span style="flex:1;min-width:0">Claude Code exited with code 1</span>'
        '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Retry</span>'
        '<span class="icb" role="button" aria-label="Dismiss error"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></div>')
OLD_ERR = ('<div class="card" style="flex-direction:column;align-items:stretch;gap:10px;background:var(--red-bg)"><div style="display:flex;align-items:center;gap:12px">'
           '<span class="fail" style="white-space:nowrap"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>The provider stopped</span>'
           '<span class="t2">Claude Code exited with code 1 · <span class="mono">ECONNRESET</span></span></div><span style="display:flex;gap:6px;justify-content:flex-end">'
           '<span class="ghost">Details</span><span class="ghost">Use Sonnet 5.5</span><span class="btn">Retry</span></span></div>'
           '<span class="t3" style="font-size:12px">Your work so far is saved: 1 file edited, not lost.</span></div></div><div class="ecomp">')
NEW_ERR = (NOTICE + '<span style="display:flex;gap:6px;align-items:center"><span class="ghost">Details</span><span class="ghost">Use Sonnet 5.5</span>' + PL + '</span>'
           '<span class="t3" style="font-size:12px">Your work so far is saved: 1 file edited, not lost.' + PLM + '</span></div></div>' + LINE + '<div class="ecomp">')


def err_frame(sec):
    return sub1(sec, OLD_ERR, NEW_ERR, 'x-chat-error card')


run('1 error', ['x-chat-error'], err_frame)
run('1 error prose', ['x-chat-error'], lambda sec: sub1(
    sec, '<p>Red says what stopped and keeps the partial work. Retry resumes; the other choice tries another model.</p>',
    '<p>A failed run is a red notice in the transcript (Run failed, the service’s message, its error code) and a red line above the composer with Retry, which sends the last prompt again, and a dismiss. '
    'Details, Use Sonnet 5.5 and the saved-work line are Planned: the app has none of them.</p>', 'x-chat-error prose'))

OLD_BAN = ('<div class="card" style="flex-direction:row;align-items:center;gap:12px;background:var(--red-bg)"><span class="fail"><svg class="ic sm"><use href="#i-x"/></svg>The provider stopped</span>'
           '<span class="t2">Claude Code exited with code 1 · <span class="mono">ECONNRESET</span></span><span style="margin-left:auto;display:flex;gap:6px"><span class="ghost">Details</span>'
           '<span class="btn">Retry</span></span></div>')
NEW_BAN = NOTICE + LINE.replace('margin:0 28px 8px;max-width:660px', 'margin:0') + '<span style="display:flex;gap:6px;align-items:center"><span class="ghost">Details</span>' + PL + '</span>'
run('1 error', ['banners'], lambda sec: sub1(sec, OLD_BAN, NEW_BAN, 'banners card'))

# ------------------------------------------------------------------ 1c/2. phone: no run word in the header after a run ends; the row says "Working 42s"
run('1 phone header', ['thread-prs-phone', 'layout-phone'], lambda sec: sec.replace('<div class="sub">fix/login · Done</div>', '<div class="sub">fix/login</div>'))
run('2 phone row', ['layout-phone'], lambda sec: sec.replace('<span class="m">Working · 42s</span>', '<span class="m">Working 42s</span>'))

# ------------------------------------------------------------------ 3. the update frames: what the code says of a build with no update feed
UPD = ['updateall-confirm', 'updateall-running', 'updateall-partial', 'updateall-offline', 'updateall-none', 'updateall-narrow', 's-x-maint-updates',
       's-x-maint-updates-states', 'update-tracks', 'update-tracks-switch', 'update-tracks-nightly', 'update-tracks-back', 'update-tracks-narrow',
       'update', 'update-current', 'update-notes', 'update-notes-library']
OLD_NOTE = '<span class="sbb-note">Target design: the unsigned beta build has no update channel.</span>'
NEW_NOTE = ('<span class="sbb-note">The unsigned beta has no update feed: the app says “Updates aren’t set up for this build.” in Maintenance and “This build has no update channel.” '
            'where it cannot restart. This frame is the build that has a feed (After the beta).</span>')
run(3, UPD, lambda sec: sub1(sec, OLD_NOTE, NEW_NOTE, 'update note'))

# ------------------------------------------------------------------ 4. About: Platform is not in the code's card
KV_OLD = '<div class="kv"><span>Platform</span><b>macOS 15.2</b></div>'
KV_NEW = '<div class="kv"><span>Platform' + PLM + '</span><b>macOS 15.2</b></div>'
run(4, ['s-x-about', 's-x-about-triage-error'], lambda sec: sub1(sec, KV_OLD, KV_NEW, 'platform row'))
run('4 prose', ['s-x-about'], lambda sec: sub1(
    sec, '<p>Platform names the operating system as the service reports it (no chip unless the service gives it). ',
    '<p>Platform is Planned: the service reports the operating system, but the About card draws only the version. ', 'about prose'))

# ------------------------------------------------------------------ write
if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values()))
for k, v in CHANGED.items():
    print('%-16s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) < 12 else '(%d frames)' % len(v)))
print('changed sections: %d of %d' % (len(changed_all), N_SECTIONS))
if os.environ.get('SCRIPTED6_IDS'):
    json.dump(changed_all, open(os.environ['SCRIPTED6_IDS'], 'w'), indent=1)
