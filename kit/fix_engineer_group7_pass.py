#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 7: the frames still counted left after PR #258 (status-counts method),
account-family frames excluded:
  - the 9 ids #258 left open: plan, subagents, pulls, pull-detail, task-new, scopes-narrow, x-browser-console, toasts, phone
  - the 23 input-* and attention-* frames (target-design terminal frames; #243 labelled them After the beta)
  - 7 explorer-* frames not compared in #247 (explorer-default, -conflict-states, -readonly-locked, -truncated, -non-git,
    -no-thread) and explorer-threads-files-pair (description-only edit in #249)
Compared with the real app (orbyn-dev/orbyn-engineering main 91801fda, read only: web/src/features/{thread,pulls,settings,
platform,panels,workspace/explorer}, web/src/product/ui/Toasts.tsx, web/src/app/shell/notifications.tsx, docs/crew.md,
docs/crew/beta-rows.md, docs/design-inventory.md). Fixes:
  - real differences: the Plan card and its bar, subagent chips and the queue row, the pull list and pull page, the
    scheduled task form, toast words, the Missing-worktree panel
  - what the code lacks carries a small Planned pill on that element; account and terminal-agent frames carry After the beta
  - absolute never / nothing / only / always sentences reworded
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group7_pass.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

PLANNED = '<span class="st planned" style="margin-left:6px">Planned</span>'
AFTER = '<span class="sbb-label">After the beta</span>'
IC = 'class="ic sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
STEER_ICON = '<svg %s><path d="M15 10l5 5-5 5"/><path d="M4 4v7a4 4 0 0 0 4 4h12"/></svg>' % IC
SEND_ICON = ('<svg %s><path d="M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z"/>'
             '<path d="m21.854 2.147-10.94 10.939"/></svg>') % IC
PLACEHOLDER = 'Ask anything, @ to add files, / for commands'


def span(sid):
    m = re.search(r'<section id="%s"[^>]*>.*?</section>' % re.escape(sid), src, re.S)
    if not m:
        sys.exit('missing section ' + sid)
    return m.start(), m.end()


def edit(sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]


def sub1(sec, old, new, what=''):
    """Replace one exact string; a second run finds the new text and skips."""
    if new in sec:
        return sec
    if sec.count(old) != 1:
        sys.exit('expected exactly one %r in section (%s), found %d' % (old[:70], what, sec.count(old)))
    return sec.replace(old, new)


def label(sec):
    if AFTER in sec:
        return sec
    i = sec.index('</h2>')
    return sec[:i] + AFTER + sec[i:]


# ----------------------------------------------------------------------------------------------------------------
# plan: the Plan card (pill, title, actions menu) in the thread; the Plan ready bar above the composer
def plan(sec):
    sec = sub1(sec, 'In plan mode the agent proposes before it edits. Approve and start lets it go ahead; Suggest changes puts the cursor in the composer to reply.',
               'In plan mode the agent proposes before it edits. The plan shows in the thread as a Plan card: a Plan label, its title and a ⋯ menu to copy it, download it as markdown or save it to the workspace; a long plan starts clipped with Expand plan. When the turn ends, a bar above the composer says Plan ready. Approve and start turns plan mode off and asks the agent to implement the plan; Suggest changes puts the cursor in the composer to reply.', 'plan p')
    sec = sub1(sec, '<div class="say">Here is how I would do it. Nothing is changed yet.</div>', '<div class="say">Here is how I would do it. No files are changed yet.</div>', 'plan say')
    sec = sub1(sec, '<b style="font-weight:500">Plan · Project icon picker</b><span class="t3" style="font-size:12px;margin-left:auto">5 steps · proposed</span>',
               '<span class="pillx">Plan</span><b style="font-weight:500">Project icon picker</b><span class="icb" role="button" aria-label="Plan actions" style="margin-left:auto"><svg class="ic sm"><use href="#i-more"/></svg></span>', 'plan head')
    bar = ('<div style="margin:0 28px 8px;max-width:660px;display:flex;align-items:center;gap:10px;padding:8px 12px;border:1px solid var(--amber-line);border-radius:12px;'
           'background:var(--amber-bg);font-size:13px;flex:none"><b style="font-weight:500;color:var(--amber-text)">Plan ready</b>'
           '<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Project icon picker</span>'
           '<span class="ghost">Suggest changes</span><span class="btn">Approve and start</span></div>')
    btns = '<div style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost">Suggest changes</span><span class="btn">Approve and start</span></div></div></div></div><div class="ecomp">'
    if bar not in sec:
        sec = sub1(sec, btns, '</div></div></div>' + bar + '<div class="ecomp">', 'plan bar')
    sec = sub1(sec, '<span class="phd">Suggest a change to the plan</span>', '<span class="phd">%s</span>' % PLACEHOLDER, 'plan placeholder')
    return sec


edit('plan', plan)


# ----------------------------------------------------------------------------------------------------------------
# subagents: chips are name + the engine's status word; the queue row has four actions; with text in the field the button is Queue
def subagents(sec):
    sec = sub1(sec, 'While a turn runs, subagents show as status chips above the composer, a message can be queued for the end of the turn, and Steer sends one now. The stop button ends the turn.',
               'While a turn runs, each subagent the engine reports is a chip above the composer: a spinner, a check or an x, its name and the engine’s status word. A message typed meanwhile is queued for the end of the turn; Enter queues it and ⌘↵ steers the running turn (Settings › Chat › While a turn runs, Enter swaps the two). A queued row can be steered into the running turn, edited, sent now or removed. With the field empty the stop button ends the turn; with text in it the button queues the message. The key hint under the field is Planned.', 'sub p')
    sec = sub1(sec, '<div class="step"><svg class="ic sm"><use href="#i-sparkle"/></svg>Started 3 subagents</div>',
               ''.join('<div class="step"><svg class="ic sm"><use href="#i-sparkle"/></svg>Subagent <span class="t2">%s</span></div>' % n for n in ('Explore', 'Test runner', 'Review')), 'sub steps')
    sec = sub1(sec, '<i class="spin" aria-label="Working"></i>Explore · reading auth/</span>', '<i class="spin" aria-label="Working"></i>Explore <span class="t3">running</span></span>', 'chip1')
    sec = sub1(sec, '<i class="spin" aria-label="Working"></i>Test runner · npm test</span>', '<i class="spin" aria-label="Working"></i>Test runner <span class="t3">running</span></span>', 'chip2')
    sec = sub1(sec, '<svg class="ic sm"><use href="#i-check"/></svg>Review · 2 notes</span>', '<svg class="ic sm"><use href="#i-check"/></svg>Review <span class="t3">completed</span></span>', 'chip3')
    old = '<span class="icb"><svg class="ic sm"><use href="#i-edit"/></svg></span><span class="icb"><svg class="ic sm"><use href="#i-x"/></svg></span></div><div class="ecomp">'
    new = ('<span class="icb" role="button" aria-label="Add to the running turn">%s</span><span class="icb" role="button" aria-label="Edit"><svg class="ic sm"><use href="#i-edit"/></svg></span>'
           '<span class="icb" role="button" aria-label="Send now">%s</span><span class="icb" role="button" aria-label="Remove"><svg class="ic sm"><use href="#i-x"/></svg></span></div><div class="ecomp">') % (STEER_ICON, SEND_ICON)
    sec = sub1(sec, old, new, 'queue row')
    sec = sub1(sec, '<span class="send"><svg class="ic"><use href="#i-stop"/></svg></span></div><span class="t3" style="font-size:11.5px;position:absolute;right:56px;bottom:14px">⌘↵ Steer · ↵ Queue</span>',
               '<span class="send" aria-label="Queue"><svg class="ic"><use href="#i-up"/></svg></span></div><span class="t3" style="font-size:11.5px;position:absolute;right:14px;top:10px;display:inline-flex;align-items:center">⌘↵ Steer · ↵ Queue' + PLANNED + '</span>', 'sub send')
    return sec


edit('subagents', subagents)


# ----------------------------------------------------------------------------------------------------------------
# pulls: the list as the code draws it (state words, checks words, reviewers, your review, comments, updated, search row)
def av(t):
    return ('<span style="display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%%;background:var(--sel);color:var(--t1);font-size:9px;font-weight:500">%s</span>' % t)


PCOLS = 'grid-template-columns:24px minmax(0,1fr) 124px 104px 124px 36px 48px'
PR_ICON = '<span><svg class="ic sm"><use href="#i-pr"/></svg></span>'


def prow(title, sub, checks, reviewers, mine, comments, age, quiet=False, state='', crew=False):
    t = '<b style="font-weight:500"%s>%s</b>%s' % (' class="t3"' if quiet else '', title, ('<span class="t3" style="font-size:12px;margin-left:8px">%s</span>' % state) if state else '')
    s = '<span class="t3" style="font-size:12px">%s%s</span>' % (('<span class="pf-crewrun pf-first" title="Made by a crew. Opens its run page."><svg class="ic sm" aria-hidden="true"><use href="#i-flow"/></svg> Crew run</span>' + PLANNED.replace('margin-left:6px', 'margin-left:0;margin-right:6px;height:18px;padding:0 7px;font-size:10.5px') + ' ') if crew else '', sub)
    return ('<div class="tr" style="%s">%s<span>%s<br>%s</span><span>%s</span><span>%s</span><span>%s</span><span>%s</span><span class="t3">%s</span></div>'
            % (PCOLS, PR_ICON, t, s, checks, reviewers, mine, comments, age))


def pulls(sec):
    if 'Title and state' in sec:
        return sec
    sec = sub1(sec, 'Every open pull request across projects, with drafts on their own. The checks state and review state read at a glance; changes requested is amber. Review requested is hidden until the app knows the signed-in GitHub login (data-gated). The “Crew run” marker shows only on the device that ran the crew: the ledger never syncs, so there is no marker and no link on another device (runpage-other-device).',
               'Pull requests across projects, one row each. Open and Drafts, then Merged and Closed, are quick filters above a search (Search, or label:bug) with Project, Filters and Sort. A row has the title and its state word (Draft, Ready to merge), the checks, who was asked to review and what the reviews say, your own review, a comment count and when it was updated. Changes is amber only on a pull request you opened. Review requested shows once the app knows the signed-in GitHub login. The “Crew run” marker is Planned, and it shows on the device that ran the crew: the ledger does not sync, so another device has no marker and no link (runpage-other-device).', 'pulls p')
    sec = sub1(sec, '<div class="ph bar"><h3>Pull requests</h3><span class="sub"></span><div class="acts"></div></div><div class="filters"><span class="pill on">Open · 4</span><span class="pill">Drafts · 1</span></div>',
               '<div class="ph bar"><h3>Pull requests</h3><span class="sub"></span><div class="acts"><span class="t3" style="font-size:12px">Updated 4 minutes ago</span><span class="icb" role="button" aria-label="Refresh"><svg class="ic sm"><use href="#i-refresh"/></svg></span></div></div>'
               '<div class="filters"><span class="pill on">Open · 4</span><span class="pill">Drafts · 1</span><span class="pill">Merged</span><span class="pill">Closed</span></div>'
               '<div class="filters" style="padding-top:0"><div class="field" style="height:30px;width:260px;color:var(--t3)"><svg class="ic sm" style="margin-right:6px"><use href="#i-search"/></svg>Search, or label:bug</div>'
               '<span class="sel">Project<svg class="ic sm"><use href="#i-down"/></svg></span><span class="sel"><svg class="ic sm"><use href="#i-sliders"/></svg>Filters</span>'
               '<span class="sel">Sort: Updated<svg class="ic sm"><use href="#i-down"/></svg></span></div>', 'pulls head')
    a = sec.index('<div class="tbl">')
    b = sec.index('</main>')
    run = '<span class="res blue"><i class="spin" aria-label="Working"></i>Running · 4 of 6</span>'
    fail = '<span class="res red"><svg class="ic sm"><use href="#i-x"/></svg>Failing · test</span>'
    ok = '<span class="res"><svg class="ic sm"><use href="#i-check"/></svg>Passing</span>'
    cm = lambda n: '<span class="t3" style="display:inline-flex;align-items:center;gap:4px;font-size:12px"><svg class="ic sm"><use href="#i-chat"/></svg>%s</span>' % n
    head = ('<div class="tr h" style="%s"><span></span><span>Title and state</span><span>Checks</span><span>Reviewers</span><span>Your review</span>'
            '<span><svg class="ic sm" aria-label="Comments"><use href="#i-chat"/></svg></span><span>Updated</span></div>') % PCOLS
    rows = (prow('Return to the page people came from', '#142 · fix/login · orbyn-engineering', run, av('SK'), '<span class="pillx amber">Review requested</span>', cm(2), '4m', crew=True)
            + prow('Project icon picker', '#139 · feat/icon-picker · orbyn-engineering', fail, av('SK') + '<span class="t3" style="margin-left:6px;font-size:12px">Changes</span>', '', cm(1), '2h')
            + prow('Calendar feed token', '#3 · feat/calendar · orbyn-planner', ok, av('SK') + '<span style="margin-left:-2px">' + av('MR') + '</span><span class="t3" style="margin-left:6px;font-size:12px">Approved</span>',
                   '<span class="res" style="color:var(--green)"><svg class="ic sm"><use href="#i-check"/></svg>You approved</span>', '', '1d')
            + prow('Footer links', '#57 · fix/footer · orbyn-engine', '<span class="t3">No checks</span>', '', '', '', '3d', quiet=True, state='Draft'))
    return sec[:a] + '<div class="tbl">' + head + rows + '</div></div></div>' + sec[b:]


edit('pulls', pulls)


# ----------------------------------------------------------------------------------------------------------------
# pull-detail: the page the route opens (Conversation tab), the status card with Review and Conflicts, Merge held while checks run
def pull_detail(sec):
    if 'Conversation · 2' in sec:
        return sec
    sec = sub1(sec, 'Summary, review guide, timeline and code in tabs, with checks and merge in the side column. A reviewer’s comment can go straight to an agent as a new thread, and merge offers the project’s merge method. The Branch row shows the base branch as plain read-only text. Where the person can change it, the base becomes a select with the same text and a down chevron; when they cannot, it stays plain text, never an input.',
               'The pull request opens as a page: Summary, Guide, Conversation, Files changed and Checks, with a side column of status (Status, Branch, Review, Conflicts, Thread), the checks and Merge with its method menu. Merge waits while checks run, and says so under the button. A reviewer’s line comment is a thread in Conversation with Reply and Resolve; Send to a new thread, which would hand it to an agent, is Planned. The Branch row shows the base branch as plain text; when the service says the base can be changed, Change base branch in More actions turns it into a text field (not offered yet).', 'pd p')
    sec = sub1(sec, '<h3>Return to the page people came from</h3><span class="sub">#142 · orbyn-engineering</span>',
               '<h3>Return to the page people came from</h3><span class="sub">#142 · orbyn-engineering<span class="pillx blue" style="margin-left:8px">Open</span></span>', 'pd title')
    a = sec.index('<div class="tabs2">')
    b = sec.index('</main>')
    form = ('<div class="blk" style="gap:12px"><div class="card"><b style="font-weight:500">Conversation</b>'
            '<div class="card" style="background:var(--main);box-shadow:0 0 0 1px var(--line2);gap:8px"><b style="font-weight:500;font-size:12.5px">auth/redirect.ts:16</b>'
            '<span class="t2"><b style="font-weight:500">sam</b> <span class="t3" style="font-size:12px">2h</span><br>Should this reject <span class="code">//evil.com</span>?</span>'
            '<div class="field" style="height:48px;align-items:flex-start;padding-top:8px;color:var(--t3)">Reply</div>'
            '<div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="ghost"><svg class="ic sm"><use href="#i-left"/></svg>Reply</span><span class="ghost"><svg class="ic sm"><use href="#i-check"/></svg>Resolve</span>'
            '<span class="ghost"><svg class="ic sm"><use href="#i-chat"/></svg>Send to a new thread</span>' + PLANNED + '</div></div>'
            '<div class="field" style="height:56px;align-items:flex-start;padding-top:8px;color:var(--t3)">Leave a comment</div>'
            '<div style="display:flex;gap:6px"><span class="ghost">Comment</span><span class="ghost">Approve</span><span class="ghost">Request changes</span></div></div></div>')
    side = ('<div class="blk"><div class="card" style="gap:2px"><div class="kv"><span>Status</span><b>Open</b></div><div class="kv"><span>Branch</span><b class="mono">fix/login → main</b></div>'
            '<div class="kv"><span>Review</span><b style="color:var(--amber-text)">Requested from you</b></div><div class="kv"><span>Conflicts</span><b>None</b></div><div class="kv"><span>Thread</span><b>Fix login redirect</b></div></div>'
            '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b style="color:var(--blue)">4 of 6 done</b></div></div>'
            '<div style="display:flex;gap:6px;margin-top:10px"><span class="sel">Squash and merge<svg class="ic sm"><use href="#i-down"/></svg></span><span class="btn" style="opacity:.5">Merge</span></div>'
            '<span class="t3" style="font-size:12px;margin-top:6px">Checks are still running.</span></div>')
    tabs = ('<div class="tabs2"><span class="tab2">Summary</span><span class="tab2">Guide</span><span class="tab2 on">Conversation · 2</span><span class="tab2">Files changed · 2</span><span class="tab2">Checks · 6</span></div>')
    return sec[:a] + tabs + '<div class="cols">' + form + side + '</div></div></main>' + sec[b + len('</main>'):]


edit('pull-detail', pull_detail)


# ----------------------------------------------------------------------------------------------------------------
# task-new: the code's New scheduled task dialog (Name, prompt, Project, Schedule, Time, Days; Cancel, Save task)
def task_new(sec):
    if 'Name this task' in sec or 'Weekly dependency check' in sec:
        return sec
    sec = sub1(sec, 'A short form: what to do, in which project, and when.',
               'A form with a name, what the agent should do, the project and the schedule: every few minutes, at a time, from a webhook or after another thread. At a time takes a time and the days (none means every day).', 'task p')
    a = sec.index('<div class="form" style="width:auto">')
    b = sec.index('</div></div></div></div></main>', a)
    days = ''.join('<span class="chk"><span class="cbx%s">%s</span>%s</span>' % (' on' if d == 'Mon' else '', '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>' if d == 'Mon' else '', d)
                   for d in ('Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'))
    form = ('<div class="form" style="width:auto"><label>Name</label><div class="field" style="color:var(--t1)">Weekly dependency check</div>'
            '<label>What should the agent do?</label><div class="field" style="height:64px;align-items:flex-start;padding-top:9px;color:var(--t1)">Check for outdated dependencies, update the safe ones and open one pull request.</div>'
            '<label>Project</label><span class="sel"><svg class="ic sm"><use href="#i-folder"/></svg>orbyn-planner<svg class="ic sm"><use href="#i-down"/></svg></span>'
            '<label>Schedule</label><span class="sel">At a time<svg class="ic sm"><use href="#i-down"/></svg></span>'
            '<label>Time</label><div class="field" style="width:120px;color:var(--t1)">07:00</div>'
            '<label>Days, none for every day</label><div style="display:flex;gap:12px;flex-wrap:wrap;font-size:12.5px">' + days + '</div></div>'
            '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Save task</span>')
    return sec[:a] + form + sec[b:]


edit('task-new', task_new)


# ----------------------------------------------------------------------------------------------------------------
# scopes-narrow: no Access page in Maintenance yet (beta row L27, local checks): Planned on the page title
def scopes(sec):
    sec = sub1(sec, 'rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways. This is the local-access page in a narrow window and is part of the beta; the remote scope frames (list, editor, request, revoked) are Planned: remote access.',
               'rows stay on one line and longer text wraps inside its column, with no sideways scroll. This is the local-access page in a narrow window. It is a beta row (L27, the local checks) that the app does not have yet, so the page is Planned; the remote scope frames (list, editor, request, revoked) are Planned: remote access.', 'scopes p')
    sec = sub1(sec, '<h3 style="font-size:18px">Access</h3>', '<h3 style="font-size:18px">Access' + PLANNED + '</h3>', 'scopes h3')
    sec = sub1(sec, '<h4>This computer only</h4>', '<h4>This computer</h4>', 'scopes h4')
    sec = sub1(sec, '<small>Orbyn’s service on this computer only.</small>', '<small>Orbyn’s service listens on this computer.</small>', 'scopes small')
    return sec


edit('scopes-narrow', scopes)


# ----------------------------------------------------------------------------------------------------------------
# x-browser-console: the Browser panel in the code has no console (design inventory: missing): Planned on the strip
def console(sec):
    sec = sub1(sec, 'The console opens under the page. Errors are red, warnings stay ink, and a line can go to the agent.',
               'The console opens under the page. Errors are red, warnings stay ink, and a line can go to the agent. The Browser panel in the app has no console yet, so the console strip is Planned.', 'console p')
    sec = sub1(sec, '<span class="">Warnings 1</span></span>', '<span class="">Warnings 1</span></span>' + PLANNED, 'console pill')
    return sec


edit('x-browser-console', console)


# ----------------------------------------------------------------------------------------------------------------
# toasts: "{thread} needs you / finished / failed" with a mark; a toast can carry one button (View)
def toasts(sec):
    sec = sub1(sec, 'Toasts sit bottom right and are text only; the thread they name is in the sidebar, and Undo lives in the sidebar notice. Dialogs are short, name the thing, and only a destructive action is red.',
               'Toasts sit bottom right. Each leads with a mark (an amber dot when a thread needs you, a check when it finished, a red x when it failed, a copy mark) and says the thread’s title and what happened; a toast can carry one button, such as View. Undo lives in the sidebar notice. Dialogs are short, name the thing, and a destructive action is red.', 'toasts p')
    sec = sub1(sec, '<span>Fix login redirect finished · 2 files changed</span>', '<span>Fix login redirect finished</span>', 'toast2')
    sec = sub1(sec, '<span>Flaky E2E shard failed · npm test</span>', '<span>Flaky E2E shard failed</span>', 'toast3')
    return sec


edit('toasts', toasts)


# ----------------------------------------------------------------------------------------------------------------
# phone: the paired phone needs an account; the beta build draws the same screens as a sample with its buttons off
def phone(sec):
    sec = sub1(sec, 'The same threads and the same amber, sized for a thumb: what needs you first, and an approval answered in one tap.',
               'A paired phone lists the threads that need you at the top, then the rest, and opens a thread with Deny and Allow on an approval. It needs an Orbyn account and a paired phone; in the beta build this screen is a sample with its buttons off (“Available with Orbyn accounts”). Amber marks what needs you.', 'phone p')
    return label(sec)


edit('phone', phone)


# ----------------------------------------------------------------------------------------------------------------
# input-*: the interactive shell input is target design (labelled After the beta in #243); absolute sentences reworded
INPUT = ['input-single', 'input-multiline', 'input-history', 'input-history-empty', 'input-completions', 'input-completions-flag',
         'input-completions-path', 'input-completions-loading', 'input-completions-none', 'input-paste', 'input-narrow']
ATTN = ['attention-settings', 'attention-thread', 'attention-answer', 'attention-password', 'attention-cleared', 'attention-badge',
        'attention-many', 'attention-toast', 'attention-notification', 'attention-narrow', 'attention-answer-yesno', 'attention-notification-password']

TEXT_RULES = [
    (['input-multiline'], '⇧↵ always adds a line.', '⇧↵ adds a line.', 1),
    (['input-multiline'], 'Nothing is sent to the shell before ↵.', 'The shell gets the text when ↵ runs it.', 1),
    (['input-history-empty'], 'widens to this project’s terminal blocks only.', 'widens to this project’s terminal blocks.', 1),
    (['input-completions'], 'nothing is inserted until ⇥ or ↵ on a row.', 'text is inserted when ⇥ or ↵ is pressed on a row.', 1),
    (['input-completions-flag'], 'Use it only when you know why a hook is failing.', 'Use it when you know why a hook is failing.', 1),
    (['input-completions-path'], 'Hidden files appear only after a leading dot.', 'Hidden files appear when the word starts with a dot.', 1),
    (['input-completions-path'], 'One end-to-end test still expects', 'One test still expects', 1),
    (['input-completions-loading'], 'The list appears only after 400 ms,', 'The list appears after 400 ms,', 1),
    (['input-completions-none'], 'When nothing matches, one quiet row says so and says ↵ runs the line as typed. The editor never replaces what was typed with a guess, and it never opens a list for a word it knows nothing about unless ⇥ is pressed.',
     'When no suggestion matches, one quiet row says so and says ↵ runs the line as typed. The editor does not replace what was typed with a guess, and it opens a list for a word it does not know when ⇥ is pressed.', 1),
    (['input-completions-none'], 'Nothing is changed for you.', 'Your line stays as typed.', 1),
    (['input-paste'], 'shows the first lines, and the first ↵ opens all of it for review; a second ↵ runs it.', 'shows the opening lines, and ↵ opens all of it for review; a second ↵ runs it.', 1),
    (['attention-settings'], 'because it only adds a Needs you item, a dot and a notification that already follow Thread notifications and In-app notifications.',
     'because it adds a Needs you item, a dot and a notification that already follow Thread notifications and In-app notifications.', 1),
    (['attention-settings'], 'so a long-running build that is quiet is not reported as waiting.',
     'so a long-running build that is quiet is not reported as waiting. The two terminal rows are After the beta (W10, target design: the beta has no interactive terminal tabs); the other rows are in the app.', 1),
    (['attention-settings'], 'Passwords and tokens are never read.', 'Orbyn does not read passwords or tokens.', 1),
    (['attention-thread'], '(amber means Needs you and nothing else)', '(amber marks Needs you)', 1),
    (['attention-answer', 'attention-password', 'attention-notification', 'attention-answer-yesno', 'attention-notification-password'],
     'never passes through the composer, the Crew ledger or a notification.', 'does not pass through the composer, the Crew ledger or a notification.', 5),
    (['attention-answer'], 'a prompt for a secret offers only Open terminal (attention-password).', 'a prompt for a secret offers Open terminal alone (attention-password).', 1),
    (['attention-password'], 'the item has only Open terminal: there is no Answer here, no Yes/No and no answer field,', 'the item has Open terminal alone: Answer here, Yes/No and the answer field are left out,', 1),
    (['attention-password'], 'The last-lines box shows only the prompt’s label.', 'The last-lines box shows the prompt’s label.', 1),
    (['attention-cleared'], 'Nothing about the answer is kept except this line.', 'The answer is not kept; this line stays.', 1),
    (['attention-many'], 'A prompt for a secret has Open only.', 'A prompt for a secret has Open alone.', 1),
    (['attention-toast'], 'a text-only toast says which engine needs them and where;', 'a toast says which engine needs them and where;', 1),
    (['attention-toast'], 'and no toast ever carries an answer or a password.', 'and a toast does not carry an answer or a password.', 1),
    (['attention-notification-password'], 'the notification says only that the engine is waiting for a password: no prompt text and no answer.', 'the notification says that the engine is waiting for a password, with no prompt text and no answer.', 1),
    (['attention-notification-password'], 'where the item has only Open terminal.', 'where the item has Open terminal alone.', 1),
]
for ids, old, new, expect in TEXT_RULES:
    hit = 0
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        if new in sec:
            hit += 1
        elif old in sec:
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
    if hit != expect:
        sys.exit('text rule %r applies to %d sections, expected %d' % (old[:60], hit, expect))

edit('input-completions-path', label)
edit('attention-settings', label)


# ----------------------------------------------------------------------------------------------------------------
# explorer-*: compared with web/src/features/workspace/explorer, panels/files/FileTab.tsx, panels/PanelHost.tsx
MENU_PILL = '<span class="st planned" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span>'
PILL_ROW = '<span class="st planned" style="margin-left:6px;height:18px;padding:0 7px;font-size:10.5px;flex:none"><i class="sd"></i>Planned</span>'


def explorer_text():
    out = [
        (['explorer-default'], 'with the Crew entries above Projects. It replaces the Files tab, so files no longer live in the side panel.',
         'with the Crew entries (Planned) above Projects. It replaces the side panel’s Files tab: a file opened from the left bar is a tab in the side panel.', 1),
        (['explorer-default'], 'Click a file to open it as a tab in the side panel; double click opens it in the editor. Any project and any worktree can be unfolded, not only the open thread’s.',
         'Click a file (or press Enter) to open it as a tab in the side panel; the file menu opens it in your favourite editor. Any project and any worktree can be unfolded, including ones the open thread does not run in.', 1),
        (['explorer-conflict-states'], 'and nothing is waiting on an answer from the person (see Changes: conflict).', 'and no answer is waiting on the person (see Changes: conflict).', 1),
        (['explorer-truncated'], 'one quiet row closes the list: “1,000 of 3,482 shown”, with a “Filter to narrow” hint that points to the filter field under the worktree row (see Left bar: filter). It is a count of what is listed, not progress: there is no bar, no spinner and nothing is waiting, and the row is plain muted text.',
         'one quiet row closes the list: “1,000 of 3,482 shown” (a + follows the total when the service only knows it is at least that many). The “Filter to narrow” hint, which points to the filter field under the worktree row (see Left bar: filter), is Planned with that field. The row is a count of what is listed, not progress: it has no bar and no spinner, and is plain muted text.', 1),
        (['explorer-non-git'], 'because there is nothing to compare with.', 'because there is no earlier version to compare with.', 1),
        (['explorer-non-git'], 'the other entries work as before.', 'the other entries work as before. The launcher in the app lists Changes, Browser, Activity, Side chat and Tools; Review and comments, Crew views and Open file… are Planned.', 1),
        (['explorer-readonly-locked'], 'its files can be browsed and opened but never edited,', 'its files can be browsed and opened but not edited,', 1),
        (['explorer-readonly-locked'], 'A worktree whose folder is missing from disk has nothing to browse: its row is muted, has no chevron and says Missing; selecting it opens the banner “This worktree is missing from disk.” in the panel with Refresh and Remove worktree…, the same confirmation as the worktree menu.',
         'A worktree whose folder is missing from disk cannot be browsed: its row is muted, has no chevron and says Missing; selecting it opens the banner “This worktree is missing from disk.” in the panel, with a note that the folder was moved or deleted and Refresh. Remove worktree… is Planned, as in the worktree menu.', 1),
        (['explorer-no-thread'], 'The thread area shows an empty state under the header “No thread open” and has no composer. Opening a file does not start a thread and nothing is sent.',
         'The thread area shows the new-thread page, with its own composer. Opening a file does not start a thread or send a message.', 1),
    ]
    return out


for ids, old, new, expect in explorer_text():
    hit = 0
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        if new in sec:
            hit += 1
        elif old in sec:
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
    if hit != expect:
        sys.exit('explorer rule %r applies to %d sections, expected %d' % (old[:60], hit, expect))


def truncated(sec):
    old = 'Filter to narrow</span></div>'
    return sub1(sec, old, 'Filter to narrow</span>' + PILL_ROW.replace('margin-left:6px', 'margin-left:0') + '</div>', 'truncated hint')


edit('explorer-truncated', truncated)


def non_git(sec):
    for name, tail in (('Review and comments', '<span class="k"></span></div>'), ('Open file…', '<span class="k"></span></div>')):
        old = name + tail
        sec = sub1(sec, old, name + MENU_PILL + '</div>', name)
    sec = sub1(sec, 'Crew views<span class="k">›</span></div>', 'Crew views' + MENU_PILL + '<span class="k" style="margin-left:6px">›</span></div>', 'crew views')
    return sub1(sec, 'aria-label="Open a tab" style="left:604px;top:38px;width:230px"', 'aria-label="Open a tab" style="left:568px;top:38px;width:266px"', 'menu width')


edit('explorer-non-git', non_git)


def locked(sec):
    return sub1(sec, 'Remove worktree…</span></div></div></div></aside>', 'Remove worktree…</span>' + PILL_ROW.replace('margin-left:6px', 'margin-left:0') + '</div></div></div></aside>', 'remove worktree')


edit('explorer-readonly-locked', locked)


def no_thread(sec):
    if 'What should we build in' in sec:
        return sec
    sec = sub1(sec, '<div class="ph bar"><h3>No thread open</h3><span class="sub"></span>', '<div class="ph bar"><h3>New thread</h3><span class="sub">orbyn-engineering</span>', 'nt head')
    a = sec.index('<div class="xg-empty">')
    b = sec.index('<aside class="panel">')
    draft = ('<div class="tl"><div class="col empty" style="padding:0;max-width:640px;align-self:center;justify-content:center;flex:1"><h4 style="font-size:22px">What should we build in orbyn-engineering?</h4>'
             '<p>Describe a change, a bug or a question.</p><div class="sugg"><span><svg class="ic sm"><use href="#i-x"/></svg>Fix a failing test</span><span><svg class="ic sm"><use href="#i-pr"/></svg>Review an open pull request</span>'
             '<span><svg class="ic sm"><use href="#i-eye"/></svg>Explain this codebase</span><span><svg class="ic sm"><use href="#i-sparkle"/></svg>Use a skill</span></div></div></div>'
             '<div class="ecomp"><span class="phd">' + PLACEHOLDER + '</span><div class="r"><span class="icb"><svg class="ic"><use href="#i-clip"/></svg></span><span class="pick">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span>'
             '<span class="pick"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span><span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span><span class="send"><svg class="ic"><use href="#i-up"/></svg></span></div></div></div>')
    # the .ecol closes after the empty state: keep its closing div once
    return sec[:a] + draft + sec[b:]


edit('explorer-no-thread', no_thread)

open(PATH, 'w', encoding='utf-8').write(src)
print('ok')
