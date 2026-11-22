#!/usr/bin/env python3
"""Engineer page: lead rulings on the claude-path-* frames (PR #434, audit/pass-85-claude-path.md). Run after fix_engineer_claude_path.py.

1. Not found (claude-path-picker-not-found, + narrow): the app's own words, read only at orbyn-engineering origin/main web/src/features/enginehost/gaps.ts
   (engineGap, kind not_found: title "Not installed", sentence "<program> isn’t installed on this computer.", chip Not found, action check_again), so both Claude rows
   say "claude isn’t installed on this computer." with a Check again button. Code decides over Eng 3's sentence. No settings or providers variant draws a not-found state.
2. Restarting (picker, thread, settings, + narrow = 6 frames): "Try again" removed (gaps.ts: restarting has action null; the host restarts by itself). Sentence and Use Claude (CLI) kept.
3. Settings: the repeated "Switch to Claude (SDK)" under the radios is removed (claude-path-settings-cli, + narrow); the quiet switch stays in the thread (claude-path-thread-cli-switch).
4. Section stays Providers (already so). 5. Open on either Claude row goes to the one Claude Code page (confirmed, kept).
6. Help text: "Your threads keep their history on both." becomes "Both paths use the same transcript files." in the 10 settings stages and in the captions that said the same thing
   (picker-cli, thread-cli-switch, + narrow).

Changed sections: 20 (10 settings, 2 not-found, 4 restarting in picker and thread, 4 caption-only; the 2 restarting settings frames are among the 10).
No frame added or removed, ids and TOC links stable, screen count unchanged.
Idempotent: does nothing when claude-path-settings-sdk already carries the new help text. `--out PATH` writes to PATH and leaves the artifact alone.
Asserted: every count, every byte outside the changed sections identical, caption-only frames keep their stage byte for byte."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def both(bases):
    r = []
    for b in bases:
        r += ['claude-path-' + b, 'claude-path-' + b + '-narrow']
    return r


ALL = both(['picker-sdk', 'picker-cli', 'picker-not-found', 'picker-signed-out', 'picker-host-unavailable', 'picker-host-mismatch', 'picker-host-restarting',
            'thread-cli-switch', 'thread-host-restarting', 'thread-host-unavailable', 'thread-host-mismatch', 'thread-run-cut',
            'settings-sdk', 'settings-cli', 'settings-host-restarting', 'settings-host-unavailable', 'settings-host-mismatch', 'providers-list'])
assert len(ALL) == 36
SETTINGS = both(['settings-sdk', 'settings-cli', 'settings-host-restarting', 'settings-host-unavailable', 'settings-host-mismatch'])
NOTFOUND = both(['picker-not-found'])
RESTART = both(['picker-host-restarting', 'thread-host-restarting', 'settings-host-restarting'])
CAPTION_ONLY = both(['picker-cli', 'thread-cli-switch'])
CHANGED = list(dict.fromkeys(SETTINGS + NOTFOUND + RESTART + CAPTION_ONLY))   # the two restarting settings frames are in both lists
assert len(CHANGED) == 10 + 2 + 4 + 4, len(CHANGED)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


OLD_HELP = 'Your threads keep their history on both.'
NEW_HELP = 'Both paths use the same transcript files.'
if NEW_HELP in sec(out, 'claude-path-settings-sdk').group(0):
    for sid in ALL:
        s = sec(out, sid).group(0)
        assert OLD_HELP not in s and 'keeps its history' not in s and 'keep their history' not in s, sid
    print('already applied: nothing to do')
    sys.exit(0)

n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before


def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:80], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


GHOST = '<span class="ghost sm" role="button">%s</span>'

# 6. the help line in the settings stages, and the captions that said the same thing (caption only)
for sid in SETTINGS:
    edit(sid, OLD_HELP, NEW_HELP)
for sid in both(['picker-cli']):
    edit(sid, 'The thread keeps its history on both paths. ', 'Both paths use the same transcript files. ')
for sid in both(['thread-cli-switch']):
    edit(sid, 'for the next message; the thread keeps its history. No notice', 'for the next message; both paths use the same transcript files. No notice')

# 1. not found: the app's sentence and its Check again button on both Claude rows
END_EMPTY = '<span style="display:flex;flex-direction:column;gap:6px;align-items:flex-end"></span>'
for sid in NOTFOUND:
    edit(sid, 'Claude Code was not found. Install it, then try again.', 'claude isn’t installed on this computer.', 3)   # two rows in the stage, one in the caption
    edit(sid, '“claude isn’t installed on this computer.” (the app writes “claude isn’t installed on this computer.” today; a question for Eng 3).',
         '“claude isn’t installed on this computer.” with a Check again button on each row (the app’s own sentence and button, enginehost/gaps.ts not_found; the code decides over Eng 3’s wording).')
    edit(sid, END_EMPTY, END_EMPTY.replace('></span>', '>' + GHOST % 'Check again' + '</span>'), 2)

# 2. restarting: no Try again (the host restarts by itself)
for sid in RESTART:
    edit(sid, GHOST % 'Try again', '')
for sid in both(['picker-host-restarting']):
    edit(sid, 'with Use Claude (CLI) and Try again. The host restarts by itself (up to five times in five minutes); Try again is drawn because Eng 3 lists it for every host problem (a question in the PR). ',
         'with Use Claude (CLI) only. The host restarts by itself (up to five times in five minutes), so there is no Try again. ')
for sid in both(['thread-host-restarting']):
    edit(sid, ' by itself), and Try again. The line is blue because the host restarts by itself. ', ' by itself). There is no Try again: the host restarts by itself, which is also why the line is blue. ')
for sid in both(['settings-host-restarting']):
    edit(sid, 'with Use Claude (CLI) and Try again; the setting stays', 'with Use Claude (CLI) only (no Try again: the host restarts by itself); the setting stays')

# 3. settings: no second Switch to Claude (SDK) next to the radios; the quiet switch stays in the thread
SW = ('<div style="padding:8px 0 0"><span role="button" tabindex="0" style="display:inline-flex;align-items:center;justify-content:center;height:24px;padding:0;border-radius:7px;'
      'background:transparent;color:var(--t2);font-size:12.5px;white-space:nowrap">Switch to Claude (SDK)</span></div>')
for sid in both(['settings-cli']):
    edit(sid, SW, '')
    edit(sid, 'The quiet text button Switch to Claude (SDK) is the way back (it is the same choice as the radio; drawn because Eng 3 asks for it wherever the host-down actions appear, a question in the PR). ',
         'The radio is the way back: there is no second Switch to Claude (SDK) here (it would be the same choice twice); the quiet switch lives in the thread only (claude-path-thread-cli-switch). ')

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
for sid in ALL:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert 'sbb-label">Planned</span>' in s
    assert OLD_HELP not in s and 'keeps its history' not in s and 'keep their history' not in s, sid
for sid in SETTINGS:
    assert NEW_HELP in sec(out, sid).group(0), sid
for sid in RESTART:
    s = sec(out, sid).group(0)
    assert 'role="button">Try again<' not in s and 'The engine host stopped and is restarting.' in s and 'Use Claude (CLI)' in s, sid
for sid in NOTFOUND:
    s = sec(out, sid).group(0)
    assert s.count('claude isn’t installed on this computer.') == 3 and s.count('>Check again<') == 2 and 'Install it, then try again' not in s, sid
for sid in both(['settings-cli']):
    s = sec(out, sid).group(0)
    assert 'role="button" tabindex="0"' not in s and s.count('Switch to Claude (SDK)') == 1   # the caption names it, the stage does not
for sid in both(['thread-cli-switch']):
    assert sec(out, sid).group(0).count('>Switch to Claude (SDK)<') == 1   # the thread keeps its quiet switch
check = out
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in CAPTION_ONLY:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a != b and a[a.index('<div class="stage">'):] == b[b.index('<div class="stage">'):], sid
for sid in set(CHANGED) - set(CAPTION_ONLY):
    assert sec(src, sid).group(0) != sec(out, sid).group(0), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed' % len(CHANGED))
