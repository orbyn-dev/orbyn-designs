#!/usr/bin/env python3
"""Engineer page, pass 132: two groups of NEW frames, and the captions that went stale beside them.

(1) Code Mode, Cancel run. The service has POST /api/code-runs/{id}/cancel (Person-class, no body, answers the updated run record; app
    origin/main f7bb43533: crates/orbynd/src/routes/code_mode.rs, crates/orbyn-core/src/tools/mcp/code/record.rs::code_run_cancel,
    docs/code-mode.md "Cancel", crates/orbyn-core/src/crew/tests/code_mode.rs, crates/orbynd/tests/code_mode.rs). The web has no call to it
    (web/src/features/codemode/api.ts) and no button; it does draw the cancelled END state (RunBlock.tsx: error.kind "cancelled" gives the
    footer word Cancelled and "Error · cancelled"; RunBlock.test.tsx "says a cancelled run was cancelled, never failed").
      codemode-cancel-run (Planned), -narrow (Planned), -cancelling (Planned), -failed (Planned, 409 run_finished),
      -failed-person (Planned, 403 person_required), -cancelled (Beta: the end state is built, only the button that leads there is not).
(2) Rewind, "Edit from here" on Claude Code (core #1267 and #1277: native rewind through open resumeAt; POST /api/threads/{id}/rewind
    {run_id, restore_files} answers 204 and no body; the logged CUSTOM thread.rewound event carries {through, native: true} only when the engine
    went back in its own session). The web reads the event's name only (product/timeline/projection.ts LIFECYCLE_NOTES).
      rewind-edit-menu (Beta), -menu-running (Beta): the hover actions as MessageActions.tsx draws them.
      rewind-edit-confirm, -confirm-narrow, -running, -error, -went-back, -reran (Planned): wording and states the code supports.
Six existing host-claude-history-* frames and codemode-run-running get a corrected caption (and two strings in the outcomes pair) because
their captions said the core has no native Claude rewind or that there was nothing to point at.
Idempotent: does nothing once codemode-cancel-run exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

if 'id="codemode-cancel-run"' in out:
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:100], text.count(old))
    return text.replace(old, new)


HEAD_RE = re.compile(r'(<section id=")([^"]*)("><h2>)(.*?)(<span class="sbb-label">)([^<]*)(</span></h2><p>)(.*?)(</p>)', re.S)


def parts(s):
    m = HEAD_RE.match(s)
    assert m, s[:120]
    return m


def retitle(s, sid, title, label, caption):
    m = parts(s)
    return s[:m.start()] + m.group(1) + sid + m.group(3) + title + m.group(5) + label + m.group(7) + caption + m.group(9) + s[m.end():]


def caption_of(s):
    return parts(s).group(8)


def set_caption(s, caption):
    m = parts(s)
    return s[:m.start(8)] + caption + s[m.end(8):]


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def icb(label, icon, on=False, off=False):
    return ('<span class="icb%s" role="button"%s aria-label="%s" style="width:24px;height:24px%s">%s</span>'
            % (' on' if on else '', ' aria-disabled="true"' if off else '', label, ';opacity:.45' if off else '', svg(icon)))


N0 = len(re.findall(r'<section id=', src))
assert N0 >= 1595, N0

# ======================================================================================================== sources
APP = 'app origin/main f7bb43533'
SRC_CANCEL = (' Source (%s): POST /api/code-runs/{id}/cancel in crates/orbynd/src/routes/code_mode.rs (Person-class, no body, answers the updated run record), '
              'Core::code_run_cancel in crates/orbyn-core/src/tools/mcp/code/record.rs, docs/code-mode.md (Cancel), '
              'web/src/features/codemode (RunBlock.tsx, CallList.tsx, api.ts; no cancel call exists there).' % APP)
CORE_TESTS = 'crates/orbyn-core/src/crew/tests/code_mode.rs'
ROUTE_TESTS = 'crates/orbynd/tests/code_mode.rs'
SRC_REWIND = (' Source (%s): POST /api/threads/{id}/rewind in crates/orbynd/src/routes/checkpoints.rs, Core::rewind_thread in '
              'crates/orbyn-core/src/conversation/checkpoints.rs, HostDriver::revert_session in agents/driver/host/driver.rs, docs/architecture.md and '
              'docs/engine-host-protocol.md (Native Claude rewind), web/src/features/thread/MessageActions.tsx, web/src/product/timeline/projection.ts.' % APP)

# ======================================================================================================== 1. Code Mode, Cancel run
run = sec(out, 'codemode-run-running').group(0)
CM_OLD = '<div class="cm"><span class="pr"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg></span><span class="cx sans">Run ID <span class="cm-id">run_7c41e2</span></span></div>'
assert run.count(CM_OLD) == 1
HEIGHT_OLD = '<div class="app uni has-side" style="height:760px">'
assert run.count(HEIGHT_OLD) == 1

BTN_IDLE = '<span class="ghost sm" role="button" tabindex="0" aria-label="Cancel run" style="flex:none;align-self:center;font-family:var(--sans)">Cancel run</span>'
BTN_BUSY = ('<span class="ghost sm" role="button" aria-disabled="true" aria-busy="true" aria-label="Cancelling" style="flex:none;align-self:center;font-family:var(--sans);opacity:.55">'
            '<i class="spin" aria-label="Working"></i>Cancelling</span>')
CM_HEAD = CM_OLD[:-len('</div>')]


def cm_row(btn):
    return CM_HEAD + btn + '</div>'


def err_row(text):
    return ('<div role="alert" style="display:flex;align-items:flex-start;gap:8px;padding:0 12px 8px;font:12.5px/1.5 var(--sans);color:var(--red)">'
            + svg('i-alert') + '<span style="flex:1;min-width:0;overflow-wrap:anywhere">%s</span></div>' % text)


def wide(btn, extra='', height=760):
    s = once(run, CM_OLD, cm_row(btn) + extra)
    return once(s, HEIGHT_OLD, '<div class="app uni has-side" style="height:%dpx">' % height)


# the narrow shell is the one codemode-run-narrow draws (sidebar collapsed, 640 px)
nar = sec(out, 'codemode-run-narrow').group(0)
NAR_PREFIX = nar[nar.index('<div class="stage">'):nar.index('<main')]
assert 'width:640px;height:850px' in NAR_PREFIX and nar.count('<aside') == 0
RUN_MAIN_TO_END = run[run.index('<main'):]
assert RUN_MAIN_TO_END.endswith('</main></div></div></div></section>')


def narrow(btn, height=800):
    main = once(run[run.index('<main'):], CM_OLD, cm_row(btn))
    return NAR_PREFIX.replace('height:850px', 'height:%dpx' % height) + main


def cm_frame(sid, title, label, caption, body):
    return retitle(run[:run.index('<div class="stage">')] + body, sid, title, label, caption)


def stage_of_wide(s):
    return s[s.index('<div class="stage">'):]


new_html = {}

# --- 1a. the button on a running run
c = ('Planned, not built: the Cancel run button. It sits at the right end of the run block’s own header line (the Run ID line, where the block already draws '
     'its plug mark and the run id); RunBlock.tsx draws no action there today. It is a small secondary button, the same as Try again and Back to devices elsewhere, with no icon. '
     'It is a person action: the service answers it only to the person (POST /api/code-runs/{id}/cancel is Person-class, and the web already sends the person key on this route, api/personKey.ts), '
     'and no MCP tool, script or Crew worker can cancel (%s::no_tool_or_script_can_cancel_a_run). It shows while the record says running or paused, the two states the service cancels, and on no settled block. '
     'It does not ask first, as Stop in the composer does not (useStopRun.ts); the run ends when the service answers, and a call whose effect was already in flight may still finish that effect (docs/code-mode.md, Cancel). '
     'Open question for the lead: whether this should confirm, as Stop for an engine host process does (HostProcesses.tsx, danger Stop with cancel focus). '
     'The thread’s own turn is not stopped by it: the engine is handed the cancelled reply and goes on. The runs list has no row action in code (RunsList.tsx has only the row that opens the run), so none is drawn there. '
     'A paused run carries the same button; cancelling it denies the approvals it waits on with the reason “The run was cancelled.” (::a_paused_run_with_a_pending_approval_is_cancelled_and_the_approval_is_denied); no separate frame.' % CORE_TESTS + SRC_CANCEL)
new_html['codemode-cancel-run'] = cm_frame('codemode-cancel-run', 'Code Mode: Cancel run on a running script', 'Planned', c, stage_of_wide(wide(BTN_IDLE)))

c = ('Planned, not built: the same button in a 640 px window. The Run ID line stays one row at this width, with the button at its right end. '
     'Everything else is the narrow run block of codemode-run-narrow, drawn while the script runs. Person-only, no confirm; see codemode-cancel-run for the route, who can press it and what it does to the thread.' + SRC_CANCEL)
new_html['codemode-cancel-run-narrow'] = cm_frame('codemode-cancel-run-narrow', 'Code Mode: Cancel run in a narrow window', 'Planned', c, narrow(BTN_IDLE))

# --- 1b. the request is out
c = ('Planned, not built: while the request is out the button is disabled, shows a spinner and says Cancelling (the app’s busy button: disabled and aria-busy, as the Load more buttons say Loading). '
     'Nothing else on the block moves yet: the footer still says Running and the last call still spins, because the service answers only after it has stopped the script (the route waits up to 2 seconds for the task to drop, docs/code-mode.md) and the answer is the updated run record, '
     'which the block then draws (codemode-cancel-run-cancelled). A second press cannot happen while busy; if it did, the service would answer the same record and write nothing new (%s::two_concurrent_cancels_answer_the_record_once).' % CORE_TESTS + SRC_CANCEL)
new_html['codemode-cancel-run-cancelling'] = cm_frame('codemode-cancel-run-cancelling', 'Code Mode: Cancel run, cancelling', 'Planned', c, stage_of_wide(wide(BTN_BUSY)))

# --- 1c. it failed
c = ('Planned, not built: when the service refuses, the button comes back and a red line under the Run ID line says the service’s own sentence, as the app’s other inline errors do (ConfirmDialog and ApprovalCard show the failure’s message as text). '
     'Drawn: 409 run_finished, “This run already ended.”, what the person gets when the run finished between the last read and the press, or when the record still says running but the run is no longer live here (after a restart): '
     '%s::a_finished_run_is_not_cancellable_and_unknown_or_lost_runs_are_not. The block is drawn stale on purpose: it repaints from the record on its next read (useCodeRun reads again every 2 seconds while the run is not over). '
     'The other answers: 404 not_found, “run not found”, for an unknown or malformed id (same test); 403 person_required and desktop_required (codemode-cancel-run-failed-person); 400 invalid_input, “This route takes no body.”, cannot happen from the web, which sends no body. '
     'Open question for Eng 1: the web’s Code Mode client turns every 404 into “not offered” for its reads (api.ts orNull); what the cancel call does with a 404 is not decided.' % CORE_TESTS + SRC_CANCEL)
new_html['codemode-cancel-run-failed'] = cm_frame('codemode-cancel-run-failed', 'Code Mode: Cancel run, the run had already ended', 'Planned', c,
                                                  stage_of_wide(wide(BTN_IDLE, err_row('This run already ended.'), 780)))

c = ('Planned, not built: 403 person_required, “This action needs the person at the desktop app.” A caller that has no person key gets it (a page with no desktop shell behind it); a service started without a shell answers 403 desktop_required, '
     '“This action is only available in the desktop app.” instead. Nothing was cancelled and the run goes on. Tests: %s::cancel_needs_the_person_key_like_every_person_route and ::a_shell_less_service_answers_desktop_required. '
     'The wording is the service’s own and the line shows it unchanged. Open question for Eng 1: whether the button should be left out when the page has no person key, instead of failing on the press; the page can tell (api/personKey.ts).' % ROUTE_TESTS + SRC_CANCEL)
new_html['codemode-cancel-run-failed-person'] = cm_frame('codemode-cancel-run-failed-person', 'Code Mode: Cancel run, only the person can cancel', 'Planned', c,
                                                         stage_of_wide(wide(BTN_IDLE, err_row('This action needs the person at the desktop app.'), 780)))

# --- 1d. the end state (built)
ROW5_OLD = ('<div class="cm-c cm-run"><span class="ci"><i class="spin" aria-label="Working"></i></span><span class="cn">5</span><span class="ct">orbyn_thread_read</span><span class="cr"></span><span class="cd"></span></div>')
ROW5_NEW = ('<div class="cm-c cm-fail"><span class="ci"><span class="cm-x">' + svg('i-x') + '</span></span><span class="cn">5</span><span class="ct">orbyn_thread_read</span><span class="cr">Failed</span><span class="cd"></span></div>')
LOGS_OLD = '<div class="cm-sec"><div class="cm-h">Logs · 0</div><div class="co"><span class="t3">No output.</span></div></div>'
FOOT_OLD = '<div class="cf"><span class="tfm"><i class="spin" aria-label="Working"></i> Running <span class="t4">·</span> 6s</span></div>'
ERR_SEC = '<div class="cm-sec cm-err"><div class="cm-h">Error · <span class="mono">cancelled</span></div><div class="co" style="font-family:var(--sans);font-size:12.5px;color:var(--t1)">The run was cancelled.</div></div>'
FOOT_NEW = ('<div class="cf"><span class="tfm">Cancelled <span class="t4">·</span> 5 calls</span><span class="bt" role="button" aria-label="Raw result">' + svg('i-doc') + '<span class="t">Raw result</span></span></div>')
TCR_OLD = ('<div class="tcr s-run is-open" role="button" tabindex="0" aria-expanded="true" aria-label="orbyn_engineering orbyn_code_run · 4 calls so far"><span class="tic"><i class="spin" aria-label="Working"></i></span>'
           '<span class="lb"><span class="tla">orbyn_engineering</span><span class="tlb">orbyn_code_run</span><span class="tln">· 4 calls so far</span></span><span class="du">6s</span>')
TCR_NEW = ('<div class="tcr s-fail is-open" role="button" tabindex="0" aria-expanded="true" aria-label="orbyn_engineering orbyn_code_run · cancelled"><span class="tic">' + svg('i-plug') + '</span>'
           '<span class="lb"><span class="tla">orbyn_engineering</span><span class="tlb">orbyn_code_run</span><span class="tln">· cancelled</span></span><span class="du">Cancelled</span>')
done = run
for old, new in ((ROW5_OLD, ROW5_NEW), (LOGS_OLD, LOGS_OLD + ERR_SEC), (FOOT_OLD, FOOT_NEW), (TCR_OLD, TCR_NEW), (HEIGHT_OLD, '<div class="app uni has-side" style="height:820px">')):
    done = once(done, old, new)
c = ('Beta: the end state is built; Planned: the Cancel run button that leads here (codemode-cancel-run). A cancelled run is not a fifth status: the record’s status is error and its error kind is cancelled, with the message “The run was cancelled.” '
     '(contracts CodeRunStatus has running, paused, completed and error only; CodeRunError.kind lists cancelled). RunBlock draws it as Cancelled in the footer, never Failed, with the calls so far and the error line “Error · cancelled”, and the thread row says “· cancelled” and Cancelled '
     '(RunBlock.test.tsx “says a cancelled run was cancelled, never failed”, model.test.ts rowSummary). Calls that already ran stay listed as they were; the call that was in flight is recorded failed with the cancel’s reason, so it reads Failed, and its effect may still have happened (docs/code-mode.md, Cancel). '
     'Nothing resumes: a cancelled run is never resumed or replayed, even after a restart (%s::a_cancelled_run_cannot_be_resumed_or_replayed_even_after_a_restart), and a late answer from a call changes nothing (::a_late_call_answer_after_a_cancel_changes_nothing). '
     'In the list of runs the same run reads Error: CodeRunSummary carries no error kind, so the list cannot say Cancelled (RunsList.tsx). The thread header still says Running because the thread’s own turn goes on with the cancelled reply (read from the code, not run).' % CORE_TESTS + SRC_CANCEL)
new_html['codemode-cancel-run-cancelled'] = cm_frame('codemode-cancel-run-cancelled', 'Code Mode: Cancel run, cancelled', 'Beta', c, stage_of_wide(done))

CM_ORDER = ['codemode-cancel-run', 'codemode-cancel-run-narrow', 'codemode-cancel-run-cancelling', 'codemode-cancel-run-failed', 'codemode-cancel-run-failed-person', 'codemode-cancel-run-cancelled']

# ======================================================================================================== 2. Rewind, Edit from here
E = sec(out, 'host-claude-history-edit-from-here').group(0)
EN = sec(out, 'host-claude-history-edit-from-here-narrow').group(0)
RW = sec(out, 'host-claude-history-rewound').group(0)


def split_scrim(s):
    i = s.index('<div class="scrim">')
    j = s.index('</section>')
    inner = s[i:j]
    assert inner.endswith('</div></div>')
    return s[:i], inner[:-len('</div></div>')], '</div></div></section>'


E_PRE, E_SCRIM, E_POST = split_scrim(E)
EN_PRE, EN_SCRIM, EN_POST = split_scrim(EN)
assert E_SCRIM.count('<div class="dlg"') == 1 and EN_SCRIM.count('<div class="dlg"') == 1
DLG_OLD = '<div class="dlg" role="dialog" aria-label="Edit from here?" style="width:440px"><h4>Edit from here?</h4><p>The conversation continues from before this message.</p><span class="chk"><span class="cbx"></span>Also restore files to this point</span><div class="acts"><span class="ghost">Cancel</span><span class="btn">Rewind</span></div></div>'
assert E_SCRIM.count(DLG_OLD) == 1 and EN_SCRIM.count(DLG_OLD) == 1

LEAD = 'The conversation continues from before this message. Messages from here on are hidden; the log keeps them.'
HOW = 'Claude Code goes back in its own session when it can. When it can’t, it carries on in a new session and is given the earlier conversation as text.'.replace('’', "'")
CHECK_ON = '<span class="cbx on">' + svg('i-check2') + '</span>'


def dlg(checked=False, busy=False, error=None):
    cancel = '<span class="ghost"%s>Cancel</span>' % (' aria-disabled="true" style="opacity:.55"' if busy else '')
    ok = ('<span class="btn" aria-disabled="true" aria-busy="true" style="opacity:.55"><i class="spin" aria-label="Working" style="border-color:var(--btnt);border-top-color:transparent;opacity:.8"></i>Rewind</span>'
          if busy else '<span class="btn">Rewind</span>')
    return ('<div class="dlg" role="dialog" aria-label="Edit from here?" style="width:440px"><h4>Edit from here?</h4><p>%s</p>'
            '<p style="font-size:12.5px">%s</p><span class="chk">%s Also restore files to this point</span>%s<div class="acts">%s%s</div></div>'
            % (LEAD, HOW, CHECK_ON if checked else '<span class="cbx"></span>',
               ('<p role="alert" style="color:var(--red);font-size:12.5px">%s</p>' % error) if error else '', cancel, ok)).replace('</span> Also', '</span>Also')


def with_dlg(pre, scrim, post, d):
    return pre + once(scrim, DLG_OLD, d) + post


NOTE_P_OLD = '<p style="margin:0;padding:4px 0;color:var(--t3);font-size:12px">Rewound to an earlier point.</p>'
assert RW.count(NOTE_P_OLD) == 1

# --- 2a. the hover actions: built
USER2 = '<div class="you">Run the tests again.</div>'
STEP_DONE = '<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>Ran <span class="t2">npm test</span></div></div>'
assert E_PRE.count(USER2) == 1 and E_PRE.count(STEP_DONE) == 1
TIP = '<span class="tipx" style="align-self:flex-end;margin-top:-12px">Edit from here</span>'


def actions(disabled):
    return ('<div class="msg-actions-row" style="display:flex;justify-content:flex-end;gap:2px;height:24px;margin-top:-4px">%s%s</div>'
            % (icb('Edit from here', 'i-edit', on=not disabled, off=disabled), icb('Copy message', 'i-copy')))


def menu_frame(pre, post, disabled):
    p = once(pre, USER2, USER2 + actions(disabled) + TIP)
    if disabled:
        p = once(p, STEP_DONE, '<div class="steps"><div class="step"><i class="spin" aria-label="Working"></i>Running <span class="t2">npm test</span></div></div>')
        p = once(p, '<span class="hm"><svg class="ic sm"><use href="#i-branch"/></svg>fix/login</span></span>',
                 '<span class="hm"><svg class="ic sm"><use href="#i-branch"/></svg>fix/login</span><span class="status"><i class="spin" aria-label="Running"></i>Running</span></span>')
    return p + '</div></div></section>'


E_MENU = menu_frame(E_PRE, E_POST, False)
E_MENU_RUN = menu_frame(E_PRE, E_POST, True)
assert E_MENU.count('<div class="scrim">') == 0 and E_MENU.count('<div class="stage">') == 1

c = ('Beta. Edit from here is the pencil in the hover actions under a message you sent, next to Copy message (MessageActions.tsx; the row appears on hover or focus and is drawn open here, with the button’s name, which is also its tooltip: the app shows no other text). '
     'It is available when the message has a run and the thread has none going; it opens the dialog of rewind-edit-confirm. It is the same on every engine and every path: Claude Code on the engine host, on the CLI path, or an engine with no native rewind. '
     'The page cannot know which of those the rewind will use, and nothing disables the pencil for it: a rewind that cannot go back natively still works, as a handoff (rewind-edit-reran), so an expired rewind point, an engine that is not Claude on the host or the CLI path make no unavailable state. '
     'The pencil is not drawn on assistant messages, on a message with no run, or on imported earlier messages (EarlierMessages.tsx).' + SRC_REWIND)
new_html['rewind-edit-menu'] = retitle(E_MENU, 'rewind-edit-menu', 'Claude Code thread: Edit from here, the message actions', 'Beta', c)
c = ('Beta. While a turn runs on the thread the pencil is disabled (disabled when the thread’s active_run is set) and carries no reason, only its name; Copy message stays. That is the only unavailable state in the code. '
     'The service refuses the same way: while a turn runs, or while another rewind holds the thread, POST /api/threads/{id}/rewind answers 409 thread_busy (conversation/checkpoints.rs idle_thread and hold_for_rewind; conversation/runs/tests.rs holds a thread for a rewind and refuses a run). '
     'A reason line (“Wait for the turn to finish.”) would be new wording; nothing in the code says one, so none is drawn.' + SRC_REWIND)
new_html['rewind-edit-menu-running'] = retitle(E_MENU_RUN, 'rewind-edit-menu-running', 'Claude Code thread: Edit from here, unavailable while a turn runs', 'Beta', c)

# --- 2b. the confirm and its states (Planned: the new sentences; the dialog, checkbox and busy state are built)
C_CONFIRM = ('Planned, not built: the wording. The dialog, its checkbox and the Rewind button are built (MessageActions.tsx and ConfirmDialog); two sentences are new and say what the service does, in the order it does it. '
             'It asks Claude Code to go back to before this message in its own session; where it cannot, it carries on in a new session and is given the earlier conversation as text, up to 16,000 characters with the oldest dropped first (docs/architecture.md). '
             'The page cannot say which will happen before the press: the route takes {run_id, restore_files} and answers 204 with no body, and which path ran appears only afterwards, in the logged thread.rewound event (rewind-edit-went-back, rewind-edit-reran). '
             '“Messages from here on are hidden; the log keeps them” is the service’s design (the log is append-only; clients hide what follows the rewind, docs/architecture.md), but no code in web/src hides them yet: open question for Eng 1. '
             '“Also restore files to this point” is unchanged: the files go back first, from the run’s start checkpoint, and it is refused while another live thread shares the folder (rewind-edit-error). The text of the message goes back to the composer when it succeeds (MessageActions.tsx puts it in the draft).' + SRC_REWIND)
new_html['rewind-edit-confirm'] = retitle(with_dlg(E_PRE, E_SCRIM, E_POST, dlg()), 'rewind-edit-confirm', 'Claude Code thread: Edit from here, the confirm', 'Planned', C_CONFIRM)
C_NAR = ('Planned, not built: the wording of rewind-edit-confirm in a 640 px window. The dialog keeps its 440 px width and the new sentences wrap inside it; the buttons stay on one row. Everything else is as in the wide frame.' + SRC_REWIND)
new_html['rewind-edit-confirm-narrow'] = retitle(with_dlg(EN_PRE, EN_SCRIM, EN_POST, dlg()), 'rewind-edit-confirm-narrow', 'Claude Code thread: Edit from here, the confirm, in a narrow window', 'Planned', C_NAR)
C_RUN = ('Planned, not built: the wording; the busy state is built. While the request is out ConfirmDialog disables both buttons, puts a spinner on Rewind and blocks Escape (its busy flag), so the dialog cannot be closed halfway. '
         'The service holds the thread for the rewind: no run is admitted until it ends (conversation/runs/admission.rs hold_for_rewind), and it restores the files first when asked, which is why this can take a moment. '
         'The dialog closes by itself when the route answers 204; the checkbox state is kept in the picture.' + SRC_REWIND)
new_html['rewind-edit-running'] = retitle(with_dlg(E_PRE, E_SCRIM, E_POST, dlg(checked=True, busy=True)), 'rewind-edit-running', 'Claude Code thread: Edit from here, rewinding', 'Planned', C_RUN)

C_ERR = ('Planned, not built: the wording; the inline error is built. A failed rewind keeps the dialog open, re-enables both buttons and shows the service’s sentence under the checkbox in red (ConfirmDialog: setError(toFailure(failure).message), role alert), unchanged. Nothing was rewound. '
         'Drawn: 409 shared_directory, “1 other thread(s) work in this folder, so restoring could lose their work.”, from Also restore files while another live thread shares the folder (checkpoints.rs restore_workspace). '
         'The others, word for word: 409 thread_busy “this thread already has an active run” (a turn started after the page last read, or another rewind is under way); 403 folder_untrusted “trust this folder before starting an engine in it”; '
         '404 not_found “run not found” (the message’s run has no events) and “checkpoint not found” (files asked for, no checkpoint kept); a store or Git failure answers “Orbyn hit an internal error. Check the service log.” (CoreError::public_message). '
         'These sentences come from the core as they are, lower case and without a full stop in places; whether to rewrite them is for Eng 2. There is no error for a rewind point that expired or a host that cannot rewind: the route answers 204 and the core falls back to the handoff without saying so. '
         'Order: files are restored before the session is touched, so a failure after that step (a store error) would leave the files back and the thread not rewound; no message says so (open question for Eng 2).' + SRC_REWIND)
new_html['rewind-edit-error'] = retitle(with_dlg(E_PRE, E_SCRIM, E_POST, dlg(checked=True, error='1 other thread(s) work in this folder, so restoring could lose their work.')), 'rewind-edit-error', 'Claude Code thread: Edit from here, refused', 'Planned', C_ERR)

# --- 2c. the two results
WB = ('<p style="margin:0;padding:4px 0;color:var(--t3);font-size:12px">Went back to before this message. Claude Code continues in its own session from there.</p>')
RR = ('<p style="margin:0;padding:4px 0;color:var(--t3);font-size:12px">Continued from before this message in a new session. Claude Code was given the earlier conversation as text, not its own history.</p>')
C_WB = ('Planned, not built: the note. Today the web draws one line for every rewind, “Rewound to an earlier point.” (projection.ts LIFECYCLE_NOTES reads the event’s name only). The core logs thread.rewound with {through, native: true} only when Claude Code went back in its own session '
        '(conversation/checkpoints.rs; the Codex twin is asserted in crates/orbynd/tests/checkpoints.rs a_codex_rewind_reverts_its_own_session_and_keeps_it). This frame is for that event alone: the words say went back only because the event says native: true. '
        'Caveat that is not drawn (open question 1 for Eng 2): the core keeps the rewind point for two minutes (host/pool.rs RESUME_AT_TTL) and the next run takes it once; a message sent later than that resumes the session without it, '
        'so (read from the code, not run) Claude Code still remembers what was hidden, nothing hands the earlier conversation over, and the event has already said native: true (host/tests/control.rs::an_expired_rewind_point_is_not_sent_and_leaves_nothing_behind). Editing the message can take longer than that. '
        'Not run against a real service by me; the core test is against a stand-in host, and the packaged service was rewound by hand once on 22 November 2026 (docs/engine-host-protocol.md). '
        'The messages after the note are drawn hidden, as the existing frame host-claude-history-rewound draws them; no code in web/src hides them yet. The edited text is back in the composer (built).' + SRC_REWIND)
C_RR = ('Planned, not built: the note. The same rewind when Claude Code could not go back in its own session: the event is thread.rewound with {through} and no native field, and the words do not say went back. '
        'The core falls back to a handoff for the CLI path (host/tests/control.rs::a_claude_rewind_on_the_cli_path_is_refused), no usable point (missing or changed session file, no earlier assistant message, a prompt the file does not hold: ::a_claude_rewind_without_a_usable_point_is_refused_so_the_handoff_stays), '
        'a run stored before the engine host, a failed point store, and any engine with no native rollback. The thread keeps working: its session is dropped and the next run is given the earlier conversation as text once (docs/architecture.md). '
        'The id keeps the requested name; nothing is re-run, so the words do not say it. Today’s note is the same line for this and for rewind-edit-went-back, and the route answers 204 for both, so the person cannot tell them apart. '
        'Same caveat about hidden messages as rewind-edit-went-back. The edited text is back in the composer (built).' + SRC_REWIND)
new_html['rewind-edit-went-back'] = retitle(once(RW, NOTE_P_OLD, WB), 'rewind-edit-went-back', 'Claude Code thread: after Rewind, Claude Code went back', 'Planned', C_WB)
new_html['rewind-edit-reran'] = retitle(once(RW, NOTE_P_OLD, RR), 'rewind-edit-reran', 'Claude Code thread: after Rewind, continued in a new session', 'Planned', C_RR)
RW_ORDER = ['rewind-edit-menu', 'rewind-edit-menu-running', 'rewind-edit-confirm', 'rewind-edit-confirm-narrow', 'rewind-edit-running', 'rewind-edit-error', 'rewind-edit-went-back', 'rewind-edit-reran']
NEW = CM_ORDER + RW_ORDER
assert sorted(new_html) == sorted(NEW), sorted(set(new_html) ^ set(NEW))

# ======================================================================================================== 3. captions that went stale (changed in place)
changed = {}


def edit(sid, fn):
    m = sec(out, sid)
    new = fn(m.group(0))
    changed[sid] = (m.group(0), new)


def cap(sid, fn):
    edit(sid, lambda s: set_caption(s, fn(caption_of(s))))


def replace_span(text, start, end, new):
    i = text.index(start)
    j = text.index(end, i) + len(end)
    assert text.count(start) == 1
    return text[:i] + new + text[j:]


NATIVE = ('it is the same dialog, and nothing in it says which path ran. Since app #1267 and #1277 the core rewinds a Claude thread that ran through the engine host natively: HostDriver.revert_session reads the session file, names the last top-level assistant message before the prompt and keeps it for two minutes, '
          'and the next run opens the same session with resumeAt there, once (docs/engine-host-protocol.md, Native Claude rewind; host/tests/control.rs::a_claude_rewind_reads_the_session_file_and_resumes_once_at_the_previous_assistant). '
          'The CLI path, a missing or changed session file, no earlier assistant message, or a run stored before the host leave a handoff instead (::a_claude_rewind_on_the_cli_path_is_refused, ::a_claude_rewind_without_a_usable_point_is_refused_so_the_handoff_stays). '
          'The route answers 204 either way; only the logged thread.rewound event says native: true, and the web reads the event’s name only, so the dialog and the note are the same for both: the Planned frames rewind-edit-* draw what the person should be told. '
          'Tested against a stand-in host, and once by hand on the packaged service on 22 November 2026; no web test covers it.')


def fix_edit(cp):
    cp = replace_span(cp, 'it is the same dialog and the same result', 'the core never calls it.', NATIVE)
    return once(cp, 'Code read (app origin/main 3e0ffb950)', 'Code read (app origin/main 3e0ffb950, rechecked at f7bb43533 in pass 132)')


cap('host-claude-history-edit-from-here', fix_edit)
cap('host-claude-history-edit-from-here-narrow', fix_edit)


def fix_rewound(cp):
    cp = replace_span(cp, 'On the engine host this is the same, because the rewind is a handoff:', '(the host reports a session frame if its id changes).',
                      'On the engine host the rewind is native when the core can do it: the thread keeps its session and the next turn resumes the same engine session at the last assistant message before the edited one (resumeAt, once, within two minutes), '
                      'and the note is the same line either way, because the web reads the event’s name only (the Planned frames rewind-edit-went-back and rewind-edit-reran draw the two honest wordings). '
                      'When the core cannot go back natively it leaves a handoff: a new session given the earlier conversation as text. '
                      'No code in web/src hides the messages after the note, although docs/architecture.md says clients do; the picture draws them hidden (open question, pass 132).')
    return once(cp, 'Code read (app origin/main 3e0ffb950)', 'Code read (app origin/main 3e0ffb950, rechecked at f7bb43533 in pass 132)')


cap('host-claude-history-rewound', fix_rewound)
cap('host-claude-history-rewound-narrow', fix_rewound)


def fix_outcomes(cp):
    cp = once(cp, 'The core calls none of them, so no screen changes, and this frame says what each would do and what a person sees.',
              'The core calls none of them: since app #1267 and #1277 a Claude rewind goes through open with resumeAt, not through rollback, so no screen changes here, and this frame says what each would do and what a person sees.')
    cp = once(cp, 'The three states look the same to a person (checkpoints.rs: any refusal of a native rewind is logged, then the rewind leaves a handoff), so this frame draws no state screens.',
              'The states look the same to a person (checkpoints.rs: any refusal of a native rewind is logged, then the rewind leaves a handoff; a native one is told only by the thread.rewound event), so this frame draws no state screens; the two wordings are drawn in rewind-edit-went-back and rewind-edit-reran.')
    return cp


cap('host-claude-history-outcomes', fix_outcomes)
cap('host-claude-history-outcomes-narrow', fix_outcomes)
OUTCOME_OLD = 'The dialog of host-claude-history-edit-from-here, and a handoff. HostDriver passes revert_session to the Rust driver, which has no native rollback for Claude.'
OUTCOME_NEW = 'The dialog of host-claude-history-edit-from-here. On the SDK path the core goes back natively through open with resumeAt, not through rollback, when it can; otherwise a handoff (rewind-edit-went-back, rewind-edit-reran).'
for sid in ('host-claude-history-outcomes', 'host-claude-history-outcomes-narrow'):
    s0, s1 = changed[sid]
    changed[sid] = (s0, once(s1, OUTCOME_OLD, OUTCOME_NEW))

OLD_CAP = 'The web has no Cancel run button yet, so the picture draws none; the button is Planned, the rest of this frame is built, which is why the pill stays Beta.'
cap('codemode-run-running', lambda cp: once(cp, OLD_CAP, 'The web has no Cancel run button yet, so this picture draws none; the Planned button is drawn in codemode-cancel-run and the frames after it (cancelling, failed, cancelled). The rest of this frame is built, which is why the pill stays Beta.'))

for sid, (a, b) in changed.items():
    out = out.replace(a, b) if out.count(a) == 1 else (_ for _ in ()).throw(AssertionError(sid))

# ======================================================================================================== 4. insert the new sections and the TOC
PLACE = [('codemode-run-running', CM_ORDER), ('host-claude-history-edit-from-here-narrow', RW_ORDER)]
for after, ids_ in PLACE:
    mm = sec(out, after)
    out = out[:mm.end()] + ''.join('\n' + new_html[i] for i in ids_) + out[mm.end():]

TITLE = {}
for sid in NEW:
    m = parts(new_html[sid])
    TITLE[sid] = m.group(4) + (' (Planned)' if m.group(6) == 'Planned' else '')
for after, ids_ in PLACE:
    mm = re.search(r'<a href="#%s">[^<]*</a>' % after, out)
    assert mm and len(re.findall(r'<a href="#%s">' % after, out)) == 1, after
    out = out[:mm.end()] + ''.join('<a href="#%s">%s</a>' % (i, TITLE[i]) for i in ids_) + out[mm.end():]
mm = re.search(r'Sample data, not a real workspace\. (\d+) screens', out)
assert int(mm.group(1)) == N0
out = out[:mm.start(1)] + str(N0 + len(NEW)) + out[mm.end(1):]

# ======================================================================================================== 5. check and write
def ids(t):
    return re.findall(r'<section id="([^"]*)">', t)


assert len(ids(out)) == N0 + len(NEW) and len(set(ids(out))) == len(ids(out))
assert [i for i in ids(out) if i not in NEW] == ids(src)
pos = ids(out)
assert pos[pos.index('codemode-run-running') + 1:pos.index('codemode-run-running') + 1 + len(CM_ORDER)] == CM_ORDER
assert pos[pos.index('host-claude-history-edit-from-here-narrow') + 1:pos.index('host-claude-history-edit-from-here-narrow') + 1 + len(RW_ORDER)] == RW_ORDER
for sid in ids(src):
    if sid not in changed:
        assert sec(out, sid).group(0) == sec(src, sid).group(0), sid


class Bal(HTMLParser):
    VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'rect', 'circle', 'line', 'polyline', 'polygon'}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.bad = 0

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.bad += 1
        else:
            self.stack.pop()


def balance(s):
    b = Bal()
    b.feed(s)
    return b.bad + len(b.stack)


for sid in sorted(set(NEW) | set(changed)):
    s = sec(out, sid).group(0)
    assert balance(s) == 0, (sid, balance(s))
    assert s.count('<div') == s.count('</div>'), sid
LABELS = {sid: parts(sec(out, sid).group(0)).group(6) for sid in NEW}
for sid in NEW:
    s = sec(out, sid).group(0)
    assert LABELS[sid] in ('Beta', 'Planned')
    assert ('Planned' in caption_of(s)[:200]) if LABELS[sid] == 'Planned' else ('Beta' in caption_of(s)[:200]), sid
assert sorted(k for k, v in LABELS.items() if v == 'Beta') == sorted(['codemode-cancel-run-cancelled', 'rewind-edit-menu', 'rewind-edit-menu-running'])
# changed sections: heading and pill unchanged, stage unchanged (except the two outcomes strings), caption changed
for sid, (a, b) in changed.items():
    pa, pb = parts(a), parts(b)
    assert pa.group(4) == pb.group(4) and pa.group(6) == pb.group(6), sid
    stage_a, stage_b = a[pa.end():], b[pb.end():]
    if sid.startswith('host-claude-history-outcomes'):
        assert stage_a.replace(OUTCOME_OLD, OUTCOME_NEW) == stage_b, sid
    else:
        assert stage_a == stage_b, sid
    assert pa.group(8) != pb.group(8), sid


def outside(t, undo):
    t = re.sub(r'\n?<section id="(%s)">.*?</section>' % '|'.join(NEW), '', t, flags=re.S)
    t = re.sub(r'<section id="(%s)">.*?</section>' % '|'.join(changed), lambda m: '<SEC %s/>' % m.group(1), t, flags=re.S)
    if undo:
        for sid in NEW:
            t = once(t, '<a href="#%s">%s</a>' % (sid, TITLE[sid]), '')
        t = once(t, '%d screens' % (N0 + len(NEW)), '%d screens' % N0)
    return t


assert outside(out, True) == outside(src, False), 'bytes outside the changed and added sections changed'
for bad in ('Planned, not built: the wording; the dialog', 'TODO'):
    assert bad not in out
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added (%d Beta), %d captions corrected' % (OUT, len(NEW), sum(1 for v in LABELS.values() if v == 'Beta'), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added (%d Beta), %d captions corrected' % (len(NEW), sum(1 for v in LABELS.values() if v == 'Beta'), len(changed)))
