#!/usr/bin/env python3
"""Code Mode frames for Orbyn Engineering (group 1 of the T3 sync sprint): approval card for an inner call, run log, paused and resumed runs,
the per-engine switch, and the Crew worker view. Every id starts with codemode-.

Contract (read only, orbyn-engineering origin/main): docs/code-mode.md (orbyn-dev/orbyn-engineering#860). Nothing of Code Mode is built yet, so every frame is Planned.
Real code reused: ApprovalCard.tsx (Needs you · tool, Waiting for approval, More / Always allow this command / Deny / Allow, Approved / Declined / Expired),
tools/mcp/tools/definitions.rs (tool names, descriptions, argument names), crew/workers.rs (worker allow list and the refusal text "A crew worker cannot use <tool>.").
Run: python3 kit/add_engineer_codemode_frames.py. Idempotent. On a page without the frames it adds them; on a page that has them it
rebuilds each codemode- section from this file, adds sections that are missing (after the one before them) and changes nothing else.
Texts follow docs/code-mode.md "Error texts" (Eng 4, after #860): messages are shown as is; no cancel in v1; no simple-task bypass.
New CSS is one block scoped to section[id^="codemode-"], placed last in the stylesheet.
"""
import html as H
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
UPDATE = '<section id="codemode-approval">' in src  # frames exist: rebuild each section from this file, add the new ones, change nothing else


def section(i):
    a = src.index('<section id="%s">' % i)
    return src[a:src.index('</section>', a) + 10]


# ---------------------------------------------------------------- shell pieces taken from existing frames
_appr = section('approval')
SIDE = re.search(r'<aside class="side">.*?</aside>', _appr, re.S).group(0)
TB_WIDE = re.search(r'<div class="tb">.*?(?=<div class="ebody")', _appr, re.S).group(0)
_nar = section('mcpaccess-narrow')
TB_NARROW = re.search(r'<div class="tb">.*?(?=<div class="ebody")', _nar, re.S).group(0)
assert 'Hide sidebar' in TB_WIDE and 'Show sidebar' in TB_NARROW
TABS = re.search(r'<div class="ptabs btabs ico".*?</div>(?=<div class="phd2">)', section('thread-tools'), re.S).group(0)
PROV = section('s-x-provider-detail')
PROV_PREFIX = PROV[PROV.index('<div class="stage">'):PROV.index('<div class="r">') + len('<div class="r">')]
assert 'Providers' in PROV_PREFIX

SPIN = '<i class="spin" aria-label="Working"></i>'


def ic(n, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, n)


def e(t):
    return H.escape(t, quote=False)


# ---------------------------------------------------------------- the example run (the same script in every frame)
SCRIPT = [
    'const all = await tools.orbyn_thread_list({});',
    'const failed = [];',
    'for (const t of all) {',
    '  const r = await tools.orbyn_thread_read({ thread_id: t.id });',
    '  if (r.status === "failed") failed.push(t.id);',
    '}',
    'console.log(failed.length + " of " + all.length + " failed");',
    'await tools.orbyn_thread_send({',
    '  thread_id: failed[0],',
    '  prompt: "Re-run the failing test and report back.",',
    '});',
    'return failed;',
]
SHA = '3f9a1c…e07'
SYNTAX_SCRIPT = SCRIPT[:6] + ['console.log(failed.length + );'] + SCRIPT[7:]
RUN = 'run_7c41e2'


def lines_html(lines, start=1):
    return '\n'.join('<span class="p">%02d</span>  %s' % (start + i, e(t)) for i, t in enumerate(lines))


def script_box(n=5, expanded=False, total=12, size='412 B', label='Script', scroll=False, foot=None, script=None):
    """The model-written script: collapsed excerpt with Show script, or all of it."""
    shown = (script or SCRIPT) if expanded else (script or SCRIPT)[:n]
    body_cls = 'cm-sb' + ('' if expanded else ' cm-cap') + (' cm-scr' if scroll else '')
    if foot is None:
        foot = ('Hide script' if expanded else 'Show all %d lines' % total)
    return ('<div class="cm-sc"><div class="cm-sh"><span>%s · %d lines · %s</span><span class="cm-id">sha256 %s</span></div>'
            '<div class="%s">%s</div><div class="cm-sf"><span class="bt" role="button" aria-expanded="%s">%s%s</span></div></div>'
            % (label, total, size, SHA, body_cls, lines_html(shown), 'true' if expanded else 'false',
               ic('down' if expanded else 'right'), foot))


def call_row(n, tool, state, text='', t='', pending=False):
    icon = {'ok': ic('check'), 'run': SPIN, 'fail': '<span class="cm-x">%s</span>' % ic('x'), 'wait': '<span class="cm-w">%s</span>' % ic('pause'),
            'declined': '<span class="cm-x">%s</span>' % ic('x'), 'skip': ic('minus')}[state]
    return ('<div class="cm-c cm-%s"><span class="ci">%s</span><span class="cn">%d</span><span class="ct">%s</span><span class="cr">%s</span><span class="cd">%s</span></div>'
            % (state, icon, n, tool, text, t))


def calls_sec(rows, title='Calls', n=None):
    return '<div class="cm-sec"><div class="cm-h">%s · %d</div>%s</div>' % (title, n if n is not None else len(rows), ''.join(rows))


READ_ROWS = [
    call_row(1, 'orbyn_thread_list', 'ok', '3 threads', '0.1s'),
    call_row(2, 'orbyn_thread_read', 'ok', '{"id":"t_41","status":"done",…', '0.2s'),
    call_row(3, 'orbyn_thread_read', 'ok', '{"id":"t_52","status":"failed",…', '0.2s'),
    call_row(4, 'orbyn_thread_read', 'ok', '{"id":"t_63","status":"done",…', '0.2s'),
]


def logs_sec(lines, note=None, count=None):
    body = '\n'.join(e(l) for l in lines) if lines else '<span class="t3">No output.</span>'
    n = '<div class="cm-note">%s</div>' % note if note else ''
    return '<div class="cm-sec"><div class="cm-h">Logs · %d</div>%s<div class="co">%s</div></div>' % (count if count is not None else len(lines), n, body)


def result_sec(text, note=None, title='Result'):
    n = '<div class="cm-note">%s</div>' % note if note else ''
    return '<div class="cm-sec"><div class="cm-h">%s</div>%s<div class="co">%s</div></div>' % (title, n, text)


def err_sec(kind, message, line=None, extra=''):
    ln = ' · line %d' % line if line else ''
    return ('<div class="cm-sec cm-err"><div class="cm-h">Error · <span class="mono">%s</span>%s</div><div class="co" style="font-family:var(--sans);font-size:12.5px;color:var(--t1)">%s</div>%s</div>'
            % (kind, ln, e(message), extra))


def run_row(state, label, du='', tln=''):
    """The tool-call row of orbyn_code_run / search / describe."""
    cls = {'run': 'tcr s-run is-open', 'ok': 'tcr is-open', 'fail': 'tcr s-fail is-open', 'wait': 'tcr s-wait is-open', 'closed': 'tcr'}[state]
    icon = {'run': SPIN, 'ok': ic('plug'), 'fail': ic('plug'), 'wait': ic('pause'), 'closed': ic('plug')}[state]
    tool = label
    return ('<div class="%s" role="button" tabindex="0" aria-expanded="%s" aria-label="orbyn_engineering %s %s"><span class="tic">%s</span>'
            '<span class="lb"><span class="tla">orbyn_engineering</span><span class="tlb">%s</span><span class="tln">%s</span></span>'
            '<span class="du">%s</span><span class="chev">%s</span></div>'
            % (cls, 'false' if state == 'closed' else 'true', tool, e(re.sub('<[^>]+>', '', tln)), icon, tool, tln, du, ic('right')))


def cm_head(text):
    return '<div class="cm"><span class="pr">%s</span><span class="cx sans">%s</span></div>' % (ic('plug'), text)


def foot(txt, btn='Raw result'):
    b = '<span class="bt" role="button" aria-label="%s">%s<span class="t">%s</span></span>' % (btn, ic('doc'), btn) if btn else ''
    return '<div class="cf"><span class="tfm">%s</span>%s</div>' % (txt, b)


def runid(r=RUN):
    return '<span class="cm-id">%s</span>' % r


def run_block(state, label, du, tln, body, footer, head=None):
    return ('<div class="tg">%s<div class="cb">%s%s%s</div></div>' % (run_row(state, label, du, tln), head if head else '', body, footer))


# ---------------------------------------------------------------- approvals
def approval(kind='pending', n=5, expanded=False, queue=None, narrow=False):
    """One approval raised by an inner call. Reads like ApprovalCard.tsx: target row, rows, then More / Always allow this command / Deny / Allow."""
    tool, args = 'orbyn_thread_send', [('thread_id', 't_52'), ('prompt', 'Re-run the failing test and report back.')]
    if queue == 2:
        tool, n, args = 'orbyn_thread_organize', 6, [('thread_id', 't_52')]
    lab = 'Needs you · tool' + (' · %d of 2' % (1 if queue == 1 else 2) if queue else '')
    top = ('<div class="apr-top"><span class="lab"><span class="dot amber"></span>%s</span><span class="apr-wait">Waiting for approval</span></div>' % lab)
    tg = '<div class="apr-tg">%s<span class="apr-c">Use %s</span></div>' % (ic('wrench'), tool)
    kvs = ''.join('<div class="apr-kv"><span>%s</span><b class="mono">%s</b></div>' % (k, e(v)) for k, v in args)
    kvs += '<div class="apr-kv"><span>From</span><b>A Code Mode script · call %d</b></div>' % n
    sc = script_box(5, expanded)
    done = ''.join(READ_ROWS)
    calls = ('<div class="cm-calls"><div class="cm-h">Calls so far · 4</div>%s</div>' % done)
    line = ('<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span><span class="ghost apr-al" role="button">Always allow this command</span>'
            '<span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div>')
    note = '<p class="cm-always">Always allow covers %s only, never this script.</p>' % tool
    if kind == 'pending':
        return '<div class="ask apr cm-apr" role="group" aria-label="Approval needed">%s%s%s%s%s%s%s</div>' % (top, tg, kvs, sc, calls, line, note)
    if kind == 'expired':
        return ('<div class="ask apr cm-apr cm-closed" role="group" aria-label="Approval closed"><div class="apr-top"><span class="lab"><span class="dot"></span>Request closed</span><span class="apr-wait">Expired</span></div>'
                '%s%s<div class="banner" style="margin:4px 0 0">%s<div>Nobody answered in time. The call did not run; the script got a refusal.</div></div></div>' % (tg, kvs, ic('info')))
    raise ValueError(kind)


def decided(kind, tool, n, text):
    icn = {'allowed': ('check', 'Approved'), 'denied': ('x', 'Declined'), 'expired': ('clock', 'Expired')}[kind]
    return ('<div class="approval-done cm-done"><div class="apr-tg">%s<span class="apr-c">Use %s</span><span class="cm-callno">call %d</span></div>'
            '<p class="apr-res">%s%s</p><p class="cm-sub">%s</p></div>' % (ic('wrench'), tool, n, ic(icn[0]), icn[1], text))


# ---------------------------------------------------------------- windows
def side(name, mark, amber=1):
    s = SIDE.replace('<span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span>',
                     '<span class="nm">%s</span><span class="n">%s</span>' % (name, mark), 1)
    assert name in s
    if amber < 2:
        s = s.replace('<span class="n amber">2</span>', '<span class="n amber">1</span>' if mark.count('amber') else '', 1)
        s = s.replace('<span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span>', '<span class="nm">Project icon picker</span><span class="n">4h</span>', 1)
    return s


STATUS = {
    'wait': '<span class="status"><span class="dot amber"></span>Waiting for you</span>',
    'run': '<span class="status"><i class="spin" aria-label="Running"></i>Running</span>',
    'none': '',
}


def header(title, status, branch='fix/login'):
    return ('<div class="ph bar"><h3>%s</h3><span class="sub"><span class="hm">%s%s</span>%s</span><div class="acts">'
            '<span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details">%s Details</span>'
            '<span class="icb" role="button" aria-label="Terminal">%s</span><span class="icb" role="button" aria-label="Show side panel">%s</span></div></div>'
            % (title, ic('branch'), branch, STATUS[status], ic('info'), ic('term', 'ic sm'), ic('panel')))


def composer(ph, running):
    # Code Mode has no cancel in v1 (docs/code-mode.md): the composer never draws Stop in these frames.
    send = '<span class="send" role="button" aria-label="Send">%s</span>' % ic('up', 'ic')
    return ('<div class="ecomp"><span class="phd">%s</span><div class="r"><span class="icb">%s</span><span class="pick" style="opacity:.6">Opus 5.5%s</span>'
            '<span class="pick" style="opacity:.6">%sHigh</span><span class="pick" style="opacity:.6">%sSupervised</span>%s</div></div>'
            % (ph, ic('clip', 'ic'), ic('down'), ic('sparkle'), ic('shield'), send))


def thread(you, say, inner, status, running=False, ph=None, name='Thread sweep', narrow=False, mark=None, amber=1, panel=None, height=None, branch='fix/login'):
    ph = ph or ('Type a reply to decline with feedback' if status == 'wait' else 'Ask anything. @ files, $ skills, / commands')
    mark = mark if mark is not None else ('<span class="dot amber"></span>' if status == 'wait' else (SPIN if running else '2m'))
    tl = '<div class="tl"><div class="col"><div class="you">%s</div>%s%s</div></div>' % (e(you), ('<div class="say">%s</div>' % say) if say else '', inner)
    ecol = '<div class="ecol">%s%s%s</div>' % (header(name, status, branch), tl, composer(ph, running))
    st = ' style="height:%dpx"' % height if height else ''
    if narrow:
        return ('<div class="stage"><div class="app uni has-side collapsed" style="width:640px;height:%dpx">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)">'
                '<main class="emain ">%s</main></div></div></div>' % (height or 700, TB_NARROW, ecol))
    return ('<div class="stage"><div class="app uni has-side"%s>%s<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">%s<main class="emain ">%s%s</main></div></div></div>'
            % (st, TB_WIDE, side(name, mark, amber), ecol, panel or ''))


def steps(*rows):
    return '<div class="steps tc">%s</div>' % ''.join(rows)


# ---------------------------------------------------------------- frame registry
FRAMES = []
# Window heights, fitted to the content (measured in headless Chrome); a frame that is not listed keeps its own or the default 700.
HEIGHTS = {'codemode-approval': 890, 'codemode-approval-script': 980, 'codemode-approval-several': 900, 'codemode-approval-answered': 700, 'codemode-approval-expired': 700, 'codemode-approval-narrow': 840, 'codemode-approval-script-narrow': 980, 'codemode-search': 700, 'codemode-describe': 700, 'codemode-run-running': 760, 'codemode-run-completed': 850, 'codemode-run-error-syntax': 810, 'codemode-run-error-runtime': 750, 'codemode-run-error-limit': 730, 'codemode-run-error-denied': 820, 'codemode-run-long-script': 800, 'codemode-run-long-logs': 880, 'codemode-run-long-result': 770, 'codemode-run-narrow': 850, 'codemode-run-error-narrow': 690, 'codemode-runs-list': 700, 'codemode-paused': 1010, 'codemode-paused-resumed': 880, 'codemode-paused-completed': 850, 'codemode-paused-denied-caught': 940, 'codemode-paused-expired': 920, 'codemode-paused-lost': 760, 'codemode-paused-lost-changed': 740, 'codemode-paused-lost-inflight': 760, 'codemode-paused-narrow': 1010, 'codemode-simple-task': 700, 'codemode-worker-search': 700, 'codemode-worker-refused': 700}


def set_height(stage, h):
    m = re.match(r'(<div class="stage"><div class="app uni has-side(?: collapsed)?")( style="[^"]*")?', stage)
    assert m
    st = m.group(2) or ''
    w = re.search(r'width:\d+px', st)
    new = ' style="%sheight:%dpx"' % ((w.group(0) + ';') if w else '', h)
    return m.group(1) + new + stage[m.end():]


def frame(fid, title, desc, stage, planned=True):
    if fid in HEIGHTS:
        stage = set_height(stage, HEIGHTS[fid])
    pill = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>' if planned else ''
    FRAMES.append((fid, '<section id="%s"><h2>%s%s</h2><p>%s</p>%s</section>' % (fid, title, pill, desc, stage)))


YOU = 'Find the threads that failed and ask the first one to re-run its test.'
SAY = 'I will check every thread with one script instead of one call each.'
PLAN_WHY = ' Planned: Code Mode is not built yet; this frame follows docs/code-mode.md.'
SUMMARY_ROW = run_row('wait', 'orbyn_code_run', 'Paused', '· 5 calls')


def code_row_wait():
    return run_row('wait', 'orbyn_code_run', '<span class="am">Paused</span>', '· 5 calls so far')


# (a) approvals ------------------------------------------------------------
frame('codemode-approval', 'Code Mode: approval for one call in a script',
      'A script is running and one of its calls needs a person. The card is the ordinary approval card for a tool: Needs you · tool, Waiting for approval, the tool as “Use orbyn_thread_send”, its arguments, then More, Always allow this command, Deny and Allow. '
      'What is new is what sits around the one action: which call it is, the script as context (an excerpt, with Show all lines to expand it, up to 64 KiB) and the calls already made. Allow and Deny answer this one call. '
      'Always allow covers the tool, never the script, and the card says so; the same call from another script asks again unless the person always allowed the tool. '
      'The arguments come from the ask’s own detail. The From row and the script hash come from the call’s via (run id, call number, script hash), which is display only; it names no line, so the script is not highlighted.' + PLAN_WHY,
      thread(YOU, SAY, steps('<div class="tg">%s</div>' % code_row_wait()) + approval('pending'), 'wait', height=760))
frame('codemode-approval-script', 'Code Mode: approval with the whole script open',
      'Show all lines opens the full script inside the card, in a box that scrolls past about 260 px, so a 64 KiB script never pushes Allow off the screen. The buttons stay where they were. Hide script folds it back. '
      'The card shows the script as it was written; it cannot say which line made the call, because the approval carries only the call number.' + PLAN_WHY,
      thread(YOU, SAY, approval('pending', expanded=True), 'wait', height=900))
frame('codemode-approval-several', 'Code Mode: two calls wait at once',
      'A script may start several calls at once (up to 8 in flight), and more than one can reach the gate. Each is its own approval under its own tool name, so they wait in order like any queue: the first is open and says “1 of 2”; '
      'the next shows its tool in one line and opens when this one is answered. Allowing orbyn_thread_send says nothing about orbyn_thread_organize.' + PLAN_WHY,
      thread(YOU, SAY, approval('pending', queue=1) + '<div class="step" style="height:34px;border-top:1px solid var(--line);margin-top:2px">%s<span>Next: orbyn_thread_organize · call 6</span><span class="t3" style="margin-left:auto">waiting</span></div>' % ic('wrench'), 'wait', height=900))
frame('codemode-approval-answered', 'Code Mode: answered calls stay in the thread',
      'An answered approval collapses to one quiet block in the thread, as the app does today: the tool, a line that says Approved or Declined, and one more line for what the script saw. '
      'Approving lets the call run. Declining throws a refusal into the script (error code “denied”); the script may catch it and go on, or stop with a run error of kind denied (see the run log frames).' + PLAN_WHY,
      thread(YOU, SAY, steps('<div class="tg">%s</div>' % run_row('run', 'orbyn_code_run', '19s', '· 6 calls so far'))
             + decided('allowed', 'orbyn_thread_send', 5, 'The call ran. The script continues.')
             + decided('denied', 'orbyn_thread_organize', 6, 'The script got a refusal: denied.'), 'run', running=True, height=700))
frame('codemode-approval-expired', 'Code Mode: the approval timed out',
      'If nobody answers before the approval times out, the card turns grey, the buttons go and it says what happened: the call did not run and the script got a refusal. '
      'The run itself is not lost; what it does next depends on the script (see Paused, timed out).' + PLAN_WHY,
      thread(YOU, SAY, approval('expired'), 'none', height=760))
frame('codemode-approval-narrow', 'Code Mode: approval in a narrow window',
      'In a narrow window the card keeps its order and fills the width. Always allow this command stays at the left of the action line and Deny and Allow at the right; call previews are cut with an ellipsis.' + PLAN_WHY,
      thread(YOU, SAY, approval('pending'), 'wait', narrow=True, height=860))
frame('codemode-approval-script-narrow', 'Code Mode: approval with the script open, narrow',
      'The script box scrolls inside the card; lines that do not fit scroll sideways inside the box, never the page.' + PLAN_WHY,
      thread(YOU, SAY, approval('pending', expanded=True), 'wait', narrow=True, height=940))

# (b) run log --------------------------------------------------------------
frame('codemode-search', 'Code Mode: orbyn_code_search',
      'Search is one row in the thread, like any MCP call: the server, the tool and the question in quotes. Opened, it shows the arguments and the ranked tool paths, one per line, with the one-line description when detail is “summary”. '
      'A path is the tool name, so there is no second naming scheme. Search has no effect of its own and never asks.' + PLAN_WHY,
      thread('Which tool lets me message another thread?', None,
             steps('<div class="tg">%s<div class="cb">%s<div class="kvs"><b>query</b><span>send a message to a thread</span><b>detail</b><span>summary</span><b>limit</b><span>10</span></div>'
                   '<div class="cm-hits"><div class="cm-h">3 tools</div>'
                   '<div class="cm-hit"><b>orbyn_thread_send</b><span>Queue a message on a thread, with attachments from orbyn_attachment_add.</span></div>'
                   '<div class="cm-hit"><b>orbyn_thread_search</b><span>Threads in this project matching every word.</span></div>'
                   '<div class="cm-hit"><b>orbyn_thread_wait</b><span>Wait for a thread’s run to end, up to forty seconds; ended is false at the deadline.</span></div></div>%s</div></div>'
                   % (run_row('ok', 'orbyn_code_search', '0.1s', '· “send a message to a thread”'), '', foot('Read-only tool <span class="t4">·</span> 0.1s')),), 'none'))
frame('codemode-describe', 'Code Mode: orbyn_code_describe',
      'Describe returns TypeScript declarations for the paths asked. The block shows them as code. A path that does not exist, or that the caller may not use, is listed under Not available, never as an error. '
      'Argument descriptions arrive with the richer tool definitions (the last build step); until then a declaration has names and types only, and results are typed unknown.' + PLAN_WHY,
      thread('Show me how to call orbyn_thread_send.', None,
             steps('<div class="tg">%s<div class="cb"><div class="kvs"><b>paths</b><span>orbyn_thread_send, orbyn_thread_sned</span></div>'
                   '<div class="co nowrap"><span class="p">/** Queue a message on a thread, with attachments from orbyn_attachment_add. */</span>\n'
                   'declare function orbyn_thread_send(args: {\n  thread_id: string;\n  prompt: string;\n  attachment_ids?: string[];\n}): Promise&lt;unknown&gt;;</div>'
                   '<div class="cm-sec"><div class="cm-h">Not available · 1</div><div class="co"><span class="mono">orbyn_thread_sned</span></div></div>%s</div></div>'
                   % (run_row('ok', 'orbyn_code_describe', '0.1s', '· 2 paths'), foot('Read-only tool <span class="t4">·</span> 0.1s')),), 'none'))

RUN_HEAD = cm_head('Run ID %s' % runid())


def run_frame(fid, title, desc, state, du, tln, parts, footer, status='none', running=False, narrow=False, you=YOU, say=SAY, height=None, head=RUN_HEAD):
    inner = steps(run_block(state, 'orbyn_code_run', du, tln, parts, footer, head))
    frame(fid, title, desc + PLAN_WHY, thread(you, say, inner, status, running=running, narrow=narrow, height=height))


OKF = foot('Completed <span class="t4">·</span> 3.1s <span class="t4">·</span> 6 calls')
run_frame('codemode-run-running', 'Code Mode: run log while the script runs',
          'The row spins and its block fills in as calls finish. Each call is one line: its number, the tool, a state mark and a preview of what came back (up to 4 KiB is kept; the line shows the start). A call that is still running shows a spinner. '
          'Logs show what the script printed so far. The thread header says Running. A run has no cancel of its own in v1.',
          'run', '6s', '· 4 calls so far',
          script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_read', 'run', '', '')]) + logs_sec([]), foot('%s Running <span class="t4">·</span> 6s' % SPIN, None), status='run', running=True, height=780)
run_frame('codemode-run-completed', 'Code Mode: run log, completed',
          'A finished run shows the script excerpt, every call with its time, the lines the script printed and the value it returned, as JSON. The footer says Completed, how long it took and how many calls ran; Raw result opens the whole reply. '
          'One script replaced six model round trips, and each call is still in the audit trail under its own tool name.',
          'ok', '3.1s', '· 6 calls',
          script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_send', 'ok', '{"queued":true}', '0.3s'), call_row(6, 'orbyn_thread_list', 'ok', '3 threads', '0.1s')]) +
          logs_sec(['1 of 3 failed']) + result_sec('["t_52"]'), OKF, height=860)
run_frame('codemode-run-error-syntax', 'Code Mode: run log, error: syntax',
          'The code did not parse, so nothing ran: no calls, no logs. The row is red, the block names the kind (syntax) and the line, and shows the message. The script excerpt is the way to find the line. TypeScript type errors never stop a run; only code that does not parse does.',
          'fail', 'Failed', '· syntax error', script_box(12, True, script=SYNTAX_SCRIPT) + err_sec('syntax', 'Unexpected token “)”', 7) + logs_sec([]), foot('Failed <span class="t4">·</span> 0 calls'), height=700)
run_frame('codemode-run-error-runtime', 'Code Mode: run log, error: runtime',
          'The script threw an error nobody caught. Calls made before it stay in the list; Logs keep what was printed; the error block names the kind (runtime), the line and the message.',
          'fail', 'Failed', '· runtime error',
          script_box(5) + calls_sec(READ_ROWS[:2]) + logs_sec(['1 thread read']) + err_sec('runtime', 'TypeError: Cannot read properties of undefined (reading “id”)', 4), foot('Failed <span class="t4">·</span> 2 calls'), height=860)
run_frame('codemode-run-error-limit', 'Code Mode: run log, error: limit',
          'A sandbox limit ended the run. The block names the kind (limit) and shows the message as the core wrote it. The six texts are: “The script used more than its CPU time.”, “The script used more than its memory limit (heap).”, “The script used more than its stack limit.”, '
          '“A script may make 200 calls.”, “The run took longer than its time limit.” and “The script is over 65536 bytes.” Nothing hangs; the sandbox is gone the moment the run ends.',
          'fail', 'Failed', '· limit', script_box(5) + calls_sec(READ_ROWS[:1]) + logs_sec(['starting']) + err_sec('limit', 'The script used more than its CPU time.'), foot('Failed <span class="t4">·</span> 1 call'), height=800)
run_frame('codemode-run-error-denied', 'Code Mode: run log, error: denied',
          'The person declined a call and the script did not catch the refusal, so the run stopped. The call shows as Declined, and the block says denied with the gate’s own reason, word for word. A script that catches the refusal goes on instead (see Paused, declined, script goes on).',
          'fail', 'Failed', '· denied',
          script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_send', 'declined', 'Declined', '')]) + logs_sec(['1 of 3 failed']) + err_sec('denied', 'The person said no.'), foot('Failed <span class="t4">·</span> 5 calls'), height=900)

LONG_SCRIPT = SCRIPT[:]  # the long-script frame draws 412 lines; only the box differs
frame('codemode-run-long-script', 'Code Mode: run log, a long script',
      'A script can be up to 64 KiB. The block never prints it all: it shows the first lines and says how many lines and how much there is. Show all lines opens the whole script in a box that scrolls; the box is the same one the approval card uses.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('ok', 'orbyn_code_run', '8.4s', '· 112 calls',
                                       script_box(5, total=412, size='38 KiB', foot='Show all 412 lines · 38 KiB of 64 KiB') + calls_sec(READ_ROWS[:3] + [call_row(4, '…', 'skip', '109 more calls · Show all', '')], n=112) + logs_sec(['checked 100 threads']) + result_sec('["t_52","t_77"]'),
                                       foot('Completed <span class="t4">·</span> 8.4s <span class="t4">·</span> 112 calls'), RUN_HEAD)), 'none', height=860))
frame('codemode-run-long-logs', 'Code Mode: run log, a long log',
      'Logs keep at most 500 lines or 64 KiB. When there is more, the oldest lines are dropped and the block says so above the lines (the reply carries truncated: true). The newest lines are the ones kept, and the list stays pinned to its end.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('ok', 'orbyn_code_run', '4.0s', '· 9 calls',
                                       script_box(5) + calls_sec(READ_ROWS[:2], n=9) + logs_sec(['checked thread %d' % i for i in range(494, 499)] + ['checked thread 499', 'done'], note='Older lines were dropped. Showing the last 500 of 1,204.', count=500) + result_sec('null'),
                                       foot('Completed <span class="t4">·</span> 4.0s <span class="t4">·</span> 9 calls'), RUN_HEAD)), 'none', height=860))
frame('codemode-run-long-result', 'Code Mode: run log, a result that was cut',
      'A reply over 256 KiB is cut so it stays valid JSON: the result is replaced by a preview of its first 64 KiB with the size, and the block says so. A call whose own result is large keeps a 4 KiB preview in its line, and the line says how much was kept. '
      'The note tells the engine’s next script what to do: reduce the result inside the script.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('ok', 'orbyn_code_run', '2.2s', '· 2 calls',
                                       script_box(5) + calls_sec([call_row(1, 'orbyn_thread_list', 'ok', '3 threads', '0.1s'), call_row(2, 'orbyn_thread_read', 'ok', '{"id":"t_41",… 4 KiB of 180 KiB', '0.3s')]) + logs_sec([]) +
                                       result_sec('{"truncated":true,"bytes":311296,"preview":"[{\\"id\\":\\"t_41\\",…"}', note='The result was over 256 KiB. This is the first 64 KiB, as text.'),
                                       foot('Completed <span class="t4">·</span> 2.2s <span class="t4">·</span> 2 calls'), RUN_HEAD)), 'none', height=860))
run_frame('codemode-run-narrow', 'Code Mode: run log in a narrow window',
          'The same block in a narrow window: the width shrinks, the result preview of a call is cut with an ellipsis, and the script box scrolls sideways inside itself instead of widening the page.',
          'ok', '3.1s', '· 6 calls',
          script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_send', 'ok', '{"queued":true}', '0.3s'), call_row(6, 'orbyn_thread_list', 'ok', '3 threads', '0.1s')]) + logs_sec(['1 of 3 failed']) + result_sec('["t_52"]'), OKF, narrow=True, height=900)
run_frame('codemode-run-error-narrow', 'Code Mode: run log with an error, narrow',
          'The same error block in a narrow window; the message wraps and the kind stays in the title.',
          'fail', 'Failed', '· runtime error',
          script_box(5) + calls_sec(READ_ROWS[:2]) + err_sec('runtime', 'TypeError: Cannot read properties of undefined (reading “id”)', 4), foot('Failed <span class="t4">·</span> 2 calls'), narrow=True, height=860)


CSS2 = '''/* Code Mode run list (follow-up, docs/code-mode.md "Error texts"): one row per run. Scoped to codemode- sections; tokens only. */
section[id^="codemode-"] .cm-rl{display:flex;flex-direction:column;min-width:0}
section[id^="codemode-"] .cm-rr{display:flex;flex-direction:column;gap:3px;padding:9px 14px;border-bottom:1px solid var(--line);min-width:0}
section[id^="codemode-"] .cm-rr .l1{display:flex;align-items:center;gap:8px;min-width:0}
section[id^="codemode-"] .cm-rr .cm-st{margin-left:auto;display:inline-flex;align-items:center;gap:5px;font-size:12px;color:var(--t2);white-space:nowrap}
section[id^="codemode-"] .cm-rr .cm-st.pa{color:var(--amber-text)}
section[id^="codemode-"] .cm-rr .cm-st.er{color:var(--red)}
section[id^="codemode-"] .cm-rr .l2{font-size:11.5px;color:var(--t2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
section[id^="codemode-"] .cm-rr .l3{font:11.5px/1.5 var(--mono);font-variant-ligatures:none;color:var(--t2);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere}
section[id^="codemode-"] .cm-rn{padding:8px 14px;font-size:11.5px;color:var(--t2)}
'''


def first120(code):
    t = ' '.join(x.strip() for x in code.split('\n'))
    return t[:120] + ('…' if len(t) > 120 else '')


RUNS = [
    ('run_7c41e2', 'pa', 'pause', 'Paused', 'Started 12:41:08', 5, '\n'.join(SCRIPT)),
    ('run_3d90ab', '', 'check', 'Completed', '12:38:02 to 12:38:05', 3, 'const t = await tools.orbyn_thread_list({});\nreturn t.filter((x) => x.status === "failed").map((x) => x.id);'),
    ('run_b218f4', 'er', 'x', 'Error', '12:30:44 to 12:30:44', 0, '\n'.join(SYNTAX_SCRIPT)),
    ('run_0e63c7', '', 'check', 'Completed', '12:22:19 to 12:23:40', 112, 'const out = [];\nfor (const t of await tools.orbyn_thread_list({})) {\n  const r = await tools.orbyn_thread_read({ thread_id: t.id });\n  out.push(r.id);\n}\nreturn out;'),
]


def runs_panel():
    tabs = TABS.replace('ptab on" role="tab" tabindex="0" aria-selected="true"', 'ptab" role="tab" tabindex="0" aria-selected="false"', 1)
    new_tab = ('<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Code runs" title="Code runs">%s</span>' % ic('term'))
    assert tabs.count('<span class="padd"') == 1
    tabs = tabs.replace('<span class="padd"', new_tab + '<span class="padd"', 1)
    rows = ''
    for rid, cls, icn, label, when, n, code in RUNS:
        ico = SPIN if icn == 'spin' else ic(icn)
        rows += ('<div class="cm-rr" role="button" tabindex="0" aria-label="Run %s, %s"><div class="l1"><span class="cm-id">%s</span><span class="cm-st %s">%s%s</span></div>'
                 '<div class="l2">%s · %d calls</div><div class="l3">%s</div></div>' % (rid, label, rid, cls, ico, label, when, n, e(first120(code))))
    return ('<aside class="panel">%s<div class="phd2"><b>Code runs</b><span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span></div>'
            '<div class="pbody"><div class="cm-rl">%s<div class="cm-rn">Open a run to see its calls. Runs are kept for 7 days.</div></div></div></aside>' % (tabs, ic('more'), rows))


frame('codemode-runs-list', 'Code Mode: the list of runs',
      'One row per run for this thread: the run id, its status, when it started and ended, how many calls it made and the first 120 characters of the script. The list holds no calls; opening a run shows the same block as in the thread, with its calls and their 4 KiB previews, '
      'and a call’s full result is fetched on its own. Status is running, paused, completed or error; the error kind belongs to the run, not the list. There is no Stop: a paused run ends when its pending approval is declined. '
      'The list reads code_run.get and a per-thread list that do not exist yet. Where it opens is not settled, so it is drawn as a panel tab.' + PLAN_WHY,
      thread(YOU, SAY, steps('<div class="tg">%s</div>' % code_row_wait()), 'wait', panel=runs_panel(), height=700))

# (c) paused ---------------------------------------------------------------
PEND = ('<div class="cm-sec cm-pend"><div class="cm-h">Waiting on · 1</div><div class="cm-c cm-wait"><span class="ci"><span class="cm-w">%s</span></span><span class="cn">5</span>'
        '<span class="ct">orbyn_thread_send</span><span class="cr">call 5 · waiting for approval</span><span class="cd"></span></div></div>' % ic('pause'))
PAUSE_HEAD = cm_head('Run ID %s · paused' % runid())
frame('codemode-paused', 'Code Mode: paused, waiting for an approval',
      'After about 40 seconds the engine’s call returns status paused with the run id, because some engines give up on a tool call at about a minute. The run does not stop: a call held for approval stays held until it is answered or times out. '
      'The row says Paused in amber, the block lists what the run waits on, and the approval card sits below it, so the person answers in the same place. The thread header says Waiting for you.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('wait', 'orbyn_code_run', '<span class="am">Paused</span>', '· 4 calls done', PEND,
                                       foot('Paused <span class="t4">·</span> 42s', None), PAUSE_HEAD)) + approval('pending'), 'wait', height=1000))
frame('codemode-paused-resumed', 'Code Mode: approved, the run resumes',
      'The person allows the call. The approval collapses to Approved, the call finishes, and the engine’s next orbyn_code_run with the run id gets the run back: the row spins again, with the same run id, and the script goes on from where it was. '
      'One run can span several engine calls; the log keeps them as one block.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('run', 'orbyn_code_run', '58s', '· resumed', script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_send', 'ok', '{"queued":true}', '0.3s'), call_row(6, 'orbyn_thread_list', 'run', '', '')], n=6) + logs_sec(['1 of 3 failed']),
                                       foot('%s Running <span class="t4">·</span> 58s <span class="t4">·</span> resumed once' % SPIN, None), cm_head('Run ID %s · resumed after approval' % runid()))) +
             decided('allowed', 'orbyn_thread_send', 5, 'The call ran. The script continues.'), 'run', running=True, height=900))
frame('codemode-paused-completed', 'Code Mode: resumed and completed',
      'When the resumed run finishes, the block reads as any completed run, with one extra line in the footer: how long it waited for a person. The reply the engine reads is status completed with the result.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('ok', 'orbyn_code_run', '1m 04s', '· 6 calls', script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_send', 'ok', '{"queued":true}', '0.3s'), call_row(6, 'orbyn_thread_list', 'ok', '3 threads', '0.1s')], n=6) + logs_sec(['1 of 3 failed']) + result_sec('["t_52"]'),
                                       foot('Completed <span class="t4">·</span> 1m 04s <span class="t4">·</span> 6 calls <span class="t4">·</span> waited 52s for you'), cm_head('Run ID %s · resumed once' % runid())))
             , 'none', height=900))
frame('codemode-paused-denied-caught', 'Code Mode: declined, the script goes on',
      'Declining a held call throws a refusal into the script. Here the script caught it and went on, so the run completes: the declined call stays in the list as Declined, and the log shows what the script chose to do. '
      'A script that asks for the same call again makes the same request again; the card appears again and the person decides again.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('ok', 'orbyn_code_run', '1m 21s', '· 5 calls', script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_send', 'declined', 'Declined', '')], n=5) + logs_sec(['1 of 3 failed', 'send was declined, skipping']) + result_sec('["t_52"]'),
                                       foot('Completed <span class="t4">·</span> 1m 21s <span class="t4">·</span> 5 calls'), cm_head('Run ID %s · resumed once' % runid()))) + decided('denied', 'orbyn_thread_send', 5, 'The script got a refusal: denied.'), 'none', height=900))
frame('codemode-paused-expired', 'Code Mode: nobody answered',
      'An approval times out if nobody answers. The call did not run and the script got a refusal, exactly as if it were declined; the card turns to Expired. If the script does not catch it, the run ends with an error of kind denied, and the message is the gate’s timeout reason (the text shown here is a placeholder).' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('fail', 'orbyn_code_run', 'Failed', '· denied', script_box(5) + calls_sec(READ_ROWS + [call_row(5, 'orbyn_thread_send', 'declined', 'Expired', '')], n=5) + logs_sec(['1 of 3 failed']) + err_sec('denied', 'The approval timed out.'),
                                       foot('Failed <span class="t4">·</span> 5 calls'), cm_head('Run ID %s' % runid()))) + decided('expired', 'orbyn_thread_send', 5, 'Nobody answered. The call did not run.'), 'none', height=900))
def lost_frame(fid, title, desc, calls, message, tln, footer, height):
    frame(fid, title, desc + PLAN_WHY,
          thread(YOU, SAY, steps(run_block('fail', 'orbyn_code_run', 'Lost', tln, script_box(5) + calls_sec(calls, n=len(calls)) + err_sec('lost', message), footer, cm_head('Run ID %s' % runid()))), 'none', height=height))


lost_frame('codemode-paused-lost', 'Code Mode: the run was lost',
           'A live run exists only in the memory of one core process. If Orbyn restarted, resuming returns error: lost, and the block shows the core’s message as is. The message says what to do: the engine calls orbyn_code_run again with the same code and the run id, '
           'and the core replays the script from the start with the recorded results. Calls that finished do not run again, so no side effect repeats. The calls list shows what the record holds.',
           READ_ROWS, 'This run was lost when Orbyn restarted. Call orbyn_code_run again with the same code and run_id to replay it.', '· lost',
           foot('Lost <span class="t4">·</span> 4 calls recorded'), 860)
lost_frame('codemode-paused-lost-changed', 'Code Mode: the replay could not match',
           'The engine replayed the run, but the script was not the same, or it does not do the same calls in the same order. Calls are matched by number, tool and arguments, so the first mismatch ends the replay as error: lost, with the core’s message as is. '
           'Nothing was repeated; the recorded calls stay in the list.',
           READ_ROWS, "The script changed or is not repeatable, so the recorded calls can't be replayed.", '· lost',
           foot('Lost <span class="t4">·</span> 4 calls recorded'), 860)
lost_frame('codemode-paused-lost-inflight', 'Code Mode: a call was running at the restart',
           'A call that could change something was running when Orbyn restarted, and nobody can know whether it happened. The replay does not guess, so it ends as error: lost, with the core’s message as is. The call stays marked, and it is not run again.',
           READ_ROWS + [call_row(5, 'orbyn_thread_send', 'skip', 'Running when Orbyn restarted', '')], "A call that may have changed something was running when Orbyn restarted, so the run can't continue.", '· lost',
           foot('Lost <span class="t4">·</span> 4 calls done, 1 unknown'), 900)
frame('codemode-paused-narrow', 'Code Mode: paused in a narrow window',
      'The paused block and the approval card stack in the same order. The waiting line wraps under the call number.' + PLAN_WHY,
      thread(YOU, SAY, steps(run_block('wait', 'orbyn_code_run', '<span class="am">Paused</span>', '· 4 calls done', PEND, foot('Paused <span class="t4">·</span> 42s', None), PAUSE_HEAD)) + approval('pending'), 'wait', narrow=True, height=1000))

# (d) switch ---------------------------------------------------------------
def provider_page(on, codex=False):
    name, ver, login, loc = (('Codex · Personal', '0.140.0', 'Signed in with ChatGPT', '/opt/homebrew/bin/codex') if codex else ('Claude Code · Personal', '2.1.318', 'Signed in as sam@example.com', '/opt/homebrew/bin/claude'))
    pre = PROV_PREFIX  # keeps the source frame's 784 px so the whole section list shows
    ph = ('<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">%s Providers</span><h3 style="font-size:18px">%s</h3><div class="acts">'
          '<span class="ghost sm">%s Edit</span><span class="icb" role="button" aria-label="Close settings" title="Close settings">%s</span></div></div>' % (ic('left'), name, ic('edit'), ic('x', 'ic')))
    sub = ('Lets this engine write one short script that calls many Orbyn tools. Every call in the script still asks as usual.' + (' Codex also has its own code mode. Both work, and neither needs the other.' if codex else ''))
    row = ('<div class="grp" style="padding:18px 0 4px">Code Mode<span class="st planned" style="margin-left:6px">Planned</span></div>'
           '<div class="srow"><div class="lab2"><b>Use Code Mode</b><small>%s</small></div><span class="tgl%s" role="switch" aria-checked="%s"></span></div>'
           % (sub, ' on' if on else '', 'true' if on else 'false'))
    if on:
        row += ('<div class="srow" style="min-height:0"><div class="lab2"><small>Listed to this engine: <span class="mono">orbyn_code_search</span>, <span class="mono">orbyn_code_describe</span> and <span class="mono">orbyn_code_run</span>. '
                'Approvals, rules and Autopilot work as for any other call.</small></div></div>')
    else:
        row += '<div class="srow" style="min-height:0"><div class="lab2"><small>Off by default. The three tools are not listed to this engine.</small></div></div>'
    pad = ('<div class="pad" style="gap:0px"><div class="srow"><div class="lab2"><b>Version</b><small>%s</small></div><span class="ghost sm">Check for update</span></div>'
           '<div class="srow"><div class="lab2"><b>Login</b><small>%s</small></div><span class="ghost sm">Sign out</span></div>'
           '<div class="srow"><div class="lab2"><b>Location</b></div><span class="tin mono" style="width:250px">%s</span><span class="ghost sm">Show</span></div>%s'
           '<div class="grp" style="padding:18px 0 4px">Models</div>'
           '<div class="srow" style="min-height:40px;padding:4px 0"><div class="lab2"><b>%s</b></div><span class="tgl on"></span></div>'
           '<div class="srow" style="min-height:40px;padding:4px 0"><div class="lab2"><b>%s</b></div><span class="tgl on"></span></div></div>'
           % (ver, login, loc, row, 'GPT-5.5' if codex else 'Opus 5.5', 'GPT-5.5 mini' if codex else 'Sonnet 5.5'))
    # balanced tail: pad, r, split, ecol, main, ebody, app, stage
    return pre + ph + pad + '</div></div></div></main></div></div></div>'


frame('codemode-setting-off', 'Settings · Providers: Code Mode, off',
      'The switch is per engine, in that engine’s page (Settings › Providers › the engine). Off is the default. While it is off the engine is not shown the three Code Mode tools and cannot start a script. The row says what it does in one line and what stays true: every call in a script still asks as usual.' + PLAN_WHY,
      provider_page(False))
frame('codemode-setting-on', 'Settings · Providers: Code Mode, on',
      'On, the engine is shown orbyn_code_search, orbyn_code_describe and orbyn_code_run, and the row names them. Nothing else changes: approvals, rules, the permission mode and Autopilot work as for any call. The engine decides when a script is worth writing; there is no per-task switch.' + PLAN_WHY,
      provider_page(True))
frame('codemode-setting-codex', 'Settings · Providers: Code Mode on Codex',
      'Codex has its own code mode, which already sees Orbyn’s server as mcp__orbyn_engineering__*. Orbyn’s Code Mode works with it and does not depend on it; the row says so in one line.' + PLAN_WHY,
      provider_page(True, codex=True))


def provider_narrow():
    nav = ''.join('<div class="nav%s" style="height:28px">%s</div>' % (' on' if t == 'Providers' else '', t) for t in
                  ['General', 'Appearance', 'Chat', 'Diffs & pull requests', 'Keybindings', 'Providers', 'Tools and connectors', 'Threads', 'Scheduled tasks', 'Crew'])
    return ('<div class="stage"><div class="app uni has-side collapsed" style="width:560px;height:700px">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain "><div class="ecol"><div class="split sn-narrow">'
            '<div class="l"><div class="search">%s Find a setting</div><div class="sn-row">%s</div></div><div class="r"><div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">%s Providers</span>'
            '<h3 style="font-size:18px">Claude Code · Personal</h3><span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">%s</span></span></div>'
            '<div class="pad" style="gap:0px"><div class="grp" style="padding:12px 0 4px">Code Mode<span class="st planned" style="margin-left:6px">Planned</span></div>'
            '<div class="srow"><div class="lab2"><b>Use Code Mode</b><small>Lets this engine write one short script that calls many Orbyn tools. Every call in the script still asks as usual.</small></div><span class="tgl on" role="switch" aria-checked="true"></span></div>'
            '<div class="srow" style="min-height:0"><div class="lab2"><small>Listed to this engine: <span class="mono">orbyn_code_search</span>, <span class="mono">orbyn_code_describe</span> and <span class="mono">orbyn_code_run</span>.</small></div></div>'
            '<div class="grp" style="padding:18px 0 4px">Models</div><div class="srow" style="min-height:40px;padding:4px 0"><div class="lab2"><b>Opus 5.5</b></div><span class="tgl on"></span></div></div></div></div></div></main></div></div></div>'
            % (TB_NARROW, ic('search'), nav, ic('left'), ic('x', 'ic')))


frame('codemode-setting-narrow', 'Settings · Providers: Code Mode in a narrow window',
      'Below 600 px the section list becomes one row above the page, as in every settings page. The row keeps its switch at the right; the description wraps.' + PLAN_WHY, set_height(provider_narrow(), 620))

TGR = lambda name, small, st='Ready', planned=False: ('<div class="tgr">%s<span class="tgn"><b class="mono" style="font-size:12px">%s</b><small>%s</small></span><span class="tgs"><span class="tgrd">%s %s</span></span></div>' % (ic('wrench'), name, small, ic('check'), st)) if not planned else ('<div class="tgr">%s<span class="tgn"><b class="mono" style="font-size:12px">%s</b><small>%s</small></span><span class="tgs"><span class="tgrd">%s %s</span><span class="st planned" style="height:18px;padding:0 7px;font-size:11px"><i class="sd"></i>Planned</span></span></div>' % (ic('wrench'), name, small, ic('check'), st))
TGH = lambda name, n, open_=True: '<div class="tgh" role="button" tabindex="0" aria-expanded="%s">%s<span>%s</span><span class="tgcnt">%s</span></div>' % ('true' if open_ else 'false', ic('down' if open_ else 'right'), name, n)


def panel(engine, body, title='Tools'):
    return ('<aside class="panel">%s<div class="phd2"><b>%s</b><span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span></div>'
            '<div class="pbody"><div class="tgtools"><div class="tgeng"><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>%s<span class="icb" role="button" aria-label="Tools and connectors settings">%s</span></div>%s</div></div></aside>'
            % (TABS, title, ic('more'), engine[0], engine, ic('gear'), body))


frame('codemode-tools-listed', 'Tools tab: the three Code Mode tools',
      'With Code Mode on for the engine, the Tools tab’s Orbyn group lists the three tools next to the others, each marked Planned until Code Mode ships. With it off they are not in the list. The tab only reports what the engine was given; it has no switches.' + PLAN_WHY,
      thread(YOU, SAY, steps('<div class="tg">%s</div>' % run_row('ok', 'orbyn_code_run', '3.1s', '· 6 calls', ) ), 'none',
             panel=panel('Claude Code · reported when this run started',
                   TGH('Built-in', 11, False) + TGH('Orbyn', 60) + TGR('orbyn_code_search', 'Ranked tool paths for a short question', planned=True) + TGR('orbyn_code_describe', 'TypeScript declarations for tools', planned=True) + TGR('orbyn_code_run', 'Run a short script that calls tools', planned=True) +
                   TGR('orbyn_thread_list', 'Threads in this project.') + TGR('orbyn_thread_read', 'A thread and its recent text.') + '<div class="tgnote">57 more Orbyn tools.</div>' + TGH('Your MCP servers', 2, False) + TGH('Skills', 39, False)), height=700))
frame('codemode-simple-task', 'Code Mode: a simple task stays a plain call',
      'There is no switch for simple tasks. With Code Mode on, the engine decides whether a script is worth it; for one read it just calls the tool, and the thread shows an ordinary tool row. Nothing in Orbyn bypasses or forces Code Mode, which is why the setting is the only switch.' + PLAN_WHY,
      thread('What does the first thread say?', 'It says the redirect now uses <code>next</code> when it points inside the app.',
             steps('<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false" aria-label="orbyn_engineering orbyn_thread_read 0.2s"><span class="tic">%s</span><span class="lb"><span class="tla">orbyn_engineering</span><span class="tlb">orbyn_thread_read</span><span class="tln">· t_41</span></span><span class="du">0.2s</span><span class="chev">%s</span></div></div>' % (ic('plug'), ic('right'))), 'none'))

# (e) Crew worker ----------------------------------------------------------
WORKER = 'Add a test for the redirect'
WS = STATUS['none']


def worker_header_title():
    return WORKER


WALLOWED = (TGH('Orbyn · allowed for this worker', '') +
            TGR('orbyn_worktree_status', 'This checkout’s branch and uncommitted files.') + TGR('orbyn_worktree_list', 'Worktrees of this project.') + TGR('orbyn_environment_read', 'This environment.') +
            TGR('orbyn_attachment_add', 'Its own thread only.') + TGR('orbyn_attachment_discard', 'Its own thread only.') + TGR('orbyn_preview_*', 'Its preview tabs.') +
            TGR('orbyn_code_search', 'Lists only what this worker may call.', planned=True) + TGR('orbyn_code_describe', 'Only tools this worker may call.', planned=True) + TGR('orbyn_code_run', 'Every call inside is checked again.', planned=True) +
            '<div class="tgnote">Anything else is refused: “A crew worker cannot use <i>tool</i>.”</div>' + TGH('Crew', 5, False))
frame('codemode-worker-tools', 'Crew worker: the tools it may call, with Code Mode',
      'A Crew worker has a short allow list: its preview tabs, the worktree and environment it works in, its own attachments and the crew bus. The three Code Mode tools are added to it on purpose, one by one. '
      'A script in a worker holds to the same list on every call: a name that is not on it is refused even if the script was never shown it. The list is what the Tools tab would read for a worker thread; today the tab does not mark a worker’s list, so this is Planned.' + PLAN_WHY,
      thread('Add a test that checks the redirect keeps the next parameter.', None, steps('<div class="tg">%s</div>' % run_row('ok', 'orbyn_worktree_status', '0.1s', '')), 'run', running=True, name=WORKER, branch='crew/redirect', panel=panel('Claude Code · Crew worker', WALLOWED), height=760))
frame('codemode-worker-tools-narrow', 'Crew worker: allowed tools, narrow',
      'Narrow, the worker’s tool list is the whole panel body and each line keeps its name and one short line.' + PLAN_WHY,
      '<div class="stage"><div class="app uni has-side collapsed" style="width:560px;height:640px">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain "><div class="ecol">%s<div class="tl" style="padding:0 16px">%s</div></div></main></div></div></div>'
      % (TB_NARROW, header('Redirect test', 'none', 'crew/redirect'), '<div class="tgtools"><div class="tgeng"><span class="pl" style="background:var(--sel);color:var(--t1)">C</span>Claude Code · Crew worker</div>' + WALLOWED + '</div>'))
frame('codemode-worker-search', 'Crew worker: search names only what it may call',
      'In a worker thread, orbyn_code_search and orbyn_code_describe list only tools the worker may call, so a worker never reads the name of a tool it cannot use. Asking for “send a message to a thread” finds nothing that is allowed, and says so; describe lists the same name under Not available.' + PLAN_WHY,
      thread('Tell the lead the test is ready.', None,
             steps('<div class="tg">%s<div class="cb"><div class="kvs"><b>query</b><span>send a message to a thread</span><b>detail</b><span>summary</span></div>'
                   '<div class="cm-hits"><div class="cm-h">0 tools</div><div class="co mute">Nothing this worker may call matches.</div></div>%s</div></div>'
                   % (run_row('ok', 'orbyn_code_search', '0.1s', '· “send a message to a thread”'), foot('Read-only tool <span class="t4">·</span> 0.1s'))), 'run', running=True, name=WORKER, branch='crew/redirect', height=700))
WSCRIPT = ['const s = await tools.orbyn_worktree_status({});',
           'await tools.orbyn_thread_send({',
           '  thread_id: "t_41",',
           '  prompt: "The test is ready.",',
           '});']
SCRIPT_BACKUP = SCRIPT[:]
SCRIPT[:] = WSCRIPT + ['return s;']
_sha = SHA
SHA = '9b41d7…2c0'
_wbox = script_box(5, total=6, size='168 B')
SHA = _sha
SCRIPT[:] = SCRIPT_BACKUP
frame('codemode-worker-refused', 'Crew worker: an inner call the worker may not make',
      'Inside a worker’s script, orbyn_thread_send is refused before the approval gate: no card appears, because there is nothing to ask a person about. The call shows as Refused with the app’s own message, and its error code is invalid '
      '(a person’s decline is denied). The script did not catch it, so the run ends with a runtime error. The worker cannot widen its reach by writing a script.' + PLAN_WHY,
      thread('Tell the lead the test is ready.', None, steps(run_block('fail', 'orbyn_code_run', 'Failed', '· runtime error',
             _wbox + calls_sec([call_row(1, 'orbyn_worktree_status', 'ok', '{"branch":"crew/redirect",…', '0.1s'), call_row(2, 'orbyn_thread_send', 'fail', 'Refused', '')], n=2) +
             err_sec('runtime', 'A crew worker cannot use orbyn_thread_send.', 2, extra='<div class="cm-note" style="padding-top:0">Error code: invalid</div>'),
             foot('Failed <span class="t4">·</span> 2 calls'), cm_head('Run ID %s · Crew worker' % runid('run_a21b90')))), 'none', name=WORKER, branch='crew/redirect', height=800))

# ---------------------------------------------------------------- stylesheet block (scoped, last in the stylesheet)
CSS = '''/* Code Mode frames (2026-11-21, docs/code-mode.md): script box, call rows, run sections. Scoped to codemode- sections; tokens only. */
section[id^="codemode-"] .cm-sc{background:var(--main);box-shadow:0 0 0 1px var(--line);border-radius:10px;overflow:hidden;min-width:0}
section[id^="codemode-"] .cb>.cm-sc{box-shadow:none;border-radius:0}
section[id^="codemode-"] .cm-sh{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 12px;font-size:11.5px;color:var(--t2);border-bottom:1px solid var(--line)}
section[id^="codemode-"] .cm-id{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2);white-space:nowrap}
section[id^="codemode-"] .cm-sb{padding:6px 12px;font:11.5px/1.65 var(--mono);font-variant-ligatures:none;color:var(--t1);white-space:pre;overflow-x:auto;overflow-y:hidden}
section[id^="codemode-"] .cm-sb .p{color:var(--t3)}
section[id^="codemode-"] .cm-sb.cm-cap{max-height:104px;-webkit-mask-image:linear-gradient(#000 calc(100% - 30px),transparent);mask-image:linear-gradient(#000 calc(100% - 30px),transparent)}
section[id^="codemode-"] .cm-sb.cm-scr{max-height:260px;overflow:auto}
section[id^="codemode-"] .cm-sf{display:flex;padding:2px 6px;border-top:1px solid var(--line)}
section[id^="codemode-"] .cm-sf .bt{display:inline-flex;align-items:center;gap:5px;height:24px;padding:0 7px;border-radius:7px;color:var(--t2);font-size:11.5px;white-space:nowrap}
section[id^="codemode-"] .cm-calls,section[id^="codemode-"] .cm-sec,section[id^="codemode-"] .cm-hits{display:flex;flex-direction:column;min-width:0}
section[id^="codemode-"] .cm-calls{padding:4px 0}
section[id^="codemode-"] .cm-h{padding:6px 12px 2px;font-size:11.5px;color:var(--t2)}
section[id^="codemode-"] .cm-note{padding:0 12px 4px;font-size:11.5px;color:var(--t2)}
section[id^="codemode-"] .cm-c{display:grid;grid-template-columns:14px 16px auto minmax(0,1fr) auto;align-items:center;column-gap:8px;min-height:24px;padding:0 12px;font-size:12px;color:var(--t2);min-width:0}
section[id^="codemode-"] .cm-c .ci{display:grid;place-items:center;color:var(--t3)}
section[id^="codemode-"] .cm-c .cn{font-family:var(--mono);font-size:11px;color:var(--t3);text-align:right}
section[id^="codemode-"] .cm-c .ct{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t1);white-space:nowrap}
section[id^="codemode-"] .cm-c .cr{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
section[id^="codemode-"] .cm-c .cd{font-family:var(--mono);font-size:11px;color:var(--t3);white-space:nowrap}
section[id^="codemode-"] .cm-x,section[id^="codemode-"] .cm-fail .cr,section[id^="codemode-"] .cm-declined .cr{color:var(--red)}
section[id^="codemode-"] .cm-w,section[id^="codemode-"] .cm-wait .cr{color:var(--amber-text)}
section[id^="codemode-"] .cm-err .cm-h{color:var(--red)}
section[id^="codemode-"] .cm-pend .cm-c{min-height:26px}
section[id^="codemode-"] .cm-hit{display:flex;flex-direction:column;gap:1px;padding:4px 12px}
section[id^="codemode-"] .cm-hit b{font:500 11.5px var(--mono);font-variant-ligatures:none;color:var(--t1)}
section[id^="codemode-"] .cm-hit span{font-size:12px;color:var(--t2)}
section[id^="codemode-"] .cm-apr .cm-calls{border-radius:10px;background:var(--main);box-shadow:0 0 0 1px var(--line);margin-top:2px}
section[id^="codemode-"] .cm-always{margin:2px 0 0;text-align:right;font-size:11.5px;color:var(--t2)}
section[id^="codemode-"] .cm-closed{background:var(--raise);border-color:var(--line2)}
section[id^="codemode-"] .cm-closed .lab{color:var(--t2)}
section[id^="codemode-"] .cm-closed .lab .dot{background:var(--t3)}
section[id^="codemode-"] .cm-done{display:flex;flex-direction:column;gap:4px;padding:10px 12px;border-radius:12px;background:var(--raise)}
section[id^="codemode-"] .cm-done .apr-tg{display:flex;align-items:center;gap:10px;font-family:var(--mono);font-size:12px;color:var(--t1)}
section[id^="codemode-"] .cm-done .apr-tg .ic{color:var(--t3)}
section[id^="codemode-"] .cm-callno{margin-left:auto;font-size:11.5px;color:var(--t2)}
section[id^="codemode-"] .cm-done .apr-res{margin:0;display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--t1)}
section[id^="codemode-"] .cm-sub{margin:0;font-size:12px;color:var(--t2)}
'''
if UPDATE:
    out = src
    ids = [f[0] for f in FRAMES]
    assert len(ids) == len(set(ids)) and all(i.startswith('codemode-') for i in ids)
    if 'Code Mode run list (follow-up' not in out:
        assert out.index('</style>') < out.index('<div class="wrap">')
        out = out.replace('</style>', CSS2 + '</style>', 1)
    else:  # the block is ours: keep it equal to this file
        c0 = out.index('/* Code Mode run list (follow-up')
        c1 = out.index('</style>', c0)
        out = out[:c0] + CSS2 + out[c1:]
    added = changed = 0
    prev = None
    for fid, blk in FRAMES:
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(fid), out, re.S)
        if m:
            if m.group(0) != blk:
                out = out[:m.start()] + blk + out[m.end():]
                changed += 1
        else:
            assert prev, 'no section before %s to insert after' % fid
            pm = re.search(r'<section id="%s">.*?</section>' % re.escape(prev), out, re.S)
            out = out[:pm.end()] + blk + out[pm.end():]
            title = re.search(r'<h2>(.*?)(?:<span|</h2>)', blk).group(1)
            tp = re.search(r'<a href="#%s">.*?</a>' % re.escape(prev), out)
            assert tp
            out = out[:tp.end()] + '<a href="#%s">%s</a>' % (fid, re.sub('<[^>]+>', '', title)) + out[tp.end():]
            added += 1
        prev = fid
    if added:
        mm = re.search(r'(\d+) screens, each drawn', out)
        n = int(mm.group(1))
        assert out.count('<section id=') == n + added
        out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
    if out == src:
        print('codemode frames already up to date: nothing to do')
        sys.exit(0)
    open(PATH, 'w', encoding='utf-8').write(out)
    print('Code Mode frames updated: %d changed, %d added' % (changed, added))
    sys.exit(0)

out = src
assert out.index('</style>') < out.index('<div class="wrap">')
out = out.replace('</style>', CSS + '</style>', 1)

# ---------------------------------------------------------------- insert: a new group at the end of the page, TOC links, count
ids = [f[0] for f in FRAMES]
assert len(ids) == len(set(ids)) and all(i.startswith('codemode-') for i in ids)
body = '\n  <p class="group-h">Code Mode (Planned)</p>' + ''.join(f[1] for f in FRAMES)
anchor = '\n  <p class="note">Sample data, not a real workspace.'
assert out.count(anchor) == 1
out = out.replace(anchor, body + anchor, 1)
toc_end = '</nav>'
assert out.count(toc_end) == 1
out = out.replace(toc_end, ''.join('<a href="#%s">%s</a>' % (i, re.sub('<[^>]+>', '', t)) for i, t in
                                   [(f[0], re.search(r'<h2>(.*?)(?:<span|</h2>)', f[1]).group(1)) for f in FRAMES]) + toc_end, 1)
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + len(FRAMES)
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + len(FRAMES)), 1)
open(PATH, 'w', encoding='utf-8').write(out)
print('Code Mode frames added: %d -> %d screens (%d frames)' % (n, n + len(FRAMES), len(FRAMES)))
