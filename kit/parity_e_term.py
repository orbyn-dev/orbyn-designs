"""Part E: smart terminal input (input-*, W2) and plain English in the terminal (english-*, W3). build(B, s) -> list of (id, nav label, html)."""
from parity_e_lib import *  # noqa: F401,F403

ENG = 'Claude Code'
SENT = 'list the files that changed since main'
TL_Q = thread(
    you('Why does the redirect test fail?'),
    steps(step('i-eye', 'Read 4 files'), step('i-edit', 'Edited <span class="mono" style="font-size:11.5px">auth/redirect.ts</span>'),),
    say('I changed the redirect to use <code>next</code> when it points inside the app. One end-to-end test still expects the old page; I have not changed it yet.'))
TL_SENT = thread(
    you(SENT),
    steps(step('i-git', 'Reading the branch history')))
TL_SHORT = thread(
    you('Why does the redirect test fail?'),
    say('One end-to-end test still expects the old page after sign-in.'))


def blocks_above(n=2):
    bs = [block('git status', '', 'exit 0 · 0.1 s', 'ok', collapsed=True)]
    if n > 1:
        bs.append(b_fail())
    return blks(*bs)


def hints(*ks):
    return in_foot(*[key(k, l) for k, l in ks])


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    F0, SIDE, CHG = make_F(B)

    def F(*a, **k):
        k.setdefault('tl', TL_SHORT)
        return F0(*a, **k)
    SH_HEAD = in_head('Shell', right='zsh · fix/login')

    def DR(inner, h=520, extra=''):
        return drawer(inner, h=h, extra=extra)

    # ----------------------------------------------------------------- W2 smart input
    ghost = '<span class="pe-ghost">gin</span>'
    line1 = sh('git push origin fix/lo') + caret() + ghost
    add('input-single', 'Terminal input: one line', F(
        'input-single', 'Terminal input: one line',
        'The input is a real editor, not a bare shell line. It has a cursor and selection, moves by word with ⌥← and ⌥→, and colours the line as it is typed: the command, its flags, strings and variables. '
        'A grey suggestion from this shell’s history follows the cursor (→ accepts it, Esc drops it). The key hints under the line change with what the editor can do next. ↵ sends the line to the shell, and the shell stays the only thing that runs it. '
        'The Shell / Ask engine switch above the line is part of the editor (see the plain-English frames). This is W2.',
        DR(blocks_above() + pe_input(SH_HEAD, in_body([line1]), hints(('↵', 'Run'), ('⇧↵', 'New line'), ('→', 'Accept suggestion'), ('⇥', 'Complete'), ('⌃R', 'History')))),
        panel_html=CHG))

    # ---- multi-line with selection
    ml = [sh('git commit -m "Keep next inside the app'),
          '<span class="pe-st">so <span class="pe-sl">//evil.com goes to / and</span> paths inside still work</span>',
          '<span class="pe-st">Closes #214"</span>' + caret()]
    add('input-multiline', 'Terminal input: several lines', F(
        'input-multiline', 'Terminal input: several lines',
        'While a quote or a trailing backslash is open, ↵ adds a line instead of running; ⇧↵ always adds a line. Continuation lines carry a quiet “>” and the editor grows up to eight lines, then scrolls. '
        'Selection works across lines (here a phrase is selected: ⌘C copies it, typing replaces it). The line count sits at the right of the head. Here the quote is closed on the last line, so ↵ runs all three lines as one command. Nothing is sent to the shell before ↵.',
        DR(blocks_above() + pe_input(in_head('Shell', right='3 lines'), in_body(ml), hints(('↵', 'Run'), ('⇧↵', 'New line'), ('⌘↵', 'Run now'), ('⎋', 'Clear line')))),
        panel_html=CHG))

    # ---- history search
    hq = '<div class="pe-q">%s<span>npm te</span>%s</div>' % (ic('i-search', 'ic xs'), caret())
    hist = pop(
        '<div class="pe-phead">%s<span>History in this shell</span><span class="pe-r">4 of 2,184 commands</span></div>' % ic('i-clock', 'ic xs'),
        hq,
        opt('', 'npm test', '4 min ago · 1 failed', True, hit='npm te', ok=False),
        opt('', 'npm test auth', '2 h ago', False, hit='npm te', ok=True),
        opt('', 'npm test -- --watch', 'yesterday', False, hit='npm te', ok=True),
        opt('', 'npm test --coverage', '3 days ago', False, hit='npm te', ok=True),
        '<div class="pe-pfoot">%s%s%s%s</div>' % (key('↵', 'Use'), key('⇥', 'Edit first'), key('⌃R', 'Next match'), key('⎋', 'Close')))
    add('input-history', 'Terminal input: history search', F(
        'input-history', 'Terminal input: history search',
        '⌃R opens a search over this shell’s history. The list narrows as the person types, the matching part is bold, and each row shows whether that command succeeded and how long ago it ran. ↵ puts the selected command in the line and closes the list; ⇥ puts it in the line for editing first; Esc closes it and keeps what was typed. '
        'A command that contains a secret is listed masked (see the Secrets frames), so searching never shows one on screen.',
        DR(blocks_above() + pe_input(in_head('Shell', right='History search open'), in_body(['']), '', pop=hist)),
        panel_html=CHG))

    hist0 = pop(
        '<div class="pe-phead">%s<span>History in this shell</span><span class="pe-r">0 of 2,184 commands</span></div>' % ic('i-clock', 'ic xs'),
        '<div class="pe-q">%s<span>kubectl rollo</span>%s</div>' % (ic('i-search', 'ic xs'), caret()),
        '<div class="pe-empty"><span>No command in this shell’s history matches “kubectl rollo”.</span><small>Keep typing, or press Esc to go back to the line.</small></div>')
    add('input-history-empty', 'Terminal input: history search, no match', F(
        'input-history-empty', 'Terminal input: history search with no match',
        'No match says so in one sentence and keeps the search text, so a typo is easy to fix. The count in the head shows how many commands were searched. A shell with no history yet shows “0 of 0 commands” and the line “This shell has no history yet.”',
        DR(blocks_above() + pe_input(in_head('Shell', right='History search open'), in_body(['']), '', pop=hist0)),
        panel_html=CHG))

    # ---- completions
    def comp_pop(typed_html, opts, docs, label='Commands', n=''):
        return pop('<div class="pe-phead">%s<span>%s</span><span class="pe-r">Command specs</span></div>' % (ic('i-list', 'ic xs'), label), *opts,
                   '<div class="pe-docs">%s</div>' % docs,
                   '<div class="pe-pfoot">%s%s%s</div>' % (key('⇥', 'Insert'), key('↑↓', 'Choose'), key('⎋', 'Close')))

    c1 = comp_pop('', [opt('i-term', 'checkout', 'Switch branches or restore files', True, hit='ch'), opt('i-term', 'cherry-pick', 'Apply the changes from some commits', False, hit='ch'),
                       opt('i-term', 'check-ignore', 'Show which ignore rule matches a path', False, hit='ch'), opt('i-term', 'checkout-index', 'Copy files from the index', False, hit='ch')],
                  '<code>git checkout &lt;branch&gt;</code> switches to a branch. With a path it restores that file from the index.', 'Commands for git')
    add('input-completions', 'Terminal input: command completions', F(
        'input-completions', 'Terminal input: command completions',
        'Completions open as the person types a command or presses ⇥. Each row is one possible word with a one-line description; the selected row’s usage is shown in the line under the list. ⇥ inserts the selection, ↑ and ↓ move, Esc closes. '
        'The list comes from the command’s completion specs, so it knows the subcommands, not only the file names. Typing past a word keeps filtering; nothing is inserted until ⇥ or ↵ on a row.',
        DR(blocks_above() + pe_input(SH_HEAD, in_body([sh('git ch') + caret()]), '', pop=c1)), panel_html=CHG))

    c2 = comp_pop('', [opt('i-minus', '--message', '-m  Use the given message', False, hit='--m'), opt('i-minus', '--amend', 'Replace the tip commit', False, hit='--'),
                       opt('i-minus', '--no-verify', 'Skip the commit hooks', True, hit='--'), opt('i-minus', '--signoff', 'Add a Signed-off-by line', False, hit='--'),
                       opt('i-minus', '--all', '-a  Stage changes to tracked files first', False, hit='--')],
                  '<code>--no-verify</code> skips the pre-commit and commit-msg hooks. Use it only when you know why a hook is failing.', 'Options for git commit')
    add('input-completions-flag', 'Terminal input: flag completions', F(
        'input-completions-flag', 'Terminal input: flag completions',
        'After a command, typing “-” lists its flags. Short and long forms share a row, and flags already on the line are left out. The line under the list explains the selected flag in the spec’s own words, shortened to what fits.',
        DR(blocks_above() + pe_input(SH_HEAD, in_body([sh('git commit -m "Keep next inside" --') + caret()]), '', pop=c2)), panel_html=CHG))

    c3 = comp_pop('', [opt('i-doc', 'auth/redirect.ts', '1.2 KB · modified 14:02', True, hit='auth/re'), opt('i-doc', 'auth/redirect.test.ts', '2.0 KB · modified 14:02', False, hit='auth/re'),
                       opt('i-folder', 'auth/reset/', 'folder · 3 files', False, hit='auth/re')],
                  '<code>auth/redirect.ts</code> is in this shell’s current folder, <code>~/orbyn-engineering</code>.', 'Paths in ~/orbyn-engineering')
    add('input-completions-path', 'Terminal input: path completions', F(
        'input-completions-path', 'Terminal input: path completions',
        'Paths complete from the shell’s current folder. Files and folders have their own icons, a folder ends in a slash, and each row says how big the file is and when it changed. Hidden files appear only after a leading dot. The list stays on this computer; it reads the folder, not file contents.',
        DR(blocks_above() + pe_input(SH_HEAD, in_body([sh('cat auth/re') + caret()]), '', pop=c3)), panel_html=CHG))

    cl = pop('<div class="pe-phead">%s<span>Branches</span><span class="pe-r">Command specs</span></div>' % ic('i-list', 'ic xs'),
             '<div class="pe-skelrow"><i class="spin" aria-label="Reading branches" style="width:12px;height:12px;border-radius:50%;background:none"></i><span class="t3" style="font-size:12px">Reading branches…</span></div>',
             '<div class="pe-skelrow"><i style="width:110px"></i><i style="width:150px"></i></div><div class="pe-skelrow"><i style="width:90px"></i><i style="width:120px"></i></div>',
             '<div class="pe-pfoot">%s%s</div>' % (key('⎋', 'Close'), key('↵', 'Run without a completion')))
    add('input-completions-loading', 'Terminal input: completions loading', F(
        'input-completions-loading', 'Terminal input: completions loading',
        'Some completions need a moment (branches, containers). The list appears only after 400 ms, with “Reading branches…” and placeholder rows; until then the line is untouched and ↵ still runs it. If reading fails, the list says “Couldn’t read branches” and the line stays as typed.',
        DR(blocks_above() + pe_input(SH_HEAD, in_body([sh('git checkout ') + caret()]), '', pop=cl)), panel_html=CHG))

    cn = pop('<div class="pe-empty"><span>No suggestions for “zzq”.</span><small>↵ still runs the line as typed. Nothing is changed for you.</small></div>')
    add('input-completions-none', 'Terminal input: no completions', F(
        'input-completions-none', 'Terminal input: no completions',
        'When nothing matches, one quiet row says so and says ↵ runs the line as typed. The editor never replaces what was typed with a guess, and it never opens a list for a word it knows nothing about unless ⇥ is pressed.',
        DR(blocks_above() + pe_input(SH_HEAD, in_body([sh('zzq') + caret()]), '', pop=cn)), panel_html=CHG))

    # ---- long paste
    prev = '<div class="pe-prev">%s\n%s\n%s\n<span class="pe-ghost">… 35 more lines</span></div>' % (esc('#!/usr/bin/env bash'), esc('set -euo pipefail'), esc('cd ~/orbyn-engineering && git fetch origin'))
    paste_body = ('<div class="pe-ibody"><span class="pe-pg">%s</span><div class="pe-paste"><span class="pe-pchip">%s<span>Pasted 38 lines · 1.4 KB</span><span class="pe-x" role="button" aria-label="Remove the pasted text">%s</span></span>%s</div></div>'
                  % (esc(PROMPT), ic('i-clip', 'ic xs'), ic('i-x', 'ic xs'), prev))
    add('input-paste', 'Terminal input: a long paste', F(
        'input-paste', 'Terminal input: a long paste',
        'A paste of several lines is not run by accident. The editor holds it as one chip with its size, shows the first lines, and the first ↵ opens all of it for review; a second ↵ runs it. The chip can be removed with its ×. '
        'Short multi-line pastes (up to four lines) go straight into the line. Nothing about the paste is sent anywhere.',
        DR(blocks_above(1) + pe_input(in_head('Shell', right='38 lines pasted'), paste_body, hints(('↵', 'Review all lines'), ('⎋', 'Remove the paste'), ('⌘Z', 'Undo the paste'))),
           ),
        panel_html=CHG))

    add('input-narrow', 'Terminal input: narrow window', F(
        'input-narrow', 'Terminal input: narrow window',
        'In a narrow window the Shell / Ask engine switch keeps its icons and the labels move into tooltips, and the key hints drop to the two that matter (↵ Run, ⇥ Complete). The completions list takes the width of the window and keeps the usage line. The line wraps without a horizontal scroll.',
        DR(blocks_above() + pe_input(in_head('Shell', icons_only=True, right='fix/login'), in_body([sh('git push origin fix/lo') + caret() + ghost]), hints(('↵', 'Run'), ('⇥', 'Complete')),
                                     pop=pop('<div class="pe-phead">%s<span>Branches</span></div>' % ic('i-list', 'ic xs'),
                                             opt('i-branch', 'fix/login', 'current', True, hit='fix/lo'), opt('i-branch', 'fix/login-copy', '', False, hit='fix/lo'),
                                             '<div class="pe-docs"><code>fix/login</code> is checked out here.</div>', w=300))),
        narrow=True))

    # ----------------------------------------------------------------- W3 plain English
    def en_line(text, mask=None):
        return '<span>%s</span>' % text

    shell_hint = hints(('↵', 'Run in the shell'), ('⌘/', 'Switch to Ask engine'))
    add('english-shell', 'Plain English: the Shell mode', F(
        'english-shell', 'Plain English: Shell mode',
        'The switch above the line says where ↵ sends it. In Shell mode the line is monospace and runs in the shell. In Ask engine mode the line is a sentence for the thread’s engine and nothing runs. The switch is always visible and ⌘/ flips it. '
        'The current mode is also in the key hints under the line, so it can be read without finding the switch. This is W3: a local check, always shown, never silent.',
        DR(blocks_above() + pe_input(in_head('Shell', right='zsh · fix/login'), in_body([sh('ls -la auth') + caret()]), shell_hint)), panel_html=CHG))

    sent_line = '<span>why does the npm test fail on the redirect test?</span>' + caret()
    eng_glyph = '<span class="pe-pg">%s</span>' % ic('i-sparkle')
    eng_foot = in_foot(key('↵', 'Send to %s' % ENG), key('⌘/', 'Switch to Shell'), right='Nothing runs in the shell')
    def eng_head(right=''):
        return in_head('Ask engine', right=right)

    add('english-engine', 'Plain English: Ask engine mode', F(
        'english-engine', 'Plain English: Ask engine mode',
        'In Ask engine mode the sentence is set in the interface font with a sparkle in place of the prompt, so it cannot be mistaken for a shell command. The head names the engine and model that will receive it (the thread’s own), and the foot says nothing runs in the shell. '
        '↵ sends the sentence to the thread as a message from the person. The terminal is not touched.',
        DR(blocks_above() + pe_input(eng_head('%s · Sonnet 5.5 · this thread' % ENG), in_body([sent_line], glyph=eng_glyph, nl=True), eng_foot)), panel_html=CHG))

    det = ('<div class="pe-note">%s<span><b>Looks like a sentence.</b> ↵ will ask %s, not run it in the shell.</span><span class="pe-r"><span class="ghost sm">Run in the shell instead</span></span></div>' % (ic('i-sparkle', 'ic xs'), ENG))
    add('english-detected', 'Plain English: the switch moved by itself', F(
        'english-detected', 'Plain English: Orbyn noticed a sentence',
        'A local check looks at the line as it is typed. When it reads like a sentence (several plain words, no command at the start) the switch moves to Ask engine and the line changes to the sentence style, and a note under the line says so and offers “Run in the shell instead”. '
        'The note stays while the line is typed. The check runs on this computer and sends nothing. Pressing ⌘/ or the note’s button puts the line back in Shell mode without losing the text.',
        DR(blocks_above() + pe_input(eng_head('Chosen by the line’s wording'), in_body([('<span>%s</span>' % SENT) + caret()], glyph=eng_glyph, nl=True), eng_foot, extra=det)), panel_html=CHG))

    prop = ('<div class="pe-prop" role="group" aria-label="Command proposed by %s"><div class="pe-ph">%s<span><b>%s proposes a command</b> for “%s”</span><span class="st" style="margin-left:auto;height:20px">Not run</span></div>'
            '<div class="pe-pb"><div class="pe-cmdbox">%s</div><span class="t2" style="font-size:12px">Lists the files committed on this branch since it left main. It only reads; it changes nothing.</span></div>'
            '<div class="pe-acts"><span class="btn">%sRun</span><span class="ghost">%sEdit</span><span class="ghost">Cancel</span><span class="pe-r">Nothing runs until you press Run</span></div></div>'
            % (ENG, ic('i-sparkle', 'ic xs'), ENG, SENT, sh('git diff --name-only main...HEAD'), ic('i-play', 'ic xs'), ic('i-edit', 'ic xs')))
    add('english-proposed', 'Plain English: a proposed command', F(
        'english-proposed', 'Plain English: the engine proposes a command',
        'When the engine answers with a command, the drawer shows it as a proposal and never runs it by itself: the sentence that was asked, the command in a code box, one line saying what it does and whether it only reads, and Run, Edit and Cancel. '
        'Edit puts the command in the input line for changes. Run makes a normal block, marked as run from this proposal. A proposal that would change files or reach the network says so on that line. The engine’s permission mode does not apply here: the person presses Run.',
        DR(blks(block('git status', '', 'exit 0 · 0.1 s', 'ok', collapsed=True)) + prop + pe_input(in_head('Shell', right='zsh · fix/login'), in_body([caret()]), shell_hint)), panel_html=CHG, tl=TL_SENT))

    undo = ('<div class="pe-undo">%s<span>Sent to %s</span><span class="pe-q2">“%s”</span><span class="pe-bar" aria-hidden="true"><i></i></span><span class="ghost sm">Undo</span><span class="pe-key"><b>⌘Z</b></span></div>' % (ic('i-sparkle', 'ic xs'), ENG, SENT))
    add('english-undo', 'Plain English: undo after sending', F(
        'english-undo', 'Plain English: undo after sending',
        'After a sentence is sent, a slim bar above the line says where it went and offers Undo for 10 seconds (⌘Z). Undo takes the sentence back into the line and, if the engine has not started on it, withdraws the message from the thread; if the engine has started, Undo stops that run and says so. '
        'The bar is part of the input, not a toast, so it stays with the line it belongs to. The thread shows the sent message at once.',
        DR(blks(block('git status', '', 'exit 0 · 0.1 s', 'ok', collapsed=True)) + pe_input(in_head('Shell', right='zsh · fix/login'), in_body([caret()]), shell_hint, extra=undo)), panel_html=CHG, tl=TL_SENT))

    un = ('<div class="pe-note">%s<span><b>This reads like a sentence, and Ask engine is off.</b> %s isn’t signed in. ↵ would run it in the shell and ask first.</span>'
          '<span class="pe-r"><span class="ghost sm">Sign in</span><span class="ghost sm">Run in the shell</span></span></div>' % (ic('i-info', 'ic xs'), ENG))
    add('english-signedout', 'Plain English: the engine is not signed in', F(
        'english-signedout', 'Plain English: the engine is not signed in',
        'If the thread’s engine is not signed in, Ask engine shows a lock and cannot be chosen. A line that reads like a sentence is not run silently in the shell: ↵ asks first, and the note offers Sign in or Run in the shell. '
        'Nothing is sent anywhere. Signing in returns to the same line.',
        DR(blocks_above() + pe_input(in_head('Shell', locked=True, right='%s is signed out' % ENG), in_body([('<span>%s</span>' % sh(SENT)) + caret()]), shell_hint, extra=un)), panel_html=CHG))

    off = ('<div class="pe-note">%s<span><b>This reads like a sentence, and %s is offline.</b> It will not be asked now. ↵ would run it in the shell and ask first.</span>'
           '<span class="pe-r"><span class="ghost sm">Try again</span><span class="ghost sm">Run in the shell</span></span></div>' % (ic('i-cloudoff', 'ic xs'), ENG))
    add('english-offline', 'Plain English: the engine is offline', F(
        'english-offline', 'Plain English: the engine is offline',
        'When the engine cannot be reached, Ask engine is locked for now and says why, with Try again. Shell mode keeps working. The same rule applies: a sentence is not run in the shell without asking.',
        DR(blocks_above() + pe_input(in_head('Shell', locked=True, right='%s is offline' % ENG), in_body([('<span>%s</span>' % sh(SENT)) + caret()]), shell_hint, extra=off)), panel_html=CHG))

    M = '<span class="pe-mask" aria-label="Hidden value">••••••••••••••••</span>'
    red = ('<div class="pe-note">%s<span><b>1 value hidden.</b> %s will read [hidden: AWS access key] in its place. The real value stays on this computer.</span></div>' % (ic('i-shield', 'ic xs'), ENG))
    add('english-redacted', 'Plain English: a secret in the sentence', F(
        'english-redacted', 'Plain English: a secret in the sentence',
        'A value that looks like a secret is masked in the line as soon as it is typed or pasted, and the note says how many values were hidden and what the engine will read instead. The message the engine receives, and the thread, never hold the value. '
        'There is no Reveal in the input; the person can turn a pattern off in Settings › Secrets. The example key is the public AWS documentation value.',
        DR(blocks_above() + pe_input(eng_head('%s · Sonnet 5.5 · this thread' % ENG), in_body([('<span>deploy to staging with the key %s</span>' % M) + caret()], glyph=eng_glyph, nl=True), eng_foot, extra=red)), panel_html=CHG))

    add('english-narrow', 'Plain English: narrow window', F(
        'english-narrow', 'Plain English: narrow window',
        'In a narrow window the switch keeps its icons and the foot keeps the one line that matters: where ↵ goes. The sentence wraps. The note about a detected sentence moves under the line and keeps Run in the shell instead.',
        DR(blocks_above() + pe_input(in_head('Ask engine', icons_only=True, right=ENG), in_body([('<span>%s</span>' % SENT) + caret()], glyph=eng_glyph, nl=True), in_foot(key('↵', 'Send'), right='Nothing runs'),
                                     extra='<div class="pe-note">%s<span><b>Looks like a sentence.</b></span><span class="pe-r"><span class="ghost sm">Run in the shell</span></span></div>' % ic('i-sparkle', 'ic xs'))),
        narrow=True))
    return out
