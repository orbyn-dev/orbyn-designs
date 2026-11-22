#!/usr/bin/env python3
"""Engineer page: the Claude path after app #1245 (Claude path, part 2: engine picker rows and the host-down lines in the thread) (audit/pass-113-claude-path-part2-1245.md).
Run after fix_engineer_claude_path_beta_1234.py and fix_engineer_claude_rows_1244.py.

What #1245 built (app origin/main 82a8d0fdd, merge of feature commit 237b5a72b; read only with `git show origin/main:<path>`; the code decides):
  - Engine picker (web/src/features/thread/composer/ModelPicker.tsx, styles/model-picker.css): the Claude engine is two sections, Claude (SDK) and Claude (CLI), with one chip each in the
    provider row (sectionsOf :157). A section's heading is the path name, the engine's state word (Ready, Not found or Signed out, the same on both: StateWord :193) and, on the SDK
    section only, the host's own chip (HostStateChip :198); under it the helper line (CLAUDE_SDK_NOTE / CLAUDE_CLI_NOTE, claudePath.ts:11). The state words and chips are muted text with a
    coloured dot (.model-state, model-picker.css:324), not pills. A section whose engine is not installed or signed out shows that state in place of its models on both paths
    (engineState :142); the SDK section alone shows its host's state (sectionState :173): the service's sentence with Use Claude (CLI) and the action the state allows (ClaudeHostActions,
    HostUi.tsx:120: Update Orbyn only on a mismatch with an update ready, Try again only on Can't start that can retry, Use Claude (CLI) only while the path is the SDK). The CLI section stays
    pickable while the host is down. Clicking a heading or picking a model writes claude_engine_path once (writePath :306); a failed write says "Nothing changed." and keeps the old mark.
    The picker is 480 px wide with Claude, 320 px at 640 px (model-picker.css:119, :114); the list grows to its content up to 100dvh - 190 px and then scrolls (:122).
  - Thread composer (HostUi.tsx useHostLine :176, ClaudeComposerHostLine :227, enginehost.css .eh-line :45, .eh-line.info :95): for a Claude thread on the SDK path whose host is Crashed, Restarting,
    Can't start or Version mismatch, one line above the composer with the service's sentence and the same actions as the picker. Restarting/Crashed is the blue line with the Info icon, the others
    the red line with the alert icon; the text takes the line's colour. Send is never blocked or redirected for Claude (sendBlocked false): the old "<engine> can't send: ... no other way to run
    here" line is the other engines' (EngineComposerHostLine :244). No line on the CLI path.
  - Failed run (items.tsx Notice :213, ClaudeHostFailureActions :197; ThreadBanners.tsx:100): a run that failed with engine_unavailable or engine_host_stopped on a Claude thread shows the
    service's sentence with Use Claude (CLI) (SDK path only) and Try again (always; it asks the host to start and sends nothing), no code pill, no Update Orbyn; the error banner's Retry is
    suppressed for those two codes. A call that never finished in a failed run is drawn stopped (callState, toolCalls.ts:75): the square mark and muted text, no note.
  Not built: Eng 3's has_driver (the client never sets it), so another engine's can't-send line keeps its wording; a packaged real turn on the SDK path is not observed.

Changed sections:
  Planned -> Beta (22): claude-path-picker-* (14) and claude-path-thread-host-restarting, -host-unavailable, -host-mismatch, -run-cut (8), each + -narrow. Label, h2 and TOC suffix ' (Planned)'
    removed; captions rewritten to what is built; the pictures redrawn to the code (state words as dot + word, the lines' text colours, radius, icons and button spacing, the Info icon, the stopped call).
  Older frames (19): every one draws a picker with the Claude engine in it, so each is redrawn with Claude as two sections (chips, headings, helper lines, state words, 480 px or 320 px wide); the decision for each id is in the audit note.
  Sentences made false by #1245 (enginehost-states): Use Claude (CLI) is built in the picker and the thread too.
No frame added or removed; ids and the screen count are stable; the only TOC change is the ' (Planned)' suffix of the relabelled frames.
Idempotent: does nothing when claude-path-picker-sdk already reads Beta. `--out PATH` writes to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def stage_of(s):
    return s[s.index('<div class="stage">'):]


def caption_span(s):
    a = s.index('</h2>') + len('</h2>')
    b = s.index('<div class="stage">')
    return a, b


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
PICKER_STATES = ['sdk', 'cli', 'not-found', 'signed-out', 'host-unavailable', 'host-mismatch', 'host-restarting']
THREAD_STATES = ['host-restarting', 'host-unavailable', 'host-mismatch', 'run-cut']
PICKER = [('claude-path-picker-' + s + n) for s in PICKER_STATES for n in ('', '-narrow')]
THREAD = [('claude-path-thread-' + s + n) for s in THREAD_STATES for n in ('', '-narrow')]
NEW_BETA = PICKER + THREAD
assert len(PICKER) == 14 and len(THREAD) == 8 and all(i in ALL_IDS for i in NEW_BETA)
ENGINEHOST = ['enginehost-states']
ENGINEHOST_STATES_HEIGHT = 1175

if '<span class="sbb-label">Beta</span>' in sec(out, 'claude-path-picker-sdk').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

n_before = len(ALL_IDS)
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before
toc_before = re.findall(r'<a href="#([^"]+)"', src)
toc_line_old = [l for l in src.split('\n') if 'href="#claude-path-picker-sdk"' in l]
assert len(toc_line_old) == 1


def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


def set_section(sid, new):
    global out
    m = sec(out, sid)
    out = out[:m.start()] + new + out[m.end():]


def div_end(s, i):
    """Index just after the </div> that closes the <div at s[i]."""
    assert s.startswith('<div', i), s[i:i + 30]
    depth = 0
    for m in re.finditer(r'<div\b|</div>', s[i:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return i + m.end()
    raise AssertionError('unbalanced div')


# ---------------------------------------------------------------- relabel Planned -> Beta (h2, title suffix, TOC suffix)
toc_new_line = toc_line_old[0]
for sid in NEW_BETA:
    m = re.search(r'<section id="%s"><h2>(.*?) \(Planned\)<span class="sbb-label">Planned</span>\n?</h2>' % re.escape(sid), sec(out, sid).group(0))
    assert m, sid
    title = m.group(1)
    s = sec(out, sid).group(0)
    new = s.replace(m.group(0), '<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2>' % (sid, title), 1)
    set_section(sid, new)
    old_a = '<a href="#%s">%s (Planned)</a>' % (sid, title)
    assert toc_new_line.count(old_a) == 1, sid
    toc_new_line = toc_new_line.replace(old_a, '<a href="#%s">%s</a>' % (sid, title))
assert out.count(toc_line_old[0]) == 1
out = out.replace(toc_line_old[0], toc_new_line)

# ---------------------------------------------------------------- the picker pictures: state words as the code draws them (dot and word, no pill)
DOT = {'ok': 'var(--green)', 'info': 'var(--blue)', 'err': 'var(--red)', '': 'currentColor'}


def ms(label, tone, spin=False):
    """The code's .model-state: muted 11 px text with a 6 px dot (a spinner after the dot while a host is starting or restarting)."""
    sp = '<i class="spin" aria-hidden="true"></i>' if spin else ''
    return ('<span style="display:inline-flex;align-items:center;gap:4px;color:var(--t3);font-size:11px;white-space:nowrap">'
            '<i style="width:6px;height:6px;border-radius:50%%;background:%s;display:inline-block"></i>%s%s</span>' % (DOT[tone], sp, label))


HEAD_RE = re.compile(r'(<div class="mph" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">Claude \((?:SDK|CLI)\))(.*?)(</div>)')
PILL_RE = re.compile(r'<span class="st (ok|err|info|)"[^>]*>(<i class="sd"></i>|<i class="spin" aria-hidden="true"></i>)([^<]+)</span>')
LIST_OLD = '<div class="mpl" style="height:auto;padding-bottom:6px">'
LIST_NEW = '<div class="mpl" style="height:auto;padding-bottom:8px">'


def picker_pills(stage):
    heads = HEAD_RE.findall(stage)
    assert len(heads) == 2, len(heads)

    def swap(m):
        pills = PILL_RE.findall(m.group(2))
        assert pills and ''.join('x' for _ in pills) and len(PILL_RE.sub('', m.group(2))) == 0, m.group(2)
        return m.group(1) + ''.join(ms(label, tone, spin='spin' in dot) for tone, dot, label in pills) + m.group(3)
    stage = HEAD_RE.sub(swap, stage)
    assert stage.count(LIST_OLD) == 1
    stage = stage.replace(LIST_OLD, LIST_NEW)
    assert 'class="st ' not in ''.join(HEAD_RE.findall(stage)[0]) and stage.count('Claude (SDK)') >= 2
    return stage


for sid in PICKER:
    s = sec(out, sid).group(0)
    k = s.index('<div class="stage">')
    set_section(sid, s[:k] + picker_pills(s[k:]))

# ---------------------------------------------------------------- the thread pictures: the host line as the code draws it, the failed run's notice and the stopped call
ALERT_SVG = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:16px;height:16px"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/></svg>')
INFO_SVG = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:16px;height:16px"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>')
OCTAGON_SVG = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px;color:var(--red)"><path d="M12 16h.01"/><path d="M12 8v4"/>'
               '<path d="M15.312 2a2 2 0 0 1 1.414.586l4.688 4.688A2 2 0 0 1 22 8.688v6.624a2 2 0 0 1-.586 1.414l-4.688 4.688a2 2 0 0 1-1.414.586H8.688a2 2 0 0 1-1.414-.586l-4.688-4.688A2 2 0 0 1 2 15.312V8.688a2 2 0 0 1 .586-1.414l4.688-4.688A2 2 0 0 1 8.688 2z"/></svg>')
BTN = '<span class="ghost sm" role="button">%s</span>'


def eh_line(waiting, sentence, buttons):
    """ClaudeComposerHostLine: .eh-line is a flex row (gap 10, padding 10px 14px, radius 16, 13 px) whose text and icon take the line's colour (danger, or blue while the host restarts);
    the actions are direct children of the row. The margin and the 660 px cap are the frame's own (they line it up with the composer)."""
    color, bg = ('var(--blue)', 'var(--blue-bg)') if waiting else ('var(--red)', 'var(--red-bg)')
    return ('<div role="alert" style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:16px;background:%s;color:%s;font-size:13px;margin:0 28px 8px;max-width:660px">%s'
            '<span style="flex:1;min-width:0;overflow-wrap:anywhere">%s</span>%s</div>') % (bg, color, INFO_SVG if waiting else ALERT_SVG, sentence, ''.join(BTN % b for b in buttons))


LINES = {
    'host-restarting': (True, 'The engine host stopped and is restarting.', ['Use Claude (CLI)']),
    'host-unavailable': (False, 'The engine host is unavailable after repeated failures: the engine host closed its output', ['Use Claude (CLI)', 'Try again']),
    'host-mismatch': (False, 'The engine host does not match this app version (app protocol 1, host protocol 2). Update Orbyn.', ['Update Orbyn', 'Use Claude (CLI)']),
}
ALERT_RE = re.compile(r'<div role="alert" style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;')

for state, (waiting, sentence, buttons) in LINES.items():
    for sid in ('claude-path-thread-' + state, 'claude-path-thread-' + state + '-narrow'):
        s = sec(out, sid).group(0)
        k = s.index('<div class="stage">')
        st = s[k:]
        ms_ = list(ALERT_RE.finditer(st))
        assert len(ms_) == 1, sid
        a = ms_[0].start()
        b = div_end(st, a)
        old = st[a:b]
        assert sentence in old and all((BTN % x) in old for x in buttons), sid
        set_section(sid, s[:k] + st[:a] + eh_line(waiting, sentence, buttons) + st[b:])

OLD_STEP = ('<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true" style="color:var(--red)"><use href="#i-term"/></svg>Ran <span class="t2">npm test</span>'
            '<span class="t3" style="margin-left:8px;font-size:12px">stopped when the engine host stopped</span></div></div>')
NEW_STEP = ('<div class="steps tc"><div class="tg"><div class="tcr s-stop" role="button" tabindex="0" aria-expanded="false" aria-label="Ran npm test, stopped">'
            '<span class="tic"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg></span><span class="lb"><span class="tla">Ran</span><span class="tlb tlfill">npm test</span></span>'
            '<span class="du"></span><span class="chev"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div></div></div>')
OLD_ICON = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:14px;height:14px;color:var(--red)"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/>'
            '<path d="M12 16h.01"/></svg>')
for sid in ('claude-path-thread-run-cut', 'claude-path-thread-run-cut-narrow'):
    edit(sid, OLD_STEP, NEW_STEP)
    edit(sid, OLD_ICON, OCTAGON_SVG)

# ---------------------------------------------------------------- captions
CODE_READ_OLD = re.compile(r'Code read \(app origin/main 7203a47b5\): [^<]*')
CODE_PICKER = ('web/src/features/thread/composer/ModelPicker.tsx, features/enginehost/{HostUi.tsx,gaps.ts,hostText.ts,enginehost.css}, styles/model-picker.css, product/engines/claudePath.ts, '
               'docs/sdk-default-plan.md step 5')
CODE_THREAD = ('web/src/features/enginehost/{HostUi.tsx,enginehost.css}, features/thread/{items.tsx,ThreadBanners.tsx,toolCalls.ts}, features/thread/composer/Composer.tsx, styles/{thread-ask.css,toolcalls.css}, '
               'product/engines/claudePath.ts, docs/sdk-default-plan.md step 5')


def code_read(files):
    return 'Code read (app origin/main 82a8d0fdd, #1245): ' + files + '.'


NOT_OBSERVED = 'Not observed in a running app: this is read from the code; no packaged turn on either path has been seen.'
PICKER_SHAPE = ('Beta. The engine picker (the model picker; the composer, the draft and the project default open the same one) lists the Claude engine as two sections, Claude (SDK) and Claude (CLI), '
                'with one chip each in the provider row (orbyn-engineering #1245; every other engine keeps one section under its own name). A section’s heading is the path name, the engine’s state '
                'word with a dot (Ready, Not found or Signed out, the same on both because both run the same installed claude) and, on the SDK section only, the engine host’s own chip; under it is the '
                'helper line from the Providers list. The words are muted text with a coloured dot, not pills. Clicking a heading or picking a model writes claude_engine_path once, with no dialog and '
                'no restart; a write that fails says “Nothing changed.” and the reason under the chips, and the old path keeps its mark. Only the chosen path’s model carries the mark. '
                'A state row is not shown while the search field has text (its rows are not models). Pickers are disabled while a turn runs, so this is an idle thread. ')
PICKER_WIDTH = 'The picker is 480 px wide with the two paths%s. '
PICKER_NARROW = ' In a 640 px window the picker is 320 px: helper lines and sentences wrap under their names, the actions stay on the row and nothing is cut.'

PICKER_CAPTIONS = {
    'sdk': 'The SDK is the chosen path (the default): the mark is on its model and its host chip reads Running. ',
    'cli': 'The CLI is the chosen path: the mark is on the CLI section’s model. The SDK section keeps its host chip and nothing switches the person back; Switch to Claude (SDK) above the composer (claude-path-thread-cli-switch) is the quiet way back. Both paths use the same transcript files. ',
    'not-found': ('The engine itself is missing, so both sections show Not found and, in place of their models, the app’s own state row on each: “Not installed”, “claude isn’t installed on this computer.” and a '
                  'Check again button, which asks the service to look again. Nothing on a state row can be picked. The SDK section keeps its host chip. '),
    'signed-out': ('The engine is signed out, so both sections show Signed out and, in place of their models, “Signed out”, “Sign in to Claude Code in a terminal, then try again.”, with no button: the person signs in '
                   'in their own terminal and Orbyn never handles the credential. The state is the engine’s and is the same on both paths. '),
    'host-unavailable': ('The engine host gave up starting, so the SDK section shows Can’t start in its heading and, in place of its models, the service’s sentence (the reason here is a sample) with two actions: '
                         'Use Claude (CLI) saves claude_engine_path as cli, and Try again asks the host to start (drawn only where the host can retry). The CLI section is unaffected and stays pickable below; '
                         'picking a model there writes cli and picks it. Nothing switches by itself. '),
    'host-mismatch': ('The engine host does not match this app, so the SDK section shows Version mismatch in its heading and, in place of its models, the service’s mismatch sentence with Update Orbyn (first; drawn '
                      'only when the app has an update downloaded and ready, which this sample assumes) and Use Claude (CLI). The CLI section is unaffected. '),
    'host-restarting': ('The engine host stopped and is coming back, so the SDK section shows Restarting (a spinner after the dot) and “Restarting the engine host” with “The engine host stopped and is restarting.” and '
                        'Use Claude (CLI) only: there is no Try again, because the host restarts by itself (up to five times in five minutes). Crashed reads the same. The CLI section is unaffected. '),
}

for state in PICKER_STATES:
    for narrow in (False, True):
        sid = 'claude-path-picker-' + state + ('-narrow' if narrow else '')
        text = PICKER_SHAPE + PICKER_CAPTIONS[state] + (PICKER_WIDTH % '' if not narrow else '')
        text = text.rstrip()
        if narrow:
            text += PICKER_NARROW
        text = text + ' ' + NOT_OBSERVED + ' ' + code_read(CODE_PICKER)
        s = sec(out, sid).group(0)
        a, b = caption_span(s)
        assert s[a:b].startswith('<p>Planned. The Claude path is built in the web in three places') and s[a:b].endswith('</p>'), sid
        set_section(sid, s[:a] + '<p>' + text + '</p>' + s[b:])

LINE_SHAPE = ('Beta. For a Claude thread on the SDK path (a named Claude instance too) whose engine host is down, one line above the composer carries the service’s own sentence and the actions its state allows '
              '(orbyn-engineering #1245; the same sentences and actions as the Claude Code page banner and the picker). Use Claude (CLI) saves claude_engine_path as cli for the next message: no dialog, the line goes, '
              'the thread is not reopened and the message is not sent again by itself. Send is never blocked or redirected for Claude: a message sent while the host is down fails its run with the host’s sentence '
              '(claude-path-thread-run-cut) and never falls back by itself. The line is not drawn on the CLI path, with a host that is only starting or not started, or on another engine; another engine keeps its own wording. ')
LINE_CAPTIONS = {
    'host-restarting': ('The host is Restarting (Crashed reads the same): the blue line with the Info icon, its text in blue, and Use Claude (CLI) only. There is no Try again, because the host restarts by itself, '
                        'and no Update Orbyn. The line leaves when the host is back. '),
    'host-unavailable': ('The host is Can’t start: the red line with the alert icon, its text in red, the sentence (the reason is a sample), Use Claude (CLI) and Try again. Try again asks the host to start '
                         '(only where it can retry) and is off while it works; a failure says “That didn’t work.” in the line. The old wording for this state, “Claude Code can’t send: its engine host is unavailable and '
                         'Claude Code has no other way to run here.” with Restart engine host, is gone for Claude; other engines keep it (enginehost-thread-send-disabled). '),
    'host-mismatch': ('The host does not match the app: the red line with the service’s mismatch sentence (both protocol numbers, ending “Update Orbyn.”), Update Orbyn first (drawn only when the app has an update '
                      'downloaded and ready, which this sample assumes; with none the line carries Use Claude (CLI) alone) and Use Claude (CLI). A failed Update Orbyn says “That didn’t work.” in the line. '),
}
NARROW_LINE = (' In an 800 px window the sentence wraps inside the line and the buttons stay on the right of it; the line is the width of the composer and nothing is cut.')
for state in ('host-restarting', 'host-unavailable', 'host-mismatch'):
    for narrow in (False, True):
        sid = 'claude-path-thread-' + state + ('-narrow' if narrow else '')
        text = LINE_SHAPE + LINE_CAPTIONS[state]
        text = text.rstrip() + (NARROW_LINE if narrow else '') + ' ' + NOT_OBSERVED + ' ' + code_read(CODE_THREAD)
        s = sec(out, sid).group(0)
        a, b = caption_span(s)
        assert s[a:b].startswith('<p>Planned. The Claude path is built in the web in three places') and s[a:b].endswith('</p>'), sid
        set_section(sid, s[:a] + '<p>' + text + '</p>' + s[b:])

CUT = ('Beta. A Claude run on the SDK path that the engine host could not start (code engine_unavailable) or cut mid-run (engine_host_stopped, “The engine host stopped. Your work in the project is kept; send your message '
       'again.”) fails with the service’s own sentence under “Run failed” (orbyn-engineering #1245). The code pill is not drawn for these two codes, and the error banner’s Retry is suppressed for them (a second Retry would send the '
       'message). The failed run carries two actions, in this order: Use Claude (CLI), which saves claude_engine_path as cli (drawn only while the path is the SDK), and Try again, which asks the host to start and sends nothing '
       '(it is drawn whatever state the host reports); there is no Update Orbyn here. Once the path is the CLI both go, the failed run stays and the person sends the message again; a failure says “That didn’t work.” or '
       '“Nothing changed.” with the reason under the buttons. A call that had not finished is drawn stopped: the square mark and muted text, with no note. The match is by code, never by the sentence, and another engine’s '
       'failure keeps its code pill and no actions. ')
for narrow in (False, True):
    sid = 'claude-path-thread-run-cut' + ('-narrow' if narrow else '')
    text = CUT + ('In an 800 px window the sentence wraps and the two buttons stay on one line under it; nothing is cut. ' if narrow else '') + NOT_OBSERVED + ' ' + code_read(CODE_THREAD)
    s = sec(out, sid).group(0)
    a, b = caption_span(s)
    assert s[a:b].startswith('<p>Planned. The Claude path is built in the web in three places') and s[a:b].endswith('</p>'), sid
    set_section(sid, s[:a] + '<p>' + text + '</p>' + s[b:])

# ---------------------------------------------------------------- enginehost-states: sentences that said Use Claude (CLI) was Planned in the picker and the thread
BUILT_EVERYWHERE = 'built in the Claude Code page banner, the engine picker and the thread (a line above the composer, and on the failed run)'
edit('enginehost-states', 'is built in the Claude Code page banner and Planned in the picker and the thread', 'is ' + BUILT_EVERYWHERE, count=3)
edit('enginehost-states',
     'the picker and thread lines are Planned (the other claude-path-* frames). ',
     'the picker rows and the thread lines are built too (app #1245; claude-path-picker-*, claude-path-thread-host-*, claude-path-thread-run-cut). ')
edit('enginehost-states',
     'Planned: Use Claude (CLI) in the picker and the thread, and the lines that need fields the service does not send',
     'Built too: Use Claude (CLI) in the picker, in the thread line and on the failed run (#1245). Planned: the lines that need fields the service does not send')
# the longer sentences in the picture need room: the window grows with them (the scan found 40 px of the Engine host list cut)
edit('enginehost-states', '<div class="app uni has-side" style="height:1130px">', '<div class="app uni has-side" style="height:%dpx">' % ENGINEHOST_STATES_HEIGHT)

# ================================================================ the 19 older frames whose picker draws the Claude engine
OLD19 = ['composer', 'composer-no-effort', 'model-picker', 'model-picker-scroll-end', 'model-picker-narrow', 'engine-picker-open-unmanaged', 'engine-picker-open-states',
         'engine-picker-open-narrow', 'acp-status-picker-states', 'acp-status-picker-states-narrow', 'provider-picker', 'provider-picker-narrow', 'enginehost-picker-states',
         'enginehost-picker-missing', 'enginehost-picker-narrow', 'cursor-thread-first-run-engine', 'cursor-thread-first-run-engine-narrow', 'cursor-thread-refused-engine',
         'cursor-thread-refused-engine-narrow']
assert len(OLD19) == 19
NOTE_SDK = 'Runs through Orbyn’s engine host with the Claude Agent SDK, using your own Claude Code. Default.'
NOTE_CLI = 'Runs your Claude Code directly, without the engine host.'
NOTE_STYLE = 'font-size:11.5px;color:var(--t3);padding:0 9px 4px;line-height:1.35'
HEAD_STYLE = 'display:flex;align-items:center;gap:6px;flex-wrap:wrap'
CHECK_SVG = '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>'
CHIP_OLD = '<span class="mc" role="tab">Claude Code</span>'
CHIP_NEW = '<span class="mc" role="tab">Claude (SDK)</span><span class="mc" role="tab">Claude (CLI)</span>'


def old_claude_section(st):
    """(start, end, rows) of the Claude Code section of a picker list: its heading and the mpr rows that follow it."""
    ms_ = list(re.finditer(r'<div class="mph"[^>]*>Claude Code(?:<span class="st planned"[^>]*><i class="sd"></i>Planned</span>)?</div>', st))
    assert len(ms_) == 1, len(ms_)
    a = ms_[0].start()
    i = ms_[0].end()
    rows = []
    while st.startswith('<div class="mpr', i):
        j = div_end(st, i)
        rows.append(st[i:j])
        i = j
    assert rows
    return a, i, rows


def sdk_rows(rows):
    """The SDK section keeps the old rows (and the mark); the row's own 'Ready' line is gone because the heading now carries the state word, and the code draws no such line."""
    res = []
    for r in rows:
        r2 = re.sub(r'<small[^>]*>Ready(?: · engine host running)?</small>', '', r)
        if 'SDK missing in this build' in r2:
            # PickerGapRow is .eh-gap: 8 px above and below its text (enginehost.css:3)
            assert r2.startswith('<div class="mpr">')
            r2 = r2.replace('<div class="mpr">', '<div class="mpr" style="padding-top:8px;padding-bottom:8px">', 1)
        r2 = r2.replace('<span class="st "><i class="sd"></i>SDK missing</span>', '')
        res.append(r2)
    return res


def cli_rows(rows):
    """The CLI section lists the same models with no mark; a state row of the SDK (SDK missing) is not its own, so it gets the model row."""
    res = []
    for r in rows:
        if 'SDK missing' in r:
            res.append('<div class="mpr"><span class="mtx"><b>Opus 5.5</b></span></div>')
            continue
        r2 = re.sub(r'<small[^>]*>Ready(?: · engine host running)?</small>', '', r)
        r2 = r2.replace('<div class="mpr on"', '<div class="mpr"').replace(' aria-selected="true"', ' aria-selected="false"')
        r2 = r2.replace('<span style="display:flex;flex-direction:column;gap:6px;align-items:flex-end">' + CHECK_SVG + '</span>', '').replace(CHECK_SVG, '')
        assert 'i-check' not in r2
        res.append(r2)
    return res


def section(name, states, note, rows):
    return '<div class="mph" style="%s">%s%s</div><div style="%s">%s</div>%s' % (HEAD_STYLE, name, ''.join(states), NOTE_STYLE, note, ''.join(rows))


GROW = {'engine-picker-open-unmanaged': 127, 'engine-picker-open-states': 128, 'engine-picker-open-narrow': 143, 'acp-status-picker-states': 127, 'acp-status-picker-states-narrow': 143,
        'provider-picker': 128, 'provider-picker-narrow': 143, 'enginehost-picker-states': 119, 'enginehost-picker-missing': 128, 'enginehost-picker-narrow': 143,
        'cursor-thread-first-run-engine': 127, 'cursor-thread-first-run-engine-narrow': 143, 'cursor-thread-refused-engine': 127, 'cursor-thread-refused-engine-narrow': 143}
FADE = {'model-picker-narrow', 'engine-picker-open-unmanaged', 'engine-picker-open-states', 'engine-picker-open-narrow', 'acp-status-picker-states', 'acp-status-picker-states-narrow',
        'provider-picker', 'provider-picker-narrow', 'enginehost-picker-states', 'enginehost-picker-missing', 'enginehost-picker-narrow', 'cursor-thread-first-run-engine',
        'cursor-thread-first-run-engine-narrow', 'cursor-thread-refused-engine', 'cursor-thread-refused-engine-narrow'}
THUMB = {'composer': 62, 'composer-no-effort': 62, 'model-picker': 62, 'model-picker-scroll-end': 63, 'model-picker-narrow': 61}


def old_frame(sid):
    s = sec(out, sid).group(0)
    k = s.index('<div class="stage">')
    st = s[k:]
    assert st.count(CHIP_OLD) == 1, sid
    st = st.replace(CHIP_OLD, CHIP_NEW)
    a, b, rows = old_claude_section(st)
    host = [ms('Ready', 'ok'), ms('Running', 'ok')]
    if any('SDK missing' in r for r in rows):
        host = [ms('Ready', 'ok'), ms('Not used', '')]
    new = section('Claude (SDK)', host, NOTE_SDK, sdk_rows(rows)) + section('Claude (CLI)', [ms('Ready', 'ok')], NOTE_CLI, cli_rows(rows))
    st = st[:a] + new + st[b:]
    # the picker is 480 px wide with the two Claude paths (320 px at 640 px; the narrow frames are the 640 px windows)
    m = re.search(r'(<div class="menu mpick"[^>]*style=")width:(\d+)px', st)
    assert m, sid
    narrow = sid.endswith('-narrow')
    assert (int(m.group(2)) <= 320) == narrow or sid in ('model-picker-narrow',), (sid, m.group(2))
    st = st[:m.start()] + m.group(1) + 'width:%dpx' % (320 if narrow else 480) + st[m.end():]
    assert '>Claude Code<' not in st and 'Claude Code</div>' not in st, sid
    # the list grew with the second Claude section: frames whose list held every engine grow by the measured amount (the picker keeps its distance from the top of the window); the frames
    # that show a scrolling list of one engine's models (composer, model-picker*) keep their list and window (the list scrolls, as the code does once the content passes its cap); the Cursor frames grow too, because the
    # row they are about (Cursor ticked) would otherwise be pushed out of the list
    if sid in GROW:
        d = GROW[sid]
        m = re.search(r'<div class="mpl top" style="height:(\d+)px">', st)
        assert m, sid
        st = st[:m.start()] + '<div class="mpl top" style="height:%dpx">' % (int(m.group(1)) + d) + st[m.end():]
        m = re.search(r'<div class="app uni has-side( collapsed)?"( style="([^"]*)")?>', st)
        assert m, sid
        if m.group(3) is None:
            cur, rest = 702, ''
        else:
            hm = re.search(r'height:(\d+)px', m.group(3))
            assert hm, sid
            cur, rest = int(hm.group(1)), re.sub(r'height:\d+px;?', '', m.group(3))
        new_style = (rest + (';' if rest and not rest.endswith(';') else '') + 'height:%dpx' % (cur + d))
        st = st[:m.start()] + '<div class="app uni has-side%s" style="%s">' % (m.group(1) or '', new_style) + st[m.end():]
    if sid in FADE:
        # with two Claude chips the chip row passes the picker's width: the code draws the fade at the right edge (.model-chips-row[data-more]::after, model-picker.css:200)
        assert st.count('<div class="mpc" role="tablist"') + st.count('<div class="mpc fade" role="tablist"') == 1, sid
        st = st.replace('<div class="mpc" role="tablist"', '<div class="mpc fade" role="tablist"')
    if sid == 'model-picker-narrow':
        assert st.count('<div class="cap">300 px</div>') == 1
        st = st.replace('<div class="cap">300 px</div>', '<div class="cap">320 px</div>')
    if sid in THUMB:
        assert st.count('<span class="sb" style="') == 1, sid
        st = re.sub(r'(<span class="sb" style="[^"]*?)height:96px', lambda mm: mm.group(1) + 'height:%dpx' % THUMB[sid], st)
    if sid in ('composer', 'composer-no-effort'):
        assert st.count('<div class="menu" style="left:470px;bottom:150px;width:290px">') == 1
        st = st.replace('<div class="menu" style="left:470px;bottom:150px;width:290px">', '<div class="menu" style="left:588px;bottom:150px;width:290px">')
    return s[:k] + st


OLD19_NOTE = (' Since app #1245 the Claude engine is drawn as two sections here, Claude (SDK) and Claude (CLI), with one chip each, a state word and the helper line under each name '
              '(claude-path-picker-sdk; ModelPicker.tsx sectionsOf), and the picker is %s px wide while Claude is listed; the same models are listed under both paths and only the chosen path’s model carries the mark.')
OLD19_EXTRA = {
    'provider-picker': ' Claude’s state words are built (they are in its section headings), so its headings carry no Planned pill.',
    'provider-picker-narrow': ' Claude’s state words are built (they are in its section headings), so its headings carry no Planned pill.',
    'enginehost-picker-missing': (' Claude’s SDK section shows the SDK-missing row in place of its models, with the sentence as drawn here and no chip (a path section draws none), and its CLI section keeps its models; '
                                  'the host chip, Not used, is a sample, since the core sends no sdk_missing field today.'),
    'enginehost-picker-narrow': (' Claude’s SDK section shows the SDK-missing row in place of its models and its CLI section keeps its models; the host chip, Not used, is a sample, since the core sends no sdk_missing field today.'),
}
READY_GONE = ' The engine’s state word sits in the section heading, so Claude’s rows carry no Ready line under the model (the code draws none).'
READY_FRAMES = ('engine-picker-open-unmanaged', 'engine-picker-open-states', 'engine-picker-open-narrow', 'acp-status-picker-states', 'acp-status-picker-states-narrow', 'provider-picker',
                'provider-picker-narrow', 'enginehost-picker-states', 'cursor-thread-first-run-engine', 'cursor-thread-first-run-engine-narrow', 'cursor-thread-refused-engine',
                'cursor-thread-refused-engine-narrow')
for sid in OLD19:
    set_section(sid, old_frame(sid))
    s_ = sec(out, sid).group(0)
    a_, b_ = caption_span(s_)
    cap = s_[a_:b_]
    assert cap.startswith('<p>') and cap.endswith('</p>') and cap.count('</p>') == 1, sid
    width = '320' if sid.endswith('-narrow') or sid == 'model-picker-narrow' else '480'
    if sid == 'model-picker-narrow':
        assert cap.count('the picker is 300 px wide.') == 1
        cap = cap.replace('the picker is 300 px wide.', 'the picker is 300 px wide (320 px while the Claude engine is listed, as drawn here).')
        s_ = s_[:a_] + cap + s_[b_:]
        set_section(sid, s_)
        s_ = sec(out, sid).group(0)
        a_, b_ = caption_span(s_)
        cap = s_[a_:b_]
    extra = (OLD19_NOTE % width) + (READY_GONE if sid in READY_FRAMES else '') + OLD19_EXTRA.get(sid, '')
    set_section(sid, s_[:a_] + cap[:-len('</p>')] + extra + '</p>' + s_[b_:])

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
assert re.findall(r'<a href="#([^"]+)"', out) == toc_before
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS
for sid in NEW_BETA:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert s.count('<span class="sbb-label">Beta</span>') == 1 and 'sbb-label">Planned' not in s and '(Planned)' not in s and s.count('<p>Beta. ') == 1, sid
    assert 'is not built' not in s and 'Not built here' not in s and 'part 2' not in s and 'part-2' not in s and 'has_driver' not in s, sid
    assert 'no other way to run here' not in s or sid == 'claude-path-thread-host-unavailable' or sid == 'claude-path-thread-host-unavailable-narrow', sid
CHANGED = NEW_BETA + OLD19 + ENGINEHOST
assert len(set(CHANGED)) == len(CHANGED) == 42


def text_of(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.sub(r'<svg.*?</svg>', '', h, flags=re.S)))


# nothing outside the 42 sections (and the one TOC line) changed
b_toc = [l for l in out.split('\n') if 'href="#claude-path-picker-sdk"' in l]
assert len(b_toc) == 1
check = out.replace(b_toc[0], toc_line_old[0])
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in CHANGED:
    x, y = sec(src, sid).group(0), sec(out, sid).group(0)
    assert x != y, sid
    assert y.count('<div') == y.count('</div>') and y.count('<span') == y.count('</span>'), sid
# the 14 picker pictures change only in how the state words are drawn (same text, same structure) and the list's bottom padding
for sid in PICKER:
    x, y = stage_of(sec(src, sid).group(0)), stage_of(sec(out, sid).group(0))
    assert text_of(x) == text_of(y), sid
    assert 'class="st' in ''.join(m.group(0) for m in HEAD_RE.finditer(x)) and 'class="st' not in ''.join(m.group(0) for m in HEAD_RE.finditer(y)), sid
    assert HEAD_RE.sub('', x) == HEAD_RE.sub('', y).replace(LIST_NEW, LIST_OLD), sid
# the thread pictures: the three host lines keep their words; the failed run loses the invented step note and nothing else in the words
for state in ('host-restarting', 'host-unavailable', 'host-mismatch'):
    for n in ('', '-narrow'):
        sid = 'claude-path-thread-' + state + n
        assert text_of(stage_of(sec(src, sid).group(0))) == text_of(stage_of(sec(out, sid).group(0))), sid
for n in ('', '-narrow'):
    sid = 'claude-path-thread-run-cut' + n
    x, y = text_of(stage_of(sec(src, sid).group(0))), text_of(stage_of(sec(out, sid).group(0)))
    assert x.replace('stopped when the engine host stopped', '') .replace('  ', ' ') .replace(' ', '') == y.replace(' ', ''), sid
# the 19 older pictures: everything but the Claude chip, the Claude section(s) and the sizes is identical
SIZES = [(re.compile(r'(<div class="menu mpick"[^>]*style=")[^"]*"'), r'\1"'), (re.compile(r'(<div class="mpl top") style="height:\d+px"'), r'\1'),
         (re.compile(r'(<div class="app uni has-side(?: collapsed)?") style="[^"]*"'), r'\1'), (re.compile(r'(<span class="sb") style="[^"]*"'), r'\1'),
         (re.compile(r'<div class="menu" style="left:\d+px;bottom:150px;width:290px">'), '<div class="menu">'), (re.compile(r'<div class="cap">\d+ px</div>'), '<div class="cap"></div>'), (re.compile(r'<div class="mpc fade"'), '<div class="mpc"')]


def strip_sizes(st):
    for rx, rep in SIZES:
        st = rx.sub(rep, st)
    return st


def new_claude_span(st):
    a = st.index('<div class="mph" style="%s">Claude (SDK)' % HEAD_STYLE)
    i = a
    for _ in range(2):
        i = div_end(st, i)       # heading
        i = div_end(st, i)       # note
        while st.startswith('<div class="mpr', i):
            i = div_end(st, i)
        if _ == 0:
            assert st.startswith('<div class="mph" style="%s">Claude (CLI)' % HEAD_STYLE, i), (st[i:i + 80])
    return a, i


for sid in OLD19:
    x, y = stage_of(sec(src, sid).group(0)), stage_of(sec(out, sid).group(0))
    oa, ob, _rows = old_claude_section(x)
    na, nb = new_claude_span(y)
    xs = strip_sizes(x[:oa] + x[ob:]).replace(CHIP_OLD, '')
    ys = strip_sizes(y[:na] + y[nb:]).replace(CHIP_NEW, '')
    assert xs == ys, sid
    assert y.count('Claude (SDK)') == 2 and y.count('Claude (CLI)') == 2 and '>Claude Code<' not in y, sid
    assert ('width:480px' in y) != (sid.endswith('-narrow') or sid == 'model-picker-narrow'), sid
    cx, cy = sec(src, sid).group(0), sec(out, sid).group(0)
    x_cap = cx[:cx.index('<div class="stage">')]
    kept = x_cap[:-len('</p>')].replace('the picker is 300 px wide.', 'the picker is 300 px wide (320 px while the Claude engine is listed, as drawn here).') if sid == 'model-picker-narrow' else x_cap[:-len('</p>')]
    assert x_cap.endswith('</p>') and cy.startswith(kept), sid  # the old caption is kept, one sentence added
# every other caption word of the 22 and the 19 mentions no stale claim
for sid in NEW_BETA + OLD19:
    cap = sec(out, sid).group(0)
    cap = cap[:cap.index('<div class="stage">')]
    assert 'engine picker is not built' not in cap and 'Not built here' not in cap and 'This frame draws the two-row picker' not in cap, sid
    assert 'Claude Code can’t send' not in cap or sid.startswith('claude-path-thread-host-unavailable'), sid
# no other section carries the stale sentences
for sid in re.findall(r'<section id="([^"]+)">', out):
    c = sec(out, sid).group(0)
    c = c[:c.find('<div class="stage">')] if '<div class="stage">' in c else c
    assert 'Planned in the picker and the thread' not in c and 'the picker and thread lines are Planned' not in c, sid
for sid in NEW_BETA:
    s_ = sec(out, sid).group(0)
    assert s_.count('<span class="sbb-label">Beta</span>') == 1 and 'sbb-label">Planned' not in s_ and s_.count('<p>Beta. ') == 1, sid
# the TOC line: only the 22 suffixes differ
a = toc_line_old[0]
b = b_toc
check_toc = b[0]
for sid in NEW_BETA:
    t = re.search(r'<a href="#%s">(.*?)</a>' % re.escape(sid), a).group(1)
    check_toc = check_toc.replace('<a href="#%s">%s</a>' % (sid, t[:-len(' (Planned)')]), '<a href="#%s">%s</a>' % (sid, t))
assert check_toc == a, 'TOC line differs beyond the suffixes'

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed (22 Beta, 19 older pickers, 1 enginehost)' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed (22 Beta, 19 older pickers, 1 enginehost)' % len(CHANGED))
