"""Crew Motion follows the merged UI (2026-11-17). Idempotent; run from the repo root: python3 kit/fix_crew_motion_check.py

Edits artifacts/crew-motion.html only (the generators are retired), by exact string replacement. Every edit asserts how often the old
string is found (or that the new one is already there); a second run changes nothing, so two runs from main are byte-identical.

What it edits (nothing else in the file, no timing, easing or event time):
  board-move       the card is the merged Board card (web/src/features/crew/board/BoardView.tsx): kind and "updated", the title (two lines at
                   most), engine and model, "N of M checks passed" on a passed card only, the reason on a Needs you card. The state is
                   the column, not a pill on the card; the column head carries the pill (spinner on Running and Verifying). The card
                   pitch is 62px -> 118px so the taller card does not overlap its neighbour; the demo is 50px taller. Same events, same times.
  map-live         the chip says "Quiet · 5 min" (map/model.ts quietWord), as Crew Designs draws it.
  flow-stages      You waits for the person after the merge: an eye, not a spinner (flow/live/model.ts: review_waiting is an eye, not running).
  loop-stack       Planned pill: the beta has no loop history list (a task shows its Round in Flow).
  lease-transfer   Planned pill: the beta has no file leases.
  join-member      Planned pill: the app's Crew header has no Add member button yet (Crew Designs); the button says "Copy command".
"""
import re

P = 'artifacts/crew-motion.html'
s = open(P, encoding='utf-8').read()
orig = s


def span(i):
    a = s.index('<section id="%s">' % i)
    return a, s.index('</section>', a) + len('</section>')


def rep(old, new, n, sec=None):
    """Replace old by new exactly n times (inside one section, or the page). Idempotent: n copies of new already there is a pass."""
    global s
    a, b = span(sec) if sec else (0, len(s))
    t = s[a:b]
    if t.count(new) >= n:
        return
    assert t.count(old) > 0, (sec, 'neither old nor new found', old[:80])
    assert t.count(old) == n, (sec, 'expected %d got %d' % (n, t.count(old)), old[:80])
    s = s[:a] + t.replace(old, new) + s[b:]


def note(sec, add, marker):
    global s
    a, b = span(sec)
    t = s[a:b]
    if marker in t:
        return
    k = t.index('<dt>Notes</dt><dd>')
    e = t.index('</dd>', k)
    s = s[:a] + t[:e] + ' ' + add + t[e:] + s[b:]


# ---------------------------------------------------------------- CSS (one scoped block)
MARK = '/* crew-motion-check */'
CSS = MARK + '''
#board-move .cmcol h5{padding:8px 9px 0}
#board-move .cmcard{padding:8px 9px;gap:5px}
#board-move .cmcard.amb{background:var(--amber-bg)}
#board-move .cmcard .k{display:flex;gap:6px;align-items:center;font-size:11px;color:var(--t3);white-space:nowrap}
#board-move .cmcard .k b{font-weight:500;color:var(--t2)}
#board-move .cmcard .t{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;font-size:12.5px;font-weight:500;line-height:1.35}
#board-move .cmcard .m{flex-direction:column;align-items:flex-start;gap:0;font-size:11px;color:var(--t1);font-weight:500}
#board-move .cmcard .m .mdl{color:var(--t3);font-weight:400}
#board-move .cmcard .ck{margin-top:5px;color:var(--t3);font-weight:400}
#board-move .cmcard .ln{font-size:11px;color:var(--t3)}
#board-move .cmcard .ln.amb{color:var(--amber-text)}
#board-move .cmring{top:auto;bottom:9px}
.cmsn .cey{display:none}
.cmsn.you .spin{display:none}
.cmsn.you .cey{display:flex;opacity:0;color:var(--t2);transition:opacity var(--m-fast) var(--m-io)}
.cmsn.you.cur .cey{opacity:1}
.cmsn.you.done .cey{opacity:0}
.cmjoin .h{position:relative}
.cmjoin .h .cmrvp{position:absolute;right:0;top:1px;margin:0}
.cmleases .cmpl.cmlp{position:absolute;left:290px;top:14px}
'''
if MARK not in s:
    k = s.index(MARK_AT := '/* crew-motion-ids */')
    e = s.index('</style>', k)
    s = s[:e] + CSS + s[e:]
# card pitch: 62px -> 118px in the six .cmcard rules only (cmcard exists in board-move alone)
if 'var(--i)*62px' in s:
    assert s.count('var(--i)*62px') == 6, s.count('var(--i)*62px')
    s = s.replace('var(--i)*62px', 'var(--i)*118px')
else:
    assert s.count('var(--i)*118px') == 6

# ---------------------------------------------------------------- board-move
i = 'board-move'
rep('<h5>Running</h5>', '<h5><span class="st info"><i class="spin" aria-label="Working"></i>Running</span></h5>', 2, i)
rep('<h5>Verifying</h5>', '<h5><span class="st info"><i class="spin" aria-label="Working"></i>Verifying</span></h5>', 2, i)
rep('<h5>Needs you</h5>', '<h5><span class="st warn"><i class="sd"></i>Needs you</span></h5>', 2, i)
rep('<h5>Passed</h5>', '<h5><span class="st ok"><i class="sd"></i>Passed</span></h5>', 2, i)
rep('<div class="t">Redirect tests</div><div class="m">codex <span class="st info"><i class="spin" aria-label="Working"></i>Running</span></div>',
    '<div class="k"><b>test</b><span>updated 2m ago</span></div><div class="t">Redirect tests</div><div class="m">codex<span class="mdl">GPT-5.5 · Medium</span></div>', 2, i)
rep('<div class="t">Callers audit</div><div class="m">claude <span class="st info"><i class="spin" aria-label="Working"></i>Running</span></div>',
    '<div class="k"><b>research</b><span>updated now</span></div><div class="t">Callers audit</div><div class="m">claude<span class="mdl">Haiku 5.5 · Low</span></div>', 2, i)
rep('<div class="t">Approve schema change</div><div class="m">opencode <span class="st warn"><i class="sd"></i>Needs you</span></div>',
    '<div class="k"><b>implement</b><span>updated now</span></div><div class="t">Approve schema change</div><div class="m">opencode<span class="mdl">DeepSeek V4 · Medium</span></div><div class="ln amb">Asked you a question</div>', 2, i)
rep('<div class="t">Lint pass</div><div class="m">codex <span class="st ok"><i class="sd"></i>Passed</span></div>',
    '<div class="k"><b>test</b><span>updated 9m ago</span></div><div class="t">Lint pass</div><div class="m">codex<span class="mdl">GPT-5.5 · Low</span><div class="ck">3 of 3 checks passed</div></div>', 2, i)
# the two state swaps of the arriving card (same times): the card keeps its engine block; the passed card gains its checks line
Q = '&quot;'
OLD1 = 'codex &lt;span class=\\' + Q + 'st info\\' + Q + '&gt;&lt;i class=\\' + Q + 'spin\\' + Q + ' aria-label=\\' + Q + 'Working\\' + Q + '&gt;&lt;/i&gt;Verifying&lt;/span&gt;'
NEW1 = 'codex&lt;span class=\\' + Q + 'mdl\\' + Q + '&gt;GPT-5.5 · Medium&lt;/span&gt;'
OLD2 = 'codex &lt;span class=\\' + Q + 'st ok\\' + Q + '&gt;&lt;i class=\\' + Q + 'sd\\' + Q + '&gt;&lt;/i&gt;Passed&lt;/span&gt;'
NEW2 = NEW1 + '&lt;div class=\\' + Q + 'ck\\' + Q + '&gt;3 of 3 checks passed&lt;/div&gt;'
rep(OLD1, NEW1, 2, i)
rep(OLD2, NEW2, 2, i)
rep('style="width:100%;max-width:700px;height:300px"', 'style="width:100%;max-width:700px;height:350px"', 2, i)
note(i, 'The card is the Board card: kind and “updated”, the title, the engine and model, “N of M checks passed” on a passed card only, and the reason on a Needs you card. '
        'The column, not a pill on the card, carries the state.', 'The card is the Board card')

# ---------------------------------------------------------------- map-live
rep('Quiet for 5 min</span>', 'Quiet · 5 min</span>', 2, 'map-live')

# ---------------------------------------------------------------- flow-stages
CEY = '<span class="cey"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg></span>'
YOU = '<span class="cck"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></span><i class="spin"></i></div><div class="cmtrack">'
rep(YOU, YOU.replace('<i class="spin"></i>', '<i class="spin"></i>' + CEY), 2, 'flow-stages')
note('flow-stages', 'You shows an eye while it waits for your review after the merge: waiting, not running.', 'You shows an eye')

# ---------------------------------------------------------------- Planned pills
TIP_LOOP = 'Planned: the beta has no loop history list; a task shows its Round in Flow'
rep('<span class="cmx cnt cmmut"><span class="on" data-s="0">4 rounds</span><span class="" data-s="1">5 rounds</span></span></div>',
    '<span class="cmx cnt cmmut"><span class="on" data-s="0">4 rounds</span><span class="" data-s="1">5 rounds</span></span><span class="cmpl cmrvp" title="%s">Planned</span></div>' % TIP_LOOP, 2, 'loop-stack')
note('loop-stack', 'This list is Planned: the beta has no loop history, and a task shows its Round in Flow.', 'This list is Planned')
TIP_LEASE = 'Planned: the beta has no file leases'
rep('<div class="cmleases">', '<div class="cmleases"><span class="cmpl cmlp" title="%s">Planned</span>' % TIP_LEASE, 2, 'lease-transfer')
note('lease-transfer', 'Leases are Planned: the beta has no file leases.', 'Leases are Planned')
TIP_JOIN = 'Planned: the app’s Crew header has no Add member button yet'
rep('<div class="h"><b>Join a crew</b>', '<div class="h"><b>Join a crew</b><span class="cmpl cmrvp" title="%s">Planned</span>' % TIP_JOIN, 2, 'join-member')
rep('<span class="cmbtn cp">Copy</span>', '<span class="cmbtn cp">Copy command</span>', 2, 'join-member')
note('join-member', 'The Add member dialog is Planned: the app’s Crew header has no such button yet.', 'The Add member dialog is Planned')

if s != orig:
    open(P, 'w', encoding='utf-8').write(s)
print('ok', len(s))
