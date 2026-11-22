#!/usr/bin/env python3
"""Engineer page: the Claude host and the SDK | CLI setting after app #1214 (audit/pass-102-sdk-cli-built-1214.md). Run after fix_engineer_host_states_sdk_default.py.

What #1214 built (app origin/main dd6b3f9e3, read only): the CORE. Claude runs on the engine host by default (ORBYN_ENGINE_HOST_CLAUDE=0 opts out; ORBYN_ENGINE_HOST must still be
set by the desktop shell) and the setting claude_engine_path (sdk default | cli, this computer only, never synced) is read at the start of every run: cli hands the run to the Rust
driver and never touches the host, sdk under a down host fails with the host's sentence and never falls back. #1214 touches NO web file: the web has no control for the setting, no
Claude (SDK) or Claude (CLI) name (the engine is still "Claude Code"), no Use Claude (CLI) or Switch to Claude (SDK) action, no helper lines (grep web/src: none). The picker is Eng 1's.
So every frame that draws those labels or actions stays Planned, and its caption now says what is built (core) and what is missing (web). Nothing moves to Beta wholesale: no frame in
scope draws only built pieces. Beta frames in scope (host-claude-history-edit-from-here, -narrow) stay Beta, caption only.

Changed sections:
  stage + caption (4): enginehost-states, enginehost-card-states, claude-path-settings-cli, claude-path-settings-cli-narrow (the host row of the CLI page no longer reads Not used)
  caption only, stage identical (41): the other 34 claude-path-* (new opening paragraph and code-read line; the two thread-host-unavailable frames add a note), enginehost-list(+narrow),
    enginehost-detail-running, host-claude-history-edit-from-here(+narrow), host-claude-history-outcomes(+narrow)
  (45 sections in all; claude-path-settings-cli(+narrow) also get the new opening and code-read line)
No frame added or removed, ids, TOC links and screen count unchanged. The 19 older "Claude Code" row frames are NOT touched: the app still names the engine Claude Code (asserted).
Idempotent: does nothing when claude-path-picker-sdk already carries the new opening. `--out PATH` writes to PATH and leaves the artifact alone.
Asserted: every count, every byte outside the changed sections identical, caption-only stages identical, second run a no-op."""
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


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
CLAUDE_PATH = [i for i in ALL_IDS if i.startswith('claude-path-')]
assert len(CLAUDE_PATH) == 36
STAGE_AND_CAPTION = ['enginehost-states', 'enginehost-card-states'] + both('claude-path-settings-cli')
CAPTION_ONLY = ([i for i in CLAUDE_PATH if i not in STAGE_AND_CAPTION] + both('enginehost-list') + ['enginehost-detail-running']
                + both('host-claude-history-edit-from-here') + both('host-claude-history-outcomes'))
assert len(STAGE_AND_CAPTION) == 4 and len(CAPTION_ONLY) == 34 + 7
CHANGED = STAGE_AND_CAPTION + CAPTION_ONLY
assert len(set(CHANGED)) == len(CHANGED) == 45

NEW_OPEN_MARK = 'Built in the core (app #1214): Claude runs on the engine host by default'
if NEW_OPEN_MARK in sec(out, 'claude-path-picker-sdk').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

n_before = len(ALL_IDS)
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before
toc_before = re.findall(r'href="#([^"]+)"', src)


def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


# ---------------------------------------------------------------- the 36 claude-path-* frames: one opening paragraph, one code-read line
OLD_OPEN = ('Planned. The app has no claude_engine_path setting and no Claude (SDK) or Claude (CLI) label today (the engine is “Claude Code” and the host is opt-in through '
            'ORBYN_ENGINE_HOST_CLAUDE=1), and docs/sdk-default-plan.md step 5 is Planned; the host state rows and the line above the composer are built, the strings and actions here are not.')
NEW_OPEN = ('Planned. ' + NEW_OPEN_MARK + ' (ORBYN_ENGINE_HOST_CLAUDE=0 opts out; the desktop shell must still set ORBYN_ENGINE_HOST), and the setting claude_engine_path '
            '(sdk by default, or cli; this computer only, never synced) is read at the start of each run, so a change applies to the next run with no restart. '
            'Not built in the web: no control for the setting, no Claude (SDK) or Claude (CLI) name (the engine is still “Claude Code”), no Use Claude (CLI) or Switch to Claude (SDK) action and no helper lines; '
            'that screen is Eng 1’s and stays Planned (docs/sdk-default-plan.md, step 5). Built and reused here: the picker’s host state rows, the Providers host card, the line above the composer '
            '(for Can’t start only) and the core’s sentences (host/state.rs, host/outcome.rs). A real turn on the SDK path in a packaged app has not been observed.')
OLD_READ = 'Code read (app origin/main 4166056bb): '
NEW_READ = 'Code read (app origin/main dd6b3f9e3): host/{driver.rs,mod.rs} and settings/preferences.rs (#1214), '
for sid in CLAUDE_PATH:
    edit(sid, OLD_OPEN, NEW_OPEN)
    edit(sid, OLD_READ, NEW_READ)

# CLI selected: the host is simply not used by the run, its own state stays; Not used is the app's word for the opt-out or a build with no host
for sid in both('claude-path-settings-cli'):
    edit(sid, '<span class="st "><i class="sd"></i>Not used</span>', '<span class="st "><i class="sd"></i>Not started</span>')
    edit(sid, 'and the Engine host row reads Not used.',
         'and the Engine host row keeps the host’s own state, Not started here (a CLI run does not touch the host, so one that is running stops when idle and one never started stays Not started; '
         'the app says Not used only for the opt-out flag or a build with no host).')
for sid in both('claude-path-thread-host-unavailable'):
    edit(sid, 'Send is not redirected.',
         'Send is not redirected. The web’s own line for a host that can’t start reads today “Claude Code can’t send: its engine host is unavailable and Claude Code has no other way to run here.” '
         'with Restart engine host, because the real client never sets has_driver (enginehost/hostStatus.ts, gaps.ts): that wording is wrong once Claude has the CLI path (open question for Eng 1).')

# ---------------------------------------------------------------- enginehost-states
edit('enginehost-states',
     'Claude Code’s host becomes the default path once Eng 3’s step 5 merges '
     '(docs/sdk-default-plan.md; Planned until then): the setting is claude_engine_path, sdk (the default) or cli, and nothing switches silently. Today the app runs the host for '
     'Claude Code only with ORBYN_ENGINE_HOST_CLAUDE=1 and there is no setting. The states a Claude (SDK) thread shows are drawn in the claude-path-* frames. Source:',
     'Claude Code’s host is on by default (app #1214; ORBYN_ENGINE_HOST_CLAUDE=0 opts out) and the core reads the setting claude_engine_path, sdk (the default) or cli, at the start of each run; '
     'nothing switches silently. The web has no control for the setting and no Use Claude (CLI) action yet (Planned: the claude-path-* frames). This frame stays Planned: the lines that need a field the '
     'service does not send (since, the try and the next try) are not drawn by the app today. Source:')
edit('enginehost-states',
     'It said hello and is ready. The row shows its version and since when it has been running.',
     'It said hello and is ready. The row shows its version and protocol; since when it has been running is Planned (the service sends no start time).')
edit('enginehost-states',
     'The row says which try this is and when the next one is. With Claude (SDK) selected the thread says “The engine host stopped and is restarting.” and offers Use Claude (CLI) only: '
     'there is no Try again, the host restarts by itself.',
     'The row says how often it has restarted since Orbyn started; the try and the next try are Planned (the service sends only the count). A Claude thread on the SDK path is told “The engine host '
     'stopped and is restarting.” (core, built); the Use Claude (CLI) action beside it is Planned. There is no Try again: the host restarts by itself.')
edit('enginehost-states',
     'Try again starts it by hand. With Claude (SDK) selected the thread says why and offers Use Claude (CLI) and Try again; nothing falls back by itself.',
     'Try again starts it by hand. A Claude thread on the SDK path fails with “The engine host is unavailable after repeated failures” and the reason (core, built); nothing falls back to the CLI by itself, '
     'and Use Claude (CLI) is Planned.')
edit('enginehost-states',
     'Nothing is retried. With Claude (SDK) selected the thread offers Update Orbyn and Use Claude (CLI).',
     'Nothing is retried. A Claude thread on the SDK path fails with the sentence and both protocol numbers, ending “Update Orbyn.” (core, built); Use Claude (CLI) is Planned.')
edit('enginehost-states',
     'The row says why: Claude (CLI) is selected (the setting is claude_engine_path, Planned), or this build has no engine host for this platform (an Intel Mac, or a Windows or Linux build with no host). '
     'Today, with no setting, a Claude Code row reads Not used while ORBYN_ENGINE_HOST_CLAUDE is not 1.',
     'The row says why: “The SDK path is off.” (a Claude Code row reads this only with ORBYN_ENGINE_HOST_CLAUDE=0, the opt-out), or this build has no engine host for this platform '
     '(an Intel Mac, or a Windows or Linux build with no host). Choosing Claude (CLI) does not make the row Not used: that run simply does not touch the host.')
edit('enginehost-states',
     '<span class="st planned">Planned</span> The Claude path setting and the SDK as the default are not built. Today the host runs only behind ORBYN_ENGINE_HOST_CLAUDE=1 '
     '(and ORBYN_ENGINE_HOST_CURSOR=1 for Cursor), and the page shows a row only when the service reports a host.',
     '<span class="st planned">Planned</span> Built: the nine chips, and the host on by default for Claude Code with the setting claude_engine_path in the core (#1214). Planned: the control for the setting '
     'and Use Claude (CLI) in the web, and the lines that need fields the service does not send (since, the try and the next try). Cursor stays behind ORBYN_ENGINE_HOST_CURSOR=1, and the page shows a row '
     'only when the service reports a host.')
edit('enginehost-states', '<div class="app uni has-side" style="height:924px">', '<div class="app uni has-side" style="height:1024px">')

# ---------------------------------------------------------------- enginehost-card-states
edit('enginehost-card-states',
     'Not used says why: Claude (CLI) is selected, or this build has no engine host for this platform (Intel Macs, Windows and Linux builds); the engine keeps working through its own program or its Rust driver. '
     'Claude (CLI) selected is Planned: the setting claude_engine_path does not exist today. The SDK path is the default once Eng 3’s step 5 merges (docs/sdk-default-plan.md); today the host is opt-in through '
     'ORBYN_ENGINE_HOST_CLAUDE=1 and a Claude Code card reads Not used without it.',
     'Not used says why: “The SDK path is off.” (a Claude Code card reads this only with ORBYN_ENGINE_HOST_CLAUDE=0, the opt-out; the host is on by default since app #1214), or this build has no engine host '
     'for this platform (Intel Macs, Windows and Linux builds); the engine keeps working through its own program or its Rust driver. Choosing Claude (CLI) with the setting claude_engine_path (built in the core, '
     'no control in the web yet: Planned) does not make the card Not used. The frame stays Planned: the Engine SDK row, “Since 09:12 today” and the try and the next try need fields the service does not send.')
edit('enginehost-card-states', 'Not used. Claude (CLI) runs your Claude Code directly.', 'Not used. Claude Code keeps running through its own program.')
edit('enginehost-card-states', '<small>Claude (CLI) is selected.</small>', '<small>The SDK path is off.</small>')

# ---------------------------------------------------------------- caption only
for sid in both('enginehost-list'):
    edit(sid, 'Code read (app origin/main 3e0ffb950): ', 'Code read (app origin/main dd6b3f9e3): ')
    edit(sid,
         '(Not used while ORBYN_ENGINE_HOST_CLAUDE is not 1: that opt-in flag is what the app has today; once Eng 3’s step 5 merges the SDK path is the default, the flag an opt-out and the setting '
         'claude_engine_path, sdk or cli, all Planned)',
         '(on by default since app #1214, so Not started until the first thread uses it; Not used only with ORBYN_ENGINE_HOST_CLAUDE=0, the opt-out; the setting claude_engine_path, sdk or cli, is read '
         'per run in the core and has no control in the web yet: Planned)')
    edit(sid, 'draws nothing until the service reports a host.</p>',
         'draws nothing until the service reports a host. The start time, “One host for every Cursor thread”, the try and the next try are Planned: the service sends none of them.</p>')
edit('enginehost-detail-running',
     'On Claude Code the host is used only on the SDK path. The decision of 2026-11-22 makes the SDK the default and the CLI the person’s choice (claude-path-settings-sdk, claude-path-settings-cli, Planned; '
     'docs/sdk-default-plan.md, step 5); until that step merges the app keeps the host opt-in (ORBYN_ENGINE_HOST_CLAUDE=1) and this group reads Not used with the flag off. At step 5 the flag becomes '
     'an opt-out (Planned): the setting is claude_engine_path, sdk by default or cli, and nothing switches silently.',
     'On Claude Code the host is used only on the SDK path, which is the default since app #1214 (ORBYN_ENGINE_HOST_CLAUDE=0 opts out, and the group then reads Not used). The setting claude_engine_path '
     '(sdk or cli) is built in the core and read per run; its control is Planned (claude-path-settings-sdk, claude-path-settings-cli), and nothing switches silently.')
for sid in both('host-claude-history-edit-from-here'):
    edit(sid, 'On the engine host (Claude Code with ORBYN_ENGINE_HOST_CLAUDE=1 and ORBYN_ENGINE_HOST set; no setting today, and the SDK becomes the default at Eng 3’s step 5, Planned) it is',
         'On the engine host (Claude Code on the SDK path, the default since app #1214 when ORBYN_ENGINE_HOST is set; ORBYN_ENGINE_HOST_CLAUDE=0 opts out; on the CLI path, claude_engine_path cli, '
         'the run is the Rust driver’s and the rewind is the same handoff) it is')
for sid in both('host-claude-history-outcomes'):
    edit(sid, 'Everything here is behind ORBYN_ENGINE_HOST and ORBYN_ENGINE_HOST_CLAUDE=1, which no setting turns on today (Planned: step 5 makes the SDK path the default and the flag an opt-out).',
         'Everything here is on the engine host, which Claude Code uses by default since app #1214 (ORBYN_ENGINE_HOST must be set; ORBYN_ENGINE_HOST_CLAUDE=0 opts out; claude_engine_path cli skips the host).')

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
assert re.findall(r'href="#([^"]+)"', out) == toc_before
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
for sid in CLAUDE_PATH:
    s = sec(out, sid).group(0)
    assert 'ORBYN_ENGINE_HOST_CLAUDE=1' not in s and 'step 5 is Planned' not in s and s.count('<span class="sbb-label">Planned</span>') == 1, sid   # still Planned
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert 'ORBYN_ENGINE_HOST_CLAUDE=1' not in s and 'host is opt-in' not in s and 'opt-in flag' not in s and 'Claude (CLI) is selected' not in s, sid
assert 'Not used</span>' not in sec(out, 'claude-path-settings-cli').group(0)
assert 'Not used. Claude Code keeps running through its own program.' in sec(out, 'enginehost-card-states').group(0)
for sid in both('host-claude-history-edit-from-here'):
    assert '<span class="sbb-label">Beta</span>' in sec(out, sid).group(0), sid   # stays Beta
# nothing else changed
check = out
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in CAPTION_ONLY:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a != b and a[a.index('<div class="stage">'):] == b[b.index('<div class="stage">'):], sid
for sid in STAGE_AND_CAPTION:
    assert sec(src, sid).group(0) != sec(out, sid).group(0), sid
# the 19 older "Claude Code" row frames stay as they are: the app still names the engine Claude Code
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
    print('applied: %d sections changed' % len(CHANGED))
