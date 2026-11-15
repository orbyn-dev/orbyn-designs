"""Terminal blocks for the beta, provider rows and the hunk dialog text (2026-11-12).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only; frame ids are unchanged.

A. TERMINAL BLOCKS. The beta shows a block for each command Orbyn itself runs (project scripts, Crew check runs and the commands
   an agent runs in the thread). There is no typed shell: the 14 frames lose the prompt line and the "zsh" tab (the tab is named for
   what ran in it), block-running shows the dev script, block-empty says "Commands Orbyn runs", block-menu and block-actions
   carry no key (the app binds none) and no shell-history sentence. block-fullscreen and block-fullscreen-ended stay as drawn with a
   muted "After the beta" line.
B. PROVIDERS. Open only where a detail page exists in the beta (Claude Code, Codex, OpenCode); the refused Grok program is a row in
   "Found, can't start"; provider-opencode shows only what the service can report; the seven detail pages that are not in the beta say so.
C. HUNKS. The revert dialog text, Enter / double-click / Tab, the 360 px breakpoint, the two toasts and the Targets.
"""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sec(i):
    s, e = span(i)
    return h[s:e]


def put(i, t):
    global h
    s, e = span(i)
    h = h[:s] + t + h[e:]


def sub(i, old, new, count=1):
    """Replace old by new inside section i; a no-op when the new text is already there."""
    t = sec(i)
    if old not in t:
        assert new in t, (i, old[:100])
        return
    put(i, t.replace(old, new) if count == 0 else t.replace(old, new, count))


def para(i, new):
    t = sec(i)
    m = re.search(r'<p>(.*?)</p>', t, re.S)
    if m.group(1) == new:
        return
    put(i, t[:m.start(1)] + new + t[m.end(1):])


def add_desc(i, sentence):
    t = sec(i)
    if sentence in t:
        return
    k = t.index('</p>')
    put(i, t[:k] + ' ' + sentence + t[k:])


# ------------------------------------------------------------------ CSS
MARK = '/* Blocks, providers, hunks (2026-11-12)'
CSS = (MARK + ': a muted "After the beta" line inside the terminal drawer. */\n'
       '.bph-after{padding:7px 14px;font-size:12px;color:var(--t3);border-bottom:1px solid var(--line)}\n')
if MARK not in h:
    k = h.index('</style>')
    h = h[:k] + CSS + h[k:]

# ================================================================== A. TERMINAL BLOCKS
BLOCKS = ['block-actions', 'block-ask-crew', 'block-collapsed', 'block-default', 'block-empty', 'block-failed', 'block-filter',
          'block-find', 'block-long', 'block-menu', 'block-narrow', 'block-running', 'block-send-chip', 'block-start-crew']
PROMPT = re.compile(r'<div class="pd-prompt[^"]*">.*?</div>', re.S)
for i in BLOCKS:
    t = sec(i)
    t = t.replace('<span>zsh</span>', '<span>Agent</span>').replace('aria-label="Close zsh"', 'aria-label="Close Agent"')
    t = PROMPT.sub('', t)
    put(i, t)
    t = sec(i)
    assert 'pd-prompt' not in t and '~/orbyn-engineering' not in t and '>zsh<' not in t, i

# block-running: the dev script runs in its own tab; no earlier block, no Ctrl-C hint
t = sec('block-running')
TERM_ON = '<span class="ptab on"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span>Agent</span>'
TERM_OFF = '<span class="ptab"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span>Agent</span>'
DEV_OFF = '<span class="ptab"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span>dev</span>'
DEV_ON = '<span class="ptab on"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span>dev</span>'
if TERM_ON in t:
    t = t.replace(TERM_ON, TERM_OFF).replace(DEV_OFF, DEV_ON)
t = re.sub(r'<div class="pd-blk" role="group" aria-label="Command git status">.*?</div></div>(?=<div class="pd-blk)', '', t, flags=re.S)
t = t.replace('<span class="t3">Ctrl-C</span>', '')
t = t.replace('<div class="drawer" style="height:450px;position:relative">', '<div class="drawer" style="height:330px;position:relative">')
put('block-running', t)
assert 'git status' not in sec('block-running')

# block-empty
sub('block-empty', 'Commands you run appear here as blocks', 'Commands Orbyn runs appear here as blocks')

# descriptions
para('block-default',
     'The terminal drawer groups output per command. The beta shows a block for each command Orbyn itself runs: a project script, a Crew '
     'check run or a command an agent runs in the thread. There is no typed shell and no prompt line yet. Each block has the command, an '
     'exit status mark, the exit code and how long it took (the service marks a command’s start and end, so both are exact). A failed '
     'block gets a red outline, a red exit mark and a red exit code. Nothing else on the block turns red, apart from the failing lines '
     'the program itself prints. The block under the pointer shows its actions: Copy output, Run again, Filter, Find, Collapse and More. '
     'A failed block also offers Send to agent (adds the output to the composer as a context chip) and, in a thread that has a crew, '
     'Ask Crew to fix (opens a brief). A tab is named for what ran in it (here Agent for the thread’s commands and dev for the dev '
     'script). This is W1 in the Warp list; the blocks are Orbyn’s own design.')
sub('block-actions', ', ⌘C copies the output of the focused block', '')
sub('block-actions', 'Tab moves between blocks, Enter toggles collapse). Every icon',
    'Tab moves between blocks, Enter toggles collapse; the app binds no shortcut to the actions). Every icon')
sub('block-collapsed', 'when a command starts', 'when a command runs')
para('block-empty',
     'A terminal tab with nothing run in it has no blocks. It says what blocks are in one sentence. A project script, a Crew check or an '
     'agent command creates its block when it runs.')
para('block-menu',
     'More holds the rarer actions. Copy command, Copy output and Copy both; Run again in the same tab or a new one; Collapse all; Clear '
     'all blocks, which clears this tab’s drawer. Clear all asks nothing. The app binds no key to these actions, so the menu shows none.')
para('block-running',
     'A running block shows a spinner in place of the status mark and a live elapsed time where the exit code will go. Stop sits under '
     'the output and ends the run. The block stays open while the command runs, and output keeps arriving into it. The tab is named for '
     'the script that runs in it (here dev). The service reports no exit code until the command ends.')

assert 'Ctrl-C' not in sec('block-running')
sub('block-narrow', 'the block’s actions fold into Copy output and More,', 'the block’s actions fold into Copy output, Run again and More,')

# the two full-screen frames stay as drawn, after the beta
AFTER = '<div class="bph-after">After the beta: full-screen programs need an interactive terminal.</div>'
t = sec('block-fullscreen')
if AFTER not in t:
    anchor = '</div><div style="display:flex;flex-direction:column;flex:1;min-height:0"><div class="pd-bar2">'
    assert anchor in t
    put('block-fullscreen', t.replace(anchor, '</div>' + AFTER + '<div style="display:flex;flex-direction:column;flex:1;min-height:0"><div class="pd-bar2">', 1))
t = sec('block-fullscreen-ended')
if AFTER not in t:
    anchor = '</div><div class="pd-blks">'
    assert anchor in t
    put('block-fullscreen-ended', t.replace(anchor, '</div>' + AFTER + '<div class="pd-blks">', 1))
for i in ('block-fullscreen', 'block-fullscreen-ended'):
    add_desc(i, 'After the beta: full-screen programs need an interactive terminal.')

# ================================================================== B. PROVIDERS
OPEN = '<span><span class="ghost sm">Open</span></span>'
KEEP_OPEN = ('Claude Code · Personal', 'Claude Code · Work', 'Codex', 'OpenCode')


def rows_no_open(i, keep=KEEP_OPEN):
    t = sec(i)
    parts = t.split('<div class="tr"')
    for k in range(1, len(parts)):
        m = re.search(r'<b[^>]*>([^<]+)</b>', parts[k])
        if m and m.group(1) not in keep:
            parts[k] = parts[k].replace(OPEN, '<span></span>', 1)
    put(i, '<div class="tr"'.join(parts))


for i in ('provider-list', 'provider-list-narrow', 'provider-list-more', 'provider-extras'):
    rows_no_open(i)

# s-providers and the list agree: every engine the list shows under In use is switched on in the table (the In use switch is the one switch)
ROW_S = '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 90px 130px 60px 56px">'
t = sec('s-providers')
if '>OpenCode</b>' not in t:
    parts = t.split(ROW_S)
    ready = re.search(r'<span class="pillx "><svg.*?</svg>Ready</span>', t, re.S).group(0)
    for k in range(1, len(parts)):
        if '>Codex</b>' in parts[k]:
            parts[k] = (parts[k].replace('<span class="t3" style="font-size:12px">Not signed in</span>', '<span class="t3" style="font-size:12px">Signed in</span>')
                        .replace('<span class="mono t2" style="font-size:11.5px">codex login</span>', ready)
                        .replace('<span class="tgl"></span>', '<span class="tgl on"></span>', 1))
            codex_k = k
        if '>Gemini CLI</b>' in parts[k]:
            parts[k] = (parts[k].replace('<span class="pillx ">Update 0.33</span>', '<span class="pillx ">Signed out</span>')
                        .replace('<span class="tgl"></span>', '<span class="tgl on"></span>', 1))
    oc = ('<span><span class="pl" style="background:var(--sel);color:var(--t1)">O</span></span><span><b style="font-weight:500">OpenCode</b><br>'
          '<span class="t3" style="font-size:12px">via ACP</span></span><span><span class="t3">2.2.5</span></span><span>' + ready +
          '</span><span><span class="ghost sm">Edit</span></span><span><span class="tgl on"></span></span></div>')
    parts.insert(codex_k + 1, oc)
    put('s-providers', ROW_S.join(parts))

# provider-list and the narrow list: the second Claude Code instance is switched on too
for i in ('provider-list', 'provider-list-narrow'):
    t = sec(i)
    if 'Claude Code · Work' in t:
        continue
    parts = t.split('<div class="tr"')
    for k in range(1, len(parts)):
        if 'Claude Code · Personal</b>' in parts[k]:
            end = parts[k].index(OPEN) + len(OPEN) + len('</div>')
            row = parts[k][:end]
            work = (row.replace('Claude Code · Personal', 'Claude Code · Work')
                    .replace('2.1.318 · 2.1.319 is available', '2.1.318')
                    .replace('<span class="st info"><i class="sd"></i>Update available</span>', ''))
            parts[k] = row + '<div class="tr"' + work + parts[k][end:]
            break
    else:
        raise AssertionError(i)
    put(i, '<div class="tr"'.join(parts))

# the refused program is a row in "Found, can't start", at the engine's place (after Antigravity)
GROK = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span><span class="pl" style="background:var(--sel);'
        'color:var(--t1)">Gr</span></span><span><b style="font-weight:400;color:var(--t1)">Grok</b><br><small class="t3" style="font-size:12px">'
        'Found a program named grok at /usr/local/bin/grok, but it is not xAI’s Grok CLI. Orbyn does not use it. xAI’s own agent is '
        'Grok Build: follow xAI’s instructions on x.ai.</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">'
        '<span class="st "><i class="sd"></i>Can’t start</span></span><span></span></div>')
t = sec('provider-list-more')
if GROK not in t:
    parts = t.split('<div class="tr"')
    for k in range(1, len(parts)):
        if '>Antigravity</b>' in parts[k]:
            j = parts[k].index('<span></span></div>') + len('<span></span></div>')
            parts[k] = parts[k][:j] + GROK + parts[k][j:]
            break
    else:
        raise AssertionError('Antigravity row')
    put('provider-list-more', '<div class="tr"'.join(parts))

para('provider-list',
     'One list for the engines Orbyn runs. In use is the per-project switch from Settings › Providers: the instances switched on for '
     'this project; the other engines sit under their own state. Each row carries a state in words; “Not verified”, “Limited support” '
     'and “Unmanaged” say what Orbyn has not seen or cannot control, so no row promises a feature it has not shown. Open shows only on '
     'Claude Code, Codex and OpenCode: the other engines have no detail page in the beta. Engines that are not found do not appear, '
     'except where a different program with the same name was found and refused (see the end of the list).')
para('provider-list-more',
     'The rest of the list, scrolled: engines found but not tried, an app and a program Orbyn cannot start as an agent (Grok: a program '
     'of that name that is not xAI’s Grok CLI is refused here, with where to get the real one; the x.ai address is an example that '
     'Engineering confirms) and engines that are not built. None of these rows has an Open button: nothing opens. Not-built rows have '
     'no action at all.')
add_desc('provider-extras', 'These rows have no Open button: they have no detail page in the beta. Cline carries two labels, Not verified '
         'and Planned, because its effort flag is not built.')
para('provider-list-narrow',
     'In a window of 640 px the left bar and the category column are folded and the list uses the full width. Rows keep their name, '
     'state labels and action on one line; descriptions wrap inside their column and nothing is cut: names wrap, labels never '
     'truncate. Only Claude Code, Codex and OpenCode have an Open button.')
sub('s-providers', 'A row opens its detail; Edit opens the instance editor.',
    'A row opens its detail where the beta has one (Claude Code, Codex and OpenCode); Edit opens the instance editor.')

# the seven detail pages that are not in the beta: keep the frame, say so
NOT_IN_BETA = '<span class="st planned" style="margin-left:10px">Not in the beta</span>'
for i in ('provider-cursor', 'provider-cursor-signout', 'provider-antigravity', 'provider-fx', 'provider-grok', 'provider-muse', 'provider-pi'):
    t = sec(i)
    if NOT_IN_BETA not in t:
        m = re.search(r'(<div class="ph">.*?<h3[^>]*>[^<]*</h3>)(</div>)', t, re.S)
        assert m, i
        t = t[:m.end(1)] + NOT_IN_BETA + t[m.end(1):]
        put(i, t)
    add_desc(i, 'Not in the beta: this detail page is the target for later; the engine’s row in the list has no Open button.')

# provider-opencode: only what the service can report
t = sec('provider-opencode')
if 'Crew tier mapping' not in t:
    m = re.search(r'(<div class="pad" style="gap:0px"><div class="banner " style="margin:6px 0">)(<svg.*?</svg>)<div>.*?</div>(<div class="end"></div></div>)', t, re.S)
    assert m
    new_pad = (m.group(1) + m.group(2) + '<div>OpenCode 1.13 runs with limited support: some of what Orbyn offers is left out.</div>' + m.group(3) +
               '<div class="srow"><div class="lab2"><b>Installed</b><small>Found at /usr/local/bin/opencode</small></div></div>'
               '<div class="srow"><div class="lab2"><b>Version</b><small>1.13.2</small></div><span class="st "><i class="sd"></i>Limited support</span></div>'
               '<div class="srow"><div class="lab2"><b>Sign-in</b><small>Signed in</small></div></div>'
               '<div class="srow"><div class="lab2"><b>Models</b><small>anthropic/claude-sonnet-5-5 · openai/gpt-5.5</small></div></div>'
               '<div class="srow"><div class="lab2"><b>Crew tier mapping</b><small>Crew maps its tiers to OpenCode models in Settings › Crew.</small></div>'
               '<span class="ghost sm">Open Settings › Crew</span></div>')
    end = t.index('</div></div></div></div></div></main>', m.start())
    # the old pad content ends right before the closing of .pad / .r / .split / .ecol / main
    t = t[:m.start()] + new_pad + t[end:]
    put('provider-opencode', t)
para('provider-opencode',
     'OpenCode is Crew’s third engine and the ACP reference, so its detail page is in the beta, limited to what the service can report: '
     'whether it is installed and where, its version, whether it is signed in, its models, the Limited support label for 1.x and a link '
     'to the tier mapping in Settings › Crew. Nothing else is drawn: a limit window reads Not reported and has no row. The values are samples.')

# ================================================================== C. HUNKS
sub('hunk-revert-confirm',
    'You can undo it for 10 seconds afterwards; after that the thread’s checkpoints can bring the lines back.',
    'You can undo it for 10 seconds afterwards.')
add_desc('hunk-revert-confirm', 'A one-line hunk reads “Line 15 goes back to the last commit. You can undo it for 10 seconds afterwards.”: '
         'the same action in the singular, not a separate revert.')
sub('hunk-reverted',
    'after that the message goes away and the thread’s checkpoints can bring the lines back.',
    'after that the message goes away.')
add_desc('hunk-revert-error', 'If Undo itself fails, the message reads “Couldn’t undo the revert. Nothing was changed.”')
sub('hunk-actions', 'edit this line in place, ↵ or double-click', 'edit this line in place: double-click, or Tab to the pencil; ↵ on a line opens the comment, as before')
COPYH = ('<span class="pd-hb ic1" role="button" aria-label="Copy hunk" title="Copy hunk"><svg class="ic xs" aria-hidden="true">'
         '<use href="#i-copy"/></svg></span>')
t = sec('hunk-actions')
if COPYH not in t:
    anchor = '<span class="pd-ha"><span class="pd-hb"><svg class="ic xs" aria-hidden="true"><use href="#i-left"/></svg>Revert hunk</span></span>'
    assert anchor in t
    put('hunk-actions', t.replace(anchor, '<span class="pd-ha">' + COPYH + anchor[len('<span class="pd-ha">'):], 1))
sub('hunk-actions', 'Each hunk’s header has Revert hunk when the pointer is over the hunk',
    'Each hunk’s header has Revert hunk and a Copy hunk icon when the pointer is over the hunk')
add_desc('hunk-actions', 'Copy hunk shows “Hunk copied”.')
add_desc('hunk-select', 'The Copy icon copies the selected lines and shows “Lines copied”.')
sub('hunk-narrow', 'In a 320 px panel the hunk’s actions fold into one More button:',
    'Below 360 px (here a 320 px panel) the hunk’s actions fold into one More button; at 380 px, the default panel, they show in full. The More button holds:')
add_desc('hunk-narrow', 'Edit a line… edits the line under the pointer or with keyboard focus, otherwise the first added line of the hunk.')
# the pencil is off on a staged hunk, as the description says (Revert hunk is already drawn off)
t = sec('hunk-revert-staged')
PEN = '<span class="pd-hb ic1 pd-pen" role="button" aria-label="Edit this line" title="Edit this line">'
PEN_OFF = '<span class="pd-hb ic1 pd-pen" role="button" aria-disabled="true" aria-label="Edit this line (staged: unstage it first)" title="Staged: unstage it in your Git tool first" style="opacity:.5">'
if PEN in t:
    put('hunk-revert-staged', t.replace(PEN, PEN_OFF, 1))
else:
    assert PEN_OFF in t
add_desc('hunk-revert-staged', 'Target: needs the staged state, which the diff does not carry yet.')
for i in ('review-comments-send-confirm', 'review-comments-send-confirm-message', 'review-comments-sent'):
    add_desc(i, 'Target: needs a Review and comments tab, which the app does not have yet.')

# D. re-looks: the open thread's row in the left bar spun while the header said Done (thread-details-scripts, -servers; the same
#    pattern is in many tc-* / thread-* frames, listed in the PR body for their own passes)
SPIN = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
DONE = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>'
for i in ('thread-details-scripts', 'thread-details-servers'):
    t = sec(i)
    if SPIN in t:
        put(i, t.replace(SPIN, DONE, 1))
    else:
        assert DONE in t, i

# conn-service-down-browser: the kept-draft line sat at 2.55:1 in Light under a .6 opacity on the whole composer; keep the text full, dim only the controls row
t = sec('conn-service-down-browser')
OLD = '<div class="ecomp" style="opacity:.6"><span class="phd">Your draft is kept. Sending waits for the Orbyn service.</span><div class="r">'
NEW = '<div class="ecomp"><span class="phd">Your draft is kept. Sending waits for the Orbyn service.</span><div class="r" style="opacity:.6">'
if OLD in t:
    put('conn-service-down-browser', t.replace(OLD, NEW, 1))
else:
    assert NEW in t

open(P, 'w', encoding='utf-8').write(h)
print('ok')
