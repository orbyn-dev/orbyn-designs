#!/usr/bin/env python3
"""Engineer page: the Claude path after app #1234 (Claude path, web part 1) (audit/pass-108-claude-path-beta-1234.md). Run after fix_engineer_sdk_cli_built_1214.py.

What #1234 built (app origin/main 848808ae8, merge ed39fede9, read only with `git show origin/main:<path>`; the files are unchanged on 7203a47b5):
  - Providers list (ProviderTable.tsx, ClaudePathRows.tsx): the one Claude engine has two rows, Claude (SDK) and Claude (CLI), each with its own note in place of the usual line under the
    name; both read the engine's own version and status; the SDK row adds the host's own chip (HostChip); both open the one Claude Code page; every other engine keeps one row.
  - Claude Code page (ClaudePath.tsx, ProviderDetail.tsx): under Location a group "Claude path": help line, two radios (Claude (SDK) with the Default pill, Claude (CLI)), one line
    "Next message uses Claude (CLI)." only with the CLI chosen, and an Engine host row ("Used by Claude (SDK)") with the host's chip, Not used while the CLI is chosen. The host card is
    not drawn for Claude. A banner (ClaudePathBanner) above the group on the SDK path only, for Crashed, Restarting, Can't start and Version mismatch: the service's sentence with Use
    Claude (CLI), Try again (Can't start only) and Update Orbyn (Version mismatch, only when an app update is ready).
  - Thread (HostUi.tsx ClaudePathLine, Composer.tsx): one quiet line above the composer, "Claude (CLI) ·" and a text button Switch to Claude (SDK), only with the CLI chosen and the host
    Not started, Starting, Running or Stopped; none for another engine.
  NOT built: the engine picker rows (pickerGap is generic: one row, named by the engine, no Use Claude (CLI)), the composer line for a host that is Restarting or has a version mismatch,
  Use Claude (CLI) in the thread, the failed-run actions, the composer's can't-send line still says "Claude Code can't send ..." (has_driver is never set by the client, Eng 3).
  The engine is still named "Claude Code" in every picker, thread header and card (grep web/src): the 19 older "Claude Code" row frames are not touched.

Changed sections:
  Planned -> Beta (14): claude-path-providers-list, claude-path-settings-sdk, -cli, -host-restarting, -host-unavailable, -host-mismatch, claude-path-thread-cli-switch, each + -narrow.
    Label, title suffix and TOC suffix ' (Planned)' updated; captions rewritten; stage redrawn for the two providers-list frames (the current table, from provider-list(-narrow)) and
    the two settings-cli frames (the line under the choices and the Engine host chip).
  Still Planned, caption only (22): claude-path-picker-* (14), claude-path-thread-host-restarting/-unavailable/-mismatch and claude-path-thread-run-cut (8), + -narrow.
  Caption (and where it is drawn in the stage, text only): enginehost-states, enginehost-card-states, enginehost-list(+narrow), enginehost-detail-running: sentences that said the control
    for the setting or Use Claude (CLI) was not built.
No frame added or removed; ids and the screen count are stable. Only the ' (Planned)' TOC suffix of the 14 relabelled frames changes in the TOC line.
Idempotent: does nothing when claude-path-settings-sdk already reads Beta. `--out PATH` writes to PATH and leaves the artifact alone.
Asserted: every count, every byte outside the changed sections identical (the TOC line excepted), Planned caption-only stages identical, second run a no-op."""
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


def both(base):
    return [base, base + '-narrow']


def stage_of(s):
    k = s.index('<div class="stage">')
    return s[k:]


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
CLAUDE_PATH = [i for i in ALL_IDS if i.startswith('claude-path-')]
assert len(CLAUDE_PATH) == 36
BETA_BASES = ['providers-list', 'settings-sdk', 'settings-cli', 'settings-host-restarting', 'settings-host-unavailable', 'settings-host-mismatch', 'thread-cli-switch']
BETA = [('claude-path-' + b + n) for b in BETA_BASES for n in ('', '-narrow')]
PLANNED = [i for i in CLAUDE_PATH if i not in BETA]
PICKER = [i for i in PLANNED if i.startswith('claude-path-picker-')]
THREAD = [i for i in PLANNED if i.startswith('claude-path-thread-')]
assert len(BETA) == 14 and len(PLANNED) == 22 and len(PICKER) == 14 and len(THREAD) == 8
ENGINEHOST = ['enginehost-states', 'enginehost-card-states', 'enginehost-list', 'enginehost-list-narrow', 'enginehost-detail-running']
CHANGED = BETA + PLANNED + ENGINEHOST
assert len(set(CHANGED)) == len(CHANGED) == 41
STAGE_CHANGED = ['claude-path-providers-list', 'claude-path-providers-list-narrow', 'claude-path-settings-cli', 'claude-path-settings-cli-narrow', 'enginehost-states']

if '<span class="sbb-label">Beta</span>' in sec(out, 'claude-path-settings-sdk').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

n_before = len(ALL_IDS)
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before
toc_before = re.findall(r'<a href="#([^"]+)"', src)
toc_line_old = [l for l in src.split('\n') if 'href="#claude-path-settings-sdk"' in l]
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


def caption_span(s):
    a = s.index('</h2>') + len('</h2>')
    b = s.index('<div class="stage">')
    return a, b


CODE_READ_OLD = re.compile(r'Code read \(app origin/main dd6b3f9e3\): [^<]*')
BUILT_WEB = ('orbyn-engineering #1234 (origin/main 848808ae8, still the same on 7203a47b5)')


def code_read(files):
    return 'Code read (app origin/main 7203a47b5): ' + files + '.'


FILES_SETTINGS = ('web/src/features/settings/providers/{ClaudePath.tsx,ClaudePathRows.tsx,ProviderDetail.tsx,ProviderTable.tsx}, product/engines/claudePath.ts, '
                  'features/enginehost/{hostText.ts,HostUi.tsx}, settingsDesign.css, host/state.rs, host/outcome.rs, docs/sdk-default-plan.md')
FILES_THREAD = ('web/src/features/enginehost/{HostUi.tsx,enginehost.css,gaps.ts}, features/thread/composer/Composer.tsx, product/engines/claudePath.ts, '
                'host/state.rs, host/outcome.rs, docs/sdk-default-plan.md')
FILES_PICKER = ('web/src/features/enginehost/{gaps.ts,HostUi.tsx,hostText.ts}, host/state.rs, host/outcome.rs, docs/sdk-default-plan.md, docs/architecture.md')

# ---------------------------------------------------------------- relabel Planned -> Beta (h2, title suffix, TOC suffix)
toc_new_line = toc_line_old[0]
for sid in BETA:
    m = re.search(r'<section id="%s"><h2>(.*?) \(Planned\)<span class="sbb-label">Planned</span></h2>' % re.escape(sid), sec(out, sid).group(0))
    assert m, sid
    title = m.group(1)
    edit(sid, '<h2>%s (Planned)<span class="sbb-label">Planned</span></h2>' % title, '<h2>%s<span class="sbb-label">Beta</span></h2>' % title)
    old_a = '<a href="#%s">%s (Planned)</a>' % (sid, title)
    assert toc_new_line.count(old_a) == 1, sid
    toc_new_line = toc_new_line.replace(old_a, '<a href="#%s">%s</a>' % (sid, title))
assert out.count(toc_line_old[0]) == 1
out = out.replace(toc_line_old[0], toc_new_line)

# ---------------------------------------------------------------- stages: the two providers-list frames, the current table with the two Claude rows
PILL_READY = ('<span class="st " style="font-weight:400"><svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true" style="color:inherit"><path d="M20 6 9 17l-5-5"/></svg>Ready</span>')
PILL_RUNNING = '<span class="st ok" style="font-weight:400"><i class="sd"></i>Running</span>'
NOTE_SDK = 'Runs through Orbyn’s engine host with the Claude Agent SDK, using your own Claude Code. Default.'
NOTE_CLI = 'Runs your Claude Code directly, without the engine host.'


ROW_RE = re.compile(r'<div class="tr" style="grid-template-columns:[^"]*">(?:(?!</div>).)*?>Claude Code</b>.*?</div>')
STATUS_RE = re.compile(r'(<span style="display:flex;gap:6px;flex-wrap:wrap">).*?(</span><span></span><span><span class="tgl on"></span></span></div>)$')


def claude_rows(row):
    """The two Claude rows, made from the table's own Claude Code row so the grid, the mark and the switch are the table's."""
    def one(name, note, status):
        r = row.replace('>Claude Code</b>', '>%s</b>' % name)
        r, n = re.subn(r'<small class="t3" style="font-size:12px">[^<]*</small>', '<small class="t3" style="font-size:12px">%s</small>' % note, r)
        assert n == 1
        r, n = STATUS_RE.subn(lambda mm: mm.group(1) + status + mm.group(2), r)
        assert n == 1
        return r
    return one('Claude (SDK)', NOTE_SDK, PILL_READY + PILL_RUNNING) + one('Claude (CLI)', NOTE_CLI, PILL_READY)


for sid, base, height in (('claude-path-providers-list', 'provider-list', None), ('claude-path-providers-list-narrow', 'provider-list-narrow', 920)):
    base_stage = stage_of(sec(src, base).group(0))
    rows = ROW_RE.findall(base_stage)
    assert len(rows) == 1, (base, len(rows))
    st = ROW_RE.sub(lambda mm: claude_rows(mm.group(0)), base_stage)
    assert st.count('Claude (SDK)') == 1 and st.count('Claude (CLI)') == 1 and '>Claude Code</b>' not in st
    if height:
        assert st.count('height:840px') == 1
        st = st.replace('height:840px', 'height:%dpx' % height)
    m = sec(out, sid)
    s = m.group(0)
    k = s.index('<div class="stage">')
    set_section(sid, s[:k] + st)

# ---------------------------------------------------------------- stages: the CLI page (the line under the choices, the Engine host chip)
OLD_NEXT = '<div class="status" style="padding:8px 0 0 2px"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Next message uses Claude (CLI).</div>'
NEW_NEXT = '<div class="t3" style="font-size:12px;line-height:1.45;padding:0 0 8px">Next message uses Claude (CLI).</div>'
for sid in both('claude-path-settings-cli'):
    edit(sid, OLD_NEXT, NEW_NEXT)
    edit(sid, '<span class="st "><i class="sd"></i>Not started</span>', '<span class="st "><i class="sd"></i>Not used</span>')

# ---------------------------------------------------------------- captions of the 14 Beta frames
NOT_VERIFIED = ('Not observed in a running app: this is read from the code; no packaged turn on either path has been seen.')
SAVE_NOTE = ('A choice is saved at once, for this computer only (the setting claude_engine_path, never synced), with no dialog and no restart: a run in progress finishes on its own path and '
             'the next message uses the new one. The rows are off while the setting loads or saves, and a save that fails says “Nothing changed.” and the reason under the group.')
NARROW_SETTINGS = ' In a 560 px window the help line and the banner wrap and nothing is cut; the models list (unchanged) is not drawn.'
NARROW_SETTINGS_NOBANNER = ' In a 560 px window the help line wraps and nothing is cut; the models list (unchanged) is not drawn.'
PAGE_SHAPE = ('On the Claude Code page, under Location: the group Claude path with its help line, two choices, Claude (SDK) with the pill Default and Claude (CLI), and an Engine host row '
              '(“Used by Claude (SDK)”) with the host’s own state. The Engine host card is not drawn for Claude on this page: the row stands in for it. The row is drawn when the service '
              'reports a host, or with the CLI chosen.')
BANNER_RULE = ('The banner is the service’s own sentence (host/state.rs), above the group, on the SDK path only; the choice stays on Claude (SDK) until the person changes it and nothing '
               'switches by itself. Use Claude (CLI) saves the setting and the banner goes; a save that fails says “Nothing changed.” under it.')
FAILED_ACTION = ' A failed %s says “That didn’t work.” under the banner.'

CAPTIONS = {}
LIST_COMMON = ('Beta. The one Claude engine has two rows in the Providers list, Claude (SDK) and Claude (CLI); every other engine keeps its one row (orbyn-engineering #1234). '
               'Each row’s line is its own path note, which replaces the usual line under the name, so these two rows carry no account line: “%s” and “%s” '
               'Both rows read the engine’s own version and status, so they say the same thing (Ready here; Update, Signed out, Start failed, Can’t start and Not found read the same on both). '
               'The SDK row adds the engine host’s own chip beside the status (Running here; the others are Not started, Starting, Stopped, Crashed, Restarting, Can’t start, Version mismatch and Not used). '
               'Both rows open the one Claude Code page, where the setting lives, from the name or the row; there is no Open button. Both In use switches are the one engine’s switch, so they turn on and off together. '
               'The list does not mark which path is selected: that is the setting on the Claude Code page. The rest of the table is as in provider-list. ') % (NOTE_SDK, NOTE_CLI)
CAPTIONS['claude-path-providers-list'] = (LIST_COMMON + 'The window is 1160 px with the sidebar closed, so the table is 800 px or more and the Version column shows (orbyn-engineering #1231). Each row is its own grid, so the SDK row, whose second pill widens its Status track, starts its Version a little to the left of the other rows’. ' + NOT_VERIFIED)
CAPTIONS['claude-path-providers-list-narrow'] = (LIST_COMMON + 'In a 560 px window the table is 528 px, so the Version column is hidden, as in provider-list-narrow, and each note wraps under its name in its column; nothing is cut. ' + NOT_VERIFIED)

CAPTIONS['claude-path-settings-sdk'] = ('Beta. The Claude path setting is built (orbyn-engineering #1234). ' + PAGE_SHAPE + ' ' + SAVE_NOTE +
                                        ' The host’s state shows here as the service reports it (Running in this frame); with no banner the host is not stopping the SDK path. '
                                        'The Models, Send feedback and Remove rows are unchanged. ' + NOT_VERIFIED)
CAPTIONS['claude-path-settings-cli'] = ('Beta. The Claude path setting with Claude (CLI) chosen (orbyn-engineering #1234). The page says one muted line under the choices, “Next message uses Claude (CLI).”, '
                                        'and the Engine host row reads Not used whatever the host’s own state is, because the run does not touch the host. ' + SAVE_NOTE +
                                        ' There is no host banner while the CLI is chosen (it is drawn on the SDK path only), and no second Switch to Claude (SDK) here: the radio is the way back, and the quiet switch '
                                        'lives in the thread (claude-path-thread-cli-switch). The Models, Send feedback and Remove rows are unchanged. ' + NOT_VERIFIED)
CAPTIONS['claude-path-settings-host-restarting'] = ('Beta. A banner above the Claude path group (orbyn-engineering #1234), blue because the host restarts by itself: the service’s sentence '
                                                    '“The engine host stopped and is restarting.” with Use Claude (CLI) only. There is no Try again (the host restarts by itself) and no Update Orbyn. '
                                                    'It shows for Restarting and for Crashed, which carries the same sentence, and the Engine host row says which (Restarting here). ' + BANNER_RULE +
                                                    ' After Use Claude (CLI) the page reads as claude-path-settings-cli. ' + NOT_VERIFIED)
CAPTIONS['claude-path-settings-host-unavailable'] = ('Beta. A red banner above the Claude path group (orbyn-engineering #1234): the service’s sentence “The engine host is unavailable after repeated failures: …” '
                                                     '(the reason is a sample), with Use Claude (CLI) and Try again. Try again asks the host to start and is drawn for Can’t start only; the Engine host row says Can’t start. ' + BANNER_RULE + FAILED_ACTION % 'Try again' +
                                                     ' After Use Claude (CLI) the page reads as claude-path-settings-cli. ' + NOT_VERIFIED)
CAPTIONS['claude-path-settings-host-mismatch'] = ('Beta. A red banner above the Claude path group (orbyn-engineering #1234): the service’s mismatch sentence with both protocol numbers, ending “Update Orbyn.”, '
                                                  'with the action Update Orbyn and Use Claude (CLI). Update Orbyn is drawn only when the app has an update downloaded and ready to apply; with none, the banner carries Use Claude (CLI) alone. '
                                                  'The Engine host row says Version mismatch. ' + BANNER_RULE + FAILED_ACTION % 'Update Orbyn' + ' ' + NOT_VERIFIED)
THREAD_CAP = ('Beta. When the person has chosen Claude (CLI) and the engine host is fine, one quiet line above the composer of a Claude thread (orbyn-engineering #1234): “Claude (CLI) ·” and a text button, '
              'Switch to Claude (SDK). It saves the setting for the next message: no notice, no dialog, and the button is off while it saves. Fine means the host reports Not started, Starting, Running or Stopped. '
              'The line is not drawn with the SDK chosen, with a host that is down or Not used, with no host reported, or on any other engine; a named Claude instance gets it too. It is a muted line, not a warning. '
              'Both paths use the same transcript files. ')
CAPTIONS['claude-path-thread-cli-switch'] = THREAD_CAP + NOT_VERIFIED
CAPTIONS['claude-path-thread-cli-switch-narrow'] = THREAD_CAP + 'In an 800 px window the line is the same single line above the composer, in the width of the composer; it wraps only if the width runs out. ' + NOT_VERIFIED

for sid in BETA:
    base = sid[:-7] if sid.endswith('-narrow') else sid
    text = CAPTIONS[sid] if sid in CAPTIONS else CAPTIONS[base]
    narrow = sid.endswith('-narrow')
    if narrow and base.startswith('claude-path-settings-'):
        text += NARROW_SETTINGS_NOBANNER if base in ('claude-path-settings-sdk', 'claude-path-settings-cli') else NARROW_SETTINGS
    if base.startswith('claude-path-thread-'):
        files = FILES_THREAD
    else:
        files = FILES_SETTINGS
    text = text.rstrip() + ' ' + code_read(files)
    m = sec(out, sid)
    s = m.group(0)
    a, b = caption_span(s)
    assert s[a:b].startswith('<p>Planned. Built in the core (app #1214)') and s[a:b].endswith('</p>'), sid
    set_section(sid, s[:a] + '<p>' + text + '</p>' + s[b:])

# ---------------------------------------------------------------- captions of the 22 Planned frames: opener, code-read line
PICKER_OPEN = ('Planned. The Claude path is built in the web in three places (orbyn-engineering #1234): the Providers list rows, the Claude path choice with its host banner on the Claude Code page, and '
               'Switch to Claude (SDK) above the composer. The engine picker is not built: it still lists one engine named “Claude Code”, with no Claude (SDK) or Claude (CLI) rows, no host chip per path and no '
               'Use Claude (CLI) action; its state rows (Starting, Restarting, Can’t start with Try again, Version mismatch with Update Orbyn, Not installed, Sign in again) are built for that one row. '
               'This frame draws the two-row picker, which is part 2 (Eng 1; docs/sdk-default-plan.md step 5). In the core the setting is read at the start of each run and a down host fails an SDK run with its own '
               'sentence and never falls back. Not observed in a running app.')
THREAD_OPEN = ('Planned. The Claude path is built in the web in three places (orbyn-engineering #1234): the Providers list rows, the Claude path choice with its host banner on the Claude Code page (the same sentences and '
               'actions as claude-path-settings-host-restarting, -unavailable and -mismatch), and Switch to Claude (SDK) above the composer with the CLI chosen. Not built here: any line in the thread for a host that is '
               'Restarting or does not match the app, and Use Claude (CLI) in the thread. The only line above the composer for a down host is the red one for Can’t start, which has Restart engine host or Try again '
               'and no Use Claude (CLI). This frame draws the part-2 thread line (Eng 1). In the core the setting is read at the start of each run and a down host fails an SDK run with its own sentence and never '
               'falls back. Not observed in a running app.')
OPEN_RE = re.compile(r'<p>Planned\. Built in the core \(app #1214\):.*?has not been observed\.')
for sid in PLANNED:
    m = sec(out, sid)
    s = m.group(0)
    a, b = caption_span(s)
    cap = s[a:b]
    assert len(OPEN_RE.findall(cap)) == 1, sid
    new_open = '<p>' + (PICKER_OPEN if sid in PICKER else THREAD_OPEN)
    cap2 = OPEN_RE.sub(lambda mm: new_open, cap)
    assert len(CODE_READ_OLD.findall(cap2)) == 1, sid
    cap2 = CODE_READ_OLD.sub(lambda mm: code_read(FILES_PICKER if sid in PICKER else FILES_THREAD), cap2)
    set_section(sid, s[:a] + cap2 + s[b:])
for sid in both('claude-path-thread-host-unavailable'):
    edit(sid,
         'The web’s own line for a host that can’t start reads today “Claude Code can’t send: its engine host is unavailable and Claude Code has no other way to run here.” '
         'with Restart engine host, because the real client never sets has_driver (enginehost/hostStatus.ts, gaps.ts): that wording is wrong once Claude has the CLI path (open question for Eng 1).',
         'The web’s own line for a host that can’t start reads today “Claude Code can’t send: its engine host is unavailable and Claude Code has no other way to run here.” '
         'with Restart engine host, because the real client never sets has_driver (enginehost/hostStatus.ts, gaps.ts): that wording is wrong now that Claude has the CLI path, and waits for Eng 3’s has_driver; '
         'this frame stays Planned until it is fixed.')

# ---------------------------------------------------------------- the enginehost-* frames that said the control or Use Claude (CLI) was not built
edit('enginehost-states',
     'The web has no control for the setting and no Use Claude (CLI) action yet (Planned: the claude-path-* frames). ',
     'The control for the setting is built on the Claude Code page and in the Providers list, with Use Claude (CLI) in the page’s host banner (app #1234; claude-path-settings-sdk, claude-path-providers-list); '
     'the picker and thread lines are Planned (the other claude-path-* frames). ')
edit('enginehost-states',
     'the Use Claude (CLI) action beside it is Planned.',
     'Use Claude (CLI) beside it is built in the Claude Code page banner and Planned in the picker and the thread.')
edit('enginehost-states',
     'nothing falls back to the CLI by itself, '
     'and Use Claude (CLI) is Planned.',
     'nothing falls back to the CLI by itself, '
     'and Use Claude (CLI) is built in the Claude Code page banner and Planned in the picker and the thread.')
edit('enginehost-states',
     'ending “Update Orbyn.” (core, built); Use Claude (CLI) is Planned.',
     'ending “Update Orbyn.” (core, built); Use Claude (CLI) is built in the Claude Code page banner and Planned in the picker and the thread.')
edit('enginehost-states',
     'Choosing Claude (CLI) does not make the row Not used: that run simply does not touch the host.',
     'Choosing Claude (CLI) shows Not used on the Engine host row of the Claude Code page (the host’s own state is unchanged and this group keeps it): that run does not touch the host.')
edit('enginehost-states',
     'Built: the nine chips, and the host on by default for Claude Code with the setting claude_engine_path in the core (#1214). Planned: the control for the setting '
     'and Use Claude (CLI) in the web, and the lines that need fields the service does not send',
     'Built: the nine chips, the host on by default for Claude Code with the setting claude_engine_path in the core (#1214), and its control on the Claude Code page (#1234). Planned: Use Claude (CLI) '
     'in the picker and the thread, and the lines that need fields the service does not send')
edit('enginehost-states', '<div class="app uni has-side" style="height:1024px">', '<div class="app uni has-side" style="height:1130px">')
edit('enginehost-card-states',
     'Choosing Claude (CLI) with the setting claude_engine_path (built in the core, no control in the web yet: Planned) does not make the card Not used.',
     'The Claude Code page does not draw this card (app #1234): the Engine host row under Claude path stands in for it and reads Not used while Claude (CLI) is chosen, with the setting claude_engine_path.')
for sid in both('enginehost-list'):
    edit(sid, 'is read per run in the core and has no control in the web yet: Planned)',
         'is read per run in the core, and its control is built on the Claude Code page and in the Providers list; this group keeps the host’s own state with the CLI chosen)')
edit('enginehost-detail-running',
     'its control is Planned (claude-path-settings-sdk, claude-path-settings-cli), and nothing switches silently.',
     'its control is built on this page (app #1234; claude-path-settings-sdk, claude-path-settings-cli), where the Claude Code page draws an Engine host row under Claude path in place of this card, and nothing switches silently.')

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
assert re.findall(r'<a href="#([^"]+)"', out) == toc_before
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
for sid in BETA:
    s = sec(out, sid).group(0)
    assert s.count('<span class="sbb-label">Beta</span>') == 1 and 'sbb-label">Planned' not in s and '(Planned)' not in s and s.count('<p>Beta. ') == 1, sid
    assert 'Not built in the web' not in s and 'stays Planned' not in s and 'Eng 1’s and stays' not in s and 'app #1214' not in s, sid
for sid in PLANNED:
    s = sec(out, sid).group(0)
    assert s.count('<span class="sbb-label">Planned</span>') == 1 and s.count('<p>Planned. ') == 1 and 'Not built in the web: no control' not in s, sid
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert 'ORBYN_ENGINE_HOST_CLAUDE=1' not in s and 'no control in the web yet' not in s, sid
# the TOC line: only the 14 suffixes differ
a = toc_line_old[0]
b = [l for l in out.split('\n') if 'href="#claude-path-settings-sdk"' in l]
assert len(b) == 1 and a.replace(' (Planned)</a>', '</a>') != a
check_toc = b[0]
for sid in BETA:
    t = re.search(r'<a href="#%s">(.*?)</a>' % re.escape(sid), a).group(1)
    check_toc = check_toc.replace('<a href="#%s">%s</a>' % (sid, t[:-len(' (Planned)')]), '<a href="#%s">%s</a>' % (sid, t))
assert check_toc == a, 'TOC line differs beyond the 14 suffixes'
# nothing else changed
check = out.replace(b[0], a)
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in CHANGED:
    x, y = sec(src, sid).group(0), sec(out, sid).group(0)
    assert x != y, sid
    if sid not in STAGE_CHANGED and sid not in BETA:
        assert stage_of(x) == stage_of(y), sid
for sid in BETA:
    if sid not in STAGE_CHANGED:
        assert stage_of(sec(src, sid).group(0)) == stage_of(sec(out, sid).group(0)), sid
for sid in PLANNED:
    assert stage_of(sec(src, sid).group(0)) == stage_of(sec(out, sid).group(0)), sid
for sid in ['enginehost-card-states', 'enginehost-list', 'enginehost-list-narrow', 'enginehost-detail-running']:
    assert stage_of(sec(src, sid).group(0)) == stage_of(sec(out, sid).group(0)), sid
# the 19 older "Claude Code" row frames stay as they are: the app still names the engine Claude Code in every picker and thread
OLD19 = ['composer', 'composer-no-effort', 'model-picker', 'model-picker-scroll-end', 'model-picker-narrow', 'engine-picker-open-unmanaged', 'engine-picker-open-states',
         'engine-picker-open-narrow', 'acp-status-picker-states', 'acp-status-picker-states-narrow', 'provider-picker', 'provider-picker-narrow', 'enginehost-picker-states',
         'enginehost-picker-missing', 'enginehost-picker-narrow', 'cursor-thread-first-run-engine', 'cursor-thread-first-run-engine-narrow', 'cursor-thread-refused-engine',
         'cursor-thread-refused-engine-narrow']
assert len(OLD19) == 19
for sid in OLD19:
    assert sec(src, sid).group(0) == sec(out, sid).group(0), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed (14 Beta, 22 Planned, 5 enginehost)' % len(CHANGED))
