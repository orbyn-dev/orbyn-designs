"""Part D: command blocks (block-*) and secret redaction in blocks, chips and the ledger (redact-*). build(B, s) -> list of (id, nav label, html)."""
import re
from parity_d_lib import *  # noqa: F401,F403

TL = thread(
    you('Why does the redirect test fail?'),
    steps(step('i-eye', 'Read 4 files'), step('i-edit', 'Edited <span class="mono" style="font-size:11.5px">auth/redirect.ts</span>'),),
    say('I changed the redirect to use <code>next</code> when it points inside the app. One end-to-end test still expects the old page; I have not changed it yet.'))

PROMPT = '~/orbyn-engineering (fix/login) $'
OUT_STATUS = '<span class="p">On branch fix/login</span>\n<span class="p">Changes not staged for commit:</span>\n  modified:   auth/redirect.ts\n  modified:   auth/redirect.test.ts'
OUT_TEST = (' <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n'
            ' <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n   <span class="er">Expected "/settings", received "/home"</span>\n\n'
            ' Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)')


def acts(on=(), n=6, hover=True):
    items = [('i-copy', 'Copy output'), ('i-refresh', 'Run again'), ('i-sliders', 'Filter output'), ('i-search', 'Find in output'), ('i-down', 'Collapse'), ('i-more', 'More')]
    items = items[:n - 1] + [items[-1]] if n < 6 else items
    return '<span class="pd-bacts" role="toolbar" aria-label="Block actions">%s</span>' % ''.join(icb(i, l, l in on) for i, l in items)


def block(cmd, out='', meta='', state='ok', hover=False, collapsed=False, footer='', sel=False, on=(), narrow=False, tail=''):
    """state: ok | fail | run."""
    mk = {'ok': '<span class="pd-mk">%s</span>' % ic('i-check', 'ic xs'),
          'fail': '<span class="pd-mk er">%s</span>' % ic('i-x', 'ic xs'),
          'run': '<span class="pd-mk"><i class="spin" aria-label="Running"></i></span>'}[state]
    cls = 'pd-blk' + (' pd-fail' if state == 'fail' else '') + (' pd-on' if sel else '')
    m = '<span class="pd-meta%s">%s</span>' % (' er' if state == 'fail' else '', meta)
    a = ''
    if hover or on:
        a = acts(on, 3 if narrow else 6)
    elif collapsed:
        a = '<span class="pd-bacts">%s</span>' % icb('i-right', 'Expand')
    h = '<div class="pd-bh">%s<span class="pd-cmd">%s</span>%s%s</div>' % (mk, cmd, m, a)
    body = '' if collapsed else ('<div class="pd-out">%s</div>' % out if out else '')
    return '<div class="%s" role="group" aria-label="Command %s">%s%s%s%s</div>' % (cls, cmd, h, body, tail, '' if collapsed else footer)


def fail_footer(crew=True):
    f = '<div class="pd-bf"><span class="ghost sm">%sSend to agent</span>' % ic('i-chat')
    if crew:
        f += '<span class="ghost sm">%sAsk Crew to fix</span>' % ic('i-users')
    return f + '<span class="t3" style="margin-left:auto">Exit code 1</span></div>'


def prompt(dis=False, text=''):
    return '<div class="pd-prompt%s"><span class="p">%s</span>%s%s</div>' % (' dis' if dis else '', PROMPT, esc(text), '' if dis else caret())


def dtabs(names=('zsh', 'dev'), on=0):
    h = '<div class="ptabs btabs" style="border-bottom:1px solid var(--line)">'
    for i, n in enumerate(names):
        h += ('<span class="ptab%s">%s<span>%s</span><span class="icb" style="width:18px;height:18px" role="button" aria-label="Close %s">%s</span></span>'
              % (' on' if i == on else '', ic('i-term'), n, n, ic('i-x', 'ic xs')))
    h += '<span class="padd" role="button" aria-label="New terminal" title="New terminal">%s</span>' % ic('i-plus')
    h += ('<span class="end"><span class="icb" role="button" aria-label="Maximise terminal" title="Maximise terminal">%s</span>'
          '<span class="icb" role="button" aria-label="Collapse terminal" title="Collapse terminal">%s</span></span></div>' % (ic('i-max'), ic('i-down')))
    return h


def drawer(inner, h=450, names=('zsh', 'dev'), on=0, extra=''):
    return '<div class="drawer" style="height:%dpx;position:relative">%s%s%s</div>' % (h, dtabs(names, on), inner, extra)


def blks(*bs):
    return '<div class="pd-blks">%s</div>' % ''.join(bs)


def narrowize(t, width=640, height=700):
    t = t.replace('<div class="app uni has-side">', '<div class="app uni has-side collapsed" style="width:%dpx;height:%dpx">' % (width, height), 1)
    t = t.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"', 1)
    a = t.index('<aside class="side')
    b = t.index('</aside>', a) + 8
    t = t[:a] + t[b:]
    t = re.sub(r'<div class="ebody" style="grid-template-columns:\d+px minmax\(0,1fr\)">', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">', t, count=1)
    t = re.sub(r'<aside class="panel"( style="([^"]*)")?>', lambda m: '<aside class="panel" style="%spadding-top:44px">' % ((m.group(2) + ';') if m.group(2) else ''), t, count=1)
    return t


def composer_with(B, chips='', text=None):
    c = B.ecomp
    if chips:
        c = c.replace('<span class="phd">', '<div class="pd-chips">%s</div><span class="phd">' % chips, 1)
    if text is not None:
        c = c.replace('<span class="phd">Ask anything, @ to add files, / for commands</span>', '<span class="txt">%s</span>' % text, 1)
    return c


def dlg(title, body, acts_html, w=440, sub=''):
    return '<div class="scrim"><div class="dlg" role="dialog" aria-label="%s" style="width:%dpx"><h4>%s</h4>%s%s<div class="acts">%s</div></div></div>' % (
        title, w, title, ('<p>%s</p>' % sub) if sub else '', body, acts_html)


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    SIDE = left_bar(project_tree('', False, True))
    CHG = panel(strip([('Changes', 'i-diff'), ('Browser', 'i-globe')], 'Changes'), body_changes(), phd('Changes'))

    def F(sid, title, desc, drw, overlay='', ecomp_extra=None, comp=None, narrow=False, panel_html='', tl=TL, width=None, height=None):
        ph = ph_variant(B.ph, False, bool(panel_html))
        if narrow:
            ph = re.sub(r'<span class="sub">.*?</span></span>', '', ph, count=1, flags=re.S)
        ec = (comp if comp is not None else B.ecomp) + drw
        t = frame(B, sid, title, desc, SIDE, panel_html, overlay, ph=ph, tl=tl, ecomp=ec, width=width, height=(None if narrow else (height or 860)))
        return narrowize(t, 640, 860) if narrow else t

    b_status = block('git status', OUT_STATUS, 'exit 0 · 0.1 s', 'ok')
    b_test_hover = block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', hover=True, footer=fail_footer())

    # ----------------------------------------------------------------- W1 command blocks
    add('block-default', 'Terminal blocks', F(
        'block-default', 'Terminal: command blocks',
        'The terminal drawer groups output per command. Each block has the command, an exit status mark, the exit code and how long it took (the service marks a command’s start and end, so both are exact). A failed block gets a red bar on its left edge and nothing else turns red. '
        'The block under the pointer shows its actions: Copy output, Run again, Filter, Find, Collapse and More. A failed block also offers Send to agent (adds the output to the composer as a context chip) and, in a thread that has a crew, Ask Crew to fix (opens a brief). '
        'The prompt stays at the bottom. This is W1 in the Warp list; the blocks are Orbyn’s own design.',
        drawer(blks(b_status, b_test_hover) + prompt()), panel_html=CHG))

    b_run = block('npm run dev', ' VITE v5.4.2  ready in 412 ms\n\n  ➜  Local:   http://localhost:5173/\n  ➜  press h + enter to show help\n 14:02:11 [vite] page reload auth/redirect.ts', '0:42', 'run', hover=False,
                  tail='<div class="pd-bf"><span class="ghost sm">%sStop</span><span class="t3">Ctrl-C</span></div>' % ic('i-stop'))
    add('block-running', 'Terminal blocks: running', F(
        'block-running', 'Terminal: a command that is running',
        'A running block shows a spinner in place of the status mark and a live elapsed time where the exit code will go. Stop (the same as Ctrl-C) sits under the output. The block stays open while the command runs, and output keeps arriving into it. '
        'The prompt is disabled with the reason, because a command is using the shell; a second terminal tab starts a new shell. The service reports no exit code until the command ends.',
        drawer(blks(b_status, b_run) + prompt(dis=True, text=' waiting for npm run dev'), names=('zsh', 'dev'), on=0), panel_html=CHG))

    add('block-failed', 'Terminal blocks: a failed command', F(
        'block-failed', 'Terminal: a failed command',
        'A failed command keeps its block open. Send to agent adds the whole block (command, exit code and output, with secrets hidden) to the composer as a context chip, so the agent reads exactly what the person saw. Ask Crew to fix opens a brief that carries the block as evidence. '
        'Both buttons are on the block, not in a menu, because they are the likely next step. Outside a crew thread, Send to agent shows alone.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', footer=fail_footer())) + prompt()), panel_html=CHG))

    # block actions hover
    add('block-actions', 'Terminal blocks: actions', F(
        'block-actions', 'Terminal: block actions',
        'The actions on a block, in the order people reach for them: Copy output, Run again, Filter, Find, Collapse and More. They show when the pointer is over the block or when the block has keyboard focus (Tab moves between blocks, Enter toggles collapse, ⌘C copies the output of the focused block). '
        'Every icon has a name and a tooltip. Filter and Find are pressed here to show their state; each opens a bar under the header (next frames). A selected block has a 1.5 px ring.',
        drawer(blks(b_status, block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', hover=True, on=('Filter output',), sel=True, footer=fail_footer())) + prompt()), panel_html=CHG))

    # menu
    bmenu = menu([('i-copy', 'Copy command', '', ''), ('i-copy', 'Copy output', '', '⌘C'), ('i-copy', 'Copy command and output', '', ''), '-',
                  ('i-refresh', 'Run again', '', '⌘R'), ('i-term', 'Run again in a new tab', '', ''), '-', ('i-down', 'Collapse all blocks', '', ''), ('i-trash', 'Clear all blocks', '', '')],
                 'right:400px;bottom:282px;width:250px', 'Block menu')
    add('block-menu', 'Terminal blocks: more menu', F(
        'block-menu', 'Terminal: block menu',
        'More holds the rarer actions. Copy command, Copy output and Copy both; Run again in the same tab or a new one; Collapse all; Clear all blocks, which clears the drawer’s history for this tab (the shell’s own history is not touched). Clear all asks nothing because the shell keeps its history.',
        drawer(blks(b_status, block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', hover=True, on=('More',), sel=True, footer=fail_footer())) + prompt()), overlay=bmenu, panel_html=CHG))

    # filter
    filt_out = ' <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n   <span class="er">Expected "/settings", received "/home"</span>'
    bar_f = ('<div class="pd-bar2">%s<span class="pd-in">%s<span>fail</span>%s</span><span>2 of 7 lines</span><span class="ghost sm">Show all</span></div>'
             % (ic('i-sliders'), '', caret()))
    add('block-filter', 'Terminal blocks: filter', F(
        'block-filter', 'Terminal: filter a block’s output',
        'Filter keeps the lines that contain the text and says how many of the block’s lines remain (2 of 7). The block’s own line numbers are not shown, so nothing implies a gap in the output. Show all clears the filter; Esc does too. The filter applies to this block and is not kept when the block is collapsed.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'),
                    '<div class="pd-blk pd-fail"><div class="pd-bh"><span class="pd-mk er">%s</span><span class="pd-cmd">npm test</span><span class="pd-meta er">exit 1 · 4.2 s</span>%s</div>%s<div class="pd-out">%s</div></div>'
                    % (ic('i-x', 'ic xs'), acts(('Filter output',)), bar_f, filt_out)) + prompt()), panel_html=CHG))

    find_out = (' <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n'
                ' <span class="er">✗</span> e2e/login.spec.ts › returns to the page after <span class="pd-m cur">sign-in</span>\n   <span class="er">Expected "/settings", received "/home"</span>\n\n'
                ' Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)')
    bar_s = ('<div class="pd-bar2">%s<span class="pd-in"><span>sign-in</span>%s</span><span>1 of 1</span>%s%s%s</div>'
             % (ic('i-search'), caret(), icb('i-up', 'Previous match'), icb('i-down', 'Next match'), icb('i-x', 'Close find')))
    add('block-find', 'Terminal blocks: find', F(
        'block-find', 'Terminal: find in a block',
        'Find marks every match in the block, with the current one filled. The count, previous and next sit on the bar, ↵ goes to the next match and ⇧↵ to the previous one. When there is no match the bar says No matches and the field keeps the text. ⌘F finds in the focused block; when no block is focused it finds across all blocks and the bar says so.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'),
                    '<div class="pd-blk pd-fail"><div class="pd-bh"><span class="pd-mk er">%s</span><span class="pd-cmd">npm test</span><span class="pd-meta er">exit 1 · 4.2 s</span>%s</div>%s<div class="pd-out">%s</div></div>'
                    % (ic('i-x', 'ic xs'), acts(('Find in output',)), bar_s, find_out)) + prompt()), panel_html=CHG))

    # collapsed list
    cl = [block(c, '', m, st, collapsed=True) for c, m, st in (
        ('git status', 'exit 0 · 0.1 s', 'ok'), ('npm install', 'exit 0 · 3.1 s', 'ok'), ('npm run build', 'exit 0 · 8.4 s', 'ok'),
        ('npm test', 'exit 1 · 4.2 s', 'fail'), ('git diff --stat', 'exit 0 · 0.1 s', 'ok'), ('npm test auth', 'exit 0 · 1.8 s', 'ok'))]
    add('block-collapsed', 'Terminal blocks: collapsed', F(
        'block-collapsed', 'Terminal: collapsed blocks',
        'A collapsed block is one line: the status mark, the command, the exit code and the time. A failed one keeps its red bar, so a failure is easy to find in a long history. Collapse all (in More) folds every block; the newest block stays open when a command starts.',
        drawer(blks(*cl) + prompt()), panel_html=CHG))

    # long output
    long_out = ''.join(' <span class="p" style="color:var(--t3)">%s</span> compiled src/%s.ts\n' % ('14:0%d' % (i % 10), n) for i, n in enumerate(('auth/redirect', 'auth/session', 'auth/paths', 'web/Login', 'web/Home', 'web/Settings')))
    b_long = ('<div class="pd-blk"><div class="pd-bh"><span class="pd-mk">%s</span><span class="pd-cmd">npm run build</span><span class="pd-meta">exit 0 · 38.6 s</span>%s</div>'
              '<div class="pd-fade"><div class="pd-out">%s</div></div><div class="pd-more">%s<span>Showing the last 6 of 1,248 lines</span><span class="ghost sm" style="margin-left:auto">Show all 1,248 lines</span><span class="ghost sm">Copy all</span></div></div>'
              % (ic('i-check', 'ic xs'), acts(), long_out.rstrip('\n'), ic('i-info')))
    add('block-long', 'Terminal blocks: long output', F(
        'block-long', 'Terminal: long output',
        'A block shows its last lines and says how many there are. Show all expands it in place; Copy all copies the whole output, not just what is visible, and never sends it anywhere. The drawer keeps the most recent output of each block; the line “Showing the last 6 of 1,248 lines” is honest about what is kept. '
        'Output past the kept limit is dropped from the top and the line then says how many lines were dropped.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), b_long) + prompt()), panel_html=CHG))

    # full-screen program
    fs = ('<div class="pd-bar2">%s<span><b style="font-weight:500;color:var(--t1)">Full-screen program running</b> · vim notes.md</span><span style="margin-left:auto">Blocks resume when it exits</span></div>'
          '<div class="pd-full"><span class="pd-t">1</span>  # Login redirect\n<span class="pd-t">2</span>  \n<span class="pd-t">3</span>  - next must point inside the app\n<span class="pd-t">4</span>  - // paths are not allowed\n<span class="pd-t">5</span>  %s\n'
          '<span class="pd-t">~</span>\n<span class="pd-t">~</span>\n<span class="pd-t">~</span>\n<span class="pd-t">-- INSERT --                                              5,3</span></div>' % (ic('i-term'), caret()))
    add('block-fullscreen', 'Terminal blocks: a full-screen program', F(
        'block-fullscreen', 'Terminal: a full-screen program',
        'Programs that take over the screen (editors, pagers, top) cannot be split into blocks. The drawer says so, shows the program as it is, and gives it the keyboard. When the program exits the blocks come back with one block for the program (its command, exit code and time), and its screen output is not kept. '
        'Orbyn tells such a program apart by the terminal’s alternate screen, so it is not a guess about the command’s name.',
        drawer('<div style="display:flex;flex-direction:column;flex:1;min-height:0">%s</div>' % fs), panel_html=CHG))

    # empty
    add('block-empty', 'Terminal blocks: empty', F(
        'block-empty', 'Terminal: no commands yet',
        'A new terminal tab has no blocks. It says what blocks are in one sentence and shows just the prompt. Running a command creates its block.',
        drawer('<div class="pd-blks"><div class="pd-empty">%s<b>Commands you run appear here as blocks</b><span>Each block has the command’s exit code and how long it took, and can be copied, run again or sent to the agent.</span></div></div>' % ic('i-term', 'ic big') + prompt(), h=330), panel_html=CHG))

    # send chip
    chip1 = ('<span class="pd-chip">%s<b>npm test · exit 1 · 7 lines</b><span class="pd-x" role="button" aria-label="Remove">%s</span></span>' % (ic('i-term', 'ic xs'), ic('i-x', 'ic xs')))
    add('block-send-chip', 'Terminal blocks: sent to the agent', F(
        'block-send-chip', 'Terminal: send a block to the agent',
        'Send to agent adds the block to the composer as a context chip: the command, its exit code and its output as one item. The chip names the command, the exit code and how many lines it carries, and can be removed before sending. The text field stays empty for the person’s own words. '
        'Secrets in the block are replaced before anything leaves the machine (see the redaction frames). Nothing is sent until the person sends the message.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', sel=True, footer=fail_footer())) + prompt()),
        comp=composer_with(B, chip1), panel_html=CHG))

    # ask crew to fix
    body_crew = ('<div class="pd-fld" style="gap:8px"><span>Brief for the crew</span><div class="tin" style="height:auto;min-height:56px;white-space:normal;align-items:flex-start;padding:8px 10px">Fix the failing end-to-end test e2e/login.spec.ts: it expects /settings after sign-in but gets /home.</div></div>'
                 '<div class="pd-fld"><span>Evidence</span><span class="pd-chip">%s<b>npm test · exit 1 · 7 lines</b></span></div>'
                 '<div class="pd-grid2"><div class="pd-fld"><span>Profile</span><span class="sel" style="width:100%%;justify-content:space-between">Careful%s</span></div>'
                 '<div class="pd-fld"><span>Engine picked by the router</span><span class="t2" style="font-size:12.5px;height:28px;display:flex;align-items:center">Decided when the brief is sent</span></div></div>'
                 % (ic('i-term', 'ic xs'), ic('i-down')))
    add('block-ask-crew', 'Terminal blocks: Ask Crew to fix', F(
        'block-ask-crew', 'Terminal: Ask Crew to fix',
        'Ask Crew to fix opens a brief already filled in from the block: a one-line summary from the failing test’s name and message, the block attached as evidence (with secrets hidden) and the execution profile for the work. The person edits the text, picks a profile, and sends the brief; the router chooses the engine (a route card shows why). '
        'The brief goes to the crew’s Taskboard as a Queued card. This is a Preview feature, like Crew. It is not shown in a thread without a crew.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', sel=True, footer=fail_footer())) + prompt()),
        overlay=dlg('Ask Crew to fix', body_crew, '<span class="ghost">Cancel</span><span class="btn">Send brief</span>', w=460,
                    sub='The crew works on this in its own worktree and proves the fix with checks.'), panel_html=CHG))

    # narrow
    add('block-narrow', 'Terminal blocks: narrow window', F(
        'block-narrow', 'Terminal: blocks in a narrow window',
        'In a narrow window the block’s actions fold into Copy output and More, and the meta line keeps the exit code and the time. Send to agent stays on a failed block; Ask Crew to fix moves into More. The command is cut with an ellipsis, never wrapped.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', hover=True, narrow=True,
                                                                                  footer='<div class="pd-bf"><span class="ghost sm">%sSend to agent</span></div>' % ic('i-chat'))) + prompt()), narrow=True))

    # ----------------------------------------------------------------- W4 redaction in blocks
    M1 = '<span class="pd-mask" aria-label="Hidden value">••••••••••••••••••</span>'
    M2 = '<span class="pd-mask" aria-label="Hidden value">••••••••••••</span>'
    red_out = (' Deploying to staging…\n AWS_ACCESS_KEY_ID=%s\n AWS_SECRET_ACCESS_KEY=%s\n <span class="ok">✓</span> uploaded 14 files (2.1 MB)' % (M2, M1))
    red_foot = ('<div class="pd-rb">%s<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b> · AWS access key, AWS secret key</span><span class="end"><span class="ghost sm">%sReveal here</span></span></div>'
                % (ic('i-shield'), ic('i-eye')))
    b_red = ('<div class="pd-blk"><div class="pd-bh"><span class="pd-mk">%s</span><span class="pd-cmd">npm run deploy</span><span class="pd-meta">exit 0 · 9.7 s</span>%s</div><div class="pd-out">%s</div>%s</div>'
             % (ic('i-check', 'ic xs'), acts(), red_out, red_foot))
    add('redact-block', 'Secrets: hidden in a block', F(
        'redact-block', 'Secrets: hidden in a block',
        'Values that look like secrets are replaced in the block by a grey mask the moment the output arrives: known key formats (AWS keys, GitHub and Slack tokens, private keys, JWTs, environment values named like API_KEY) and the person’s own patterns. '
        'A line under the output says how many values are hidden and which kinds. Copy output copies the masked text. Hidden values are never written to the thread, the Crew ledger or anything an agent reads. Reveal here shows them on this screen only (next frame). This is W4.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), b_red) + prompt()), panel_html=CHG))

    rev_out = (' Deploying to staging…\n AWS_ACCESS_KEY_ID=<span class="pd-mask rev">AKIAIOSFODNN7EXAMPLE</span>\n AWS_SECRET_ACCESS_KEY=<span class="pd-mask rev">wJalrXUtnFEMI/K7MDENG/bPxRfiCY</span>\n <span class="ok">✓</span> uploaded 14 files (2.1 MB)')
    rev_foot = ('<div class="pd-rb">%s<span><b style="font-weight:500;color:var(--t1)">Shown on this screen only.</b> It is not sent to any engine and not written to the ledger.</span><span class="end"><span class="ghost sm">%sHide again</span></span></div>'
                % (ic('i-eye'), ic('i-shield')))
    b_rev = ('<div class="pd-blk pd-on"><div class="pd-bh"><span class="pd-mk">%s</span><span class="pd-cmd">npm run deploy</span><span class="pd-meta">exit 0 · 9.7 s</span>%s</div><div class="pd-out">%s</div>%s</div>'
             % (ic('i-check', 'ic xs'), acts(), rev_out, rev_foot))
    add('redact-revealed', 'Secrets: revealed here', F(
        'redact-revealed', 'Secrets: revealed on this screen',
        'Reveal here shows the real values in this one block, with a dashed outline so they stay recognisable as secrets, and says plainly where they are and are not. Revealing is local: the masked text is what Send to agent, Copy output and Ask Crew to fix use, and what is written anywhere else. '
        'The block hides its values again when the person presses Hide again, when the thread is closed, or after two minutes. The example keys are the public AWS documentation values.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), b_rev) + prompt()), panel_html=CHG))

    chip_r = ('<span class="pd-chip">%s<b>npm run deploy · exit 0 · 4 lines</b><span class="st" style="height:18px;padding:0 7px;font-size:11px">%s2 hidden</span><span class="pd-x" role="button" aria-label="Remove">%s</span></span>'
              % (ic('i-term', 'ic xs'), ic('i-shield', 'ic xs'), ic('i-x', 'ic xs')))
    tip = ('<div class="pd-tip" style="left:40px;top:312px"><b style="font-weight:500;color:var(--t1)">2 values hidden</b><br>They were replaced with a label such as [hidden: AWS secret key] before the agent reads this. The real values stay on this computer.</div>')
    add('redact-chip', 'Secrets: hidden in a context chip', F(
        'redact-chip', 'Secrets: a context chip with hidden values',
        'A context chip that carries hidden values says so with a small “2 hidden” mark; hovering or focusing it explains that the agent reads a label in place of each value. The chip’s preview shows the masked text. '
        'There is no way to attach a hidden value to a message from the chip: the person can turn a pattern off in Settings › Secrets, which is a visible, deliberate step.',
        drawer(blks(b_status.replace('class="pd-blk"', 'class="pd-blk pd-dim"'), b_red.replace('<div class="pd-blk">', '<div class="pd-blk pd-on">', 1)) + prompt()),
        comp=composer_with(B, chip_r), overlay=tip, panel_html=CHG))

    # ledger
    led = ('<div class="pd-list" style="padding:8px 12px">'
           '<div class="pd-li"><span class="mono">14:02 · Codex · worker</span><span>Ran <span class="mono">npm run deploy</span> with <span class="mono">AWS_SECRET_ACCESS_KEY=</span><span class="pd-mask">••••••••</span></span><span class="t3" style="font-size:12px">Exit 0 · 9.7 s · 1 value hidden</span></div>'
           '<div class="pd-li"><span class="mono">14:05 · Claude Code · lead</span><span>Brief sent: fix the deploy script’s retry, evidence <span class="mono">block 14:02</span></span><span class="t3" style="font-size:12px">Nothing hidden</span></div>'
           '<div class="pd-li"><span class="mono">14:09 · Codex · worker</span><span>Wrote <span class="mono">.env.staging</span> <span class="pd-mask">••••••••••</span></span><span class="t3" style="font-size:12px">1 value hidden · stopped by the rule “no secrets in any object”</span></div></div>')
    pled = panel(strip([('Changes', 'i-diff'), ('Activity', 'i-activity')], 'Activity'), led, phd('Activity', '<span class="t3" style="margin-left:8px">Crew ledger</span>'))
    add('redact-ledger', 'Secrets: hidden in the Crew ledger', F(
        'redact-ledger', 'Secrets: hidden in the Crew ledger',
        'The Crew ledger records what the crew did. It never holds a secret: a value is masked before an entry is written, the entry says how many values were hidden, and a write that would store one is stopped by Crew’s rule “no secrets in any object”. '
        'The masked entries look the same wherever the ledger is shown. Shown here as ledger rows in the Activity tab; Crew Designs’ report and Flow pages use the same mask.',
        '', panel_html=pled))

    return out
