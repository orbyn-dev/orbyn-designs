#!/usr/bin/env python3
"""Engineer pass 11f (2026-11-17): frames follow the app. Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main:
web/src/features/panels/PanelHost.tsx + strip/tabs.ts (the + launcher), web/src/features/settings/providers/providerLabels.ts and
crates/orbyn-core/src/agents/provider_list/tests.rs (Kimi Code is in More engines), web/src/features/thread/LedgerPin.tsx and
ComposerField.tsx (no run number anywhere in the thread), web/src/features/platform/PhoneView.tsx ("project · run N" is drawn by the app),
web/src/features/thread/ApprovalCard.tsx, crates/orbyn-core/src/agents/driver/codex/protocol.rs (a yes/no MCP elicitation becomes an ordinary approval)).

2  launcher: the + launcher lists Changes, Browser, Activity, Side chat and Tools. "Review and comments", "Crew views" and "Open file…" carry a small
   Planned pill in panel-launcher-menu, panel-launcher-crew, workflow-launcher, device-launcher, device-launcher-disabled (explorer-non-git already did);
   panel-launcher-menu and panel-tabs-narrow say in words which entries are the app's and which are Planned.
3  Kimi: provider-list-more drew Kimi Code under "Found on this computer"; the code puts it in More engines (with the group's note, program name "kimi").
4  runs: the thread has no run number. shell-ledger and thread-details-ledger lose "Run 2 · ", the composer hint "Follow up on run 3" becomes the app's
   "Type a reply to decline with feedback" (an approval is waiting) and the details rail row "Run 3" reads "This thread". phone keeps "· run 3": PhoneView.tsx draws it.
5  MCP card: a yes/no request from an MCP tool reaches the person as the approval card: More, Always allow this command, Deny, Allow. mcpaccess-allow,
   -queued, -error, -narrow and -sending draw those actions (header "Needs you · tool"); mcpaccess-resolved reads Approved / Declined / Expired as the card
   does. The richer card (app name, Tool and Reaches rows, the queue line) stays Planned, its pill stays. The Device dialogs ask Allow once / Allow for this
   thread, which the code lacks: device-setup-access, device-agent-permission and device-agent-permission-granted now carry the Planned pill in their title.

Idempotent: python3 kit/fix_engineer_pass_11f.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}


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
    """Exact replacement, asserted to find `count` copies; already-new text is left alone."""
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:70], sec.count(old)))
        return sec.replace(old, new)
    return sec


PILL = '<span class="st planned" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span>'
TPILL = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'

# ---- 2 launcher ------------------------------------------------------------------------------------------------------
def launcher(sec):
    for label in ('Review and comments', 'Open file…'):
        sec = rep(sec, '%s<span class="k"></span></div>' % label, '%s%s</div>' % (label, PILL))
    return rep(sec, 'Crew views<span class="k">›</span></div>', 'Crew views%s<span class="k" style="margin-left:6px">›</span></div>' % PILL)


for sid in ('panel-launcher-menu', 'panel-launcher-crew', 'workflow-launcher', 'device-launcher', 'device-launcher-disabled'):
    edit('2 launcher Planned pills', sid, launcher)

edit('2 launcher words', 'panel-launcher-menu', lambda sec: rep(
    sec, 'The + button opens one list of what can be opened: Changes, Browser, Activity, Side chat, Review and comments, Tools, Crew views, and Open file…. Every tab here',
    'The + button opens one list of what can be opened. The app lists Changes, Browser, Activity, Side chat and Tools; Review and comments, Crew views and Open file… are Planned and carry a small Planned pill. Every tab here'))
edit('2 launcher words', 'panel-tabs-narrow', lambda sec: rep(
    sec, 'the + opens what the person picks: Changes, Browser, Activity, Side chat, Review and comments, Tools and the Crew views; a file',
    'the + opens what the person picks: Changes, Browser, Activity, Side chat and Tools (Review and comments, the Crew views and Open file… are Planned); a file'))

# ---- 3 Kimi ----------------------------------------------------------------------------------------------------------
KIMI_OLD = ('<div class="grp" style="padding:18px 0 4px">Found on this computer</div><div class="tbl"><div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto">'
            '<span><span class="pl" style="background:var(--sel);color:var(--t1)">K</span></span><span><b style="font-weight:400;color:var(--t1)">Kimi Code</b><br>'
            '<small class="t3" style="font-size:12px">Starts when found. Tried so far with a test agent.</small></span>')
KIMI_NEW = ('<div class="grp" style="padding:18px 0 4px">More engines</div><div class="banner info" style="margin:6px 0"><div>These start over ACP when Orbyn finds their program. '
            'Each was tried so far with a test agent, so launch, models and approvals are not verified.</div><div class="end"></div></div>'
            '<div class="tbl"><div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto">'
            '<span><span class="pl" style="background:var(--sel);color:var(--t1)">K</span></span><span><b style="font-weight:400;color:var(--t1)">Kimi Code</b><br>'
            '<small class="t3" style="font-size:12px">kimi</small></span>')


def kimi(sec):
    sec = rep(sec, KIMI_OLD, KIMI_NEW)
    return rep(sec, 'The rest of the list, scrolled: engines found but not tried, an app', 'The rest of the list, scrolled: More engines (found, tried only with a test agent), an app')


edit('3 Kimi in More engines', 'provider-list-more', kimi)

# ---- 4 run numbering --------------------------------------------------------------------------------------------------
def ledger(sec):
    sec = rep(sec, '<div class="say" style="font-size:13px"><span class="t4">Run 2 · </span>One test', '<div class="say" style="font-size:13px">One test')
    sec = rep(sec, '<span class="phd">Follow up on run 3</span>', '<span class="phd">Type a reply to decline with feedback</span>')
    return rep(sec, '<div class="kv" style="height:30px;padding:0 20px"><span>Run 3</span>', '<div class="kv" style="height:30px;padding:0 20px"><span>This thread</span>')


for sid in ('shell-ledger', 'thread-details-ledger'):
    edit('4 run numbers removed', sid, ledger)

# ---- 5 MCP card -------------------------------------------------------------------------------------------------------
APP_LINE = ('<div class="apr-line" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:6px"><span class="ghost" role="button" aria-haspopup="menu">More</span>'
            '<span class="ghost apr-al" role="button" style="margin-right:auto;background:transparent;box-shadow:inset 0 0 0 1px var(--line2)">Always allow this command</span>'
            '<span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div>')
OLD_LINE = ('<div style="display:flex;gap:6px;align-items:center"><span class="ghost">Dismiss</span><span style="flex:1"></span><span class="ghost">Decline</span>'
            '<span class="ghost">Allow for this thread</span><span class="btn">Allow once</span></div>')
OLD_LINE_NARROW = re.compile(r'<div style="display:flex;gap:6px;align-items:center"><span class="ghost">Decline</span><span class="btn">Allow once</span><span style="flex:1"></span>'
                             r'<span class="icb" aria-label="More: Allow for this thread, Dismiss"><svg[^>]*><use[^>]*/></svg></span></div>')
OLD_LINE_SENDING = ('<div style="display:flex;gap:6px;align-items:center"><span class="ghost" style="opacity:.4">Dismiss</span><span style="flex:1"></span>'
                    '<span class="ghost" style="opacity:.4">Decline</span><span class="ghost" style="opacity:.4">Allow for this thread</span>'
                    '<span class="btn" style="opacity:.7"><i class="spin" style="border-color:var(--btnt);border-top-color:transparent"></i>Sending…</span></div>')
APP_LINE_SENDING = APP_LINE.replace('<div class="apr-line" style="', '<div class="apr-line" style="opacity:.55;')
LEAD_OLD = ('The engine’s own request: an MCP app asks for permission or for a few details through the protocol’s “elicitation”. Orbyn shows the request, returns your answer and grants nothing itself.')
LEAD_NEW = ('The engine’s own request: an MCP app asks for permission or for a few details through the protocol’s “elicitation”. Orbyn shows the request, returns your answer and grants nothing itself. '
            'A request that only wants a yes or no reaches the person as the approval card with the app’s actions (More, Always allow this command, Deny, Allow); the app declines a request for details.')
PLANNED_TAIL = ('Planned: the app has no card for an MCP app’s request yet (I10, App access approvals, is open); an approval of a command or a file change uses the approval card.')
PLANNED_TAIL_NEW = ('Planned: the app has no card of its own for an MCP app’s request yet, with the app’s name and the Tool and Reaches rows (I10, App access approvals, is open); today the request is the ordinary approval card.')


def mcp_line(sec):
    sec = rep(sec, OLD_LINE, APP_LINE)
    sec = rep(sec, OLD_LINE_SENDING, APP_LINE_SENDING)
    sec = rep(sec, 'Needs you · app access · 1 of 2', 'Needs you · tool · 1 of 2')
    sec = rep(sec, 'Needs you · app access</span>', 'Needs you · tool</span>')
    return sec


for sid in ('mcpaccess-allow', 'mcpaccess-queued', 'mcpaccess-error', 'mcpaccess-sending'):
    edit('5 MCP card actions', sid, mcp_line)

edit('5 MCP card actions', 'mcpaccess-narrow', lambda sec: rep(
    OLD_LINE_NARROW.sub(lambda m: APP_LINE, sec), 'Needs you · app access</span>', 'Needs you · tool</span>'))

edit('5 MCP card words', 'mcpaccess-allow', lambda sec: rep(rep(
    sec, 'There are three answers: Allow once answers this request; Allow for this thread answers it and answers the same request the same way for the rest of this thread, and that ends with the thread; Decline answers no. Dismiss is the engine’s own and closes the request without answering. There is no “always for this project” in the beta: a standing grant needs settings and an audit trail that do not exist yet. Waiting never times out on its own while the turn runs. ' + PLANNED_TAIL,
    'The actions are the approval card’s: More (Cancel), Always allow this command (it asks first, and applies in every project), Deny and Allow. Waiting never times out on its own while the turn runs. ' + PLANNED_TAIL_NEW),
    'This one has no fields: the app names what it wants to do and you allow or decline it.', 'This one has no fields: the app names what it wants to do and you allow or deny it.'))
edit('5 MCP card words', 'mcpaccess-allow', lambda sec: rep(sec, 'Allow once answers this request only. Allow for this thread also answers the same request again in this thread and stops at the end of the thread. Orbyn passes',
                                                          'Allow answers this request only. Always allow this command asks you to confirm, then applies in every project. Orbyn passes'))
edit('5 MCP card words', 'mcpaccess-allow', lambda sec: rep(sec, LEAD_OLD, LEAD_NEW) if LEAD_NEW not in sec else sec)
edit('5 MCP card words', 'mcpaccess-queued', lambda sec: rep(sec, PLANNED_TAIL, PLANNED_TAIL_NEW))
edit('5 MCP card words', 'mcpaccess-error', lambda sec: rep(sec, PLANNED_TAIL, PLANNED_TAIL_NEW))
edit('5 MCP card words', 'mcpaccess-sending', lambda sec: rep(
    sec, 'After you answer the buttons read Sending… and stay disabled. If it takes longer than 400 ms a spinner shows; the card closes into a resolved row when the engine confirms. ' + PLANNED_TAIL,
    'After you answer the four buttons stay disabled until the answer is sent, as the approval card does; the card closes into a resolved row when the engine confirms. ' + PLANNED_TAIL_NEW))
edit('5 MCP card words', 'mcpaccess-narrow', lambda sec: rep(
    sec, 'In a window of 640 px the card keeps its content and the buttons stay on one row; Allow for this thread and Dismiss move into a ⋯ menu below 480 px, so Decline and Allow once stay on one row. ' + PLANNED_TAIL,
    'In a window of 640 px the card keeps its content; the four buttons are the approval card’s, on one row here, and wrap onto a second line only when the row is too narrow. ' + PLANNED_TAIL_NEW))

RESOLVED = [('Allowed once · Linear · create issue', 'Approved · Linear · create issue'), ('Allowed for this thread · Notion · search', 'Approved · Notion · search'),
            ('Dismissed · Notion · read page', 'Expired · Notion · read page')]


def resolved(sec):
    for old, new in RESOLVED:
        sec = rep(sec, old, new)
    sec = rep(sec, 'Allowed once, Allowed for this thread, Declined and Dismissed each have their own wording. ' + PLANNED_TAIL,
              'It reads as the approval card does: Approved, Declined or Expired. ' + PLANNED_TAIL_NEW)
    return sec


edit('5 MCP card words', 'mcpaccess-resolved', resolved)
edit('5 MCP card words', 'mcpaccess-expired', lambda sec: rep(sec, PLANNED_TAIL, PLANNED_TAIL_NEW))

for sid in ('device-setup-access', 'device-agent-permission', 'device-agent-permission-granted'):
    edit('5 Device dialog Planned pill', sid, lambda sec, sid=sid: rep(sec, '</h2>', TPILL + '</h2>') if TPILL not in sec.split('</h2>')[0] else sec)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-32s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
