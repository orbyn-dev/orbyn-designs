#!/usr/bin/env python3
"""Engineer page: three merged groups on the engine host that had no frames, audited against the merged app code.

Read against the app (read only, origin/main 3e0ffb950): docs/{engine-host-protocol.md,cursor-thread-contract.md}, engine-host/{README.md,src/families/{claude,codex}.mjs},
crates/orbyn-core/src/{agents/driver/host/{mod.rs,driver.rs,tests/control.rs},agents/engines/{mod.rs,notice.rs,known.rs},agents/permission_modes.rs,agents/driver/codex/mod.rs,
conversation/{checkpoints.rs,runs/admission.rs},crew/filters.rs}, crates/orbynd/src/routes/engines.rs, web/src/features/{thread/MessageActions.tsx,thread/composer/{Composer.tsx,useEngineGate.tsx,ComposerTraits.tsx},
cursorthread/*,enginehost/{hostText.ts,hostStatus.ts,contract.ts},settings/engineHost/*}, web/src/product/{timeline/projection.ts,composer/access.ts,engines/unmanaged.ts}; app #1148, #1150, #1022.

What the code says (it decides):
- #1148 (Claude rollback, readHistory, readSubagent) is in the Node host only. The core's HostDriver hands history and revert_session to the Rust driver, and a test (host/tests/control.rs)
  asserts the core sends the host no rollback. So a rewind on a host Claude thread leaves a handoff, as on the CLI path; nothing a person sees changes. The three requests have no caller in Rust.
  Any refusal of a native rewind is silent (checkpoints.rs, revert_natively), so available, unavailable and failed look the same.
- #1150 (Codex on the host) is in the Node host only too: the core's HostHub has slots for claude and cursor, none for codex, and DeltaMapper has no codex mapper. Codex still runs through its Rust CodexDriver.
- #1022 (Cursor on the host) is built in the service behind ORBYN_ENGINE_HOST_CURSOR=1 (with ORBYN_ENGINE_HOST set; no setting): one mode no_approvals, 409 engine_mode_refused / engine_notice_required at run start, the per-project
  notice, the one-turn override, crew_role reviewer_only. The web draws the cards, but its cursorThreadApi is the stub of cursorthread/api.ts (no request: a write answers "This service does not offer that yet."), so Continue and
  Run this thread without approvals fail in the web today and the Details Engine row never reads the notice.
- The Engine host card's "It can" row and the group's Cursor row need fields the service does not send yet (EngineHostStatus has no capabilities, sdk, since or pooled), so they are Planned.

New frames: NEW (16). Changed frames (caption only, one sample line on enginehost-detail-running): CHANGED. Idempotent: does nothing when host-claude-history-edit-from-here exists. `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; the bytes outside the new and changed sections (TOC links and the screen count aside) are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

CLAUDE = ['host-claude-history-edit-from-here', 'host-claude-history-edit-from-here-narrow', 'host-claude-history-rewound', 'host-claude-history-rewound-narrow',
          'host-claude-history-outcomes', 'host-claude-history-outcomes-narrow']
CODEX = ['host-codex-differences', 'host-codex-differences-narrow']
CURSOR = ['host-cursor-built-hidden', 'host-cursor-built-hidden-narrow', 'host-cursor-continue-failed', 'host-cursor-continue-failed-narrow',
          'host-cursor-override-running', 'host-cursor-override-running-narrow', 'host-cursor-crew-start-refused', 'host-cursor-crew-start-refused-narrow']
NEW = CLAUDE + CODEX + CURSOR
assert len(NEW) == 16 and len(set(NEW)) == 16

CT = ['cursor-thread-mode-picker', 'cursor-thread-mode-refused', 'cursor-thread-first-run', 'cursor-thread-first-run-engine', 'cursor-thread-mode-picker-narrow',
      'cursor-thread-mode-refused-narrow', 'cursor-thread-first-run-narrow', 'cursor-thread-first-run-engine-narrow', 'cursor-thread-acknowledged',
      'cursor-thread-acknowledged-details', 'cursor-thread-mode-refused-auto-edits', 'cursor-thread-mode-refused-auto-edits-narrow', 'cursor-thread-refused-engine',
      'cursor-thread-refused-engine-narrow', 'cursor-thread-details-other-engine']
CX = ['engine-acp-codex-not-installed', 'engine-acp-codex-installed', 'engine-acp-codex-signed-out', 'engine-acp-codex-ready', 'engine-acp-codex-failed']
EH = ['enginehost-list', 'enginehost-list-narrow', 'enginehost-detail-running']
CHANGED = CT + CX + EH
STAGE_CHANGED = ['enginehost-detail-running']
assert len(CT) == 15 and len(set(CHANGED)) == len(CHANGED) == 23

if 'id="host-claude-history-edit-from-here"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)
assert 'id="acp-status-css"' in out  # the acs-* classes used below


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def balanced_div(t, start):
    assert t.startswith('<div', start), t[start:start + 40]
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


n_before = len(re.findall(r'<section id=', src))


# ================================================================ the changed frames (captions; one sample line)
def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


def append_caption(sid, text, before=''):
    """Adds `text` at the end of the frame's first paragraph (or before `before`, which closes it)."""
    global out
    m = sec(out, sid)
    s = m.group(0)
    p = re.search(r'<p>.*?</p>', s, re.S)
    assert p and s.index('<div class="stage">') >= p.end(), sid
    para = p.group(0)
    if before:
        assert para.count(before) == 1, (sid, before)
        new = para.replace(before, text + before)
    else:
        new = para[:-len('</p>')] + text + '</p>'
    out = out[:m.start()] + s[:p.start()] + new + s[p.end():] + out[m.end():]


FLAG = ('Planned: built behind a flag. The service and the web are merged (app #1022, #1170, #1171) but run only with ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST set, '
        'and no setting turns that on; Cursor SDK use is also not yet allowed.')
STUB_CONTINUE = (' In the web build today Continue is a stub: the notice client (cursorthread/api.ts) makes no request and answers “This service does not offer that yet.”, so it fails; see host-cursor-continue-failed.')
STUB_RUN = (' Run this thread without approvals is the same stub in the web build today: it fails with “Couldn’t start the run. This service does not offer that yet. Your message is kept.”; see host-cursor-override-running for the run it is meant to start.')
for sid in CT:
    edit(sid, 'Planned until Cursor SDK use is allowed.', FLAG)
for sid in ('cursor-thread-mode-refused', 'cursor-thread-mode-refused-narrow', 'cursor-thread-mode-refused-auto-edits', 'cursor-thread-mode-refused-auto-edits-narrow'):
    edit(sid, '(Engineering builds the refusal)',
         '(built: the service answers 409 engine_mode_refused when a run starts, for a send, a goal or command start, a queued message and a preparation retry)')
    append_caption(sid, STUB_RUN)
for sid in ('cursor-thread-first-run', 'cursor-thread-first-run-narrow'):
    append_caption(sid, STUB_CONTINUE)
append_caption('cursor-thread-acknowledged', ' The run after Continue is not reachable in the web build yet: Continue fails today (host-cursor-continue-failed).')
append_caption('cursor-thread-acknowledged-details',
               ' The notice line shows once the web reads the notice; its client reads none today (cursorthread/api.ts), so the row shows the model until the real calls replace the stub.')
NOTE_CODEX = (' Built in the engine host only (app #1150, engine-host/src/families/codex.mjs): the core has no Codex slot on the host (HostHub knows claude and cursor, DeltaMapper has no Codex mapper), '
              'so Codex still runs through its Rust driver and the service reports no Engine host row or card for it. What the host path would change: host-codex-differences.')
for sid in CX:
    append_caption(sid, NOTE_CODEX, before=' Values are samples.')
NOTE_LIST = (' Code read (app origin/main 3e0ffb950): the service reports a row for Claude Code (Not used while its flag is off) and for Cursor (only with ORBYN_ENGINE_HOST_CURSOR=1); '
             'the OpenCode, Muse, Codex, ACP agents and Pi rows are Planned, because the core has no host slot for them. The group itself is built (EngineHostGroup) and draws nothing until the service reports a host.')
append_caption('enginehost-list', NOTE_LIST)
append_caption('enginehost-list-narrow', NOTE_LIST)
OLD_CAN = 'Steer a run, fork, background work, roll back, list models, report usage'
NEW_CAN = 'Steer a run, fork, list models, report usage, read history, read subagent transcripts, roll back, stop a task, background work'
edit('enginehost-detail-running', OLD_CAN, NEW_CAN)
append_caption('enginehost-detail-running',
               ' The list is the host’s hello, in its order; for Claude Code after app #1148 it reads steer, fork, models, usage, readHistory, readSubagent, rollback, stopTask, background. The card turns a word into plain text '
               '(hostText.ts, capabilityLine) but knows only steer, fork, background, rollback, models and usage: readHistory, readSubagent and stopTask would print exactly as the host sends them, so this sample draws the plain words, which are Planned '
               '(question for Eng 3). The service sends no capabilities today (EngineHostStatus has none), so the row is not drawn by the app yet. None of the three new requests has run against a real SDK, and the core calls none of them: host-claude-history-outcomes.')


# ================================================================ pieces
def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def planned():
    return '<span class="st planned">Planned</span>'


def frame(sid, title, label, caption, stage):
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s</section>' % (sid, title, label, caption, stage)


def stage_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">')
    return s[a:s.index('</section>')]


def resize(st, size):
    m = re.search(r'(<div class="app uni[^"]*" style=")width:\d+px;height:\d+px', st)
    if m:
        return st[:m.end(1)] + 'width:%dpx;height:%dpx' % size + st[m.end():]
    m = re.search(r'<div class="app uni[^"]*"', st)
    assert m
    return st[:m.end()] + ' style="width:%dpx;height:%dpx"' % size + st[m.end():]


def with_scrim(st, dlg):
    ap = st.index('<div class="app uni')
    end = balanced_div(st, ap)
    return st[:end - len('</div>')] + '<div class="scrim">%s</div></div>' % dlg + st[end:]


STEP = '<div class="steps"><div class="step">%s%s</div></div>'


def comp(text, picks, send, phd=False):
    first = '<span class="%s">%s</span>' % ('phd' if phd else 'txt', text)
    return '<div class="ecomp">%s<div class="r"><span class="icb">%s</span>%s%s</div></div>' % (first, svg('i-clip', 'ic'), picks, send)


def pick(label, down=False, icon=None, dim=''):
    return '<span class="pick"%s>%s%s%s</span>' % (dim, svg(icon) if icon else '', label, svg('i-down') if down else '')


CLAUDE_PICKS = pick('Opus 5.5', True) + pick('High', False, 'i-sparkle') + pick('Supervised', False, 'i-shield')
CLAUDE_PICKS_BUSY = (pick('Opus 5.5', True, dim=' style="opacity:.6"') + pick('High', False, 'i-sparkle', ' style="opacity:.6"') + pick('Supervised', False, 'i-shield', ' style="opacity:.6"'))
CURSOR_PICKS = pick('Auto', True) + pick('High', False, 'i-sparkle') + pick('No approvals (Cursor)', False, 'i-shield', ' aria-disabled="true" style="opacity:.62"')
CURSOR_PICKS_BUSY = (pick('Auto', True, dim=' style="opacity:.6"') + pick('High', False, 'i-sparkle', ' style="opacity:.6"')
                     + pick('No approvals (Cursor)', False, 'i-shield', ' aria-disabled="true" style="opacity:.62"'))
SEND = '<span class="send" role="button" aria-label="Send message">%s</span>' % svg('i-up', 'ic')
SEND_OFF = '<span class="send" role="button" aria-disabled="true" aria-label="Send message" style="opacity:.35">%s</span>' % svg('i-up', 'ic')
STOP = '<span class="send" role="button" aria-label="Stop">%s</span>' % svg('i-stop', 'ic')


def thread_stage(narrow, tl_inner, card, composer, dialog=None, running=False):
    """The Cursor first-run frame's window (wide, or the 640 px one) with its transcript, card and composer replaced."""
    st = stage_of('cursor-thread-first-run-narrow' if narrow else 'cursor-thread-first-run')
    a = st.index('<div class="tl">')
    b = st.index('<div class="ecomp">')
    e = balanced_div(st, b)
    st = st[:a] + '<div class="tl"><div class="col">%s</div></div>%s%s' % (tl_inner, card, composer) + st[e:]
    if running:
        st = st.replace('<h3>Fix login redirect</h3><span class="sub"><span class="hm">', '<h3>Fix login redirect</h3><span class="sub"><span class="hm">', 1)
    if dialog:
        st = with_scrim(st, dialog)
    return st


YOU = lambda t: '<div class="you">%s</div>' % t
SAY = lambda t: '<div class="say">%s</div>' % t
RAN = lambda cmd: STEP % (svg('i-term'), 'Ran <span class="t2">%s</span>' % cmd)
NOTICE = lambda t: '<p style="margin:0;padding:4px 0;color:var(--t3);font-size:12px">%s</p>' % t


def page_stage(narrow, size, title, sub, body):
    """The Crew tiers frame's window with its page replaced by a header and cards."""
    st = stage_of('engine-picker-crew-tiers-narrow' if narrow else 'engine-picker-crew-tiers')
    a = st.index('<div class="ecol">')
    b = balanced_div(st, a)
    page = ('<div class="ph bar"><h3>%s</h3><span class="sub">%s</span></div><div class="acs-pg">%s</div>' % (title, sub, body))
    st = st[:a] + '<div class="ecol">%s</div>' % page + st[b:]
    return resize(st, size)


def card(title, rows, note=None):
    items = ''.join('<div><b>%s</b><small>%s</small></div>' % (name, text) for name, text in rows)
    return ('<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">%s</b><div class="acs-cl">%s</div>%s</div>'
            % (title, items, ('<p class="acs-mu">%s</p>' % note) if note else ''))


def tag(name, label='Planned'):
    return '%s <span class="st planned" style="vertical-align:middle;margin-left:6px">%s</span>' % (name, label)


new_html = {}
READ = 'Code read (app origin/main 3e0ffb950): '

# ================================================================ group 1: Claude rollback, history, subagent transcripts on the host
FIRST = 'Find why the login redirect loops.'
FIRST_SAY = 'The redirect read the next parameter before the session was set. I moved the read below it in redirect.ts.'
TL_FULL = YOU(FIRST) + SAY(FIRST_SAY) + YOU('Run the tests again.') + RAN('npm test')
EDIT_DLG = ('<div class="dlg" role="dialog" aria-label="Edit from here?" style="width:440px"><h4>Edit from here?</h4><p>The conversation continues from before this message.</p>'
            '<span class="chk"><span class="cbx"></span>Also restore files to this point</span><div class="acts"><span class="ghost">Cancel</span><span class="btn">Rewind</span></div></div>')
EDIT_CAP = ('Beta. Edit from here is built and is the same on every engine: the pencil on a message you sent opens “Edit from here?”, with “The conversation continues from before this message.”, the option “Also restore files to this point” and Rewind (MessageActions.tsx); '
            'it is disabled while a turn runs. On the engine host (Claude Code with ORBYN_ENGINE_HOST_CLAUDE=1 and ORBYN_ENGINE_HOST set; no setting) it is the same dialog and the same result, and nothing in it says which path ran. '
            'The core hands a native rewind to the Rust driver (HostDriver.revert_session), which has none for Claude, so the rewind leaves a handoff and the thread carries on in a new session; a test (host/tests/control.rs) asserts the core sends the host no rollback. '
            'Planned: a native rollback through the host. The host’s rollback request is built (app #1148: it resumes after the last top-level assistant message of the kept turn, only while no run is open) and tested against a fake SDK only; the core never calls it. '
            'Which messages show the pencil, and whether files are restored, are unchanged by the host. See host-claude-history-outcomes. ')
new_html['host-claude-history-edit-from-here'] = frame(
    'host-claude-history-edit-from-here', 'Claude Code thread: Edit from here, on the engine host', 'Beta',
    EDIT_CAP + READ + 'web/src/features/thread/MessageActions.tsx, crates/orbyn-core/src/conversation/checkpoints.rs, agents/driver/host/{driver.rs,tests/control.rs}, engine-host/src/families/claude.mjs.',
    thread_stage(False, TL_FULL, '', comp('Ask anything. @ files, $ skills, / commands', CLAUDE_PICKS, SEND, True), EDIT_DLG))
new_html['host-claude-history-edit-from-here-narrow'] = frame(
    'host-claude-history-edit-from-here-narrow', 'Claude Code thread: Edit from here, on the engine host, in a narrow window', 'Beta',
    EDIT_CAP + 'In a 640 px window the dialog keeps its 440 px width. ' + READ + 'MessageActions.tsx.',
    thread_stage(True, TL_FULL, '', comp('Ask anything. @ files, $ skills, / commands', CLAUDE_PICKS, SEND, True), EDIT_DLG))
TL_REWOUND = YOU(FIRST) + SAY(FIRST_SAY) + NOTICE('Rewound to an earlier point.')
REW_CAP = ('Beta. After Rewind, the messages from the one you edited onward are gone from the thread, a quiet line says “Rewound to an earlier point.” (thread.rewound, projection.ts), and the text you edited is back in the composer, ready to change and send '
           '(MessageActions.tsx puts it in the draft). With “Also restore files to this point” on, the files go back too. On the engine host this is the same, because the rewind is a handoff: the thread keeps its session from the person’s side, '
           'the engine’s own history is not cut, and the next turn carries the conversation as text. Planned: with a native host rollback the next turn would resume the same engine session after the kept turn (the host reports a session frame if its id changes). ')
new_html['host-claude-history-rewound'] = frame(
    'host-claude-history-rewound', 'Claude Code thread: after Rewind, on the engine host', 'Beta',
    REW_CAP + READ + 'MessageActions.tsx, projection.ts, checkpoints.rs.',
    thread_stage(False, TL_REWOUND, '', comp('Run the tests again.', CLAUDE_PICKS, SEND), None))
new_html['host-claude-history-rewound-narrow'] = frame(
    'host-claude-history-rewound-narrow', 'Claude Code thread: after Rewind, on the engine host, in a narrow window', 'Beta',
    REW_CAP + READ + 'MessageActions.tsx, projection.ts.',
    thread_stage(True, TL_REWOUND, '', comp('Run the tests again.', CLAUDE_PICKS, SEND), None))

OUT_PLAIN = ('Planned. Three requests were added to the Claude host in app #1148 and listed in its hello: rollback, readHistory and readSubagent. The core calls none of them, so no screen changes, and this frame says what each would do and what a person sees. '
             'Everything here is behind ORBYN_ENGINE_HOST and ORBYN_ENGINE_HOST_CLAUDE=1, which no setting turns on. None has run against the real SDK or a real claude: they are tested against a fake SDK. ')
OUT_WHY = ('The three states look the same to a person (checkpoints.rs: any refusal of a native rewind is logged, then the rewind leaves a handoff), so this frame draws no state screens. '
           'There is no screen for a subagent transcript either: a subagent is a chip above the composer and a tool-call row (tc-subagent), and no code reads readSubagent. A transcript view would be new design, so none is drawn; question for Eng 2 and Eng 3 in the pull request. ')


def outcomes_body(narrow):
    host = card('What the host answers (app #1148)', [
        (tag('rollback'), 'Only while no run is open. Resumes after the last top-level assistant message of the kept turn. An unknown turn, or a session with no engine session yet, answers not ok.'),
        (tag('readHistory'), 'The engine session’s messages, as the SDK gives them. No engine session yet: NoEngineSession. An SDK without the call: UnsupportedRequest.'),
        (tag('readSubagent'), 'One subagent’s messages; its id is 1 to 128 letters, digits, underscores or hyphens and the limit 1 to 5000, anything else is InvalidRequest.'),
        ('Both readers', 'Fail with HistoryTooLarge, “This conversation is too large to read in one piece.”, past 6 MiB of JSON.')])
    seen = card('What a person sees today', [
        ('Rewind (Edit from here)', 'The dialog of host-claude-history-edit-from-here, and a handoff. HostDriver passes revert_session to the Rust driver, which has no native rollback for Claude.'),
        ('History', 'History import reads Claude’s own session files in the Rust core (claude_history.rs); HostDriver keeps history with the Rust driver. readHistory has no caller.'),
        ('Subagent transcript', 'Not shown. readSubagent has no caller.')])
    states = card('Available, unavailable, failed', [
        ('Available', 'The rewind would keep the engine session: the same dialog and the same note, “Rewound to an earlier point.”.'),
        ('Unavailable', 'No engine session yet, a run open, or an SDK without the call: a handoff, as today. No message says so.'),
        ('Failed', 'The host refused, stopped or took too long: a handoff, as today. The core logs “native rollback refused” and shows nothing. Too large for a reader is Planned: no screen shows its sentence.')],
        'Host or not: the same thread, the same dialog, the same note.')
    return host + seen + states


new_html['host-claude-history-outcomes'] = frame(
    'host-claude-history-outcomes', 'Claude Code on the engine host: rollback, history and subagent transcripts, what each does', 'Planned',
    OUT_PLAIN + OUT_WHY + READ + 'docs/engine-host-protocol.md (Claude family), engine-host/src/families/claude.mjs, agents/driver/host/{driver.rs,frames.rs,tests/control.rs}, conversation/checkpoints.rs.',
    page_stage(False, (1120, 990), 'Rewind and history', 'Claude Code · host', outcomes_body(False)))
new_html['host-claude-history-outcomes-narrow'] = frame(
    'host-claude-history-outcomes-narrow', 'Claude Code on the engine host: rollback, history and subagent transcripts, what each does, in a narrow window', 'Planned',
    OUT_PLAIN + OUT_WHY + 'In a 560 px window the cards stack and the text wraps. ' + READ + 'engine-host protocol, checkpoints.rs.',
    page_stage(True, (560, 1060), 'Rewind and history', 'Claude Code · host', outcomes_body(True)))

# ================================================================ group 2: Codex on the host
CODEX_CAP = ('Planned. Codex is built in the engine host (app #1150: orbyn-engine-host codex, engine-host/src/families/codex.mjs) and tested against replayed T3 Code transcripts and fake app-servers only; nothing has run against a real Codex turn. '
             'The core has no Codex slot on the host (HostHub has claude and cursor; DeltaMapper has no Codex mapper), so Codex still runs through its Rust driver, no Engine host row or card is reported for it, and the five Codex frames engine-acp-codex-* (not installed, installed, signed out, ready, failed) stay Planned and unchanged in what they draw. '
             'This frame says what would differ for a person when the core runs it on the host. It draws no new screen: the same dialogs and cards appear. ')


def codex_body(narrow):
    same = card('The same on both paths', [
        ('Sign-in', 'Codex’s own: codex login. The host reads no credential and adds no key; Orbyn shows the command and never runs it.'),
        ('Program', 'The person’s own codex app-server, never bundled. Models and limits read from it.'),
        ('Replies, tools, plans, questions', 'Codex’s own notifications reach the thread untouched; a question it asks is a question to the person, answered by the question’s text.')])
    diff = card('What would differ on the host', [
        (tag('Asking'), 'The host asks on request (or the stricter untrusted) and runs read-only (the default) or workspace-write. It never sends approvalPolicy never or a danger-full-access sandbox, so Full access has no host equivalent in the document (question for Eng 3).'),
        (tag('One-time allow'), 'An allow reaches Codex once only (accept, never acceptForSession), so there is no “for this session” answer to offer.'),
        (tag('Rewind'), 'Native on the host too (thread/revert, then a reload), as the Rust driver already does: the same dialog. The kept turn stays, later turns go.'),
        (tag('Steer'), 'Answered accepted or rejected, never queued: a refused steer moves the message to the queue.'),
        (tag('Subagents'), 'A running subagent thread holds the run open until the last one ends (plus a short grace), after 5 minutes without a notification, or 30 minutes in all; then it ends as stopped.')])
    notdone = card('Not done in the host', [
        ('stopTask and the background request', 'Not offered. A background shell is neither held nor reported.'),
        ('probe and a real login flow', 'Not offered: the Codex confinement check would use probe.'),
        ('Open question', 'The Rust driver’s sandbox setting (ORBYN_CODEX_SANDBOX) and goal control have no counterpart in the host document. Whether the host honours them is for Eng 3.')])
    return same + diff + notdone


new_html['host-codex-differences'] = frame(
    'host-codex-differences', 'Codex on the engine host: what would differ for a person', 'Planned',
    CODEX_CAP + READ + 'docs/engine-host-protocol.md (Codex family), engine-host/{README.md,src/families/codex.mjs}, agents/driver/host/{mod.rs,delta.rs}, agents/driver/codex/mod.rs, agents/engines/mod.rs.',
    page_stage(False, (1120, 1000), 'Codex on the engine host', 'What would differ', codex_body(False)))
new_html['host-codex-differences-narrow'] = frame(
    'host-codex-differences-narrow', 'Codex on the engine host: what would differ for a person, in a narrow window', 'Planned',
    CODEX_CAP + 'In a 560 px window the cards stack and the text wraps. ' + READ + 'the Codex family in docs/engine-host-protocol.md.',
    page_stage(True, (560, 1100), 'Codex on the engine host', 'What would differ', codex_body(True)))

# ================================================================ group 3: Cursor on the host
HIDE_CAP = ('Planned: built behind a flag. Cursor on the engine host runs only with ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST set (HostConfig.with_cursor); no setting turns it on, so a person cannot reach it, and Cursor SDK use is also not yet allowed. '
            'Flag off, Cursor is the ACP engine it was: every mode, no notice, no refusal, no Reviewer only, and no Cursor row in the Engine host group. Intel Macs show Not used (the single executable crashes there). '
            'This frame says what is built and what is hidden; the screens are cursor-thread-*. No real Cursor turn has run: there is no key and no terms decision, and the tests use a stand-in engine. ')


def hide_body(narrow):
    built = card('Built in the service (app #1022)', [
        ('One mode', 'permission_modes is [no_approvals] for Cursor on the host. A saved mode outside it never falls back to Supervised.'),
        ('Refusal at run start', '409 engine_mode_refused for a saved Supervised or Auto edits, on a send, a goal or command start, a queued message and a preparation retry. Auto and Full access run as no approvals. The notice comes first.'),
        ('Notice, once per project', 'GET and POST notice routes, local only; the acknowledgement is the person’s and writes one audit row. 404 for an engine with no notice.'),
        ('Run without approvals', 'POST send-without-approvals: one turn, nothing stored, so the next send is refused again. It writes an audit row and does not skip the notice.'),
        ('Crew role', 'reviewer_only with the reason “Not yet confined for writing work”. The router refuses a writing pick (“Cursor is reviewer only: Not yet confined for writing work.”), never swaps it, and a reviewer lane may use it.'),
        ('Key', 'CURSOR_API_KEY reaches the host only through the core, after the person’s opt-in. It is in no frame, log or answer.')])
    web = card('Built in the web, with a stub client', [
        ('Drawn from the service’s answers', 'The one-mode pick, the notice card (on engine_notice_required), the refusal card (on engine_mode_refused), Choose another engine, the Details Engine row and the Reviewer only chip.'),
        (tag('Continue and Run this thread without approvals', 'Stub'), 'cursorThreadApi makes no request and answers “This service does not offer that yet.”, so both fail with their message kept (host-cursor-continue-failed). The notice is never read, so the Details Engine row shows the model.'),
        (tag('The run it is meant to start', 'Planned'), 'host-cursor-override-running.')])
    hidden = card('Hidden, or not drawn', [
        ('Flag off', 'Nothing above exists. The Engine host group has a Claude Code row (Not used) and no Cursor row.'),
        (tag('Lifting Reviewer only', 'Planned'), 'It lifts only when the Cursor confinement check passes under the host prefix; no code reads that check yet.'),
        (tag('Terms', 'Planned'), 'Cursor SDK use is not yet allowed, so every Cursor host frame is Planned.')])
    return built + web + hidden


new_html['host-cursor-built-hidden'] = frame(
    'host-cursor-built-hidden', 'Cursor on the engine host: what is built, and what is hidden', 'Planned',
    HIDE_CAP + READ + 'docs/cursor-thread-contract.md, agents/driver/host/mod.rs, agents/engines/{mod.rs,notice.rs}, conversation/runs/admission.rs, crew/filters.rs, web/src/features/cursorthread/*.',
    page_stage(False, (1120, 1090), 'Cursor on the engine host', 'Built behind a flag', hide_body(False)))
new_html['host-cursor-built-hidden-narrow'] = frame(
    'host-cursor-built-hidden-narrow', 'Cursor on the engine host: what is built, and what is hidden, in a narrow window', 'Planned',
    HIDE_CAP + 'In a 560 px window the cards stack and the text wraps. ' + READ + 'cursor-thread-contract.md, cursorthread/api.ts.',
    page_stage(True, (560, 1220), 'Cursor on the engine host', 'Built behind a flag', hide_body(True)))

NOTICE_CARD = ('<div role="group" aria-label="Before the first Cursor run" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--sel);font-size:13px;margin:0 28px 8px;max-width:660px">'
               '%s<div style="display:flex;flex-direction:column;gap:10px;align-items:flex-start;min-width:0;flex:1"><span style="color:var(--t1)">Cursor does not ask before acting. Its own sandbox applies.</span>'
               '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><span class="btn" role="button">Continue</span><span class="ghost" role="button">Choose another engine</span></span></div></div>'
               % '<svg class="ic sm" aria-hidden="true" style="flex:none;margin-top:2px"><use href="#i-info"/></svg>')
ERR_LINE = '<p class="field-error composer-error" role="alert" style="margin:0 28px 8px;max-width:660px;color:var(--red)">Couldn’t save that. This service does not offer that yet. Your message is kept.</p>'
FAIL_CAP = ('Planned: built behind a flag, and not reachable in the web build today. Continue on the first-run notice writes the acknowledgement (POST notice/acknowledge, the person’s write, one audit row). The service has the route (app #1022), '
            'but the web’s client for it is a stub (cursorthread/api.ts): it sends nothing and answers “This service does not offer that yet.”, and the composer shows “Couldn’t save that. &lt;reason&gt; Your message is kept.” (useEngineGate.tsx). '
            'The notice stays, Send stays dimmed and the message stays in the box; pressing Continue again tries again. Run this thread without approvals fails the same way, with “Couldn’t start the run. This service does not offer that yet. Your message is kept.”. '
            'The frame is what the current code does, not the intended design (cursor-thread-first-run). Question for Eng 2 and Eng 3: swap the stub for the real calls. ')
new_html['host-cursor-continue-failed'] = frame(
    'host-cursor-continue-failed', 'Cursor thread: Continue could not save the notice', 'Planned',
    FAIL_CAP + READ + 'web/src/features/cursorthread/api.ts, web/src/features/thread/composer/useEngineGate.tsx.',
    thread_stage(False, '', NOTICE_CARD + ERR_LINE, comp('Run the tests.', CURSOR_PICKS, SEND_OFF)))
new_html['host-cursor-continue-failed-narrow'] = frame(
    'host-cursor-continue-failed-narrow', 'Cursor thread: Continue could not save the notice, in a narrow window', 'Planned',
    FAIL_CAP + 'In a 640 px window the card and the line keep the same layout. ' + READ + 'cursorthread/api.ts, useEngineGate.tsx.',
    thread_stage(True, '', NOTICE_CARD + ERR_LINE, comp('Run the tests.', CURSOR_PICKS, SEND_OFF)))

TL_RUN = YOU('Run the tests.') + '<div class="steps"><div class="step"><i class="spin" aria-label="Running"></i>Running <span class="t2">npm test</span></div></div>'
RUN_CAP = ('Planned: built behind a flag, and not reachable in the web build today. This is the run that Run this thread without approvals is meant to start (cursor-thread-mode-refused): the person pressed it on a Cursor thread saved in Supervised or Auto edits, '
           'the service ran exactly one turn with no approvals (POST send-without-approvals, one audit row) and stored nothing. The refusal card is gone, the thread looks like any running thread, and the mode pick reads No approvals (Cursor), dimmed with the other controls while the turn runs. '
           'The thread’s saved mode is still Supervised: the next send is refused again and the card comes back. The web’s client for this route is a stub today, so the person sees host-cursor-continue-failed’s kind of error instead. ')
new_html['host-cursor-override-running'] = frame(
    'host-cursor-override-running', 'Cursor thread: the one turn run without approvals', 'Planned',
    RUN_CAP + READ + 'conversation/runs/admission.rs (admit_without_approvals), web/src/features/thread/composer/{Composer.tsx,useEngineGate.tsx}, docs/cursor-thread-contract.md.',
    thread_stage(False, TL_RUN, '', comp('Ask anything. @ files, $ skills, / commands', CURSOR_PICKS_BUSY, STOP, True)))
new_html['host-cursor-override-running-narrow'] = frame(
    'host-cursor-override-running-narrow', 'Cursor thread: the one turn run without approvals, in a narrow window', 'Planned',
    RUN_CAP + 'In a 640 px window the thread keeps the same layout. ' + READ + 'admission.rs, Composer.tsx.',
    thread_stage(True, TL_RUN, '', comp('Ask anything. @ files, $ skills, / commands', CURSOR_PICKS_BUSY, STOP, True)))


def refused_page(narrow):
    head = ('<div class="acs-hd"><b>Why no engine was picked</b><span class="st warn"><i class="sd"></i>Needs you</span>%s</div>' % planned())
    box = ('<div class="acs-bx" role="alert"><b>The pinned engine can’t take this task</b><p>Cursor is reviewer only: Not yet confined for writing work.</p>'
           '<p>Nothing was started. The task keeps its place in Needs you, and Crew does not swap in another engine.</p></div>')
    cons = ('<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">Every engine considered, and why not</b><div class="acs-cl"><div><b>Cursor</b>'
            '<small>Cursor is reviewer only: Not yet confined for writing work.</small></div></div></div>')
    more = ('<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">Cursor may still review</b><div class="acs-cl"><div><b>Reviewer lane</b>'
            '<small>The router refuses only a writing pick. A reviewer lane may use Cursor.</small></div></div>'
            '<p class="acs-mu">It stays reviewer only until the Cursor confinement check passes under the host prefix; no code reads that check yet.</p></div>')
    act = '<div style="display:flex;gap:6px"><span class="ghost sm" role="button">Choose another engine</span>%s</div>' % planned()
    return ('<div class="ph bar"><h3>Use next in the auth redirect</h3><span class="sub">Route</span></div><div class="acs-pg">%s%s%s%s%s'
            '<p class="acs-mu">Workers run as you, with your machine’s permissions.</p></div>' % (head, box, cons, more, act))


def refused_stage(narrow, size):
    st = stage_of('engine-picker-crew-tiers-narrow' if narrow else 'engine-picker-crew-tiers')
    a = st.index('<div class="ecol">')
    b = balanced_div(st, a)
    st = st[:a] + '<div class="ecol">%s</div>' % refused_page(narrow) + st[b:]
    return resize(st, size)


CREW_CAP = ('Planned for the screen; built in the service, behind a flag. With ORBYN_ENGINE_HOST_CURSOR=1 the service marks Cursor reviewer_only with the reason “Not yet confined for writing work” (notice.rs), and a Crew task that pins Cursor to write is refused at its start: '
            'crew/filters.rs refuses a writing pick of a reviewer-only engine with RejectionWhy missing_capability and the sentence “Cursor is reviewer only: Not yet confined for writing work.”, never swaps the engine, and lets a reviewer lane use it (crew/tests/reviewer_only.rs). '
            'The Route card draws a refusal’s message only when a path class took part, and the card for a pinned engine, its title and “Choose another engine” are Planned (the beta has no pick or reassign), as in acp-status-crew-start-refused. '
            'The Reviewer only chip with this reason as its tooltip is drawn in the Crew page’s crew-cursor-reviewer-only. This router sentence is not unified with the chip’s reason or the thread notice: three wordings exist. Sample: the task is an example. ')
new_html['host-cursor-crew-start-refused'] = frame(
    'host-cursor-crew-start-refused', 'Crew: a pinned Cursor refused for a brief that writes', 'Planned',
    CREW_CAP + READ + 'crew/filters.rs, crew/tests/reviewer_only.rs, agents/engines/notice.rs, RouteCard.tsx.', refused_stage(False, (1120, 760)))
new_html['host-cursor-crew-start-refused-narrow'] = frame(
    'host-cursor-crew-start-refused-narrow', 'Crew: a pinned Cursor refused for a brief that writes, in a narrow window', 'Planned',
    CREW_CAP + 'In a 560 px window the sentences wrap and nothing is cut. ' + READ + 'crew/filters.rs.', refused_stage(True, (560, 640)))

assert set(new_html) == set(NEW), set(new_html) ^ set(NEW)

# ================================================================ place, TOC, count
PLACE = [('enginehost-detail-mismatch', CLAUDE), ('engine-acp-codex-failed', CODEX), ('cursor-thread-details-other-engine', CURSOR)]
for after, sids in PLACE:
    m = sec(out, after)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]
TOC = {'host-claude-history-edit-from-here': 'Claude Code thread: Edit from here, on the engine host',
       'host-claude-history-edit-from-here-narrow': 'Claude Code thread: Edit from here, on the engine host, in a narrow window',
       'host-claude-history-rewound': 'Claude Code thread: after Rewind, on the engine host',
       'host-claude-history-rewound-narrow': 'Claude Code thread: after Rewind, on the engine host, in a narrow window',
       'host-claude-history-outcomes': 'Claude Code on the engine host: rollback, history and subagent transcripts, what each does (Planned)',
       'host-claude-history-outcomes-narrow': 'Claude Code on the engine host: rollback, history and subagent transcripts, what each does, in a narrow window (Planned)',
       'host-codex-differences': 'Codex on the engine host: what would differ for a person (Planned)',
       'host-codex-differences-narrow': 'Codex on the engine host: what would differ for a person, in a narrow window (Planned)',
       'host-cursor-built-hidden': 'Cursor on the engine host: what is built, and what is hidden (Planned)',
       'host-cursor-built-hidden-narrow': 'Cursor on the engine host: what is built, and what is hidden, in a narrow window (Planned)',
       'host-cursor-continue-failed': 'Cursor thread: Continue could not save the notice (Planned)',
       'host-cursor-continue-failed-narrow': 'Cursor thread: Continue could not save the notice, in a narrow window (Planned)',
       'host-cursor-override-running': 'Cursor thread: the one turn run without approvals (Planned)',
       'host-cursor-override-running-narrow': 'Cursor thread: the one turn run without approvals, in a narrow window (Planned)',
       'host-cursor-crew-start-refused': 'Crew: a pinned Cursor refused for a brief that writes (Planned)',
       'host-cursor-crew-start-refused-narrow': 'Crew: a pinned Cursor refused for a brief that writes, in a narrow window (Planned)'}
assert set(TOC) == set(NEW)
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])
for after, sids in PLACE:
    m = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(after), out)
    assert m and len(re.findall(r'<a href="#%s">' % re.escape(after), out)) == 1, after
    out = out[:m.end()] + ''.join(link(s) for s in sids) + out[m.end():]
old_count = 'Sample data, not a real workspace. %d screens' % n_before
assert out.count(old_count) == 1
out = out.replace(old_count, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out, sid
    planned_frame = 'sbb-label">Planned</span>' in s
    assert planned_frame == TOC[sid].endswith('(Planned)'), sid
    assert ('sbb-label">Beta</span>' in s) == (not planned_frame), sid
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
for sid in CT:
    assert 'Planned until Cursor SDK use is allowed.' not in sec(out, sid).group(0), sid
    assert 'built behind a flag' in sec(out, sid).group(0), sid
assert OLD_CAN not in out
# everything outside the new and the changed sections is identical
check = out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1)
    check = check.replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the new and changed frames changed'
# the stage of every caption-only change is identical
for sid in CHANGED:
    if sid in STAGE_CHANGED:
        continue
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a[a.index('<div class="stage">'):] == b[b.index('<div class="stage">'):], sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added, %d changed' % (OUT, len(NEW), len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added, %d changed' % (len(NEW), len(CHANGED)))
