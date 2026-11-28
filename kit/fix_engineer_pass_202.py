#!/usr/bin/env python3
"""Engineer, pass 202: the older G17 command-block frames re-judged against the app.

Read against the app (origin/main 8e05e6f97, 29 Nov 2026), via git fetch and git show only:
  docs/command-blocks.md, docs/parity.md (G17), web/src/features/panels/terminal/blocks/ (BlockCard.tsx, CommandBlocks.tsx, FullscreenStrip.tsx, blockText.ts,
  CommandBlocks.test.tsx), TerminalDrawerBody.tsx, TerminalDrawerBody.clear.test.tsx, ClearBlocksDialog.tsx, terminalChip.ts, web/src/styles/commandBlocks.css,
  web/src/product/composer/composerContext.ts (chipLabel), web/src/features/thread/composer/ComposerChips.tsx.

What the app draws that the old pictures did not:
  - the block's hover row is Copy output, Run again, Filter output, Find in output, Collapse, More (the old rows lacked Filter and Find; the idle header reserves room for six);
  - Send to agent is a plain text button in the foot of every finished block that has a command and is not a full-screen block (no icon, no Ask Crew beside it);
  - Filter and Find, Clear all blocks (tab menu, confirmation, toast) and the full-screen strip are built and have named web tests;
  - the strip is one bordered line ("Full-screen program running · cmd", "Blocks resume when it exits") and the finished blocks stay above it.
Ask Crew to fix and Start a crew with this brief have no web code; the narrow layout is one container rule (list under 480 px) with no width test.

Changed sections only (ids and order stable, no frame added); the page's note gets its screen count set to the number of sections.
Idempotent: does nothing once the pin "Pass 202 (app origin/main 8e05e6f97)" is in engineer-designs.html. --out PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections and the note's count are asserted identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT = arg('--out')
eng = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 202 (app origin/main 8e05e6f97)'
if PIN in eng:
    print('already applied: nothing to do')
    sys.exit(0)
APP = 'app origin/main 8e05e6f97'


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def sub1(s, old, new, n=1):
    assert s.count(old) == n, (old[:90], s.count(old), n)
    return s.replace(old, new)


def match_close(s, start):
    depth = 0
    for m in re.finditer(r'<div\b|</div>', s[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced div')


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def icb(label, icon, extra=''):
    return '<span class="icb" role="button" aria-label="%s" title="%s"%s>%s</span>' % (label, label, extra, svg(icon))


PLANNED = '<span class="st planned" style="margin-left:2px"><i class="sd"></i>Planned</span>'
SEND = '<div class="pd-bf"><span class="ghost sm">Send to agent</span></div>'
FILTER_FIND = icb('Filter output', 'i-sliders') + icb('Find in output', 'i-search')

# ---------------------------------------------------------------- generic block repairs
BLK = re.compile(r'<div class="pd-blk(?: [^"]*)?"')
ROW = re.compile(r'(<span class="pd-bacts" role="toolbar" aria-label="Block actions">)((?:<span class="icb[^>]*><svg[^>]*><use href="#[a-z-]+"/></svg></span>)+)(</span>)')
ITEM = re.compile(r'<span class="icb[^>]*aria-label="([^"]+)"[^>]*><svg[^>]*><use href="#[a-z-]+"/></svg></span>')
OLD_SEND = re.compile(r'<span class="ghost sm"><svg[^>]*><use href="#i-chat"/></svg>Send to agent</span>')
STATS = {'rows': 0, 'idle': 0, 'foot': 0, 'icon': 0}


def fix_row(m):
    inner = m.group(2)
    labels = ITEM.findall(inner)
    if 'Copy output' not in labels or 'Filter output' in labels:
        return m.group(0)
    assert 'Run again' in labels and labels.count('Run again') == 1
    items = [x.group(0) for x in ITEM.finditer(inner)]
    assert ''.join(items) == inner
    at = labels.index('Run again') + 1
    STATS['rows'] += 1
    return m.group(1) + ''.join(items[:at]) + FILTER_FIND + ''.join(items[at:]) + m.group(3)


def fix_block(b):
    """The app's header and foot for one block drawing."""
    if 'Full-screen program, output not kept' in b:
        return b
    n = b.count('<span class="pd-bacts" style="width:96px" aria-hidden="true"></span>')
    STATS['idle'] += n
    b = b.replace('<span class="pd-bacts" style="width:96px" aria-hidden="true"></span>', '<span class="pd-bacts" style="width:144px" aria-hidden="true"></span>')
    b = ROW.sub(fix_row, b)
    if 'pd-bacts' not in b:
        # the header reserves the room of its idle actions, so the exit code sits where it does in the other blocks
        h = b.index('class="pd-bh"')
        e = b.index('</div>', h)
        b = b[:e] + '<span class="pd-bacts" style="width:144px" aria-hidden="true"></span>' + b[e:]
        STATS['idle'] += 1
    n = len(OLD_SEND.findall(b))
    STATS['icon'] += n
    b = OLD_SEND.sub('<span class="ghost sm">Send to agent</span>', b)
    if 'pd-out' in b and 'class="spin"' not in b and 'pd-bf' not in b:
        assert b.endswith('</div>')
        b = b[:-len('</div>')] + SEND + '</div>'
        STATS['foot'] += 1
    return b


def fix_blocks(s):
    out, at = [], 0
    for m in list(BLK.finditer(s)):
        if m.start() < at:
            continue
        e = match_close(s, m.start())
        out.append(s[at:m.start()])
        out.append(fix_block(s[m.start():e]))
        at = e
    out.append(s[at:])
    return ''.join(out)


def set_caption(s, cap):
    m = re.search(r'<p>.*?</p>', s, re.S)
    return s[:m.start()] + '<p>' + cap + '</p>' + s[m.end():]


def set_label(s, old, new):
    return sub1(s, '<span class="sbb-label">%s</span>' % old, '<span class="sbb-label">%s</span>' % new)


def src(files):
    return 'Source: ' + APP + ' (docs/command-blocks.md; ' + files + '). ' + PIN + '.'


B = 'web/src/features/panels/terminal/blocks/'
SRC_BLOCKS = src(B + 'BlockCard.tsx, CommandBlocks.tsx, blockText.ts, web/src/styles/commandBlocks.css')
T = 'CommandBlocks.test.tsx'

CHANGED = {}


def edit(sid, fn):
    s = sec(eng, sid).group(0)
    new = fn(s)
    assert new != s, sid
    CHANGED[sid] = new


# ---------------------------------------------------------------- captions
CAPS = {}

CAPS['block-default'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. Blocks come from the marks (OSC 133) a shell writes in the terminal’s own output. '
    'Orbyn installs no shell integration, so a shell that sends none has no blocks, and a command Orbyn itself runs (a project script, a Crew check, an agent command) is not a block yet. Each block has a status mark, the command, the exit code and how long it took. '
    'The mark, the exit code and the command line come from marks a shell writes in the terminal’s own output, and a program (or a file printed with cat) can forge them, so treat them as advisory: a failing build can show exit 0. '
    'A failed block (an exit code other than 0) gets a red outline, a red mark and a red exit code; nothing else on the block turns red, apart from the failing lines the program itself prints. A block with no exit code says “no exit code”, and one whose shell sent no command line reads “Command not reported”. '
    'The block under the pointer shows its actions: Copy output, Run again, Filter output, Find in output, Collapse and More (built; see block-actions, block-filter and block-find); the other blocks keep that room empty, so the exit code does not move. '
    'Every finished block that has a command also carries a Send to agent button under its output (built; block-send-chip). Ask Crew to fix is Planned, not built, and is marked in the picture (block-ask-crew, block-start-crew). '
    'In the app the blocks sit above the terminal itself, which keeps the prompt; the picture shows the list only. The list is read again every 5 s while nothing runs and every 2 s while a block runs, so a block shows up within about 5 s of its command’s first mark (nothing is read while the page is hidden). '
    'A terminal with no blocks, a 404 or a first read that fails draws nothing at all: no empty card and no error card, only the terminal (block-empty is the preview’s card, not the terminal’s). A history longer than one page adds a quiet “Show earlier commands” button above the first block. '
    'Not seen against a real service or in the packaged app (G17). This is W1 in the Warp list; the blocks are Orbyn’s own design. Web tests (' + T + '): “draws a header per command with its status, exit code and how long it took”, “says no exit code when the shell sent none, and shows a command-less block by its place”, '
    '“draws nothing and says nothing when its first list is empty”, “asks for the page before with the cursor, once per click”. ' + SRC_BLOCKS)

CAPS['block-running'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. A running block shows a spinner in place of the status mark and a clock (0:42) where the exit code will go; the service reports no exit code until the command ends. '
    'Stop sits under the output and writes Ctrl-C, as the drawer’s Stop does today (it is absent when the terminal is only watched); Run again is off while the block runs. A running block carries no Send to agent: that button waits for the command to end. '
    'Filter output and Find in output work on a running block too, over the text the live view holds. The list and the running block’s output are read again about every 2 s while a block runs, so the output grows in place; a terminal with no running block is read every 5 s, '
    'so a new command shows up within about 5 s of its first mark (nothing is read while the page is hidden). The block’s start and end come from the shell’s own marks, which are not verified: a program can forge them. '
    'The last line of a running block is held back until its newline or the block’s end, so the live view can show one line late and a prompt with no newline does not show until the command ends. A command such as “Compiling…” that waits for more output therefore shows only with the next line. '
    'The tab and command here are an example of a command in a shell that sends the marks. Web tests (' + T + '): “shows a running block with a spinner and a clock where the exit code will go, and an output that keeps arriving”, “stops asking once nothing runs”, '
    '“runs nothing again while a block runs, and offers Stop, which writes Ctrl-C once per click”, “is absent while the command runs and for a full-screen program” (Send to agent). ' + SRC_BLOCKS)

CAPS['block-failed'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. A command that ends with an exit code other than 0 keeps its block open, with a red outline, a red mark and a red exit code. '
    'The mark, the exit code and the command line come from marks a shell writes in the terminal’s own output, and a program (or a file printed with cat) can forge them, so treat them as advisory: a failing build can show exit 0. '
    'Built: Send to agent sits under the output of every finished block that has a command, failed or not, as a plain text button. It adds the whole block (command, exit code and the output as the service answered it, secrets already hidden as dots) to the message as a context chip, '
    'says “Output added to your message” and sends nothing; if the message would be too long it says “This output is too long for one message. Filter it first.” and adds nothing (' + T + ', “adds the block to the message as a chip naming the command, its exit and its lines, and sends nothing”). '
    'Planned, not built, and marked in the picture: Ask Crew to fix, which would open a brief that carries the block as evidence. It would sit beside Send to agent on the block, not in a menu, because it is the likely next step; it needs a route that takes a brief, which Engineering is checking. ' + SRC_BLOCKS)

CAPS['block-actions'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. The actions on a block, in the order people reach for them: Copy output, Run again, Filter output, Find in output, Collapse (a chevron; Expand when collapsed) and More. '
    'They show when the pointer is over the block, when something inside it has focus or when it is selected; in a list under 480 px wide they are always shown, and Collapse moves into More (block-narrow). They keep their room when hidden, so the exit code does not move. '
    'Tab moves between blocks, Enter collapses or expands the focused block and Space selects it; the app binds no shortcut to the actions. Every icon has a name. A selected block has a 1.5 px ring. '
    'Run again writes the command text into the terminal’s input and nothing more: no Enter is sent, so the shell shows the line and waits for the person to press Enter. It is off while the block runs, for a command with a newline, a control character or more than 4096 characters, and when the terminal is only watched. '
    'Filter output and Find in output open a bar under the header (block-filter, block-find); a full-screen program’s block has neither, nor Copy output. Send to agent under a finished block is built (block-send-chip); Ask Crew to fix is Planned and marked in the picture. '
    'Web tests (' + T + '): “selects a block by a click, one at a time, and a click on a button does not also select or collapse”, “moves between blocks with Tab and toggles collapse with Enter”, “writes the command into the terminal on a click, with no newline, and runs nothing itself”, '
    '“is off when the terminal cannot take a write, and for a command that is not one plain line”; TerminalDrawerBody.blocks.test.tsx, “offers no Run again in Watch only”. ' + SRC_BLOCKS)

CAPS['block-collapsed'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. A collapsed block is one line: the status mark, the command, the exit code and the time; it has no output and no Send to agent. '
    'The row’s actions (Copy output, Run again, Filter output, Find in output, Expand and More) show under the pointer, as on an open block; the picture draws them on the failed row only. Filter or Find on a collapsed block opens it first and puts the keyboard in the bar. '
    'A failed one keeps its red outline, so a failure is easy to find in a long history. The chevron or Enter folds one block; Collapse all (in More) folds every block in the list, and a block that shows up afterwards starts open. A collapsed block keeps no filter and no find bar. '
    'The exit code is the shell’s mark and not verified: a printed file can forge it. Web tests (' + T + '): “collapses to one line and expands again; the output goes and comes back”, “collapses every block from More, and a block that shows up afterwards starts open”, '
    '“opens and expands a collapsed block from its header control”, “is dropped when the block is collapsed and is not restored on expand”. ' + SRC_BLOCKS)

CAPS['block-long'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. A block shows its last 6 lines and says how many there are: “Showing the last 6 of 1,248 lines”, with a Show all button that expands it in place. '
    'Copy output (in the actions and in More) reads every page of the block’s output, up to the web’s cap, strips escape sequences again and copies all of it, not only what is visible; it never sends it anywhere. There is no separate Copy all button. '
    'Send to agent, under the block, reads the same pages, so the chip carries all of the output and not only the six lines; if that does not fit in one message it says “This output is too long for one message. Filter it first.” and adds nothing. '
    'The service keeps at most 1 MiB of text per block and 8 MiB per terminal and drops the oldest from the top, then the line adds “N earlier lines were dropped” (and “Only the end is kept here” when the web’s own cap cut it further); the picture draws the first line only. '
    'Web tests (' + T + '): “shows the last lines, says how many there are, and Show all opens it in place”, “says how many earlier lines the service dropped”, “copies the whole output of a block, every page, with escapes gone, once per click”. ' + SRC_BLOCKS)

CAPS['block-filter'] = (
    'Beta. Filter output is built. The Filter output icon in the block’s actions (pressed while the bar is open) opens a bar under the header with a plain text field, the count of the block’s lines that remain (“1 of 6 lines”) and Show all. '
    'It keeps the lines that contain the text, ignoring case, as plain text and never as a pattern. It runs in the web over the text the block already holds, per block, with no service route, so on a running block it sees only what the live view holds, one line behind. '
    'The block’s own line numbers are not shown, so nothing implies a gap in the output. Show all clears the filter and Esc does too, and the keyboard goes back to the control. The filter applies to this block only and is dropped when the block is collapsed. '
    'Only one bar is open at a time: Filter and Find replace each other. Send to agent stays under the block and still sends all of its output, not the filtered lines. '
    'Web tests (' + T + '): “keeps the lines with the typed text, ignores case, says 1 of 7 lines and draws no line numbers” (the test’s own output has 7 lines; this picture’s has 6), “clears with Show all and returns focus to the control”, “clears with Esc and returns focus to the control”, '
    '“is dropped when the block is collapsed and is not restored on expand”, “applies to its own block only”, “filters only the live text a running block holds”, “are not offered on a full-screen program’s block”. ' + SRC_BLOCKS)

CAPS['block-find'] = (
    'Beta. Find in output is built. The Find in output icon in the block’s actions (pressed while the bar is open) opens a bar under the header with a plain text field, the count (“1 of 1”), Previous match, Next match and Close find. '
    'It marks every match in the block with the current one filled (text nodes and mark elements, never HTML). It runs in the web over the text the block already holds, per block, with no service route, so on a running block it sees only what the live view holds, one line behind. '
    'Enter goes to the next match and Shift+Enter to the previous one; when there is no match the bar says “No matches” and the field keeps the text; Esc or Close find closes the bar and returns the keyboard to the control. '
    '⌘F is not built: the app binds no shortcut to blocks, so finding in the focused block, or across all blocks, remains a proposal. '
    'Web tests (' + T + '): “marks every match with the current one filled, counts them and steps with Enter and Shift+Enter”, “says No matches, keeps the field’s text and closes with Esc or Close find, returning focus”, “draws the output’s markup as text while marks are drawn around a match”, '
    '“opens and expands a collapsed block from its header control”. ' + SRC_BLOCKS)

CAPS['block-menu'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. More holds Copy command, Copy output and Copy both (the command line, then the output), Run again, Collapse (Expand when collapsed) and Collapse all. '
    'Copy command is off when the shell sent no command line; Copy output and Copy both are off for a full-screen program’s block; Run again is off when it cannot write the command. Run again writes the command into the terminal’s input with no Enter, so the person presses Enter. '
    'Filter output, Find in output and Send to agent are not in this menu: the first two are icons in the block’s actions and Send to agent is the button under the block. '
    'Planned, not built, and marked in the menu: Run again in a new tab, which would write the same command text, still with no Enter, into a new terminal tab; it is web only and needs no service route. '
    'The result, the rows when it is off and the refusal are drawn in block-run-new-tab, block-run-new-tab-off and block-run-new-tab-failed. '
    'Clear all blocks is not in this block’s menu: it acts on the whole terminal, so it lives in the tab menu (block-clear-menu, built), with its confirmation and after state in block-clear-confirm and block-clear-empty. '
    'The app binds no key to these actions, so the menu shows none, and the rows have no icons. Web tests (' + T + '): “copies the command and says so”, “copies both as the command line, then the output”, “collapses every block from More, and a block that shows up afterwards starts open”, '
    '“is off when the terminal cannot take a write, and for a command that is not one plain line”. ' + SRC_BLOCKS)

CAPS['block-clear-menu'] = (
    'Beta. Built in the web (the service route is #1497). The terminal drawer’s tab menu has Clear all blocks… after Clear output and Copy all output: it acts on the whole terminal, not on one block, so it is not in a block’s own menu (block-menu). '
    'One press opens a confirmation (block-clear-confirm) and never clears on the press itself. The item is drawn only where the page can send the person key, the desktop shell: a browser tab with no shell and a dev preview get no item (canSendPersonKey, the rule Cancel run already follows), '
    'because the route is Person-class and answers 403 desktop_required without the key. One call is DELETE /api/threads/{id}/terminals/{terminal}/blocks, once for each terminal of the tab (a split tab holds more than one); it drops that terminal’s finished blocks and their kept output, '
    'and never the terminal, its scrollback, another terminal’s blocks or a file. A running command’s block stays and its output goes on growing. The drop is audited as terminal.blocks.clear with the block and byte counts only, never a command or output text. '
    'In the picture Rename and Move to window are Planned, as marked; the other rows are the app’s. Web tests (TerminalDrawerBody.clear.test.tsx): “offers Clear all blocks… after Copy all output, and one press only asks”, “clears each terminal of a split tab with one write each”, '
    '“offers no Clear all blocks where the page cannot send the person key”. Service tests: crates/orbynd/tests/command_blocks.rs::a_clear_needs_the_person_and_drops_only_that_terminals_finished_blocks, ::a_running_block_survives_a_clear_and_its_output_goes_on and ::a_clear_answers_not_found_desktop_required_or_zero; module tests in crates/orbyn-core/src/host/blocks/store.rs. '
    + src('web/src/features/panels/terminal/TerminalDrawerBody.tsx (menuFor), api/personKey.ts, TerminalDrawerBody.clear.test.tsx'))

CAPS['block-clear-confirm'] = (
    'Beta. Built in the web. The confirmation asks before dropping history, because a clear cannot be undone: Cancel has focus and Esc closes it, sending nothing, and Clear all blocks is the red button. '
    'The dialog names what goes and what stays: the finished commands and their output are dropped from the terminal, a command that is still running stays and its output keeps growing, and the terminal and its scrollback stay (ClearBlocksDialog.tsx; the words in the picture are the app’s). '
    'The route answers { cleared, kept_running }: the page then draws the toast “Cleared 5 blocks. 1 running command kept.” (block-clear-empty), reads the list again, and never sends a second clear on its own. A thread or terminal that is gone is 404 not_found, and a terminal that recorded nothing answers zeroes. '
    'If the service refuses, one toast says “Couldn’t do that.” and the service’s words, the dialog closes and the blocks stay. Nothing else changes: no file, no scrollback, no other terminal’s blocks. '
    'Web tests (TerminalDrawerBody.clear.test.tsx): “asks in the frame’s words, with Cancel focused, and Esc closes it without a write”, “sends one clear for the terminal after the confirmation, then reads its blocks again”, “says the clear failed and leaves the blocks when the service refuses it”. '
    'Service tests: the same route tests as block-clear-menu. ' + src('web/src/features/panels/terminal/ClearBlocksDialog.tsx, TerminalDrawerBody.tsx, TerminalDrawerBody.clear.test.tsx'))

CAPS['block-clear-empty'] = (
    'Beta. Built in the web. After a clear: the finished blocks are gone, the running block is still there with its output going on, the terminal and its scrollback are untouched, and the drawer says what happened in one toast (“Cleared 5 blocks. 1 running command kept.”; one block reads “Cleared 1 block.”). '
    'The production client draws no empty card for an empty blocks list (block-empty is the dev preview’s card), so a terminal with nothing left falls back to the terminal alone. A clear with nothing finished answers zeroes and says “There were no blocks to clear.”; the tab menu item stays for the next command. '
    'A block that finishes after a clear is recorded normally, and a cursor from before the clear answers like a dropped block does today (store tests a_block_finished_after_a_clear_is_recorded_normally, cursors_from_before_a_clear_answer_as_after_eviction). The dialog and the entry are block-clear-confirm and block-clear-menu. '
    'Web tests (TerminalDrawerBody.clear.test.tsx): “says the counts in one toast, keeps the running command, and drops the finished ones”, “falls back to the terminal alone when nothing is left, and keeps the item for the next command”, “says there were no blocks to clear when nothing had finished”. '
    + src('web/src/features/panels/terminal/TerminalDrawerBody.tsx, TerminalDrawerBody.clear.test.tsx'))

CAPS['block-fullscreen'] = (
    'Beta. Built in the web. While a full-screen program runs (editors, pagers, top) the blocks list shows one bordered line in place of that program’s block: “Full-screen program running · vim notes.md” and, at the right, “Blocks resume when it exits”. The finished blocks above it stay (the picture draws one), '
    'and the terminal below shows the program as it is and gives it the keyboard. The strip has no Stop, no Copy and no actions: Ctrl-C works in the program. When the program exits the blocks come back with ONE block for it (block-fullscreen-ended). '
    'Orbyn tells such a program apart by the terminal’s alternate-screen switch, not by the command’s name or text: the trigger is a running block that the service reports with fullscreen=true. The command in the strip is the block’s own (redacted) command, as plain text; '
    'when it is null the strip says only “Full-screen program running”. Caveat: the service sets fullscreen when it sees the switch, and the web reads the blocks every 2 s while one runs, so for about 2 s after the program starts the block can still read as a normal running block. '
    'The prompt line of the terminal is not drawn in the picture. Web tests (' + T + '): “shows a strip instead of the block while a full-screen program runs”, “leaves the command out of the strip’s first line when the block has none”, “shows the finished full-screen card, not the strip, once the program ends”. '
    + src(B + 'FullscreenStrip.tsx, CommandBlocks.tsx, web/src/styles/commandBlocks.css'))

CAPS['block-fullscreen-ended'] = (
    'Beta. The terminal reads the service’s blocks (app #1259) and draws this as soon as a shell has sent marks. When a full-screen program exits (here vim notes.md) the blocks return with ONE block for it: its command, its exit status and time, and the text “Full-screen program, output not kept”. '
    'The service sets `fullscreen` on that block, keeps no output (`output_bytes` is 0) and answers an empty page, so the block has no Copy output, Filter output, Find in output or Send to agent, and Copy output and Copy both are off in More; Copy command, Run again, Collapse and More stay. '
    'Orbyn tells such a program apart by the terminal’s alternate-screen switch, not by the command’s name. The exit status is the shell’s mark and not verified. Under the blocks sits the terminal itself with its prompt. '
    'While the program runs the list shows the strip of block-fullscreen (built). Web tests (' + T + '): “offers no Copy output on a full-screen program’s block, and says its output is not kept”, “are not offered on a full-screen program’s block”, “shows the finished full-screen card, not the strip, once the program ends”. ' + SRC_BLOCKS)

CAPS['block-send-chip'] = (
    'Beta. Send to agent is built. It is a plain text button under the output of a finished block that has a command (not a running block, not a full-screen program’s block) and adds the block to the message as a context chip: the command, its exit code and its output as one item. '
    'The chip names the command, the lines it carries and the exit code (“npm test lines 1–6 · exit 1”, composerContext.ts chipLabel), has Copy and Remove terminal chip, and can be removed before sending; the app says “Output added to your message” once. The text field stays empty for the person’s own words and nothing is sent until the person sends the message. '
    'The chip carries every page of the block’s output (up to the web’s cap) as the service answered it: the service already replaced secrets in the command and the output with dots before it kept them (see the redaction frames), and the web sends only what it received. '
    'If the message would be too long it says “This output is too long for one message. Filter it first.” and adds no chip. The exit code on the chip is the shell’s mark, not verified. Ask Crew to fix is Planned, not built, and marked in the picture (block-ask-crew). '
    'Web tests (' + T + '): “adds the block to the message as a chip naming the command, its exit and its lines, and sends nothing”, “is absent while the command runs and for a full-screen program”; the chip itself is drawn by ComposerChips.tsx (Composer.test.tsx draws a terminal chip). '
    + src(B + 'BlockCard.tsx (sendToAgent), web/src/features/panels/terminal/terminalChip.ts, web/src/product/composer/composerContext.ts, web/src/features/thread/composer/ComposerChips.tsx'))

CAPS['block-ask-crew'] = (
    'Planned, not built: nothing in the web draws Ask Crew to fix. It would open a brief already filled in from the block: a one-line summary from the failing test’s name and message, the block attached as evidence (with secrets hidden) and the execution profile for the work. '
    'The person edits the text, picks a profile, and sends the brief; the router chooses the engine (a route card shows why). The brief goes to the crew’s Taskboard as a Queued card. It needs a route that takes a brief, which Engineering is checking. This is a Preview feature, like Crew. '
    'Ask Crew to fix is offered in any thread. In a thread with no crew the same action reads “Start a crew with this brief” and opens the Start a crew dialog already filled in (block-start-crew). '
    'The Send to agent button beside it is built and is drawn as the app draws it, a plain text button (block-send-chip); the “Exit code 1” on the right of the foot is not drawn by the app. '
    'Build order (Engineering): Send to agent, Filter, Find, Clear all blocks and the full-screen strip are built; next Ask Crew and Start a crew. ' + src(B + 'BlockCard.tsx (no Ask Crew in the web)'))

CAPS['block-start-crew'] = (
    'Planned, not built: nothing in the web draws it. In a thread with no crew, Ask Crew to fix would read “Start a crew with this brief”. It opens the Start a crew dialog filled in from the block: the goal from the failing test, the block attached as evidence (secrets hidden), and the profile. '
    'Nothing starts until Start crew is pressed. It needs a route that takes a brief, which Engineering is checking. The same dialog is used from the Crew page and the composer (profile-picker-crew). '
    'The plain line “Workers run as you, with your machine’s permissions.” sits next to the Preview label: Orbyn keeps the answer key out of the worker’s tools, and that is all Preview promises. '
    'The Send to agent button in the block behind the dialog is built and drawn as the app draws it (block-send-chip). Build order (Engineering): Send to agent, Filter, Find, Clear all blocks and the full-screen strip are built; next Ask Crew and Start a crew. '
    + src(B + 'BlockCard.tsx (no Ask Crew in the web)'))

CAPS['block-narrow'] = (
    'Planned for the layout: the rule is built but no web test measures a width, so this stays Planned until one does. The block list is a container, and when the list itself is under 480 px wide (the list, not the window: a window of 640 px with the drawer full width is wider than that) '
    'the block’s actions are always shown and the Collapse chevron is hidden (the CSS rule is @container cb (width < 480px) in commandBlocks.css); Collapse stays in More. The icons that remain are Copy output, Run again, Filter output, Find in output and More. '
    'The meta line keeps the exit code and the time, and the command is cut with an ellipsis, never wrapped. Send to agent under a finished block is built and keeps its place in a narrow list. Ask Crew to fix is Planned and is not in this picture; it would move into More. '
    'Nothing else about the layout changes below 480 px, so the actions of Filter and Find open the same bars as in block-filter and block-find. ' + src(B + 'BlockCard.tsx, web/src/styles/commandBlocks.css'))


# ---------------------------------------------------------------- per-frame edits
def mk(sid, label=None):
    def f(s):
        s = fix_blocks(s)
        if label:
            s = set_label(s, *label)
        return set_caption(s, CAPS[sid])
    return f


for sid in ('block-default', 'block-running', 'block-failed', 'block-actions', 'block-collapsed'):
    edit(sid, mk(sid))


def git_as_row(s):
    """git status shown as its collapsed one-line row (the app draws a collapsed block as its header alone), to leave room for the block that matters."""
    a = s.index('<div class="pd-blk pd-dim" role="group" aria-label="Command git status"')
    e = match_close(s, a)
    one = s[a:e]
    o0 = one.index('<div class="pd-out">')
    o1 = one.index('</div>', o0) + len('</div>')
    return s[:a] + one[:o0] + one[o1:] + s[e:]


def f_menu(s):
    # the git status block above gained its Send to agent foot (39 px), so the failed block and its More button sit 39 px lower: the menu follows
    s = sub1(s, 'style="right:400px;bottom:282px;width:250px"', 'style="right:400px;bottom:243px;width:250px"')
    return mk('block-menu')(s)


def f_long(s):
    return mk('block-long')(git_as_row(s))


edit('block-menu', f_menu)
edit('block-long', f_long)


def f_filter(s):
    s = fix_blocks(s)
    s = sub1(s, '<span>1 of 7 lines</span>', '<span>1 of 6 lines</span>')
    return set_caption(set_label(s, 'Planned', 'Beta'), CAPS['block-filter'])


def f_find(s):
    return set_caption(set_label(fix_blocks(git_as_row(s)), 'Planned', 'Beta'), CAPS['block-find'])


edit('block-filter', f_filter)
edit('block-find', f_find)


for sid in ('block-clear-menu', 'block-clear-confirm', 'block-clear-empty'):
    edit(sid, lambda s, sid=sid: set_caption(set_label(s, 'Planned', 'Beta'), CAPS[sid]))

# the full-screen strip: the app's one bordered line with the finished blocks above it
_BM = sec(eng, 'block-menu').group(0)
_D0 = _BM.index('<div class="drawer"')
_D1 = match_close(_BM, _D0)
_G0 = _BM.index('<div class="pd-blk" role="group" aria-label="Command git status"', _D0)
GIT_BLOCK = fix_block(_BM[_G0:match_close(_BM, _G0)])
assert GIT_BLOCK.count('>git status<') == 1 and GIT_BLOCK.count('Send to agent') == 1


def f_fullscreen(s):
    old = ('<div class="bph-after">Planned, not built: this frame, while a full-screen program runs.</div>'
           '<div style="display:flex;flex-direction:column;flex:1;min-height:0"><div class="pd-bar2">' + svg('i-term') +
           '<span><b style="font-weight:500;color:var(--t1)">Full-screen program running</b> · vim notes.md</span><span style="margin-left:auto">Blocks resume when it exits</span></div>')
    new = ('<div style="display:flex;flex-direction:column;flex:1;min-height:0"><div class="pd-blks" style="flex:none;padding-bottom:0">' + GIT_BLOCK + '</div>'
           '<div class="pd-bar2" role="status" style="margin:8px 10px 0;border:1px solid var(--line);border-radius:8px">'
           '<b style="font-weight:500;color:var(--t1)">Full-screen program running · vim notes.md</b><span style="margin-left:auto">Blocks resume when it exits</span></div>')
    s = sub1(s, old, new)
    return set_caption(set_label(s, 'Planned', 'Beta'), CAPS['block-fullscreen'])


edit('block-fullscreen', f_fullscreen)
edit('block-fullscreen-ended', lambda s: set_caption(s, CAPS['block-fullscreen-ended']))

CHIP_OLD = '<b>npm test · exit 1 · 7 lines</b><span class="pd-x" role="button" aria-label="Remove">'
CHIP_NEW = '<b>npm test lines 1–6 · exit 1</b><span style="font-size:12px;color:var(--t2)">Copy</span><span class="pd-x" role="button" aria-label="Remove terminal chip">'
ASK = '<span class="t3" style="margin-left:auto">Exit code 1</span>'


def acts_row():
    return ('<span class="pd-bacts" role="toolbar" aria-label="Block actions">' + icb('Copy output', 'i-copy') + icb('Run again', 'i-refresh') + FILTER_FIND +
            icb('Collapse', 'i-down') + icb('More', 'i-more') + '</span>')


def f_chip(s):
    s = sub1(s, CHIP_OLD, CHIP_NEW)
    # the failed block is hovered (the pointer just pressed Send to agent): its actions show
    s = sub1(s, '<span class="pd-meta er">exit 1 · 4.2 s</span></div><div class="pd-out">', '<span class="pd-meta er">exit 1 · 4.2 s</span>' + acts_row() + '</div><div class="pd-out">')
    s = fix_blocks(s)
    s = sub1(s, ASK, PLANNED)
    s = sub1(s, '</aside></main>', '</aside><div class="toast" role="status"><span>Output added to your message</span></div></main>')
    return set_caption(set_label(s, 'Planned', 'Beta'), CAPS['block-send-chip'])


edit('block-send-chip', f_chip)


def f_crew(sid):
    def f(s):
        s = fix_blocks(s)
        # the evidence names the block the way the message chip does (composerContext.ts chipLabel); the block has 6 lines
        s = sub1(s, '<b>npm test · exit 1 · 7 lines</b>', '<b>npm test lines 1–6 · exit 1</b>')
        return set_caption(s, CAPS[sid])
    return f


edit('block-ask-crew', f_crew('block-ask-crew'))
edit('block-start-crew', f_crew('block-start-crew'))


def f_narrow(s):
    s = fix_blocks(s)
    s = sub1(s, '<span class="ghost sm">Send to agent</span>' + PLANNED, '<span class="ghost sm">Send to agent</span>')
    return set_caption(set_label(s, 'Beta', 'Planned'), CAPS['block-narrow'])


edit('block-narrow', f_narrow)

# ---------------------------------------------------------------- balance, assembly, checks


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.bad = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1], self.getpos()))
        else:
            self.stack.pop()


def check_balance(text):
    p = Balance()
    p.feed(text)
    p.close()
    assert not p.bad, p.bad[:5]
    assert not p.stack, p.stack[-10:]


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


NOTE = re.compile(r'(Sample data, not a real workspace\. )(\d+)( screens, each drawn)')


def outside(text):
    t = re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S)
    t = NOTE.sub(r'\1N\3', t)
    return re.sub(r'\s+', '', t)


out = eng
for sid, s in CHANGED.items():
    m = sec(out, sid)
    out = out[:m.start()] + s + out[m.end():]

n_sections = len(re.findall(r'<section id=', out))
assert n_sections == len(re.findall(r'<section id=', eng))
note = NOTE.search(out)
assert note, 'the page note with the screen count'
old_count = int(note.group(2))
out = NOTE.sub(lambda m: m.group(1) + str(n_sections) + m.group(3), out, count=1)

check_balance(out)
b0, b1 = sections(eng), sections(out)
assert list(b1) == list(b0), 'ids of existing sections or their order changed'
changed = [i for i in b0 if b1[i] != b0[i]]
assert sorted(changed) == sorted(CHANGED), (changed, sorted(CHANGED))
assert len(CHANGED) == 18
assert outside(eng) == outside(out), 'bytes outside the sections and the note changed'
assert 'block-empty' not in CHANGED and b1['block-empty'] == b0['block-empty']
for i in ('block-run-new-tab', 'block-run-new-tab-off', 'block-run-new-tab-failed', 'redact-block', 'redact-chip', 'redact-revealed'):
    assert b1[i] == b0[i], i

LABEL = lambda i: re.search(r'class="sbb-label">([^<]+)</span>', b1[i]).group(1)  # noqa: E731
want = {'block-default': 'Beta', 'block-running': 'Beta', 'block-failed': 'Beta', 'block-actions': 'Beta', 'block-menu': 'Beta', 'block-clear-menu': 'Beta', 'block-clear-confirm': 'Beta',
        'block-clear-empty': 'Beta', 'block-filter': 'Beta', 'block-find': 'Beta', 'block-collapsed': 'Beta', 'block-long': 'Beta', 'block-fullscreen': 'Beta', 'block-fullscreen-ended': 'Beta',
        'block-send-chip': 'Beta', 'block-ask-crew': 'Planned', 'block-start-crew': 'Planned', 'block-narrow': 'Planned'}
for i, w in want.items():
    assert LABEL(i) == w, (i, LABEL(i), w)
for i in CHANGED:
    assert PIN in b1[i], i
    assert 'cc70228fc' not in b1[i] and '2c4444aef' not in b1[i], i
    assert 'not drawn here' not in b1[i] and 'Planned, not built: this frame' not in b1[i], i
    assert '96px' not in b1[i], i
# every finished, open, non-full-screen block with a command has the plain Send to agent foot; none keeps the old icon button
for i in ('block-default', 'block-failed', 'block-actions', 'block-menu', 'block-filter', 'block-find', 'block-long', 'block-narrow', 'block-send-chip'):
    assert 'href="#i-chat"/></svg>Send to agent' not in b1[i], i
    assert b1[i].count('<span class="ghost sm">Send to agent</span>') == len([1 for b in BLK.finditer(b1[i]) if 'class="pd-out"' in b1[i][b.start():match_close(b1[i], b.start())] and 'class="spin"' not in b1[i][b.start():match_close(b1[i], b.start())]]), i
assert 'Send to agent' not in b1['block-running'][b1['block-running'].index('<div class="stage">'):], 'a running block has no Send to agent'
for i in ('block-default', 'block-failed', 'block-actions', 'block-menu', 'block-filter', 'block-find', 'block-collapsed', 'block-long', 'block-narrow', 'block-send-chip'):
    for row in ROW.finditer(b1[i]):
        labels = ITEM.findall(row.group(2))
        if 'Copy output' in labels:
            assert 'Filter output' in labels and 'Find in output' in labels, (i, labels)
assert '1 of 6 lines' in b1['block-filter'] and 'of 7 lines</span>' not in b1['block-filter']
assert b1['block-send-chip'].count('npm test lines 1–6 · exit 1') == 2 and 'aria-label="Remove terminal chip"' in b1['block-send-chip'] and b1['block-send-chip'].count('Output added to your message') == 2
assert 'Exit code 1' not in b1['block-send-chip'] and b1['block-send-chip'].count('class="st planned"') == 1
assert b1['block-fullscreen'].count('Full-screen program running · vim notes.md') == 2 and 'bph-after' not in b1['block-fullscreen'] and 'Command git status' in b1['block-fullscreen']
assert 'class="st planned"' not in b1['block-narrow'][b1['block-narrow'].index('<div class="stage">'):]
for i in ('block-clear-menu', 'block-clear-confirm', 'block-clear-empty'):
    assert LABEL(i) == 'Beta'
for i in ('block-ask-crew', 'block-start-crew'):
    assert 'href="#i-chat"/></svg>Send to agent' not in b1[i] and '<span class="ghost sm">Send to agent</span>' in b1[i] and 'Ask Crew to fix' in b1[i], i

open(OUT or P_ENG, 'w', encoding='utf-8').write(out)
print('engineer-designs -> %s (%d bytes) | changed (%d): %s | note count %d -> %d | rows+filter/find %d, idle rows %d, foot added %d, old icon %d'
      % (OUT or P_ENG, len(out), len(changed), ', '.join(changed), old_count, n_sections, STATS['rows'], STATS['idle'], STATS['foot'], STATS['icon']))
