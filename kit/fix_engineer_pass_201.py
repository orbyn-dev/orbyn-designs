#!/usr/bin/env python3
"""Engineer, pass 201: G17 command blocks. Run again in a new tab (three new frames) and the redaction frames re-judged against the app.

Read against the app (origin/main fda96c5b6, 29 Nov 2026), via git fetch and git show only:
  docs/command-blocks.md (Actions, Security, Web side, Decisions), docs/parity.md (G17), crates/orbyn-core/src/redaction/ (redactor.rs `dotted`, README.md),
  crates/orbyn-core/src/host/blocks/store.rs, crates/orbyn-core/src/host/terminal.rs (`open_named_with`, MAX_TERMINALS), crates/orbynd/src/routes/terminal.rs (`open`),
  web/src/features/panels/terminal/TerminalDrawerBody.tsx (`open`, `fail`, the tab menu), blocks/BlockCard.tsx (the hover row, `canRerun`, `sendToAgent`, the foot),
  blocks/blockText.ts (`rerunText`), terminalChip.ts, web/src/product/composer/composerContext.ts (`chipLabel`), ComposerChips.tsx,
  web/src/features/settings/secrets/SecretsSection.tsx, PatternDialog.tsx, ProjectsOffDialog.tsx, Secrets.test.tsx, CommandBlocks.test.tsx.

New frames, right after block-actions (all Planned: docs/command-blocks.md lists "Run again in a new tab" as not in this version and says nothing more):
  block-run-new-tab         the new tab after the click: a terminal tab named Terminal, selected and focused, the command in its input with no Enter
  block-run-new-tab-off     the menu rows when Run again cannot write (a running block here): both rows off
  block-run-new-tab-failed  the new terminal could not be opened: one toast, nothing else changes
Changed frames: redact-block, redact-revealed, redact-chip (pictures and captions), redact-pattern-add (the mask has the length of the match), block-menu (one sentence in its caption).

Idempotent: does nothing once the pin "Pass 201 (app origin/main fda96c5b6)" is in engineer-designs.html. --out PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections are asserted identical (the TOC gains exactly the three new links); ids of the existing sections and their order are asserted stable."""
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
PIN = 'Pass 201 (app origin/main fda96c5b6)'
if PIN in eng:
    print('already applied: nothing to do')
    sys.exit(0)
APP = 'app origin/main fda96c5b6'


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def sub1(s, old, new, n=1):
    assert s.count(old) == n, (old[:80], s.count(old), n)
    return s.replace(old, new)


def match_close(s, start):
    """Index just after the </div> that closes the <div at s[start]."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', s[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced div')


# ---------------------------------------------------------------- pieces
def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def icb(label, icon, extra=''):
    return '<span class="icb" role="button" aria-label="%s" title="%s"%s>%s</span>' % (label, label, extra, svg(icon))


PLANNED = '<span class="st planned" style="margin-left:2px"><i class="sd"></i>Planned</span>'
SEND = '<div class="pd-bf"><span class="ghost sm">Send to agent</span></div>'
DOTS = lambda n: '•' * n  # noqa: E731
HOVER_OLD = icb('Run again', 'i-refresh') + icb('Collapse', 'i-down')
HOVER_NEW = icb('Run again', 'i-refresh') + icb('Filter output', 'i-sliders') + icb('Find in output', 'i-search') + icb('Collapse', 'i-down')

SRC_NEW = ('Source: ' + APP + ' (docs/command-blocks.md; web/src/features/panels/terminal/TerminalDrawerBody.tsx, blocks/BlockCard.tsx, blocks/blockText.ts; '
           'crates/orbyn-core/src/host/terminal.rs, crates/orbynd/src/routes/terminal.rs). ' + PIN + '.')
SRC_RED = ('Source: ' + APP + ' (docs/command-blocks.md; crates/orbyn-core/src/redaction/redactor.rs, host/blocks/store.rs; web/src/features/panels/terminal/blocks/BlockCard.tsx, '
           'web/src/product/composer/composerContext.ts, web/src/features/settings/secrets/SecretsSection.tsx, Secrets.test.tsx, CommandBlocks.test.tsx). ' + PIN + '.')

# ---------------------------------------------------------------- new frames, cut from block-menu so the app shell is identical
BM = sec(eng, 'block-menu').group(0)
STAGE = BM[BM.index('<div class="stage">'):-len('</section>')]
D0 = STAGE.index('<div class="drawer"')
D1 = match_close(STAGE, D0)
OLD_DRAWER = STAGE[D0:D1]
M0 = STAGE.index('<div class="menu" role="menu" aria-label="Block menu"')
M1 = match_close(STAGE, M0)
assert STAGE[M1:].startswith('</main>'), 'the menu is the last child of main'
assert D1 < M0
TABS_OLD = OLD_DRAWER[OLD_DRAWER.index('<div class="ptabs btabs"'):OLD_DRAWER.index('<div class="pd-blks">')]
END_PART = TABS_OLD[TABS_OLD.index('<span class="padd"'):]  # New terminal, Maximise, Collapse, and the closing </div>
assert END_PART.endswith('</div>') and END_PART.count('aria-label="New terminal"') == 1


def tab(name, on):
    return ('<span class="ptab%s">%s<span>%s</span><span class="icb" style="width:18px;height:18px" role="button" aria-label="Close %s">%s</span></span>'
            % (' on' if on else '', svg('i-term'), name, name, svg('i-x', 'ic xs')))


def tabs(names, selected):
    return '<div class="ptabs btabs" style="border-bottom:1px solid var(--line)">' + ''.join(tab(n, n == selected) for n in names) + END_PART


# the strip as the old frame draws it must be reproduced exactly, so the new ones are the same drawing
assert tabs(['Agent', 'dev'], 'Agent') == TABS_OLD, 'the tab strip helper does not reproduce block-menu'

OUT_FAIL = (' <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n'
            ' <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n   <span class="er">Expected "/settings", received "/home"</span>\n\n'
            ' Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)')
_G0 = OLD_DRAWER.index('<div class="pd-blk" role="group" aria-label="Command git status"')
GIT_BLOCK = OLD_DRAWER[_G0:match_close(OLD_DRAWER, _G0)]  # the first block, exactly as block-menu draws it
assert GIT_BLOCK.count('>git status<') == 1 and 'pd-fail' not in GIT_BLOCK


def acts_row(more_on=False, rerun_off=False):
    rerun = icb('Run again', 'i-refresh', ' aria-disabled="true" style="opacity:.4"' if rerun_off else '')
    more = '<span class="icb on" role="button" aria-label="More" title="More">%s</span>' % svg('i-more') if more_on else icb('More', 'i-more')
    return ('<span class="pd-bacts" role="toolbar" aria-label="Block actions">' + icb('Copy output', 'i-copy') + rerun + icb('Filter output', 'i-sliders') +
            icb('Find in output', 'i-search') + icb('Collapse', 'i-down') + more + '</span>')


FAIL_BLOCK = ('<div class="pd-blk pd-fail pd-on" role="group" aria-label="Command npm test"><div class="pd-bh"><span class="pd-mk er">' + svg('i-x', 'ic xs') +
              '</span><span class="pd-cmd">npm test</span><span class="pd-meta er">exit 1 · 4.2 s</span>' + acts_row() + '</div><div class="pd-out">' + OUT_FAIL +
              '</div>' + SEND + '</div>')
RUN_BLOCK = ('<div class="pd-blk pd-on" role="group" aria-label="Command npm run dev"><div class="pd-bh"><span class="pd-mk"><i class="spin" aria-label="Running"></i></span>'
             '<span class="pd-cmd">npm run dev</span><span class="pd-meta">0:42</span>' + acts_row(more_on=True, rerun_off=True) + '</div>'
             '<div class="pd-out"> VITE v5.4.2  ready in 412 ms\n\n  ➜  Local:   http://localhost:5173/\n  ➜  press h + enter to show help\n 14:02:11 [vite] page reload auth/redirect.ts</div>'
             '<div class="pd-bf"><span class="ghost sm">' + svg('i-stop') + 'Stop</span></div></div>')
CARET = '<span style="display:inline-block;width:7px;height:14px;background:var(--t2);vertical-align:-2px;margin-left:2px"></span>'


def drawer(inner, selected):
    return '<div class="drawer" style="height:450px;position:relative">' + tabs(['Agent', 'dev'] + (['Terminal'] if selected == 'Terminal' else []), selected) + inner + '</div>'


def menu_row(label, off=False, planned=False):
    return ('<div class="mi%s" role="menuitem"%s tabindex="0">%s%s</div>' % (' dis' if off else '', ' aria-disabled="true" style="opacity:1;color:var(--t3)"' if off else '', label,
            '<span class="st planned" style="margin-left:auto"><i class="sd"></i>Planned</span>' if planned else '<span class="k"></span>'))


MENU_OFF = ('<div class="menu" role="menu" aria-label="Block menu" style="right:400px;bottom:270px;width:250px">' + menu_row('Copy command') + menu_row('Copy output') + menu_row('Copy both') +
            '<div class="msep"></div>' + menu_row('Run again', off=True) + menu_row('Run again in a new tab', off=True, planned=True) + '<div class="msep"></div>' +
            menu_row('Collapse') + menu_row('Collapse all') + '</div>')
TOAST = '<div class="toast" role="status"><span>Couldn’t do that. A thread can hold 32 terminals.</span></div>'

NEW = []  # (id, title, caption, drawer, tail) in file order


def new_frame(sid, title, cap, inner, selected, tail):
    stage = STAGE[:D0] + drawer(inner, selected) + STAGE[D1:M0] + tail + STAGE[M1:]
    assert stage.count('<div class="drawer"') == 1
    return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p>%s</section>' % (sid, title, cap, stage)


CAP_A = (
    'Planned, not built. docs/command-blocks.md lists “Run again in a new tab” as not in this version and says nothing more about it, so this frame is a proposal that Engineering 1 rules on. '
    'It is the next frame after the Run again row of block-menu: the click opens one more terminal tab the way the plus (New terminal) does (the same call, POST /api/threads/{id}/terminals with an empty body), '
    'selects it and puts focus in it, then writes the block’s command into that tab’s input with no Enter: the shell shows the line and waits, and the person presses Enter. The tab is named Terminal, '
    'the service’s default title. The line is the same line Run again writes, with the same refusals (blockText.ts rerunText: a command with a newline or control character, empty, or over 4096 characters is not written). '
    'The block stays where it was, on its own tab, unchanged: the new tab has its own blocks, which the production client draws only once that shell sends marks, so the picture shows the terminal alone. '
    'It opens in the thread’s folder, as any new terminal does, not in the folder the command ran in: a block’s cwd is a label the web never opens (docs/command-blocks.md), so a command typed after a cd can behave differently here. '
    'The shell’s own prompt in the picture is a sample. No service route is added, and the service cannot tell this from typing. Not decided here and not verified: whether the line waits until the new shell can take input '
    '(the write goes through the terminal view’s controls, which exist once the tab has mounted), and what the person sees if the shell prints its banner after the line. ' + SRC_NEW)
CAP_B = (
    'Planned, not built. When the row is off. Run again in a new tab is off in the same cases as Run again, because both need the same write (BlockCard.tsx: the command passes rerunText, the terminal takes input, and the block is not running). '
    'Here the block is running, so both rows are dimmed; Stop is under its output. The other cases: a command that is empty, over 4096 characters or holds a newline or control character (blockText.test.ts, rerunText), and a terminal that is only watched (Watch only, where the drawer gives the block no write: '
    'TerminalDrawerBody.blocks.test.tsx, “offers no Run again in Watch only”). The menu gives no reason, a dimmed row is all it shows. In none of these cases is a tab opened or a character written. '
    'Run again is built and tested (CommandBlocks.test.tsx, “run again”); the second row is not. The icon in the block’s hover row dims the same way. ' + SRC_NEW)
CAP_C = (
    'Planned, not built. When the new terminal cannot be opened, no tab appears, nothing is written, the person stays on the tab they were on and the block is untouched. The drawer says so once, in a toast that starts “Couldn’t do that.” '
    'and then gives the service’s own words (TerminalDrawerBody.tsx, `fail`, the same toast New terminal gives). The words drawn are the service’s for a thread that already holds its 32 terminals (host/terminal.rs, MAX_TERMINALS): a sample. '
    'The service can refuse the open for other reasons, for example a folder the person has not trusted (folder_untrusted) or a thread folder that is gone so the shell cannot start; the wording of those two was not read for this pass, '
    'so the toast would show whatever the service says. A thread folder that is gone is also why the new tab, unlike Run again, can fail where the block’s own tab still works. ' + SRC_NEW)

NEW.append(('block-run-new-tab', 'Terminal: Run again in a new tab', CAP_A,
            '<div class="term" style="flex:1;min-height:0"><span class="p">~/orbyn-engineering %</span> npm test' + CARET + '</div>', 'Terminal', ''))
NEW.append(('block-run-new-tab-off', 'Terminal: Run again in a new tab, when it is off', CAP_B,
            '<div class="pd-blks">' + GIT_BLOCK + RUN_BLOCK + '</div>', 'Agent', MENU_OFF))
NEW.append(('block-run-new-tab-failed', 'Terminal: Run again in a new tab, the tab could not open', CAP_C,
            '<div class="pd-blks">' + GIT_BLOCK + FAIL_BLOCK + '</div>', 'Agent', TOAST))

# ---------------------------------------------------------------- changed frames
CHANGED = {}


def edit(sid, fn):
    s = sec(eng, sid).group(0)
    new = fn(s)
    assert new != s, sid
    CHANGED[sid] = new


def set_caption(s, cap):
    m = re.search(r'<p>.*?</p>', s, re.S)
    return s[:m.start()] + '<p>' + cap + '</p>' + s[m.end():]


AKIA = 'AKIAIOSFODNN7EXAMPLE'
SECRET = 'wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY'
assert len(AKIA) == 20 and len(SECRET) == 40


def masked_rows(s):
    s = sub1(s, '<span class="pd-mask" aria-label="Hidden value">' + DOTS(12) + '</span>', '<span class="pd-mask" aria-label="Hidden value">' + DOTS(20) + '</span>')
    return sub1(s, '<span class="pd-mask" aria-label="Hidden value">' + DOTS(18) + '</span>', '<span class="pd-mask" aria-label="Hidden value">' + DOTS(40) + '</span>')


CAP_BLOCK = (
    'Planned for what is drawn on top; the dots themselves are built. Built: the service hides values that look like secrets in a block’s command, its working directory and its output before it keeps them and again before it answers, '
    'one dot for each hidden character (redactor.rs `dotted`; store test a_secret_printed_across_two_reads_is_never_stored_or_answered), so the 20-character access key is 20 dots and the 40-character secret key 40. '
    'The web draws what it receives as plain text. Copy output and Send to agent therefore carry dots, never the value, and the web holds no real value to show. The “Terminal blocks” switch in Settings › Secrets turns the mask off '
    '(Secrets.test.tsx, “turns the terminal mask off at once and back on”). If the service cannot read the rules it keeps no blocks for that terminal, and a terminal that carries a workflow run’s environment values keeps none either. '
    'Planned, not built, and marked in the picture: the grey chip around the dots, and the line “2 values hidden · AWS access key, AWS secret key” with Reveal here. The line needs a count and kinds that the service does not send '
    '(CommandBlock has no such field, and the web cannot tell a dot a program printed from a dot the mask wrote). The Settings row already says “Replaced by a grey mask.”; today the block shows dots. '
    'The hover row and the Send to agent button under a finished block are as built (Copy output, Run again, Filter output, Find in output, Collapse, More). This is W4. ' + SRC_RED)
CAP_REVEALED = (
    'Planned, and not buildable on the service as it is: it needs a decision first, so build neither Reveal here nor Hide again from this frame. Reveal here would show a block’s real values, but the service never keeps them: it redacts before it stores and again before it answers, '
    'so the web has no real value to reveal (docs/command-blocks.md, Security and Decisions 5: “a secret printed by a command is never in the list or the output”). Showing one would mean the service keeping unredacted text and a new Person-class read, which reverses that rule; '
    'Engineering and security decide that, not this frame. If it were decided, this is what the picture proposes: real values with a dashed outline so they stay recognisable as secrets; local to this one block; Copy output and Send to agent still carry the masked text, '
    'which would need the web to keep both texts; hides again after 2 minutes, when the person leaves the thread or the tab, or at Hide again. The example keys are the public AWS documentation values, in full. ' + SRC_RED)
CAP_CHIP = (
    'Planned for the “2 hidden” mark and its hover text. The chip is built: Send to agent sits under a finished block (BlockCard.tsx) and adds a terminal chip to the message, and sends nothing '
    '(CommandBlocks.test.tsx, “adds the block to the message as a chip naming the command, its exit and its lines, and sends nothing”). The chip is named in the app’s words: the command, “lines 1–4” and “exit 0” (composerContext.ts `chipLabel`), with Copy and Remove. '
    'It carries the block’s output as the service answered it, so a hidden value is already dots, and the agent reads the same dots. It does not get the label “[hidden: …]” that typed or attached text gets, because that label comes from the message path (redaction README). '
    'The mark is not built: the service sends no count of hidden values, and the web cannot count dots reliably, so it needs a field on the block first. A value reaches a chip only if it was not hidden in the block, for example after the person turned that format off in '
    'Settings › Secrets, a visible, deliberate step. ' + SRC_RED)


def f_block(s):
    s = masked_rows(s)
    s = sub1(s, HOVER_OLD, HOVER_NEW)
    s = sub1(s, '<span class="end"><span class="ghost sm">' + svg('i-eye') + 'Reveal here</span></span></div>',
             '<span class="end">' + PLANNED + '<span class="ghost sm">' + svg('i-eye') + 'Reveal here</span></span></div>' + SEND)
    return set_caption(s, CAP_BLOCK)


def f_revealed(s):
    s = sub1(s, '<span class="pd-mask rev">wJalrXUtnFEMI/K7MDENG/bPxRfiCY</span>', '<span class="pd-mask rev">' + SECRET + '</span>')
    s = sub1(s, HOVER_OLD, HOVER_NEW)
    s = sub1(s, '<span class="end"><span class="ghost sm">' + svg('i-shield') + 'Hide again</span></span></div>',
             '<span class="end">' + PLANNED + '<span class="ghost sm">' + svg('i-shield') + 'Hide again</span></span></div>' + SEND)
    return set_caption(s, CAP_REVEALED)


def f_chip(s):
    s = masked_rows(s)
    s = sub1(s, HOVER_OLD, HOVER_NEW)
    s = sub1(s, '<span class="end"><span class="ghost sm">' + svg('i-eye') + 'Reveal here</span></span></div>',
             '<span class="end">' + PLANNED + '<span class="ghost sm">' + svg('i-eye') + 'Reveal here</span></span></div>' + SEND)
    s = sub1(s, '<b>npm run deploy · exit 0 · 4 lines</b>', '<b>npm run deploy lines 1–4 · exit 0</b>')
    s = sub1(s, '2 hidden</span><span class="pd-x" role="button" aria-label="Remove">',
             '2 hidden</span><span style="font-size:12px;color:var(--t2)">Copy</span><span class="pd-x" role="button" aria-label="Remove terminal chip">')
    s = sub1(s, '</span></span></div><span class="phd">Ask anything.', '</span></span>' + PLANNED + '</div><span class="phd">Ask anything.')
    s = sub1(s, '<b style="font-weight:500;color:var(--t1)">2 values hidden</b><br>They were replaced with a label such as [hidden: AWS secret key] before the agent reads this.',
             '<b style="font-weight:500;color:var(--t1)">2 hidden</b><br>They were hidden as dots in the block, so the agent reads the same dots.')
    s = sub1(s, '<div class="pd-tip" style="left:40px;top:312px">', '<div class="pd-tip" style="left:296px;top:362px">')
    return set_caption(s, CAP_CHIP)


def f_pattern_add(s):
    return sub1(s, 'STRIPE_KEY=<span class="pd-mask">' + DOTS(24) + '</span>', 'STRIPE_KEY=<span class="pd-mask">' + DOTS(32) + '</span>')


def f_menu(s):
    old = 'it is web only and needs no service route.'
    return sub1(s, old, old + ' The result, the rows when it is off and the refusal are drawn in block-run-new-tab, block-run-new-tab-off and block-run-new-tab-failed.')


edit('redact-block', f_block)
edit('redact-revealed', f_revealed)
edit('redact-chip', f_chip)
edit('redact-pattern-add', f_pattern_add)
edit('block-menu', f_menu)
# the match in redact-pattern-add: "sk_live_" (8) plus 24 characters
assert len('sk_live_') + 24 == 32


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


def toc_of(text):
    return re.search(r'<nav class="toc"[^>]*>.*?</nav>', text, re.S)


def outside(text, marks=()):
    t = re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S)
    t = re.sub(r'<nav class="toc"[^>]*>.*?</nav>', '', t, flags=re.S)
    for m in marks:
        t = t.replace(m, '')
    return re.sub(r'\s+', '', t)


MARK = '<!-- pass 201: Run again in a new tab frames; redaction frames re-judged; ' + PIN + ' -->'
out = eng
for sid, s in CHANGED.items():
    m = sec(out, sid)
    out = out[:m.start()] + s + out[m.end():]
# the new frames go right after block-actions, in order
anchor = sec(out, 'block-actions')
fresh = ''.join(new_frame(i, t, c, d, sel, tail) for i, t, c, d, sel, tail in NEW)
out = out[:anchor.end()] + '\n' + MARK + '\n' + fresh + out[anchor.end():]
# the TOC: three links right after block-actions
toc = toc_of(out)
link = '<a href="#block-actions">Terminal: block actions</a>'
assert toc.group(0).count(link) == 1
toc_new = toc.group(0).replace(link, link + ''.join('<a href="#%s">%s</a>' % (i, t) for i, t, *_ in NEW))
out = out[:toc.start()] + toc_new + out[toc.end():]

check_balance(out)
b0, b1 = sections(eng), sections(out)
new_ids = [n[0] for n in NEW]
assert [i for i in b1 if i not in new_ids] == list(b0), 'ids of existing sections or their order changed'
assert list(b1)[list(b1).index('block-actions') + 1:list(b1).index('block-actions') + 1 + len(new_ids)] == new_ids, 'new frames are not right after block-actions'
changed = [i for i in b0 if b1[i] != b0[i]]
assert sorted(changed) == sorted(CHANGED), (changed, sorted(CHANGED))
assert outside(eng) == outside(out, (MARK,)), 'bytes outside the sections and the TOC changed'
assert toc_of(eng).group(0) == toc_of(out).group(0).replace(''.join('<a href="#%s">%s</a>' % (i, t) for i, t, *_ in NEW), ''), 'the TOC changed beyond the three links'
assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', eng)) + 3
for i in new_ids:
    s = b1[i]
    assert s.count('class="sbb-label">Planned</span>') == 1 and 'Beta</span>' not in s
    assert s.count('<div class="drawer"') == 1 and s.count('aria-label="Run again in a new tab"') == 0
assert '<span class="ptab on">' + svg('i-term') + '<span>Terminal</span>' in b1['block-run-new-tab'] and '<span class="ptab on">' + svg('i-term') + '<span>Agent</span>' not in b1['block-run-new-tab'] and 'npm test' in b1['block-run-new-tab']
assert b1['block-run-new-tab-off'].count('class="mi dis"') == 2 and 'Running' in b1['block-run-new-tab-off']
assert b1['block-run-new-tab-failed'].count('Couldn’t do that. A thread can hold 32 terminals.') == 1
for i in ('redact-block', 'redact-revealed', 'redact-chip'):
    s = b1[i]
    assert s.count('aria-label="Filter output"') == 1 and s.count('aria-label="Find in output"') == 1 and s.count('Send to agent</span>') >= 1
    assert s.count('class="st planned"') >= 1
for i in ('redact-block', 'redact-chip'):
    assert [len(r) for r in re.findall(r'aria-label="Hidden value">(\u2022+)<', b1[i])] == [20, 40], i
assert b1['redact-chip'].count('npm run deploy lines 1–4 · exit 0') == 1 and '[hidden: AWS secret key]' not in b1['redact-chip']
assert SECRET in b1['redact-revealed'] and AKIA in b1['redact-revealed']
assert [len(r) for r in re.findall(r'class="pd-mask">(\u2022+)<', b1['redact-pattern-add'])] == [32]
assert PIN in b1['redact-block'] and PIN in b1['redact-revealed'] and PIN in b1['redact-chip'] and PIN in b1['block-run-new-tab']

open(OUT or P_ENG, 'w', encoding='utf-8').write(out)
print('engineer-designs -> %s (%d bytes) | changed: %s | new: %s' % (OUT or P_ENG, len(out), ', '.join(changed), ', '.join(new_ids)))
