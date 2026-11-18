#!/usr/bin/env python3
"""Engineer pass 15a (2026-11-18): by-eye pass over 40 Engineer frames, Light, Dark and Dim, plus the Maintenance redraw.
Compared with the real app (read only, orbyn-engineering origin/main ed4da367: settings/maintenance/Maintenance.tsx, projects/Projects.tsx, projects/LibraryChoice.tsx, ...).

Scope (lead, end of day): the s-maintenance redraw plus ten Settings frames. Other damage found on the way is listed in audit/pass-15a-notes.md and left alone.

Idempotent: python3 kit/fix_engineer_pass_15a.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}
PLANNED = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
PLANNED_PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'
GHOST = '<span class="ghost" style="height:24px;padding:0 9px">%s</span>'


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new, count=1):
    """Exact replacement, asserted. Text that is already new is left alone; text that is neither old nor new stops the run."""
    if new and new in sec:
        return sec
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    if new == '':
        return sec
    sys.exit('neither old nor new text found: %r' % old[:80])


def srow(title, small, right, extra=''):
    return '<div class="srow"%s><div class="lab2"><b>%s</b>%s</div>%s</div>' % (
        extra, title, ('<small>%s</small>' % small) if small else '', right)


SCOPE = '<div class="scope"><svg class="ic sm"><use href="#i-info"/></svg>Applies to this computer</div>'
RED_LINK = '<span style="color:var(--red)">%s</span>'

# ---------------------------------------------------------------- A s-maintenance: redrawn from Maintenance.tsx
# Page order in MaintenanceSection: Diagnostics, Retention, Delete now, OpenTelemetry export, the skill library (facts, Review update, Roll back,
# Advanced), App updates (Version, Update track, Background checks). There is no orbynd restart, no Native sessions row, no caches or logs folder and no
# reset here; Native sessions and History import live on other pages.
DIAG = ('<div class="grp" style="padding:18px 0 4px">Diagnostics</div>'
        '<div class="card" style="gap:4px;margin-bottom:10px"><div style="display:flex;align-items:center;margin-bottom:4px"><b style="font-weight:500;flex:1">Orbyn service</b>'
        '<span class="ghost sm"><svg class="ic sm"><use href="#i-copy"/></svg>Copy report</span></div>'
        '<div class="kv"><span>Service</span><b>Running · 0.42.1</b></div><div class="kv"><span>Active</span><b>1 thread running</b></div>'
        '<div class="kv"><span>Database</span><b>41 MB</b></div><div class="kv"><span>Memory</span><b>182 MB</b></div>'
        '<div style="display:flex;gap:8px;justify-content:flex-end;padding-top:8px;border-top:1px solid var(--line);margin-top:6px"><span class="ghost sm">Repair database</span></div></div>')
PROBLEMS = srow('Recent problems', '2 in the last 24 hours', '<span class="ghost sm">Show</span>')
PROCESSES = ('<div class="grp" style="padding:14px 0 4px">Processes</div>'
             + srow('Codex', 'Running 1 h 12 min', RED_LINK % 'Stop') + srow('localhost:5173', 'Running 38 min', RED_LINK % 'Stop'))


def maintenance_pad(planned_pill):
    retention = ('<div class="grp" style="padding:18px 0 4px">Retention</div>'
                 + srow('Delete old browser artifacts', 'Screenshots and downloads the Browser panel saved', '<span class="numin"><span class="box">14</span><span class="t3">days</span></span>')
                 + srow('Delete old rotated logs', 'Log files that are no longer written to', '<span class="numin"><span class="box">7</span><span class="t3">days</span></span>')
                 + '<div style="height:12px"></div>'
                 + srow('Delete now', 'Would delete 3 browser artifacts (48 MB) and 1 log (2 MB)', RED_LINK % 'Delete now…'))
    otel = ('<div class="grp" style="padding:18px 0 4px">OpenTelemetry export</div>'
            '<div class="srow" style="border-top:0"><div class="lab2"><small>Send traces, metrics, and logs to an OTLP HTTP receiver. Restart the server to apply. Environment variables override these settings.</small></div></div>')
    for name, sig in (('Traces', 'traces'), ('Metrics', 'metrics'), ('Logs', 'logs')):
        otel += srow(name, '', '<span style="display:flex;gap:8px;align-items:center"><span class="tin mono" style="width:260px">http://localhost:4318/v1/%s</span><span class="ghost sm">Test</span></span>' % sig)
    otel += ('<div style="display:flex;align-items:center;gap:8px;padding:8px 0"><span class="t3" style="flex:1;font-size:12px"></span>'
             '<span class="ghost sm">Discard</span><span class="ghost sm">Save</span></div>')
    library = ('<div class="card" style="gap:4px;margin:18px 0 8px">'
               '<div class="kv"><span>Skills library</span><b class="mono" style="font-size:12px">~/Documents/Github/orbyn-engineering</b></div>'
               '<div class="kv"><span>Revision</span><b class="mono" style="font-size:12px">3f9c1a2e</b></div><div class="kv"><span>Branch</span><b>main</b></div>'
               '<div class="kv"><span>Changes</span><b>None</b></div><div class="kv"><span>Remote</span><b>0 ahead, 0 behind</b></div>'
               '<div style="display:flex;gap:8px;justify-content:flex-end;padding-top:8px;border-top:1px solid var(--line);margin-top:6px"><span class="ghost sm" style="opacity:.55">Review update</span><span class="ghost sm" style="opacity:.55">Roll back</span></div></div>'
               '<div class="t3" style="font-size:12px;padding:0 0 8px">The library is up to date.</div>'
               '<div class="t2" style="display:flex;align-items:center;gap:6px;font-size:12.5px;padding:6px 0"><svg class="ic sm"><use href="#i-right"/></svg>Advanced</div>')
    updates = ('<div class="grp" style="padding:18px 0 4px">App updates</div>'
               + srow('Version', '0.42.1 · up to date', '<span class="ghost sm">Check for updates</span>')
               + '<div class="grp" style="padding:14px 0 4px">Update track</div><div style="display:flex;flex-direction:column;gap:8px;margin-bottom:10px">'
               '<div class="pc-opt on"><span class="radio on" style="margin-top:3px"></span><div><b>Stable</b><small>Tested releases. Recommended.</small></div><span style="margin-left:auto"><span class="st ok"><i class="sd"></i>Current</span></span></div>'
               '<div class="pc-opt off"><span class="radio" style="margin-top:3px"></span><div><b>Nightly</b><small>A build every night. Newer, and sometimes broken.</small></div><span style="margin-left:auto">' + planned_pill + '</span></div></div>'
               + srow('Background checks', 'Look for updates while the app runs', '<span class="tgl on"></span>'))
    return SCOPE + DIAG + PROBLEMS + PROCESSES + retention + otel + library + updates


def maintenance(sec):
    if 'Orbyn service</b>' in sec:
        return sec
    a = sec.index('<div class="pad" style="gap:0"><div class="srow"><div class="lab2"><b>orbynd</b>')
    b = sec.index('</div></div></div></div></div></main>', a)
    sec = sec[:a] + '<div class="pad" style="gap:0">' + maintenance_pad(PLANNED_PILL) + sec[b:]
    sec = rep(sec, '<p>Background service, caches and logs, with each action saying what it does.</p>',
              '<p>The Maintenance page as the app draws it, top to bottom: Diagnostics (the service card with Copy report and Repair database, Recent problems, Processes), Retention with Delete now, OpenTelemetry export (an endpoint and a Test button per signal, Discard and Save), the skills library facts with Review update and Roll back, and App updates (Version, Update track, Background checks). Nightly is Planned: only Stable can be followed today. There is no orbynd restart, no Native sessions row, no caches or logs folder and no reset on this page. The page applies to this computer, which the line at the top says.</p>')
    sec = rep(sec, 'class="app uni has-side" style="height:784px"', 'class="app uni has-side" style="height:1760px"')
    return sec


edit('A s-maintenance redrawn from Maintenance.tsx', 's-maintenance', maintenance)


CHEV = '<svg class="ic sm"><use href="#i-down"/></svg>'
SCOPE_BAR = re.compile(r'<div class="scopebar" style="position:relative;z-index:5">Applying settings for .*?</span></span></div>(?=<div class="tabs2")', re.S)


def drop_all(sec, old, count):
    """Remove old text; already removed is fine."""
    if old not in sec:
        return sec
    if sec.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:60], sec.count(old)))
    return sec.replace(old, '')


# ---------------------------------------------------------------- B s-projects
# Projects.tsx: Checkouts lists each folder as a path only (no branch, no Add checkout row); the icon row has Choose icon, Choose file and Choose from computer
# (ProjectIconSetting.tsx); the Skills library moved to Maintenance.
def projects(sec):
    sec = rep(sec, '<span class="mono">~/Documents/Github/orbyn-engineering</span> · main</span>', '<span class="mono">~/Documents/Github/orbyn-engineering</span></span>')
    sec = rep(sec, '<span class="ghost sm"><svg class="ic sm"><use href="#i-plus"/></svg>Add checkout</span>',
              '<span style="display:flex;gap:6px;align-items:center">' + PLANNED_PILL + '<span class="ghost sm"><svg class="ic sm"><use href="#i-plus"/></svg>Add checkout</span></span>')
    sec = rep(sec, '<span class="ghost">Choose icon</span></span></div>', '<span class="ghost">Choose icon</span><span class="ghost">Choose file</span><span class="ghost">Choose from computer</span></span></div>')
    sec = rep(sec, 'Full row order: Project icon, Name, Checkouts, Actions, Default model (provider, model, effort, options), Fallback model, Skill library, then the Danger group with Remove project. Name is how the project appears in the sidebar, and Checkouts are the folders for the project with the branch each is on.',
              'Full row order: Project icon (Choose icon, Choose file, Choose from computer), Name, Checkouts, Actions, Default model (provider, model, effort, options), Fallback model, then the Danger group with Remove. Name is how the project appears in the sidebar, and Checkouts lists the folders for the project as paths. Add checkout is Planned: the app has no such row yet. The Skills library is not on this page; it is on Maintenance.')
    sec = rep(sec, 'Default model, Fallback model, Skill library and Danger follow on the next frame.', 'Default model, Fallback model and Danger follow on the next frame.')
    return sec


edit('B s-projects: Checkouts as paths, Add checkout Planned, icon buttons, Skill library moved (Projects.tsx, ProjectIconSetting.tsx)', 's-projects', projects)


# ---------------------------------------------------------------- C Tools and connectors has no scope line (SCOPE_LINE_SECTIONS)
def tools(sec):
    if 'class="scopebar"' not in sec:
        return sec
    new, n = SCOPE_BAR.subn('', sec)
    if n != 1:
        sys.exit('scope bar found %d times' % n)
    return new


for sid in ('s-tools-codex', 's-tools-error'):
    edit('C Tools and connectors has no "Applying settings for" line (SettingsScopeContext.tsx SCOPE_LINE_SECTIONS)', sid, tools)


# ---------------------------------------------------------------- D s-worktrees
# WorktreesSection.tsx: Submodules is a choice (Recursive, Top level only, Skip); Setup script is not a row; Delete settled worktrees is Delete now on Maintenance.
def worktrees(sec):
    sec = rep(sec, '<b>Setup script</b>', '<b>Setup script%s</b>' % PLANNED)
    sec = rep(sec, '<b>Delete settled worktrees</b>', '<b>Delete settled worktrees%s</b>' % PLANNED)
    sec = rep(sec, '<span class="inh" title="Default" aria-label="Default"><svg class="ic sm"><use href="#i-layers"/></svg></span><span class="tgl"></span></span></div><div class="srow"><div class="lab2"><b>Branch naming',
              '<span class="inh" title="Default" aria-label="Default"><svg class="ic sm"><use href="#i-layers"/></svg></span><span class="sel" style="min-width:150px;justify-content:space-between">Skip' + CHEV + '</span></span></div><div class="srow"><div class="lab2"><b>Branch naming')
    sec = rep(sec, 'Full row order: the scope line, Worktree folder, Setup script, Start from origin, Submodules, Branch naming, Branch prefix, Branch name instructions, then Automatic worktree cleanup (Off or On, with Days when On), then the Delete settled worktrees action.',
              'Full row order: the scope line, Worktree folder, Setup script (Planned: the app has no such row; a setup script is a project action that runs when a worktree is created), Start from origin, Submodules (a choice: Recursive, Top level only or Skip), Branch naming, Branch prefix, Branch name instructions, then Automatic worktree cleanup (Off or On, with Days when On), then the Delete settled worktrees action (Planned on this page: today the same deletion is Delete now on Maintenance, which lists the settled worktrees in its dialog).')
    return sec


edit('D s-worktrees: Submodules choice, Setup script and Delete settled worktrees Planned (WorktreesSection.tsx)', 's-worktrees', worktrees)

SCOPE_LINE = '<div class="scope"><svg class="ic sm"><use href="#i-info"/></svg>Applies to this computer</div>'

# ---------------------------------------------------------------- E Appearance
def appearance_display(sec):
    sec = drop_all(sec, SCOPE_LINE, 1)
    sec = drop_all(sec, '<span class="ghost sm">Edit theme</span>', 2)
    sec = rep(sec, '<span class="box">0</span><span class="t3">ms</span></span></div>',
              '<span class="box">0</span><span class="t3">ms</span></span></div>' + srow('Theme editor', 'Edit a theme as a file or token by token', '<span class="ghost sm">Edit…</span>'))
    sec = rep(sec, 'Light and dark each pick a preset; the theme editor makes a custom one.', 'Light and dark each pick a preset; the Theme editor row at the end opens the editor, where a custom theme is made.')
    return sec


def appearance_env(sec):
    sec = sec.replace('space-between">Orbyn Dark' + CHEV, 'space-between">Dark' + CHEV)  # plain replace: Dark is a suffix of Orbyn Dark
    sec = rep(sec, '<span class="ghost sm">Change</span>', '<span class="sel" style="min-width:150px;justify-content:space-between">Laptop' + CHEV + '</span>')
    sec = rep(sec, 'Anyone who opens this computer’s threads sees this theme and icon.', 'Anyone who opens this computer’s threads from another device sees this theme and icon.')
    sec = rep(sec, 'the default theme and the machine icon are published', 'the default theme (None, System, Light, Dark or a preset) and the machine icon (Default, Laptop, Desktop, Tower or Server) are published')
    return sec


def appearance_sizes(sec):
    sec = drop_all(sec, SCOPE_LINE, 1)
    sec = rep(sec, '<span class="ghost sm">Reset</span>', '<span class="ghost sm dis" aria-disabled="true">Reset</span>', count=4)
    sec = rep(sec, 'and the preview line under each row shows the size.', 'and one Preview card under the rows shows the chat and code sizes. Reset is disabled while a size is at its default, as here.')
    return sec


edit('E Appearance: no "Applies to this computer" line, no Edit theme buttons, Theme editor row (Appearance.tsx)', 's-x-appearance-display', appearance_display)
edit('E s-x-appearance-env: Dark, Laptop choice, "from another device" (Appearance.tsx)', 's-x-appearance-env', appearance_env)
edit('E s-x-appearance-sizes: no scope line, Reset disabled at default (Appearance.tsx)', 's-x-appearance-sizes', appearance_sizes)


# ---------------------------------------------------------------- G Archive: no colour dot on a project head, the search is Planned
SEARCH = '<div class="search" style="margin:4px 0 8px"><svg class="ic sm"><use href="#i-search"/></svg>Find an archived thread</div>'
SEARCH_PLANNED = ('<div class="search" style="margin:4px 0 8px"><svg class="ic sm"><use href="#i-search"/></svg>Find an archived thread'
                  '<span class="st planned" style="margin-left:auto"><i class="sd"></i>Planned</span></div>')
DOT = re.compile(r'(<div class="grp" style="padding:[^"]*;display:flex;align-items:center;gap:8px">)<span class="sw" style="background:[^"]*"></span>')


def archive(sec):
    sec = rep(sec, SEARCH, SEARCH_PLANNED)
    sec = DOT.sub(r'\1', sec)
    return sec


for sid in ('s-x-archive-delete',):
    edit('G Archive: Planned search, no colour dot on a project head (ArchiveSection.tsx)', sid, archive)


# @@MORE@@

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-70s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 6 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
print('ALL', ' '.join(changed_all))
