#!/usr/bin/env python3
"""Engineer page: the block-* frames against docs/command-blocks.md and the web code (audit/pass-115-block-frames-1248.md).

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 16bda6e3f (#1248 merged): docs/command-blocks.md, docs/parity.md G17,
web/src/features/panels/terminal/blocks/{BlockCard,CommandBlocks,blockText,blocksContract}.ts(x), web/src/styles/commandBlocks.css, TerminalDrawerBody.tsx.
What the code draws (it decides):
- Built, hidden (no production client): header with status mark, command, meta ("exit 1 . 4.2 s", "0:42" while running, "no exit code"), actions Copy output,
  Run again, Collapse/Expand and More (hidden until hover/focus/selected; always shown under 480 px, where Collapse moves into More), last 6 lines with
  "Showing the last 6 of N lines" and a Show all button (no Copy all), "N earlier lines were dropped", the "Full-screen program, output not kept" note, Stop under a
  running block, the empty and error texts. Menu: Copy command, Copy output, Copy both, Run again, Collapse/Expand, Collapse all. No Filter, Find, Send to agent,
  Ask Crew, Run again in a new tab or Clear all in the code; the service has no delete route (Clear all dropped), Run again in a new tab is web-only and Planned.
- docs: marks are not verified (exit code advisory); the live last line lags one line; blocks come from the shell's own OSC 133 marks, Orbyn installs no shell
  integration, a command Orbyn itself runs is not a block yet.
Changed: 17 sections (picture and/or caption, plus Planned / built, hidden labels). Idempotent. `--out PATH` writes to PATH and leaves the artifact alone."""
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


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
n_before = len(ALL_IDS)
TOC_BEFORE = re.findall(r'<a href="#([^"]+)"', src)

BH = '<span class="sbb-label" style="color:var(--t2);border-color:var(--line2)">built, hidden</span>'
PL = '<span class="sbb-label">Planned</span>'
if BH in sec(src, 'block-default').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

BUILT = ['block-default', 'block-running', 'block-failed', 'block-actions', 'block-menu', 'block-collapsed', 'block-long', 'block-empty', 'block-narrow',
         'block-fullscreen-ended']
NOT_BUILT = ['block-filter', 'block-find', 'block-send-chip', 'block-ask-crew', 'block-start-crew', 'block-fullscreen']
CHANGED = BUILT + NOT_BUILT + ['redact-block']
assert len(CHANGED) == 17

SOURCE = 'Source: docs/command-blocks.md and web/src/features/panels/terminal/blocks/ on app origin/main 16bda6e3f (#1248).'
MARKS = ('The mark, the exit code and the command line come from marks a shell writes in the terminal’s own output, and a program (or a file printed with cat) can forge them, '
         'so treat them as advisory: a failing build can show exit 0.')
LAG = ('The last line of a running block is held back until its newline or the block’s end, so the live view can show one line late and a prompt with no newline does not show '
       'until the command ends.')
ORIGIN = ('Blocks come from the marks (OSC 133) a shell writes in the terminal’s own output. Orbyn installs no shell integration, so a shell that sends none has no blocks, and a '
          'command Orbyn itself runs (a project script, a Crew check, an agent command) is not a block yet.')
HIDDEN = 'Built, hidden: the web has no production client yet, so the terminal draws none of this today. '
ORDER = 'Build order (Engineering): the production client first, then '

CAPS = {}
CAPS['block-default'] = (
    HIDDEN + ORIGIN + ' Each block has a status mark, the command, the exit code and how long it took. ' + MARKS + ' A failed block (an exit code other than 0) gets a red outline, '
    'a red mark and a red exit code; nothing else on the block turns red, apart from the failing lines the program itself prints. A block with no exit code says “no exit code”, '
    'and one whose shell sent no command line reads “Command not reported”. The block under the pointer shows its actions: Copy output, Run again, Collapse and More (built; '
    'see block-actions). Planned, not built, and marked in the picture: Send to agent and Ask Crew to fix under a failed block (block-failed, block-send-chip, block-ask-crew); '
    'Filter and Find are Planned too and are not drawn here (block-filter, block-find). In the app the blocks sit above the terminal itself, which keeps the prompt; the picture '
    'shows the list only. This is W1 in the Warp list; the blocks are Orbyn’s own design. ' + SOURCE)
CAPS['block-running'] = (
    HIDDEN + 'A running block shows a spinner in place of the status mark and a clock (0:42) where the exit code will go; the service reports no exit code until the command ends. '
    'Stop sits under the output and writes Ctrl-C, as the drawer’s Stop does today (it is absent when the terminal is only watched); Run again is off while the block runs. '
    'The list is read again about every 2 s while a block runs, so its output grows in place. ' + LAG + ' A command such as “Compiling…” that waits for more output therefore shows '
    'only with the next line. The tab and command here are an example of a command in a shell that sends the marks. ' + SOURCE)
CAPS['block-failed'] = (
    HIDDEN + 'A command that ends with an exit code other than 0 keeps its block open, with a red outline, a red mark and a red exit code. ' + MARKS + ' '
    'Planned, not built, and marked in the picture: Send to agent (adds the whole block, command, exit code and output with secrets hidden, to the composer as a context chip, so the '
    'agent reads what the person saw) and Ask Crew to fix (opens a brief that carries the block as evidence). Both buttons would sit on the block, not in a menu, because they '
    'are the likely next step; outside a crew thread, Send to agent would show alone. ' + ORDER + 'Send to agent, then Ask Crew (it needs a brief route; Engineering is checking). ' + SOURCE)
CAPS['block-actions'] = (
    HIDDEN + 'The actions on a block, in the order people reach for them: Copy output, Run again, Collapse (a chevron; Expand when collapsed) and More. They show when the pointer '
    'is over the block, when something inside it has focus or when it is selected; in a narrow drawer they are always shown. Tab moves between blocks, Enter collapses or '
    'expands the focused block and Space selects it; the app binds no shortcut to the actions. Every icon has a name. A selected block has a 1.5 px ring. Run again writes the '
    'command text into the terminal’s input and nothing more: no Enter is sent, so the shell shows the line and waits for the person to press Enter. It is off while the block runs, '
    'for a command with a newline, a control character or more than 4096 characters, and when the terminal is only watched. Filter and Find are Planned, not built, and are not '
    'drawn here (block-filter, block-find); Send to agent and Ask Crew to fix are marked Planned in the picture. ' + SOURCE)
CAPS['block-menu'] = (
    HIDDEN + 'More holds Copy command, Copy output and Copy both (the command line, then the output), Run again, Collapse (Expand when collapsed) and Collapse all. Copy command is off '
    'when the shell sent no command line; Copy output and Copy both are off for a full-screen program’s block; Run again is off when it cannot write the command. Run again '
    'writes the command into the terminal’s input with no Enter, so the person presses Enter. Planned, not built, and marked in the menu: Run again in a new tab, which would write '
    'the same command text, still with no Enter, into a new terminal tab; it is web only and needs no service route. Clear all blocks is dropped from the menu: it would need a '
    'delete route, the service has none (both block routes are Local reads and nothing writes), and it comes back only if a delete route is decided. The app binds no key to '
    'these actions, so the menu shows none. ' + SOURCE)
CAPS['block-filter'] = (
    'Planned, not built. Filter would keep the lines that contain the text and say how many of the block’s lines remain (1 of 7). It runs in the web over the text the block already '
    'holds, per block, with no service route, so on a running block it also sees only what the live view shows, one line behind. The block’s own line numbers are not shown, so '
    'nothing implies a gap in the output. Show all clears the filter; Esc does too. The filter applies to this block and is not kept when the block is collapsed. '
    + ORDER + 'the full-screen frames, then Filter and Find. ' + SOURCE)
CAPS['block-find'] = (
    'Planned, not built. Find would mark every match in the block, with the current one filled. It runs in the web over the text the block already holds, per block, with no '
    'service route, so on a running block it sees only what the live view shows, one line behind. The count, previous and next sit on the bar, ↵ goes to the next match and ⇧↵ to '
    'the previous one. When there is no match the bar says No matches and the field keeps the text. ⌘F finding in the focused block, or across all blocks when none is focused, is '
    'a proposal: the app binds no shortcut to blocks today. ' + ORDER + 'the full-screen frames, then Filter and Find. ' + SOURCE)
CAPS['block-collapsed'] = (
    HIDDEN + 'A collapsed block is one line: the status mark, the command, the exit code and the time. A failed one keeps its red outline, so a failure is easy to find in a long '
    'history. The chevron or Enter folds one block; Collapse all (in More) folds every block in the list, and a block that shows up afterwards starts open. The exit code is the '
    'shell’s mark and not verified: a printed file can forge it. ' + SOURCE)
CAPS['block-long'] = (
    HIDDEN + 'A block shows its last 6 lines and says how many there are: “Showing the last 6 of 1,248 lines”, with a Show all button that expands it in place. Copy output (in the '
    'actions and in More) reads every page of the block’s output, up to the web’s cap, strips escape sequences again and copies all of it, not only what is visible; it never sends '
    'it anywhere. There is no separate Copy all button. The service keeps at most 1 MiB of text per block and 8 MiB per terminal and drops the oldest from the top, then the line '
    'adds “N earlier lines were dropped” (and “Only the end is kept here” when the web’s own cap cut it further); the picture draws the first line only. ' + SOURCE)
CAPS['block-fullscreen'] = (
    'Planned, not built: this frame, while a full-screen program runs. The service reports `fullscreen` for a block that used the alternate screen, but the web draws no frame while '
    'the program runs. Programs that take over the screen (editors, pagers, top) cannot be split into blocks: the drawer would say so, show the program as it is and give it the '
    'keyboard. When the program exits the blocks come back with ONE block for it (block-fullscreen-ended, built, hidden). Orbyn tells such a program apart by the terminal’s '
    'alternate-screen switch, not by the command’s name. ' + ORDER + 'this frame and block-fullscreen-ended. ' + SOURCE)
CAPS['block-fullscreen-ended'] = (
    HIDDEN + 'When a full-screen program exits (here vim notes.md) the blocks return with ONE block for it: its command, its exit status and time, and the text “Full-screen program, '
    'output not kept”. The service sets `fullscreen` on that block, keeps no output (`output_bytes` is 0) and answers an empty page, so Copy output has no button and Copy output and '
    'Copy both are off in More; Copy command, Run again, Collapse and More stay. Orbyn tells such a program apart by the terminal’s alternate-screen switch, not by the command’s '
    'name. The exit status is the shell’s mark and not verified. Under the blocks sits the terminal itself with its prompt. The frame while the program runs is Planned '
    '(block-fullscreen). ' + SOURCE)
CAPS['block-empty'] = (
    HIDDEN + 'A terminal whose shell sends no marks has no blocks, and the answer is an empty list, not an error. The list says in one sentence what blocks are; the words are the app’s '
    'own: “Commands Orbyn runs appear here as blocks” and “Each block has the command’s exit code and how long it took, and can be copied, run again or sent to the agent.” That '
    'overstates today: blocks come from a shell’s marks, a command Orbyn itself runs is not a block yet, and sending to the agent is Planned (block-send-chip). A read that fails says '
    '“Couldn’t read this terminal’s blocks.” with Try again (not drawn). ' + SOURCE)
CAPS['block-send-chip'] = (
    'Planned, not built. Send to agent would add the block to the composer as a context chip: the command, its exit code and its output as one item. The chip names the command, the '
    'exit code and how many lines it carries, and can be removed before sending. The text field stays empty for the person’s own words. The service already replaces secrets in the '
    'command and the output before it keeps them (see the redaction frames), and the web sends only what it received. Nothing is sent until the person sends the message. The exit '
    'code on the chip is the shell’s mark, not verified. ' + ORDER + 'the full-screen frames, Filter and Find, then Send to agent. ' + SOURCE)
CAPS['block-ask-crew'] = (
    'Planned, not built. Ask Crew to fix would open a brief already filled in from the block: a one-line summary from the failing test’s name and message, the block attached as evidence '
    '(with secrets hidden) and the execution profile for the work. The person edits the text, picks a profile, and sends the brief; the router chooses the engine (a route card shows '
    'why). The brief goes to the crew’s Taskboard as a Queued card. It needs a route that takes a brief, which Engineering is checking. This is a Preview feature, like Crew. Ask Crew to '
    'fix is offered in any thread. In a thread with no crew the same action reads “Start a crew with this brief” and opens the Start a crew dialog already filled in (block-start-crew). '
    + ORDER + 'the full-screen frames, Filter and Find and Send to agent, then Ask Crew and Start a crew. ' + SOURCE)
CAPS['block-start-crew'] = (
    'Planned, not built. In a thread with no crew, Ask Crew to fix would read “Start a crew with this brief”. It opens the Start a crew dialog filled in from the block: the goal from the '
    'failing test, the block attached as evidence (secrets hidden), and the profile. Nothing starts until Start crew is pressed. It needs a route that takes a brief, which Engineering is '
    'checking. The same dialog is used from the Crew page and the composer (profile-picker-crew). The plain line “Workers run as you, with your machine’s permissions.” sits next to the '
    'Preview label: Orbyn keeps the answer key out of the worker’s tools, and that is all Preview promises. ' + ORDER + 'the full-screen frames, Filter and Find and Send to agent, then Ask Crew '
    'and Start a crew. ' + SOURCE)
CAPS['block-narrow'] = (
    HIDDEN + 'In a narrow drawer (under 480 px wide) the block’s actions are always shown and fold to Copy output, Run again and More; Collapse moves into More. The meta line keeps the exit '
    'code and the time, and the command is cut with an ellipsis, never wrapped. Send to agent under a failed block is Planned, not built (marked in the picture); Ask Crew to fix would '
    'move into More. ' + SOURCE)


def set_caption(sid, text):
    cap, st = split(sid)
    m = re.search(r'<p>(.*?)</p>', cap, re.S)
    assert m and cap.count('<p>') == 1, sid
    set_section(sid, cap[:m.start(1)] + text + cap[m.end(1):] + st)


def add_label(sid, built):
    cap, st = split(sid)
    k = cap.index('</h2>')
    head = cap[:k]
    if PL not in head:
        head += PL
    if built:
        head += BH
    set_section(sid, head + cap[k:] + st)


# ---------------------------------------------------------------- captions, labels
for sid in CAPS:
    set_caption(sid, CAPS[sid])
for sid in BUILT:
    add_label(sid, True)
for sid in NOT_BUILT:
    add_label(sid, False)

# redact-block: the service masks block text now (dots); the web's count line and Reveal are not built
cap, st = split('redact-block')
OLD = 'In the code the Crew ledger and Crew objects already block every recognised format; hiding in terminal blocks and in what agents read is not applied yet. '
NEW = ('In the code the Crew ledger and Crew objects already block every recognised format. For terminal blocks the service now masks a block’s command, working directory and output with '
       'dots before it keeps them and again before it answers (built, hidden with the blocks), and a terminal that carries a workflow run’s env values keeps no blocks at all; the Secrets '
       'settings page still says “Not applied yet” for terminal blocks until the client is on. The web draws what it receives: the “2 values hidden” line and Reveal here are not built. ')
assert cap.count(OLD) == 1
set_section('redact-block', cap.replace(OLD, NEW) + st)

# ---------------------------------------------------------------- pictures
FILTER_ICON = ('<span class="icb" role="button" aria-label="Filter output" title="Filter output"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg></span>')
FILTER_ON = FILTER_ICON.replace('class="icb"', 'class="icb on"')
FIND_ICON = ('<span class="icb" role="button" aria-label="Find in output" title="Find in output"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg></span>')
# Filter and Find are not in the code: out of the hover row of every built frame that draws it
for sid, icon in [('block-default', FILTER_ICON), ('block-actions', FILTER_ON), ('block-menu', FILTER_ICON), ('block-long', FILTER_ICON)]:
    stage_sub(sid, icon, '')
    stage_sub(sid, FIND_ICON, '')
for sid in BUILT:
    st = split(sid)[1]
    assert 'Filter output' not in st and 'Find in output' not in st, sid

# Send to agent / Ask Crew to fix under a failed block are not built: the foot row says Planned in place of the repeated "Exit code 1"
CHIP = '<span class="st planned" style="margin-left:2px"><i class="sd"></i>Planned</span>'
EXIT_FOOT = '<span class="t3" style="margin-left:auto">Exit code 1</span>'
for sid in ('block-default', 'block-failed', 'block-actions', 'block-menu'):
    stage_sub(sid, EXIT_FOOT, CHIP)
SEND_ONLY = '<use href="#i-chat"/></svg>Send to agent</span></div>'
stage_sub('block-narrow', SEND_ONLY, '<use href="#i-chat"/></svg>Send to agent</span>' + CHIP + '</div>')

# block-long: the code's button is Show all, and it has no Copy all
stage_sub('block-long', '<span class="ghost sm" style="margin-left:auto">Show all 1,248 lines</span><span class="ghost sm">Copy all</span>',
          '<span class="ghost sm" style="margin-left:auto">Show all</span>')

# block-menu: the menu as the code builds it, Run again in a new tab marked Planned, Clear all blocks dropped
OLD_MENU = ('<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg>Copy command and output<span class="k"></span></div>')
stage_sub('block-menu', OLD_MENU, OLD_MENU.replace('Copy command and output', 'Copy both'))
NEWTAB = '<svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>Run again in a new tab<span class="k"></span></div>'
stage_sub('block-menu', NEWTAB, NEWTAB.replace('<span class="k"></span>', '<span class="st planned" style="margin-left:auto"><i class="sd"></i>Planned</span>'))
OLD_TAIL = ('<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>Collapse all blocks<span class="k"></span></div>'
            '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/></svg>Clear all blocks<span class="k"></span></div>')
NEW_TAIL = ('<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>Collapse<span class="k"></span></div>'
            '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>Collapse all<span class="k"></span></div>')
stage_sub('block-menu', OLD_TAIL, NEW_TAIL)
assert 'Clear all' not in split('block-menu')[1]
# the Planned chip needs room: the menu is 20 px wider (it is anchored on its right edge)
stage_sub('block-menu', 'style="right:400px;bottom:282px;width:250px"', 'style="right:400px;bottom:282px;width:270px"')

# block-fullscreen-ended: the block is built; the strip that said Planned goes, and its actions are the code's (no Copy output)
OLD_STRIP = '<div class="bph-after">Planned: full-screen programs need an interactive terminal.</div>'
stage_sub('block-fullscreen-ended', OLD_STRIP, '')
RUN_ONLY = ('<span class="icb" role="button" aria-label="Run again" title="Run again"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg></span></span></div>'
            '<div class="pd-out" style="color:var(--t3);font-family:var(--sans);font-size:12.5px">Full-screen program, output not kept</div>')
FOLD_MORE = ('<span class="icb" role="button" aria-label="Collapse" title="Collapse"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
             '<span class="icb" role="button" aria-label="More" title="More"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>')
stage_sub('block-fullscreen-ended', RUN_ONLY, RUN_ONLY.replace('</span></span></div>', '</span>' + FOLD_MORE + '</span></div>', 1))
# block-fullscreen: still not built, the strip says so
stage_sub('block-fullscreen', OLD_STRIP, '<div class="bph-after">Planned, not built: this frame, while a full-screen program runs.</div>')

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS
assert re.findall(r'<a href="#([^"]+)"', out) == TOC_BEFORE
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert 'Target design: the beta runs app-run blocks' not in s and 'The beta shows a block for each command Orbyn itself runs' not in s, sid
    assert s.count(BH) == (1 if sid in BUILT else 0), sid
    assert s.count(PL) == 1, sid
check = out
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in ALL_IDS:
    if sid not in CHANGED:
        assert sec(src, sid).group(0) == sec(out, sid).group(0)
# the stage of every caption-only frame is byte-identical
STAGE_SAME = ['block-running', 'block-collapsed', 'block-empty', 'block-filter', 'block-find', 'block-send-chip', 'block-ask-crew', 'block-start-crew', 'redact-block']
for sid in STAGE_SAME:
    assert split(sid, src)[1] == split(sid, out)[1], sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed' % len(CHANGED))
