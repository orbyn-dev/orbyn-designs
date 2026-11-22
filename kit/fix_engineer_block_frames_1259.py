#!/usr/bin/env python3
"""Engineer page: the block-* frames after app #1259 (command blocks read the service in production) and #1260 (empty copy) (audit/pass-117-block-frames-1259.md).
Run after fix_engineer_block_frames_1248.py.

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main cc70228fc (#1259, #1260 merged): docs/command-blocks.md, docs/parity.md G17,
web/src/features/panels/terminal/blocks/{CommandBlocks,CommandBlocksPreview,BlockCard,blocksClient,blockText}.ts(x), web/src/styles/commandBlocks.css, web/src/ui/Menu.tsx,
TerminalDrawerBody.tsx (+ its blocks test), crates/orbyn-core/src/host/blocks/store.rs, crates/orbyn-core/src/redaction/redactor.rs, web/src/features/settings/secrets/SecretsSection.tsx.
What the code does (it decides):
- Production: `blocksApi()` answers `realBlocksApi` (quietWhenEmpty). An empty list, a 404 or a failed first read draws NOTHING (no empty card, no error card); only the dev-only preview
  mock and tests that install a client draw the loading, empty and error cards. Empty copy (#1260): "Commands you run here appear as blocks" / "Each block shows the command, its exit code
  and how long it took, and can be copied or run again. A shell that does not mark its commands shows none." (no icon).
- The list is read again every 5 s while nothing runs (production client only) and every 2 s while a block runs, not while the page is hidden (CommandBlocks.tsx POLL_MS, IDLE_POLL_MS).
- The header actions (Copy output, Run again, Collapse or Expand, More) are opacity 0 until hover, focus or selected, on an open block and a collapsed one alike (commandBlocks.css .cb-acts).
- The block menu passes no icon and no shortcut (BlockCard.tsx items): Copy command, Copy output, Copy both, Run again, Collapse or Expand, Collapse all.
- "Show earlier commands" (a quiet button above the first block) when the list has an earlier page.
- A running full-screen block: the service sets `fullscreen` at the alternate-screen switch (store.rs fullscreen()), so the web draws a running block with the note and Stop, no Copy output.
- Marks are advisory; the last line of a running block lags until its newline (docs/command-blocks.md).
- Terminal redaction: the service masks command, cwd and output with one dot per hidden character (redactor.rs) and honours the terminal setting; the Secrets settings page in the app still
  says "Not applied yet" for terminal blocks (SecretsSection.tsx).
Changed: 10 `block-*` frames relabelled or recaptioned (8 Beta, block-empty Planned and preview only, block-fullscreen Planned), the 5 other Planned `block-*` frames recaptioned (build order),
redact-block, and pictures of block-empty, block-collapsed, block-menu, redact-block, redact-revealed, redact-chip. TOC unchanged: none of these TOC entries carries a ' (Planned)' suffix.
Idempotent: does nothing when block-default already reads Beta. `--out PATH` writes to PATH and leaves the artifact alone."""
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


def set_section(sid, new):
    global out
    m = sec(out, sid)
    out = out[:m.start()] + new + out[m.end():]


def split(sid, text=None):
    s = sec(out if text is None else text, sid).group(0)
    k = s.index('<div class="stage">')
    return s[:k], s[k:]


def stage_sub(sid, old, new, count=1):
    cap, st = split(sid)
    assert st.count(old) == count, (sid, old[:90], st.count(old))
    set_section(sid, cap + st.replace(old, new))


def cap_sub(sid, old, new, count=1):
    cap, st = split(sid)
    assert cap.count(old) == count, (sid, old[:90], cap.count(old))
    set_section(sid, cap.replace(old, new) + st)


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
n_before = len(ALL_IDS)
TOC_BEFORE = re.findall(r'<a href="#([^"]+)"', src)
TOC_LINE_BEFORE = [l for l in src.split('\n') if 'href="#block-default"' in l]
assert len(TOC_LINE_BEFORE) == 1

BH = '<span class="sbb-label" style="color:var(--t2);border-color:var(--line2)">built, hidden</span>'
PO = '<span class="sbb-label" style="color:var(--t2);border-color:var(--line2)">preview only</span>'
PL = '<span class="sbb-label">Planned</span>'
BETA = '<span class="sbb-label">Beta</span>'
if BETA in sec(src, 'block-default').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

BETA_IDS = ['block-default', 'block-running', 'block-failed', 'block-actions', 'block-menu', 'block-collapsed', 'block-long', 'block-narrow', 'block-fullscreen-ended']
PLANNED_IDS = ['block-empty', 'block-filter', 'block-find', 'block-send-chip', 'block-ask-crew', 'block-start-crew', 'block-fullscreen']
BLOCK_IDS = BETA_IDS + PLANNED_IDS
CHANGED = BLOCK_IDS + ['redact-block', 'redact-revealed', 'redact-chip']
assert len(BLOCK_IDS) == 16 and len(CHANGED) == 19
# pictures that change; every other stage is byte-identical
ROW_IDS = ['block-default', 'block-running', 'block-failed', 'block-actions', 'block-menu', 'block-collapsed', 'block-long', 'block-narrow', 'block-fullscreen-ended',
           'redact-block', 'redact-revealed', 'redact-chip']
STAGE_CHANGED = ['block-empty', 'block-collapsed', 'block-menu', 'redact-block', 'redact-revealed', 'redact-chip', 'block-default', 'block-running', 'block-failed', 'block-actions',
                 'block-long', 'block-narrow']

SRC_OLD = 'Source: docs/command-blocks.md and web/src/features/panels/terminal/blocks/ on app origin/main 16bda6e3f (#1248).'
SRC_NEW = 'Source: docs/command-blocks.md and web/src/features/panels/terminal/blocks/ on app origin/main cc70228fc (#1259, #1260).'
HIDDEN_OLD = 'Built, hidden: the web has no production client yet, so the terminal draws none of this today. '
BETA_TXT = 'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. '
ORDER_OLD = 'Build order (Engineering): the production client first, then '
ORDER_NEW = 'Build order (Engineering): the production client is built (app #1259); next '

# ---------------------------------------------------------------- labels
for sid in BETA_IDS:
    cap, st = split(sid)
    old = PL + BH + '</h2>'
    assert cap.count(old) == 1, sid
    set_section(sid, cap.replace(old, BETA + '</h2>') + st)
cap, st = split('block-empty')
assert cap.count(PL + BH + '</h2>') == 1
set_section('block-empty', cap.replace(PL + BH + '</h2>', PL + PO + '</h2>') + st)
for sid in PLANNED_IDS[1:]:
    assert split(sid)[0].count(PL + '</h2>') == 1, sid

# ---------------------------------------------------------------- captions: Beta frames
for sid in BETA_IDS:
    cap_sub(sid, HIDDEN_OLD, BETA_TXT)

REFRESH = ('The list is read again every 5 s while nothing runs and every 2 s while a block runs, so a block shows up within about 5 s of its command’s first mark (nothing is read while '
           'the page is hidden). A terminal with no blocks, a 404 or a first read that fails draws nothing at all: no empty card and no error card, only the terminal (block-empty is the '
           'preview’s card, not the terminal’s). A history longer than one page adds a quiet “Show earlier commands” button above the first block. ')
NOT_SEEN = ' Not seen against a real service or in the packaged app (G17).'
cap_sub('block-default', ' In the app the blocks sit above the terminal itself, which keeps the prompt; the picture shows the list only.',
        ' In the app the blocks sit above the terminal itself, which keeps the prompt; the picture shows the list only. ' + REFRESH.rstrip() + NOT_SEEN)
cap_sub('block-running', 'The list is read again about every 2 s while a block runs, so its output grows in place. ',
        'The list and the running block’s output are read again about every 2 s while a block runs, so the output grows in place; a terminal with no running block is read every 5 s, so a '
        'new command shows up within about 5 s of its first mark (nothing is read while the page is hidden). The block’s start and end come from the shell’s own marks, which are not '
        'verified: a program can forge them. ')
cap_sub('block-failed', ORDER_OLD, ORDER_NEW)
cap_sub('block-menu', 'these actions, so the menu shows none. ', 'these actions, so the menu shows none, and the rows have no icons. ')
cap_sub('block-collapsed', 'A collapsed block is one line: the status mark, the command, the exit code and the time. ',
        'A collapsed block is one line: the status mark, the command, the exit code and the time. The row’s actions (Copy output, Run again, Expand and More) show under the pointer, as on an '
        'open block; the picture draws them on the failed row only. ')
cap_sub('block-fullscreen-ended', '(block-fullscreen). ', '(block-fullscreen), where the web today draws the program’s block like a running one. ')

# ---------------------------------------------------------------- block-empty: preview only
EMPTY_CAP = (
    'Planned, preview only: the real terminal draws none of this. For an empty list (a shell that sends no marks), a 404 or a first read that fails, the terminal shows no empty card and '
    'no error card, only the terminal itself; the list is read again every 5 s, so the first block shows up within about 5 s of the first command’s mark. This card is what the dev-only '
    'preview (#/preview/command-blocks, empty) and tests that install a client draw, and the picture shows that card: “Commands you run here appear as blocks” and “Each block shows the '
    'command, its exit code and how long it took, and can be copied or run again. A shell that does not mark its commands shows none.” (app #1260; the earlier copy promised commands Orbyn '
    'runs and sending to the agent, which are not built). The preview’s read failure reads “Couldn’t read this terminal’s blocks.” with Try again (not drawn, also preview only). ' + SRC_NEW)
cap, st = split('block-empty')
m = re.search(r'<p>(.*?)</p>', cap, re.S)
assert m and cap.count('<p>') == 1
set_section('block-empty', cap[:m.start(1)] + EMPTY_CAP + cap[m.end(1):] + st)
EMPTY_OLD = ('<div class="pd-empty"><svg class="ic big" aria-hidden="true"><use href="#i-term"/></svg><b>Commands Orbyn runs appear here as blocks</b>'
             '<span>Each block has the command’s exit code and how long it took, and can be copied, run again or sent to the agent.</span></div>')
EMPTY_NEW = ('<div class="pd-empty"><b>Commands you run here appear as blocks</b>'
             '<span>Each block shows the command, its exit code and how long it took, and can be copied or run again. A shell that does not mark its commands shows none.</span></div>')
stage_sub('block-empty', EMPTY_OLD, EMPTY_NEW)
STRIP = '<div class="bph-after">Preview only: the real terminal draws nothing for an empty list, a 404 or a failed read.</div>'
stage_sub('block-empty', '</div><div class="pd-blks"><div class="pd-empty">', '</div>' + STRIP + '<div class="pd-blks"><div class="pd-empty">')

# ---------------------------------------------------------------- block-collapsed: actions only under the pointer (the failed row)
ACTS = ('<span class="pd-bacts"><span class="icb" role="button" aria-label="Expand" title="Expand"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></span>')
FAIL_META = '<span class="pd-meta er">exit 1 · 4.2 s</span>'


def ib(label, icon):
    return ('<span class="icb" role="button" aria-label="%s" title="%s"><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg></span>' % (label, label, icon))


FULL = '<span class="pd-bacts" role="toolbar" aria-label="Block actions">' + ib('Copy output', 'copy') + ib('Run again', 'refresh') + ib('Expand', 'right') + ib('More', 'more') + '</span>'
stage_sub('block-collapsed', FAIL_META + ACTS, FAIL_META + FULL)
stage_sub('block-collapsed', ACTS, '', 5)
assert split('block-collapsed')[1].count('aria-label="Expand"') == 1

# ---------------------------------------------------------------- block-menu: plain rows, as the code builds them
cap, st = split('block-menu')
k = st.index('<div class="menu" role="menu" aria-label="Block menu"')
head, region = st[:k], st[k:]
region2, n = re.subn(r'(role="menuitem" tabindex="0">)<svg class="ic sm" aria-hidden="true"><use href="#i-[a-z]+"/></svg>', r'\1', region)
assert n == 7, n
region2 = region2.replace('width:270px', 'width:250px')
assert region2.count('width:250px') == 1
set_section('block-menu', cap + head + region2)

# ---------------------------------------------------------------- Planned frames: build order
for sid in ['block-filter', 'block-find']:
    cap_sub(sid, ORDER_OLD + 'the full-screen frames, then Filter and Find.', ORDER_NEW + 'the full-screen frame, then Filter and Find.')
cap_sub('block-send-chip', ORDER_OLD + 'the full-screen frames, Filter and Find, then Send to agent.', ORDER_NEW + 'the full-screen frame, Filter and Find, then Send to agent.')
for sid in ['block-ask-crew', 'block-start-crew']:
    cap_sub(sid, ORDER_OLD + 'the full-screen frames, Filter and Find and Send to agent, then Ask Crew and Start a crew.',
            ORDER_NEW + 'the full-screen frame, Filter and Find and Send to agent, then Ask Crew and Start a crew.')
cap_sub('block-fullscreen', 'but the web draws no frame while the program runs. ',
        'but the web has no frame of its own while the program runs: today the program’s block reads like a running one (spinner and clock, the note “Full-screen program, output not kept”, '
        'Stop, no Copy output) above the terminal, which shows the program. ')
cap_sub('block-fullscreen', '(block-fullscreen-ended, built, hidden)', '(block-fullscreen-ended, Beta)')
cap_sub('block-fullscreen', ORDER_OLD + 'this frame and block-fullscreen-ended.', ORDER_NEW + 'this frame (block-fullscreen-ended is built).')

# filter and find on a running block: the live view is what the 2 s read brings, one line behind (unchanged); marks advisory kept as is
for sid in BLOCK_IDS:
    cap = split(sid)[0]
    if sid != 'block-empty':
        assert SRC_OLD in cap, sid
        cap_sub(sid, SRC_OLD, SRC_NEW)

# ---------------------------------------------------------------- redact-block, redact-revealed, redact-chip: caption and the hover row
cap, st = split('redact-block')
OLD = ('For terminal blocks the service now masks a block’s command, working directory and output with dots before it keeps them and again before it answers (built, hidden with the blocks), '
       'and a terminal that carries a workflow run’s env values keeps no blocks at all; the Secrets settings page still says “Not applied yet” for terminal blocks until the client is on. '
       'The web draws what it receives: the “2 values hidden” line and Reveal here are not built. ')
NEW = ('For terminal blocks the service masks a block’s command, working directory and output before it keeps them and again before it answers, one dot for each hidden character '
       '(built; the web reads the blocks since app #1259 and draws the dots as plain text), and a terminal that carries a workflow run’s env values keeps no blocks at all. Planned, not built: '
       'the grey chip around the dots, the “2 values hidden” line and Reveal here. The app’s Secrets settings page still says “Not applied yet” for terminal blocks; it has not caught up with '
       'the service. The hover row shows only the actions that are built (Copy output, Run again, Collapse, More). Source: crates/orbyn-core/src/host/blocks/store.rs and '
       'redaction/redactor.rs, web/src/features/settings/secrets/SecretsSection.tsx on app origin/main cc70228fc. ')
assert cap.count(OLD) == 1
set_section('redact-block', cap.replace(OLD, NEW) + st)
FILTER_ICON = ib('Filter output', 'sliders')
FIND_ICON = ib('Find in output', 'search')
for sid in ['redact-block', 'redact-revealed', 'redact-chip']:
    stage_sub(sid, FILTER_ICON, '')
    stage_sub(sid, FIND_ICON, '')

# ---------------------------------------------------------------- the header keeps room for its actions (they are opacity 0, still in the layout); narrow: always shown
ROW = re.compile(r'<div class="pd-bh">(.*?)</div>', re.S)
RESERVE = '<span class="pd-bacts" style="width:96px" aria-hidden="true"></span>'
NARROW_ACTS = '<span class="pd-bacts" role="toolbar" aria-label="Block actions">' + ib('Copy output', 'copy') + ib('Run again', 'refresh') + ib('More', 'more') + '</span>'


def fill(sid):
    cap, st = split(sid)
    fixed = 0

    def one(m):
        nonlocal fixed
        inner = m.group(1)
        if 'pd-bacts' in inner:
            return m.group(0)
        fixed += 1
        return '<div class="pd-bh">' + inner + (NARROW_ACTS if sid == 'block-narrow' else RESERVE) + '</div>'
    st2 = ROW.sub(one, st)
    set_section(sid, cap + st2)
    return fixed


FILLED = {sid: fill(sid) for sid in ROW_IDS}
assert FILLED == {'block-default': 1, 'block-running': 1, 'block-failed': 2, 'block-actions': 1, 'block-menu': 1, 'block-collapsed': 5, 'block-long': 1, 'block-narrow': 1,
                  'block-fullscreen-ended': 0, 'redact-block': 1, 'redact-revealed': 1, 'redact-chip': 1}, FILLED
for sid in ROW_IDS:
    for h in ROW.findall(split(sid)[1]):
        assert h.count('class="pd-bacts"') == 1, (sid, h[-200:])
cap_sub('block-actions', 'in a narrow drawer they are always shown. ', 'in a narrow drawer they are always shown. They keep their room when hidden, so the exit code does not move. ')

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS
assert re.findall(r'<a href="#([^"]+)"', out) == TOC_BEFORE
assert [l for l in out.split('\n') if 'href="#block-default"' in l] == TOC_LINE_BEFORE, 'TOC line changed'
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert 'no production client' not in s and 'draws none of this today' not in s and 'built, hidden' not in s, sid
    assert '16bda6e3f' not in s and 'Commands Orbyn runs appear' not in s, sid
for sid in BETA_IDS:
    s = sec(out, sid).group(0)
    assert s.count(BETA) == 1 and s.count(PL) == 0 and '<p>Beta. ' in s, sid
for sid in PLANNED_IDS:
    s = sec(out, sid).group(0)
    assert s.count(PL) == 1 and s.count(BETA) == 0, sid
assert sec(out, 'block-empty').group(0).count(PO) == 1
for sid in ['block-default', 'block-actions', 'block-menu', 'block-long', 'block-collapsed', 'block-empty', 'redact-block', 'redact-revealed', 'redact-chip']:
    st = split(sid)[1]
    assert 'Filter output' not in st and 'Find in output' not in st, sid
assert 'Clear all' not in split('block-menu')[1] and '<svg' not in re.search(r'<div class="menu" role="menu".*', split('block-menu')[1], re.S).group(0).split('</main>')[0]
check = out
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in ALL_IDS:
    if sid not in CHANGED:
        assert sec(src, sid).group(0) == sec(out, sid).group(0)
for sid in CHANGED:
    same = split(sid, src)[1] == split(sid, out)[1]
    assert same == (sid not in STAGE_CHANGED), (sid, same)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed' % len(CHANGED))
