#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 6: the first 45 of the 55 frames that PR #252 left open
(shell-*, panel-*, review-comments-*, tools-*, summary-crew-*, tasklist-*, thread-details-*, runpage-*, redact-*, profile-*,
provider-picker*, startup-*, spec-native-*, quit*, welcome). Compared with the real app (orbyn-dev/orbyn-engineering main
7ae22190, read only: web/src, desktop/loader, desktop/src-tauri, crates/orbyn-core/src/host, docs). Fixes:
  - claims we cannot back and absolute never / nothing / only / always sentences reworded
  - real differences from the code: the Activity rows, the startup mark, the Side chat header, the engine picker's search
    and chips, the Tasks row's name, the Dock badge and native menu items, the welcome steps, the quit note
  - what the code lacks carries a small Planned pill on that element; terminal-block frames carry After the beta
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group6_pass.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')

IDS = ['shell-console', 'shell-ledger',
       'panel-empty', 'panel-tabs-drag', 'panel-activity', 'panel-side',
       'review-comments-drafts', 'review-comments-mixed', 'review-comments-pr', 'review-comments-narrow',
       'tools-not-reported', 'tools-error',
       'summary-crew-running', 'summary-crew-failed', 'summary-crew-stale', 'summary-crew-empty', 'summary-crew-narrow',
       'tasklist-row', 'tasklist-expanded', 'tasklist-subagent', 'tasklist-failed', 'tasklist-none',
       'thread-details-ledger', 'thread-details-reading',
       'runpage-none', 'runpage-other-device', 'runpage-loading', 'runpage-static',
       'redact-off-indicator', 'redact-block', 'redact-revealed', 'redact-ledger',
       'profile-narrow', 'profile-picker-composer',
       'provider-picker', 'provider-picker-narrow',
       'startup-starting', 'startup-restarting', 'startup-failed', 'startup-failed-other',
       'spec-native-dock', 'spec-native-menus',
       'quit', 'quit-twice', 'welcome']
src = open(PATH, encoding='utf-8').read()

SUMMARY = IDS[12:17]
TASKLIST = IDS[17:22]
PLANNED = '<span class="st planned" style="margin-left:6px">Planned</span>'
TRUST = 'sits next to the Preview label: Orbyn keeps the answer key out of the worker’s tools, and that is all Preview promises.'
TRUST_NEW = 'sits next to the Preview label: Orbyn keeps the answer key out of the worker’s tools; that is what Preview claims.'

MARK = ('<svg viewBox="0 0 512 512" width="64" height="64" aria-hidden="true" style="color:var(--t3);flex:none">'
        '<circle cx="256" cy="256" r="124.5" fill="none" stroke="currentColor" stroke-width="29"/>'
        '<polyline points="202,204 262,254 202,304" fill="none" stroke="currentColor" stroke-width="29" stroke-linecap="round" stroke-linejoin="round"/>'
        '<line x1="286" y1="304" x2="322" y2="304" stroke="currentColor" stroke-width="29" stroke-linecap="round"/>'
        '<circle cx="344.03" cy="167.97" r="31" fill="var(--blue-solid)"/></svg>')


def row(time, label, detail=None, tone=None):
    color = ';color:var(--amber-text)' if tone == 'amber' else ''
    d = '<span class="t3">%s</span>' % detail if detail else ''
    return ('<div style="display:flex;gap:12px;padding:6px 12px;border-bottom:1px solid var(--line2);font-size:12.5px">'
            '<span class="t3" style="flex:none;font-variant-numeric:tabular-nums">%s</span>'
            '<div style="display:flex;flex-direction:column;min-width:0"><b style="font-weight:500%s">%s</b>%s</div></div>' % (time, color, label, d))


# The Activity panel lists the thread's timeline, newest first: the clock time, a label and an optional detail line.
ACTIVITY_ROWS = ''.join([
    row('14:02:41', 'Approval requested', 'Run git push origin fix/login', 'amber'),
    row('14:02:36', 'Tool: Run'),
    row('14:02:12', 'Files changed', '1 file'),
    row('14:02:12', 'Tool: Edit'),
    row('14:01:58', 'Tool: Run'),
    row('14:01:57', 'Files changed', '1 file'),
    row('14:01:57', 'Tool: Edit'),
    row('14:01:21', 'Tool: Search'),
    row('14:01:20', 'Tool: Read'),
    row('14:01:20', 'Tool: Read'),
])
ACT_START = '<div class="file" style="height:32px">'
ACT_END = '</div></aside>'

SIDE_HEAD = ('<div style="display:flex;align-items:center;gap:6px;padding:8px 12px;border-bottom:1px solid var(--line2)">'
             '<span class="ghost" style="height:26px;padding:0 10px;font-size:12px;opacity:.55" title="Available when the thread is idle">Bring back</span>'
             '<span class="ghost" style="height:26px;padding:0 10px;font-size:12px">Delete</span>'
             '<span class="icb" role="button" aria-label="Close Side chat" style="margin-left:auto"><svg class="ic sm"><use href="#i-x"/></svg></span></div>')

# (sections, old, new, exact number of sections where it must apply)
RULES = [
    # shell-*
    (['shell-console'], 'opened from +: Changes, Browser, Activity, Side chat, Review, Tools and Crew views.',
     'opened from +: Changes, Browser, Activity, Side chat and Tools. Review and Crew tabs are Planned.', 1),
    (['shell-console'], 'Agent steps read as a short trail; whatever needs you is the only amber on screen.',
     'Agent steps read as a short trail; amber marks whatever needs you.', 1),
    (['shell-ledger'], 'is hidden when the row is too narrow for both, never moved to a second line;',
     'is hidden when the row is too narrow for both, not moved to a second line;', 1),
    # panel-*
    (['panel-empty'], 'Opening it shows only the + button and an empty state with the three most used choices; nothing is open until the person picks it.',
     'Opening it shows the + button and an empty state with the three most used choices (Changes, Browser and Tools); no tab is open until the person picks one.', 1),
    (['panel-tabs-drag'], '“Reset tab order” in the + menu appears only after it has been changed.',
     '“Reset tab order” in the + menu appears when the order has been changed.', 1),
    (['panel-activity'], 'Every tool call in order with its time, so a long turn can be audited. A failed call is red; the one waiting on you is amber.',
     'The thread’s activity, newest first, each entry with its clock time: tool calls, files changed, approvals and plan updates. All, Commands and Edits filter it; the line beside them counts the calls and the time from the first to the last. A run that failed is red; an approval waiting on you is amber. Entries have no per-call duration or path.', 1),
    (['panel-side'], 'A quick question beside the thread that doesn’t interrupt the agent or join its history.',
     'A quick question beside the thread. A side chat is its own thread with its own composer; Bring back sends it to the thread’s next message and is available when the thread is idle (it is dimmed here because the thread is working), Delete removes it.', 1),
    (['panel-side'], '<span class="phd">Ask on the side</span>', '<span class="phd">Ask anything, @ to add files, / for commands</span>', 1),
    # review-comments-*: the tab and the list are not in the code (line comments reach the composer as context)
    (['review-comments-drafts'], 'Here two drafts wait: nothing reaches the agent until Send all to engine.',
     'Here two drafts wait; the agent gets them when Send all to engine is pressed. The tab is Planned.', 1),
    (['review-comments-mixed'], 'A comment turned into a Crew brief or finding shows that link but stays owned by Flow.',
     'A comment turned into a Crew brief or finding shows that link but stays owned by Flow. The tab is Planned.', 1),
    (['review-comments-pr'], 'They are read here and answered on the forge.', 'They are read here and answered on the forge. The tab is Planned.', 1),
    (['review-comments-narrow'], 'and Send all to engine moves to its own row.', 'and Send all to engine moves to its own row. The tab is Planned.', 1),
    # tools-*: both frames match the code's Tools tab; absolute sentences reworded
    (['tools-not-reported'], 'The Details popover’s Tools row says the same words, and the two never disagree.',
     'The Details popover’s Tools row says the same words.', 1),
    (['tools-error'], 'It never appears together with “Not reported”: the Details popover’s Tools row says “Couldn’t read” in the same words. When an earlier list exists it stays below, dimmed, with its time, so nothing the person knew disappears.',
     'It does not appear together with “Not reported”: the Details popover’s Tools row says “Couldn’t read” in the same words. When an earlier list exists it stays below, dimmed, with its time, so the person still sees the earlier list.', 1),
    # summary-crew-*: Planned (the thread's crew card is not in the code); trust line sentence; Crew rules
    ([i for i in SUMMARY if i != 'summary-crew-empty'], TRUST, TRUST_NEW, 4),
    (['summary-crew-running'], 'because Orbyn can only reach them between turns;', 'because Orbyn reaches them between turns;', 1),
    (['summary-crew-failed'], 'A failed task is counted as failed, never as done:', 'A failed task is counted as failed, not as done:', 1),
    (['summary-crew-failed'], 'Red is used for the failed row only.', 'Red marks the failed row.', 1),
    (['summary-crew-stale'], 'At 15 minutes the task moves to Needs you as “May be stuck” with Nudge, Cancel and Reassign, and the card counts it as waiting for you, not as done.',
     'At 15 minutes the task moves to Needs you as “May be stuck”, and the card counts it as waiting for you, not as done. Cancel is a beta action; Reassign is After the beta.', 1),
    (SUMMARY, '<b>Crew summary</b><span class="st beta">Preview</span>', '<b>Crew summary</b><span class="st beta">Preview</span>' + PLANNED, 5),
    # tasklist-*: the code shows the tasks in the plan checklist, whose row reads "Updated plan · N of M done"
    (['tasklist-row'], 'the thread shows one Tasks row in the same place as the plan checklist: a count, then each task with its state. It appears only when the engine uses these tools; Orbyn sets no flag and nothing is drawn for an engine that does not.',
     'the tasks show in the plan checklist: one row, “Updated plan · 2 of 5 done”, closed until it is opened, then each task with its state. It appears when the engine uses these tools; Orbyn sets no flag, and an engine that does not use them gets no row.', 1),
    (['tasklist-expanded'], 'When every task is done the row collapses to one line, “Tasks · 5 of 5 done”, and opens on click. Struck-through text and a check mark show finished tasks; nothing is amber.',
     'When every task is done the row reads “Updated plan · 5 of 5 done” and opens on click; it is drawn open here. A check mark shows a finished task; no row is amber.', 1),
    (['tasklist-subagent'], '<i class="sd"></i>Subagent: explorer</span>', '<i class="sd"></i>Subagent: explorer</span>' + PLANNED, 1),
    (['summary-crew-running'], 'the count reads “2 of 4 tasks done so far”.', 'the count reads “0 of 4 tasks passed so far”.', 1),
    (['tasklist-subagent'], 'A subagent’s tasks show under its own heading in the row, with its name; the driver reports them with a parent id when it has one.',
     'A subagent’s tasks would show under its own heading in the row, with its name (the heading is Planned: the code does not show it, and nested subagent tasks are not established); the driver reports them with a parent id when it has one.', 1),
    ([i for i in TASKLIST if i != 'tasklist-none'], '<b>Tasks</b>', '<b>Updated plan</b>', 4),
    # runpage-*: no Run tab and no run page in the code
    (['runpage-none'], 'has no Run tab at all: there is no run page to show, and the tab bar is the one it already had.',
     'has no Run tab: there is no run page to show, and the tab bar is the one it already had. The Run tab is Planned.', 1),
    (['runpage-other-device'], 'The Run tab is there because Orbyn made this pull request',
     'The Run tab is Planned. It is there because Orbyn made this pull request', 1),
    (['runpage-other-device'], 'The ledger never syncs, so this device has no link to it.', 'The ledger does not sync, so this device has no link to it.', 1),
    (['runpage-loading'], 'and nothing before that so a quick read doesn’t flash. Labels that are always the same stay;',
     'and no page is drawn before that, so a quick read doesn’t flash. Labels that do not change stay;', 1),
    (['runpage-loading', 'runpage-static'], TRUST, TRUST_NEW, 2),
    (['runpage-static'], 'It is plain content with no scripts and no account needed to read it. Only the sections chosen when it was saved are in it.',
     'It is planned as plain content that needs no account to read. The sections chosen when it was saved are in it. The page is Planned: no run page is built yet.', 1),
    (['runpage-static'], 'Only confirmed findings block.', 'Confirmed findings block.', 1),
    (['runpage-static'], '<h1>Login redirect crew <span class="st ok"><i class="sd"></i>Passed</span></h1>',
     '<h1>Login redirect crew <span class="st ok"><i class="sd"></i>Passed</span>' + PLANNED + '</h1>', 1),
    # redact-*: terminal blocks and what agents read are not applied yet in the code; only the Crew ledger hides values today
    (['redact-off-indicator'], 'but the person should always be able to see that agents in this thread read secrets as they are. Clicking it opens Settings › Secrets.',
     'but the person can see that agents in this thread read secrets as they are. Clicking it opens Settings › Secrets. The chip is Planned: the code applies no hiding to what agents read yet, so there is nothing to switch off.', 1),
    (['redact-off-indicator'], 'Redaction off</span>', 'Redaction off</span>' + PLANNED, 1),
    (['redact-block', 'redact-revealed', 'redact-ledger'], 'One end-to-end test still expects the old page; I have not changed it yet.',
     'One test still expects the old page; I have not changed it yet.', 3),
    (['redact-block'], 'Hidden values are never written to the thread, the Crew ledger or anything an agent reads. Reveal here shows them on this screen only (next frame). This is W4.',
     'In the code the Crew ledger and Crew objects already block every recognised format; hiding in terminal blocks and in what agents read is not applied yet. Reveal here shows them on this screen only (next frame). This is W4.', 1),
    (['redact-revealed'], 'It is not sent to any engine and not written to the ledger.', 'It is not sent to an engine and not written to the ledger.', 1),
    (['redact-ledger'], 'It never holds a secret: a value is masked before an entry is written,',
     'Crew blocks every recognised format, so a recognised secret cannot be stored in the ledger or in a Crew object: a value is masked before an entry is written,', 1),
    (['redact-ledger'], 'Shown here as ledger rows in the Activity tab;', 'Shown here as ledger rows in the Activity tab (the Activity tab in the code lists the thread’s timeline, so the ledger rows are Planned);', 1),
    (['redact-ledger'], '<span class="t3" style="margin-left:8px">Crew ledger</span>', '<span class="t3" style="margin-left:8px">Crew ledger</span>' + PLANNED, 1),
    # profile-*: no profile table, no picker and no Manage profiles in the code (W8)
    (['profile-narrow'], 'with the menu at the right.', 'with the menu at the right. Profiles are Planned.', 1),
    (['profile-narrow'], '<div class="grp" style="padding:18px 0 4px">Execution profiles</div>',
     '<div class="grp" style="padding:18px 0 4px">Execution profiles' + PLANNED + '</div>', 1),
    (['profile-picker-composer'], '<span class="pd-pt">Manage profiles…</span>', '<span class="pd-pt">Manage profiles…' + PLANNED + '</span>', 1),
    (['profile-picker-composer'], 'A thread without a profile shows “No profile”.', 'A thread without a profile shows “No profile”. The picker and profiles are Planned.', 1),
    # provider-picker: the code's picker is the model picker: "Search models", an engine chip row, models grouped by engine
    (['provider-picker', 'provider-picker-narrow'], '<span>Search engines and models</span></div><div class="mpl top"',
     '<span>Search models</span>' + PLANNED + '</div><div class="mpc" role="tablist" aria-label="Provider"><span class="mc on" role="tab">All</span><span class="mc" role="tab">Claude Code</span><span class="mc" role="tab">Codex</span><span class="mc" role="tab">OpenCode</span><span class="mc" role="tab">Grok</span><span class="mc" role="tab">Cursor</span></div><div class="mpl top"', 2),
    (['provider-picker'], 'The picker lists the engines that can run a turn. A state shows beside the engine, in the same words as Settings: Not verified, Unmanaged, Preview. Signed-out engines are listed but cannot be chosen until signed in, and say why. Engines that are not found, cannot start or are not built do not appear.',
     'The picker is the model picker: a search field, an engine chip row and the models grouped by engine. The state words under each model (Ready, Signed out, Not verified, Unmanaged, Preview) are Planned, shown in the same words as Settings; the code names an Unmanaged engine in its chip’s label only. Which engines are listed is not confirmed in the code.', 1),
    (['provider-picker-narrow'], 'the Preview, Not verified and Unmanaged labels wrap and are not truncated.', 'the Preview, Not verified and Unmanaged labels wrap under the name; the long note on the last row is cut off at the bottom of the scrolling list.', 1),
    # spec-native-*
    (['spec-native-dock'], 'A number only, up to 99; 100 or more shows “99+”.', 'The count as a number. A cap at 99 (“99+”) is proposed; the code has none.', 1),
    (['spec-native-dock'], 'Windows shows an overlay count on the taskbar icon; Linux shows none.',
     'Windows has no badge count; its tray tooltip says it instead. Linux is not covered.', 1),
    (['spec-native-menus'], 'Orbyn’s own commands stay in the app; these are the platform’s.',
     'Most of Orbyn’s commands stay in the app; the menus also carry New Thread, Toggle Sidebar and Command Palette.', 1),
    (['spec-native-menus'], 'View · Developer Tools', 'View · Toggle Developer Tools', 1),
    (['spec-native-menus'], 'Edit · Paste as Plain Text', 'Edit · Paste as Text', 1),
    (['spec-native-menus'], 'Paste without formatting.', 'Paste the text without its formatting.', 1),
    (['spec-native-menus'], 'File · Settings, Close Window', 'File · New Thread, Close Window', 1),
    (['spec-native-menus'], 'Open Settings; close the window without quitting.',
     'Start a thread; close the window without quitting. On macOS Settings is in the Orbyn Engineering menu.', 1),
    # quit*
    (['quit'], 'With agents working, quitting follows the Quit confirmation setting (Settings › General). Hold ⌘Q, drawn here, shows this dialog with a meter that fills while ⌘Q is held. Press ⌘Q twice shows the next frame after the first press. Quit at once shows no dialog and quits immediately. The Quit menu item always quits.',
     'In the macOS desktop app ⌘Q follows the Quit confirmation setting (Settings › General); Quit at once is the default. Hold ⌘Q, drawn here, shows this dialog with a meter that fills while ⌘Q is held; it says how many agents are working when some are. Press ⌘Q twice shows the next frame after the first press. Quit at once shows no dialog and quits immediately. The Quit menu item quits at once.', 1),
    (['quit-twice'], 'Nothing fills, because nothing is held. In Hold ⌘Q mode a second press does nothing, which is why the other frame says to keep holding.',
     'No meter fills, because the key is not held. In Hold ⌘Q mode a second press starts the hold again and does not quit, which is why the other frame says to keep holding.', 1),
    # welcome: the code's overview steps
    (['welcome'], 'Three short steps on first launch, each skippable: Agents, Add a project and Agent history. The skills library is built in: there is nothing to install.',
     'The first screen of the welcome steps on an empty home, with Skip for now and Start. The three steps are Connect an agent, Add a project and Choose how agents ask. The skills library line shows when the library is confirmed.', 1),
    (['welcome'], '<small>Step 1</small><b style="font-size:15px">Check your agents</b><span class="t3" style="font-size:12px">What each one still needs</span>',
     '<small>Step 1</small><b style="font-size:15px">Connect an agent</b><span class="t3" style="font-size:12px">Claude Code, Codex or any ACP agent</span>', 1),
    (['welcome'], '<b style="font-size:15px">Import agent history</b><span class="t3" style="font-size:12px">Bring in past Claude Code and Codex sessions</span>',
     '<b style="font-size:15px">Choose how agents ask</b><span class="t3" style="font-size:12px">Supervised, Auto-accept edits, Auto or Full access</span>', 1),
]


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


for ids, old, new, expect in RULES:
    if expect == 0:
        continue  # optional rule (text may not exist)
    hit = 0
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        if old in sec and not (old in new and new in sec):
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
        elif new in sec:
            hit += 1  # already applied
    if hit != expect:
        sys.exit('rule %r applies to %d sections, expected %d' % (old[:60], hit, expect))

# ---- structural edits ----


def activity(sec):
    if ACTIVITY_ROWS in sec:
        return sec
    i = sec.index(ACT_START)
    j = sec.index(ACT_END, i)
    sec = sec[:i] + ACTIVITY_ROWS + sec[j:]
    old = '<span class="t3" style="margin-left:auto;font-size:12px">8 calls · 1m 16s</span>'
    if old not in sec:
        sys.exit('activity summary not found')
    return sec.replace(old, '<span class="t3" style="margin-left:auto;font-size:12px">7 calls · 1m 16s</span>')


edit('panel-activity', activity)


def side(sec):
    if SIDE_HEAD in sec:
        return sec
    key = '<div class="pbody"><div class="tl" style="padding:12px 14px">'
    if sec.count(key) != 1:
        sys.exit('side chat body not found')
    return sec.replace(key, '<div class="pbody">' + SIDE_HEAD + '<div class="tl" style="padding:12px 14px">')


edit('panel-side', side)


def run_tab(sec):
    old = '<span class="tab2 on">Run</span>'
    if old in sec:
        return sec.replace(old, '<span class="tab2 on">Run' + PLANNED + '</span>')
    return sec


edit('runpage-other-device', run_tab)
edit('runpage-loading', run_tab)


def e2e(sec):
    return sec.replace('e2e (macOS)', 'browser (macOS)').replace('pnpm test:e2e --project=macos', 'pnpm test:browser --project=macos')


edit('runpage-static', e2e)


# review-comments: the panel title carries Planned
def review(sec):
    old = '<b>Review and comments</b><span class="pha">'
    if old in sec:
        return sec.replace(old, '<b>Review and comments</b>' + PLANNED + '<span class="pha">')
    return sec


for sid in IDS[6:10]:
    edit(sid, review)


# startup: the code draws the mark (no spinner); "Starting Orbyn…" is read by a screen reader only
def starting(sec):
    if MARK in sec:
        return sec
    sec = sec.replace('<i class="spin" style="width:22px;height:22px"></i><b style="font-weight:500;font-size:18px;color:var(--t1)">Starting Orbyn…</b>',
                      MARK + '<span style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap">Starting Orbyn…</span>')
    sec = sec.replace('so this is a plain window with a still ring (a still ring with reduced motion).',
                      'so this is a plain window with the Orbyn mark. The mark is the only thing on screen; the words “Starting Orbyn…” are read by a screen reader and are not drawn.')
    return sec


def restarting(sec):
    if MARK in sec:
        return sec
    return sec.replace('<i class="spin" style="width:22px;height:22px"></i>', MARK)


edit('startup-starting', starting)
edit('startup-restarting', restarting)
edit('startup-restarting', lambda sec: sec.replace('The window shows this until the service answers, then opens the app where it was.',
                                                   'The window shows the mark and these two lines until the service answers, then opens the app where it was.'))
for sid in ('startup-failed', 'startup-failed-other'):
    edit(sid, lambda sec: sec.replace('Show log opens the service log, Try again starts it once more, Quit closes the app.',
                                      'The mark is hidden here. Show log opens the service log, Try again starts it once more, Quit closes the app.')
         if 'The mark is hidden here.' not in sec else sec)

# terminal-block frames: the interactive shell is After the beta
LABEL = '<span class="sbb-label">After the beta</span>'
for sid in ('redact-block', 'redact-revealed'):
    def lab(sec):
        if LABEL in sec:
            return sec
        i = sec.index('</h2>')
        return sec[:i] + LABEL + sec[i:]
    edit(sid, lab)

# every replacement must have landed
for ids, old, new, expect in RULES:
    if expect == 0:
        continue
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        if (old in sec and old not in new) or new not in sec:
            sys.exit('rule %r not applied in %s' % (old[:60], sid))

open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d frames checked' % len(IDS))
