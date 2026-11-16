"""Crew Motion rulings (c) (2026-11-17). Idempotent; run from the repo root: python3 kit/fix_crew_motion_rulings.py   (after kit/fix_crew_motion_check.py)

Edits artifacts/crew-motion.html only, by exact string replacement, like kit/fix_crew_motion_check.py. Every edit asserts how often the old string is found (or that the new
one is already there); a second run changes nothing. No existing event time, duration or easing changes.

  board-move  the column head carries the count, as the app's Board does (board/BoardView.tsx: `<span className="bd-n">{count}</span>` in each column head): it ticks
              as the card moves (Running 2 to 1 and Verifying 0 to 1 when the card leaves; Verifying 1 to 0 and Passed 1 to 2 when it arrives; Needs you 0 to 1 with the
              ring). Five `x` events (set the count) at times that already exist in the choreography (300, 1300 and 1900 ms).
              The Verifying step is KEPT: the app shows it. Verifying is a Board column (board/model.ts COLUMNS: queued, routed, running, verifying, needs_you, passed,
              stopped_cancelled) and a task state (crates/orbyn-core/src/crew/lifecycle.rs: running -> verifying -> passed), so the card is seen there between
              Running and Passed. Nothing is removed and no event time moves; the spec says so.
  map-live    Nudge is not in the app's node menu (map/MapView.tsx: Cancel and Re-run checks, both inert, and Reassign engine; the Board card menu has Cancel,
              Re-run checks and Reassign engine): a small Planned pill on it, the page's own .cmpl markup.
"""
P = 'artifacts/crew-motion.html'
s = open(P, encoding='utf-8').read()
orig = s


def span(i):
    a = s.index('<section id="%s">' % i)
    return a, s.index('</section>', a) + len('</section>')


def rep(old, new, n, sec):
    global s
    a, b = span(sec)
    t = s[a:b]
    if t.count(new) >= n and old not in t:
        return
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


MARK = '/* crew-motion-rulings */'
CSS = MARK + '''
#board-move .cmcol h5 .n{margin-left:auto;color:var(--t3);font-family:var(--mono);font-size:11px;font-weight:400}
#map-live .cmin.nudge .cmbtn{position:relative}
#map-live .cmin.nudge .cmbtn .cmpl{position:absolute;left:0;top:calc(100% + 3px)}
'''
if MARK not in s:
    k = s.index('/* crew-motion-check */')
    e = s.index('</style>', k)
    s = s[:e] + CSS + s[e:]

# ---------------------------------------------------------------- board-move: count ticks
i = 'board-move'
for lab, n in (('Running', 2), ('Verifying', 0), ('Needs you', 0), ('Passed', 1)):
    rep(lab + '</span></h5>', lab + '</span><span class="n">%d</span></h5>' % n, 2, i)
Q = '&quot;'


def tick(t, col, n):
    return '[%d,%sx%s,%s.cmcol:nth-child(%d) .n%s,%s%d%s],' % (t, Q, Q, Q, col, Q, Q, n, Q)


TICKS = tick(300, 1, 1) + tick(300, 2, 1) + tick(1300, 2, 0) + tick(1300, 4, 2) + tick(1900, 3, 1)
LEAD = 'data-seq="[[300,&quot;a&quot;,&quot;.ca&quot;,&quot;lift mv&quot;],'
rep(LEAD, 'data-seq="[' + TICKS + LEAD[len('data-seq="['):], 2, i)
note(i, 'The column head carries the count, as the Board does, and it ticks as the card moves: Running 2 to 1 and Verifying 0 to 1 when the card leaves, Verifying 1 to 0 '
        'and Passed 1 to 2 when it arrives, Needs you 0 to 1 with its ring. Verifying stays in the choreography: the app shows it (a Board column and a task state, '
        'running then verifying then passed), so no step was dropped and no event time moved.', 'The column head carries the count')

# ---------------------------------------------------------------- map-live: Nudge is Planned
TIP = 'Planned: the app’s node menu has no Nudge (it has Cancel, Re-run checks and Reassign engine)'
rep('<span class="cmbtn">Nudge</span>', '<span class="cmbtn">Nudge<span class="cmpl" title="%s">Planned</span></span>' % TIP, 2, 'map-live')
note('map-live', 'Nudge is Planned: the app’s node menu has no Nudge (Cancel and Re-run checks are inert on the map, and Reassign engine comes after the beta).', 'Nudge is Planned')

if s != orig:
    open(P, 'w', encoding='utf-8').write(s)
print('ok', len(s))
