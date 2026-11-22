#!/usr/bin/env python3
"""Engineer page: the engine host states say what is true about the Claude SDK path (audit/pass-89-host-states-sdk-default.md). Run after fix_engineer_claude_path_fixes.py.

Task 1. The decision of 2026-11-22 (docs/sdk-default-plan.md, step 5, Planned) makes the SDK path the default for Claude Code; the setting is claude_engine_path
(sdk default | cli); the host flag ORBYN_ENGINE_HOST_CLAUDE becomes an opt-out; a down host shows its reason and offers Use Claude (CLI); nothing switches silently.
Today (app origin/main, crates/orbyn-core/.../host/mod.rs, crates/orbynd/src/main.rs, engine-host/src/main.mjs) the host runs for Claude Code only with
ORBYN_ENGINE_HOST_CLAUDE=1 and there is no claude_engine_path. The 36 claude-path-* frames (PR #434, #437) already draw Eng 3's strings (asserted below, not edited).
  - enginehost-states (stage + caption): Not used no longer says "the Claude SDK path is off"; Restarting, Can't start and Version mismatch name what a Claude (SDK) thread
    shows (claude-path-*); the Planned footer says what exists today and what is Planned.
  - enginehost-card-states (stage + caption): the Not used card says Claude (CLI) is selected instead of "the Claude SDK path is off".
  - Caption only (stage byte for byte): enginehost-detail-running, enginehost-list(+narrow), host-claude-history-edit-from-here(+narrow), host-claude-history-outcomes(+narrow).
Task 2. Caption only: in the 12 attention-* frames whose sidebar thread row shows the word Terminal beside the amber dot, the caption says the word tells a terminal
wait apart from a run (lead ruling; the code decides).

Changed sections: 2 stage+caption, 7 + 12 caption-only = 21. No frame added or removed, ids and TOC links stable, screen count unchanged. The 19 old "Claude Code" row frames and
the ACP / engine start_issue frames (engine-acp-*, engine-new-*, acp-status-*) are not touched (asserted).
Idempotent: does nothing when enginehost-states already carries the new Not used text. `--out PATH` writes to PATH and leaves the artifact alone.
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


STAGE_AND_CAPTION = ['enginehost-states', 'enginehost-card-states']
CAPTION_ONLY = (['enginehost-detail-running'] + both('enginehost-list') + both('host-claude-history-edit-from-here') + both('host-claude-history-outcomes'))
ATTENTION = ['attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-hostile', 'attention-cleared-more', 'attention-badge',
             'attention-many', 'attention-toast', 'attention-toast-password', 'attention-notification', 'attention-notification-password']
assert len(STAGE_AND_CAPTION) == 2 and len(CAPTION_ONLY) == 7 and len(ATTENTION) == 12
CHANGED = STAGE_AND_CAPTION + CAPTION_ONLY + ATTENTION
assert len(set(CHANGED)) == 21

NEW_NOT_USED = 'Claude (CLI) is selected (the setting is claude_engine_path, Planned)'
if NEW_NOT_USED in sec(out, 'enginehost-states').group(0):
    for sid in STAGE_AND_CAPTION:
        assert 'SDK path is off' not in sec(out, sid).group(0), sid
    print('already applied: nothing to do')
    sys.exit(0)

n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before
toc_before = re.findall(r'href="#([^"]+)"', src)


def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


# Eng 3's strings are already drawn by the claude-path-* frames (reused, not edited): assert they are there.
for sid, needles in {
    'claude-path-thread-host-restarting': ['The engine host stopped and is restarting.', 'Use Claude (CLI)'],
    'claude-path-thread-host-unavailable': ['The engine host is unavailable after repeated failures: ', 'Use Claude (CLI)', 'Try again'],
    'claude-path-thread-host-mismatch': ['The engine host does not match this app version (app protocol 1, host protocol 2). Update Orbyn.', 'Use Claude (CLI)'],
    'claude-path-thread-run-cut': ['The engine host stopped. Your work in the project is kept; send your message again.', 'Use Claude (CLI)', 'Try again'],
    'claude-path-settings-host-unavailable': ['Can’t start'],
    'claude-path-settings-host-restarting': ['Restarting'],
    'claude-path-settings-sdk': ['Running'],
}.items():
    for n in needles:
        assert n in sec(src, sid).group(0), (sid, n)
assert 'role="button">Try again<' not in sec(src, 'claude-path-thread-host-restarting').group(0)   # no Try again on Restarting

TODAY = 'ORBYN_ENGINE_HOST_CLAUDE=1'

# ---------------------------------------------------------------- enginehost-states
edit('enginehost-states',
     '(a second Claude Code that a person adds is a second host; none exists by default). Source:',
     '(a second Claude Code that a person adds is a second host; none exists by default). Claude Code’s host becomes the default path once Eng 3’s step 5 merges '
     '(docs/sdk-default-plan.md; Planned until then): the setting is claude_engine_path, sdk (the default) or cli, and nothing switches silently. Today the app runs the host for '
     'Claude Code only with ' + TODAY + ' and there is no setting. The states a Claude (SDK) thread shows are drawn in the claude-path-* frames. Source:')
edit('enginehost-states',
     'The row says which try this is and when the next one is.</span>',
     'The row says which try this is and when the next one is. With Claude (SDK) selected the thread says “The engine host stopped and is restarting.” and offers Use Claude (CLI) only: there is no Try again, the host restarts by itself.</span>')
edit('enginehost-states',
     'Orbyn stopped trying and keeps the last error. Try again starts it by hand.</span>',
     'Orbyn stopped trying and keeps the last error. Try again starts it by hand. With Claude (SDK) selected the thread says why and offers Use Claude (CLI) and Try again; nothing falls back by itself.</span>')
edit('enginehost-states',
     'Nothing is retried.</span>',
     'Nothing is retried. With Claude (SDK) selected the thread offers Update Orbyn and Use Claude (CLI).</span>')
edit('enginehost-states',
     'The row says why: the Claude SDK path is off, or this build has no engine host for this platform (an Intel Mac, or a Windows or Linux build with no host).</span>',
     'The row says why: ' + NEW_NOT_USED + ', or this build has no engine host for this platform (an Intel Mac, or a Windows or Linux build with no host). '
     'Today, with no setting, a Claude Code row reads Not used while ' + TODAY.replace('=1', ' is not 1') + '.</span>')
edit('enginehost-states',
     '<span class="st planned">Planned</span> The engine host is not built yet: only its skeleton and a fake family exist, so nothing on this page is in the app today.',
     '<span class="st planned">Planned</span> The Claude path setting and the SDK as the default are not built. Today the host runs only behind ' + TODAY +
     ' (and ORBYN_ENGINE_HOST_CURSOR=1 for Cursor), and the page shows a row only when the service reports a host.')

# the longer rows need a taller frame (the stage had 784 px for the shorter text)
edit('enginehost-states', '<div class="app uni has-side" style="height:784px">', '<div class="app uni has-side" style="height:924px">')

# ---------------------------------------------------------------- enginehost-card-states
edit('enginehost-card-states',
     'Not used says why: the Claude SDK path is off, or this build has no engine host for this platform (Intel Macs, Windows and Linux builds); the engine keeps working through its Rust driver.',
     'Not used says why: Claude (CLI) is selected, or this build has no engine host for this platform (Intel Macs, Windows and Linux builds); the engine keeps working through its own program or its Rust driver. '
     'Claude (CLI) selected is Planned: the setting claude_engine_path does not exist today. The SDK path is the default once Eng 3’s step 5 merges (docs/sdk-default-plan.md); today the host is opt-in through ' +
     TODAY + ' and a Claude Code card reads Not used without it.')
edit('enginehost-card-states', 'Not used. Claude Code keeps running through its own program.', 'Not used. Claude (CLI) runs your Claude Code directly.')
edit('enginehost-card-states', '<small>The Claude SDK path is off.</small>', '<small>Claude (CLI) is selected.</small>')

# ---------------------------------------------------------------- caption only
edit('enginehost-detail-running',
     'this group reads Not used with the flag off.',
     'this group reads Not used with the flag off. At step 5 the flag becomes an opt-out (Planned): the setting is claude_engine_path, sdk by default or cli, and nothing switches silently.')
for sid in both('enginehost-list'):
    edit(sid, '(Not used while its flag is off)',
         '(Not used while ' + TODAY.replace('=1', ' is not 1') + ': that opt-in flag is what the app has today; once Eng 3’s step 5 merges the SDK path is the default, the flag an opt-out and the setting claude_engine_path, sdk or cli, all Planned)')
for sid in both('host-claude-history-edit-from-here'):
    edit(sid, 'ORBYN_ENGINE_HOST set; no setting) it is', 'ORBYN_ENGINE_HOST set; no setting today, and the SDK becomes the default at Eng 3’s step 5, Planned) it is')
for sid in both('host-claude-history-outcomes'):
    edit(sid, 'which no setting turns on.', 'which no setting turns on today (Planned: step 5 makes the SDK path the default and the flag an opt-out).')

# ---------------------------------------------------------------- task 2: the word Terminal on the sidebar thread row (caption only)
WORD = (' The word Terminal beside the amber dot on the sidebar thread row tells a terminal wait apart from a run (lead ruling; the code decides).')
ROW = '<span class="n amber"><span class="dot amber" style="margin-right:6px;vertical-align:1px"></span>Terminal</span>'
for sid in ATTENTION:
    s = sec(out, sid).group(0)
    assert s.count(ROW) == 1, (sid, s.count(ROW))
    i = s.index('</p>')
    assert '<div class="stage">' not in s[:i]
    edit(sid, s[:i + 4], s[:i] + WORD + '</p>')

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
assert re.findall(r'href="#([^"]+)"', out) == toc_before
for sid in STAGE_AND_CAPTION + CAPTION_ONLY + ATTENTION:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
for sid in STAGE_AND_CAPTION:
    s = sec(out, sid).group(0)
    assert 'SDK path is off' not in s and 'Claude SDK path' not in s and 'claude_engine_path' in s and 'Planned' in s, sid
assert 'Not used. Claude (CLI) runs your Claude Code directly.' in sec(out, 'enginehost-card-states').group(0)
assert sec(out, 'enginehost-card-states').group(0).count('Claude (CLI) is selected.') == 1
for sid in ATTENTION:
    assert sec(out, sid).group(0).count(WORD) == 1, sid
# nothing else changed
check = out
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in CAPTION_ONLY + ATTENTION:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a != b and a[a.index('<div class="stage">'):] == b[b.index('<div class="stage">'):], sid
for sid in STAGE_AND_CAPTION:
    assert sec(src, sid).group(0) != sec(out, sid).group(0), sid
# frames that must stay as they are
for sid in re.findall(r'<section id="((?:engine-acp-|engine-new-|acp-status-|claude-path-)[^"]*)">', src):
    assert sec(src, sid).group(0) == sec(out, sid).group(0), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed' % len(CHANGED))
