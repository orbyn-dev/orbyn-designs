"""Final visual pass, step 3, fourth slice of the rest of Engineer Designs (2026-11-12).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames (29, document order): x-chat-error, -ratelimit, -context, -compacting, -model-switch, -edit, -message-menu, -long,
-offline, -slash, -slash-none, -mention, -voice, -suggest, -archived; the twelve x-term-* frames; x-phone-stream, x-phone-panel.
Plus three file-wide decisions: (1) a console warning is ink with an icon and the word "warn" (never amber),
(2) text that is cut must end in an ellipsis (a whole-file scan found exactly one clipped line without it),
(3) code in frames shows no programming ligatures.

Defects found by the strict by-eye pass (every image opened, Light, Dark, Dim):
  E1  the left bar showed a spinner on the open thread in every state (Stopped, Done, Offline, Archived, a draft)
  E2  x-chat-error: "The provider stopped" wrapped into three lines beside the message and three buttons
  E3  x-chat-ratelimit: amber for a wait that retries by itself; a progress bar for a wait the service gives no total for
  E4  x-chat-compacting: "to about 30k tokens" predicts a result the service has not given
  E5  x-chat-edit: the old answer faded by opacity (text under 4.5:1)
  E6  x-chat-message-menu: the action bar sat over the Changes panel and the menu did not belong to it
  E7  x-chat-long: the answer belonged to another request; the Changes panel listed two files for four edited files
  E8  x-chat-slash, -slash-none, -mention: the popover covered the composer and the text being typed
  E9  x-chat-mention: stray gaps around the marked part of two file names
  E10 x-chat-suggest: a new thread carried the title and the selected row of another thread
  E11 x-chat-archived: an archived thread was selected in the list of open threads; "read-only" broke at the hyphen
  E12 chat and terminal frames: the agent says it updated "the tests" (or the panel lists the test file) but the thread shows
      one edit; the Changes panel listed a file the thread had not edited in the error, rate limit, compact and edit frames
  E13 terminal tab strip: the status mark (spinner, check, cross) overlapped or hung off the tab name
  E14 x-term-menu: Clear output carried the key of the command palette; the menu covered the tab it belongs to
  E15 x-term-search: "2 of 3" with two matches in view
  E16 x-term-split: the command in the right pane was cut without an ellipsis
  E17 x-term-ended: a Planned chip between two buttons (which one?) and a line promising a restart that is Planned
  E18 x-term-maximised: Restore and Collapse drew the same chevron
  E19 x-phone-panel: the open file tab showed the list of files; the two phones counted 2 and 3 files; a file with +0 -0
  E20 x-browser-console: an amber warning line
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
        assert new in t, (i, old[:90])
        return
    put(i, t.replace(old, new) if count == 0 else t.replace(old, new, count))


def rsub(i, pat, repl, flags=re.S):
    t = sec(i)
    m = re.search(pat, t, flags)
    if not m:
        return False
    put(i, t[:m.start()] + (repl(m) if callable(repl) else m.expand(repl)) + t[m.end():])
    return True


def add_desc(i, sentence):
    t = sec(i)
    if sentence in t:
        return
    k = t.index('</p>')
    put(i, t[:k] + ' ' + sentence + t[k:])


# ------------------------------------------------------------------ CSS
MARK = '/* Final pass 3, x-b (2026-11-12)'
CSS = (MARK + ': a terminal tab shows its status mark before the name in place of the terminal icon; terminal lines that do not '
       'fit end in an ellipsis; a console warning is ink; code never shows programming ligatures. */\n'
       '.drawer .btabs .ptl:has(>.spin),.drawer .btabs .ptl:has(>svg),.drawer .btabs .ptl:has(>span>svg){display:flex;align-items:center;gap:6px}\n'
       '.drawer .btabs .ptl>svg{order:-1}\n'
       '.drawer .btabs .ptab:has(.ptl>.spin)>svg:first-child,.drawer .btabs .ptab:has(.ptl>svg)>svg:first-child,'
       '.drawer .btabs .ptab:has(.ptl>span>svg)>svg:first-child{display:none}\n'
       '.term{text-overflow:ellipsis}\n'
       '.term .wa{color:var(--t1)}\n')
if MARK not in h:
    k = h.index('</style>')
    h = h[:k] + CSS + h[k:]

# (3) no programming ligatures in the code font, in every rule and inline style
n_lig = len(re.findall(r'font-family:var\(--mono\)(?!;font-variant-ligatures:none)', h))
h = re.sub(r'font-family:var\(--mono\)(?!;font-variant-ligatures:none)',
           'font-family:var(--mono);font-variant-ligatures:none', h)

# ------------------------------------------------------------------ E1 the open thread's row in the left bar
ROW = re.compile(r'<div class="nav sub(?: on)?"><span class="nm">Fix login redirect</span><span class="n"[^>]*>.*?</span></div>', re.S)


def side(i, mode):
    t = sec(i)
    m = ROW.search(t)
    if not m and mode == 'removed':
        assert 'Fix login redirect</span><span class="n"' not in t, i
        return
    assert m, i
    new = {
        'done': '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>',
        'failed': '<div class="nav sub on"><span class="nm">Fix login redirect</span>'
                  '<span class="n" style="color:var(--red)">failed</span></div>',
        'none': '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"></span></div>',
        'open': '<div class="nav sub"><span class="nm">Fix login redirect</span><span class="n">now</span></div>',
        'removed': '',
    }[mode]
    put(i, t[:m.start()] + new + t[m.end():])


DONE = ['x-chat-context', 'x-chat-model-switch', 'x-chat-edit', 'x-chat-message-menu', 'x-chat-slash', 'x-chat-slash-none',
        'x-chat-mention', 'x-chat-voice', 'x-term-tabs', 'x-term-running', 'x-term-end-confirm', 'x-term-failed',
        'x-term-search', 'x-term-split', 'x-term-menu', 'x-term-agent', 'x-term-ended', 'x-term-maximised', 'x-term-closed',
        'x-term-empty']
for i in DONE:
    side(i, 'done')
side('x-chat-error', 'failed')
side('x-chat-offline', 'none')
side('x-chat-archived', 'removed')

# ------------------------------------------------------------------ E12 the thread and the Changes panel agree
SVG = r'<svg[^>]*>(?:(?!</svg>).)*</svg>'
STEP = re.compile(r'<div class="step">(' + SVG + r')Edited <span class="t2">auth/redirect\.ts</span>'
                  r'<span class="num">\+2 <span class="r">−1</span></span></div>', re.S)
TESTROW = re.compile(r'<div class="file">' + SVG + r'<span class="nm">auth/redirect\.test\.ts</span>'
                     r'<span class="num">\+2 <span class="r">−2</span></span></div>', re.S)


def add_test_edit(i):
    t = sec(i)
    if 'Edited <span class="t2">auth/redirect.test.ts' in t:
        return
    m = STEP.search(t)
    assert m, i
    new = (m.group(0) + '<div class="step">' + m.group(1) + 'Edited <span class="t2">auth/redirect.test.ts</span>'
           '<span class="num">+2 <span class="r">−2</span></span></div>')
    put(i, t[:m.start()] + new + t[m.end():])


def drop_test_row(i):
    t = sec(i)
    m = TESTROW.search(t)
    if m:
        put(i, t[:m.start()] + t[m.end():])


for i in ('x-chat-context', 'x-chat-message-menu', 'x-chat-offline', 'x-chat-slash', 'x-chat-slash-none', 'x-chat-mention',
          'x-chat-voice', 'x-chat-archived', 'x-term-tabs', 'x-term-running', 'x-term-end-confirm', 'x-term-failed',
          'x-term-search', 'x-term-split', 'x-term-menu', 'x-term-agent', 'x-term-ended', 'x-term-closed',
          'x-term-empty'):
    add_test_edit(i)   # x-term-maximised shows no thread
for i in ('x-chat-error', 'x-chat-ratelimit', 'x-chat-compacting', 'x-chat-edit'):
    drop_test_row(i)

# ------------------------------------------------------------------ E2 x-chat-error
sub('x-chat-error',
    'style="flex-direction:row;align-items:center;gap:12px;background:var(--red-bg)"><span class="fail">',
    'style="flex-direction:column;align-items:stretch;gap:10px;background:var(--red-bg)">'
    '<div style="display:flex;align-items:center;gap:12px"><span class="fail" style="white-space:nowrap">')
sub('x-chat-error',
    '</span><span class="t2">Claude Code exited with code 1 · <span class="mono">ECONNRESET</span></span>'
    '<span style="margin-left:auto;display:flex;gap:6px"><span class="ghost">Details</span>',
    '</span><span class="t2">Claude Code exited with code 1 · <span class="mono">ECONNRESET</span></span></div>'
    '<span style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost">Details</span>')

# ------------------------------------------------------------------ E3 x-chat-ratelimit
sub('x-chat-ratelimit', '<span class="status"><span style="color:var(--amber-text)">Waiting · 2m 14s</span></span>',
    '<span class="status">Waiting · 2m 14s</span>')
sub('x-chat-ratelimit', '<div class="ask" style="flex-direction:column;align-items:stretch;gap:10px">',
    '<div class="card" style="flex-direction:column;align-items:stretch;gap:10px;padding:12px 14px">')
sub('x-chat-ratelimit',
    '<span class="lab"><span class="dot amber"></span>Rate limited</span><span class="q">Claude Code is busy. Try again in '
    '<b style="font-weight:500">2m 14s</b>.</span><span class="why">Your message is kept. Nothing is lost.</span>',
    '<span style="display:inline-flex;align-items:center;gap:7px;color:var(--t2);font-weight:500;font-size:12px">'
    '<span class="dot"></span>Rate limited</span><span>Claude Code is busy. Try again in <b style="font-weight:500">2m 14s</b>.'
    '</span><span class="t3" style="font-size:12px">Your message is kept. Nothing is lost.</span>')
sub('x-chat-ratelimit', '<span class="xbar"><i style="width:34%;background:var(--amber)"></i></span>', '')
sub('x-chat-ratelimit',
    'Amber because the person chooses: wait, or switch. The countdown is exact, and retry can be automatic.',
    'Neutral ink, since nothing needs an answer: it retries by itself when the wait is over, and the person can cancel or switch '
    'model. The countdown is exact; there is no bar, because the service gives the time left and not a total.')

# ------------------------------------------------------------------ E4 x-chat-compacting
sub('x-chat-compacting', 'Compacting · 184k to about 30k tokens', 'Compacting · 184k tokens')
sub('x-chat-compacting', 'Compact is a step with a spinner, a before and after size, and a composer that waits.',
    'Compact is a step with a spinner and the size it started from, and a composer that waits. The size after is not '
    'predicted; it is shown when the step ends.')

# ------------------------------------------------------------------ E5 x-chat-edit: the old answer recedes by colour
sub('x-chat-edit', '<div style="opacity:.45;display:flex;flex-direction:column;gap:12px;pointer-events:none">',
    '<div style="display:flex;flex-direction:column;gap:12px;pointer-events:none;--t1:var(--t3);--t2:var(--t3)">')

# ------------------------------------------------------------------ E6 x-chat-message-menu
sub('x-chat-message-menu', '<div class="menu" style="left:260px;top:100px;width:250px">',
    '<div class="menu" style="left:36px;top:132px;width:250px">')
sub('x-chat-message-menu', 'style="position:absolute;left:600px;top:88px;display:flex;gap:2px;',
    'style="position:absolute;left:36px;top:82px;display:flex;gap:2px;')

# ------------------------------------------------------------------ E7 x-chat-long
sub('x-chat-long', '<div class="say">Added the test. It fails first, then passes with the change.</div>',
    '<div class="say">I added a wait for the redirect to finish in the login spec.</div>')
t = sec('x-chat-long')
if 'auth/signup.ts</span><span class="num">+4' not in t.split('<aside class="panel">')[1]:
    m = TESTROW.search(t)
    assert m
    svg = re.search(r'(<svg[^>]*>.*?</svg>)', m.group(0), re.S).group(1)

    def frow(name, a, b):
        return ('<div class="file">' + svg + '<span class="nm">' + name + '</span><span class="num">+' + a +
                ' <span class="r">−' + b + '</span></span></div>')
    rows = frow('auth/signup.ts', '4', '1') + frow('auth/redirect.test.ts', '9', '0') + frow('e2e/login.spec.ts', '3', '3')
    put('x-chat-long', t[:m.start()] + rows + t[m.end():])

# ------------------------------------------------------------------ E8 popovers sit above the composer
sub('x-chat-slash', 'left:22px;bottom:62px;width:330px', 'left:22px;bottom:112px;width:330px')
sub('x-chat-slash-none', 'left:22px;bottom:62px;width:330px', 'left:22px;bottom:112px;width:330px')
sub('x-chat-mention', 'left:22px;bottom:62px;width:360px', 'left:22px;bottom:112px;width:360px')

# E8b the key of "Rerun tests" is the key of Reopen closed tab in the app (the default list): a project action has no key here
rsub('x-chat-slash', r'(Rerun tests)<span class="k">⌘⇧T</span>', r'\1')

# ------------------------------------------------------------------ E9 x-chat-mention
for nm in ('auth/<b style="font-weight:500">redir</b>ect.test.ts', 'web/src/<b style="font-weight:500">redir</b>ect-notice.svelte'):
    t = sec('x-chat-mention')
    pat = re.compile(r'(<div class="mi">)(<svg[^>]*>.*?</svg>)(' + re.escape(nm) + r')(?!</span>)', re.S)
    m = pat.search(t)
    if m:
        put('x-chat-mention', t[:m.start()] + m.group(1) + m.group(2) + '<span>' + m.group(3) + '</span>' + t[m.end():])
# a closing span after the name when the wrapper was just added
t = sec('x-chat-mention')
t = t.replace('<span>auth/<b style="font-weight:500">redir</b>ect.test.ts<span class="k">changed</span>',
              '<span>auth/<b style="font-weight:500">redir</b>ect.test.ts</span><span class="k">changed</span>')
t = t.replace('<span>web/src/<b style="font-weight:500">redir</b>ect-notice.svelte</div>',
              '<span>web/src/<b style="font-weight:500">redir</b>ect-notice.svelte</span></div>')
put('x-chat-mention', t)

# ------------------------------------------------------------------ E10 x-chat-suggest
sub('x-chat-suggest', '<main class="emain"><div class="ecol"><div class="ph bar"><h3>Fix login redirect</h3>',
    '<main class="emain"><div class="ecol"><div class="ph bar"><h3>New thread</h3>')
t = sec('x-chat-suggest')
if '<div class="nav on"><svg' not in t:
    k = t.index('<div class="nav"><svg')
    t = t[:k] + t[k:].replace('<div class="nav"><svg', '<div class="nav on"><svg', 1)
    put('x-chat-suggest', t)
side('x-chat-suggest', 'open')

# ------------------------------------------------------------------ E11 x-chat-archived
sub('x-chat-archived', '<span>This thread is archived and read-only.</span>',
    '<span>This thread is archived and <span style="white-space:nowrap">read-only.</span></span>')

# ------------------------------------------------------------------ E14 x-term-menu
rsub('x-term-menu', r'(Clear output)<span class="k">⌘K</span>', r'\1')
sub('x-term-menu', '<div class="menu" style="left:110px;bottom:196px;width:290px">',
    '<div class="menu" style="left:8px;bottom:236px;width:290px">')
add_desc('x-term-menu', 'Clear output has no key: ⌘K is the command palette.')

# ------------------------------------------------------------------ E15 x-term-search
sub('x-term-search', 'gap:4px;color:var(--t3);font-size:11.5px">2 of 3</span>',
    'gap:4px;color:var(--t3);font-size:11.5px">2 of 2</span>')

# ------------------------------------------------------------------ E16 x-term-split
sub('x-term-split', '<span class="p">~/orbyn-engineering (fix/login) $</span>', '<span class="p">~/orbyn-engineering $</span>', 0)
add_desc('x-term-split', 'Split right is Planned (see x-term-menu); this frame is the target.')

# ------------------------------------------------------------------ E17 x-term-ended
rsub('x-term-ended',
     r'<span class="ghost sm">(<svg[^>]*>.*?</svg>)Restart</span>'
     r'<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>',
     r'<span class="ghost sm" style="gap:8px">\1Restart<span class="st planned" style="height:18px;margin:0 -4px 0 0">'
     r'<i class="sd"></i>Planned</span></span>')
sub('x-term-ended', 'Press any key to restart this shell.', 'This shell has ended.')

# ------------------------------------------------------------------ E18 x-term-maximised
sub('x-term-maximised',
    'aria-label="Restore terminal" title="Restore terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/>',
    'aria-label="Restore terminal" title="Restore terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-restore"/>')

# ------------------------------------------------------------------ E13 / terminal notes
add_desc('x-term-tabs', 'The status mark sits before the name and takes the place of the terminal icon.')
sub('x-term-closed', 'Collapse is the only way to hide the drawer; the processes keep running and the bar keeps their count.',
    'Collapse hides the drawer; the processes keep running and the bar keeps their count.')
# frames whose active terminal is a shell the person types in (after the beta: the beta shows blocks for commands the app runs)
NOTE = 'After the beta: terminal for commands you type.'
for i in ('x-term-tabs', 'x-term-failed', 'x-term-search', 'x-term-menu', 'x-term-ended', 'x-term-maximised', 'x-term-empty'):
    add_desc(i, NOTE)

# ------------------------------------------------------------------ E19 x-phone-panel
t = sec('x-phone-panel')
ph2 = t.split('<div class="phone app">')
assert len(ph2) == 3
if 'auth/session.ts' in t:
    left = ph2[1]
    hunk = re.search(r'<div class="hunk" style="margin:8px 0">.*?</div></div>', left, re.S).group(0)
    svg = re.search(r'<div class="file on">(<svg[^>]*>.*?</svg>)', left, re.S).group(1)
    right = ph2[2]
    a = right.index('<div class="list" style="gap:0">')
    right = (right[:a] + '<div class="list" style="gap:0"><div class="file on">' + svg +
             '<span class="nm">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div>' +
             hunk + '</div></div>')
    right = right.replace('orbyn-engineering · 3 files', 'orbyn-engineering · auth/redirect.ts')
    # the list and the phone are closed above; the phone pair, the stage and the section close here
    put('x-phone-panel', ph2[0] + '<div class="phone app">' + ph2[1] + '<div class="phone app">' + right +
        '</div></div></section>')
sub('x-phone-panel', 'a file opens as a tab here. The tabs scroll sideways with a fade.',
    'a file opens as a tab here and shows that file’s changes. The tabs scroll sideways with a fade.')

# ------------------------------------------------------------------ E20 x-browser-console
sub('x-browser-console', '<span class="wa">Deprecated: cookie without SameSite</span>',
    '<span class="wa"><svg class="ic sm" aria-hidden="true" style="vertical-align:-2px;margin-right:4px"><use href="#i-alert"/>'
    '</svg>warn · Cookie without SameSite</span>')

open(P, 'w', encoding='utf-8').write(h)
print('ok; mono rules/inline styles given no ligatures:', n_lig)
