#!/usr/bin/env python3
"""Engineer pass 18 (2026-11-19): run-failure red line, the found-not-fixed list of pass 15a, the Queue chip.
Compared with the real app (read only, orbyn-engineering origin/main c2ff39a7):
- web/src/features/thread/ThreadBanners.tsx  ThreadErrorBanner: the red line above the composer is the failure text, Retry (sends the last prompt) and a dismiss.
  No Resend exists anywhere in web/src or crates (git grep -i resend finds only the sign-up code resend), so Resend stays Planned.
- settings/sections/ArchiveSection.tsx (no search, a project head is the name only), SettingsScopeContext.tsx SCOPE_LINE_SECTIONS (Chat and Tools and connectors have no
  scope line), ChatSection.tsx, panels/diff/FileView.tsx (the file header has an Actions menu), settings/maintenance/Maintenance.tsx, settings/projects/Projects.tsx
  (no Skill library row), thread/composer/ComposerBar.tsx (the send button is named Queue while a run is in progress).

Idempotent: python3 kit/fix_engineer_found_18.py edits artifacts/engineer-designs.html in place; a second run changes nothing. Every edit is an asserted replacement
inside one section, so every byte outside the changed sections stays as it was.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}
PLANNED_PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'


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
    """Exact replacement, asserted. When one text contains the other, the longer is looked for first: a new text that grows the old one ("old. More.") must not be
    appended twice, and a new text that is cut from the old one ("Running · 0.42.1" inside "Running · 0.42.1 · port 7313") must not hide the old.
    Text that is already new is left alone; text that is neither old nor new stops the run."""
    if len(new) > len(old) and new in sec:
        return sec
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    if new == '' or new in sec:
        return sec
    sys.exit('neither old nor new text found: %r' % old[:80])


def srow(title, small, right, extra=''):
    return '<div class="srow"%s><div class="lab2"><b>%s</b>%s</div>%s</div>' % (
        extra, title, ('<small>%s</small>' % small) if small else '', right)


RED_LINK = '<span style="color:var(--red)">%s</span>'
SCOPE_LINE = '<div class="scope"><svg class="ic sm"><use href="#i-info"/></svg>Applies to this computer</div>'
SCOPE_BAR = re.compile(r'<div class="scopebar" style="position:relative;z-index:5">Applying settings for .*?</span></span></div>(?=<div class="tabs2")', re.S)


# ================================================================ A  the red line above the composer drops Retry for the two Resend failures
RED_LINE_OLD_TAIL = ' The red line above the composer is drawn in “Error with retry” and not repeated here.'


def red_line(message):
    """ThreadErrorBanner without Retry: the failure text and the dismiss. Cloned from the line of x-chat-error."""
    return ('<div style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;margin:0 28px 8px;max-width:660px">'
            '<svg class="ic sm" aria-hidden="true" style="flex:none;color:var(--red)"><use href="#i-alert"/></svg><span style="flex:1;min-width:0">%s</span>'
            '<span class="icb" role="button" aria-label="Dismiss error"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></div>' % message)


RESEND_TEXT = ('Built today: the red failed-run notice, and the red line above the composer with the failure text, Retry and a dismiss. Planned: Resend on the failed run '
               '(it sends the person’s last message again as a new run, and is disabled while it sends). Once Resend exists, the red line drops Retry for this failure, so Resend is '
               'the one action; the line keeps the failure text and its dismiss, and the frame draws it that way. The other failures keep Retry on the line (Error with retry), and '
               'a run that failed while preparing keeps only its Retry button on the run and gets no Resend and no red line.')
OLD_BUILT = ('Built: the red failed-run notice and the red line above the composer (Retry and a dismiss). '
             'Planned: Resend on the failed run (it sends the person’s last message again as a new run, and is disabled while it sends). '
             'A run that failed while preparing keeps only its Retry button and gets no Resend.')


def run_failure(message):
    def fn(sec):
        if 'aria-label="Dismiss error"' in sec:
            return sec
        sec = rep(sec, OLD_BUILT, RESEND_TEXT)
        sec = rep(sec, RED_LINE_OLD_TAIL, '')
        sec = rep(sec, '<div class="ecomp">', red_line(message) + '<div class="ecomp">')
        return sec
    return fn


NO_REPLY = 'No reply: the engine finished without answering. Send your message again.'
LOST = 'The engine lost this conversation.'
for sid in ('thread-run-no-reply', 'thread-run-no-reply-narrow'):
    edit('A red line above the composer drops Retry for No reply (ThreadBanners.tsx; Resend Planned)', sid, run_failure(NO_REPLY))
for sid in ('thread-run-session-lost', 'thread-run-session-lost-narrow'):
    edit('A red line above the composer drops Retry for lost conversation (ThreadBanners.tsx; Resend Planned)', sid, run_failure(LOST))


def x_chat_error(sec):
    return rep(sec, 'and a red line above the composer with Retry, which sends the last prompt again, and a dismiss.',
               'and a red line above the composer with Retry, which sends the last prompt again, and a dismiss. (No reply and a lost conversation are drawn in their own frames: once Resend exists they drop Retry from this line.)')


edit('A one-sentence pointer in Error with retry (its drawing is unchanged)', 'x-chat-error', x_chat_error)


# ================================================================ B1 s-archive: the search is Planned, a project head has no colour dot
SEARCH = '<div class="search" style="margin:4px 0 8px"><svg class="ic sm"><use href="#i-search"/></svg>Find an archived thread</div>'
SEARCH_PLANNED = ('<div class="search" style="margin:4px 0 8px"><svg class="ic sm"><use href="#i-search"/></svg>Find an archived thread'
                  '<span class="st planned" style="margin-left:auto"><i class="sd"></i>Planned</span></div>')
DOT = re.compile(r'(<div class="grp" style="padding:[^"]*;display:flex;align-items:center;gap:8px">)<span class="sw" style="background:[^"]*"></span>')


def archive(sec):
    sec = rep(sec, SEARCH, SEARCH_PLANNED)
    if len(DOT.findall(sec)) not in (0, 3):
        sys.exit('expected 3 colour dots in s-archive')
    sec = DOT.sub(r'\1', sec)
    sec = rep(sec, 'Build note: the search box is drawn but the app has no search here yet, so it stays hidden until it does.',
              'A project head is its name only, with no colour dot. The search box is Planned: the app has no search here yet, so the box carries a Planned pill.')
    return sec


edit('B s-archive: Planned search, no colour dot on a project head (ArchiveSection.tsx)', 's-archive', archive)


# ================================================================ B2 s-tools-claude: no "Applying settings for" bar on Tools and connectors
def tools_claude(sec):
    if 'class="scopebar"' in sec:
        sec, n = SCOPE_BAR.subn('', sec)
        if n != 1:
            sys.exit('scope bar found %d times' % n)
    return rep(sec, 'What each engine has available in the chosen project, grouped like the thread’s Tools tab.',
               'What each engine has available, grouped like the thread’s Tools tab. The page has no project or device bar: projects can differ, so what a project’s runs get is read when each run starts.')


edit('B s-tools-claude: no scope bar (SettingsScopeContext.tsx SCOPE_LINE_SECTIONS)', 's-tools-claude', tools_claude)


# ================================================================ B3 Chat has no "Applies to this computer" line
def chat_scope(sec):
    if SCOPE_LINE not in sec:
        return sec
    if sec.count(SCOPE_LINE) != 1:
        sys.exit('scope line count')
    return sec.replace(SCOPE_LINE, '')


for sid in ('s-x-chat-steer', 's-x-chat-shortcut'):
    edit('B Chat has no "Applies to this computer" line (ChatSection.tsx, SettingsPage.tsx)', sid, chat_scope)


# ================================================================ B4 changes-default, changes-narrow: the file header's Actions menu
FH_OLD = ('<span class="icb" role="button" aria-label="Open in editor" title="Open in editor"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg></span></div><div class="d2">')
FH_NEW = ('<span class="icb" role="button" aria-label="Open in editor" title="Open in editor"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg></span>'
          '<span class="icb" role="button" aria-haspopup="menu" aria-label="Actions for auth/redirect.ts" title="Actions for auth/redirect.ts"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></div><div class="d2">')


def changes_header(sec):
    return rep(sec, FH_OLD, FH_NEW)


for sid in ('changes-default', 'changes-narrow'):
    edit('B file header has the ⋯ Actions menu (FileView.tsx: Open in editor, Copy path)', sid, changes_header)


# ================================================================ B5 update, update-current: the Skills library is updated from Maintenance
def updates_text(sec):
    return rep(sec, 'Providers (agent CLIs) and Projects (the Skills library).', 'Providers (agent CLIs) and Maintenance (the Skills library).')


for sid in ('update', 'update-current'):
    edit('B update frames: the Skills library one-at-a-time update lives in Maintenance (Maintenance.tsx Library)', sid, updates_text)


# ================================================================ B6 Maintenance frames
DIAG_CARD_FACTS = (('Running · 0.42.1 · port 7313', 'Running · 0.42.1'), ('41 MB · 3 migrations applied', '41 MB'))
LAST_ACTION = '<div class="kv"><span>Last action</span><b>Restarted by you · 09:12</b></div>'
TBL_PROBLEMS = ('<div class="tbl" style="margin-top:6px"><div class="tr" style="grid-template-columns:90px minmax(0,1fr)"><span>09:41</span><span>Provider health check for Codex timed out after 10 s.</span></div>'
                '<div class="tr" style="grid-template-columns:90px minmax(0,1fr)"><span>Yesterday 22:03</span><span>Git fetch for orbyn-planner failed: network unreachable.</span></div></div>')
PROBLEMS_SHOW = srow('Recent problems', '2 in the last 24 hours', '<span class="ghost sm">Show</span>')
PROBLEMS_HIDE = srow('Recent problems', '2 in the last 24 hours', '<span class="ghost sm">Hide</span>')
GRP_PROC = '<div class="grp" style="padding:14px 0 4px">Processes</div>'
PROCESSES = GRP_PROC + srow('Codex', 'Running 1 h 12 min', RED_LINK % 'Stop') + srow('localhost:5173', 'Running 38 min', RED_LINK % 'Stop')
PROCESSES_NONE = GRP_PROC + '<div class="t3" style="font-size:12px;padding:6px 0">Nothing is running long.</div>'
OLD_PROC_FROM = '<div class="grp" style="padding:8px 0 4px">Processes</div>'


def diag_block(sec, new_tail):
    """The old order (Processes as a table, then Recent problems) becomes the app's: Recent problems, then Processes as rows."""
    if GRP_PROC in sec:
        return sec
    a = sec.index(OLD_PROC_FROM)
    marker = 'Git fetch for orbyn-planner failed: network unreachable.</span></div></div>'
    b = sec.index(marker) + len(marker)
    return sec[:a] + new_tail + sec[b:]


def maint_facts(sec, active_old=None, active_new=None):
    for old, new in DIAG_CARD_FACTS:
        sec = rep(sec, old, new)
    if active_old:
        sec = rep(sec, active_old, active_new)
    sec = rep(sec, LAST_ACTION, '')
    return sec


def maint_diagnostics(sec):
    sec = maint_facts(sec, '1 thread running · 1 waiting', '1 thread running')
    sec = diag_block(sec, PROBLEMS_HIDE + TBL_PROBLEMS + PROCESSES)
    sec = rep(sec, 'A look at the background service: whether it is running, what it is doing, the database and memory it uses, recent problems and the last thing it did. '
                   'Copy report is at the right of the card header and shows the toast “Report copied”. Repair database is a button in the card footer and asks again in a dialog. '
                   'Below the card, Processes lists the engines and dev servers the app started that have been running for more than 2 seconds (short commands such as git calls are left out); '
                   'each row has its own Stop, which asks first and uses the red button. The service can’t stop itself, so there is no service-wide stop.',
              'The Diagnostics group, top to bottom: the Orbyn service card with four facts (Service and its version, Active with the number of threads running, Database, Memory), '
              'Copy report at the right of the card header and Repair database in its footer; then Recent problems with Show or Hide (open here: the time, today by the clock and yesterday named, and the message); '
              'then Processes, one row per process that has been running for more than 2 seconds (short commands such as git calls are left out), with its running time and its own red Stop, which asks first. '
              'Copy report shows the toast “Report copied”. Repair database asks again in a dialog. A Last action row appears under Processes only after a Repair or a Stop has run, and says what happened. '
              'The service can’t stop itself, so there is no service-wide stop, no restart row and no port.')
    return sec


def maint_dialog(sec):
    sec = maint_facts(sec, '1 thread running · 1 waiting', '1 thread running')
    return diag_block(sec, PROBLEMS_SHOW + PROCESSES)


def maint_empty(sec):
    sec = maint_facts(sec, 'No thread running · 1 waiting', '0 threads running')
    sec = diag_block(sec, PROBLEMS_SHOW + PROCESSES_NONE)
    return sec


def maint_copied(sec):
    sec = rep(sec, 'Running · 0.42.1 · port 7313', 'Running · 0.42.1')
    full = ('<div class="kv"><span>Active</span><b>1 thread running</b></div><div class="kv"><span>Database</span><b>41 MB</b></div><div class="kv"><span>Memory</span><b>182 MB</b></div>'
            '<div style="display:flex;gap:8px;justify-content:flex-end;padding-top:8px;border-top:1px solid var(--line);margin-top:6px"><span class="ghost sm">Repair database</span></div></div><div class="toast')
    return rep(sec, '<div class="kv"><span>Active</span><b>1 thread running · 1 waiting</b></div></div><div class="toast', full)


edit('B s-x-maint-diagnostics: four facts, Recent problems then Processes as rows (Maintenance.tsx DiagnosticsGroup)', 's-x-maint-diagnostics', maint_diagnostics)
for sid in ('s-x-maint-repair-confirm', 's-x-maint-stop-confirm'):
    edit('B Maintenance dialogs follow the Diagnostics group of the app (DiagnosticsGroup)', sid, maint_dialog)
edit('B s-x-maint-processes-empty: 0 threads running, order of the app', 's-x-maint-processes-empty', maint_empty)
edit('B s-x-maint-diag-copied: the whole service card, no port', 's-x-maint-diag-copied', maint_copied)


def maint_states(sec):
    sec = rep(sec, 'If the service can’t be asked at all, the page says so and offers Check again; with no problems it says that instead of an empty list.',
              'If the service can’t be asked at all, the page says so in one red banner and shows nothing else (no Check again, no restart hint); with no problems it says that instead of an empty list.')
    sec = rep(sec, 'Can’t reach the Orbyn service, so there is nothing to show. It restarted once and stopped again.<br>'
                   '<span class="t3" style="font-size:12px">To restart the service, use the app’s menu: Orbyn › Restart service.</span></div><div class="end"><span class="btn">Check again</span></div>',
              'Can’t reach the Orbyn service, so there is nothing to show.</div>')
    sec = rep(sec, 'No problem was recorded in the last 24 hours.', 'Nothing went wrong in the last 24 hours.')
    return sec


edit('B s-x-maint-diag-states: the banner and the empty text as the app words them (DiagnosticsGroup)', 's-x-maint-diag-states', maint_states)


def otel_rows():
    out = ('<div class="grp" style="padding:18px 0 4px">OpenTelemetry export</div>'
           '<div class="srow" style="border-top:0"><div class="lab2"><small>Send traces, metrics, and logs to an OTLP HTTP receiver. Restart the server to apply. Environment variables override these settings.</small></div></div>')
    for name, sig, note, bad in (('Traces', 'traces', 'Reached, 200', False), ('Metrics', 'metrics', 'Couldn’t reach this address.', True), ('Logs', 'logs', '', False)):
        box = '<span class="tin mono" style="width:260px%s">http://localhost:4318/v1/%s</span>' % (';border-color:var(--red)' if bad else '', sig)
        out += srow(name, note, '<span style="display:flex;gap:8px;align-items:center">%s<span class="ghost sm">Test</span></span>' % box)
    out += ('<div style="display:flex;align-items:center;gap:8px;padding:8px 0"><span class="t3" style="flex:1;font-size:12px"></span>'
            '<span class="ghost sm dis" aria-disabled="true">Discard</span><span class="ghost sm dis" aria-disabled="true">Save</span></div>')
    return out


def maint_otel(sec):
    if 'Send traces, metrics, and logs' in sec:
        return sec
    a = sec.index('<div class="grp" style="padding:18px 0 4px">OpenTelemetry export</div>')
    end = 'style="width:300px">http://localhost:4318/v1/logs</span></div>'
    b = sec.index(end) + len(end)
    sec = sec[:a] + otel_rows() + sec[b:]
    return rep(sec, 'Send traces, metrics or logs to your own collector. Each signal has its own switch and endpoint; a signal that is off keeps its endpoint but sends nothing. Orbyn exports nothing until a signal is on.',
               'Send traces, metrics and logs to an OTLP HTTP receiver. Each signal is an endpoint with a Test button, which answers under the name (“Reached, 200”, or “Couldn’t reach this address.” with a red box); '
               'there are no on or off switches, and an empty endpoint means that signal is not exported. Discard and Save stay disabled until an endpoint changes; Save says “Saved. Restart the server to apply.” '
               'Environment variables override these settings. Drawn: Traces reached, Metrics not reachable, Logs not tested.')


edit('B s-x-maint-otel: an endpoint and a Test button per signal, Discard and Save (Maintenance.tsx TelemetryForm)', 's-x-maint-otel', maint_otel)


# ================================================================ B7 s-x-projects-general, s-x-projects-remove: no Skill library row
SKILL_ROW = ('<div class="srow"><div class="lab2"><b>Skill library</b><small>Skills this project can use</small></div><span class="sel">Orbyn skills · 39'
             '<svg class="ic sm"><use href="#i-down"/></svg></span></div>')


def projects_skill(sec):
    sec = rep(sec, SKILL_ROW, '')
    sec = rep(sec, 'Fallback model, Skill library, then the Danger group with Remove project.', 'Fallback model, then the Danger group with Remove project. The Skills library is not a Projects row: it is on Maintenance.')
    return sec


def projects_remove(sec):
    sec = rep(sec, SKILL_ROW, '')
    return sec


edit('B s-x-projects-general: no Skill library row (Projects.tsx)', 's-x-projects-general', projects_skill)
edit('B s-x-projects-remove: no Skill library row (Projects.tsx)', 's-x-projects-remove', projects_remove)


# ================================================================ B8 device-booting: the device is not ready, so the thread has no screenshot or tap yet
DEV_STEPS_OLD = ('<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-phone"/></svg>Opened <span class="t2">iPhone 16 · iOS 18.2</span></div>'
                 '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Took a screenshot of the device</div>'
                 '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-cursor"/></svg>Tapped <span class="t2">Email</span></div></div>'
                 '<div class="say">The keyboard covers the Sign in button on this screen size. I will scroll the form up when the keyboard opens.</div>')
DEV_STEPS_NEW = ('<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-phone"/></svg>Opening <span class="t2">iPhone 16 · iOS 18.2</span>'
                 '<i class="spin" aria-label="Working"></i></div></div>')


def device_booting(sec):
    sec = rep(sec, DEV_STEPS_OLD, DEV_STEPS_NEW)
    return rep(sec, 'The Device tab is Planned: the app has no device panel yet (H20 to H27 and H31 are open).',
               'The thread shows only the step that has started (Opening the device, with a spinner): its screenshots and taps come after the device is ready. '
               'The Device tab is Planned: the app has no device panel yet (H20 to H27 and H31 are open).')


edit('B device-booting: the thread shows only Opening while the device starts', 'device-booting', device_booting)


# ================================================================ C hunk-send-chip: the composer of a thread whose run is in progress sends as Queue
def hunk_queue(sec):
    sec = rep(sec, '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>', '<span class="send" role="button" aria-label="Queue"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>')
    return rep(sec, 'The person types the question and sends; nothing is sent before that.',
               'The person types the question and sends; nothing is sent before that. The thread has a run in progress (Running), so the send button is named Queue: the question waits and goes out when the run ends (ComposerBar.tsx).')


edit('C hunk-send-chip: the send button is Queue on a thread with a run in progress (ComposerBar.tsx)', 'hunk-send-chip', hunk_queue)


# ================================================================ done
if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-110s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 6 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
print('ALL', ' '.join(changed_all))
if '--ids' in sys.argv:
    json.dump(changed_all, open(os.path.join(ROOT, 'audit', 'fix-pr-ids-18.json'), 'w'), indent=1)
