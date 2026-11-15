"""Final visual pass, step 3, group tc-* (39 frames) (2026-11-13).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames: every Engineer section whose id starts "tc-" (39): tool-call rows, groups, command blocks, running, failed, timed out,
blocked, cancelled, output cases, long commands and lines, many groups, keyboard focus, open in terminal, file, edit, create,
search, list, fetch, MCP, subagent, plan and image rows, the side chat and the phone layouts.

Defects found by the strict by-eye pass (every image opened, Light, Dark and Dim):
  T1  thread status contradicted the thread: the open thread's row in the left bar spun in the 29 frames where the thread header
      says Done (and in tc-cancelled, where the thread was stopped; and in tc-denied, where it waits for the person)
  T2  "Edited 2 files · +12 −3" in nine frames, where the Changes panel beside it (and tc-edit) say +4 −3
  T3  four frames ran `python3 -m unittest discover -s tests -v` and printed e2e/case-NN.spec.ts lines of a JavaScript runner
  T4  a tool row cut its own verb ("Fetc…", "Ran 3 co…") while the address and title beside it had room: the verb never shrinks now
  T5  the spinner touched the first letter of "Running · 14s" in the footer of a running block
  T6  tc-running-group ran npm test twice at the same time (a row of its own and the same command in the group)
  T7  tc-failed-collapsed said "Updating it now" under a thread that is Done
  T8  tc-timeout: the command ran 2m 00s inside a thread that took 1m 16s
  T9  tc-cancelled: the thread said Done although the person stopped it, and a file read ran after the stopped command
  T10 tc-empty ran `git diff --exit-code auth/` (no output, exit 0) while the working tree has changes in auth/
  T11 tc-long-hover: the group said 1m 04s over children that add up to 1m 02s
  T12 tc-many said 28 tool calls in 8 groups (the groups hold 18); tc-group-counts said 9 in 4 groups (they hold 10)
  T13 tc-focus listed "T Open in terminal" in its hint line, which is Planned and hidden in every other frame
  T14 tc-terminal is an interactive shell (zsh tab, prompt line): marked After the beta, like the block frames
  T15 tc-read showed a file that already held the fix while the diff beside it adds that fix
  T16 tc-list listed a folder called auth/ inside auth/
  T17 tc-subagent: two subagents ran one after the other for 41 s and 6 s inside a thread that had run 42 s
  T18 tc-long-lines ran shasum, which prints neither a header nor a size column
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


def add_desc(i, sentence):
    t = sec(i)
    if sentence in t:
        return
    k = t.index('</p>')
    put(i, t[:k] + ' ' + sentence + t[k:])


IDS = re.findall(r'<section id="(tc-[a-z-]+)"', h)
assert len(IDS) == 39, len(IDS)

# ------------------------------------------------------------------ CSS (T4, T5)
MARK = '/* Final pass 3, tc (2026-11-13)'
CSS = (MARK + ': a tool row keeps its verb whole (the address and title shrink); the spinner in a running block footer has room. */\n'
       'section[id^="tc-"] .tcr .tla{flex:none}\n'
       'section[id^="tc-"] .tfm .spin{margin-right:6px}\n')
if MARK not in h:
    k = h.index('</style>')
    h = h[:k] + CSS + h[k:]

# ------------------------------------------------------------------ T1 left-bar row follows the thread
ROW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
ROW_DONE = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>'
ROW_NEEDS = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>'
WORKING = ['tc-running', 'tc-running-group', 'tc-denied-resolved', 'tc-subagent', 'tc-plan']
for i in IDS:
    if i in WORKING:
        assert 'Working' in sec(i), i
        continue
    t = sec(i)
    if ROW in t:
        put(i, t.replace(ROW, ROW_NEEDS if i == 'tc-denied' else ROW_DONE, 1))
    else:
        assert (ROW_DONE in t) or (ROW_NEEDS in t) or i.startswith('tc-phone'), i
add_desc('tc-denied', 'While the request waits, the thread header says Needs you and the thread’s row in the left bar shows the '
         'amber dot, not a spinner.')

# ------------------------------------------------------------------ T2 the edit summary adds up
for i in IDS:
    t = sec(i)
    t2 = (t.replace('Edited 2 files · +12 −3', 'Edited 2 files · +4 −3')
           .replace('<span class="num">+12 <span class="r">−3</span></span>', '<span class="num">+4 <span class="r">−3</span></span>'))
    if t2 != t:
        put(i, t2)
    assert '+12' not in sec(i).replace('Edited auth/redirect.ts +12', ''), i

# ------------------------------------------------------------------ T3 the command matches the output it prints
for i in ('tc-output-capped', 'tc-output-all', 'tc-running', 'tc-cancelled'):
    sub(i, 'python3 -m unittest discover -s tests -v', 'npm run test:e2e', 0)

# ------------------------------------------------------------------ T6 one npm test in the running group
t = sec('tc-running-group')
RUN_ROW = re.compile(r'<div class="tg"><div class="tcr s-run" role="button" tabindex="0" aria-expanded="false" '
                     r'aria-label="Running npm test -- --reporter=dot 6s">.*?</div></div>', re.S)
READ_ROW = ('<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false" aria-label="Read 4 files 0.4s">'
            '<span class="tic"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg></span><span class="lb">'
            '<span class="tla">Read 4 files</span></span><span class="du">0.4s</span><span class="chev">'
            '<svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div></div>')
m = RUN_ROW.search(t)
if m:
    put('tc-running-group', t[:m.start()] + READ_ROW + t[m.end():])
else:
    assert READ_ROW in t
add_desc('tc-running-group', 'The group holds the only npm test run; a finished read sits above it.')

# ------------------------------------------------------------------ T7 a finished thread does not say it is still working
sub('tc-failed-collapsed', 'One end-to-end test still expects the old page. Updating it now.',
    'One end-to-end test still expects the old page. I have not changed it.')

# ------------------------------------------------------------------ T8 the thread ran as long as its longest command
sub('tc-timeout', 'Done · 1m 16s', 'Done · 2m 24s')

# ------------------------------------------------------------------ T9 a stopped thread says Stopped; nothing runs after the stop
sub('tc-cancelled', '<span class="status"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>Done · 1m 16s</span>',
    '<span class="status"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg>Stopped · 1m 16s</span>')
t = sec('tc-cancelled')
a = t.index('<div class="steps tc">') + len('<div class="steps tc">')
b = t.index('<div style="display:flex;align-items:center;gap:10px;color:var(--t3);font-size:12px;">')
blk = t[a:b]
assert blk.endswith('</div>'), 'the steps container closes right before the divider'
inner = blk[:-len('</div>')]
starts = [m.start() for m in re.finditer('<div class="tg">', inner)]
assert len(starts) == 2, len(starts)
g_first, g_second = inner[starts[0]:starts[1]], inner[starts[1]:]
if 'Stopped 9s' in g_first and 'Read 4 files' in g_second[:400]:
    # the read happened before the command that was stopped
    put('tc-cancelled', t[:a] + g_second + g_first + '</div>' + t[b:])
else:
    assert 'Read 4 files' in g_first[:400] and 'Stopped 9s' in g_second, 'tc-cancelled order'
add_desc('tc-cancelled', 'Stopping ends the turn: nothing runs after the stopped command, and the thread header says Stopped.')

# ------------------------------------------------------------------ T10 a command that prints nothing
sub('tc-empty', 'git diff --exit-code auth/', 'git stash list', 0)

# ------------------------------------------------------------------ T11 the group adds up
sub('tc-long-hover', '1m 04s', '1m 02s', 0)

# ------------------------------------------------------------------ T12 the count line adds up
sub('tc-many', '28 tool calls in 8 groups', '18 tool calls in 8 groups')
sub('tc-group-counts', '9 tool calls in 4 groups', '10 tool calls in 4 groups')

# ------------------------------------------------------------------ T13 the hint line lists what exists
sub('tc-focus', '<span><kbd>T</kbd>Open in terminal</span>', '')
sub('tc-focus', 'C copies the command and T opens it in the terminal.',
    'C copies the command. T (Open in terminal) joins the hint line when Open in terminal exists; it is Planned.')

# ------------------------------------------------------------------ T14 an interactive shell is after the beta
add_desc('tc-terminal', 'After the beta: Open in terminal needs an interactive terminal (the zsh tab and its prompt line); '
         'the beta shows blocks for commands Orbyn itself runs.')

# ------------------------------------------------------------------ T15 the read shows the file as it was before the edit
OLD_SRC = re.compile(r'(<div class="src"><i>12</i>)<span class="k">export function</span> after\(req\) \{\n<i>13</i>  const next.*?\n<i>18</i>\}</div>', re.S)
NEW_SRC = ('<div class="src"><i>12</i>// where people land after sign-in\n<i>13</i>\n'
           '<i>14</i><span class="k">export function</span> after(req) {\n'
           '<i>15</i>  <span class="k">return</span> <span class="s">"/home"</span>\n<i>16</i>}\n<i>17</i>\n'
           '<i>18</i><span class="k">export function</span> before(req) {</div>')
t = sec('tc-read')
m = OLD_SRC.search(t)
if m:
    put('tc-read', t[:m.start()] + NEW_SRC + t[m.end():])
else:
    assert NEW_SRC in t
add_desc('tc-read', 'The preview shows the file as it was when it was read, before the edit in the Changes tab.')

# ------------------------------------------------------------------ T16 a listing of auth/ holds other names
sub('tc-list', '<span>auth/</span><span class="t3">3 items</span>', '<span>providers/</span><span class="t3">3 items</span>')

# ------------------------------------------------------------------ T17 sequential subagents add up to the thread's time
sub('tc-subagent', 'aria-label="Subagent Test runner Open thread 6s"', 'aria-label="Subagent Test runner Open thread 1s"')
t = sec('tc-subagent')
k = t.index('aria-label="Subagent Test runner Open thread 1s"')
j = t.find('<span class="du">6s</span>', k)
if j >= 0:
    put('tc-subagent', t[:j] + '<span class="du">1s</span>' + t[j + len('<span class="du">6s</span>'):])

# ------------------------------------------------------------------ T18 a command that prints a table with sizes
sub('tc-long-lines', 'shasum -a 256 dist/assets/*.js', 'node scripts/asset-sizes.mjs', 0)

open(P, 'w', encoding='utf-8').write(h)
print('ok')
