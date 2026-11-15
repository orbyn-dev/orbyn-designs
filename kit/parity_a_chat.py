"""Part A chat frames: MCP app access approvals (mcpaccess-*) and orchestrator summaries (summary-*)."""
import re
from parity_a_lib import ic, chip, btn, banner

YOU = '<div class="you">Open an issue for the login redirect bug and link this change to it.</div>'
SAY = '<div class="say">I checked the redirect. To file the issue I need your Linear workspace.</div>'


def steps(*rows):
    return '<div class="steps">%s</div>' % ''.join(rows)


def step(icon, text, extra=''):
    return '<div class="step">%s%s%s</div>' % (ic(icon), text, extra)


def ask(server, letter, line, kv=(), fields='', foot='', waited='12s', dis=False, head='Needs you · app access', engine='Supervised'):
    dot = '<span class="dot"></span>' if dis else '<span class="dot amber"></span>'
    waittxt = 'closed' if dis else 'waiting %s' % waited
    kvs = ''.join('<div class="kv"><span>%s</span><b%s>%s</b></div>' % (k, ' class="mono"' if m else '', v) for k, v, m in kv)
    st = ' style="flex-direction:column;align-items:stretch;gap:10px%s"' % (';background:var(--raise);border-color:var(--line2)' if dis else '')
    return ('<div class="ask"%s><div class="pa-q"><span class="lab"%s>%s%s</span>'
            '<span class="pa-n">%s · %s</span></div>'
            '<div style="display:flex;align-items:center;gap:10px"><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span><b style="font-weight:500;color:var(--t1)">%s</b>'
            '<span class="t3" style="font-size:12px">MCP app</span></div><div class="q">%s</div>%s%s%s</div>'
            % (st, ' style="color:var(--t3)"' if dis else '', dot, head, engine, waittxt, letter, server, line, kvs, fields, foot))


def acts(*items):
    return '<div style="display:flex;gap:6px;align-items:center">%s</div>' % ''.join(items)


def field(label, value, kind='tin', w='100%'):
    if kind == 'sel':
        v = '<span class="tin" style="width:%s;justify-content:space-between">%s%s</span>' % (w, value, ic('i-down'))
    else:
        v = '<span class="tin" style="width:%s">%s</span>' % (w, value)
    return '<div class="pa-f"><span>%s</span>%s</div>' % (label, v)


KV = (('Tool', 'create_issue', True), ('Reaches', 'linear.app', True))
NOTE = '<span class="t3" style="font-size:12px">Allow answers this one request. Orbyn passes your answer to the engine; it grants nothing itself.</span>'
SEND = [btn('Dismiss', 'ghost'), '<span style="flex:1"></span>', btn('Decline', 'ghost'), btn('Allow')]

TEXT = ('The engine’s own request: an MCP app asks for permission or for a few details through the protocol’s “elicitation”. '
        'Orbyn shows the request, returns your answer and grants nothing itself. ')


def frames(T, ENG='GPT-5.5'):
    out = []

    def chat(sid, title, para, tl, **kw):
        kw.setdefault('engine', ENG)
        m = re.findall(r'(\d+m \d+s|\d+s)', kw.get('status') or '')
        if m and 'waiting 12s' in tl:
            tl = tl.replace('waiting 12s', 'waiting ' + m[-1])
        out.append(T.chat(sid, title, para, tl, **kw))

    # ------------------------------------------------------------ MCP app access approvals
    chat('mcpaccess-allow', 'App access: an app asks to act',
         TEXT + 'This one has no fields: the app names what it wants to do and you allow or decline it. Allow answers this one request; Dismiss closes the request without answering. Waiting never times out on its own while the turn runs.',
         YOU + SAY + ask('Linear', 'L', 'Linear wants to create an issue in <b>ORB</b>.', KV, '', acts(*SEND) + NOTE),
         status='<i class="spin" aria-label="Waiting"></i>Waiting for you · 12s')
    chat('mcpaccess-form', 'App access: an app asks for details',
         TEXT + 'When the app asks for details, the fields it names are drawn as inputs, text, choice or yes/no, with the app’s own labels. Send is disabled until the required ones are filled; Decline sends nothing.',
         YOU + SAY + ask('Linear', 'L', 'Linear needs a few details to create the issue.', (('Tool', 'create_issue', True),),
                         '<div class="pa-fields">' + field('Team', 'Orbyn', 'sel') + field('Priority', 'High', 'sel') + field('Title', 'Login redirect ignores next') + '</div>',
                         acts(btn('Dismiss', 'ghost'), '<span style="flex:1"></span>', btn('Decline', 'ghost'), btn('Send'))),
         status='<i class="spin" aria-label="Waiting"></i>Waiting for you · 41s')
    chat('mcpaccess-form-error', 'App access: a required detail is missing',
         'A required field left empty keeps Send disabled and says which one. Nothing is sent to the app until the form is complete.',
         YOU + SAY + ask('Linear', 'L', 'Linear needs a few details to create the issue.', (('Tool', 'create_issue', True),),
                         '<div class="pa-fields">' + field('Team', 'Choose a team', 'sel') + '<span style="color:var(--red);font-size:12px">Choose a team to continue.</span>' + field('Title', 'Login redirect ignores next') + '</div>',
                         acts(btn('Dismiss', 'ghost'), '<span style="flex:1"></span>', btn('Decline', 'ghost'), '<span class="btn" style="opacity:.4">Send</span>')),
         status='<i class="spin" aria-label="Waiting"></i>Waiting for you · 1m 3s')
    chat('mcpaccess-url', 'App access: an app sends you to its own page',
         TEXT + 'Some requests need you to finish on the app’s own page, such as signing in. Orbyn shows the address in full, opens it in your browser and never sees what you enter there. “I’ve finished” returns to the turn. Shown when the engine offers this kind of request.',
         YOU + SAY + ask('GitHub', 'G', 'GitHub needs you to continue on its own page.', (('Address', 'github.com/login/device', True),), '',
                         acts(btn('Dismiss', 'ghost'), '<span style="flex:1"></span>', btn('I’ve finished', 'ghost'), btn('Open in browser', 'btn', 'i-globe')) +
                         '<span class="t3" style="font-size:12px">Orbyn opens the address in your browser. It does not see what you enter there.</span>', head='Needs you · app access'),
         status='<i class="spin" aria-label="Waiting"></i>Waiting for you · 8s')
    chat('mcpaccess-queued', 'App access: more than one request waits',
         'Requests wait in order. The first is open; the next shows its app and action in one line and opens when this one is answered. The sidebar row and the thread status show how many wait.',
         YOU + SAY + ask('Linear', 'L', 'Linear wants to create an issue in <b>ORB</b>.', KV, '', acts(*SEND), head='Needs you · app access · 1 of 2') +
         '<div class="step" style="height:34px;border-top:1px solid var(--line);margin-top:2px"><span class="pl" style="background:var(--sel);color:var(--t1)">G</span><span>Next: GitHub · create pull request</span><span class="t3" style="margin-left:auto">waiting</span></div>',
         status='<i class="spin" aria-label="Waiting"></i>Waiting for you · 2 requests')
    chat('mcpaccess-sending', 'App access: sending your answer',
         'After you answer the buttons read Sending… and stay disabled. If it takes longer than 400 ms a spinner shows; the card closes into a resolved row when the engine confirms.',
         YOU + SAY + ask('Linear', 'L', 'Linear wants to create an issue in <b>ORB</b>.', KV, '',
                         acts(btn('Dismiss', 'ghost', None, 'opacity:.4'), '<span style="flex:1"></span>', btn('Decline', 'ghost', None, 'opacity:.4'), '<span class="btn" style="opacity:.7"><i class="spin" style="border-color:var(--btnt);border-top-color:transparent"></i>Sending…</span>')),
         status='<i class="spin" aria-label="Working"></i>Working · 1m 5s')
    chat('mcpaccess-resolved', 'App access: answered, in the thread',
         'An answered request stays as one quiet row with what you chose and when, so the thread still explains why something ran or didn’t. Allowed, Declined and Dismissed each have their own wording.',
         YOU + SAY + steps(
             step('i-check', 'Allowed · Linear · create issue', '<span class="t3" style="margin-left:auto">14:07</span>'),
             step('i-x', 'Declined · GitHub · create pull request', '<span class="t3" style="margin-left:auto">14:08</span>'),
             step('i-minus', 'Dismissed · Notion · read page', '<span class="t3" style="margin-left:auto">14:09</span>'),
             step('i-edit', 'Created issue <span class="t2">ORB-214</span>')),
         status=ic('i-check') + 'Done · 2m 10s')
    chat('mcpaccess-expired', 'App access: the engine stopped waiting',
         'If the engine ended the turn or cancelled the request first, the card turns grey, the buttons go and it says nothing was sent. Nothing you chose here reaches the app.',
         YOU + SAY + ask('Linear', 'L', 'Linear wanted to create an issue in <b>ORB</b>.', KV, '',
                         '<div class="banner" style="margin:0">%s<div>Codex stopped waiting for this request. Nothing was sent.</div></div>' % ic('i-info'), dis=True, head='Request closed'),
         status=ic('i-check') + 'Stopped · 3m 2s')
    chat('mcpaccess-error', 'App access: your answer didn’t go through',
         'If sending fails the card stays, says what didn’t happen and keeps the answer so Try again sends it unchanged. Red is for the failure only.',
         YOU + SAY + ask('Linear', 'L', 'Linear wants to create an issue in <b>ORB</b>.', KV, '',
                         '<div class="banner err" style="margin:0">%s<div>Couldn’t send your answer. Codex is still waiting.</div><div class="end">%s</div></div>' % (ic('i-alert'), btn('Try again', 'ghost sm')) +
                         acts(btn('Dismiss', 'ghost'), '<span style="flex:1"></span>', btn('Decline', 'ghost'), btn('Allow'))),
         status='<i class="spin" aria-label="Waiting"></i>Waiting for you · 1m 40s')
    chat('mcpaccess-narrow', 'App access: in a narrow window',
         'In a window of 640 px the card keeps its content and the buttons stay on one row; Dismiss moves into a ⋯ menu below 480 px.',
         YOU + SAY + ask('Linear', 'L', 'Linear wants to create an issue in <b>ORB</b>.', KV, '', acts(btn('Decline', 'ghost'), btn('Allow'), '<span style="flex:1"></span>', '<span class="icb" aria-label="More">%s</span>' % ic('i-more'))),
         status='<i class="spin" aria-label="Waiting"></i>Waiting · 12s', collapsed=True, width=640)

    # ------------------------------------------------------------ orchestrator summaries (C4)
    def tg(icon, label, dur, open_=False, tail=''):
        return ('<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="%s"><span class="tic">%s</span><span class="lb"><span class="tla">%s</span></span>'
                '<span class="du">%s</span><span class="chev">%s</span></div>%s</div>' % ('true' if open_ else 'false', ic(icon), label, dur, ic('i-right'), tail))

    def tcmini(txt):
        return '<div class="tcmini" data-pos="end" style="margin:6px 0 0"><span class="cnt">%s</span></div>' % txt

    chat('summary-work-group', 'Summaries say what happened, action by action',
         'A turn’s summary names each kind of action and counts only what the engine reported. Failures are counted apart, never added to the successes, and a call with no reported result says so. No exit code is shown unless the engine sent one.',
         '<div class="you">Run the tests, fix what fails and check the docs link.</div><div class="steps tc">'
         + tg('i-eye', 'Read 3 files', '0.3s') + tg('i-edit', 'Edited 2 files', '0.6s')
         + tg('i-term', 'Ran 6 commands · <span class="fail" style="font-weight:400">1 failed</span>', '14s')
         + tg('i-search', 'Searched the code 3 times', '0.9s')
         + tg('i-globe', 'Fetched 2 pages · <span class="t3">1 no result reported</span>', '2.3s') + '</div>'
         + tcmini('16 tool calls · 14 succeeded · 1 failed · 1 no result reported')
         + '<div class="say">The failing test is fixed. I could not confirm the docs link: the page fetch returned no result.</div>',
         status=ic('i-check') + 'Done · 1m 16s')
    chat('summary-outcomes', 'Summaries: three outcomes, never mixed',
         'Open group: each call shows one of three outcomes. “Succeeded” and “Failed” are what the engine reported. “No result reported” is a call that started and never returned a result. Older logs and items without an outcome read “Outcome unknown” and are not counted as success.',
         '<div class="steps tc">' + tg('i-term', 'Ran 4 commands · <span class="fail" style="font-weight:400">1 failed</span>', '9s', True,
                                         '<div class="tk">'
                                         '<div class="tcr"><span class="tic">%s</span><span class="lb"><span class="tlb tlfill">npm test auth</span></span><span class="du">4.1s</span></div>'
                                         '<div class="tcr"><span class="tic" style="color:var(--red)">%s</span><span class="lb"><span class="tlb tlfill">npm run lint</span></span><span class="du"><span class="fail" style="font-weight:400">Failed</span> · exit code 1</span></div>'
                                         '<div class="tcr"><span class="tic" style="color:var(--t3)">%s</span><span class="lb"><span class="tlb tlfill">git fetch origin</span></span><span class="du t3">No result reported</span></div>'
                                         '<div class="tcr"><span class="tic" style="color:var(--t3)">%s</span><span class="lb"><span class="tlb tlfill">npm run build</span></span><span class="du t3">Outcome unknown · older log</span></div>'
                                         '</div>' % (ic('i-check'), ic('i-x'), ic('i-minus'), ic('i-minus'))) + '</div>'
         + tcmini('4 tool calls · 1 succeeded · 1 failed · 1 no result reported · 1 outcome unknown')
         + '<div class="say">The build step has no recorded outcome, so the summary does not count it as passed.</div>',
         status=ic('i-check') + 'Done · 1m 16s')

    def worker(state, who, task, right, icon=None):
        ico = {'ok': ic('i-check'), 'run': '<i class="spin" aria-label="Running"></i>', 'need': '<span class="dot amber"></span>', 'fail': '<span style="color:var(--red)">%s</span>' % ic('i-x'),
               'stop': ic('i-minus'), 'quiet': ic('i-clock')}[state]
        return '<div class="pa-w"><span>%s</span><span><b style="font-weight:400;color:var(--t1)">%s</b> <span class="t3">· %s</span></span><span class="t3" style="font-size:12px">%s</span></div>' % (ico, who, task, right)

    def crew(head_chip, line, workers='', nv='', foot=True, expand=False, nvh='Not verified'):
        h = ('<div class="pa-sum"><div class="pa-h"><b>Crew summary</b>%s<span class="t3" style="font-size:12px;margin-left:auto">Login redirect crew · lead: Claude Code</span>%s</div>'
             '<div style="color:var(--t1)">%s</div>' % (head_chip, '<span class="icb" aria-label="%s">%s</span>' % ('Collapse' if expand else 'Expand', ic('i-down' if expand else 'i-right')), line))
        if workers:
            h += '<div>%s</div>' % workers
        if nv:
            h += '<div style="border-top:1px solid var(--line);padding-top:8px"><div class="pa-cap">%s</div>%s</div>' % (nvh, nv)
        if foot:
            h += '<div style="display:flex;gap:6px"><span class="ghost sm">Open Flow</span><span class="ghost sm">Open report</span></div>'
        return h + '</div>'

    PRE = chip('beta', 'Preview', False)
    CY = '<div class="you">Fix the login redirect with a crew and prove it.</div>'
    chat('summary-crew-collapsed', 'The lead’s crew summary, collapsed',
         'When a lead hands work to a crew, its last message in the thread is one summary card. Collapsed it says how many tasks passed, how many checks passed and how much is not verified, in the same plain sentence every time. It sits in the Engineering chat as a message type; there is no second chat.',
         CY + crew(PRE, '3 of 4 tasks passed · 2 of 3 checks passed · 1 claim not verified'),
         status=ic('i-check') + 'Done · 12m 4s')
    W = (worker('ok', 'Claude Code', 'redirect.ts', 'Passed · 2 of 2 checks') + worker('ok', 'Codex', 'tests', 'Passed · 3 of 3 checks')
         + worker('need', 'OpenCode', 'review', 'Asked you a question') + worker('stop', 'Claude Code', 'docs', 'Stopped · budget'))
    NV = '<div class="step" style="height:24px">%s<span>“Login still works in the browser” has no check behind it</span></div>' % ic('i-minus')
    chat('summary-crew-expanded', 'The lead’s crew summary, expanded',
         'Opened, one row per worker with its engine, the task, its state and its checks; Needs you is the only amber and a budget stop reads Stopped, not Failed. The Not verified list is always part of the card. Each row opens that worker.',
         CY + crew(PRE, '3 of 4 tasks passed · 2 of 3 checks passed · 1 claim not verified', W, NV, True, True),
         status=ic('i-check') + 'Done · 12m 4s')
    W2 = (worker('run', 'Claude Code', 'redirect.ts', 'Running · 4m 12s') + worker('run', 'Codex', 'tests', 'Verifying · check 2 of 3')
          + worker('run', 'OpenCode', 'review', 'Running · next turn') + worker('quiet', 'Claude Code', 'docs', 'Quiet for 5 min'))
    chat('summary-crew-running', 'The crew summary while the crew works',
         'While workers run the card keeps its place and updates in place: the count reads “2 of 4 tasks done so far”. ACP engines say “next turn” because Orbyn can only reach them between turns; “Quiet for 5 min” is neutral, not amber.',
         CY + crew(PRE, '0 of 4 tasks passed so far · 0 of 3 checks run', W2, '', False, True),
         status='<i class="spin" aria-label="Working"></i>Working · 6m 20s')
    W3 = (worker('ok', 'Claude Code', 'redirect.ts', 'Passed · 2 of 2 checks')
          + worker('fail', 'Codex', 'tests', '<span class="fail" style="font-weight:400">Failed</span> · 1 of 3 checks failed') + worker('ok', 'OpenCode', 'review', 'Passed · no findings'))
    chat('summary-crew-failed', 'The crew summary when a task failed',
         'A failed task is counted as failed, never as done: “2 of 3 tasks passed · 1 failed”. Red is used for the failed row only. The card says what to do next in one line and opens the report with the failing check.',
         CY + crew(PRE, '2 of 3 tasks passed · <span class="fail" style="font-weight:400">1 failed</span> · 2 of 3 checks passed', W3,
                   '<div class="step" style="height:24px">%s<span>The redirect test fails for “next=//evil.com”</span></div>' % ic('i-x'), nvh='What failed'),
         status='<i class="spin" aria-label="Working"></i>Working · 11m 1s')
    chat('summary-crew-stale', 'The crew summary when a worker goes quiet',
         'No event for 5 minutes shows “Quiet for 5 min” in neutral text. At 15 minutes the task moves to Needs you as “May be stuck” with Nudge, Cancel and Reassign, and the card counts it as waiting for you, not as done.',
         CY + crew(PRE, '1 of 3 tasks passed · 1 waiting for you', worker('ok', 'Codex', 'tests', 'Passed · 3 of 3 checks') + worker('quiet', 'Claude Code', 'redirect.ts', 'Quiet for 5 min')
                   + worker('need', 'OpenCode', 'review', 'May be stuck · 15 min'), '', True, True),
         status='<i class="spin" aria-label="Working"></i>Working · 21m 9s')
    chat('summary-crew-empty', 'The crew summary before any task starts',
         'Right after a crew is created and before the lead has handed out work the card says so, with the crew’s name and one link. No counts are shown until there is something to count.',
         CY + '<div class="pa-sum"><div class="pa-h"><b>Crew summary</b>%s</div><div class="t3">The crew has not started a task yet.</div><div style="display:flex;gap:6px"><span class="ghost sm">Open Crew</span></div></div>' % PRE,
         status='<i class="spin" aria-label="Working"></i>Working · 8s')
    chat('summary-crew-narrow', 'The crew summary in a narrow window',
         'At 640 px the card keeps its sentence, the worker rows drop their right-hand state under the name and the two links wrap onto the next line.',
         CY + crew(PRE, '3 of 4 tasks passed · 2 of 3 checks passed · 1 claim not verified', W, NV, True, True),
         status=ic('i-check') + 'Done · 12m 4s', collapsed=True, width=640)
    return out
